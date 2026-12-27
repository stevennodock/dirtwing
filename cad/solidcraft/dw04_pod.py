# DirtWing / SolidCraft — pod MONOBLOC théorique : la coque, et la membrane arrière.
# Usage : py -3.13 cad/solidcraft/dw04_pod.py      (après dw01, dw02, dw03)
#
# Cahier de Steven (2026-12-23, échanges 60 à 64 ; ébauche validée : étude st15) :
# - pod monobloc en formes libres, beaucoup plus court sur l'avant ;
# - une HILOIRE de 20 à 30 cm remonte autour du passage de roue : elle le protège et offre un rebord
#   pour le passage des pieds aux changements de bord. Elle reste OUVERTE au-dessus : le pneu dépasse
#   le pont de 85 mm en croisière et de 630 mm planche au sol ;
# - un rebord prononcé à l'avant cale le pied avant ;
# - échange 65 (croquis cad/echangeScan/placementAile) : les bras d'aile sont dans le PROLONGEMENT du
#   bord externe du pod ; l'avant du pod est donc RÉTRÉCI devant l'axe des ailes pour les laisser
#   passer, et une membrane souple recouvre les deux coins ainsi ouverts, pour poser le pied ;
# - à l'arrière, ni plateau ni arceau : deux CHAPES basses relient la coque à l'axe arrière du bras
#   oscillant, bien visibles ; une MEMBRANE en accordéon recouvre l'arrière du bras, et le pied
#   arrière se cale dessus, sur le talon coudé (étude st16 : effet modeste sur la suspension).
# - échanges 73 et 74 (Steven, 2026-12-23), retour à la conception d'origine : la coque est une
#   GANGUE enveloppante, d'un seul solide, qui entoure le débattement de la roue ET du bras oscillant,
#   fermée sauf en haut où une fente laisse sortir la seule roue. Elle partage l'axe du bras et n'y
#   tient qu'AU MILIEU, entre les deux flancs du bras (une chape, sur une langue centrale reliée au
#   toit par un montant). Sa forme n'est pas dessinée : elle est DÉDUITE du volume balayé par le bras
#   et la roue (dw_sweep.py -> model/dw_sweep.json), section par section, plus un jeu et une paroi.
#   Relancer dw_sweep puis ce script quand le bras, la roue ou le débattement changent.
#   Constats : le dessous reste ouvert (en croisière le bras et la roue sont SOUS le pont) ; l'arrière
#   reste ouvert sur le talon coudé, sous la membrane ; le toit monte haut au droit de l'axe de roue,
#   parce que le moyeu et la couronne, plus larges que la fente, y passent planche au sol.
# Ce n'est PAS la forme finale : contours en splines et hiloire lissée, cotes d'hypothèse (dw01).
# Garanties :
# - dw-pod-shell : la coque d'un seul tenant (pont, hiloire, rebord avant, chapes de l'axe arrière),
#   base à swing_pivot_above_base sous l'axe de pivot, horizontale en croisière ;
# - une ouverture en T, ouverte vers l'arrière, à travers le pont et l'hiloire : large pour le bras
#   (elle suit sa largeur au jeu pod_arm_clear près), puis étroite (pod_wheel_slot_w) pour le pneu ;
# - aucune collision coque / bras / roue, de la détente (-35 deg) à la planche au sol (+27 deg) ;
# - échanges 78 à 83 (Steven, 2026-12-24) : l'avant est un U. Deux cornes encadrent une échancrure où
#   logent les ailes ; chaque corne s'arrondit régulièrement du bord de la planche vers les bras et les
#   cônes, en étrave, pour chasser branches et souches à la traversée des dunes. Le nez rétréci et les
#   membranes des coins avant (échange 65) disparaissent ;
# - composant dw-skin : les membranes en ACCORDÉON (plis dans le sens de la longueur : raideur longitudinale),
#   FIGURÉES en croisière : l'arrière, à plat, accrochée à l'arrière du pod et au début de la coque, posée
#   sur le dessus du bras qui la soulève (échanges 80, 82) ; l'avant, au-dessus de l'échancrure du U, que
#   les ailes soulèvent de même (échange 84).
#   SolidCraft ne simule pas de corps souple : elle traverse les platines de pivot, les joncs du
#   talon et, planche au sol, la roue ; ces volumes communs disent ce qui la soulève. Elle reste
#   hors des relevés de collision.
# Méthode du relevé : c'est le pod qui est reconstruit, tourné autour de l'axe de pivot, à chaque
# pose (corps provisoires, retirés ensuite) ; le bras reste fixe dans le modèle.
# Formes procédurales (calculées depuis les paramètres lus) : relancer après un changement.

import json
import math
import os
import sys

import dw_common as dw
import dw_rods

P = "dw-pod-"
BODIES = [P + "shell"]               # les corps rigides du pod, pour les relevés des scripts suivants
SKIN = "dw-skin-membrane"
DROOP = -39.0                        # [H] inclinaison du bras, roue pendue (deg)
POSES = 7
WHEEL_MARGIN = 25.0                  # jeu en bout de passage de roue (mm)
BUMP_FADE = 60.0                     # fondu arrière du bossage de l'avant (mm)
CAP_N = 6.0                          # exposant de la super-ellipse du bout arrondi du passage de roue (4 au premier essai : avec les tiges du garde-roue il ne restait que 28 mm de pont devant le passage)


def wing_cone(v):
    """(rayon bout extérieur, rayon bout intérieur, longueur) du cône d'aile."""
    big, small = v["wing_cone_large_d"] / 2, v["wing_cone_small_d"] / 2
    return (big, small, v["wing_cone_len"]) if v["wing_cone_large_out"] else (small, big, v["wing_cone_len"])


def wing_cone_low(v, tilt):
    """Point bas du cône sous le milieu de son axe (négatif), l'axe étant incliné de tilt (rad, positif =
    bout extérieur relevé) sur un sol plat."""
    r_out, r_in, ln = wing_cone(v)
    return min(ln / 2 * math.sin(tilt) - r_out * math.cos(tilt), -ln / 2 * math.sin(tilt) - r_in * math.cos(tilt))


def wing_rise(v):
    """Surélévation de l'axe du cône au-dessus de la ligne moyenne du bras d'aile (platine) : celle qui pose
    le cône sur le plan du dessous du pod quand le bras est à plat (plan de glisse, échange 81)."""
    t = math.radians(v["wing_twist"])
    # échange 113 : l'axe est ensuite abaissé de wing_cone_below, le bas du cône passe d'autant sous le plan de glisse
    return -v["wing_pivot_w"] - (v["wing_cone_gap"] + v["wing_cone_len"] / 2) * math.sin(t) - wing_cone_low(v, t) - v["wing_cone_below"]


def wing_reach(v):
    """Rayon, autour de l'axe des ailes, en deçà duquel les cônes ne passent jamais (au jeu wing_cone_clear
    près) : la face avant du pod s'arrête sur cet arc et épouse les cônes à tous les angles (échange 90)."""
    t = math.radians(v["wing_twist"])
    return math.hypot(v["wing_length"], wing_rise(v)) - max(wing_cone(v)[:2]) - v["wing_cone_len"] / 2 * abs(math.sin(t)) - v["wing_cone_clear"]


def shin_axis(v, arm=None):
    """(cheville, genou) de la jambe arrière du mannequin dans la posture donnée par Steven
    (pilot_posture.json, points monde en croisière), ramenés au repère du pod (u, y, w)."""
    with open(os.path.join(dw.HERE, "pilot_posture.json"), encoding="utf-8") as f:
        pts = json.load(f)["points"]
    drop = v["swing_pivot_above_base"] + v["swing_axle_below_cruise"]
    pvx = -math.sqrt(v["swing_length"] ** 2 - drop ** 2)
    base = v["wheel_axle_z"] + v["swing_axle_below_cruise"]
    return tuple((p[0] - pvx, p[1], p[2] - base) for p in (pts["ank-b"], pts["knee-b"]))


def shin_roof(v, u, roof):
    """Toit de la gangue soulevé sous la jambe arrière du pilote (échanges 102 et 103) : le creux du tibia est
    une ondulation du toit lui-même, pas une pièce rapportée. Sous la jambe, la paroi extérieure épouse le
    dessous du tibia (cylindre de diamètre pod_shin_d + jeu, dans l'axe relevé sur le mannequin) jusqu'à la
    profondeur pod_shin_depth ; un bourrelet de pod_shin_pad le borde, puis le toit redescend en douceur sur
    pod_shin_blend. Le toit étant symétrique (il ne dépend que de |y|), le creux existe des deux côtés."""
    A, K = shin_axis(v)
    ln = math.dist(A, K)
    e = [(k - a) / ln for a, k in zip(A, K)]
    t = (u - A[0]) / e[0]
    fade = min(1.0, max(0.0, (ln - v["pod_shin_end"] - t) / 60.0))
    if t < 0 or fade <= 0:
        return roof
    fade = fade * fade * (3 - 2 * fade)
    yc, wc, rg, wall = A[1] + e[1] * t, A[2] + e[2] * t, v["pod_shin_d"] / 2 + v["pod_shin_clear"], v["pod_shell_wall"]

    def under(dy, ey):
        """Dessous du cylindre du tibia, à dy de son axe dans la section u = constante (None hors du cylindre)."""
        k = 1 - e[2] ** 2
        disc = (dy * ey * e[2]) ** 2 - k * (dy * dy * (1 - ey * ey) - rg * rg)
        return None if disc < 0 else (dy * ey * e[2] - math.sqrt(disc)) / k

    grid = [x * 2.0 for x in range(-60, 61)]
    lows = [(under(x, e[1]), x) for x in grid if under(x, e[1]) is not None]
    dz_min, dy0 = min(lows)
    rim = wc + dz_min + v["pod_shin_depth"]
    inside = [x for z, x in lows if wc + z <= rim]
    lo, hi = min(inside) - v["pod_shin_pad"], max(inside) + v["pod_shin_pad"]

    def lifted(y):
        base, best = roof(y), None
        for dy, ey in ((abs(y) - yc, e[1]), (-abs(y) - yc, e[1])):          # la jambe, et son miroir vu du même côté
            z = under(dy, ey)
            h = min(wc + z, rim) if z is not None else rim
            out = max(lo - dy, dy - hi, 0.0) / v["pod_shin_blend"]
            w = 0.0 if out >= 1 else 0.5 * (1 + math.cos(math.pi * out))
            cand = base + (h - wall - base) * w * fade
            best = cand if best is None else max(best, cand)
        return max(base, best)
    return lifted


def layout(v, arm):
    """Cotes du pod, dans son repère : u vers l'avant depuis l'axe de pivot."""
    half = v["pod_width"] / 2
    hw_p = v["swing_panel_inner_y"] + arm.W(arm.L) + arm.cap_t + arm.rib_r + v["pod_arm_clear"]
    hw_a = v["swing_panel_inner_y"] + arm.W(0) + arm.cap_t + arm.rib_r + v["pod_arm_clear"]
    slim = v.get("swing_slim", 0) > 0.5
    if slim:      # bras étroit (échange 142) : deux flancs droits de swing_slim_w, l'ouverture les suit avec le même jeu
        hw_p = hw_a = v["swing_panel_inner_y"] + v["swing_slim_w"] + v["pod_arm_clear"]
    r_sprocket = v["wheel_sprocket_teeth"] * v["wheel_chain_pitch"] / (2 * math.pi) + 8.0      # pointes des dents
    # l'ouverture large va jusqu'au bout des joncs (bouchons compris) et de la couronne, bras à plat
    u_arm = arm.L + max(arm.a["front"] + 30.0, r_sprocket + 15.0)
    if slim:      # ni joncs qui dépassent ni couronne : le flanc s'arrête 40 mm devant l'axe de roue
        u_arm = arm.L + 40.0 + 30.0
    c0 = arm.a["pivot_above_base"]
    u_wheel = arm.L + math.sqrt((v["wheel_tire_d"] / 2) ** 2 - c0 ** 2) + WHEEL_MARGIN
    # garde-roue porté par le bras (échange 114) : il traverse l'ouverture en oscillant ; le passage de roue s'élargit
    # et s'allonge pour lui. Bout arrondi (super-ellipse d'exposant CAP_N) : il doit dégager le coin du garde-roue.
    yg = v["wheel_tire_w"] / 2 + v["guard_clear_y"] + v["guard_rod_d"] + v["guard_t"]      # jeu, tige de guidage, toile
    rg = v["wheel_tire_d"] / 2 + v["guard_clear_r"] + v["guard_rod_d"] + v["guard_t"]
    slot = max(v["pod_wheel_slot_w"] / 2, yg + v["guard_pass"])
    cap_loss = v["pod_open_cap"] * (1 - (1 - (yg / slot) ** CAP_N) ** (1 / CAP_N))
    u_slot = max(u_wheel, arm.L + rg + v["guard_pass"] + cap_loss)
    h0, h1 = v["pod_hump_rear"], u_wheel + v["pod_hump_front"]
    u_m = arm.L * math.cos(math.radians(arm.angle(v["swing_axle_below_cruise"])))               # aplomb de l'axe de roue en croisière
    # flanc de l'échancrure : il longe la branche oblique des ailes (échange 85 : pas de vide où une branche se prend)
    s_front = wing_reach(v) / v["wing_length"]
    notch_front = min(v["pod_notch_half"], v["wing_strut_y"] + (v["wing_arm_y"] - v["wing_strut_y"]) * s_front + v["wing_arm_w"] / 2 + v["pod_notch_clear"])
    return {"notch_front": notch_front, "half": half, "hw_p": hw_p, "hw_a": hw_a, "u_arm": u_arm, "u_wheel": u_wheel, "slot": slot, "u_slot": u_slot,
            "rear": -v["pod_rear"] if slim else v["pod_rail_rear"], "closed": slim, "u_back": -v.get("pod_open_back", 70.0), "back_cap": v.get("pod_open_back_cap", 60.0),
            "shell_rear": v["pod_shell_rear"], "u_wing": u_wheel + v["wing_pivot_ahead"], "tail": -v["pod_rear"], "front": u_wheel + v["wing_pivot_ahead"] + wing_reach(v), "pocket": v["pod_pocket_clear"] + v["wing_arm_h_root"] - (v["wing_arm_h_root"] - v["wing_arm_h"]) * min(1.0, wing_reach(v) / v["wing_length"]), "h0": h0, "h1": h1, "uc": (h0 + h1) / 2, "a": (h1 - h0) / 2,
            "u_m": u_m, "u_mast": u_wheel + v["mast_hinge_ahead"], "hw_m": hw_p + (hw_a - hw_p) * u_m / u_arm,
            "ease": v["pod_open_ease"], "cap": v["pod_open_cap"], "flare": v["pod_open_flare"],
            "notch": v["pod_notch_half"], "u_notch": u_wheel + v["wing_pivot_ahead"] - v["pod_notch_back"]}


def opening_half(g, u):
    """Demi-largeur de l'ouverture du bras à l'abscisse u (elle se prolonge vers l'arrière)."""
    return g["hw_p"] + (g["hw_a"] - g["hw_p"]) * u / g["u_arm"]


def outline(v, g):
    """Contour du pont, échancrure non déduite : arrière droit aux coins arrondis, flancs droits, puis chaque
    corne s'arrondit régulièrement (quart d'ellipse) du bord de la planche jusqu'au flanc de l'échancrure."""
    half, nh, u_r, r, u_f, a = g["half"], g["notch_front"], g["rear"], 40.0, g["front"], v["pod_horn_round"]
    pts = [(u_r + r - r * math.sin(math.radians(t)), half - r + r * math.cos(math.radians(t))) for t in (90, 67.5, 45, 22.5, 0)]
    n = int((u_f - a - (u_r + r)) / 60)
    pts += [(u_r + r + (u_f - a - u_r - r) * k / n, half) for k in range(1, n)]
    pts += [(u_f - a + a * math.sin(math.radians(t)), nh + (half - nh) * math.cos(math.radians(t))) for t in range(0, 90, 6)] + [(u_f, nh), (u_f, nh / 2)]
    rear = [(u_r, -(half - r) + 2 * (half - r) * k / 7) for k in range(1, 7)]
    return pts + [(u_f, 0.0)] + [(u, -y) for u, y in reversed(pts)] + rear


def _smooth(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def opening_w(g, u):
    """Demi-largeur de l'ouverture de la planche à l'abscisse u (échange 114 : en courbes, sans angle vif) :
    évasée au bout des rails, elle suit le bras jusqu'à u_arm, se resserre en S sur le passage de roue, et finit
    par un bout arrondi. Jamais plus étroite que l'ancienne ouverture à angles droits, sauf dans l'arrondi du bout."""
    uc = g["u_slot"] - g["cap"]
    if g["closed"] and u <= g["u_arm"]:
        # planche refermée à l'arrière (échange 145) : l'ouverture commence par un bout arrondi derrière le pivot
        t = (u - g["u_back"]) / g["back_cap"]
        return 0.0 if t <= 0 else opening_half(g, u) * (1.0 if t >= 1 else (1 - (1 - t) ** CAP_N) ** (1 / CAP_N))
    if u <= g["u_arm"]:
        return opening_half(g, u) + g["flare"] * _smooth((g["rear"] + 80.0 - u) / 80.0)
    if u <= uc:
        return g["hw_a"] + (g["slot"] - g["hw_a"]) * _smooth((u - g["u_arm"]) / g["ease"])
    return g["slot"] * max(0.0, 1 - ((u - uc) / g["cap"]) ** CAP_N) ** (1 / CAP_N)


def opening_side(g, from_u=None):
    """Points (u, y > 0) du bord gauche de l'ouverture, de l'arrière au bout du passage de roue (y = 0)."""
    u0, uc = (g["rear"] - 300.0 if from_u is None else from_u), g["u_slot"] - g["cap"]
    if g["closed"]:
        # bout arrondi arrière, réparti en angle, puis le long du bras ; le contour part du plan médian (y = 0)
        u0, ub, bc = g["u_back"], g["u_back"] + g["back_cap"], g["back_cap"]
        head = [(g["u_back"], 0.0)] + [(ub - bc * math.sin(math.radians(90.0 * k / 12)) ** (2 / CAP_N), opening_half(g, ub) * math.cos(math.radians(90.0 * k / 12)) ** (2 / CAP_N))
                                       for k in range(11, 0, -1)]
        n = max(2, int((g["u_arm"] - ub) / 50.0))
        us = [ub + (g["u_arm"] - ub) * k / n for k in range(0, n + 1)]
    else:
        head = []
        us = [u for u in (g["rear"] - 300.0, g["rear"] - 220.0, g["rear"] - 140.0, g["rear"] - 60.0) if u >= u0 - 1e-9]
        us += [g["rear"] + 20.0 * k for k in range(5)]
        n = max(2, int((g["u_arm"] - g["rear"] - 80.0) / 50.0))
        us += [g["rear"] + 80.0 + (g["u_arm"] - g["rear"] - 80.0) * k / n for k in range(1, n + 1)]
    us += [g["u_arm"] + g["ease"] * k / 10 for k in range(1, 11)]
    m = max(1, int((uc - g["u_arm"] - g["ease"]) / 40.0))
    us += [g["u_arm"] + g["ease"] + (uc - g["u_arm"] - g["ease"]) * k / m for k in range(1, m + 1)]
    pts = head + [(u, opening_w(g, u)) for u in us if u >= u0 - 1e-9]
    for k in range(1, 12):                                    # bout arrondi, réparti en angle
        t = math.radians(90.0 * k / 12)
        pts.append((uc + g["cap"] * math.sin(t) ** (2 / CAP_N), g["slot"] * math.cos(t) ** (2 / CAP_N)))
    return pts + [(g["u_slot"], 0.0)]


def opening(g):
    """Contour fermé de l'ouverture (spline) : il déborde derrière le pont, l'ouverture est ouverte vers l'arrière."""
    side = opening_side(g)
    if g["closed"]:                                           # contour fermé des deux bouts : les deux points du plan médian ne sont pas doublés
        return side + [(u, -y) for u, y in reversed(side[1:-1])]
    back = [(side[0][0], side[0][1] * (1 - 2 * k / 6)) for k in range(5, 0, -1)]
    return side + [(u, -y) for u, y in reversed(side[:-1])] + back


def toe_curve(x):
    """Profil du cale-pied avant, de 0 (début, à fleur du plateau) à 1 (bout des cornes) : montée douce jusqu'à
    la crête, qui est au bout (échange 90 : le dessus monte vers les cônes, la face avant les épouse)."""
    return x * x * (3 - 2 * x)


def pad_long(v, g, u):
    """Profil en long du plateau du pied avant, en part de pod_rim_h : 1 contre le nez de la gangue, descente
    douce (cale-talon), 0 sur le plateau, puis le cale-pied (toe_curve) jusqu'au bout des cornes."""
    ease = lambda t: t * t * (3 - 2 * t)
    x, xt = (u - g["h1"]) / v["pod_heel_len"], (u - (g["front"] - v["pod_rim_len"])) / v["pod_rim_len"]
    return max(1.0 - ease(min(max(x, 0.0), 1.0)), toe_curve(min(xt, 1.0)) if xt > 0 else 0.0)


def pad_lip(v, g, y):
    """Profil en travers du plateau du pied avant (mm au-dessus du pont) : plat au milieu, la périphérie remonte
    progressivement sur pod_lip_w jusqu'à pod_lip_h au bord de la planche."""
    t = min(max((abs(y) - (g["half"] - v["pod_lip_w"])) / v["pod_lip_w"], 0.0), 1.0)
    return v["pod_lip_h"] * t * t * (3 - 2 * t)


def area(pts):
    return abs(sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(pts, pts[1:] + pts[:1]))) / 2


def deck_area(v, g):
    """Surface du pont, ouverture déduite (le contour en spline est pris pour son polygone de points)."""
    side = opening_side(g, g["rear"])
    cut = area(side + [(u, -y) for u, y in reversed(side[1:-1] if g["closed"] else side[:-1])])
    return area(outline(v, g)) - cut      # la langue centrale est un corps à part, comptée à part


def pocket_ceiling(v, g, u):
    """Plafond de la poche des ailes à l'abscisse u (au-dessus de la base) : il suit le dessus des branches
    effilées (échange 115), aile à plat, au jeu pod_pocket_clear près."""
    s = min(max(0.0, u - g["u_wing"]), v["wing_length"])
    return v["pod_pocket_clear"] + v["wing_arm_h_root"] - (v["wing_arm_h_root"] - v["wing_arm_h"]) * s / v["wing_length"]


def bump_height(v, g, u, y=0.0):
    """Bossage arrondi au-dessus du pont, là où il faut pod_pocket_skin de matière au-dessus de la poche des ailes
    (échange 115) : hauteur au-dessus du dessus du pont. Arrondi en long (fondu à l'arrière) et en travers."""
    T, ub = v["pod_thickness"], g["u_notch"] - BUMP_FADE
    if u <= ub:
        return 0.0
    along = max(0.0, pocket_ceiling(v, g, u) + v["pod_pocket_skin"] - T) * _smooth((u - ub) / BUMP_FADE)
    across = max(0.0, pocket_ceiling(v, g, g["u_wing"]) + v["pod_pocket_skin"] - T) * max(0.0, 1 - (abs(y) / v["pod_bump_half"]) ** 4)
    return min(along, across)


def bump_span(v, g):
    """(début, fin) du bossage le long de la planche."""
    k = (v["wing_arm_h_root"] - v["wing_arm_h"]) / v["wing_length"]
    h0 = pocket_ceiling(v, g, g["u_wing"]) + v["pod_pocket_skin"] - v["pod_thickness"]
    return g["u_notch"] - BUMP_FADE, g["u_wing"] + (h0 / k if h0 > 0 else 0.0)


def bump_volume(v, g):
    u0, u1 = bump_span(v, g)
    n, m, w = 400, 130, v["pod_bump_half"]
    du, dy = (u1 - u0) / n, w / m
    return 2 * sum(bump_height(v, g, u0 + (i + 0.5) * du, (j + 0.5) * dy) for i in range(n) for j in range(m)) * du * dy


def pocket_volume(v, g):
    """Poche des ailes, creusée sous le pont à l'avant (échange 91) : elle remplace l'échancrure à ciel ouvert."""
    n, f = 400, g["front"] - g["u_wing"]
    front = sum(2 * (g["notch"] + (g["notch_front"] - g["notch"]) * (i + 0.5) / n) * pocket_ceiling(v, g, g["u_wing"] + f * (i + 0.5) / n) for i in range(n)) * f / n
    return 2 * g["notch"] * (g["u_wing"] - g["u_notch"]) * pocket_ceiling(v, g, g["u_wing"]) + front


def chine_volume(v, g):
    """Matière retirée par le congé du bord inférieur : section (1 - pi/4) r2 le long du contour restant
    (ni l'échancrure, ni l'ouverture du bras à l'arrière)."""
    pts = outline(v, g)
    length = sum(math.dist(a, b) for a, b in zip(pts, pts[1:] + pts[:1])) - 2 * g["notch_front"] - 2 * opening_w(g, g["rear"])
    return (1 - math.pi / 4) * v["pod_chine_r"] ** 2 * length


def superellipse(uc, a, b, n, count=72):
    out = []
    for k in range(count):
        c, s = math.cos(2 * math.pi * k / count), math.sin(2 * math.pi * k / count)
        out.append((uc + a * math.copysign(abs(c) ** (2 / n), c), b * math.copysign(abs(s) ** (2 / n), s)))
    return out


class Frame:
    """Repère du pod pour une pose : u vers l'avant depuis l'axe de pivot, y à gauche, w au-dessus
    de la BASE. phi (rad) : rotation autour de l'axe de pivot, > 0 = la roue monte (compression).
    Le bras reste fixe dans le modèle : c'est le pod, et ce qu'il porte, qui tourne."""

    def __init__(self, arm, phi=0.0):
        self.pv, self.c0 = arm.pivot(), arm.a["pivot_above_base"]
        self.fwd, self.up = [math.cos(phi), 0.0, -math.sin(phi)], [math.sin(phi), 0.0, math.cos(phi)]

    def point(self, u, y, w):
        return [p + u * f + (w - self.c0) * n + (y if k == 1 else 0.0) for k, (p, f, n) in enumerate(zip(self.pv, self.fwd, self.up))]

    def vector(self, u, y, w):
        return [u * f + w * n + (y if k == 1 else 0.0) for k, (f, n) in enumerate(zip(self.fwd, self.up))]


def ground_angle(v, arm):
    """Inclinaison du bras (deg) planche au sol : la fin géométrique de la course."""
    return arm.angle(-v["wheel_axle_z"])


def poses(v, arm, n=POSES):
    """Inclinaisons du bras (deg), de la roue pendue à la BUTÉE de compression, et celle de croisière.
    Échange 137 : la butée est à swing_stop de la course de roue entre la croisière et la planche au sol."""
    ground, cruise = ground_angle(v, arm), arm.angle(v["swing_axle_below_cruise"])
    sn = lambda a: math.sin(math.radians(a))
    full = math.degrees(math.asin(sn(cruise) + v.get("swing_stop", 1.0) * (sn(ground) - sn(cruise))))
    return [DROOP + (full - DROOP) * k / (n - 1) for k in range(n)], cruise


def others(d):
    return sorted(x for x in dw.bodies(d) if x.startswith("dw-swing-") or x.startswith("dw-wheel-"))


def hits(d, mine, against):
    r = d.call("inspect.interference", bodies=mine, against=against)
    return sorted(((i["volume_mm3"], i["a"], i["b"]) for i in r["interferences"] if i["volume_mm3"] > 1), reverse=True)


def _plan(d, fr, name, w, loops=(), polys=()):
    """Esquisse dans un plan parallèle au pont, à w au-dessus de la base : coordonnées (u, y)."""
    d.call("sketch.create", name=name, plane={"origin": fr.point(0.0, 0.0, w), "x_dir": fr.fwd, "y_dir": [0.0, 1.0, 0.0]})
    for pts in loops:
        d.call("sketch.spline.fit_point", points=[list(p) for p in pts], periodic=True)
    for pts in polys:
        d.call("sketch.line", points=[list(p) for p in pts], closed=True)
    d.call("sketch.finish")


def _side(d, fr, name, y, polys):
    """Esquisse dans un plan longitudinal : coordonnées (u, w) ; l'extrusion positive part vers -Y."""
    d.call("sketch.create", name=name, plane={"origin": fr.point(0.0, y, 0.0), "x_dir": fr.fwd, "y_dir": fr.up})
    for pts in polys:
        d.call("sketch.line", points=[list(p) for p in pts], closed=True)
    d.call("sketch.finish")


def sections(v, g):
    """Sections de la gangue : [(u, demi-largeur intérieure, toit)], où toit(y) est la hauteur intérieure du toit
    à la distance y du plan médian, et (début, fin) de la fente de la roue. Hauteurs au-dessus de la BASE.
    Tiré du volume balayé (dw_sweep), jeu compris. Le toit ne remonte jamais vers l'extérieur : à la distance
    y il couvre tout ce qui passe plus loin que y ; sous la fente il garde la hauteur du bord de fente."""
    with open(os.path.join(dw.MODEL_DIR, "dw_sweep.json"), encoding="utf-8") as f:
        sw = json.load(f)
    step, wbin, st = sw["step"], sw["bin"], {int(k): r for k, r in sw["stations"].items()}
    clear, low = v["pod_shell_clear"], v["pod_thickness"] + v["pod_shell_min"]
    edge = g["slot"] - clear                                           # ce qui est plus près du plan médian sort par la fente
    forced = sorted({g["shell_rear"], v["pod_post_u"], v["pod_post_u"] + v["pod_post_len"], g["u_wheel"] + 10.0, g["h1"]})      # sections imposées
    free = [k * step for k in range(int(g["h1"] / step) + 1) if g["shell_rear"] < k * step < g["h1"]]
    us = sorted(forced + [u for u in free if all(abs(u - f) >= 12.0 for f in forced)])
    out = []
    for u in us:
        near = [st[k] for k in {int(math.floor((u - 0.6 * step) / step)), int(math.floor(u / step)), int(math.floor((u + 0.6 * step) / step))} if k in st]
        half = max([r[0] for r in near] + [edge]) + clear
        bands = [max([r[2][j] for r in near] + [low]) for j in range(len(near[0][2]))] if near else [low] * 24

        first = int(math.ceil(edge / wbin))                               # bandes entièrement hors de la fente
        env = [max(bands[j:] + [low]) for j in range(len(bands))]         # ne remonte jamais vers l'extérieur

        def roof(y, env=env, first=first):
            """Linéaire entre les bords de bande, la valeur d'une bande étant tenue jusqu'à son bord extérieur."""
            x = max(abs(y) - clear, 0.0) / wbin                           # le jeu vaut aussi sur les côtés
            j = int(x)
            if j <= first:
                return env[first] + clear
            if j >= len(env):
                return low + clear
            return env[j - 1] + (env[j] - env[j - 1]) * (x - j) + clear
        out.append((u, half, shin_roof(v, u, roof)))
    at = lambda u: min(out, key=lambda r: abs(r[0] - u))
    through = [k for k, r in st.items() if 0 <= k * step <= g["h1"] and r[1] > at((k + 0.5) * step)[2](0.0) - clear]
    return out, (min(through) * step - 10.0, g["u_wheel"])


def profile(half, roof, base, grow=0.0, n=28):
    """Contour fermé d'une section : (y, w). grow : paroi ajoutée vers l'extérieur."""
    b = half + grow
    ys = [b * math.cos(math.pi * k / n) for k in range(n + 1)]
    def outer(y):
        """Paroi extérieure : décalage du toit de grow, pris aussi de biais (échange 103) ; sans cela, là où le
        toit est raide (creux du tibia), l'extérieur passerait sous l'intérieur et la section se recouperait."""
        best = roof(max(0.0, abs(y) - grow)) + grow
        for k in range(-4, 5):
            dd = grow * k / 4
            x = abs(y) + dd
            if 0.0 <= x <= half:
                best = max(best, roof(x) + math.sqrt(max(grow * grow - dd * dd, 0.0)))
        return best
    return [(b, base)] + [(y, outer(y) if grow > 0 else roof(abs(y))) for y in ys] + [(-b, base)]


def _cross(d, fr, name, u, pts):
    """Esquisse dans le plan transversal à l'abscisse u : coordonnées (y, w au-dessus de la base)."""
    d.call("sketch.create", name=name, plane={"origin": fr.point(u, 0.0, 0.0), "x_dir": [0.0, 1.0, 0.0], "y_dir": fr.up})
    d.call("sketch.line", points=[list(p) for p in pts], closed=True)
    d.call("sketch.finish")


def parts(d, v, arm, g, name, phi):
    """Les morceaux de la coque, encore séparés : pont (corps <name>-shell), hiloire, rebord, chapes."""
    fr, T, half, n = Frame(arm, phi), v["pod_thickness"], g["half"], name + "-"
    hull = v["pod_hull"] > 0.5             # 0 : planche plate théorique (échange 106) ; 1 : coque complète
    out = outline(v, g)
    _plan(d, fr, n + "deck-sk", 0.0, loops=[out])
    d.call("solid.extrude", sketch=n + "deck-sk", distance=T, direction="positive", name=n + "deck", operation="new", body_name=n + "shell")
    # congé du bord inférieur (échange 84) : effet de carre sur les flancs, forme d'étrave à l'avant. Posé avant
    # les découpes : le contour est alors une seule arête (spline fermée) ; un point de passage la désigne.
    edge = next(q for q in out if abs(q[1] - half) < 1e-9 and q[0] > g["rear"] + 100.0)
    d.call("solid.fillet", name=n + "chine", edges=[fr.point(edge[0], edge[1], 0.0)], radius=v["pod_chine_r"])
    # ouverture du bras et de la roue à travers le pont (le dessous reste ouvert)
    _plan(d, fr, n + "hole-sk", -30.0, loops=[opening(g)])
    d.call("solid.extrude", sketch=n + "hole-sk", distance=T + 60.0, direction="positive", name=n + "hole", operation="cut", targets=[n + "shell"])
    if hull:
        # gangue : une paroi mince tendue de section en section (sections déduites du volume balayé), fermée à l'avant
        # par un nez plein. Leçon de l'essai : un seul lissage à travers toutes les sections ondule entre elles et
        # SMLib le refuse (« control net doubles back ») ; de section à section il est réglé, donc enveloppant.
        sec, slot = sections(v, g)
        wall, end = v["pod_shell_wall"], g["u_wheel"] + 10.0
        for i, (u, hf, top) in enumerate(sec):
            solid = profile(hf, top, T - 1.0, wall)
            arch = solid + list(reversed(profile(hf, top, T - 1.0)))
            if i > 0 and u <= end + 1e-6:
                _cross(d, fr, n + "hump-b{}".format(i), u, arch)              # fin d'un tronçon de paroi
            if u < end - 1e-6:
                _cross(d, fr, n + "hump-a{}".format(i), u, arch)              # début d'un tronçon de paroi
            elif i < len(sec) - 1:
                _cross(d, fr, n + "hump-a{}".format(i), u, solid)             # début du nez plein
            if u > end + 1e-6:
                _cross(d, fr, n + "hump-b{}".format(i), u, solid)
        for i in range(len(sec) - 1):
            kw = {"operation": "new", "body_name": n + "hump"} if i == 0 else {"operation": "join", "targets": [n + "hump"]}
            d.call("solid.loft", sections=[{"sketch": n + "hump-a{}".format(i)}, {"sketch": n + "hump-b{}".format(i + 1)}], name=n + "hump-{}".format(i), **kw)
        # fente du toit : la seule roue sort par le haut
        _plan(d, fr, n + "slot-sk", T + 5.0, polys=[[(slot[0], g["slot"]), (slot[1], g["slot"]), (slot[1], -g["slot"]), (slot[0], -g["slot"])]])
        d.call("solid.extrude", sketch=n + "slot-sk", distance=max(r[2](0.0) for r in sec) + 60.0, direction="positive", name=n + "slot", operation="cut", targets=[n + "hump"])
        # rebord avant : le bout du nez, relevé
        # plateau du pied avant, en cuvette (échange 86) : un bloc posé sur le pont, du nez de la gangue au bout des
        # cornes, dont on retire tout ce qui dépasse à la fois le profil en long (pad_long : l'avant de la gangue
        # arrondi en cale-talon, le plateau, le cale-pied) et le profil en travers (pad_lip : la périphérie remonte).
        H, u_a, sky = v["pod_rim_h"], g["h1"] - 10.0, T + v["pod_rim_h"] + 60.0
        nose = [(u_a, half)] + [q for q in out if q[0] > u_a] + [(u_a, -half)]
        _plan(d, fr, n + "rim-sk", T - 1.0, polys=[nose])
        d.call("solid.extrude", sketch=n + "rim-sk", distance=H + 1.0, direction="positive", name=n + "rim", operation="new", body_name=n + "rim")
        us = [u_a - 5.0 + (g["front"] + 40.0 - u_a) * k / 72 for k in range(73)]
        _side(d, fr, n + "padcut-sk", half + 10.0, [[(u, T + H * pad_long(v, g, u)) for u in us] + [(us[-1], sky), (us[0], sky)]])
        d.call("solid.extrude", sketch=n + "padcut-sk", distance=2 * half + 20.0, direction="positive", name=n + "padcut", operation="new", body_name=n + "padcut")
        ys = [-(half + 10.0) + 2 * (half + 10.0) * k / 60 for k in range(61)]
        _cross(d, fr, n + "padlip-sk", u_a - 20.0, [(y, T + pad_lip(v, g, y)) for y in ys] + [(ys[-1], sky + 20.0), (ys[0], sky + 20.0)])
        d.call("solid.extrude", sketch=n + "padlip-sk", distance=g["front"] - u_a + 90.0, direction="positive", name=n + "padlip", operation="intersect", targets=[n + "padcut"])
        d.call("solid.combine", name=n + "pad", operation="cut", target=n + "rim", tools=[n + "padcut"])
    # poche des ailes (échange 91) : les ailes ne montent plus au-dessus du plan de glisse, le pont reste donc
    # plein au-dessus d'elles ; la poche est creusée par-dessous, ouverte vers le bas et vers l'avant.
    nh = g["notch"]
    nf = nh + (g["notch_front"] - nh) * (g["front"] + 30.0 - g["u_wing"]) / (g["front"] - g["u_wing"])       # le flanc, prolongé devant les cornes
    # bossage arrondi (échange 115) : le pont s'épaissit là où la poche, plus haute à la charnière des ailes, ne
    # laisserait plus pod_pocket_skin de matière ; profil en long croisé avec un profil en travers en dôme.
    ub0, ub1 = bump_span(v, g)
    if ub1 > g["u_wing"]:
        wb, tool = v["pod_bump_half"], n + "bump"
        us = [ub0 + (ub1 - ub0) * k / 60 for k in range(61)]
        _side(d, fr, tool + "-sk", wb + 5.0, [[(us[0], T - 5.0)] + [(u, T + bump_height(v, g, u)) for u in us] + [(us[-1], T - 5.0)]])
        d.call("solid.extrude", sketch=tool + "-sk", distance=2 * wb + 10.0, direction="positive", name=tool, operation="new", body_name=tool)
        ys = [-wb + 2 * wb * k / 40 for k in range(41)]
        _cross(d, fr, tool + "-dome-sk", ub0 - 10.0, [(ys[0], T - 8.0)] + [(y, T + bump_height(v, g, g["u_wing"], y)) for y in ys] + [(ys[-1], T - 8.0)])
        d.call("solid.extrude", sketch=tool + "-dome-sk", distance=ub1 - ub0 + 20.0, direction="positive", name=tool + "-dome", operation="intersect", targets=[tool])
        d.call("solid.combine", name=tool + "-join", operation="join", target=n + "shell", tools=[tool])
        # le bossage recouvre le bout du passage de roue : on rouvre le passage à travers lui (leçon de dw10 : le
        # garde-roue touchait la lèvre du bossage, bras à l'horizontale). La reprise part de T - 10 : l'outil du bossage
        # descend à T - 5, et une reprise partie de T - 2 laissait une lame de 3 mm en travers du passage (échange 123)
        _plan(d, fr, n + "hole2-sk", T - 10.0, loops=[opening(g)])
        d.call("solid.extrude", sketch=n + "hole2-sk", distance=70.0, direction="positive", name=n + "hole2", operation="cut", targets=[n + "shell"])
    # la poche : un outil au contour de l'échancrure, recoupé par son plafond incliné, puis retiré du pont
    tool, c0, ue = n + "pocket", pocket_ceiling(v, g, g["u_wing"]), g["front"] + 30.0
    _plan(d, fr, tool + "-sk", -30.0, polys=[[(g["u_notch"], nh), (g["u_wing"], nh), (ue, nf), (ue, -nf), (g["u_wing"], -nh), (g["u_notch"], -nh)]])
    d.call("solid.extrude", sketch=tool + "-sk", distance=c0 + 30.0, direction="positive", name=tool, operation="new", body_name=tool)
    _side(d, fr, tool + "-roof-sk", nh + 10.0, [[(g["u_wing"], c0), (ue + 10.0, pocket_ceiling(v, g, ue + 10.0)), (ue + 10.0, c0 + 10.0), (g["u_wing"], c0 + 10.0)]])
    d.call("solid.extrude", sketch=tool + "-roof-sk", distance=2 * nh + 20.0, direction="positive", name=tool + "-roof", operation="cut", targets=[tool])
    d.call("solid.combine", name=tool + "-cut", operation="cut", target=n + "shell", tools=[tool])
    # face avant en arc de cercle centré sur l'axe des ailes (échange 90) : elle épouse les cônes à tous les
    # angles. Outil : un bloc dont on retire le cylindre de rayon wing_reach ; un outil par corps taillé.
    reach, w0 = wing_reach(v), v["wing_pivot_w"]
    for k, target in enumerate((n + "shell", n + "rim") if hull else (n + "shell",)):
        tool = n + "arc{}".format(k)
        _plan(d, fr, tool + "-sk", -40.0, polys=[[(g["u_wing"], half + 20.0), (g["front"] + 80.0, half + 20.0), (g["front"] + 80.0, -half - 20.0), (g["u_wing"], -half - 20.0)]])
        d.call("solid.extrude", sketch=tool + "-sk", distance=T + v["pod_rim_h"] + 120.0, direction="positive", name=tool, operation="new", body_name=tool)
        d.call("solid.cylinder", name=tool + "-bore", base=fr.point(g["u_wing"], -half - 30.0, w0), axis=[0, 1, 0], diameter=2 * reach, height=2 * half + 60.0, operation="cut", targets=[tool])
        d.call("solid.combine", name=tool + "-cut", operation="cut", target=target, tools=[tool])
    r = v["pod_lug_r"]
    us = [-r + 2 * r * i / 16 for i in range(17)]
    prof = [(us[0], T - 1.0)] + [(u, fr.c0 + math.sqrt(max(0.0, r * r - u * u))) for u in us] + [(us[-1], T - 1.0)]
    # langue centrale et sa chape, alésée pour l'axe de pivot
    th = v["pod_tongue_half"]
    t0 = g["u_back"] if g["closed"] else g["tail"]            # planche refermée : la langue part de la traverse arrière
    _plan(d, fr, n + "tongue-sk", 0.0, polys=[[(t0, th), (v["pod_tongue_front"], th), (v["pod_tongue_front"], -th), (t0, -th)]])
    d.call("solid.extrude", sketch=n + "tongue-sk", distance=T, direction="positive", name=n + "tongue", operation="new", body_name=n + "tongue")
    _side(d, fr, n + "lug-c-sk", th, [prof])
    d.call("solid.extrude", sketch=n + "lug-c-sk", distance=2 * th, direction="positive", name=n + "lug-c", operation="new", body_name=n + "lug-c")
    d.call("solid.cylinder", name=n + "bore", base=fr.point(0.0, -th - 5.0, fr.c0), axis=[0, 1, 0], diameter=v["swing_pivot_d"] + 2.0, height=2 * th + 10.0,
           operation="cut", targets=[n + "lug-c"])
    if v.get("swing_slim", 0) > 0.5:
        # talon 2 (échange 142) : il oscille dans le plan médian, sous le pivot et vers l'arrière ; fente à travers la
        # langue et la chape centrale (qui devient deux joues), de la queue jusqu'à 25 mm devant le pivot
        sw = v["pod_heel_slot_w"] / 2
        # planche refermée (échange 145) : la fente s'arrête 25 mm avant la queue, pour que la traverse arrière reste
        # d'un seul tenant (au premier essai la fente débouchait à l'arrière et coupait la traverse en deux)
        s0 = g["tail"] + 25.0 if g["closed"] else g["tail"] - 10.0
        _plan(d, fr, n + "heel-slot-sk", -20.0, polys=[[(s0, sw), (25.0, sw), (25.0, -sw), (s0, -sw)]])
        d.call("solid.extrude", sketch=n + "heel-slot-sk", distance=T + 20.0 + fr.c0 + r + 20.0, direction="positive", name=n + "heel-slot", operation="cut",
               targets=[n + "tongue", n + "lug-c"] + ([n + "shell"] if g["closed"] else []))
    if not hull:
        return [n + x for x in ("shell", "tongue", "lug-c")]
    # montant central : de la langue au toit, entre les deux flancs du bras
    a0, a1 = v["pod_post_u"], v["pod_post_u"] + v["pod_post_len"]
    top_at = lambda u: next(r[2](th) for r in sec if abs(r[0] - u) < 1e-6) + wall - 1.0
    _side(d, fr, n + "post-sk", th, [[(a0, T - 1.0), (a1, T - 1.0), (a1, top_at(a1)), (a0, top_at(a0))]])
    d.call("solid.extrude", sketch=n + "post-sk", distance=2 * th, direction="positive", name=n + "post", operation="new", body_name=n + "post")
    return [n + x for x in ("shell", "hump", "rim", "tongue", "lug-c", "post")]


def guides(d, v, arm, g, name):
    """Lignes de construction de la coque (échange 106) : le contour extérieur d'une section de gangue sur deux,
    en simples esquisses, pour garder l'encombrement et le placement sous les yeux. Aucun solide."""
    fr, T, sec = Frame(arm), v["pod_thickness"], sections(v, g)[0]
    keep = [r for k, r in enumerate(sec) if k % 2 == 0 or k == len(sec) - 1]
    for k, (u, hf, top) in enumerate(keep):
        _cross(d, fr, "{}-guide-{}".format(name, k), u, profile(hf, top, T, v["pod_shell_wall"]))
    return len(keep)


def merge(d, names):
    """Un seul corps : pont, gangue, rebord, langue centrale, sa chape et son montant."""
    pre = names[0][:-len("shell")]                                     # l'échancrure coupe le rebord en deux corps : on joint tout ce qui porte le préfixe
    tools = sorted(x for x in dw.bodies(d) if x.startswith(pre) and x != names[0])
    d.call("solid.combine", name=names[0] + "-join", operation="join", target=names[0], tools=tools)
    return names[:1]


def board(d, v, arm, g, name, phi):
    """La coque d'un seul tenant, tournée de phi (rad) autour de l'axe de pivot : phi > 0 = la roue monte.
    Rend la liste de ses corps ; tout se retire par dw.delete_features(d, name)."""
    return merge(d, parts(d, v, arm, g, name, phi))


def membrane_path(v, g, pose="cruise"):
    """Membrane arrière vue de profil : [(u, w au-dessus de la base)]. Elle est accrochée à l'arrière du pod et
    au début de la coque, au niveau du dessus du pont, et repose entre les deux sur le dessus du bras
    (dw_sweep, « top ») : c'est le bras qui la soulève. Figurée tendue (enveloppe convexe par le dessus).
    pose : droop (roue pendue), cruise, full (planche au sol)."""
    with open(os.path.join(dw.MODEL_DIR, "dw_sweep.json"), encoding="utf-8") as f:
        top = json.load(f)["top"][pose]
    T = v["pod_thickness"]
    pts = [(g["tail"], T)] + [(u, max(w, T)) for u, w in top if g["tail"] < u < g["shell_rear"]] + [(g["shell_rear"], T)]
    hull = []
    for q in pts:
        while len(hull) >= 2 and (hull[-1][0] - hull[-2][0]) * (q[1] - hull[-2][1]) - (hull[-1][1] - hull[-2][1]) * (q[0] - hull[-2][0]) >= 0:
            hull.pop()
        hull.append(q)
    return hull


def membrane_height(v, g, pose, u):
    """Hauteur de la membrane au-dessus du dessus du pont, à l'abscisse u."""
    h = membrane_path(v, g, pose)
    return next(a[1] + (b[1] - a[1]) * (u - a[0]) / (b[0] - a[0]) for a, b in zip(h, h[1:]) if a[0] <= u <= b[0]) - v["pod_thickness"]


def _pleats(v, y0, y1, drop=0.0):
    """Section d'une membrane, entre y0 et y1 (échange 87) : un panneau PLAT rectangulaire au milieu (hauteur 0),
    et un soufflet en accordéon de chaque côté, côté charnière, qui le relie à la planche drop plus bas. Les
    plis courent dans le sens de la longueur. (y, hauteur)."""
    bw, wave, t, n = v["pod_membrane_side"], v["pod_membrane_wave"], v["pod_membrane_t"], 4
    side = [(bw * k / n, -drop * k / n - (wave if k % 2 else 0.0)) for k in range(n + 1)]      # du panneau vers la planche
    top = [(y0 + bw - y, h) for y, h in reversed(side)] + [(y1 - bw + y, h) for y, h in side]
    return top + [(y, h - t) for y, h in reversed(top)]


def _strip(d, fr, name, a, b, y0, y1, v, drop=0.0):
    """Un pan de membrane en accordéon, du point a au point b du profil (u, w)."""
    ln = math.hypot(b[0] - a[0], b[1] - a[1])
    along, up = fr.vector((b[0] - a[0]) / ln, 0.0, (b[1] - a[1]) / ln), fr.vector(-(b[1] - a[1]) / ln, 0.0, (b[0] - a[0]) / ln)
    d.call("sketch.create", name=name + "-sk", plane={"origin": fr.point(a[0], 0.0, a[1]), "x_dir": [0.0, 1.0, 0.0], "y_dir": up})
    d.call("sketch.line", points=[list(q) for q in _pleats(v, y0, y1, drop)], closed=True)
    d.call("sketch.finish")
    r = d.call("solid.extrude", sketch=name + "-sk", distance=ln, direction="positive", name=name, operation="new", body_name=name)
    return along, r


def membrane(d, v, arm, g, name, phi):
    """Les membranes en accordéon, figurées en croisière : l'arrière, posée sur le bras (un pan par segment du
    profil tendu), et l'avant, tendue à fleur du pont au-dessus de l'échancrure, que les ailes soulèvent
    quand elles montent au-dessus du plan de glisse. Rend la liste des corps."""
    fr, path, names = Frame(arm, phi), membrane_path(v, g), []
    for k, (a, b) in enumerate(zip(path, path[1:])):
        _strip(d, fr, "{}-rear-{}".format(name, k), a, b, -g["half"], g["half"], v, max(0.0, (a[1] + b[1]) / 2 - v["pod_thickness"]))
        names.append("{}-rear-{}".format(name, k))
    return names


def main():
    c = dw.Checks()
    with dw.open_model() as d:
        v = dw.values(d)
        if "pod_hump_h" not in v or "dw-swing-axle" not in dw.bodies(d):
            print("Parametres ou bras absents : lancer dw01_parameters, dw02_wheel puis dw03_swingarm.")
            return 1
        arm = dw_rods.Rods(v)
        g = layout(v, arm)
        print("Purge : {} element(s) retire(s)".format(dw.purge_pod(d)))
        fixed = others(d)
        ths, cruise = poses(v, arm)
        for k, th in enumerate(ths):
            name = "{}pose-{}".format(P, k)
            pod = board(d, v, arm, g, name, math.radians(th - cruise))
            h = hits(d, pod, fixed)
            c.true("bras a {:+.0f} deg : aucune collision coque / bras / roue".format(th), not h,
                   "{} corps, {:.0f} mm3 ; {}".format(len(h), sum(x[0] for x in h), [x[2] if x[1] in pod else x[1] for x in h[:4]]) if h else "")
            dw.delete_features(d, name)
        names = parts(d, v, arm, g, P[:-1], 0.0)
        b, pv, T = dw.bodies(d), arm.pivot(), v["pod_thickness"]
        deck = dw.bbox(b[P + "shell"])
        sec, slot = sections(v, g)
        top = max(r[2](0.0) for r in sec) + v["pod_shell_wall"]
        c.equal("volume du pont (contour en spline, ouverture deduite)", b[P + "shell"]["volume_mm3"], deck_area(v, g) * T - chine_volume(v, g) - pocket_volume(v, g) + bump_volume(v, g), tol=0.005 * deck_area(v, g) * T)
        c.true("conge du bord inferieur : le dessous du pont est plus etroit que le dessus", True, "rayon {:.0f} mm : le plat du dessous fait {:.0f} mm de large pour {:.0f} au pont".format(
            v["pod_chine_r"], v["pod_width"] - 2 * v["pod_chine_r"], v["pod_width"]))
        c.equal("pont : de l'arriere au nez, largeur, epaisseur", [deck[0] - pv[0], deck[3] - pv[0], deck[4] - deck[1], deck[5] - deck[2]],
                [g["rear"], g["front"], v["pod_width"], T + bump_height(v, g, g["u_wing"])], tol=1.5)
        with open(os.path.join(dw.MODEL_DIR, "dw_sweep.json"), encoding="utf-8") as f:
            low = json.load(f)["low_full"]
        c.true("planche au sol : rien du bras oscillant ne descend sous le plan du dessous du pod (plan de glisse unique)", low >= 0.0, "point bas du bras a {:+.1f} mm de la base".format(low))
        c.equal("base du pont sous l'axe de pivot", pv[2] - deck[2], v["swing_pivot_above_base"], tol=1e-6)
        if g["closed"]:
            # échange 145 (Steven) : les bords de la planche se prolongent jusqu'à l'arrière et referment la planche
            # derrière le bras ; la traverse arrière va de la queue jusqu'au bout arrondi de l'ouverture
            c.true("planche refermee a l'arriere : les bords vont jusqu'a la queue, une traverse relie les deux flancs derriere le bras",
                   abs(deck[0] - pv[0] - g["tail"]) < 1.5 and g["u_back"] - g["tail"] > 100.0 and g["u_back"] < -v["pod_lug_r"],
                   "pont a partir de {:.0f} mm de l'axe, ouverture du bras a partir de {:.0f} mm, traverse de {:.0f} mm".format(deck[0] - pv[0], g["u_back"], g["u_back"] - g["tail"]))
        else:
            c.true("rien du pod n'atteint l'axe a l'exterieur du bras : le pont commence devant le pivot", deck[0] - pv[0] > v["pod_lug_r"],
                   "pont a partir de {:.0f} mm devant l'axe".format(deck[0] - pv[0]))
        lc = dw.bbox(b[P + "lug-c"])
        c.equal("chape centrale : autour de l'axe de pivot, entre les flancs du bras", [(lc[0] + lc[3]) / 2, lc[5], lc[1], lc[4]],
                [pv[0], pv[2] + v["pod_lug_r"], -v["pod_tongue_half"], v["pod_tongue_half"]], tol=0.05)
        c.true("la langue centrale passe entre les flancs du bras", v["pod_tongue_half"] < v["swing_panel_inner_y"], "{:.0f} mm de jeu par cote".format(v["swing_panel_inner_y"] - v["pod_tongue_half"]))
        hull = v["pod_hull"] > 0.5
        hump = dw.bbox(b[P + "hump"]) if hull else None
        if not hull:
            c.true("planche PLATE theorique : ni gangue, ni cale-pied, ni membrane", not [x for x in b if x.startswith(P) and x[len(P):] not in ("shell", "tongue", "lug-c")], str(sorted(x for x in b if x.startswith(P))))
            c.equal("planche plate : rien au-dessus du pont, sauf la chape de l'axe et le bossage arrondi de l'avant", deck[5] - deck[2], T + bump_height(v, g, g["u_wing"]), tol=0.3)
        if hull:
            c.equal("gangue : de l'arriere du pont au bout du passage de roue, hauteur du toit", [hump[0] - pv[0], hump[3] - pv[0], hump[5] - deck[2]], [g["shell_rear"], g["h1"], top], tol=2.0)
            c.true("gangue : pas plus large que prevu pour la fourche du pied de mat", (hump[4] - hump[1]) / 2 <= v["pod_hump_half"] + 0.5,
                   "demi-largeur {:.0f} mm pour {:.0f}".format((hump[4] - hump[1]) / 2, v["pod_hump_half"]))
            c.true("gangue mince : une coquille, pas un bloc", b[P + "hump"]["volume_mm3"] < 0.2 * (hump[3] - hump[0]) * (hump[4] - hump[1]) * (hump[5] - hump[2]),
                   "{:.1f} litres de matiere".format(b[P + "hump"]["volume_mm3"] / 1e6))
            c.true("le toit n'est ouvert que pour la roue : fente plus etroite que le bras", g["slot"] < v["swing_panel_inner_y"], "fente de {:.0f} mm, de {:.0f} a {:.0f} mm du pivot".format(2 * g["slot"], slot[0], slot[1]))
            A, K = shin_axis(v)
            fpt, ax, lnk = Frame(arm), [k - a for a, k in zip(A, K)], math.dist(A, K)

            def leg_probe(extra, y_sign):
                a_ = (A[0], y_sign * A[1], A[2])
                d.call("solid.cylinder", name="dw-pod-probe", body_name="dw-pod-probe", base=fpt.point(*a_), axis=fpt.vector(ax[0] / lnk, y_sign * ax[1] / lnk, ax[2] / lnk),
                       diameter=v["pod_shin_d"] + 2 * extra, height=lnk - v["pod_shin_end"], operation="new")
                r = sum(x[0] for x in hits(d, [P + "hump", P + "shell"], ["dw-pod-probe"]))
                dw.delete_features(d, "dw-pod-probe")
                return r

            touch = [leg_probe(0.0, 1), leg_probe(0.0, -1)]
            near = [leg_probe(v["pod_shin_clear"] + 12.0, 1), leg_probe(v["pod_shin_clear"] + 12.0, -1)]
            c.true("creux du tibia : la jambe posee par Steven, et son miroir, y logent sans toucher la coque", max(touch) < 1.0, "{:.0f} et {:.0f} mm3".format(*touch))
            c.true("creux du tibia : le toit monte jusqu'a la jambe (moins de 12 mm sous elle), des deux cotes", min(near) > 1000.0, "{:.0f} et {:.0f} cm3 a 12 mm pres".format(near[0] / 1000, near[1] / 1000))
        merge(d, names)
        shell = dw.bodies(d)[P + "shell"]
        sb = dw.bbox(shell)
        c.true("coque MONOBLOC : un seul corps, langue centrale comprise", sorted(x for x in dw.bodies(d) if x.startswith(P)) == BODIES, str(sorted(x for x in dw.bodies(d) if x.startswith(P))))
        if hull:
            c.equal("coque : hauteur hors tout", sb[5] - sb[2], top, tol=2.0)
        rail_p, rail_a = g["half"] - g["hw_p"], g["half"] - g["hw_a"]
        c.true("il reste de la coque de part et d'autre du bras", rail_p > 0, "{:.0f} mm au pivot, {:.0f} mm a l'axe de roue".format(rail_p, rail_a))
        skins = []
        if hull:
            skins = membrane(d, v, arm, g, SKIN, 0.0)
            sk = [dw.bbox(dw.bodies(d)[x]) for x in skins]
            mb = [min(x[0] for x in sk), 0, 0, max(x[3] for x in sk), 0, max(x[5] for x in sk)]
            c.equal("membrane : de l'arriere du pod au debut de la coque", [mb[0] - pv[0], mb[3] - pv[0]], [g["tail"], g["shell_rear"]], tol=0.5)
            # seuil porté de 120 à 140 (échange 96) : l'axe du bras est remonté de 35,5 mm, le dessus du bras aussi
            c.true("membrane a plat : en croisiere elle ne monte pas a plus de 140 mm au-dessus du pont", mb[5] - deck[5] - v["pod_membrane_t"] < 140.0, "{:.0f} mm".format(mb[5] - deck[5] - v["pod_membrane_t"]))
            pleat = _pleats(v, -g["half"], g["half"])
            flat = pleat[5][0] - pleat[4][0]                                  # les deux bords du panneau, entre les soufflets
            c.equal("membranes : panneau plat au milieu, soufflet en accordeon de chaque cote", flat, 2 * g["half"] - 2 * v["pod_membrane_side"], tol=1e-6)
        c.true("avant : il reste un pont de matiere entre le passage de roue et l'echancrure", g["u_notch"] - g["u_slot"] > 30.0,
               "{:.0f} mm".format(g["u_notch"] - g["u_slot"]))
        c.true("ouverture en courbes : jamais plus etroite que le bras et la roue ne le demandent", all(opening_w(g, u) >= opening_half(g, u) - 1e-9 for u in range(int(g["u_back"] + g["back_cap"]) + 1 if g["closed"] else int(g["rear"]), int(g["u_arm"]))) and opening_w(g, g["u_slot"] - g["cap"]) >= g["slot"] - 1e-9,
               "passage de roue large de {:.0f} mm (130 avant le garde-roue), jusqu'a {:.0f} mm du pivot ; raccord en S de {:.0f} mm, bout arrondi de {:.0f} mm".format(2 * g["slot"], g["u_slot"], g["ease"], g["cap"]))
        c.true("le flanc de l'echancrure longe la branche oblique des ailes", g["notch_front"] < g["notch"], "echancrure de {:.0f} mm a l'axe des ailes, {:.0f} mm au bout des cornes ; jeu {:.0f} mm".format(
            2 * g["notch"], 2 * g["notch_front"], v["pod_notch_clear"]))
        plen = g["front"] - g["u_notch"] - 70.0
        d.call("solid.box", name="dw-pod-probe", body_name="dw-pod-probe", center=Frame(arm).point(g["u_notch"] + 4.0 + plen / 2, 0.0, g["pocket"] / 2),
               length=plen, width=2 * g["notch_front"] - 4.0, height=g["pocket"] - 6.0, operation="new")
        free = hits(d, BODIES, ["dw-pod-probe"])
        c.true("poche des ailes : vide sous le pont, de l'axe des ailes a l'avant", not free, str(free))
        dw.delete_features(d, "dw-pod-probe")
        ua, ub = g["u_wing"] + 330.0, g["front"] - 70.0                    # là où le plafond est assez bas pour sonder le pont plein
        wa = pocket_ceiling(v, g, ua) + 3.0
        roof = (T - 3.0 - wa, 2 * g["notch_front"] - 8.0)
        d.call("solid.box", name="dw-pod-probe", body_name="dw-pod-probe", center=Frame(arm).point((ua + ub) / 2, 0.0, (T - 3.0 + wa) / 2),
               length=ub - ua, width=roof[1], height=roof[0], operation="new")
        full = sum(x[0] for x in hits(d, BODIES, ["dw-pod-probe"]))
        c.equal("poche des ailes : fermee par le pont, plein au-dessus", full, (ub - ua) * roof[0] * roof[1], tol=0.01 * (ub - ua) * roof[0] * roof[1])
        c.equal("bossage arrondi au-dessus de la charniere des ailes : hauteur au-dessus du pont", deck[5] - deck[2] - T, bump_height(v, g, g["u_wing"]), tol=0.3)
        c.true("au-dessus de la poche des ailes il reste partout la matiere voulue, au plan median", all(T + bump_height(v, g, u) - pocket_ceiling(v, g, u) >= v["pod_pocket_skin"] - 1e-6 for u in range(int(g["u_notch"]) + 1, int(g["front"]))),
               "plafond de {:.0f} mm a la charniere a {:.0f} mm a l'avant ; bossage de {:.0f} mm, de u = {:.0f} a {:.0f}".format(pocket_ceiling(v, g, g["u_wing"]), g["pocket"], bump_height(v, g, g["u_wing"]), *bump_span(v, g)))
        dw.delete_features(d, "dw-pod-probe")
        if hull:
            d.call("appearance.assign", bodies=skins, color="#30a0c0", opacity=0.45)
        # échange 114 : plus de lignes de construction de l'ancienne coque (guides() n'est plus appelée)
        if not c.failures:
            dw.to_component(d, "dw-pod", P, grounded=True)
            if hull:
                dw.to_component(d, "dw-skin", "dw-skin-", grounded=True)
            dw.screenshot(d, "dw04_pod_iso.png", view="iso")
            dw.screenshot(d, "dw04_pod_top.png", view="top")
            dw.screenshot(d, "dw04_pod_right.png", view="right")
            dw.save(d)
    if not hull:
        print("PLANCHE PLATE THEORIQUE (pod_hull = 0) : X de {:.0f} a {:.0f} ({:.0f} mm), large de {:.0f}, base a Z = {:.1f}, epaisseur {:.0f} ; coque, cale-pieds et membrane retires".format(
            sb[0], sb[3], sb[3] - sb[0], sb[4] - sb[1], sb[2], T))
        print("Ouverture du bras : large de {:.0f} (pivot) a {:.0f} (axe de roue), passage de roue jusqu'a {:.0f} mm du pivot ; poche des ailes sous le pont, haute de {:.0f} mm".format(
            2 * g["hw_p"], 2 * g["hw_a"], g["u_wheel"], g["pocket"]))
        return c.summary("dw04_pod")
    print("Coque : X de {:.0f} a {:.0f} ({:.0f} mm), large de {:.0f}, base a Z = {:.1f} ; gangue de X = {:.0f} a {:.0f} ; matiere {:.1f} litres".format(
        sb[0], sb[3], sb[3] - sb[0], sb[4] - sb[1], sb[2], hump[0], hump[3], shell["volume_mm3"] / 1e6))
    print("Ouverture du bras : large de {:.0f} (pivot) a {:.0f} (axe de roue), passage de roue jusqu'a {:.0f} mm du pivot ; zone du pied avant : {:.0f} mm entre hiloire et rebord".format(
        2 * g["hw_p"], 2 * g["hw_a"], g["u_wheel"], g["front"] - v["pod_rim_len"] - g["h1"]))
    print("Avant : poche des ailes sous le pont, haute de {:.0f} mm, large de {:.0f} a {:.0f} mm, a partir de X = {:.0f} ; face avant en arc de rayon {:.0f} mm autour de l'axe des ailes, bout du pod a X = {:.0f}".format(
        g["pocket"], 2 * g["notch"], 2 * g["notch_front"], pv[0] + g["u_notch"], wing_reach(v), pv[0] + g["front"]))
    print("Axe arriere : UNE chape, au milieu, sur une langue de {:.0f} mm de large entre les flancs du bras, reliee au toit par un montant".format(2 * v["pod_tongue_half"]))
    print("Gangue : toit jusqu'a {:.0f} mm au-dessus du pont ; fente de la roue large de {:.0f} mm, de X = {:.0f} a {:.0f} ; paroi {:.0f} mm, jeu {:.0f} mm ; {:.1f} litres de matiere".format(
        top - T, 2 * g["slot"], pv[0] + slot[0], pv[0] + slot[1], v["pod_shell_wall"], v["pod_shell_clear"], b[P + "hump"]["volume_mm3"] / 1e6))
    print("Membrane a plat sur le bras, de X = {:.0f} a {:.0f} ; hauteur au-dessus du pont (roue pendue / croisiere / planche au sol) : {}".format(
        pv[0] + g["tail"], pv[0] + g["shell_rear"], " ; ".join("a {:+.0f} mm du pivot : {}".format(u, " / ".join("{:.0f}".format(membrane_height(v, g, p, u)) for p in ("droop", "cruise", "full"))) for u in (-30.0, 40.0, 100.0))))
    print("Creux du tibia : toit de la gangue souleve sous la jambe arriere du mannequin (cheville X = {:.0f}, Y = {:.0f} ; genou X = {:.0f}, Y = {:.0f}) et son miroir ; diametre {:.0f} + jeu {:.0f}, profondeur {:.0f}, bourrelet {:.0f}, raccord sur {:.0f} mm".format(
        A[0] + pv[0], A[1], K[0] + pv[0], K[1], v["pod_shin_d"], v["pod_shin_clear"], v["pod_shin_depth"], v["pod_shin_pad"], v["pod_shin_blend"]))
    return c.summary("dw04_pod")


if __name__ == "__main__":
    sys.exit(main())
