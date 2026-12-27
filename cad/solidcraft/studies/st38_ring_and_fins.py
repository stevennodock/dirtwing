"""st38 — Étude (temps 2) : ébauche de Skippy du 2026-12-27 (model/theoric/siege-selle.sc, non validée par Steven)
contre le vrai module de roulage : anneau des calles avant tournant autour du fût et nageoires arrière au flanc.

Cotes de Skippy ramenées au repère de l'assemblage : rien au-dessus de Z 545 dans un rayon de 420 mm autour du fût
(X 530) ; doigts d'entraînement à 94 mm du fût, descendant à Z 538 ; nageoires de X -600 à 320, du flanc Y 165 à une
demi-largeur de 285 (X 30) à 440 (bout arrière), crête 53 à 65 mm au-dessus du pont.
L'étude pose des gabarits EN MÉMOIRE sur le modèle léger, sans les supports dw-feet (à retirer dans cette ébauche),
relève les contacts sur le débattement du bras et des ailes, et n'enregistre rien.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import dw_common as dw  # noqa: E402

SRC = os.path.join(dw.MODEL_DIR, "light", "dirtWing-light.sc")
TUBE, DECK = 530.0, 534.0


def main():
    with dw.sc.headless(design=SRC, allow_paths=[dw.MODEL_DIR]) as d:
        b = dw.bodies(d)
        cyl = lambda n, z, dia, h: d.call("solid.cylinder", base=[TUBE, 0.0, z], axis=[0, 0, 1], diameter=dia, height=h, operation="new", body_name=n)
        # Deuxième passe (cotes de siege-selle-2.sc, Skippy, 2026-12-27) : pièces tournantes à Z 550 ou plus ; anneau et
        # doigts à moins de 120 mm du fût ; bras jamais à plus de 41 mm derrière l'axe du fût sur +/-25° de lacet.
        # Première passe (rayon 420 complet dès Z 545, doigts à Z 538) : roue 1 905 cm3, garde-roue 18 cm3, pont 62 cm3.
        cyl("st38-arms", 550.0, 840.0, 50.0)           # balayage des bras et plateaux : rayon 420, en avant de X 489
        d.call("solid.box", corner=[TUBE - 430.0, -430.0, 540.0], length=430.0 - 41.0, width=860.0, height=70.0, operation="cut", targets=["st38-arms"])
        cyl("st38-ring", 550.0, 240.0, 50.0)           # anneau et doigts : rayon 120
        for s, sg in (("l", 1.0), ("r", -1.0)):        # gabarit enveloppe d'une nageoire : boîte du flanc au bord, crête 65
            y = sorted((sg * 165.0, sg * 440.0))
            d.call("solid.box", corner=[-600.0, y[0], DECK - 22.0], length=920.0, width=y[1] - y[0], height=87.0, operation="new", body_name="st38-fin-" + s)
        new = ["st38-arms", "st38-ring", "st38-fin-l", "st38-fin-r"]
        mine = sorted(k for k in b if k.startswith("dw-") and not k.startswith("dw-feet-"))
        lims = [j for j in d.call("joint.list", summary=True, moving_only=True)["joints"] if j["name"] == "dw-j-pivot"][0]["values"][0]["limits"]
        worst = {}
        for k in range(7):
            a = lims[0] + (lims[1] - lims[0]) * k / 6
            d.call("joint.drive", joint="dw-j-pivot", value=a, quiet=True)
            for w in (0.0, -15.0, -30.0):
                for j in ("dw-j-wing-l", "dw-j-wing-r"):
                    d.call("joint.drive", joint=j, value=w, quiet=True)
                for i in d.call("inspect.interference", bodies=new, against=mine)["interferences"]:
                    if i["volume_mm3"] > 1:
                        key = (i["a"], i["b"])
                        if i["volume_mm3"] > worst.get(key, (0,))[0]:
                            worst[key] = (i["volume_mm3"], a, w, i["bbox"])
        for j in ("dw-j-wing-l", "dw-j-wing-r", "dw-j-pivot"):
            d.call("joint.drive", joint=j, value=0.0, quiet=True)
        if not worst:
            print("aucun contact")
        for (x, y), (vol, a, w, bb) in sorted(worst.items()):
            print("  {} / {} : {:.1f} cm3 au pire (bras {:+.0f}, ailes {:+.0f}) ; X {:.0f}..{:.0f}, Y {:.0f}..{:.0f}, Z {:.0f}..{:.0f}".format(
                x, y, vol / 1e3, a, w, bb["min"][0], bb["max"][0], bb["min"][1], bb["max"][1], bb["min"][2], bb["max"][2]))
    print("st38 : rien n'est enregistre")


if __name__ == "__main__":
    main()
