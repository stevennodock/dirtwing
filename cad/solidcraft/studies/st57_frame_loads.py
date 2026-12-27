"""st57 — Étude (temps 2, calcul seul) : EFFORTS DU CÂBLE DANS LE CHÂSSIS et consolidation, balancier 75 / 25.

Positions de l'étude st56 (2e passe). Tension de dimensionnement du brin commun : 12 kN (15,5 kN à l'extrême), données
de la session pied de mât. [H] : module en long d'une tresse carbone à +/-45 deg pris à 17 GPa, pli unidirectionnel à
120 GPa, aluminium 7075 admis à 300 MPa. Ordres de grandeur à la main, pas un calcul par éléments finis.
"""
import math

K = 0.75
RAIL_W, RAIL_H, WALL, RAIL_LEN = 43.0, 60.0, 2.0, 1582.0
E_BRAID, E_UD, SIGMA_ALU = 17000.0, 120000.0, 300.0
Y_IN = 122.0                                  # face intérieure des longerons
Y_WHEEL, Y_WING = (30.0 + 128.0) / 2, -45.0   # milieux des poulies de nez
X_PLATE, X_NOSE, X_TAIL = 610.0, 920.0, -787.0


def main():
    for t in (12.0, 15.5):
        wheel, wing = K * t, (1 - K) * t
        span = 2 * Y_IN
        a1, a2 = Y_IN - Y_WHEEL, Y_IN - Y_WING
        left = (2 * wheel * (span - a1) + 2 * wing * (span - a2)) / span
        right = 2 * wheel + 2 * wing - left
        moment = max(left * a1, right * (span - a2))                       # N.m (kN x mm)
        print("Tension {:.1f} kN : chape sous le socle {:.1f} kN ; poulie de nez roue {:.1f} kN, ailes {:.1f} kN ; poulies de queue {:.1f} kN".format(
            t, t * math.sqrt(2), 2 * wheel, 2 * wing, wheel * math.sqrt(2)))
        print("  traverse de nez : appui gauche {:.1f} kN, droit {:.1f} kN, moment {:.0f} N.m".format(left, right, moment))
        bw, bh, bt = 30.0, 40.0, 3.0
        i_t = (bw * bh ** 3 - (bw - 2 * bt) * (bh - 2 * bt) ** 3) / 12
        print("  tube alu 40 x 30 x 3 : {:.0f} MPa (admis {:.0f}) ; masse {:.2f} kg".format(moment * 1e3 / (i_t / (bh / 2)), SIGMA_ALU, (bw * bh - (bw - 2 * bt) * (bh - 2 * bt)) * span * 2.81e-6))
        c_nose_l, c_long_l, c_long_r = left, left - t / 2, right - t / 2
        print("  compression des longerons : gauche {:.1f} kN du nez au pied de mat, {:.1f} kN du pied de mat a la queue ; droit {:.1f} puis {:.1f} kN".format(c_nose_l, c_long_l, right, c_long_r))
        i_v = (RAIL_W * RAIL_H ** 3 - (RAIL_W - 2 * WALL) * (RAIL_H - 2 * WALL) ** 3) / 12
        length = X_PLATE - X_TAIL
        for ud in (0.0, 0.5, 1.0):
            ei = E_BRAID * i_v + E_UD * 2 * RAIL_W * ud * (RAIL_H / 2 + ud / 2) ** 2
            pcr = math.pi ** 2 * ei / length ** 2 / 1e3
            print("    plis en long de {:.1f} mm dessus et dessous : flambage vertical a {:.0f} kN (marge x{:.1f}) ; masse ajoutee {:.2f} kg les deux longerons".format(
                ud, pcr, pcr / c_long_l, 4 * RAIL_W * ud * RAIL_LEN * 1.55e-6))
    print("Semelles UHMW 43 x 1582 x 3 : {:.2f} kg les deux".format(2 * 43 * 1582 * 3 * 0.94e-6))
    print("st57 : calcul seul")


if __name__ == "__main__":
    main()
