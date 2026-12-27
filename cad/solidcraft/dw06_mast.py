# DirtWing / SolidCraft — pied de mât THÉORIQUE : une fourche à cheval sur l'ouverture de la roue.
# Usage : py -3.13 cad/solidcraft/dw06_mast.py      (après dw01 à dw05)
#
# DÉCISIONS Steven 2026-12-23 : le pied de mât est le levier qui contiendra le ressort (les deux
# lames, forme à inventer plus tard) ; le harnais du pilote tire son sommet vers l'arrière.
# Échanges 60 et 61 : c'est une FOURCHE prise au centre de l'ouverture de la roue, articulée sur UN
# SEUL axe transversal, AU NIVEAU DU PONT ; elle oscille d'avant en arrière comme un manche à balai.
# (Remplace le levier articulé aux 3/4 avant de la planche.)
# Échange 94 (croquis AvancerLePiedDeMat / ModifierLePiedDeMat) : le pied de mât est AVANCÉ devant la coque
# (mast_hinge_ahead devant le bout du passage de roue) et ses jambes sont en V : mast_fork_y_low à
# l'articulation, mast_fork_y à la traverse. Les garanties ci-dessous se lisent avec ces cotes.
# Échange 98 (capture 193326) : reculé sur le replat du nez de la coque, au bout du passage de roue.
# Garanties :
# - dw-mast-<l|r>-pin : les deux bouts de l'axe d'articulation, à l'aplomb de l'axe de roue en
#   croisière, mast_hinge_above_top au-dessus du pont, pris dans le flanc de l'hiloire ;
# - dw-mast-<l|r>-leg : les jambes, hors de l'hiloire et dans la largeur du pod ; dw-mast-crown :
#   la traverse, qui franchit le pneu planche au sol ; dw-mast-tube : le mât jusqu'au point de
#   harnais (mast_height depuis l'axe) ; dw-mast-harness : point de harnais (sphère) ;
# - dw-mast-<l|r>-tendon : un axe d'attache de tendon par jambe, à mast_tendon_arm de l'articulation ;
# - aucune collision pied de mât / coque / bras / roue / ailes en croisière, ni avec la coque, le
#   bras et la roue sur tout le débattement du bras et de la fourche (+/- mast_swing).
# Forme procédurale : relancer après un changement de paramètre.

import math
import sys

import dw04_pod
import dw_common as dw
import dw_rods

P = "dw-mast-"
PIN_GAP = 3.0                        # jeu entre le bout de l'axe et le flanc de l'hiloire (mm)


def hinge(v, g):
    """(u, w) de l'axe d'articulation dans le repère du pod."""
    return g["u_mast"], v["pod_thickness"] + v["mast_hinge_above_top"]


def build(d, v, g, fr, tag, tilt):
    """tilt (rad) > 0 : le sommet part vers l'ARRIÈRE."""
    n, y, fd = P + tag, v["mast_fork_y"], v["mast_fork_d"]
    u0, w0 = hinge(v, g)
    ax = (-math.sin(tilt), 0.0, math.cos(tilt))
    at = lambda r, yy=0.0: fr.point(u0 + r * ax[0], yy, w0 + r * ax[2])
    yl, rise = v["mast_fork_y_low"], v["mast_fork_rise"]
    leg_len = math.hypot(rise, y - yl)
    names = []
    for side, sg in (("l", 1), ("r", -1)):
        d.call("solid.cylinder", name=n + side + "-pin", body_name=n + side + "-pin", base=at(0.0, sg * (yl - fd / 2)), axis=[0, sg, 0], diameter=20, height=fd + 20.0, operation="new")      # deux bouts d'axe : rien ne traverse le plan de la roue (le pneu y passe)
        d.call("solid.cylinder", name=n + side + "-leg", body_name=n + side + "-leg", base=at(0.0, sg * yl),
               axis=fr.vector(rise * ax[0] / leg_len, sg * (y - yl) / leg_len, rise * ax[2] / leg_len), diameter=fd, height=leg_len, operation="new")
        d.call("solid.cylinder", name=n + side + "-tendon", body_name=n + side + "-tendon", base=at(v["mast_tendon_arm"], sg * (yl + (y - yl) * v["mast_tendon_arm"] / rise)), axis=[0, sg, 0], diameter=10, height=fd / 2 + 20.0, operation="new")
        names += [n + side + k for k in ("-pin", "-leg", "-tendon")]
    d.call("solid.cylinder", name=n + "crown", body_name=n + "crown", base=at(v["mast_fork_rise"], -y - fd / 2), axis=[0, 1, 0], diameter=fd + 10, height=2 * y + fd, operation="new")
    d.call("solid.cylinder", name=n + "tube", body_name=n + "tube", base=at(v["mast_fork_rise"]), axis=fr.vector(*ax), diameter=v["mast_tube_d"],
           height=v["mast_height"] - v["mast_fork_rise"], operation="new")
    d.call("solid.sphere", name=n + "harness", body_name=n + "harness", center=at(v["mast_height"]), diameter=v["mast_tube_d"] + 20, operation="new")
    return names + [n + k for k in ("crown", "tube", "harness")], at


def main():
    c = dw.Checks()
    with dw.open_model() as d:
        v = dw.values(d)
        if "mast_fork_rise" not in v or "dw-wing-l-arm" not in dw.bodies(d):
            print("Parametres ou ailes absents : lancer dw01 a dw05.")
            return 1
        arm = dw_rods.Rods(v)
        g = dw04_pod.layout(v, arm)
        if v.get("rolling_only", 0) > 0.5:
            # DÉCISION Steven 2026-12-26 (échange 133) : le pied de mât vient de l'assemblage commun (dw12), avec le
            # modèle de la session « pied de mât ». Ce script retire donc le sien, et sa liaison, puis s'arrête.
            n = (1 if dw.delete_joint(d, "dw-j-mast") else 0) + dw.purge_mast(d)
            c.true("module de roulage seul : plus de pied de mat theorique", not [x for x in dw.bodies(d) if x.startswith(P)], "{} element(s) retire(s)".format(n))
            if not c.failures:
                dw.save(d)
            return c.summary("dw06_mast")
        print("Purge : {} element(s) retire(s)".format(dw.purge_mast(d)))
        fixed = dw04_pod.others(d)
        ths, cruise = dw04_pod.poses(v, arm, 4)
        swing = math.radians(v["mast_swing"])
        for th in ths:
            phi = math.radians(th - cruise)
            pod = dw04_pod.board(d, v, arm, g, P + "pose-pod", phi)
            for tilt in (-swing, 0.0, swing):
                mine, _ = build(d, v, g, dw04_pod.Frame(arm, phi), "pose-", tilt)
                h = [x for x in dw04_pod.hits(d, mine, fixed + pod) if not {x[1], x[2]} <= set(mine)]
                c.true("bras a {:+.0f} deg, pied de mat a {:+.0f} deg : aucune collision".format(th, math.degrees(tilt)), not h,
                       "{} paire(s), {:.0f} mm3 ; {}".format(len(h), sum(x[0] for x in h), [(x[1], x[2]) for x in h[:3]]) if h else "")
                for name in mine:
                    dw.delete_features(d, name)
            dw.delete_features(d, P + "pose-pod")
        mine, at = build(d, v, g, dw04_pod.Frame(arm), "", 0.0)
        b = dw.bodies(d)
        pin, leg, crown, shell = dw.bbox(b[P + "l-pin"]), dw.bbox(b[P + "l-leg"]), dw.bbox(b[P + "crown"]), dw.bbox(b[dw04_pod.BODIES[0]])
        deck_top = shell[2] + v["pod_thickness"]
        ahead = g["u_mast"] - g["u_m"]
        c.equal("axe de la fourche : avance devant la coque, au niveau du pont", [(pin[0] + pin[3]) / 2, (pin[2] + pin[5]) / 2 - deck_top],
                [ahead, v["mast_hinge_above_top"]], tol=1e-3)
        c.true("axe de la fourche sur le replat du nez de la coque (echange 98)", g["u_wheel"] - 50.0 <= g["u_mast"] <= g["h1"],
               "a {:.0f} mm du bout du passage de roue".format(g["u_mast"] - g["u_wheel"]))
        c.equal("jambes en V : de mast_fork_y_low a mast_fork_y, dans la largeur du pod", [leg[1], leg[4]],
                [v["mast_fork_y_low"] - v["mast_fork_d"] / 2, v["mast_fork_y"] + v["mast_fork_d"] / 2], tol=3.0)
        c.true("jambes dans la largeur du pod", leg[4] <= v["pod_width"] / 2 + 1e-6, "jusqu'a Y = {:.0f}".format(leg[4]))
        wheel_top_ground = v["wheel_tire_d"] - v["pod_thickness"]                  # sommet du pneu au-dessus du pont, planche au sol
        c.true("la traverse franchit le pneu planche au sol", crown[2] - deck_top > wheel_top_ground + 10,
               "traverse a {:.0f} mm du pont, pneu a {:.0f}".format(crown[2] - deck_top, wheel_top_ground))
        top = at(v["mast_height"])
        c.equal("point de harnais a mast_height de l'axe", top[2] - (pin[2] + pin[5]) / 2, v["mast_height"], tol=1e-3)
        wings = sorted(x for x in b if x.startswith("dw-wing-"))
        h = [x for x in dw04_pod.hits(d, mine, fixed + dw04_pod.BODIES + wings) if not {x[1], x[2]} <= set(mine)]
        c.true("pied de mat en croisiere : aucune collision avec le reste du modele", not h, str(h[:3]))
        d.call("appearance.assign", bodies=mine, color="#c0392b")
        if not c.failures:
            dw.to_component(d, "dw-mast", P, grounded=True)        # dw07_joints le libère et pose son articulation
            dw.screenshot(d, "dw06_ensemble_iso.png", view="iso")
            dw.screenshot(d, "dw06_ensemble_front.png", view="front")
            dw.screenshot(d, "dw06_ensemble_top.png", view="top")
            dw.screenshot(d, "dw06_ensemble_right.png", view="right")
            dw.save(d)
    print("Pied de mat en fourche : axe a X = {:.0f}, Z = {:.0f} ({:.0f} mm devant l'axe de roue) ; jambes en V de Y = +/-{:.0f} a +/-{:.0f}, traverse a Z = {:.0f} ; point de harnais a Z = {:.0f} en croisiere ; attache des tendons a {:.0f} mm de l'axe".format(
        (pin[0] + pin[3]) / 2, (pin[2] + pin[5]) / 2, ahead, v["mast_fork_y_low"], v["mast_fork_y"], (crown[2] + crown[5]) / 2, top[2], v["mast_tendon_arm"]))
    return c.summary("dw06_mast")


if __name__ == "__main__":
    sys.exit(main())
