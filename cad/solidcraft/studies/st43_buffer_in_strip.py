"""st43 — Étude (temps 2) : tampon de détente COUCHÉ dans la bande pleine (décision de Steven, 2026-12-27, échange 170).

La sangle monte du flanc du bras (attache à 400 mm du pivot), entre dans la bande par une lumière du dessous, tourne
de 52° sur un axe de renvoi (X -126) et file vers l'avant dans un tube noyé au milieu de la bande ; le tampon (D30 x 120
[H]) est enfilé sur la sangle entre une cloison (côté renvoi) et la rondelle de bout.
L'étude vérifie EN MÉMOIRE, sur le modèle léger, que le logement tient dans la matière de la bande (parois restantes),
qu'il ne débouche dans aucune autre cavité, et que rien ne touche le bras, la roue ni le garde-roue. Rien n'est enregistré.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import dw_common as dw  # noqa: E402

SRC = os.path.join(dw.MODEL_DIR, "light", "dirtWing-light.sc")
DECK, BOTTOM = 534.0, 474.0
X_PIN, X_END, TUBE_D = -126.0, 60.0, 34.0            # tube : du renvoi à 20 mm au-delà de la rondelle au repos
Y_AXIS, Z_AXIS = 143.5, 504.0


def main():
    with dw.sc.headless(design=SRC, allow_paths=[dw.MODEL_DIR]) as d:
        b = dw.bodies(d)
        # tranches de mesure : où est la matière de la bande, à trois abscisses du logement
        for x in (X_PIN - 20.0, (X_PIN + X_END) / 2, X_END):
            d.call("solid.box", corner=[x, 60.0, BOTTOM - 20.0], length=1.0, width=160.0, height=100.0, operation="new", body_name="st43-slice{:.0f}".format(abs(x)))
            r = [i for i in d.call("inspect.interference", bodies=["st43-slice{:.0f}".format(abs(x))], against=["dw-pod-shell"])["interferences"]]
            for i in r:
                print("  tranche X {:.0f} : matiere Y {:.1f}..{:.1f}, Z {:.1f}..{:.1f}, {:.0f} mm2".format(x, i["bbox"]["min"][1], i["bbox"]["max"][1], i["bbox"]["min"][2], i["bbox"]["max"][2], i["volume_mm3"]))
        new = []
        for s, sg in (("l", 1.0), ("r", -1.0)):
            n = "st43-tube-" + s
            d.call("solid.cylinder", base=[X_PIN, sg * Y_AXIS, Z_AXIS], axis=[1, 0, 0], diameter=TUBE_D, height=X_END - X_PIN, operation="new", body_name=n)
            m = "st43-slot-" + s                       # lumière du dessous : 12 x 40, traverse la peau basse jusqu'au tube
            d.call("solid.box", corner=[X_PIN - 30.0, sg * Y_AXIS - 6.0, BOTTOM - 10.0], length=40.0, width=12.0, height=Z_AXIS - BOTTOM + 10.0, operation="new", body_name=m)
            new += [n, m]
        vol = math.pi * TUBE_D ** 2 / 4 * (X_END - X_PIN)
        r = d.call("inspect.interference", bodies=new, against=["dw-pod-shell"])["interferences"]
        for i in r:
            print("  {} dans la planche : {:.1f} cm3 (tube entier : {:.1f} cm3)".format(i["a"], i["volume_mm3"] / 1e3, vol / 1e3))
        if not r:
            print("  aucun volume commun rendu pour le tube : piege connu de inspect.interference, voir les tranches")
        mine = sorted(k for k in b if k.startswith(("dw-swing-", "dw-wheel", "dw-guard-", "dw-wing-")))
        lims = [j for j in d.call("joint.list", summary=True, moving_only=True)["joints"] if j["name"] == "dw-j-pivot"][0]["values"][0]["limits"]
        worst = {}
        for k in range(9):
            d.call("joint.drive", joint="dw-j-pivot", value=lims[0] + (lims[1] - lims[0]) * k / 8, quiet=True)
            for i in d.call("inspect.interference", bodies=new, against=mine)["interferences"]:
                if i["volume_mm3"] > 1:
                    worst[(i["a"], i["b"])] = max(worst.get((i["a"], i["b"]), 0), i["volume_mm3"])
        print("Logement contre bras, roue, garde-roue, ailes (9 positions) : " + ("aucun contact" if not worst else str({k: round(v / 1e3, 1) for k, v in worst.items()})))
        print("Parois restantes si la bande va de Y 122 a 165 et de Z 474 a 534 : {:.1f} mm de chaque cote, {:.1f} mm dessus et dessous".format(
            (43.0 - TUBE_D) / 2, (60.0 - TUBE_D) / 2))
    print("st43 : rien n'est enregistre")


if __name__ == "__main__":
    main()
