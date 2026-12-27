"""st61 — Contrôle (temps 2) : LE PUITS À GALETS DE siege-selle-8.sc CONTRE LA VRAIE ROUE ET SON GARDE-ROUE.

Demande de la session pied de mât, 2026-12-27 (échange 226) : l'arrière des flasques du puits passe à 15 mm du pneu de
sa roue simplifiée, roue comprimée à fond ; à contrôler avec la vraie roue, et mât tourné. siege-selle-8.sc n'est pas
encore validé par Steven : l'assemblage enregistré garde siege-selle-7.sc. Ici l'assemblage est refait EN MÉMOIRE avec
siege-selle-8.sc, comme dw12_assembly le fait, et rien n'est enregistré.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import dw_common as dw  # noqa: E402
import dw12_assembly as asm  # noqa: E402

FOOT = os.path.join(dw.MODEL_DIR, "theoric", sys.argv[1] if len(sys.argv) > 1 else "siege-selle-8.sc")      # autre fichier en argument, pour comparer


def main():
    with dw.sc.headless(design=asm.ROLLING, allow_paths=[dw.MODEL_DIR]) as d:
        v = dw.values(d)
    deck = v["wheel_axle_z"] + v["swing_axle_below_cruise"] + v["pod_thickness"]
    with dw.sc.headless(design=None, allow_paths=[dw.MODEL_DIR]) as d:
        d.call("component.insert_design", path=asm.ROLLING, name="asm-roulage", structure=True)
        r = d.call("component.insert_design", path=FOOT, name="asm-pied", structure=True, translate=[v["asm_foot_ahead"], 0.0, deck - asm.FOOT_DECK_Z])
        foot = [x for x in r["bodies"] if not x.startswith(asm.TEMPLATES) and not x.startswith(("pi-jambe-d", "pi-pied-d", "pi-cuisse-d", "pi-cheville-d", "sa-pied-cable"))]
        for name in ("asm-roulage", "asm-pied"):
            d.call("component.link_mode", component=name, occurrence=asm.occurrence(d, name), flexible=True)
        d.call("joint.as_built", type="rigid", a="dw-pod", b="sa-pied", name="asm-j-pied")
        jl = dw.joints(d)["by_name"]
        mine = sorted(x for x in dw.bodies(d) if x.startswith("dw-"))
        well = [x for x in foot if x.startswith(("sa-puits-", "sa-meta-galet-"))]
        lim = jl["dw-j-pivot"]["values"][0]["limits"]
        bl = jl["sa-bascule"]["values"][0]["limits"] if "sa-bascule" in jl else None
        yl = jl["sa-lacet"]["values"][0]["limits"]
        print("st61 - " + os.path.basename(FOOT) + " : {} corps, dont {} du puits a galets ; bascule {} ; lacet {}".format(len(foot), len(well), bl, yl))
        seen, n, plain = {}, 0, set()
        for arm in (lim[0], 0.0, lim[1]):
            d.call("joint.drive", joint="dw-j-pivot", value=arm, quiet=True)
            for yaw in (yl[0], yl[0] / 2, 0.0, yl[1] / 2, yl[1]):
                d.call("joint.drive", joint="sa-lacet", value=yaw, quiet=True)
                for tilt in ((bl[0], 0.0, bl[1]) if bl else (0.0,)):
                    if bl:
                        d.call("joint.drive", joint="sa-bascule", value=tilt, quiet=True)
                    n += 1
                    for i in d.call("inspect.interference", bodies=foot, against=mine)["interferences"]:
                        if i["volume_mm3"] > 1 and not (i["a"].startswith("sa-pont-nageoire") or i["b"].startswith("sa-pont-nageoire")):
                            key = (i["a"], i["b"])
                            if abs(yaw) < 1e-6 and abs(tilt) < 1e-6:
                                plain.add(key)
                            if i["volume_mm3"] > seen.get(key, (0.0,))[0]:
                                seen[key] = (i["volume_mm3"], arm, yaw, tilt)
        print("{} poses (bras x lacet x bascule), nageoires exclues : {} paire(s) en contact".format(n, len(seen)))
        for (a, b), (vol, arm, yaw, tilt) in sorted(seen.items(), key=lambda q: -q[1][0])[:15]:
            print("  {} / {} : {:.1f} cm3 (bras {:+.0f}, lacet {:+.0f}, bascule {:+.0f})".format(a, b, vol / 1e3, arm, yaw, tilt))
        print("dont, lacet nul et bascule nulle : {}".format(sorted(plain) or "aucune"))
        # jeu du puits au pneu et au garde-roue, roue en butée, lacet nul : distance entre boîtes englobantes, à défaut de mieux
        d.call("joint.drive", joint="sa-lacet", value=0.0, quiet=True)
        if bl:
            d.call("joint.drive", joint="sa-bascule", value=0.0, quiet=True)
        d.call("joint.drive", joint="dw-j-pivot", value=lim[1], quiet=True)
    print("st61 : rien n'est enregistre")


if __name__ == "__main__":
    main()
