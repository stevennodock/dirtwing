# DirtWing — étude st22 : TALONS D'ACHILLE DES AILES sur le modèle léger (planche plate).
# Usage : DIRTWING_MODEL=light/dirtWing-light.sc py -3.13 cad/solidcraft/studies/st22_wing_heels.py
#
# Demande de Steven du 2026-12-25 (échange 109) : transposer le palan théorique (compression ET retenue,
# raisonnement dual dès le début). Étape 1 : poser les trois talons d'Achille et vérifier leur débattement
# sans collision. Le talon du BRAS OSCILLANT existe déjà (décision du 2026-12-23, étude st09 : talon coudé
# de swing_heel_len, horizontal planche au sol) ; il est dans l'enveloppe légère du bras. Restent les
# talons des deux AILES, dont l'axe est transversal, à l'avant, sous le pont : c'est l'objet de l'étude.
#
# Options comparées (un talon par aile, barreau rond théorique, cosse au bout) :
#   A  « arrière »  : talon dans le prolongement de la branche, vers l'arrière, longueur de la maquette ;
#   B  « vertical » : talon dressé à 90 deg au-dessus de l'axe, longueur de la maquette ;
#   C  « court »    : talon dressé, assez court pour rester DANS l'épaisseur du pont à plat.
# Pour chaque option : volume à ouvrir dans le pont, collisions avec la roue et le bras (trois poses du
# bras), le pied de mât, le mannequin ; dépassement au-dessus du pont ; course de la cosse.
# L'étude CONSTATE et n'enregistre rien. [H] = hypothèse de Claude.

import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import dw04_pod                              # noqa: E402
import dw05_wings                            # noqa: E402
import dw_common as dw                       # noqa: E402
import dw_rods                               # noqa: E402

HEEL_REF = 144.0        # talon des ailes dans la maquette théorique (pt_statique : calculé pour ses propres cotes)
BAR_D, EYE_R, EYE_W = 20.0, 11.0, 16.0       # [H] barreau du talon, cosse (rayon, largeur)
DROPS = (0.0, 15.0, 30.0)
N = "st22-"


def options(v):
    short = v["pod_thickness"] - v["wing_pivot_w"] - EYE_R - 4.0      # la cosse reste 4 mm sous le dessus du pont, aile à plat
    return [("A", "arriere, {:.0f} mm".format(HEEL_REF), 0.0, HEEL_REF, 74.0),
            ("B", "vertical, {:.0f} mm".format(HEEL_REF), 90.0, HEEL_REF, 45.0),
            ("C", "vertical court, {:.0f} mm".format(short), 90.0, short, 45.0)]


def tip(alpha, length, beta):
    """(du, dw) de la cosse par rapport à l'axe de l'aile, pour une tombée beta (deg). alpha : 0 = vers l'arrière, 90 = dressé."""
    a, b = math.radians(alpha), math.radians(beta)
    u, w = -length * math.cos(a), length * math.sin(a)
    return u * math.cos(b) + w * math.sin(b), -u * math.sin(b) + w * math.cos(b)


def build(d, fr, hub, key, alpha, length, y, beta):
    names = []
    du, dw_ = tip(alpha, length, beta)
    for sg, side in ((1, "l"), (-1, "r")):
        n = "{}{}-{}-{:.0f}".format(N, key, side, beta)
        d.call("solid.cylinder", name=n, body_name=n, base=fr.point(hub[0], sg * y, hub[2]), axis=fr.vector(du / length, 0.0, dw_ / length),
               diameter=BAR_D, height=length, operation="new")
        d.call("solid.cylinder", name=n + "-eye", base=fr.point(hub[0] + du, sg * y - EYE_W / 2, hub[2] + dw_), axis=[0, 1, 0],
               diameter=2 * EYE_R, height=EYE_W, operation="join", targets=[n])
        names.append(n)
    return names


def main():
    with dw.open_model() as d:
        v = dw.values(d)
        arm = dw_rods.Rods(v)
        g = dw04_pod.layout(v, arm)
        fr, hub, T = dw04_pod.Frame(arm), dw05_wings.hub(v, g), v["pod_thickness"]
        b = dw.bodies(d)
        group = lambda p: sorted(x for x in b if x.startswith(p))
        deck, wheel, swing, mast, pilot = ["dw-pod-shell"], group("dw-wheel-"), group("dw-swing-"), group("dw-mast-"), group("dw-pilot-")
        ths, cruise = dw04_pod.poses(v, arm)
        lim = [ths[0] - cruise, ths[-1] - cruise]                      # butées du pivot, comme dans dw07 (0 = croisière)
        arm_poses = (("roue pendue", lim[0]), ("croisiere", 0.0), ("planche au sol", lim[1]))
        print("Axe des ailes : u = {:.0f} mm devant le pivot (X = {:.0f}), w = {:.1f} ; moyeu de |y| = {:.0f} a {:.0f} ; passage de roue jusqu'a u = {:.0f}, demi-largeur {:.0f} ; pont epais de {:.0f}".format(
            hub[0], fr.point(hub[0], 0, 0)[0], hub[2], hub[1] - v["wing_arm_w"] / 2, g["notch"] - dw05_wings.HUB_GAP, g["u_wheel"], g["slot"], T))
        print("Talon du bras oscillant (deja modelise) : {:.0f} mm, releve de {:.1f} deg".format(v["swing_heel_len"], v["swing_heel_rise"]))
        rows = []
        for key, label, alpha, length, y in options(v):
            cut, over, hit = 0.0, -1e9, {"roue": 0.0, "bras": 0.0, "mat": 0.0, "mannequin": 0.0}
            where = {}
            names = []
            for beta in DROPS:
                mine = build(d, fr, hub, key, alpha, length, y, beta)
                names += mine
                du, dw_ = tip(alpha, length, beta)
                over = max(over, hub[2] + dw_ + EYE_R - T)
                cut = max(cut, sum(x[0] for x in dw04_pod.hits(d, mine[:1], deck)))
                for what, against in (("mat", mast), ("mannequin", pilot)):
                    h = dw04_pod.hits(d, mine, against)
                    if h and sum(x[0] for x in h) > hit[what]:
                        hit[what], where[what] = sum(x[0] for x in h), "tombee {:.0f} : {}".format(beta, h[0][2] if h[0][1] in mine else h[0][1])
            for pose, val in arm_poses:
                d.call("joint.drive", joint="dw-j-pivot", value=val)
                for what, against in (("roue", wheel), ("bras", swing)):
                    h = dw04_pod.hits(d, names, against)
                    if h and sum(x[0] for x in h) > hit[what]:
                        hit[what], where[what] = sum(x[0] for x in h), "{} : {}".format(pose, h[0][2] if h[0][1] in names else h[0][1])
            d.call("joint.drive", joint="dw-j-pivot", value=0.0)
            t0, t1 = tip(alpha, length, DROPS[0]), tip(alpha, length, DROPS[-1])
            rows.append((key, label, y, cut, over, hit, where, (t1[0] - t0[0], t1[1] - t0[1])))
            d.call("appearance.assign", bodies=names, color="#e03030")
            cam = {"target": fr.point(hub[0] - 60.0, 0.0, T + 40.0), "yaw": math.radians(215), "pitch": math.radians(24), "distance": 1300}
            dw.screenshot(d, "st22_talon_{}.png".format(key), camera=cam, view=None)
            dw.delete_features(d, N)
        print()
        print("Option | talon | a |y| | pont a ouvrir (cm3, par aile) | depasse le dessus du pont (mm) | course de la cosse de 0 a 30 deg (avant, haut) | roue | bras | pied de mat | mannequin (cm3)")
        for key, label, y, cut, over, hit, where, course in rows:
            print("{} | {} | {:.0f} | {:.1f} | {:+.0f} | {:+.0f}, {:+.0f} | {:.1f} | {:.1f} | {:.1f} | {:.1f}".format(
                key, label, y, cut / 1e3, over, course[0], course[1], hit["roue"] / 1e3, hit["bras"] / 1e3, hit["mat"] / 1e3, hit["mannequin"] / 1e3))
            for k, w in where.items():
                print("      {} : {}".format(k, w))
        print("Rien n'est enregistre. Captures : model/st22_talon_<option>.png (talons en rouge, aux trois tombees)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
