# DirtWing — étude cp07 : schéma d'EMPILAGE des plumes, avec la convention de nommage de Steven.
# Usage : py -3.13 cad/solidcraft/studies/cones_plumes/cp07_stacking_diagram.py
#
# Convention de Steven (2026-12-24, échange 12 de la session cônes) :
# - les plumes sont numérotées dans le sens horaire (vue de face, côté petit diamètre) ;
# - Bi(n) = bord intérieur de la plume n, toujours à DROITE de sa nervure (côté horaire, vers la plume n+1) ;
# - Be(n) = bord extérieur de la plume n (côté anti-horaire, vers la plume n-1) ;
# - OK(n) si Bi(n) est EN DESSOUS de Be(n+1), c'est-à-dire plus près de l'axe, recouvert ; sinon Nok(n).
# - règle : OK(n) pour tous les n.
# Le schéma ne décide rien : il calcule OK / Nok à partir des rayons dessinés. L'étagement radial est EXAGÉRÉ
# (quelques millimètres en vrai). Le côté large de la plume est le côté Bi (côté recouvert).
# Écrit model/cp07_empilage_plumes.png (empilage retenu) et model/cp07_empilage_inverse.png (pour comparaison).

import math
import os
import sys

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt                      # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "model")
N = 24
PITCH = 2 * math.pi / N
R = 139.0                                            # mm — rayon de roulement au petit diamètre (bandes comprises)
NARROW, WIDE = 0.30, 1.12                            # en pas de plume : côté étroit (Be) et côté large (Bi), comptés depuis la nervure
BOX = {"facecolor": "white", "edgecolor": "none", "alpha": 0.8, "pad": 1.0}
STEP = 7.0                                           # mm — étagement radial DESSINÉ entre les deux bords (exagéré)


def radius(n, phi, inner_low):
    """Rayon de la plume n à l'angle horaire phi. inner_low : le bord Bi descend vers l'axe (empilage retenu)."""
    s = ((phi - n * PITCH + math.pi) % (2 * math.pi) - math.pi) / PITCH       # position depuis la nervure, en pas ; + = côté horaire
    t = (s + NARROW) / (NARROW + WIDE)                                         # 0 au bord Be, 1 au bord Bi
    return R + STEP * (0.5 - t) * (1 if inner_low else -1)


def xy(r, phi):
    return r * math.sin(phi), r * math.cos(phi)      # phi horaire depuis le haut


def verdict(n, inner_low):
    """OK(n) si Bi(n) est sous Be(n+1) : contrôlé aux deux angles, celui de Bi(n) et celui de Be(n+1)."""
    a_bi, a_be = (n + WIDE) * PITCH, (n + 1 - NARROW) * PITCH
    return all(radius(n, a, inner_low) < radius(n + 1, a, inner_low) for a in (a_bi, a_be))


def draw(ax, inner_low, numbers, fs, zoom):
    cmap = plt.get_cmap("tab10")
    ok_all = True
    for n in numbers:
        col = cmap(n % 10)
        arc = np.linspace((n - NARROW) * PITCH, (n + WIDE) * PITCH, 40)
        pts = np.array([xy(radius(n, a, inner_low), a) for a in arc])
        ax.plot(pts[:, 0], pts[:, 1], color=col, lw=3.2 if zoom else 2.2, solid_capstyle="butt")
        rr = radius(n, n * PITCH, inner_low)
        ax.plot(*zip(xy(rr - (30 if zoom else 60), n * PITCH), xy(rr, n * PITCH)), color=col, lw=4 if zoom else 2.5)      # nervure et rayon-ressort
        ax.text(*xy(rr - (36 if zoom else 70), n * PITCH), "P{}".format(n), color=col, ha="center", va="center", fontsize=fs + 2, fontweight="bold", bbox=BOX)
        for tag, a, dr in (("Be({})".format(n), (n - NARROW) * PITCH, +1), ("Bi({})".format(n), (n + WIDE) * PITCH, -1)):
            r_edge = radius(n, a, inner_low)
            side = dr if inner_low else -dr           # l'étiquette va du côté où le bord est visible
            ax.plot(*xy(r_edge, a), marker="o", color=col, ms=5 if zoom else 3.5)
            ax.text(*xy(r_edge + side * (9 if zoom else 11), a), tag, color=col, ha="center", va="center", fontsize=fs, bbox=BOX)
        good = verdict(n, inner_low)
        ok_all &= good
        ax.text(*xy(R + (20 if zoom else 30), (n + 1 - NARROW / 2 + (WIDE - 1) / 2) * PITCH), ("OK({})" if good else "Nok({})").format(n),
                color="#1a7f37" if good else "#c62828", ha="center", va="center", fontsize=fs + 1, fontweight="bold", bbox=BOX)
    return ok_all


def figure(name, inner_low, title):
    fig = plt.figure(figsize=(19, 10.5))
    ax1, ax2 = fig.add_axes([0.01, 0.02, 0.53, 0.90]), fig.add_axes([0.54, 0.05, 0.45, 0.80])
    ok_all = draw(ax1, inner_low, range(1, N + 1), 6.5, False)
    ax1.add_patch(plt.Circle((0, 0), 40, color="#8a8f98"))
    arc = np.linspace(math.radians(-35), math.radians(35), 30)
    ax1.plot(52 * np.sin(arc), 52 * np.cos(arc), color="#1a1a1a", lw=2)
    ax1.annotate("", xy=xy(52, math.radians(37)), xytext=xy(52, math.radians(30)), arrowprops={"arrowstyle": "-|>", "lw": 2, "color": "#1a1a1a"})
    ax1.text(0, 16, "rotation\nhoraire", ha="center", fontsize=10, color="white")
    ax1.fill_between([-190, 190], -R - STEP / 2 - 1, -200, color="#c9b48a")
    ax1.annotate("", xy=(120, -192), xytext=(-120, -192), arrowprops={"arrowstyle": "-|>", "lw": 2.5, "color": "#1a1a1a"})
    ax1.text(0, -187, "la roue avance vers la droite", ha="center", fontsize=10)
    ax1.set_xlim(-190, 190); ax1.set_ylim(-200, 185); ax1.set_aspect("equal"); ax1.axis("off")
    ax1.set_title("Vue de face, côté petit diamètre — plumes numérotées dans le sens horaire", fontsize=11)
    low = N // 2                                     # plume du bas
    draw(ax2, inner_low, range(low - 2, low + 3), 11, True)
    ax2.fill_between([-125, 125], -R - STEP / 2 - 1, -185, color="#c9b48a")
    ax2.text(120, -R + 88, "ces plumes ARRIVENT au sol\n(elles descendent vers le point bas)", ha="right", fontsize=10, color="#1a5fb4")
    ax2.text(-120, -R + 88, "ces plumes ont QUITTÉ le sol\n(elles remontent)", ha="left", fontsize=10, color="#555555")
    ax2.annotate("", xy=(45, -180), xytext=(-45, -180), arrowprops={"arrowstyle": "-|>", "lw": 2.5, "color": "#1a1a1a"})
    ax2.text(0, -175, "la roue avance", ha="center", fontsize=10)
    ax2.text(0, -R + 108, "↑ vers l'axe (« au-dessus »)          ↓ vers le sol (« en dessous » de la roue)", ha="center", fontsize=9, color="#555555")
    ax2.set_xlim(-125, 125); ax2.set_ylim(-185, -R + 115); ax2.set_aspect("equal"); ax2.axis("off")
    ax2.set_title("Bas de la roue, agrandi — étagement exagéré\nBi(n) = bord large, à droite de la nervure vue de l'extérieur ; Be(n) = bord étroit", fontsize=11)
    fig.suptitle("{} — {}".format(title, "OK(n) pour tous les n" if ok_all else "la règle n'est PAS respectée"), fontsize=13, fontweight="bold",
                 color="#1a7f37" if ok_all else "#c62828")
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=110)
    plt.close(fig)
    return ok_all, path


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    for name, inner_low, title in (("cp07_empilage_plumes.png", True, "Empilage : Bi(n) sous Be(n+1)"),
                                   ("cp07_empilage_inverse.png", False, "Empilage inverse : Bi(n) sur Be(n+1)")):
        ok_all, path = figure(name, inner_low, title)
        print("{} : {} -> {}".format(title, "OK pour les {} plumes".format(N) if ok_all else "Nok", os.path.normpath(path)))


if __name__ == "__main__":
    main()
