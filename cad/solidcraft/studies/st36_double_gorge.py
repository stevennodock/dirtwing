# DirtWing — étude st36 : tibia en VRAI arc à poulies. Deux cames folles à deux gorges (puissance, tirage), câbles de puissance croisés.
# Usage : py -3.13 cad/solidcraft/studies/st36_double_gorge.py
# Demande de Steven du 2026-12-26 : deux câbles et deux gorges par came, comme st03_choix2_course.gif.
# Câbles : puissance 1 (came de genou -> axe de cheville) et puissance 2 (came de cheville -> axe de genou), croisés ;
# tirage : UN câble en boucle, came de genou -> poulie du bras -> poulie du métatarse -> poulie mobile -> came de cheville.
# La poulie mobile tire le brin du pied : tension du brin S = 2 fois celle du tirage. Repère local : voir st35_maquette. [H] = hypothèse.
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..")]
import dw_common as dw          # noqa: E402
import st31_core as c           # noqa: E402

RD_K, RD_A = 25.0, 22.0         # [H] gorges de tirage, rayon à l'axe du câble
R_F, R_I = 18.0, 16.0           # [H] poulie du bras, poulie du métatarse
D_PULL, D_POW = 4.0, 4.0        # [H] diamètre des câbles


def lever_law(p):
    """Remplace c.eccentric : le montage à deux brins agit comme une came de rayon (R_I - RD_A) / 2 ; la patte retrouve son équilibre avec elle."""
    a, r = p["alp"], (R_I - RD_A) / 2
    m = np.column_stack([np.cos(a), np.sin(a)])
    u = np.linalg.lstsq(m, p["ra"] - r, rcond=None)[0]
    return np.array([r, *u]), r + m @ u


def cross(a, b):
    return float(a[0] * b[1] - a[1] * b[0])


def solve(p, frame):
    """frame(i) -> position locale. Rend les poulies (repères du fémur et du métatarse) et, par position, droites et leviers."""
    n = len(p["hip"])
    fr = [frame(i) for i in range(n)]
    rho, rho1 = 2 * p["rk"] - RD_K, 2 * p["ra"] + RD_A                   # leviers voulus du brin long de tirage au genou et à la cheville
    d = np.arcsin((rho + rho1) / p["b"])
    m = np.column_stack([-np.sin(d), np.cos(d)])                         # normale au brin long ; A est à +rho1 au-dessus de lui, K à -rho
    h = -rho1
    fem = [np.array([f.fx, f.fz]) for f in fr]
    met = [np.array([f.dm, [-f.dm[1], f.dm[0]]]) for f in fr]
    fit = lambda ax, rhs: np.linalg.lstsq(np.array([a @ v for a, v in zip(ax, m)]), rhs, rcond=None)[0]
    F = fit(fem, h - R_F - np.array([f.K @ v for f, v in zip(fr, m)]))   # la poulie du bras est sous le brin, celle du métatarse au-dessus
    I = fit(met, h + R_I)

    def place(v):
        out = []
        for i, f in enumerate(fr):
            Fw, Iw = f.K + v[:2] @ fem[i], v[2:] @ met[i]
            w = Fw - Iw                                                  # brin long : tangent croisé aux deux poulies
            a = math.atan2(w[1], w[0]) + math.asin((R_F + R_I) / float(np.hypot(*w)))
            u = np.array([math.cos(a), math.sin(a)])
            k = np.array([-u[1], u[0]])
            out.append({"f": f, "F": Fw, "I": Iw, "u": u, "k": k, "pF": Fw + R_F * k, "pI": Iw - R_I * k,
                        "rho": float((Fw + R_F * k - f.K) @ k), "rho1": -float((Iw - R_I * k) @ k)})
        return out
    from scipy.optimize import least_squares
    near = lambda v: 3 * max(0.0, 34.0 - math.hypot(*v[2:]))             # la poulie du métatarse passe à côté de l'axe de cheville
    s = least_squares(lambda v: np.concatenate([[(q["rho"] - r) / 2 for q, r in zip(place(v), rho)], [q["rho1"] - r for q, r in zip(place(v), rho1)], [near(v)]]), [*F, *I])
    F, I, out = s.x[:2], s.x[2:], place(s.x)
    return F, I, out, rho, rho1


def blade_nodes(pk, x, side, n=12):
    """Lame coupée en n segments : nœuds de la ligne moyenne et épaisseurs, course x ; mêmes points de matière à toute course."""
    sh = np.array(pk.shape(float(x))[0]) * [1.0, side]
    h = len(sh) // 2
    a, b = sh[:h], sh[::-1][:h]
    mid = (a + b) / 2
    ix = np.linspace(0, h - 1, n + 1).round().astype(int)
    return mid[ix], np.linalg.norm(a - b, axis=1)[ix], (a[ix], b[ix])


def chain(pk, x0, side, xs, n=12):
    """Angles (deg) des articulations de la lame pour chaque course : demi-chaîne depuis chaque chape. Rend les rapports linéaires (deg/mm) et l'écart au ventre."""
    ang = []
    for x in xs:
        P, _, _ = blade_nodes(pk, x, side, n)
        L = c.REST - x
        d = np.unwrap(np.arctan2(*(P[1:] - P[:-1]).T[::-1]))
        # la chape et le premier segment tournent ensemble autour de l'axe : angle de la droite axe -> bout du premier segment
        ang.append(np.degrees(np.concatenate([d[:n // 2], d[n // 2:]])))
    ang = np.array(ang)
    k0 = int(np.argmin(abs(np.asarray(xs) - x0)))
    dx = np.asarray(xs) - xs[k0]
    ratio = (dx @ (ang - ang[k0])) / (dx @ dx)
    P0, _, _ = blade_nodes(pk, xs[k0], side, n)
    gap = []
    for x, d_ in zip(xs, dx):
        L = c.REST - x
        R = lambda j: np.array([[math.cos(math.radians(ratio[j] * d_)), -math.sin(math.radians(ratio[j] * d_))], [math.sin(math.radians(ratio[j] * d_)), math.cos(math.radians(ratio[j] * d_))]])
        a = R(0) @ P0[1]
        for j in range(1, n // 2):
            a = a + R(j) @ (P0[j + 1] - P0[j])
        K0 = np.array([c.REST - xs[k0], 0.0])
        b = np.array([L, 0.0]) + R(n - 1) @ (P0[n - 1] - K0)
        for j in range(n - 2, n // 2 - 1, -1):
            b = b + R(j) @ (P0[j] - P0[j + 1])
        true = blade_nodes(pk, x, side, n)[0][n // 2]
        gap.append((float(np.linalg.norm(a - b)), float(np.linalg.norm(a - true)), float(np.linalg.norm(b - true))))
    return ratio, np.array(gap)


def main():
    import st31_maquette as M
    import st35_maquette as D
    import st24_lames_base as s4
    pk = s4.Pack(2)
    ref = c.round_ankle(c.path(c.SEED, pk, 61), pk)                      # patte actuelle du siège (la maquette st35 a déjà remplacé la loi)
    c.eccentric = lever_law
    st = M.Study()
    p = st.p
    F, I, q, rho, rho1 = solve(p, lambda i: D.Frame(st, i))
    ck = dw.Checks()
    S = p["S"]
    leg = c.Leg(p, st.pk)
    ck.true("tension du brin gardee", abs(S / ref["S"] - 1).max() < .02, "ecart {:.1f} % au plus".format(100 * abs(S / ref["S"] - 1).max()))
    ck.true("patte stable", min(leg.stiffness(j)[0][0] for j in range(2, 59, 7)) > 50, "raideur {:.0f} N.m/rad".format(min(leg.stiffness(j)[0][0] for j in range(2, 59, 7))))
    ck.true("equilibres retrouves", all(c.settle(leg, p["ic"], **kw)["ok"] for kw in ({}, {"dz": -100}, {"dz": 50}, {"dx": 100}, {"dx": -100}, {"pay": 20})))
    ck.true("poulie du metatarse a cote de l'axe de cheville", np.hypot(*I) - R_I - 2 - 12.5 > .8, "jeu {:.1f} mm".format(np.hypot(*I) - R_I - 14.5))
    Td = S / 2
    Mk = np.array([Td[i] * (v["rho"] + RD_K) for i, v in enumerate(q)]) / 1e3
    Ma = np.array([Td[i] * (v["rho1"] - RD_A) for i, v in enumerate(q)]) / 1e3
    N = S * np.cos(np.arcsin((p["rk"] + p["ra"]) / p["b"]))              # effort que les câbles exercent le long du tibia aujourd'hui
    cosd = np.array([v["u"][0] for v in q])
    lev = (RD_K + RD_A) / (N / Td - cosd)                                # gorge de puissance : levier pour garder la tension du brin
    th = np.concatenate(([0], np.cumsum(-np.diff(p["b"]) / ((lev[1:] + lev[:-1]) / 2))))
    T = Td * RD_K / lev
    ic = p["ic"]
    print("poulie du bras : a {:.0f} mm du genou, repere femur {} ; poulie du metatarse : a {:.0f} mm de la cheville, repere metatarse {}".format(np.hypot(*F), F.round(1), np.hypot(*I), I.round(1)))
    print("leviers voulus genou {:.0f}-{:.0f}, obtenus {:.0f}-{:.0f} ; cheville {:.0f}-{:.0f}, obtenus {:.0f}-{:.0f}".format(rho[0], rho[-1], q[0]["rho"], q[-1]["rho"], rho1[0], rho1[-1], q[0]["rho1"], q[-1]["rho1"]))
    ck.true("couple au genou garde", abs(Mk / p["Mk"] - 1).max() < .06, "ecart {:.1f} % au plus".format(100 * abs(Mk / p["Mk"] - 1).max()))
    ck.true("couple a la cheville garde", abs(Ma - p["Ma"]).max() < 6, "ecart {:.1f} N.m au plus sur {:.0f} a {:.0f}".format(abs(Ma - p["Ma"]).max(), p["Ma"].min(), p["Ma"].max()))
    print("gorge de puissance : levier {:.1f} a {:.1f} mm ; rotation des cames {:.0f} deg sur la course du siege, {:.0f} deg jusqu'a la limite des lames".format(
        lev.min(), lev.max(), math.degrees(th[-1]), math.degrees(th[-1] + (p["x"][-1] * 0 + c.XM - p["x"][-1]) / lev[-1])))
    print("tensions : tirage {:.0f} a {:.0f} N, puissance {:.0f} a {:.0f} N chacun, brin {:.0f} a {:.0f} N".format(Td.min(), Td.max(), T.min(), T.max(), S.min(), S.max()))
    for i in (0, ic, 30, 60):
        v = q[i]
        print("  hanches {:.0f} : poulie bras {}, poulie metatarse {}, metatarse vers {}".format(p["hip"][i], v["F"].round(), v["I"].round(), v["f"].dm.round(2)))
    xs = np.linspace(p["x"][0], c.XM, 12)
    ratio, gap = chain(st.pk, p["x"][ic], q[0]["f"].side, xs)
    print("lame en 12 segments : jour au ventre {} mm".format(gap[:, 0].round(1).tolist()))
    ck.true("lame segmentee fidele a la deformee mesuree", gap[p["x"][-1] >= xs - 1][:, 1:].max() < 8, "ecart {:.1f} mm au plus sur la course du siege, {:.1f} a la limite".format(gap[p["x"][-1] >= xs - 1][:, 1:].max(), gap[:, 1:].max()))
    for nom, w in (("genou", p["kap"]), ("cheville", p["alp"])):
        z = np.polyfit(p["b"], np.degrees(w), 1)
        print("{} : {:.3f} deg par mm, ecart {:.1f} deg au plus".format(nom, z[0], abs(np.polyval(z, p["b"]) - np.degrees(w)).max()))
    print("st36_double_gorge : {} controles, {} ecart(s)".format(ck.count, len(ck.failures)))


if __name__ == "__main__":
    main()
