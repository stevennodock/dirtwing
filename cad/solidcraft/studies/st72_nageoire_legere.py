# DirtWing — st72 : nageoire légère, âme en mousse polyuréthane, entretoises minces en verre, peaux en tissu de verre (décision de Steven, 2026-12-27).
# Limite : 450 g par nageoire, sinon on réduit. Calcul seul, rien n'est dessiné. Poutre encastrée au longeron, modèle simple [H] ; à confirmer par un essai de charge.
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..")]
import st40_maquette as B         # noqa: E402

VOL = 2409.9                      # cm3, mesuré dans siege-selle-10
F, LEVER, CHORD = 1900.0, 200.0, 300.0      # N, mm du longeron (st44) ; longueur de nageoire qui travaille sous un pied [H]
RHO_L, PLY = 1.86, .24            # stratifié pressé, 50 % de fibres ; épaisseur d'un pli de tissu 300 g/m2 (mm)
E_F, S_F = 18e3, 200.0            # peau en tissu équilibré (MPa) : raideur, contrainte admise [H]
FOAM = {40: (7.5, 2.8, .20), 60: (13.0, 5.0, .35), 80: (20.0, 8.0, .50)}      # kg/m3 : E, G, cisaillement (MPa) ; E à 40 = fiche puren foradur 40, le reste [H]


def shape(grow=1.0):
    """Stations le long du mât et largeur de nageoire, calées sur le volume du modèle (elle y est élargie de 25 mm)."""
    x = np.linspace(B.FIN_X[0], B.FIN_X[-1], 185)
    w = np.maximum(0, np.array([B.fin(v)[0] for v in x]) - B.ROOT)
    k = VOL * 1e3 / np.trapezoid(w * 15.0, x)      # épaisseur moyenne 15 mm (22 à la racine, 8 au bord)
    return x, w * k * grow


ZONE = (-760.0, -330.0)             # renfort sous le pied arrière : pied dessiné de X -638 à -448, plus 120 mm de part et d'autre


def design(rho, extra, grow, sf=1.5, load=1.0, lever=LEVER, zone=False):
    """extra : épaisseur ajoutée à la racine (mm). Retourne masses (g) et plis nécessaires."""
    x, w = shape(grow)
    e, g, tau = FOAM[rho]
    s_adm = min(S_F, .5 * (E_F * e * g) ** (1 / 3)) / sf                  # la peau mince flambe sur la mousse bien avant de casser
    lev = min(lever, w.max() - 40)                                        # pied au plus près du bord
    m = {"peaux": 0.0, "mousse": 0.0}
    plies = 0
    for a, b, x_ in zip(w[:-1], np.diff(x), x):
        if a < 5:
            continue
        s = np.linspace(0, a, 30)
        h = 22 + extra - (14 + extra) * s / a
        t = np.maximum(2 * PLY, np.ceil(F * load * (1 if not zone or ZONE[0] < x_ < ZONE[1] else .5) * np.maximum(0, min(lev, a) - s) / (CHORD * (h - .5) * s_adm) / PLY) * PLY)
        plies = max(plies, round(t[0] / PLY))
        m["peaux"] += 2 * np.trapezoid(t, s) * b * RHO_L / 1e3
        m["mousse"] += np.trapezoid(h - 2 * t, s) * b * rho / 1e6
    area = np.trapezoid(w, x)
    ribs = 7                                                              # une entretoise par vis ; elle descend en gousset sur 39 mm sous la racine
    m["entretoises"] = ribs * (np.mean(w[w > 60]) * (15 + extra / 2) + 39 * 60 / 2) * 1.0 * RHO_L / 1e3
    m["talon"] = 920 * (22 + extra) * 1.0 * RHO_L / 1e3 + ribs * 40 * 39 * 2 * RHO_L / 1e3      # bande de racine, et pattes de 40 x 39 x 2 sous chaque vis
    m["inserts alu"] = 7 * 1.18 * .64 * 2.8
    m["bord souple"] = 40.0 * grow                                        # profil creux à la place du jonc plein de 80 g [H]
    m["resine bue"] = 2 * area * 1e-6 * 100
    shear = F * load / (CHORD * (22 + extra))
    return m, plies, s_adm, shear / tau, area, w.max(), lev


def main():
    print("nageoire dessinee : {:.0f} cm2, {:.0f} mm de large au plus".format(np.trapezoid(shape()[1], shape()[0]) / 100, shape()[1].max()))
    for load in (1.0, .5):
        print("-- charge {:.0f} N".format(F * load))
        for grow in (1.0, .85, .7, .6):
            best = min(((sum(design(r, e, grow, load=load)[0].values()), r, e) for r in FOAM for e in (0, 4, 8, 12, 16)), key=lambda q: q[0])
            m, p, s, sh, area, wm, lev = design(best[1], best[2], grow, load=load)
            print("  largeur x{:.2f} ({:.0f} mm, pied a {:.0f}) : {:.0f} g ; mousse {} kg/m3, racine {} mm, {} plis a la racine, peau admise {:.0f} MPa, cisaillement mousse {:.0%} | {}".format(
                grow, wm, lev, best[0], best[1], 22 + best[2], p, s, sh, {k: round(v) for k, v in m.items()}))
    print("-- pied a sa place (bord exterieur a 121 mm de la racine), charge 1900 N, renfort sous le pied, moitie ailleurs")
    for grow in (1.0, .8, .7, .65, .6, .55):
        best = min(((sum(design(r, e, grow, lever=120.0, zone=True)[0].values()), r, e) for r in FOAM for e in (0, 4, 8)), key=lambda q: q[0])
        m, p, s, sh, area, wm, lev = design(best[1], best[2], grow, lever=120.0, zone=True)
        print("  largeur x{:.2f} ({:.0f} mm) : {:.0f} g ; mousse {} kg/m3, racine {} mm, {} plis, peau admise {:.0f} MPa, cisaillement {:.0%} | {}".format(grow, wm, best[0], best[1], 22 + best[2], p, s, sh, {k: round(v) for k, v in m.items()}))
    # liaison au longeron : la vis tire, le bas du talon pousse
    T = F * LEVER / 45
    print("vis : {:.1f} kN a partager sur 2,5 vis, soit {:.1f} kN ; alu 7075 M6 (20,1 mm2) {:.0f} MPa, admis 250 [H] ; M8 (36,6 mm2) {:.0f} MPa".format(T / 1e3, T / 2.5e3, T / 2.5 / 20.1, T / 2.5 / 36.6))
    print("languette PE actuelle, 5 mm, flexion {:.0f} MPa pour 20 admis [H]".format(T * 35 * 6 / (CHORD * 25)))
    print("14 vis M6 x 56 : inox {:.0f} g, alu {:.0f} g".format(22.2 * 7.85, 22.2 * 2.8))
    print("presses : 2 x 4 t = {:.0f} kN ; nageoire {:.2f} MPa, plaque de femur (661 cm2) {:.2f} MPa".format(78.5, 78.5e3 / np.trapezoid(shape()[1], shape()[0]), 78.5e3 / 66100))


if __name__ == "__main__":
    main()
