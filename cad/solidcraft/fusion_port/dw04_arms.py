# DirtWing / SolidCraft — bras de carre V7 « patte de dinosaure » + cônes (COMP-004).
# Usage : py -3.13 cad/solidcraft/dw04_arms.py      (après dw02_chassis)
#
# Ce que le script garantit (état Fusion du 2026-02-19, COMP-004_Bras_V7) :
# - deux bras symétriques (D : Y < 0, G : Y > 0), lissés sur 5 sections rectangulaires
#   verticales posées dans des plans X = constante, le long d'une ligne moyenne en cosinus
#   (flèche bdc_droop au point bas bdc_inflection, remontée bdc_upturn en bout) ;
# - en bout de bras : axe traversant latéral, et cône tronqué creux (paroi cone_wall),
#   grand diamètre côté intérieur, moyeu et cone_spoke_count rayons conservés sur trois
#   couronnes de cone_spoke_band (les deux extrémités et le milieu) ;
# - pivot châssis <-> bras (axe latéral Y, butées bdc_angle_min/max, angle POSITIF = le
#   bout du bras MONTE) et rotation libre bras <-> cône.
# ÉCARTS VOULUS par rapport à Fusion :
# - le cône, son moyeu et ses rayons forment UN corps (20 corps imbriqués dans Fusion) ;
#   le moyeu est alésé au diamètre de l'axe, et le bout du bras est percé pour l'axe ;
# - les liaisons n'existaient pas dans Fusion (« restant : joints revolute des cônes »).
#
# Les sections sont PROCÉDURALES (positions calculées ici à partir des valeurs du modèle) :
# après un changement de bdc_*, relancer le script.

import math
import sys

import dw_common as dw
import dw02_chassis as chassis

# (abscisse réduite, hauteur H, largeur L, écart latéral à l'axe médian) — sections V7
SECTIONS = [
    (0.00, 50, 30, 90),     # S0 pivot
    (0.25, 110, 26, 170),   # S1 élargissement
    (0.50, 120, 25, 210),   # S2 zone de marche
    (0.75, 70, 20, 240),    # S3
    (1.00, 40, 15, 260),    # S4 bout de bras (évasé vers l'extérieur)
]
SIDES = {"D": -1, "G": 1}
MID = {"origin": [0, 0, 0], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]}   # plan médian, u = X, v = Z
TIP_X = "bdc_pivot_x + bdc_arm_length"
TIP_Z = "bdc_pivot_z - bdc_droop + bdc_upturn"
TIP_LAT = SECTIONS[-1][3]


def spine_z(t, v):
    """Hauteur de la ligne moyenne (relative au pivot) à l'abscisse réduite t."""
    k = v["bdc_inflection"]
    if t <= k:
        return -v["bdc_droop"] * (1 - math.cos(math.pi * t / k)) / 2
    tn = (t - k) / (1 - k)
    return -v["bdc_droop"] + v["bdc_upturn"] * (1 - math.cos(math.pi * tn)) / 2


def names(side):
    arm, cone = "dw-arm" + side, "dw-cone" + side
    return arm, cone, arm + "-", cone + "-"


def build_arm(d, v, side):
    sg = SIDES[side]
    arm, _, pa, _ = names(side)
    sections = []
    for i, (t, H, L, lat) in enumerate(SECTIONS):
        x = v["bdc_pivot_x"] + t * v["bdc_arm_length"]
        z = v["bdc_pivot_z"] + spine_z(t, v)
        y = sg * lat
        sk = "{}s{}-sk".format(pa, i)
        d.call("sketch.create", name=sk, plane={"origin": [x, 0, 0], "x_dir": [0, 1, 0], "y_dir": [0, 0, 1]})
        d.call("sketch.line", closed=True, points=[
            [y - L / 2, z - H / 2], [y + L / 2, z - H / 2], [y + L / 2, z + H / 2], [y - L / 2, z + H / 2]])
        d.call("sketch.finish")
        sections.append({"sketch": sk})
    d.call("solid.loft", sections=sections, operation="new", name=pa + "loft", body_name=arm)
    # axe traversant : part de bdc_axle_inset en dedans de la ligne moyenne, vers l'extérieur
    y0 = "{} * ({} - bdc_axle_inset)".format(sg, TIP_LAT)
    axis = [0, sg, 0]
    d.call("solid.cylinder", base=[TIP_X, "{} * ({} - 2 * bdc_axle_inset)".format(sg, TIP_LAT), TIP_Z],
           axis=axis, radius="bdc_axle_d / 2", height="4 * bdc_axle_inset", operation="cut",
           targets=[arm], name=pa + "axle-hole")
    d.call("solid.cylinder", base=[TIP_X, y0, TIP_Z], axis=axis, radius="bdc_axle_d / 2",
           height="bdc_axle_length", operation="new", name=pa + "axle", body_name=arm + "-axle")
    d.call("sketch.create", name=pa + "refs-sk", plane=MID)        # p1 = pivot, p2 = axe du cône
    d.call("sketch.point", point=["bdc_pivot_x", "bdc_pivot_z"])
    d.call("sketch.point", point=[TIP_X, TIP_Z])
    d.call("sketch.finish")
    dw.to_component(d, arm, pa)


def cone_geometry(v):
    r1, r2, A = v["cone_large_d"] / 2, v["cone_small_d"] / 2, v["cone_axial_length"]
    wall = v["cone_wall"] / math.cos(math.atan((r1 - r2) / A))    # épaisseur radiale de la paroi
    return r1, r2, A, wall


def build_cone(d, v, side):
    sg = SIDES[side]
    _, cone, _, pc = names(side)
    r1, r2, A, wall = cone_geometry(v)
    X = v["bdc_pivot_x"] + v["bdc_arm_length"]
    Z = v["bdc_pivot_z"] - v["bdc_droop"] + v["bdc_upturn"]
    y0 = sg * (TIP_LAT + v["cone_offset"])          # face intérieure (grand diamètre)

    def y(a):                                       # position latérale à la cote axiale a
        return y0 + sg * a

    def radius(a):                                  # rayon extérieur du cône à la cote axiale a
        return r1 - (r1 - r2) * a / A

    axis = {"origin": [TIP_X, "0", TIP_Z], "dir": [0, 1, 0]}
    # paroi conique et moyeu : profils dans le plan horizontal de l'axe (u = X, v = Y)
    d.call("sketch.create", name=pc + "wall-sk", plane="XY", offset=TIP_Z)
    d.call("sketch.line", closed=True, points=[
        [X + r1, y(0)], [X + r2, y(A)], [X + r2 - wall, y(A)], [X + r1 - wall, y(0)]])
    d.call("sketch.finish")
    d.call("solid.revolve", sketch=pc + "wall-sk", axis=axis, angle="360", operation="new",
           name=pc + "wall", body_name=cone)
    rb, rh = v["bdc_axle_d"] / 2, v["cone_hub_d"] / 2
    d.call("sketch.create", name=pc + "hub-sk", plane="XY", offset=TIP_Z)
    d.call("sketch.line", closed=True, points=[[X + rb, y(0)], [X + rh, y(0)], [X + rh, y(A)], [X + rb, y(A)]])
    d.call("sketch.finish")
    d.call("solid.revolve", sketch=pc + "hub-sk", axis=axis, angle="360", operation="join",
           targets=[cone], name=pc + "hub")
    # rayons : trois couronnes ; chaque esquisse (plan tourné autour de l'axe) porte deux
    # rayons opposés, du moyeu au milieu de la paroi. Trois plans à 60 deg = 6 rayons.
    band = v["cone_spoke_band"]
    starts = [0, (A - band) / 2, A - band]
    count = int(round(v["cone_spoke_count"]))
    for k in range(count // 2):
        ang = math.radians(k * 360.0 / count)
        sk = "{}spokes{}-sk".format(pc, k)
        d.call("sketch.create", name=sk, plane={"origin": [X, 0, Z],
               "x_dir": [math.cos(ang), 0, math.sin(ang)], "y_dir": [0, 1, 0]})
        for s in (1, -1):
            for a in starts:
                d.call("sketch.line", closed=True, points=[
                    [s * (rh - 1), y(a)], [s * (radius(a) - wall / 2), y(a)],
                    [s * (radius(a + band) - wall / 2), y(a + band)], [s * (rh - 1), y(a + band)]])
        d.call("sketch.finish")
        d.call("solid.extrude", sketch=sk, distance="cone_spoke_t", direction="symmetric",
               operation="join", targets=[cone], name="{}spokes{}".format(pc, k))
    d.call("sketch.create", name=pc + "refs-sk", plane=MID)        # p1 = axe du cône
    d.call("sketch.point", point=[TIP_X, TIP_Z])
    d.call("sketch.finish")
    dw.to_component(d, cone, pc)


def build_joints(d, side):
    arm, cone, pa, pc = names(side)
    d.call("joint.create", type="revolute", name=arm + "-pivot", flip=True,
           limits=[["bdc_angle_min", "bdc_angle_max"]],
           a={"occurrence": chassis.NAME, "sketch": chassis.PIVOTS_SK, "point": "p2"},
           b={"occurrence": arm, "sketch": pa + "refs-sk", "point": "p1"})
    d.call("joint.create", type="revolute", name=cone + "-spin", flip=True,
           a={"occurrence": arm, "sketch": pa + "refs-sk", "point": "p2"},
           b={"occurrence": cone, "sketch": pc + "refs-sk", "point": "p1"})


def tip(v, angle_deg):
    """Bout de bras (centre du cône en X et Z) pour un angle de pivot (positif = monte)."""
    a = math.radians(angle_deg)
    dx, dz = v["bdc_arm_length"], -v["bdc_droop"] + v["bdc_upturn"]
    return (v["bdc_pivot_x"] + dx * math.cos(a) - dz * math.sin(a),
            v["bdc_pivot_z"] + dx * math.sin(a) + dz * math.cos(a))


def check(d, v, c):
    b = dw.bodies(d)
    r1, r2, A, wall = cone_geometry(v)
    X, Z = tip(v, 0)
    for side, sg in SIDES.items():
        arm, cone, pa, pc = names(side)
        ok = all(n in b and b[n]["closed"] for n in (arm, arm + "-axle", cone))
        c.true("{} : bras, axe et cone presents et fermes".format(side), ok, str(sorted(b)))
        if not ok:
            continue
        # boîte du bras : exacte en X et en largeur (sections extrêmes) ; en hauteur le
        # lissage dépasse un peu les sections (Fusion : Z de -168 à +28)
        box = dw.bbox(b[arm])
        lat = sorted([sg * (SECTIONS[0][3] - SECTIONS[0][2] / 2), sg * (TIP_LAT + SECTIONS[-1][2] / 2)])
        c.equal("{} : bras, X et largeur".format(side), [box[0], box[3], box[1], box[4]],
                [v["bdc_pivot_x"], X, lat[0], lat[1]], tol=1e-4)
        c.true("{} : bras, hauteur {:.1f} a {:.1f} (Fusion -168 a +28)".format(side, box[2], box[5]),
               -172 < box[2] < -164 and 25 <= box[5] < 36)
        yy = sorted([sg * (TIP_LAT + v["cone_offset"]), sg * (TIP_LAT + v["cone_offset"] + A)])
        c.equal("{} : cone, boite".format(side), dw.bbox(b[cone]),
                [X - r1, yy[0], Z - r1, X + r1, yy[1], Z + r1], tol=1e-4)
        ya = sorted([sg * (TIP_LAT - v["bdc_axle_inset"]),
                     sg * (TIP_LAT - v["bdc_axle_inset"] + v["bdc_axle_length"])])
        c.equal("{} : axe, etendue laterale (Fusion 248 a 456)".format(side),
                [dw.bbox(b[arm + "-axle"])[1], dw.bbox(b[arm + "-axle"])[4]], ya)
    c.equal("cone D : boite Fusion Cone_D (au mm)", [round(x) for x in dw.bbox(b["dw-coneD"])],
            [1354, -446, -237, 1668, -270, 77])
    # deux lissages calculés séparément : accord à quelques 1e-6 près, pas au bit près
    c.equal("symetrie G/D : volumes des bras", b["dw-armG"]["volume_mm3"], b["dw-armD"]["volume_mm3"], tol=1e-5)
    c.equal("symetrie G/D : volumes des cones", b["dw-coneG"]["volume_mm3"], b["dw-coneD"]["volume_mm3"], tol=1e-6)
    j = dw.joints(d)
    c.true("liaisons sans conflit ni erreur", not j["conflicts"] and not j["errors"]
           and not j["floating"], str((j["conflicts"], j["errors"], j["floating"]))[:200])
    c.tol = 1e-4
    for side in SIDES:
        arm, cone, _, _ = names(side)
        c.true("{} : pivot et rotation presents".format(side),
               arm + "-pivot" in j["by_name"] and cone + "-spin" in j["by_name"])
        com0 = dw.center(d, cone)
        c.equal("{} : pose neutre, centre du cone en X, Z".format(side), [com0[0], com0[2]], [X, Z])
        for angle in (v["bdc_angle_min"], v["bdc_angle_max"]):
            r = d.call("joint.drive", joint=arm + "-pivot", value=angle)
            com = dw.center(d, cone)
            c.true("{} : pilotage a {:+.0f} deg, le bras bouge".format(side, angle), r.get("moved"), str(r)[:120])
            c.equal("{} :   centre du cone a {:+.0f} deg".format(side, angle), [com[0], com[2]], list(tip(v, angle)))
        d.call("joint.drive", joint=arm + "-pivot", value=0)
        com = dw.center(d, cone)
        c.equal("{} : retour au neutre".format(side), [com[0], com[2]], [X, Z])
    c.tol = 1e-6


def main():
    c = dw.Checks()
    with dw.open_model() as d:
        v = dw.values(d)
        if chassis.NAME not in dw.bodies(d):
            print("Chassis absent : lancer dw02_chassis d'abord.")
            return 1
        print("Purge : {} element(s) retire(s)".format(dw.purge_arms(d)))
        for side in SIDES:
            build_arm(d, v, side)
            build_cone(d, v, side)
            build_joints(d, side)
        check(d, v, c)
        if not c.failures:
            dw.save(d)
    return c.summary("dw04_arms")


if __name__ == "__main__":
    sys.exit(main())
