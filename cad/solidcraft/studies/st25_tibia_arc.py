# DirtWing — étude st25 : le TIBIA EST L'ARC. Les lames d'échasse portent et font ressort (suite de st23 et st24).
# Usage : py -3.13 cad/solidcraft/studies/st25_tibia_arc.py [--optimise] [--figures] [--maquette]
#
# Demande de Steven du 2026-12-25 : l'embase de st24 gêne le passage des pieds. Soit loger les lames dans un bras
# (comme st03_swingarm_B), soit s'en servir comme structure porteuse ET ressort, avec des poulies d'arc à poulies et
# des tiges solides coulissant sur des rails pour tenir le plan de compression. C'est la seconde voie qui est étudiée.
# Principe : les 2 lames remplacent le tibia, chapes sur les axes de cheville et de genou. Une came sur le métatarse, une
# sur le fémur ; deux câbles CROISÉS, chacun d'une came à l'axe opposé, comme sur un arc. Quand la patte se ferme, les
# cames enroulent, l'arc raccourcit. Conséquences : le tibia n'a d'efforts qu'à ses deux axes, donc en compression pure ;
# deux cames identiques et deux câbles tendus imposent le même angle aux deux articulations, la bielle est supprimée.
# Tiges : deux tubes télescopiques sur la ligne des axes, un par lame ; ils tiennent le plan, pas la charge.
# CHOIX DE CLAUDE, à valider. [H] = hypothèse. Écrit dans model/theoric/ : st25_*, siege-kangourou-arc.sc.
import math
import os
import sys

import numpy as np
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..")]
import st23_siege_kangourou as k                 # noqa: E402
import st24_lames_base as s4                     # noqa: E402

OUT = os.path.join(k.OUT_DIR, "siege-kangourou-arc.sc")
H = k.H_MAX
SIGMA = 500.0                # [H] contrainte de lame au fond (MPa) ; le projet fixe 400
RHO_MIN = 0.025              # [H] rayon de courbure mini de la piste (m), cinq fois le câble de 5 mm
SOFT = 0.090                 # [H] 10 % de charge en plus = 90 mm au plus en croisière (80 dans st23 : piste trop serrée)
SPLIT = k.C_MET / k.B_TIB    # part du métatarse dans fémur + métatarse (croquis)
REACH = 0.130                # [H] encombrement de came (m)
# Profil de came : bras de levier r (proportions) à 0, 1/4, 1/2, 3/4 et 1 de la flexion ; précharge des lames (mm).
# On part de la came, l'effort en découle : imposer la loi d'effort de st23 donnait ici une came creuse près du fond.
CAM = (1.286, 0.976, 1.0, 1.25, 1.50, 19.7)       # choisie à la main près de l'optimum de --optimise (1.286, .976, 1, 1.292, 1.528, 19.7),
#                                                  dont la piste n'avait que 9 mm de rayon au fond, là où le câble tire le plus


class Bow:
    def __init__(self, pack, cam=CAM, sigma=SIGMA, n=481):
        pre, xm = cam[5], pack.stroke_at(sigma)
        self.pack, self.pre, self.xm = pack, pre, xm
        rest = pack.shape(0.0)[1] / 1e3
        b0, b1 = rest - pre / 1e3, rest - xm / 1e3
        self.D = brentq(lambda d: d * d + b0 * b0 + 2 * d * b0 * math.cos(2 * k.TH_MIN) - H * H, 0.3, 2.0)
        self.c, self.a = SPLIT * self.D, (1 - SPLIT) * self.D
        be1 = math.acos(((H / 3) ** 2 - self.D ** 2 - b1 ** 2) / (2 * self.D * b1))      # flexion au fond, lames à xm
        self.beta = np.linspace(2 * k.TH_MIN, be1, n)                      # la même au genou et à la cheville
        spl = CubicSpline(np.linspace(self.beta[0], be1, 5), cam[:5])
        shape, step = spl(self.beta), self.beta[1] - self.beta[0]
        cum = lambda q: np.concatenate(([0.0], np.cumsum((q[1:] + q[:-1]) / 2))) * step
        cosd = np.ones(n)
        for _ in range(8):                                                 # échelle : la came avale exactement xm - pre
            w = cum(shape / cosd)
            f = (xm - pre) / 1e3 / w[-1]
            r, self.b = f * shape, b0 - f * w
            self.dl = np.arcsin(np.clip(r / self.b, -.95, .95))            # obliquité du câble came -> axe opposé
            cosd = np.cos(self.dl)
        self.r, self.x = r, (rest - self.b) * 1e3
        self.h = np.sqrt(self.D ** 2 + self.b ** 2 + 2 * self.D * self.b * np.cos(self.beta))
        self.P = pack.n * pack.p(self.x)                                   # compression des lames (N)
        self.E = pack.n * (pack.u(self.x) - pack.u(pre))
        lever = self.b * np.sin(self.beta) / self.h                        # sinus de l'angle entre fémur et ligne T-B
        ax = (self.b + self.D * np.cos(self.beta)) / self.h                # part de l'effort F dans l'axe du tibia
        self.F = self.P / (self.D * lever / r * cosd + ax)                 # équilibre : P = tensions + part axiale
        self.S_k, self.S_a = self.F * self.a * lever / r, self.F * self.c * lever / r
        self.M_k, self.M_a = self.F * self.a * lever, self.F * self.c * lever
        self.N = self.at(self.F, 2 * H / 3)
        self.psi = self.beta + self.dl
        self.d1 = np.gradient(r, self.psi)
        self.reach = np.hypot(r, self.d1)[3:-3]
        self.rho = (r + np.gradient(self.d1, self.psi))[3:-3]

    def at(self, arr, h):
        return float(np.interp(-h, -self.h, arr))

    def rest_height(self, load):
        return float(np.interp(load, self.F, self.h))

    def drop(self, load):
        h = self.rest_height(load)
        return (self.E[-1] - self.at(self.E, h)) / load - (h - self.h[-1])

    def jump(self, load):
        return k.ETA * self.E[-1] / load - (H - H / 3)


def penalties(g):
    """Écarts aux règles (0 = respecté). L'effort est compté en charges de croisière N."""
    f = g.F / g.N
    slope = np.gradient(f, g.h)
    return {"effort croissant": max(0, slope.max() + 0.02), "effort au plus 3 N": max(0, f.max() - k.F_MAX), "came convexe": max(0, RHO_MIN - g.rho.min()) * 20,
            "came compacte": max(0, g.reach.max() - REACH) * 20, "rayon mini": max(0, 0.025 - g.r.min()) * 20,
            "tenue en croisiere": max(0, 0.1 / SOFT + g.at(slope, 2 * H / 3))}


def optimise():
    from scipy.optimize import differential_evolution
    pack = s4.Pack(2)

    def cost(v):
        g = Bow(pack, (v[0], v[1], 1.0, v[2], v[3], v[4]), n=161)
        return 3000 * sum(penalties(g).values()) - g.jump(g.N) - 0.5 * g.drop(g.N)
    o = differential_evolution(cost, [(.2, 2.5), (.4, 1.8), (.5, 2), (.3, 3), (5, 80)], seed=4, maxiter=90, popsize=14, tol=1e-9)
    cam = tuple(round(float(q), 3) for q in (o.x[0], o.x[1], 1.0, o.x[2], o.x[3], o.x[4]))
    g = Bow(pack, cam)
    print("CAM =", cam, {a: round(float(b), 4) for a, b in penalties(g).items()})
    print("N {:.0f} r {:.0f}-{:.0f} reach {:.0f} rho {:.0f} chute {:.3f} saut {:.3f} flexion {:.0f}-{:.0f}".format(
        g.N, g.r.min() * 1e3, g.r.max() * 1e3, g.reach.max() * 1e3, g.rho.min() * 1e3, g.drop(g.N), g.jump(g.N), *np.degrees(g.beta[[0, -1]])))
    print("F/N", (g.F[::60] / g.N).round(2), "h", g.h[::60].round(3))
    print("travail", float(-np.trapezoid(g.F, g.h)), g.E[-1])


def shifted(g, load, phi):
    """Hauteur d'équilibre quand la came de cheville est tournée de phi (rad) par le câble de commande."""
    xs = g.x                                                              # le genou garde beta(x), la cheville beta(x) - phi
    ba = g.beta - phi
    vx = g.b + g.c * np.cos(ba) + g.a * np.cos(g.beta)
    vy = g.c * np.sin(ba) + g.a * np.sin(g.beta)                          # fémur et métatarse du même côté du tibia
    h = np.hypot(vx, vy)
    return float(h[int(np.argmin(g.pack.n * g.pack.u(xs) + load * h))])


R_CMD = 0.100                # [H] rayon de la gorge de commande sur la came de cheville (m)


def report(c):
    p2 = s4.Pack(2)
    g, g4, g400 = Bow(p2), Bow(s4.Pack(4)), Bow(p2, sigma=400.0)
    hc = 2 * H / 3
    print("1. Geometrie : femur {:.0f}, metatarse {:.0f}, tibia-lames {:.0f} -> {:.0f} mm ; hauteur {:.0f} -> {:.0f} mm ; flexion {:.0f} -> {:.0f} deg".format(
        g.a * 1e3, g.c * 1e3, g.b[0] * 1e3, g.b[-1] * 1e3, g.h[0] * 1e3, g.h[-1] * 1e3, *np.degrees(g.beta[[0, -1]])))
    print("2. Cames et cables")
    for nom, v in penalties(g).items():
        c.true(nom, v < 1e-3, "{:.4f}".format(v))
    c.near("travail des lames = travail du pilote (J)", float(-np.trapezoid(g.F, g.h)), float(g.E[-1]), 1.0)
    ic = int(np.argmin(abs(g.h - hc)))
    print("   came {:.0f} a {:.0f} mm, contact a {:.0f} mm maxi, courbure mini {:.0f} mm ; cable genou {:.0f} N, cable cheville {:.0f} N ; compression des lames {:.0f} N".format(
        g.r.min() * 1e3, g.r.max() * 1e3, g.reach.max() * 1e3, g.rho.min() * 1e3, g.S_k.max(), g.S_a.max(), g.P.max()))
    print("   moment maxi : femur {:.0f} N.m, metatarse {:.0f} N.m, tibia 0 (compression pure)".format(g.M_k.max(), g.M_a.max()))
    print("3. Comportement (charge de croisiere : {:.0f} N a 500 MPa, {:.0f} a 400 MPa, {:.0f} avec 4 lames)".format(g.N, g400.N, g4.N))
    for nom, q in (("2 lames 500 MPa", g), ("2 lames 400 MPa", g400), ("4 lames 500 MPa", g4)):
        for m in (80, 95):
            t = []
            for lift in (0, .25, .5):
                w = m * k.G * (1 - lift)
                t.append("aile {:2.0f} % : {:4.0f} mm, chute {:3.0f}, saut {:4.0f}".format(lift * 100, q.rest_height(w) * 1e3, q.drop(w) * 1e3, max(0, q.jump(w)) * 1e3) if w < q.F[-1] else "aile {:2.0f} % : au fond".format(lift * 100))
            print("   {}, {} kg | {}".format(nom, m, " | ".join(t)))
    c.near("4 lames : meme came (mm)", float(abs(g4.r - g.r).max() * 1e3), 0.0, 1e-6)
    print("4. Commandes en croisiere : le cable du pied tourne la came de cheville ({:.0f} N sur {:.0f} mm)".format(g.M_a[ic] / R_CMD, R_CMD * 1e3))
    for nom, dy in (("Z +/-10 deg", k.RHO_Z * math.radians(10)), ("arriere 15 deg", k.RHO_P * math.sin(math.radians(15))), ("avant 15 deg", -k.RHO_P * math.sin(math.radians(15)))):
        print("   {:<15} {:+.1f} mm -> {:+.0f} mm".format(nom, dy * 1e3, (shifted(g, g.N, dy / R_CMD) - shifted(g, g.N, 0)) * 1e3))
    print("   couple en Z : {:.0f} N.m".format(g.M_a[ic] / R_CMD * k.RHO_Z))
    lo = min(min(q[1] for q in pose(g, h, pi)["blade"]) for h in np.linspace(H / 3, H, 25) for pi in (-15, 0, 15))
    print("5. Passage des pieds : bas des lames a {:+.0f} mm du pivot B au plus bas, donc {:.0f} mm au-dessus du dessous du pied, bascule de 15 deg comprise".format(lo, lo + 276))
    c.true("les lames restent au-dessus de l'embase", lo > -200)
    return g


# ---- géométrie dans le plan (x avant, z haut), en mm, B à l'origine
def pose(g, h, pitch=0.0):
    i = int(np.argmin(abs(g.h - h)))
    be, b = g.beta[i], g.b[i]
    g1 = math.atan2(b * math.sin(be), g.D + b * math.cos(be))
    g2, pr = be - g1, math.radians(pitch)
    rot = lambda q: np.array([q[0] * math.cos(pr) + q[1] * math.sin(pr), -q[0] * math.sin(pr) + q[1] * math.cos(pr)])
    up, t = rot((-math.sin(g1), math.cos(g1))), rot((math.sin(g2), math.cos(g2)))      # B->A (et K->T) ; A->K
    nf = rot((math.cos(g2), -math.sin(g2)))                                # côté ventre des lames : avant et bas
    p = {"B": np.zeros(2), "A": g.c * 1e3 * up}
    p["K"] = p["A"] + b * 1e3 * t
    p["T"] = p["K"] + g.a * 1e3 * up
    out, chord = g.pack.shape(float(g.x[i]))
    # came de cheville, dans le repère m = A->B : normale du câble (côté arrière) inclinée vers K
    m, mv = -up, np.array([up[1], -up[0]])
    n0 = -nf * math.cos(g.dl[i]) + t * math.sin(g.dl[i])
    rel_i = math.atan2(float(n0 @ mv), float(n0 @ m))
    rel = rel_i - (g.psi - g.psi[i])                                       # l'enroulement recule quand la patte se ferme
    d1 = -g.d1
    uv = 1e3 * np.c_[g.r * np.cos(rel) - d1 * np.sin(rel), g.r * np.sin(rel) + d1 * np.cos(rel)]
    fa = lambda q: p["A"] + q[0] * m + q[1] * mv
    fk = lambda q: p["K"] - q[0] * m - q[1] * mv
    return {"p": p, "t": t, "nf": nf, "m": m, "mv": mv, "uv": uv, "i": i, "blade": np.array([p["A"] + q[0] * t + q[1] * nf for q in out]),
            "ca": fa(uv[i]), "ck": fk(uv[i]), "fa": fa, "fk": fk, "x": float(g.x[i]), "chord": chord}


HUB = 26.0                   # [H] rayon du moyeu de came (mm)


def cam_loop(uv, step=10):
    """Contour de came : piste utile, puis dos évidé, tendu droit autour du moyeu (enveloppe convexe des deux)."""
    from scipy.spatial import ConvexHull
    hub = [(HUB * math.cos(a), HUB * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 24, endpoint=False)]
    q = np.array(list(map(tuple, uv[3:-3:step])) + hub)
    return q[ConvexHull(q).vertices]


def draw(a, g, h, nom="", pitch=0.0):
    w = pose(g, h, pitch)
    p = w["p"]
    blue, red, green, gold, ink = "#2a78d6", "#c22f2f", "#1a8a3a", "#e0a020", "#1a1a19"
    a.fill([-60, 60, 16, -16], [-276, -276, 0, 0], color="#c9c8c2")
    a.fill(w["blade"][:, 0], w["blade"][:, 1], color=gold, zorder=4)
    a.plot(*zip(p["A"], p["K"]), color="#6b6a66", lw=3, zorder=2)
    for q in ("A", "K"):
        tip = w["blade"][np.argmin(np.hypot(*(w["blade"] - p[q]).T))]
        a.plot(*zip(p[q], tip), color=ink, lw=4, zorder=3)
    for u, v in (("B", "A"), ("K", "T")):
        a.plot(*zip(p[u], p[v]), color=blue, lw=6, solid_capstyle="round", zorder=3)
    lp = cam_loop(w["uv"])
    for f, col, ct, ax_ in ((w["fa"], red, w["ca"], p["K"]), (w["fk"], green, w["ck"], p["A"])):
        q = np.array([f(v) for v in lp])
        a.fill(q[:, 0], q[:, 1], color=col, alpha=.4, zorder=5)
        a.plot(*zip(ct, ax_), color=col, lw=1.8, zorder=6)
    for q in p.values():
        a.plot(*q, "o", ms=7, color="#fcfcfb", mec=ink, mew=1.4, zorder=7)
    a.set_title("{}{:.0f} mm, lames -{:.0f} mm".format(nom + " : " if nom else "hauteur ", h * 1e3, w["x"]), loc="left", fontsize=11, color=ink)
    a.set_aspect("equal")
    a.set_xlim(-560, 640)
    a.set_ylim(-300, 1680)
    a.grid(color="#e4e3de", lw=.6)
    a.set_axisbelow(True)
    a.set_xlabel("arrière  -  avant (mm)")


def animate(g):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from PIL import Image
    m, h, v, seq = g.N / k.G, 2 * H / 3, -math.sqrt(2 * k.G * g.drop(g.N) * .998), []
    while h < H and len(seq) < 8000:
        seq.append(h)
        f = float(np.interp(h, g.h[::-1], g.F[::-1])) * (k.ETA if v > 0 else 1)
        v += (f / m - k.G) * 5e-4
        h += v * 5e-4
    print("   simulation : fond a {:.0f} mm, amorti {:.2f} s, detente {:.2f} s, vitesse finale {:.2f} m/s".format(min(seq) * 1e3, np.argmin(seq) * 5e-4, (len(seq) - np.argmin(seq)) * 5e-4, v))
    hs = [2 * H / 3] * 4 + seq[::50] + [H] * 4 + list(np.linspace(H, 2 * H / 3, 10))
    fig, ax = plt.subplots(figsize=(5.6, 8.6), dpi=80)
    fr = []
    for q in hs:
        ax.clear()
        draw(ax, g, q)
        fig.tight_layout()
        fig.canvas.draw()
        fr.append(Image.fromarray(np.asarray(fig.canvas.buffer_rgba())[..., :3].copy()))
    fr[0].save(os.path.join(k.OUT_DIR, "st25_arc.gif"), save_all=True, append_images=fr[1:], duration=80, loop=0)
    plt.close(fig)
    fig, ax = plt.subplots(1, 3, figsize=(13, 7.2), sharey=True)
    for a, (nom, q) in zip(ax, (("Allongé", H), ("Croisière", 2 * H / 3), ("Fond", H / 3))):
        draw(a, g, q, nom)
    fig.tight_layout()
    fig.savefig(os.path.join(k.OUT_DIR, "st25_poses.png"), dpi=100)
    plt.close(fig)


# ====================================== maquette SolidCraft ======================================
Y_BL, Y_FK = 44.0, 84.0      # plans des lames et des tiges ; des flasques. Au fond, les lames passent de part et d'autre du
#                              tourillon (essai à 38 avec un tourillon de 50 : collision), d'où un tourillon fin de 28


FORK_X, FORK_Z = 18.0, (-84.0, -66.0)     # [H] fourche du pied : demi-largeur, bas et haut de la semelle


def allowed_pair(a, b, extra=None):
    """Voulus : axes dans leurs paliers, tige dans son tube et dans la chape, câble sur sa came."""
    if extra and extra.allowed(a, b):
        return True
    for u, v in ((a, b), (b, a)):
        if (u.endswith("-axe") and "lame" not in v and not v.startswith("pi-")) or (u.startswith("sa-haut-tige") and v.startswith(("sa-bas-tube", "sa-bas-chape"))):
            return True
        if u.startswith("sa-haut-chape-k") and v.startswith("sa-bas-lame"):
            return True                                                    # chape boulonnée au bout de la lame (la lame dessinée ne plie pas en mouvement)
        if (u, v) in (("sa-bas-cable", "sa-femur-came"), ("sa-haut-cable", "sa-meta-came"), ("sa-haut-cable-g", "sa-meta-came-g"), ("sa-haut-cable-d", "sa-meta-came-d")):
            return True
    return False


def model(g, c, nom, h, pitch, shot, save, extra=None, out=None, tag="st25"):
    """extra (étude st26) : objet qui ajoute le levier et le pilote ; il porte alors la tête et le filin."""
    import dw_common as dw
    w = pose(g, h, pitch)
    Y, X3, Y3, Z3 = np.array([0, 1.0, 0]), [1, 0, 0], [0, 1, 0], [0, 0, 1]
    up = lambda q: np.array([q[0], 0.0, q[1]], float)
    p = {a: up(q) for a, q in w["p"].items()}
    t = up(w["t"])
    with dw.sc.headless(design=None, allow_paths=[k.OUT_DIR]) as d:
        def bar(name, a, b, dia):
            q = np.array(b, float) - np.array(a, float)
            lg = float(np.linalg.norm(q))
            d.call("solid.cylinder", base=[float(i) for i in a], axis=[float(i) for i in q / lg], diameter=dia, height=lg, body_name=name, name=name + "-cyl")
        pin = lambda name, at, y0, y1, dia: bar(name, at + y0 * Y, at + y1 * Y, dia)

        def plate(name, pts, y_mid, th):
            """Plaque d'épaisseur th centrée en y_mid ; contour donné en (x, z) monde. Plan x = X, y = Z : normale -Y."""
            d.call("sketch.create", plane={"origin": [0, float(y_mid + th / 2), 0], "x_dir": X3, "y_dir": Z3}, name=name + "-esq")
            d.call("sketch.line", points=[[float(a), float(b)] for a, b in pts], closed=True)
            d.call("sketch.finish")
            d.call("solid.extrude", sketch=name + "-esq", distance=th, operation="new", body_name=name, name=name + "-ext")
        d.call("solid.cylinder", base=[0, 0, -276], axis=Z3, diameter=120, height=16, body_name="sa-pied-socle", name="sa-pied-socle-cyl")
        bar("sa-pied-fut", (0, 0, -260), (0, 0, -90), 60)
        # Fourche (26-12) : au fond, la ligne des lames passe par B ; un axe traversant les coupait. Deux demi-axes, milieu libre.
        ax = extra.y_ax if extra else 100
        yi = 83.0 if extra else 99.0                                       # face intérieure des bras, hors plaques ou tubes
        bar("sa-tourillon", (0, 0, -90), (0, 0, FORK_Z[0]), 28)
        plate("sa-tourillon-semelle", [(-FORK_X, FORK_Z[0]), (FORK_X, FORK_Z[0]), (FORK_X, FORK_Z[1]), (-FORK_X, FORK_Z[1])], 0, 2 * yi)
        arm = [(-FORK_X, FORK_Z[0]), (FORK_X, FORK_Z[0])] + [(FORK_X * math.cos(a), FORK_X * math.sin(a)) for a in np.linspace(0, math.pi, 13)]
        for s_, sg in (("g", 1), ("d", -1)):
            plate("sa-tourillon-bras-" + s_, arm, sg * (yi + 6), 12)
            pin("sa-tourillon-{}-axe".format(s_), p["B"], sg * (71 if extra else 70), sg * (yi + 12), 16)
        for s_, y in () if extra else (("g", Y_FK), ("d", -Y_FK)):
            bar("sa-meta-" + s_, p["B"] + y * Y, p["A"] + y * Y, 26)
            bar("sa-femur-" + s_, p["K"] + y * Y, p["T"] + y * Y, 26)
        pin("sa-meta-axe", p["A"], -ax, ax, 14)
        pin("sa-femur-axe", p["K"], -ax, ax, 14)
        lp = cam_loop(w["uv"])
        if extra:                                                          # st29 : came de genou au milieu, came de cheville dédoublée
            extra.cams(bar, pin, plate, up, w, lp)
        else:
            plate("sa-meta-came", [w["fa"](q) for q in lp], -7, 9)
            plate("sa-femur-came", [w["fk"](q) for q in lp], 7, 9)
        for s_, y in (("g", Y_BL), ("d", -Y_BL)):
            plate("sa-bas-lame-" + s_, w["blade"], y, s4.W_BL)
            for q in () if extra else ("A", "K"):
                tip = w["blade"][np.argmin(np.hypot(*(w["blade"] - w["p"][q]).T))]
                bar("sa-bas-chape-{}-{}".format(q.lower(), s_), p[q] + y * Y, up(tip) + y * Y, 16)
            bar("sa-bas-tube-" + s_, p["A"] + y * Y, p["A"] + 500 * t + y * Y, 22)
            bar("sa-haut-tige-" + s_, p["K"] + y * Y, p["K"] - 500 * t + y * Y, 16)
        if not extra:
            bar("sa-bas-cable", up(w["ck"]) + 7 * Y, p["A"] + 7 * Y, 5)                  # came du genou -> axe de cheville
            bar("sa-haut-cable", up(w["ca"]) - 7 * Y, p["K"] - 7 * Y, 5)                 # came de cheville -> axe de genou
        if extra:
            extra.bodies(d, bar, pin, plate, p)
        else:
            pin("sa-tete-axe", p["T"], -100, 100, 16)
            bar("sa-tete-filin", p["T"], p["T"] + np.array([0, 0, 220.0]), 8)
        for q in ("sa-pied", "sa-tourillon", "sa-meta", "sa-bas", "sa-haut", "sa-femur") + (extra.comps if extra else ("sa-tete",)):
            dw.to_component(d, q, q, q in ("sa-pied", "sa-pont"))

        def joint(kind, name, a, b, at, z, x):
            o, z, x = [float(i) for i in at], [float(i) for i in z], [float(i) for i in x]
            return d.call("joint.create", type=kind, name=name, a={"occurrence": a, "point": o, "z": z, "x": x}, b={"occurrence": b, "point": o, "z": z, "x": x}, flip=True)
        joint("revolute", "sa-Z", "sa-pied", "sa-tourillon", (0, 0, -90), Z3, X3)
        joint("revolute", "sa-pointe", "sa-tourillon", "sa-meta", p["B"], Y3, X3)
        joint("revolute", "sa-cheville", "sa-meta", "sa-bas", p["A"], Y3, X3)
        joint("slider", "sa-tiges", "sa-bas", "sa-haut", p["K"], t, Y3)
        joint("revolute", "sa-genou", "sa-haut", "sa-femur", p["K"], Y3, X3)
        if extra:
            r = extra.joints(d, joint)
        else:
            r = joint("revolute", "sa-hanche", "sa-femur", "sa-tete", p["T"], Y3, X3)
        c.true("{} : liaisons sans conflit".format(nom), not r.get("conflicts"))
        for q, pre, col in (("bras", ("sa-meta", "sa-femur"), "#2A78D6"), ("sol", ("sa-pied", "sa-tourillon", "sa-tete", "sa-bas", "sa-haut"), "#8A9099"),
                            ("lames", ("sa-bas-lame",), "#E0A020"), ("c1", ("sa-meta-came", "sa-haut-cable"), "#D02020"), ("c2", ("sa-femur-came", "sa-bas-cable"), "#209040")):
            d.call("appearance.assign", bodies=[b for b in dw.bodies(d) if b.startswith(pre)], color=col, name="sa-c-" + q)

        def allowed(a, b):
            return allowed_pair(a, b, extra)
        r = d.call("inspect.interference", bodies=list(dw.bodies(d)), against="*", skip_within="occurrence", limit=300)
        bad = sorted({"{} / {}".format(*sorted((i["a"], i["b"]))) for i in r["interferences"] if not allowed(i["a"], i["b"])})
        c.true("{} : aucune collision".format(nom), not bad and not r.get("truncated"), "{} recouvrements voulus ecartes {}".format(len(r["interferences"]) - len(bad), "; ".join(bad)))
        if extra:
            extra.colours(d, dw)
        if shot:
            for vue, cam_ in extra.views if extra else (("", {"target": [40, 0, 620], "yaw": -1.0, "pitch": 0.2, "distance": 3100}),
                              ("_tibia", {"target": [float(q) for q in (p["A"] + p["K"]) / 2], "yaw": -0.9, "pitch": 0.25, "distance": 1500})):
                d.tool("screenshot", path=os.path.join(k.OUT_DIR, "{}_{}{}.png".format(tag, nom, vue)), source="model", width=900, height=1000, camera=cam_)
        if extra:
            extra.check(d, c, nom)
        if save and not c.bad:
            d.call("file.save", path=out or OUT)
            print("modele : " + (out or OUT))


def main(argv):
    if "--optimise" in argv:
        optimise()
        return 0
    c = k.Checks()
    g = report(c)
    if "--figures" in argv:
        animate(g)
    if "--maquette" in argv:
        for nom, h, pi, shot in (("allonge", H, 0, 1), ("mi-course", H / 2, 0, 0), ("fond", H / 3, 0, 1), ("fond-avant-15", H / 3, 15, 0), ("fond-arriere-15", H / 3, -15, 0),
                                 ("croisiere-avant-15", 2 * H / 3, 15, 0), ("croisiere-arriere-15", 2 * H / 3, -15, 0), ("croisiere", 2 * H / 3, 0, 1)):
            model(g, c, nom, h, pi, shot, nom == "croisiere")
    print("st25_tibia_arc : {} controles, {} ecart(s) {}".format(c.n, len(c.bad), "; ".join(c.bad)))
    return 1 if c.bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
