# DirtWing / SolidCraft — liaisons THÉORIQUES : le modèle devient un mécanisme.
# Usage : py -3.13 cad/solidcraft/dw07_joints.py      (après dw01 à dw06)
#
# DÉCISION Steven 2026-12-23 : poser les articulations théoriques pour voir bouger l'ensemble,
# relever les interférences en mouvement et guider le redesign.
# Le POD est la pièce fixe : tout ce qu'il porte tourne par rapport à lui.
# Garanties (angles en degrés, 0 = pose de croisière du modèle) :
# - dw-j-pivot : pivot du bras oscillant sur le pod, axe transversal ; POSITIF = la roue monte
#   (compression) ; butées : roue pendue (DROOP) et planche au sol ;
# - dw-j-axle  : la roue TOURNE sur son axe, porté par le bras (échange 68) ; POSITIF = elle roule vers l'avant ;
# - dw-j-wing-l, dw-j-wing-r : axe TRANSVERSAL de chaque aile (petite branche du L) ; POSITIF = le cône descend ;
# - dw-j-mast  : articulation de la fourche du pied de mât, axe transversal au niveau du pont, à l'aplomb
#   de l'axe de roue ; POSITIF = le sommet part en ARRIÈRE ;
# - chaque pièce mobile garde un seul degré de liberté, sans conflit, et ne bouge pas en recevant
#   sa liaison ; chaque liaison, conduite à ses butées, amène la pièce où le calcul la prévoit ;
# - étude de mouvement dw-pompage : le bras va de la croisière à la planche au sol, à la roue pendue,
#   puis revient ; les ailes suivent le sol (loi calculée) ; le pied de mât reste droit ;
# - étude dw-roulis : en croisière, une aile descend de roll_deg et l'autre monte d'autant (pente longée) ;
# - la membrane (composant dw-skin) est souple : elle est fixe ici et reste hors des relevés ;
# - relevé des interférences sur les deux études ; animations model/dw07_pompage.gif, dw07_roulis.gif.
# Les câbles, le ressort et le lien entre le pied de mât et le bras ne sont PAS modélisés : les
# liaisons sont indépendantes, seules les études de mouvement les coordonnent.

import math
import os
import sys

import dw04_pod
import dw05_wings
import dw_common as dw
import dw_rods

J = "dw-j-"
STEPS = 60
MOVERS = ["dw-swing", "dw-wheel", "dw-wing-l", "dw-wing-r", "dw-mast"]


def rotate_y(p, c, deg):
    """p tourné de deg autour de l'axe -Y passant par c (positif : l'avant monte)."""
    a = math.radians(deg)
    x, z = p[0] - c[0], p[2] - c[2]
    return [c[0] + x * math.cos(a) - z * math.sin(a), p[1], c[2] + x * math.sin(a) + z * math.cos(a)]


def rotate_x(p, c, deg):
    """p tourné de deg autour de l'axe +X passant par c."""
    a = math.radians(deg)
    y, z = p[1] - c[1], p[2] - c[2]
    return [p[0], c[1] + y * math.cos(a) - z * math.sin(a), c[2] + y * math.sin(a) + z * math.cos(a)]


def main():
    c = dw.Checks()
    with dw.open_model() as d:
        v = dw.values(d)
        b = dw.bodies(d)
        # module de roulage seul (rolling_only, échange 133) : pas de pied de mât, donc pas de liaison dw-j-mast
        mast = "dw-mast-tube" in b
        if (not mast and v.get("rolling_only", 0) < 0.5) or "dw-wing-l-arm" not in b:
            print("Composants absents : lancer dw01 a dw06.")
            return 1
        MOVERS = [n for n in globals()["MOVERS"] if mast or n != "dw-mast"]
        LINKS = ("pivot", "axle", "wing-l", "wing-r") + (("mast",) if mast else ())
        arm = dw_rods.Rods(v)
        g = dw04_pod.layout(v, arm)
        fr = dw04_pod.Frame(arm)
        for name in ("pivot", "axle", "wing-l", "wing-r", "mast"):
            dw.delete_joint(d, J + name)
        for study in ("dw-pompage", "dw-roulis"):
            try:
                d.call("motion.delete", study=study)
            except Exception:
                pass
        d.call("occurrence.ground", occurrence="dw-pod:1", grounded=True)
        for name in MOVERS:
            d.call("occurrence.ground", occurrence=name + ":1", grounded=False)
        before = {n: dw.center(d, n) for n in MOVERS}

        ths, cruise = dw04_pod.poses(v, arm, 2)
        ROLL = dw05_wings.roll_deg(v)
        lim_pivot = [ths[0] - cruise, ths[1] - cruise]
        dl = lambda th: math.degrees(dw05_wings.drop(v, arm, g, th))
        lim_wing = [-dl(cruise), v["wing_drop_max"] - dl(cruise)]           # butées (échange 90) : à plat, et wing_drop_max plus bas
        ROLL = min(ROLL, dl(cruise))
        pv = arm.pivot()
        u0, y0, w0 = dw05_wings.hub(v, g)
        hubs = {"l": fr.point(u0, y0, w0), "r": fr.point(u0, -y0, w0)}       # sur l'axe de rotation de chaque aile
        hinge = fr.point(g["u_mast"], 0.0, v["pod_thickness"] + v["mast_hinge_above_top"])

        def revolute(name, part, point, z, limits):
            return d.call("joint.as_built", type="revolute", a="dw-pod", b=part, name=J + name, limits=[limits],
                          at={"occurrence": "dw-pod", "point": point, "z": z})

        revolute("pivot", "dw-swing", pv, [0, -1, 0], lim_pivot)
        axle = [0.0, 0.0, v["wheel_axle_z"]]
        d.call("joint.as_built", type="revolute", a="dw-swing", b="dw-wheel", name=J + "axle", at={"occurrence": "dw-swing", "point": axle, "z": [0, 1, 0]})
        revolute("wing-l", "dw-wing-l", hubs["l"], [0, 1, 0], lim_wing)
        revolute("wing-r", "dw-wing-r", hubs["r"], [0, 1, 0], lim_wing)
        if mast:
            revolute("mast", "dw-mast", hinge, [0, -1, 0], [-v["mast_swing"], v["mast_swing"]])

        jl = dw.joints(d)
        dof = jl.get("dof")
        c.true("{} liaisons posees".format(len(LINKS)), all(J + n in jl["by_name"] for n in LINKS), str(sorted(jl["by_name"])))
        c.true("aucun conflit de liaison", not jl.get("conflicts"), str(jl.get("conflicts"))[:300])
        print("  degres de liberte :", str(dof)[:400])
        after = {n: dw.center(d, n) for n in MOVERS}
        c.true("aucune piece n'a bouge en recevant sa liaison", all(math.dist(before[n], after[n]) < 1e-6 for n in MOVERS),
               str({n: round(math.dist(before[n], after[n]), 3) for n in MOVERS}))

        def drive(joint, value):
            r = d.call("joint.drive", joint=J + joint, value=value, quiet=True)
            return r

        # chaque liaison à ses butées : la pièce arrive où le calcul la prévoit
        for joint, part, lims, predict in (
                ("pivot", "dw-wheel", lim_pivot, lambda a: rotate_y(before["dw-wheel"], pv, a)),
                ("pivot", "dw-swing", lim_pivot, lambda a: rotate_y(before["dw-swing"], pv, a)),
                ("wing-l", "dw-wing-l", lim_wing, lambda a: rotate_y(before["dw-wing-l"], hubs["l"], -a)),
                ("wing-r", "dw-wing-r", lim_wing, lambda a: rotate_y(before["dw-wing-r"], hubs["r"], -a)),
                ("mast", "dw-mast", [-v["mast_swing"], v["mast_swing"]], lambda a: rotate_y(before["dw-mast"], hinge, a))):
            if joint == "mast" and not mast:
                continue
            for a in lims:
                r = drive(joint, a)
                got = dw.center(d, part)
                c.true("{} a {:+.1f} deg : {} ou prevu".format(joint, a, part), r.get("moved", True) and math.dist(got, predict(a)) < 1e-3,
                       "ecart {:.4f} mm".format(math.dist(got, predict(a))))
            drive(joint, 0.0)

        r = drive("axle", 90.0)
        c.true("la roue tourne de 90 deg sur son axe sans se deplacer", r.get("moved", True) and math.dist(dw.center(d, "dw-wheel"), rotate_y(before["dw-wheel"], axle, -90.0)) < 1e-3,
               "ecart {:.4f} mm".format(math.dist(dw.center(d, "dw-wheel"), rotate_y(before["dw-wheel"], axle, -90.0))))
        drive("axle", 0.0)

        # études de mouvement
        seq = [cruise + (ths[1] - cruise) * k / 20 for k in range(21)] + [ths[1] + (ths[0] - ths[1]) * k / 25 for k in range(1, 26)] \
            + [ths[0] + (cruise - ths[0]) * k / 15 for k in range(1, 16)]
        wing_pts = [[k, dl(th) - dl(cruise)] for k, th in enumerate(seq)]
        d.call("motion.study", name="dw-pompage", steps=len(seq) - 1, keys=[
            {"joint": J + "pivot", "points": [[k, th - cruise] for k, th in enumerate(seq)]},
            {"joint": J + "axle", "points": [[0, 0], [len(seq) - 1, 720]]},
            {"joint": J + "wing-l", "points": wing_pts}, {"joint": J + "wing-r", "points": wing_pts}])
        d.call("motion.study", name="dw-roulis", steps=40, keys=[
            {"joint": J + "wing-l", "points": [[0, 0], [10, -ROLL], [20, 0], [40, 0]]},
            {"joint": J + "wing-r", "points": [[0, 0], [20, 0], [30, -ROLL], [40, 0]]}])
        # roue latérale au sol pendant le pompage : le sol est à Z = 0 sous la roue centrale, qui bouge avec le bras
        d.call("motion.play", study="dw-pompage", step=20)
        wheel_low = dw.world_bbox(d, "dw-wheel")
        ball_low = dw.world_bbox(d, "dw-wing-l")
        zmin = lambda bb: bb["min"][2] if isinstance(bb, dict) else bb[2]
        # échange 113 : l'axe des cônes est abaissé de wing_cone_below ; aile à plat, le cône passe d'autant sous le plan de glisse
        # échange 137 : le bras s'arrête à la butée de compression (swing_stop), avant la planche au sol ; il reste donc
        # entre les deux roues la course que la butée retire
        sn = lambda a: math.sin(math.radians(a))
        left = arm.L * (sn(dw04_pod.ground_angle(v, arm)) - sn(ths[-1]))
        # échange 147 : l'aile suit le sol (loi dl) tant qu'elle n'est pas à sa butée haute (aile à plat). À la butée de
        # compression la planche reste à `left` du sol : si left dépasse l'abaissement des cônes, l'aile n'est pas en butée
        # et le cône roule au niveau du sol de la roue centrale ; sinon il passe dessous de la différence.
        # (Le contrôle écrit à l'échange 137 attendait abaissement + course retirée : erreur de signe de Claude.)
        c.true("a la butee de compression : la roue laterale reste au niveau du sol de la roue centrale (ou dessous, de l'abaissement des cones moins la course retiree par la butee)",
               abs(zmin(wheel_low) - zmin(ball_low) - max(0.0, v["wing_cone_below"] - left)) < 2.0,
               "roue centrale Z = {:.1f}, roue laterale Z = {:.1f}, abaissement voulu {:.0f} mm, course retiree {:.0f} mm".format(zmin(wheel_low), zmin(ball_low), v["wing_cone_below"], left))
        d.call("motion.play", study="dw-pompage", step=0)
        # motion.interference refuse les platines en os (maillage trop fin pour un balayage de contact) :
        # on joue l'étude pas à pas et on relève les interférences exactes, pose par pose.
        names = sorted(dw.bodies(d))
        group = lambda *pre: [n for n in names if n.startswith(pre)]
        sets = ((group("dw-swing-", "dw-wheel-"), group("dw-pod-"), "bras et roue / planche"),
                (group("dw-wing-", "dw-mast-"), group("dw-pod-"), "ailes et pied de mat / planche"),
                (group("dw-wing-", "dw-mast-"), group("dw-swing-", "dw-wheel-"), "ailes et pied de mat / bras et roue"),
                (group("dw-wheel-"), group("dw-swing-"), "roue qui tourne / bras"))
        for study, steps in (("dw-pompage", list(range(0, len(seq), 5))), ("dw-roulis", [10, 30])):
            worst = {label: [] for _, _, label in sets}
            for step in steps:
                d.call("motion.play", study=study, step=step)
                for mine, against, label in sets:
                    # modèle léger : l'enveloppe de la roue est pleine, l'axe du bras la traverse par construction
                    worst[label] += [(step, round(x[0]), x[1], x[2]) for x in dw04_pod.hits(d, mine, against)
                                     if not ({x[1], x[2]} == {"dw-wheel-env", "dw-swing-axle"})]
            for _, _, label in sets:
                c.true("{} ({} poses) : {} sans interference".format(study, len(steps), label), not worst[label], str(worst[label][:4]))
            d.call("motion.play", study=study, step=0)
        tag = "light_" if "light" in os.path.basename(dw.MODEL) else ""      # le modèle léger a ses propres animations
        for study, name in (("dw-pompage", tag + "dw07_pompage.gif"), ("dw-roulis", tag + "dw07_roulis.gif")):
            d.call("motion.export_animation", study=study, path=os.path.join(dw.MODEL_DIR, name))
        for study in ("dw-roulis", "dw-pompage"):
            d.call("motion.play", study=study, step=0)
        back = {n: dw.center(d, n) for n in MOVERS}
        c.true("retour a la pose de croisiere", all(math.dist(before[n], back[n]) < 1e-6 for n in MOVERS), "")
        if not c.failures:
            dw.save(d)
    print("Butees : pivot du bras {:+.1f} a {:+.1f} deg ; ailes {:+.1f} a {:+.1f} deg ; pied de mat +/-{:.0f} deg (0 = croisiere)".format(
        lim_pivot[0], lim_pivot[1], lim_wing[0], lim_wing[1], v["mast_swing"]))
    return c.summary("dw07_joints")


if __name__ == "__main__":
    sys.exit(main())
