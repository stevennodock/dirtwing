"""st47 — Constat (temps 2) : LACET du pied de mât dans l'assemblage commun, contre le module de roulage réel.

Demande de Skippy, 2026-12-27 (échange 188) : il n'a contrôlé son lacet (sa-lacet, +/-42 deg) que contre ses gabarits.
Attendu par lui : 19 mm au-dessus du pont, 22 mm entre plateaux et cônes d'ailes, 12 mm au bout du pied avant.
L'étude ouvre model/dirtWing-ensemble.sc, tourne le lacet, et relève les contacts du pied de mât (mannequin compris)
contre le module de roulage, ailes en croisière et relevées, bras en croisière et en butée. Rien n'est enregistré.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import dw_common as dw  # noqa: E402
import dw12_assembly as asm  # noqa: E402


def main():
    with dw.sc.headless(design=asm.OUT, allow_paths=[dw.MODEL_DIR]) as d:
        b = dw.bodies(d)
        mine = sorted(x for x in b if x.startswith("dw-"))
        # jambe droite exclue (conseil de Skippy, échange 188) : tourner sa-lacet seul l'entraîne dans la roue, ce n'est pas la pose réelle
        foot = sorted(x for x in b if x.startswith(("sa-", "pi-")) and not x.startswith(asm.TEMPLATES) and not x.startswith(("pi-jambe-d", "pi-pied-d", "pi-cuisse-d", "pi-cheville-d", "pi-appui-d")))
        wanted = ("sa-pont-nageoire-vis", "sa-pont-nageoire-insert", "sa-pied-cable")          # vis dans les entretoises, câble dans la chape provisoire : voulu
        jl = {j["name"]: j["values"][0]["limits"] for j in d.call("joint.list", summary=True, moving_only=True)["joints"] if j["name"] in ("sa-lacet", "dw-j-pivot", "dw-j-wing-l")}
        print("limites :", jl)
        lo, hi = jl["sa-lacet"]
        total = 0
        for arm in (0.0, jl["dw-j-pivot"][1]):
            d.call("joint.drive", joint="dw-j-pivot", value=arm, quiet=True)
            for wing in (0.0, jl["dw-j-wing-l"][0]):
                for j in ("dw-j-wing-l", "dw-j-wing-r"):
                    d.call("joint.drive", joint=j, value=wing, quiet=True)
                for k in range(9):
                    yaw = lo + (hi - lo) * k / 8
                    r = d.call("joint.drive", joint="sa-lacet", value=yaw, quiet=True)
                    hh = sorted(((i["volume_mm3"], i["a"], i["b"]) for i in d.call("inspect.interference", bodies=foot, against=mine)["interferences"]
                                 if i["volume_mm3"] > 1 and not i["a"].startswith(wanted)), reverse=True)
                    total += len(hh)
                    if hh or k in (0, 4, 8):
                        print("  bras {:+5.1f}, ailes {:+5.1f}, lacet {:+5.1f} (moved {}) : {} contact(s) ; {}".format(
                            arm, wing, yaw, r.get("moved"), len(hh), " ; ".join("{} / {} {:.1f} cm3".format(h[1], h[2], h[0] / 1e3) for h in hh[:6])))
        # jeux en croisière et au blocage : pièces tournantes au-dessus du pont et contre les cônes
        d.call("joint.drive", joint="dw-j-pivot", value=0.0, quiet=True)
        for yaw in (0.0, hi, lo):
            d.call("joint.drive", joint="sa-lacet", value=yaw, quiet=True)
            bb = dw.bodies(d)
            rot = [dw.bbox(v) for n, v in bb.items() if n.startswith(("sa-tourelle", "sa-plateau", "sa-vis", "sa-croix"))]
            top = max(dw.bbox(v)[5] for n, v in bb.items() if n.startswith(("dw-frame-", "dw-pod-shell")))
            print("  lacet {:+.0f} : pieces tournantes de Z {:.1f} (pont et carenage jusqu'a {:.1f}) ; X jusqu'a {:.0f}, Y +/-{:.0f}".format(
                yaw, min(q[2] for q in rot), top, max(q[3] for q in rot), max(max(abs(q[1]), abs(q[4])) for q in rot)))
        print("st47 : {} contact(s) hors vis de nageoires ; rien n'est enregistre".format(total))


if __name__ == "__main__":
    main()
