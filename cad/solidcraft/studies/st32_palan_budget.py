# DirtWing — étude st32 : BUDGET DU PALAN DE COMPRESSION entre le brin du pied de mât et le talon du bras oscillant.
# Usage : py -3.13 cad/solidcraft/studies/st32_palan_budget.py      (Python pur, n'ouvre ni n'écrit aucun modèle)
#
# Question (échange 135, avant de placer la moindre poulie) : le brin unique du pied de mât peut-il porter la roue
# sur toute sa course, et avec quel rapport de palan ? Deux contraintes tirent en sens contraire :
# - la COURSE : le talon du bras parcourt 163 mm de la croisière à la compression complète, le brin n'offre que
#   95 mm en croisière (fiche docs/INTERFACE_PIED_DE_MAT.md, session pied de mât ; 60 mm dans la première version) ;
# - l'EFFORT : en croisière le brin doit équilibrer la charge de la roue par le talon de 200 mm.
#
# Données de la fiche d'interface (session pied de mât, pilote de 95 kg, posture de croisière) : tension du brin
# 3 656 N sans tirage, 4 989 N à 60 mm, 5 696 N à 96 mm de brin tiré ; interpolation linéaire entre les points donnés.
# Hypothèses de cette étude, marquées [H] : portance de l'aile 40 % du poids du pilote (celle de st26), masse de
# la machine 20 kg, tout le poids porté par la roue centrale (les cônes ne portent presque rien), tendon
# perpendiculaire au talon (cas le plus favorable), descente lente, sans frottement.
import math

G = 9.81
PILOT, LIFT, MACHINE = 95.0, 0.40, 20.0            # kg, part du poids portée par l'aile [H], kg [H]
ARM, HEEL = 600.0, 200.0                           # mm : bras oscillant, talon coudé (dw01 : swing_heel_len)
CRUISE, FULL, DROOP = -23.3, 23.3, -39.0           # deg : angles du bras par rapport au pont
# Loi du brin en croisière (session pied de mât, 26 décembre) : (brin tiré mm, tension N). CORRECTION de l'échange 136 :
# les « 60 mm disponibles » de la première version n'étaient que la fin du premier tableau, pas une limite ; le brin
# peut être tiré jusqu'à 95 mm en croisière (lames à 499 MPa pour 500 admis, sans butée).
LAW = ((0.0, 3656.0), (60.0, 4989.0), (64.0, 5071.0), (80.0, 5389.0), (96.0, 5696.0))
S_MAX = 95.0
T0 = LAW[0][1]


def tension(s):
    for (s0, t0), (s1, t1) in zip(LAW, LAW[1:]):
        if s <= s1:
            return t0 + (t1 - t0) * (s - s0) / (s1 - s0)
    return LAW[-1][1]


def pulled(t):
    """Brin tiré qui donne la tension t (None au-delà de la limite d'emploi)."""
    for (s0, t0), (s1, t1) in zip(LAW, LAW[1:]):
        if t <= t1:
            return s0 + (s1 - s0) * (t - t0) / (t1 - t0)
    return None


def stored(s, n=200):
    return sum(tension(s * (k + 0.5) / n) for k in range(n)) * s / n / 1000.0


def wheel_force(ratio, s, th):
    """Charge que le brin tient à la roue. Le talon fait `ratio` fois la course du brin : il reçoit donc la
    tension divisée par `ratio`. Moment au pivot, divisé par le bras de levier de la roue."""
    return tension(s) / ratio * HEEL / (ARM * math.cos(math.radians(th)))


def main():
    load = (PILOT * (1 - LIFT) + MACHINE) * G
    heel_travel = HEEL * math.radians(FULL - CRUISE)
    rise = ARM * (math.sin(math.radians(FULL)) - math.sin(math.radians(CRUISE)))
    energy = stored(S_MAX)
    print("Charge de la roue en croisiere : {:.0f} N  (pilote {:.0f} kg, aile {:.0f} % [H], machine {:.0f} kg [H])".format(load, PILOT, 100 * LIFT, MACHINE))
    print("Course : talon {:.0f} mm, roue {:.0f} mm de la croisiere a la compression complete ; brin disponible {:.0f} mm".format(heel_travel, rise, S_MAX))
    print("Energie que le brin peut encore stocker depuis la croisiere : {:.0f} J".format(energy))
    print("Energie pour descendre la planche de {:.0f} mm sous la seule charge de croisiere : {:.0f} J".format(rise, load * rise / 1000.0))
    print("Charge moyenne de roue que {:.0f} J permettent sur toute la course : {:.0f} N ({:.0f} % de la charge de croisiere)".format(
        energy, energy / rise * 1000.0, 100 * energy / rise * 1000.0 / load))
    print()
    print("Rapport constant (course du talon / course du brin) :")
    print("  rapport | brin pour toute la course | tension pour tenir la croisiere | brin deja tire en croisiere | course de roue restante")
    for ratio in (1.76, 2.2, 2.7, 3.0):
        need = load * ARM * math.cos(math.radians(CRUISE)) * ratio / HEEL          # tension qui équilibre la roue en croisière
        s0 = pulled(need)
        full = heel_travel / ratio
        if s0 is None or s0 > S_MAX:
            rest = "impossible : il faudrait {:.0f} N, le brin s'arrete a {:.0f} N".format(need, tension(S_MAX))
        else:
            left = max(0.0, S_MAX - max(s0, 0.0)) * ratio                             # course de talon encore possible
            th = CRUISE + math.degrees(min(left, heel_travel) / HEEL)
            rest = "{:.0f} mm de brin, soit {:.0f} % de la course de roue".format(
                max(s0, 0.0), 100 * (math.sin(math.radians(th)) - math.sin(math.radians(CRUISE))) / (math.sin(math.radians(FULL)) - math.sin(math.radians(CRUISE))))
        fits = s0 is not None and max(s0, 0.0) + full <= S_MAX + 0.5
        print("  {:7.2f} | {:6.0f} mm ({}) | {:6.0f} N | {}".format(ratio, full, "passe" if fits else "depasse", need, rest))
    print()
    print("Charge de roue tenue par le brin, rapport 3, cable regle sans tirage en croisiere :")
    for th in (CRUISE, -10.0, 0.0, 10.0, FULL):
        s = HEEL * math.radians(th - CRUISE) / 3.0
        print("  bras a {:+5.1f} deg : brin tire {:4.1f} mm, tension {:.0f} N, charge de roue tenue {:.0f} N ({:.0f} % de la croisiere)".format(
            th, s, tension(s), wheel_force(3.0, s, th), 100 * wheel_force(3.0, s, th) / load))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
