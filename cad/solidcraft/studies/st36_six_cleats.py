"""st36 — Étude d'options (temps 2) : supports des six calles de pied (décision de Steven relayée par Skippy, 2026-12-26 :
calles en miroir, 20° de lacet, 30° de gîte du pied entier, changement de pied avant à chaque bord).

Zones des chevilles (repère de l'assemblage, axe de roue en 0, fût à X 530), symétriques gauche / droite :
  avant   : X 470 à 790, Y +/-175, pied à 15° vers l'intérieur ;
  au près : X 710 à 790, Y +/-60, direction de 15 à 45° ;
  arrière : X -130 à +110, Y +/-245, pied en travers.
Efforts par calle (Skippy, enveloppe sans coefficient) : 1 900 N vers le bas, 750 N de côté, 500 N vers le haut.

L'étude lit model/releve_pose_steven_20261226.sc, dessine EN MÉMOIRE les supports de principe (deux consoles arrière,
deux consoles avant, une platine commune sous les calles du près et le fût), relève les collisions sur le débattement
du bras, des ailes et du pied de mât, chiffre la tenue des bandes pleines, écrit des captures et n'enregistre rien.
Emprise d'un pied autour de la cheville [relevé de Skippy] : 90 mm vers le talon, 205 mm vers les orteils, 80 mm de large de part et d'autre.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import dw_common as dw  # noqa: E402

SRC = os.path.join(dw.MODEL_DIR, "releve_pose_steven_20261226.sc")
HEEL, TOE, SIDE, MARGIN = 90.0, 205.0, 80.0, 15.0
T = 12.0                       # épaisseur des supports [H]
# Premier essai : supports jusqu'au bout des orteils (X 1010) -> 41 à 47 cm3 en commun avec les cônes, ailes à -30°.
# Aile relevée, le cône monte au-dessus du pont à partir de X 950 (Y 45 à 191, jusqu'à Z 765) : les supports, et les
# orteils du pilote, doivent s'arrêter avant.
X_FRONT = 935.0                # limite avant des supports : 15 mm devant le balayage des cônes
DOWN, LAT, UP = 1900.0, 750.0, 500.0


def box(d, name, lo, hi, color="#2e9e5b"):
    d.call("solid.box", name=name, corner=lo, length=hi[0] - lo[0], width=hi[1] - lo[1], height=hi[2] - lo[2], operation="new", body_name=name)
    d.call("appearance.assign", bodies=[name], color=color, opacity=0.8)


def hits(d, a, b):
    r = d.call("inspect.interference", bodies=a, against=b)["interferences"]
    return [(i["volume_mm3"] / 1e3, i["a"], i["b"]) for i in r if i["volume_mm3"] > 1]


def strip_check(lever):
    """Bande pleine de 43 x 60 en caisson, peau de verre de 1,5 mm [H] ; console au milieu d'une ouverture d'1 m."""
    w, h, t, span = 0.043, 0.060, 0.0015, 1.02
    torque = DOWN * lever + LAT * 0.045
    area, per = w * h, 2 * (w + h)
    tau = torque / (2 * area * t) / 1e6
    out = []
    for g in (4e9, 8e9):       # fibres à 0/90 puis à +/-45 [H]
        twist = (torque / 2) * (span / 2) / (g * 4 * area ** 2 * t / per)
        out.append((math.degrees(twist), twist * lever * 1e3))
    return torque, tau, out


def main():
    with dw.sc.headless(design=SRC, allow_paths=[dw.MODEL_DIR]) as d:
        b = dw.bodies(d)
        pod = dw.bbox(b["dw-pod-shell"])
        half, deck = pod[4], 534.0
        z0 = deck + 14.0       # au-dessus du bossage du pont (12 mm au fût)
        new = []
        for s, sg in (("l", 1.0), ("r", -1.0)):
            ys = lambda a, c: sorted((sg * a, sg * c))
            # arrière : pied en travers, talon vers la roue ; la console déborde de la bande et s'y appuie sur 150 mm de plus à chaque bout
            y = ys(122.0, 245.0 + TOE + MARGIN)
            box(d, "st36-rear-" + s, [-130.0 - SIDE - 150.0, y[0], deck], [110.0 + SIDE + 150.0, y[1], deck + T])
            # avant : pied presque dans l'axe
            y = ys(175.0 - SIDE - MARGIN, 175.0 + SIDE + MARGIN)
            box(d, "st36-front-" + s, [470.0 - HEEL - MARGIN, y[0], z0], [X_FRONT, y[1], z0 + T])
            new += ["st36-rear-" + s, "st36-front-" + s]
        # platine commune : calles du près (cheville Y +/-60) et embase large du fût, jusqu'au bois plein au-delà de Y +/-85
        box(d, "st36-plate", [530.0 - 60.0, -150.0, z0], [X_FRONT, 150.0, z0 + T], "#d9a21b")
        new.append("st36-plate")
        for k in new:
            bb = dw.bbox(dw.bodies(d)[k])
            print("  {} : X {:.0f}..{:.0f}, Y {:.0f}..{:.0f}, Z {:.0f}..{:.0f}".format(k, bb[0], bb[3], bb[1], bb[4], bb[2], bb[5]))
        print("Planche : Y +/-{:.0f}, X {:.0f}..{:.0f} ; debord des consoles arriere {:.0f} mm, avant jusqu'a {:.0f} mm".format(half, pod[0], pod[3], 245 + TOE + MARGIN - half, 175 + SIDE + MARGIN - 85))
        jl = {j["name"]: j["values"][0]["limits"] for j in d.call("joint.list", summary=True, moving_only=True)["joints"] if j["name"] in ("dw-j-pivot", "sa-lacet", "sa-gite")}
        lims = jl["dw-j-pivot"]
        mine = sorted(k for k in b if k.startswith("dw-") and k != "dw-pod-shell")
        mast = sorted(k for k in b if k.startswith("sa-") and k not in ("sa-pied-socle", "sa-pied-cable"))
        worst = {}
        for a in [lims[0] + (lims[1] - lims[0]) * k / 6 for k in range(7)]:
            d.call("joint.drive", joint="dw-j-pivot", value=a, quiet=True)
            for w in (0.0, -15.0, -30.0):
                for j in ("dw-j-wing-l", "dw-j-wing-r"):
                    d.call("joint.drive", joint=j, value=w, quiet=True)
                for v, x, y in hits(d, new, mine):
                    worst[(x, y)] = max(worst.get((x, y), (0,))[0], v), a, w
        for j in ("dw-j-wing-l", "dw-j-wing-r", "dw-j-pivot"):
            d.call("joint.drive", joint=j, value=0.0, quiet=True)
        print("Supports contre bras, roue, garde-roue, ailes et cones (7 positions du bras x 3 des ailes) : " + (
            "aucun contact" if not worst else " ; ".join("{}/{} {:.1f} cm3 (bras {:+.0f}, ailes {:+.0f})".format(k[0], k[1], *v) for k, v in sorted(worst.items(), key=lambda q: -q[1][0])[:8])))
        seen = {}
        for lac in (jl["sa-lacet"][0], 0.0, jl["sa-lacet"][1]):
            d.call("joint.drive", joint="sa-lacet", value=lac, quiet=True)
            for gi in (-30.0, 0.0, 30.0):
                d.call("joint.drive", joint="sa-gite", value=gi, quiet=True)
                for v, x, y in hits(d, new, mast):
                    seen[(x, y)] = max(seen.get((x, y), (0,))[0], v), lac, gi
        print("Supports contre le pied de mat de Skippy (lacet {:+.0f}..{:+.0f} du fichier actuel, gite +/-30) : ".format(*jl["sa-lacet"]) + (
            "aucun contact" if not seen else " ; ".join("{}/{} {:.1f} cm3 (lacet {:+.0f}, gite {:+.0f})".format(k[0], k[1], *v) for k, v in sorted(seen.items(), key=lambda q: -q[1][0])[:8])))
        print("Cheville la plus en avant possible, orteils hors du balayage des cones : X {:.0f} (soit {:+.0f} dans le repere du fut), au lieu de 790 (+260)".format(X_FRONT - TOE, X_FRONT - TOE - 530.0))
        print("Tenue de la bande pleine sous une console arriere [calcul d'ordre de grandeur, hypotheses de materiau] :")
        for name, lever in (("cheville a 245 mm de l'axe", 0.245 - 0.1435), ("appui en bout de pied, a 450 mm", 0.450 - 0.1435)):
            tq, tau, out = strip_check(lever)
            print("  {} : couple {:.0f} N.m, cisaillement {:.0f} MPa, vrillage {:.1f} deg ({:.0f} mm au pied) fibres a 0/90, {:.1f} deg ({:.0f} mm) a +/-45".format(
                name, tq, tau, out[0][0], out[0][1], out[1][0], out[1][1]))
        hide = [k for k in dw.bodies(d) if k.startswith(("pi-", "sa-aile", "sa-voile"))]
        d.call("browser.visibility", items=hide, visible=False)
        dw.screenshot(d, "st36_calles_top.png", view="top")
        dw.screenshot(d, "st36_calles_iso.png", view=None, camera={"target": [150, 0, 540], "yaw": math.radians(35), "pitch": math.radians(35), "distance": 2600})
    print("st36 : rien n'est enregistre")


if __name__ == "__main__":
    main()
