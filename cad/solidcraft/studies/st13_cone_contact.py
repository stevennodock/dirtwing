# DirtWing — étude st13 : quel bout du cône porte quand on longe une pente, et que change le vrillage ?
# Usage : py -3.13 cad/solidcraft/studies/st13_cone_contact.py
#
# Ailes en L à axe de rotation TRANSVERSAL (dw05_wings, décision du 2026-12-23, échange 58).
# Intention de Steven : le long d'une pente, l'aile AMONT remonte et présente le PETIT diamètre de
# son cône au sol ; l'aile AVAL descend et présente le GRAND diamètre.
# Modèle : pod droit (mât vertical), sol incliné de la pente autour de la ligne de contact de la roue
# centrale. Chaque aile tourne autour de son axe transversal jusqu'à ce que son cône touche le sol.
# Le vrillage wing_twist est l'inclinaison de l'axe du cône en croisière (positif = bout extérieur
# relevé) ; comme l'axe du cône n'est alors plus parallèle à l'axe de rotation, il prend aussi un
# peu de pincement quand le bras monte ou descend. On compare plusieurs vrillages.
# Python pur ; cotes lues dans la table de dw01 (sans ouvrir le modèle). Écrit model/st13_cones.gif.

import math
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt                      # noqa: E402
from matplotlib.animation import FuncAnimation, PillowWriter   # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import dw01_parameters                               # noqa: E402

OUT = os.path.join(HERE, "..", "model")
V = {n: float(e) for n, u, e, _ in dw01_parameters.PARAMS if e.replace(".", "").replace("-", "").isdigit()}
V["wing_pivot_w"] = V["pod_thickness"] / 2
Y0 = V["pod_width"] / 2 - V["wing_tube_d"] / 2          # ligne moyenne du bras : dans le prolongement du bord externe du pod (échange 65)
HZ = V["wheel_tire_d"] / 2 + V["swing_axle_below_cruise"] + V["wing_pivot_w"]        # axe de rotation au-dessus du sol, en croisière
LEN, BIG, SMALL = V["wing_cone_len"], V["wing_cone_large_d"] / 2, V["wing_cone_small_d"] / 2
R_OUT, R_IN = (BIG, SMALL) if V["wing_cone_large_out"] else (SMALL, BIG)
ALPHA = math.degrees(math.atan((BIG - SMALL) / LEN))
TOE, L, OFF = math.radians(V["wing_toe"]), V["wing_length"], V["wing_cone_gap"] + V["wing_cone_len"] / 2
SLOPES = [-20, -15, -10, -5, 0, 5, 10, 15, 20]       # deg ; positif = l'aile étudiée (gauche) est côté AMONT
TWISTS = [0.0, -ALPHA / 2, -ALPHA, -1.5 * ALPHA]


def wing(twist, beta, beta_c):
    t, gam = math.radians(twist), beta - beta_c
    axle = (math.sin(t) * math.sin(gam), math.cos(t), math.sin(t) * math.cos(gam))
    tip = (L * math.cos(TOE) * math.cos(beta), Y0 + L * math.sin(TOE), HZ - L * math.cos(TOE) * math.sin(beta))
    c = tuple(p + OFF * a for p, a in zip(tip, axle))
    return axle, tip, c


def gaps(twist, beta, beta_c, slope):
    """Distance au sol z = y tan(slope) du bas de chaque bout du cône (extérieur, intérieur)."""
    axle, tip, c = wing(twist, beta, beta_c)
    n = (0.0, -math.sin(slope), math.cos(slope))
    out = []
    for k, r in ((1, R_OUT), (-1, R_IN)):
        e = tuple(p + k * LEN / 2 * a for p, a in zip(c, axle))
        an = sum(a * b for a, b in zip(axle, n))                       # le bord du disque le plus proche du sol
        out.append(sum(p * q for p, q in zip(e, n)) - r * math.sqrt(max(0.0, 1 - an * an)))
    return out


def solve(twist, slope, beta_c=None):
    f = lambda b: min(gaps(twist, b, b if beta_c is None else beta_c, slope))
    lo, hi = math.radians(-80), math.radians(89)
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if f(mid) > 0 else (lo, mid)
    beta = (lo + hi) / 2
    bc = beta if beta_c is None else beta_c
    g = gaps(twist, beta, bc, slope)
    axle, tip, c = wing(twist, beta, bc)
    lift = (abs(g[0] - g[1]))                                          # de combien le bout non porteur est décollé
    bearing = "génératrice" if lift < 0.5 else ("PETIT" if (g[0] < g[1]) == (R_OUT < R_IN) else "GRAND")
    return {"beta": beta, "bearing": bearing, "lift": lift, "toe": math.degrees(math.atan2(axle[0], axle[1])), "tip": tip, "c": c, "axle": axle}


def animate(twists):
    fig, axes = plt.subplots(1, len(twists), figsize=(13, 5.2))
    fig.subplots_adjust(left=0.02, right=0.98, top=0.84, bottom=0.03, wspace=0.05)
    fig.suptitle("Le long d'une pente, vue de l'arrière (pod droit, pente de -20 à +20 deg) : quel diamètre du cône porte ?", fontsize=11)
    seq = [20 * math.sin(2 * math.pi * k / 72) for k in range(72)]
    bcs = [solve(t, 0.0)["beta"] for t in twists]

    def update(k):
        slope = math.radians(seq[k])
        for ax, tw, bc in zip(axes, twists, bcs):
            ax.clear()
            left, right = solve(tw, slope, bc), solve(tw, -slope, bc)
            up, down = (left, right) if slope >= 0 else (right, left)
            ax.set_title("vrillage {:+.1f} deg\npente {:+.0f} deg ; amont : {} ; aval : {}".format(tw, seq[k], up["bearing"], down["bearing"]), fontsize=9)
            ax.plot([-900, 900], [-900 * math.tan(slope), 900 * math.tan(slope)], color="#777777", lw=3)
            ax.add_patch(plt.Rectangle((-V["pod_width"] / 2, HZ - V["wing_pivot_w"]), V["pod_width"], V["pod_thickness"], color="#d9d2c0"))
            ax.add_patch(plt.Rectangle((-55, 0), 110, 690, color="black"))
            for sg, w in ((1, left), (-1, right)):
                ax.plot([sg * Y0, sg * w["tip"][1]], [HZ, w["tip"][2]], color="#2e6fd6", lw=4)
                a, c = w["axle"], w["c"]
                ei, eo = (c[1] - LEN / 2 * a[1], c[2] - LEN / 2 * a[2]), (c[1] + LEN / 2 * a[1], c[2] + LEN / 2 * a[2])
                ux, uz = a[1], a[2]
                poly = [(ei[0] + R_IN * uz, ei[1] - R_IN * ux), (eo[0] + R_OUT * uz, eo[1] - R_OUT * ux), (eo[0] - R_OUT * uz, eo[1] + R_OUT * ux), (ei[0] - R_IN * uz, ei[1] + R_IN * ux)]
                ax.add_patch(plt.Polygon([(sg * x, z) for x, z in poly], color="#f2c200", ec="black"))
            ax.set_xlim(-900, 900)
            ax.set_ylim(-380, 1000)
            ax.set_aspect("equal")
            ax.set_xticks([])
            ax.set_yticks([])
    anim = FuncAnimation(fig, update, frames=len(seq), interval=80)
    path = os.path.join(OUT, "st13_cones.gif")
    anim.save(path, writer=PillowWriter(fps=12))
    plt.close(fig)
    return path


def main():
    os.makedirs(OUT, exist_ok=True)
    print("Cône {:.0f} / {:.0f} sur {:.0f} mm, grand diamètre {} : demi-angle {:.2f} deg ; bras de {:.0f} mm ouvert de {:.0f} deg ; axe de rotation à {:.0f} mm du sol".format(
        2 * BIG, 2 * SMALL, LEN, "à l'extérieur" if V["wing_cone_large_out"] else "à l'intérieur", ALPHA, L, V["wing_toe"], HZ))
    ok = True
    for tw in TWISTS:
        bc = solve(tw, 0.0)["beta"]
        print("\nVrillage {:+.2f} deg ; tombée de croisière {:.1f} deg".format(tw, math.degrees(bc)))
        print("  {:>10} {:>7} {:>12} {:>22} {:>14} {:>26} {:>14}".format("pente deg", "côté", "tombée deg", "bout du bras / planche", "diamètre", "autre bout décollé de mm", "pincement deg"))
        res = {}
        for sl in SLOPES:
            w = solve(tw, math.radians(sl), bc)
            res[sl] = w
            top = HZ - V["wing_pivot_w"] + V["pod_thickness"]
            print("  {:>+10.0f} {:>7} {:>12.1f} {:>22} {:>14} {:>26.1f} {:>+14.2f}".format(
                sl, "amont" if sl > 0 else ("aval" if sl < 0 else "plat"), math.degrees(w["beta"]),
                "au-dessus" if w["tip"][2] > top else "en dessous", w["bearing"], w["lift"], w["toe"]))
        good = res[10]["bearing"] == "PETIT" and res[-10]["bearing"] == "GRAND"
        print("  -> à 10 deg de pente : amont sur le {}, aval sur le {} : {}".format(res[10]["bearing"], res[-10]["bearing"], "CONFORME à l'intention" if good else "pas encore conforme"))
        first = next((sl for sl in SLOPES if sl > 0 and res[sl]["bearing"] == "PETIT"), None)
        print("  -> l'aile amont passe sur le petit diamètre à partir de {} de pente".format("{} deg".format(first) if first else "plus de 20 deg"))
        ok = ok and abs(min(gaps(tw, bc, bc, 0.0))) < 1e-6
    print("\nAnimation :", os.path.relpath(animate(TWISTS[:3]), os.path.join(HERE, "..", "..", "..")))
    print("\nst13_cone_contact : {}".format("contrôles passés" if ok else "ECART"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
