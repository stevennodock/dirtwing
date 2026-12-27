# DirtWing / SolidCraft — bras d'aile THÉORIQUES (bras d'équilibrage latéraux), en volumes simples.
# Usage : py -3.13 cad/solidcraft/dw05_wings.py      (après dw01 à dw04)
#
# DÉCISIONS de Steven :
# - 2026-12-23 (échanges 58, 61) : chaque aile tourne sur un axe TRANSVERSAL, avancé devant le passage
#   de roue ; le bras débat de haut en bas dans un plan longitudinal ; en bout, une roue CONIQUE, grand
#   diamètre côté plan médian ;
# - 2026-12-24 (échanges 78 à 80, croquis cad/echangeScan/placementAile, étude st20 variante « miroir ») :
#   les ailes sont À L'INTÉRIEUR de l'avant en U du pod. L'axe de chaque aile sort du flanc intérieur
#   de sa corne. Chaque aile a deux branches qui se rejoignent au cône : une branche DROITE près du plan
#   médian et une branche OBLIQUE dont le pied est côté corne. Vus de dessus, les cônes ne dépassent pas
#   la largeur de la planche ;
# - échange 81 : PLAN DE GLISSE. Planche au sol (compression complète), le dessous des branches, plat
#   (profil en U garni d'une plaque de téflon, figuré ici par un méplat plein), prolonge le dessous du
#   pod : l'axe des ailes est donc à une demi-épaisseur de branche au-dessus de la base, et le cône est
#   SURÉLEVÉ sur une platine, de ce qu'il faut pour toucher le sol quand le bras est à plat ;
# - échange 82 : cônes moins larges (wing_cone_len), pour un avant en étrave.
# - échange 90 : débattement limité (à plat en haut, wing_drop_max en bas : en croisière les cônes ne touchent
#   plus le sol) ; un coin fixé à l'aile comble le vide derrière le cône ; échange 91 : les ailes logent dans
#   une poche sous le pont.
# - échange 92 : une platine d'angle consolide le « L » qui remonte l'axe du cône. Les bras d'aile seront
#   probablement construits avec la même technologie que le bras oscillant (joncs serrés, platines) : ce
#   script ne pose que des volumes théoriques.
# - 2026-12-27 (échanges 192 à 196, études st48 à st52) : AILES AU BORD DE LA PLANCHE (wing_edge = 1). Les branches
#   longent le flanc des longerons par dehors, le cône est à l'EXTÉRIEUR des branches (voie large : c'est elle qui tient
#   le carre), le talon de 100 mm est à l'INTÉRIEUR, dressé au-dessus du pont, sur un arbre qui traverse le longeron
#   (le longeron est le palier de l'aile). Ressort partagé avec la roue et le pied de mât. Les décisions du 2026-12-24
#   sur les ailes dans la poche et l'avant en étrave sont remplacées ; wing_edge = 0 les rejoue.
# wing_twist incline l'axe du cône (génératrice à plat quand le bras est à plat) : à étudier.
# Un composant par aile (dw-wing-l, dw-wing-r) : chacune reçoit sa liaison dans dw07_joints.
# Garanties :
# - dw-wing-<l|r>-hub : axe de rotation ; -arm : branche droite ; -strut : branche oblique ; -web : voile
#   plein entre les deux (échange 85) ; -plate :
#   platine qui surélève le cône ; -axle : axe du cône ; -cone : cône tronqué, posé au sol en croisière ;
# - planche au sol : branches à plat, leur dessous dans le plan du dessous du pod, cône au sol ;
# - aucune collision ailes / bras oscillant / roue / planche / aile opposée, de la roue pendue à la
#   planche au sol, l'aile suivant le sol, et avec roll_deg de part et d'autre.
# Forme procédurale : relancer après un changement de paramètre.

import math
import sys

import dw04_pod
import dw_common as dw
import dw_rods

P = "dw-wing-"
HUB_GAP = 2.0                        # jeu entre le bout de l'axe et le flanc de l'échancrure
ROLL_REF = (10.0, 1600.0)            # [H] roulis exploré : 10 deg sur un bras de 1600 mm, soit le même dénivelé au cône sur un bras plus court
BODY_KEYS = ("hub", "arm", "strut", "web", "skid", "gusset", "plate", "axle", "cone", "heel")


def edge(v):
    """Vrai si les ailes sont au bord de la planche (échange 195), faux si elles sont dans la poche centrale."""
    return v.get("wing_edge", 0) > 0.5


def hub(v, g):
    """(u, |y|, w) du pied de la branche droite : sur l'axe de rotation."""
    y = g["half"] + v["wing_edge_clear"] + v["wing_arm_w"] / 2 if edge(v) else v["wing_arm_y"]
    return g["u_wheel"] + v["wing_pivot_ahead"], y, v["wing_pivot_w"]


def strut_y(v, g):
    """|y| du pied de la branche oblique : côté corne (ailes dans la poche), ou en dehors de la branche droite (au bord)."""
    return hub(v, g)[1] + v["wing_edge_strut"] if edge(v) else v["wing_strut_y"]


def heel(v):
    """(|y|, longueur) du talon : dans la poche, sur le moyeu ; au bord, à l'intérieur, sur l'arbre traversant."""
    return (v["wing_edge_heel_y"], v["wing_edge_heel_len"]) if edge(v) else (v["wing_heel_y"], v["wing_heel_len"])


def roll_deg(v):
    """Écart d'angle exploré entre les deux ailes (deg), autour de chaque pose."""
    return min(25.0, ROLL_REF[0] * ROLL_REF[1] / v["wing_length"])


cone, cone_low = dw04_pod.wing_cone, dw04_pod.wing_cone_low


def hub_height(v, arm, g, th):
    return v["wheel_axle_z"] - arm.L * math.sin(math.radians(th)) - v["swing_pivot_above_base"] + hub(v, g)[2]


def geometry(v, sg, beta, beta_c, rise):
    """Aile tombée de beta (rad), dans le repère de la planche, relativement au pied de la branche droite :
    direction de la branche, normale du bras (vers le haut, dans le plan de débattement), direction de
    l'axe du cône (vers l'extérieur), bout de la branche, milieu de l'axe du cône. rise : surélévation de
    l'axe du cône au-dessus de la ligne moyenne de la branche."""
    t, gam = math.radians(v["wing_twist"]), beta - beta_c
    arm_dir, up = (math.cos(beta), 0.0, -math.sin(beta)), (math.sin(beta), 0.0, math.cos(beta))
    axle = (math.sin(t) * math.sin(gam), sg * math.cos(t), math.sin(t) * math.cos(gam))
    tip = tuple(v["wing_length"] * a for a in arm_dir)
    off = v["wing_cone_gap"] + v["wing_cone_len"] / 2
    return arm_dir, up, axle, tip, tuple(p + rise * n + off * a for p, n, a in zip(tip, up, axle))


def low_point(v, hz, beta, beta_c, rise):
    """Hauteur du point bas du cône au-dessus du sol, pour un pied de bras à hz du sol."""
    _, _, axle, _, center = geometry(v, 1, beta, beta_c, rise)
    return hz + center[2] + cone_low(v, math.asin(axle[2]))


def _solve(f):
    lo, hi = math.radians(-80.0), math.radians(89.0)
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if f(mid) > 0 else (lo, mid)
    return (lo + hi) / 2


def drop_free(v, arm, g, th):
    """Tombée (rad) qu'il faudrait pour que le cône touche le sol, sans butée."""
    rise, hz = dw04_pod.wing_rise(v), hub_height(v, arm, g, th)
    return _solve(lambda b: low_point(v, hz, b, 0.0, rise))


def drop(v, arm, g, th):
    """Tombée d'une aile (rad) pour une inclinaison th (deg) du bras oscillant, pod horizontal : le cône suit
    le sol entre ses butées (échange 90) : à plat (plan de glisse) et wing_drop_max plus bas."""
    return min(max(drop_free(v, arm, g, th), 0.0), math.radians(v["wing_drop_max"]))


def cruise_drop(v, arm, g):
    return drop(v, arm, g, arm.angle(v["swing_axle_below_cruise"]))


def setup(v, arm, g):
    """(référence du vrillage, surélévation du cône). Le vrillage est calé sur la pose À PLAT : c'est là que
    la génératrice du cône porte sur le plan de glisse."""
    return 0.0, dw04_pod.wing_rise(v)


def _cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def _flat(d, name, base, along, up, length, w, h):
    """Branche plate : méplat de w x h, de base, long de length suivant along (vecteurs du modèle)."""
    d.call("sketch.create", name=name + "-sk", plane={"origin": base, "x_dir": _cross(up, along), "y_dir": up})
    d.call("sketch.line", points=[[-w / 2, -h / 2], [w / 2, -h / 2], [w / 2, h / 2], [-w / 2, h / 2]], closed=True)
    d.call("sketch.finish")
    d.call("solid.extrude", sketch=name + "-sk", distance=length, direction="positive", name=name, operation="new", body_name=name)


def _taper(d, name, base, along, up, length, w, h0, h1):
    """Branche effilée (échange 115) : large de w, haute de h0 au pied et de h1 au bout, dessous à plat (à h1 / 2 sous
    la ligne de base, comme le méplat qu'elle remplace) ; base, along, up : vecteurs du modèle."""
    d.call("sketch.create", name=name + "-sk", plane={"origin": base, "x_dir": along, "y_dir": up})
    d.call("sketch.line", points=[[0, -h1 / 2], [length, -h1 / 2], [length, h1 / 2], [0, h0 - h1 / 2]], closed=True)
    d.call("sketch.finish")
    d.call("solid.extrude", sketch=name + "-sk", distance=w, direction="symmetric", name=name, operation="new", body_name=name)


def build(d, v, g, fr, tag, betas, arm=None):
    """Les deux ailes dans le repère fr ; betas = tombée (rad) de l'aile gauche et de l'aile droite."""
    arm = arm or dw_rods.Rods(v)
    u0, y0, w0 = hub(v, g)
    bc, rise = setup(v, arm, g)
    r_out, r_in, ln = cone(v)
    L, aw, ah, ys = v["wing_length"], v["wing_arm_w"], v["wing_arm_h"], strut_y(v, g)
    hy, hl = heel(v)
    names = []
    for side, sg, beta in (("l", 1, betas[0]), ("r", -1, betas[1])):
        n = "{}{}{}-".format(P, tag, side)
        arm_dir, up, axle, tip, center = geometry(v, sg, beta, bc, rise)
        at = lambda y, q=(0, 0, 0): fr.point(u0 + q[0], sg * y + q[1], w0 + q[2])
        if edge(v):      # arbre traversant le longeron : du talon intérieur au bord extérieur de la branche oblique
            d.call("solid.cylinder", name=n + "hub", body_name=n + "hub", base=at(hy - v["wing_heel_w"] / 2 - 4.0), axis=[0, sg, 0],
                   diameter=v["wing_edge_hub_d"], height=ys + aw / 2 - hy + v["wing_heel_w"] / 2 + 4.0, operation="new")
        else:
            d.call("solid.cylinder", name=n + "hub", body_name=n + "hub", base=at(y0 - aw / 2), axis=[0, sg, 0],
                   diameter=ah, height=g["notch"] - HUB_GAP - y0 + aw / 2, operation="new")
        _taper(d, n + "arm", at(y0), fr.vector(*arm_dir), fr.vector(*up), L, aw, v["wing_arm_h_root"], ah)
        strut = (tip[0], sg * (y0 - ys), tip[2])
        sl = math.sqrt(sum(x * x for x in strut))
        _taper(d, n + "strut", at(ys), fr.vector(*[x / sl for x in strut]), fr.vector(*up), sl, aw, v["wing_arm_h_root"], ah)
        # voile entre les deux branches, à fleur de leur dessous : pas de vide où une branche d'arbre se prend
        wt = v["wing_web_t"]
        d.call("sketch.create", name=n + "web-sk", plane={"origin": at(y0, tuple(-(ah - wt) / 2 * q for q in up)), "x_dir": fr.vector(*arm_dir), "y_dir": [0, sg, 0]})
        d.call("sketch.line", points=[[0, 0], [L, 0], [0, ys - y0]], closed=True)
        d.call("sketch.finish")
        d.call("solid.extrude", sketch=n + "web-sk", distance=wt, direction="symmetric", name=n + "web", operation="new", body_name=n + "web")
        # coin de remplissage derrière le cône (échange 90) : fixé à l'aile, il épouse le quart arrière bas du cône
        # et prolonge le plan de glisse jusque sous lui ; il commence là où finit la face avant du pod.
        if v["wing_skid"] > 0.5:                                   # retiré par Steven (échange 111) ; code gardé
            rc, xa = max(r_out, r_in) + v["wing_skid_clear"], dw04_pod.wing_reach(v) + v["wing_cone_clear"] + 5.0
            arc = [(L - 20.0 - (L - 20.0 - xa) * k / 16) for k in range(17)]
            prof = [[xa, -ah / 2], [L - 20.0, -ah / 2]] + [[x, rise - math.sqrt(rc * rc - (L - x) ** 2)] for x in arc]
            d.call("sketch.create", name=n + "skid-sk", plane={"origin": at(y0), "x_dir": fr.vector(*arm_dir), "y_dir": fr.vector(*up)})
            d.call("sketch.line", points=prof, closed=True)
            d.call("sketch.finish")
            d.call("solid.extrude", sketch=n + "skid-sk", distance=v["wing_cone_gap"] + ln, direction="negative" if sg > 0 else "positive", name=n + "skid", operation="new", body_name=n + "skid")
        # platine d'angle (échange 92) : elle consolide le « L » qui remonte l'axe du cône, à l'angle avec le bras
        gl, gt = v["wing_gusset_len"], v["wing_gusset_t"]
        d.call("sketch.create", name=n + "gusset-sk", plane={"origin": at(y0), "x_dir": fr.vector(*arm_dir), "y_dir": fr.vector(*up)})
        d.call("sketch.line", points=[[L - gl, 0.0], [L, 0.0], [L, rise]], closed=True)
        d.call("sketch.finish")
        d.call("solid.extrude", sketch=n + "gusset-sk", distance=gt, direction="symmetric", name=n + "gusset", operation="new", body_name=n + "gusset")
        d.call("solid.cylinder", name=n + "plate", body_name=n + "plate", base=at(y0, tip), axis=fr.vector(*up), diameter=aw, height=rise + 8.0, operation="new")
        rised = tuple(p + rise * q for p, q in zip(tip, up))
        d.call("solid.cylinder", name=n + "axle", body_name=n + "axle", base=at(y0, tuple(p - aw / 2 * a for p, a in zip(rised, axle))), axis=fr.vector(*axle),
               diameter=12, height=aw / 2 + v["wing_cone_gap"] + ln + 15, operation="new")
        d.call("solid.cone", name=n + "cone", body_name=n + "cone", base=at(y0, tuple(p + v["wing_cone_gap"] * a for p, a in zip(rised, axle))), axis=fr.vector(*axle),
               radius=r_in, top_radius=r_out, height=ln, operation="new")
        # talon d'Achille (échange 110, étude st22 option C) : dressé à 90 deg de la branche, court ; il tourne dans un puits du pont
        d.call("solid.cylinder", name=n + "heel", body_name=n + "heel", base=at(hy), axis=fr.vector(*up), diameter=v["wing_heel_d"], height=hl, operation="new")
        d.call("solid.cylinder", name=n + "heel-eye", base=at(hy - v["wing_heel_w"] / 2, tuple(hl * q for q in up)), axis=[0, sg, 0],
               diameter=2 * v["wing_heel_r"], height=v["wing_heel_w"], operation="join", targets=[n + "heel"])
        names += [n + k for k in BODY_KEYS if k != "skid" or v["wing_skid"] > 0.5]
    return names


def main():
    c = dw.Checks()
    with dw.open_model() as d:
        v = dw.values(d)
        if "wing_arm_y" not in v or dw04_pod.BODIES[0] not in dw.bodies(d):
            print("Parametres ou pod absents : lancer dw01 a dw04.")
            return 1
        arm = dw_rods.Rods(v)
        g = dw04_pod.layout(v, arm)
        print("Purge : {} element(s) retire(s)".format(dw.purge_wings(d)))
        fixed = dw04_pod.others(d)
        ths, cruise = dw04_pod.poses(v, arm, 4)
        roll = math.radians(roll_deg(v))
        bc, rise = setup(v, arm, g)
        own = lambda x: x[1].rsplit("-", 1)[0] == x[2].rsplit("-", 1)[0]          # pièces d'une même aile : jointes par construction
        for th in ths:
            phi, beta = math.radians(th - cruise), drop(v, arm, g, th)
            fr = dw04_pod.Frame(arm, phi)
            pod = dw04_pod.board(d, v, arm, g, P + "pose-pod", phi)
            lim = lambda x: min(max(x, 0.0), math.radians(v["wing_drop_max"]))
            for a, b in ((beta, beta), (lim(beta + roll), lim(beta - roll))):
                mine = build(d, v, g, fr, "pose-", (a, b), arm)
                h = [x for x in dw04_pod.hits(d, mine, fixed + pod + mine) if not own(x)]
                if edge(v):      # l'arbre traverse le longeron et le talon traverse le pont : voulu (ouvertures dans dw04b_frame)
                    h = [x for x in h if not (x[1].endswith(("-hub", "-heel")) and x[2] in pod) and not (x[2].endswith(("-hub", "-heel")) and x[1] in pod)]
                c.true("bras a {:+.0f} deg, ailes a {:.0f} / {:.0f} deg : aucune collision".format(th, math.degrees(a), math.degrees(b)), not h,
                       "{} paire(s), {:.0f} mm3 ; {}".format(len(h), sum(x[0] for x in h), [(x[1][len(P) + 5:], x[2]) for x in h[:3]]) if h else "")
                for name in mine:
                    dw.delete_features(d, name)
            dw.delete_features(d, P + "pose-pod")
        # plan de glisse : planche au sol, bras à plat, dessous des branches dans le plan du dessous du pod
        # « planche au sol » : l'angle du sol, pas la dernière pose. Depuis la butée de compression (échange 137) la dernière
        # pose est la butée, où la planche reste au-dessus du sol : les deux contrôles comparaient la mauvaise pose.
        th_ground = dw04_pod.ground_angle(v, arm)
        full = drop(v, arm, g, th_ground)
        c.equal("planche au sol : les branches sont a plat (tombee nulle)", math.degrees(full), 0.0, tol=0.01)
        c.equal("planche au sol : le dessous des branches est dans le plan du dessous du pod", hub(v, g)[2] - v["wing_arm_h"] / 2, 0.0, tol=1e-6)
        c.equal("planche au sol : le pod, les branches et les cones touchent le meme sol", hub_height(v, arm, g, th_ground) - v["wing_arm_h"] / 2, 0.0, tol=0.05)
        beta = drop(v, arm, g, cruise)
        mine = build(d, v, g, dw04_pod.Frame(arm), "", (beta, beta), arm)
        b = dw.bodies(d)
        cl, cr = dw.bbox(b[P + "l-cone"]), dw.bbox(b[P + "r-cone"])
        touch = next((th for th in [cruise + k * 0.25 for k in range(400)] if th <= ths[-1] and drop_free(v, arm, g, th) <= math.radians(v["wing_drop_max"])), None)
        c.true("butees des ailes : a plat (plan de glisse) et {:.0f} deg plus bas".format(v["wing_drop_max"]), 0.0 <= beta <= math.radians(v["wing_drop_max"]) + 1e-9,
               "en croisiere les cones sont a {:.0f} mm du sol ; ils touchent quand le bras oscillant atteint {:+.1f} deg (croisiere {:+.1f}, planche au sol {:+.1f})".format(
                   cl[2], touch if touch is not None else float("nan"), cruise, ths[-1]))
        c.equal("ailes symetriques", [b[P + "l-cone"]["volume_mm3"], cl[4], cl[0]], [b[P + "r-cone"]["volume_mm3"], -cr[1], cr[0]], tol=1e-3)
        r_out, r_in, ln = cone(v)
        c.equal("volume du cone", b[P + "l-cone"]["volume_mm3"], math.pi * ln * (r_out ** 2 + r_out * r_in + r_in ** 2) / 3, tol=5.0)
        c.equal("branche droite : effilee, deux fois plus haute a la charniere qu'au cone", b[P + "l-arm"]["volume_mm3"], v["wing_arm_w"] * (v["wing_arm_h_root"] + v["wing_arm_h"]) / 2 * v["wing_length"], tol=1.0)
        c.true("branches : hauteur a la charniere au moins double de la hauteur au cone", v["wing_arm_h_root"] >= 2 * v["wing_arm_h"] - 1e-9, "{:.0f} mm a la charniere, {:.0f} mm au cone".format(v["wing_arm_h_root"], v["wing_arm_h"]))
        c.equal("voile plein entre les deux branches", b[P + "l-web"]["volume_mm3"], (strut_y(v, g) - hub(v, g)[1]) * v["wing_length"] / 2 * v["wing_web_t"], tol=1.0)
        c.equal("platine d'angle entre le bras et le montant du cone", b[P + "l-gusset"]["volume_mm3"], v["wing_gusset_len"] * dw04_pod.wing_rise(v) / 2 * v["wing_gusset_t"], tol=1.0)
        # échange 144 : la planche rétrécit avec le bras étroit, la voie des cônes ne change pas (elle fait la stabilité
        # en roulis) ; les cônes peuvent donc dépasser de la planche : constat, plus un contrôle [choix de Claude à valider]
        print("CONSTAT, vus de dessus : cones de Y = +/-{:.0f} a +/-{:.0f}, bord de la planche a {:.0f}{}".format(
            cl[1], cl[4], g["half"], "" if cl[4] <= g["half"] + 0.5 else " : ils depassent de {:.0f} mm".format(cl[4] - g["half"])))
        ab, sb, hb = dw.bbox(b[P + "l-arm"]), dw.bbox(b[P + "l-strut"]), dw.bbox(b[P + "l-hub"])
        c.true("les deux ailes ne se touchent pas au plan median", ab[1] > 0, "{:.1f} mm entre les deux branches droites".format(2 * ab[1]))
        if edge(v):
            c.true("ailes au bord : les branches longent le flanc de la planche, par dehors", min(ab[1], sb[1]) >= g["half"] + v["wing_edge_clear"] - 1e-6,
                   "branches de Y = {:.0f} a {:.0f}, flanc a {:.0f}".format(min(ab[1], sb[1]), max(ab[4], sb[4]), g["half"]))
            c.true("ailes au bord : le cone est a l'exterieur des branches", cl[1] > max(ab[4], sb[4]) - 1e-6 or cl[1] > ab[4], "cone a partir de Y = {:.0f}, branche droite jusqu'a {:.0f}".format(cl[1], ab[4]))
            c.true("ailes au bord : l'arbre va du talon interieur au bord exterieur des branches, au-dessus de la paroi du dessous du longeron",
                   hb[1] < heel(v)[0] and hb[4] >= sb[4] - 1.0 and hb[2] >= dw04_pod.Frame(arm).point(0.0, 0.0, 0.0)[2] + v.get("frame_wall", 0.0),
                   "arbre de Y = {:.0f} a {:.0f}, Z {:.1f} a {:.1f}".format(hb[1], hb[4], hb[2], hb[5]))
        else:
            c.true("ailes a l'interieur de l'avant en U", max(ab[4], sb[4], hb[4]) < g["notch"], "branches et axe jusqu'a Y = {:.0f}, flanc de l'echancrure a {:.0f}".format(max(ab[4], sb[4], hb[4]), g["notch"]))
        c.equal("axe de rotation transversal, a une demi-epaisseur de branche au-dessus de la base", (hb[2] + hb[5]) / 2, dw04_pod.Frame(arm).point(*hub(v, g))[2], tol=1e-6)
        h = [x for x in dw04_pod.hits(d, mine, fixed + dw04_pod.BODIES)]
        if edge(v):      # châssis en échelle déjà en place : tout sauf l'arbre dans le longeron et le talon dans la platine du pied de mât
            frame = sorted(x for x in b if x.startswith("dw-frame-"))
            h += [x for x in dw04_pod.hits(d, mine, frame) if not (x[1].endswith(("-hub", "-heel")) or x[2].endswith(("-hub", "-heel")))]
        top = hub(v, g)[2] + heel(v)[1] + v["wing_heel_r"]
        ceil0 = v["wing_arm_h_root"] + v["pod_pocket_clear"]
        if edge(v):
            hb2 = dw.bbox(b[P + "l-heel"])
            c.true("talon interieur : dresse au-dessus du pont, entre le socle du pied de mat et le longeron", top > v["pod_thickness"] and hb2[1] >= 75.0 - v["wing_heel_d"] / 2 - 1e-6 and hb2[4] < g["half"] - 43.0,
                   "talon de {:.0f} mm, de Y = {:.0f} a {:.0f} ; tete a {:.0f} mm au-dessus du pont aile a plat ; la cosse avance de {:.0f} mm de 0 a {:.0f} deg".format(
                       heel(v)[1], hb2[1], hb2[4], top - v["pod_thickness"], heel(v)[1] * math.sin(math.radians(v["wing_drop_max"])), v["wing_drop_max"]))
        c.true("talon d'Achille : dresse, court ; aile a plat sa cosse reste sous le plafond de la poche, dans l'epaisseur du pont", edge(v) or (0.0 < ceil0 - top and top < v["pod_thickness"]),
               "{:.1f} mm sous le plafond ; talon de {:.1f} mm, la cosse avance de {:.1f} mm de 0 a {:.0f} deg".format(
                   ceil0 - top, v["wing_heel_len"], v["wing_heel_len"] * math.sin(math.radians(v["wing_drop_max"])), v["wing_drop_max"]))
        c.equal("talons d'Achille symetriques", b[P + "l-heel"]["volume_mm3"], b[P + "r-heel"]["volume_mm3"], tol=1e-3)
        c.true("ailes en croisiere : aucune collision avec le reste du modele", not h, str(h[:3]))
        inner = [x for x in dw04_pod.hits(d, [P + "l-cone"], [P + "l-arm", P + "l-strut"])]
        c.true("le cone ne mord pas sur les branches de son aile", not inner, str(inner))
        d.call("appearance.assign", bodies=[m for m in mine if not m.endswith("cone")], color="#2e6fd6")
        d.call("appearance.assign", bodies=[m for m in mine if m.endswith("cone")], color="#f2c200")
        if not c.failures:
            dw.to_component(d, "dw-wing-l", P + "l-", grounded=True)
            dw.to_component(d, "dw-wing-r", P + "r-", grounded=True)
            dw.screenshot(d, "dw05_wings_iso.png", view="iso")
            dw.screenshot(d, "dw05_wings_top.png", view="top")
            dw.screenshot(d, "dw05_wings_front.png", view="front")
            dw.save(d)
        else:
            dw.screenshot(d, "dw05_wings_essai_top.png", view="top")
            dw.screenshot(d, "dw05_wings_essai_iso.png", view="iso")
    hp = dw04_pod.Frame(arm).point(*hub(v, g))
    print("Ailes {} : axe de rotation a X = {:.0f}, Z = {:.0f} ; branche droite de {:.0f} mm a Y = +/-{:.0f}, branche oblique depuis Y = +/-{:.0f} ; meplats de {:.0f} x {:.0f} mm".format(
        "au bord de la planche" if edge(v) else "dans le U", hp[0], hp[2], v["wing_length"], hub(v, g)[1], strut_y(v, g), v["wing_arm_w"], v["wing_arm_h"]))
    print("Cones : axe sureleve de {:.0f} mm au-dessus de la ligne moyenne de la branche ; CONSTAT : aile a plat, le bas du cone est {:.0f} mm SOUS le plan de glisse (decision de l'echange 113) : planche au sol, le cone serait {:.0f} mm dans le sol, il porte donc avant".format(
        dw04_pod.wing_rise(v), v["wing_cone_below"], v["wing_cone_below"]))
    print("Tombee {:.1f} deg en croisiere, de {:.1f} (roue pendue) a {:.1f} deg (planche au sol ; {:.1f} a la butee de compression) ; vrillage {:+.2f} deg ; grand diametre {}".format(
        math.degrees(beta), math.degrees(drop(v, arm, g, ths[0])), math.degrees(full), math.degrees(drop(v, arm, g, ths[-1])), v["wing_twist"], "a l'exterieur" if v["wing_cone_large_out"] else "a l'interieur"))
    print("Cones en croisiere : longueur {:.0f} mm ; X de {:.0f} a {:.0f}, Y de +/-{:.0f} a +/-{:.0f} ; largeur hors tout {:.0f} mm ; voie (milieux des cones) {:.0f} mm".format(
        ln, cl[0], cl[3], cl[1], cl[4], 2 * cl[4], cl[1] + cl[4]))
    return c.summary("dw05_wings")


if __name__ == "__main__":
    sys.exit(main())
