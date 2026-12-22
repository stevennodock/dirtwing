# DirtWing / SolidCraft — la monowheel : roue ARRIÈRE de motocross 19 pouces, pneu sable.
# Usage : py -3.13 cad/solidcraft/dw02_wheel.py      (après dw01_parameters)
#
# Décision de Steven (2026-12-21) : la roue de fat bike 20 x 4.0 (première version, reprise
# du rowBike) est trop fragile pour encaisser les chocs. Roue arrière de motocross type
# Yamaha YZ : jante alu à rayons 19 x 2.15, SANS disque de frein ni flasque de freinage (ni
# couronne : le DirtWing n'a pas de transmission), pneu sable robuste 110/90-19 (Michelin
# StarCross Sand ou équivalent). La construction reste celle de rb06_roues du rowBike.
# Repère DirtWing : axe de roue selon Y, plan de roue = plan médian Y = 0, roue posée sur le
# sol (contact à l'origine).
#
# Ce que le script garantit — formes de principe, cotes TYPIQUES ou ESTIMÉES à remplacer par
# celles de la roue achetée (paramètres wheel_*) :
# - dw-wheel-tire   : pneu, tore de section ronde de diamètre wheel_tire_w (crampons et
#                     palettes du pneu sable non dessinés) ;
# - dw-wheel-rim    : jante en U (fond + deux rebords), pleine ;
# - dw-wheel-spokes : moyeu nu alésé pour l'axe, deux flasques, 36 rayons croisés d'un
#                     flasque à l'autre.
# Le composant dw-wheel n'est lié à rien pour l'instant : le bras oscillant (script suivant)
# le portera par une liaison pivot sur l'axe de roue (point p1 de dw-wheel-refs-sk).
#
# Les rayons sont PROCÉDURAUX (longueur et inclinaison calculées ici à partir des valeurs du
# modèle) : après un changement de wheel_rim_d, wheel_hub_w ou wheel_hub_flange_d, relancer.

import math
import sys

import dw_common as dw

NAME = "dw-wheel"
P = NAME + "-"
TIRE, RIM, SPOKES = P + "tire", P + "rim", P + "spokes"
REFS_SK = P + "refs-sk"                         # p1 = centre de roue, sur l'axe
AZ = "wheel_axle_z"
AXIS = {"origin": ["0", "0", AZ], "dir": [0, 1, 0]}
MID = {"origin": [0, 0, 0], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]}   # plan médian, u = X, v = Z

BED_T, FLANGE_T, FLANGE_H = 4, 5, 14            # jante : fond de 4, rebords de 5 x 14
HOLE_COUNT, HOLE_R = 0, 18                      # lumières du fond de jante : aucune (jante de cross pleine)
SPOKE_COUNT, SPOKE_R = 18, 2.5                  # rayons PAR FLASQUE (36 en tout) ; diamètre grossi pour être visible
HUB_FLANGE_T, HUB_FLANGE_INSET = 4, 22          # flasques du moyeu : épaisseur, retrait depuis le bout


def revolve(d, name, body, draw):
    """Profil dessiné dans le plan horizontal de l'axe (u = X = rayon, v = Y = cote axiale),
    puis tourné d'un tour autour de l'axe de roue."""
    d.call("sketch.create", name=name + "-sk", plane="XY", offset=AZ)
    draw()
    d.call("sketch.finish")
    d.call("solid.revolve", sketch=name + "-sk", axis=AXIS, angle="360", operation="new",
           name=name, body_name=body)


def build(d, v):
    # ---- pneu : cercle de diamètre = largeur du pneu, tangent au diamètre extérieur
    revolve(d, TIRE, TIRE, lambda: d.call(
        "sketch.circle.center", center=["wheel_tire_d / 2 - wheel_tire_w / 2", "0"],
        radius="wheel_tire_w / 2"))
    # ---- jante : U ouvert vers l'extérieur
    r_edge = "wheel_rim_d / 2"                                   # bord des rebords
    r_bed = "(wheel_rim_d / 2 - {})".format(FLANGE_H)            # dessus du fond
    r_in = "(wheel_rim_d / 2 - {})".format(FLANGE_H + BED_T)     # dessous du fond
    ya, yb = "-wheel_rim_w / 2", "wheel_rim_w / 2"
    ya2, yb2 = "{} + {}".format(ya, FLANGE_T), "{} - {}".format(yb, FLANGE_T)
    revolve(d, RIM, RIM, lambda: d.call("sketch.line", closed=True, points=[
        [r_in, ya], [r_in, yb], [r_edge, yb], [r_edge, yb2], [r_bed, yb2], [r_bed, ya2],
        [r_edge, ya2], [r_edge, ya]]))
    if HOLE_COUNT:
        d.call("solid.cylinder", name=RIM + "-hole", radius=str(HOLE_R), height=str(3 * BED_T),
               axis=[0, 0, 1], operation="cut", targets=[RIM],
               base=["0", "0", "{} + {} - {}".format(AZ, r_in, BED_T)])
        d.call("solid.pattern.circular", name=RIM + "-holes", features=[RIM + "-hole"],
               axis=AXIS, count=str(HOLE_COUNT), angle="360")
    # ---- moyeu, flasques et rayons : un seul corps
    join = {"operation": "join", "targets": [SPOKES]}
    d.call("solid.cylinder", name=P + "hub", body_name=SPOKES, operation="new", diameter="wheel_hub_d",
           height="wheel_hub_w", axis=[0, 1, 0], base=["0", "-wheel_hub_w / 2", AZ])
    y_fl = v["wheel_hub_w"] / 2 - HUB_FLANGE_INSET              # cote axiale du milieu d'un flasque
    for side, sg in (("r", -1), ("l", 1)):
        d.call("solid.cylinder", name=P + "flange-" + side, diameter="wheel_hub_flange_d",
               height=str(HUB_FLANGE_T), axis=[0, 1, 0],
               base=["0", "{} * (wheel_hub_w / 2 - {}) - {}".format(sg, HUB_FLANGE_INSET, HUB_FLANGE_T / 2), AZ],
               **join)
    d.call("solid.cylinder", name=P + "bore", diameter="wheel_axle_d", height="wheel_hub_w + 20",
           axis=[0, 1, 0], base=["0", "-wheel_hub_w / 2 - 10", AZ], operation="cut", targets=[SPOKES])
    r_j = v["wheel_rim_d"] / 2 - FLANGE_H - BED_T / 2           # les rayons finissent au milieu du fond de jante
    r0 = v["wheel_hub_flange_d"] / 2 - 3
    for side, sg, shift in (("r", -1, 0.0), ("l", 1, 180.0 / SPOKE_COUNT)):
        a = math.radians(shift)
        dy, dr = -sg * y_fl, r_j - r0
        d.call("solid.cylinder", name=P + "spoke-" + side, radius=str(SPOKE_R),
               height=str(math.hypot(dy, dr)), axis=[dr * math.sin(a), dy, dr * math.cos(a)],
               base=[str(r0 * math.sin(a)), str(sg * y_fl), "{} + ({})".format(AZ, r0 * math.cos(a))],
               **join)
        d.call("solid.pattern.circular", name=P + "spokes-" + side, features=[P + "spoke-" + side],
               axis=AXIS, count=str(SPOKE_COUNT), angle="360")
    # ---- référence de liaison : le centre de roue, dans le plan médian (normale -Y = axe)
    d.call("sketch.create", name=REFS_SK, plane=MID)
    d.call("sketch.point", point=["0", AZ])
    d.call("sketch.finish")
    dw.to_component(d, NAME, P, grounded=False)
    # aspect : pneu noir mat, jante alu, moyeu et rayons acier
    for body, color, pbr in (
            (TIRE, "#141414", {"metallic": 0.0, "roughness": 0.9, "dielectric_ior": 1.5}),
            (RIM, "#c9ccd1", {"metallic": 1.0, "roughness": 0.3, "dielectric_ior": 1.5}),
            (SPOKES, "#9aa0a6", {"metallic": 1.0, "roughness": 0.4, "dielectric_ior": 1.5})):
        d.call("appearance.assign", bodies=[body], color=color, opacity=1, pbr=pbr)


def hole_volume(r1, r2, a):
    """Volume qu'un cylindre radial de rayon a retire à une virole de rayons r1 < r2."""
    n, tot = 2000, 0.0
    for k in range(n + 1):
        t = -a + 2 * a * k / n
        f = 2 * math.sqrt(max(a * a - t * t, 0.0)) * (math.sqrt(r2 * r2 - t * t) - math.sqrt(r1 * r1 - t * t))
        tot += f * (1 if k in (0, n) else 4 if k % 2 else 2)
    return tot * (2 * a / n) / 3


def check(d, c, label=""):
    v = dw.values(d)
    b = dw.bodies(d)
    ok = all(n in b and b[n]["closed"] for n in (TIRE, RIM, SPOKES))
    c.true(label + "pneu, jante et rayons presents et fermes", ok, str(sorted(b)))
    if not ok:
        return v
    z, R, r = v["wheel_axle_z"], v["wheel_tire_d"] / 2, v["wheel_tire_w"] / 2
    rd, rw, hw = v["wheel_rim_d"] / 2, v["wheel_rim_w"] / 2, v["wheel_hub_w"] / 2
    major = R - r
    c.true(label + "le pneu coiffe la jante", major - r < rd < major,
           "pneu de {:.0f} a {:.0f}, jante a {:.0f}".format(major - r, R, rd))
    c.equal(label + "pneu : boite", dw.bbox(b[TIRE]), [-R, -r, 0, R, r, 2 * R], tol=2e-4)
    c.equal(label + "pneu : volume du tore", b[TIRE]["volume_mm3"], 2 * math.pi ** 2 * major * r ** 2, tol=2e-4)
    c.equal(label + "le pneu touche le sol (Z = 0)", dw.bbox(b[TIRE])[2], 0.0, tol=1e-3)
    r_in = rd - FLANGE_H - BED_T
    vol = (2 * math.pi * (r_in + BED_T / 2) * 2 * rw * BED_T
           + 2 * 2 * math.pi * (rd - FLANGE_H / 2) * FLANGE_T * FLANGE_H
           - HOLE_COUNT * hole_volume(r_in, r_in + BED_T, HOLE_R))
    c.equal(label + "jante : boite", dw.bbox(b[RIM]), [-rd, -rw, z - rd, rd, rw, z + rd], tol=2e-4)
    c.equal(label + "jante : volume du U", b[RIM]["volume_mm3"], vol, tol=2e-4)
    sb = dw.bbox(b[SPOKES])
    c.equal(label + "moyeu : largeur", [sb[1], sb[4]], [-hw, hw])
    r_j = rd - FLANGE_H - BED_T / 2
    reach = (sb[5] - sb[2]) / 2
    c.true(label + "les rayons atteignent le fond de jante", r_j - 1 <= reach <= r_j + 2 * SPOKE_R,
           "rayon atteint {:.1f} pour {:.1f}".format(reach, r_j))
    solid = math.pi / 4 * (v["wheel_hub_d"] ** 2 - v["wheel_axle_d"] ** 2) * 2 * hw
    c.true(label + "moyeu et {} rayons presents".format(2 * SPOKE_COUNT),
           solid < b[SPOKES]["volume_mm3"] < solid + 2.5e5, "volume {:.0f} mm3".format(b[SPOKES]["volume_mm3"]))
    # collisions internes : le pneu ne mord pas la jante ; les rayons finissent DANS le fond
    # de jante (c'est voulu : ils y sont ancrés), donc la paire rayons/jante est déclarée
    r = d.call("inspect.interference", bodies=[TIRE, RIM, SPOKES],
               exclude_pairs=[[SPOKES, RIM, "tetes de rayons ancrees dans le fond de jante"]])
    hits = [(i["a"], i["b"], round(i["volume_mm3"])) for i in r["interferences"]
            if i.get("intent") != "intended" and i["volume_mm3"] > 1]
    c.true(label + "aucune collision pneu / jante / moyeu", not hits, str(hits)[:200])
    return v


def main():
    c = dw.Checks()
    with dw.open_model() as d:
        v = dw.values(d)
        if "wheel_axle_z" not in v:
            print("Parametres absents : lancer dw01_parameters d'abord.")
            return 1
        print("Purge : {} element(s) retire(s)".format(dw.purge_wheel(d)))
        build(d, v)
        v = check(d, c)
        pts = {p["id"]: p["world"] for p in d.call("sketch.inspect", sketch=REFS_SK)["points"]}
        c.equal("centre de roue (reference de liaison)", pts["p1"], [0, 0, v["wheel_axle_z"]])
        c.equal("centre de masse sur l'axe", dw.center(d, NAME), [0, 0, v["wheel_axle_z"]], tol=1e-3)
        # la roue suit-elle ses paramètres ? (pneu un peu plus gros, puis retour). Avec la
        # section ronde du dessin, un pneu de 120 mord les rebords de la jante de 73 : rester en dessous.
        trial = {"wheel_tire_d": "700", "wheel_tire_w": "114"}
        before = {k: dw.parameters(d)[k]["expression"] for k in trial}
        try:
            d.call("parameters.change", changes=trial)
            check(d, c, "[pneu 700 x 114] ")
        finally:
            d.call("parameters.change", changes=before)
        check(d, c, "[retour] ")
        if not c.failures:
            dw.screenshot(d, "dw02_wheel_iso.png", view="iso")
            dw.screenshot(d, "dw02_wheel_side.png", view="front")
            dw.save(d)
    print("Roue : pneu {:.0f} x {:.0f}, jante {:.0f} x {:.0f}, moyeu {:.0f}, axe a Z = {:.0f}".format(
        v["wheel_tire_d"], v["wheel_tire_w"], v["wheel_rim_d"], v["wheel_rim_w"],
        v["wheel_hub_w"], v["wheel_axle_z"]))
    return c.summary("dw02_wheel")


if __name__ == "__main__":
    sys.exit(main())
