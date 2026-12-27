# DirtWing — étude cp02 : la plume « jonc + rachis », le vrillage pour l'appui au petit diamètre,
# et trois voies de fabrication.
# Usage : python cad/solidcraft/studies/cones_plumes/cp02_rod_feather.py
#
# Décisions de Steven (2026-12-24, échange 4 de la session cônes) :
# - à plat, en croisière, le cône porte sur le PETIT diamètre, avec des pattes en caoutchouc ;
# - la plume est un jonc de fibre de verre qui se prolonge en nervure (rachis) sous la spatule ;
# - elle doit être réparable : nervure séparable de la partie plane, OU fabrication intégrée
#   (presse + moulage) à étudier.
# Ce que l'étude chiffre :
#   1. le vrillage qui met l'appui de croisière sur le petit diamètre et le garde jusqu'où ;
#   2. les joncs ronds pultrudés du commerce, seuls ou par paire : butée, raideur, masse ;
#   3. le bilan de masse de trois voies de fabrication, face à une roue gonflable de référence.
# Même modèle que cp01 (poutres, petites flèches) : ORDRES DE GRANDEUR. N'écrit rien.

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cp01_constraint_chain as c1                   # noqa: E402

A, ALPHA, N = c1.A, c1.ALPHA, 24
COS_B = math.cos(math.atan((c1.R_SMALL - c1.R_HUB) / A))
LENGTH = A / COS_B                                   # longueur du rayon, du moyeu au petit diamètre
SLANT = math.hypot(A, c1.R_BIG - c1.R_SMALL)         # longueur de la génératrice = longueur du rachis
T_SKIN = 1.0                                         # mm — peau de spatule portée par un rachis (1,5 sans rachis dans cp01)
D_RACHIS = 6.0                                       # mm — jonc du rachis
PAD, NODE, CLIP, HUB = 0.005, 0.008, 0.002, 0.200    # kg — patte caoutchouc, noeud de racine, agrafes de peau, moyeu + axe
# Roue gonflable de référence, relevée sur des fiches de vente le 2026-12-24 (roue de diable 3.00-4,
# 260 x 85 mm, jante acier ou plastique) : 1,0 à 1,35 kg complète, dont 0,71 kg de pneu seul.
REF = (1.0, 1.35)


def rod_cone(d, count, overlap=0.5):
    """Cône dont chaque rayon est fait de `count` joncs ronds de diamètre d."""
    stop = 2 * c1.SIGMA_ADM * A ** 2 / (3 * c1.E_BLADE * d * COS_B)      # la contrainte admissible fixe la butée
    k_one = count * 3 * c1.E_BLADE * (math.pi * d ** 4 / 64) * COS_B / A ** 3
    pitch = 2 * math.pi * c1.R_SMALL / N
    c_up, c_down = pitch * (1 + overlap) / 2, pitch * (1 - overlap) / 2
    i_skin = c1.TILE_ACTIVE * T_SKIN ** 3 / 12
    k_twist = count * c1.G_BLADE * (math.pi * d ** 4 / 32) / LENGTH
    kc = 1 / ((c_up ** 3 + c_down ** 3) / (3 * c1.E_TILE * i_skin) + (c_up ** 2 + c_down ** 2) / k_twist)
    kappa = k_one / kc
    rho = 1 + kappa / 2 - math.sqrt(kappa + kappa ** 2 / 4)
    n_eff = 1 + (1 - rho) / kappa
    k_cone = k_one * n_eff
    return {
        "stop": stop, "k": k_cone, "n_eff": n_eff, "f_stop": k_cone * stop,
        "cruise": c1.W_CRUISE / k_cone, "energy": k_cone * stop ** 2 / 2000,
        "mass": N * count * math.pi * d ** 2 / 4 * LENGTH * c1.RHO,
        "hub_d": N * count * d / (math.pi * c1.HUB_FILL),
    }


def main():
    sys.stdout.reconfigure(encoding="utf-8")

    print("1. VRILLAGE POUR L'APPUI AU PETIT DIAMÈTRE (wing_twist : positif = bout extérieur relevé)")
    print(f"   génératrice à plat sur sol plat : {-math.degrees(ALPHA):.1f}° ; valeur actuelle du modèle : {c1.V['wing_twist']:.2f}°"
          f" -> c'est le GRAND diamètre qui porte, ouvert de {math.degrees(ALPHA) + c1.V['wing_twist']:.1f}° vers l'extérieur")
    print("   ouverture voulue | vrillage | le grand diamètre reste levé | la plume se couche à plat après")
    for gap in (3, 5, 8, 12):
        lift = A * math.tan(math.radians(gap))
        print(f"        {gap:2d}°        | {-math.degrees(ALPHA) - gap:6.1f}° |        de {lift:4.1f} mm           |   {math.radians(gap) * A / 1.5:4.1f} mm de rentrée du petit diamètre")
    print("   (une patte de caoutchouc de 5 mm sur le petit diamètre vaut à elle seule 2,6° d'ouverture)")

    print(f"\n2. JONCS RONDS PULTRUDÉS ({N} plumes, rayon de {LENGTH:.0f} mm, σ adm {c1.SIGMA_ADM:.0f} MPa, {c1.W_CRUISE:.0f} N en croisière)")
    print("   joncs par | butée | raideur | effort à | flèche    | énergie | moyeu Ø | masse des")
    print("   plume     |  mm   |  N/mm   | la butée | croisière |   J     | requis  | rayons g")
    for count, d in ((1, 6), (1, 8), (1, 10), (1, 12), (2, 6), (2, 7), (2, 8)):
        r = rod_cone(d, count)
        note = "  <- en butée dès la croisière" if r["cruise"] > r["stop"] else "  <- croisière à plus de la moitié de la course" if r["cruise"] > r["stop"] / 2 else ""
        print(f"   {count} × Ø{d:2d}   | {r['stop']:5.1f} | {r['k']:6.1f}  | {r['f_stop']:5.0f} N  |  {r['cruise']:5.1f} mm | {r['energy']:5.1f}   |  {r['hub_d']:4.0f}   |  {r['mass'] * 1000:5.0f}{note}")

    print("\n3. BILAN DE MASSE DE TROIS VOIES DE FABRICATION (butée ≈ 13-15 mm, peau de 1 mm, recouvrement 50 %)")
    skin = c1.skin_mass(0.5, T_SKIN)
    rachis = N * math.pi * D_RACHIS ** 2 / 4 * SLANT * c1.RHO
    pads = N * PAD
    rods = rod_cone(8, 2)["mass"]
    flat = c1.solve(15)["m_blades"]                              # section rectangulaire optimale de cp01
    routes = (
        ("A. modulaire : 2 joncs Ø8 + rachis Ø6 + noeud de racine + peau agrafée",
         (("rayons", rods), ("rachis", rachis), ("noeuds", N * NODE), ("peau", skin), ("agrafes", N * CLIP), ("pattes", pads), ("moyeu", HUB))),
        ("B. squelette moulé d'une pièce (rayon plat + rachis), peau agrafée",
         (("rayons", flat), ("rachis", 0.6 * rachis), ("peau", skin), ("agrafes", N * CLIP), ("pattes", pads), ("moyeu", HUB))),
        ("C. plume moulée d'une pièce à la presse (rayon + rachis + peau)",
         (("rayons", flat), ("rachis", 0.6 * rachis), ("peau", skin), ("pattes", pads), ("moyeu", HUB))),
    )
    for title, parts in routes:
        total = sum(m for _, m in parts)
        print(f"   {title}")
        print("      " + " + ".join(f"{name} {m * 1000:.0f}" for name, m in parts) + f" = {total * 1000:.0f} g")
    print(f"   référence : roue gonflable 260 × 85 complète {REF[0]} à {REF[1]} kg (plus petite que le cône : Ø 268-313 × 110)")
    print(f"   pour mémoire, peau à elle seule : {skin * 1000:.0f} g en verre de 1 mm ; "
          f"{c1.skin_mass(0.5, 1.0) / c1.RHO * 0.9e-6 * 1000:.0f} g en polypropylène de 1 mm ; {c1.skin_mass(0.25, T_SKIN) * 1000:.0f} g en verre avec 25 % de recouvrement")


if __name__ == "__main__":
    main()
