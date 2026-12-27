# DirtWing — étude st44 : CHÂSSIS EN ÉCHELLE de la planche (Python pur, aucun modèle).
# Usage : py -3.13 cad/solidcraft/studies/st44_ladder_frame.py
#
# DÉCISION Steven 2026-12-27 (échange 174) : « Châssis en échelle carbone et aluminium robuste léger et réparable ».
# Deux longerons creux en carbone à la place des bandes pleines (43 x 60, Y 122 à 165), traverses et platines en
# aluminium boulonnées aux points d'effort, panneaux démontables. L'étude chiffre la masse et la tenue des longerons
# pour deux épaisseurs de paroi, avant toute reprise de dw04_pod.
#
# Hypothèses [H] : tube tressé carbone / époxy, densité 1,55 ; module en long 60 GPa, cisaillement 25 GPa (fibres à
# +/-45°) ou 5 GPa (tissu 0/90) ; aluminium 2,70 ; panneaux sandwich fins 1,0 kg/m2. Efforts : poids du pilote sur une
# seule nageoire 1 900 N (enveloppe de Skippy), à 200 mm du longeron ; moment du pied de mât 530 N.m ; brin 6 kN.
import math

W, H = 43.0, 60.0                    # section extérieure du longeron
LENGTH = 1763.0                      # X -817 à 946
SPAN = 1023.0                        # ouverture du bras et de la roue : aucune traverse possible entre X -621 et 402
GAUGE = 287.0                        # entraxe des deux longerons
E, G45, G090, RHO = 60e3, 25e3, 5e3, 1.55e-6
LOAD, LEVER, M_MAST, CABLE = 1900.0, 200.0, 530e3, 6000.0
PLATES = (("traverse de queue et joues du renvoi", 330 * 60 * 4 + 2 * 80 * 60 * 4), ("deux platines de pivot du bras", 2 * 120 * 110 * 5),
          ("platine du pied de mat, ajouree de 40 %", 330 * 160 * 5 * 0.6), ("platines des pivots d'ailes", 2 * 100 * 60 * 4), ("traverse de nez", 330 * 40 * 3))
PANELS = 2 * (0.544 * 0.33) + 2 * (0.196 * 0.33)      # m2 : dessus et dessous du caisson avant et de la queue


def rail(t):
    area = W * H - (W - 2 * t) * (H - 2 * t)
    inertia = (W * H ** 3 - (W - 2 * t) * (H - 2 * t) ** 3) / 12
    a_mid, per = (W - t) * (H - t), 2 * (W + H - 2 * t)
    return area, inertia, a_mid, 4 * a_mid ** 2 * t / per


def main():
    alu = sum(v for _, v in PLATES) * 2.70e-6
    print("st44 - chassis en echelle : longerons {:.0f} x {:.0f}, longueur {:.0f}, portee libre {:.0f} mm".format(W, H, LENGTH, SPAN))
    for t in (1.5, 2.0, 2.5):
        area, inertia, a_mid, j = rail(t)
        m_rails = 2 * area * LENGTH * RHO
        bend = LOAD * SPAN / 4 * (H / 2) / inertia
        sag = LOAD * SPAN ** 3 / (48 * E * inertia)
        torque = LOAD * LEVER
        tau = torque / (2 * a_mid * t)
        tw45, tw090 = (math.degrees((torque / 2) * (SPAN / 2) / (g * j)) for g in (G45, G090))
        k = 24 * E * inertia * (GAUGE / 2) ** 2 / SPAN ** 3 + 2 * G45 * j / SPAN        # raideur de torsion d'ensemble, N.mm/rad
        print("  paroi {:.1f} mm : longerons {:.2f} kg ; flexion {:.0f} MPa, fleche {:.1f} mm ; torsion {:.0f} MPa, vrillage {:.1f} deg (+/-45) ou {:.1f} deg (0/90) ; "
              "torsion d'ensemble {:.1f} deg sous {:.0f} N.m ; brin : {:.0f} MPa en long".format(
                  t, m_rails, bend, sag, tau, tw45, tw090, math.degrees(M_MAST / k), M_MAST / 1e3, CABLE / area))
    print("  aluminium : {:.2f} kg".format(alu) + " (" + ", ".join("{} {:.0f} g".format(n, v * 2.70e-3) for n, v in PLATES) + ")")
    print("  panneaux demontables : {:.2f} m2, {:.2f} kg ; visserie et inserts 0,30 kg ; carenage de nez 0,15 kg [H]".format(PANELS, PANELS * 1.0))
    for t in (1.5, 2.0):
        print("  TOTAL paroi {:.1f} mm : {:.1f} kg".format(t, 2 * rail(t)[0] * LENGTH * RHO + alu + PANELS + 0.45))


if __name__ == "__main__":
    main()
