# DirtWing / SolidCraft — la monowheel : roue ARRIÈRE de motocross 19 pouces, pneu sable.
# Usage : py -3.13 cad/solidcraft/dw02_wheel.py      (après dw01_parameters)
#
# Décision de Steven (2026-12-21) : la roue de fat bike 20 x 4.0 (première version, reprise
# du rowBike) est trop fragile pour encaisser les chocs. Roue arrière de motocross type
# Yamaha YZ : jante alu à rayons 19 x 2.15, SANS disque de frein ni flasque de freinage, pneu
# sable robuste 110/90-19 (Michelin StarCross Sand ou équivalent). La construction reste celle
# de rb06_roues du rowBike.
# Décision de Steven (2026-12-22) : une COURONNE de 52 dents de motocross (chaîne 520) et son
# porte-couronne côté DROIT du moyeu (Y négatif), pour RÉSERVER la place d'une transmission
# future par chaîne, couronne et pignon. Rien d'autre de la transmission n'est dessiné.
# Repère DirtWing : axe de roue selon Y, plan de roue = plan médian Y = 0, roue posée sur le
# sol (contact à l'origine).
#
# Ce que le script garantit — formes de principe, cotes TYPIQUES ou ESTIMÉES à remplacer par
# celles de la roue achetée (paramètres wheel_*) :
# - dw-wheel-tire   : pneu, tore de section ronde de diamètre wheel_tire_w (crampons et
#                     palettes du pneu sable non dessinés) ;
# - dw-wheel-rim    : jante en U (fond + deux rebords), pleine ;
# - dw-wheel-spokes : moyeu nu alésé pour l'axe, deux flasques, 36 rayons croisés d'un
#                     flasque à l'autre, porte-couronne côté droit ;
# - dw-wheel-sprocket : couronne (disque, dents en pointe entre les creux de rouleaux, alésage,
#                     six trous de fixation). Cotes d'une couronne de type Yamaha YZ, DE MÉMOIRE,
#                     à vérifier sur la pièce achetée (paramètres wheel_sprocket_*).
# Le composant dw-wheel n'est lié à rien pour l'instant : le bras oscillant (script suivant)
# le portera par une liaison pivot sur l'axe de roue (point p1 de dw-wheel-refs-sk).
#
# Les rayons sont PROCÉDURAUX (longueur et inclinaison calculées ici à partir des valeurs du
# modèle) : après un changement de wheel_rim_d, wheel_hub_w ou wheel_hub_flange_d, relancer.
# La couronne aussi (diamètres calculés ici à partir du nombre de dents et du pas).

import math
import sys

import dw_common as dw

NAME = "dw-wheel"
P = NAME + "-"
TIRE, RIM, SPOKES, SPROCKET = P + "tire", P + "rim", P + "spokes", P + "sprocket"
REFS_SK = P + "refs-sk"                         # p1 = centre de roue, sur l'axe
AZ = "wheel_axle_z"
AXIS = {"origin": ["0", "0", AZ], "dir": [0, 1, 0]}
MID = {"origin": [0, 0, 0], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]}   # plan médian, u = X, v = Z

BED_T, FLANGE_T, FLANGE_H = 4, 5, 14            # jante : fond de 4, rebords de 5 x 14
HOLE_COUNT, HOLE_R = 0, 18                      # lumières du fond de jante : aucune (jante de cross pleine)
SPOKE_COUNT, SPOKE_R = 18, 2.5                  # rayons PAR FLASQUE (36 en tout) ; diamètre grossi pour être visible
HUB_FLANGE_T, HUB_FLANGE_INSET = 4, 22          # flasques du moyeu : épaisseur, retrait depuis le bout
ROLLER_D = 10.16                                # rouleau d'une chaîne 520
CARRIER_T, CARRIER_MARGIN = 8, 10               # porte-couronne : épaisseur, matière au-delà du cercle de perçage
BOLT_COUNT, BOLT_D = 6, 8.5                     # fixation de la couronne


TOOTH_TIP = 1.6                                 # largeur d'une pointe de dent, au diamètre extérieur


def tooth_gap(v):
    """Le creux entre deux dents, en haut de la couronne (x, z depuis l'axe) : fond rond au rayon
    du rouleau, flancs droits qui montent jusqu'aux pointes des deux dents voisines.
    Retourne (points du creux, de la pointe gauche à la pointe droite ; aire retirée au disque)."""
    n, pitch_d, outer_d, _ = sprocket_dims(v)
    rr, ro, rp = ROLLER_D / 2, outer_d / 2, pitch_d / 2
    half = math.pi / n - TOOTH_TIP / 2 / ro
    pts = [(-ro * math.sin(half), ro * math.cos(half))]
    pts += [(rr * math.cos(math.radians(a)), rp + rr * math.sin(math.radians(a))) for a in range(200, 341, 10)]
    pts.append((ro * math.sin(half), ro * math.cos(half)))
    area = abs(sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(pts, pts[1:] + pts[:1]))) / 2
    area += ro * ro / 2 * (2 * half - math.sin(2 * half))            # segment entre la corde des deux pointes et le cercle extérieur
    return pts, area


def sprocket_dims(v):
    """Diamètres primitif et extérieur, et les cotes axiales (Y, négatives : côté droit)."""
    n, p = int(round(v["wheel_sprocket_teeth"])), v["wheel_chain_pitch"]
    pitch_d = p / math.sin(math.pi / n)
    outer_d = p * (0.6 + 1 / math.tan(math.pi / n))
    y_out = -(v["wheel_sprocket_y"] + v["wheel_sprocket_t"] / 2)          # face extérieure de la couronne
    return n, pitch_d, outer_d, y_out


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
    # porte-couronne, côté droit : un flasque du moyeu, contre la face intérieure de la couronne
    n, pitch_d, outer_d, y_out = sprocket_dims(v)
    y_in = y_out + v["wheel_sprocket_t"]
    d.call("solid.cylinder", name=P + "carrier", diameter=str(v["wheel_sprocket_pcd"] + 2 * CARRIER_MARGIN), height=str(CARRIER_T),
           axis=[0, 1, 0], base=["0", str(y_in), AZ], **join)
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
    # ---- couronne : disque, alésage, creux de rouleaux sur le cercle primitif, trous de fixation
    cut = {"operation": "cut", "targets": [SPROCKET]}
    d.call("solid.cylinder", name=SPROCKET, body_name=SPROCKET, operation="new", diameter=str(outer_d),
           height="wheel_sprocket_t", axis=[0, 1, 0], base=["0", str(y_out), AZ])
    d.call("solid.cylinder", name=SPROCKET + "-bore", diameter="wheel_sprocket_bore", height="wheel_sprocket_t + 4",
           axis=[0, 1, 0], base=["0", str(y_out - 2), AZ], **cut)
    # dents en POINTE (demande de Steven, 2026-12-23) : un creux dessiné, répété autour de l'axe
    gap, _ = tooth_gap(v)
    k_out = (outer_d / 2 + 3) / (outer_d / 2)
    gap = gap + [(gap[-1][0] * k_out, gap[-1][1] * k_out), (gap[0][0] * k_out, gap[0][1] * k_out)]
    d.call("sketch.create", name=SPROCKET + "-seat-sk", plane={"origin": ["0", str(y_in + 2), AZ], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]})
    d.call("sketch.line", points=[list(q) for q in gap], closed=True)
    d.call("sketch.finish")
    d.call("solid.extrude", sketch=SPROCKET + "-seat-sk", distance="wheel_sprocket_t + 4", direction="positive", name=SPROCKET + "-seat", **cut)
    d.call("solid.pattern.circular", name=SPROCKET + "-seats", features=[SPROCKET + "-seat"], axis=AXIS, count=str(n), angle="360")
    for key, radius, dia, count in (("bolt", v["wheel_sprocket_pcd"] / 2, BOLT_D, BOLT_COUNT),):
        d.call("solid.cylinder", name="{}-{}".format(SPROCKET, key), diameter=str(dia), height="wheel_sprocket_t + 4",
               axis=[0, 1, 0], base=["0", str(y_out - 2), "{} + {}".format(AZ, radius)], **cut)
        d.call("solid.pattern.circular", name="{}-{}s".format(SPROCKET, key), features=["{}-{}".format(SPROCKET, key)],
               axis=AXIS, count=str(count), angle="360")
    # ---- référence de liaison : le centre de roue, dans le plan médian (normale -Y = axe)
    d.call("sketch.create", name=REFS_SK, plane=MID)
    d.call("sketch.point", point=["0", AZ])
    d.call("sketch.finish")
    dw.to_component(d, NAME, P, grounded=False)
    # aspect : pneu noir mat, jante alu, moyeu et rayons acier
    for body, color, pbr in (
            (TIRE, "#141414", {"metallic": 0.0, "roughness": 0.9, "dielectric_ior": 1.5}),
            (RIM, "#c9ccd1", {"metallic": 1.0, "roughness": 0.3, "dielectric_ior": 1.5}),
            (SPOKES, "#9aa0a6", {"metallic": 1.0, "roughness": 0.4, "dielectric_ior": 1.5}),
            (SPROCKET, "#c9a227", {"metallic": 1.0, "roughness": 0.35, "dielectric_ior": 1.5})):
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
    ok = all(n in b and b[n]["closed"] for n in (TIRE, RIM, SPOKES, SPROCKET))
    c.true(label + "pneu, jante, rayons et couronne presents et fermes", ok, str(sorted(b)))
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
    solid += math.pi / 4 * ((v["wheel_sprocket_pcd"] + 2 * CARRIER_MARGIN) ** 2 - v["wheel_hub_d"] ** 2) * CARRIER_T
    c.true(label + "moyeu et {} rayons presents".format(2 * SPOKE_COUNT),
           solid < b[SPOKES]["volume_mm3"] < solid + 2.5e5, "volume {:.0f} mm3".format(b[SPOKES]["volume_mm3"]))
    # couronne : côté droit, diamètres d'une 52 dents au pas de 15,875, volume du disque denté
    n, pitch_d, outer_d, y_out = sprocket_dims(v)
    kb, t = dw.bbox(b[SPROCKET]), v["wheel_sprocket_t"]
    c.equal(label + "couronne : boite (cote droit, Y negatif)", kb, [-outer_d / 2, y_out, z - outer_d / 2, outer_d / 2, y_out + t, z + outer_d / 2], tol=2e-3)
    c.true(label + "couronne : entre le flasque a rayons et le bout du moyeu", -hw < kb[1] and kb[4] + CARRIER_T <= -(hw - HUB_FLANGE_INSET) - HUB_FLANGE_T / 2 + 1e-6,
           "couronne de Y = {:.1f} a {:.1f}, porte-couronne jusqu'a {:.1f}".format(kb[1], kb[4], kb[4] + CARRIER_T))
    rr, rp = ROLLER_D / 2, pitch_d / 2
    seat = tooth_gap(v)[1]
    want = (math.pi / 4 * (outer_d ** 2 - v["wheel_sprocket_bore"] ** 2) - n * seat - BOLT_COUNT * math.pi / 4 * BOLT_D ** 2) * t
    c.equal(label + "couronne : volume ({} dents en pointe, {} trous)".format(n, BOLT_COUNT), b[SPROCKET]["volume_mm3"], want, tol=1e-3)
    c.true(label + "couronne : les trous de fixation tombent dans la matiere, sur le porte-couronne",
           v["wheel_sprocket_bore"] / 2 + BOLT_D / 2 + 2 <= v["wheel_sprocket_pcd"] / 2 <= rp - rr - BOLT_D / 2 - 2, "cercle de percage {:.0f}".format(v["wheel_sprocket_pcd"]))
    # collisions internes : le pneu ne mord pas la jante ; les rayons finissent DANS le fond
    # de jante (c'est voulu : ils y sont ancrés), donc la paire rayons/jante est déclarée
    r = d.call("inspect.interference", bodies=[TIRE, RIM, SPOKES, SPROCKET],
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
        com = dw.center(d, NAME)                       # la couronne déporte le centre de masse vers la droite, pas hors de l'axe
        c.equal("centre de masse sur l'axe", [com[0], com[2]], [0, v["wheel_axle_z"]], tol=1e-3)
        c.true("centre de masse deporte cote couronne", com[1] < 0, "Y = {:.1f}".format(com[1]))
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
    n, pitch_d, outer_d, y_out = sprocket_dims(v)
    print("Couronne : {} dents, primitif {:.1f}, exterieur {:.1f}, de Y = {:.1f} a {:.1f} ; chaine 520 (largeur ~17) de Y = {:.1f} a {:.1f}".format(
        n, pitch_d, outer_d, y_out, y_out + v["wheel_sprocket_t"], -v["wheel_sprocket_y"] - 8.5, -v["wheel_sprocket_y"] + 8.5))
    print("Roue : pneu {:.0f} x {:.0f}, jante {:.0f} x {:.0f}, moyeu {:.0f}, axe a Z = {:.0f}".format(
        v["wheel_tire_d"], v["wheel_tire_w"], v["wheel_rim_d"], v["wheel_rim_w"],
        v["wheel_hub_w"], v["wheel_axle_z"]))
    return c.summary("dw02_wheel")


if __name__ == "__main__":
    sys.exit(main())
