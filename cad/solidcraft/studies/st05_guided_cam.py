# DirtWing / SolidCraft — ÉTUDE : came mobile à flasques guidée entre membrure haute et membrure
# INTERMÉDIAIRE des panneaux jumeaux, bras de profondeur conventionnelle (PAS le modèle).
# Usage : py -3.13 cad/solidcraft/studies/st05_guided_cam.py
#
# Décidé par Steven le 2026-12-22 :
# - chape intermédiaire : axe de chape à 80 mm de la lame, reculé de 60 mm du bout ;
# - la came est sur l'axe de la chape, avec sa piste d'appui (option A) ;
# - pas de rails dédiés : les membrures des panneaux jumeaux servent de rails, garnies de téflon ;
#   la came mobile porte des flasques de guidage ronds ;
# - des membrures INTERMÉDIAIRES, entre membrure haute et membrure basse, renforcent le bas du U
#   et donnent l'appui bas des flasques : le bras s'affine ;
# - les lames se contractent vers le haut, le U reste ouvert vers le haut ;
# - le bras reste conventionnel : il ne descend pas plus bas sous la ligne axe de roue - pivot
#   qu'un bras ordinaire, quitte à déplacer les cames dans le bras.
# - (suite) le U est deux fois moins haut à la connexion à l'axe de roue ; ses deux embases
#   restent parallèles ; la membrure haute monte progressivement vers sa hauteur de guidage.
# Choix de Claude, À VALIDER :
# - la membrure haute atteint sa pleine hauteur au nœud où commence la course de la came mobile ;
#   avant ce nœud elle passe sous la ligne des cames : l'axe de la came fixe est porté par une
#   chape alu qui monte de la membrure haute ;
# - pour tenir la garde au sol, la LIGNE DES CAMES est remontée au-dessus de la ligne axe de
#   roue - pivot (paramètre calculé `lift`) ; les réas de passage restent sur la ligne des cames,
#   donc au-dessus de l'axe de pivot, sur leur propre axe ;
# - membrure haute et membrure intermédiaire sont parallèles à la ligne des cames, à égale
#   distance de part et d'autre ; le flasque a le rayon de la piste de tirage plus 3 mm ;
# - seule la came MOBILE porte des flasques ; la came fixe est tenue par son axe ;
# - la chape est dessinée en deux oreilles qui enjambent la piste d'appui.
# Non dessiné : bandes de téflon (leur épaisseur est comptée dans le jeu), semelle de la chape
# sur la lame, évidements des flasques et des joues (comptés par un taux de matière).

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import dw_arm  # noqa: E402
import dw_blade  # noqa: E402
import dw_cam  # noqa: E402
import dw_common as dw  # noqa: E402

# La structure (treillis, chapes moulées, axes) est celle du modèle : module dw_arm, paramètres
# swing_*, blade_pin_* et cam_axle_d lus dans le modèle (dw01_parameters). Ci-dessous, ce qui
# ne sert qu'à l'étude des cames, des lames et des chapes de bout de lame.
STUDY = {   # mm
    "flange_rim": 18.0,       # largeur de la couronne du flasque (le reste : 6 rayons de 15)
    "clevis_t": 3.0,          # épaisseur d'une oreille de chape
    "clevis_len": 65.0,       # longueur de lame prise par la chape (deux trous à 13 et 51)
    "seat_rim_t": 2.0,        # épaisseur de la jante de la piste d'appui
    "band_gap": 0.3,          # jeu de fonctionnement entre bande de contact et lame
    "plate_fill": 0.4,        # part de matière restante dans les joues après évidement (non modélisé)
}
# Paramètres du bras à lames, figés ici le 2026-12-22 : ce bras a quitté le modèle (bras affiné),
# l'étude de compression est conservée pour la spécification du pied de mât.
FROZEN = {"blade_pin_height": 80.0, "blade_pin_inset": 60.0, "cam_axle_d": 18.0,
          "swing_pivot_z": 250.0, "swing_arm_depth": 70.0, "swing_axle_height_ratio": 0.5, "swing_panel_inner_y": 92.0,
          "swing_bay": 150.0, "swing_lug": 45.0, "swing_chord_d": 16.0, "swing_chord_wall": 1.5, "swing_web_d": 10.0,
          "swing_web_wall": 1.0, "swing_tie_clear": 10.0, "swing_cam_s0": 45.0, "swing_cam_flange": 3.0,
          "swing_cam_side_gap": 3.0, "swing_flange_t": 2.0, "swing_flange_gap": 3.0, "swing_flange_lip": 3.0,
          "swing_flange_overlap": 12.0, "swing_ptfe_t": 1.5, "swing_guide_play": 0.3, "swing_pass_clear": 5.0,
          "swing_cable_d": 2.5, "swing_pivot_d": 20.0, "swing_pass_axle_d": 12.0, "swing_lug_t": 22.0, "swing_lug_skin": 3.0,
          "swing_lug_wall": 4.0, "swing_lug_boss": 6.0, "swing_lug_rib_h": 3.0, "swing_lug_rib_w": 5.0,
          "swing_lug_window_min": 5.0, "swing_lug_window_max": 30.0, "swing_screw_d": 5.0}
VARIANTS = {"C": ("chape 80 / 60, flasques entre membrure haute et membrure intermediaire, bras conventionnel", {}, {}, {})}
RHO_CARBON, RHO_ALU = 1.6e-3, 2.7e-3      # g/mm3
RHO_BAND = {"ABS": 1.05e-3, "PTFE": 2.2e-3}
PREFIX = "st-gc-"
WHEEL = ["dw-wheel-tire", "dw-wheel-rim", "dw-wheel-spokes"]


def tube(d, name, a, b, dia):
    ax = [q - p for p, q in zip(a, b)]
    length = math.sqrt(sum(c * c for c in ax))
    d.call("solid.cylinder", name=PREFIX + name, body_name=PREFIX + name, operation="new",
           base=a, axis=ax, diameter=dia, height=length)
    return length


def prism(d, arm, name, y, points, width, bore=None, hole=None):
    """Solide prismatique dessiné dans le plan du bras à l'ordonnée y, extrudé de part et d'autre."""
    d.call("sketch.create", name=PREFIX + name + "-sk", plane=arm.plane(y))
    d.call("sketch.line", closed=True, points=points)
    if hole:
        d.call("sketch.line", closed=True, points=hole)
    if bore:
        d.call("sketch.circle.center", center=[bore[0], bore[2] if len(bore) > 2 else 0], radius=bore[1])
    d.call("sketch.finish")
    d.call("solid.extrude", sketch=PREFIX + name + "-sk", distance=width, direction="symmetric",
           operation="new", name=PREFIX + name, body_name=PREFIX + name)


def hits(d, bodies, against):
    r = d.call("inspect.interference", bodies=bodies, against=against)
    return [(i["a"][len(PREFIX):] if i["a"].startswith(PREFIX) else i["a"],
             i["b"][len(PREFIX):] if i["b"].startswith(PREFIX) else i["b"], round(i["volume_mm3"]))
            for i in r["interferences"] if i["volume_mm3"] > 1]


def study(d, v, key):
    title, blade_over, cam_over, arm_over = VARIANTS[key]
    blade = dw_blade.Blade(**dict(dw_blade.DEFAULT, pin_height=v["blade_pin_height"], pin_inset=v["blade_pin_inset"]))
    cam = dw_cam.Cam(blade, **dict(dw_cam.DEFAULT, bore_d=v["cam_axle_d"], seat_trim=True,
                                   seat_cap=math.hypot(v["blade_pin_height"], v["blade_pin_inset"]) + 40))
    arm = dw_arm.Arm(v, blade, cam)
    arm.band_w = blade.width(cam.contact_to) + 2                         # largeur maxi de la bande de contact
    arm.clevis_y = arm.band_w / 2 + 1 + STUDY["clevis_t"] / 2
    a = dict(arm.a, **STUDY)
    dw.delete_features(d, PREFIX)
    L, n, st, s0, D = arm.L, arm.bays, arm.stations, arm.s0, cam.p["draw_length"]
    print("\n=== Variante {} : {} ===".format(key, title))

    # 1. Les cames : loi d'effort au tirage, pour UNE lame
    print("Cames : let-off {:.0f} %, pointe {:.0f} N, vallee {:.0f} N ; {:.0f} J stockes par lame sur {:.0f} mm de tirage".format(
        100 * cam.let_off, cam.f_peak, cam.f_valley, cam.energy_j, D))
    print("  piste de tirage ronde r = {:.1f} ; piste de puissance : levier {:.1f} a {:.1f}, rayon de courbure mini {:.1f} ; rotation {:.0f} deg ; encombrement r = {:.0f}".format(
        cam.r_draw, min(cam.lever), max(cam.lever), min(cam.curvature_radius), math.degrees(cam.phi[-1]), arm.cam_r))
    if cam.seat_r:
        print("  piste d'appui : axe a {:.0f} du bout de lame vers l'autre came et {:.0f} cote dos ; rayon {:.1f} a {:.1f} (moyeu {:.1f}) ; {} deg actifs ; lame suivie a moins de 1 mm du patin sur {:.0f} a {:.0f} mm (moyenne {:.0f})".format(
            cam.inset, cam.drop, cam.seat_min, max(cam.seat_r), cam.r_min, cam.seat_arc, cam.hug_min, cam.hug_max, cam.hug_mean))
    print("  tirage  effort tirage  course lame  effort lame  rotation came")
    for x in range(0, int(D) + 1, 20):
        phi, xb, c, f, q = cam.at_draw(x)
        print("  {:5d}     {:6.0f} N    {:6.0f} mm    {:6.0f} N     {:5.0f} deg".format(x, f, xb, q, math.degrees(phi)))
    draws = [D * i / 6 for i in range(7)]                          # sept positions sur toute la course
    shown = [(x,) + cam.at_draw(x) for x in draws]                 # (tirage, rotation, course lame, corde, F, P)
    states = [blade.state(xb) for _, _, xb, _, _, _ in shown]
    sweep = [blade.state(cam.p["preload"] + (cam.p["stroke_max"] - cam.p["preload"]) * i / 10) for i in range(11)]
    end = states[-1]
    print("Lame en fin de tirage : fleche {:.0f}, angle au bout {:.0f} deg, contrainte {:.0f} MPa".format(
        end.sag, math.degrees(end.tip_angle), end.stress))

    # 2. La structure du modèle : treillis, chapes moulées, axes
    carbon, lugs = dw_arm.build_structure(d, arm, PREFIX)

    # 3. Entre panneaux jumeaux : lames, chapes de bout de lame et cames, sur sept positions
    t = cam.p["track_t"]
    for sg in (-1, 1):
        side = "L" if sg > 0 else "R"
        y0, y1 = sg * a["panel_inner_y"], sg * (a["panel_inner_y"] + arm.gap)
        ym = (y0 + y1) / 2
        for k, (state, (x, phi, xb, c, f, q)) in enumerate(zip(states, shown)):
            prism(d, arm, "blade{}{}".format(side, k), ym, [[px + arm.blade_s, py + arm.blade_h] for px, py in state.outline()], arm.w_max)
            # chape : deux oreilles de l'axe au bout de lame, qui enjambent la piste d'appui
            nb = max(2, round(a["clevis_len"] / (blade.L / (len(state.points) - 1))))
            face = [(px + math.sin(pt) * ph / 2, py - math.cos(pt) * ph / 2) for px, py, pt, ph in state.points[:nb + 1]]
            back = [(px - math.sin(pt) * ph / 2, py + math.cos(pt) * ph / 2) for px, py, pt, ph in state.points[:nb + 1]]
            ang = math.atan2(face[0][1] + face[-1][1], face[0][0] + face[-1][0])
            ear = [(14 * math.cos(ang - 2.2), 14 * math.sin(ang - 2.2)), (14 * math.cos(ang + 2.2), 14 * math.sin(ang + 2.2))]
            if math.hypot(ear[0][0] - face[0][0], ear[0][1] - face[0][1]) > math.hypot(ear[1][0] - face[0][0], ear[1][1] - face[0][1]):
                ear.reverse()
            poly = [ear[0], face[0], face[-1], ear[1]]      # s'arrête à la face creuse (la lame est dessinée à largeur constante)
            for end, mir in (("F", None), ("M", c)):
                pts = [[(px if mir is None else mir - px) + s0, py] for px, py in poly]
                for j, lat in enumerate((-1, 1)):
                    prism(d, arm, "clv{}{}{}{}".format(end, side, j, k), ym + lat * arm.clevis_y, pts, a["clevis_t"])
            for j, lat in enumerate((-1, 1)):            # came mobile : son axe et ses deux flasques de guidage
                yf = ym + lat * arm.flange_y
                tube(d, "camMflg{}{}{}".format(side, j, k), arm.world(s0 + c, 0, yf - a["flange_t"] / 2), arm.world(s0 + c, 0, yf + a["flange_t"] / 2), 2 * arm.guide_r)
            tube(d, "pinM{}{}".format(side, k), arm.world(s0 + c, 0, ym - arm.flange_y), arm.world(s0 + c, 0, ym + arm.flange_y), cam.p["bore_d"])
            for name, mirror, sc, lat in (("camF", None, s0, 1), ("camM", c, s0 + c, 1)):
                # joue de puissance d'un côté de la lame, joue de tirage de l'autre, appui au milieu
                prism(d, arm, "{}lobe{}{}".format(name, side, k), ym + lat * arm.track_y,
                      [[px + s0, py] for px, py in cam.placed(phi, mirror_chord=mirror)], t)
                yd = ym - lat * arm.track_y
                tube(d, "{}disc{}{}".format(name, side, k), arm.world(sc, 0, yd - t / 2), arm.world(sc, 0, yd + t / 2), 2 * cam.r_draw)
                if cam.seat_r:                   # jante carbone mince + bande de contact
                    def ring(offset):
                        return [[px + s0, py] for px, py in cam.placed(phi, mirror_chord=mirror, seat=True, offset=offset)]
                    band_out = cam.p["seat_clear"] - a["band_gap"]
                    prism(d, arm, "{}seat{}{}".format(name, side, k), ym, ring(0), arm.band_w, hole=ring(-a["seat_rim_t"]))
                    prism(d, arm, "{}band{}{}".format(name, side, k), ym, ring(band_out), arm.band_w, hole=ring(0))
        # réas de passage sur l'axe de pivot et câbles, au repos
        yd, yp, rc = ym - arm.track_y, ym + arm.track_y, a["cable_d"] / 2
        for j, lane in enumerate((-1, 1)):
            yl = yd + lane * (t / 2 + 0.5)
            tube(d, "pass{}{}".format(side, j), arm.world(L, 0, yl - t / 2), arm.world(L, 0, yl + t / 2), 2 * arm.pass_r)
        c0 = shown[0][3]
        for name, sc, up in (("F", s0, 1), ("M", s0 + c0, -1)):      # came fixe : par-dessus ; mobile : par-dessous
            r1, r2 = cam.r_draw + rc, arm.pass_r + rc
            beta = math.asin((r2 - r1) / (L - sc))
            nx, nh = -math.sin(beta), up * math.cos(beta)
            yl = yd + (-1 if up > 0 else 1) * (t / 2 + 0.5)
            tube(d, "cableD{}{}".format(name, side), arm.world(sc + r1 * nx, r1 * nh, yl), arm.world(L + r2 * nx, r2 * nh, yl), a["cable_d"])
        tx, th = cam.track[0]                                         # câbles de puissance, croisés d'un axe à l'autre
        for name, p0, p1, lane in (("F", (s0 + tx, th), (s0 + c0 - cam.r_min, 0), -1), ("M", (s0 + c0 - tx, th), (s0 + cam.r_min, 0), 1)):
            tube(d, "cableP{}{}".format(name, side), arm.world(p0[0], p0[1], yp + lane * 1.5), arm.world(p1[0], p1[1], yp + lane * 1.5), a["cable_d"])

    # 4. Mesures
    b = dw.bodies(d)
    mine = [x for x in b if x.startswith(PREFIX)]

    def group(*keys):
        return [x for x in mine if any(x[len(PREFIX):].startswith(k) for k in keys)]
    tubes, alu = group("truss"), group("lug")
    blades, cams, axles = group("blade"), group("cam"), group("axle", "pivot", "pinf", "passaxle")
    clevises, flanges, pins = group("clv"), group("camMflg"), group("pinM")
    sheaves, draw_cables, power_cables = group("pass"), group("cableD"), group("cableP")
    structure = tubes + alu
    solid = {"metallic": 0.6, "roughness": 0.4, "dielectric_ior": 1.5}
    d.call("appearance.assign", bodies=tubes, color="#1b1c1f", opacity=1, pbr={"metallic": 0.2, "roughness": 0.35, "dielectric_ior": 1.5})
    d.call("appearance.assign", bodies=[x for x in clevises + pins if x.endswith("0")], color="#8a8f98", opacity=1, pbr=solid)
    d.call("appearance.assign", bodies=[x for x in clevises + pins if not x.endswith("0")], color="#8a8f98", opacity=0.3)
    d.call("appearance.assign", bodies=alu + axles, color="#b9bec6", opacity=1, pbr={"metallic": 1.0, "roughness": 0.3, "dielectric_ior": 1.5})
    d.call("appearance.assign", bodies=[x for x in blades if x.endswith("0")], color="#e0a020", opacity=1,
           pbr={"metallic": 0.0, "roughness": 0.4, "dielectric_ior": 1.5})
    d.call("appearance.assign", bodies=[x for x in blades if not x.endswith("0")], color="#d04a1c", opacity=0.55)
    d.call("appearance.assign", bodies=[x for x in cams if "lobe" in x and x.endswith("0")], color="#2f6fb5", opacity=1, pbr=solid)
    d.call("appearance.assign", bodies=[x for x in cams if "disc" in x and x.endswith("0")], color="#7fb2e5", opacity=1, pbr=solid)
    d.call("appearance.assign", bodies=[x for x in cams if "seat" in x and x.endswith("0")], color="#1b1c1f", opacity=1, pbr=solid)
    d.call("appearance.assign", bodies=[x for x in cams if "band" in x and x.endswith("0")], color="#f2f2ee", opacity=1,
           pbr={"metallic": 0.0, "roughness": 0.5, "dielectric_ior": 1.5})
    d.call("appearance.assign", bodies=[x for x in flanges if x.endswith("0")], color="#9fd0f5", opacity=0.45)
    d.call("appearance.assign", bodies=[x for x in cams if not x.endswith("0")], color="#2f6fb5", opacity=0.25)
    d.call("appearance.assign", bodies=sheaves, color="#7fb2e5", opacity=1, pbr=solid)
    d.call("appearance.assign", bodies=draw_cables, color="#1a8a3a", opacity=1, pbr={"metallic": 0.0, "roughness": 0.6, "dielectric_ior": 1.5})
    d.call("appearance.assign", bodies=power_cables, color="#c01818", opacity=1, pbr={"metallic": 0.0, "roughness": 0.6, "dielectric_ior": 1.5})

    section = dw_arm.section
    m_carbon = (carbon["chord"] * section(a["chord_d"], a["chord_wall"]) + carbon["web"] * section(a["web_d"], a["web_wall"])) * RHO_CARBON
    m_alu = sum(b[x]["volume_mm3"] for x in alu) * RHO_ALU
    m_rail = 0.0
    def vol(part):
        return b[PREFIX + "camF" + part + "L0"]["volume_mm3"]
    width = arm.w_max + 2 * (a["cam_side_gap"] + t)
    m_plates = (vol("lobe") + vol("disc")) * a["plate_fill"] * RHO_ALU
    m_rim = vol("seat") * RHO_ALU if cam.seat_r else 0.0
    m_hub = math.pi * (cam.r_min ** 2 - (cam.p["bore_d"] / 2) ** 2) * width * RHO_ALU
    flange_area = math.pi * (arm.guide_r ** 2 - (arm.guide_r - a["flange_rim"]) ** 2) + 6 * 15 * (arm.guide_r - a["flange_rim"] - cam.r_min)
    v_band = vol("band") if cam.seat_r else 0.0
    box = [min(b[x]["bbox"]["min"][i] for x in structure + axles) for i in range(3)] + \
          [max(b[x]["bbox"]["max"][i] for x in structure + axles) for i in range(3)]
    zs = [b[x]["bbox"] for x in blades + cams]
    pz = arm.world(L, -arm.lift, 0)
    print("Bras : entraxe axe de roue - pivot {:.0f} ; pivot a X = {:.0f}, Z = {:.0f} ; {} mailles ; ligne des cames remontee de {:.0f} ; membrure basse a {:.0f} sous la ligne axe - pivot".format(
        L, pz[0], pz[2], n, arm.lift, arm.base - arm.lift))
    print("Hauteur du U : {:.0f} a l'axe de roue, pleine hauteur a partir de s = {:.0f} ; membrure haute sous l'axe de la came fixe de {:.0f}".format(
        arm.top(st[0]) + arm.base, arm.s_full, -arm.top(s0)))
    print("Pleine hauteur d'un panneau : {:.0f} (membrure haute a +{:.0f}, intermediaire a -{:.0f}, basse a -{:.0f} de la ligne des cames) ; axe de came fixe a {:.0f} de l'axe de roue le long du bras".format(
        arm.rail_h + arm.base, arm.rail_h, arm.rail_h, arm.base, s0))
    lowest = min(b[x]["bbox"]["min"][2] for x in mine)
    print("Point le plus bas de l'ensemble (bras, cames, lames, tous etats) : Z = {:.0f} mm du sol".format(lowest))
    top_lo, top_hi = arm.top(s0 + arm.chord_end), arm.top(s0 + arm.chord_rest)
    print("Guidage : flasque de rayon {:.0f} ; appuis sur membrure intermediaire (h = -{:.0f}) et membrure haute (h = +{:.0f} a +{:.0f}) : base en roulis {:.0f} a {:.0f} mm ; jeu lateral flasque / membrure {:.1f} mm (teflon {:.1f} + jeu {:.1f})".format(
        arm.guide_r, arm.rail_h, top_lo, top_hi, arm.rail_h + top_lo, arm.rail_h + top_hi, a["ptfe_t"] + a["guide_play"], a["ptfe_t"], a["guide_play"]))
    print("  course de la came mobile sur ses membrures : {:.0f} mm (de s = {:.0f} a s = {:.0f})".format(arm.chord_rest - arm.chord_end, s0 + arm.chord_end, s0 + arm.chord_rest))
    for mat, rho in (("alu", RHO_ALU), ("carbone", RHO_CARBON)):
        print("  un flasque evide (couronne de {:.0f} + 6 rayons), {} de {:.0f} mm : {:.0f} g ; les 4 flasques : {:.0f} g".format(
            a["flange_rim"], mat, a["flange_t"], flange_area * a["flange_t"] * rho, 4 * flange_area * a["flange_t"] * rho))
    print("Bande de contact : largeur {:.0f} a {:.0f} mm en suivant la lame (dessinee a {:.0f})".format(blade.width(cam.contact_from), blade.width(cam.contact_to), arm.band_w))
    print("Encombrement du treillis : X {:.0f} a {:.0f}, largeur {:.0f}, Z {:.0f} a {:.0f}".format(box[0], box[3], box[4] - box[1], box[2], box[5]))
    print("Ecart entre panneaux jumeaux : {:.0f} ; jeu lateral pneu / panneau interieur : {:.0f}".format(
        arm.gap, a["panel_inner_y"] - a["chord_d"] / 2 - v["wheel_tire_w"] / 2))
    print("Lames et cames, tous etats : Z de {:.0f} a {:.0f}".format(min(z["min"][2] for z in zs), max(z["max"][2] for z in zs)))
    print("Masse estimee du treillis : carbone {:.0f} g ({:.1f} m de tubes) + chapes alu moulees {:.0f} g + rails {:.0f} g = {:.0f} g (hors axes, cames, colle, lames)".format(
        m_carbon, (carbon["chord"] + carbon["web"]) / 1000, m_alu, m_rail, m_carbon + m_alu + m_rail))
    print("Masse d'une came alu (sans flasque) : joues {:.0f} g (plaques de {:.0f}, matiere restante {:.0f} %) + jante {:.0f} g + moyeu {:.0f} g = {:.0f} g ; bande de contact de {:.1f} mm : {:.0f} g en ABS ou {:.0f} g en PTFE".format(
        m_plates, t, 100 * a["plate_fill"], m_rim, m_hub, m_plates + m_rim + m_hub, cam.p["seat_clear"] - a["band_gap"],
        v_band * RHO_BAND["ABS"], v_band * RHO_BAND["PTFE"]))
    for mat in ("ABS", "PTFE"):
        one = m_plates + m_rim + m_hub + v_band * RHO_BAND[mat]
        print("  came complete, bande {} : {:.0f} g ; les 4 cames : {:.0f} g".format(mat, one, 4 * one))
    print("Collisions structure / roue : {}".format(hits(d, structure + axles, WHEEL) or "aucune"))
    print("Collisions lames (7 positions) / structure et roue : {}".format(hits(d, blades, structure + WHEEL) or "aucune"))
    print("Collisions cames et flasques (7 positions) / structure, axe de roue, pivot et roue : {}".format(hits(d, cams, structure + group("axle", "pivot") + WHEEL) or "aucune"))
    print("Collisions chapes et axes mobiles (7 positions) / structure et roue : {}".format(hits(d, clevises + pins, structure + WHEEL) or "aucune"))
    rest = [y for y in cams if y.endswith("0")] + [y for y in blades if y.endswith("0")]
    print("Poulie de passage : deux reas de rayon {:.1f} par lame, sur leur propre axe au-dessus du pivot ; couplage avec le debattement du bras : {:.2f} mm de cable par degre".format(
        arm.pass_r, arm.pass_r * math.pi / 180))
    print("Collisions reas de passage / structure, cames, lames et roue : {}".format(hits(d, sheaves, structure + cams + blades + WHEEL) or "aucune"))
    print("Collisions cables de tirage (au repos) / structure, cames, lames et roue : {}".format(hits(d, draw_cables, structure + rest + WHEEL) or "aucune"))
    print("Collisions cables de puissance (au repos) / structure, lames et roue : {}".format(hits(d, power_cables, structure + [y for y in blades if y.endswith("0")] + WHEEL) or "aucune"))
    print("Tension maxi : cable de tirage {:.0f} N, cable de puissance {:.0f} N".format(cam.f_peak / 2, max(cam.t_power)))
    for k, (x, phi, xb, c, f, q) in enumerate(shown):
        at = lambda grp: [y for y in grp if y.endswith(str(k))]
        print("Tirage {:3.0f} mm : cames / lames : {} ; chapes / cames : {} ; chapes / lames : {}".format(
            x, hits(d, at(cams), at(blades)) or "aucune", hits(d, at(clevises), at(cams)) or "aucune",
            hits(d, at(clevises), at(blades)) or "aucune"))
    for view in ("iso", "front", "top"):
        dw.screenshot(d, "st05_guided_cam_{}_{}.png".format(key, view), view=view)


def main():
    keys = ["C"]
    for name, got, want, tol in dw_blade.self_check():
        print("{:6s} solveur de lame, {} : {:.2f} (attendu {:.2f})".format("OK" if abs(got - want) <= tol * abs(want) else "ECART", name, got, want))
    with dw.open_model() as d:
        v = {k: val for k, val in dw.values(d).items() if not k.startswith("swing_")}
        v.update(FROZEN)
        if "dw-wheel-tire" not in dw.bodies(d):
            print("Roue absente : lancer dw01_parameters puis dw02_wheel.")
            return 1
        for key in keys:
            study(d, v, key)
    return 0


if __name__ == "__main__":
    sys.exit(main())
