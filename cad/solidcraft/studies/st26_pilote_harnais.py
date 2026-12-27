"""DirtWing — étude st26 : pilote de 95 kg en harnais, brin sur LEVIER et RAIL EN ARC, patte à lames de st25.

Demandes de Steven (25 et 26 décembre 2026) : 2 lames, 500 MPa, 95 kg ; pilote assis dans un harnais, brin le plus
haut possible, sur un levier en avant ; levier fini par un arc de cercle ; posture des photos model/kitewing.
Le noyau (statique, mannequin, jeux) est dans st26_core.py. [H] = hypothèse de Claude à faire valider.

    python st26_pilote_harnais.py [--figures] [--maquette [pose]]
"""
import math
import os
import sys

import numpy as np

import st26_core as s
import st27_kitewing as kw
import st28_plaques as pq
import st29_vrillage as vr

k, t = s.t.k, s.t
OUT = os.path.join(k.OUT_DIR, "siege-kangourou-pilote.sc")
# levier (f, u), hanches en croisière, tronc, pieds, part au brin, came r0 r1 r3 r4, traction de l'aile (optimisation du 26-12)
# le 26-12 au soir, pour les plaques de st28 : tronc +4 deg, pieds -50 mm, hanches -8 mm, traction de l’aile +0,033 ; mécanisme inchangé
V = (-728.5395, 691.9827, 881.3609, 26.044, 75.9882, 0.8596, 0.7104, 0.6686, 1.3611, 1.5406, 0.2086)
# posture : nom, hauteur des hanches (None = propre à la posture), gîte de l'aile (deg)
POSES = (("debout", None, 0), ("croisiere", None, 0), ("mi-course", 660.0, 0), ("accroupi", s.SQUAT, 0), ("gite-gauche", None, 30), ("gite-droite", None, -30))
PARTS = ("cuisse", "jambe", "bras", "avbras")


def index(d, nom, hip):
    return (max(2, d.index(s.STAND)) if nom == "debout" else d.ie) if hip is None else d.index(hip)


def full(d, i, roll=0.0):
    """Pose complète avec l'aile, mains sur ses barres : (q, p, cg, crochet, jeu, aile, extension des bras)."""
    q, p, cg, h, _, _ = d.at(i)
    w = kw.Wing(d, q, roll)
    ext = w.arms(p)
    return q, p, cg, h, d.pair.clearance(q, p)[0], w, ext


def swing(d, i, dx):
    """Le pilote se penche : le crochet s'écarte de dx (mm). Rend (rappel N sur rail, rappel N si le brin était tenu au chariot)."""
    return [d.share * s.W * dx / ln for ln in (d.L, d.L - d.arc.rho)]


def report(c):
    d = s.Design(t.s4.Pack(2), V, n=481)
    g, r = d.g, d.rig
    lim = {q: v for q, v in d.bad.items() if v > 0.01}
    c.true("contraintes de conception (came, effort croissant, 3 x le poids, cables, croisiere)", not lim, str(lim))
    c.true("cames : contour et courbure", g.reach.max() <= t.REACH and g.rho.min() >= t.RHO_MIN, "encombrement {:.0f} mm, courbure {:.0f} mm".format(g.reach.max() * 1e3, g.rho.min() * 1e3))
    # équilibre des forces en P et du pilote autour des pieds
    q, p, cg, h, gap, _ = d.at(d.ie)
    e = np.array([math.sin(d.als), math.cos(d.als)])
    res = d.share * e - np.array([d.pull, s.LIFT])
    c.near("brin + aile : resultante dirigee vers le pied B (deg)", math.degrees(math.atan2(*res)), math.degrees(d.al), .1)
    c.near("croisiere : la patte rend cette resultante (N)", r.F[d.ie], np.hypot(*res) * s.W, 8)
    m = d.share * ((h[0] - d.xf) * e[1] - (h[1] - s.DECK) * e[0]) - (cg[0] - d.xf)
    c.near("pilote en equilibre sur ses pieds (N.m)", m * s.W / 1e3, 0, 5)
    rx, rz = -d.share * e[0], 1 - d.share * e[1]
    c.true("les pieds appuient (part du poids)", rz > 0.05, "{:.2f} vertical, {:.2f} horizontal : cale-pieds indispensables".format(rz, rx))
    c.true("croisiere : les pieds touchent le pont", d.leg(d.ie) <= .98, "jambe tendue a {:.0%}".format(d.leg(d.ie)))
    # énergie : tensions des câbles et part axiale du tibia contre la loi des lames
    axial = np.array([(lambda w: r.F[i] * float((w["P"] / np.linalg.norm(w["P"])) @ w["tib"]))(r.pose(i, d.al)) for i in range(0, 481, 20)])
    P = (r.S_k + r.S_a)[::20] * np.cos(g.dl[::20]) + axial
    dev = abs(P / g.P[::20] - 1)[1:-1].max()
    c.true("lames : cables + part axiale = compression (statique contre energie)", dev < .02, "ecart maxi {:.2%}".format(dev))
    e_ = 6
    c.true("deux cables toujours tendus", min(r.S_a[e_:-e_].min(), r.S_k[e_:-e_].min()) >= 90, "cheville {:.0f} a {:.0f} N, genou {:.0f} a {:.0f} N".format(
        r.S_a[e_:-e_].min(), r.S_a[e_:-e_].max(), r.S_k[e_:-e_].min(), r.S_k[e_:-e_].max()))
    d.pair, gaps = pq.report(d)
    m_ = min(gaps)
    c.true("jeu pilote / structure, bourrelets compris, {} positions".format(len(gaps)), m_[0] >= pq.GAP, "mini {:.0f} mm ({})".format(*m_))
    i0, i1 = d.pair.lo, d.pair.hi
    tb = {r[0]: r for r in d.pair.table()}[int(pq.THICK)]
    c.true("plaques de {:.0f} mm : flexion, axes, poussee laterale".format(pq.THICK), max(tb[1:5]) <= pq.SIG_ADM and tb[5] <= 30, "{:.0f} MPa au plus (admis {:.0f}), fleche laterale {:.0f} mm, {:.1f} kg".format(max(tb[1:5]), pq.SIG_ADM, tb[5], tb[7]))
    beak = d.pair.met.d[d.pair.met.d[:, 0].argmin()]
    c.true("bourrelet present sur le bec de cheville, cote bassin", np.linalg.norm(d.pair.met.edge() - beak[:2], axis=1).min() <= beak[2] + pq.PAD_OUT and d.pair.met.edge()[:, 0].min() < beak[0] - beak[2] - pq.PAD_OUT + 2)
    c.true("plaques du femur et du metatarse, meme plan, ne se croisent pas", d.pair.apart() > 20, "{:.0f} mm".format(d.pair.apart()))
    # sans aile
    j, ab = d.absorbed(i1)
    al0 = d.share                                                         # sans aile : brin et patte alignés
    j0 = int(np.argmin(abs(d.fw - al0)))
    ab0 = (g.E[i1] - g.E[j0]) / (al0 * s.W) * 1e3 - (r.hp[j0] - r.hp[i1])
    nw = d.no_wing(9)
    lost = None
    if nw is not None:                                                     # même calcul, avec les plaques et leurs bourrelets
        keep, d.al, d.als = (d.al, d.als), d.al_free, d.al_free
        lost = min(d.pair.clearance(*d.at(i)[:2]) for i, _ in nw)
        d.al, d.als = keep
    lever = max(r.F[i] * abs(s_["T"] @ np.array([s_["P"][1], -s_["P"][0]])) / np.linalg.norm(s_["P"]) / 1e3 for i, s_ in ((i, r.pose(i, d.al)) for i in range(i0, i1, 10)))
    arc, tr = q["arc"], q["trolley"]
    print("   croisiere : hanches a {:.0f} mm du pont, brin {:.0f} deg vers l'avant, patte {:.1f} deg, tronc {:.0f} deg, brin porte {:.0f} N, patte {:.0f} N".format(
        d.hh, math.degrees(d.als), math.degrees(d.al), V[3], d.share * s.W, r.F[d.ie]))
    print("   rail : rayon {:.0f}, longueur {:.0f}, chariot a {:.0f} mm du pont, centre a {:.0f} ; brin reel {:.0f}, equivalent {:.0f} mm".format(
        d.arc.rho, d.arc.rho * (d.arc.hi - d.arc.lo), tr[1] - s.DECK, q["P"][1] - s.DECK, d.L - d.arc.rho, d.L))
    print("   pilote qui se penche de 100 mm : rappel {:.0f} N sur rail, {:.0f} N avec le brin fixe au chariot".format(*swing(d, d.ie, 100)))
    print("   chute absorbee jusqu'a l'accroupi : {:.0f} mm avec aile ; sans aile : hanches a {:.0f} mm, {:.0f} mm absorbes".format(ab, d.hip(j0), ab0))
    print("   course des hanches {:.0f} -> {:.0f} mm ; effort {:.0f} -> {:.0f} N ; moment a la racine du levier {:.0f} N.m".format(d.hip(i0), d.hip(i1), r.F[i0], r.F[i1], lever))
    print("   LIMITE CONNUE, aile lachee d'un coup : {}".format("pas d'equilibre pieds en place, le pilote bascule" if lost is None else "jeu mini {:.0f} mm, contre : {}".format(*lost)))
    vr.check(d, c)
    for nom, hip, roll in POSES:
        w = full(d, index(d, nom, hip), roll)
        c.true("{} : mains sur l'aile, bras pas tendus a fond, jeu garde".format(nom), max(w[6].values()) < .97 and w[4] >= 10, "extension {:.0%} et {:.0%}, jeu {:.0f} mm".format(w[6]["l"], w[6]["r"], w[4]))
    c.near("aile : surface (m2)", w[5].area, 4.0, .05)
    c.true("sans aile, le pilote est encore porte au-dessus de l'accroupi", d.hip(j0) > s.SQUAT, "{:.0f} mm".format(d.hip(j0)))
    return d


# ====================================== planches ======================================
def draw(ax, d, i, nom=""):
    q, p, cg, h, gap, w, _ = full(d, i)
    a, b, r = s.pilot_caps(p)
    from matplotlib.patches import Polygon
    for u, v, rr in zip(a, b, r):                                          # silhouette du pilote, échelle vraie
        l = np.array([v[0] - u[0], v[2] - u[2]])
        n = np.linalg.norm(l)
        th = math.atan2(l[1], l[0]) if n > 1e-6 else 0
        hf = np.linspace(-math.pi / 2, math.pi / 2, 12)
        pts = [(v[0] + rr * math.cos(th + x), v[2] + rr * math.sin(th + x)) for x in hf] + [(u[0] - rr * math.cos(th + x), u[2] - rr * math.sin(th + x)) for x in hf]
        ax.add_patch(Polygon(pts, fc="#F0C9A8", ec="none", zorder=1))
    ln = lambda pts, **kw: ax.plot(*np.array(pts).T, solid_capstyle="round", **kw)
    for pl in (d.pair.fem, d.pair.met):
        ax.add_patch(Polygon(pl.back(q, pl.out), fc="#2A78D6", ec="#174A8B", alpha=.75, zorder=3))
        ax.add_patch(Polygon(pl.back(q, pl.edge()), fc="#222222", ec="none", zorder=4))
        for hole in pl.holes:
            ax.add_patch(Polygon(pl.back(q, hole), fc="white", ec="#174A8B", zorder=3))
    ln(q["arc"], color="#174A8B", lw=5, zorder=4)
    ln([q["A"], q["K"]], color="#8A9099", lw=3, zorder=3)
    ln(q["blade"], color="#E0A020", lw=5, zorder=4)
    for ring, col in zip(q["cams"], ("#D02020", "#209040")):
        ax.add_patch(Polygon(ring, fc="none", ec=col, lw=1.6, zorder=5))
    ln([q["trolley"], h], color="#222222", lw=1.8, zorder=5)
    ax.plot(*q["trolley"], "o", color="#222222", ms=6, zorder=6)
    xz = lambda *v: [(u[0], u[2]) for u in v]
    hf = w.half["g"]
    ax.add_patch(Polygon(xz(*hf["le"], *hf["te"][::-1]), fc="#7FB2E5", ec="#174A8B", alpha=.55, zorder=2))
    ln(xz(w.foot, w.J), color="#222222", lw=2, zorder=5)
    for u in (w.boom, w.bow, hf["leg"]):
        ln(xz(*u), color="#174A8B", lw=2, zorder=5)
    ln(xz(*hf["bar"]), color="#174A8B", lw=2.5, zorder=6)
    for u in hf["struts"]:
        ln(xz(*u), color="#174A8B", lw=1.5, zorder=5)
    ax.axhline(s.DECK, color="#666666", lw=1)
    ax.set(xlim=(-1000, 1000), ylim=(-330, 2600), aspect="equal", xticks=[], yticks=[])
    ax.set_title("{}\nhanches {:.0f} mm, patte {:.0f} N, jeu {:.0f} mm".format(nom, d.hip(i), d.rig.F[i], gap) if nom else "avant : vers la droite", fontsize=10)


def figures(d):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from PIL import Image
    fig, ax = plt.subplots(1, 4, figsize=(17, 7.2), sharey=True)
    for a, (nom, hip, _) in zip(ax, POSES):
        draw(a, d, index(d, nom, hip), nom.capitalize())
    fig.tight_layout()
    fig.savefig(os.path.join(k.OUT_DIR, "st26_poses.png"), dpi=95)
    plt.close(fig)
    g, r, f = d.g, d.rig, d.load                                          # réception depuis 80 % de la chute admissible, puis détente
    i1 = d.index(s.SQUAT)
    lo, top = r.hp[i1], r.hp[max(2, d.index(s.STAND))]
    _, ab = d.absorbed(i1)
    m, x, v, seq = f * s.W / k.G, r.hp[d.ie] / 1e3, -math.sqrt(2 * k.G * .8 * ab / 1e3), []
    while x * 1e3 < top and len(seq) < 8000:
        seq.append(x * 1e3)
        a = float(np.interp(-x * 1e3, -r.hp, r.F)) * (k.ETA if v > 0 else 1)
        v += (a / m - k.G) * 5e-4
        x += v * 5e-4
    print("   reception a 80 % : hanches au plus bas {:.0f} mm, amorti {:.2f} s, detente {:.2f} s, vitesse en haut {:.2f} m/s".format(d.hip(int(np.argmin(abs(r.hp - min(seq))))), np.argmin(seq) * 5e-4, (len(seq) - np.argmin(seq)) * 5e-4, v))
    hs = [r.hp[d.ie]] * 4 + seq[::50] + [top] * 4 + list(np.linspace(top, r.hp[d.ie], 8))
    fig, a = plt.subplots(figsize=(5.2, 7.4), dpi=80)
    fr = []
    for q in hs:
        a.clear()
        draw(a, d, int(np.argmin(abs(r.hp - q))))
        fig.tight_layout()
        fig.canvas.draw()
        fr.append(Image.fromarray(np.asarray(fig.canvas.buffer_rgba())[..., :3].copy()))
    fr[0].save(os.path.join(k.OUT_DIR, "st26_pilote.gif"), save_all=True, append_images=fr[1:], duration=80, loop=0)
    plt.close(fig)


# ====================================== maquette SolidCraft ======================================
class Extra:
    """Levier, rail, chariot, brin, pont et mannequin ajoutés au modèle de st25."""
    comps = ("sa-pont", "sa-brin", "sa-cardan", "sa-aile", "pi-tronc") + tuple("pi-{}-{}".format(q, x) for x in "gd" for q in PARTS + ("pied",))
    views = (("", {"target": [0, 0, 1000], "yaw": -1.0, "pitch": 0.15, "distance": 6200}), ("_face", {"target": [0, 0, 1000], "yaw": 0.05, "pitch": 0.12, "distance": 6200}),
             ("_profil", {"target": [0, 0, 1000], "yaw": -1.5708, "pitch": 0.0, "distance": 6200}),
             ("_plaques", {"target": [150, 0, 750], "yaw": -0.75, "pitch": 0.12, "distance": 3000}))

    def __init__(self, d, i, roll):
        self.q, self.p, self.cg, self.h, self.gap, self.w, _ = full(d, i, roll)
        self.d, self.i, self.roll = d, i, roll
        self.y_ax = pq.Y_IN + d.pair.t + 12                                # bouts des axes
        self.be = np.degrees(d.g.beta)
        self.top, self.low = max(2, d.index(s.STAND)), d.index(s.SQUAT)     # course utile : debout -> accroupi

    def bodies(self, sc, bar, pin, plate, p):
        q, m = self.q, self.p
        v3 = lambda a, y=0.0: np.array([a[0], y, a[1]], float)

        def ball(name, at, dia):
            sc.call("solid.sphere", name=name + "-sph", body_name=name, center=[float(x) for x in at], diameter=dia, operation="new")
        plate("sa-pont-dalle", [(-550, s.DECK - 20), (550, s.DECK - 20), (550, s.DECK), (-550, s.DECK)], 0, 900)
        pair = self.d.pair
        for lev, pl in (("sa-femur", pair.fem), ("sa-meta", pair.met)):
            for x, y in (("g", 1), ("d", -1)):
                n = "{}-plaque-{}".format(lev, x)
                plate(n, pl.back(q, pl.out[:-1]), y * (pq.Y_IN + pair.t / 2), pair.t)
                for j, hole in enumerate(pl.holes):
                    y1 = y * (pq.Y_IN + pair.t / 2) + pair.t
                    sc.call("sketch.create", plane={"origin": [0, float(y1), 0], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]}, name="{}-jour{}-esq".format(n, j))
                    sc.call("sketch.line", points=[[float(a), float(b)] for a, b in pl.back(q, hole[:-1])], closed=True)
                    sc.call("sketch.finish")
                    sc.call("solid.extrude", sketch="{}-jour{}-esq".format(n, j), distance=2 * pair.t, operation="cut", targets=[n], name="{}-jour{}".format(n, j))
                plate("{}-bourrelet-{}".format(lev, x), pl.back(q, pl.edge()), y * (pq.Y_IN + pq.PAD / 2), pq.PAD)
            for j, (_, at, _) in enumerate(pl.spacers):
                pin("{}-entretoise-{}".format(lev, j), v3(pl.back(q, at)), -pq.Y_IN, pq.Y_IN, pq.D_SP)
        ends = [pair.fem.back(q, e) for e in pair.ends]
        for j, e in enumerate(ends):
            pin("sa-femur-rail-axe{}".format(j), v3(e), -pq.Y_IN - pair.t, pq.Y_IN + pair.t, 14)
        a0, a1 = (math.atan2(*(e - q["P"])) for e in ends)
        a1 = a0 + math.remainder(a1 - a0, 2 * math.pi)
        g = math.copysign(12 / self.d.arc.rho, a1 - a0)
        rad = np.array([[math.sin(v), math.cos(v)] for v in np.linspace(a0 - g, a1 + g, 13)])
        w = q["P"] + self.d.arc.rho * rad
        plate("sa-femur-rail", list(w - 12 * rad) + list((w + 12 * rad)[::-1]), 0, 30)
        pin("sa-brin-chariot", v3(q["trolley"]), -40, 40, 24)
        up = self.w.J - self.w.foot
        for x, y in (("g", 32.0), ("d", -32.0)):                          # chape de l'aile, de part et d'autre du rail
            bar("sa-brin-chape-" + x, v3(q["trolley"], y), v3(q["trolley"], y) + .72 * up, 12)
        pin("sa-brin-rotule", self.w.foot + .72 * up, -38, 38, 16)
        bar("sa-brin-tete", self.w.foot + .72 * up, self.w.J, 16)
        ball("sa-cardan-bille", self.w.J, 24)
        self.w.bodies(sc, bar)
        bar("sa-brin-corde", v3(q["trolley"]), v3(self.h), 8)
        e = np.array([0, 1.0, 0])
        bar("pi-tronc-bassin", m["hip"] - 85 * e, m["hip"] + 85 * e, 200)
        bar("pi-tronc-dos", m["hip"] + .15 * (m["chest"] - m["hip"]), m["chest"], 260)
        bar("pi-tronc-epaules", m["shr"], m["shl"], 110)
        self.law(sc)
        ball("pi-tronc-tete", m["head"], 220)
        bar("pi-tronc-boucle", m["hip"] + .3 * (m["chest"] - m["hip"]), v3(self.h), 30)
        for x, z in (("g", "l"), ("d", "r")):
            for nm, a, b, dia in (("cuisse", "hip", "kn", 160), ("jambe", "kn", "ank", 110), ("bras", "sh", "el", 90), ("avbras", "el", "ha", 70)):
                bar("pi-{}-{}-os".format(nm, x), m[a + z], m[b + z], dia)
            ball("pi-jambe-{}-genou".format(x), m["kn" + z], 120)
            lift = m["ank" + z][2] - s.Z["ankle"] + 45
            bar("pi-pied-{}-os".format(x), (m["ank" + z][0] - 80, m["ank" + z][1], lift), (m["ank" + z][0] + 210, m["ank" + z][1], lift), 90)

    def cams(self, bar, pin, plate, up, w, lp):
        """Cames recentrées (st29) et chapes communes aux deux lames."""
        Y = np.array([0, 1.0, 0])
        plate("sa-femur-came", [w["fk"](v) for v in lp], vr.Y_KNEE, vr.CAM_T)
        bar("sa-bas-cable", up(w["ck"]) + vr.Y_KNEE * Y, up(w["p"]["A"]) + vr.Y_KNEE * Y, 5)
        for x, y in (("g", vr.Y_ANK), ("d", -vr.Y_ANK)):
            plate("sa-meta-came-" + x, [w["fa"](v) for v in lp], y, vr.CAM_T)
            bar("sa-haut-cable-" + x, up(w["ca"]) + y * Y, up(w["p"]["K"]) + y * Y, 5)
        for yk in self.d.yokes:
            n = {"A": "sa-bas-chape-a", "K": "sa-haut-chape-k"}[yk.end]     # chaque chape suit son articulation quand les tiges coulissent
            for x, y in (("g", 1), ("d", -1)):
                plate("{}-{}".format(n, x), yk.cheek(self.q), y * sum(vr.CHEEK) / 2, vr.CHEEK[1] - vr.CHEEK[0])
            pin(n + "-traverse", up(yk.back(self.q, yk.bar)), -vr.Y_BAR_OUT, vr.Y_BAR_OUT, vr.D_BAR)

    def law(self, sc):
        """Came virtuelle (esquisse dans sa-meta) : lieu du genou vu du métatarse, soit la longueur du tibia selon l'angle de cheville.
        C'est ce que les cames et les câbles imposent ; sans elle, les tiges coulissent librement à la souris."""
        g, q, be = self.d.g, self.q, self.be
        a0, c = math.atan2(*q["tib"]), be[self.i]
        at = lambda b, ln: q["A"] + ln * np.array([math.sin(a0 + math.radians(b - c)), math.cos(a0 + math.radians(b - c))])
        pts = [at(b, 1e3 * np.interp(b, be, g.b)) for b in np.arange(be[0], be[-1], 1.0)]
        u = np.linspace(0, 1, 120)[:-1]                                    # retour quelconque, jamais parcouru
        pts += [at(be[-1] + v * (360 - be[-1] + be[0]), 1e3 * (g.b[-1] + (g.b[0] - g.b[-1]) * (1 - math.cos(math.pi * v)) / 2)) for v in u]
        sc.call("sketch.create", plane={"origin": [0, 0, 0], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]}, name="sa-meta-loi")
        sc.call("sketch.line", points=[[float(a), float(b)] for a, b in pts], closed=True)
        sc.call("sketch.finish")

    def couple(self, sc):
        """Un seul degré de liberté pour flexion / détente, et des limites partout (deg, mm, comptés depuis la pose enregistrée)."""
        d, be, i = self.d, self.be, self.i
        lim = lambda j, a, b, n=0: sc.call("joint.limits", joint=j, index=n, min=float(min(a, 0)), max=float(max(b, 0)))
        sc.call("joint.cam", a="sa-cheville", b="sa-tiges", profile={"sketch": "sa-meta-loi"}, tip={"occurrence": "sa-haut:1", "point": [float(self.q["K"][0]), 0.0, float(self.q["K"][1])]})
        sc.call("joint.motion_link", a="sa-cheville", b="sa-genou", ratio=-1.0)      # fémur parallèle au métatarse
        lim("sa-cheville", be[self.top] - be[i], be[self.low] - be[i])
        tilt = [self.meta(j) - self.meta(i) for j in range(self.top, self.low, 6)]
        lim("sa-pointe", min(tilt) - 15, max(tilt) + 15)
        lim("sa-Z", -10, 10)
        cur = d.arc._rel(i)
        lim("sa-rail", math.degrees(d.arc.lo - cur), math.degrees(d.arc.hi - cur))

    def meta(self, j):
        """Pente du métatarse (deg, vers l'avant) pour l'indice j."""
        return math.degrees(math.atan2(*self.d.rig.pose(j, self.d.al)["A"]))

    def path(self, j):
        """Valeurs des liaisons pour l'indice j de l'étude : cheville, pointe, rail (deg, depuis la pose enregistrée)."""
        d = self.d
        return {"sa-cheville": self.be[j] - self.be[self.i], "sa-pointe": self.meta(j) - self.meta(self.i), "sa-rail": math.degrees(d.arc._rel(j) - d.arc._rel(self.i))}

    def check(self, sc, c, nom):
        """Étude de mouvement flexion / détente, comparée à l'étude ; laisse le modèle dans sa pose."""
        seq = list(np.linspace(self.i, self.low, 13).astype(int)) + list(np.linspace(self.low, self.top, 17).astype(int))[1:] + list(np.linspace(self.top, self.i, 5).astype(int))[1:]
        keys = {n: [[a, float(self.path(j).get(n, 0))] for a, j in enumerate(seq)] for n in ("sa-cheville", "sa-pointe", "sa-rail", "sa-Z", "sa-aile-tangage", "sa-aile-gite")}
        sc.call("motion.study", name="flexion-detente", steps=len(seq) - 1, keys=[{"joint": n, "points": v} for n, v in keys.items()])

        back = sc.call("edit.checkpoint")["checkpoint"]

        def where(occ, at):
            w = np.array(sc.call("occurrence.properties", occurrence=occ + ":1")["placement"]["world"]["matrix"], float)
            return (w[:3, :3] @ np.array([at[0], 0, at[1]], float) + w[:3, 3])[[0, 2]]
        worst, tie = 0.0, 0.0
        for a in (12, 28, len(seq) - 1):
            sc.call("motion.play", study="flexion-detente", step=a)
            want = self.d.rig.pose(seq[a], self.d.al)
            for occ, key in (("sa-haut", "K"), ("sa-femur", "T"), ("sa-femur", "P")):
                worst = max(worst, float(np.linalg.norm(where(occ, self.q[key]) - want[key])))
            tie = max(tie, float(np.linalg.norm(where("sa-haut", self.q["K"]) - where("sa-femur", self.q["K"]))))
        c.true("{} : flexion / detente du modele = etude (accroupi, debout, retour)".format(nom), worst < 0.5 and tie < 0.01, "ecart maxi {:.3f} mm, genou {:.4f} mm".format(worst, tie))
        for v, j in ((-90, self.top), (150, self.low)):                     # butées : on pousse bien au-delà
            sc.call("joint.drive", joint="sa-cheville", value=v)
            got = [q["values"][0]["value"] for q in sc.call("joint.list")["joints"] if q["name"] == "sa-cheville"][0]
            c.near("{} : butee {} (deg)".format(nom, "de detente" if v < 0 else "de flexion"), got, self.be[j] - self.be[self.i], .05)
        sc.call("edit.restore_checkpoint", checkpoint=back)
        c.true("{} : retour a la pose enregistree".format(nom), max(float(np.linalg.norm(where(o, (0, 0)))) for o in ("sa-aile", "pi-tronc", "pi-pied-g", "pi-pied-d")) < 0.01)

    def joints(self, sc, joint):
        q, m = self.q, self.p
        Y, X = (0, 1, 0), (1, 0, 0)
        v3 = lambda a: (a[0], 0.0, a[1])
        r = [joint("revolute", "sa-rail", "sa-femur", "sa-brin", v3(q["P"]), Y, X)]      # rouler dans l'arc = tourner autour de son centre
        r.append(joint("ball", "pi-crochet", "sa-brin", "pi-tronc", v3(self.h), (0, 0, 1), X))
        sc.call("joint.limits", joint="pi-crochet", index=1, min=-25.0, max=25.0)      # inclinaison du tronc, dans toutes les directions
        f = lambda a: tuple(float(x) for x in a)                             # cardan : tangage, puis gîte autour de la corde
        r.append(joint("revolute", "sa-aile-tangage", "sa-brin", "sa-cardan", self.w.J, Y, X))
        r.append(joint("revolute", "sa-aile-gite", "sa-cardan", "sa-aile", self.w.J, f(self.w.a), Y))
        sc.call("joint.limits", joint="sa-aile-tangage", min=-15.0, max=15.0)
        sc.call("joint.limits", joint="sa-aile-gite", min=-30.0 - self.roll, max=30.0 - self.roll)
        for x, z in (("g", "l"), ("d", "r")):
            for nm, a, b, at in (("hanche", "pi-tronc", "pi-cuisse-", "hip"), ("epaule", "pi-tronc", "pi-bras-", "sh")):
                r.append(joint("ball", "pi-{}-{}".format(nm, x), a, b + x, m[at + z], Y, X))
            for nm, a, b, at, o0, o1 in (("genou", "pi-cuisse-", "pi-jambe-", "kn", "hip", "ank"), ("coude", "pi-bras-", "pi-avbras-", "el", "sh", "ha")):
                u, v = m[at + z] - m[o0 + z], m[o1 + z] - m[at + z]
                n = np.cross(u, v)
                r.append(joint("revolute", "pi-{}-{}".format(nm, x), a + x, b + x, m[at + z], n / np.linalg.norm(n), u / np.linalg.norm(u)))
                flex = math.degrees(math.acos(float(u @ v) / np.linalg.norm(u) / np.linalg.norm(v)))
                sc.call("joint.limits", joint="pi-{}-{}".format(nm, x), min=-flex, max=150.0 - flex)      # ni hyperextension, ni au-delà de 150 deg
            lift = m["ank" + z][2] - s.DECK - s.Z["ankle"]
            r.append(joint("slider", "pi-appui-" + x, "sa-pont", "pi-pied-" + x, m["ank" + z], (0, 0, 1), X))      # le pied peut quitter le pont vers le haut
            sc.call("joint.limits", joint="pi-appui-" + x, min=float(-lift), max=float(150 - lift))
            r.append(joint("ball", "pi-cheville-" + x, "pi-jambe-" + x, "pi-pied-" + x, m["ank" + z], Y, X))
            r.append(joint("ball", "pi-main-" + x, "pi-avbras-" + x, "sa-aile", m["ha" + z], Y, X))
        self.couple(sc)
        return {"conflicts": [y for w in r for y in w.get("conflicts") or []]}

    def allowed(self, a, b):
        """Voulus : segments voisins du corps, chariot dans son rail, crochet sur le harnais. Jamais pilote contre mécanisme."""
        if a.startswith("pi-") and b.startswith("pi-"):
            return True
        x = {a, b}
        if "sa-cardan-bille" in x and x & {"sa-brin-tete", "sa-aile-bome-0", "sa-aile-bome-1"}:
            return True
        if ("sa-brin-tete" in x and any(v.startswith("sa-aile-bome") for v in x)) or any({"pi-avbras-{}-os".format(z), "sa-aile-barre-" + z} == x for z in "gd"):
            return True                                                    # rotule de l'aile ; mains sur les barres
        return x == {"sa-femur-rail", "sa-brin-chariot"} or x == {"sa-femur-rail", "sa-brin-corde"} or (x & {"sa-brin-corde"} and any(v.startswith("pi-tronc") for v in x))

    def colours(self, sc, dw):
        sc.call("browser.visibility", items=["sa-meta-loi"], visible=False)      # esquisse de calcul, inutile à l'écran
        b = list(dw.bodies(sc))
        for n, pre, col in (("plq", ("sa-femur-plaque", "sa-meta-plaque"), "#5FA8A0"), ("bour", ("sa-femur-bourrelet", "sa-meta-bourrelet"), "#30343A"), ("entr", ("sa-femur-entretoise",), "#B8BEC4"), ("pi", "pi-", "#E8A878"), ("pont", "sa-pont", "#C8CCD0"), ("brin", "sa-brin", "#222222"), ("toile", "sa-aile-toile", "#7FB2E5"), ("tubes", ("sa-aile-a", "sa-aile-b", "sa-aile-c", "sa-aile-j", "sa-aile-l", "sa-aile-q", "sa-aile-tube"), "#174A8B")):
            sc.call("appearance.assign", bodies=[x for x in b if x.startswith(pre)], color=col, name="sa-c-" + n)


def main(argv):
    c = k.Checks()
    d = report(c)
    if "--figures" in argv:
        figures(d)
    if "--maquette" in argv:
        only = argv[argv.index("--maquette") + 1:][:1]
        for nom, hip, roll in POSES:
            if only and nom != only[0]:
                continue
            i = index(d, nom, hip)
            x = Extra(d, i, roll)
            t.model(d.g, c, nom, float(d.g.h[i]), x.q["tilt"], True, True, extra=x, out=OUT if nom == "croisiere" else OUT.replace(".sc", "-{}.sc".format(nom)), tag="st26")
    print("st26_pilote_harnais : {} controles, {} ecart(s) {}".format(c.n, len(c.bad), "; ".join(c.bad)))
    return 1 if c.bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
