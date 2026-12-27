# DirtWing / SolidCraft — ASSEMBLAGE COMMUN : module de roulage + pied de mât avec pilote et aile, par liens.
# Usage : py -3.13 cad/solidcraft/dw12_assembly.py      (après la chaîne du module de roulage, dw01 à dw11b)
#
# DÉCISIONS Steven 2026-12-26 (échanges 127 à 133) :
# - pas de modèle fusionné : un fichier d'assemblage qui INSÈRE PAR LIEN les deux modèles, chacun restant
#   reconstruit par ses propres scripts (module de roulage : dw01 à dw11b ; pied de mât : studies/st31_*) ;
# - « le mannequin est unique et il sert de ciment entre les deux modèles » : c'est celui de la session pied de
#   mât ; le module de roulage n'a donc plus ni pied de mât ni mannequin (paramètre rolling_only) ;
# - Steven fait son étude de placement sur CET assemblage.
#
# CE QU'IL GARANTIT
# - model/dirtWing-ensemble.sc contient deux composants liés, en mode souple : leurs liaisons restent actives ;
# - le pied de mât est fixé sur la planche, axe du fût à asm_foot_ahead devant l'axe de roue en croisière, posé
#   à la hauteur du bossage de la planche à cet endroit ;
# - le bras oscillant se pilote dans l'assemblage sans déplacer le pied de mât.
# CE QU'IL CONSTATE (sans échouer) : les collisions croisées entre les deux moitiés, bras en détente, en
# croisière, à mi-compression et en compression complète. Ce sont des résultats à présenter à Steven.
# PAS ENCORE DEDANS : embase large sous le fût, perçage et renvoi du brin, brin relié aux talons.
#
# Repère de l'assemblage = celui du module de roulage (X avant, Y gauche, Z haut, origine au contact de la roue).
# Le fichier du pied de mât a son origine au centre du socle, sur le dessus du pont (fiche docs/INTERFACE_PIED_DE_MAT.md).
import math
import os
import sys

import dw_common as dw
import dw04_pod
import dw_rods

sc = dw.sc
ROLLING = dw.MODEL                                                             # le modèle choisi par DIRTWING_MODEL
FOOT = os.path.join(dw.MODEL_DIR, "theoric", "siege-selle-9.sc")       # livraison de Skippy du 2026-12-27 (échange 233) : puits à galets, mât avancé de 30 mm ; siege-selle-7.sc avant
OUT = os.path.join(dw.MODEL_DIR, "dirtWing-ensemble.sc")
PARTS = (("asm-roulage", ROLLING), ("asm-pied", FOOT))
J = "asm-j-pied"
FOOT_DECK_Z = -276.0                           # dans le fichier de Skippy : origine sur l'axe du fût, dessus du pont à Z -276
# gabarits provisoires de Skippy (sa planche, sa roue, son bras) : masqués et hors des constats ; ses nageoires restent
TEMPLATES = ("sa-pont-dalle", "sa-pont-palier", "sa-roue-", "sa-pivot-bras")


def occurrence(d, name):
    """Nom d'occurrence (« nom:n ») d'un composant posé à la racine de l'assemblage."""
    return next(c["name"] for c in d.call("component.list")["components"][0]["children"] if c["name"].startswith(name + ":"))


def main():
    # verrou de coopération : tant que model/dw12.hold existe, l'un des deux fichiers liés est en cours de régénération
    # (le pied de mât par Skippy, par exemple) et l'assemblage ne doit pas être refait
    hold = os.path.join(dw.MODEL_DIR, "dw12.hold")
    if os.path.exists(hold):
        print("dw12_assembly : EN ATTENTE, verrou {} present ({}) ; rien n'est fait".format(hold, open(hold, encoding="utf-8").read().strip()))
        return 2
    c = dw.Checks()
    for _, path in PARTS:
        if not os.path.exists(path):
            print("Modele absent :", path)
            return 1
    with sc.headless(design=ROLLING, allow_paths=[dw.MODEL_DIR]) as d:
        v = dw.values(d)
        b = dw.bodies(d)
    if v.get("rolling_only", 0) < 0.5 or [x for x in b if x.startswith(("dw-mast-", "dw-pilot-"))]:
        print("Le module de roulage porte encore un pied de mat ou un mannequin : rolling_only = 1, puis dw06 et dw08.")
        return 1
    arm = dw_rods.Rods(v)
    g = dw04_pod.layout(v, arm)
    ths, cruise = dw04_pod.poses(v, arm, 9)
    ahead = v["asm_foot_ahead"]
    u = g["u_m"] + ahead
    # dessus du pont en croisière (châssis en échelle : plus de bossage) : axe de roue, puis dessous et épaisseur de la planche
    deck = v["wheel_axle_z"] + v["swing_axle_below_cruise"] + v["pod_thickness"]
    z = deck - FOOT_DECK_Z
    with sc.headless(design=None, allow_paths=[dw.MODEL_DIR]) as d:
        d.call("component.insert_design", path=ROLLING, name=PARTS[0][0], structure=True)
        r = d.call("component.insert_design", path=FOOT, name=PARTS[1][0], structure=True, translate=[ahead, 0.0, z])
        ghosts = [x for x in r["bodies"] if x.startswith(TEMPLATES)]
        foot = [x for x in r["bodies"] if not x.startswith(TEMPLATES)]
        d.call("browser.visibility", items=ghosts, visible=False)
        for name, _ in PARTS:
            d.call("component.link_mode", component=name, occurrence=occurrence(d, name), flexible=True)
        mine = [x for x in dw.bodies(d) if x.startswith("dw-")]
        c.true("deux modeles inseres par lien", len(mine) > 20 and len(foot) > 50, "module de roulage {} corps, pied de mat {} corps".format(len(mine), len(foot)))
        # le pied de mât est fixé sur la planche : sa pièce fixe (sa-pied) est rendue solidaire du pod
        d.call("joint.as_built", type="rigid", a="dw-pod", b="sa-pied", name=J)
        jl = dw.joints(d)
        names = set(jl["by_name"])
        c.true("les liaisons des deux modeles restent actives dans l'assemblage", {"dw-j-pivot", "dw-j-wing-l", "dw-j-wing-r", "sa-montee", "sa-lacet"} <= names,
               "{} liaisons".format(len(names)))
        c.true("aucun conflit de liaison", not jl.get("conflicts"), str(jl.get("conflicts"))[:300])
        socle = dw.center(d, "sa-pied")
        bb = dw.bodies(d)
        box = dw.bbox(bb["sa-pied-fut"])
        c.equal("le fut est a asm_foot_ahead devant l'axe de roue, dans le plan median", [(box[0] + box[3]) / 2, (box[1] + box[4]) / 2], [ahead, 0.0], 1.0)
        c.equal("le pont de Skippy (gabarit) tombe sur le dessus de mes longerons", dw.bbox(bb["sa-pont-dalle-g"])[5], deck, 1.0)
        fin, rail = dw.bbox(bb["sa-pont-nageoire-g"]), dw.bbox(bb["dw-frame-rail-l"])
        c.true("la nageoire gauche part du flanc du longeron, sans descendre sous la planche", abs(fin[1] - rail[4]) < 0.6 and fin[2] >= rail[2] - 0.6,
               "nageoire de Y {:.1f}, Z {:.1f} a {:.1f} ; longeron jusqu'a Y {:.1f}, Z {:.0f} a {:.0f}".format(fin[1], fin[2], fin[5], rail[4], rail[2], rail[5]))
        # le bras oscillant se pilote, le pied de mât ne bouge pas
        w0 = dw.center(d, "dw-wheel")
        rr = d.call("joint.drive", joint="dw-j-pivot", value=ths[-1] - cruise, quiet=True)
        w1, s1 = dw.center(d, "dw-wheel"), dw.center(d, "sa-pied")
        c.true("le bras oscillant se pilote dans l'assemblage", rr.get("moved", True) and abs(w1[2] - w0[2]) > 100.0, "la roue monte de {:.0f} mm".format(w1[2] - w0[2]))
        c.true("le pied de mat reste fixe sur la planche", math.dist(socle, s1) < 1e-6, "deplacement {:.4f} mm".format(math.dist(socle, s1)))
        print("CONSTATS, collisions entre les deux moities (pilote en posture de croisiere) :")
        for th in (ths[0], cruise, (cruise + ths[-1]) / 2, ths[-1]):
            d.call("joint.drive", joint="dw-j-pivot", value=th - cruise, quiet=True)
            hh = sorted(((i["volume_mm3"], i["a"], i["b"]) for i in d.call("inspect.interference", bodies=foot, against=mine)["interferences"] if i["volume_mm3"] > 1), reverse=True)
            print("  bras a {:+.1f} deg : {} contact(s), {:.1f} cm3 ; {}".format(th, len(hh), sum(h[0] for h in hh) / 1e3,
                                                                              " ; ".join("{} / {} {:.1f} cm3".format(h[1], h[2], h[0] / 1e3) for h in hh[:12])))
        d.call("joint.drive", joint="dw-j-pivot", value=0.0)
        c.true("retour a la pose de croisiere", math.dist(dw.center(d, "dw-wheel"), w0) < 1e-6, "")
        if not c.failures:
            d.call("file.save", path=OUT)
            dw.screenshot(d, "dw12_ensemble_iso.png", view="iso")
    print("Assemblage : fut a {:.0f} mm devant l'axe de roue [H], pont a Z {:.0f} ; pied de mat {} ; fichier {}".format(ahead, deck, os.path.basename(FOOT), os.path.basename(OUT)))
    return c.summary("dw12_assembly")


if __name__ == "__main__":
    sys.exit(main())
