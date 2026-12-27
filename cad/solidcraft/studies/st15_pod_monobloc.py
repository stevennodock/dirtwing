# FIGÉE le 2026-12-23 (échange 64) : ébauche d'avant les scripts dw04 à dw07 du pod monobloc ; elle lit des paramètres retirés depuis et ne se rejoue plus telle quelle.
# DirtWing — étude st15 : première ébauche du pod MONOBLOC et du pied de mât en fourche.
# Usage : py -3.13 cad/solidcraft/studies/st15_pod_monobloc.py
#
# Cahier de Steven (2026-12-23, échange 60) :
# - pod monobloc en formes libres (splines, NURBS), beaucoup plus court sur l'avant ;
# - il remonte de 20 à 30 cm autour du passage de roue (hiloire) pour le protéger, et offre un rebord
#   pour le passage des pieds aux changements de bord ;
# - rebord plus prononcé à l'avant, pour caler le pied avant ;
# - à l'arrière (échanges 61 et 62) : ni plateau ni montants hauts ; la coque rejoint l'axe arrière du
#   bras oscillant par deux CHAPES basses, visibles, et la MEMBRANE en accordéon seule recouvre
#   l'arrière du bras, de l'arrière du pod au haut de l'hiloire ; le pied arrière se cale dessus. La membrane est figurée par un solide transparent : SolidCraft
#   ne simule pas de corps souple ; son volume commun avec le bras dit où le bras la soulève ;
# - le pied de mât est une FOURCHE à cheval sur l'ouverture de la roue, articulée sur un seul axe
#   transversal AU NIVEAU DU PONT (échange 61) : il oscille d'avant en arrière comme un manche à balai ;
# - ailes (échange 61) : axe transversal avancé devant le passage de roue, sur le pod ; cônes gardés
#   au même endroit qu'avec l'axe arrière (option B de st14).
# Toutes les cotes ci-dessous sont des HYPOTHÈSES de départ, à corriger par Steven.
# L'étude construit l'ébauche en mémoire (pod, ailes et pied de mât du modèle retirés en mémoire),
# relève les collisions avec le bras et la roue sur tout le débattement, et N'ENREGISTRE RIEN.
# Écrit model/st15_pod_<iso|right|top|front>.png et model/st15_pod_<pendue|sol>.png.

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import dw04_pod                                      # noqa: E402
import dw05_wings as wg                              # noqa: E402
import st14_wing_axis_forward as st14                # noqa: E402
import dw_common as dw                               # noqa: E402
import dw_rods                                       # noqa: E402

P = "st15-"
FRONT_AHEAD = 370.0                  # [H] nez du pod devant le bout du passage de roue
NOSE_LEN = 300.0                     # [H] longueur de l'arrondi du nez
HUMP_H = 250.0                       # [H] hauteur de l'hiloire au-dessus du pont (cahier : 20 à 30 cm)
HUMP_REAR, HUMP_FRONT = 150.0, 50.0  # [H] l'hiloire commence à HUMP_REAR du pivot et finit HUMP_FRONT devant le passage de roue
HUMP_HALF = 190.0                    # [H] demi-largeur extérieure de l'hiloire (flancs droits : les jambes de la fourche passent dehors)
RIM_H, RIM_LEN = 70.0, 70.0          # [H] rebord avant : hauteur, longueur
LUG_R, POST_T = 45.0, 30.0           # [H] chapes de l'axe arrière : rayon autour de l'axe de pivot, épaisseur
MEMBRANE_FRONT = 100.0               # [H] la membrane rejoint le haut de l'hiloire à cette distance derrière son début
MEMBRANE_T = 8.0                     # [H] épaisseur figurée de la membrane
HINGE_UP = 20.0                      # [H] axe de la fourche au-dessus du pont
FORK_RISE = 660.0                    # [H] de l'axe d'articulation à la traverse de la fourche
FORK_Y = 208.0                       # [H] jambes de la fourche : distance au plan médian
WING_AHEAD = 40.0                    # [H] axe des ailes devant le bout du passage de roue
FORK_D, MAST_SWING = 30.0, 20.0      # [H] diamètre des jambes ; débattement du pied de mât (deg)


def superellipse(uc, a, b, n, count=72):
    out = []
    for k in range(count):
        t = 2 * math.pi * k / count
        c, s = math.cos(t), math.sin(t)
        out.append((uc + a * math.copysign(abs(c) ** (2 / n), c), b * math.copysign(abs(s) ** (2 / n), s)))
    return out


def deck_outline(g, u_f):
    """Contour du pont : arrière droit aux coins arrondis, flancs droits, nez en super-ellipse."""
    half, u_r, r, u_s = g["half"], g["rear"], 40.0, u_f - NOSE_LEN
    pts = [(u_r + r - r * math.sin(a), half - r + r * math.cos(a)) for a in [math.radians(x) for x in (90, 67.5, 45, 22.5, 0)]][::-1]
    n = int((u_s - (u_r + r)) / 60)
    pts += [(u_r + r + (u_s - u_r - r) * k / n, half) for k in range(1, n)]
    pts += [(u_s + NOSE_LEN * math.cos(t) ** (2 / 3.0), half * math.sin(t) ** (2 / 3.0)) for t in [math.radians(90 - 6 * k) for k in range(0, 15)]]
    left = pts + [(u_f, 0.0)]
    right = [(u, -y) for u, y in reversed(pts)]
    rear = [(u_r, half - r - (2 * (half - r)) * k / 7) for k in range(1, 7)]
    return left + right + rear[::-1]


def cotes(v, arm, g, cruise):
    u_f = g["u_wheel"] + FRONT_AHEAD
    h0, h1 = HUMP_REAR, g["u_wheel"] + HUMP_FRONT
    u_m = arm.L * math.cos(math.radians(cruise))                           # à l'aplomb de l'axe de roue en croisière
    hw_m = g["hw_p"] + (g["hw_a"] - g["hw_p"]) * u_m / g["u_arm"]          # demi-largeur de l'ouverture à cet endroit
    return {"u_f": u_f, "h0": h0, "h1": h1, "uc": (h0 + h1) / 2, "a": (h1 - h0) / 2, "u_m": u_m, "hw_m": hw_m,
            "b_top": HUMP_HALF, "fork_y": FORK_Y, "w_h": v["pod_thickness"] + HINGE_UP}


def lug_line(arm, u):
    """Dessus (au-dessus de la base) des chapes qui prennent l'axe de pivot."""
    return arm.a["pivot_above_base"] + math.sqrt(max(0.0, LUG_R ** 2 - u * u))


def membrane_line(v, g, k, u):
    """Membrane tendue, bras absent : une droite de l'arrière du pod au haut de l'hiloire."""
    u0, w0, u1, w1 = g["rear"], v["pod_thickness"] + 40.0, k["h0"] + MEMBRANE_FRONT, v["pod_thickness"] + HUMP_H
    return w0 + (w1 - w0) * (u - u0) / (u1 - u0)


def _side(d, fr, name, y, polys):
    """Esquisse dans un plan longitudinal : coordonnées (u, w) ; l'extrusion positive part vers -Y."""
    d.call("sketch.create", name=name, plane={"origin": fr.point(0.0, y, 0.0), "x_dir": fr.fwd, "y_dir": fr.up})
    for pts in polys:
        d.call("sketch.line", points=[list(p) for p in pts], closed=True)
    d.call("sketch.finish")


def _plan(d, fr, name, w, loops=(), polys=()):
    d.call("sketch.create", name=name, plane={"origin": fr.point(0.0, 0.0, w), "x_dir": fr.fwd, "y_dir": [0.0, 1.0, 0.0]})
    for pts in loops:
        d.call("sketch.spline.fit_point", points=[list(p) for p in pts], periodic=True)
    for pts in polys:
        d.call("sketch.line", points=[list(p) for p in pts], closed=True)
    d.call("sketch.finish")


def pod(d, v, arm, g, k, fr, tag):
    n, T, half = P + tag, v["pod_thickness"], g["half"]
    out = deck_outline(g, k["u_f"])
    _plan(d, fr, n + "deck-sk", 0.0, loops=[out])
    d.call("solid.extrude", sketch=n + "deck-sk", distance=T, direction="positive", name=n + "deck", operation="new", body_name=n + "deck")
    # hiloire : lissage entre une section large au niveau du pont et une section plus étroite en haut
    _plan(d, fr, n + "hump-s0", T - 1.0, loops=[superellipse(k["uc"], k["a"], k["b_top"], 4)])
    _plan(d, fr, n + "hump-s1", T + HUMP_H * 0.6, loops=[superellipse(k["uc"], k["a"] - 20.0, k["b_top"], 4)])
    _plan(d, fr, n + "hump-s2", T + HUMP_H, loops=[superellipse(k["uc"], k["a"] - 45.0, k["b_top"] - 6.0, 4)])
    d.call("solid.loft", sections=[{"sketch": n + "hump-s{}".format(i)} for i in range(3)], operation="new", name=n + "hump", body_name=n + "hump")
    # ouverture du bras et de la roue, à travers le pont et l'hiloire
    u0 = g["rear"] - 300.0
    hw0 = g["hw_p"] + (g["hw_a"] - g["hw_p"]) * u0 / g["u_arm"]
    hole = [(u0, hw0), (g["u_arm"], g["hw_a"]), (g["u_arm"], g["slot"]), (g["u_wheel"], g["slot"]),
            (g["u_wheel"], -g["slot"]), (g["u_arm"], -g["slot"]), (g["u_arm"], -g["hw_a"]), (u0, -hw0)]
    _plan(d, fr, n + "hole-sk", -30.0, polys=[hole])
    d.call("solid.extrude", sketch=n + "hole-sk", distance=T + HUMP_H + 80.0, direction="positive", name=n + "hole", operation="cut", targets=[n + "deck", n + "hump"])
    # rebord avant : le bout du nez, relevé
    nose = [p for p in out if p[0] >= k["u_f"] - RIM_LEN]
    _plan(d, fr, n + "rim-sk", T - 1.0, polys=[nose])
    d.call("solid.extrude", sketch=n + "rim-sk", distance=RIM_H + 1.0, direction="positive", name=n + "rim", operation="new", body_name=n + "rim")
    # chapes basses : la coque prend l'axe arrière du bras oscillant, de chaque côté
    us = [-LUG_R + 2 * LUG_R * i / 16 for i in range(17)]
    prof = [(us[0], T - 1.0)] + [(u, lug_line(arm, u)) for u in us] + [(us[-1], T - 1.0)]
    for side, y in (("l", half), ("r", -half + POST_T)):
        _side(d, fr, n + "post-" + side + "-sk", y, [prof])
        d.call("solid.extrude", sketch=n + "post-" + side + "-sk", distance=POST_T, direction="positive", name=n + "post-" + side, operation="new", body_name=n + "post-" + side)
    # membrane (figurée, tendue) : une nappe de l'arrière du pod au haut de l'hiloire
    um = [g["rear"], k["h0"] + MEMBRANE_FRONT]
    skin = [(u, membrane_line(v, g, k, u)) for u in um] + [(u, membrane_line(v, g, k, u) + MEMBRANE_T) for u in reversed(um)]
    _side(d, fr, n + "membrane-sk", half, [skin])
    d.call("solid.extrude", sketch=n + "membrane-sk", distance=2 * half, direction="positive", name=n + "membrane", operation="new", body_name=n + "membrane")
    return [n + x for x in ("deck", "hump", "rim", "post-l", "post-r")], n + "membrane"


def fork(d, v, k, fr, tag, tilt):
    """Pied de mât en fourche ; tilt (rad) > 0 : le sommet part vers l'ARRIÈRE."""
    n, y, u0, w0 = P + tag + "mast-", k["fork_y"], k["u_m"], k["w_h"]
    ax = (-math.sin(tilt), 0.0, math.cos(tilt))
    at = lambda r, yy=0.0: fr.point(u0 + r * ax[0], yy, w0 + r * ax[2])
    names = []
    for side, sg in (("l", 1), ("r", -1)):
        d.call("solid.cylinder", name=n + side + "-pin", body_name=n + side + "-pin", base=at(0.0, sg * (y - 22.0)), axis=[0, sg, 0], diameter=20, height=37, operation="new")
        d.call("solid.cylinder", name=n + side + "-leg", body_name=n + side + "-leg", base=at(0.0, sg * y), axis=fr.vector(*ax), diameter=FORK_D, height=FORK_RISE, operation="new")
        names += [n + side + "-pin", n + side + "-leg"]
    d.call("solid.cylinder", name=n + "crown", body_name=n + "crown", base=at(FORK_RISE, -y - FORK_D / 2), axis=[0, 1, 0], diameter=FORK_D + 10, height=2 * y + FORK_D, operation="new")
    d.call("solid.cylinder", name=n + "tube", body_name=n + "tube", base=at(FORK_RISE), axis=fr.vector(*ax), diameter=v["mast_tube_d"], height=v["mast_height"] - FORK_RISE, operation="new")
    d.call("solid.sphere", name=n + "harness", body_name=n + "harness", center=at(v["mast_height"]), diameter=v["mast_tube_d"] + 20, operation="new")
    return names + [n + x for x in ("crown", "tube", "harness")]


def main():
    with dw.open_model() as d:
        v = dw.values(d)
        arm = dw_rods.Rods(v)
        g = dw04_pod.layout(v, arm)
        ths, cruise = dw04_pod.poses(v, arm, 4)
        k = cotes(v, arm, g, cruise)
        tip_a = v["wing_pivot_u"] + wg.geometry(v, 1, wg.cruise_drop(v, arm, g), 0.0)[2][0]
        vw = dict(v, wing_pivot_u=g["u_wheel"] + WING_AHEAD)
        vw["wing_length"] = st14.length_for(vw, arm, g, tip_a)
        roll = math.radians(min(25.0, 10.0 * 1600.0 / vw["wing_length"]))
        dw.purge_mast(d), dw.purge_wings(d), dw.purge_pod(d)
        fixed = dw04_pod.others(d)
        swing, rows, lifts = math.radians(MAST_SWING), [], []
        own = lambda x: x[1].rsplit("-", 1)[0] == x[2].rsplit("-", 1)[0]
        pin = lambda x: "-pin" in x[1] + x[2] and ("hump" in x[1] + x[2] or "deck" in x[1] + x[2])      # axe pris dans la coque : voulu

        def scene(th, tilt, shot=None):
            fr = dw04_pod.Frame(arm, math.radians(th - cruise))
            mine, skin = pod(d, v, arm, g, k, fr, "pose-")
            beta = wg.drop(vw, arm, g, th)
            wings = wg.build(d, vw, g, fr, "st15-", (beta, beta), arm)
            m = fork(d, v, k, fr, "pose-", tilt)
            if shot:
                d.call("appearance.assign", bodies=mine, color="#d9d2c0", opacity=0.85)
                d.call("appearance.assign", bodies=[skin], color="#30a0c0", opacity=0.35)
                d.call("appearance.assign", bodies=m, color="#b03a2e")
                d.call("appearance.assign", bodies=[w for w in wings if not w.endswith("cone")], color="#2e6fd6")
                d.call("appearance.assign", bodies=[w for w in wings if w.endswith("cone")], color="#f2c200")
                for name, view in shot:
                    dw.screenshot(d, name, view=view)
            return fr, mine, skin, wings, m, beta

        def clear(*lists):
            for names in lists:
                for name in names:
                    dw.delete_features(d, name)
            dw.delete_features(d, P + "pose-")

        for th in ths:
            fr, mine, skin, wings, m, beta = scene(th, 0.0)
            rows.append(("pod", th, dw04_pod.hits(d, mine, fixed)))
            hm = dw04_pod.hits(d, [skin], fixed)
            lifts.append((th, sum(x[0] for x in hm), sorted({(x[2] if x[1] == skin else x[1]).rsplit("-", 1)[0] for x in hm})[:6]))
            rows.append(("ailes au sol ({:.0f} deg)".format(math.degrees(beta)), th, [x for x in dw04_pod.hits(d, wings, fixed + mine + wings) if not own(x)]))
            rows.append(("pied de mât à +0 deg", th, [x for x in dw04_pod.hits(d, m, fixed + mine + wings) if not pin(x)]))
            for name in m + wings:
                dw.delete_features(d, name)
            for tilt in (-swing, swing):
                m = fork(d, v, k, fr, "pose-", tilt)
                rows.append(("pied de mât à {:+.0f} deg".format(math.degrees(tilt)), th, [x for x in dw04_pod.hits(d, m, fixed + mine) if not pin(x)]))
                for name in m:
                    dw.delete_features(d, name)
            wings = wg.build(d, vw, g, fr, "st15-", (min(beta + roll, 1.5), beta - roll), arm)
            rows.append(("ailes en roulis ({:.0f} / {:.0f} deg)".format(math.degrees(beta + roll), math.degrees(beta - roll)), th,
                         [x for x in dw04_pod.hits(d, wings, fixed + mine + wings) if not own(x)]))
            clear(wings)
        for th, tag in ((ths[0], "pendue"), (ths[-1], "sol")):
            _, mine, skin, wings, m, _ = scene(th, 0.0, [("st15_pod_{}.png".format(tag), "right")])
            clear(wings, m)
        fr, mine, skin, wings, m, beta = scene(cruise, 0.0, [("st15_pod_{}.png".format(x), x) for x in ("iso", "right", "top", "front")])
        b = dw.bodies(d)
        bb = dw.bbox(b[P + "pose-deck"])
        vol = sum(b[x]["volume_mm3"] for x in mine) / 1e6
        cone = dw.bbox(b["dw-wing-st15-l-cone"])
    px, T = arm.pivot()[0], v["pod_thickness"]
    print("Pod : X de {:.0f} à {:.0f} (pont de {:.0f} mm de long), largeur {:.0f} ; base à Z = {:.0f} en croisière ; volume plein {:.1f} litres".format(
        bb[0], bb[3], bb[3] - bb[0], bb[4] - bb[1], bb[2], vol))
    print("Hiloire : de X = {:.0f} à {:.0f}, {:.0f} mm au-dessus du pont, large de {:.0f} ; rebord de {:.0f} mm au droit de l'axe de roue, de {:.0f} mm de part et d'autre du pneu".format(
        px + k["h0"], px + k["h1"], HUMP_H, 2 * k["b_top"], k["b_top"] - k["hw_m"], k["b_top"] - g["slot"]))
    print("Arrière : chapes de rayon {:.0f} autour de l'axe de pivot (dessus à {:.0f} mm au-dessus du pont) ; membrane de X = {:.0f} à {:.0f}, de {:.0f} à {:.0f} mm au-dessus du pont ; pied avant : {:.0f} mm entre hiloire et rebord".format(
        LUG_R, arm.a["pivot_above_base"] + LUG_R - T, px + g["rear"], px + k["h0"] + MEMBRANE_FRONT, 40.0, HUMP_H, k["u_f"] - RIM_LEN - k["h1"]))
    print("Talon coudé (bout du talon, cosse comprise) par rapport au pod :")
    for th in ths[:1] + [cruise] + ths[-1:]:
        e = math.radians(ths[-1] - th)          # le talon est horizontal planche au sol (swing_heel_rise = inclinaison du bras à cette pose)
        hu, hw = -v["swing_heel_len"] * math.cos(e), arm.a["pivot_above_base"] + v["swing_heel_len"] * math.sin(e) + v["swing_heel_r"]
        print("  bras à {:+.0f} deg : {:.0f} mm derrière le bord arrière du pod, {:.0f} mm au-dessus du pont".format(th, g["rear"] - hu + v["swing_heel_r"], hw - T))
    print("Pied de mât en fourche : axe à X = {:.0f}, {:.0f} mm au-dessus du pont ; jambes à Y = +/-{:.0f}, traverse {:.0f} mm plus haut ; harnais à Z = {:.0f} en croisière".format(
        px + k["u_m"], HINGE_UP, k["fork_y"], FORK_RISE, bb[2] + k["w_h"] + v["mast_height"]))
    print("Ailes : axe à X = {:.0f}, bras de {:.0f} mm, tombée {:.0f} deg en croisière ; cônes de X = {:.0f} à {:.0f}, largeur hors tout {:.0f} mm".format(
        px + vw["wing_pivot_u"], vw["wing_length"], math.degrees(beta), cone[0], cone[3], 2 * cone[4]))
    print("\nCollisions, pose par pose :")
    bad = 0
    for what, th, h in rows:
        bad += bool(h)
        print("  {} bras à {:+.0f} deg, {} : {}".format("OK    " if not h else "TOUCHE", th, what,
              "aucune" if not h else "{} paire(s), {:.0f} mm3 ; {}".format(len(h), sum(x[0] for x in h), [(x[1].replace(P + "pose-", ""), x[2].replace(P + "pose-", "")) for x in h[:3]])))
    print("\nMembrane tendue (souple : ce n'est pas une collision, c'est ce qui la soulève) :")
    for th, vol_m, who in lifts:
        print("  bras à {:+.0f} deg : {}".format(th, "rien ne la touche" if vol_m < 1 else "{:.0f} cm3 communs avec {}".format(vol_m / 1000, who)))
    print("\nst15_pod_monobloc : {} relevé(s), {} en collision".format(len(rows), bad))
    return 0


if __name__ == "__main__":
    sys.exit(main())
