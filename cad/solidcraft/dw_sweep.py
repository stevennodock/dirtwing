# DirtWing / SolidCraft — volume BALAYÉ par le bras oscillant et la roue sur tout le débattement.
# Usage : py -3.13 cad/solidcraft/dw_sweep.py        (après dw_light.py, qui lit les maillages)
#
# Sert à la coque enveloppante du pod (dw04, échange 74) : la « gangue » doit entourer tout ce que le
# bras et la roue balaient, et ne laisser sortir que la roue par le haut. Pour chaque station u le
# long du pod (repère du pod : u vers l'avant depuis l'axe de pivot, w au-dessus de la BASE du pont),
# le script relève, sur toutes les inclinaisons du bras de la roue pendue à la planche au sol :
#   half : demi-largeur occupée ;
#   top  : hauteur atteinte par l'ensemble (la roue comprise) ;
#   w    : hauteur atteinte dans chaque bande de largeur BIN (|y| de j*BIN à (j+1)*BIN) : le toit de la
#          coque suit ce profil, haut près du moyeu, plus bas au-dessus des flancs du bras.
# Source : les maillages des composants détaillés, mis en cache par dw_light.read_component
# (model/light/<composant>.sc.mesh.pkl). Écrit model/dw_sweep.json, artefact régénérable.

import json
import math
import os
import pickle
import sys

import dw01_parameters
import dw_common as dw
import dw_rods
import dw04_pod

OUT = os.path.join(dw.MODEL_DIR, "dw_sweep.json")
STEP_DEG = 2.0
BIN = 10.0
NBIN = 24


def load(name):
    path = os.path.join(dw.MODEL_DIR, "light", name + ".sc.mesh.pkl")
    with open(path, "rb") as f:
        bodies = pickle.load(f)
    return sorted({(round(p[0], 0), round(abs(p[1]), 0), round(p[2], 0)) for b in bodies.values() for t in b["tris"] for p in t})


def table(v, arm, g, step):
    """{station: [half, top, [w par bande]]} ; station k couvre u de k*step à (k+1)*step."""
    pv, c0 = arm.pivot(), arm.a["pivot_above_base"]
    ths, cruise = dw04_pod.poses(v, arm, 2)
    n = int(math.ceil((ths[1] - ths[0]) / STEP_DEG))
    deltas = [math.radians(ths[0] + (ths[1] - ths[0]) * k / n - cruise) for k in range(n + 1)]
    pts = load("dw-swing") + load("dw-wheel")
    out = {}
    for dl in deltas:
        cs, sn = math.cos(dl), math.sin(dl)
        for x, y, z in pts:
            u0, w0 = x - pv[0], z - pv[2]
            u, w = u0 * cs - w0 * sn, c0 + u0 * sn + w0 * cs
            row = out.setdefault(int(math.floor(u / step)), [0.0, -1e9, [-1e9] * NBIN])
            if y > row[0]:
                row[0] = y
            if w > row[1]:
                row[1] = w
            j = min(NBIN - 1, int(y / BIN))
            if w > row[2][j]:
                row[2][j] = w
    return out


def tops(v, arm):
    """Dessus du BRAS (sans la roue) vu de profil, pour la membrane arrière qui repose dessus : par pose
    (roue pendue, croisière, planche au sol), [(u, w au-dessus de la base)] par tranche de 10 mm de u."""
    pv, c0 = arm.pivot(), arm.a["pivot_above_base"]
    ths, cruise = dw04_pod.poses(v, arm, 2)
    pts, out = load("dw-swing"), {}
    for key, th in (("droop", ths[0]), ("cruise", cruise), ("full", ths[1])):
        cs, sn, row = math.cos(math.radians(th - cruise)), math.sin(math.radians(th - cruise)), {}
        for x, y, z in pts:
            u0, w0 = x - pv[0], z - pv[2]
            u, w = u0 * cs - w0 * sn, c0 + u0 * sn + w0 * cs
            if -150.0 <= u < 300.0:
                k = int(math.floor(u / 10.0))
                row[k] = max(row.get(k, -1e9), w)
        out[key] = [[k * 10.0 + 5.0, round(w, 1)] for k, w in sorted(row.items())]
    return out


def low_full(v, arm):
    """Point le plus bas du BRAS (sans la roue) par rapport à la base du pod, planche au sol : il doit rester
    au-dessus (>= 0) pour que le dessous du pod soit le seul plan de glisse."""
    pv, c0 = arm.pivot(), arm.a["pivot_above_base"]
    ths, cruise = dw04_pod.poses(v, arm, 2)
    cs, sn = math.cos(math.radians(ths[1] - cruise)), math.sin(math.radians(ths[1] - cruise))
    return min(c0 + (x - pv[0]) * sn + (z - pv[2]) * cs for x, y, z in load("dw-swing"))


def main():
    v = {}
    with dw.sc.headless(design=None, allow_paths=[dw.MODEL_DIR]) as d:
        dw.set_parameters(d, dw01_parameters.PARAMS)
        v = dw.values(d)
    arm = dw_rods.Rods(v)
    g = dw04_pod.layout(v, arm)
    step = v["pod_shell_step"]
    t = table(v, arm, g, step)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump({"step": step, "bin": BIN, "top": tops(v, arm), "low_full": round(low_full(v, arm), 1), "stations": {str(k): [round(r[0], 1), round(r[1], 1), [round(max(x, -9999.0), 1) for x in r[2]]] for k, r in sorted(t.items())}}, f)
    for k, r in sorted(t.items()):
        print("u {:5.0f} a {:5.0f} : demi-largeur {:4.0f}, haut {:5.0f} ; par bande : {}".format(k * step, (k + 1) * step, r[0], r[1], " ".join("{:4.0f}".format(x) if x > -1e8 else "   ." for x in r[2][:19])))
    print("Planche au sol : point bas du bras a {:+.1f} mm de la base du pod".format(low_full(v, arm)))
    print("dw_sweep : {} stations ecrites dans {}".format(len(t), OUT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
