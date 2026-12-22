# DirtWing / SolidCraft — ÉTUDE du bras oscillant en treillis autour de ses lames (PAS le modèle).
# Usage : py -3.13 cad/solidcraft/studies/st03_swingarm.py [A] [B]
#
# Temps 2 de la méthode : démontrer des options chiffrées à Steven AVANT d'écrire le script
# de modélisation. Ce script ouvre le modèle enregistré (la roue), y construit le bras en
# mémoire, mesure, relève les collisions, écrit des captures dans model/ et N'ENREGISTRE RIEN.
#
# Décidé par Steven (2026-12-21) :
# - de chaque côté de la roue, deux panneaux de treillis jumeaux enchâssent une lame ;
# - par lame, une came fixe côté axe de roue et une came mobile sur deux rails, qui se
#   rapproche de la came fixe quand le ressort se comprime ;
# - le treillis est un U : ouvert côté ventre pour laisser la lame se développer, base
#   renforcée par un treillis ; les cames donnent le let-off d'un arc à poulies ;
# - (2026-12-22) chaque came porte SIMULTANÉMENT ses deux pistes à câbles (tirage, et
#   puissance croisée d'un axe à l'autre) et une piste d'appui qui épouse la lame ;
# - cames ultra-légères façon arc à poulies, en composite, bande de contact en ABS ou PTFE.
#   Construction retenue ici : une bobine. Deux joues en plaque carbone (l'une porte la gorge
#   de puissance, l'autre la gorge de tirage) réunies par une jante mince en carbone, large
#   comme la lame, qui porte la bande de contact ; moyeu tubulaire ;
# - variante B retenue (cames sur axes dédiés, pas sur l'axe de roue) ; les câbles de tirage
#   sortent du bras par une poulie de passage près de l'axe d'attache à la planche.
#   Ici : deux réas fous sur l'axe de pivot lui-même, par lame (un par câble de tirage).
# Tout le reste (tables BLADE, CAM, ARM, VARIANTS) est HYPOTHÈSE, réglable ici ; à la
# validation, ces valeurs passeront dans dw01_parameters.py.

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import dw_blade  # noqa: E402
import dw_cam  # noqa: E402
import dw_common as dw  # noqa: E402

BLADE = dict(dw_blade.DEFAULT)      # lame PowerRiser relevée par Steven le 2026-12-22
CAM = dict(dw_cam.DEFAULT)          # let-off 75 %, tirage 180, précharge 10, course de lame 160

ARM = {   # mm
    "bow": 1,                 # +1 : ventre de la lame vers le haut ; -1 : vers le bas
    "cam_s0": 0,              # de l'axe de roue à l'axe de la came fixe, le long du bras
    "cam_flange": 3,          # joue des pistes au-delà du profil
    "cam_side_gap": 3,        # jeu latéral lame / piste et piste / rail
    "pass_clear": 5,          # jeu mini entre un câble de tirage et la came qu'il survole
    "cable_d": 2.5,           # câbles Dyneema (SPEC-001)
    "pivot_z": 250,           # hauteur du pivot au-dessus du sol, pose statique
    "top_axle": 25,           # membrure côté ventre : distance à la ligne des cames, à l'axe
    "top_pivot": 120,         # idem au pivot (le U s'élargit vers la planche)
    "bay": 150,               # longueur visée d'une maille
    "lug": 45,                # longueur de la chape alu d'axe avant le premier nœud
    "panel_inner_y": 92,      # plan du panneau intérieur (moyeu de 150 : 75 + 17)
    "rail_d": 8,              # rails de la came mobile, de part et d'autre de la lame
    "chord_d": 16, "chord_wall": 1.5,     # membrures carbone
    "web_d": 10, "web_wall": 1.0,         # montants, diagonales, entretoises carbone
    "plate_t": 8,             # épaisseur des chapes alu
    "tie_clear": 10,          # jeu mini entre une entretoise et la lame ou une came
    "seat_rim_t": 2.0,        # épaisseur de la jante carbone de la piste d'appui
    "band_gap": 0.3,          # jeu de fonctionnement entre bande de contact et lame
    "plate_fill": 0.5,        # part de matière restante dans les joues après évidement (non modélisé)
}
VARIANTS = {
    "A": ("cames sur l'axe de roue de 25", {}, {}, {}),
    "B": ("cames sur axes dedies de 18", {}, {"bore_d": 18.0}, {"cam_s0": 45}),
}
RHO_CARBON, RHO_ALU = 1.6e-3, 2.7e-3      # g/mm3
RHO_BAND = {"ABS": 1.05e-3, "PTFE": 2.2e-3}
PREFIX = "st-arm-"
WHEEL = ["dw-wheel-tire", "dw-wheel-rim", "dw-wheel-spokes"]


class Arm:
    """Géométrie du bras dans son repère : s de l'axe de roue vers le pivot, h vers le ventre."""

    def __init__(self, v, blade, cam, a):
        self.a, self.blade, self.cam, self.az = a, blade, cam, v["wheel_axle_z"]
        self.axle_d = v["wheel_axle_d"]
        self.s0 = a["cam_s0"]
        self.blade_s, self.blade_h = self.s0 - cam.inset, cam.drop           # bout de lame côté roue
        self.cam_r = cam.r_max + a["cam_flange"]
        self.chord_rest, self.chord_end = cam.chord[0], cam.chord[-1]
        # poulie de passage, coaxiale au pivot : assez grande pour que le câble de la came fixe,
        # qui part du dessus de sa piste de tirage, survole la piste de tirage de la came mobile
        need = cam.r_draw + a["cable_d"] + a["pass_clear"]
        self.pass_r = cam.r_draw
        while True:
            self.L = self.s0 + self.chord_rest + self.cam_r + self.pass_r + 5
            span = self.L - self.s0
            if cam.r_draw + (self.pass_r - cam.r_draw) * self.chord_end / span >= need:
                break
            self.pass_r += 0.5
        dz = a["pivot_z"] - self.az
        self.e = (-math.sqrt(self.L ** 2 - dz ** 2) / self.L, dz / self.L)   # pivot DERRIÈRE la roue
        self.n = (self.e[1] * a["bow"], -self.e[0] * a["bow"])
        self.w_max = blade.w_max
        t = cam.p["track_t"]
        self.track_y = self.w_max / 2 + a["cam_side_gap"] + t / 2            # pistes, de part et d'autre de la lame
        self.rail_y = self.track_y + t / 2 + a["cam_side_gap"] + a["rail_d"] / 2
        self.gap = 2 * (self.rail_y + a["rail_d"] / 2 + 2 + a["chord_d"] / 2)   # entre panneaux jumeaux
        self.base = self.cam_r + a["tie_clear"] + a["web_d"] / 2             # fond du U sous la ligne des cames
        self.bays = max(3, round((self.L - a["lug"]) / a["bay"]))
        self.stations = [a["lug"] + (self.L - a["lug"]) * i / self.bays for i in range(self.bays + 1)]

    def top(self, s):
        a = self.a
        return a["top_axle"] + (a["top_pivot"] - a["top_axle"]) * (s - a["lug"]) / (self.L - a["lug"])

    def bottom(self, s):
        return -self.base

    def world(self, s, h, y):
        return [s * self.e[0] + h * self.n[0], y, self.az + s * self.e[1] + h * self.n[1]]

    def plane(self, y):
        return {"origin": [0, y, self.az], "x_dir": [self.e[0], 0, self.e[1]], "y_dir": [self.n[0], 0, self.n[1]]}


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
        d.call("sketch.circle.center", center=[bore[0], 0], radius=bore[1])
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
    a = dict(ARM, **arm_over)
    blade = dw_blade.Blade(**dict(BLADE, **blade_over))
    cam = dw_cam.Cam(blade, **dict(CAM, **cam_over))
    arm = Arm(v, blade, cam, a)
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
    draws = [0, D / 2, D]
    shown = [(x,) + cam.at_draw(x) for x in draws]                 # (tirage, rotation, course lame, corde, F, P)
    states = [blade.state(xb) for _, _, xb, _, _, _ in shown]
    sweep = [blade.state(cam.p["preload"] + (cam.p["stroke_max"] - cam.p["preload"]) * i / 10) for i in range(11)]
    end = states[-1]
    print("Lame en fin de tirage : fleche {:.0f}, angle au bout {:.0f} deg, contrainte {:.0f} MPa".format(
        end.sag, math.degrees(end.tip_angle), end.stress))

    def envelope(s):
        tops = [x + arm.blade_h for x in (stt.top_at(s - arm.blade_s) for stt in sweep) if x is not None]
        cam_zone = s <= s0 + arm.cam_r or s0 + arm.chord_end - arm.cam_r <= s <= s0 + arm.chord_rest + arm.cam_r
        return max(tops + ([arm.cam_r] if cam_zone else []) or [None]), cam_zone

    # 2. Les flancs du U : quatre panneaux, membrures, diagonales, montants, chapes alu
    carbon = {"chord": 0.0, "web": 0.0}
    for sg in (-1, 1):
        for k in (0, 1):
            y = sg * (a["panel_inner_y"] + k * arm.gap)
            tag = "{}{}".format("L" if sg > 0 else "R", "o" if k else "i")
            top = [arm.world(s, arm.top(s), y) for s in st]
            bot = [arm.world(s, arm.bottom(s), y) for s in st]
            for i in range(n):
                carbon["chord"] += tube(d, "top{}{}".format(tag, i), top[i], top[i + 1], a["chord_d"])
                carbon["chord"] += tube(d, "bot{}{}".format(tag, i), bot[i], bot[i + 1], a["chord_d"])
                p, q = (bot[i], top[i + 1]) if i % 2 == 0 else (top[i], bot[i + 1])
                carbon["web"] += tube(d, "dia{}{}".format(tag, i), p, q, a["web_d"])
            for i in range(1, n):
                carbon["web"] += tube(d, "post{}{}".format(tag, i), bot[i], top[i], a["web_d"])
            s1 = st[0] + 12
            prism(d, arm, "lugA" + tag, y, [[-30, -24], [s1, arm.bottom(st[0]) - 12], [s1, arm.top(st[0]) + 12], [-30, 24]],
                  a["plate_t"], bore=(0, arm.axle_d / 2))
            prism(d, arm, "lugP" + tag, y, [[L - 14, arm.bottom(L) - 12], [L + 26, -34], [L + 26, 34], [L - 14, arm.top(L) + 12]],
                  a["plate_t"], bore=(L, 10))

    # 3. Entre panneaux jumeaux : fond du U en treillis, entretoises côté ventre là où la
    #    lame et les cames laissent la place, rails, lame et cames dans trois états
    kept, dropped = [], []
    t = cam.p["track_t"]
    for sg in (-1, 1):
        side = "L" if sg > 0 else "R"
        y0, y1 = sg * a["panel_inner_y"], sg * (a["panel_inner_y"] + arm.gap)
        ym = (y0 + y1) / 2
        for i in range(n + 1):                       # fond du U : traverses + diagonales en zigzag
            carbon["web"] += tube(d, "base{}{}".format(side, i), arm.world(st[i], -arm.base, y0), arm.world(st[i], -arm.base, y1), a["web_d"])
            if i < n:
                ya, yb = (y0, y1) if i % 2 == 0 else (y1, y0)
                carbon["web"] += tube(d, "zig{}{}".format(side, i), arm.world(st[i], -arm.base, ya), arm.world(st[i + 1], -arm.base, yb), a["web_d"])
        for i in range(1, n + 1):                    # côté ventre : seulement hors du passage de la lame
            env, _ = envelope(st[i])
            label = "noeud {} (s = {:.0f})".format(i, st[i])
            if env is None or arm.top(st[i]) - a["web_d"] / 2 > env + a["tie_clear"]:
                kept.append(label) if sg > 0 else None
                carbon["web"] += tube(d, "tie{}{}".format(side, i), arm.world(st[i], arm.top(st[i]), y0), arm.world(st[i], arm.top(st[i]), y1), a["web_d"])
            elif sg > 0:
                dropped.append(label)
        r0, r1 = s0 + arm.chord_end - 20, s0 + arm.chord_rest + 20
        for j, off in enumerate((-arm.rail_y, arm.rail_y)):
            tube(d, "rail{}{}".format(side, j), arm.world(r0, 0, ym + off), arm.world(r1, 0, ym + off), a["rail_d"])
        if s0:                                       # axe dédié de la came fixe, entre les deux panneaux
            tube(d, "pinF" + side, arm.world(s0, 0, y0), arm.world(s0, 0, y1), cam.p["bore_d"])
        for k, (state, (x, phi, xb, c, f, q)) in enumerate(zip(states, shown)):
            prism(d, arm, "blade{}{}".format(side, k), ym, [[px + arm.blade_s, py + arm.blade_h] for px, py in state.outline()], arm.w_max)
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
                    prism(d, arm, "{}seat{}{}".format(name, side, k), ym, ring(0), arm.w_max, hole=ring(-a["seat_rim_t"]))
                    prism(d, arm, "{}band{}{}".format(name, side, k), ym, ring(band_out), arm.w_max, hole=ring(0))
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
    yo = a["panel_inner_y"] + arm.gap + a["plate_t"]
    tube(d, "axle", arm.world(0, 0, -yo), arm.world(0, 0, yo), arm.axle_d)
    tube(d, "pivot", arm.world(L, 0, -yo), arm.world(L, 0, yo), 20)

    # 4. Mesures
    b = dw.bodies(d)
    mine = [x for x in b if x.startswith(PREFIX)]

    def group(*keys):
        return [x for x in mine if any(x[len(PREFIX):].startswith(k) for k in keys)]
    tubes, alu, rails = group("top", "bot", "dia", "post", "tie", "base", "zig"), group("lug"), group("rail")
    blades, cams, axles = group("blade"), group("cam"), group("axle", "pivot", "pinF")
    sheaves, draw_cables, power_cables = group("pass"), group("cableD"), group("cableP")
    structure = tubes + alu + rails
    solid = {"metallic": 0.6, "roughness": 0.4, "dielectric_ior": 1.5}
    d.call("appearance.assign", bodies=tubes, color="#1b1c1f", opacity=1, pbr={"metallic": 0.2, "roughness": 0.35, "dielectric_ior": 1.5})
    d.call("appearance.assign", bodies=alu + rails + axles, color="#b9bec6", opacity=1, pbr={"metallic": 1.0, "roughness": 0.3, "dielectric_ior": 1.5})
    d.call("appearance.assign", bodies=[x for x in blades if x.endswith("0")], color="#e0a020", opacity=1,
           pbr={"metallic": 0.0, "roughness": 0.4, "dielectric_ior": 1.5})
    d.call("appearance.assign", bodies=[x for x in blades if not x.endswith("0")], color="#d04a1c", opacity=0.55)
    d.call("appearance.assign", bodies=[x for x in cams if "lobe" in x and x.endswith("0")], color="#2f6fb5", opacity=1, pbr=solid)
    d.call("appearance.assign", bodies=[x for x in cams if "disc" in x and x.endswith("0")], color="#7fb2e5", opacity=1, pbr=solid)
    d.call("appearance.assign", bodies=[x for x in cams if "seat" in x and x.endswith("0")], color="#1b1c1f", opacity=1, pbr=solid)
    d.call("appearance.assign", bodies=[x for x in cams if "band" in x and x.endswith("0")], color="#f2f2ee", opacity=1,
           pbr={"metallic": 0.0, "roughness": 0.5, "dielectric_ior": 1.5})
    d.call("appearance.assign", bodies=[x for x in cams if not x.endswith("0")], color="#2f6fb5", opacity=0.4)
    d.call("appearance.assign", bodies=sheaves, color="#7fb2e5", opacity=1, pbr=solid)
    d.call("appearance.assign", bodies=draw_cables, color="#1a8a3a", opacity=1, pbr={"metallic": 0.0, "roughness": 0.6, "dielectric_ior": 1.5})
    d.call("appearance.assign", bodies=power_cables, color="#c01818", opacity=1, pbr={"metallic": 0.0, "roughness": 0.6, "dielectric_ior": 1.5})

    def section(dia, wall):
        return math.pi * ((dia / 2) ** 2 - (dia / 2 - wall) ** 2)
    m_carbon = (carbon["chord"] * section(a["chord_d"], a["chord_wall"]) + carbon["web"] * section(a["web_d"], a["web_wall"])) * RHO_CARBON
    m_alu = sum(b[x]["volume_mm3"] for x in alu) * RHO_ALU
    m_rail = sum(b[x]["volume_mm3"] for x in rails) * RHO_ALU
    def vol(part):
        return b[PREFIX + "camF" + part + "L0"]["volume_mm3"]
    width = arm.w_max + 2 * (a["cam_side_gap"] + t)
    m_plates = (vol("lobe") + vol("disc")) * a["plate_fill"] * RHO_CARBON
    m_rim = vol("seat") * RHO_CARBON if cam.seat_r else 0.0
    m_hub = math.pi * (cam.r_min ** 2 - (cam.p["bore_d"] / 2) ** 2) * width * RHO_CARBON
    v_band = vol("band") if cam.seat_r else 0.0
    box = [min(b[x]["bbox"]["min"][i] for x in structure + axles) for i in range(3)] + \
          [max(b[x]["bbox"]["max"][i] for x in structure + axles) for i in range(3)]
    zs = [b[x]["bbox"] for x in blades + cams]
    pz = arm.world(L, 0, 0)
    print("Bras : entraxe axe de roue - pivot {:.0f} ; pivot a X = {:.0f}, Z = {:.0f} ; {} mailles ; fond du U a {:.0f} sous la ligne des cames".format(
        L, pz[0], pz[2], n, arm.base))
    print("Encombrement du treillis : X {:.0f} a {:.0f}, largeur {:.0f}, Z {:.0f} a {:.0f}".format(box[0], box[3], box[4] - box[1], box[2], box[5]))
    print("Ecart entre panneaux jumeaux : {:.0f} ; jeu lateral pneu / panneau interieur : {:.0f}".format(
        arm.gap, a["panel_inner_y"] - a["chord_d"] / 2 - v["wheel_tire_w"] / 2))
    print("Lames et cames, tous etats : Z de {:.0f} a {:.0f}".format(min(z["min"][2] for z in zs), max(z["max"][2] for z in zs)))
    print("Entretoises cote ventre posees : {} ; non posees (passage de la lame ou d'une came) : {}".format(
        ", ".join(kept) or "aucune", ", ".join(dropped) or "aucune"))
    print("Masse estimee du treillis : carbone {:.0f} g ({:.1f} m de tubes) + chapes alu {:.0f} g + rails {:.0f} g = {:.0f} g (hors axes, cames, colle, lames)".format(
        m_carbon, (carbon["chord"] + carbon["web"]) / 1000, m_alu, m_rail, m_carbon + m_alu + m_rail))
    print("Masse d'une came composite : joues {:.0f} g (plaques de {:.0f}, evidees a {:.0f} %) + jante {:.0f} g + moyeu {:.0f} g = {:.0f} g ; bande de contact de {:.1f} mm : {:.0f} g en ABS ou {:.0f} g en PTFE".format(
        m_plates, t, 100 * a["plate_fill"], m_rim, m_hub, m_plates + m_rim + m_hub, cam.p["seat_clear"] - a["band_gap"],
        v_band * RHO_BAND["ABS"], v_band * RHO_BAND["PTFE"]))
    for mat in ("ABS", "PTFE"):
        one = m_plates + m_rim + m_hub + v_band * RHO_BAND[mat]
        print("  came complete, bande {} : {:.0f} g ; les 4 cames : {:.0f} g".format(mat, one, 4 * one))
    print("Collisions structure / roue : {}".format(hits(d, structure + axles, WHEEL) or "aucune"))
    print("Collisions lames (3 etats) / structure et roue : {}".format(hits(d, blades, structure + WHEEL) or "aucune"))
    print("Collisions cames (3 etats) / structure et roue : {}".format(hits(d, cams, structure + WHEEL) or "aucune"))
    rest = [y for y in cams if y.endswith("0")] + [y for y in blades if y.endswith("0")]
    print("Poulie de passage : deux reas de rayon {:.1f} par lame, sur l'axe de pivot ; couplage avec le debattement du bras : {:.2f} mm de cable par degre".format(
        arm.pass_r, arm.pass_r * math.pi / 180))
    print("Collisions reas de passage / structure, cames, lames et roue : {}".format(hits(d, sheaves, structure + cams + blades + WHEEL) or "aucune"))
    print("Collisions cables de tirage (au repos) / structure, cames, lames et roue : {}".format(hits(d, draw_cables, structure + rest + WHEEL) or "aucune"))
    print("Collisions cables de puissance (au repos) / structure, lames et roue : {}".format(hits(d, power_cables, structure + [y for y in blades if y.endswith("0")] + WHEEL) or "aucune"))
    print("Tension maxi : cable de tirage {:.0f} N, cable de puissance {:.0f} N".format(cam.f_peak / 2, max(cam.t_power)))
    for k, (x, phi, xb, c, f, q) in enumerate(shown):
        print("Collisions cames / lames, tirage {:.0f} mm : {}".format(
            x, hits(d, [y for y in cams if y.endswith(str(k))], [y for y in blades if y.endswith(str(k))]) or "aucune"))
    for view in ("iso", "front", "top"):
        dw.screenshot(d, "st03_swingarm_{}_{}.png".format(key, view), view=view)


def main():
    keys = [k for k in sys.argv[1:] if k in VARIANTS] or ["B"]          # B retenue par Steven le 2026-12-22
    for name, got, want, tol in dw_blade.self_check():
        print("{:6s} solveur de lame, {} : {:.2f} (attendu {:.2f})".format("OK" if abs(got - want) <= tol * abs(want) else "ECART", name, got, want))
    with dw.open_model() as d:
        v = dw.values(d)
        if "dw-wheel-tire" not in dw.bodies(d):
            print("Roue absente : lancer dw01_parameters puis dw02_wheel.")
            return 1
        for key in keys:
            study(d, v, key)
    return 0


if __name__ == "__main__":
    sys.exit(main())
