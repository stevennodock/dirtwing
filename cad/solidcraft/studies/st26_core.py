# DirtWing — étude st26, noyau : pilote assis dans un harnais, suspendu à un LEVIER porté par le fémur de st25.
# Python pur. Repère : X avant, Y gauche, Z haut, origine = pivot de pointe B ; pont à Z = -276. Unités : mm, N.
# Équilibre : le pivot B ne tient aucun moment. Sans aile, la ligne du brin doit donc passer par B : P, crochet et B alignés.
# Avec l'aile accrochée au même point P que le brin, elle tire vers le haut (LIFT) et vers l'avant (PULL, photos
# model/kitewing) : la patte ne reçoit que la résultante, dirigée vers B, et le pilote peut pendre en arrière du mécanisme.
# Brin vertical impossible : le crochet est devant le ventre, le centre de gravité reste 5 à 14 cm derrière lui, le pilote
# bascule en arrière. Le brin est donc incliné de alpha vers l'AVANT (P en avant de B) et les pieds, devant, poussent.
# alpha se déduit de la part du poids portée par le brin. [H] = hypothèse de Claude.
import math

import numpy as np

import st25_tibia_arc as t

MASS, STATURE, DECK = 95.0, 1960.0, -276.0
W = MASS * 9.81
Z = {q: f * STATURE for q, f in (("shank", .246), ("thigh", .245), ("ankle", .039), ("trunk", .288), ("head", .182), ("arm", .186), ("forearm", .20))}
HOOK = (170.0, 90.0)         # [H] crochet du harnais, devant et au-dessus de l'axe des hanches, dans le repère du tronc
FEET_Y = 260.0               # [H] pieds de part et d'autre du mécanisme ; à 230 le bassin touche dès qu'il descend
LIFT = 0.40                  # [H] part du poids portée par l'aile en croisière
PULL = 0.20                   # [H] traction de l'aile vers l'avant, en part du poids ; variable de l'optimisation
# masses des segments en fraction du corps et place de leur centre (tables anthropométriques usuelles, arrondies)
FRAC = {"trunk": .497, "head": .081, "arm": .028, "fore": .022, "thigh": .100, "shank": .0465, "foot": .0145}


def cap_dist(a0, a1, b0, b1):
    """Distances entre segments (N x 3) contre (M x 3), par échantillonnage du premier et projection sur le second."""
    s = np.linspace(0, 1, 13)[:, None, None]
    p = (a0[None] * (1 - s) + a1[None] * s)[:, :, None, :]
    d = b1 - b0
    u = np.clip(((p - b0) * d).sum(-1) / np.maximum((d * d).sum(-1), 1e-9), 0, 1)
    return np.linalg.norm(p - (b0 + u[..., None] * d), axis=-1).min(0)


class Rig:
    """Patte st25 et levier rigide sur le fémur : P = T + (f avant, u haut), donné patte droite en croisière."""

    def __init__(self, g, f, u, mirror=1):
        self.g, self.mirror, self.loop = g, mirror, None
        ref = self._chain(self.ic(2 * t.H / 3))
        up, fw = ref["fem"], np.array([ref["fem"][1], -ref["fem"][0]])
        v = np.array([f * mirror, u])                          # dans le repère de la patte (avant = côté genou)
        self.lev = (float(v @ up), float(v @ fw))
        be, g1 = g.beta, np.arctan2(g.b * np.sin(g.beta), g.D + g.b * np.cos(g.beta))
        up, tt = np.array([-np.sin(g1), np.cos(g1)]), np.array([np.sin(be - g1), np.cos(be - g1)])
        a = 1e3 * g.c * up
        kn = a + 1e3 * g.b * tt
        pp = kn + 1e3 * g.a * up + self.lev[0] * up + self.lev[1] * np.array([up[1], -up[0]])
        self.hp = np.hypot(*pp)
        with np.errstate(divide="ignore", invalid="ignore"):
            self.F = -np.gradient(g.E, be) / np.gradient(self.hp / 1e3, be)      # effort en P qui équilibre les lames
        arm = lambda q: (q[0] * pp[1] - q[1] * pp[0]) / self.hp / 1e3            # distance à la ligne d'effort (m), + vers le genou
        self.M_k, self.M_a = self.F * arm(kn), -self.F * arm(a)
        self.S_k, self.S_a = self.M_k / g.r, self.M_a / g.r    # tension des câbles : doit rester positive, un câble ne pousse pas

    @staticmethod
    def _loop(uv):
        return t.cam_loop(uv, step=max(1, len(uv) // 10))

    def ic(self, h):
        return int(np.argmin(abs(self.g.h - h)))

    def _chain(self, i):
        g = self.g
        be, b = g.beta[i], g.b[i]
        g1 = math.atan2(b * math.sin(be), g.D + b * math.cos(be))
        up, tt = np.array([-math.sin(g1), math.cos(g1)]), np.array([math.sin(be - g1), math.cos(be - g1)])
        a = 1e3 * g.c * up
        k = a + 1e3 * b * tt
        top = k + 1e3 * g.a * up
        q = {"A": a, "K": k, "T": top, "fem": up, "tib": tt}
        if hasattr(self, "lev"):
            q["P"] = top + self.lev[0] * up + self.lev[1] * np.array([up[1], -up[0]])
        return q

    def pose(self, i, alpha=0.0):
        """Points (x, z) une fois P sur la ligne de charge, inclinée de alpha (rad) vers l'avant depuis B."""
        q = self._chain(i)
        ph = math.atan2(q["P"][0], q["P"][1])                  # bascule à défaire
        c, s = math.cos(ph), math.sin(ph)
        ca, sa = math.cos(alpha), math.sin(alpha)

        def rot(v):
            x, z = (v[0] * c - v[1] * s) * self.mirror, v[0] * s + v[1] * c
            return np.array([x * ca + z * sa, -x * sa + z * ca])
        out = {k: rot(v) for k, v in q.items()}
        out["tilt"] = math.degrees(alpha) - math.degrees(ph) * self.mirror
        nf = rot(np.array([q["tib"][1], -q["tib"][0]]))
        sh, _ = self.g.pack.shape(float(self.g.x[i]))
        mid = (sh[: len(sh) // 2] + sh[::-1][: len(sh) // 2]) / 2
        out["blade"] = np.array([out["A"] + w[0] * out["tib"] + w[1] * nf for w in mid[::2]])
        out["nf"] = nf
        if self.loop is None:                                  # contour de came, constant dans le repère du métatarse
            self.loop = self._loop(t.pose(self.g, float(self.g.h[i]))["uv"])
        up = out["A"] / np.linalg.norm(out["A"])
        lp = self.loop @ np.array([-up, [up[1], -up[0]]])
        out["cams"] = [out["A"] + lp, out["K"] - lp]
        return out

    def capsules(self, q):
        a, b, r = [], [], []

        def seg(p0, p1, y0, y1, rad):
            a.append((p0[0], y0, p0[1])); b.append((p1[0], y1, p1[1])); r.append(rad)
        o = np.zeros(2)
        for y in (-84.0, 84.0):
            seg(o, q["A"], y, y, 13); seg(q["K"], q["T"], y, y, 13)
            seg(q["T"], q["joint"] if "joint" in q else q["P"], y, y * .2, 13)
        for y in (-44.0, 44.0):
            seg(q["A"], q["K"], y, y, 11)
            for m0, m1 in zip(q["blade"][:-1], q["blade"][1:]):
                seg(m0, m1, y, y, 24)
        arc = q.get("arc", [])
        for m0, m1 in zip(arc[:-1], arc[1:]):
            seg(m0, m1, 0, 0, 15)
        for ring in q["cams"]:                                 # cames : contour réel, dos évidé
            for m0, m1 in zip(ring, np.roll(ring, -1, axis=0)):
                seg(m0, m1, 0, 0, 5)
        return np.array(a), np.array(b), np.array(r)


def knee(hip, ank, out):
    d = ank - hip
    ln = min(np.linalg.norm(d), Z["thigh"] + Z["shank"] - 1)
    ax = d / np.linalg.norm(d)
    a = (Z["thigh"] ** 2 - Z["shank"] ** 2 + ln ** 2) / (2 * ln)
    side = out - ax * float(out @ ax)
    return hip + a * ax + math.sqrt(max(Z["thigh"] ** 2 - a * a, 0)) * side / np.linalg.norm(side)


def pilot(hook, rec, xf, spread=1.0):
    """Pilote face à l'avant : tronc incliné de rec (rad) vers l'arrière, pieds à xf. Rend points et centre de gravité."""
    up, fw = np.array([-math.sin(rec), 0, math.cos(rec)]), np.array([math.cos(rec), 0, math.sin(rec)])
    hip = np.array([hook[0], 0, hook[1]]) - HOOK[0] * fw - HOOK[1] * up
    p = {"hip": hip, "chest": hip + Z["trunk"] * up}
    p["head"] = p["chest"] + (Z["head"] - 110) * (up * .9 + np.array([0, 0, .1]))
    cg, m = FRAC["trunk"] * (p["hip"] + p["chest"]) / 2 + FRAC["head"] * p["head"], FRAC["trunk"] + FRAC["head"]
    for s, y in (("l", 1.0), ("r", -1.0)):
        ey = np.array([0, y, 0])
        p["hip" + s] = hip + 85 * ey
        ank = np.array([xf, y * FEET_Y, DECK + Z["ankle"]])
        d = ank - p["hip" + s]
        if np.linalg.norm(d) > Z["thigh"] + Z["shank"] - 2:    # jambe tendue : le pied quitte le pont
            ank = p["hip" + s] + d / np.linalg.norm(d) * (Z["thigh"] + Z["shank"] - 2)
        p["ank" + s] = ank
        p["kn" + s] = knee(p["hip" + s], ank, np.array([1.0, y * spread, 0.35]))
        p["sh" + s] = p["chest"] + 180 * ey
        # photos model/kitewing : bras vers l'AVANT, main gauche à hauteur de tête, main droite à la poitrine
        w, u = (np.array([.75, .30, .55]), np.array([.80, -.15, .60])) if y > 0 else (np.array([.70, -.30, -.25]), np.array([.95, .15, .25]))
        p["el" + s] = p["sh" + s] + Z["arm"] * w / np.linalg.norm(w)
        p["ha" + s] = p["el" + s] + Z["forearm"] * u / np.linalg.norm(u)
        for f, c in ((FRAC["thigh"], p["hip" + s] * .567 + p["kn" + s] * .433), (FRAC["shank"], p["kn" + s] * .567 + ank * .433), (FRAC["foot"], ank),
                     (FRAC["arm"], (p["sh" + s] + p["el" + s]) / 2), (FRAC["fore"], (p["el" + s] + p["ha" + s]) / 2)):
            cg, m = cg + f * c, m + f
    return p, cg / m


def strand(alpha, hook, cg, xf):
    """Tension du brin (en poids) et réaction des pieds (Rx, Rz) ; pieds à xf sur le pont."""
    e = np.array([math.sin(alpha), math.cos(alpha)])
    arm = (hook[0] - xf) * e[1] - (hook[1] - DECK) * e[0]
    s = (cg[0] - xf) / arm
    return s, -s * e[0], 1 - s * e[1]


def pilot_caps(p):
    a, b, r = [], [], []
    ey = np.array([0, 1.0, 0])
    for u, v, rad in ((p["hip"] - 60 * ey, p["hip"] + 60 * ey, 100), (p["hip"] + 0.15 * (p["chest"] - p["hip"]), p["chest"], 130), (p["head"], p["head"] + ey, 110),
                      *((p[i + s], p[j + s], q) for s in "lr" for i, j, q in (("hip", "kn", 80), ("kn", "ank", 55), ("sh", "el", 45), ("el", "ha", 35)))):
        a.append(u); b.append(v); r.append(rad)
    return np.array(a), np.array(b), np.array(r)


def clearance(rig, q, p):
    a0, a1, ra = pilot_caps(p)
    b0, b1, rb = rig.capsules(q)
    d = cap_dist(a0, a1, b0, b1) - ra[:, None] - rb[None]
    return float(d.min()), np.unravel_index(int(d.argmin()), d.shape)


STAND, SQUAT = 1010.0, 380.0          # [H] hauteur des hanches au-dessus du pont : presque debout, accroupi
TAUT = 100.0                          # [H] tension mini des deux câbles (N)
GAP = 20.0                            # [H] jeu mini pilote / structure (mm)
STRAND, MARGIN = 1000.0, math.radians(4)   # [H] brin réel, du crochet au chariot, au-dessus de la tête (mm) ; marge du rail à chaque bout


class Design:
    """v = (levier f, u, hauteur des hanches en croisière, tronc deg, pieds x, part du poids au brin, came r0, r1, r3, r4, traction de l'aile)."""

    def __init__(self, pack, v, n=161, mirror=1):
        self.v = v
        f, u, self.hh, rec, self.xf, self.share = v[:6]
        self.rec, self.bad = math.radians(rec), {}
        self.g = g = t.Bow(pack, (v[6], v[7], 1.0, v[8], v[9], 19.7), n=n)
        self.rig = r = Rig(g, f, u, mirror)
        if np.any(np.diff(r.hp) > -1e-3):
            self.bad["course"] = 5.0
            return
        e = max(3, n // 40)
        self.fw = fw = r.F / W
        self.bad["effort croissant"] = max(0.0, float(-np.diff(fw)[e:-e].min()) * n / 3)
        self.bad["effort 3 poids"] = max(0.0, float(fw[e:-e].max()) - 3)
        self.bad["cable mou"] = max(0.0, TAUT - float(np.minimum(r.S_a, r.S_k)[e:-e].min())) / 1500
        self.bad["came"] = max(0.0, t.RHO_MIN - g.rho.min()) * 20 + max(0.0, g.reach.max() - t.REACH) * 20 + max(0.0, 0.025 - g.r.min()) * 20
        self.pull = v[10] if len(v) > 10 else PULL
        self.bad["ne tient pas sans aile"] = max(0.0, self.share + 0.1 - float(fw[-e]))
        zh, sh = self.hh + DECK + HOOK[1], self.share

        def solve(a):
            """a : pente du brin. Rend (moment du pilote autour de ses pieds, indice, pente de la patte, crochet)."""
            fx, fz = sh * math.sin(a) - self.pull, sh * math.cos(a) - LIFT
            f, al = math.hypot(fx, fz), math.atan2(fx, fz)
            i = int(np.argmin(abs(fw - f)))
            pz = r.hp[i] * np.array([math.sin(al), math.cos(al)])
            hk = (float(pz[0] - math.tan(a) * (pz[1] - zh)), zh)
            cg = pilot(hk, self.rec, self.xf)[1]
            ex, ez = math.sin(a), math.cos(a)
            m = sh * ((hk[0] - self.xf) * ez - (hk[1] - DECK) * ex) - (cg[0] - self.xf)
            return m / 1e3, i, al, hk, f, pz

        aa = np.radians(np.linspace(0, 40, 17))
        ee = np.array([solve(a)[0] for a in aa])
        j = np.where(np.sign(ee[:-1]) != np.sign(ee[1:]))[0]
        if not len(j):
            self.bad["pas d'equilibre"] = 2.0 + float(abs(ee).min())
            return
        lo, hi = aa[j[0]], aa[j[0] + 1]
        s0 = np.sign(ee[j[0]])
        for _ in range(12):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if np.sign(solve(mid)[0]) == s0 else (lo, mid)
        self.als = float(hi)                                               # pente du brin
        _, self.ie, self.al, hk, f, pz = solve(self.als)                   # al : pente de la patte (ligne B-P)
        self.load = f
        self.bad["croisiere hors course"] = 5 * abs(f - float(np.clip(f, fw[e], fw[-e])))
        self.L = float(math.hypot(pz[0] - hk[0], pz[1] - hk[1])) * (1 if pz[1] > zh else -1)
        self.bad["brin court"] = max(0.0, 250 - self.L) / 100
        self.arc = Arc(self)

    def hip(self, i):
        """Hauteur des hanches au-dessus du pont (mm)."""
        return self.hh - (self.rig.hp[self.ie] - self.rig.hp[i]) * math.cos(self.al)

    def index(self, hip):
        return int(np.argmin(abs(self.hip(np.arange(len(self.rig.hp))) - hip)))

    def at(self, i):
        q = self.rig.pose(i, self.al)
        q["arc"], q["trolley"] = self.arc.points(i, q)
        q["joint"] = min(q["arc"], key=lambda v: np.linalg.norm(v - q["T"]))   # le levier rejoint le rail par son bout proche
        h = tuple(q["P"] - self.L * np.array([math.sin(self.als), math.cos(self.als)]))
        p, cg = pilot(h, self.rec, self.xf)
        c, w = clearance(self.rig, q, p)
        return q, p, cg, h, c, w

    def leg(self, i):
        """Extension de la jambe pour garder le pied sur le pont à xf (1 = tendue ; au-delà, le pied décolle)."""
        q = self.rig.pose(i, self.al)
        h = q["P"] - self.L * np.array([math.sin(self.als), math.cos(self.als)])
        p, _ = pilot(tuple(h), self.rec, self.xf)
        return float(np.linalg.norm(np.array([self.xf, FEET_Y, DECK + Z["ankle"]]) - p["hipl"])) / (Z["thigh"] + Z["shank"])

    def no_wing(self, m=5):
        """L'aile lâche : brin et patte s'alignent, la patte s'enfonce jusqu'à porter seule. Rend [(indice, jeu)] jusqu'à l'accroupi,
        pente alignée ; None si le pilote, pieds en place, ne trouve pas d'équilibre."""
        j = int(np.argmin(abs(self.fw - self.share)))
        reach = float(self.rig.hp[j]) - self.L

        def err(a):
            e = (math.sin(a), math.cos(a))
            hk = (reach * e[0], reach * e[1])
            cg = pilot(hk, self.rec, self.xf)[1]
            return self.share * ((hk[0] - self.xf) * e[1] - (hk[1] - DECK) * e[0]) - (cg[0] - self.xf)
        aa = np.radians(np.linspace(-15, 25, 11))
        ee = np.array([err(a) for a in aa])
        z = np.where(np.sign(ee[:-1]) != np.sign(ee[1:]))[0]
        if not len(z):
            return None
        z = z[0]
        a = float(aa[z] + (aa[z + 1] - aa[z]) * ee[z] / (ee[z] - ee[z + 1]))
        keep, self.al, self.als = (self.al, self.als), a, a
        i1 = max(j + 1, min(len(self.rig.hp) - 4, self.index(SQUAT)))
        out = [(int(i), self.at(int(i))[4]) for i in np.linspace(j, i1, m)]
        self.al, self.als = keep
        self.al_free = a
        return out

    def scan(self, m=9):
        """Jeux de la position presque debout (ou de l'allongement) jusqu'à l'accroupi (ou au fond) : [(indice, jeu)]."""
        i0, i1 = max(2, self.index(STAND)), min(len(self.rig.hp) - 4, self.index(SQUAT))
        return [(int(i), self.at(int(i))[4]) for i in np.linspace(i0, max(i1, i0 + 1), m)]

    def absorbed(self, i, lift=LIFT):
        """Chute absorbée (mm) entre l'équilibre sous (part du brin - aile) et l'indice i."""
        f = math.hypot(self.share * math.sin(self.als) - self.pull * lift / LIFT, self.share * math.cos(self.als) - lift)
        j = int(np.argmin(abs(self.fw - f)))
        return j, (self.g.E[i] - self.g.E[j]) / (f * W) * 1e3 - (self.rig.hp[j] - self.rig.hp[i])


def cost(v, pack, mirror=1):
    d = Design(pack, v, mirror=mirror)
    pen = sum(d.bad.values())
    if not hasattr(d, "L"):
        return 3000 + 300 * pen
    sc = d.scan()
    miss = sum(min(1.5, max(0.0, GAP - c) / 40) for _, c in sc) / len(sc)  # part de la course du pilote sans jeu
    # d.no_wing() n'est PAS dans le coût : essai du 26-12, aucune solution ne garde le jeu quand l'aile lâche (voir st26_pilote_harnais)
    pen += max(0.0, d.leg(d.ie) - 0.975) * 10                              # croisière : pieds au pont, genoux à peine fléchis
    pen += max(0.0, 0.029 - d.g.rho.min()) * 20                            # marge : le calcul fin (481 points) voit 4 mm de moins
    return 1000 * pen + 1000 * miss - 0.5 * d.absorbed(sc[-1][0])[1]


# ---- LEVIER EN ARC (demande de Steven) : le brin pend d'un chariot qui roule dans un rail en arc, creux vers le HAUT.
# Sans frottement, le rail ne pousse que vers son centre : le brin travaille comme s'il était accroché à ce centre P,
# bien au-dessus de la structure réelle. Le chariot revient seul au point bas (centre en dessous = pendule inversé, instable).
# Toute la cinématique est donc celle d'une attache fixe en P ; le rail, de rayon rho, n'a qu'à être assez ouvert.
class Arc:
    def __init__(self, design):
        self.d = d = design
        self.rho = max(100.0, d.L - STRAND)
        i0, i1 = max(2, d.index(STAND)), min(len(d.rig.hp) - 4, d.index(SQUAT))
        ks = [self._rel(i) for i in range(i0, max(i1, i0 + 1) + 1, 4)] + [self._rel(i1)]
        self.lo, self.hi = min(ks) - MARGIN, max(ks) + MARGIN              # ouverture du rail, dans le repère du fémur

    def _rel(self, i):
        q = self.d.rig.pose(i, self.d.al)
        return self.d.als - math.atan2(*(q["T"] - q["K"]))

    def points(self, i, q, m=9):
        """Points (x, z) du rail, et chariot, pour la pose q d'indice i."""
        f = math.atan2(*(q["T"] - q["K"]))
        on = lambda w: q["P"] - self.rho * np.array([math.sin(f + w), math.cos(f + w)])
        return [on(w) for w in np.linspace(self.lo, self.hi, m)], on(self.d.als - f)
