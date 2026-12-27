# DirtWing — étude st41 : BUTÉE DE DÉTENTE amortie du bras oscillant (options chiffrées, Python pur, aucun modèle).
# Usage : py -3.13 cad/solidcraft/studies/st41_droop_stop.py
#
# DÉCISIONS Steven 2026-12-27 (échanges 161 à 165) : un seul câble au centre du fût, pas de circuit de rappel ; la
# précontrainte existante de la patte est gardée (39 % de la course des lames siège vide, relevé de Skippy) ; une butée
# de détente tient le bras et amortit « comme un gros caoutchouc bien dimensionné ».
#
# Repère : origine au pivot du bras, x vers l'avant, z vers le haut ; dessus du pont z = -48, dessous z = -108.
# Angles du bras par rapport au pont : détente -39°, croisière -23,3°, butée de compression +6,8°.
# Efforts (loi « talon 2 » de Skippy, sans frottement, hors choc) : couple à tenir en détente 180 N.m siège vide,
# 200 N.m en croisière, 300 N.m siège au fond. Énergie à amortir [ordre de grandeur] : 85 J de la croisière à la détente.
# Hypothèses [H] : tampon en polyuréthane cellulaire qui s'écrase de 60 % de sa hauteur, effort de pointe = 2,2 fois
# l'effort moyen ; coefficient de choc de 2 sur le couple statique.
import math

DROOP, CRUISE, STOP = -39.0, -23.3, 6.8
TOP, BOTTOM = -48.0, -108.0
M_STATIC = {"siege vide": 180.0, "croisiere": 200.0, "siege au fond": 300.0}
ENERGY, PEAK = 85.0, 2.2


def pt(r, th):
    a = math.radians(th)
    return r * math.cos(a), r * math.sin(a)


def strap(r):
    """Sangle de débattement : du flanc du bras (à r du pivot) au dessous de la bande pleine. L'ancrage est placé pour
    que la sangle ne se retende jamais en compression : distance maximale atteinte en détente seulement."""
    best = None
    for xb in range(100, 700, 5):
        d = [math.dist(pt(r, th), (xb, BOTTOM)) for th in [DROOP + k * (STOP - DROOP) / 200 for k in range(201)]]
        if max(d) > d[0] + 1e-6:
            continue                                   # se retendrait avant la détente : exclu
        px, pz = pt(r, DROOP)
        lever = abs(px * (BOTTOM - pz) - pz * (xb - px)) / d[0]
        if best is None or lever > best[1]:
            best = (xb, lever, d[0], min(d))
    return best


def buffer(lever, stroke):
    """Tampon écrasé de `stroke` mm au bras de levier `lever` : effort moyen et de pointe pour ENERGY, angle de bras pris."""
    mean = ENERGY / (stroke / 1e3)
    return mean, PEAK * mean, math.degrees(stroke / lever)


def main():
    print("st41 - butee de detente : couple statique " + ", ".join("{} {:.0f} N.m".format(k, v) for k, v in M_STATIC.items()))
    print()
    print("Option 1 - tampon sur le talon du bras, dans le bloc du renvoi de queue (levier 64 mm en detente)")
    for stroke in (8.0, 15.0):
        mean, peak, ang = buffer(64.0, stroke)
        print("   tampon ecrase de {:.0f} mm : il agit sur {:.1f} deg de bras ; effort statique {:.1f} a {:.1f} kN ; choc {:.1f} kN en pointe".format(
            stroke, ang, M_STATIC["siege vide"] / 64.0, M_STATIC["siege au fond"] / 64.0, peak / 1e3))
    print()
    print("Option 2 - queue du bras prolongee derriere le pivot, tampon au-dessus du pont")
    for tail in (150.0, 250.0):
        x, z = pt(-tail, DROOP)
        mean, peak, ang = buffer(tail, 30.0)
        print("   queue de {:.0f} mm : son bout monte a {:.0f} mm au-dessus du pont en detente (x {:.0f}) ; statique {:.2f} a {:.2f} kN ; choc {:.1f} kN ; {:.1f} deg".format(
            tail, z - TOP, x, M_STATIC["siege vide"] / tail, M_STATIC["siege au fond"] / tail, peak / 1e3, ang))
    print()
    print("Option 3 - deux sangles de debattement (une par flanc) et un tampon par sangle")
    for r in (300.0, 400.0, 500.0):
        xb, lever, length, shortest = strap(r)
        mean, peak, ang = buffer(lever, 30.0)
        print("   attache a {:.0f} mm du pivot : ancrage sous la bande a x {:.0f} (X modele {:.0f}) ; sangle {:.0f} mm, levier {:.0f} mm ; "
              "par sangle : statique {:.0f} a {:.0f} N, choc {:.1f} kN en pointe ; tampon de 50 mm ecrase de 30 mm = {:.1f} deg de bras ; mou maxi {:.0f} mm".format(
                  r, xb, xb - 551.2, length, lever, M_STATIC["siege vide"] / lever * 500, M_STATIC["siege au fond"] / lever * 500, peak / 2e3, ang, length - shortest))
    print()
    print("Choc : couple de pointe pour 85 J amortis sur 30 mm de tampon a 400 mm : {:.0f} N.m, a comparer a 2 x 300 = 600 N.m statique double.".format(
        buffer(strap(400.0)[1], 30.0)[1] * strap(400.0)[1] / 1e3))


if __name__ == "__main__":
    main()
