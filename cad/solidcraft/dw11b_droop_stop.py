# DirtWing / SolidCraft — BUTÉE DE DÉTENTE du bras oscillant : deux liens non élastiques et deux tampons couchés dans la planche.
# Usage : py -3.13 cad/solidcraft/dw11b_droop_stop.py      (après dw11_foot_supports, avant dw12_assembly)
#
# DÉCISIONS Steven 2026-12-27 (échanges 161 à 170 du journal) :
# - un seul câble au centre du fût, pas de circuit de rappel : la précontrainte existante de la patte (39 % de la course
#   des lames siège vide, relevé de Skippy) garde le brin tendu et ramène le bras ; elle est tenue par une butée de détente ;
# - la butée amortit « comme un gros caoutchouc bien dimensionné » : deux liens de débattement NON élastiques, un par
#   flanc du bras, chacun en série avec un tampon LONG qui travaille en compression ;
# - rien sur le pont dans la zone du pied arrière : les tampons sont COUCHÉS dans l'épaisseur des bandes pleines.
# Études : st41 (options et efforts), st42 (tampons sur le pont, écartés : ils barrent le pied arrière), st43 (logement).
#
# PRINCIPE. Le lien (cordage Dyneema [choix de Claude]) part d'un œil sur le flanc du bras, entre dans la bande pleine par
# une lumière du dessous, passe sur un axe de renvoi et file vers l'avant dans un tube noyé dans la bande. Il traverse une
# cloison, puis le tampon, et se termine par une rondelle. Quand le bras arrive en détente le lien se tend et la rondelle
# écrase le tampon contre la cloison. Partout ailleurs le lien est mou. Si le tampon s'abîme, lien et rondelle retiennent.
#
# CE QU'IL GARANTIT
# - fonctions dw-droopcut-* : l'alésage du tube et la lumière, enlevés dans dw-pod-shell, de chaque côté ;
# - composant dw-droop, fixe : tube, cloison, tampon, rondelle et axe de renvoi de chaque côté, entièrement dans
#   l'épaisseur de la bande (rien au-dessus du pont, rien sous la planche, rien au-delà du flanc) ;
# - composant dw-droop-arm, solidaire du bras : les deux œils d'attache, dans le jeu entre flanc et bord de l'ouverture ;
# - le lien n'est tendu qu'en détente : la distance œil - axe de renvoi est maximale à la butée de détente seulement ;
# - aucun contact avec le bras, la roue, le garde-roue et la planche sur tout le débattement.
# CE QU'IL NE GARANTIT PAS : la tenue. Efforts d'ordre de grandeur imprimés en fin de script (couples de la loi « talon 2 »
#   de Skippy, sans frottement ; choc pour 85 J [H]). Le lien souple lui-même n'est pas dessiné : sa longueur est calculée.
# Formes théoriques, cotes en paramètres (dw01) ; à rejouer après tout changement de la planche ou du bras.
import math
import sys

import dw_common as dw
import dw04_pod
import dw_rods

P = "dw-droop-"
CUT = "dw-droopcut-"
NAME, ARM_NAME, J = "dw-droop", "dw-droop-arm", "dw-j-droop-arm"
TORQUE = (("siege vide", 180.0), ("croisiere", 200.0), ("siege au fond", 300.0))    # N.m à tenir en détente (échange 164)
ENERGY, PEAK, CRUSH = 85.0, 2.2, 0.60                                               # J, pointe / moyenne, écrasement [H]


def purge(d):
    n = (1 if dw.delete_joint(d, J) else 0) + (1 if dw.delete_component(d, ARM_NAME) else 0) + (1 if dw.delete_component(d, NAME) else 0)
    return n + dw.delete_features(d, P) + dw.delete_features(d, CUT)


def main():
    c = dw.Checks()
    with dw.open_model() as d:
        v = dw.values(d)
        arm = dw_rods.Rods(v)
        g = dw04_pod.layout(v, arm)
        print("Purge : {} element(s) retire(s)".format(purge(d)))
        jl = dw.joints(d)["by_name"]
        b = dw.bodies(d)
        if "dw-guard-shell" not in b or "dw-j-pivot" not in jl:
            print("Liaisons ou garde-roue absents : rejouer dw07_joints puis dw10_wheel_guard d'abord.")
            return 1
        d.call("joint.drive", joint="dw-j-pivot", value=0.0, quiet=True)
        b = dw.bodies(d)
        base = v["wheel_axle_z"] + v["swing_axle_below_cruise"]
        deck, half, inner = base + v["pod_thickness"], v["pod_width"] / 2, g["hw_p"]
        pv, ax = dw.bbox(b["dw-swing-pivot"]), dw.bbox(b["dw-swing-axle"])
        px, pz = (pv[0] + pv[3]) / 2, (pv[2] + pv[5]) / 2                 # pivot du bras
        wx, wz = (ax[0] + ax[3]) / 2, (ax[2] + ax[5]) / 2                 # axe de roue en croisière
        length = math.hypot(wx - px, wz - pz)
        cruise = math.degrees(math.atan2(wz - pz, wx - px))               # angle du bras par rapport au pont
        lim = jl["dw-j-pivot"]["values"][0]["limits"]
        r, ahead = v["droop_arm_r"], v["droop_anchor_ahead"]
        td, tw, bd, bl, pd, ld = v["droop_tube_d"], v["droop_tube_wall"], v["droop_buf_d"], v["droop_buf_len"], v["droop_pin_d"], v["droop_link_d"]
        frame = "dw-frame-tail" in b                                      # châssis en échelle (dw04b_frame) : le longeron est creux
        ya = (inner + half) / 2
        # planche pleine : tube au milieu de l'épaisseur ; longeron creux : tube posé au fond, sous les entretoises des vis de nageoires
        # Châssis creux : le tube est collé sous la paroi du HAUT du longeron (échange 187), pour laisser le bas au brin du
        # câble, qui monte de 483,5 à l'avant à 504 en queue le long de la paroi intérieure (étude st46).
        za = deck - v["frame_wall"] - td / 2 - 0.5 if frame else (base + deck) / 2
        xp = px + ahead                                                   # axe de renvoi
        x_wall, x_buf, x_wash = xp + 20.0, xp + 24.0, xp + 24.0 + bl      # cloison, tampon, rondelle (au repos)
        x0, x1 = xp - td / 2, x_wash + 4.0 + 12.0                         # tube
        flank_out = dw.bbox(b["dw-swing-side-l"])[4]
        host = "dw-frame-rail-l" if frame else "dw-pod-shell"            # corps percé : le longeron creux, ou la planche pleine
        pod_before = b[host]["volume_mm3"]

        fixed = []
        for s, sg in (("l", 1.0), ("r", -1.0)):
            y = sg * ya
            if not frame:
                d.call("solid.cylinder", name=CUT + "bore-" + s, base=[x0, y, za], axis=[1, 0, 0], diameter=td, height=x1 - x0, operation="cut", targets=["dw-pod-shell"])
            # lumière du dessous : le lien arrive de l'arrière et du bas, à 50° environ, et passe sur l'axe de renvoi
            d.call("solid.box", name=CUT + "slot-" + s, corner=[xp - 40.0, y - v["droop_slot_w"] / 2, base - 5.0], length=40.0, width=v["droop_slot_w"], height=za - base + 5.0, operation="cut", targets=["dw-frame-rail-" + s if frame else "dw-pod-shell"])
            if "dw-frame-sole-" + s in b:      # semelle en polyéthylène (échange 212) : la lumière la traverse aussi
                d.call("solid.box", name=CUT + "sole-" + s, corner=[xp - 44.0, y - v["droop_slot_w"] / 2, base - v["frame_sole_t"] - 1.0], length=44.0, width=v["droop_slot_w"], height=v["frame_sole_t"] + 2.0, operation="cut", targets=["dw-frame-sole-" + s])
            n = P + "tube-" + s
            d.call("solid.cylinder", name=n, body_name=n, base=[x0, y, za], axis=[1, 0, 0], diameter=td, height=x1 - x0, operation="new")
            d.call("solid.cylinder", name=n + "-bore", base=[x0 - 1.0, y, za], axis=[1, 0, 0], diameter=td - 2 * tw, height=x1 - x0 + 2.0, operation="cut", targets=[n])
            d.call("solid.box", name=n + "-slot", corner=[xp - 40.0, y - v["droop_slot_w"] / 2, base - 5.0], length=40.0, width=v["droop_slot_w"], height=za - base + 5.0, operation="cut", targets=[n])
            d.call("appearance.assign", bodies=[n], color="#3a3f47", opacity=0.45)
            for part, xa, dia, h, color in (("wall", x_wall, td - 2 * tw, 4.0, "#9aa3ad"), ("buffer", x_buf, bd, bl, "#e07a2f"), ("washer", x_wash, bd - 2.0, 4.0, "#9aa3ad")):
                m = "{}{}-{}".format(P, part, s)
                d.call("solid.cylinder", name=m, body_name=m, base=[xa, y, za], axis=[1, 0, 0], diameter=dia, height=h, operation="new")
                d.call("solid.cylinder", name=m + "-hole", base=[xa - 1.0, y, za], axis=[1, 0, 0], diameter=ld + 2.0, height=h + 2.0, operation="cut", targets=[m])
                d.call("appearance.assign", bodies=[m], color=color)
                fixed.append(m)
            m = P + "pin-" + s                                            # le lien passe SUR l'axe : son dessus est sur l'axe du tube
            d.call("solid.cylinder", name=m, body_name=m, base=[xp, y - (td - 2 * tw) / 2 + 0.5, za - pd / 2 - ld / 2], axis=[0, 1, 0], diameter=pd, height=td - 2 * tw - 1.0, operation="new")
            d.call("appearance.assign", bodies=[m], color="#9aa3ad")
            fixed += [n, m]
        dw.to_component(d, NAME, P, grounded=True)

        # œils d'attache sur la face extérieure des flancs, à droop_arm_r du pivot (pose de croisière)
        ex, ez = px + r * (wx - px) / length, pz + r * (wz - pz) / length
        eyes = []
        for s, sg in (("l", 1.0), ("r", -1.0)):
            m = "dw-droop-arm-eye-" + s
            d.call("solid.cylinder", name=m, body_name=m, base=[ex, sg * flank_out, ez], axis=[0, sg, 0], diameter=18.0, height=5.0, operation="new")
            d.call("appearance.assign", bodies=[m], color="#9aa3ad")
            eyes.append(m)
        d.call("component.create", name=ARM_NAME, parent="root", activate=False, grounded=False)
        d.call("component.move_features", features=eyes, component=ARM_NAME)
        d.call("joint.as_built", type="rigid", a="dw-swing", b=ARM_NAME, name=J)

        b = dw.bodies(d)
        c.true("dix corps fixes et deux oeils sur le bras", all(x in b for x in fixed + eyes) and len(fixed) == 10, str(sorted(x for x in b if x.startswith("dw-droop"))))
        bore = math.pi * td ** 2 / 4 * (x1 - x0)
        lost = (pod_before - b[host]["volume_mm3"]) / (1 if frame else 2)
        if frame:
            hole = 40.0 * v["droop_slot_w"] * v["frame_wall"]
            c.equal("longeron creux : seule la lumiere est percee dans la paroi du dessous", lost, hole, tol=0.05 * hole)
            sp = [dw.bbox(b[x]) for x in b if x.startswith("dw-frame-spacer-l")]
            gap = min(max(q[0] - x1, x0 - q[3]) for q in sp)
            c.true("le tube du tampon tient entre deux entretoises des vis de nageoires", gap >= 5.0, "{:.0f} mm entre le tube et l'entretoise la plus proche".format(gap))
            room = za - math.sqrt((td / 2) ** 2 - (td / 2 - 4.0) ** 2) - (base + v["frame_wall"])
            c.true("sous le tube, le long de la paroi interieure, il reste la place du brin (5 mm) sur 4 mm de large", room >= 15.0, "{:.1f} mm de haut".format(room))
        else:
            c.true("planche : un alesage et une lumiere enleves de chaque cote", bore < lost < bore + 40.0 * v["droop_slot_w"] * (za - base),
                   "{:.1f} cm3 par cote, alesage seul {:.1f}".format(lost / 1e3, bore / 1e3))
        tl = dw.bbox(b[P + "tube-l"])
        c.equal("tube gauche : au milieu de la bande pleine, du renvoi au-dela de la rondelle", tl, [x0, ya - td / 2, za - td / 2, x1, ya + td / 2, za + td / 2], tol=1e-2)
        c.true("parois de la bande autour du tube : 4 mm au moins de cote, 10 mm dessus et dessous", frame or ((half - inner - td) / 2 >= 4.0 and (deck - base - td) / 2 >= 10.0),
               "{:.1f} mm de cote, {:.1f} mm dessus et dessous".format((half - inner - td) / 2, (deck - base - td) / 2))
        box = [min(dw.bbox(b[x])[k] for x in fixed) for k in range(3)] + [max(dw.bbox(b[x])[k] for x in fixed) for k in range(3, 6)]
        c.true("rien au-dessus du pont, rien sous la planche, rien au-dela du flanc", box[2] >= base - 1e-6 and box[5] <= deck + 1e-6 and box[4] <= half and box[1] >= -half,
               "Z {:.0f} a {:.0f} (planche {:.0f} a {:.0f}), Y +/-{:.1f} (flanc {:.0f})".format(box[2], box[5], base, deck, box[4], half))
        c.true("le tampon ecrase tient entre cloison et rondelle, la rondelle reste dans le tube", x_wash + 4.0 <= x1 and bl * (1 - CRUSH) > 0, "rondelle a X {:.0f}, tube jusqu'a {:.0f}".format(x_wash + 4.0, x1))
        el = dw.bbox(b[eyes[0]])
        c.true("oeil d'attache : dans le jeu entre flanc et bord de l'ouverture", el[4] <= inner - 3.0, "oeil jusqu'a Y {:.1f}, ouverture a {:.1f}".format(el[4], inner))

        # cinématique du lien, en Python pur : distance œil - dessus de l'axe de renvoi sur tout le débattement
        def eye(th):
            a = math.radians(th)
            return px + r * math.cos(a), pz + r * math.sin(a)
        ths = [cruise + lim[0] + (lim[1] - lim[0]) * k / 200 for k in range(201)]
        dist = [math.dist(eye(th), (xp, base)) for th in ths]              # jusqu'à l'entrée de la lumière, sous la bande
        kx, kz = eye(ths[0])
        lever = abs((kx - px) * (base - kz) - (kz - pz) * (xp - kx)) / dist[0]
        c.true("le lien n'est tendu qu'en detente (distance maximale a la butee de detente seulement)", max(dist) <= dist[0] + 1e-6 and dist[0] - min(dist) > 50.0,
               "{:.0f} mm en detente, {:.0f} en croisiere, {:.0f} au plus court".format(dist[0], dist[min(range(201), key=lambda k: abs(ths[k] - cruise))], min(dist)))
        c.true("bras de levier du lien en detente : au moins 350 mm", lever >= 350.0, "{:.0f} mm".format(lever))

        # collisions sur tout le débattement
        movers = sorted(x for x in b if x.startswith(("dw-swing-", "dw-wheel-", "dw-guard-")))
        still = sorted(x for x in b if x.startswith(("dw-pod-", "dw-feet-", "dw-frame-")))
        worst = []
        for k in range(9):
            a = lim[0] + (lim[1] - lim[0]) * k / 8
            d.call("joint.drive", joint="dw-j-pivot", value=a, quiet=True)
            worst += [(i["volume_mm3"], i["a"], i["b"], a) for i in d.call("inspect.interference", bodies=fixed, against=movers)["interferences"] if i["volume_mm3"] > 1]
            worst += [(i["volume_mm3"], i["a"], i["b"], a) for i in d.call("inspect.interference", bodies=eyes, against=still + fixed)["interferences"] if i["volume_mm3"] > 1]
            if k == 0:
                kb = dw.bbox(dw.bodies(d)[eyes[0]])
                c.equal("en detente l'oeil est ou le calcul le place", [(kb[0] + kb[3]) / 2, (kb[2] + kb[5]) / 2], [kx, kz], tol=0.5)
        d.call("joint.drive", joint="dw-j-pivot", value=0.0, quiet=True)
        c.true("aucun contact : pieces fixes contre bras, roue, garde-roue ; oeils contre planche et supports (9 positions)", not worst,
               " ; ".join("{}/{} {:.1f} cm3 (bras {:+.0f})".format(h[1], h[2], h[0] / 1e3, h[3]) for h in sorted(worst, reverse=True)[:5]))
        c.true("retour a la pose de croisiere", abs(dw.joints(d)["by_name"]["dw-j-pivot"]["values"][0]["value"]) < 1e-9, "")
        if not c.failures:
            dw.save(d)
            dw.screenshot(d, "dw11b_droop_stop.png", view=None, camera={"target": [px + 300.0, 0.0, base], "yaw": math.radians(35), "pitch": math.radians(-20), "distance": 1700})
    crush = bl * CRUSH
    mean = ENERGY / 2 / (crush / 1e3)
    print("Butee de detente : oeil a {:.0f} mm du pivot, renvoi a X {:.0f}, lien de {:.0f} mm de l'oeil a la bande, levier {:.0f} mm.".format(r, xp, dist[0], lever))
    print("  Effort permanent par lien : " + ", ".join("{} {:.0f} N".format(k, t / lever * 500) for k, t in TORQUE))
    print("  Choc [ordre de grandeur, {:.0f} J, tampon ecrase de {:.0f} mm] : {:.0f} N moyens, {:.1f} kN de pointe par lien, soit {:.1f} MPa sur le tampon et {:.1f} deg de bras.".format(
        ENERGY, crush, mean, PEAK * mean / 1e3, PEAK * mean / (math.pi * bd ** 2 / 4), math.degrees(crush / lever)))
    return c.summary("dw11b_droop_stop")


if __name__ == "__main__":
    sys.exit(main())
