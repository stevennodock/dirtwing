# DirtWing — étude cp08 : la SEMELLE du cône en 3D (empreinte le long de la génératrice) et le passage au dérapage.
# Usage : py -3.13 cad/solidcraft/studies/cones_plumes/cp08_contact_patch.py
#
# Question de Steven (2026-12-24, échange 14 de la session cônes) : le raidissement du petit diamètre durcit-il
# la semelle sur tout le cône de contact, et qu'est-ce que cela implique quand le roulement cède la place au
# dérapage de toute la roue ?
#
# Le modèle de cp04 à cp06 n'est pas 2D : chaque plume porte 12 stations le long de la génératrice. On en tire ici,
# pour l'empilage OK de cp07 (sens +1, rayon raide en torsion), charge par charge :
# - l'empreinte : longueur de contact le long de l'axe, part de la charge sur les bandes de caoutchouc et sur la peau ;
# - la raideur verticale de la roue (dF/dh), comparée aux plumes indépendantes ;
# - le glissement forcé par la conicité : un cône qui roule droit ne roule sans glisser qu'à UN rayon ; l'écart de
#   rayon dans l'empreinte donne le taux de ripage ;
# - l'adhérence latérale équivalente (frottements : HYPOTHÈSES, sol dur) ;
# - le couplage dérapage / compression : le rayon-ressort est en biais, donc un effort latéral du sol rentre ou
#   sort la plume (calcul analytique).
# Quasi statique. ORDRES DE GRANDEUR. N'écrit aucun fichier.

import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cp01_constraint_chain as c1                   # noqa: E402
import cp04_rolling as r4                            # noqa: E402
import cp05_interlock as r5                          # noqa: E402
import cp06_overlap_direction as c6                  # noqa: E402

N, M, XS, RS, PAD, PITCH = r4.N, r4.M, r4.XS, r4.RS, r4.PAD, r4.PITCH
MU_RUBBER, MU_SKIN = 0.8, 0.35                       # HYPOTHÈSES, sol dur et sec : caoutchouc, peau verre-résine
TAN_SPOKE = (r4.ROOT_R - r4.R_HUB) / r4.A            # pente du rayon-ressort : du moyeu (côté bras) à la racine (petit diamètre)


def vertical(h, dsg, roll):
    u, fg, th, _ = c6.solve(h, roll, dsg, +1)
    return float(np.sum(fg * np.cos(th)[:, None])), u, fg, th


def height_for(load, dsg, roll):
    lo, hi = -60.0, 0.0
    for _ in range(22):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if vertical(mid, dsg, roll)[0] > load else (lo, mid)
    return (lo + hi) / 2


def patch(load, gamma_deg, dsg):
    c6.GAMMA = math.radians(gamma_deg)               # lu par c6.solve à chaque appel
    out = []
    for roll in (0.0, -PITCH / 2):                   # une nervure au point bas, puis le point bas entre deux nervures
        h = height_for(load, dsg, roll)
        f0, u, fg, th = vertical(h, dsg, roll)
        k = (vertical(h - 0.25, dsg, roll)[0] - vertical(h + 0.25, dsg, roll)[0]) / 0.5
        per_station = (fg * np.cos(th)[:, None]).sum(axis=0)
        on = per_station > 0.02 * f0
        i = int(np.argmax(fg.sum(axis=1)))
        radii = (RS + PAD - u[i])[on]
        w = per_station[on] / per_station[on].sum()
        r_roll = float(np.sum(w * radii))            # rayon de roulement : celui qui équilibre les efforts de ripage (frottement uniforme)
        out.append({"k": k, "len": float(XS[on].max() - XS[on].min()) + 10.0, "rub": float(per_station[PAD > 0].sum() / f0),
                    "slip": float(np.sum(w * np.abs(radii - r_roll)) / r_roll), "span": float((radii.max() - radii.min()) / r_roll),
                    "n": int(np.sum(fg.sum(axis=1) > 0.05 * f0)), "u": float(u[:, 0].max())})
    return {key: float(np.mean([o[key] for o in out])) for key in out[0]}


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    linked = r5.design("aile-raide")
    free = dict(linked, kb=np.zeros(M))
    print("EMPREINTE ET RAIDEUR, charge par charge (moyenne de deux positions de roue)")
    print("  cas                              | empilage      | rentrée | raideur verticale | plumes | contact le long | charge sur le | écart de rayon | ripage | adhérence latérale")
    print("                                   |               |         |                   | au sol | de l'axe        | caoutchouc    | dans l'empreinte | moyen  | équivalente")
    cases = (("aval, grand diamètre, 60 N", 60.0, -6.0), ("léger, 60 N", 60.0, 8.0), ("croisière, 129 N", c1.W_CRUISE, 8.0), ("appuyé, 250 N", 250.0, 8.0),
             ("tension maxi, 432 N", c1.F_STOP, 12.0), ("surcharge, 600 N", 600.0, 12.0))
    for name, load, gamma in cases:
        for label, dsg in (("OK", linked), ("indépendantes", free)):
            p = patch(load, gamma, dsg)
            mu = p["rub"] * MU_RUBBER + (1 - p["rub"]) * MU_SKIN
            print("  {:<32} | {:<13} | {:4.1f} mm | {:6.1f} N/mm       | {:4.1f}   | {:5.0f} mm        | {:4.0f} %        | {:5.1f} %          | {:4.1f} % | {:.2f}".format(
                name, label, p["u"], p["k"], p["n"], p["len"], 100 * p["rub"], 100 * p["span"], 100 * p["slip"], mu))
    print("\nCOUPLAGE DÉRAPAGE / COMPRESSION (analytique)")
    print("  Rayon-ressort en biais, pente {:.2f} : un effort latéral T du sol sur la racine agit comme un effort radial de {:.2f} x T.".format(TAN_SPOKE, TAN_SPOKE))
    k0 = 1 / r4.C_ONE[0, 0]
    print("  Raideur d'une plume vue par le sol, {:.1f} N/mm sans frottement :".format(k0))
    for mu in (0.3, 0.5, 0.8):
        print("    frottement {:.1f} : {:5.1f} N/mm si la roue glisse VERS le bras (la plume rentre), {:5.1f} N/mm si elle glisse vers l'EXTÉRIEUR (la plume s'arc-boute)".format(
            mu, k0 / (1 + mu * TAN_SPOKE), k0 / (1 - mu * TAN_SPOKE)))
    print("  Arc-boutement complet (la plume ne rentre plus du tout) pour un frottement de {:.2f}.".format(1 / TAN_SPOKE))


if __name__ == "__main__":
    main()
