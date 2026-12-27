# DirtWing / SolidCraft — espace de paramètres du modèle.
# Usage : py -3.13 cad/solidcraft/dw01_parameters.py
# Ré-exécutable. La table PARAMS est la SOURCE DE VÉRITÉ des cotes du modèle 3D
# (le modèle Fusion 360 avait été construit en direct, sans script : ses User
# Parameters sont repris ici d'après docs/CONVERSATION_CONTEXT_202602*.md et
# l'état relevé le 2026-02-19).
# Code de sortie 0 si tout est posé et si les dérivés ont la valeur attendue.
#
# REPÈRE SolidCraft (Z vertical natif) : X vers l'AVANT, Y vers la GAUCHE, Z vers le HAUT.
# Dessous du châssis à Z = 0. Conversion depuis Fusion (Y vertical, Z latéral, droite = Z+) :
#   (X, Y, Z) SolidCraft = (X_fusion, -Z_fusion, Y_fusion)
# Repère direct, sans miroir. C'est aussi le repère des livrables (ASSY-005 : X AV+, Y G+).

import sys

import dw_common as dw

# (nom, unité, expression, commentaire). Longueurs en mm, angles en deg, "" = sans unité.
PARAMS = [
    # --- châssis arrière (ex-pod v5, super-ellipse coupée à l'avant) ---
    ("pod_length", "mm", "1528", "Longueur de la super-ellipse du pod v5 (contour d'origine)"),
    ("pod_width", "mm", "381", "Largeur du pod"),
    ("pod_height", "mm", "83.2", "Epaisseur du pod"),
    ("pod_n", "", "2.5", "Exposant de la super-ellipse du contour"),
    ("pod_front_x", "mm", "0", "Coupe avant du pod : seul l'arriere est conserve (etat Fusion du 2026-02-19)"),
    ("slot_length", "mm", "817", "Longueur de la fente de roue (super-ellipse)"),
    ("slot_width", "mm", "130", "Largeur de la fente de roue"),
    ("slot_n", "", "4", "Exposant de la super-ellipse de la fente"),
    ("slot_offset_x", "mm", "14.35", "Centre de la fente en X (enveloppe de la roue)"),
    ("slot_clearance_ar", "mm", "150", "Matiere conservee derriere la fente"),
    ("pod_center_x", "mm", "pod_length / 2 - slot_length / 2 - slot_clearance_ar + slot_offset_x",
     "Centre de la super-ellipse du pod : le pod grandit par l'avant"),
    # --- cantilever (fourche oscillante) ---
    ("cant_pivot_x", "mm", "-382", "Axe pivot du cantilever en X"),
    ("cant_pivot_z", "mm", "pod_height / 2", "Axe pivot a mi-hauteur du pod (decision du 2026-02-17)"),
    ("cant_arm_length", "mm", "399", "Entraxe pivot - axe de roue"),
    ("cant_fork_gap", "mm", "60", "Passage libre entre les brins de la fourche"),
    ("cant_fork_prong_w", "mm", "18", "Largeur d'un brin"),
    ("cant_fork_spread", "mm", "cant_fork_gap + 2 * cant_fork_prong_w", "Largeur hors tout de la fourche"),
    ("cant_fork_split_x", "mm", "75", "Distance du pivot a la separation des brins"),
    ("cant_fork_thickness", "mm", "25", "Epaisseur (verticale) de la fourche"),
    ("cant_pivot_boss_r", "mm", "22", "Rayon du bossage de pivot"),
    ("cant_pivot_hole_r", "mm", "8", "Rayon du percage de pivot"),
    ("cant_angle_min", "deg", "-15", "Butee du pivot (limites du joint Fusion Revolute_ArmPivot_AR)"),
    ("cant_angle_max", "deg", "25", "Butee du pivot, sens roue vers le bas"),
    # --- monowheel 25 pouces (prototype : disques) ---
    ("wheel_radius_tire", "mm", "317.5", "Rayon exterieur du pneu (25 pouces)"),
    ("wheel_radius_rim", "mm", "250", "Rayon de la jante"),
    ("wheel_width", "mm", "50", "Largeur du pneu (prototype Fusion ; les livrables disent 100)"),
    ("wheel_rim_width", "mm", "35", "Largeur de la jante"),
    ("wheel_axle_d", "mm", "20", "Diametre de l'axe de roue"),
    ("wheel_axle_length", "mm", "cant_fork_spread", "Longueur de l'axe de roue"),
    # --- bras de carre V7 (patte de dinosaure) ---
    ("bdc_pivot_x", "mm", "-401", "Pivot des bras de carre en X (Fusion : different du pivot cantilever)"),
    ("bdc_pivot_z", "mm", "0", "Pivot des bras de carre en Z"),
    ("bdc_arm_length", "mm", "1912", "Longueur du bras selon X"),
    ("bdc_droop", "mm", "120", "Fleche maximale de la ligne moyenne"),
    ("bdc_upturn", "mm", "40", "Remontee en bout de bras"),
    ("bdc_inflection", "", "0.65", "Abscisse reduite du point bas"),
    ("bdc_angle_min", "deg", "-45", "Butee basse du bras : repos, 35-45 deg sous l'horizontale (COMP-004 SC-004.2)"),
    ("bdc_angle_max", "deg", "10", "Butee haute du bras : sag, 5-10 deg au-dessus de l'horizontale"),
    ("bdc_axle_d", "mm", "12", "Diametre de l'axe traversant du cone"),
    ("bdc_axle_length", "mm", "208", "Longueur de l'axe traversant"),
    ("bdc_axle_inset", "mm", "12", "Depart de l'axe en dedans de la ligne moyenne du bras"),
    ("cone_small_d", "mm", "268.4", "Petit diametre du cone (cote exterieur)"),
    ("cone_large_d", "mm", "313.28", "Grand diametre du cone (cote interieur)"),
    ("cone_axial_length", "mm", "176", "Longueur axiale du cone"),
    ("cone_offset", "mm", "10", "Jeu lateral entre la ligne moyenne du bras et le cone"),
    ("cone_wall", "mm", "3", "Epaisseur de paroi du cone"),
    ("cone_hub_d", "mm", "40", "Diametre du moyeu"),
    ("cone_spoke_t", "mm", "8", "Epaisseur d'un rayon"),
    ("cone_spoke_band", "mm", "20", "Largeur axiale de chaque couronne de rayons conservee"),
    ("cone_spoke_count", "", "6", "Nombre de rayons"),
]


def expected(v):
    """Dérivés recalculés en Python pur : test de fidélité des expressions."""
    return {
        "pod_center_x": v["pod_length"] / 2 - v["slot_length"] / 2
                        - v["slot_clearance_ar"] + v["slot_offset_x"],
        "cant_pivot_z": v["pod_height"] / 2,
        "cant_fork_spread": v["cant_fork_gap"] + 2 * v["cant_fork_prong_w"],
        "wheel_axle_length": v["cant_fork_gap"] + 2 * v["cant_fork_prong_w"],
    }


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
            # valeurs repères de l'état Fusion du 2026-02-19
            c.equal("pod_center_x (Fusion : 219.85)", v["pod_center_x"], 219.85)
            c.equal("arriere du pod (Fusion : -544.15)", v["pod_center_x"] - v["pod_length"] / 2, -544.15)
            c.equal("cant_pivot_z (Fusion : 41.6)", v["cant_pivot_z"], 41.6)
        dw.save(d)

    print("Parametres : {} crees, {} modifies, {} erreurs".format(
        len(created), len(changed), len(errors)))
    for line in changed + errors:
        print("  " + line)
    return c.summary("dw01_parameters") or (1 if errors else 0)


if __name__ == "__main__":
    sys.exit(main())
