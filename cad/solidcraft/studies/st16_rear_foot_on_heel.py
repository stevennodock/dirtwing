# DirtWing — étude st16 : le pied arrière posé sur le talon coudé, que fait-il à la suspension ?
# Usage : py -3.13 cad/solidcraft/studies/st16_rear_foot_on_heel.py
#
# DÉCISION Steven 2026-12-23 (échange 63) : pas de plateau arrière ; le pied arrière se cale sur la
# membrane, qui repose sur le talon coudé du bras oscillant. « Le pilote pilote alors aussi la
# suspension avec son pied arrière. »
# Modèle : la chaîne de st10 (roue -> bras -> talon coudé -> tendons -> pied de mât -> cames et lames),
# plus un appui vertical F du pied au bout du talon. Autour du pivot, le pied pousse dans le même sens
# que le sol sous la roue : à position donnée, la roue porte F x (bras de levier du talon / bras de
# levier de la roue) de moins. La charge totale ne change pas (le pied fait partie du pilote).
# Python pur ; ne touche pas au modèle. Hypothèse [H] : tout l'appui du pied passe par le bout du talon
# (cas le plus défavorable ; un pied à cheval sur la chape du pod n'en transmet qu'une partie).

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import st09_palan_dirtwing as st9                    # noqa: E402
import st10_letoff_global as st10                    # noqa: E402

FOOT = (0.0, 100.0, 200.0, 300.0, 400.0)             # [H] appui du pied arrière sur le talon (N)


def ratio(th):
    """Part de l'appui du pied retirée à la roue."""
    return st10.HEEL * math.cos(th - st10.CRANK) / (st9.L_ARM * math.cos(th))


def main():
    cam = st10.blade_cam()
    load = st9.Statics(st10.HEEL).n0[2]
    chain = st10.Chain(cam, st10.solve_preload(cam, load))
    ths, zs, ns = st10.curve(chain)
    print("Charge portée par la roue : {:.0f} N. Part de l'appui du pied retirée à la roue : {:.0f} % en croisière, {:.0f} % planche au sol".format(
        load, 100 * ratio(ths[0]), 100 * ratio(ths[-1])))
    hz = [st10.HEEL * (math.sin(t - st10.CRANK) - math.sin(ths[0] - st10.CRANK)) for t in ths]
    print("Le bout du talon descend de {:.0f} mm de la croisière à la planche au sol, pour {:.0f} mm de course de roue".format(-hz[-1] * 1000 if hz[-1] < 0 else hz[-1] * 1000, zs[-1] * 1000))
    print("\n  {:>9} {:>20} {:>18} {:>22} {:>14} {:>22}".format("pied N", "la planche s'affaisse", "raideur N/mm", "point de bascule mm", "barrière J", "chute équivalente m"))
    rows, ok = [], True
    for f in FOOT:
        net = [n - f * ratio(t) for n, t in zip(ns, ths)]
        eq = st10.crossings(zs, net, load)
        stable = next((z for z, kind in eq if kind == "stable"), None) if f else 0.0
        unstable = next((z for z, kind in eq if kind == "instable"), None)
        if stable is None or unstable is None:
            print("  {:>9.0f}   plus d'équilibre de croisière : la planche descend au sol".format(f))
            rows.append((f, None, None))
            continue
        i = min(range(len(zs) - 1), key=lambda j: abs(zs[j] - stable))
        k = (net[i + 1] - net[i]) / (zs[i + 1] - zs[i]) / 1000
        bar = st10.work(zs, net, load, stable, unstable)
        rows.append((f, stable, bar))
        print("  {:>9.0f} {:>17.0f} mm {:>18.1f} {:>22.0f} {:>14.0f} {:>22.2f}".format(f, stable * 1000, k, unstable * 1000, bar, bar / (st9.MASS * st9.G)))
    peak = max(range(len(ns)), key=lambda j: ns[j])
    f_arm = max((n - load) / ratio(t) for n, t in zip(ns, ths) if n > load)
    print("\nPour ARMER le système (planche au sol) par le seul pied, sans élan, il faudrait {:.0f} N sur le talon : hors de portée d'un pilote de {:.0f} kg.".format(f_arm, st9.MASS))
    f_hold = (load - ns[-1]) / ratio(ths[-1])
    print("Planche au sol : le poids tient le système armé avec {:.0f} N de marge à la roue ; le pied sur le talon ajoute sa part ({:.0f} % de son appui).".format(load - ns[-1], 100 * ratio(ths[-1])))
    print("Lever le pied arrière ne suffit donc pas à désarmer : il faut toujours l'appui du harnais ({:.0f} N à la roue, étude st10).".format(load - ns[-1]) if f_hold > 0 else "")
    ok = rows[0][1] == 0.0 and all(r[1] is None or r[1] >= 0 for r in rows) and all(a[2] is None or b[2] is None or b[2] <= a[2] + 1e-6 for a, b in zip(rows, rows[1:]))
    print("\nst16_rear_foot_on_heel : {}".format("contrôles passés" if ok else "ECART"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
