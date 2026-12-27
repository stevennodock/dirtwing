"""st42 — Étude (temps 2) : butée de détente retenue par Steven le 2026-12-27 (échange 167) : deux sangles de
débattement non élastiques, une par flanc du bras, avec un tampon long en compression (étude st41, option 3).

Variante A testée ici : la sangle part d'une boucle textile passée dans le flanc du bras, à 400 mm du pivot, monte
dans un fourreau à travers la bande pleine (X -126, milieu de la bande) et se termine au-dessus du pont par une
rondelle ; le tampon (polyuréthane cellulaire, diamètre 44, hauteur 100 [H]) est pris entre la rondelle et une
platine posée sur le pont. La bande travaille en compression pure, sans torsion.
L'étude pose les gabarits fixes EN MÉMOIRE sur le modèle léger, relève les contacts avec le bras, la roue et le
garde-roue sur tout le débattement, donne les jeux, et n'enregistre rien.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import dw_common as dw  # noqa: E402

SRC = os.path.join(dw.MODEL_DIR, "light", "dirtWing-light.sc")
PIVOT_X, PIVOT_Z, DECK, BOTTOM = -551.2, 582.0, 534.0, 474.0
R_ARM, X_ANCHOR, Y_ANCHOR = 400.0, -126.0, 143.5
BUF_D, BUF_H, PLATE, WASHER = 44.0, 100.0, 4.0, 4.0


def main():
    with dw.sc.headless(design=SRC, allow_paths=[dw.MODEL_DIR]) as d:
        b = dw.bodies(d)
        new = []
        for s, sg in (("l", 1.0), ("r", -1.0)):
            y = sg * Y_ANCHOR
            for n, z, dia, h in (("plate", DECK, 60.0, PLATE), ("buffer", DECK + PLATE, BUF_D, BUF_H), ("washer", DECK + PLATE + BUF_H, 40.0, WASHER),
                                 ("sleeve", BOTTOM - 2.0, 14.0, DECK - BOTTOM + 2.0)):
                name = "st42-{}-{}".format(n, s)
                d.call("solid.cylinder", base=[X_ANCHOR, y, z], axis=[0, 0, 1], diameter=dia, height=h, operation="new", body_name=name)
                new.append(name)
        mine = sorted(k for k in b if k.startswith(("dw-swing-", "dw-wheel", "dw-guard-")))
        lims = [j for j in d.call("joint.list", summary=True, moving_only=True)["joints"] if j["name"] == "dw-j-pivot"][0]["values"][0]["limits"]
        worst, gap = {}, 1e9
        for k in range(13):
            a = lims[0] + (lims[1] - lims[0]) * k / 12
            d.call("joint.drive", joint="dw-j-pivot", value=a, quiet=True)
            for i in d.call("inspect.interference", bodies=new, against=mine)["interferences"]:
                if i["volume_mm3"] > 1:
                    worst[(i["a"], i["b"])] = max(worst.get((i["a"], i["b"]), 0), i["volume_mm3"])
            fl = dw.bbox(dw.bodies(d)["dw-swing-side-l"])
            if fl[5] > DECK and fl[0] < X_ANCHOR + 30 and fl[3] > X_ANCHOR - 30:
                gap = min(gap, Y_ANCHOR - 30.0 - fl[4])
        d.call("joint.drive", joint="dw-j-pivot", value=0.0, quiet=True)
        print("Gabarits : tampon D{:.0f} x {:.0f} sur platine D60, de Z {:.0f} a {:.0f} ({:.0f} mm au-dessus du pont), a X {:.0f}, Y +/-{:.1f}".format(
            BUF_D, BUF_H, DECK, DECK + PLATE + BUF_H + WASHER, PLATE + BUF_H + WASHER, X_ANCHOR, Y_ANCHOR))
        print("Contre bras, roue, garde-roue (13 positions) : " + ("aucun contact" if not worst else str({k: round(v / 1e3, 1) for k, v in worst.items()})))
        print("Jeu en Y entre la platine (bord a Y {:.1f}) et le flanc du bras (Y 112) : {:.1f} mm ; bord exterieur de la platine a Y {:.1f} pour un flanc de planche a 165".format(
            Y_ANCHOR - 30.0, Y_ANCHOR - 30.0 - 112.0, Y_ANCHOR + 30.0))
        pod = dw.bbox(b["dw-pod-shell"])
        print("Planche a cet endroit : Y +/-{:.0f}".format(pod[4]))
        th = math.radians(-39.0)
        px, pz = PIVOT_X + R_ARM * math.cos(th), PIVOT_Z + R_ARM * math.sin(th)
        print("Attache sur le bras en detente : X {:.0f}, Z {:.0f} ; sangle de l'attache au dessous de la bande : {:.0f} mm, plus {:.0f} mm dans le fourreau et le tampon".format(
            px, pz, math.dist((px, 114.0, pz), (X_ANCHOR, Y_ANCHOR, BOTTOM)), DECK - BOTTOM + PLATE + BUF_H))
        d.call("appearance.assign", bodies=new, color="#e07a2f", opacity=1)
        d.call("joint.drive", joint="dw-j-pivot", value=lims[0], quiet=True)
        dw.screenshot(d, "st42_sangles_iso.png", view=None, camera={"target": [-200, 0, 480], "yaw": math.radians(35), "pitch": math.radians(25), "distance": 1900})
    print("st42 : rien n'est enregistre")


if __name__ == "__main__":
    main()
