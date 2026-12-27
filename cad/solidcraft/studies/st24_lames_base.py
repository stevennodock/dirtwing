# DirtWing — étude st24 : les LAMES D'ÉCHASSE à la base du siège kangourou (suite de st23).
# Usage : py -3.13 cad/solidcraft/studies/st24_lames_base.py [--figures] [--maquette]
#
# Demande de Steven du 2026-12-25 : intégrer 2 lames (celles de st03_choix3_reas.gif) en partie basse, peut-être
# en parallèle, pour abaisser le centre de gravité. Lames MESURÉES le 2026-12-22 (dw_blade.DEFAULT), E = 40 GPa supposé.
# CHOIX DE CLAUDE, à valider : lames debout, ventre en haut, de part et d'autre du pied, dans le sens de la marche ;
# un câble : traverse mobile -> moufle (rapport 2) -> renvoi -> axe creux Z -> axe de pointe B -> le long du métatarse -> UNE came à
# la cheville, solidaire du TIBIA. La bielle de st23 transmet au genou. Les cames à let-off du GIF sont supprimées :
# la came de cheville fait déjà la loi d'effort. Même loi que st23, à l'échelle de l'énergie des lames.
# [H] = hypothèse. Écrit dans model/theoric/ : st24_*.png, st24_lames.gif, siege-kangourou-lames.sc.
import functools
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy.interpolate import CubicSpline

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..")]
import dw_blade                                  # noqa: E402
import st23_siege_kangourou as k                 # noqa: E402

OUT = os.path.join(k.OUT_DIR, "siege-kangourou-lames.sc")
MU = 2                       # [H] moufle : le câble de la patte tire 2 fois plus fort et court 2 fois moins que les lames
PRE = 20.0                   # [H] course de lame prise en position allongée (mm)
SHAPE = (0.60, 0.80, 1.00, 1.816, 3.00)          # loi de st23, en fraction de la charge de croisière
STROKES = [20.0 * i for i in range(14)]          # table du solveur : 0 à 260 mm, interpolée (courbes lisses)


def _solve(stroke):
    q = dw_blade.Blade().state(stroke)
    return (q.force, q.energy_j, q.stress), (q.chord, q.outline(every=4))


@functools.lru_cache(None)
def table():
    """[(effort, énergie, contrainte), (entraxe, contour)] : lame mesurée, une seule fois par exécution, courses réparties sur quatre processus."""
    with ProcessPoolExecutor(4) as ex:
        return list(ex.map(_solve, STROKES))


class Pack:
    """n lames mesurées en parallèle, chape d'origine (axe à 30 mm du dos)."""

    def __init__(self, n=2):
        self.n, self.blade = n, dw_blade.Blade()
        self.p, self.u, self.sig = (CubicSpline(STROKES, col) for col in np.array([q[0] for q in table()]).T)

    @staticmethod
    def shape(stroke):
        """Contour (mm, axe des chapes sur x, bout fixe à l'origine) et entraxe, interpolés entre deux courses de la table."""
        i = min(int(stroke // 20), len(STROKES) - 2)
        u = stroke / 20 - i
        (c0, o0), (c1, o1) = table()[i][1], table()[i + 1][1]
        return (1 - u) * np.array(o0) + u * np.array(o1), (1 - u) * c0 + u * c1

    def stroke_at(self, sigma):
        s = np.linspace(0, 260, 5201)
        return float(np.interp(sigma, self.sig(s), s))


class BladeLeg:
    """Patte de st23 tirée par les lames : charge de croisière N telle que le fond soit atteint à la course xmax."""

    def __init__(self, pack, xmax, pre=PRE):
        g = k.Leg()
        self.pack, self.xmax, self.h, self.th = pack, xmax, g.h, g.th
        spl = CubicSpline(k.H_MAX * np.array([1 / 3, .5, 2 / 3, 5 / 6, 1.0]), SHAPE[::-1])
        e1 = np.array([spl.integrate(q, k.H_MAX) for q in self.h])
        self.avail = pack.n * float(pack.u(xmax) - pack.u(pre))
        self.N = self.avail / e1[-1]                                       # charge nette en croisière (N)
        self.F, self.E = self.N * spl(self.h), self.N * e1
        s = np.linspace(pre, xmax, 4001)
        self.stroke = np.interp(self.E, pack.n * (pack.u(s) - pack.u(pre)), s)
        self.S = MU * pack.n * pack.p(self.stroke)                          # tension dans la patte
        self.r = self.F * k.B_TIB * np.sin(self.th) / self.S               # une seule came : S r d(2 theta) = F dh
        self.psi = 2 * self.th + np.arcsin(self.r / k.C_MET)
        d1 = np.gradient(self.r, self.psi)
        self.reach = np.hypot(self.r, d1)[3:-3]
        self.rho = (self.r + np.gradient(d1, self.psi))[3:-3]

    def rest_height(self, load):
        return float(np.interp(load, self.F, self.h))

    def drop(self, load):
        """Chute absorbée (m) depuis la hauteur d'équilibre sous `load`, jusqu'au fond."""
        h = self.rest_height(load)
        e = self.E[-1] - float(np.interp(-h, -self.h, self.E))
        return e / load - (h - self.h[-1])


def report(c):
    p2 = Pack(2)
    print("1. Une lame (chape d'origine), masse {:.2f} kg".format(blade_mass(p2.blade)))
    print("   contrainte  course   effort   energie |  2 lames -> charge de croisiere 1:3   4 lames")
    for sg in (400, 500, 600):
        x = p2.stroke_at(sg)
        a, b = BladeLeg(p2, x), BladeLeg(Pack(4), x)
        print("   {} MPa   {:4.0f} mm  {:5.0f} N  {:4.0f} J  |  {:3.0f} N = {:2.0f} % de 80 kg, {:2.0f} % de 95 kg     {:4.0f} N = {:3.0f} % / {:3.0f} %".format(
            sg, x, float(p2.p(x)), float(p2.u(x)), a.N, a.N / 7.848, a.N / 9.3195, b.N, b.N / 7.848, b.N / 9.3195))
    print("2. Parallele ou serie, 2 lames a 500 MPa")
    x = p2.stroke_at(500)
    g = BladeLeg(p2, x)
    f = float(p2.p(x))
    print("   parallele : {:.0f} N sur {:.0f} mm, came {:.0f} a {:.0f} mm ; serie : {:.0f} N sur {:.0f} mm, came {:.0f} a {:.0f} mm".format(
        2 * f, x, MU * 1e3 * g.r.min(), MU * 1e3 * g.r.max(), f, 2 * x, 2e3 * MU * g.r.min(), 2e3 * MU * g.r.max()))
    print("   retenu, parallele + moufle de {} : cable {:.0f} N sur {:.0f} mm, came {:.0f} a {:.0f} mm ; point de contact a {:.0f} mm maxi de l'axe, courbure mini {:.0f} mm".format(
        MU, g.S[-1], (x - PRE) / MU, g.r.min() * 1e3, g.r.max() * 1e3, g.reach.max() * 1e3, g.rho.min() * 1e3))
    c.true("came convexe et compacte (120 mm)", g.rho.min() > 0.010 and g.reach.max() < k.REACH)
    c.near("travail du cable = travail du pilote (J)", float(np.trapezoid(g.S * 2 * g.r, g.th)), g.E[-1], 1.0)
    c.near("meme came avec 4 lames (ecart de rayon, mm)", float(abs(BladeLeg(Pack(4), x).r - g.r).max() * 1e3), 0.0, 0.01)
    print("3. Comportement")
    for n in (2, 4):
        for sg in (400, 500):
            q = BladeLeg(Pack(n), p2.stroke_at(sg))
            for m in (80, 95):
                txt = []
                for lift in (0, .25, .5):
                    w = m * k.G * (1 - lift)
                    txt.append("aile {:2.0f} % : {:4.0f} mm, chute {:3.0f} mm".format(lift * 100, q.rest_height(w) * 1e3, q.drop(w) * 1e3) if w < q.F[-1] else "aile {:2.0f} % : au fond".format(lift * 100))
                print("   {} lames {} MPa, {} kg | {}".format(n, sg, m, " | ".join(txt)))
    print("4. Encombrement et centre de gravite, 2 lames")
    a, b = p2.blade.state(PRE), p2.blade.state(x)
    m = 2 * blade_mass(p2.blade)
    print("   entraxe des chapes {:.0f} -> {:.0f} mm ; fleche au-dessus de l'axe {:.0f} -> {:.0f} mm".format(a.chord, b.chord, a.sag, b.sag))
    cg = float(np.mean([q[1] for q in p2.blade.state(float(np.interp(-2 * k.H_MAX / 3, -g.h, g.stroke))).points]))
    zt = (k.leg(2 * k.H_MAX / 3)["A"][1] + k.leg(2 * k.H_MAX / 3)["K"][1]) / 2 * 1e3
    for nom, z in (("debout, ventre en haut", Z_PIN + cg), ("a plat, en ellipse", Z_PIN)):
        print("   {} : lames a {:.0f} mm / B, contre {:.0f} dans le tibia : {:.0f} mm plus bas, soit {:.0f} mm sur un ensemble de {:.0f} kg".format(nom, z, zt, zt - z, (zt - z) * m / (80 + 5 + m), 80 + 5 + m))
    print("5. Commandes en croisiere, charge nette {:.0f} N, cable {:.0f} N".format(g.N, np.interp(-2 * k.H_MAX / 3, -g.h, g.S)))
    for nom, dx in (("Z +/-10 deg", k.RHO_Z * math.radians(10)), ("arriere 15 deg", k.RHO_P * math.sin(math.radians(15))), ("avant 15 deg", -k.RHO_P * math.sin(math.radians(15)))):
        load = MU * p2.n * p2.p(np.maximum(g.stroke + MU * dx * 1e3, 0)) * g.r / (k.B_TIB * np.sin(g.th))
        i = int(np.argmax(load >= g.N))
        print("   {:<15} cable {:+.1f} mm -> {:.0f} mm ({:+.0f})".format(nom, dx * 1e3, g.h[i] * 1e3, (g.h[i] - 2 * k.H_MAX / 3) * 1e3))
    print("   couple en Z : {:.0f} N.m".format(k.RHO_Z * np.interp(-2 * k.H_MAX / 3, -g.h, g.S)))
    print("6. A verifier a l'atelier, une lame seule entre chapes : {}".format(", ".join("{} kg -> -{:.0f} mm".format(
        m, np.interp(m * k.G, p2.p(np.arange(261.0)), np.arange(261.0))) for m in (50, 80, 95))))
    return p2, g


def blade_mass(b, n=200):
    return sum(b.width(b.L * i / n) * b.thickness(b.L * i / n) for i in range(n)) * b.L / n * 2.0e-6


Z_PIN = -245.0               # ligne des chapes, au ras du socle du pied (mm / B)

Y_BL, W_BL = 92.0, 45.0      # plan des lames ; largeur maximale prise sur toute la longueur (majorant pour les collisions)
X_FIX, X_BLOCK, X_ANCHOR = 365.0, -150.0, -172.0       # traverse fixe (avant) ; moufle en position allongée ; ancrage
R_TURN = 20.0


def base_state(g, h):
    x = float(np.interp(-h, -g.h, g.stroke))
    out, chord = Pack.shape(x)
    out = np.c_[X_FIX - out[:, 0], Z_PIN + out[:, 1]]                   # bout fixe à l'avant, ventre en haut
    return x, out, X_FIX - chord, X_BLOCK + (x - PRE) / MU


def ankle(g, h):
    """Dans le plan (x, z), en mm : A, repère du tibia, piste de la came, point de contact du câble."""
    p = {q: np.array(v) * 1e3 for q, v in k.leg(h).items()}
    t = (p["K"] - p["A"]) / (k.B_TIB * 1e3)
    v = np.array([-t[1], t[0]])
    psi = 0.5 * math.pi + g.psi
    d1 = np.gradient(g.r, g.psi)
    uv = 1e3 * np.c_[g.r * np.cos(psi) - d1 * np.sin(psi), g.r * np.sin(psi) + d1 * np.cos(psi)]
    i = int(np.argmin(abs(g.h - h)))
    return p, t, v, uv, p["A"] + uv[i][0] * t + uv[i][1] * v


def cam_loop(uv, step=10):
    q = uv[3:-3:step]
    a0, a1 = math.atan2(q[-1][1], q[-1][0]), math.atan2(q[0][1], q[0][0])
    while a1 <= a0:
        a1 += 2 * math.pi
    r0, r1 = np.linalg.norm(q[-1]), np.linalg.norm(q[0])
    back = [(r0 + (r1 - r0) * u) * np.array([math.cos(a0 + (a1 - a0) * u), math.sin(a0 + (a1 - a0) * u)]) for u in np.linspace(0, 1, 22)[1:-1]]
    return np.array(list(q) + back)


def animate(g):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from PIL import Image
    # atterrissage : charge nette = charge de croisière, chute maximale absorbée, rendement 0,90 à la restitution
    m, h, v, seq = g.N / k.G, 2 * k.H_MAX / 3, -math.sqrt(2 * k.G * g.drop(g.N) * .998), []
    while h < k.H_MAX and len(seq) < 6000:
        seq.append(h)
        f = float(np.interp(h, g.h[::-1], g.F[::-1])) * (k.ETA if v > 0 else 1)
        v += (f / m - k.G) * 5e-4
        h += v * 5e-4
    hs = [2 * k.H_MAX / 3] * 4 + seq[::50] + [k.H_MAX] * 4 + list(np.linspace(k.H_MAX, 2 * k.H_MAX / 3, 10))
    fig, ax = plt.subplots(figsize=(6.0, 8.6), dpi=80)
    frames = []
    for h in hs:
        ax.clear()
        draw(ax, g, h)
        fig.tight_layout()
        fig.canvas.draw()
        frames.append(Image.fromarray(np.asarray(fig.canvas.buffer_rgba())[..., :3].copy()))
    frames[0].save(os.path.join(k.OUT_DIR, "st24_lames.gif"), save_all=True, append_images=frames[1:], duration=80, loop=0)
    plt.close(fig)
    fig, ax = plt.subplots(1, 3, figsize=(13.5, 6.6), sharey=True)
    for a, (nom, h) in zip(ax, (("Allongé", k.H_MAX), ("Croisière", 2 * k.H_MAX / 3), ("Fond", k.H_MAX / 3))):
        draw(a, g, h, nom)
    fig.tight_layout()
    fig.savefig(os.path.join(k.OUT_DIR, "st24_poses.png"), dpi=105)
    plt.close(fig)
    print("st24_lames.gif : {} images ; st24_poses.png".format(len(frames)))


def draw(a, g, h, nom=""):
    p, t, v, uv, q = ankle(g, h)
    x, out, xm, xb = base_state(g, h)
    e, um = 110.0, (p["B"] - p["A"]) / (k.C_MET * 1e3)
    blue, red, gold, ink = "#2a78d6", "#c22f2f", "#e0a020", "#1a1a19"
    a.fill([-430, 430, 430, -430], [-276, -276, -260, -260], color="#c9c8c2")
    a.fill(out[:, 0], out[:, 1], color=gold, zorder=3)
    a.plot([X_FIX, xm], [Z_PIN] * 2, "s", ms=8, color=ink, zorder=4)
    a.plot([xm, xb, X_ANCHOR], [Z_PIN - 3, Z_PIN, Z_PIN + 6], color=red, lw=1.4, zorder=4)
    a.plot([xb], [Z_PIN], "o", ms=7, color=red, zorder=5)
    a.plot([xb, -R_TURN, 0, 0], [Z_PIN, Z_PIN, Z_PIN + R_TURN, 0], color=red, lw=2, zorder=4)
    a.plot([0, 0], [-72, 0], color="#8a9099", lw=8, zorder=2)
    for u, w in (("T", "K"), ("K", "A")):
        a.plot(*zip(p[u], p[w]), color=blue, lw=6, solid_capstyle="round", zorder=3)
    a.plot(*zip(p["B"], p["A"] - e * um), color=blue, lw=6, solid_capstyle="round", zorder=3)
    a.plot(*zip(p["A"] - e * um, p["K"] - e * um), color="#6b6a66", lw=2, zorder=2)
    cam = np.array([p["A"] + c[0] * t + c[1] * v for c in cam_loop(uv)])
    a.fill(cam[:, 0], cam[:, 1], color=red, alpha=.45, zorder=4)
    a.plot(*zip(p["B"], q), color=red, lw=2, zorder=5)
    for w in p.values():
        a.plot(*w, "o", ms=7, color="#fcfcfb", mec=ink, mew=1.4, zorder=6)
    a.set_title("{}{:.0f} mm, lames comprimées de {:.0f} mm".format(nom + " : " if nom else "hauteur ", h * 1e3, x), loc="left", fontsize=10, color=ink)
    a.set_aspect("equal")
    a.set_xlim(-520, 520)
    a.set_ylim(-300, 1680)
    a.grid(color="#e4e3de", lw=.6)
    a.set_axisbelow(True)
    a.set_xlabel("arrière  -  avant (mm)")


def model(g, c, nom, h, save):
    import dw_common as dw
    Y, X3, Y3, Z3 = np.array([0, 1.0, 0]), [1, 0, 0], [0, 1, 0], [0, 0, 1]
    p2, t2, v2, uv, q2 = ankle(g, h)
    up = lambda w, y=0.0: np.array([w[0], y, w[1]], float)
    p = {a: up(w) for a, w in p2.items()}
    t, v, q = up(t2), up(v2), up(q2)
    um = (p["B"] - p["A"]) / (k.C_MET * 1e3)
    heel, fem = p["A"] - 110 * um, p["K"] - 110 * um
    x, out, xm, xb = base_state(g, h)
    with dw.sc.headless(design=None, allow_paths=[k.OUT_DIR]) as d:
        def bar(name, a, b, dia):
            w = np.array(b, float) - np.array(a, float)
            lg = float(np.linalg.norm(w))
            d.call("solid.cylinder", base=[float(i) for i in a], axis=[float(i) for i in w / lg], diameter=dia, height=lg, body_name=name, name=name + "-cyl")

        def box(name, x0, y0, z0, dx, dy, dz):
            d.call("solid.box", length=dx, width=dy, height=dz, corner=[x0, y0, z0], body_name=name, name=name + "-bte")

        def plate(name, origin, xd, yd, pts, dist):
            d.call("sketch.create", plane={"origin": [float(i) for i in origin], "x_dir": [float(i) for i in xd], "y_dir": [float(i) for i in yd]}, name=name + "-esq")
            d.call("sketch.line", points=[[float(a), float(b)] for a, b in pts], closed=True)
            d.call("sketch.finish")
            d.call("solid.extrude", sketch=name + "-esq", distance=dist, operation="new", body_name=name, name=name + "-ext")
        pin = lambda name, at, y0, y1, dia: bar(name, at + y0 * Y, at + y1 * Y, dia)
        # ---- socle, portique du pied (le renvoi et la moufle passent entre ses deux colonnes)
        box("sl-pied-socle", -430, -125, -276, 860, 250, 16)
        for s_, y in (("g", 42), ("d", -42)):
            bar("sl-pied-colonne-" + s_, (0, y, -260), (0, y, -88), 22)
        box("sl-pied-chapeau", -35, -55, -88, 70, 110, 16)
        pin("sl-pied-axe-renvoi", np.array([-R_TURN, 0, Z_PIN + R_TURN]), -30, 30, 8)
        for s_, y in (("g", 24), ("d", -30)):
            box("sl-pied-flasque-" + s_, -R_TURN - 8, y, -260, 16, 6, 45)
        bar("sl-tourillon", (0, 0, -72), (0, 0, -40), 50)
        bar("sl-tourillon-tige", (0, 0, -40), (0, 0, 0), 22)
        pin("sl-tourillon-axe", p["B"], -62, 62, 16)
        # ---- lames, traverses, câble de base
        for s_, y in (("g", Y_BL), ("d", -Y_BL)):
            plate("sl-lame-" + s_, (0, y + W_BL / 2, 0), X3, Z3, out, W_BL)
        for nm, xx in (("fixe", X_FIX), ("mobile", xm)):
            pin("sl-base-traverse-" + nm, np.array([xx, 0, Z_PIN]), *((-124, 124) if nm == "fixe" else (-115, 115)), 14)
            for s_, y in (("g", Y_BL), ("d", -Y_BL)):                     # chape : de l'axe au bout de la lame (30 mm du dos)
                e_ = out[np.argmin(np.hypot(out[:, 0] - (X_FIX if nm == "fixe" else xm), out[:, 1] - Z_PIN))]
                bar("sl-base-chape-{}-{}".format(nm, s_), (xx, y, Z_PIN), (e_[0], y, e_[1]), 16)
        for s_, y in (("g", 118), ("d", -124)):
            box("sl-pied-palier-" + s_, X_FIX - 10, y, -260, 20, 6, 28)
        pin("sl-cable-moufle", np.array([xb, 0, Z_PIN]), -5, 5, 24)
        pin("sl-cable-renvoi", np.array([-R_TURN, 0, Z_PIN + R_TURN]), -5, 5, 2 * R_TURN)
        bar("sl-cable-a", (X_ANCHOR, 0, Z_PIN + 12), (xb, 0, Z_PIN + 12), 6)
        bar("sl-cable-b", (xm, 0, Z_PIN - 12), (xb, 0, Z_PIN - 12), 6)
        bar("sl-pied-ancrage", (X_ANCHOR, -30, Z_PIN + 12), (X_ANCHOR, 30, Z_PIN + 12), 8)
        for s_, y in (("g", 30), ("d", -30)):
            bar("sl-pied-ancrage-" + s_, (X_ANCHOR, y, -260), (X_ANCHOR, y, Z_PIN + 12), 8)
        bar("sl-cable-c", (xb, 0, Z_PIN), (-R_TURN, 0, Z_PIN), 6)
        bar("sl-cable-d", (0, 0, Z_PIN + R_TURN), (0, 0, 0), 6)
        # ---- patte
        for s_, y in (("g", 46), ("d", -46)):
            bar("sl-meta-" + s_, p["B"] + y * Y, heel + y * Y, 26)
            bar("sl-femur-" + s_, p["T"] + y * Y, p["K"] + y * Y, 26)
        for s_, y in (("g", 74), ("d", -74)):
            bar("sl-bielle-" + s_, heel + y * Y, fem + y * Y, 16)
        for s_, y in (("g", 20), ("d", -20)):
            bar("sl-tibia-" + s_, p["A"] + y * Y, p["K"] + y * Y, 22)
        plate("sl-tibia-came", p["A"] + 5 * Y, t, v, cam_loop(uv) if np.dot(np.cross(t, v), Y) < 0 else cam_loop(uv)[::-1], 10)
        pin("sl-meta-axe", p["A"], -58, 58, 14)
        pin("sl-femur-axe", p["K"], -58, 58, 14)
        for s_, w in (("g", 1), ("d", -1)):
            pin("sl-meta-tenon-" + s_, heel, w * 34, w * 84, 10)
            pin("sl-femur-tenon-" + s_, fem, w * 34, w * 84, 10)
        bar("sl-meta-cable", p["B"], q, 6)
        pin("sl-tete-axe", p["T"], -62, 62, 16)
        bar("sl-tete-filin", p["T"], p["T"] + np.array([0, 0, 260.0]), 8)
        comps = ("sl-pied", "sl-tourillon", "sl-lame", "sl-base", "sl-cable", "sl-meta", "sl-tibia", "sl-femur", "sl-bielle", "sl-tete")
        for q_ in comps:
            dw.to_component(d, q_, q_, q_ in ("sl-pied", "sl-lame", "sl-base", "sl-cable"))

        def joint(name, a, b, at, z):
            o = [float(i) for i in at]
            return d.call("joint.create", type="revolute", name=name, a={"occurrence": a, "point": o, "z": z, "x": X3}, b={"occurrence": b, "point": o, "z": z, "x": X3}, flip=True)
        joint("sl-Z", "sl-pied", "sl-tourillon", (0, 0, -72), Z3)
        for nm, a, b, at in (("pointe", "tourillon", "meta", p["B"]), ("cheville", "meta", "tibia", p["A"]), ("genou", "tibia", "femur", p["K"]),
                             ("hanche", "femur", "tete", p["T"]), ("bielle-genou", "femur", "bielle", fem), ("bielle-talon", "meta", "bielle", heel)):
            r = joint("sl-" + nm, "sl-" + a, "sl-" + b, at, Y3)
        c.true("{} : boucle fermee sans conflit".format(nom), not r.get("conflicts"))
        for nm, pre, col in (("bras", ("sl-meta", "sl-femur", "sl-tibia"), "#2A78D6"), ("sol", ("sl-pied", "sl-tourillon", "sl-tete", "sl-base"), "#8A9099"),
                             ("bielle", ("sl-bielle",), "#F08020"), ("lames", ("sl-lame",), "#E0A020"), ("cable", ("sl-cable", "sl-meta-cable", "sl-tibia-came"), "#D02020")):
            d.call("appearance.assign", bodies=[b for b in dw.bodies(d) if b.startswith(pre)], color=col, name="sl-c-" + nm)

        def allowed(a, b):
            """Voulus : axes et tenons dans leurs paliers, chape sur sa lame, câble sur poulie, ancrage, came et dans l'axe creux."""
            for u, w in ((a, b), (b, a)):
                if u.endswith("-axe") or "-tenon-" in u or "axe-renvoi" in u or (u.startswith("sl-base") and w.startswith("sl-lame")):
                    return True
                if u == "sl-cable-d" and w in ("sl-pied-chapeau", "sl-tourillon", "sl-tourillon-tige", "sl-meta-cable"):
                    return True
                if u == "sl-base-traverse-fixe" and w.startswith("sl-pied-palier"):
                    return True
                if (u, w) in (("sl-cable-a", "sl-pied-ancrage"), ("sl-cable-b", "sl-base-traverse-mobile"), ("sl-meta-cable", "sl-tibia-came"), ("sl-meta-cable", "sl-tourillon-tige")):
                    return True
            return False
        r = d.call("inspect.interference", bodies=list(dw.bodies(d)), against="*", skip_within="occurrence", limit=300)
        bad = sorted({"{} / {}".format(*sorted((i["a"], i["b"]))) for i in r["interferences"] if not allowed(i["a"], i["b"])})
        c.true("{} : aucune collision".format(nom), not bad and not r.get("truncated"), "{} recouvrements voulus ecartes {}".format(len(r["interferences"]) - len(bad), "; ".join(bad)))
        for vue, cam_ in (("", {"target": [0, 0, 500], "yaw": -1.0, "pitch": 0.25, "distance": 3300}), ("_base", {"target": [0, 0, -100], "yaw": -0.8, "pitch": 0.45, "distance": 1700})):
            d.tool("screenshot", path=os.path.join(k.OUT_DIR, "st24_{}{}.png".format(nom, vue)), source="model", width=900, height=1000, camera=cam_)
        if save and not c.bad:
            d.call("file.save", path=OUT)
            print("modele : " + OUT)


def main(argv):
    c = k.Checks()
    _, g = report(c)
    if "--figures" in argv:
        animate(g)
    if "--maquette" in argv:
        for nom, h in (("allonge", k.H_MAX), ("fond", k.H_MAX / 3 + 1e-6), ("croisiere", 2 * k.H_MAX / 3)):
            model(g, c, nom, h, nom == "croisiere")
    print("st24_lames_base : {} controles, {} ecart(s) {}".format(c.n, len(c.bad), "; ".join(c.bad)))
    return 1 if c.bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
