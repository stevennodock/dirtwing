# DirtWing / SolidCraft — relevé des COLLISIONS entre composants sur tout le débattement.
# Usage : py -3.13 cad/solidcraft/dw10_collisions.py      (après dw03 et dw04)
#
# Règle de travail : avant toute décision de conception, les collisions sont relevées par
# simulation. Ce script met le modèle dans chaque pose de la grille (angle du cantilever x
# angle des bras de carre), y relève les interférences entre corps pleins, puis revient au
# neutre. Il écrit model/dw10_collisions.json et trois vues model/dw10_*.png.
#
# Ce script CONSTATE : une collision est un résultat à présenter, pas un écart. Il n'échoue
# que si une pose ne peut pas être atteinte, si un relevé est incomplet ou si le modèle ne
# revient pas au neutre. Il ne modifie pas la géométrie et n'enregistre pas le modèle.

import json
import os
import sys

import dw_common as dw
import dw03_cantilever as cant
import dw04_arms as arms

OUT = os.path.join(dw.MODEL_DIR, "dw10_collisions.json")
CANT_STEPS = 5      # poses du cantilever, de cant_angle_min à cant_angle_max (0 ajouté)
ARM_STEPS = 5       # poses des bras, de bdc_angle_min à bdc_angle_max (0 ajouté)
MIN_VOLUME = 1.0    # mm3 : en dessous, contact de faces et non interpénétration
ARM_PIVOTS = ["dw-armD-pivot", "dw-armG-pivot"]


def grid(lo, hi, steps):
    vals = {round(lo + (hi - lo) * i / (steps - 1), 3) for i in range(steps)} | {0.0}
    return sorted(vals)


def main():
    c = dw.Checks()
    with dw.open_model() as d:
        v = dw.values(d)
        present = dw.joints(d)["by_name"]
        if cant.PIVOT not in present or any(p not in present for p in ARM_PIVOTS):
            print("Liaisons absentes : lancer dw03_cantilever et dw04_arms d'abord.")
            return 1
        solids = [n for n, b in dw.bodies(d).items() if b["closed"] and b["volume_mm3"] > 0]
        pairs, poses, incomplete = {}, [], []
        for ac in grid(v["cant_angle_min"], v["cant_angle_max"], CANT_STEPS):
            d.call("joint.drive", joint=cant.PIVOT, value=ac)
            top = dw.world_bbox(d, cant.WHEEL)[5]
            for aa in grid(v["bdc_angle_min"], v["bdc_angle_max"], ARM_STEPS):
                for p in ARM_PIVOTS:
                    d.call("joint.drive", joint=p, value=aa)
                r = d.call("inspect.interference", bodies=solids)
                if r.get("budget_exceeded") or r.get("truncated") or r.get("unchecked"):
                    incomplete.append((ac, aa))
                hits = [(i["a"], i["b"], i["volume_mm3"]) for i in r["interferences"]
                        if i["volume_mm3"] >= MIN_VOLUME]
                poses.append({"cantilever_deg": ac, "arms_deg": aa, "wheel_top_z": round(top, 2),
                              "collisions": [[a, b, round(vol)] for a, b, vol in hits]})
                for a, b, vol in hits:
                    e = pairs.setdefault(" x ".join(sorted((a, b))),
                                         {"max_volume_mm3": 0, "at": None, "poses": 0})
                    e["poses"] += 1
                    if vol > e["max_volume_mm3"]:
                        e["max_volume_mm3"], e["at"] = round(vol), {"cantilever_deg": ac, "arms_deg": aa}
        c.true("tous les releves complets ({} poses, {} corps)".format(len(poses), len(solids)),
               not incomplete, str(incomplete)[:200])
        for name in [cant.PIVOT] + ARM_PIVOTS:
            d.call("joint.drive", joint=name, value=0)
        c.tol = 1e-4
        c.equal("retour au neutre : centre de roue", dw.center(d, cant.WHEEL), cant.wheel_center(v, 0))
        for view in ("iso", "top", "right"):
            dw.screenshot(d, "dw10_{}.png".format(view), view=view)

        print("\nCollisions relevees sur {} poses (volume commun maximal) :".format(len(poses)))
        for name, e in sorted(pairs.items(), key=lambda kv: -kv[1]["max_volume_mm3"]):
            print("  {:<34} {:>9.1f} cm3  dans {:>2} poses, max a cantilever {:+.0f} deg / bras {:+.0f} deg".format(
                name, e["max_volume_mm3"] / 1000, e["poses"], e["at"]["cantilever_deg"], e["at"]["arms_deg"]))
        if not pairs:
            print("  aucune")
        tops = {p["cantilever_deg"]: p["wheel_top_z"] for p in poses}
        print("\nSommet de roue (regle COMP-002 : jamais au-dessus du pod, Z <= {:.1f}) :".format(v["pod_height"]))
        for ac, z in sorted(tops.items()):
            print("  cantilever {:+6.1f} deg : sommet a Z = {:7.1f}  {}".format(
                ac, z, "respectee" if z <= v["pod_height"] + 1e-6 else "DEPASSE de {:.1f} mm".format(z - v["pod_height"])))
        with open(OUT, "w", encoding="utf-8") as f:
            json.dump({"pairs": pairs, "poses": poses, "pod_height": v["pod_height"]}, f, indent=1)
        print("\nReleve : " + OUT)
    return c.summary("dw10_collisions")


if __name__ == "__main__":
    sys.exit(main())
