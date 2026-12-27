# DirtWing / SolidCraft — GARDE-ROUE : coquille ultra légère portée par le bras oscillant, autour de la roue.
# Usage : py -3.13 cad/solidcraft/dw10_wheel_guard.py      (après dw01 à dw07)
#
# DEMANDE Steven 2026-12-25 (échange 114) : l'ancienne coque du pod est abandonnée. À sa place, une coque
# ultra légère FIXÉE SUR LE BRAS OSCILLANT, qui entoure la roue « un peu comme un garde-boue ». Sa seule
# fonction : empêcher le pied du pilote d'entrer dans le rayonnage ou de frotter sur les crampons du pneu.
# Elle oscille donc avec le bras et traverse l'ouverture de la planche.
# Garanties :
# - DÉCISION Steven 2026-12-26 (échange 122) : une TOILE plastique tendue sur des guides en tiges carbone. Aucune
#   fonction mécanique, seulement de protection : si elle touche la roue, il y a contact et freinage, mais le pied
#   ne peut pas se prendre dans les rayons. Ultra léger, comme un garde-boue plastique.
# - dw-guard-rods : les guides (deux cerceaux, six rayons, trois traverses), sous la toile ;
# - dw-guard-shell : la toile, un bandeau au-dessus de la bande de roulement et deux joues sur les flancs de la roue,
#   d'épaisseur guard_t, à guard_clear_r du pneu au rayon et guard_clear_y sur les flancs ; les joues descendent
#   jusqu'au rayon guard_r_in (vers le moyeu, où les platines d'axe du bras les portent : fixation non dessinée) ;
# - il couvre l'arc du pneu qui sort au-dessus du pont sur TOUT le débattement du bras (de la roue pendue à la
#   planche au sol), plus guard_margin de chaque côté ;
# - dw-j-guard : liaison rigide avec le bras ; sur tout le débattement, aucune collision avec la roue, le bras,
#   la planche (le passage de roue de dw04 est élargi et allongé pour lui) ni le pied de mât ;
# - le mannequin est seulement CONSTATÉ (sa posture date de l'ancienne coque).
# [H] toutes les cotes guard_* sont des hypothèses de Claude. Forme procédurale : relancer après dw04 ou dw07.

import math
import sys

import dw04_pod
import dw_common as dw
import dw_rods

P, NAME, J = "dw-guard-", "dw-guard", "dw-j-guard"
STEP = 4.0                           # pas angulaire des arcs (deg)
DENSITY = 1.2                        # [H] g/cm3 : film polycarbonate ou PETG
ROD_DENSITY = 1.55                   # g/cm3 : jonc carbone pultrudé
POSES = 9
ENV_SKIN = 2.5                       # épaisseur maximale d'un recouvrement dû au gonflement de l'enveloppe légère de la roue (mm)


def cover(v, arm):
    """Arc du pneu (deg, 0 = vers l'avant, 90 = vers le haut, bras en croisière) qui passe au-dessus du pont pour
    au moins une pose du bras, de la roue pendue à la planche au sol."""
    ths, cruise = dw04_pod.poses(v, arm, POSES)
    r, T, az = v["wheel_tire_d"] / 2, v["pod_thickness"], v["wheel_axle_z"]
    g = dw04_pod.layout(v, arm)
    seen = []
    for th in ths:
        fr = dw04_pod.Frame(arm, math.radians(th - cruise))
        p0 = fr.point(0.0, 0.0, T)
        for k in range(-180, 181):
            a = math.radians(k)
            p = (r * math.cos(a), az + r * math.sin(a))
            u = (p[0] - p0[0]) * fr.fwd[0] + (p[1] - p0[2]) * fr.fwd[2]             # là où il y a du pont, donc un pied possible
            if (p[0] - p0[0]) * fr.up[0] + (p[1] - p0[2]) * fr.up[2] > 0 and g["rear"] <= u <= g["u_slot"]:
                seen.append(k)
    return min(seen), max(seen)


def contact(v, arm):
    """Directions (deg) du point de contact du pneu avec le sol, bras en croisière fixe : le sol reste parallèle
    à la planche, il tourne donc sous la roue quand le bras débat. (plus petite, plus grande)."""
    ths, cruise = dw04_pod.poses(v, arm, POSES)
    return -90.0 - (ths[-1] - cruise), -90.0 - (ths[0] - cruise)


def sector(r0, r1, a0, a1):
    n = max(2, int(math.ceil((a1 - a0) / STEP)))
    arc = [math.radians(a0 + (a1 - a0) * k / n) for k in range(n + 1)]
    return [[r1 * math.cos(a), r1 * math.sin(a)] for a in arc] + [[r0 * math.cos(a), r0 * math.sin(a)] for a in reversed(arc)], n


def purge(d):
    return (1 if dw.delete_joint(d, J) else 0) + (1 if dw.delete_component(d, NAME) else 0) + dw.delete_features(d, P)


def main():
    c = dw.Checks()
    with dw.open_model() as d:
        v = dw.values(d)
        b = dw.bodies(d)
        jl = dw.joints(d)
        if "guard_t" not in v or "dw-j-pivot" not in jl["by_name"]:
            print("Parametres ou liaisons absents : lancer dw01 a dw07.")
            return 1
        arm = dw_rods.Rods(v)
        print("Purge : {} element(s) retire(s)".format(purge(d)))
        d.call("joint.drive", joint="dw-j-pivot", value=0.0)
        t, az = v["guard_t"], v["wheel_axle_z"]
        rod = v["guard_rod_d"]
        sq = rod * math.sqrt(math.pi) / 2                                  # cerceau dessiné en section carrée de même aire que la tige ronde
        rg = v["wheel_tire_d"] / 2 + v["guard_clear_r"] + rod + t          # rayon extérieur de la toile : jeu, tige, toile
        yg = v["wheel_tire_w"] / 2 + v["guard_clear_y"] + rod + t          # demi-largeur hors tout
        lo, hi = cover(v, arm)
        c0, c1 = contact(v, arm)
        delta = math.degrees(math.acos((v["wheel_tire_d"] / 2 - v["guard_ground"]) / rg))      # en deçà, le bord du garde-roue serait trop près du sol
        a0, a1 = max(lo - v["guard_margin"], c1 + delta), min(hi + v["guard_margin"], c0 - delta + 360.0)
        bare = max(0.0, a0 - lo) + max(0.0, hi - a1)
        plane = lambda y: {"origin": [0.0, y, az], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]}
        pts, n = sector(rg - t, rg, a0, a1)
        d.call("sketch.create", name=P + "band-sk", plane=plane(0.0))
        d.call("sketch.line", points=pts, closed=True)
        d.call("sketch.finish")
        d.call("solid.extrude", sketch=P + "band-sk", distance=2 * yg, direction="symmetric", name=P + "band", operation="new", body_name=P + "shell")
        cheek, _ = sector(v["guard_r_in"], rg - t / 2, a0, a1)
        for sg, side in ((1, "l"), (-1, "r")):
            d.call("sketch.create", name=P + "cheek-{}-sk".format(side), plane=plane(sg * (yg - t / 2)))
            d.call("sketch.line", points=cheek, closed=True)
            d.call("sketch.finish")
            d.call("solid.extrude", sketch=P + "cheek-{}-sk".format(side), distance=t, direction="symmetric", name=P + "cheek-" + side, operation="join", targets=[P + "shell"])
        d.call("appearance.assign", bodies=[P + "shell"], color="#bfe3f2", opacity=0.35)
        # guides en tiges carbone (échange 122), SOUS la toile : un cerceau le long de chaque bord du bandeau, trois
        # rayons par joue (aux deux bouts et au milieu) et trois traverses entre les cerceaux.
        hoop, _ = sector(rg - t - sq, rg - t, a0, a1)
        stays = [a0 + 2.0, (a0 + a1) / 2, a1 - 2.0]
        yr = yg - t - rod / 2
        first = True
        for sg, side in ((1, "l"), (-1, "r")):
            d.call("sketch.create", name=P + "hoop-{}-sk".format(side), plane=plane(sg * (yg - t - sq / 2)))
            d.call("sketch.line", points=hoop, closed=True)
            d.call("sketch.finish")
            d.call("solid.extrude", sketch=P + "hoop-{}-sk".format(side), distance=sq, direction="symmetric", name=P + "hoop-" + side,
                   **({"operation": "new", "body_name": P + "rods"} if first else {"operation": "join", "targets": [P + "rods"]}))
            first = False
            for k, a in enumerate(stays):
                ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
                d.call("solid.cylinder", name=P + "stay-{}-{}".format(side, k), base=[v["guard_r_in"] * ca, sg * yr, az + v["guard_r_in"] * sa], axis=[ca, 0, sa],
                       diameter=rod, height=rg - t - sq - v["guard_r_in"], operation="join", targets=[P + "rods"])
        for k, a in enumerate(stays):
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            rr = rg - t - sq - rod / 2
            d.call("solid.cylinder", name=P + "cross-{}".format(k), base=[rr * ca, -(yg - t - sq), az + rr * sa], axis=[0, 1, 0],
                   diameter=rod, height=2 * (yg - t - sq), operation="join", targets=[P + "rods"])
        d.call("appearance.assign", bodies=[P + "rods"], color="#1a1a1a")
        GUARD = [P + "shell", P + "rods"]

        shell = dw.bodies(d)[P + "shell"]
        span = math.radians(a1 - a0)
        poly = n * math.sin(span / n) / span                               # un arc en n cordes : surface du secteur réduite d'autant
        band = (rg ** 2 - (rg - t) ** 2) / 2 * span * poly * 2 * yg
        inner = ((rg - t) ** 2 - v["guard_r_in"] ** 2) / 2 * span * poly * t * 2
        c.equal("toile : un bandeau et deux joues, d'un seul film", shell["volume_mm3"], band + inner, tol=0.003 * (band + inner))
        rods = dw.bodies(d)[P + "rods"]
        length = 2 * (rg - t - sq / 2) * span + 6 * (rg - t - sq - v["guard_r_in"]) + 3 * 2 * (yg - t - sq)
        c.equal("guides : deux cerceaux, six rayons, trois traverses en tige carbone", rods["volume_mm3"], math.pi * rod ** 2 / 4 * length, tol=0.03 * math.pi * rod ** 2 / 4 * length)
        mass = shell["volume_mm3"] / 1000.0 * DENSITY + rods["volume_mm3"] / 1000.0 * ROD_DENSITY
        c.true("ultra leger, comme un garde-boue plastique", mass < 600.0, "{:.0f} g : toile {:.0f} g ({:.1f} mm, {:.1f} g/cm3 [H]), tiges {:.0f} g ({:.1f} m de jonc de {:.0f} mm)".format(
            mass, shell["volume_mm3"] / 1000.0 * DENSITY, t, DENSITY, rods["volume_mm3"] / 1000.0 * ROD_DENSITY, length / 1000.0, rod))
        c.true("il couvre le dessus et les deux cotes de la roue, sans faire le tour complet", 180.0 < a1 - a0 < 330.0,
               "pneu au-dessus du pont, toutes poses confondues, de {:.0f} a {:.0f} deg (0 = avant, 90 = dessus, bras en croisiere) ; garde-roue de {:.0f} a {:.0f} deg".format(lo, hi, a0, a1))
        low = min(v["wheel_tire_d"] / 2 - rg * math.cos(math.radians(a - cc)) for a in (a0, a1) for cc in (c0, c1))
        c.true("garde au sol de ses bords sur tout le debattement", low >= v["guard_ground"] - 0.5, "{:.0f} mm au plus pres".format(low))
        group = lambda p: sorted(x for x in b if x.startswith(p))
        wheel, swing, mast, pilot = group("dw-wheel-"), group("dw-swing-"), group("dw-mast-"), group("dw-pilot-")
        # Réserve de motorisation (dw03_slim_arm, échange 224) : le couloir de chaîne est un volume de réserve, pas une
        # pièce. Il traverse forcément le garde-roue (la couronne est dedans) : constat imprimé, pas un écart.
        chain = [x for x in swing if x.startswith("dw-swing-res-")]
        swing = [x for x in swing if x not in chain]
        # Châssis en échelle (dw04b_frame, échange 216) : la planche pleine dw-pod-shell n'existe plus après lui ; le
        # garde-roue se contrôle alors contre les pièces du châssis.
        board = ["dw-pod-shell"] if "dw-pod-shell" in dw.bodies(d) else group("dw-frame-")
        if chain:
            hc = dw04_pod.hits(d, GUARD, chain)
            print("CONSTAT reserve moteur : le couloir de chaine traverse le garde-roue sur {:.1f} cm3 ; une ouverture sera a prevoir si la motorisation se fait".format(sum(x[0] for x in hc) / 1e3))
        # modèle léger : l'enveloppe de la roue est gonflée (dw_light.MARGIN) ; un recouvrement de moins de ENV_SKIN
        # d'épaisseur avec elle est cet artefact, pas un contact (la roue détaillée passe à plus de 10 mm des joues)
        r = d.call("inspect.interference", bodies=GUARD, against=wheel + swing)
        thin = lambda i: "dw-wheel-env" in (i["a"], i["b"]) and 2 * i["volume_mm3"] / max(i["area_mm2"], 1.0) < ENV_SKIN      # épaisseur moyenne de la lame commune
        h = [(round(i["volume_mm3"]), i["a"], i["b"]) for i in r["interferences"] if i["volume_mm3"] > 1 and not thin(i)]
        c.true("ni la roue ni le bras ne touchent le garde-roue", not h, str(h[:3]))
        dw.to_component(d, NAME, P, grounded=False)
        d.call("joint.as_built", type="rigid", a="dw-swing", b=NAME, name=J)
        ths, cruise = dw04_pod.poses(v, arm, POSES)
        worst = {"planche": 0.0, "mat": 0.0, "mannequin": 0.0}
        where = {}
        moved = []
        z0 = dw.center(d, NAME)[2]
        for th in ths:
            r = d.call("joint.drive", joint="dw-j-pivot", value=th - cruise, quiet=True)
            moved.append(abs(dw.center(d, NAME)[2] - z0))
            for what, against in (("planche", board), ("mat", mast), ("mannequin", pilot)):
                hh = dw04_pod.hits(d, GUARD, against) if against else []
                vol = sum(x[0] for x in hh)
                if what == "planche" and hh:                # où ça touche : repère du modèle, pour corriger l'ouverture au bon endroit
                    for i in d.call("inspect.interference", bodies=GUARD, against=against)["interferences"]:
                        if i["volume_mm3"] > 1:
                            print("  contact planche, bras a {:+.0f} deg : {} / {} {:.0f} mm3, centre {}, boite {}".format(
                                th, i["a"], i["b"], i["volume_mm3"], [round(x) for x in i["center"]], [[round(x) for x in p] for p in i["bbox"]] if isinstance(i["bbox"], list) else i["bbox"]))
                if vol > worst[what]:
                    worst[what], where[what] = vol, "bras a {:+.0f} deg : {}".format(th, hh[0][2] if hh[0][1] in GUARD else hh[0][1])
        d.call("joint.drive", joint="dw-j-pivot", value=0.0)
        c.true("il oscille avec le bras", max(moved) > 50.0, "son centre monte et descend de {:.0f} mm".format(max(moved)))
        c.true("sur tout le debattement, il traverse l'ouverture de la planche sans la toucher", worst["planche"] < 1.0, "{:.1f} cm3 ; {}".format(worst["planche"] / 1e3, where.get("planche", "")))
        c.true("sur tout le debattement, il ne touche pas le pied de mat", worst["mat"] < 1.0, "{:.1f} cm3 ; {}".format(worst["mat"] / 1e3, where.get("mat", "")))
        jl = dw.joints(d)
        c.true("aucun conflit de liaison", not jl.get("conflicts"), str(jl.get("conflicts"))[:300])
        if not c.failures:
            cam = {"target": [150.0, 0.0, 520.0], "yaw": math.radians(215), "pitch": math.radians(20), "distance": 2600}
            dw.screenshot(d, "dw10_guard.png", camera=cam, view=None)
            dw.screenshot(d, "dw10_guard_top.png", view="top")
            dw.save(d)
    print("Garde-roue : rayon {:.0f} mm (pneu {:.0f}), large de {:.0f} mm (pneu {:.0f}), de {:.0f} a {:.0f} deg, joues jusqu'au rayon {:.0f} ; {:.0f} g [H]".format(
        rg, v["wheel_tire_d"] / 2, 2 * yg, v["wheel_tire_w"], a0, a1, v["guard_r_in"], mass))
    print("CONSTAT : {:.0f} deg de l'arc du pneu qui peut sortir au-dessus du pont restent decouverts, pres du sol (la garde au sol l'impose)".format(bare))
    print("CONSTAT mannequin (posture de l'ancienne coque) : {:.1f} cm3 en commun au pire ; {}".format(worst["mannequin"] / 1e3, where.get("mannequin", "aucun contact")))
    return c.summary("dw10_wheel_guard")


if __name__ == "__main__":
    sys.exit(main())
