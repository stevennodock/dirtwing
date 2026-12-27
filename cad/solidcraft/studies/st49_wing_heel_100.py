"""st49 — Étude (temps 2) : TALON D'AILE DE 100 mm, où peut-il passer ? (rien d'enregistré)

Décision de Steven, 2026-12-27 (échange 192) : talon d'environ 100 mm qui dépasse AU-DESSUS du pont, ressort partagé
avec la roue. L'étude pose dans l'assemblage commun (module de roulage + pied de mât de Skippy) trois gabarits de talon
par aile, sur l'axe de l'aile, à Y +/-45 : dressé vers le haut, vers le bas, couché vers l'arrière. Chaque gabarit est
balayé sur les 30 deg de l'aile (7 positions) ; on relève les contacts avec tout le reste, lacet du mât à 0 et +/-42.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import dw_common as dw  # noqa: E402
import dw12_assembly as asm  # noqa: E402

L, D, Y = 100.0, 20.0, 45.0
OPTIONS = (("dessus", 90.0), ("dessous", -90.0), ("arriere", 180.0))      # direction du talon, aile à plat, dans le plan XZ


def main():
    with dw.sc.headless(design=asm.OUT, allow_paths=[dw.MODEL_DIR]) as d:
        b = dw.bodies(d)
        hub = dw.bbox(b["dw-wing-l-hub"])
        px, pz = (hub[0] + hub[3]) / 2, (hub[2] + hub[5]) / 2
        others = sorted(x for x in b if not x.startswith(asm.TEMPLATES) and not x.startswith(("dw-wing-", "pi-")))
        names = {}
        for opt, ang in OPTIONS:
            names[opt] = []
            for k in range(7):
                a = math.radians(ang - 30.0 * k / 6)       # aile qui descend de k x 5 deg (nez vers le bas) : le talon tourne avec elle
                for s, sg in (("l", 1.0), ("r", -1.0)):
                    n = "st49-{}-{}{}".format(opt, s, k)
                    d.call("solid.cylinder", base=[px, sg * Y, pz], axis=[math.cos(a), 0.0, math.sin(a)], diameter=D, height=L + 11.0, operation="new", body_name=n)
                    names[opt].append(n)
        print("st49 - talon de {:.0f} mm sur l'axe d'aile (X {:.0f}, Z {:.1f}), a Y +/-{:.0f}".format(L, px, pz, Y))
        for yaw in (0.0, 42.0, -42.0):
            d.call("joint.drive", joint="sa-lacet", value=yaw, quiet=True)
            for opt, _ in OPTIONS:
                hits = {}
                for i in d.call("inspect.interference", bodies=names[opt], against=others)["interferences"]:
                    if i["volume_mm3"] > 1:
                        hits[i["b"]] = max(hits.get(i["b"], 0.0), i["volume_mm3"])
                top = sorted(hits.items(), key=lambda q: -q[1])
                print("  lacet {:+3.0f}, talon {:8s}: {} piece(s) touchee(s) ; {}".format(yaw, opt, len(top), " ; ".join("{} {:.1f} cm3".format(n, vol / 1e3) for n, vol in top[:7])))
        print("  dessous : le talon descend a Z {:.0f} (sol a 0, dessous de planche a 474)".format(pz - L - 11.0))
    print("st49 : rien n'est enregistre")


if __name__ == "__main__":
    main()
