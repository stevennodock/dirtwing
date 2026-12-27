# DirtWing / SolidCraft — BRAS OSCILLANT ÉTROIT, théorique : treillis sans lames ni cames, avec le talon 2.
# Usage : py -3.13 cad/solidcraft/dw03_slim_arm.py      (après dw01_parameters ; remplace dw03_swingarm quand swing_slim = 1)
#
# DÉCISION Steven 2026-12-26 (échange 142) : « le bras oscillant ne porte plus ni lames ni cames », il est
# redessiné « en treillis étroit avec le talon 2 ». Le ressort unique est dans le pied de mât (session pied de
# mât) ; le bras n'est plus qu'une structure : deux flancs (joncs carbone et platines alu), un tube de pivot, l'axe
# de roue, et le talon d'ancrage du brin de compression.
#
# CE QUE CE SCRIPT GARANTIT
# - le composant dw-swing, à la pose de croisière : dw-swing-side-l / -r (flancs effilés, larges de swing_slim_w, à
#   l'extérieur du plan swing_panel_inner_y), dw-swing-pivot (axe de pivot), dw-swing-axle (axe de roue), dw-swing-heel
#   (barre et axe du talon 2) ;
# - pivot et axe de roue aux mêmes points que le bras détaillé (dw_rods.Rods) : rien ne change pour la roue ;
# - le talon de 180 mm des études st55 et st56 (balancier 75 / 25, décision du 2026-12-27) : axe à heel2_len du pivot,
#   droit sous le pivot quand le bras est à heel2_th0 du pont, avec deux trous de réglage plus courts.
# - la RÉSERVE d'une motorisation éventuelle (décisions du 2026-12-27) : dw-swing-motor-plate-l / -r (platines percées,
#   côté pivot) et un volume translucide, dw-swing-res-chain (couloir de chaîne, jusqu'à la couronne de l'enveloppe de roue).
# ÉCARTS VOULUS : volumes théoriques, comme les ailes (dw05) ; le treillis détaillé reviendra à la propagation vers
# le modèle complet. L'ancien bras (enveloppe déduite de dw03_swingarm : lames, cames, talon coudé de 200 mm) est purgé.
# Les liaisons (dw07) et le garde-roue (dw10) s'accrochent à dw-swing : les rejouer après ce script.
import math
import sys

import dw_common as dw
import dw_rods

NAME, P = "dw-swing", "dw-swing-"
OVER = 40.0                       # le flanc dépasse le pivot et l'axe de roue de cette longueur (bossages) [H]
TRAVEL = (-15.7, 30.1)            # débattement du bras autour de la croisière : butée de détente, butée de compression (dw07_joints)
BODIES = [P + x for x in ("side-l", "side-r", "pivot", "axle", "heel")]


def frame(v, arm):
    """Pivot, direction pivot -> axe de roue et normale (vers le haut), dans le plan médian, en croisière."""
    az = v["wheel_axle_z"]
    pz = az + v["swing_axle_below_cruise"] + v["swing_pivot_above_base"]
    px = -math.sqrt(arm.L ** 2 - (pz - az) ** 2)
    e = (-px / arm.L, (az - pz) / arm.L)
    return (px, pz), e, (-e[1], e[0])


def heel_pin(v, arm):
    """Axe du talon 2 en croisière (x, z) : droit sous le pivot quand le bras est à heel2_th0, il y vient par l'arrière."""
    (px, pz), e, _ = frame(v, arm)
    cruise = math.degrees(math.atan2(e[1], e[0]))
    a = math.radians(270.0 + cruise - v["heel2_th0"])
    return px + v["heel2_len"] * math.cos(a), pz + v["heel2_len"] * math.sin(a), a


def main():
    c = dw.Checks()
    with dw.open_model() as d:
        v = dw.values(d)
        if v.get("swing_slim", 0) < 0.5:
            print("swing_slim = 0 : le bras est celui de dw03_swingarm. Rien n'est fait.")
            return 0
        arm = dw_rods.Rods(v)
        (px, pz), e, n = frame(v, arm)
        az, L = v["wheel_axle_z"], arm.L
        print("Purge : {} element(s) retire(s)".format(dw.purge_swing(d)))
        w, h0, h1, yi = v["swing_slim_w"], v["swing_slim_h_pivot"], v["swing_slim_h_axle"], v["swing_panel_inner_y"]
        prof = [[-OVER, -h0 / 2], [L + OVER, -h1 / 2], [L + OVER, h1 / 2], [-OVER, h0 / 2]]
        for side, sg in (("l", 1), ("r", -1)):
            d.call("sketch.create", name=P + "side-{}-sk".format(side), plane={"origin": [px, sg * (yi + w / 2), pz], "x_dir": [e[0], 0, e[1]], "y_dir": [n[0], 0, n[1]]})
            d.call("sketch.line", points=prof, closed=True)
            d.call("sketch.finish")
            d.call("solid.extrude", sketch=P + "side-{}-sk".format(side), distance=w, direction="symmetric", name=P + "side-" + side, operation="new", body_name=P + "side-" + side)
        out = yi + w
        d.call("solid.cylinder", name=P + "pivot", body_name=P + "pivot", base=[px, -out, pz], axis=[0, 1, 0], diameter=v["swing_pivot_d"], height=2 * out, operation="new")      # un axe, pas un tube : il traverse la chape centrale de la planche, alésée à swing_pivot_d + 2 (un tube de 36 mm la traversait de 64 cm3 au premier essai)
        d.call("solid.cylinder", name=P + "axle", body_name=P + "axle", base=[0.0, -out - 8.0, az], axis=[0, 1, 0], diameter=v["wheel_axle_d"], height=2 * out + 16.0, operation="new")
        hx, hz, a = heel_pin(v, arm)
        hl, hw, pin = v["heel2_len"], v["heel2_w"], v["heel2_pin_d"]
        d.call("sketch.create", name=P + "heel-sk", plane={"origin": [px, 0.0, pz], "x_dir": [math.cos(a), 0, math.sin(a)], "y_dir": [-math.sin(a), 0, math.cos(a)]})
        d.call("sketch.line", points=[[0, -hw * 0.7], [hl, -hw / 2], [hl, hw / 2], [0, hw * 0.7]], closed=True)
        d.call("sketch.finish")
        d.call("solid.extrude", sketch=P + "heel-sk", distance=hw, direction="symmetric", name=P + "heel-bar", operation="new", body_name=P + "heel")
        d.call("solid.cylinder", name=P + "heel-pin", base=[hx, -hw / 2 - 6.0, hz], axis=[0, 1, 0], diameter=pin, height=hw + 12.0, operation="join", targets=[P + "heel"])
        # RÉSERVE D'UNE MOTORISATION ÉLECTRIQUE ÉVENTUELLE (décisions de Steven, 2026-12-27, échanges 183 à 185) : « on
        # réserve des platines […] pour positionner un moteur électrique éventuel », « platines côté pivot », avec un
        # pignon et une chaîne fine éventuels vers une couronne de 52 dents ; « l'idée étant juste de réserver l'espace ».
        # Deux platines percées sur la face intérieure des flancs ; couloir de chaîne en volume translucide.
        s0, s1, mt = v["motor_bay_s0"], v["motor_bay_s1"], v["motor_plate_t"]
        hh = (h0 + (h1 - h0) * s1 / L) / 2 - 4.0
        reserve = []
        for side, sg in (("l", 1), ("r", -1)):
            n_ = P + "motor-plate-" + side
            d.call("sketch.create", name=n_ + "-sk", plane={"origin": [px, sg * (yi - mt / 2), pz], "x_dir": [e[0], 0, e[1]], "y_dir": [n[0], 0, n[1]]})
            d.call("sketch.line", points=[[s0, -hh], [s1, -hh], [s1, hh], [s0, hh]], closed=True)
            d.call("sketch.finish")
            d.call("solid.extrude", sketch=n_ + "-sk", distance=mt, direction="symmetric", name=n_, operation="new", body_name=n_)
            for i, (ss, hs_) in enumerate(((s0 + 15.0, -hh + 12.0), (s1 - 15.0, -hh + 12.0), (s1 - 15.0, hh - 12.0), (s0 + 15.0, hh - 12.0))):
                d.call("solid.cylinder", name="{}-hole-{}".format(n_, i), base=[px + e[0] * ss + n[0] * hs_, sg * (yi - mt - 1.0), pz + e[1] * ss + n[1] * hs_], axis=[0, sg, 0], diameter=8.5, height=mt + 2.0, operation="cut", targets=[n_])
            d.call("appearance.assign", bodies=[n_], color="#b8c0c8")
            reserve.append(n_)
        cy0, cy1 = v["motor_chain_y0"], v["motor_chain_y1"]
        r_spr = v["wheel_sprocket_teeth"] * v["wheel_chain_pitch"] / (2 * math.pi) + 8.0
        # Essai du 2026-12-27 : l'enveloppe de la roue (dw-wheel-env) contient déjà la couronne de 52 dents ; une couronne de
        # réserve ferait double emploi et le couloir doit s'arrêter devant elle.
        sm, se = (s0 + s1) / 2, L - r_spr - 6.0
        n_ = P + "res-chain"
        d.call("sketch.create", name=n_ + "-sk", plane={"origin": [px, -(cy0 + cy1) / 2, pz], "x_dir": [e[0], 0, e[1]], "y_dir": [n[0], 0, n[1]]})
        d.call("sketch.line", points=[[sm, -30.0], [se, -r_spr * 0.6], [se, r_spr * 0.6], [sm, 30.0]], closed=True)
        d.call("sketch.finish")
        d.call("solid.extrude", sketch=n_ + "-sk", distance=cy1 - cy0, direction="symmetric", name=n_, operation="new", body_name=n_)
        for x in (n_,):
            d.call("appearance.assign", bodies=[x], color="#f1c40f", opacity=0.25)
            reserve.append(x)
        for name, color in ((P + "side-l", "#3a3f47"), (P + "side-r", "#3a3f47"), (P + "pivot", "#9aa3ad"), (P + "axle", "#9aa3ad"), (P + "heel", "#c1121f")):
            d.call("appearance.assign", bodies=[name], color=color)

        b = dw.bodies(d)
        c.true("cinq corps : deux flancs, tube de pivot, axe de roue, talon", all(x in b for x in BODIES), str(sorted(x for x in b if x.startswith(P))))
        vol = (h0 + h1) / 2 * (L + 2 * OVER) * w
        c.equal("flanc : volume du trapeze extrude", b[P + "side-l"]["volume_mm3"], vol, tol=vol * 1e-6)
        c.equal("flancs symetriques", b[P + "side-l"]["volume_mm3"], b[P + "side-r"]["volume_mm3"], tol=1e-3)
        sb = dw.bbox(b[P + "side-l"])
        c.equal("flanc gauche : du plan interieur a sa largeur", [sb[1], sb[4]], [yi, yi + w], tol=1e-4)
        c.true("bras etroit : demi-largeur hors tout", out + 8.0 < 181.0 - 50.0, "{:.0f} mm, contre 181 mm pour le bras a lames et cames".format(out + 8.0))
        pb = dw.bbox(b[P + "pivot"])
        c.equal("tube de pivot : centre", [(pb[0] + pb[3]) / 2, (pb[2] + pb[5]) / 2], [px, pz], tol=1e-4)
        c.equal("pivot : distance a l'axe de roue", math.hypot(px, pz - az), v["swing_length"], tol=1e-6)
        ab = dw.bbox(b[P + "axle"])
        c.equal("axe de roue : centre", [(ab[0] + ab[3]) / 2, (ab[2] + ab[5]) / 2], [0.0, az], tol=1e-4)
        c.true("jeu lateral moyeu / flanc >= 5", yi - v["wheel_hub_w"] / 2 >= 5, "{:.1f} mm".format(yi - v["wheel_hub_w"] / 2))
        c.equal("talon 2 : du pivot a l'axe du brin", math.hypot(hx - px, hz - pz), hl, tol=1e-6)
        # Balancier 75 / 25 (décisions du 2026-12-27, échanges 205 à 216, études st55 et st56) : le brin de la roue ne reçoit
        # que rig_share de la tension ; le talon passe à 180 mm et vise le point de guidage de queue (rig_tail_*).
        cruise = math.degrees(math.atan2(e[1], e[0]))
        sx, sz = -v["rig_tail_back"], -v["rig_tail_below"]

        def lever(th, length=hl):
            q = math.radians(270.0 + th - v["heel2_th0"])
            qx, qz = length * math.cos(q), length * math.sin(q)
            return (qz * (sx - qx) - qx * (sz - qz)) / math.hypot(sx - qx, sz - qz), qz

        ths = (cruise + TRAVEL[0], cruise, cruise + TRAVEL[1])
        lv = [lever(th)[0] for th in ths]
        c.true("talon : bras de levier du brin de la roue en detente / croisiere / butee (etude st55 : 81 / 156 / 179 mm)",
               all(abs(x - y) < 3.0 for x, y in zip(lv, (81.0, 156.0, 179.0))), "{:.0f} / {:.0f} / {:.0f} mm".format(*lv))
        push = [v["rig_share"] * x / y for x, y in zip(lv, (64.0, 114.0, 135.0))]
        c.true("talon : avec {:.0f} % de la tension, la poussee a la roue reste celle du talon de 135 mm (a 10 % pres)".format(100 * v["rig_share"]),
               all(0.90 < x < 1.10 for x in push), "{:.0f} / {:.0f} / {:.0f} %".format(*[100 * x for x in push]))
        ground = min(az - L * math.sin(math.radians(cruise + TRAVEL[0] + (TRAVEL[1] - TRAVEL[0]) * k / 40)) + lever(cruise + TRAVEL[0] + (TRAVEL[1] - TRAVEL[0]) * k / 40)[1] - pin / 2 for k in range(41))
        c.true("talon : l'axe du brin reste a 40 mm du sol au moins sur tout le debattement", ground >= 40.0, "{:.0f} mm au plus pres".format(ground))
        # trous de réglage (échange 207) : deux positions plus courtes de l'axe du brin
        holes = [hl - k * v["rig_hole_pitch"] for k in (1, 2)]
        for k, r in enumerate(holes):
            d.call("solid.cylinder", name=P + "heel-hole-{}".format(k), base=[px + r * math.cos(a), -hw / 2 - 1.0, pz + r * math.sin(a)], axis=[0, 1, 0], diameter=pin, height=hw + 2.0, operation="cut", targets=[P + "heel"])
        c.true("talon : trous de reglage de l'axe du brin", len(holes) == 2 and holes[-1] > hl / 2,
               "axe a {:.0f} mm, trous a {} mm : levier en croisiere {}".format(hl, " et ".join("{:.0f}".format(x) for x in holes), " et ".join("{:.0f} mm".format(lever(cruise, x)[0]) for x in holes)))
        b = dw.bodies(d)
        mp = dw.bbox(b[P + "motor-plate-l"])
        c.true("reserve moteur : deux platines percees, sur la face interieure des flancs, cote pivot", all(x in b for x in reserve) and abs(mp[4] - yi) < 1e-3 and abs(mp[4] - mp[1] - mt) < 1e-3,
               "de {:.0f} a {:.0f} mm du pivot, {:.0f} mm de haut, {:.0f} mm libres entre les deux".format(s0, s1, 2 * hh, 2 * (yi - mt)))
        c.true("reserve moteur : la baie reste derriere le pneu, le couloir de chaine tient entre le pneu et le flanc droit",
               s1 + 10.0 < L - v["wheel_tire_d"] / 2 and v["wheel_tire_w"] / 2 < cy0 and cy1 <= yi + 1e-9 and cy0 < v["wheel_sprocket_y"] < cy1,
               "pneu a {:.0f} mm du pivot ; couloir de Y -{:.0f} a -{:.0f}, pneu jusqu'a -{:.0f}, couronne de {:.0f} mm (dans l'enveloppe de la roue) a Y -{:.0f}".format(L - v["wheel_tire_d"] / 2, cy0, cy1, v["wheel_tire_w"] / 2, 2 * r_spr, v["wheel_sprocket_y"]))
        c.true("le talon tient dans la fente de la langue", hw + 12.0 < v["pod_heel_slot_w"], "axe du brin long de {:.0f} mm, fente de {:.0f} mm".format(hw + 12.0, v["pod_heel_slot_w"]))
        dw.to_component(d, NAME, P, grounded=False)
        if not c.failures:
            dw.save(d)
            dw.screenshot(d, "dw03_slim_arm.png", view="iso")
    print("Bras etroit : flancs de {:.0f} mm, de {:.0f} a {:.0f} mm de l'axe ; talon 2 de {:.0f} mm [hypotheses de section a valider]".format(w, yi, yi + w, hl))
    return c.summary("dw03_slim_arm")


if __name__ == "__main__":
    sys.exit(main())
