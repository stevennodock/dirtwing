# DirtWing — étude st17 : diagramme fonctionnel de circulation des palans et des poulies.
# Usage : py -3.13 cad/solidcraft/studies/st17_palans_circulation.py
#
# Demande de Steven (2026-12-23, échange 64) : mettre en place le diagramme fonctionnel de
# circulation des palans et poulies, sur le pod monobloc (dw04) et le pied de mât en fourche (dw06).
# Rappel des décisions : ressort unique = les deux lames dans le pied de mât ; talon coudé ; boucle
# FERMÉE par le pied de mât (tendon en compression, brin de retour en détente) ; harnais qui tire le
# sommet du pied de mât vers l'arrière et tend le système ; centrage en roulis à seuil ; pied arrière
# posé sur le talon.
# Ce que l'étude chiffre, parce que le pod n'a plus de structure haute à l'arrière :
# 1. le trajet du TENDON du talon : où mettre sa première poulie ? On compare le tendon vertical idéal
#    de st10 (référence, plus de support pour lui), une poulie en haut de l'arrière de l'hiloire, une
#    poulie sur le pont, et un câble direct vers la jambe de la fourche ;
# 2. le sens d'arrivée du tendon sur le pied de mât : pour que le harnais (sommet vers l'arrière)
#    TENDE le système, le tendon doit tirer son point d'attache vers l'AVANT ;
# 3. le brin de retour : la boucle garde-t-elle sa longueur sur tout le débattement ?
# Python pur ; cotes lues dans la table de dw01. Écrit model/st17_palans.png. Ne touche pas au modèle.

import math
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt                      # noqa: E402
from matplotlib.patches import FancyBboxPatch        # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
import dw01_parameters                               # noqa: E402
import st09_palan_dirtwing as st9                    # noqa: E402
import st10_letoff_global as st10                    # noqa: E402

OUT = os.path.join(HERE, "..", "model")
V = {n: float(e) for n, u, e, _ in dw01_parameters.PARAMS if e.replace(".", "").replace("-", "").isdigit()}
C0, T = V["swing_pivot_above_base"], V["pod_thickness"]
HEEL, CRANK, FOOT, L = V["swing_heel_len"], math.radians(V["swing_heel_rise"]), V["swing_foot_offset"], V["swing_length"]
U_WHEEL = L + math.sqrt((V["wheel_tire_d"] / 2) ** 2 - C0 ** 2) + 25.0
U_M = L * math.cos(st9.TH_CRUISE)                                   # axe de la fourche : aplomb de l'axe de roue en croisière
HUMP_TOP = T + V["pod_hump_h"]
PIN = (U_M, T + V["mast_hinge_above_top"] + V["mast_tendon_arm"])   # attache du tendon sur la jambe, fourche droite
P_HUMP = (V["pod_hump_rear"] + 110.0, HUMP_TOP + 15.0)              # [H] poulie en haut de l'arrière de l'hiloire
P_DECK = (V["pod_hump_rear"] - 30.0, T + 25.0)                      # [H] poulie sur le pont, devant la chape
P_FRONT = (U_WHEEL + V["pod_hump_front"] - 60.0, HUMP_TOP + 15.0)   # [H] poulie de renvoi en haut de l'avant de l'hiloire
STEPS = 240


def heel(th):
    e = CRANK - th
    return (-HEEL * math.cos(e), C0 + HEEL * math.sin(e))


def foot(th):
    return (FOOT * math.cos(th), C0 + FOOT * math.sin(th))


def axle(th):
    return (L * math.cos(th), C0 + L * math.sin(th))


THS = [st9.TH_CRUISE + (st9.TH_MAX - st9.TH_CRUISE) * i / STEPS for i in range(STEPS + 1)]
ZS = [st9.travel(t) for t in THS]


class Route:
    """Un trajet du tendon : stroke(th) = longueur de câble tirée depuis la croisière (m)."""

    def __init__(self, name, first):
        self.name, self.first = name, first
        if first is None:
            self.s = [st10.tendon_stroke(t) for t in THS]
        else:
            d0 = math.dist(heel(THS[0]), first)
            self.s = [(math.dist(heel(t), first) - d0) / 1000.0 for t in THS]

    def lever(self, i):
        """Bras de levier du tendon autour du pivot (mm) : câble tiré par radian de rotation du bras."""
        j, k = max(0, i - 1), min(STEPS, i + 1)
        return 1000.0 * (self.s[k] - self.s[j]) / (THS[k] - THS[j])

    def solve(self, cam, load):
        draw = cam.p["draw_length"] / 1000.0
        self.monotone = all(b >= a - 1e-9 for a, b in zip(self.s, self.s[1:]))
        s_max = max(self.s)

        def forces(x0):
            g = (draw - x0) / s_max
            out = []
            for i, t in enumerate(THS):
                x = max(0.0, min(draw, x0 + g * self.s[i]))
                out.append(st10.N_BLADES * cam.at_draw(x * 1000.0)[3] * g * self.lever(i) / 1000.0 / (st9.L_ARM * math.cos(t)))
            return g, out
        peak_x = max(range(len(cam.f_draw)), key=lambda i: cam.f_draw[i])
        lo, hi = 0.0, cam.x_draw[peak_x] / 1000.0
        if forces(hi)[1][0] < load:
            self.ok = False
            return self
        for _ in range(50):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if forces(mid)[1][0] < load else (lo, mid)
        self.x0 = (lo + hi) / 2
        self.g, self.ns = forces(self.x0)
        self.ok = True
        self.peak = max(self.ns)
        eq = st10.crossings(ZS, self.ns, load)
        self.unstable = next((z for z, kind in eq if kind == "instable"), None)
        self.barrier = st10.work(ZS, self.ns, load, 0.0, self.unstable) if self.unstable else None
        self.tension = self.ns[0] * st9.L_ARM * math.cos(THS[0]) / (self.lever(0) / 1000.0) / 2
        return self


def loop_slack(route, top):
    """Boucle fermée : le brin de retour part de la poulie de pied du bras vers la poulie top. Avec le meilleur
    rapport de rayons sur le pied de mât, jeu maximal de la boucle (mm) sur le débattement."""
    d0 = math.dist(foot(THS[0]), top)
    back = [(d0 - math.dist(foot(t), top)) / 1000.0 for t in THS]            # câble RENDU par le brin de retour en compression
    k = route.s[-1] / back[-1] if back[-1] else float("inf")
    return k, back[-1] * 1000.0, max(abs(a - k * b) for a, b in zip(route.s, back)) * 1000.0


def figure(routes, chosen):
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(17, 8.2), gridspec_kw={"width_ratios": [1.25, 1]})
    fig.subplots_adjust(left=0.02, right=0.99, top=0.93, bottom=0.03, wspace=0.03)
    fig.suptitle("DirtWing : circulation des palans et des poulies (proposition à valider) ; vue de côté en croisière, et schéma fonctionnel", fontsize=12)
    th = THS[0]
    # --- vue de côté, dans le repère du pod
    nose = U_WHEEL + V["pod_nose_ahead"]
    ax.add_patch(plt.Rectangle((-V["pod_rear"], 0), nose + V["pod_rear"], T, color="#d9d2c0"))
    h0, h1 = V["pod_hump_rear"], U_WHEEL + V["pod_hump_front"]
    ax.add_patch(plt.Polygon([(h0, T), (h0 + 45, HUMP_TOP), (h1 - 45, HUMP_TOP), (h1, T)], color="#e9e3d3", ec="#8a8372"))
    ax.add_patch(plt.Rectangle((nose - V["pod_rim_len"], T), V["pod_rim_len"], V["pod_rim_h"], color="#d9d2c0"))
    ax.add_patch(plt.Circle((0, C0), V["pod_lug_r"], color="#d9d2c0", ec="#8a8372"))
    a, hl, ft = axle(th), heel(th), foot(th)
    ax.add_patch(plt.Circle(a, V["wheel_tire_d"] / 2, fill=False, ec="black", lw=5))
    ax.plot([0, a[0]], [C0, a[1]], color="#444444", lw=6, solid_capstyle="round")
    ax.plot([0, hl[0]], [C0, hl[1]], color="#444444", lw=6, solid_capstyle="round")
    ax.plot([-V["pod_rear"], h0 + V["pod_membrane_front"]], [T + 40, HUMP_TOP], color="#30a0c0", lw=2, ls="--")
    hinge = (U_M, T + V["mast_hinge_above_top"])
    top = (U_M, hinge[1] + V["mast_height"])
    ax.plot([hinge[0], top[0]], [hinge[1], top[1]], color="#b03a2e", lw=7, solid_capstyle="round")
    ax.plot(*hinge, "o", color="white", mec="#b03a2e", ms=11, mew=3)
    # ailes
    wu = U_WHEEL + V["wing_pivot_ahead"]
    drop = math.radians(39.0)
    tip = (wu + V["wing_length"] * math.cos(drop), T / 2 - V["wing_length"] * math.sin(drop))
    ax.plot([wu, tip[0]], [T / 2, tip[1]], color="#2e6fd6", lw=5)
    ax.add_patch(plt.Circle(tip, 145, color="#f2c200", ec="black"))
    ax.plot(wu, T / 2, "o", color="white", mec="#2e6fd6", ms=10, mew=3)
    ground = a[1] - V["wheel_tire_d"] / 2
    ax.plot([-500, 1700], [ground, ground], color="#777777", lw=2)

    def pulley(p, label, dy=28, col="black"):
        ax.add_patch(plt.Circle(p, 22, fill=True, fc="white", ec=col, lw=2.5, zorder=5))
        ax.annotate(label, p, xytext=(p[0], p[1] + dy + 22), ha="center", fontsize=8, zorder=6)
    # circuit 1 : tendon du talon -> poulie arrière -> renvoi avant -> entrée du pied de mât PAR L'AVANT
    red = "#d62728"
    ax.plot([hl[0], chosen[0], P_FRONT[0], PIN[0]], [hl[1], chosen[1], P_FRONT[1], PIN[1]], color=red, lw=2.5, zorder=4)
    ax.plot([PIN[0], PIN[0]], [PIN[1], PIN[1] + 420], color=red, lw=2.5, ls=":", zorder=4)
    ax.plot(*hl, "o", color=red, ms=9, zorder=6)
    pulley(chosen, "P1 poulie de talon\n(haut de l'arrière de l'hiloire)")
    pulley(P_FRONT, "P2 renvoi avant")
    ax.plot(*PIN, "s", color=red, ms=9, zorder=6)
    ax.annotate("entrée du tendon\ndans la jambe", PIN, xytext=(PIN[0] + 60, PIN[1] - 95), fontsize=8, arrowprops={"arrowstyle": "-", "color": red})
    # circuit 2 : brin de retour, de la poulie de pied à l'arrière du pied de mât
    blue = "#1f77b4"
    back_pin = (U_M, PIN[1] + 90)
    p3 = (chosen[0] + 60, chosen[1])
    ax.plot([ft[0], p3[0], back_pin[0]], [ft[1], p3[1], back_pin[1]], color=blue, lw=2.5, zorder=4)
    ax.plot(*ft, "o", color=blue, ms=9, zorder=6)
    ax.plot(*back_pin, "s", color=blue, ms=9, zorder=6)
    pulley(p3, "P3", dy=-75)
    # blocs dans le mât : cames et lames
    ax.add_patch(FancyBboxPatch((U_M - 70, PIN[1] + 430), 140, 300, boxstyle="round,pad=6", fc="#fff3d6", ec="#b8860b", lw=2, zorder=3))
    ax.text(U_M, PIN[1] + 580, "cames à let-off\n+ 2 lames\n(ressort unique)", ha="center", va="center", fontsize=8.5, zorder=7)
    # harnais, pied arrière
    green = "#2ca02c"
    ax.annotate("", (top[0] - 420, top[1] - 260), top, arrowprops={"arrowstyle": "-|>", "color": green, "lw": 3})
    ax.text(top[0] - 430, top[1] - 300, "harnais : le pilote tire\nle sommet vers l'arrière", color=green, fontsize=9, ha="center", va="top")
    ax.annotate("", (hl[0], hl[1] + 20), (hl[0], hl[1] + 230), arrowprops={"arrowstyle": "-|>", "color": "#7f3fbf", "lw": 3})
    ax.text(hl[0], hl[1] + 240, "pied arrière\nsur le talon\n(membrane)", color="#7f3fbf", fontsize=9, ha="center", va="bottom")
    ax.annotate("", (nose - 190, T + 10), (nose - 190, T + 200), arrowprops={"arrowstyle": "-|>", "color": "#7f3fbf", "lw": 3})
    ax.text(nose - 190, T + 210, "pied avant", color="#7f3fbf", fontsize=9, ha="center", va="bottom")
    # circuit 3 : palan d'aile
    org = "#ff7f0e"
    lever = (wu - 60 * math.sin(drop) * 2.2, T / 2 + 130)
    ax.plot([wu, lever[0]], [T / 2, lever[1]], color="#2e6fd6", lw=4)
    ax.plot([lever[0], U_M + 150], [lever[1], T + 35], color=org, lw=2.5, zorder=4)
    pulley((U_M + 150, T + 35), "D différentiel\nde roulis à seuil", dy=-95, col=org)
    ax.plot([U_M + 150, U_M], [T + 35, PIN[1] - 110], color=org, lw=2.5, ls=":", zorder=4)
    ax.text(U_M + 250, T + 150, "?", color=org, fontsize=20, weight="bold")
    ax.text(-480, ground + 40, "rouge : tendon (se tend quand la roue monte)\nbleu : brin de retour (se tend quand la roue descend)\norange : palans d'aile ; pointillé : liaison à décider",
            fontsize=8.5, va="bottom")
    ax.set_xlim(-520, 1720)
    ax.set_ylim(ground - 60, top[1] + 120)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    # --- schéma fonctionnel
    bx.set_xlim(0, 100)
    bx.set_ylim(0, 100)
    bx.axis("off")

    def box(x, y, w, h, text, fc="#f4f4f4", ec="black"):
        bx.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.6", fc=fc, ec=ec, lw=1.6))
        bx.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=8.5)
        return (x, y, w, h)

    def link(a, b, text, col, side=("r", "l"), ls="-", off=0.0, both=False):
        pt = lambda r, s: {"r": (r[0] + r[2], r[1] + r[3] / 2 + off), "l": (r[0], r[1] + r[3] / 2 + off), "t": (r[0] + r[2] / 2 + off, r[1] + r[3]), "b": (r[0] + r[2] / 2 + off, r[1])}[s]
        p, q = pt(a, side[0]), pt(b, side[1])
        bx.annotate("", q, p, arrowprops={"arrowstyle": "<|-|>" if both else "-|>", "color": col, "lw": 2.2, "ls": ls})
        bx.text((p[0] + q[0]) / 2, (p[1] + q[1]) / 2 + 1.6, text, ha="center", va="bottom", fontsize=7.6, color=col)
    sol = box(2, 44, 16, 9, "SOL\nsous la roue")
    bras = box(26, 40, 20, 17, "BRAS OSCILLANT\npivot sur le pod\ntalon coudé (arrière)\npoulie de pied (avant)")
    p1 = box(54, 60, 18, 9, "P1 + P2\npoulies sur l'hiloire", fc="#fdeaea", ec=red)
    p3b = box(54, 36, 18, 9, "P3\npoulie sur l'hiloire", fc="#e6f0fa", ec=blue)
    mat = box(78, 40, 20, 26, "PIED DE MÂT\nen fourche\n(levier, un axe)\n\nquadrant à\ndeux brins", fc="#fbe3e0", ec="#b03a2e")
    cam = box(78, 76, 20, 14, "CAMES à let-off\n+ 2 LAMES\nressort unique\n(dans le mât)", fc="#fff3d6", ec="#b8860b")
    pil = box(40, 82, 24, 12, "PILOTE\nharnais + 2 pieds", fc="#eaf6ea", ec=green)
    ailes = box(2, 8, 20, 14, "AILE G / AILE D\naxe transversal\ncône au sol", fc="#e6eefc", ec="#2e6fd6")
    dif = box(36, 8, 24, 14, "DIFFÉRENTIEL DE ROULIS\ncentrage à seuil\n(un palan par aile)", fc="#fff0e0", ec=org)
    pod = box(70, 8, 28, 12, "POD (coque)\nporte les axes et les poulies", fc="#eeeeee")
    link(sol, bras, "effort de roue", "black")
    link(bras, p1, "tendon x 2 (talon)", red, side=("t", "l"))
    link(p1, mat, "arrive par l'AVANT", red)
    link(bras, p3b, "brin de retour (pied)", blue, side=("b", "l"), both=True)
    link(p3b, mat, "arrive par l'ARRIÈRE", blue, both=True)
    link(mat, cam, "tirage des cames", "#b8860b", side=("t", "b"), both=True)
    link(pil, cam, "", green, side=("r", "l"), ls=":")
    bx.annotate("", (88, 66.6), (64, 86), arrowprops={"arrowstyle": "-|>", "color": green, "lw": 2.2})
    bx.text(74, 79.5, "harnais : sommet\nvers l'arrière", color=green, fontsize=7.6, ha="center")
    bx.annotate("", (36, 57.6), (44, 81.4), arrowprops={"arrowstyle": "-|>", "color": "#7f3fbf", "lw": 2.2})
    bx.text(31, 70, "pied arrière\nsur le talon", color="#7f3fbf", fontsize=7.6, ha="center")
    link(ailes, dif, "palan G, palan D", org, both=True)
    link(dif, pod, "ancrage", org)
    bx.annotate("", (84, 39.4), (56, 22.6), arrowprops={"arrowstyle": "<|-|>", "color": org, "lw": 2.2, "ls": ":"})
    bx.text(74, 28, "? pompage des ailes\nrelié au ressort unique", color=org, fontsize=7.6, ha="center")
    bx.text(2, 98, "Schéma fonctionnel : qui tire sur quoi", fontsize=10, weight="bold", va="top")
    bx.text(2, 1, "Trait plein : décidé ou proposé ici ; pointillé : à décider. Flèche double : brin qui travaille dans les deux sens (boucle fermée).", fontsize=7.6)
    path = os.path.join(OUT, "st17_palans.png")
    fig.savefig(path, dpi=110)
    plt.close(fig)
    return path


def main():
    os.makedirs(OUT, exist_ok=True)
    cam = st10.blade_cam()
    load = st9.Statics(HEEL / 1000.0).n0[2]
    routes = [Route("A  tendon vertical idéal (st10, référence : plus de support)", None),
              Route("B  poulie en haut de l'arrière de l'hiloire", P_HUMP),
              Route("C  poulie sur le pont, devant la chape", P_DECK),
              Route("D  câble direct vers la jambe de la fourche", PIN)]
    print("Talon : bout à {:.0f} mm derrière le pivot et {:.0f} mm au-dessus du pont en croisière ; {:.0f} mm derrière et {:.0f} mm au-dessus planche au sol".format(
        -heel(THS[0])[0], heel(THS[0])[1] - T, -heel(THS[-1])[0], heel(THS[-1])[1] - T))
    print("Charge de la roue en croisière : {:.0f} N ; course de roue {:.0f} mm\n".format(load, ZS[-1] * 1000))
    print("1. TRAJET DU TENDON : première poulie")
    print("  {:<62} {:>9} {:>17} {:>8} {:>9} {:>9} {:>10} {:>10} {:>11}".format("", "course mm", "levier mm cr/sol", "rapport", "pointe N", "au sol N", "let-off %", "barrière J", "tendon kN"))
    for r in routes:
        r.solve(cam, load)
        if not r.ok:
            print("  {:<62} {:>9.0f} {:>8.0f} / {:<6.0f}  ne porte pas la charge de croisière".format(r.name, r.s[-1] * 1000, r.lever(0), r.lever(STEPS)))
            continue
        print("  {:<62} {:>9.0f} {:>8.0f} / {:<6.0f} {:>8.2f} {:>9.0f} {:>9.0f} {:>10.0f} {:>10} {:>11.2f}{}".format(
            r.name, r.s[-1] * 1000, r.lever(0), r.lever(STEPS), r.g, r.peak, r.ns[-1], 100 * (1 - r.ns[-1] / r.peak),
            "{:.0f}".format(r.barrier) if r.barrier else "aucune", r.tension / 1000, "" if r.monotone else "   (le câble se détend en fin de course)"))
    ref, best = routes[0], routes[1]
    print("\n2. SENS D'ARRIVÉE SUR LE PIED DE MÂT")
    print("  Attache du tendon à {:.0f} mm au-dessus de l'axe de la fourche. Le harnais tire le sommet vers l'ARRIÈRE : il ne tend le tendon que si celui-ci tire".format(V["mast_tendon_arm"]))
    print("  son attache vers l'AVANT. Un tendon venu directement de l'arrière (trajet D) tirerait l'attache vers l'arrière, dans le même sens que le harnais :")
    print("  rien ne retiendrait le pied de mât. D'où un renvoi P2 en haut de l'avant de l'hiloire (X = {:.0f} dans le repère du pod), le tendon revenant vers la jambe.".format(P_FRONT[0]))
    t_cr = best.tension if best.ok else ref.tension
    print("  Équilibre du levier en croisière : 2 tendons de {:.2f} kN à {:.0f} mm de l'axe = {:.0f} N au point de harnais ({:.0f} mm) si le pilote devait tout tenir.".format(
        t_cr / 1000, V["mast_tendon_arm"], 2 * t_cr * V["mast_tendon_arm"] / V["mast_height"], V["mast_height"]))
    print("  Soit {:.0f} % du poids du pilote, tenu en permanence au harnais : la part que doivent porter le brin de retour, une butée ou le rayon d'attache est À DÉCIDER.".format(
        100 * 2 * t_cr * V["mast_tendon_arm"] / V["mast_height"] / (st9.MASS * st9.G)))
    print("\n3. BOUCLE FERMÉE : brin de retour depuis la poulie de pied ({:.0f} mm devant le pivot)".format(FOOT))
    for r in routes[1:3]:
        k, back, slack = loop_slack(r, (P_HUMP[0] + 60.0, P_HUMP[1]))
        print("  avec le tendon {} : le retour rend {:.0f} mm pour {:.0f} mm tirés (rapport de rayons {:.2f} sur le quadrant) ; jeu maximal de la boucle {:.1f} mm".format(
            r.name[:1], back, r.s[-1] * 1000, k, slack))
    print("\nDiagramme :", os.path.relpath(figure(routes, P_HUMP), os.path.join(HERE, "..", "..", "..")))
    ok = routes[0].ok and abs(routes[0].ns[0] - load) < 1.0
    print("\nst17_palans_circulation : {}".format("contrôles passés" if ok else "ECART"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
