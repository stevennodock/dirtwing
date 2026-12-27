"""st52 — Démonstration (temps 2) : DÉBATTEMENT DU TALON INTÉRIEUR des ailes placées au bord (GIF, rien d'enregistré).

Décision de Steven, 2026-12-27 (échange 195) : bras d'ailes au bord de la planche, cônes à l'extérieur ; il demande
à voir le débattement du talon intérieur dans un GIF.
Dans l'assemblage commun, les ailes actuelles sont masquées et remplacées par des gabarits mobiles : par aile, un
arbre qui traverse le longeron, le bras le long du flanc (Y 195), le cône à l'extérieur (Y 235 à 345) et le talon de
100 mm à l'intérieur (Y 90). Les deux ailes sont liées ici pour la démonstration seulement (elles restent
indépendantes dans la conception). Contrôle des contacts sur le débattement, puis GIF model/st52_talon_interieur.gif.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import dw_common as dw  # noqa: E402
import dw12_assembly as asm  # noqa: E402

Y_ARM, Y_HEEL, ARM_D, HEEL = 195.0, 90.0, 50.0, 100.0
CAM = {"target": [620, 60, 520], "yaw": math.radians(-55), "pitch": math.radians(22), "distance": 1700}


def main():
    with dw.sc.headless(design=asm.ROLLING, allow_paths=[dw.MODEL_DIR]) as d:
        v = dw.values(d)
    with dw.sc.headless(design=asm.OUT, allow_paths=[dw.MODEL_DIR]) as d:
        b = dw.bodies(d)
        hub = dw.bbox(b["dw-wing-l-hub"])
        px, pz = (hub[0] + hub[3]) / 2, (hub[2] + hub[5]) / 2
        for j in ("dw-j-wing-l", "dw-j-wing-r"):
            d.call("joint.drive", joint=j, value=-30.0, quiet=True)
        ax = dw.bbox(dw.bodies(d)["dw-wing-l-axle"])
        cx, cz = (ax[0] + ax[3]) / 2 - px, (ax[2] + ax[5]) / 2 - pz
        cl, cd, gap = v["wing_cone_len"], v["wing_cone_large_d"], v["wing_cone_gap"]
        d.call("browser.visibility", items=[x for x in b if x.startswith(("dw-wing-", "sa-aile", "pi-", "dw-pod-shell"))], visible=False)
        movers = []
        for s, sg in (("l", 1.0), ("r", -1.0)):
            p = "st52-{}-".format(s)

            def cyl(n, base, axis, dia, h, color):
                d.call("solid.cylinder", base=base, axis=axis, diameter=dia, height=h, operation="new", body_name=p + n, name=p + n)
                d.call("appearance.assign", bodies=[p + n], color=color)

            cyl("arbre", [px, sg * (Y_HEEL - 12.0), pz], [0, sg, 0], 25.0, Y_ARM + ARM_D / 2 - Y_HEEL + 12.0, "#9aa3ad")
            cyl("bras", [px, sg * Y_ARM, pz], [1, 0, 0], ARM_D, cx, "#2a62b8")
            cyl("montant", [px + cx, sg * Y_ARM, pz], [0, 0, 1], 30.0, cz, "#2a62b8")
            cyl("cone", [px + cx, sg * (Y_ARM + gap), pz + cz], [0, sg, 0], cd, cl, "#f1c40f")
            cyl("talon", [px, sg * Y_HEEL, pz], [0, 0, 1], 20.0, HEEL, "#c0392b")
            cyl("cosse", [px, sg * (Y_HEEL - 8.0), pz + HEEL], [0, sg, 0], 22.0, 16.0, "#c0392b")
            dw.to_component(d, "st52-aile-" + s, p, grounded=False)
            d.call("joint.as_built", type="revolute", a="dw-pod", b="st52-aile-" + s, name="st52-j-" + s, at={"occurrence": "dw-pod", "point": [px, 0.0, pz], "z": [0, 1, 0]}, limits=[[0.0, 30.0]])
            movers += [p + n for n in ("arbre", "bras", "montant", "cone", "talon", "cosse")]
        d.call("joint.motion_link", a="st52-j-l", b="st52-j-r", ratio=1.0, offset=0.0)
        others = sorted(x for x in dw.bodies(d) if not x.startswith(asm.TEMPLATES) and not x.startswith(("dw-wing-", "st52-", "dw-pod-shell", "pi-jambe-d", "pi-pied-d", "pi-cuisse-d", "pi-cheville-d")))
        worst = {}
        for yaw in (-42.0, -21.0, 0.0, 21.0, 42.0):
            d.call("joint.drive", joint="sa-lacet", value=yaw, quiet=True)
            for k in range(7):
                r = d.call("joint.drive", joint="st52-j-l", value=5.0 * k, quiet=True)
                for i in d.call("inspect.interference", bodies=movers, against=others)["interferences"]:
                    if i["volume_mm3"] > 1:
                        key = (i["a"], i["b"])
                        worst[key] = max(worst.get(key, (0.0,)), (i["volume_mm3"], yaw, 5.0 * k))
        d.call("joint.drive", joint="sa-lacet", value=0.0, quiet=True)
        print("st52 - ailes au bord, talon interieur a Y +/-{:.0f} : moved {} ; contacts sur 7 positions d'aile x 5 de lacet :{}".format(Y_HEEL, r.get("moved"), " aucun, hors longeron traverse par l'arbre" if not [k for k in worst if not k[1].startswith("dw-frame-rail")] else ""))
        for (a, o), (vol, yaw, th) in sorted(worst.items()):
            print("  {} / {} : {:.1f} cm3 (lacet {:+.0f}, aile {:.0f} deg sous le plan)".format(a, o, vol / 1e3, yaw, th))
        tip = dw.bbox(dw.bodies(d)["st52-l-cosse"])
        print("  aile a plat : tete du talon a Z {:.0f}".format(tip[5]))
        d.call("joint.drive", joint="st52-j-l", value=30.0, quiet=True)
        tip = dw.bbox(dw.bodies(d)["st52-l-cosse"])
        print("  aile en butee basse (croisiere) : tete du talon a X {:.0f}, Z {:.0f} ; elle avance de {:.0f} mm : c'est le brin tire".format((tip[0] + tip[3]) / 2, (tip[2] + tip[5]) / 2, HEEL * math.sin(math.radians(30.0))))
        dw.screenshot(d, "st52_talon_bas.png", view=None, camera=CAM)
        d.call("joint.drive", joint="st52-j-l", value=0.0, quiet=True)
        dw.screenshot(d, "st52_talon_plat.png", view=None, camera=CAM)
        out = os.path.join(dw.MODEL_DIR, "st52_talon_interieur.gif")
        r = d.call("motion.export_animation", joint="st52-j-l", **{"from": 30.0, "to": 0.0}, path=out, samples=40, fps=12, width=1000, height=640, camera=CAM)
        print("  GIF :", out, {k: r[k] for k in r if k in ("frames", "fps", "bytes")})
    print("st52 : rien n'est enregistre")


if __name__ == "__main__":
    main()
