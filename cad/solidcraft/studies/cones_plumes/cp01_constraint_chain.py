# DirtWing — étude cp01 : cône en plumes, chaîne de contraintes au premier ordre.
# Usage : python cad/solidcraft/studies/cones_plumes/cp01_constraint_chain.py
#
# Concept de Steven (2026-12-24) : chaque plume = un rayon-ressort en biais (du moyeu, décalé côté
# bras, au petit diamètre, côté extérieur) + une spatule en porte-à-faux qui revient vers le grand
# diamètre. Les spatules se recouvrent comme des tuiles.
# Méthode demandée : raisonner par l'absurde et chaîner les curseurs à partir de la contrainte racine
# de chaque problème. Ici :
#   butée            <- tenue de la lame (contrainte admissible) : h = f(butée)
#   largeur de lame  <- raideur voulue (effort à la butée / butée), partagée entre n_eff plumes
#   moyeu            <- place disponible : les N lames doivent tenir côte à côte sur sa circonférence
#   recouvrement     <- nombre de plumes qui partagent l'appui (échelle de ressorts unilatérale)
#   masse            <- lames (proportionnelle à l'énergie stockée) + peau des spatules (surface)
# Python pur, poutres d'Euler-Bernoulli, petites flèches : ORDRES DE GRANDEUR, pas un dimensionnement.
# Cotes d'enveloppe lues dans la table de dw01 (sans ouvrir le modèle). N'écrit rien.

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
import dw01_parameters                               # noqa: E402

V = {n: float(e) for n, u, e, _ in dw01_parameters.PARAMS if e.replace(".", "").replace("-", "").isdigit()}
A = V["wing_cone_len"]                               # longueur axiale du cône = bras de levier axial de la lame
R_SMALL, R_BIG = V["wing_cone_small_d"] / 2, V["wing_cone_large_d"] / 2
ALPHA = math.atan((R_BIG - R_SMALL) / A)             # demi-angle du cône au repos

# --- HYPOTHÈSES (toutes à valider par Steven) -------------------------------------------------
G0 = 9.81
W_TOTAL = (80 + 8) * G0          # N — pilote 80 kg + engin 8 kg (plafond SPEC-015)
W_CRUISE = 0.15 * W_TOTAL        # N par cône en croisière (30 % du poids sur l'avant)
F_STOP = 0.50 * W_TOTAL          # N — effort sur un cône qui amène la plume la plus chargée à la butée
E_BLADE, G_BLADE = 40000.0, 4000.0   # MPa — stratifié verre/époxy à dominante UD (SPEC-002 : 55 GPa en S-glass)
SIGMA_ADM = 400.0                # MPa — plafond du projet (SPEC-015), atteint à la butée seulement
RHO = 1.9e-6                     # kg/mm3 — stratifié verre/époxy
E_TILE, T_TILE = 20000.0, 1.5    # MPa, mm — peau de spatule, stratifié verre quasi isotrope
TILE_ACTIVE = A / 3              # mm — longueur de spatule qui travaille au recouvrement, près de l'appui
MU = 0.3                         # frottement tuile sur tuile
R_HUB = 40.0                     # mm — rayon d'encastrement des lames sur le moyeu
HUB_FILL = 0.9                   # part de la circonférence du moyeu occupée par les lames
K_TYRE = 100.0                   # N/mm — raideur radiale d'un petit pneu gonflé (SPEC-005 : 200 pour la roue arrière)
M_TYRE = (1.5, 2.5)              # kg — roue alu + pneu gonflable de cette taille, À VÉRIFIER sur une référence réelle


def blade(stop, n_eff, r_hub=R_HUB, f_stop=F_STOP):
    """Lame d'épaisseur constante : h donné par la contrainte à la butée, b par la raideur."""
    cb = math.cos(math.atan((R_SMALL - r_hub) / A))
    h = 2 * SIGMA_ADM * A ** 2 / (3 * E_BLADE * stop * cb)      # sigma = 3 E h d cos(b) / (2 a^2)
    k_one = f_stop / stop / n_eff                               # raideur radiale d'une plume, appui au petit diamètre
    b = 4 * A ** 3 * k_one / (E_BLADE * h ** 3 * cb)            # k = E b h^3 cos(b) / (4 a^3)
    return h, b, k_one, A / cb


def sharing(n, overlap, h, b, length, k_one):
    """Recouvrement : la tuile du dessus pousse celle du dessous (unilatéral). Renvoie n_eff, kc."""
    pitch = 2 * math.pi * R_SMALL / n
    c_up, c_down = pitch * (1 + overlap) / 2, pitch * (1 - overlap) / 2   # du rayon au bord de contact
    i_tile = TILE_ACTIVE * T_TILE ** 3 / 12
    j_blade = b * h ** 3 / 3 * (1 - 0.63 * min(h / b, b / h)) if b > h else h * b ** 3 / 3 * (1 - 0.63 * b / h)
    k_twist = G_BLADE * j_blade / length                        # N.mm/rad — la lame se vrille sous l'appui excentré
    comp = (c_up ** 3 + c_down ** 3) / (3 * E_TILE * i_tile) + (c_up ** 2 + c_down ** 2) / k_twist
    kc = 1 / comp
    kappa = k_one / kc
    rho = 1 + kappa / 2 - math.sqrt(kappa + kappa ** 2 / 4)     # décroissance d'une plume à la suivante
    return 1 + (1 - rho) / kappa, kc


def solve(stop, n=24, overlap=0.5, r_hub=R_HUB, f_stop=F_STOP):
    n_eff = 2.0
    for _ in range(200):                                        # n_eff dépend de la lame, qui dépend de n_eff
        h, b, k_one, length = blade(stop, n_eff, r_hub, f_stop)
        new, kc = sharing(n, overlap, h, b, length, k_one)
        n_eff = 0.5 * n_eff + 0.5 * new
    k_cone = f_stop / stop
    tilt = 1.5 * stop / A                                       # rad — la spatule bascule quand le petit diamètre rentre
    apex = (R_SMALL - stop) / math.tan(ALPHA + tilt)            # mm — sommet du cône, depuis le petit diamètre
    return {
        "h": h, "b": b, "n_eff": n_eff, "k": k_cone,
        "hub_d": n * b / (math.pi * HUB_FILL),                  # diamètre de moyeu qu'il faut pour loger les N lames
        "tilt": math.degrees(tilt), "apex": apex,
        "m_blades": n * b * h * length * RHO,
        "energy": f_stop * stop / 2000,                         # J stockés à la butée
        "cruise": W_CRUISE / k_cone,                            # mm de flèche en croisière, appui au petit diamètre
        "loss": 4 * math.pi * MU / n * kc / k_cone,             # part de l'énergie dissipée par cycle (frottement des tuiles)
    }


def skin_mass(overlap, t=T_TILE):
    slant = math.hypot(A, R_BIG - R_SMALL)
    return math.pi * (R_SMALL + R_BIG) * slant * (1 + overlap) * t * RHO


def main():
    sys.stdout.reconfigure(encoding="utf-8")                    # console Windows en cp1252 par défaut
    apex0 = R_SMALL / math.tan(ALPHA)
    print(f"Enveloppe : petit Ø {2 * R_SMALL:.1f}, grand Ø {2 * R_BIG:.1f}, longueur {A:.0f} mm, demi-angle {math.degrees(ALPHA):.1f}°, "
          f"sommet à {apex0 / 1000:.2f} m du petit diamètre")
    print(f"Hypothèses : {W_CRUISE:.0f} N par cône en croisière, butée atteinte à {F_STOP:.0f} N, "
          f"σ adm {SIGMA_ADM:.0f} MPa, moyeu Ø {2 * R_HUB:.0f} mm\n")

    print("1. LA BUTÉE (24 plumes, recouvrement 50 %) — chaque ligne est un cône complet, chaîné par la contrainte de la lame")
    print(" butée | raideur | flèche   | lame h × b    | plumes   | moyeu Ø | bascule | sommet | masse  | énergie | perte")
    print("  mm   |  N/mm   | crois.mm | mm            | en appui | requis  | spatule |   m    | lames g|   J     | /cycle")
    for stop in (5, 10, 15, 20, 30, 40):
        r = solve(stop)
        flag = "  <- ne loge pas" if r["hub_d"] > 2 * R_HUB else ""
        print(f"  {stop:3d}  | {r['k']:6.1f}  |  {r['cruise']:5.1f}   | {r['h']:4.1f} × {r['b']:5.1f}  |   {r['n_eff']:4.1f}   |  {r['hub_d']:5.0f}  | {r['tilt']:5.1f}°  | {r['apex'] / 1000:5.2f}  | {r['m_blades'] * 1000:5.0f}  | {r['energy']:5.1f}   | {r['loss'] * 100:4.1f} %{flag}")

    stop = 15
    print(f"\n2. NOMBRE DE PLUMES ET RECOUVREMENT, butée {stop} mm")
    print(" plumes | recouvr. | lame h × b    | plumes en appui | moyeu Ø requis | masse lames g | peau spatules g | perte/cycle")
    for n in (12, 18, 24, 36):
        for overlap in (0.25, 0.5, 1.0):
            r = solve(stop, n, overlap)
            print(f"   {n:2d}   |  {overlap * 100:3.0f} %   | {r['h']:4.1f} × {r['b']:5.1f}  |      {r['n_eff']:4.1f}       |     {r['hub_d']:5.0f}      |     {r['m_blades'] * 1000:5.0f}     |      {skin_mass(overlap) * 1000:5.0f}      |   {r['loss'] * 100:4.1f} %")

    r = solve(stop)
    print(f"\n3. OÙ PORTE LE SOL (butée {stop} mm, 24 plumes) — la raideur dépend du point d'appui le long de la génératrice")
    for name, x in (("petit diamètre (bout extérieur)", A), ("milieu du cône (génératrice à plat)", A / 2), ("grand diamètre (côté bras)", 0.0)):
        ratio = (A ** 3 / 3) / ((x ** 3 + (A - x) ** 3) / 3)    # souplesse de la lame seule, spatule supposée raide
        print(f"   {name:36s} : {r['k'] * ratio:6.1f} N/mm, moment maxi {'au moyeu' if x > A / 2 else 'à la racine de la spatule' if x < A / 2 else 'aux deux bouts'}")
    i_tile = 2 * math.pi * R_SMALL / 24 * 1.5 * T_TILE ** 3 / 12
    print(f"   spatule nue de {T_TILE} mm chargée en bout : {3 * E_TILE * i_tile / A ** 3:.1f} N/mm seulement -> il lui faut une nervure (un rachis)")
    for slope in (5, 10, 15):
        print(f"   sol incliné de {slope:2d}° sous la génératrice : la plume se couche à plat dessus après {math.radians(slope) * A / 1.5:4.1f} mm de rentrée")

    print(f"\n4. BILAN (butée {stop} mm, 24 plumes, recouvrement 50 %)")
    skin, hub = skin_mass(0.5), 0.20
    total = r["m_blades"] + skin + hub
    print(f"   lames {r['m_blades'] * 1000:.0f} g + peau des spatules {skin * 1000:.0f} g + moyeu et axe {hub * 1000:.0f} g (hypothèse) = {total:.2f} kg")
    print(f"   référence roue alu + pneu : {M_TYRE[0]} à {M_TYRE[1]} kg (à vérifier)")
    print(f"   peau des spatules selon l'épaisseur : " + ", ".join(f"{t} mm -> {skin_mass(0.5, t) * 1000:.0f} g" for t in (0.8, 1.0, 1.5, 2.0)))
    e = r["energy"]
    print(f"   choc de {e:.1f} J (toute la course) : effort de pointe {F_STOP:.0f} N sur les plumes, {math.sqrt(2 * e * 1000 * K_TYRE):.0f} N sur un pneu de {K_TYRE:.0f} N/mm")
    print(f"   au-delà de {e:.1f} J la plume est en butée : le reste du choc passe au bras d'aile")
    print(f"   contrainte dans la lame en croisière : {SIGMA_ADM * r['cruise'] / stop:.0f} MPa (appui au petit diamètre)")


if __name__ == "__main__":
    main()
