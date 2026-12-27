"""st37 — Étude (temps 2) : pose du pied arrière choisie par Steven le 2026-12-26 à 23 h 39
(capture model/theoric/PiedArrierre2026-12-26 233935.png, relevée dans siege-tire-fesse.sc ouvert dans l'application).

Relevé dans le repère de Skippy (origine au fût, pont à Z -276) : pi-pied-d-os X -983..-840, Y 59..352, Z -275..-185.
Repère de l'assemblage : X + 530, Z + 810 -> X -453..-310, Y 59..352, Z 535..625 : pied en travers sur la bande GAUCHE,
entre le pivot du bras (X -551) et la roue. L'étude pose l'emprise du pied EN MÉMOIRE sur le modèle léger, relève les
contacts avec le bras, la roue et le garde-roue sur tout le débattement, et n'enregistre rien.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import dw_common as dw  # noqa: E402

SRC = os.path.join(dw.MODEL_DIR, "light", "dirtWing-light.sc")
X0, X1, Y0, Y1, DECK = -453.0, -310.0, 59.0, 352.0, 534.0


def main():
    with dw.sc.headless(design=SRC, allow_paths=[dw.MODEL_DIR]) as d:
        b = dw.bodies(d)
        # trois tranches du pied : au-dessus de l'ouverture du bras, sur la bande pleine, en porte-à-faux
        parts = {"st37-inboard": (Y0, 122.0), "st37-strip": (122.0, 165.0), "st37-outboard": (165.0, Y1)}
        for name, (a, c) in parts.items():
            d.call("solid.box", corner=[X0, a, DECK], length=X1 - X0, width=c - a, height=90.0, operation="new", body_name=name)
        d.call("solid.box", corner=[X0, Y0, DECK], length=X1 - X0, width=122.0 - Y0, height=25.0, operation="new", body_name="st37-inboard-sole")
        new = list(parts) + ["st37-inboard-sole"]
        mine = sorted(k for k in b if k.startswith(("dw-swing-", "dw-wheel", "dw-guard-", "dw-feet-")))
        lims = [j for j in d.call("joint.list", summary=True, moving_only=True)["joints"] if j["name"] == "dw-j-pivot"][0]["values"][0]["limits"]
        print("Pied : X {:.0f}..{:.0f}, Y {:.0f}..{:.0f} ; butees du bras {:+.1f}..{:+.1f}".format(X0, X1, Y0, Y1, *lims))
        for k in range(9):
            a = lims[0] + (lims[1] - lims[0]) * k / 8
            d.call("joint.drive", joint="dw-j-pivot", value=a, quiet=True)
            r = [i for i in d.call("inspect.interference", bodies=new, against=mine)["interferences"] if i["volume_mm3"] > 1]
            top = max((dw.bbox(v)[5] for n, v in dw.bodies(d).items() if n.startswith("dw-swing-") and dw.bbox(v)[3] > X0 and dw.bbox(v)[0] < X1), default=0)
            print("  bras {:+6.1f} : ".format(a) + ("aucun contact" if not r else " ; ".join("{}/{} {:.1f} cm3 (Z {:.0f}..{:.0f})".format(
                i["a"], i["b"], i["volume_mm3"] / 1e3, i["bbox"]["min"][2], i["bbox"]["max"][2]) for i in r)))
        d.call("joint.drive", joint="dw-j-pivot", value=0.0, quiet=True)
        for n, v in sorted(dw.bodies(d).items()):
            bb = dw.bbox(v)
            if n.startswith(("dw-swing-", "dw-guard-", "dw-wheel")) and bb[3] > X0 - 60 and bb[0] < X1 + 60 and bb[5] > DECK - 5:
                print("  voisin en croisiere : {} X {:.0f}..{:.0f}, Y {:.0f}..{:.0f}, Z {:.0f}..{:.0f}".format(n, bb[0], bb[3], bb[1], bb[4], bb[2], bb[5]))
        d.call("appearance.assign", bodies=new, color="#e07a2f", opacity=0.8)
        dw.screenshot(d, "st37_pied_arriere_top.png", view="top")
    print("st37 : rien n'est enregistre")


if __name__ == "__main__":
    main()
