# DirtWing — étude st31 : PIED DE MAT CONTRAINT PAR LE CÂBLE, patte redessinée (calcul et planches, pas de maquette).
# Usage : py -3.13 cad/solidcraft/studies/st31_pied_contraint.py [--figures]
# Recherche de la géométrie : py -3.13 st31_core.py <graine> <générations>
# Écrit dans model/theoric/ : st31_patte.png, st31_pied.png. [H] = hypothèse de Claude.
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..")]
import dw_common as dw          # noqa: E402
import st23_siege_kangourou as k                 # noqa: E402
import st24_lames_base as s4    # noqa: E402
import st31_core as c           # noqa: E402

R_CONE, LIFT = 60.0, 6.0        # [H] berceaux du lacet : rayon moyen, levée à 10 deg (mm)


def lift(yaw):
    """Levée du pied (mm) : berceau courbe, pente nulle au centre ; le rappel grandit en proportion de l'angle (deg)."""
    return LIFT * (np.asarray(yaw, float) / 10) ** 2


def torque(S, yaw):
    """Couple de rappel en lacet (N.m) sous la tension S."""
    return S * 2 * LIFT * (yaw / 10) / math.radians(10) / 1e3


INK, BLUE, RED, GREEN, GOLD, GREY = "#1a1a19", "#2a78d6", "#c22f2f", "#1a7f37", "#e0a020", "#8a8984"


def report():
    ck, pk = dw.Checks(), s4.Pack(2)
    p = c.round_ankle(c.path(c.SEED, pk, 61), pk)
    g, i, n = c.Leg(p, pk), p["ic"], 61
    c.show(p)
    ck.true("regles de la recherche", sum(w for n_, w in c.penalties(p).items() if n_ != "cheville ronde") < .02)          # poulie : contrôle direct plus bas
    ck.true("cable tendu et leviers positifs sur toute la course", min(p[w].min() for w in ("rk", "ra", "rf")) > 3, "genou {:.0f}-{:.0f}, cheville {:.0f}-{:.0f}, pied {:.0f}-{:.0f} mm ; tension {:.0f} a {:.0f} N".format(
        *(f(p[w]) for w in ("rk", "ra", "rf") for f in (np.min, np.max)), p["S"].min(), p["S"].max()))
    st = [g.stiffness(j) for j in range(2, 59, 7)]
    ck.true("equilibre retrouve par l'energie (calcul independant)", max(r for _, r in st) < 2,          # obliquité du câble prise en croisière : moins de 1 % du moment au genou
             "residu {:.3f} N.m".format(max(r for _, r in st)))
    ck.true("patte stable, pilote tenu par ses pieds", min(w[0] for w, _ in st) > 50, "raideur propre {:.0f} N.m/rad au moins".format(min(w[0] for w, _ in st)))
    use = [abs(np.trapezoid(p[a][i:], p[b][i:])) for a, b in (("rk", "kap"), ("ra", "alp"), ("rf", "th"))]
    bc = float(np.trapezoid(g.cos[i:], p["x"][i:]))
    ck.true("cable avale par les trois cames = course des lames", abs(sum(use) - bc) < .5, "{:.1f} et {:.1f} mm".format(sum(use), bc))
    print("   part de la compression : genou {:.0f} %, cheville {:.0f} %, bascule du pied {:.0f} %".format(*(100 * w / sum(use) for w in use)))
    e = [pk.n * float(pk.u(x)) for x in (p["x"][i], p["x"][-1], c.XM)]
    print("   lames : croisiere {:.0f} mm, siege au fond {:.0f}, limite {:.0f} ; energie siege {:.0f} J, reste pour le module {:.0f} mm et {:.0f} J ; chute absorbee par le siege seul {:.0f} mm".format(
        p["x"][i], p["x"][-1], c.XM, e[1] - e[0], c.XM - p["x"][-1], e[2] - e[1], c.drop(p)))
    rows = []
    for nom, kw in (("croisiere", {}), ("assis plus bas, 10 cm", {"dz": -100}), ("releve, 5 cm", {"dz": 50}), ("recule 10 cm", {"dx": -100}), ("avance 10 cm", {"dx": 100}), ("lacet 10 deg", {"pay": float(lift(10))}),
                    ("module tire 20 mm", {"pay": 20}), ("aile lachee", {"wing": c.WING * 0}), ("aile doublee", {"wing": c.WING * 2})):
        r = c.settle(g, i, **kw)
        rows.append((nom, r))
        lost = nom == "aile lachee"                                     # sans aile, le pied s'appuie sur sa butée avant : admis
        ck.true(nom + (" : equilibre trouve, butee avant admise" if lost else " : equilibre trouve, pied loin des butees"), r["ok"] and (lost or not r["stop"]) and r["S"] > 500, "tension {:.0f} N ({:+.0f} %), pied {:+.1f} deg, lames {:.0f} mm, filin {:.2f} poids".format(r["S"], 100 * (r["S"] / p["S"][i] - 1), r["th"], r["x"], r["T"]))
    tq = [torque(p["S"][i], w) for w in (0, 2.5, 5, 7.5, 10)]
    ck.true("lacet : rappel progressif, sans a-coup au centre", tq[0] == 0 and np.allclose(np.diff(tq), tq[1]), "0 / 2,5 / 5 / 7,5 / 10 deg : " + " / ".join("{:.0f}".format(w) for w in tq) + " N.m")
    u = pulley(p)
    ck.true("poulie de cheville ronde : leviers voulus", u["err"] < .6, "rayon {:.1f} mm, excentree de {:.1f} mm, ecart {:.2f} mm au plus".format(u["r"], np.hypot(*u["c"]), u["err"]))
    ext = [c.hands(p, j) for j in range(0, n, 6)]
    ck.true("mains sur les barres, tete sous la toile", max(max(w[0]) for w in ext) < .95 and min(w[1] for w in ext) > 60, "bras tendus a {:.0f} % au plus, toile {:.0f} mm au-dessus de la tete".format(100 * max(max(w[0]) for w in ext), min(w[1] for w in ext)))
    gaps = [c.gap(p, j)[0] for j in range(0, n, 3)]
    ck.true("jeu pilote / mecanisme (bras du pilote non comptes)", min(gaps) >= 15, "{:.0f} mm au moins".format(min(gaps)))
    lim = []
    for j in (i, 20, 30, 40, 50, 60):
        u = np.linspace(0, 1, 101)
        ok = np.array([c.wheel_gap(p, j, w) > 8 for w in u])
        lim.append((p["hip"][j], 1.0 if ok.all() else float(u[np.argmin(ok)])))
    ck.true("roue montee a fond, siege en croisiere : la patte passe", lim[0][1] == 1.0)
    print("   montee de roue possible selon le siege : " + ", ".join("hanches {:.0f} : {:.0f} %".format(h, 100 * w) for h, w in lim))
    return ck, p, g, rows, lim


def tangent(P1, d1, P2, d2):
    """Droite à la distance signée d1 de P1 et d2 de P2 (d1 et d2 de signes opposés : câble croisé) : les deux points de contact."""
    v = P1 - P2
    L, a = float(np.hypot(*v)), math.atan2(v[1], v[0])
    best = None
    for sg in (1, -1):
        t = a + sg * math.acos((d1 - d2) / L)
        n = np.array([math.cos(t), math.sin(t)])
        yield P1 - d1 * n, P2 - d2 * n


def pulley(p):
    """Poulie ronde liée au métatarse : rayon r, centre c (repère du métatarse : avant, haut) qui donnent les leviers p["ra"]."""
    from scipy.optimize import least_squares
    n = range(0, len(p["hip"]), 4)

    def lev(v, i):
        A, l = p["A"][i], p["lam"][i]
        o = A + v[1] * np.array([math.cos(l), math.sin(l)]) + v[2] * np.array([-math.sin(l), math.cos(l)])
        a, b = max(tangent(p["K"][i], p["rk"][i], o, -v[0]), key=lambda q: (q[0] - p["K"][i]) @ np.array([.3, -1]))
        e = (b - a) / np.linalg.norm(b - a)
        return abs(float(e[0] * (A - a)[1] - e[1] * (A - a)[0])), o, a, b
    s = least_squares(lambda v: [lev(v, i)[0] - p["ra"][i] for i in n], [11, -5, 0])
    return {"r": float(s.x[0]), "c": s.x[1:], "err": float(abs(s.fun).max()), "at": lambda i: lev(s.x, i)}


def feet(p):
    """Contacts du câble à chaque position : came du genou, poulie (haut), poulie (bas), came du pied ; et centre de la poulie."""
    u, out = pulley(p), []
    for i in range(len(p["hip"])):
        _, o, a, b = u["at"](i)
        x, y = max(tangent(o, u["r"], np.zeros(2), -p["rf"][i]), key=lambda q: q[1][0])
        out.append((a, b, x, y, o))
    return out, u


def cable(p, i):
    """Câble du dessin : devant le genou, derrière la cheville, devant l'axe du pied, puis centre du pied."""
    K, fw, w = p["K"][i], np.array([p["fem"][i][1], -p["fem"][i][0]]), feet(p)[0][i]
    rk = float(p["rk"][i])
    return np.array([K + rk * fw + 150 * p["fem"][i], K + rk * fw, *w[:4], [0.0, -70.0], [0, c.s.DECK]])


def draw(a, p, i, u=0.0, nom=""):
    import matplotlib.pyplot as plt
    A, K, fem = p["A"][i], p["K"][i], p["fem"][i]
    to = lambda f: K + f[..., :1] * np.array([fem[1], -fem[0]]) + f[..., 1:] * fem
    q, skin = c.rider(p, i), "#f0c9a8"
    lw = lambda mm: mm * a._mm
    P = lambda v: (v[0], v[2])
    a.add_patch(plt.Circle(tuple(c.axle(u)), 345, fc="#dcdbd6", ec=GREY, lw=1.5, zorder=1))
    a.fill([-1000, 330, 330, -1000], [c.s.DECK - 60, c.s.DECK - 60, c.s.DECK, c.s.DECK], color="#b9b8b2", zorder=2)
    for u_, v_, w in (("hipb", "knb", 150), ("knb", "ankb", 100), ("hip", "chest", 230), ("hipf", "knf", 150), ("knf", "ankf", 100)):
        a.plot(*zip(P(q[u_]), P(q[v_])), color=skin, lw=lw(w), solid_capstyle="round", zorder=3)
    a.add_patch(plt.Circle(P(q["head"]), 105, color=skin, zorder=3))
    for pts, w in c.arm_line(p, 25):
        t = to(pts)
        for m0, m1, ww in zip(t[:-1], t[1:], w):
            a.plot(*zip(m0, m1), color=BLUE, lw=lw(1.5 * ww), solid_capstyle="round", zorder=5, alpha=1)
    a.plot(*zip((0, 0), A), color=BLUE, lw=lw(55), solid_capstyle="round", zorder=5)
    b = c.blade(p, i)
    a.plot(b[:, 0], b[:, 1], color=GOLD, lw=lw(26), zorder=6)
    a.plot([0, 0], [c.s.DECK, 0], color=GREY, lw=lw(50), zorder=4)
    w = cable(p, i)
    a.plot(w[:, 0], w[:, 1], color=RED, lw=2.6, zorder=8)
    a.plot(*zip(p["tan"][i], p["hook"][i]), color=INK, lw=2, zorder=7)
    for v in ((0, 0), A, K):
        a.plot(*v, "o", ms=8, color="white", mec=INK, mew=1.6, zorder=9)
    a.annotate("", xy=p["J"][i] + 520 * c.WING, xytext=p["J"][i], annotation_clip=False, arrowprops=dict(arrowstyle="-|>", lw=3, color=GREEN, mutation_scale=18), zorder=9)
    a.set_title(nom, fontsize=12, weight="bold", color=INK, loc="left")
    a.text(-980, -505 if u < .5 else -480, "tension du câble : {:.0f} kg\npied : {:+.0f}°, lames : {:.0f} mm".format(p["S"][i] / 9.81, math.degrees(p["th"][i]), p["x"][i]), fontsize=11, color=INK, va="top")
    a.set_xlim(-1000, 560); a.set_ylim(-640, 2420); a.set_aspect("equal"); a.axis("off")


def figures(p, rows):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 4, figsize=(18, 9.4))
    fig.subplots_adjust(left=.01, right=.99, top=.94, bottom=.01, wspace=.02)
    fig.canvas.draw()
    for a, (i, nom) in zip(ax, ((0, "Presque debout"), (p["ic"], "Croisière"), (30, "Réception, mi-course"), (60, "Siège au fond"))):
        a.set_xlim(-1000, 560); a.set_ylim(-640, 2420); a.set_aspect("equal"); a.apply_aspect()
        a._mm = a.get_window_extent().width / 1560 * 72 / fig.dpi
        draw(a, p, i, 0.0, nom)
    a = ax[1]
    for t, xy, at, col in (("câble unique", cable(p, p["ic"])[3] * .5 + cable(p, p["ic"])[2] * .5, (300, 330), RED), ("pied creux", (0, -150), (190, -60), INK), ("cheville", p["A"][p["ic"]], (-800, 160), INK), ("genou", p["K"][p["ic"]], (330, 880), INK), ("roue", (-520, -200), (-900, -130), GREY)):
        a.annotate(t, xy=xy, xytext=at, fontsize=11, color=col, arrowprops=dict(arrowstyle="-", color=col, lw=1), zorder=12)
    fig.savefig(os.path.join(k.OUT_DIR, "st31_patte.png"), dpi=80)
    # --- le pied : trois axes, un câble ; et ce que chaque geste fait à la tension
    fig, ax = plt.subplots(1, 4, figsize=(18, 6.6), gridspec_kw={"width_ratios": [1, 1, 1, 1.25]})
    fig.subplots_adjust(left=.01, right=.985, top=.88, bottom=.17, wspace=.06)
    for a in ax[:3]:
        a.set_aspect("equal"); a.axis("off"); a.set_xlim(-190, 190); a.set_ylim(-150, 270)
    rot = lambda pts, d: np.asarray(pts, float) @ np.array([[math.cos(math.radians(d)), math.sin(math.radians(d))], [-math.sin(math.radians(d)), math.cos(math.radians(d))]])
    base = lambda a: (a.fill([-150, 150, 150, -150], [-130, -130, -110, -110], color="#b9b8b2"), a.fill([-75, 75, 45, -45], [-110, -110, -55, -55], color="#dcdbd6", ec=INK))
    a = ax[0]                                                           # profil : bascule
    base(a)
    leg = np.array([[-26, 0], [-26, 230], [26, 230], [26, 0]])
    for d, al in ((15, 1.0), (-10, .25)):
        q = rot(leg, d)
        a.fill(q[:, 0], q[:, 1], color=BLUE, alpha=al, zorder=3)
    th = np.radians(np.linspace(-60, 100, 40))
    a.fill(np.append(42 * np.cos(th), 0), np.append(42 * np.sin(th), 0), color=GREEN, alpha=.85, zorder=4)
    q = rot([[-20, 230]], 15)[0]
    arc = np.radians(np.linspace(38, -48, 20))
    a.plot([q[0], *(42 * np.cos(arc)), 0, 0], [q[1], *(42 * np.sin(arc)), -62, -130], color=RED, lw=3.5, zorder=6)
    a.plot(0, 0, "o", ms=11, color="white", mec=INK, mew=2, zorder=7)
    a.text(60, 25, "came", color=GREEN, fontsize=12, weight="bold"); a.text(-175, 245, "arrière 15°", fontsize=11); a.text(70, 245, "avant 10°", fontsize=11, color=GREY)
    a.set_title("Bascule : la came tire le câble", fontsize=13, weight="bold", color=INK)
    a.text(0, -150, "Vers l'arrière, elle comprime.\nVers l'avant, elle détend.", ha="center", va="top", fontsize=12)
    a = ax[1]                                                           # face : gîte
    base(a)
    for d, al in ((25, 1.0), (-25, .25)):
        q = rot(leg, d)
        a.fill(q[:, 0], q[:, 1], color=BLUE, alpha=al, zorder=3)
    q = rot([[0, 230]], 25)[0]
    a.plot([q[0], 0, 0], [q[1], 0, -130], color=RED, lw=3.5, zorder=6)
    for x_ in (-13, 13):
        a.add_patch(plt.Circle((x_, 0), 11, fc="white", ec=INK, lw=1.5, zorder=7))
    a.text(40, -12, "le câble passe\nsur l'axe", fontsize=11, color=INK)
    a.set_title("Gîte : rotule libre", fontsize=13, weight="bold", color=INK)
    a.text(0, -150, "Le câble plie sur l'axe sans s'allonger :\naucun effet sur la tension.", ha="center", va="top", fontsize=12)
    a = ax[2]                                                           # lacet : portée conique
    a.fill([-150, 150, 150, -150], [-130, -130, -110, -110], color="#b9b8b2")
    x_ = np.linspace(-110, 110, 81)
    ramp = lambda v: 62 * (np.asarray(v) / 80) ** 2
    x_ = np.linspace(-95, 95, 81)
    a.fill(np.concatenate([x_, [110, 110, -110, -110]]), np.concatenate([ramp(x_) - 60, [ramp(95) - 60, -110, -110, ramp(95) - 60]]), color="#dcdbd6", ec=INK)
    for off, al in ((0, .25), (45, 1.0)):
        sl = math.atan(2 * 62 * off / 6400)
        o = np.array([off - 26 * math.sin(sl), float(ramp(off)) - 60 + 26 * math.cos(sl)])
        a.add_patch(plt.Circle(o, 26, fc=BLUE, ec=INK, alpha=al, zorder=4))
        a.fill(o[0] + np.array([-11, 11, 40, -40]), o[1] + np.array([0, 0, 90, 90]), color=BLUE, alpha=.7 * al, zorder=3)
    a.annotate("", xy=(45, 175), xytext=(0, 145), arrowprops=dict(arrowstyle="-|>", lw=3, color=INK, mutation_scale=18), zorder=6)
    a.text(-175, 190, "tourner de 10°\nsoulève de 6 mm", fontsize=11)
    a.set_title("Lacet : berceau courbe (déroulé)", fontsize=13, weight="bold", color=INK)
    a.text(0, -150, "Libre au centre, de plus en plus ferme\nvers 10° : le galet remonte la courbe.", ha="center", va="top", fontsize=12)
    a = ax[3]
    s0 = rows[0][1]["S"]
    names = ["croisière", "assis 10 cm plus bas", "relevé de 5 cm", "reculé de 10 cm", "avancé de 10 cm", "lacet de 10°", "module : 20 mm de câble", "aile lâchée", "aile doublée"]
    val = [100 * (r["S"] / s0 - 1) for _, r in rows[1:]]
    y = np.arange(len(val))[::-1]
    a.barh(y, val, height=.55, color=[BLUE if v > 0 else GREY for v in val])
    a.axvline(0, color=INK, lw=1)
    for yy, v, nom in zip(y, val, names[1:]):
        a.text(v + (.5 if v > 0 else -.5), yy, "{:+.0f} %".format(v), va="center", ha="left" if v > 0 else "right", fontsize=11, color=INK)
        a.text(-27, yy, nom, va="center", fontsize=11, color=INK)
    a.set_xlim(-27, 18); a.set_ylim(-.6, len(val) - .4); a.set_yticks([]); a.set_xticks([])
    for w in a.spines.values():
        w.set_visible(False)
    a.set_title("Tension du câble, écart à la croisière", fontsize=13, weight="bold", color=INK)
    fig.savefig(os.path.join(k.OUT_DIR, "st31_pied.png"), dpi=80)


if __name__ == "__main__":
    ck_, p_, g_, rows_, _ = report()
    if "--figures" in sys.argv:
        figures(p_, rows_)
    print("st31_pied_contraint : {} controles, {} ecart(s)".format(ck_.count, len(ck_.failures)))
