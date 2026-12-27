# DirtWing / SolidCraft — cantilever (fourche oscillante) + monowheel 25" (COMP-002).
# Usage : py -3.13 cad/solidcraft/dw03_cantilever.py      (après dw02_chassis)
#
# Ce que le script garantit (état Fusion du 2026-02-19 : Fork_Body_v3 + COMP-Wheel_Proto) :
# - fourche à brins parallèles, 421 x 96 x 25 mm, construite bras HORIZONTAL (angle 0) ;
#   bossage cant_pivot_boss_r au pivot, brins séparés à cant_fork_split_x du pivot ;
# - roue prototype : pneu (anneau), jante (disque), axe, centrés au bout de la fourche ;
# - pivot châssis <-> fourche (axe latéral Y, butées cant_angle_min/max, angle POSITIF =
#   roue qui MONTE = compression) et rotation libre fourche <-> roue.
# ÉCARTS VOULUS par rapport à Fusion :
# - les perçages de la fourche sont LATÉRAUX (axe Y, celui du pivot et de l'axe de roue) ;
#   dans Fusion ils étaient dessinés dans l'esquisse horizontale, donc verticaux ;
# - le perçage du bout des brins est au diamètre de l'axe de roue (wheel_axle_d) : l'axe
#   ne traverse plus la matière des brins ;
# - pneu en anneau et jante alésée (dans Fusion : disques pleins imbriqués), pour que le
#   contrôle d'interférences ne signale pas la roue contre elle-même ;
# - la roue tourne sur son axe (liaison rigide dans Fusion).

import math
import sys

import dw_common as dw
import dw02_chassis as chassis

FORK = "dw-cantilever"
WHEEL = "dw-wheel"
PF, PW = FORK + "-", WHEEL + "-"
FORK_SK = PF + "refs-sk"        # p1 = pivot, p2 = axe de roue
WHEEL_SK = PW + "refs-sk"       # p1 = axe de roue
PIVOT = "dw-cant-pivot"
SPIN = "dw-wheel-spin"
AXLE_X = "cant_pivot_x + cant_arm_length"
MID = {"origin": [0, 0, 0], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]}   # plan médian, u = X, v = Z


def build_fork(d):
    # profil dans le plan horizontal de l'axe (u = X, v = Y), extrudé de part et d'autre
    px, half, inner = "cant_pivot_x", "cant_fork_gap / 2 + cant_fork_prong_w", "cant_fork_gap / 2"
    split = "cant_pivot_x + cant_fork_split_x"
    d.call("sketch.create", name=PF + "profile-sk", plane="XY", offset="cant_pivot_z")
    # demi-cercle du bossage, côté arrière : sens trigonométrique de +Y vers -Y
    d.call("sketch.arc.center_point", center=[px, "0"], start=[px, "cant_pivot_boss_r"],
           end=[px, "-cant_pivot_boss_r"])
    d.call("sketch.line", points=[
        [px, "-cant_pivot_boss_r"], [split, "-(" + half + ")"], [AXLE_X, "-(" + half + ")"],
        [AXLE_X, "-(" + inner + ")"], [split, "-(" + inner + ")"], [split, inner],
        [AXLE_X, inner], [AXLE_X, half], [split, half], [px, "cant_pivot_boss_r"]])
    d.call("sketch.finish")
    d.call("solid.extrude", sketch=PF + "profile-sk", distance="cant_fork_thickness",
           direction="symmetric", operation="new", name=PF + "body", body_name=FORK)
    # perçages latéraux, outils dépassants
    for name, x, r in ((PF + "pivot-hole", px, "cant_pivot_hole_r"),
                       (PF + "axle-hole", AXLE_X, "wheel_axle_d / 2")):
        d.call("solid.cylinder", base=[x, "-cant_fork_spread", "cant_pivot_z"], axis=[0, 1, 0],
               radius=r, height="2 * cant_fork_spread", operation="cut", targets=[FORK], name=name)
    d.call("sketch.create", name=FORK_SK, plane=MID)
    d.call("sketch.point", point=["cant_pivot_x", "cant_pivot_z"])
    d.call("sketch.point", point=[AXLE_X, "cant_pivot_z"])
    d.call("sketch.finish")
    dw.to_component(d, FORK, PF)


def disc(d, name, body, radius, width, bore):
    """Disque d'axe Y centré sur l'axe de roue, alésé au rayon `bore`."""
    d.call("solid.cylinder", base=[AXLE_X, "-({}) / 2".format(width), "cant_pivot_z"], axis=[0, 1, 0],
           radius=radius, height=width, operation="new", name=name, body_name=body)
    d.call("solid.cylinder", base=[AXLE_X, "-({})".format(width), "cant_pivot_z"], axis=[0, 1, 0],
           radius=bore, height="2 * ({})".format(width), operation="cut", targets=[body],
           name=name + "-bore")


def build_wheel(d):
    disc(d, PW + "tire", WHEEL + "-tire", "wheel_radius_tire", "wheel_width", "wheel_radius_rim")
    disc(d, PW + "rim", WHEEL + "-rim", "wheel_radius_rim", "wheel_rim_width", "wheel_axle_d / 2")
    d.call("solid.cylinder", base=[AXLE_X, "-wheel_axle_length / 2", "cant_pivot_z"], axis=[0, 1, 0],
           radius="wheel_axle_d / 2", height="wheel_axle_length", operation="new",
           name=PW + "axle", body_name=WHEEL + "-axle")
    d.call("sketch.create", name=WHEEL_SK, plane=MID)
    d.call("sketch.point", point=[AXLE_X, "cant_pivot_z"])
    d.call("sketch.finish")
    dw.to_component(d, WHEEL, PW)


def build_joints(d):
    # Origines par point d'esquisse (plans de même normale -Y) : flip=True laisse les pièces
    # en place. Chaîne ouverte : châssis -> fourche -> roue.
    d.call("joint.create", type="revolute", name=PIVOT, flip=True,
           limits=[["cant_angle_min", "cant_angle_max"]],
           a={"occurrence": chassis.NAME, "sketch": chassis.PIVOTS_SK, "point": "p1"},
           b={"occurrence": FORK, "sketch": FORK_SK, "point": "p1"})
    d.call("joint.create", type="revolute", name=SPIN, flip=True,
           a={"occurrence": FORK, "sketch": FORK_SK, "point": "p2"},
           b={"occurrence": WHEEL, "sketch": WHEEL_SK, "point": "p1"})


def wheel_center(v, angle_deg):
    """Centre de roue attendu pour un angle de pivot (positif = la roue monte)."""
    a = math.radians(angle_deg)
    return [v["cant_pivot_x"] + v["cant_arm_length"] * math.cos(a), 0.0,
            v["cant_pivot_z"] + v["cant_arm_length"] * math.sin(a)]


def check(d, v, c):
    b = dw.bodies(d)
    px, pz, L = v["cant_pivot_x"], v["cant_pivot_z"], v["cant_arm_length"]
    c.true("corps presents et fermes", all(n in b and b[n]["closed"] for n in
           (FORK, WHEEL + "-tire", WHEEL + "-rim", WHEEL + "-axle")), str(sorted(b)))
    if c.failures:
        return
    half, t = v["cant_fork_spread"] / 2, v["cant_fork_thickness"] / 2
    c.equal("fourche : boite", dw.bbox(b[FORK]),
            [px - v["cant_pivot_boss_r"], -half, pz - t, px + L, half, pz + t])
    fb = dw.bbox(b[FORK])
    c.equal("fourche : 421 x 96 x 25 (Fusion Fork_Body_v3)",
            [fb[3] - fb[0], fb[4] - fb[1], fb[5] - fb[2]], [421, 96, 25])
    R, w = v["wheel_radius_tire"], v["wheel_width"] / 2
    c.equal("pneu : boite", dw.bbox(b[WHEEL + "-tire"]),
            [px + L - R, -w, pz - R, px + L + R, w, pz + R])
    c.equal("pneu : volume de l'anneau", b[WHEEL + "-tire"]["volume_mm3"],
            math.pi * (R ** 2 - v["wheel_radius_rim"] ** 2) * v["wheel_width"], tol=1e-5)
    c.equal("jante : volume", b[WHEEL + "-rim"]["volume_mm3"], math.pi * v["wheel_rim_width"]
            * (v["wheel_radius_rim"] ** 2 - (v["wheel_axle_d"] / 2) ** 2), tol=1e-5)
    c.true("roue a {:.1f} mm de la traverse de fourche (> 0)".format(L - R - v["cant_fork_split_x"]),
           L - R > v["cant_fork_split_x"])
    c.true("pneu passe entre les brins", v["wheel_width"] < v["cant_fork_gap"],
           "jeu {:.1f} mm par cote".format((v["cant_fork_gap"] - v["wheel_width"]) / 2))
    # liaisons
    j = dw.joints(d)
    c.true("liaisons sans conflit ni erreur", not j["conflicts"] and not j["errors"]
           and not j["floating"], str((j["conflicts"], j["errors"], j["floating"]))[:200])
    c.true("pivot et rotation presents", PIVOT in j["by_name"] and SPIN in j["by_name"])
    c.tol = 1e-4
    c.equal("pose neutre : centre de roue", dw.center(d, WHEEL), wheel_center(v, 0))
    for angle in (v["cant_angle_max"], v["cant_angle_min"], 10.0):
        r = d.call("joint.drive", joint=PIVOT, value=angle)
        c.true("pilotage a {:+.0f} deg : la fourche bouge".format(angle), r.get("moved"), str(r)[:160])
        c.equal("  centre de roue a {:+.0f} deg".format(angle), dw.center(d, WHEEL), wheel_center(v, angle))
    r = d.call("joint.drive", joint=PIVOT, value=v["cant_angle_max"] + 30)
    c.equal("butee haute tenue", dw.center(d, WHEEL), wheel_center(v, v["cant_angle_max"]))
    d.call("joint.drive", joint=PIVOT, value=0)
    c.equal("retour au neutre", dw.center(d, WHEEL), wheel_center(v, 0))
    c.tol = 1e-6


def main():
    c = dw.Checks()
    with dw.open_model() as d:
        v = dw.values(d)
        if chassis.NAME not in dw.bodies(d):
            print("Chassis absent : lancer dw02_chassis d'abord.")
            return 1
        print("Purge : {} element(s) retire(s)".format(dw.purge_cantilever(d)))
        build_fork(d)
        build_wheel(d)
        build_joints(d)
        check(d, v, c)
        if not c.failures:
            dw.save(d)
    return c.summary("dw03_cantilever")


if __name__ == "__main__":
    sys.exit(main())
