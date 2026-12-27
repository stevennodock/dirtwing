# DirtWing — étude st20 : ailes en V dans une échancrure du nez (croquis 3 de Steven, 2026-12-24).
# Usage : py -3.13 cad/solidcraft/studies/st20_wing_fork.py     (modèle léger assemblé)
#
# Croquis cad/echangeScan/placementAile/Capture d’écran 2026-12-24 134052.png : l'avant de la planche
# est une FOURCHE (deux cornes latérales, une échancrure au milieu). L'axe de rotation de chaque aile
# sort du flanc intérieur d'une corne, vers le plan médian. Chaque aile a deux branches qui partent
# de cet axe et se rejoignent au cône : une branche droite (côté corne) et une branche oblique (pied
# côté plan médian). Le cône est à l'extérieur des branches, grand diamètre vers le milieu.
# Ce que l'étude relève : la longueur de cône qui tient dans la largeur de la planche, et les
# collisions des ailes avec le pod échancré sur toute leur tombée (pod en croisière), et avec le
# reste du modèle en croisière.
# Simplifications : l'échancrure est une simple découpe dans le nez actuel (les cornes ne sont pas
# élargies jusqu'au bord de la planche) ; la roue et le bras ne sont relevés qu'en croisière.
# Échange 79 : deux variantes optimisées, animées (GIF) : avant du pod en U, ailes à l'intérieur.
# - axe des ailes avancé de AHEAD_MORE pour laisser un pont de matière entre le passage de roue et
#   l'échancrure ; bras raccourcis d'autant : les cônes restent où ils étaient ;
# - cornes élargies jusqu'au bord de la planche ;
# - variante "dessin" : branche droite côté corne, pied de l'oblique côté plan médian (croquis) ;
# - variante "miroir" : branche droite près du plan médian, pied de l'oblique côté corne : cône plus long.
# Les ailes reçoivent leurs liaisons et les études de mouvement de dw07 (pompage, roulis), en mémoire.
# Cotes [H] de l'étude ci-dessous. L'étude n'enregistre rien.

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
os.environ.setdefault("DIRTWING_MODEL", os.path.join("light", "dirtWing-light.sc"))
import dw_common as dw          # noqa: E402
import dw_rods                  # noqa: E402
import dw04_pod                 # noqa: E402
import dw05_wings               # noqa: E402

P = "dw-wing-"
J = "dw-j-"
NOTCH_HALF = 85.0        # [H] demi-largeur de l'échancrure
HUB_BACK = 35.0          # [H] l'échancrure commence à cette distance derrière l'axe des ailes
AHEAD_MORE = 60.0        # [H] axe des ailes avancé d'autant (pont de matière devant le passage de roue)
VARIANTS = {             # [H] ligne moyenne de la branche droite (et du bout commun), pied de la branche oblique
    "dessin": (60.0, 30.0),
    "miroir": (30.0, 63.0),
}


def cone_len(v, y_tip):
    """Longueur de cône qui amène son bout extérieur au bord de la planche."""
    t = math.radians(abs(v["wing_twist"]))
    return (v["pod_width"] / 2 - y_tip - v["wing_cone_gap"] - v["wing_cone_small_d"] / 2 * math.sin(t)) / math.cos(t)


def build(d, v, g, fr, tag, betas, arm, ys):
    y_tip, y_in = ys
    u0, _, w0 = dw05_wings.hub(v, g)
    bc = dw05_wings.cruise_drop(v, arm, g)
    r_out, r_in, ln = dw05_wings.cone(v)
    L, td = v["wing_length"], v["wing_tube_d"]
    names = []
    for side, sg, beta in (("l", 1, betas[0]), ("r", -1, betas[1])):
        n = "{}{}{}-".format(P, tag, side)
        arm_dir, axle, _, _, _ = dw05_wings.geometry(v, sg, beta, bc)
        tip = [L * a for a in arm_dir]
        at = lambda y, q=(0, 0, 0), k=0.0, w=(0, 0, 0): fr.point(u0 + q[0] + k * w[0], sg * y + q[1] + k * w[1], w0 + q[2] + k * w[2])
        obl = (tip[0], sg * (y_tip - y_in), tip[2])
        ol = math.sqrt(sum(x * x for x in obl))
        y_min = min(ys) - td / 2
        d.call("solid.cylinder", name=n + "hub", body_name=n + "hub", base=at(y_min), axis=[0, sg, 0],
               diameter=v["wing_hub_d"], height=NOTCH_HALF - 2 - y_min, operation="new")
        d.call("solid.cylinder", name=n + "arm", body_name=n + "arm", base=at(y_tip), axis=fr.vector(*arm_dir), diameter=td, height=L, operation="new")
        d.call("solid.cylinder", name=n + "fore", body_name=n + "fore", base=at(y_in), axis=fr.vector(*[x / ol for x in obl]), diameter=td, height=ol, operation="new")
        d.call("solid.cylinder", name=n + "axle", body_name=n + "axle", base=at(y_tip, tip, -td / 2, axle), axis=fr.vector(*axle),
               diameter=12, height=td / 2 + v["wing_cone_gap"] + ln + 15, operation="new")
        d.call("solid.cone", name=n + "cone", body_name=n + "cone", base=at(y_tip, tip, v["wing_cone_gap"], axle), axis=fr.vector(*axle),
               radius=r_in, top_radius=r_out, height=ln, operation="new")
        names += [n + k for k in ("hub", "arm", "fore", "axle", "cone")]
    return names


def variant(c, key, ys):
    with dw.open_model() as d:
        v = dw.values(d)
        arm = dw_rods.Rods(v)
        g = dw04_pod.layout(v, arm)
        fr = dw04_pod.Frame(arm)
        old_u = dw05_wings.hub(v, g)[0]
        v["wing_pivot_ahead"] += AHEAD_MORE
        v["wing_length"] -= AHEAD_MORE
        v["wing_cone_len"] = cone_len(v, ys[0])
        dw.purge_wings(d)
        for name in ("wing-l", "wing-r"):
            dw.delete_joint(d, J + name)
        for study in ("dw-pompage", "dw-roulis"):
            try:
                d.call("motion.delete", study=study)
            except Exception:
                pass
        u0, _, w0 = dw05_wings.hub(v, g)
        pod = dw04_pod.BODIES[0]
        vol0 = dw.bodies(d)[pod]["volume_mm3"]
        # cornes élargies jusqu'au bord de la planche, puis échancrure
        xa, _, za = fr.point(old_u - v["pod_nose_step"], 0, 0)
        xb = fr.point(g["u_wheel"] + v["pod_nose_ahead"], 0, 0)[0]
        for sg in (1, -1):
            n = "st20-horn-{}".format("l" if sg > 0 else "r")
            d.call("solid.box", name=n, body_name=n, corner=[xa, g["nose_half"] - 5 if sg > 0 else -g["half"], za], length=xb - xa, width=g["half"] - g["nose_half"] + 5,
                   height=v["pod_thickness"], operation="new")
            d.call("solid.combine", name=n + "-join", operation="join", target=pod, tools=[n])
        x0 = fr.point(u0 - HUB_BACK, 0, 0)[0]
        d.call("solid.box", name="st20-notch", body_name="st20-notch", corner=[x0, -NOTCH_HALF, 300], length=600, width=2 * NOTCH_HALF, height=600, operation="new")
        d.call("solid.combine", name="st20-notch-cut", operation="cut", target=pod, tools=["st20-notch"])
        pb = dw.bodies(d)[pod]
        print("[{}] pod : volume {:.0f} -> {:.0f} cm3 ; pont de matiere devant le passage de roue : {:.0f} mm".format(
            key, vol0 / 1000, pb["volume_mm3"] / 1000, u0 - HUB_BACK - g["u_wheel"]))

        ths, cruise = dw04_pod.poses(v, arm, 2)
        roll = dw05_wings.roll_deg(v)
        dl = lambda th: math.degrees(dw05_wings.drop(v, arm, g, th))
        beta = dw05_wings.drop(v, arm, g, cruise)
        mine = build(d, v, g, fr, "", (beta, beta), arm, ys)
        d.call("appearance.assign", bodies=[m for m in mine if not m.endswith("cone")], color="#2e6fd6")
        d.call("appearance.assign", bodies=[m for m in mine if m.endswith("cone")], color="#f2c200")
        cl = dw.bbox(dw.bodies(d)[P + "l-cone"])
        c.true("[{}] cones dans la largeur de la planche".format(key), cl[4] <= g["half"] + 0.5, "cones de Y = +/-{:.0f} a +/-{:.0f}, bord a {:.0f}".format(cl[1], cl[4], g["half"]))
        c.equal("[{}] cone pose au sol en croisiere".format(key), cl[2], 0.0, tol=0.05)
        dw.to_component(d, "dw-wing-l", P + "l-", grounded=False)
        dw.to_component(d, "dw-wing-r", P + "r-", grounded=False)
        lim_wing = [dl(ths[1]) - dl(cruise) - roll, dl(ths[0]) - dl(cruise) + roll]
        for side, sg in (("l", 1), ("r", -1)):
            d.call("joint.as_built", type="revolute", a="dw-pod", b="dw-wing-" + side, name=J + "wing-" + side, limits=[lim_wing],
                   at={"occurrence": "dw-pod", "point": fr.point(u0, sg * NOTCH_HALF, w0), "z": [0, 1, 0]})
        jl = dw.joints(d)
        c.true("[{}] liaisons sans conflit".format(key), not jl.get("conflicts"), str(jl.get("conflicts"))[:200])
        seq = [cruise + (ths[1] - cruise) * k / 20 for k in range(21)] + [ths[1] + (ths[0] - ths[1]) * k / 25 for k in range(1, 26)] \
            + [ths[0] + (cruise - ths[0]) * k / 15 for k in range(1, 16)]
        wing_pts = [[k, dl(th) - dl(cruise)] for k, th in enumerate(seq)]
        d.call("motion.study", name="dw-pompage", steps=len(seq) - 1, keys=[
            {"joint": J + "pivot", "points": [[k, th - cruise] for k, th in enumerate(seq)]},
            {"joint": J + "axle", "points": [[0, 0], [len(seq) - 1, 720]]},
            {"joint": J + "wing-l", "points": wing_pts}, {"joint": J + "wing-r", "points": wing_pts}])
        d.call("motion.study", name="dw-roulis", steps=40, keys=[
            {"joint": J + "wing-l", "points": [[0, 0], [10, roll], [30, -roll], [40, 0]]},
            {"joint": J + "wing-r", "points": [[0, 0], [10, -roll], [30, roll], [40, 0]]}])
        names = sorted(dw.bodies(d))
        group = lambda *pre: [n for n in names if n.startswith(pre)]
        sets = ((group("dw-wing-"), group("dw-pod-"), "ailes / planche"),
                (group("dw-wing-"), group("dw-swing-", "dw-wheel-", "dw-mast-"), "ailes / bras, roue, pied de mat"),
                (group("dw-wing-l-"), group("dw-wing-r-"), "aile gauche / aile droite"),
                (group("dw-swing-", "dw-wheel-"), group("dw-pod-"), "bras et roue / planche"))
        for study, steps in (("dw-pompage", list(range(0, len(seq), 5))), ("dw-roulis", [10, 30])):
            worst = {label: [] for _, _, label in sets}
            for step in steps:
                d.call("motion.play", study=study, step=step)
                for a, b, label in sets:
                    worst[label] += [(step, round(x[0]), x[1], x[2]) for x in dw04_pod.hits(d, a, b)]
            for _, _, label in sets:
                c.true("[{}] {} ({} poses) : {} sans interference".format(key, study, len(steps), label), not worst[label], str(worst[label][:4]))
            d.call("motion.play", study=study, step=0)
        dw.screenshot(d, "st20_{}_top.png".format(key), view="top")
        dw.screenshot(d, "st20_{}_iso.png".format(key), view="iso")
        for study in ("pompage", "roulis"):
            d.call("motion.export_animation", study="dw-" + study, path=os.path.join(dw.MODEL_DIR, "st20_{}_{}.gif".format(key, study)))
        print("[{}] cone de {:.0f} mm (au lieu de 176), Y de +/-{:.0f} a +/-{:.0f} ; bras de {:.0f} mm ; branches a Y = {:.0f} (droite) et {:.0f} (pied de l'oblique) ; entre les deux ailes : {:.0f} mm au plus pres".format(
            key, v["wing_cone_len"], cl[1], cl[4], v["wing_length"], ys[0], ys[1], 2 * min(ys) - v["wing_tube_d"]))


def main():
    c = dw.Checks()
    for key in sys.argv[1:] or VARIANTS:
        variant(c, key, VARIANTS[key])
    return c.summary("st20_wing_fork")


if __name__ == "__main__":
    sys.exit(main())
