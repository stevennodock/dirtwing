# DirtWing — étude st10 : le LET-OFF GLOBAL, de la roue centrale jusqu'aux deux lames.
# Usage : py -3.13 cad/solidcraft/studies/st10_letoff_global.py      (depuis la racine du dépôt)
#
# Décisions de Steven du 2026-12-23 (échange 51) : talon COUDÉ de 200 mm relevé de 27 deg,
# rappel par BOUCLE FERMÉE sur le pied de mât, roulis tenu par un CENTRAGE À SEUIL.
# Cette étude chaîne, en pompage pur (les ailes ne prennent que quelques pour cent de la charge) :
#   roue centrale -> bras de 600 -> talon coudé -> deux tendons -> pied de mât (rapport g) ->
#   tirage des deux cames -> deux lames (loi réelle de dw_blade + dw_cam, 75 % de let-off).
# Travaux virtuels : N . d(course de roue) = F_tirage . d(tirage), donc
#   N(th) = F_tirage(x) . g . h . cos(th - coude) / (L . cos(th)),   x = x0 + g . u(th),
# où u est la course du tendon et x0 le tirage déjà pris en croisière.
# Réglage : g est tel que la planche au sol corresponde au tirage complet ; x0 est résolu pour
# que la roue porte sa charge de croisière sur la branche MONTANTE de la loi (équilibre stable).
# Boucle fermée : le pied de mât et la roue sont liés dans les deux sens ; un effort du harnais
# sur le haut du pied de mât s'ajoute donc à l'appui de la roue (ici ramené à la roue, [H]).
#
# Python pur + matplotlib. Ne touche pas au modèle. Écrit model/st10_letoff.gif.
# [H] = hypothèse de Claude à valider.

import math
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt                      # noqa: E402
from matplotlib.animation import FuncAnimation, PillowWriter   # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, HERE)

import dw01_parameters                               # noqa: E402
import dw_blade                                      # noqa: E402
import dw_cam                                        # noqa: E402
import st09_palan_dirtwing as st9                    # noqa: E402

OUT = os.path.join(HERE, "..", "model")
HEEL, CRANK = 0.200, math.radians(27.0)              # DÉCISION Steven 2026-12-23 : talon coudé
N_BLADES = 2
HARNESS = (0.0, 100.0, 200.0)                        # [H] appui apporté par le harnais, ramené à la roue (N)
STEPS = 240


def blade_cam():
    v = {n: float(e) for n, u, e, _ in dw01_parameters.PARAMS if e.replace(".", "").replace("-", "").isdigit()}
    blade = dw_blade.Blade(**dict(dw_blade.DEFAULT, pin_height=v["blade_pin_height"], pin_inset=v["blade_pin_inset"]))
    return dw_cam.Cam(blade, **dw_cam.DEFAULT)


def tendon_stroke(th):
    return HEEL * (math.sin(th - CRANK) - math.sin(st9.TH_CRUISE - CRANK))


U_MAX = tendon_stroke(st9.TH_MAX)


class Chain:
    def __init__(self, cam, x0):
        self.cam, self.x0 = cam, x0
        self.draw = cam.p["draw_length"] / 1000.0
        self.g = (self.draw - x0) / U_MAX            # rapport du pied de mât : tirage des cames / course des tendons

    def draw_at(self, th):
        return self.x0 + self.g * tendon_stroke(th)

    def wheel_force(self, th):
        f = N_BLADES * self.cam.at_draw(max(0.0, min(self.draw, self.draw_at(th))) * 1000.0)[3]
        return f * self.g * HEEL * math.cos(th - CRANK) / (st9.L_ARM * math.cos(th))

    def tendon(self, th):
        return self.wheel_force(th) * st9.L_ARM * math.cos(th) / (HEEL * math.cos(th - CRANK)) / 2     # par côté


def solve_preload(cam, load):
    """Tirage x0 en croisière, sur la branche montante, pour que la roue porte load."""
    peak_x = max(range(len(cam.f_draw)), key=lambda i: cam.f_draw[i])
    lo, hi = 0.0, cam.x_draw[peak_x] / 1000.0
    f = lambda x0: Chain(cam, x0).wheel_force(st9.TH_CRUISE) - load
    if f(lo) > 0 or f(hi) < 0:
        raise ValueError("la charge de croisière n'est pas sur la branche montante")
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if f(mid) < 0 else (lo, mid)
    return (lo + hi) / 2


def curve(chain):
    ths = [st9.TH_CRUISE + (st9.TH_MAX - st9.TH_CRUISE) * i / STEPS for i in range(STEPS + 1)]
    return ths, [st9.travel(t) for t in ths], [chain.wheel_force(t) for t in ths]


def crossings(zs, ns, load):
    """Équilibres N = load : (course, 'stable' | 'instable')."""
    out = []
    for i in range(len(zs) - 1):
        a, b = ns[i] - load, ns[i + 1] - load
        if a == 0 or a * b < 0:
            z = zs[i] + (zs[i + 1] - zs[i]) * a / (a - b)
            out.append((z, "stable" if b > a else "instable"))
    return out


def work(zs, ns, load, z1, z2):
    """Travail de (N - load) entre z1 et z2 (J) : positif si le ressort l'emporte."""
    tot = 0.0
    for i in range(len(zs) - 1):
        a, b = max(zs[i], z1), min(zs[i + 1], z2)
        if b > a:
            tot += ((ns[i] + ns[i + 1]) / 2 - load) * (b - a)
    return tot


def animate(chain, zs, ns, load, armed_gap):
    fig, axes = plt.subplots(1, 2, figsize=(13, 6.2), gridspec_kw={"width_ratios": [1, 1.25]})
    fig.subplots_adjust(left=0.05, right=0.98, top=0.88, bottom=0.11, wspace=0.16)
    fig.suptitle("Let-off global : croisière, compression, armé planche au sol, puis détente déclenchée par le harnais", fontsize=11)
    n1 = 40
    up = [i / (n1 - 1) for i in range(n1)]
    seq = [(0.0, 0.0)] * 8 + [(u, 0.0) for u in up] + [(1.0, 0.0)] * 10 + [(1.0, armed_gap + 60.0)] * 6 + [(1 - u, armed_gap + 60.0) for u in up] + [(0.0, 0.0)] * 6

    def update(i):
        frac, extra = seq[i]
        th = st9.TH_CRUISE + (st9.TH_MAX - st9.TH_CRUISE) * frac
        st9._draw_side(axes[0], th, HEEL, CRANK, "bras à {:+.0f} deg ; tendon {:.2f} kN par côté".format(math.degrees(th), chain.tendon(th) / 1000))
        ax = axes[1]
        ax.clear()
        ax.plot([z * 1000 for z in zs], ns, color="#c0392b", lw=2, label="appui de la roue donné par les lames")
        if extra:
            ax.plot([z * 1000 for z in zs], [n + extra for n in ns], color="#27ae60", lw=1.5, ls="--", label="avec {:.0f} N apportés par le harnais".format(extra))
        ax.axhline(load, color="black", lw=1, label="charge de croisière sur la roue ({:.0f} N)".format(load))
        ax.plot(st9.travel(th) * 1000, chain.wheel_force(th) + extra, "o", color="black", ms=8)
        ax.set_xlabel("course de la roue (mm), 0 = croisière, {:.0f} = planche au sol".format(zs[-1] * 1000))
        ax.set_ylabel("effort vertical à la roue (N)")
        ax.set_ylim(0, max(ns) * 1.25)
        ax.grid(alpha=0.3)
        ax.legend(fontsize=8, loc="upper right")
    anim = FuncAnimation(fig, update, frames=len(seq), interval=80)
    path = os.path.join(OUT, "st10_letoff.gif")
    anim.save(path, writer=PillowWriter(fps=12))
    plt.close(fig)
    return path


def main():
    os.makedirs(OUT, exist_ok=True)
    ok = True

    def check(name, cond, detail=""):
        nonlocal ok
        ok = ok and cond
        print("  {}  {} {}".format("OK   " if cond else "ECART", name, detail))

    cam = blade_cam()
    load = st9.Statics(HEEL).n0[2]
    print("Une lame et ses cames : pointe {:.0f} N, vallée {:.0f} N, let-off {:.0f} %, {:.0f} J sur {:.0f} mm de tirage".format(
        cam.f_peak, cam.f_valley, 100 * cam.let_off, cam.energy_j, cam.p["draw_length"]))
    x0 = solve_preload(cam, load)
    chain = Chain(cam, x0)
    ths, zs, ns = curve(chain)
    print("Réglage : tirage déjà pris en croisière {:.1f} mm ; rapport du pied de mât {:.2f} (course des tendons {:.0f} mm -> tirage {:.0f} mm)".format(
        x0 * 1000, chain.g, U_MAX * 1000, (chain.draw - x0) * 1000))
    check("la roue porte sa charge en croisière", abs(ns[0] - load) < 0.5, "{:.0f} N".format(ns[0]))
    check("la planche au sol correspond au tirage complet", abs(chain.draw_at(st9.TH_MAX) - chain.draw) < 1e-9)
    e_chain = work(zs, ns, 0.0, zs[0], zs[-1])
    e_cam = N_BLADES * (cam.energy_j - sum((cam.f_draw[i] + cam.f_draw[i + 1]) / 2 * (cam.x_draw[i + 1] - cam.x_draw[i]) / 1000
                                         for i in range(len(cam.x_draw) - 1) if cam.x_draw[i + 1] <= x0 * 1000))
    check("le travail à la roue est l'énergie reçue par les lames (travaux virtuels)", abs(e_chain - e_cam) < 0.02 * e_cam, "{:.0f} J contre {:.0f} J".format(e_chain, e_cam))
    k_peak = max(range(len(ns)), key=lambda i: ns[i])
    n_peak, n_end = ns[k_peak], ns[-1]
    print("\nEffort à la roue : {:.0f} N en croisière, pointe {:.0f} N ({:.1f} fois la charge) à {:.0f} mm de course, {:.0f} N planche au sol".format(
        ns[0], n_peak, n_peak / load, zs[k_peak] * 1000, n_end))
    print("LET-OFF GLOBAL vu de la roue : {:.0f} %  (cames {:.0f} %, le talon coudé et le bras font le reste)".format(100 * (1 - n_end / n_peak), 100 * cam.let_off))
    print("Raideur de pompage en croisière : {:.1f} N/mm".format((ns[1] - ns[0]) / (zs[1] - zs[0]) / 1000))
    print("Tension d'un tendon : {:.2f} kN en croisière, {:.2f} kN maxi, {:.2f} kN planche au sol".format(
        chain.tendon(ths[0]) / 1000, max(chain.tendon(t) for t in ths) / 1000, chain.tendon(ths[-1]) / 1000))
    eq = crossings(zs, ns, load)
    print("\nÉquilibres sous la charge de croisière :")
    for z, kind in eq:
        print("  course {:.0f} mm : {}".format(z * 1000, kind))
    armed = n_end < load
    print("  planche au sol : {}".format("le poids tient le système ARMÉ ({:.0f} N de trop pour les lames)".format(load - n_end) if armed
                                         else "les lames repoussent la planche ({:.0f} N de plus que la charge)".format(n_end - load)))
    check("la croisière est un équilibre stable", bool(eq) and eq[0][1] == "stable" and abs(eq[0][0]) < 1e-3)
    if len(eq) > 1:
        z_u = eq[1][0]
        print("  énergie à fournir pour passer de la croisière au point de bascule ({:.0f} mm) : {:.0f} J, soit une chute de {:.2f} m du pilote".format(
            z_u * 1000, work(zs, ns, load, 0.0, z_u), work(zs, ns, load, 0.0, z_u) / (st9.MASS * st9.G)))
        print("  énergie rendue de la bascule à la planche au sol : {:.0f} J".format(-work(zs, ns, load, z_u, zs[-1])))
    print("  énergie stockée dans les lames, planche au sol : {:.0f} J".format(N_BLADES * cam.energy_j))
    print("\nHarnais (boucle fermée : son effort s'ajoute à l'appui de la roue) [H]")
    for h in HARNESS:
        e2 = crossings(zs, [n + h for n in ns], load)
        hold = n_end + h < load
        rise = "inchangée" if not h else "plus haute de {:.0f} mm environ (raideur locale)".format(h / ((ns[1] - ns[0]) / (zs[1] - zs[0])) * 1000)
        print("  +{:>3.0f} N : croisière {} ; planche au sol {}".format(h, rise, "tenue armée" if hold else "LIBÉRÉE : la détente part"))
    # Précision de Steven (2026-12-23, échange 52) : la croisière résiste aux grosses réceptions par
    # la compression du pied de mât ; plus le pilote se place en arrière, plus la tension est forte,
    # et c'est elle qui donne le décollage en sortie de tremplin.
    print("\nPilote en arrière : appui apporté par le pied de mât, ramené à la roue [H], et ce qu'il change")
    print("  {:>8} {:>22} {:>26} {:>24}".format("appui N", "bascule à (mm)", "réception absorbée (J, m)", "planche au sol"))
    for h in (0.0, 100.0, 200.0, 300.0, 400.0):
        nh = [n + h for n in ns]
        unstable = [z for z, kind in crossings(zs, nh, load) if kind == "instable"]
        z_lim = unstable[0] if unstable else zs[-1]
        e = work(zs, nh, load, 0.0, z_lim)
        print("  {:>8.0f} {:>22} {:>17.0f} J, {:.2f} m {:>24}".format(
            h, "{:.0f}".format(z_lim * 1000) if unstable else "aucune", e, e / (st9.MASS * st9.G),
            "tenue armée" if nh[-1] < load else "repoussée de {:.0f} N".format(nh[-1] - load)))
    arm_r, harness_h = 0.20, 1.00                                 # [H] bras du tendon sur le pied de mât, hauteur du harnais
    ratio = harness_h / arm_r * (ns[0] / (2 * chain.tendon(ths[0]))) * chain.g
    print("  ordre de grandeur [H] : harnais à {:.2f} m sur le pied de mât, tendons à {:.2f} m -> 100 N au harnais = {:.0f} N à la roue".format(
        harness_h, arm_r, 100 * ratio))
    gap = max(0.0, load - n_end)
    print("  seuil de déclenchement : {:.0f} N ramenés à la roue".format(gap))
    print("Animation :", os.path.relpath(animate(chain, zs, ns, load, gap), os.path.join(HERE, "..", "..", "..")))
    print("\nst10_letoff_global : {}".format("contrôles passés" if ok else "ECART"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
