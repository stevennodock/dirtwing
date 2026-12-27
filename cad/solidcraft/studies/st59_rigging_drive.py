"""st59 — Essai (temps 2) : LE GRÉEMENT SUIT-IL DANS L'ASSEMBLAGE, et GIF du mécanisme.

Demande de Steven, 2026-12-27 (échange 221) : gréement en mécanisme. Ici on vérifie dans l'assemblage commun que
piloter le bras ou une aile entraîne le gréement (chariot du balancier, poulies), que tirer une pièce à la souris
(joint.reach) marche, puis on écrit deux GIF à partir du modèle léger : la roue de la détente à la butée, et l'aile
gauche de la butée basse au plat. Rien n'est enregistré.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import dw_common as dw  # noqa: E402
import dw12_assembly as asm  # noqa: E402

CAM = {"target": [640, 0, 490], "yaw": math.radians(-55), "pitch": math.radians(48), "distance": 1100}
CAM_ALL = {"target": [60, 0, 480], "yaw": math.radians(-35), "pitch": math.radians(42), "distance": 2700}


def main():
    with dw.sc.headless(design=asm.OUT, allow_paths=[dw.MODEL_DIR]) as d:
        b = dw.bodies(d)
        print("st59 - assemblage : {} corps du greement".format(len([x for x in b if x.startswith("dw-rig-")])))
        x0 = dw.bbox(dw.bodies(d)["dw-rig-a-pin"])[0]
        for j, val in (("dw-j-pivot", 30.0), ("dw-j-wing-l", -30.0)):
            r = d.call("joint.drive", joint=j, value=val, quiet=True)
            jl = dw.joints(d)["by_name"]
            print("  {} a {:+.0f} : moved {} ; talon {:+.1f} mm, palonnier gauche {:+.1f} mm, chariot du balancier avance de {:.1f} mm, ailes {:+.1f} / {:+.1f}, bras {:+.1f}".format(
                j, val, r.get("moved"), jl["dw-j-rig-take"]["values"][0]["value"], jl["dw-j-rig-pull-l"]["values"][0]["value"], dw.bbox(dw.bodies(d)["dw-rig-a-pin"])[0] - x0,
                jl["dw-j-wing-l"]["values"][0]["value"], jl["dw-j-wing-r"]["values"][0]["value"], jl["dw-j-pivot"]["values"][0]["value"]))
        for j in ("dw-j-wing-l", "dw-j-pivot"):
            d.call("joint.drive", joint=j, value=0.0, quiet=True)
        # tirer à la souris : on demande à l'axe de roue de monter de 100 mm
        ax = dw.bbox(dw.bodies(d)["dw-swing-axle"])
        at = [(ax[0] + ax[3]) / 2, 0.0, (ax[2] + ax[5]) / 2]
        try:
            r = d.call("joint.reach", occurrence="dw-swing", at=at, point=[at[0], 0.0, at[2] + 100.0])
            jl = dw.joints(d)["by_name"]
            print("  tirer l'axe de roue de 100 mm vers le haut : reached {}, erreur {} mm ; bras {:+.1f} deg, talon {:+.1f} mm, ailes {:+.1f} / {:+.1f}".format(
                r.get("reached"), r.get("error_mm"), jl["dw-j-pivot"]["values"][0]["value"], jl["dw-j-rig-take"]["values"][0]["value"], jl["dw-j-wing-l"]["values"][0]["value"], jl["dw-j-wing-r"]["values"][0]["value"]))
        except Exception as e:
            print("  joint.reach : ECHEC", str(e)[:300])
    with dw.sc.headless(design=dw.MODEL, allow_paths=[dw.MODEL_DIR]) as d:
        hide = [x for x in dw.bodies(d) if x.startswith(("dw-guard-", "dw-wheel-"))]
        for name, joint, a, z, cam, hidden in (("st59_roue_avant.gif", "dw-j-pivot", -15.7, 30.0, CAM, True), ("st59_aile_avant.gif", "dw-j-wing-l", 0.0, -30.0, CAM, True),
                                                ("st59_roue_ensemble.gif", "dw-j-pivot", -15.7, 30.0, CAM_ALL, False)):
            d.call("browser.visibility", items=hide, visible=not hidden)
            try:
                d.call("motion.export_animation", joint=joint, **{"from": a, "to": z}, path=os.path.join(dw.MODEL_DIR, name), samples=30, fps=10, width=1000, height=660, camera=cam)
                print("  {} ecrit".format(name))
            except Exception as e:
                print("  {} : ECHEC".format(name), str(e)[:400])
    print("st59 : rien n'est enregistre")


if __name__ == "__main__":
    main()
