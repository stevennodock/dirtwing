"""st53 — Étude (temps 2, calcul seul) : JONCTION DES AILES AVEC LE BRIN COMMUN, trois montages comparés.

Décisions de Steven, 2026-12-27 : un seul brin et un seul ressort pour la roue, les ailes et le pied de mât ; talons
d'ailes de 100 mm ; la butée des lames est acceptée quand tout se cumule, avec un tampon ; la règle 60 / 40 n'est plus
tenue (relayé par la session pied de mât, échange 202). Loi du brin (session pied de mât, calcul seul) : 3,66 kN en
croisière, 7,3 kN lames à fond ; le frottement compte : limiter les renvois.
Le brin a deux bouts, tous deux pris : les lames (dans le pied de mât) et le talon de la roue. Les ailes doivent donc
s'insérer entre les deux. Trois montages :
  M1  POULIE MOBILE : le brin fait demi-tour sur une poulie portée par le palonnier des ailes ;
  M2  ROUE EN POULIE MOBILE : le brin fait demi-tour sur une poulie au talon de la roue et finit sur le palonnier ;
  M3  BALANCIER : le brin finit sur un balancier ; un bras du balancier tire le brin de la roue, l'autre le palonnier.
Hypothèses [H] : 2 % de perte par renvoi à 90 deg, 4 % par demi-tour ; trajet de roue de st46 (cinq renvois).
"""
T_CRUISE, T_MAX = 3660.0, 7300.0
HEEL_LEVER, CONE_LEVER = 93.0, 600.0        # moyennes sur le débattement (st48 : 87 à 100 mm, 583 à 616 mm)
WHEEL_STROKE, WHEEL_LEVER = 93.0, 114.0     # brin pris par la roue, levier du talon 2 en croisière
WING_SWEEP = 0.5                            # course de la tête d'un talon = 0,5 x longueur du talon (30 deg)
BASE_TURNS = 5                              # R, B1, B2, C1, C2


def row(name, heel, t_heel, strand_both, wheel_factor, turns90, turns180, note):
    """t_heel : tension dans le brin d'UN talon d'aile, en part de la tension T du brin commun.
    wheel_factor : effort au talon de roue en part de T (1 = aujourd'hui) ; le levier du talon se divise d'autant."""
    lever = HEEL_LEVER * heel / 100.0
    cone = [t * t_heel * lever / CONE_LEVER for t in (T_CRUISE, T_MAX)]
    loss = 2.0 * turns90 + 4.0 * turns180
    print("  {:28s} talon {:3.0f} mm | cone {:3.0f} N en croisiere, {:4.0f} N lames a fond | brin pris : {:3.0f} mm (deux ailes), {:3.0f} (une) | "
          "talon de roue : levier {:3.0f} mm, {:.1f} kN | pertes {:2.0f} % | {}".format(
              name, heel, cone[0], cone[1], strand_both, strand_both / 2, WHEEL_LEVER / wheel_factor, T_MAX * wheel_factor / 1e3, loss, note))


def main():
    print("st53 - jonction des ailes avec le brin commun ; cumul roue + ailes a plat en fin de ligne (roue {:.0f} mm)".format(WHEEL_STROKE))
    for heel in (100.0, 50.0):
        s = WING_SWEEP * heel
        row("M1 poulie mobile", heel, 1.0, 2 * s, 1.0, BASE_TURNS, 2, "un demi-tour mobile et un demi-tour fixe en plus sur le brin")
        row("M2 roue en poulie mobile", heel, 0.5, s, 2.0, BASE_TURNS + 2, 1, "retour par l'autre longeron : chassis charge des deux cotes")
        row("M3 balancier 50 / 50", heel, 0.25, s / 2, 0.5, BASE_TURNS, 0, "aucun renvoi en plus ; talon de roue deux fois plus long")
        row("M3 balancier 67 / 33", heel, 1 / 6, s / 3, 2 / 3, BASE_TURNS, 0, "aucun renvoi en plus ; talon de roue une fois et demie plus long")
    print("  rappel : la roue prend {:.0f} mm dans tous les montages (son talon est adapte a l'effort qu'il recoit)".format(WHEEL_STROKE))
    print("st53 : calcul seul, rien n'est enregistre")


if __name__ == "__main__":
    main()
