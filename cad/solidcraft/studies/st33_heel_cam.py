# DirtWing — étude st33 : CAME AU TALON DU BRAS OSCILLANT, courbe de let-off du module de roulage.
# Usage : py -3.13 cad/solidcraft/studies/st33_heel_cam.py      (Python pur ; écrit model/st33_letoff.png, aucun modèle)
#
# DÉCISIONS Steven 2026-12-26 (échange 137) :
# - la course de la roue en compression est réduite à environ 65 % ; la planche ne vient plus glisser au sol sur
#   le seul ressort ;
# - le rapport devient PROGRESSIF par une came au talon, et on édite la courbe de let-off avec cette came ;
# - la machine est obligatoirement chargée par le poids du pilote pour entrer dans son domaine de fonctionnement,
#   autour de la croisière, avec un minimum de réserve pour les appuis radicaux des virages soutenus ;
# - l'atterrissage est un autre cas : le système s'est complètement détendu au décollage, le let-off se recharge
#   donc à l'atterrissage (aidé par le planage de l'aile).
#
# MÉTHODE INVERSE. On se donne la courbe voulue « charge de roue selon la course » (table LAWS, à éditer), et on
# en déduit le rayon efficace de la came à chaque angle du bras : charge x bras de levier de la roue = tension du
# brin x rayon de la came, et le brin tiré est l'intégrale du rayon sur l'angle. La tension suit la loi du brin de
# la session pied de mât (fiche docs/INTERFACE_PIED_DE_MAT.md, posture de croisière).
#
# Hypothèses [H] : charge de roue en croisière 755 N (pilote 95 kg, aile 40 %, machine 20 kg) ; brin sans tirage
# quand le bras est en détente complète ; brin vertical renvoyé sans perte ; descente lente, sans frottement ;
# au-delà de 96 mm de brin la loi est prolongée à 19,5 N/mm (hors du domaine vérifié par la session pied de mât).
import math
import os

import numpy as np
from scipy.interpolate import PchipInterpolator

W = (95.0 * (1 - 0.40) + 20.0) * 9.81                # N, charge de roue en croisière [H]
ARM = 600.0
DROOP, CRUISE, FULL = -39.0, -23.3, 23.3
TRAVEL = 0.65                                        # part de la course de compression gardée (décision)
LAW = ((0.0, 3656.0), (60.0, 4989.0), (64.0, 5071.0), (80.0, 5389.0), (96.0, 5696.0))
S_MAX = 95.0                                         # mm de brin, limite des lames en croisière (499 MPa)
DECK = (48.0, 108.0)                                 # mm sous le pivot : dessus et dessous de la planche


def x_of(th):
    """Course de la roue depuis la détente complète (mm), pour l'angle du bras th (deg)."""
    return ARM * (math.sin(math.radians(th)) - math.sin(math.radians(DROOP)))


X_C = x_of(CRUISE)
X_END = X_C + TRAVEL * (x_of(FULL) - X_C)
TH_END = math.degrees(math.asin(X_END / ARM + math.sin(math.radians(DROOP))))

# Courbes proposées, à ÉDITER : (course en part de la course détente -> croisière, charge en part de la croisière)
# avant la croisière ; (part de la course croisière -> butée, charge) après. La croisière est toujours à (1, 1).
LAWS = {
    "A sans bosse": (((0.0, 0.10), (0.45, 0.80), (1.0, 1.00)), ((0.35, 1.25), (1.0, 2.00))),
    "B let-off 20 %": (((0.0, 0.10), (0.35, 1.25), (0.85, 0.97), (1.0, 1.00)), ((0.35, 1.25), (1.0, 2.00))),
    "C let-off 40 %": (((0.0, 0.10), (0.35, 1.67), (0.85, 0.97), (1.0, 1.00)), ((0.35, 1.25), (1.0, 2.00))),
}


def tension(s):
    for (s0, t0), (s1, t1) in zip(LAW, LAW[1:]):
        if s <= s1:
            return t0 + (t1 - t0) * (s - s0) / (s1 - s0)
    return LAW[-1][1] + 19.5 * (s - LAW[-1][0])


def curve(law):
    before, after = law
    xs = [X_C * a for a, _ in before] + [X_C + (X_END - X_C) * a for a, _ in after]
    fs = [W * f for _, f in before] + [W * f for _, f in after]
    return PchipInterpolator(xs, fs)


def solve(law, n=2000):
    f = curve(law)
    ths = np.linspace(DROOP, TH_END, n + 1)
    s, rows = 0.0, []
    for k, th in enumerate(ths):
        x = x_of(th)
        load = float(f(x))
        r = load * ARM * math.cos(math.radians(th)) / tension(s)
        rows.append((th, x, load, r, s, tension(s)))
        if k < n:
            s += r * math.radians(ths[1] - ths[0])
    return np.array(rows)


def report(name, t):
    th, x, load, r, s, ten = t.T
    ic = int(np.argmin(abs(th - CRUISE)))
    work = np.concatenate(([0.0], np.cumsum((load[1:] + load[:-1]) / 2 * np.diff(x)))) / 1000.0
    stiff = (load[ic + 5] - load[ic - 5]) / (x[ic + 5] - x[ic - 5])
    d2 = np.gradient(np.gradient(r, np.radians(th)), np.radians(th))
    convex = float(np.min(r + d2))
    print("{} :".format(name))
    print("   charge : pointe avant la croisiere {:.0f} N ({:.0f} % du poids porte), croisiere {:.0f} N, butee {:.0f} N ({:.1f} fois la croisiere)".format(
        load[:ic].max(), 100 * load[:ic].max() / W, load[ic], load[-1], load[-1] / W))
    print("   raideur en croisiere : {:+.2f} N/mm ({})".format(stiff, "stable" if stiff > 0 else "INSTABLE"))
    print("   energie : {:.0f} J stockes de la detente a la croisiere (recharge a l'atterrissage), {:.0f} J de plus jusqu'a la butee".format(work[ic], work[-1] - work[ic]))
    print("   brin tire : {:.0f} mm en croisiere, {:.0f} mm a la butee (limite {:.0f}) ; tension {:.0f} a {:.0f} N{}".format(
        s[ic], s[-1], S_MAX, ten[0], ten[-1], "" if s[-1] <= S_MAX else "  -> DEPASSE la limite des lames"))
    print("   rayon de la came : {:.0f} mm en detente, {:.0f} en croisiere, {:.0f} a la butee ; maximum {:.0f} mm a {:+.0f} deg".format(
        r[0], r[ic], r[-1], r.max(), th[int(np.argmax(r))]))
    print("   brin dans l'epaisseur de la planche (rayon entre {:.0f} et {:.0f} mm) : {} ; piste convexe : {} (min de r + r'' = {:.0f} mm)".format(
        DECK[0], DECK[1], "oui" if DECK[0] <= r[ic:].min() and r.max() <= DECK[1] else "non", "oui" if convex > 0 else "NON", convex))
    return work


# RÉSULTAT de la méthode inverse (échange 137) : aucune des courbes ci-dessus n'est réalisable par une came qui
# tourne avec le bras. Le bras ne tourne que de 46 deg ; or le rayon efficace r d'une piste convexe ne peut pas
# varier plus vite que celui d'un simple axe de talon (r + r'' >= 0, l'égalité étant l'axe : r = A cos(angle)).
# Une bosse de let-off avant la croisière demande r'' très négatif : hors de portée. D'où la méthode DIRECTE
# ci-dessous : on se donne un talon à axe simple (longueur A, angle du bras TH0 où son bras de levier est maximal)
# et on calcule la courbe de charge qu'il donne. Le brin est réglé pour que la croisière soit en équilibre.
HEELS = {
    "1  talon de 180 mm, levier maxi a +33 deg": (180.0, 33.0),
    "2  talon de 135 mm, levier maxi a +19 deg": (135.0, 19.0),
    "3  talon de 110 mm, levier maxi a  +5 deg": (110.0, 5.0),
}


def heel(length, th0, n=600):
    """Courbe d'un talon à axe simple : lignes (angle, course, charge, bras de levier, brin, tension)."""
    lev = lambda th: length * math.cos(math.radians(th - th0))
    pull = lambda th: length * (math.sin(math.radians(th - th0)) - math.sin(math.radians(DROOP - th0)))
    need = W * ARM * math.cos(math.radians(CRUISE)) / lev(CRUISE)             # tension qui équilibre la croisière
    lo, hi = -40.0, 200.0
    for _ in range(60):                                                       # brin déjà tiré en détente complète
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if tension(mid + pull(CRUISE)) < need else (lo, mid)
    s0 = (lo + hi) / 2
    rows = []
    for th in np.linspace(DROOP, TH_END, n + 1):
        s = s0 + pull(th)
        rows.append((th, x_of(th), tension(s) * lev(th) / (ARM * math.cos(math.radians(th))), lev(th), s, tension(s)))
    return np.array(rows)


def report_heel(name, t):
    th, x, load, r, s, ten = t.T
    ic = int(np.argmin(abs(th - CRUISE)))
    work = np.concatenate(([0.0], np.cumsum((load[1:] + load[:-1]) / 2 * np.diff(x)))) / 1000.0
    stiff = (load[ic + 5] - load[ic - 5]) / (x[ic + 5] - x[ic - 5])
    print("{} :".format(name))
    print("   charge tenue : {:.0f} N en detente ({:.0f} %), {:.0f} N en croisiere, {:.0f} N a la butee ({:.2f} fois la croisiere) ; raideur en croisiere {:+.2f} N/mm".format(
        load[0], 100 * load[0] / W, load[ic], load[-1], load[-1] / W, stiff))
    print("   energie : {:.0f} J de la detente a la croisiere, {:.0f} J de plus jusqu'a la butee".format(work[ic], work[-1] - work[ic]))
    print("   brin tire : {:.0f} mm en detente, {:.0f} en croisiere, {:.0f} a la butee (limite {:.0f}){}".format(
        s[0], s[ic], s[-1], S_MAX, "" if s[-1] <= S_MAX and s[0] >= 0 else "  -> HORS du domaine du brin"))
    print("   bras de levier : {:.0f} mm en detente, {:.0f} en croisiere, {:.0f} a la butee (epaisseur de la planche : {:.0f} a {:.0f} mm sous le pivot)".format(
        r[0], r[ic], r[-1], DECK[0], DECK[1]))


def main():
    print("Charge de roue en croisiere {:.0f} N [H]. Course de roue : {:.0f} mm de la detente a la croisiere, {:.0f} mm de la croisiere a la butee ({:.0f} % de la compression, bras a {:+.1f} deg).".format(
        W, X_C, X_END - X_C, 100 * TRAVEL, TH_END))
    print("--- Methode inverse : courbes voulues (NON realisables par une came qui tourne avec le bras) ---")
    for name, law in LAWS.items():
        report(name, solve(law))
    print("--- Methode directe : talon a axe simple (realisable) ---")
    out = {}
    for name, (length, th0) in HEELS.items():
        t = heel(length, th0)
        report_heel(name, t)
        out[name] = (t, None)
    wish = solve(LAWS["B let-off 20 %"])
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return 0
    fig, ax = plt.subplots(1, 3, figsize=(16, 5))
    for name, (t, work) in out.items():
        th, x, load, r, s, ten = t.T
        ax[0].plot(x - X_C, load, label=name)
        ax[1].plot(th, r, label=name)
        ax[2].plot(x - X_C, s, label=name)
    ax[0].plot(wish[:, 1] - X_C, wish[:, 2], color="gray", ls="--", label="let-off 20 % voulu (non réalisable)")
    ax[0].axhline(W, color="gray", ls=":")
    ax[0].axvline(0.0, color="gray", ls=":")
    ax[0].set(title="Charge de roue tenue par le ressort (N)", xlabel="course de la roue depuis la croisière (mm) ; négatif = détente")
    ax[1].axhspan(DECK[0], DECK[1], color="gray", alpha=0.15, label="épaisseur de la planche")
    ax[1].axvline(CRUISE, color="gray", ls=":")
    ax[1].set(title="Bras de levier du brin au talon (mm)", xlabel="angle du bras oscillant (deg) ; croisière à -23,3")
    ax[2].axhline(S_MAX, color="red", ls="--", label="limite des lames")
    ax[2].axvline(0.0, color="gray", ls=":")
    ax[2].set(title="Brin tiré au pied de mât (mm)", xlabel="course de la roue depuis la croisière (mm)")
    for a in ax:
        a.grid(alpha=0.3)
        a.legend(fontsize=8)
    fig.suptitle("st33 — talon du bras oscillant : trois talons à axe simple (réalisables). Charge de croisière {:.0f} N [H], butée à {:.0f} % de la compression".format(W, 100 * TRAVEL))
    fig.tight_layout()
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "model", "st33_letoff.png")
    fig.savefig(path, dpi=110)
    print("Figure :", os.path.normpath(path))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
