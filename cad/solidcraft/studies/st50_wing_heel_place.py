"""st50 — Étude (temps 2) : PLACE DU TALON D'AILE de 100 mm, dressé au-dessus du pont (rien d'enregistré).

Décision de Steven, 2026-12-27 (échange 193) : écarter vers l'extérieur la connexion des bras, garder 100 mm,
chercher le placement qui évite le socle du pied de mât. L'étude pose dans l'assemblage commun des gabarits de talon
(barreau de 20 mm, 100 mm d'axe à axe, cosse de rayon 11) sur l'axe des ailes, à plusieurs distances du plan médian,
balayés sur les 30 deg de l'aile (7 positions), et relève les contacts avec tout le reste — pied de mât, pied avant du
pilote, châssis — pour le lacet du mât de -42 à +42 deg (9 positions). Jambe droite du mannequin exclue (pose non
représentative en lacet, échange 188). Les poulies B1 et B2 du câble de roue (st46) sont ajoutées en gabarits.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import dw_common as dw  # noqa: E402
import dw12_assembly as asm  # noqa: E402

L, D, R_EYE = 100.0, 20.0, 11.0
YS = (60.0, 75.0, 90.0, 105.0)
OPEN = ("dw-frame-mast", "dw-frame-deck-front")          # pièces à moi, à ajourer pour le passage du talon


def main():
    with dw.sc.headless(design=asm.OUT, allow_paths=[dw.MODEL_DIR]) as d:
        b = dw.bodies(d)
        hub = dw.bbox(b["dw-wing-l-hub"])
        px, pz = (hub[0] + hub[3]) / 2, (hub[2] + hub[5]) / 2
        for n, c in (("st50-B1", [460.0, 20.0, 476.5]), ("st50-B2", [420.0, 108.0, 476.5])):
            d.call("solid.cylinder", base=c, axis=[0, 0, 1], diameter=48.0, height=14.0, operation="new", body_name=n)
        others = sorted(x for x in dw.bodies(d) if not x.startswith(asm.TEMPLATES) and not x.startswith(("dw-wing-", "pi-jambe-d", "pi-pied-d", "pi-cuisse-d", "pi-cheville-d", "st50-h")))
        names = {}
        for y in YS:
            names[y] = []
            for k in range(7):
                a = math.radians(90.0 - 30.0 * k / 6)      # aile qui descend : le talon bascule vers l'avant
                for s, sg in (("l", 1.0), ("r", -1.0)):
                    n = "st50-h{:.0f}-{}{}".format(y, s, k)
                    d.call("solid.cylinder", base=[px, sg * y, pz], axis=[math.cos(a), 0.0, math.sin(a)], diameter=D, height=L + R_EYE, operation="new", body_name=n)
                    names[y].append(n)
        print("st50 - talon de {:.0f} mm dresse sur l'axe d'aile (X {:.0f}, Z {:.1f}) ; moyeu actuel de Y {:.0f} a {:.0f} ; haut du talon a Z {:.0f}, bout a X {:.0f} aile en butee basse".format(
            L, px, pz, hub[1], hub[4], pz + L + R_EYE, px + (L + R_EYE) * math.sin(math.radians(30.0))))
        hits = {y: {} for y in YS}
        lo, hi = -42.0, 42.0
        for k in range(9):
            yaw = lo + (hi - lo) * k / 8
            d.call("joint.drive", joint="sa-lacet", value=yaw, quiet=True)
            for y in YS:
                for i in d.call("inspect.interference", bodies=names[y], against=others)["interferences"]:
                    if i["volume_mm3"] > 1:
                        q = hits[y].get(i["b"], (0.0, yaw))
                        hits[y][i["b"]] = max(q, (i["volume_mm3"], yaw))
        for y in YS:
            real = sorted(((v, n, w) for n, (v, w) in hits[y].items() if not n.startswith(OPEN)), reverse=True)
            mine = sorted(n for n in hits[y] if n.startswith(OPEN))
            print("  talon a Y +/-{:3.0f} (de {:.0f} a {:.0f}) : {} ; a ajourer chez moi : {}".format(
                y, y - D / 2, y + D / 2, "AUCUN CONTACT" if not real else " ; ".join("{} {:.1f} cm3 (lacet {:+.0f})".format(n, v / 1e3, w) for v, n, w in real[:6]), ", ".join(mine) or "rien"))
    print("st50 : rien n'est enregistre")


if __name__ == "__main__":
    main()
