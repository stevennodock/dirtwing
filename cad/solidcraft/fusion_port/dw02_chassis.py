# DirtWing / SolidCraft — châssis arrière (COMP-003, ex-pod v5).
# Usage : py -3.13 cad/solidcraft/dw02_chassis.py      (après dw01_parameters)
# Puis relancer dw03_cantilever et dw04_arms : ils s'accrochent au châssis.
#
# Ce que le script garantit (état Fusion du 2026-02-19, corps Pod_Body_v5) :
# - contour = super-ellipse du pod v5 (pod_n), dont seule la partie X < pod_front_x est gardée ;
# - fente de roue = super-ellipse (slot_n), débouchante vers l'avant ;
# - épaisseur pod_height, dessous à Z = 0 ;
# - deux points de référence des pivots (cantilever, bras de carre) dans le plan médian.
# ÉCARTS VOULUS par rapport à Fusion : le congé pod_fillet (18,4 mm) n'est pas modélisé.
#
# Les super-ellipses sont des splines PROCÉDURALES : leurs points sont calculés ici à partir
# des valeurs lues dans le modèle. Après un changement de pod_* ou slot_*, relancer le script.

import math
import sys

import dw_common as dw

NAME = "dw-chassis"
P = NAME + "-"
PIVOTS_SK = P + "pivots-sk"     # p1 = pivot cantilever, p2 = pivot bras de carre
SPLINE_POINTS = 72


def superellipse(cx, a, b, n, k=SPLINE_POINTS):
    """Points (x, y) de |(x-cx)/a|^n + |y/b|^n = 1."""
    pts = []
    for i in range(k):
        t = 2 * math.pi * i / k
        c, s = math.cos(t), math.sin(t)
        pts.append([cx + a * math.copysign(abs(c) ** (2 / n), c),
                    b * math.copysign(abs(s) ** (2 / n), s)])
    return pts


def half_width(x, cx, a, b, n):
    u = abs((x - cx) / a)
    return b * (1 - u ** n) ** (1 / n) if u < 1 else 0.0


def plan_area(v, steps=200000):
    """Aire du contour (pod - fente) pour X < pod_front_x, par intégration."""
    x0, x1 = v["pod_center_x"] - v["pod_length"] / 2, v["pod_front_x"]
    total = 0.0
    for i in range(steps):
        x = x0 + (x1 - x0) * (i + 0.5) / steps
        total += 2 * (half_width(x, v["pod_center_x"], v["pod_length"] / 2, v["pod_width"] / 2, v["pod_n"])
                      - half_width(x, v["slot_offset_x"], v["slot_length"] / 2, v["slot_width"] / 2, v["slot_n"]))
    return total * (x1 - x0) / steps


def build(d, v):
    d.call("sketch.create", name=P + "outline-sk", plane="XY")
    d.call("sketch.spline.fit_point", periodic=True, points=superellipse(
        v["pod_center_x"], v["pod_length"] / 2, v["pod_width"] / 2, v["pod_n"]))
    d.call("sketch.finish")
    d.call("solid.extrude", sketch=P + "outline-sk", distance="pod_height", operation="new",
           name=P + "body", body_name=NAME)
    # fente de roue : l'outil dépasse dessus et dessous
    d.call("sketch.create", name=P + "slot-sk", plane="XY")
    d.call("sketch.spline.fit_point", periodic=True, points=superellipse(
        v["slot_offset_x"], v["slot_length"] / 2, v["slot_width"] / 2, v["slot_n"]))
    d.call("sketch.finish")
    d.call("solid.extrude", sketch=P + "slot-sk", distance="pod_height + 20", start_offset="-10",
           operation="cut", targets=[NAME], name=P + "slot")
    # coupe avant : tout ce qui est devant pod_front_x disparaît
    d.call("solid.box", corner=["pod_front_x", "-pod_width", "-10"], length="pod_length",
           width="2 * pod_width", height="pod_height + 20", operation="cut", targets=[NAME],
           name=P + "front-cut")
    # références des pivots : plan médian, u = X, v = Z (normale = -Y : axe latéral).
    # Origine de liaison par point d'esquisse en expressions : elle suit les paramètres.
    d.call("sketch.create", name=PIVOTS_SK,
           plane={"origin": [0, 0, 0], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]})
    d.call("sketch.point", point=["cant_pivot_x", "cant_pivot_z"])
    d.call("sketch.point", point=["bdc_pivot_x", "bdc_pivot_z"])
    d.call("sketch.finish")
    dw.to_component(d, NAME, P, grounded=True)


def check(d, v, c):
    b = dw.bodies(d).get(NAME)
    c.true("corps dw-chassis present et ferme", b and b["closed"])
    if not b:
        return
    rear = v["pod_center_x"] - v["pod_length"] / 2
    half = half_width(v["pod_front_x"], v["pod_center_x"], v["pod_length"] / 2, v["pod_width"] / 2, v["pod_n"])
    c.equal("boite englobante", dw.bbox(b),
            [rear, -half, 0, v["pod_front_x"], half, v["pod_height"]], tol=1e-3)
    c.equal("boite Fusion Pod_Body_v5 (au mm)", [round(x) for x in dw.bbox(b)],
            [-544, -187, 0, 0, 187, 83])
    # la spline passe par 72 points de la super-ellipse : accord attendu à 1e-3 près
    c.equal("volume (integration du contour)", b["volume_mm3"], plan_area(v) * v["pod_height"], tol=1e-3)
    pts = {p["id"]: p["world"] for p in d.call("sketch.inspect", sketch=PIVOTS_SK)["points"]}
    c.equal("pivot cantilever (monde)", pts["p1"], [v["cant_pivot_x"], 0, v["cant_pivot_z"]])
    c.equal("pivot bras de carre (monde)", pts["p2"], [v["bdc_pivot_x"], 0, v["bdc_pivot_z"]])
    c.true("chassis fixe au sol", dw.occurrence(d, NAME)["occurrence"] in dw.joints(d)["fixed"])


def main():
    c = dw.Checks()
    with dw.open_model() as d:
        v = dw.values(d)
        if "pod_center_x" not in v:
            print("Parametres absents : lancer dw01_parameters d'abord.")
            return 1
        removed = dw.purge_arms(d) + dw.purge_cantilever(d) + dw.purge_chassis(d)
        print("Purge : {} element(s) retire(s)".format(removed))
        build(d, v)
        check(d, v, c)
        if not c.failures:
            dw.save(d)
    return c.summary("dw02_chassis")


if __name__ == "__main__":
    sys.exit(main())
