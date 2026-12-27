# DirtWing — étude st64 : gorge de puissance excentrique des cames du tibia : la tension du brin double de la croisière à la butée des lames.
# Usage : py -3.13 cad/solidcraft/studies/st64_gorge_durcie.py      (calcul seul, aucun modèle ouvert)
# Suite de st36 (tibia-arc.sc, validé par Steven le 2026-12-27) : gorges de tirage rondes gardées ; seule la gorge de puissance change.
# Loi : st60 (validée). Équilibre du tibia : P = Td (cos d + (RD_K + RD_A) cos(dl) / h), Td = S / 2, sin(dl) = h / b ; came : cos(dl) dx = h dθ.
# Le contour est l'enveloppe des droites de câble : h(phi) est sa fonction d'appui, rho = h + h'' son rayon de courbure (il doit rester positif).
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..")]
import dw_common as dw          # noqa: E402
import st31_core as c           # noqa: E402
import st36_double_gorge as g   # noqa: E402
import st60_tension_croisiere as t  # noqa: E402

LEV = g.RD_K + g.RD_A
R_MIN, R_BACK = 18.0, 10.0      # [H] rayon de courbure mini du câble de 4 mm sur la gorge, et du dos de la came (mm)
S_BREAK = 500.0                 # MPa, limite des lames


class Law:
    """Loi du brin validée : brin pris aux lames (mm, 0 en croisière) -> course des lames, tension, rapport."""

    def __init__(self):
        from scipy.interpolate import CubicSpline
        s, _, x, ten, gear = t.groove()
        keep = np.concatenate(([True], np.diff(s) > 1e-6))
        self.s, self.xs, self.S, self.G = (v[keep] for v in (s, x, ten, gear))
        self.x, self.ten, self.gear = (CubicSpline(self.s, v) for v in (self.xs, self.S, self.G))
        self.x0 = float(self.x(0))

    def ext(self, f, s):
        """Prolongé en droite hors du domaine."""
        e = float(np.clip(s, self.s[0], self.s[-1]))
        return float(f(e) + f(e, 1) * (s - e))

    def strand_at(self, x):
        return float(np.interp(x, self.xs, self.s))


BASE = c.Leg


class Leg(BASE):
    """Patte dont les lames sont prises à travers la nouvelle gorge : la course des lames suit la loi, plus le rapport constant."""
    law = None

    def x(self, q, i):
        s0 = self.law.strand_at(float(self.p["x"][i]))
        return self.law.ext(self.law.x, s0 + sum(self.wrap(j, q[j]) - self.wrap(j, self.q[i, j]) for j in range(3)) + self.pay)


def groove(law, b_of_x, cosd=1.0):
    """Levier et contour de la gorge de puissance, repère de la came de genou en croisière (x vers l'avant du dessin, câble vers la gauche)."""
    x = np.linspace(law.xs[0], law.xs[-1], 241)
    G = np.interp(x, law.xs, law.G)
    b, h = b_of_x(x), np.full_like(x, LEV)
    for _ in range(50):
        h = LEV * np.sqrt(1 - (h / b) ** 2) / (2 / G - cosd)
    dl = np.arcsin(h / b)
    dth = np.cos(dl) / h
    th = np.concatenate(([0], np.cumsum((dth[1:] + dth[:-1]) / 2 * np.diff(x))))
    th -= np.interp(law.x0, x, th)
    return {"x": x, "G": G, "h": h, "dl": dl, "th": th, "phi": th + dl}


def outline(gr, front=R_MIN, back=R_BACK, n=20):
    """Contour fermé le plus proche du levier voulu, bombé partout : rayon de courbure >= front sous le câble, >= back au dos. Moindres carrés sous contraintes linéaires."""
    from scipy.interpolate import BSpline
    from scipy.optimize import minimize
    phi, per = gr["phi"], 2 * math.pi
    kn = phi[0] + per / n * np.arange(-3, n + 4)
    base = [BSpline(kn, np.eye(n + 3)[k], 3) for k in range(n + 3)]
    wrap = np.vstack([np.eye(n), np.eye(3, n)])                           # coefficients périodiques
    row = lambda a, nu=0: np.array([b(np.clip(a, kn[3], kn[-4]), nu) for b in base]).T @ wrap
    a = np.linspace(phi[0], phi[0] + per, 241)
    on = a <= phi[-1] + .05
    want = np.interp(a, phi, gr["h"])
    R = row(a) + row(a, 2)
    lo = np.where(on, front, back)
    A, w = np.vstack([row(a[on]), .03 * row(a[~on]), .02 * R]), np.concatenate([want[on], .03 * np.full((~on).sum(), 40.0), .02 * np.full(len(a), 50.0)])
    r = minimize(lambda v: ((A @ v - w) ** 2).sum() / 2, np.full(n, 50.0), jac=lambda v: A.T @ (A @ v - w), method="SLSQP", constraints={"type": "ineq", "fun": lambda v: R @ v - lo, "jac": lambda v: R}, options={"maxiter": 400, "ftol": 1e-9})
    if not r.success:
        raise RuntimeError("contour introuvable : " + r.message)
    sp = BSpline(kn, wrap @ r.x, 3)
    return lambda p, nu=0: sp(phi[0] + np.mod(np.asarray(p, float) - phi[0], per), nu)


def real(cs, law, pk, x):
    """Loi que donne vraiment le contour : on fait tourner la came pas à pas."""
    b = c.REST - x
    phi, th, h = np.zeros(len(x)), np.zeros(len(x)), np.zeros(len(x))
    k0 = int(np.argmin(abs(x - law.x0)))
    for rng in (range(k0, len(x)), range(k0, -1, -1)):
        for k in rng:
            j = k - (1 if rng.step > 0 else -1)
            if k != k0:
                th[k] = th[j] + (x[k] - x[j]) * math.cos(math.asin(h[j] / b[j])) / h[j]
            for it in range(2):
                phi[k] = th[k] + .1
                for _ in range(40):
                    phi[k] = th[k] + math.asin(float(cs(phi[k])) / b[k])
                h[k] = float(cs(phi[k]))
                if k != k0 and it == 0:                                   # pas de Heun
                    th[k] = th[j] + (x[k] - x[j]) / 2 * (math.cos(math.asin(h[j] / b[j])) / h[j] + math.cos(math.asin(h[k] / b[k])) / h[k])
    dl = np.arcsin(h / b)
    G = 2 / (1 + LEV * np.cos(dl) / h)
    s = np.concatenate(([0], np.cumsum((1 / G[1:] + 1 / G[:-1]) / 2 * np.diff(x))))
    P = np.array([pk.n * float(pk.p(v)) for v in x])
    return {"x": x, "h": h, "dl": dl, "th": th, "phi": phi, "G": G, "S": P * G, "s": s - np.interp(law.x0, x, s)}


def fitted(law, pk):
    """(contour, loi réelle) : on recommence avec les angles obtenus jusqu'à ce que le contour et la rotation s'accordent."""
    gr = groove(law, lambda x: c.REST - x)
    x = gr["x"]
    for _ in range(4):
        cs = outline(gr)
        r = real(cs, law, pk, x)
        gr = {**gr, "phi": r["phi"]}
    return cs, r


class RealLaw(Law):
    """Loi du brin que donne le contour retenu ; même usage que Law."""

    def __init__(self, r, x0):
        from scipy.interpolate import CubicSpline
        self.s, self.xs, self.S, self.G, self.x0 = r["s"], r["x"], r["S"], r["G"], x0
        self.x, self.ten, self.gear = (CubicSpline(self.s, v) for v in (self.xs, self.S, self.G))


def points(cs, ph, off=0.0):
    n = np.column_stack([np.cos(ph + math.pi / 2), np.sin(ph + math.pi / 2)])
    e = np.column_stack([-n[:, 1], n[:, 0]])
    return (cs(ph) + off)[:, None] * n + cs(ph, 1)[:, None] * e


def posture(law):
    """Patte complète avec la nouvelle loi : la descente de l'attache est la même, la posture s'équilibre à nouveau."""
    import st31_maquette as M
    c.eccentric = g.lever_law
    pk = M.s4.Pack(2)
    raw = c.path(c.SEED, pk, 61)
    old = c.round_ankle(raw, pk)
    Leg.law, c.Leg = law, Leg
    try:
        new = c.round_ankle(raw, pk)
    finally:
        c.Leg = BASE
    s = np.array([law.strand_at(v) for v in new["x"]])
    new["S"] = np.array([law.ext(law.ten, v) for v in s])
    new["s"] = s
    return pk, old, new


def main():
    want, ck = Law(), dw.Checks()
    import st24_lames_base as s4
    cs, r = fitted(want, s4.Pack(2))
    law = RealLaw(r, want.x0)
    pk, old, p = posture(law)
    ic = p["ic"]
    at = lambda q, s: float(np.interp(s, q.s, q.S))
    print("brin mm : tension voulue / obtenue (N) : " + " | ".join("{:.0f} : {:.0f} / {:.0f}".format(s, at(want, s), at(law, s)) for s in (-39, -20, 0, 20, 40, 60, 80)))
    err = max(abs(at(law, s) / at(want, s) - 1) for s in np.linspace(-38, min(law.s[-1], want.s[-1]), 80))
    ck.true("tension obtenue proche de la loi", err < .06, "ecart {:.1f} % au plus ; croisiere {:.0f} N, butee {:.0f} N, rapport {:.2f}".format(100 * err, at(law, 0), law.S[-1], law.S[-1] / at(law, 0)))
    print("hanches | charge siege N avant / apres | lames mm | bascule deg | tension N")
    for i in (0, ic, 20, 30, 40, 50, 60):
        print("  {:.0f} | {:.0f} / {:.0f} | {:.0f} / {:.0f} | {:.1f} / {:.1f} | {:.0f} / {:.0f}".format(p["hip"][i], *(w["T"][i] * c.W for w in (old, p)), *(w["x"][i] for w in (old, p)), *(math.degrees(w["th"][i]) for w in (old, p)), *(w["S"][i] for w in (old, p))))
    leg = Leg(p, pk)
    J = range(2, 59, 7)
    stiff, was = [float(leg.stiffness(j)[0][0]) for j in J], [float(BASE(old, pk).stiffness(j)[0][0]) for j in J]
    ck.true("patte stable", min(stiff) > 50, "raideur {} N.m/rad, avant {}, hanches {}".format(np.round(stiff).tolist(), np.round(was).tolist(), [round(float(p["hip"][j])) for j in J]))
    for kw in ({"dz": -100}, {"dz": 50}, {"dx": 100}, {"dx": -100}, {"pay": 20}, {"pay": 50}, {"pay": 80}):
        q = c.settle(leg, ic, **kw)
        ck.true("equilibre {}".format(kw), q["ok"], "lames {:.0f} mm, bascule {:.1f} deg, siege {:.0f} N".format(q["x"], q["th"], q["T"] * c.W))
    ph = np.linspace(r["phi"][0], r["phi"][-1], 400)
    full = np.linspace(ph[0], ph[0] + 2 * math.pi, 720, endpoint=False)
    rho, rb = cs(ph) + cs(ph, 2), cs(full) + cs(full, 2)
    T = r["S"] / 2 * g.RD_K / r["h"]
    print("levier {:.1f} -> {:.1f} -> {:.1f} mm ; came {:.0f} a {:+.0f} deg".format(r["h"][0], float(np.interp(law.x0, r["x"], r["h"])), r["h"][-1], *np.degrees(r["th"][[0, -1]])))
    print("cable de puissance {:.0f} a {:.0f} N ; tirage {:.0f} a {:.0f} N ; rayon hors tout {:.0f} mm".format(T.min(), T.max(), law.S[0] / 2, law.S[-1] / 2, np.linalg.norm(points(cs, full), axis=1).max()))
    ck.true("le cable pose partout sur la gorge", rho.min() > R_MIN - 1, "rayon de courbure {:.0f} a {:.0f} mm".format(rho.min(), rho.max()))
    ck.true("dos de came sans creux", rb.min() > R_BACK - 1, "{:.0f} mm au moins".format(rb.min()))
    arc = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(points(cs, ph), axis=0), axis=1))))      # longueur posée, mesurée sur les points du contour
    lay = np.interp(r["phi"], ph, arc)
    tot = min((np.ptp((c.REST - r["x"]) * np.cos(r["dl"]) + sg * cs(r["phi"], 1) + lay) for sg in (1, -1)))
    ck.true("cable de longueur constante", tot < .5, "{:.2f} mm".format(tot))
    ck.true("lames sous leur limite", float(pk.sig(law.xs[-1])) <= S_BREAK + 1, "{:.0f} MPa a la butee".format(float(pk.sig(law.xs[-1]))))
    draw(want, law, r, cs)
    print("st64_gorge_durcie : {} controles, {} ecart(s)".format(ck.count, len(ck.failures)))


def draw(want, law, r, cs):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import st23_siege_kangourou as k
    ink, grey, blue, red = "#1F2933", "#8A93A0", "#2F6FB5", "#C8322B"
    fig, ax = plt.subplots(1, 2, figsize=(13, 6.2), facecolor="white")
    a = np.linspace(0, 2 * math.pi, 721)
    q, w = points(cs, a + r["phi"][0]), points(cs, np.linspace(r["phi"][0], r["phi"][-1], 300))
    ax[0].plot(LEV * np.cos(a), LEV * np.sin(a), "--", color=grey, lw=1.5)
    ax[0].fill(*q.T, fc="#E3ECF6", ec=blue, lw=2)
    ax[0].plot(*w.T, color=red, lw=4)
    ax[0].add_patch(plt.Circle((0, 0), 16, fc="white", ec=ink))
    ax[0].plot(g.RD_K * np.cos(a), g.RD_K * np.sin(a), color="#1A8A3A", lw=2)
    ax[0].set_title("Nouvelle gorge de puissance (mm)", color=ink)
    ax[0].text(0, -100, "rouge : là où le câble se pose ; vert : gorge de tirage, inchangée ; tirets : ancienne gorge ronde", ha="center", fontsize=9, color=ink)
    ax[0].set_aspect("equal")
    ax[0].set(xlim=(-105, 105), ylim=(-108, 95))
    ax[1].plot(want.s, want.S / 1e3, "--", color=grey, lw=2, label="loi demandée")
    ax[1].plot(law.s, law.S / 1e3, color=blue, lw=2.5, label="loi que donne la gorge")
    ax[1].axvline(0, color=grey, lw=.8)
    ax[1].text(1, 7, "croisière", color=ink, fontsize=9)
    ax[1].set(xlabel="câble tiré (mm)", ylabel="tension du câble (kN)", title="Tension", ylim=(0, 8))
    ax[1].legend(frameon=False)
    for z in ax:
        z.spines[["top", "right"]].set_visible(False)
        z.grid(alpha=.2)
    fig.tight_layout()
    fig.savefig(os.path.join(k.OUT_DIR, "st64_gorge.png"), dpi=110)


if __name__ == "__main__":
    main()
