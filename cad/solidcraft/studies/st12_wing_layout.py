# CADUQUE depuis le 2026-12-23 (échange 58) : suppose un axe d'aile PARALLÈLE au pod ; l'axe retenu est TRANSVERSAL (voir dw05_wings).
# DirtWing — étude st12 : où placer les axes des ailes pour réduire la largeur ? Trois dispositions.
# Usage : py -3.13 cad/solidcraft/studies/st12_wing_layout.py [--collisions]
#
# A - actuelle (dw05) : un moyeu au bout de chaque longeron arrière, ailes de 1,60 m à 35 deg ;
# B - moyeux AVANCÉS sur les bords de la planche, devant le passage de roue, ailes COURTES presque
#     perpendiculaires au pod ;
# C - axe CENTRAL avancé (deux moyeux côte à côte), surélevé pour que l'aile passe au-dessus du
#     bord de la planche : la hauteur du moyeu et la portée sont CHERCHÉES pour la voie la plus
#     étroite qui laisse CLEAR mm entre l'aile et l'arête de la planche, sur tout le pompage et
#     avec ROLL deg de roulis.
# Axes longitudinaux (décision du 2026-12-23). Pompage pur, pod horizontal. Une aile est une barre
# rigide ; sa roue est une sphère posée au sol. Python pur + matplotlib : model/st12_ailes.gif.
# --collisions : construit B et C dans le modèle ouvert (sans enregistrer) et relève les collisions
# avec le bras, la roue, la planche et le pied de mât, sur 4 positions du bras x 3 roulis.

import math
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt                      # noqa: E402
from matplotlib.animation import FuncAnimation, PillowWriter   # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))

OUT = os.path.join(HERE, "..", "model")
L_ARM, R_WHEEL, C0 = 600.0, 345.0, 72.5              # bras, rayon du pneu, pivot au-dessus de la base
HALF, THICK, BALL, TUBE = 225.0, 60.0, 100.0, 40.0   # demi-largeur et épaisseur de planche, roue latérale, tube d'aile
PIVOT_X_CRUISE = -535.0
TH = (-27.0, 27.0)                                   # bras : croisière, planche au sol (deg)
DROOP, ROLL, CLEAR = -35.0, 10.0, 10.0
X_FWD = 480.0                                        # [H] moyeux avancés : entre le bout du passage de roue (427) et le pied de mât (750)


def hub_height(w0, th):
    return R_WHEEL - L_ARM * math.sin(math.radians(th)) - C0 + w0


def drop(o, th):
    s = (hub_height(o["w0"], th) - BALL) / o["r"]
    return math.asin(s) if abs(s) <= 1 else None


def state(o, th, roll=0.0):
    dl = drop(o, th)
    if dl is None:
        return None
    dl += math.radians(roll)
    lateral = o["y0"] + o["r"] * math.cos(dl)
    # distance de l'axe du tube à l'arête supérieure extérieure de la planche, dans le plan transversal
    py, pw = HALF - o["y0"], THICK - o["w0"]
    t = max(0.0, min(o["r"], py * math.cos(dl) - pw * math.sin(dl)))
    edge = math.hypot(py - t * math.cos(dl), pw + t * math.sin(dl)) - TUBE / 2
    return {"delta": dl, "lateral": lateral, "edge": edge}


def summary(o):
    c, f = state(o, TH[0]), state(o, TH[1])
    worst = [state(o, th, rl) for th in (DROOP, TH[0], 0.0, TH[1]) for rl in (-ROLL, 0.0, ROLL)]
    if c is None or f is None or any(s is None for s in worst):
        return None
    sweep = math.radians(o["sweep"])
    return {"track": 2 * c["lateral"], "track_full": 2 * f["lateral"], "scrub": f["lateral"] - c["lateral"], "delta": math.degrees(c["delta"]),
            "edge": min(s["edge"] for s in worst), "length": o["r"] / math.sin(sweep), "ball_x": o["x0"] + o["r"] / math.tan(sweep)}


def best_central():
    """Axe central : hauteur de moyeu et portée donnant la voie la plus étroite en croisière, l'aile
    restant à CLEAR de l'arête de la planche et la roue latérale touchant le sol jusqu'à la roue pendue."""
    best = None
    for w0 in range(100, 701, 10):
        for r in range(500, 1601, 10):
            o = {"x0": X_FWD, "y0": 40.0, "w0": float(w0), "r": float(r), "sweep": 70.0}
            s = summary(o)
            if s and s["edge"] >= CLEAR and (best is None or s["track"] < best[1]["track"]):
                best = (o, s)
    return best[0]


def options():
    a = {"name": "A - actuelle : longerons arrière, 1,60 m à 35 deg", "x0": -560.0, "y0": HALF, "w0": 95.0, "r": 1600 * math.sin(math.radians(35)), "sweep": 35.0}
    b = {"name": "B - bords de planche, avancés, ailes courtes", "x0": X_FWD, "y0": HALF, "w0": 95.0, "r": 700.0, "sweep": 70.0}
    while summary(b)["edge"] < CLEAR:                # moyeu déporté vers l'extérieur jusqu'à laisser CLEAR à l'arête de la planche
        b["y0"] += 5.0
    c = dict(best_central(), name="C - axe central avancé, surélevé")
    return [a, b, c]


def animate(opts):
    fig, axes = plt.subplots(2, 3, figsize=(13, 7.4), gridspec_kw={"height_ratios": [1, 1.15]})
    fig.subplots_adjust(left=0.03, right=0.99, top=0.9, bottom=0.03, hspace=0.18, wspace=0.08)
    fig.suptitle("Axes des ailes : trois dispositions sur un pompage complet (vue de l'arrière, puis de dessus)", fontsize=11)
    n = 40
    seq = list(range(n + 1)) + [n] * 6 + list(range(n, -1, -1)) + [0] * 6

    def update(k):
        th = TH[0] + (TH[1] - TH[0]) * seq[k] / n
        base = hub_height(0.0, th)
        px = -L_ARM * math.cos(math.radians(th)) - PIVOT_X_CRUISE - L_ARM * math.cos(math.radians(TH[0])) * 0 + 0.0
        for col, o in enumerate(opts):
            s = state(o, th)
            ax = axes[0][col]
            ax.clear()
            ax.set_title("{}\nvoie {:.2f} m ; tombée {:.0f} deg".format(o["name"], 2 * s["lateral"] / 1000, math.degrees(s["delta"])), fontsize=9)
            ax.axhline(0, color="#777777", lw=3)
            ax.add_patch(plt.Rectangle((-HALF, base), 2 * HALF, THICK, color="#d9d2c0"))
            ax.add_patch(plt.Rectangle((-55, 0), 110, 2 * R_WHEEL, color="black"))
            for sg in (1, -1):
                ax.plot([sg * o["y0"], sg * o["y0"]], [base + THICK, base + o["w0"]], color="#555555", lw=3)
                ax.plot([sg * o["y0"], sg * s["lateral"]], [base + o["w0"], BALL], color="#2e6fd6", lw=4)
                ax.add_patch(plt.Circle((sg * s["lateral"], BALL), BALL, color="#2e6fd6"))
            ax.set_xlim(-1250, 1250)
            ax.set_ylim(-60, 1400)
            ax.set_aspect("equal")
            ax.set_xticks([])
            ax.set_yticks([])
            ax = axes[1][col]
            ax.clear()
            xp = PIVOT_X_CRUISE - (L_ARM * math.cos(math.radians(th)) - L_ARM * math.cos(math.radians(TH[0])))     # le pod recule un peu quand le bras se met à plat
            ax.add_patch(plt.Rectangle((xp - 65, -HALF), 1800, 2 * HALF, color="#d9d2c0"))
            ax.add_patch(plt.Rectangle((-R_WHEEL, -55), 2 * R_WHEEL, 110, color="black"))
            ax.add_patch(plt.Circle((xp + 65 + 0.75 * 1800 - 65 - 65 + 65, 0), 30, color="#c0392b"))
            x0 = xp - PIVOT_X_CRUISE + o["x0"]
            bx = x0 + o["r"] / math.tan(math.radians(o["sweep"]))
            for sg in (1, -1):
                ax.plot([x0, bx], [sg * o["y0"], sg * s["lateral"]], color="#2e6fd6", lw=4)
                ax.add_patch(plt.Circle((bx, sg * s["lateral"]), BALL, color="#2e6fd6"))
            ax.set_xlim(-800, 1500)
            ax.set_ylim(-1250, 1250)
            ax.set_aspect("equal")
            ax.set_xticks([])
            ax.set_yticks([])
    anim = FuncAnimation(fig, update, frames=len(seq), interval=70)
    path = os.path.join(OUT, "st12_ailes.gif")
    anim.save(path, writer=PillowWriter(fps=14))
    plt.close(fig)
    return path


def collisions(opts):
    import dw04_pod
    import dw05_wings
    import dw06_mast
    import dw_common as dw
    import dw_rods
    ok = True
    with dw.open_model() as d:
        v = dw.values(d)
        arm = dw_rods.Rods(v)
        g = dw04_pod.layout(v, arm)
        fixed = dw04_pod.others(d)
        ths, cruise = dw04_pod.poses(v, arm, 4)
        for o in opts[1:]:
            vv = dict(v, wing_length=o["r"] / math.sin(math.radians(o["sweep"])), wing_sweep=o["sweep"])
            dw05_wings.hub = lambda v_, g_, o=o: (o["x0"] - PIVOT_X_CRUISE, o["y0"], o["w0"])
            print("Collisions, {} :".format(o["name"]))
            for th in ths:
                phi, dl = math.radians(th - cruise), dw05_wings.drop(vv, arm, g, th)
                fr = dw04_pod.Frame(arm, phi)
                dw04_pod.board(d, v, arm, g, "st12-pod", phi)
                mast, _ = dw06_mast.build(d, v, g, fr, "st12-", 0.0)
                for a, b in ((dl, dl), (dl + math.radians(ROLL), dl - math.radians(ROLL))):
                    mine = dw05_wings.build(d, vv, g, fr, "st12-", (a, b))
                    h = [x for x in dw04_pod.hits(d, mine, fixed + ["st12-pod"] + mast) if not {x[1], x[2]} <= set(mine)]
                    ok = ok and not h
                    print("  {}  bras à {:+.0f} deg, ailes à {:.0f} / {:.0f} deg : {}".format("OK   " if not h else "TOUCHE", th, math.degrees(a), math.degrees(b),
                          "aucune collision" if not h else "{} paire(s), {:.0f} mm3, {}".format(len(h), sum(x[0] for x in h), sorted({x[2] for x in h})[:4])))
                    for name in mine:
                        dw.delete_features(d, name)
                for name in mast + ["st12-pod"]:
                    dw.delete_features(d, name)
    return ok


def main():
    os.makedirs(OUT, exist_ok=True)
    opts = options()
    print("Roue latérale de rayon {:.0f}, tube de {:.0f}, jeu demandé à l'arête de la planche {:.0f} mm, roulis exploré +/-{:.0f} deg".format(BALL, TUBE, CLEAR, ROLL))
    print("  {:<52} {:>9} {:>9} {:>10} {:>10} {:>9} {:>9} {:>9} {:>10}".format(
        "", "moyeu Y", "au-dessus", "longueur", "voie", "voie", "ripage", "tombée", "jeu arête"))
    print("  {:<52} {:>9} {:>9} {:>10} {:>10} {:>9} {:>9} {:>9} {:>10}".format(
        "", "mm", "planche", "aile mm", "croisière", "au sol", "par côté", "deg", "mini mm"))
    ok = True
    for o in opts:
        s = summary(o)
        ok = ok and s is not None
        print("  {:<52} {:>9.0f} {:>9.0f} {:>10.0f} {:>10.0f} {:>9.0f} {:>9.0f} {:>9.0f} {:>10.0f}".format(
            o["name"], o["y0"], o["w0"] - THICK, s["length"], s["track"], s["track_full"], s["scrub"], s["delta"], s["edge"]))
        print("  {:<52} roue latérale à X = {:+.0f} en croisière".format("", s["ball_x"]))
    print("Animation :", os.path.relpath(animate(opts), os.path.join(HERE, "..", "..", "..")))
    if "--collisions" in sys.argv:
        ok = collisions(opts) and ok
    print("\nst12_wing_layout : {}".format("terminé" if ok else "COLLISIONS ou cas impossible"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
