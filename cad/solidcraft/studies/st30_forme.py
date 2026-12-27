"""DirtWing — étude st30, forme : plaques du bras en S, et poignées de l'aile passées derrière le bras. [H] = hypothèse."""
import copy
import math

import numpy as np

import st26_core as s
import st27_kitewing as kw
import st28_plaques as pq

OFF = 26.0                          # [H] ligne médiane des plaques, en avant du filin : les plaques encadrent le filin et la gorge
LOOP = (225.0, 100.0, 190.0, 33.0, -0.1)  # [H] anse (dessin de Steven du 26-12) : reprise sur le bras, en deçà du raccord ; poignées ; demi-largeur (mm)
SHAPE = (640.0, 250.0, 14.0, 70.0)   # [H] bras en S : poignées de la courbe (bas, haut, mm) ; raccord à l'arc (deg depuis le contact) ; obliquité du raccord (deg)


class SPair(pq.Pair):
    def __init__(self, d, thick=pq.THICK, bow=30.0, shape=SHAPE, full=True):
        self.d, self.t = d, thick
        self.lo, self.hi = max(2, d.index(s.STAND)), d.index(s.SQUAT)
        self.ix = np.linspace(self.lo, self.hi, 25).astype(int)
        self.q = [d.at(int(i)) for i in self.ix]
        q = self.q[0][0]
        self.fem = self.arm(q, *shape)
        tm = pq.Plate("B", "A", [(0, 0), (0, 10)], [5, 5])
        z = np.linspace(0, np.linalg.norm(q["A"]), 21)
        self.met = pq.Plate("B", "A", np.column_stack([bow * np.sin(math.pi * z / z[-1]), z]), np.interp(z / z[-1], [0, .5, 1], [36, 42, 42]), tm.to(q, q["cams"][0]))
        self.arcl = float(np.linalg.norm(np.diff(self.fem.line, axis=0), axis=1).sum())
        self.ends = []
        if full:
            self.place()

    def along(self, phi, off=OFF):
        """Points à `off` en avant du filin, repère du fémur."""
        a = self.d.ang0 + np.radians(np.atleast_1d(phi).astype(float))
        return self.d.C_f - (self.d.r_arc - off) * np.column_stack([np.cos(a), -np.sin(a)])

    def arm(self, q, h0, h1, phj, tau):
        """Du genou, courbe creuse côté pilote ; puis courbe inverse, posée sur l'arc du filin ; puis attache de l'aile."""
        a = self.d.ang0 + math.radians(phj)
        p3 = self.along(phj)[0]
        p1, p2 = np.array([0.0, h0]), p3 - h1 * np.array([math.sin(a - math.radians(tau)), math.cos(a - math.radians(tau))])
        u = np.linspace(0, 1, 61)[:, None]
        bez = 3 * (1 - u) ** 2 * u * p1 + 3 * (1 - u) * u ** 2 * p2 + u ** 3 * p3
        top = self.along(np.linspace(phj, self.d.phi[1], 8)[1:])
        line = np.vstack([bez, top, self.d.J_f])
        l = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))))
        line = np.column_stack([np.interp(np.linspace(0, l[-1], 61), l, line[:, j]) for j in (0, 1)])
        self.lj = float(l[60])                                             # abscisse du raccord bras / langue
        w = np.interp(np.linspace(0, 1, 61), [0, .1, .45, .8, 1], [62, 60, 54, 44, 32])
        pl = pq.Plate("K", "T", line, w, pq.Plate("K", "T", [(0, 0), (0, 10)], [5, 5]).to(q, q["cams"][1]))
        tongue = self.along(np.linspace(phj, self.d.phi[0], 24))           # langue : l'arc continue vers le bas, sous le raccord
        # anse : la langue se referme sur le bras porteur par une courbe sans angle
        lb, ha, hb, hw = LOOP[:4]
        ll = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))))
        end = np.array([np.interp(self.lj - lb, ll, line[:, j]) for j in (0, 1)])
        a0 = self.d.ang0 + math.radians(self.d.phi[0])
        b1, b2 = tongue[-1] - ha * np.array([math.sin(a0), math.cos(a0)]), end - hb * np.array([LOOP[4], 1.0])
        u = np.linspace(0, 1, 40)[:, None]
        loop = (1 - u) ** 3 * tongue[-1] + 3 * (1 - u) ** 2 * u * b1 + 3 * (1 - u) * u ** 2 * b2 + u ** 3 * end
        self.path2 = np.vstack([tongue, loop[1:]])
        self.w2 = np.concatenate([np.linspace(48, 40, 24), np.interp(np.linspace(0, 1, 39), [0, .4, 1], [40, hw, hw])])
        self.l2 = float(np.linalg.norm(np.diff(tongue, axis=0), axis=1).sum())
        pl.pad_zone = loop[4:30]
        pl.d = np.vstack([pl.d, pq.discs(self.path2, self.w2)])
        lo, hi = (pl.d[:, :2] - pl.d[:, 2:]).min(0) - 9, (pl.d[:, :2] + pl.d[:, 2:]).max(0) + 9
        pl.box = (lo[0], hi[0], lo[1], hi[1])
        cs = sorted(pq.contour(lambda p: pl.soft(p), pl.box), key=lambda c: -np.ptp(c[:, 1]))
        pl.out, self.window = cs[0], [c for c in cs[1:] if np.ptp(c[:, 1]) > 100]                                # fenêtre fermée par l'anse
        return pl

    want = (170, 330, 490, 650, 810, 970, 1110, 1250, 1380)

    def place(self):
        super().place()
        self.tongue = [self.along(v, 40.0)[0] for v in (-8.0, 1.5, 11.0)]      # entretoises de la langue, devant la gorge
        q = copy.copy(self.fem)                                            # même ajourage que le bras, le long de la langue puis de l'anse
        q.line, q.w, q.holes = self.path2, self.w2, []
        at = lambda v: self.d.r_arc * math.radians(SHAPE[2] - v)
        l = float(np.linalg.norm(np.diff(self.path2, axis=0), axis=1).sum())
        q.cut([at(11.0), at(1.5), at(-8.0), (at(-8.0) + l - 60) / 2, l - 50], [18, 18, 18, 10, 40], pq.RIM)
        self.cut2 = q.holes
        self.fem.holes += q.holes + self.window

    def held(self):
        """Matière mini (mm) autour des entretoises : distance de leur bord au vide le plus proche (négative = dans un évidement)."""
        out = []
        for c, r in [(x[1], pq.D_SP / 2) for x in self.fem.spacers] + [(v, 8.0) for v in self.tongue]:
            c = np.asarray(c)[None]
            for h in self.fem.holes:
                g = np.vstack([a + np.linspace(0, 1, 12)[:, None] * (b - a) for a, b in zip(h, np.roll(h, -1, 0))])
                dd = float(np.linalg.norm(g - c, axis=1).min())
                out.append((-dd if pq.inside(h, c)[0] else dd) - r)
            out.append(-float(pq.field(c, self.fem.d)[0]) - r)
        return min(out)

    def tongue_loads(self, t):
        """Langue en porte-à-faux : (contrainte dans le plan, contrainte latérale MPa, flèche latérale mm), réception à fond."""
        r, T = self.d.r_arc, self.d.c["T"][self.hi] * s.W
        a = math.radians(self.d.phi[0] - SHAPE[2])
        M = T * r * (1 - math.cos(a))                                      # filin entièrement enroulé sur la langue
        w = 48 + 30.0
        plan = M * 6 / (2 * t * w * w)
        bay = r * math.radians(11.0)
        lat = 6 * pq.SIDE / 2 * bay / 2 / (w * t * t)
        sag = 3 * pq.SIDE / 2 * bay ** 3 / (12 * pq.E_GF * w * t ** 3 / 12)
        return plan, lat, sag

    def inner(self, pl):
        out = super().inner(pl)
        if pl is self.fem:
            out.append((self.along(np.linspace(*self.d.phi, 40), 12.0), 18.0))        # gorge et filin
        return out

    def sections(self, pl, t):
        """Comme st28, avec les efforts réels au-dessus de chaque section : aile en J, filin posé sur l'arc."""
        n = len(pl.line)
        l = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(pl.line, axis=0), axis=1))))
        out = []
        for j in range(1, n - 1):
            c, e = pl.line[j], pl.line[j + 1] - pl.line[j - 1]
            nn = np.array([e[1], -e[0]]) / np.linalg.norm(e)
            u = np.linspace(-110, 110, 441)
            pt = c + u[:, None] * nn
            solid = pq.field(pt, pl.d) < 0
            for h in pl.holes:
                solid &= ~pq.inside(h, pt)
            if solid.sum() < 8:
                continue
            du = u[1] - u[0]
            A, y0 = 2 * t * du * solid.sum(), u[solid].mean()
            I, ym = 2 * t * du * ((u[solid] - y0) ** 2).sum(), abs(u[solid] - y0).max()
            m = sg = 0.0
            for i, (q, *_) in zip(self.ix, self.q):
                g = pl.back(q, c + y0 * nn)
                fw, fs = self.d.c["wing"] * s.W, self.d.c["T"][i] * s.W
                x = lambda p, f: (p[0] - g[0]) * f[1] - (p[1] - g[1]) * f[0]
                if pl is self.fem and l[j] > self.lj:                       # au-dessus du raccord : filin tendu le long de la gorge
                    M = abs(x(q["J"], fw)) + fs * (OFF + abs(y0))
                else:
                    M = abs(x(q["J"], fw) + x(q["trolley"], -fs * np.array([math.sin(self.d.als), math.cos(self.d.als)])))
                m, sg = max(m, M / 1e3), max(sg, M * ym / I + max(self.d.rig.F[i], fs) / A)
            out.append((l[j], m, sg))
        return np.array(out)


FRONT, TOPS = 40.0, (-220.0, -450.0)      # [H] poignées : bout avant des barres ; hauts des deux jambes sur la quille (mm, repère de l'aile)


class SWing(kw.Wing):
    """Aile de st27 attachée au bras en J ; barres raccourcies devant et jambes reprises sur la quille, pour passer DERRIÈRE le bras."""

    def __init__(self, d, q, roll=0.0, front=FRONT, tops=TOPS):
        ff = np.array([d.pull, s.LIFT]) / math.hypot(d.pull, s.LIFT)
        super().__init__(d, {**q, "trolley": q["J"] - kw.UP_J * ff}, roll)
        self.foot = self.J
        c = lambda x, y, z: self.J + x * self.a + y * self.l + z * self.n
        for x, y in (("g", 1), ("d", -1)):
            bar = lambda v, y=y: c(v, y * kw.Y_BAR, -kw.DOWN_BAR)
            self.half[x]["bar"] = (bar(-300), bar(front))
            self.half[x]["struts"] = [(bar(front - 20), c(tops[0], 0, kw.UP_SAIL)), (bar(-280), c(tops[1], 0, kw.UP_SAIL))]


def handles(w, p):
    """Barres, jambes de poignée et avant-bras : [(a, b, rayon)]."""
    out = []
    for h in w.half.values():
        out += [(*h["bar"], 14)] + [(*u, 12) for u in h["struts"]]
    return out + [(p["el" + x], p["ha" + x], 35) for x in "lr"] + [(p["sh" + x], p["el" + x], 45) for x in "lr"]


def wing_gap(q, segs, plate=None, strand=None):
    """Jeu entre poignées / bras du pilote et bras de la patte (plaque) ou filin."""
    best = 1e9
    for a, b, r in segs:
        v = np.asarray(a) + np.linspace(0, 1, 81)[:, None] * (np.asarray(b) - np.asarray(a))
        if plate is not None:
            f = np.maximum(pq.field(plate.to(q, v[:, [0, 2]]), plate.d) - pq.PAD_OUT, 0)
            dy = np.maximum(abs(v[:, 1]) - (pq.Y_IN + pq.PAD), 0)
            best = min(best, float(np.hypot(f, dy).min()) - r)
        if strand is not None:
            u0, u1 = (np.array([x[0], 0, x[1]]) for x in strand)
            t = np.clip((v - u0) @ (u1 - u0) / ((u1 - u0) @ (u1 - u0)), 0, 1)
            best = min(best, float(np.linalg.norm(u0 + t[:, None] * (u1 - u0) - v, axis=1).min()) - r - 4)
    return best
