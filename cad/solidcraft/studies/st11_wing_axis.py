# CADUQUE depuis le 2026-12-23 (échange 58) : suppose un axe d'aile PARALLÈLE au pod ; l'axe retenu est TRANSVERSAL (voir dw05_wings).
# DirtWing — étude st11 : où fixer l'axe longitudinal des ailes ? Trois positions comparées.
# Usage : py -3.13 cad/solidcraft/studies/st11_wing_axis.py
#
# P - à l'arrière du POD : l'axe reste horizontal, à la hauteur du pivot du bras ;
# A - à l'arrière du BRAS oscillant : l'axe est porté par le bras, au pivot, et s'incline avec lui ;
# R - sur le bras, près de l'axe de ROUE : hauteur constante, mais l'axe s'incline avec le bras.
# Cinématique seule, en pompage pur (pod horizontal, les deux ailes symétriques) : une aile est une
# barre rigide perpendiculaire à son axe, sa roue latérale posée au sol. Pour chaque position du
# bras on calcule l'inclinaison de l'axe, la tombée de l'aile, la trace de la roue latérale au sol
# (par rapport au contact de la roue centrale) et son pincement (angle entre son plan de roulement
# et l'axe d'avance). Python pur + matplotlib ; écrit model/st11_axe_ailes.gif.
# [H] = hypothèse : ailes de 1,60 m, roue latérale de rayon 0,10 m (les mêmes que st09).

import math
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt                      # noqa: E402
from matplotlib.animation import FuncAnimation, PillowWriter   # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, HERE)

import st09_palan_dirtwing as st9                    # noqa: E402

OUT = os.path.join(HERE, "..", "model")
WING, R_SIDE = 1.60, 0.10                            # [H]
OPTIONS = [("P", "P - axe sur l'arrière du pod"), ("A", "A - axe sur l'arrière du bras"), ("R", "R - axe sur le bras, à l'axe de roue")]


def pose(opt, th):
    """th : inclinaison du bras (rad, positif = la roue monte). Repère : x avant, y gauche, z haut,
    origine au contact de la roue centrale."""
    pivot = (-st9.L_ARM * math.cos(th), st9.R_WHEEL - st9.L_ARM * math.sin(th))
    point = (0.0, st9.R_WHEEL) if opt == "R" else pivot
    pitch = 0.0 if opt == "P" else th                 # l'axe porté par le bras pointe comme lui
    s = (point[1] - R_SIDE) / (WING * math.cos(pitch))
    psi = math.asin(max(-1.0, min(1.0, s)))           # tombée de l'aile autour de son axe
    w = (math.sin(psi) * math.sin(pitch), math.cos(psi), -math.sin(psi) * math.cos(pitch))     # direction de l'aile gauche
    tip = (point[0] + WING * w[0], WING * w[1], point[1] + WING * w[2])
    return {"pivot": pivot, "point": point, "pitch": pitch, "psi": psi, "tip": tip, "toe": math.atan2(w[0], w[1])}


def sweep(opt, n=60):
    ths = [st9.TH_CRUISE + (st9.TH_MAX - st9.TH_CRUISE) * i / n for i in range(n + 1)]
    return ths, [pose(opt, t) for t in ths]


def animate(data):
    fig, axes = plt.subplots(2, 3, figsize=(13, 7.6), gridspec_kw={"height_ratios": [1.25, 1]})
    fig.subplots_adjust(left=0.05, right=0.985, top=0.9, bottom=0.07, hspace=0.25, wspace=0.16)
    fig.suptitle("Axe des ailes : trois positions, sur un pompage complet (croisière -> planche au sol -> croisière)", fontsize=11)
    n = len(data["P"][0])
    seq = list(range(n)) + [n - 1] * 6 + list(range(n - 1, -1, -1)) + [0] * 6

    def update(k):
        i = seq[k]
        for col, (opt, title) in enumerate(OPTIONS):
            ths, ps = data[opt]
            p, th = ps[i], ths[i]
            ax = axes[0][col]                         # vue de dessus
            ax.clear()
            ax.set_title("{}\ninclinaison de l'axe {:+.0f} deg ; pincement {:+.1f} deg".format(title, math.degrees(p["pitch"]), math.degrees(p["toe"])), fontsize=9)
            ax.add_patch(plt.Rectangle((p["pivot"][0] - 0.065, -0.225), 1.8, 0.45, color="#d9d2c0"))
            ax.plot([-st9.R_WHEEL, st9.R_WHEEL], [0, 0], color="black", lw=7, solid_capstyle="butt")
            ax.plot([q["tip"][0] for q in ps], [q["tip"][1] for q in ps], color="#c0392b", lw=1, ls=":")
            ax.plot([q["tip"][0] for q in ps], [-q["tip"][1] for q in ps], color="#c0392b", lw=1, ls=":")
            for sg in (1, -1):
                ax.plot([p["point"][0], p["tip"][0]], [0, sg * p["tip"][1]], color="#2e6fd6", lw=4)
                hx, hy = 0.13 * math.cos(-sg * p["toe"]), 0.13 * math.sin(-sg * p["toe"])
                ax.plot([p["tip"][0] - hx, p["tip"][0] + hx], [sg * p["tip"][1] - hy, sg * p["tip"][1] + hy], color="black", lw=5, solid_capstyle="butt")
            ax.set_xlim(-1.1, 1.5)
            ax.set_ylim(-1.8, 1.8)
            ax.set_aspect("equal")
            ax.set_xticks([])
            ax.set_yticks([])
            ax = axes[1][col]                         # vue de côté
            ax.clear()
            ax.set_title("roue latérale à {:+.0f} mm du pivot ; tombée {:.0f} deg".format((p["tip"][0] - p["pivot"][0]) * 1000, math.degrees(p["psi"])), fontsize=9)
            ax.axhline(0, color="#777777", lw=3)
            ax.add_patch(plt.Circle((0, st9.R_WHEEL), st9.R_WHEEL, fill=False, lw=3))
            ax.plot([p["pivot"][0], 0], [p["pivot"][1], st9.R_WHEEL], color="#e67e22", lw=5)
            zb = p["pivot"][1] - 0.0725
            ax.add_patch(plt.Rectangle((p["pivot"][0] - 0.065, zb), 1.8, 0.06, color="#d9d2c0"))
            a = (math.cos(p["pitch"]), math.sin(p["pitch"]))
            ax.plot([p["point"][0] - 0.3 * a[0], p["point"][0] + 0.3 * a[0]], [p["point"][1] - 0.3 * a[1], p["point"][1] + 0.3 * a[1]], color="#c0392b", lw=2, ls="--")
            ax.plot([p["point"][0], p["tip"][0]], [p["point"][1], p["tip"][2]], color="#2e6fd6", lw=4)
            ax.add_patch(plt.Circle((p["tip"][0], R_SIDE), R_SIDE, color="#2e6fd6"))
            ax.set_xlim(-1.1, 1.5)
            ax.set_ylim(-0.1, 1.0)
            ax.set_aspect("equal")
            ax.set_xticks([])
            ax.set_yticks([])
    anim = FuncAnimation(fig, update, frames=len(seq), interval=70)
    path = os.path.join(OUT, "st11_axe_ailes.gif")
    anim.save(path, writer=PillowWriter(fps=14))
    plt.close(fig)
    return path


def main():
    os.makedirs(OUT, exist_ok=True)
    ok = True

    def check(name, cond, detail=""):
        nonlocal ok
        ok = ok and cond
        print("  {}  {} {}".format("OK   " if cond else "ECART", name, detail))

    data = {opt: sweep(opt) for opt, _ in OPTIONS}
    print("Sur le pompage complet, bras de {:+.0f} à {:+.0f} deg ; ailes de {:.2f} m, roue latérale de rayon {:.2f} m [H]".format(
        math.degrees(st9.TH_CRUISE), math.degrees(st9.TH_MAX), WING, R_SIDE))
    print("  {:<40} {:>14} {:>16} {:>18} {:>18} {:>16}".format("", "axe (deg)", "tombée (deg)", "ripage avant mm", "ripage latéral mm", "pincement (deg)"))
    for opt, title in OPTIONS:
        ps = data[opt][1]
        rng = lambda f, k=1.0: "{:+.0f} à {:+.0f}".format(min(f(q) for q in ps) * k, max(f(q) for q in ps) * k)
        span = lambda f: (max(f(q) for q in ps) - min(f(q) for q in ps)) * 1000
        print("  {:<40} {:>14} {:>16} {:>18.0f} {:>18.0f} {:>16}".format(
            title, rng(lambda q: math.degrees(q["pitch"])), rng(lambda q: math.degrees(q["psi"])),
            span(lambda q: q["tip"][0] - q["pivot"][0]), span(lambda q: q["tip"][1]), rng(lambda q: math.degrees(q["toe"]))))
        check("{} : la roue latérale est au sol".format(opt), all(abs(q["tip"][2] - R_SIDE) < 1e-9 for q in ps))
        check("{} : l'aile garde sa longueur".format(opt), all(abs(math.dist((q["point"][0], 0.0, q["point"][1]), q["tip"]) - WING) < 1e-9 for q in ps))
    print("  (ripage avant : déplacement de la roue latérale par rapport au POD, d'avant en arrière)")
    print("Animation :", os.path.relpath(animate(data), os.path.join(HERE, "..", "..", "..")))
    print("\nst11_wing_axis : {}".format("contrôles passés" if ok else "ECART"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
