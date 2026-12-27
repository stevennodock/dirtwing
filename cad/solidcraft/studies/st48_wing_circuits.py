"""st48 — Étude (temps 2) : LES TROIS CIRCUITS DES AILES et la forme de leurs talons (rien d'enregistré).

Demande de Steven, 2026-12-27 (échanges 190 et 191) : que font les ailes quand la roue se comprime, quand le pilote
charge le carre intérieur en traversée, et dans quelle mesure ; doute sur la forme des talons des bras d'ailes.
Circuits comparés :
  A. ressort commun : les deux talons d'ailes tirent, par un palonnier, sur le brin de la roue ;
  B. palonnier entre les deux ailes, sur un ressort à elles ;
  C. ailes indépendantes, un ressort par aile.
L'étude MESURE la géométrie dans le modèle léger (hauteur du cône, position du talon, sur tout le débattement), puis
calcule en Python pur. Les efforts de calcul aux cônes sont des HYPOTHÈSES [H], à faire fixer par Steven.
Rappel du modèle : liaison dw-j-wing à 0 = aile à sa butée BASSE (30 deg sous le plan de glisse, pose de croisière),
-30 = aile à plat (butée haute).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import dw_common as dw  # noqa: E402

SRC = os.path.join(dw.MODEL_DIR, "light", "dirtWing-light.sc")
T_WHEEL = (("detente, siege vide", 2900.0), ("croisiere", 3700.0), ("maximum", 6000.0))     # brin de la roue (fiche de Skippy)
F_CONE = (150.0, 400.0, 800.0)      # [H] par cône : stabilisation, demi-poids du pilote, réception
STROKE_LEFT = 93.0                  # course du brin de la roue, de la détente à la butée (st34)


def main():
    with dw.sc.headless(design=SRC, allow_paths=[dw.MODEL_DIR]) as d:
        v = dw.values(d)
        rows = []
        for k in range(7):
            a = -30.0 * k / 6
            for j in ("dw-j-wing-l", "dw-j-wing-r"):
                d.call("joint.drive", joint=j, value=a, quiet=True)
            b = dw.bodies(d)
            cone, heel, hub, axle = (dw.bbox(b["dw-wing-l-" + n]) for n in ("cone", "heel", "hub", "axle"))
            rows.append((a, cone[2], (cone[1] + cone[4]) / 2, (axle[0] + axle[3]) / 2, heel, hub))
        for j in ("dw-j-wing-l", "dw-j-wing-r"):
            d.call("joint.drive", joint=j, value=0.0, quiet=True)
    r, rr = v["wing_heel_len"], v["wing_heel_r"]
    hub = rows[0][5]
    px, pz = (hub[0] + hub[3]) / 2, (hub[2] + hub[5]) / 2
    base = v["wheel_axle_z"] + v["swing_axle_below_cruise"]
    print("st48 - geometrie mesuree : axe d'aile a X {:.0f}, Z {:.1f} ; talon de {:.1f} mm ; dessous de planche a Z {:.0f} ; cones a Y +/-{:.0f}".format(px, pz, r, base, rows[0][2]))
    print("  aile (0 = butee basse)   bas du cone   cone leve de   brin tire   levier du talon   levier du cone   tension pour 100 N au cone")
    table = []
    for a, zc, yc, xc, heel, _ in rows:
        up = -a                                            # relevé depuis la butée basse
        th = math.radians(30.0 - up)                       # angle du bras sous le plan de glisse
        lev_h = r * math.cos(th)                           # brin horizontal, talon dressé à 90 deg du bras
        pull = r * (math.sin(math.radians(30.0)) - math.sin(th))
        lev_c = xc - px
        table.append((up, zc, lev_h, pull, lev_c))
        print("  {:5.0f} deg                {:6.0f} mm      {:6.0f} mm    {:5.1f} mm      {:5.1f} mm         {:5.0f} mm          {:5.0f} N".format(
            up, zc, zc - rows[0][1], pull, lev_h, lev_c, 100.0 * lev_c / lev_h))
    z0, lev0, levc0 = table[0][1], table[0][2], table[0][4]
    ratio = [t[4] / t[2] for t in table]
    travel, pull = table[-1][1] - z0, table[-1][3]
    yc, xc = rows[0][2], rows[0][3]
    print("  bilan : {:.0f} mm de course au cone pour {:.1f} mm de brin ; la tension vaut {:.0f} a {:.0f} fois l'effort au cone".format(travel, pull, min(ratio), max(ratio)))

    print("QUAND LES CONES TOUCHENT (en croisiere ils sont a {:.0f} mm du sol, decision du 2026-12-24) :".format(z0))
    print("  planche a plat : la roue doit s'enfoncer de {:.0f} mm ; ou bien l'avant doit piquer de {:.1f} deg".format(z0, math.degrees(math.atan(z0 / xc))))
    for beta in (10.0, 20.0, 30.0):
        rise = yc * math.tan(math.radians(beta))
        print("  traversee, pente de {:.0f} deg, planche horizontale : le sol monte de {:.0f} mm sous le cone amont ; il touche si la roue s'enfonce de {:.0f} mm ; "
              "pour que les DEUX cones portent, il faut {:.0f} mm d'ecart de hauteur entre eux (course disponible {:.0f})".format(beta, rise, z0 - rise, 2 * rise, travel))

    print("TALON : tension du brin d'une aile selon la longueur du talon (aile a mi-course) :")
    mid = table[3]
    for rl in (r, 60.0, 100.0, 135.0):
        lev = mid[2] * rl / r
        print("  talon de {:5.1f} mm : {}  ; brin tire sur toute la course : {:.0f} mm".format(
            rl, " ; ".join("{:.0f} N au cone -> {:.1f} kN".format(f, f * mid[4] / lev / 1e3) for f in F_CONE), pull * rl / r))

    print("CIRCUIT A - ressort commun avec la roue (palonnier sur le brin de la roue) :")
    for name, t in T_WHEEL:
        print("  {} ({:.1f} kN, {:.2f} kN par aile) : chaque cone appuie de {:.0f} N a la butee basse, {:.0f} N a plat".format(
            name, t / 1e3, t / 2e3, t / 2 / ratio[0], t / 2 / ratio[-1]))
    print("  les deux cones portent toujours le MEME effort, quelle que soit leur hauteur : la planche ne se redresse pas d'elle-meme en roulis")
    print("  les deux ailes a plat tirent {:.1f} mm de brin sur les {:.0f} de la roue ; une seule : {:.1f} mm".format(pull, STROKE_LEFT, pull / 2))
    for rl in (60.0, 100.0):
        print("  avec un talon de {:.0f} mm : {:.0f} N par cone en croisiere, mais {:.0f} mm de brin pris a la roue".format(rl, T_WHEEL[1][1] / 2 / (ratio[3] * r / rl), pull * rl / r))

    print("CIRCUIT B - palonnier entre les ailes, ressort propre : meme partage egal que A, sans toucher au brin de la roue")
    print("  une aile qui monte de x fait descendre l'autre de x tant qu'elle n'est pas en butee ; en croisiere les deux sont DEJA a la butee basse :")
    print("  l'aile exterieure ne peut donc pas descendre, et la montee de l'aile interieure comprime le ressort comme en C")

    print("CIRCUIT C - ailes independantes : chaque cone a sa raideur, la planche est rappelee a plat")
    for f in F_CONE[1:]:
        k = f / travel
        print("  ressort regle pour {:.0f} N a plat (raideur {:.1f} N/mm au cone, precharge nulle) : rappel en roulis {:.0f} N.m par degre ; "
              "pente de 20 deg planche horizontale : {:.0f} N de plus sur le cone amont, soit le pilote decale de {:.0f} mm".format(
                  f, k, 2 * k * yc * yc * math.radians(1.0) / 1e3, k * 2 * yc * math.tan(math.radians(20.0)), k * 2 * yc * math.tan(math.radians(20.0)) * yc / 785.0))
    print("st48 : rien n'est enregistre")


if __name__ == "__main__":
    main()
