# DirtWing / SolidCraft — ÉTUDE : bras à cinq joncs carbone serrés par des cadres aluminium.
# Usage : py -3.13 cad/solidcraft/studies/st07_clamped_rods.py      (Python pur, n'ouvre pas le modèle)
#
# Idée de Steven (2026-12-22) : plus de connecteurs collés ; de chaque côté de la roue, cinq
# joncs carbone PLEINS, droits et d'un seul tenant (quatre longerons et la quille), enserrés à
# chaque station par des demi-platines aluminium usinées et leurs entretoises, qui font aussi les
# liaisons transversales. Plus de diagonales ni de montants en carbone.
#
# Ce que l'étude compare, pour UN flanc (un côté de la roue), dans le plan du bras :
# - le treillis collé du modèle (dw03) : tubes, montants, deux diagonales ;
# - le bras à joncs : sans diagonale, l'effort tranchant passe par la FLEXION des joncs entre
#   deux cadres (poutre échelle). Variantes : diamètre des joncs, nombre de cadres.
# Elle donne la flèche à l'axe de roue, la contrainte maxi dans le carbone, la masse de carbone.
#
# HYPOTHÈSES (à valider) : effort de 1766 N par côté à l'axe de roue, perpendiculaire au bras
# (estimation à 3 g, monoroue seule, échange 27) ; platine de pivot encastrée ; platine d'axe et
# cadres alu infiniment raides ; modules : 110 GPa pour un tube, 130 GPa pour un jonc pultrudé ;
# masse volumique 1,6. Le modèle est plan : il ne dit rien de la tenue latérale ni de la torsion.

import math
import sys

import numpy as np

LOAD = 1766.0                      # N par côté
L_FIX, S_PLATE = 540.0, 60.0       # entrée de la platine de pivot ; sortie arrière de la platine d'axe
H_AXLE, H_PIVOT, L_ARM, KEEL = 23.0, 55.0, 600.0, 20.0
RHO = 1.6e-3
RIGID = (1e9, 1e12)                # EA, EI d'une pièce alu tenue pour infiniment raide


def tube(d, wall, e):
    a = math.pi * (d ** 2 - (d - 2 * wall) ** 2) / 4
    i = math.pi * (d ** 4 - (d - 2 * wall) ** 4) / 64
    return {"ea": e * a, "ei": e * i, "a": a, "i": i, "d": d, "e": e}


def chord_h(name, s):
    h = H_AXLE + (H_PIVOT - H_AXLE) * s / L_ARM
    return {"T": h, "B": -h, "K": -h - KEEL}[name]


def solve(stations, sec, count, diagonals=None, post=None):
    """stations : abscisses des cadres entre les deux platines ; sec : section d'un longeron ;
    count : nombre de longerons par membrure {T, B, K} ; diagonals : section d'une diagonale
    (treillis) ; post : section d'un montant (None = cadre rigide)."""
    xs = [S_PLATE] + list(stations) + [L_FIX]
    nodes, elems = {}, []

    def node(key, x, y):
        nodes.setdefault(key, (len(nodes), x, y))
        return key
    for k, s in enumerate(xs):
        for c in "TBK":
            node((c, k), s, chord_h(c, s))
    for k in range(len(xs) - 1):
        for c in "TBK":
            elems.append(((c, k), (c, k + 1), sec["ea"] * count[c], sec["ei"] * count[c], ("chord", c, k)))
    load = node("load", 0.0, 0.0)
    for c in "TBK":                                                # platine d'axe : rigide
        elems.append((load, (c, 0), RIGID[0], RIGID[1], None))
    for k in range(1, len(xs) - 1):                                # cadres ou montants
        ea, ei = (post["ea"] * 2, post["ei"] * 2) if post else RIGID
        elems.append((("T", k), ("B", k), ea, ei, None))
        elems.append((("B", k), ("K", k), ea, ei, None))
    if diagonals:                                                  # une diagonale par maille et par panneau, deux panneaux
        for k in range(1, len(xs) - 1):
            a, b = (("B", k), ("T", k + 1)) if k % 2 else (("T", k), ("B", k + 1))
            elems.append((a, b, diagonals["ea"] * 2, diagonals["ei"] * 2, ("diag", "", k)))
    n = len(nodes)
    K, F = np.zeros((3 * n, 3 * n)), np.zeros(3 * n)
    kept = []
    for a, b, ea, ei, tag in elems:
        ia, xa, ya = nodes[a]
        ib, xb, yb = nodes[b]
        ln = math.hypot(xb - xa, yb - ya)
        c, s = (xb - xa) / ln, (yb - ya) / ln
        k1, k2, k3, k4 = ea / ln, 12 * ei / ln ** 3, 6 * ei / ln ** 2, 4 * ei / ln
        kl = np.array([[k1, 0, 0, -k1, 0, 0], [0, k2, k3, 0, -k2, k3], [0, k3, k4, 0, -k3, k4 / 2],
                       [-k1, 0, 0, k1, 0, 0], [0, -k2, -k3, 0, k2, -k3], [0, k3, k4 / 2, 0, -k3, k4]])
        t = np.zeros((6, 6))
        for o in (0, 3):
            t[o:o + 3, o:o + 3] = [[c, s, 0], [-s, c, 0], [0, 0, 1]]
        dof = [3 * ia, 3 * ia + 1, 3 * ia + 2, 3 * ib, 3 * ib + 1, 3 * ib + 2]
        K[np.ix_(dof, dof)] += t.T @ kl @ t
        kept.append((dof, kl, t, tag))
    F[3 * nodes[load][0] + 1] = LOAD
    fixed = [3 * nodes[(c, len(xs) - 1)][0] + q for c in "TBK" for q in range(3)]
    free = [q for q in range(3 * n) if q not in fixed]
    u = np.zeros(3 * n)
    u[free] = np.linalg.solve(K[np.ix_(free, free)], F[free])
    worst = {"chord": (0.0, 0.0, 0.0), "diag": (0.0, 0.0, 0.0)}
    for dof, kl, t, tag in kept:
        if not tag:
            continue
        f = kl @ t @ u[dof]
        kind, c, _ = tag
        m = count[c] if kind == "chord" else 2
        s_ = sec if kind == "chord" else diagonals
        axial, moment = abs(f[0]) / m, max(abs(f[2]), abs(f[5])) / m
        stress = axial / s_["a"] + moment * s_["d"] / 2 / s_["i"]
        if stress > worst[kind][0]:
            worst[kind] = (stress, axial, moment)
    return u[3 * nodes[load][0] + 1], worst


def main():
    count = {"T": 2, "B": 2, "K": 1}
    length = 5 * 750.0                                             # cinq longerons d'un seul tenant, par côté
    rows = []
    t14 = tube(14, 1.5, 110e3)
    f, w = solve([120, 285], t14, count, diagonals=tube(10, 1, 110e3), post=tube(8, 1, 110e3))
    rows.append(("Treillis colle du modele (tubes 14 x 1,5, deux diagonales)", f, w, length * t14["a"] * RHO, None))
    f, w = solve([120, 285], t14, count, post=tube(8, 1, 110e3))
    rows.append(("Le meme SANS ses diagonales (pour memoire)", f, w, length * t14["a"] * RHO, None))
    for d in (10, 12, 14):
        rod = tube(d, d / 2, 130e3)
        for label, st in (("2 cadres", [120, 285]), ("3 cadres", [165, 290, 415]), ("4 cadres", [140, 240, 340, 440])):
            f, w = solve(st, rod, count)
            rows.append(("Joncs pleins de {} mm, {}".format(d, label), f, w, length * rod["a"] * RHO, len(st)))
    print("Un flanc, {:.0f} N a l'axe de roue, platine de pivot encastree".format(LOAD))
    print("{:<62}{:>9}{:>12}{:>14}{:>11}".format("", "fleche", "contrainte", "dont flexion", "carbone"))
    print("{:<62}{:>9}{:>12}{:>14}{:>11}".format("", "mm", "MPa", "N.m / jonc", "g / cote"))
    for label, f, w, mass, _ in rows:
        print("{:<62}{:>9.2f}{:>12.0f}{:>14.1f}{:>11.0f}".format(label, f, w["chord"][0], w["chord"][2] / 1000, mass))
    return 0


if __name__ == "__main__":
    sys.exit(main())
