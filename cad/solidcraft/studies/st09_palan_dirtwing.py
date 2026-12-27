# DirtWing — étude st09 : le « palan trièdre » transposé aux cotes du DirtWing, et trois choix
# de conception démontrés par des animations schématiques.
# Usage : py -3.13 cad/solidcraft/studies/st09_palan_dirtwing.py
#
# Origine : étude théorique de Steven du 2026-12-23 dans le dépôt foam-usinator-arm
# (etudes/palan-triedre : pt_statique.py, pt_modele.py). Le calcul par l'énergie en est repris
# ici (fonctions drop_angles, lever_arms, Statics), avec les cotes du DirtWing.
# Décisions de Steven du 2026-12-23 prises en compte :
# - les ailes (bras d'équilibrage) pivotent autour de l'axe LONGITUDINAL du pod ;
# - le ressort unique est dans le PIED DE MÂT, levier articulé aux 3/4 avant du pod, qui oscille
#   d'avant en arrière ; le harnais du pilote tire le haut du pied de mât vers l'arrière ;
# - le rappel (détente) doit rester CONNECTÉ au système : son énergie compte.
#
# Python pur + numpy + matplotlib. Ne touche pas au modèle. Écrit dans cad/solidcraft/model/ :
#   st09_talon.gif    choix 3 : longueur et forme du talon du bras oscillant
#   st09_rappel.gif   choix 2 : principe du rappel détente / compression
#   st09_roulis.gif   choix 1 : tenue en roulis
# Animations SCHÉMATIQUES tirées du calcul (vues de côté et de l'arrière), pas une maquette 3D.
# Tout ce qui est marqué [H] est une hypothèse de Claude à valider.

import math
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt                      # noqa: E402
from matplotlib.animation import FuncAnimation, PillowWriter   # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "model")
G = 9.81

# ---- cotes du modèle (dw01 / dw03) --------------------------------------------------------
L_ARM = 0.600                # entraxe pivot - axe de roue
R_WHEEL = 0.345              # rayon du pneu
R_CROWN = 0.055              # rayon du bombé du pneu (110 de large) : la roue roule sur son bombé en roulis
PIVOT_ABOVE_BASE = 0.0725    # pivot au-dessus de la base de planche
AXLE_BELOW_CRUISE = 0.200    # axe de roue sous la base de planche, en croisière
AXLE_ABOVE_MAX = 0.345       # axe de roue au-dessus de la base, planche au sol
MASS = 80.0
BLADE_ENERGY = 2 * 311.0     # J : deux lames (étude st05)
BLADE_PEAK = 2 * 2900.0      # N : effort maxi des deux lames ensemble
# ---- hypothèses [H] ------------------------------------------------------------------------
L_WING = 1.60                # [H] bras d'équilibrage ; l'étude théorique prenait 1,5 fois le pod
PSI = math.radians(35.0)     # [H] angle d'une aile avec l'axe du pod, vu de dessus
R_BALL = 0.10                # [H] rayon des roues latérales
P_MASS = (0.60, 0.0, 0.90)   # [H] pilote, masse RIGIDE : 0,60 m devant le pivot, 0,90 m au-dessus de l'axe des ailes
WHEEL_ARM_MASS = 15.0        # [H] roue de motocross + bras, pendus en vol (kg)
PARTS = (1 / 16, 1 / 16, 0.5)   # parts de l'effort du ressort, comme dans l'étude théorique
DROOP = math.radians(-35.0)  # [H] inclinaison du bras, roue pendue en vol

TH_CRUISE = -math.asin((AXLE_BELOW_CRUISE + PIVOT_ABOVE_BASE) / L_ARM)
TH_MAX = math.asin((AXLE_ABOVE_MAX - PIVOT_ABOVE_BASE) / L_ARM)
H_A = R_WHEEL + AXLE_BELOW_CRUISE + PIVOT_ABOVE_BASE     # hauteur du pivot en croisière
SIN_P, COS_P = math.sin(PSI), math.cos(PSI)


# ---- statique 3D, reprise de pt_statique ---------------------------------------------------
def drop_angles(zA, t, f):
    """Tombées (aile G, aile D, bras) pour que les trois roues touchent le sol."""
    st, ct, cf = math.sin(t), math.cos(t), math.cos(f)
    s = (zA - R_BALL - L_WING * COS_P * st) / (L_WING * SIN_P * ct)
    A, B = -L_ARM * st, L_ARM * cf * ct
    r = math.hypot(A, B)
    sin_tau = math.sin(f) * ct
    hc = (R_WHEEL - R_CROWN) * math.sqrt(1 - sin_tau ** 2) + R_CROWN      # pneu bombé : pas de seuil de roulis
    if abs(s) > 1 or abs((zA - hc) / r) > 1:
        raise ValueError("pose hors d'atteinte")
    return (f + math.asin(s), -f + math.asin(s), math.acos(-(zA - hc) / r) - math.atan2(B, A))


def lever_arms(zA, t, f, q):
    st, ct, cf = math.sin(t), math.cos(t), math.cos(f)
    return (L_WING * SIN_P * ct * math.cos(q[0] - f), L_WING * SIN_P * ct * math.cos(q[1] + f),
            L_ARM * cf * ct * math.cos(q[2]) - L_ARM * st * math.sin(q[2]))


def mass_height(zA, t, f):
    x, y, z = P_MASS
    return zA - x * math.sin(t) + (y * math.sin(f) + z * math.cos(f)) * math.cos(t)


class Statics:
    """Palan égalisateur et ressort unique, réglés pour l'équilibre en croisière."""

    def __init__(self, heel, k=150000.0):
        self.k, self.q0 = k, drop_angles(H_A, 0.0, 0.0)
        bl = lever_arms(H_A, 0.0, 0.0, self.q0)
        xB, xA = L_WING * COS_P, L_ARM * math.cos(self.q0[2])
        nA = MASS * G * (xB - P_MASS[0]) / (xB - xA)
        self.n0 = ((MASS * G - nA) / 2, (MASS * G - nA) / 2, nA)
        self.p0 = self.n0[2] * bl[2] / (PARTS[2] * heel)
        ra = self.n0[0] * bl[0] / (PARTS[0] * self.p0)
        self.r, self.d0 = (ra, ra, heel), self.p0 / k

    def energy(self, zA, t, f):
        q = drop_angles(zA, t, f)
        d = max(0.0, self.d0 + sum(c * r * (q0 - qi) for c, r, q0, qi in zip(PARTS, self.r, self.q0, q)))
        return MASS * G * mass_height(zA, t, f) + 0.5 * self.k * d * d

    def roll_stiffness(self, h=1e-3):
        v = [self.energy(H_A, 0.0, k * h) for k in (-1, 0, 1)]
        return (v[0] - 2 * v[1] + v[2]) / (h * h)


# ---- pompage à un degré de liberté : la roue centrale seule --------------------------------
def travel(th):
    """Course verticale de l'axe de roue depuis la croisière (m, positif = compression)."""
    return L_ARM * (math.sin(th) - math.sin(TH_CRUISE))


Z_MAX = travel(TH_MAX)
Z_DROOP = travel(DROOP)


def spring_law(n_static, preload_extra=0.0):
    """Loi LINÉAIRE [H] de l'effort du ressort ramené à la roue, F(z) = F0 + k z, qui porte n_static
    en croisière. L'énergie totale stockée planche au sol, (F0 + k Z)² / 2k, précharge comprise, est
    minimale pour k = F0 / Z : c'est la raideur retenue. Ce minimum vaut 2 F0 Z ; s'il dépasse le
    budget des lames, AUCUN ressort linéaire ne convient et il faut une loi à let-off (lame + came).
    (La vraie loi de dw_blade / dw_cam remplacera celle-ci dans l'étude du let-off.)"""
    f0 = n_static + preload_extra
    return f0, f0 / Z_MAX


HEELS = (("A - talon droit de 75 (modèle actuel)", 0.075, 0.0),
         ("B - talon droit de 130", 0.130, 0.0),
         ("C - talon coudé de 200, relevé de 27 deg", 0.200, math.radians(27.0)))
CLEVIS = 0.012               # [H] rayon de la chape au bout du talon


def heel_tip(th, h, crank):
    """Bout du talon dans le plan du bras, origine au pivot (x vers l'avant, z vers le haut)."""
    return -h * math.cos(th - crank), -h * math.sin(th - crank)


def tendon(th, h, crank, n):
    """Tension d'un tendon vertical : N . L cos(th) = T . h cos(th - coude)."""
    return n * L_ARM * math.cos(th) / (h * math.cos(th - crank))


def thetas(n=61, lo=None, hi=None):
    lo, hi = TH_CRUISE if lo is None else lo, TH_MAX if hi is None else hi
    return [lo + (hi - lo) * i / (n - 1) for i in range(n)]


def study_heel(n_static):
    f0, k = spring_law(n_static)
    rows = []
    for name, h, crank in HEELS:
        t_static = tendon(TH_CRUISE, h, crank, n_static)
        t_all = [tendon(th, h, crank, f0 + k * travel(th)) for th in thetas()]
        stroke = h * (math.sin(TH_MAX - crank) - math.sin(TH_CRUISE - crank))
        low = min(heel_tip(th, h, crank)[1] for th in thetas()) - CLEVIS
        ratio = (math.cos(TH_MAX) / math.cos(TH_MAX - crank)) / (math.cos(TH_CRUISE) / math.cos(TH_CRUISE - crank))
        rows.append({"name": name, "h": h, "crank": crank, "t_static": t_static, "t_max": max(t_all), "t_end": t_all[-1], "stroke": stroke,
                     "under": -PIVOT_ABOVE_BASE - low, "ratio": ratio})
    return f0, k, rows


# ---- rappel : trois principes --------------------------------------------------------------
def study_rebound(n_static):
    """Pour chaque principe : effort du ressort principal et du rappel ramenés à la roue, énergies,
    position de la roue pendue en vol. z en m, positif = compression."""
    w = WHEEL_ARM_MASS * G
    out = []
    # A : butée élastique courte sur la poulie de pied
    f0, k = spring_law(n_static)
    za, ka = -0.040, 15000.0
    out.append({"name": "A - butée élastique de détente", "f0": f0, "k": k, "rappel": lambda z, za=za, ka=ka: ka * max(0.0, za - z),
                "e_rappel": lambda z, za=za, ka=ka: 0.5 * ka * max(0.0, za - z) ** 2, "taut": lambda z, za=za: z < za,
                "note": "rappel détendu sur presque toute la course : NON connecté"})
    # B : boucle fermée par le pied de mât, butée unique sur le levier
    out.append({"name": "B - boucle fermée par le pied de mât", "f0": f0, "k": k, "rappel": None, "e_rappel": lambda z: 0.0, "taut": lambda z: True,
                "note": "un seul réservoir d'énergie ; butée de détente sur le pied de mât"})
    # C : palan de rappel antagoniste, avec son ressort, sur toute la course
    kc = 400.0
    f0c, k_c = spring_law(n_static, kc * Z_MAX)
    out.append({"name": "C - palan de rappel antagoniste", "f0": f0c, "k": k_c, "rappel": lambda z, kc=kc: kc * (Z_MAX - z),
                "e_rappel": lambda z, kc=kc: 0.5 * kc * (Z_MAX - z) ** 2, "taut": lambda z: True,
                "note": "deux ressorts tendus l'un contre l'autre : lames plus chargées"})
    for o in out:
        main = lambda z, o=o: max(0.0, o["f0"] + o["k"] * z)
        o["main"] = main
        o["e_main"] = lambda z, o=o: (o["f0"] + o["k"] * z) ** 2 / (2 * o["k"]) if o["f0"] + o["k"] * z > 0 else 0.0
        if o["rappel"] is None:                                   # boucle fermée : butée franche à la détente voulue
            o["hang"], o["stop_load"] = Z_DROOP, main(Z_DROOP) + w
        else:                                                     # roue pendue : ressort + poids = rappel
            lo, hi = travel(math.radians(-89.0)), 0.0
            g = lambda z, o=o: main(z) + w - o["rappel"](z)
            if g(lo) > 0:
                o["hang"], o["stop_load"] = lo, g(lo)             # le rappel ne suffit pas : le bras tombe à la verticale
            else:
                for _ in range(60):
                    mid = (lo + hi) / 2
                    lo, hi = (mid, hi) if g(mid) < 0 else (lo, mid)
                o["hang"], o["stop_load"] = (lo + hi) / 2, 0.0
        o["f_end"] = main(Z_MAX)
        o["e_blades"] = o["e_main"](Z_MAX)
    return out


# ---- roulis : trois façons de le tenir -----------------------------------------------------
F_STOP = math.radians(25.0)


def study_roll(kr):
    """kr : raideur de roulis du palan égalisateur seul (N.m/rad, négative). Moment de rappel M(f)."""
    net = 600.0                                                   # [H] raideur nette visée
    m0 = 60.0                                                     # [H] seuil de centrage
    return [{"name": "A - butées seules à 25 deg", "m": lambda f: kr * f, "kd": 0.0, "m0": 0.0},
            {"name": "B - ressort entre les deux ailes", "m": lambda f: (kr + (net - kr)) * f, "kd": net - kr, "m0": 0.0},
            {"name": "C - centrage à seuil + ressort souple", "m": lambda f: (m0 if f > 1e-9 else 0.0) + 300.0 * f, "kd": 300.0 - kr, "m0": m0}]


def roll_answer(opt, moment):
    """Roulis d'équilibre sous un moment extérieur (N.m), butée à F_STOP."""
    if opt["m0"] and moment <= opt["m0"]:
        return 0.0
    k = (opt["m"](0.2) - opt["m"](0.1)) / 0.1
    if k <= 0:
        return F_STOP if moment > 0 else 0.0
    return min(F_STOP, (moment - opt["m0"]) / k)


# ---- animations ----------------------------------------------------------------------------
def _save(fig, update, frames, name):
    fig.subplots_adjust(left=0.07, right=0.98, top=0.88, bottom=0.08, hspace=0.42, wspace=0.30)
    anim = FuncAnimation(fig, update, frames=frames, interval=80)
    path = os.path.join(OUT, name)
    anim.save(path, writer=PillowWriter(fps=12))
    plt.close(fig)
    return path


def _cycle(n):
    """0 -> 1 -> 0, avec des paliers."""
    seq = [0.0] * 6 + [i / (n - 1) for i in range(n)] + [1.0] * 6 + [1 - i / (n - 1) for i in range(n)]
    return seq


def _draw_side(ax, th, h, crank, title, warn=False):
    ax.clear()
    ax.set_title(title, fontsize=10)
    base = -PIVOT_ABOVE_BASE
    ax.axhline(L_ARM * math.sin(th) - R_WHEEL, color="#777777", lw=3)                        # sol sous la roue
    ax.plot([-0.45, 0.95], [base, base], color="#444444", lw=5, solid_capstyle="butt")       # base de planche
    wx, wz = L_ARM * math.cos(th), L_ARM * math.sin(th)
    ax.add_patch(plt.Circle((wx, wz), R_WHEEL, fill=False, lw=3, color="black"))
    ax.plot([0, wx], [0, wz], color="#e67e22", lw=5)
    hx, hz = heel_tip(th, h, crank)
    ax.plot([0, hx], [0, hz], color="#c0392b" if warn else "#e67e22", lw=5)
    ax.plot([hx, hx], [hz, 0.30], color="#c0392b", lw=1.5)                                    # tendon vertical
    ax.plot(0, 0, "o", color="black", ms=6)
    ax.set_xlim(-0.5, 1.0)
    ax.set_ylim(-0.72, 0.68)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    return hx, hz


def animate_heel(n_static, f0, k, rows):
    fig, axes = plt.subplots(2, 3, figsize=(13, 7.5), gridspec_kw={"height_ratios": [1.5, 1]})
    fig.suptitle("Choix 3 - talon du bras oscillant : de la croisière à la planche au sol", fontsize=12)
    ths = thetas(41)
    curves = [[tendon(th, r["h"], r["crank"], f0 + k * travel(th)) / 2000 for th in ths] for r in rows]
    top = max(max(c) for c in curves) * 1.1
    seq = _cycle(30)

    def update(i):
        th = TH_CRUISE + (TH_MAX - TH_CRUISE) * seq[i]
        for j, r in enumerate(rows):
            hx, hz = heel_tip(th, r["h"], r["crank"])
            under = hz - CLEVIS < -PIVOT_ABOVE_BASE
            _draw_side(axes[0][j], th, r["h"], r["crank"], r["name"], warn=under)
            if under:
                axes[0][j].text(-0.45, -0.20, "le talon passe SOUS la semelle", color="#c0392b", fontsize=9)
            ax = axes[1][j]
            ax.clear()
            ax.plot([travel(t) * 1000 for t in ths], curves[j], color="#c0392b")
            t_now = tendon(th, r["h"], r["crank"], f0 + k * travel(th)) / 2000
            ax.plot(travel(th) * 1000, t_now, "o", color="black")
            ax.set_ylim(0, top)
            ax.set_xlabel("course de la roue (mm)")
            ax.set_ylabel("tension du tendon, par côté (kN)")
            ax.grid(alpha=0.3)
            ax.set_title("ici {:.1f} kN ; course du câble {:.0f} mm".format(t_now, r["stroke"] * 1000), fontsize=9)
    return _save(fig, update, len(seq), "st09_talon.gif")


def animate_rebound(opts):
    fig, axes = plt.subplots(2, 3, figsize=(13, 7.5))
    fig.suptitle("Choix 2 - rappel détente / compression : vol, réception, compression, détente", fontsize=12)
    zs = [min(o["hang"] for o in opts) + (Z_MAX - min(o["hang"] for o in opts)) * i / 120 for i in range(121)]
    seq = _cycle(34)

    def update(i):
        for j, o in enumerate(opts):
            z = o["hang"] + (Z_MAX - o["hang"]) * seq[i]
            zz = [v for v in zs if v >= o["hang"] - 1e-9]
            rap = o["rappel"] or (lambda v: 0.0)
            ax = axes[0][j]
            ax.clear()
            ax.plot([v * 1000 for v in zz], [o["main"](v) for v in zz], color="#c0392b", label="lames, à la roue")
            ax.plot([v * 1000 for v in zz], [rap(v) for v in zz], color="#27ae60", label="rappel, à la roue")
            ax.plot([v * 1000 for v in zz], [o["main"](v) - rap(v) for v in zz], color="black", lw=2, label="appui net de la roue")
            ax.axvline(0, color="#999999", ls=":")
            ax.plot(z * 1000, o["main"](z) - rap(z), "o", color="black")
            if o["rappel"] is None:
                ax.axvline(o["hang"] * 1000, color="#2c3e50", lw=3)
            ax.set_title(o["name"], fontsize=10)
            ax.set_ylabel("effort (N)")
            ax.set_ylim(-200, 2400)
            ax.grid(alpha=0.3)
            if j == 0:
                ax.legend(fontsize=7, loc="upper left")
            ax = axes[1][j]
            ax.clear()
            ax.plot([v * 1000 for v in zz], [o["e_main"](v) for v in zz], color="#c0392b", label="énergie des lames")
            ax.plot([v * 1000 for v in zz], [o["e_rappel"](v) for v in zz], color="#27ae60", label="énergie du rappel")
            ax.axhline(BLADE_ENERGY, color="#c0392b", ls="--", lw=1)
            ax.plot(z * 1000, o["e_main"](z), "o", color="#c0392b")
            ax.plot(z * 1000, o["e_rappel"](z), "o", color="#27ae60")
            ax.set_ylim(0, 1500)
            ax.set_xlabel("course de la roue (mm), 0 = croisière")
            ax.set_ylabel("énergie (J)")
            ax.grid(alpha=0.3)
            state = "rappel TENDU" if o["taut"](z) else "rappel DÉTENDU"
            ax.set_title(state, fontsize=10, color="#27ae60" if o["taut"](z) else "#c0392b")
            if j == 0:
                ax.legend(fontsize=7, loc="upper left")
    return _save(fig, update, len(seq), "st09_rappel.gif")


def animate_roll(opts, kr, heeling):
    fig, axes = plt.subplots(2, 3, figsize=(13, 7.5), gridspec_kw={"height_ratios": [1.3, 1]})
    fig.suptitle("Choix 1 - tenue en roulis, vue de l'arrière : le moment de l'aile monte de 0 à {:.0f} N.m".format(heeling), fontsize=12)
    seq = _cycle(34)
    lp = L_WING * SIN_P
    fs = [F_STOP * i / 60 for i in range(61)]

    def update(i):
        moment = heeling * seq[i]
        for j, o in enumerate(opts):
            f = roll_answer(o, moment)
            ax = axes[0][j]
            ax.clear()
            ax.axhline(0, color="#777777", lw=3)
            py, pz = -H_A * math.sin(f), H_A * math.cos(f)                   # axe des ailes, au-dessus du contact de la roue
            ax.plot([0, py], [0, pz], color="#e67e22", lw=6)                  # roue centrale et bras, vus de l'arrière
            a = math.asin(min(1.0, (pz - R_BALL) / lp))
            for sg in (1, -1):
                ty, tz = py + sg * lp * math.cos(a), pz - lp * math.sin(a)
                ax.plot([py, ty], [pz, tz], color="#2e6fd0", lw=4)
                ax.add_patch(plt.Circle((ty, tz), R_BALL, color="#2e6fd0"))
            hw = 0.25
            ax.plot([py - hw * math.cos(f), py + hw * math.cos(f)], [pz - hw * math.sin(f), pz + hw * math.sin(f)], color="#444444", lw=6)
            my, mz = py - P_MASS[2] * math.sin(f), pz + P_MASS[2] * math.cos(f)
            ax.plot([py, my], [pz, mz], color="black", lw=1)
            ax.add_patch(plt.Circle((my, mz), 0.09, color="black"))
            ax.set_xlim(-1.5, 1.5)
            ax.set_ylim(-0.1, 1.9)
            ax.set_aspect("equal")
            ax.set_xticks([])
            ax.set_yticks([])
            ax.set_title("{}\nmoment {:.0f} N.m -> roulis {:.1f} deg{}".format(o["name"], moment, math.degrees(f), "  (EN BUTÉE)" if f >= F_STOP - 1e-9 else ""), fontsize=9)
            ax = axes[1][j]
            ax.clear()
            ax.plot([math.degrees(v) for v in fs], [o["m"](v) if v > 0 else 0.0 for v in fs], color="black", lw=2)
            ax.axhline(0, color="#999999", lw=1)
            ax.plot(math.degrees(f), moment, "o", color="#c0392b")
            ax.set_ylim(-250, 250)
            ax.set_xlabel("roulis (deg)")
            ax.set_ylabel("moment de rappel (N.m)")
            ax.grid(alpha=0.3)
    return _save(fig, update, len(seq), "st09_roulis.gif")


def main():
    os.makedirs(OUT, exist_ok=True)
    ok = True

    def check(name, cond, detail=""):
        nonlocal ok
        ok = ok and cond
        print("  {}  {} {}".format("OK   " if cond else "ECART", name, detail))

    s = Statics(0.130)
    print("Croisière : pivot à {:.0f} mm du sol, bras à {:.1f} deg ; course de la roue {:.0f} mm, jusqu'à {:.1f} deg".format(
        H_A * 1000, math.degrees(TH_CRUISE), Z_MAX * 1000, math.degrees(TH_MAX)))
    print("  tombée des ailes {:.1f} deg (ailes de {:.2f} m à {:.0f} deg [H])".format(math.degrees(s.q0[0]), L_WING, math.degrees(PSI)))
    print("  réactions du sol : ailes {:.0f} N chacune, roue centrale {:.0f} N ({:.0f} % du poids)".format(s.n0[0], s.n0[2], 100 * s.n0[2] / (MASS * G)))
    check("somme des réactions = poids", abs(sum(s.n0) - MASS * G) < 1e-6)
    check("le bras de l'étude pointe bien à l'inclinaison de croisière du modèle", abs(s.q0[2] + TH_CRUISE) < 1e-6,
          "{:.2f} deg".format(math.degrees(s.q0[2])))
    kr = s.roll_stiffness()
    print("  roulis, palan égalisateur seul : {:.0f} N.m/rad (masse rigide à {:.2f} m au-dessus de l'axe [H])".format(kr, P_MASS[2]))
    check("le palan égalisateur seul ne tient pas le roulis", kr < 0)

    n_static = s.n0[2]
    f0, k, rows = study_heel(n_static)
    e_lin = (f0 + k * Z_MAX) ** 2 / (2 * k)
    print("\nRessort ramené à la roue [H, loi LINÉAIRE la plus économe] : {:.0f} N en croisière, {:.2f} N/mm, {:.0f} N planche au sol".format(
        f0, k / 1000, f0 + k * Z_MAX))
    print("  énergie stockée planche au sol : {:.0f} J, pour {:.0f} J disponibles dans les deux lames ({:+.0f} %)".format(
        e_lin, BLADE_ENERGY, 100 * (e_lin / BLADE_ENERGY - 1)))
    check("énergie mini d'un ressort linéaire = 2 x charge en croisière x course", abs(e_lin - 2 * f0 * Z_MAX) < 1e-6)
    print("  CONSTAT : {}".format("aucun ressort linéaire ne tient dans le budget des lames : il faut une loi à let-off, ou moins de course"
                                  if e_lin > BLADE_ENERGY else "un ressort linéaire tient dans le budget des lames"))
    print("\nChoix 3 - talon du bras oscillant (tendon vertical, deux tendons : un par côté)")
    print("  {:<42} {:>10} {:>10} {:>10} {:>9} {:>12} {:>10}".format("", "repos kN", "maxi kN", "fin kN", "câble mm", "sous semelle", "let-off"))
    for r in rows:
        print("  {:<42} {:>10.2f} {:>10.2f} {:>10.2f} {:>9.0f} {:>9.0f} mm {:>9.0f} %".format(
            r["name"], r["t_static"] / 2000, r["t_max"] / 2000, r["t_end"] / 2000, r["stroke"] * 1000, r["under"] * 1000, 100 * (1 - r["ratio"])))
    check("le talon droit de 130 reste au-dessus de la semelle", rows[1]["under"] <= 0, "{:.0f} mm".format(rows[1]["under"] * 1000))
    check("le talon coudé de 200 reste au-dessus de la semelle", rows[2]["under"] <= 0, "{:.0f} mm".format(rows[2]["under"] * 1000))
    straight_max = (PIVOT_ABOVE_BASE - CLEVIS) / math.sin(TH_MAX)
    print("  talon DROIT le plus long qui ne passe pas sous la semelle : {:.0f} mm".format(straight_max * 1000))

    opts = study_rebound(n_static)
    print("\nChoix 2 - rappel (roue + bras pendus : {:.0f} N ; détente visée {:.0f} mm sous la croisière)".format(WHEEL_ARM_MASS * G, -Z_DROOP * 1000))
    for o in opts:
        hang = "bras à la verticale, {:.0f} N sur une butée".format(o["stop_load"]) if o["rappel"] and o["stop_load"] > 0 else (
            "{:.0f} mm sous la croisière".format(-o["hang"] * 1000) + (", {:.0f} N sur la butée du pied de mât".format(o["stop_load"]) if o["rappel"] is None else ""))
        print("  {:<38} lames : {:.0f} N en croisière, {:.0f} N planche au sol, {:.0f} J ; roue pendue : {}".format(
            o["name"], o["main"](0.0), o["f_end"], o["e_blades"], hang))
        check("{} : équilibre en croisière".format(o["name"][:1]), abs(o["main"](0.0) - (o["rappel"](0.0) if o["rappel"] else 0.0) - n_static) < 1e-6)

    heeling = 120.0
    ropts = study_roll(kr)
    print("\nChoix 1 - roulis sous un moment extérieur (aile moins rappel du pilote) de {:.0f} N.m [H]".format(heeling))
    for o in ropts:
        f = roll_answer(o, heeling)
        print("  {:<40} roulis {:>5.1f} deg{} ; raideur à ajouter au palan {:.0f} N.m/rad ; seuil {:.0f} N.m".format(
            o["name"], math.degrees(f), " (en butée)" if f >= F_STOP - 1e-9 else "", o["kd"], o["m0"]))
    check("avec les butées seules, le pod part en butée au moindre moment", roll_answer(ropts[0], 1.0) >= F_STOP - 1e-9)

    for path in (animate_heel(n_static, f0, k, rows), animate_rebound(opts), animate_roll(ropts, kr, heeling)):
        print("Animation :", os.path.relpath(path, os.path.join(HERE, "..", "..", "..")))
    print("\nst09_palan_dirtwing : {}".format("contrôles passés" if ok else "ECART"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
