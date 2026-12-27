"""st55 — Étude (temps 2, calcul seul) : TALON DE ROUE POUR LE BALANCIER, peut-il doubler son levier ?

Décision de Steven, 2026-12-27 (échange 205) : balancier en bout de brin commun. Le brin de la roue ne reçoit plus
que la part k de la tension (k = 0,5 pour un balancier égal) : pour garder la même poussée à la roue, le levier du
talon doit être divisé par k (64 / 114 / 135 mm aujourd'hui, en détente / croisière / butée).
L'étude cherche, pour plusieurs parts k, le talon (rayon, calage) et le guide de queue qui redonnent ces leviers, sous
contraintes : le guide tient dans la planche (ou sur une potence au-dessus du pont, variante), l'axe du talon reste à
40 mm du sol au moins et ne dépasse pas l'arrière de la planche de plus de 60 mm. Repère : pivot du bras, X avant, Z haut.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import st34_heel2_route as r34  # noqa: E402

c = r34.c
TAIL_X, BOTTOM_Z, DECK_Z = -266.0, -108.0, -48.0          # queue, dessous et dessus de la planche, depuis le pivot
THS = [c.DROOP + (c.TH_END - c.DROOP) * k / 40 for k in range(41)]
REF = {}


def pin(a, off, th):
    q = math.radians(270.0 + th - off)
    return a * math.cos(q), a * math.sin(q)


def lever(a, off, sx, sz, th):
    px, pz = pin(a, off, th)
    dx, dz = sx - px, sz - pz
    return (pz * dx - px * dz) / math.hypot(dx, dz)


def pivot_height(th):
    return 345.0 - c.ARM * math.sin(math.radians(th))


def search(k, above_deck):
    best = None
    zs = range(int(BOTTOM_Z) + 8, (60 if above_deck else int(DECK_Z) - 8) + 1, 10)
    for a in range(140, 321, 10):
        for off in range(-60, 61, 5):
            pts = [pin(a, off, th) for th in THS]
            if min(pivot_height(th) + p[1] for th, p in zip(THS, pts)) < 40.0 or min(p[0] for p in pts) < TAIL_X - 60.0:
                continue
            for sx in range(int(TAIL_X) + 10, -60, 10):
                for sz in zs:
                    lv = [lever(a, off, sx, sz, th) for th in (c.DROOP, c.CRUISE, c.TH_END)]
                    if min(lv) <= 0:
                        continue
                    err = sum(abs(l * k / r - 1.0) for l, r in zip(lv, REF["lv"]))
                    if best is None or err < best[0]:
                        best = (err, a, off, sx, sz, lv)
    return best


def main():
    REF["lv"] = [lever(r34.A, r34.TH0, -220.0, r34.MID, th) for th in (c.DROOP, c.CRUISE, c.TH_END)]
    print("st55 - talon actuel : rayon {:.0f} mm, leviers {:.0f} / {:.0f} / {:.0f} mm (detente / croisiere / butee)".format(r34.A, *REF["lv"]))
    for k, name in ((0.5, "balancier 50 / 50"), (0.6, "60 / 40"), (0.67, "67 / 33"), (0.75, "75 / 25")):
        for above in (False, True):
            b = search(k, above)
            if b is None:
                print("  {} ({}) : aucune solution".format(name, "guide sur potence" if above else "guide dans la planche"))
                continue
            err, a, off, sx, sz, lv = b
            pts = [pin(a, off, th) for th in THS]
            cone = 0.5 * (1 - k) * 3660.0 * 93.0 / 600.0
            print("  {:17s} {:22s}: talon de {:3d} mm, guide a X {:4d}, Z {:4d} ; poussee a la roue {:3.0f} / {:3.0f} / {:3.0f} % de l'actuelle ; axe du talon : {:.0f} mm sous le dessous de planche au plus, {:.0f} mm du sol au plus pres, {:.0f} mm derriere la queue ; cone {:.0f} N en croisiere".format(
                name, "guide sur potence" if above else "guide dans la planche", a, sx, sz, *[100.0 * l * k / r for l, r in zip(lv, REF["lv"])],
                max(0.0, BOTTOM_Z - min(p[1] for p in pts)), min(pivot_height(th) + p[1] for th, p in zip(THS, pts)), max(0.0, TAIL_X - min(p[0] for p in pts)), cone))
    print("st55 : calcul seul, rien n'est enregistre")


if __name__ == "__main__":
    main()
