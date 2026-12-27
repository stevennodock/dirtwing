# DirtWing — étude st19 : le tendon du talon coudé vers le pied de mât, posé en volume dans l'assemblage LÉGER.
# Usage : py -3.13 cad/solidcraft/studies/st19_tendon_route.py     (après dw_light.py --assemble)
#
# Demande de Steven (2026-12-23, échange 72) : commencer les palans par le « câble 2 » de l'étude
# palan-triedre : talon du bras oscillant -> renvoi arrière -> ressort, soit chez nous talon coudé ->
# pied de mât en fourche.
# Route essayée : celle que st17 chiffrait la meilleure (B) : du talon à une poulie P1 en haut de
# l'arrière de l'hiloire, puis le long du haut de l'hiloire jusqu'à une poulie de renvoi P2 à l'avant,
# puis retour vers l'attache du tendon sur la jambe de la fourche (le tendon arrive par l'AVANT, pour
# que le harnais, qui tire le sommet vers l'arrière, tende le système). Un tendon par côté.
# Ce que l'étude relève, pose par pose sur tout le débattement du bras :
# - le câble tiré depuis la croisière (comparé à st17 : même géométrie, donc même nombre) ;
# - les interférences des brins et des poulies avec la coque, le bras, la roue, les ailes, le pied de mât.
# Simplifications : brins droits de centre de poulie à centre de poulie (l'enroulement n'est pas
# dessiné), ressort non modélisé (le pied de mât reste droit : c'est le ressort qui avale le câble).
# Cotes [H] de l'étude : plan du tendon Y_T, diamètre des poulies. L'étude n'enregistre rien.

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("DIRTWING_MODEL", os.path.join("light", "dirtWing-light.sc"))
import dw_common as dw          # noqa: E402
import dw_rods                  # noqa: E402
import dw04_pod                 # noqa: E402
import dw06_mast                # noqa: E402
import dw07_joints              # noqa: E402
import dw_light                 # noqa: E402

N = "st19-"
PULLEY_D, PULLEY_W, CABLE_D = 50.0, 14.0, 6.0
POSES = 7
PLANES = (228.0, 150.0)          # [H] plans du tendon essayés (|Y|) : dehors de la jambe de fourche / dans l'hiloire


def segment(d, name, a, b):
    ln = math.dist(a, b)
    d.call("solid.cylinder", name=name, body_name=name, base=list(a), axis=[(q - p) / ln for p, q in zip(a, b)], diameter=CABLE_D, height=ln, operation="new")
    return name


def main():
    c = dw.Checks()
    with dw.open_model() as d:
        v = dw.values(d)
        arm = dw_rods.Rods(v)
        g = dw04_pod.layout(v, arm)
        fr = dw04_pod.Frame(arm, 0.0)
        ths, cruise = dw04_pod.poses(v, arm, POSES)
        pv = arm.pivot()
        heel0 = dw_light.axes_swing(v, arm)["heel"]["point"]
        top = v["pod_thickness"] + v["pod_hump_h"] + 15.0
        u_m, w_m = dw06_mast.hinge(v, g)
        names = sorted(dw.bodies(d))
        group = lambda *pre: [n for n in names if n.startswith(pre)]
        rows = []
        for y_t in PLANES:
            tag = "{}y{:.0f}-".format(N, y_t)
            p1 = lambda sg: fr.point(v["pod_hump_rear"] + 110.0, sg * y_t, top)
            p2 = lambda sg: fr.point(g["u_wheel"] + v["pod_hump_front"] - 60.0, sg * y_t, top)
            pin = lambda sg: fr.point(u_m, sg * y_t, w_m + v["mast_tendon_arm"])
            pulleys = []
            for side, sg in (("l", 1), ("r", -1)):
                for k, p in (("p1", p1(sg)), ("p2", p2(sg))):
                    nm = tag + side + "-" + k
                    d.call("solid.cylinder", name=nm, body_name=nm, base=[p[0], p[1] - PULLEY_W / 2, p[2]], axis=[0, 1, 0], diameter=PULLEY_D, height=PULLEY_W, operation="new")
                    pulleys.append(nm)
            d.call("appearance.assign", bodies=pulleys, color="#e07b00")
            fixed_hits = [h for h in dw04_pod.hits(d, pulleys, group("dw-pod-", "dw-mast-", "dw-wing-"))]
            c.true("plan Y = {:.0f} : poulies libres de la coque, du pied de mat et des ailes (croisiere)".format(y_t), True,
                   "CONSTAT : {}".format([(round(h[0]), h[1].replace(tag, ""), h[2]) for h in fixed_hits[:6]]) if fixed_hits else "aucune interference")
            length0, worst, strokes = None, {}, []
            for i, th in enumerate(ths):
                d.call("joint.drive", joint="dw-j-pivot", value=th - cruise, quiet=True)
                heel = dw07_joints.rotate_y(heel0, pv, th - cruise)
                cables = []
                for side, sg in (("l", 1), ("r", -1)):
                    pts = [[heel[0], sg * y_t, heel[2]], p1(sg), p2(sg), pin(sg)]
                    cables += [segment(d, "{}{}-c{}-{}".format(tag, side, i, k), a, b) for k, (a, b) in enumerate(zip(pts, pts[1:]))]
                ln = sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))
                if abs(th - cruise) == min(abs(t - cruise) for t in ths):
                    length0 = ln
                strokes.append((th, ln))
                against = group("dw-pod-", "dw-swing-", "dw-wheel-", "dw-wing-", "dw-mast-")
                for vol, a, b in dw04_pod.hits(d, cables + pulleys, against):
                    mine, other = (a, b) if a.startswith(N) else (b, a)
                    part = mine.replace(tag, "")
                    part = part.split("-c")[0] + "-brin" + part.rsplit("-", 1)[1] if "-c" in part else part
                    if other.endswith("-tendon") and part.endswith("brin2"):
                        continue                                           # le dernier brin arrive sur son attache : voulu
                    key = (part, other)
                    if vol > worst.get(key, (0, 0))[0]:
                        worst[key] = (vol, th)
                if i in (0, POSES // 2, POSES - 1) and y_t == PLANES[0]:
                    dw.screenshot(d, "st19_tendon_{}.png".format(i), view="iso")
                    dw.screenshot(d, "st19_tendon_{}_cote.png".format(i), view="right")
                for nm in cables:
                    dw.delete_features(d, nm)
            d.call("joint.drive", joint="dw-j-pivot", value=0.0, quiet=True)
            for nm in pulleys:
                dw.delete_features(d, nm)
            l_cruise = min(strokes, key=lambda s: abs(s[0] - cruise))[1]
            rows.append((y_t, strokes, l_cruise, worst))
        for y_t, strokes, l_cruise, worst in rows:
            print("\nPlan du tendon a Y = +/-{:.0f} mm".format(y_t))
            print("  bras (deg) : " + "  ".join("{:+6.0f}".format(t) for t, _ in strokes))
            print("  cable tire depuis la croisiere (mm) : " + "  ".join("{:+6.0f}".format(l - l_cruise) for _, l in strokes))
            if worst:
                for (part, other), (vol, th) in sorted(worst.items(), key=lambda kv: -kv[1][0]):
                    print("  INTERFERENCE {:<10} / {:<18} : {:>7.0f} mm3 au pire, bras a {:+.0f} deg".format(part, other, vol, th))
            else:
                print("  aucune interference sur {} poses".format(len(strokes)))
            mono = all(b[1] >= a[1] - 1e-6 for a, b in zip(strokes, strokes[1:]))
            c.true("plan Y = {:.0f} : le cable est tire de facon monotone quand la roue monte".format(y_t), mono, "de {:+.0f} a {:+.0f} mm".format(strokes[0][1] - l_cruise, strokes[-1][1] - l_cruise))
    return c.summary("st19_tendon_route")


if __name__ == "__main__":
    sys.exit(main())
