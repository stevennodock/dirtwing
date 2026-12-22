# DirtWing / SolidCraft — espace de paramètres du modèle (conception reprise le 2026-12-21).
# Usage : py -3.13 cad/solidcraft/dw01_parameters.py
# Ré-exécutable. La table PARAMS est la SOURCE DE VÉRITÉ des cotes du modèle 3D. Elle
# grandit avec la conception, sous-ensemble par sous-ensemble, en remontant de la roue
# vers l'aile : roue -> bras oscillant -> pod -> bras d'équilibrage -> lames et poulies ->
# pied de mât -> aile. Chaque cote porte sa justification en commentaire.
# Code de sortie 0 si tout est posé et si les dérivés ont la valeur attendue.
#
# REPÈRE (Z vertical natif SolidCraft) : X vers l'AVANT, Y vers la GAUCHE, Z vers le HAUT.
# ORIGINE : le point de contact de la monowheel avec le sol. Sol à Z = 0, plan médian Y = 0,
# axe de roue à la verticale de l'origine.

import sys

import dw_common as dw

# (nom, unité, expression, commentaire). Longueurs en mm, angles en deg, "" = sans unité.
PARAMS = [
    # --- monowheel : roue ARRIERE de motocross, jante alu 19 x 2.15, pneu sable 110/90-19 ---
    # Decision de Steven (2026-12-21) : la roue de fat bike est trop fragile pour les chocs.
    # Roue arriere type Yamaha YZ (jante alu a rayons), SANS disque de frein ni flasque de
    # freinage (ni couronne : pas de transmission), pneu sable robuste (Michelin StarCross Sand).
    ("wheel_tire_d", "mm", "690", "TYPIQUE - diametre exterieur d'un pneu cross 110/90-19 (483 + 2 x 99, crampons en plus) ; A MESURER"),
    ("wheel_tire_w", "mm", "110", "NOMINAL - largeur de section du 110/90-19 ; A MESURER gonfle"),
    ("wheel_rim_d", "mm", "483", "NORME - diametre nominal d'une jante de 19 pouces"),
    ("wheel_rim_w", "mm", "73", "TYPIQUE - largeur hors tout d'une jante 2.15 (54,6 entre rebords) ; A MESURER"),
    ("wheel_hub_w", "mm", "150", "ESTIME - largeur du moyeu arriere nu, sans entretoises ; A MESURER sur la roue"),
    ("wheel_hub_d", "mm", "60", "ESTIME - diametre du corps de moyeu ; A MESURER"),
    ("wheel_hub_flange_d", "mm", "100", "ESTIME - diametre des flasques a rayons du moyeu ; A MESURER"),
    ("wheel_axle_d", "mm", "25", "TYPIQUE - axe de roue arriere de motocross moderne ; A MESURER (22 sur les anciens modeles)"),
    ("wheel_axle_z", "mm", "wheel_tire_d / 2", "Hauteur de l'axe de roue : la roue est posee sur le sol Z = 0"),
    # --- lames et cames : ce que le bras doit loger (le reste des cotes de lame : dw_blade.DEFAULT) ---
    ("blade_pin_height", "mm", "80", "DECISION Steven 2026-12-22 - axe de la chape de bout de lame, distance a la fibre moyenne de la lame"),
    ("blade_pin_inset", "mm", "60", "DECISION Steven 2026-12-22 (chape intermediaire) - recul de l'axe de chape depuis le bout de lame"),
    ("cam_axle_d", "mm", "18", "CHOIX Claude a valider - axe dedie des cames (variante B retenue par Steven)"),
    # --- bras oscillant : treillis carbone en U, chapes alu moulees (geometrie : dw_arm.py) ---
    ("swing_pivot_z", "mm", "250", "HYPOTHESE - hauteur du pivot du bras sur la planche, pose statique ; a fixer avec le pod"),
    ("swing_arm_depth", "mm", "70", "DECISION Steven 2026-12-22 (bras conventionnel) - membrure basse sous la ligne axe de roue - pivot"),
    ("swing_axle_height_ratio", "", "0.5", "DECISION Steven 2026-12-22 - hauteur du U a l'axe de roue, en part de sa pleine hauteur"),
    ("swing_panel_inner_y", "mm", "92", "Plan du panneau interieur : demi-moyeu 75 + 17 (entretoise et demi-chape)"),
    ("swing_bay", "mm", "150", "Longueur visee d'une maille du treillis"),
    ("swing_lug", "mm", "45", "De l'axe de roue au premier noeud du treillis"),
    ("swing_chord_d", "mm", "16", "Membrures carbone : diametre exterieur"),
    ("swing_chord_wall", "mm", "1.5", "Membrures carbone : epaisseur de paroi"),
    ("swing_web_d", "mm", "10", "Montants, diagonales, traverses carbone : diametre exterieur"),
    ("swing_web_wall", "mm", "1", "Montants, diagonales, traverses carbone : epaisseur de paroi"),
    ("swing_tie_clear", "mm", "10", "Jeu mini entre le fond du U et les cames"),
    ("swing_cam_s0", "mm", "45", "Distance mini de l'axe de roue a l'axe de la came fixe, le long du bras"),
    ("swing_cam_flange", "mm", "3", "Joue des pistes de came au-dela du profil"),
    ("swing_cam_side_gap", "mm", "3", "Jeu lateral lame / piste de came"),
    ("swing_flange_t", "mm", "2", "Flasque de guidage de la came mobile : epaisseur"),
    ("swing_flange_gap", "mm", "3", "Entre une joue de piste et le flasque voisin (passage du cable de tirage)"),
    ("swing_flange_lip", "mm", "3", "Le flasque depasse la piste de tirage de cette valeur"),
    ("swing_flange_overlap", "mm", "12", "Hauteur de membrure couverte par le flasque"),
    ("swing_ptfe_t", "mm", "1.5", "Bande de teflon collee sur le flanc interieur des membrures de guidage"),
    ("swing_guide_play", "mm", "0.3", "Jeu de fonctionnement flasque / teflon"),
    ("swing_pass_clear", "mm", "5", "Jeu mini entre un cable de tirage et la came qu'il survole"),
    ("swing_cable_d", "mm", "2.5", "Cables Dyneema (SPEC-001)"),
    ("swing_pivot_d", "mm", "20", "HYPOTHESE - axe de pivot du bras sur la planche"),
    ("swing_pass_axle_d", "mm", "12", "HYPOTHESE - axe des reas de passage, au-dessus du pivot"),
    ("swing_lug_skin", "mm", "3", "Chape moulee : peau d'une demi-coquille (mini d'un moulage alu par gravite)"),
    ("swing_lug_t", "mm", "swing_chord_d + 2 * swing_lug_skin", "Chape moulee : epaisseur totale, les tubes sont pris entre les deux peaux"),
    ("swing_lug_wall", "mm", "4", "Chape moulee : paroi de pourtour"),
    ("swing_lug_boss", "mm", "6", "Chape moulee : matiere autour d'un alesage d'axe"),
    ("swing_lug_rib_h", "mm", "3", "Chape moulee : hauteur de la nervure de pourtour au-dessus de la peau"),
    ("swing_lug_rib_w", "mm", "5", "Chape moulee : matiere mini entre deux lumieres, et autour des bossages"),
    ("swing_lug_window_min", "mm", "5", "Chape moulee : plus petit rayon de lumiere d'allegement"),
    ("swing_lug_window_max", "mm", "30", "Chape moulee : plus grand rayon de lumiere d'allegement"),
    ("swing_screw_d", "mm", "5", "Vis d'assemblage des deux demi-coquilles (M5)"),
]


def expected(v):
    """Dérivés recalculés en Python pur : test de fidélité des expressions."""
    return {"wheel_axle_z": v["wheel_tire_d"] / 2,
            "swing_lug_t": v["swing_chord_d"] + 2 * v["swing_lug_skin"]}


def main():
    c = dw.Checks()
    with dw.open_model() as d:
        created, changed, errors = dw.set_parameters(d, PARAMS)
        v = dw.values(d)
        c.true("tous les parametres poses", not errors and all(p[0] in v for p in PARAMS),
               "{} dans la table, {} dans le modele".format(len(PARAMS), len(v)))
        if not errors:
            for name, target in expected(v).items():
                c.equal(name, v[name], target)
        if not c.failures:
            dw.save(d)

    print("Parametres : {} crees, {} modifies, {} erreurs".format(
        len(created), len(changed), len(errors)))
    for line in changed + errors:
        print("  " + line)
    return c.summary("dw01_parameters")


if __name__ == "__main__":
    sys.exit(main())
