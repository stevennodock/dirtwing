# DirtWing — étude st23 : SIÈGE DÉFORMABLE 1:3 en PATTE DE KANGOUROU, optimisé pour la DÉTENTE.
# Usage : py -3.13 cad/solidcraft/studies/st23_siege_kangourou.py               (calcul + contrôles, Python pur)
#         ... --optimise   (refait la recherche de la loi d'effort ; reporter le résultat dans LAW)
#         ... --figures    (planches PNG)      ... --maquette   (modèle SolidCraft)      ... --gif (avec --maquette)
#
# Demandes de Steven du 2026-12-25 : siège de pilote à géométrie variable (rapport 1:3, croisière aux 2/3),
# filin de l'aile en haut, pied en bas ; rotation Z +/-10 deg = durcissement, bascule arrière = compression,
# avant = relâchement ; tension reprise aussi par un module annexe. Puis : structure en cinématique inverse
# qui simule le membre inférieur du kangourou, optimisée pour le rebond « et la détente surtout ».
#
# Lecture du croquis (Capture d'écran 2026-12-25 225126) : la ligne T-L-K-B est déjà une patte en Z :
# hanche T, genou devant, cheville derrière et basse, pointe du pied B. Échelle : pilote de 1960 mm = 475 px.
# CHOIX DE CLAUDE, à valider : une bielle fémur -> talon (rôle du gastrocnémien, muscle biarticulaire) garde le
# fémur parallèle au métatarse ; avec tibia = fémur + métatarse, la hanche reste sur la droite passant par B et
# la cinématique inverse est explicite : cos(theta) = h / (2 b). Un tendon passe sur une came au genou et une
# à la cheville. Profil de came DÉDUIT de la loi d'effort voulue (travail du câble = travail du pilote).
# [H] = hypothèse de Claude. Repère : X avant, Z haut, B à l'origine. Bras sans masse, pilote = masse en T.
# Écrit dans cad/solidcraft/model/theoric/ : st23_*.png, st23_detente.gif, siege-kangourou.sc.

import math
import os
import sys

import numpy as np
from scipy.interpolate import CubicSpline

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.abspath(os.path.join(HERE, "..", "model", "theoric"))
OUT = os.path.join(OUT_DIR, "siege-kangourou.sc")
G, M = 9.81, 80.0                   # masse du pilote : SPEC-006
W = M * G
B_TIB, C_MET = 0.830, 0.375         # tibia ; métatarse = bras K-B du croquis
A_FEM = B_TIB - C_MET               # fémur
TH_MIN = math.radians(15.0)         # [H] marge à l'alignement en position allongée
H_MAX = 2 * B_TIB * math.cos(TH_MIN)
F_MAX = 3.0                         # [H] effort maximal toléré par le pilote, en poids
ETA = 0.90                          # [H] rendement ressort + câble + poulies
R_MIN, R_MAX, S_MAX = 0.025, 0.095, 10000.0      # [H] rayons de came (m), tension de câble (N)
FIRM = 0.80                         # [H] effort maximal aux 5/6 : au-dessus (0.90 essayé), une petite commande détend tout le siège
REACH = 0.120                       # [H] encombrement de la came autour de son axe (m) ; oublié au premier essai : 450 mm
SOFT = 0.080                        # [H] 10 % de charge en plus ne fait pas descendre de plus de 80 mm en croisière
# Loi retenue : effort (en poids) aux hauteurs H, 5/6, 2/3, 1/2, 1/3 ; tension au départ (N), raideur (N/m) vue du câble
LAW = (0.60, 0.80, 1.00, 1.816, 3.00, 1255.0, 42350.0)   # arrondi de --optimise du 2026-12-25
RHO_Z = 0.020                       # [H] rayon du moyeu où s'enroule le câble en rotation Z
RHO_P = 0.030                       # [H] déport du câble en avant du pivot de bascule
PITCH = 15.0                        # [H] bascule avant/arrière étudiée (deg) : non donnée par Steven


def height(t):
    return 2 * B_TIB * np.cos(t)


def theta(h):
    """Cinématique inverse : angle des segments avec la verticale pour une hauteur h."""
    return np.arccos(np.asarray(h) / (2 * B_TIB))


def leg(h, pitch=0.0):
    """Points de la patte (x avant, z haut) : B, A cheville, K genou, T hanche. pitch > 0 = vers l'avant (rad)."""
    t = float(theta(h))
    s, c = math.sin(t), math.cos(t)
    p = {"B": (0, 0), "A": (-C_MET * s, C_MET * c)}
    p["K"] = (p["A"][0] + B_TIB * s, p["A"][1] + B_TIB * c)
    p["T"] = (p["K"][0] - A_FEM * s, p["K"][1] + A_FEM * c)
    cp, sp = math.cos(pitch), math.sin(pitch)
    return {k: (x * cp + z * sp, -x * sp + z * cp) for k, (x, z) in p.items()}


class Leg:
    def __init__(self, law=LAW, n=481):
        self.f, self.s0, self.k = np.array(law[:5]), law[5], law[6]
        self.spl = CubicSpline(H_MAX * np.array([1 / 3, .5, 2 / 3, 5 / 6, 1.0]), W * self.f[::-1])
        self.th = np.linspace(TH_MIN, float(theta(H_MAX / 3)), n)
        self.h = height(self.th)
        self.F = self.spl(self.h)
        self.E = np.array([self.spl.integrate(h, H_MAX) for h in self.h])       # énergie stockée depuis l'allongement
        self.x = (np.sqrt(self.s0 ** 2 + 2 * self.k * self.E) - self.s0) / self.k     # course du câble (deux cames)
        self.S = self.s0 + self.k * self.x
        self.r = self.F * B_TIB * np.sin(self.th) / (2 * self.S)                # bras de levier de chaque came
        self.psi = 2 * self.th + np.arcsin(2 * self.r / B_TIB)                  # angle de came, obliquité du brin comprise
        self.reach = np.hypot(self.r, np.gradient(self.r, self.psi))[3:-3]      # distance du point de contact à l'axe
        r2 = np.gradient(np.gradient(self.r, self.psi), self.psi)
        self.rho = (self.r + r2)[3:-3]                                          # rayon de courbure de la piste

    def at(self, arr, h):
        return float(np.interp(-h, -self.h, arr))

    def load(self, dx=0.0):
        """Effort en T quand le câble est repris de dx (m) par la rotation, la bascule ou le module."""
        return np.maximum(self.S + self.k * dx, 0) * 2 * self.r / (B_TIB * np.sin(self.th))

    def equilibrium(self, n, dx=0.0):
        f = self.load(dx) - n
        if f[0] >= 0:
            return H_MAX
        if f[-1] <= 0:
            return H_MAX / 3
        i = int(np.argmax(f >= 0))
        return float(self.h[i - 1] + (self.h[i] - self.h[i - 1]) * (-f[i - 1]) / (f[i] - f[i - 1]))

    def scores(self):
        hc = 2 * H_MAX / 3
        e_all, e_c = self.E[-1], self.at(self.E, hc)
        land = (e_all - e_c) - W * (hc - H_MAX / 3)                 # chute absorbée à partir de la croisière
        jump = ETA * e_all - W * (H_MAX - H_MAX / 3)                # détente du fond jusqu'à l'allongement
        return {"E": float(e_all), "land": float(land / W), "jump": float(jump / W), "v": math.sqrt(max(0, 2 * jump / M))}


def constant_radius(r=0.060, f0=0.5):
    """Référence : poulies rondes, ressort linéaire, même croisière."""
    th = np.linspace(TH_MIN, float(theta(H_MAX / 3)), 481)
    tc = float(theta(2 * H_MAX / 3))
    s0, sc = (f * W * B_TIB * math.sin(t) / (2 * r) for f, t in ((f0, TH_MIN), (1.0, tc)))
    s = s0 + (sc - s0) * (th - TH_MIN) / (tc - TH_MIN)
    return height(th), s * 2 * r / (B_TIB * np.sin(th))


def violations(g):
    slope = np.gradient(g.F, g.h)
    ic = int(np.argmin(abs(g.h - 2 * H_MAX / 3)))
    return {"effort croissant": max(0, slope.max()) / W, "effort max": max(0, g.F.max() / W - F_MAX),
            "rayon min": max(0, R_MIN - g.r.min()) * 20, "rayon max": max(0, g.r.max() - R_MAX) * 20,
            "tension": max(0, g.S.max() / S_MAX - 1), "came convexe": max(0, 0.015 - g.rho.min()) * 20,
            "came compacte": max(0, g.reach.max() - REACH) * 20, "tenue en croisiere": max(0, 0.1 / SOFT + slope[ic] / W)}


def optimise():
    from scipy.optimize import differential_evolution

    def cost(v):
        g = Leg((v[0], v[1], 1.0, v[2], v[3], v[4], v[5]), 241)
        return 1000 * sum(violations(g).values()) - g.scores()["jump"]
    o = differential_evolution(cost, [(.3, .6), (.5, FIRM), (1.1, 2.95), (2, 3), (500, 6000), (5e3, 9e4)], seed=3, maxiter=100, popsize=10, tol=1e-7,
                               x0=[LAW[i] for i in (0, 1, 3, 4, 5, 6)])      # repart de la loi connue ; trouvée à froid en 150 générations
    v = o.x
    print("LAW =", tuple(round(float(q), 3) for q in (v[0], v[1], 1.0, v[2], v[3], v[4], v[5])))
    g = Leg((v[0], v[1], 1.0, v[2], v[3], v[4], v[5]))
    print({k: round(float(q), 4) for k, q in violations(g).items()}, g.scores(), "r", g.r.min(), g.r.max(), "S", g.S.max(), "x", g.x[-1])



def cam_outline(g, part="ankle"):
    """Piste de la came dans le repère du métatarse (x le long de A->B, y à +90 deg), en m. Le câble suit le tibia ;
    delta = obliquité du brin qui croise d'une came à l'autre. La came du genou est la même, tournée d'un demi-tour."""
    delta = np.arcsin(2 * g.r / B_TIB)
    psi = (1.5 * math.pi - 2 * g.th - delta)[::-1]             # direction du bras de levier, décroît quand la patte se ferme
    r = g.r[::-1]
    d1 = np.gradient(r, psi)
    pts = np.c_[r * np.cos(psi) - d1 * np.sin(psi), r * np.sin(psi) + d1 * np.cos(psi)][3:-3]
    return psi, pts, float(np.min(np.diff(psi))), float(g.rho.min())


def simulate(g, drop, eta=ETA, dt=2e-4):
    """Atterrissage en croisière avec la vitesse d'une chute `drop`, creux, puis détente jusqu'à l'allongement.
    Le rendement est pris sur la restitution. Rend (t, h, v, F)."""
    h, v, t, out = 2 * H_MAX / 3, -math.sqrt(2 * G * drop), 0.0, []
    H, F = g.h[::-1], g.F[::-1]
    while t < 3.0:
        f = float(np.interp(h, H, F)) * (eta if v > 0 else 1.0)
        out.append((t, h, v, f))
        if h >= H_MAX or h < H_MAX / 3 - 0.02:
            break
        v += (f / M - G) * dt
        h += v * dt
        t += dt
    return np.array(out)


class Checks:
    def __init__(self):
        self.bad, self.n = [], 0

    def true(self, name, cond, detail=""):
        self.n += 1
        print("  {:<5} {} {}".format("OK" if cond else "ECART", name, detail))
        if not cond:
            self.bad.append(name)

    def near(self, name, got, want, tol):
        self.true(name, abs(got - want) <= tol, "{:.3f} (attendu {:.3f})".format(got, want))


# ---- schéma tel que dessiné : T, L, R, K, B relevés au pixel sur la capture
SKETCH = {"T": (75, 93), "L": (70, 295), "R": (130, 346), "K": (182, 433), "B": (103, 478)}


def sketch_range():
    """Rapport de longueur du schéma pris comme mécanisme à barres rigides (triangle T-L-R + quadrilatère L-R-K-B)."""
    d = lambda a, b: math.dist(SKETCH[a], SKETCH[b]) * 1960 / 475
    tl, tr, lr, lb, rk, kb = d("T", "L"), d("T", "R"), d("L", "R"), d("L", "B"), d("R", "K"), d("K", "B")
    ar = math.acos((tl ** 2 + lr ** 2 - tr ** 2) / (2 * tl * lr))
    al = np.radians(np.linspace(5, 180, 3501))
    h = np.sqrt(tl ** 2 + lb ** 2 - 2 * tl * lb * np.cos(al))
    br = np.sqrt(lb ** 2 + lr ** 2 - 2 * lb * lr * np.cos(al - ar))
    ok = (br <= rk + kb) & (br >= abs(rk - kb))
    return h[ok].max(), h[ok].min()


def statics(c):
    g, s = Leg(), None
    s = g.scores()
    hc, hb = 2 * H_MAX / 3, H_MAX / 3
    mm = lambda v: "{:.0f} mm".format(v * 1000)
    hi, lo = sketch_range()
    print("0. Schéma pris tel quel : {:.0f} à {:.0f} mm, rapport {:.2f}".format(hi, lo, hi / lo))
    c.true("le schema tel quel n'atteint pas 1:3", hi / lo < 3)
    print("1. Patte : femur {}, tibia {}, metatarse {} ; hauteur {} / {} / {}".format(*map(mm, (A_FEM, B_TIB, C_MET, H_MAX, hc, hb))))
    for h in (H_MAX, hc, hb):
        q = leg(h)
        c.true("cinematique inverse a {} : T a l'aplomb de B".format(mm(h)), abs(q["T"][0]) < 1e-9 and abs(q["T"][1] - h) < 1e-9,
               "angles {:.1f} deg, genou {:+.0f}, cheville {:+.0f} mm".format(math.degrees(theta(h)), q["K"][0] * 1e3, q["A"][0] * 1e3))
    print("2. Came et cable")
    for k, v in violations(g).items():
        if k == "came convexe":
            _, pts, err, rho = cam_outline(g)
            c.true("came convexe, rayon de courbure mini > 10 mm", rho > 0.010 and err > 0, "{:.1f} mm".format(rho * 1e3))
        else:
            c.true(k, v < 0.002, "{:.4f}".format(v))
    print("  rayon de came {:.0f} a {:.0f} mm ; tension {:.0f} N (allonge), {:.0f} N (croisiere), {:.0f} N (fond) ; course du cable {:.0f} mm".format(
        g.r.min() * 1e3, g.r.max() * 1e3, g.S[0], g.at(g.S, hc), g.S[-1], g.x[-1] * 1e3))
    c.near("travail du cable = travail du pilote (J)", float(np.trapezoid(g.S * 4 * g.r, g.th)), s["E"], 1.0)
    c.near("equilibre sous 80 kg (mm)", g.equilibrium(W) * 1e3, hc * 1e3, 1.0)
    print("  moment maxi : genou {:.0f} N.m, cheville {:.0f} N.m".format(max(g.F * A_FEM * np.sin(g.th)), max(g.F * C_MET * np.sin(g.th))))
    print("3. Rebond et detente")
    print("  energie stockee au fond {:.0f} J ; chute absorbee depuis la croisiere {:.0f} mm ; saut au-dela de l'allongement {:.0f} mm, {:.2f} m/s".format(
        s["E"], s["land"] * 1e3, s["jump"] * 1e3, s["v"]))
    q = simulate(g, s["land"] * 0.999)
    i = int(np.argmin(q[:, 1]))
    c.near("simulation : fond atteint (mm)", q[i, 1] * 1e3, hb * 1e3, 15.0)
    c.near("simulation : vitesse de decollage (m/s)", q[-1, 2], s["v"], 0.08)
    print("  amorti {:.2f} s, detente {:.2f} s".format(q[i, 0], q[-1, 0] - q[i, 0]))
    h0, f0 = constant_radius()
    e0 = lambda a: float(-np.trapezoid(f0[a], h0[a]))
    low = h0 <= hc
    print("  reference poulies rondes de 60 mm : effort au fond {:.2f} fois le poids, chute absorbee {:.0f} mm, detente nette {:.0f} J".format(
        f0[-1] / W, (e0(low) / W - (hc - hb)) * 1e3, ETA * e0(h0 > 0) - W * (H_MAX - hb)))
    print("4. Commandes en croisiere (cable repris au pied)")
    table = []
    for name, dx in (("rotation Z +/-5 deg", RHO_Z * math.radians(5)), ("rotation Z +/-10 deg", RHO_Z * math.radians(10)),
                     ("bascule arriere 15 deg", RHO_P * math.sin(math.radians(PITCH))), ("bascule avant 15 deg", -RHO_P * math.sin(math.radians(PITCH))),
                     ("module +10 mm", 0.010), ("module -10 mm", -0.010)):
        h = g.equilibrium(W, dx)
        table.append((name, dx, h))
        print("  {:<24} cable {:+5.1f} mm -> hauteur {:5.0f} mm ({:+.0f})".format(name, dx * 1e3, h * 1e3, (h - hc) * 1e3))
    sc_ = g.at(g.S, hc)
    print("  couple a fournir en Z : {:.0f} N.m ; moment du cable au pied {:.0f} N.m, equilibre par le pilote {:.0f} mm derriere le pied".format(
        sc_ * RHO_Z, sc_ * RHO_P, sc_ * RHO_P / W * 1e3))
    c.true("Z allonge, arriere durcit et allonge, avant relache et contracte", table[1][2] > hc and table[2][2] > hc > table[3][2])
    print("5. Traction de l'aile (effort net = poids - traction)")
    for k in (0, .1, .2, .3, .4):
        print("  aile {:3.0f} % du poids -> {:.0f} mm".format(k * 100, g.equilibrium(W * (1 - k)) * 1e3))
    return g


def figures(g):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ink, mute, grid = "#1a1a19", "#6b6a66", "#e4e3de"
    blue, aqua, gold = "#2a78d6", "#1baf7a", "#eda100"
    plt.rcParams.update({"font.size": 10, "text.color": ink, "axes.labelcolor": mute, "xtick.color": mute, "ytick.color": mute,
                         "axes.edgecolor": grid, "axes.spines.top": False, "axes.spines.right": False, "figure.facecolor": "#fcfcfb", "axes.facecolor": "#fcfcfb"})
    fig, ax = plt.subplots(1, 3, figsize=(13, 6.2), sharey=True)
    for a, (nom, h) in zip(ax, (("Allongé, 3/3", H_MAX), ("Croisière, 2/3", 2 * H_MAX / 3), ("Fond, 1/3", H_MAX / 3))):
        p = {k: np.array(v) * 1000 for k, v in leg(h).items()}
        e = 110.0
        heel, fem = p["A"] + e * (p["A"] - p["B"]) / (C_MET * 1e3), p["K"] + e * (p["T"] - p["K"]) / (A_FEM * 1e3)
        a.fill([-110, 110, 0], [-276, -276, 0], color="#c9c8c2", lw=0)
        for u, v in (("T", "K"), ("K", "A"), ("A", "B")):
            a.plot(*zip(p[u], p[v]), color=blue, lw=7, solid_capstyle="round")
        a.plot(*zip(p["A"], heel), color=blue, lw=7, solid_capstyle="round")
        a.plot(*zip(heel, fem), color=mute, lw=2)
        a.plot([p["T"][0]] * 2, [p["T"][1], p["T"][1] + 120], color=ink, lw=1, ls=":")
        for k, v in p.items():
            a.plot(*v, "o", ms=8, color="#fcfcfb", mec=ink, mew=1.5)
        if h == H_MAX:
            for k, nom_, dx in (("T", "hanche, filin", 45), ("K", "genou", 40), ("B", "pointe du pied", 60)):
                a.annotate(nom_, p[k], xytext=(p[k][0] + dx, p[k][1] - 12))
            a.annotate("cheville", p["A"], xytext=(p["A"][0] - 190, p["A"][1] - 70))
            a.annotate("bielle", (heel + fem) / 2, xytext=((heel + fem)[0] / 2 - 175, (heel + fem)[1] / 2))
        a.set_title("{} : {:.0f} mm".format(nom, h * 1000), loc="left", color=ink)
        a.set_aspect("equal")
        a.set_xlim(-480, 520)
        a.set_ylim(-300, 1760)
        a.grid(color=grid, lw=.6)
        a.set_axisbelow(True)
        a.set_xlabel("arrière  -  avant (mm)")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, "st23_poses.png"), dpi=110)
    plt.close(fig)
    fig, ax = plt.subplots(1, 3, figsize=(14, 4.6))
    h0, f0 = constant_radius()
    a = ax[0]
    a.plot(h0 * 1e3, f0 / W, color=gold, lw=2, label="poulies rondes")
    a.plot(g.h * 1e3, g.F / W, color=blue, lw=2, label="cames optimisées")
    a.plot(2 * H_MAX / 3 * 1e3, 1, "o", ms=8, color=ink)
    a.annotate("croisière", (2 * H_MAX / 3 * 1e3, 1), xytext=(1090, 1.12))
    a.set(title="Effort rendu au pilote (en poids)", xlabel="hauteur (mm)", ylim=(0, 3.2))
    a.legend(frameon=False)
    a = ax[1]
    _, pts, _, _ = cam_outline(g)
    a.plot(pts[:, 0] * 1e3, pts[:, 1] * 1e3, color=blue, lw=2)
    a.plot(0, 0, "o", ms=8, color=ink)
    a.annotate("axe de cheville", (0, 0), xytext=(6, 6))
    a.set(title="Piste utile de la came (mm)", xlabel="le long du métatarse, vers la pointe")
    a.set_aspect("equal")
    a = ax[2]
    q = simulate(g, g.scores()["land"] * .999)
    a.plot(q[:, 0], q[:, 1] * 1e3, color=blue, lw=2)
    a.set(title="Atterrissage puis détente : hauteur (mm)", xlabel="temps (s)", ylim=(0, 1700))
    for a in ax:
        a.title.set_position((0, 1))
        a.title.set_ha("left")
        a.grid(color=grid, lw=.6)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, "st23_detente_courbes.png"), dpi=110)
    print("planches : st23_poses.png, st23_detente_courbes.png")


# ====================================== maquette SolidCraft ======================================
E_ROD = 110.0               # déport de la bielle sur le fémur et sur le talon (mm)
Y_FL, Y_ROD, Y_CAM = 46.0, 74.0, 23.0     # plans : flasques fémur et métatarse, bielles, cames et câble
YAX, ZAX, XAX = [0, 1, 0], [0, 0, 1], [1, 0, 0]
LINKS = ("sk-Z", "sk-pointe", "sk-cheville", "sk-hanche")     # liaisons pilotées ; genou et bielle suivent la boucle


def drive_values(h, pitch=0.0, yaw=0.0):
    d = math.degrees(float(theta(h)) - float(theta(2 * H_MAX / 3)))
    return {"sk-Z": yaw, "sk-pointe": pitch - d, "sk-cheville": 2 * d, "sk-hanche": d - pitch}, -2 * d


def model(g, c, gif):
    sys.path.insert(0, os.path.join(HERE, ".."))
    import dw_common as dw
    hc = 2 * H_MAX / 3
    p = {k: np.array([x * 1e3, 0.0, z * 1e3]) for k, (x, z) in leg(hc).items()}
    um, ut = (p["B"] - p["A"]) / (C_MET * 1e3), (p["K"] - p["A"]) / (B_TIB * 1e3)
    heel, fem = p["A"] - E_ROD * um, p["K"] - E_ROD * um
    Y = np.array([0, 1.0, 0])

    with dw.sc.headless(design=None, allow_paths=[OUT_DIR]) as d:
        def bar(name, a, b, dia):
            v = np.array(b, float) - np.array(a, float)
            lg = float(np.linalg.norm(v))
            d.call("solid.cylinder", base=[float(q) for q in a], axis=[float(q) for q in v / lg], diameter=dia, height=lg, body_name=name, name=name + "-cyl")

        def pin(name, at, y0, y1, dia):
            bar(name, at + y0 * Y, at + y1 * Y, dia)

        def cam(name, centre, sign):
            """Came : piste utile, refermée par un arc autour de l'axe ; sign -1 = came du genou (demi-tour)."""
            _, pts, _, _ = cam_outline(g)
            q = pts[::8] * 1e3
            a0, a1 = math.atan2(q[-1][1], q[-1][0]), math.atan2(q[0][1], q[0][0]) + 2 * math.pi
            rr = [np.linalg.norm(q[-1]), np.linalg.norm(q[0])]
            while a1 - a0 > 2 * math.pi:
                a1 -= 2 * math.pi
            back = [(lambda u: (rr[0] + (rr[1] - rr[0]) * u) * np.array([math.cos(a0 + (a1 - a0) * u), math.sin(a0 + (a1 - a0) * u)]))(u) for u in np.linspace(0, 1, 26)[1:-1]]
            loop = [[float(x), float(y)] for x, y in list(q) + back]
            # x du plan = A->B ; y = +90 deg dans le plan (X, Z) ; normale = x ^ y = -Y
            xd = sign * um
            yd = sign * np.array([-um[2], 0, um[0]])
            d.call("sketch.create", plane={"origin": [float(v) for v in centre + (Y_CAM + 4) * Y], "x_dir": [float(v) for v in xd], "y_dir": [float(v) for v in yd]}, name=name + "-esq")
            d.call("sketch.line", points=loop, closed=True)
            d.call("sketch.finish")
            d.call("solid.extrude", sketch=name + "-esq", distance=8, operation="new", body_name=name, name=name + "-ext")

        # ---- pied fixe (276 mm sur le croquis), tourillon Z
        d.call("solid.cylinder", base=[0, 0, -276], axis=ZAX, diameter=200, height=16, body_name="sk-pied-socle", name="sk-pied-socle-cyl")
        bar("sk-pied-fut", (0, 0, -260), (0, 0, -72), 60)
        bar("sk-tourillon", (0, 0, -72), (0, 0, -40), 50)
        bar("sk-tourillon-tige", (0, 0, -40), (0, 0, 0), 22)
        pin("sk-tourillon-axe", p["B"], -62, 62, 16)
        # ---- métatarse et talon, fémur : deux flasques ; tibia au milieu ; bielles à l'extérieur
        for k, y in (("g", Y_FL), ("d", -Y_FL)):
            bar("sk-meta-" + k, p["B"] + y * Y, heel + y * Y, 26)
            bar("sk-femur-" + k, p["T"] + y * Y, p["K"] + y * Y, 26)
        for k, y in (("g", Y_ROD), ("d", -Y_ROD)):
            bar("sk-bielle-" + k, heel + y * Y, fem + y * Y, 16)
        bar("sk-tibia", p["A"], p["K"], 30)
        pin("sk-meta-axe", p["A"], -58, 58, 14)
        pin("sk-femur-axe", p["K"], -58, 58, 14)
        for k, s0 in (("g", 1), ("d", -1)):
            pin("sk-meta-tenon-" + k, heel, s0 * 34, s0 * 84, 10)
            pin("sk-femur-tenon-" + k, fem, s0 * 34, s0 * 84, 10)
        cam("sk-meta-came", p["A"], 1.0)
        cam("sk-femur-came", p["K"], -1.0)
        # ---- tendon et ressort, portés par le tibia (brin dessiné à la pose de croisière)
        rc = g.at(g.r, hc) * 1e3
        n = np.array([-ut[2], 0, ut[0]])                     # côté talon
        dl = math.asin(2 * rc / (B_TIB * 1e3))
        t2 = ut * math.cos(dl) - n * math.sin(dl)
        n2 = n * math.cos(dl) + ut * math.sin(dl)
        q0, q1 = p["A"] + rc * n2 + Y_CAM * Y, p["K"] - rc * n2 + Y_CAM * Y
        lg = float(np.linalg.norm(q1 - q0))
        bar("sk-tibia-tendon-a", q0, q0 + t2 * (lg / 2 - 110), 6)
        bar("sk-tibia-tendon-b", q1, q1 - t2 * (lg / 2 - 110), 6)
        bar("sk-tibia-ressort", q0 + t2 * (lg / 2 - 110), q0 + t2 * (lg / 2 + 110), 24)
        # ---- tête : axe, filin théorique
        pin("sk-tete-axe", p["T"], -62, 62, 16)
        bar("sk-tete-filin", p["T"], p["T"] + np.array([0, 0, 260.0]), 8)
        for comp, pre, fixed in (("sk-pied", "sk-pied", True), ("sk-tourillon", "sk-tourillon", False), ("sk-meta", "sk-meta", False), ("sk-tibia", "sk-tibia", False),
                                 ("sk-femur", "sk-femur", False), ("sk-bielle", "sk-bielle", False), ("sk-tete", "sk-tete", False)):
            dw.to_component(d, comp, pre, fixed)

        def joint(name, a, b, at, z, x):
            o = [float(v) for v in at]
            return d.call("joint.create", type="revolute", name=name, a={"occurrence": a, "point": o, "z": z, "x": x}, b={"occurrence": b, "point": o, "z": z, "x": x}, flip=True)
        joint("sk-Z", "sk-pied", "sk-tourillon", (0, 0, -72), ZAX, XAX)
        joint("sk-pointe", "sk-tourillon", "sk-meta", p["B"], YAX, XAX)
        joint("sk-cheville", "sk-meta", "sk-tibia", p["A"], YAX, XAX)
        joint("sk-genou", "sk-tibia", "sk-femur", p["K"], YAX, XAX)
        joint("sk-hanche", "sk-femur", "sk-tete", p["T"], YAX, XAX)
        joint("sk-bielle-genou", "sk-femur", "sk-bielle", fem, YAX, XAX)
        r = joint("sk-bielle-talon", "sk-meta", "sk-bielle", heel, YAX, XAX)
        c.true("boucle de la bielle fermee sans conflit", not r.get("conflicts"), str(r.get("conflicts") or ""))
        for name, pre, col in (("bras", ("sk-meta", "sk-femur", "sk-tibia"), "#2A78D6"), ("sol", ("sk-pied", "sk-tourillon", "sk-tete"), "#8A9099")):
            d.call("appearance.assign", bodies=[b for b in dw.bodies(d) if b.startswith(pre)], color=col, name="sk-c-" + name)
        for name, bs, col in (("bielle", ["sk-bielle-g", "sk-bielle-d"], "#F08020"), ("cable", ["sk-meta-came", "sk-femur-came", "sk-tibia-tendon-a", "sk-tibia-tendon-b"], "#D02020"), ("ressort", ["sk-tibia-ressort"], "#209040")):
            d.call("appearance.assign", bodies=bs, color=col, name="sk-c-" + name)

        def pose(v):
            for j in LINKS:
                d.call("joint.drive", joint=j, value=v[j], quiet=True)

        def allowed(a, b):
            """Recouvrements voulus : axe dans ses paliers, tenon dans la bielle, brin sur sa came."""
            for u, w in ((a, b), (b, a)):
                if u.endswith("-axe") or "-tenon-" in u or ("came" in u and "tendon" in w) or {u, w} == {"sk-pied-fut", "sk-tourillon"}:
                    return True
            return False
        hits, seen = {}, 0
        cases = [("allonge", H_MAX, 0, 0), ("5/6", 5 * H_MAX / 6, 0, 0), ("croisiere", hc, 0, 0), ("1/2", H_MAX / 2, 0, 0), ("fond", H_MAX / 3, 0, 0),
                 ("Z +10, arriere 15", hc, -PITCH, 10), ("Z -10, avant 15", hc, PITCH, -10), ("fond, avant 15", H_MAX / 3, PITCH, 0), ("fond, arriere 15", H_MAX / 3, -PITCH, 0)]
        for name, h, pi, yaw in cases:
            v, knee = drive_values(h, pi, yaw)
            pose(v)
            x, z = leg(h, math.radians(pi))["T"]
            want = (x * 1e3 * math.cos(math.radians(yaw)), x * 1e3 * math.sin(math.radians(yaw)), z * 1e3)
            bb = dw.bodies(d)["sk-tete-axe"]["bbox"]
            got = [(q + w) / 2 for q, w in zip(bb["min"], bb["max"])]
            c.true("{} : hanche a la position calculee".format(name), math.dist(got, want) < 0.05, "ecart {:.4f} mm".format(math.dist(got, want)))
            j = next(q for q in d.call("joint.list")["joints"] if q["name"] == "sk-genou")
            kv = j.get("value", j.get("values"))
            kv = kv[0] if isinstance(kv, list) else kv
            kv = kv.get("value", next(iter(kv.values()))) if isinstance(kv, dict) else kv
            c.true("{} : le genou suit la bielle".format(name), kv is not None and abs(float(kv) - knee) < 0.01, "{} (attendu {:.3f})".format(kv, knee))
            x = d.call("inspect.interference", bodies=list(dw.bodies(d)), against="*", skip_within="occurrence", limit=300)
            seen += len(x["interferences"])
            if x.get("truncated"):
                c.true("{} : releve complet".format(name), False)
            for q in x["interferences"]:
                if not allowed(q["a"], q["b"]):
                    hits.setdefault("{} / {}".format(*sorted((q["a"], q["b"]))), []).append(name)
            if name in ("allonge", "croisiere", "fond"):
                d.tool("screenshot", path=os.path.join(OUT_DIR, "st23_maquette_{}.png".format(name)), source="model", width=900, height=1100,
                       camera={"target": [0, 0, 650], "yaw": -1.05, "pitch": 0.2, "distance": 3300})
        for k, v in hits.items():
            print("  INTERFERENCE {} : {}".format(k, ", ".join(v)))
        c.true("aucune interference sur {} poses".format(len(cases)), not hits and seen > 0, "{} recouvrements voulus ecartes (axes, tenons, brin sur came)".format(seen))
        # ---- animation : atterrissage, creux, détente, retour en croisière, Z, bascule
        q = simulate(g, g.scores()["land"] * .999)
        seq = [(float(h), 0, 0) for h in np.interp(np.linspace(0, q[-1, 0], 26), q[:, 0], q[:, 1])]
        ease = lambda a, b, n: [a + (b - a) * (0.5 - 0.5 * math.cos(math.pi * i / n)) for i in range(1, n + 1)]
        hz, hr, hv = (g.equilibrium(W, u) for u in (RHO_Z * math.radians(10), RHO_P * math.sin(math.radians(PITCH)), -RHO_P * math.sin(math.radians(PITCH))))
        seq += [(h, 0, 0) for h in ease(H_MAX, hc, 10)]
        for tgt in ((hz, 0, 10), (hc, 0, 0), (hz, 0, -10), (hc, 0, 0), (hr, -PITCH, 0), (hc, 0, 0), (hv, PITCH, 0), (hc, 0, 0)):
            last = seq[-1]
            seq += list(zip(*(ease(a, b, 6) for a, b in zip(last, tgt))))
        vals = [drive_values(*s_)[0] for s_ in seq]
        d.call("motion.study", name="sk-detente", steps=len(seq) - 1, keys=[{"joint": j, "points": [[i, round(v[j], 4)] for i, v in enumerate(vals)]} for j in LINKS])
        pose(drive_values(hc)[0])
        if c.bad:
            return
        d.call("file.save", path=OUT)
        print("modele : " + OUT)
        if gif:
            r = d.call("motion.export_animation", study="sk-detente", path=os.path.join(OUT_DIR, "st23_detente.gif").replace("\\", "/"), samples=len(seq), width=640, height=800,
                       fps=12, grid=False, axes=False, camera={"target": [0, 0, 650], "yaw": -1.05, "pitch": 0.2, "distance": 3300})
            print("animation : {} images, {:.0f} ko".format(r["frames"], r["bytes"] / 1024))


def main(argv):
    if "--optimise" in argv:
        optimise()
        return 0
    c = Checks()
    g = statics(c)
    if "--figures" in argv:
        figures(g)
    if "--maquette" in argv and not c.bad:
        model(g, c, "--gif" in argv)
    print("st23_siege_kangourou : {} controles, {} ecart(s) {}".format(c.n, len(c.bad), ", ".join(c.bad)))
    return 1 if c.bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
