# DirtWing — étude st35 : les deux CAMES en bout de lames (genou et cheville), leurs paliers, et le guide télescopique du tibia.
# Usage : py -3.13 cad/solidcraft/studies/st35_cames_tibia.py
# Demande de Steven du 2026-12-26 : retrouver les deux cames façon arc à poulies de st03_choix2_course.gif, placer paliers et
# roulements, préciser les matériaux des tubes télescopiques, qui guident les cames dans leur plan de rotation.
# Calcul seul : ne modifie ni la maquette du siège ni l'ensemble. [H] = hypothèse de Claude. Unités : mm, N, MPa ; moments en N.m.
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..")]
import dw_common as dw          # noqa: E402
import st24_lames_base as s4    # noqa: E402
import st28_plaques as pl        # noqa: E402
import st31_core as c           # noqa: E402
import st31_pied_contraint as pq                 # noqa: E402

R_CAM = 22.0                    # [H] came de cheville, rayon à l'axe du câble ; 11,8 dans la maquette actuelle
D_CABLE = 5.0
SF = 1.5                        # [H] majoration des efforts : chocs et défauts d'alignement
Y_BL, Y_PL = 44.0, pl.Y_IN + pl.THICK / 2            # plans des lames et des tubes ; milieu des plaques
D_KNEE, D_ANK, D_CRANK = 20.0, 25.0, 22.0            # [H] axes pleins : genou, cheville, maneton de la came de cheville
ROD, TUBE = (30.0, 24.0), (40.0, 34.0)               # [H] tige et fourreau (extérieur, intérieur) ; bague lisse 30 x 34
B_MIN = c.REST - c.XM - 6.0     # tibia le plus court : limite des lames, plus 6 mm de réserve
MOUTH, HEEL, L_ROD = B_MIN - 44.0, 65.0, B_MIN - 65.0                    # bouche du fourreau et fond utile, comptés de la cheville ; bout de tige, compté du genou
MU = 0.15                       # bague polymère à sec sur aluminium anodisé dur : milieu haut de la plage du fabricant (0,11 à 0,17)
# charges statiques admissibles (N). SKF HK2020 ; NTN HK2016LL étanche ; les autres : prises égales au HK de 20, donc prudentes, à confirmer
C0 = {"HK2020": 26500.0, "HK2016 etanche": 13000.0, "HK2010": 10000.0}      # HK2010 : estimé, moins de la moitié du HK2020


def zed(de, di=0.0):
    return math.pi / 32 * (de ** 4 - di ** 4) / de


def wheel(p, r=R_CAM):
    """Came ronde de cheville de rayon r : centre dans le repère du métatarse, contacts du câble à chaque position."""
    from scipy.optimize import least_squares
    n = range(0, len(p["hip"]), 4)

    def lev(v, i):
        A, l = p["A"][i], p["lam"][i]
        o = A + v[0] * np.array([math.cos(l), math.sin(l)]) + v[1] * np.array([-math.sin(l), math.cos(l)])
        a, b = max(pq.tangent(p["K"][i], p["rk"][i], o, -r), key=lambda q: (q[0] - p["K"][i]) @ np.array([.3, -1]))
        e = (b - a) / np.linalg.norm(b - a)
        return float(e[0] * (A - a)[1] - e[1] * (A - a)[0]), o, a, b
    s0 = [-.72 * r, 0.0]
    sg = np.sign(lev(s0, 0)[0])
    s = least_squares(lambda v: [sg * lev(v, i)[0] - p["ra"][i] for i in n], s0)
    out = []
    for i in range(len(p["hip"])):
        _, o, a, b = lev(s.x, i)
        x, y = max(pq.tangent(o, r, np.zeros(2), -p["rf"][i]), key=lambda q: q[1][0])
        out.append((a, b, x, y, o))
    return {"r": r, "c": s.x, "err": float(abs(s.fun).max()), "feet": out}


def loads(p, w, i, yaw):
    """Efforts à la position i, pied en lacet de `yaw` degrés ; tension et poussée des lames comprises."""
    a, b, x, y, _ = w["feet"][i]
    e, g = (np.array(v) / np.linalg.norm(v) for v in (np.subtract(a, b), np.subtract(y, x)))
    S, P, t, L = p["S"][i], p["P"][i], p["tib"][i], p["b"][i]
    crank = S * (e + g)                                                  # le câble tire la came de cheville
    Mz = float(pq.torque(S, yaw))
    T, B = abs(Mz * t[1]), abs(Mz * t[0])                                # rappel du lacet : torsion du tibia, flexion de côté
    V = T * 1e3 / (2 * Y_BL)                                             # torsion : une tige poussée vers l'avant, l'autre vers l'arrière
    free, grip = L - MOUTH, MOUTH - (L - L_ROD)                          # tige sortie, tige engagée
    Mrod = math.hypot(B / 2, V * free / 1e3)
    N = V + 2 * Mrod * 1e3 / grip                                        # appuis des deux bagues sur une tige
    side = np.linalg.norm(crank / 2 * Y_PL - P / 2 * Y_BL * t) / 1e3     # moment au milieu de l'axe de cheville
    return {"S": S, "P": P, "crank": float(np.linalg.norm(crank)), "T": T, "B": B, "V": V, "free": free, "grip": grip, "Mrod": Mrod, "Mpin": V * free / 1e3, "N": N,
            "fric": 2 * MU * N, "Mank": float(side), "Mknee": P / 2 * (Y_PL - Y_BL) / 1e3, "knee": math.hypot(P / 2, (T + B) * 1e3 / (2 * Y_PL))}


def fixed_wheel(p):
    """Remplace c.eccentric : rayon imposé, seule l'excentration est cherchée."""
    a = p["alp"]
    m = np.column_stack([np.cos(a), np.sin(a)])
    u = np.linalg.lstsq(m, p["ra"] - R_CAM, rcond=None)[0]
    return np.array([R_CAM, *u]), R_CAM + m @ u


def crossed():
    """Vrai système du GIF : cames folles, câbles de puissance croisés, câble de sortie ; ce que deviendrait la tension du brin."""
    import dw_blade
    import dw_cam
    q = dw_cam.Cam(dw_blade.Blade(), preload=90.0, stroke_max=c.XM, draw_length=c.XM - 90, bore_d=D_KNEE)
    return [2 * v for v in (q.f_peak, q.f_valley)]


def main():
    ck, pk = dw.Checks(), s4.Pack(2)
    ref = c.round_ankle(c.path(c.SEED, pk, 61), pk)
    c.eccentric = fixed_wheel
    p = c.round_ankle(c.path(c.SEED, pk, 61), pk)
    r = float(p["pulley"][0])
    w = wheel(p, r)
    g, i = c.Leg(p, pk), p["ic"]
    print("1. Came de cheville : rayon {:.1f} mm (11,8 avant), excentree de {:.1f} mm".format(r, np.hypot(*w["c"])))
    ck.true("came ronde : leviers voulus", w["err"] < .6, "ecart {:.2f} mm".format(w["err"]))
    ck.true("pli du cable : diametre au moins 8 fois celui du cable", 2 * r / D_CABLE >= 8, "{:.1f} fois".format(2 * r / D_CABLE))
    ck.true("tension du cable inchangee pour le module", abs(p["S"] / ref["S"] - 1).max() < .02, "ecart {:.1f} % au plus".format(100 * abs(p["S"] / ref["S"] - 1).max()))
    st = min(g.stiffness(j)[0][0] for j in range(2, 59, 7))
    ck.true("patte stable", st > 50, "raideur {:.0f} N.m/rad".format(st))
    ck.true("equilibres a vide, charge, lacet", all(c.settle(g, i, **kw)["ok"] for kw in ({}, {"dz": -100}, {"dz": 50}, {"dx": 100}, {"dx": -100}, {"pay": 20})))
    pv = crossed()
    print("2. Cames folles a cables croises, let-off 75 % : brin de {:.0f} a {:.0f} N ; cable unique : {:.0f} a {:.0f} N".format(*pv, p["S"].min(), p["S"].max()))
    top = pk.n * float(pk.p(c.XM)) / p["P"][-1]                          # lames à leur limite, siège au fond
    rows = [(j, y, loads(p, w, j, y)) for j in range(0, 61, 2) for y in (0, 2, 5, 10)]
    pick = lambda k_, y=None: max((q for q in rows if y is None or q[1] == y), key=lambda q: q[2][k_])
    print("3. Tibia de {:.0f} a {:.0f} mm, {:.0f} a la limite ; tige engagee {:.0f} a {:.0f} mm".format(p["b"][0], p["b"][-1], B_MIN + 6, *(f(q[2]["grip"] for q in rows) for f in (min, max))))
    for k_ in ("T", "B", "V", "Mrod", "Mpin", "N", "crank", "Mank", "Mknee", "knee"):
        j, y, q = pick(k_)
        print("   {:6s} max {:7.1f}  hanches {:.0f}, lacet {}".format(k_, q[k_], p["hip"][j], y))
    ck.true("tige bien guidee : engagee d'au moins 5 diametres", min(q[2]["grip"] for q in rows) > 5 * ROD[0])
    sr, sy = SF * pick("Mrod")[2]["Mrod"] * 1e3 / zed(*ROD), 503.0
    print("   tige aluminium 30 x 24 : {:.0f} MPa majores ; 7075-T6 {:.0f}, 6082-T6 260 ; fleche en bout {:.1f} mm".format(sr, sy, pick("Mrod")[2]["Mrod"] * 1e3 * 300 ** 2 / 2 / (71000 * zed(*ROD) * 15)))
    ck.true("tige 7075-T6", sr < sy / 1.5)
    st_ = SF * math.hypot(pick("Mrod")[2]["Mrod"] * 1e3 / zed(*TUBE), pick("T")[2]["T"] / 2 * 1e3 / (2 * zed(*TUBE)) * 1.73)
    ck.true("fourreau 6082-T6", st_ < 260 / 1.5, "{:.0f} MPa majores".format(st_))
    pr = SF * pick("N")[2]["N"] / 2 / (30 * 30)
    ck.true("pression des bagues de 30 x 30", pr < 20, "{:.1f} MPa majores".format(pr))
    for y in (0, 2, 5, 10):
        q = [v for v in rows if v[1] == y]
        print("   frottement des tubes, lacet {:2d} deg : {:.0f} N au plus, soit {:.0f} % de la poussee des lames".format(y, max(v[2]["fric"] for v in q), max(100 * v[2]["fric"] / v[2]["P"] for v in q)))
    print("4. Axes et roulements, lames a leur limite (x {:.2f})".format(top))
    tw = pick("Mpin")[2]["Mpin"]
    sk = SF * math.hypot(top * pick("Mknee")[2]["Mknee"], .87 * tw) * 1e3 / zed(D_KNEE)
    ck.true("axe de genou plein de 20, 42CrMo4 traite", sk < 900 / 1.5, "{:.0f} MPa majores".format(sk))
    for nom, d_ in (("axe de cheville de 25", D_ANK), ("maneton de 22", D_CRANK)):
        s_ = SF * top * pick("Mank")[2]["Mank"] * 1e3 / zed(d_)
        ck.true(nom + ", 42CrMo4 traite", s_ < 900 / 1.5, "{:.0f} MPa majores".format(s_))
    lim = pick("knee")[2]["knee"] * top
    for nom, f, kind in (("genou, un par plaque", lim, "HK2016 etanche"), ("came de cheville, sur le maneton", top * pick("crank")[2]["crank"], "HK2020"),
                         ("chape de lame, un par joue", top * p["P"][-1] / 4, "HK2010"), ("pied de fourreau", (pick("T")[2]["T"] + pick("B")[2]["B"]) * 1e3 / (2 * Y_BL), "HK2020")):
        ck.true("roulement " + nom, C0[kind] / f > 1.5, "{:.1f} kN, {} : coefficient {:.1f}".format(f / 1e3, kind, C0[kind] / f))
    q = pick("crank")[2]
    for nom, m in (("bagues lisses", .10), ("aiguilles", .003)):
        print("   frottement a la cheville, {} : {:.1f} N.m pour un couple utile de {:.0f}".format(nom, m * (q["crank"] * D_CRANK + q["P"] * D_ANK) / 2e3, p["Ma"].min()))
    rho = {"tige 7075": (2.8, ROD, L_ROD), "fourreau 6082": (2.7, TUBE, MOUTH - HEEL)}
    print("   masse par cote :", ", ".join("{} {:.2f} kg".format(n, d_ * math.pi / 4 * (a[0] ** 2 - a[1] ** 2) * l / 1e6) for n, (d_, a, l) in rho.items()))
    print("st35_cames_tibia : {} controles, {} ecart(s)".format(ck.count, len(ck.failures)))
    return ck, p, w


if __name__ == "__main__":
    main()
