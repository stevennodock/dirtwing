"""DirtWing — étude st31, noyau : PIED DE MAT CONTRAINT PAR LE CÂBLE. La sangle de st30 disparaît.

Demande de Steven (26 décembre 2026) : le câble qui comprime les lames passe au centre du pied creux et va au module
d'atterrissage. Bascule de tout le pied de mât : arrière = comprime, avant = détend (15 / 10 deg). Lacet +/-10 deg : une
portée conique durcit le ressort. Gîte : rotule libre, sans effet sur la tension. Un seul ressort, donc une seule tension.
Le câble est UNIQUE : came du fémur (devant le genou) -> derrière la cheville -> devant l'axe du pied -> centre du pied ->
planche. Même tension S partout : à chaque articulation, moment = S x bras de levier du câble.
Méthode INVERSE : la descente du pilote et la bascule du pied sont choisies, l'équilibre en déduit les bras de levier.
Aile à poussée constante. Repère : X avant, Z haut, origine = axe de bascule du pied, pont à Z = -276. mm, N. T en poids du pilote.
[H] = hypothèse de Claude. Descente quasi statique, sans frottement ni masse de la patte.
"""
import math

import numpy as np

import st26_core as s
import st24_lames_base as s4

W, REST, XM = s.W, 748.913, 193.2                     # corde des lames au repos, course à 500 MPa (mm)
C_F, J_F = np.array([237.5, 384.9]), np.array([-303.7, 1352.6])    # bras de st30, repère du fémur (avant, haut)
R_ARC, FREE = 900.0, 540.0
HIPS, CRUISE = (930.0, 400.0), 930.0 - 530.0 / 6                  # [H] hauteurs de hanches : haut, bas, croisière (pieds écartés de 0,8 m)
WING = np.array([0.2086, 0.40])                       # [H] aile, en poids (st26)
FEET = ((110.0, 175.0), (-700.0, 175.0))              # [H] chevilles avant et arrière (x, y) : l'une devant le pied de mât, l'autre près de l'axe du bras
YAW = math.radians(45.0)                              # [H] bassin tourné, comme la posture réglée par Steven le 24 décembre
NAMES = ("c", "lam0", "hx", "als", "ext", "x0", "T0", "T1", "Ts", "psi", "back", "rec", "sj", "jx")


def cr(p, f):
    return p[..., 0] * f[..., 1] - p[..., 1] * f[..., 0]


def path(v, pk, n=41, wing=WING):
    """Équilibre le long de la descente imposée. None si la chaîne ne se ferme pas."""
    c, lam0, hx, als, ext, x0, T0, T1, Ts, psi, back, rec, sj, jx = v
    hip = np.linspace(*HIPS, n)
    ic = int(np.argmin(abs(hip - CRUISE)))
    k = CRUISE - hip                                                    # la croisière tombe sur un point si n - 1 est multiple de 6
    als = math.radians(als)
    ee = np.array([math.sin(als), math.cos(als)])
    nf = np.array([ee[1], -ee[0]])
    th = np.radians(back * k / k[-1])                                   # bascule du pied, + vers l'arrière, proportionnelle à la descente
    u0_, u1 = k[0], k[-1]
    a2 = ((T1 - T0) / u1 - (Ts - T0) / u0_) / (u1 - u0_)                # filin : parabole par les trois valeurs
    T = T0 + ((T1 - T0) / u1 - a2 * u1) * k + a2 * k * k
    fw, up = np.array([math.cos(YAW), -math.sin(YAW)]), math.radians(rec)
    rise = s.HOOK[0] * math.sin(up) + s.HOOK[1] * math.cos(up)          # crochet au-dessus de l'axe des hanches
    hk = np.column_stack([hx - math.tan(math.radians(psi)) * k, hip + s.DECK + rise])
    lam = math.radians(lam0) + th
    A = c * np.column_stack([-np.sin(lam), np.cos(lam)])
    cf, jf = C_F + [0, ext], J_F + [jx, ext]
    lc, ac = np.hypot(*cf), math.atan2(*cf)
    fs = -T[:, None] * ee
    w1 = np.concatenate(([0], np.cumsum((T[1:] + T[:-1]) / 2 * -(np.diff(hk, axis=0) @ ee))))
    xs = np.linspace(5, 215, 200)
    us, u0 = pk.n * pk.u(xs), pk.n * float(pk.u(x0))
    fa, x, b = np.zeros(n), np.zeros(n), np.zeros(n)
    tan, C, K, fem, J = (np.zeros((n, 2)) for _ in range(5))
    wk = w1 - np.interp(0.0, k, w1)

    def close(j, f0, fc, Jc):
        """Ferme la chaîne à la position j pour un bras supposé tourné de f0 ; rend l'écart d'angle, None si elle s'ouvre."""
        tn = hk[j] + (FREE - R_ARC * (f0 - fc)) * ee                    # le filin s'enroule quand le bras pivote
        c0, fm = tn + R_ARC * nf, np.array([math.sin(f0), math.cos(f0)])
        k0 = c0 - cf[0] * np.array([fm[1], -fm[0]]) - cf[1] * fm         # genou déduit du bras
        j0 = k0 + jf[0] * np.array([fm[1], -fm[0]]) + jf[1] * fm
        xx = float(np.interp(u0 + (wk[j] + (0.0 if Jc is None else float((j0 - Jc) @ wing))) * W / 1e3, us, xs))
        fa[j], x[j], b[j], tan[j], C[j], K[j], fem[j], J[j] = f0, xx, REST - xx, tn, c0, k0, fm, j0
        return float(np.hypot(*(k0 - A[j]))) - (REST - xx)              # le genou doit être à la longueur des lames

    def solve(j, near, fc, Jc, wide):
        gs = near + np.linspace(-wide, wide, 25)
        es = np.array([close(j, g, near if fc is None else fc, Jc) for g in gs])
        z = np.where(np.sign(es[:-1]) != np.sign(es[1:]))[0]
        if not len(z):
            return None
        z = z[np.argmin(abs(gs[z] - near))]
        g0, g1, e0 = gs[z], gs[z + 1], es[z]
        for _ in range(40):
            m = (g0 + g1) / 2
            em = close(j, m, near if fc is None else fc, Jc)
            g0, g1, e0 = (m, g1, em) if (em > 0) == (e0 > 0) else (g0, m, e0)
        return (g0 + g1) / 2
    # croisière : brin libre connu, donc genou à l'intersection de deux cercles, côté avant
    c0 = hk[ic] + FREE * ee + R_ARC * nf
    d, b0 = c0 - A[ic], REST - x0
    D = float(np.hypot(*d))
    co = (b0 * b0 + D * D - lc * lc) / (2 * b0 * D)
    if abs(co) >= .999 or abs(k[ic]) > 1e-6:
        return None
    a = math.atan2(d[1], d[0]) - math.acos(co)
    q = c0 - A[ic] - b0 * np.array([math.cos(a), math.sin(a)])
    fc = math.atan2(q[0], q[1]) - ac
    ff = wing_axes()[1]
    jf = jf - sj * np.array([ff[0] * math.cos(fc) - ff[1] * math.sin(fc), ff[0] * math.sin(fc) + ff[1] * math.cos(fc)])     # attache descendue le long de la poussée
    close(ic, fc, fc, None)
    Jc = J[ic].copy()
    for idx in (range(ic + 1, n), range(ic - 1, -1, -1)):
        g = fc
        for j in idx:
            g = solve(j, g, fc, Jc, .12)
            if g is None:                                               # chaîne ouverte : descente impossible
                return None
    free = FREE - R_ARC * (fa - fc)
    tib, F = (K - A) / b[:, None], fs + wing
    Mk, Ma, Mf = ((cr(tan - o, fs) + cr(J - o, wing)) * g * W / 1e3 for o, g in ((K, 1), (A, -1), (np.zeros(2), 1)))
    P = pk.n * pk.p(x)
    S0 = P + (F * tib).sum(1) * W
    S = S0
    for _ in range(6):
        rk, ra = Mk / S * 1e3, Ma / S * 1e3
        S = S0 / np.cos(np.arcsin(np.clip((rk + ra) / b, -.9, .9)))
    ta = np.arctan2(tib[:, 0], tib[:, 1])
    return {"v": dict(zip(NAMES, v)), "hip": hip, "k": k, "ic": ic, "x": x, "b": b, "A": A, "K": K, "C": C, "J": J, "tan": tan, "hook": hk, "fem": fem, "fa": fa,
            "tib": tib, "lam": lam, "th": th, "T": T, "P": P, "S": S, "Mk": Mk, "Ma": Ma, "Mf": Mf, "rk": Mk / S * 1e3, "ra": Ma / S * 1e3, "rf": Mf / S * 1e3,
            "kap": np.unwrap(ta - fa), "alp": np.unwrap(ta + lam), "ee": ee, "w1": w1, "free": free, "cf": cf, "jf": jf, "ang": math.degrees(als) - np.degrees(fa)}


def wing_axes():
    """Aile dans le plan : (avant le long de la corde, normale) ; la toile pousse suivant sa normale."""
    ff = WING / np.hypot(*WING)
    return np.array([ff[1], -ff[0]]), ff


GRIP, SAIL, ARM_LEN = ((70.0, -10.0), 290.0, -310.0), 420.0, s.Z["arm"] + s.Z["forearm"]     # [H] mains (corde main avant et arrière, côté, normale) depuis l'attache ; toile au-dessus de l'attache


def hands(p, i, q=None):
    """(extension des bras avant et arrière, jeu tête / toile en mm), aile gardant son inclinaison."""
    q = rider(p, i) if q is None else q
    a, n = wing_axes()
    o = [p["J"][i] + x * a + GRIP[2] * n for x in GRIP[0]]
    h = [np.array([w[0], y * GRIP[1], w[1]]) for w, y in zip(o, (1, -1))]
    head = np.array([q["head"][0], q["head"][2]]) - p["J"][i]
    return [float(np.linalg.norm(g - q["sh" + w])) / ARM_LEN for g, w in zip(h, "fb")], SAIL - float(head @ n) - 110.0


def drop(p):
    """Chute libre absorbée (mm) de la croisière au plus bas, pilote seul."""
    i = p["ic"]
    return (p["w1"][-1] - p["w1"][i]) / p["T"][i] - p["k"][-1]


def rider(p, i):
    """Pilote de travers, un pied devant l'autre : points 3D ; b = arrière (droite), f = avant (gauche)."""
    rec = math.radians(p["v"]["rec"])
    h = np.array([math.cos(YAW), -math.sin(YAW), 0.0])                   # il regarde vers l'avant et vers le plan du mât
    side, ez = np.array([math.sin(YAW), math.cos(YAW), 0.0]), np.array([0, 0, 1.0])
    fw, up = h * math.cos(rec) + ez * math.sin(rec), -h * math.sin(rec) + ez * math.cos(rec)
    z = s.Z
    hip = np.array([p["hook"][i, 0], 0, p["hook"][i, 1]]) - s.HOOK[0] * fw - s.HOOK[1] * up
    q = {"hook": np.array([p["hook"][i, 0], 0, p["hook"][i, 1]]), "hip": hip, "chest": hip + z["trunk"] * up}
    q["head"] = q["chest"] + (z["head"] - 110) * (up * .9 + ez * .1)
    for n, g, ft in (("f", 1.0, FEET[0]), ("b", -1.0, FEET[1])):
        q["hip" + n] = hip + 85 * g * side
        q["ank" + n] = np.array([ft[0], ft[1], s.DECK + z["ankle"]])
        q["leg" + n] = float(np.linalg.norm(q["ank" + n] - q["hip" + n])) / (z["thigh"] + z["shank"])
        q["kn" + n] = s.knee(q["hip" + n], q["ank" + n], np.array([.5 * g + .1, .8 if g > 0 else .1, .3]))
        q["sh" + n] = q["chest"] + 180 * g * side
    return q


def rider_caps(q, arms=False):
    s_ = [(q["hip" + "f"], q["hip" + "b"], 95), (q["hip"] + .15 * (q["chest"] - q["hip"]), q["chest"], 125), (q["head"], q["head"] + [0, 1, 0], 110)]
    for n in "fb":
        s_ += [(q["hip" + n], q["kn" + n], 75), (q["kn" + n], q["ank" + n], 52)]
        if arms:
            s_ += [(q["sh" + n], q["el" + n], 45), (q["el" + n], q["ha" + n], 35)]
    return tuple(np.array(w, float) for w in zip(*s_))


Y_OUT = 90.0                                         # demi-largeur des plaques, bourrelets compris (mm)


def arm_line(p, m=11):
    """Bras et langue de st30, repère du fémur : [(points, demi-largeurs)] (même tracé que st30_forme)."""
    cf, jf, a0, off = p["cf"], p["jf"], math.radians(p["v"]["als"]) - p["fa"][p["ic"]], 26.0
    on = lambda ph: cf - (R_ARC - off) * np.array([math.cos(a0 + math.radians(ph)), -math.sin(a0 + math.radians(ph))])
    a = a0 + math.radians(14)
    p3, u = on(14), np.linspace(0, 1, m)[:, None]
    p2 = p3 - 250 * np.array([math.sin(a - math.radians(70)), math.cos(a - math.radians(70))])
    bez = 3 * (1 - u) ** 2 * u * np.array([0, 640 + .5 * p["v"]["ext"]]) + 3 * (1 - u) * u ** 2 * p2 + u ** 3 * p3
    main = np.vstack([bez, on(18), jf])
    return [(main, np.linspace(62, 38, len(main))), (np.array([on(w) for w in (14, 6, -2, -10)] + [on(-10) + [40, -70]]), np.full(5, 44.0))]


def caps(p, i, shape=None):
    """Mécanisme en segments ronds, au plus Y_OUT de large."""
    A, K, fem, tib = p["A"][i], p["K"][i], p["fem"][i], p["tib"][i]
    to = lambda f: K + f[..., :1] * np.array([fem[1], -fem[0]]) + f[..., 1:] * fem
    a, b, r = [], [], []

    def line(pts, w):
        for q0, q1, w0 in zip(pts[:-1], pts[1:], w):
            for y in (-1, 1):
                yy = y * max(0.0, Y_OUT - w0)
                a.append((q0[0], yy, q0[1])); b.append((q1[0], yy, q1[1])); r.append(w0)
    line(np.array([[0, 0], A * .5, A]), [38, 42])
    for pts, w in arm_line(p) if shape is None else shape:
        line(to(pts), w)
    nf = np.array([tib[1], -tib[0]])
    line(blade(p, i, nf), [24] * 8)
    return np.array(a), np.array(b), np.array(r)


def blade(p, i, nf=None, pk=[None]):
    tib = p["tib"][i]
    nf = np.array([tib[1], -tib[0]]) if nf is None else nf
    if pk[0] is None:
        pk[0] = s4.Pack(2)
    sh, _ = pk[0].shape(float(p["x"][i]))
    h = len(sh) // 2
    mid = (sh[:h] + sh[::-1][:h]) / 2
    return np.array([p["A"][i] + w[0] * tib + w[1] * nf for w in mid[np.linspace(0, h - 1, 9).astype(int)]])


def gap(p, i, arms=False, shape=None):
    """(jeu pilote / mécanisme, lequel)"""
    a0, a1, ra = rider_caps(rider(p, i), arms)
    b0, b1, rb = caps(p, i, shape)
    g = s.cap_dist(a0, a1, b0, b1) - ra[:, None] - rb[None]
    return float(g.min()), np.unravel_index(int(g.argmin()), g.shape)


REACH = 135.0                                        # [H] encombrement maxi d'une came, de son axe au câble (mm)


def cam_reach(p, n, a):
    """Distance de l'axe au point où le câble quitte la came : hypot(r, dr/dangle)."""
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.nan_to_num(np.hypot(p[n], np.gradient(p[n], p[a])), nan=999.0, posinf=999.0)


LIM = {"ra": (4, 30), "rk": (28, 140), "rf": (3, 110)}


# roue du DirtWing (modèle léger) : rayon 345, axe à 189 mm sous le pont en croisière, 285 mm au-dessus planche au sol
WHEEL_X, WHEEL_R = -520.0, 345.0 + 20.0              # [H] pied de mât à 520 mm devant l'axe de roue ; 20 mm de garde-roue
WHEEL_PIVOT = (WHEEL_X - 551.2, s.DECK + 48.0)       # axe du bras oscillant (longueur 600), derrière la roue
SWING_A = math.asin(237.0 / 600.0)                   # bras 23,3 deg sous l'horizontale en croisière, autant au-dessus planche au sol


def axle(u):
    """Axe de roue pour la fraction u de la course (0 croisière, 1 planche au sol) : arc de cercle du bras oscillant."""
    w = SWING_A * (2 * u - 1)
    return np.array([WHEEL_PIVOT[0] + 600 * math.cos(w), WHEEL_PIVOT[1] + 600 * math.sin(w)])


def wheel_gap(p, i, u):
    """Jeu entre la roue montée de la fraction u (0 croisière, 1 planche au sol) et le métatarse ou les lames."""
    A, o = p["A"][i], axle(u)
    w = np.linspace(0, 1, 15)[:, None]
    m = A * w + 30 * np.sin(math.pi * w) * np.array([math.cos(p["lam"][i]), math.sin(p["lam"][i])])
    return min(float(np.linalg.norm(m - o, axis=1).min()) - 42, float(np.linalg.norm(blade(p, i) - o, axis=1).min()) - 24) - WHEEL_R


def eccentric(p):
    """Poulie RONDE et excentrée au plus près du levier voulu : ((rayon, ex, ey), leviers). Levier = r + e.cos(alp - phi)."""
    a = p["alp"]
    m = np.column_stack([np.ones_like(a), np.cos(a), np.sin(a)])
    u, *_ = np.linalg.lstsq(np.vstack([m, .003 * len(a) * np.eye(3)]), np.concatenate([p["ra"], [.003 * len(a) * R_ANK, 0, 0]]), rcond=None)
    return u, m @ u


R_ANK = 14.0                                         # [H] rayon visé de la poulie de cheville (mm)


def penalties(p, near=True):
    lo, hi = (lambda a, m: float(np.maximum(0, m - a).max()) / 10), (lambda a, m: float(np.maximum(0, a - m).max()) / 10)
    q = {}
    for n, (u, w) in LIM.items():
        q[n + " mini"], q[n + " maxi"] = lo(p[n], u), hi(p[n], w)
    q["course des lames"] = hi(p["x"], XM) + lo(p["x"], 25)
    q["genou se ferme"], q["cheville se ferme"] = lo(np.diff(p["kap"]) * 200, .2) * 5, lo(np.diff(p["alp"]) * 200, .05) * 5
    for n, a in (("rk", "kap"), ("rf", "th")):
        q["came " + n] = hi(cam_reach(p, n, a), REACH) / 2
    q["cheville ronde"] = float(np.abs(p["ra"] - eccentric(p)[1]).max()) / 2
    q["filin sur la gorge"] = lo(p["ang"] - p["ang"][p["ic"]], -9) + hi(p["ang"] - p["ang"][p["ic"]], 15)
    q["cable"] = hi(p["S"] / 100, 75)
    q["lames au-dessus du pont"] = lo(blade(p, len(p["hip"]) - 1)[:, 1], s.DECK + 60)
    q["roue montee, siege en croisiere"] = max(0.0, 10 - wheel_gap(p, p["ic"], 1.0)) / 15
    q["roue a mi-course, siege au fond"] = max(0.0, 10 - wheel_gap(p, -1, .5)) / 15
    if near:
        n = len(p["hip"])
        g = [gap(p, int(i))[0] for i in np.linspace(0, n - 1, 5)]
        q["jeu pilote"] = sum(max(0.0, 22 - w) for w in g) / 25
        e = [hands(p, int(i)) for i in (0, p["ic"], n // 2, n - 1)]
        q["mains"] = sum(max(0.0, max(w[0]) - .93) + max(0.0, .35 - min(w[0])) for w in e) * 8
        q["tete sous la toile"] = max(0.0, 60 - min(w[1] for w in e)) / 40
        q["jambes"] = max(0.0, max(rider(p, p["ic"])["leg" + w] for w in "fb") - .985) * 40
    return q


class Leg:
    """Patte à trois articulations et câble unique : énergie en fonction de q = (genou, cheville, bascule du pied), en rad.
    Les cames sont celles de la descente p ; le filin a une longueur fixe et s'enroule sur l'arc du bras."""

    def __init__(self, p, pk, wing=WING):
        from scipy.interpolate import CubicSpline
        self.p, self.pk, self.wing, self.pay = p, pk, wing, 0.0
        self.q = np.column_stack([p["kap"], p["alp"], p["th"]])
        self.f = []
        for a, r in zip(self.q.T, (p["rk"], p["ra"], p["rf"])):
            o = np.argsort(a)
            cs = CubicSpline(a[o], r[o])
            self.f.append((cs, cs.antiderivative(), a[o][0], a[o][-1]))
        self.cos = np.cos(np.arcsin((p["rk"] + p["ra"]) / p["b"]))
        self.lam0, self.fa0 = p["lam"][0] - p["th"][0], p["fa"][p["ic"]]

    def wrap(self, j, t):
        """Câble avalé par l'articulation j ; tangente au-delà du profil connu."""
        cs, i, lo, hi = self.f[j]
        e = min(max(t, lo), hi)
        return float(i(e) + cs(e) * (t - e) + cs(e, 1) * (t - e) ** 2 / 2)

    def lever(self, j, t):
        """Bras de levier du câble (mm), prolongé en droite au-delà du profil, comme dans wrap."""
        cs, _, lo, hi = self.f[j]
        e = min(max(t, lo), hi)
        return float(cs(e) + cs(e, 1) * (t - e))

    def x(self, q, i):
        """Course des lames près de la position i ; pay = câble tiré par le module ou le lacet (mm)."""
        return float(self.p["x"][i]) + (sum(self.wrap(j, q[j]) - self.wrap(j, self.q[i, j]) for j in range(3)) + self.pay) / self.cos[i]

    def points(self, q, i):
        p, lam = self.p, self.lam0 + q[2]
        ta = q[1] - lam
        fa = ta - q[0]
        A = p["v"]["c"] * np.array([-math.sin(lam), math.cos(lam)])
        K = A + (REST - self.x(q, i)) * np.array([math.sin(ta), math.cos(ta)])
        fem = np.array([math.sin(fa), math.cos(fa)])
        to = lambda f: K + f[0] * np.array([fem[1], -fem[0]]) + f[1] * fem
        return A, K, to(p["cf"]), to(p["jf"]), fa

    def strand(self, q, i, hook):
        """Longueur de filin du crochet à une marque fixe de l'arc (mm)."""
        C, fa = (self.points(q, i)[w] for w in (2, 4))
        d = C - hook
        l = math.sqrt(max(float(d @ d) - R_ARC ** 2, 1.0))
        return l - R_ARC * (math.atan2(*d) - math.atan2(R_ARC, l) - fa - math.radians(self.p["v"]["als"]) + self.fa0)

    def energy(self, q, i, T=0.0, hook=None):
        """N.m ; T > 0 : filin tendu par une charge T (poids) dont le crochet est tenu en place."""
        e = self.pk.n * float(self.pk.u(self.x(q, i))) - W * float(self.points(q, i)[3] @ self.wing) / 1e3
        return e + T * W * self.strand(q, i, self.p["hook"][i] if hook is None else hook) / 1e3

    def stiffness(self, i):
        """(raideurs propres N.m/rad crochet tenu, résidu d'équilibre N.m) : la patte seule, le pilote ne bougeant pas."""
        q0, T, h = self.q[i], float(self.p["T"][i]), 2e-3
        f, ln, I = (lambda q: self.energy(q, i, T)), (lambda q: self.strand(q, i, self.p["hook"][i])), np.eye(3) * h
        g, n = (np.array([(w(q0 + e / 20) - w(q0 - e / 20)) / h * 10 for e in I]) for w in (f, ln))
        H = np.array([[(f(q0 + a + b) - f(q0 + a - b) - f(q0 - a + b) + f(q0 - a - b)) / 4 / h / h for a in I] for b in I])
        Q = np.linalg.svd(n[None])[2][1:].T
        return np.linalg.eigvalsh(Q.T @ H @ Q), float(abs(g).max())


# Géométrie retenue le 26 décembre, bras haut raccourci de 53 cm (attache descendue le long de la poussée) ; départ de la recherche
SEED = (415.39007, 34.66356, -345.7367, 11.67002, 21.64769, 101.19004, 0.85523, 1.19637, 0.80341, 4.33195, 12.76354, 4.38377, 563.25421, -153.17005)


def round_ankle(p, pk):
    """Le profil calculé à la cheville est creux : aucun câble ne s'y pose. On met une poulie ronde excentrée et on laisse la patte
    trouver son équilibre, crochet sur la même descente. Rend une descente complète, cohérente avec la poulie."""
    from scipy.interpolate import CubicSpline
    from scipy.optimize import minimize
    g, ic, n = Leg(p, pk), p["ic"], len(p["hip"])
    lo, hi = g.f[1][2:]
    fit = eccentric(p)[0]
    al = np.linspace(lo - .3, hi + .3, 81)
    cs = CubicSpline(al, fit[0] + fit[1] * np.cos(al) + fit[2] * np.sin(al))
    g.f[1] = (cs, cs.antiderivative(), lo, hi)
    out, l0 = {w: np.zeros_like(p[w]) for w in ("x", "b", "A", "K", "C", "J", "tan", "fem", "fa", "tib", "lam", "th", "T", "S", "P", "kap", "alp", "free", "ang", "rk", "ra", "rf")}, None
    l0 = g.strand(g.q[ic], ic, p["hook"][ic])
    q = g.q[ic]
    for rng in (range(ic, n), range(ic - 1, -1, -1)):
        q = g.q[ic] if rng.start == ic else q0
        for i in rng:
            f, ln = (lambda v: g.energy(v, ic) / 100), (lambda v: (g.strand(v, ic, p["hook"][i]) - l0) / 100)
            m = minimize(f, q, method="SLSQP", constraints={"type": "eq", "fun": ln}, options={"maxiter": 300, "ftol": 1e-12})
            q, h = m.x, 1e-4
            if i == ic:
                q0 = q
            df, dl = (np.array([(w(q + e) - w(q - e)) / 2 / h for e in np.eye(3) * h]) for w in (f, ln))
            A, K, C, J, fa = g.points(q, ic)
            d = C - p["hook"][i]
            l = math.sqrt(float(d @ d) - R_ARC ** 2)
            a = math.atan2(*d) - math.atan2(R_ARC, l)
            e, x = np.array([math.sin(a), math.cos(a)]), g.x(q, ic)
            T = -float(df @ dl / (dl @ dl)) * 1e3 / W
            tib = (K - A) / np.linalg.norm(K - A)
            P = pk.n * float(pk.p(x))
            rk, r, rf = (g.lever(j, q[j]) for j in (0, 1, 2))
            S = (P + float((-T * e + g.wing) @ tib) * W) / math.cos(math.asin((rk + r) / (REST - x)))
            for w, v in (("x", x), ("b", REST - x), ("A", A), ("K", K), ("C", C), ("J", J), ("tan", p["hook"][i] + l * e), ("fem", [math.sin(fa), math.cos(fa)]), ("fa", fa), ("tib", tib),
                         ("lam", g.lam0 + q[2]), ("th", q[2]), ("T", T), ("S", S), ("P", P), ("kap", q[0]), ("alp", q[1]), ("free", l), ("ang", math.degrees(a - fa)), ("rk", rk), ("ra", r), ("rf", rf)):
                out[w][i] = v
    k = p["k"]
    s_ = np.array([math.sin(math.radians(p["v"]["als"])), math.cos(math.radians(p["v"]["als"]))])
    w1 = np.concatenate(([0], np.cumsum((out["T"][1:] + out["T"][:-1]) / 2 * -(np.diff(p["hook"], axis=0) @ s_))))
    res = {**p, **out, "w1": w1, "pulley": fit}
    for w, o, sg in (("Mk", "rk", 1), ("Ma", "ra", 1), ("Mf", "rf", 1)):
        res[w] = res[o] * res["S"] / 1e3
    return res


STOPS = (math.radians(-10), math.radians(15))         # butées de bascule du pied (réponse de Steven)


def settle(g, i, dx=0.0, dz=0.0, pay=0.0, wing=None):
    """Équilibre quand le crochet est déplacé de (dx, dz) depuis la position i et tenu là, ou quand pay mm de câble sont tirés.
    Rend (q, T en poids, S en N, course des lames, bascule en deg, en butée ?)."""
    from scipy.optimize import minimize
    old, g.pay, g.wing = (g.pay, g.wing), pay, g.wing if wing is None else np.asarray(wing, float)
    hook, l0 = g.p["hook"][i] + [dx, dz], g.strand(g.q[i], i, g.p["hook"][i])
    if pay:                                                              # la longueur du filin ne dépend pas du câble tiré
        g.pay = 0.0
        l0 = g.strand(g.q[i], i, g.p["hook"][i])
        g.pay = pay
    f, ln = (lambda q: g.energy(q, i) / 100), (lambda q: (g.strand(q, i, hook) - l0) / 100)
    lim = [(None, None), (None, None), STOPS]
    r = minimize(f, g.q[i], method="SLSQP", bounds=lim, constraints={"type": "eq", "fun": ln}, options={"maxiter": 300, "ftol": 1e-10})
    q, h = r.x, 1e-4
    df, dl = (np.array([(w(q + e) - w(q - e)) / 2 / h for e in np.eye(3) * h]) for w in (f, ln))
    T = -float(df[:2] @ dl[:2] / (dl[:2] @ dl[:2])) * 1e3 / W          # multiplicateur, sur les deux articulations sans butée
    x = g.x(q, i)
    rk, ra = (g.lever(j, q[j]) for j in (0, 1))
    A, K = g.points(q, i)[:2]
    J = g.points(q, i)[3]
    C = g.points(q, i)[2]
    d = C - hook
    l = math.sqrt(float(d @ d) - R_ARC ** 2)
    a = math.atan2(*d) - math.atan2(R_ARC, l)
    F = -T * np.array([math.sin(a), math.cos(a)]) + g.wing
    tib = (K - A) / np.linalg.norm(K - A)
    Sx = (g.pk.n * float(g.pk.p(x)) + float(F @ tib) * W) / g.cos[i]
    g.pay, g.wing = old
    th = math.degrees(q[2])
    return {"q": q, "T": T, "S": Sx, "x": x, "th": th, "a": a, "stop": th < -9.99 or th > 14.99, "ok": bool(r.success), "push": T * W * math.sin(a), "J": J}


FIRM = 100.0                                         # [H] raideur propre mini de la patte, crochet tenu (N.m/rad)


BOUNDS = [(250, 620), (-10, 75), (-460, -120), (3, 24), (0, 350), (50, 110), (.7, .95), (1.15, 2.4), (.5, .85), (-10, 28), (4, 15), (0, 35), (0, 760), (-250, 250)]


def cost(v, pk):
    p = path(v, pk, 31)
    if p is None:
        return 1e4
    q = sum(penalties(p, False).values())
    if q > 6:
        return 300 * (q + 9)
    q = sum(penalties(p).values())
    if q > 1.5:
        return 300 * (q + 4)
    g = Leg(p, pk)
    m = min(g.stiffness(i)[0][0] for i in (2, len(p["hip"]) // 2, len(p["hip"]) - 3))
    return 300 * (q + max(0.0, FIRM - m) / 100) - drop(p)


def show(p):
    print("v =", [round(float(w), 2) for w in p["v"].values()])
    print({k: round(q, 2) for k, q in penalties(p).items() if q > .01}, "chute", round(drop(p)))
    for j in np.linspace(0, len(p["hip"]) - 1, 7).astype(int):
        g, w = gap(p, j)
        print("hanches {:.0f} | lames {:.0f} mm | leviers genou {:.0f} cheville {:.0f} pied {:.0f} | S {:.0f} N | T {:.2f} | bascule {:+.0f} | genou {:.0f} cheville {:.0f} bras {:.0f} | A {} K {} crochet {} | jeu {:.0f} {} | jambes {:.2f} {:.2f}".format(
            p["hip"][j], *(p[n][j] for n in ("x", "rk", "ra", "rf", "S", "T")), *np.degrees([p["th"][j], p["kap"][j], p["alp"][j], p["fa"][j]]), p["A"][j].round(), p["K"][j].round(), p["hook"][j].round(),
            g, tuple(int(e) for e in w), rider(p, j)["legf"], rider(p, j)["legb"]))


if __name__ == "__main__":
    import sys
    import time
    from scipy.optimize import differential_evolution
    pk = s4.Pack(2)
    sd, it = (int(w) for w in (sys.argv[1:3] + ["1", "60"][len(sys.argv) - 1:]))
    SPREAD = .03 if sd % 2 else .06
    lo, hi = np.array(BOUNDS, float).T                                   # population serrée autour du départ, arrêt au bout de 55 s
    pop = np.clip(np.array(SEED) + np.random.default_rng(sd).normal(0, SPREAD, (48, len(lo))) * (hi - lo), lo, hi)
    pop[0], t0 = SEED, time.time()
    o = differential_evolution(cost, BOUNDS, args=(pk,), seed=sd, maxiter=it, init=pop, tol=1e-8, polish=False, mutation=(.4, .9), callback=lambda *_: time.time() - t0 > 55)
    p = path(o.x, pk, 31)
    print(o.fun, o.nit)
    if p:
        show(p)
        g = Leg(p, pk)
        print("mains", [[round(w, 2) for w in hands(p, i)[0]] + [round(hands(p, i)[1])] for i in (0, p["ic"], 15, 30)])
        print("came", {n: cam_reach(p, n, a).max().round() for n, a in (("rk", "kap"), ("ra", "alp"), ("rf", "th"))})
        print("raideur propre", [g.stiffness(i)[0].round().tolist() for i in range(2, 30, 4)])
