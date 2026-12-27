"""st35 — Étude d'options (temps 2) : cale-pieds d'après la pose des pieds faite par Steven (2026-12-26).

Lit model/releve_pose_steven_20261226.sc (copie de l'assemblage commun enregistré par Steven à 20 h 30),
y dessine EN MÉMOIRE deux cale-pieds de principe, relève les collisions sur le débattement du bras et des ailes,
écrit des captures dans model/ et n'enregistre rien.

  - arrière (pied droit, posé en travers au-dessus du bras) : passerelle qui enjambe l'ouverture du bras, portée
    par deux montants sur les bandes pleines de la planche ;
  - avant (pied gauche, qui déborde à gauche) : console dans le prolongement du pont.
Repère : X avant, Y gauche, Z haut, origine au contact de la roue centrale ; cotes en mm.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import dw_common as dw  # noqa: E402

SRC = os.path.join(dw.MODEL_DIR, "releve_pose_steven_20261226.sc")
CLEAR = 10.0      # jeu entre le bras à la butée et le dessous de la passerelle [H]
PLATE = 12.0      # épaisseur de la passerelle [H]


def box(d, name, lo, hi, color):
    d.call("solid.box", name=name, corner=lo, length=hi[0] - lo[0], width=hi[1] - lo[1], height=hi[2] - lo[2], operation="new", body_name=name)
    d.call("appearance.assign", bodies=[name], color=color, opacity=0.75)


def hits(d, a, b):
    r = d.call("inspect.interference", bodies=a, against=b)["interferences"]
    return sorted(((i["volume_mm3"] / 1e3, i["a"], i["b"]) for i in r if i["volume_mm3"] > 1), reverse=True)


def main():
    with dw.sc.headless(design=SRC, allow_paths=[dw.MODEL_DIR]) as d:
        b = dw.bodies(d)
        rear, front, pod = dw.bbox(b["pi-pied-d-os"]), dw.bbox(b["pi-pied-g-os"]), dw.bbox(b["dw-pod-shell"])
        lims = next(j for j in d.call("joint.list", summary=True, moving_only=True)["joints"] if j["name"] == "dw-j-pivot")["values"][0]["limits"]
        deck = 534.0
        print("Pose de Steven : pied arriere X {:.0f}..{:.0f}, Y {:.0f}..{:.0f}, semelle Z {:.0f} ; pied avant X {:.0f}..{:.0f}, Y {:.0f}..{:.0f}, semelle Z {:.0f} ; planche Y +/-{:.0f}, dessus Z {:.0f}".format(
            rear[0], rear[3], rear[1], rear[4], rear[2], front[0], front[3], front[1], front[4], front[2], pod[4], deck))
        # hauteur du bras sous le pied arrière, sur tout le débattement
        top, tire = -1e9, -1e9
        poses = [lims[0] + (lims[1] - lims[0]) * k / 6 for k in range(7)]
        legs = sorted(k for k in b if k.startswith("pi-"))
        mine = sorted(k for k in b if k.startswith("dw-"))
        print("Pose actuelle contre le module de roulage :")
        for a in poses:
            d.call("joint.drive", joint="dw-j-pivot", value=a, quiet=True)
            bb = dw.bodies(d)
            for s in ("dw-swing-side-l", "dw-swing-side-r"):
                r = d.call("inspect.interference", bodies=[s], against=["pi-pied-d-os"])["interferences"]
                top = max([top] + [i["bbox"]["max"][2] for i in r])
            guard = [dw.bbox(bb[k]) for k in bb if k.startswith("dw-guard")]
            tire = max(tire, -min(g[0] for g in guard))
            hh = hits(d, legs, mine)
            print("  bras {:+5.1f} deg : {}".format(a, " ; ".join("{}/{} {:.0f} cm3".format(h[1], h[2], h[0]) for h in hh[:5]) or "aucun contact"))
        # le bras monte plus haut que le pied (la boîte commune est bornée par le pied) : hauteur réelle par un témoin
        d.call("joint.drive", joint="dw-j-pivot", value=lims[1], quiet=True)
        box(d, "st35-probe", [rear[0] - 15, -170, 500], [rear[3] + 15, 170, 800], "#888888")
        r = d.call("inspect.interference", bodies=["st35-probe"], against=["dw-swing-side-l", "dw-swing-side-r", "dw-swing-pivot"])["interferences"]
        arm_top = max(i["bbox"]["max"][2] for i in r)
        d.call("body.delete", bodies=["st35-probe"]) if False else d.call("browser.visibility", items=["st35-probe"], visible=False)
        under = arm_top + CLEAR
        print("Bras a la butee de compression, sous le pied arriere : dessus des flancs a Z {:.0f} ; garde-roue jusqu'a X {:.0f}".format(arm_top, -tire))
        # passerelle arrière
        x0, x1 = rear[0] - 15, rear[3] + 10     # le garde-roue recule jusque-là bras détendu, mais plus bas : c'est le relevé de collisions qui tranche
        half = pod[4]
        box(d, "st35-rear-plate", [x0, -half, under], [x1, half, under + PLATE], "#2e9e5b")
        for s, y0, y1 in (("l", 124.0, half), ("r", -half, -124.0)):
            box(d, "st35-rear-riser-" + s, [x0, y0, deck], [x1, y1, under], "#2e9e5b")
        # console avant, dans le prolongement du pont, sous la semelle
        fx0, fx1, fy1 = front[0] - 10, front[3] + 10, front[4] + 10
        box(d, "st35-front-console", [fx0, half - 30, front[2] - 20], [fx1, fy1, front[2]], "#2e9e5b")
        new = ["st35-rear-plate", "st35-rear-riser-l", "st35-rear-riser-r", "st35-front-console"]
        print("PROPOSITION arriere : passerelle X {:.0f}..{:.0f}, large de {:.0f}, dessous a Z {:.0f}, dessus a Z {:.0f} : semelle remontee de {:.0f} mm par rapport a la pose ({:.0f} mm au-dessus du pont)".format(
            x0, x1, 2 * half, under, under + PLATE, under + PLATE - rear[2], under + PLATE - deck))
        print("PROPOSITION avant : console X {:.0f}..{:.0f}, de Y {:.0f} a {:.0f} (deborde la planche de {:.0f} mm), dessus a Z {:.0f}".format(fx0, fx1, half - 30, fy1, fy1 - half, front[2]))
        others = sorted(k for k in dw.bodies(d) if k.startswith("dw-") and k != "dw-pod-shell")
        worst = []
        for a in poses:
            d.call("joint.drive", joint="dw-j-pivot", value=a, quiet=True)
            for w in (0.0, -15.0, -30.0):
                d.call("joint.drive", joint="dw-j-wing-l", value=w, quiet=True)
                worst += [(h[0], h[1], h[2], a, w) for h in hits(d, new, others)]
        d.call("joint.drive", joint="dw-j-wing-l", value=0.0, quiet=True)
        d.call("joint.drive", joint="dw-j-pivot", value=0.0, quiet=True)
        print("Cale-pieds proposes contre bras, roue, garde-roue et ailes, 7 positions du bras x 3 de l'aile : " + (
            "aucun contact" if not worst else " ; ".join("{}/{} {:.1f} cm3 (bras {:+.0f}, aile {:+.0f})".format(h[1], h[2], h[0], h[3], h[4]) for h in sorted(worst, reverse=True)[:6])))
        hide = [k for k in dw.bodies(d) if k.startswith(("sa-aile", "sa-voile")) or "aile" in k and k.startswith("sa-")]
        d.call("browser.visibility", items=hide, visible=False)
        for nm, yaw, pitch in (("iso", 35, 30), ("arriere", 150, 25), ("cote", 90, 5)):
            dw.screenshot(d, "st35_cale_pieds_{}.png".format(nm), view=None, camera={"target": [-50, 0, 600], "yaw": math.radians(yaw), "pitch": math.radians(pitch), "distance": 2300})
    print("st35 : rien n'est enregistre")


if __name__ == "__main__":
    main()
