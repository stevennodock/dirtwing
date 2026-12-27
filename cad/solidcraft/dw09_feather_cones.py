# DirtWing / SolidCraft — cônes des ailes EN PLUMES : le cône étudié (cp09) monté sur chaque aile.
# Usage : py -3.13 cad/solidcraft/dw09_feather_cones.py      (après dw01 à dw07 ; le fichier
#         model/cp09_wing_feather_cone.sc vient de studies/cones_plumes/cp09_wing_feather_cone.py)
#
# DÉCISION Steven 2026-12-26 (échange 119) : ce script ne s'applique plus qu'au modèle DÉTAILLÉ ; sur le modèle
# léger il ne fait rien (le léger garde les cônes pleins de dw05).
# DEMANDE Steven 2026-12-25 (échange 105) : intégrer la roue-cône en plumes au modèle léger, DANS LE BON SENS.
# Le sens (étude cones_plumes, décision de Steven à l'échange 10 de cette étude, animation
# model/cp06_empilage_ok_trois_cailloux.gif) : la plume en appui pousse la plume de DEVANT ; empilage
# Bi(n) sous Be(n+1), plumes numérotées dans le sens horaire VUES DU PETIT DIAMÈTRE, et dans cette vue la roue
# avance vers la DROITE (elle tourne dans le sens horaire).
# Sur l'engin le petit diamètre est à l'EXTÉRIEUR (wing_cone_large_out = 0). Regardé de l'extérieur, l'avant
# est à droite pour le cône DROIT, à gauche pour le cône gauche. Donc :
# - cône DROIT  = le modèle cp09 tel quel (son axe X posé sur l'axe du cône, grand diamètre côté bras) ;
# - cône GAUCHE = son IMAGE MIROIR par rapport au plan médian (pièce de main opposée), jamais une copie tournée :
#   une copie tournée roulerait à rebrousse-plume.
# Garanties :
# - dw-cone-r : cp09 inséré PAR LIEN ; dw-cone-r (mirror) : son miroir, côté gauche ;
# - dw-j-cone-r, dw-j-cone-l : chaque cône tourne sur son axe, porté par son aile ;
# - les cônes pleins théoriques de dw05 (dw-wing-<l|r>-cone) sont RETIRÉS du modèle (demande de Steven, échange
#   116) : ils ne servent qu'aux contrôles de dw05, qui les reconstruit à chaque rejeu.
# Le moyeu de cp09 et l'axe théorique de dw05 se recoupent : volumes théoriques tous les deux (constat).
# Forme procédurale : relancer après dw05 ou après une nouvelle version de cp09.

import math
import os
import sys

import dw04_pod
import dw05_wings
import dw_common as dw
import dw_rods

NAME, J = "dw-cone-r", "dw-j-cone-"
SOURCE = os.path.join(dw.MODEL_DIR, "cp09_wing_feather_cone.sc")
X_SPAN = (-22.0, 110.0)              # étendue de cp09 le long de son axe (moyeu compris) : relevée sur le fichier


def seat(v, arm, g, sg):
    """(point du grand diamètre sur l'axe, direction de l'axe vers l'extérieur) du cône d'une aile, en croisière,
    repère du modèle : les mêmes que ceux du cône plein de dw05."""
    fr = dw04_pod.Frame(arm)
    u0, y0, w0 = dw05_wings.hub(v, g)
    bc, rise = dw05_wings.setup(v, arm, g)
    _, up, axle, tip, _ = dw05_wings.geometry(v, sg, dw05_wings.cruise_drop(v, arm, g), bc, rise)
    q = tuple(p + rise * n + v["wing_cone_gap"] * a for p, n, a in zip(tip, up, axle))
    return fr.point(u0 + q[0], sg * y0 + q[1], w0 + q[2]), fr.vector(*axle)


def purge(d):
    n = sum(1 for s in ("r", "l") if dw.delete_joint(d, J + s))
    for name in (NAME + " (mirror)", NAME):
        n += 1 if dw.delete_component(d, name) else 0
    return n


def main():
    # DÉCISION Steven 2026-12-26 (échange 119) : les roues en plumes vont sur le modèle DÉTAILLÉ ; le modèle léger
    # garde les cônes pleins jaunes de dw05 (820 corps de plumes y ralentissaient tout : liaisons en 75 min au lieu de 40).
    if "light" in os.path.basename(dw.MODEL):
        print("Modele leger : il garde les cones pleins de dw05 ; les roues en plumes se montent sur le modele detaille. Rien n'est fait.")
        return 0
    c = dw.Checks()
    with dw.open_model() as d:
        v = dw.values(d)
        b = dw.bodies(d)
        if "dw-wing-r-arm" not in b or not os.path.exists(SOURCE):
            print("Ailes ou fichier cp09 absents : lancer dw01 a dw07, et studies/cones_plumes/cp09_wing_feather_cone.py.")
            return 1
        arm = dw_rods.Rods(v)
        g = dw04_pod.layout(v, arm)
        print("Purge : {} element(s) retire(s)".format(purge(d)))
        base, axis = seat(v, arm, g, -1)
        # tourne l'axe X de cp09 sur l'axe du cône droit, puis pose son origine (grand diamètre) à sa place
        turn = [0.0, -axis[2], axis[1]]                                     # X ^ axe
        norm = math.sqrt(sum(x * x for x in turn))
        r = d.call("component.insert_design", path=SOURCE, name=NAME, axis=[x / norm for x in turn],
                   angle="{} deg".format(math.degrees(math.atan2(norm, axis[0]))), translate=base)
        name = r["name"]
        d.call("occurrence.ground", occurrence=name + ":1", grounded=False)
        m = d.call("component.mirror", components=[name], plane="XZ", follow=False, **{"as": "opposite_hand"})      # follow=False : le miroir a sa propre liaison
        mirror = name + " (mirror)"
        d.call("occurrence.ground", occurrence=mirror + ":1", grounded=False)
        lbase, laxis = seat(v, arm, g, 1)
        d.call("joint.as_built", type="revolute", a="dw-wing-r", b=name, name=J + "r", at={"occurrence": "dw-wing-r", "point": base, "z": axis})
        d.call("joint.as_built", type="revolute", a="dw-wing-l", b=mirror, name=J + "l", at={"occurrence": "dw-wing-l", "point": lbase, "z": laxis})
        # échange 116 : les cônes pleins de dw05 sont RETIRÉS du modèle (ils n'ont servi qu'aux contrôles de dw05) ;
        # dw05 les reconstruit quand il est rejoué, et ce script les retire de nouveau.
        plain = dw.bbox(b["dw-wing-r-cone"]) if "dw-wing-r-cone" in b else None
        gone = sum(dw.delete_features(d, "dw-wing-{}-cone".format(s)) for s in ("l", "r"))

        mid = [p + (X_SPAN[0] + X_SPAN[1]) / 2 * a for p, a in zip(base, axis)]
        rb, lb = dw.world_bbox(d, name), dw.world_bbox(d, mirror)
        rc, lc = [(rb[k] + rb[k + 3]) / 2 for k in range(3)], [(lb[k] + lb[k + 3]) / 2 for k in range(3)]
        c.equal("cone droit : cp09 pose sur l'axe du cone de l'aile droite (milieu de sa boite)", rc, mid, tol=3.0)
        c.equal("cone gauche : image miroir du droit par rapport au plan median", lc, [rc[0], -rc[1], rc[2]], tol=0.5)
        if plain:
            c.true("meme enveloppe que le cone plein de dw05 (a 3 mm pres, moyeu a part)",
                   all(rb[k] >= plain[k] - 25.0 for k in range(3)) and all(rb[k + 3] <= plain[k + 3] + 25.0 for k in range(3)) and abs((rb[5] - rb[2]) - (plain[5] - plain[2])) < 3.0,
                   "plumes Z {:.0f} a {:.0f}, cone plein Z {:.0f} a {:.0f}".format(rb[2], rb[5], plain[2], plain[5]))
        c.true("les cones pleins de dw05 sont retires : il ne reste que les roues en plumes", not [x for x in dw.bodies(d) if x.endswith("-cone") and x.startswith("dw-wing-")], "{} fonction(s) retiree(s)".format(gone))
        c.true("sens : petit diametre a l'exterieur (le cone droit pointe vers Y negatif)", axis[1] < -0.9 and v["wing_cone_large_out"] == 0, "axe {}".format([round(x, 3) for x in axis]))
        jl = dw.joints(d)
        c.true("deux liaisons : chaque cone tourne sur son axe", all(J + s in jl["by_name"] for s in ("r", "l")), str(sorted(x for x in jl["by_name"] if x.startswith(J))))
        c.true("aucun conflit de liaison", not jl.get("conflicts"), str(jl.get("conflicts"))[:300])
        moved = [d.call("joint.drive", joint=J + s, value=15.0).get("moved") for s in ("r", "l")]
        c.true("les deux cones se laissent tourner", all(moved), str(moved))
        for s in ("r", "l"):
            d.call("joint.drive", joint=J + s, value=0.0)
        if not c.failures:
            for view in ("iso", "front", "top"):
                dw.screenshot(d, "dw09_cones_{}.png".format(view), view=view)
            dw.save(d)
    print("Cones en plumes : droit = cp09 tel quel, gauche = son miroir (main opposee) ; grand diametre du cone droit a X = {:.0f}, Y = {:.0f}, Z = {:.0f} ; axe {}".format(
        base[0], base[1], base[2], [round(x, 3) for x in axis]))
    print("Sens de montage : vu de l'exterieur (petit diametre), chaque roue tourne en marche avant dans le sens ou la plume au sol pousse la plume de devant.")
    return c.summary("dw09_feather_cones")


if __name__ == "__main__":
    sys.exit(main())
