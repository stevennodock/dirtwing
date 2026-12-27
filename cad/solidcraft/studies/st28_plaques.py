"""DirtWing — étude st28 : leviers de la patte en PLAQUES de fibre de verre, à la place des tubes bleus de st25/st26.

Demande de Steven (26 décembre 2026) : deux plaques parallèles évidées, en forme de cames longues, réunies par des
entretoises qui laissent passer les poulies ; plaques COURBES pour que le pilote fasse corps sans choc anguleux ;
épaisseur à évaluer. [H] = hypothèse de Claude.

Chaque plaque est décrite dans le repère de son levier (x vers l'avant, z le long du levier) : réunion de disques posés sur
une ligne médiane courbe, plus un lobe qui déborde la came. Le contour est la ligne de niveau de cette réunion.
Fémur et levier ne font qu'une pièce : un arc de cercle genou - ancien coude - rail, creux côté pilote.
"""
import math

import numpy as np

import st26_core as s

THICK = 8.0                        # épaisseur retenue (mm), voir table()
Y_IN = 72.0                        # face intérieure ; les lames vont jusqu'à 66,5
E_GF, RHO_GF = 22000.0, 1850.0     # [H] plaque verre / époxy tissée (type G10) : module MPa, masse volumique kg/m3
SIG_ADM = 80.0                     # [H] contrainte admise en fatigue avec perçages (rupture voisine de 300)
RIM_MET = 30.0                     # [H] idem au métatarse, sans entretoise intermédiaire
RIM, RIB = 20.0, 16.0              # [H] matière autour des évidements ; entre évidements (mm)
SIDE = 300.0                       # [H] poussée latérale du pilote en bout de levier (N)
TIP_R = 24.0                       # [H] rayon mini des becs de came côté corps (mm)
COVER = 5.0                        # [H] débord de la plaque autour de la came (mm)
PAD, PAD_OUT = 22.0, 8.0          # [H] bourrelet : largeur (y), saillie hors du chant (mm)
GAP = 8.0                          # [H] jeu mini, bourrelets compris (mm) : un contact doit rester doux, pas impossible
D_SP = 20.0                        # [H] entretoises


def discs(pts, w, step=4.0):
    pts, w = np.array(pts, float), np.array(w, float)
    l = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))))
    u = np.linspace(0, l[-1], max(2, int(l[-1] / step)))
    return np.column_stack([np.interp(u, l, pts[:, 0]), np.interp(u, l, pts[:, 1]), np.interp(u, l, w)])


def field(p, d):
    """Distance signée (mm, négative dedans) des points p à la réunion des disques d."""
    p = np.asarray(p, float)
    return (np.linalg.norm(p[..., None, :] - d[:, :2], axis=-1) - d[:, 2]).min(-1)


def simplify(p, tol=.35):
    """Douglas-Peucker sur un contour fermé."""
    def rec(a, b):
        v = p[b] - p[a]
        q = p[a + 1:b]
        if not len(q):
            return []
        e = abs(v[0] * (q[:, 1] - p[a][1]) - v[1] * (q[:, 0] - p[a][0])) / max(np.linalg.norm(v), 1e-9)
        j = int(e.argmax())
        return [] if e[j] < tol else rec(a, a + 1 + j) + [a + 1 + j] + rec(a + 1 + j, b)
    m = len(p) // 2
    return p[[0] + rec(0, m) + [m] + rec(m, len(p) - 1)]


def contour(fun, box, grid=3.0):
    import contourpy
    x, z = np.arange(box[0], box[1], grid), np.arange(box[2], box[3], grid)
    g = fun(np.stack(np.meshgrid(x, z), -1))
    ls = contourpy.contour_generator(x, z, g).lines(0.0)
    return [simplify(q) for q in ls if len(q) > 12]


class Plate:
    """Une plaque : ligne médiane, demi-largeurs, lobe de came ; org, tip : clés des points qui portent son repère."""

    def __init__(self, org, tip, line, w, cam=None):
        self.org, self.tip, self.line, self.w = org, tip, np.array(line, float), np.array(w, float)
        self.d = discs(line, w)
        self.cam = cam
        if cam is not None:                                                # lobe : la came gonflée, angles arrondis
            c = np.array(cam)
            o = self.line[int(np.argmin([np.linalg.norm(c.mean(0) - self.line[e]) for e in (0, -1)])) * -1]     # moyeu
            r = np.linalg.norm(c - o, axis=1)
            a = int(r.argmax())
            b = int(np.where(np.linalg.norm(c - c[a], axis=1) > .6 * np.linalg.norm(c - c[a], axis=1).max(), r, 0).argmax())
            add = [discs(np.vstack([c, c[:1]]), np.full(len(c) + 1, COVER), 8.0)]
            tips = [c[j] - (c[j] - o) / r[j] * (TIP_R - COVER) for j in (a, b)]
            add += [discs([o, v], [40, TIP_R]) for v in tips] + [discs([tips[0], c.mean(0), tips[1]], [TIP_R] * 3)]
            self.d = np.vstack([self.d] + add)
        lo, hi = (self.d[:, :2] - self.d[:, 2:]).min(0) - 9, (self.d[:, :2] + self.d[:, 2:]).max(0) + 9
        self.box = (lo[0], hi[0], lo[1], hi[1])
        self.out = max(contour(lambda p: self.soft(p), self.box), key=len)
        self.holes, self.spacers = [], []

    def soft(self, p, k=14.0):
        """Réunion adoucie : congé de l'ordre de k entre le lobe et le bras."""
        n = len(discs(self.line, self.w))
        a, b = field(p, self.d[:n]), field(p, self.d[n:]) if len(self.d) > n else 1e9
        h = np.clip(.5 + .5 * (b - a) / k, 0, 1)
        return b * (1 - h) + a * h - k * h * (1 - h)

    def frame(self, q):
        o = np.array(q[self.org], float) if self.org != "B" else np.zeros(2)
        u = np.array(q[self.tip], float) - o
        u /= np.linalg.norm(u)
        return o, np.array([[u[1], -u[0]], u])

    def to(self, q, v):
        o, r = self.frame(q)
        return (np.asarray(v, float) - o) @ r.T

    def back(self, q, v):
        o, r = self.frame(q)
        return np.asarray(v, float) @ r + o

    def edge(self):
        return self.edges()[0]

    def edges(self, least=30):
        """Ruban du bourrelet : la plus longue suite de contour tournée vers le pilote, de 6 mm dedans à PAD_OUT dehors."""
        o = self.out[:-1] if np.linalg.norm(self.out[0] - self.out[-1]) < 1e-6 else self.out
        l = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(np.vstack([o, o[:1]]), axis=0), axis=1))))
        u = np.arange(0, l[-1], 9.0)
        c = np.vstack([o, o[:1]])
        p = np.column_stack([np.interp(u, l, c[:, 0]), np.interp(u, l, c[:, 1])])
        e = 3.0
        g = np.column_stack([self.soft(p + [e, 0]) - self.soft(p - [e, 0]), self.soft(p + [0, e]) - self.soft(p - [0, e])])
        g /= np.linalg.norm(g, axis=1)[:, None]
        ok = (g[:, 0] < -.15) & ((self.org != "B") | (p[:, 1] > 30))           # métatarse : le bourrelet s'arrête avant les bras de la fourche
        if getattr(self, "pad_zone", None) is not None:                    # st30 : dessous de l'anse, tourné vers les cuisses
            ok |= (np.linalg.norm(p[:, None] - self.pad_zone[None], axis=-1).min(1) < 60) & (g[:, 1] < -.1)
        n = len(ok)
        for i in np.where(ok & ~np.roll(ok, -1))[0]:                       # petit creux entre bras et bec : le bourrelet continue
            j = next(j for j in range(1, n + 1) if ok[(i + j) % n])
            if j <= 9:
                ok[[(i + m) % n for m in range(1, j)]] = True
        k = int(np.argmin(ok))                                             # départ hors de la suite cherchée
        ok, p, g = np.roll(ok, -k), np.roll(p, -k, 0), np.roll(g, -k, 0)
        runs, a = [], None
        for i, v in enumerate(list(ok) + [False]):
            if v and a is None:
                a = i
            if not v and a is not None:
                runs.append((a, i))
                a = None
        runs = sorted(runs, key=lambda r: r[0] - r[1])
        return [np.vstack([p[a:b] + PAD_OUT * g[a:b], (p[a:b] - 6 * g[a:b])[::-1]]) for j, (a, b) in enumerate(runs) if j == 0 or b - a >= least]

    def area(self):
        sh = lambda p: abs(np.dot(p[:, 0], np.roll(p[:, 1], -1)) - np.dot(p[:, 1], np.roll(p[:, 0], -1))) / 2
        return sh(self.out) - sum(sh(h) for h in self.holes)

    def cut(self, marks, clear, rim):
        """Évidements entre les repères (abscisses le long de la ligne) ; clear : demi-matière gardée autour de chaque repère."""
        l = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(self.line, axis=0), axis=1))))
        at = lambda u: np.array([np.interp(u, l, self.line[:, 0]), np.interp(u, l, self.line[:, 1])])
        for (a, ca), (b, cb) in zip(zip(marks[:-1], clear[:-1]), zip(marks[1:], clear[1:])):
            u = np.linspace(a, b, 60)
            w = np.interp(u, l, self.w) - rim
            ok = (u - w >= a + ca) & (u + w <= b - cb)
            if ok.sum() < 2:
                continue
            u, w = u[ok], w[ok]
            dd = np.column_stack([[*map(lambda v: at(v)[0], u)], [*map(lambda v: at(v)[1], u)], w])
            self.holes += [max(contour(lambda p: field(p, dd), self.box, 2.5), key=len)]


def circle3(a, b, c, n=41):
    """n points de l'arc de cercle a -> b -> c."""
    a, b, c = (np.array(v, float) for v in (a, b, c))
    o = np.linalg.solve(2 * np.array([b - a, c - a]), [b @ b - a @ a, c @ c - a @ a])
    t = np.unwrap([math.atan2(*(v - o)[::-1]) for v in (a, b, c)])
    r = np.linalg.norm(a - o)
    return np.array([o + r * np.array([math.cos(x), math.sin(x)]) for x in np.linspace(t[0], t[2], n)]), r


class Pair:
    """Les deux paires de plaques de la patte."""
    want = (170, 330, 490, 650, 810, 970, 1110)                            # abscisses visées des entretoises du fémur

    def __init__(self, d, thick=THICK, bow=30.0, full=True):
        self.d, self.t = d, thick
        self.lo, self.hi = max(2, d.index(s.STAND)), d.index(s.SQUAT)
        self.ix = np.linspace(self.lo, self.hi, 25).astype(int)
        self.q = [d.at(int(i)) for i in self.ix]
        q = self.q[0][0]
        tmp = Plate("K", "T", [(0, 0), (0, 10)], [5, 5])
        rail = tmp.to(q, np.array(q["arc"]))
        o = tmp.to(q, q["P"])                                              # axes des deux bouts du rail, 24 mm au-delà de la piste
        ang = [math.atan2(*(v - o)) for v in (rail[0], rail[-1])]
        g = 24 / d.arc.rho * np.sign(ang[1] - ang[0])
        self.ends = [o + d.arc.rho * np.array([math.sin(a), math.cos(a)]) for a in (ang[0] - g, ang[1] + g)]
        line, self.radius = circle3((0, 0), (0, 510), self.ends[0] if self.ends[0][0] > self.ends[1][0] else self.ends[1])
        m = len(line)
        w = np.interp(np.linspace(0, 1, m), [0, .1, .45, .85, 1], [62, 58, 47, 36, 32])
        self.fem = Plate("K", "T", np.vstack([line, min(self.ends, key=lambda v: v[0])]), np.append(w, 30), tmp.to(q, q["cams"][1]))
        tm = Plate("B", "A", [(0, 0), (0, 10)], [5, 5])
        z = np.linspace(0, np.linalg.norm(q["A"]), 21)
        self.met = Plate("B", "A", np.column_stack([bow * np.sin(math.pi * z / z[-1]), z]), np.interp(z / z[-1], [0, .5, 1], [36, 42, 42]), tm.to(q, q["cams"][0]))
        self.arcl = float(np.linalg.norm(np.diff(line, axis=0), axis=1).sum())
        if full:
            self.place()

    def inner(self, pl):
        """Tout ce qui passe entre les plaques pl pendant la course, dans leur repère : [(points, rayon)]."""
        out = []
        for (q, p, _, h, _, _) in self.q[::2]:
            seg = lambda a, b, n=25: np.linspace(np.asarray(a, float), np.asarray(b, float), n)
            sets = [(np.vstack([seg(a, b, 4) for a, b in zip(q["blade"][:-1], q["blade"][1:])]), 12.0), (seg(q["A"], q["K"]), 12.0), (seg(q["trolley"], h), 6.0), (np.array([q["trolley"]]), 22.0)]
            sets.append((np.vstack([seg(a, b, 6) for a, b in zip(q["cams"][0], np.roll(q["cams"][0], -1, 0))]), 4.0))
            sets.append((np.vstack([seg(a, b, 6) for a, b in zip(q["cams"][1], np.roll(q["cams"][1], -1, 0))]), 4.0))
            sets.append((seg((0, 0), (0, s.DECK)), 32.0))
            if pl is self.fem:
                sets.append((seg((0, 0), q["A"]), 14.0))
            out += [(pl.to(q, a), r) for a, r in sets]
        return out

    def place(self):
        """Entretoises : le plus régulièrement possible, à 6 mm au moins de tout ce qui passe entre les plaques."""
        for pl, want, ends in ((self.fem, self.want, None), (self.met, (140, 210, 280), None)):
            l = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(pl.line, axis=0), axis=1))))
            sw = self.inner(pl)
            free = lambda p: min(float(np.linalg.norm(a - p, axis=1).min()) - r for a, r in sw) - D_SP / 2
            tn = lambda u: np.array([np.interp(u, l, pl.line[:, 0]), np.interp(u, l, pl.line[:, 1])])
            for u in want:
                best = None
                for du in range(-50, 51, 10):
                    c = tn(u + du)
                    e = tn(u + du + 5) - tn(u + du - 5)
                    nn = np.array([e[1], -e[0]]) / np.linalg.norm(e)
                    wd = float(np.interp(u + du, l, pl.w))
                    for v in (0, wd - 16, -(wd - 16)):
                        f = free(c + v * nn)
                        k = (min(f, 6) >= 6, -abs(v) - abs(du) / 2)
                        if best is None or k > best[0]:
                            best = (k, c + v * nn, u + du, f)
                if best[0][0]:
                    pl.spacers.append((best[2], best[1], best[3]))
        l = float(np.linalg.norm(np.diff(self.met.line, axis=0), axis=1).sum())
        sp = self.fem.spacers
        self.fem.cut([0] + [u for u, _, _ in sp] + [self.arcl], [66] + [D_SP / 2 + RIB / 2] * len(sp) + [44], RIM)
        # métatarse : les lames balaient tout l'intérieur, donc aucune entretoise entre les deux axes ; bords plus larges
        self.met.cut([0, l], [40, 66], RIM_MET)

    def clearance(self, q, p):
        """Jeu entre le pilote et la patte, plaques et bourrelets compris (mm), et nom de la pièce la plus proche."""
        a, b, r = s.pilot_caps(p)
        c0, c1, rr = self.d.rig.capsules(q)
        keep = np.array([i for i in range(len(rr)) if i not in range(6)])   # les six premières capsules sont les anciens tubes
        best = (float((s.cap_dist(a, b, c0[keep], c1[keep]) - r[:, None] - rr[keep]).min()), "reste")
        w = np.linspace(0, 1, 41)[:, None, None]
        x = a[None] * (1 - w) + b[None] * w                                # 41 x capsules x 3
        for n, pl in (("femur", self.fem), ("metatarse", self.met)):
            f = field(pl.to(q, x[..., [0, 2]]), pl.d) - PAD_OUT
            y = np.maximum(abs(x[..., 1]) - (Y_IN + PAD), Y_IN - abs(x[..., 1]))       # bourrelet : affleure la face intérieure (passage des lames)
            dy = np.maximum(y, 0)
            dist = np.hypot(np.maximum(f, 0), dy) - r
            depth = f - np.sqrt(np.maximum(r ** 2 - dy ** 2, 0))           # en cas de contact : enfoncement dans le plan de la plaque
            dist = np.where((dist < 0) & (dy < r), depth, dist)
            if dist.min() < best[0]:
                best = (float(dist.min()), n)
        return best

    def apart(self):
        """Distance mini entre plaques du fémur et du métatarse (même plan) sur la course."""
        return min(float(field(self.fem.to(q[0], self.met.back(q[0], self.met.out)), self.fem.d).min()) for q in self.q)

    # ---- résistance
    def sections(self, pl, t):
        """Contrainte de flexion et effort par section, toutes positions : [(abscisse, moment N.m, contrainte MPa)] (enveloppe)."""
        l = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(pl.line, axis=0), axis=1))))
        n = 21 if pl is self.met else 41
        out = []
        for j in range(1, n - 1):
            c, e = pl.line[j], pl.line[j + 1] - pl.line[j - 1]
            nn = np.array([e[1], -e[0]]) / np.linalg.norm(e)
            u = np.linspace(-160, 160, 641)
            pt = c + u[:, None] * nn
            solid = field(pt, pl.d) < 0
            for h in pl.holes:
                solid &= ~inside(h, pt)
            if not solid[320 - 1:322].any() and not solid.any():
                continue
            du = u[1] - u[0]
            A = 2 * t * du * solid.sum()
            y0 = u[solid].mean()
            I = 2 * t * du * ((u[solid] - y0) ** 2).sum()
            ym = abs(u[solid] - y0).max()
            m, sg = 0.0, 0.0
            for i, (q, *_) in zip(self.ix, self.q):
                g = pl.back(q, c + y0 * nn)
                P = q["P"] / np.linalg.norm(q["P"])
                M = self.d.rig.F[i] * abs(g[0] * P[1] - g[1] * P[0])
                m, sg = max(m, M / 1e3), max(sg, M * ym / I + self.d.rig.F[i] / A)
            out.append((l[j], m, sg))
        return np.array(out)

    def table(self):
        """Épaisseurs comparées : contraintes, pression sur les axes, tenue latérale, flambage du bord, masse."""
        rows = []
        for t in (4, 5, 6, 8, 10):
            f, m = self.sections(self.fem, t), self.sections(self.met, t)
            us = [0] + [u for u, _, _ in self.fem.spacers] + [self.arcl]
            lm = float(np.linalg.norm(self.met.line[-1]))
            lat = sag = 0.0
            for a, b in zip(us[:-1], us[1:]):                              # échelle de deux montants : chaque travée en S
                net = 2 * RIM + 4                                          # au droit d'un évidement il ne reste que les deux bords
                lat = max(lat, 6 * SIDE / 2 * (b - a) / 2 / (net * t * t))
                sag += SIDE / 2 * (b - a) ** 3 / (12 * E_GF * net * t ** 3 / 12)
            lat_m, sag_m = 6 * SIDE / 2 * lm / 2 / (2 * RIM_MET * t * t), SIDE / 2 * lm ** 3 / (E_GF * 2 * RIM_MET * t ** 3)
            lat, sag = max(lat, lat_m), sag + sag_m
            i = self.hi
            pin = max(self.d.g.P[i], self.d.rig.F[i]) / 2 / (24 * t)       # bague de 24 dans la plaque
            buck = .43 * math.pi ** 2 * E_GF / 12 / (1 - .12 ** 2) * (t / RIM) ** 2
            mass = 2 * (self.fem.area() + self.met.area()) * t * RHO_GF / 1e9
            rows.append((t, f[:, 2].max(), m[:, 2].max(), pin, lat, sag, buck, mass))
        return rows


def inside(poly, p):
    x, z = p[:, 0], p[:, 1]
    r = np.zeros(len(p), bool)
    for a, b in zip(poly, np.roll(poly, -1, 0)):
        c = (a[1] > z) != (b[1] > z)
        with np.errstate(divide="ignore", invalid="ignore"):
            r ^= c & (x < (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]) + a[0])
    return r


def report(d, c=None):
    p = Pair(d)
    print("   fémur-levier : arc de rayon {:.0f} mm, {} entretoises, {} evidements ; metatarse : {} entretoises, {} evidements".format(p.radius, len(p.fem.spacers), len(p.fem.holes), len(p.met.spacers), len(p.met.holes)))
    print("   ep.  fémur MPa  meta MPa  axes MPa  lateral MPa  fleche lat. mm  flambage bord MPa  masse kg")
    for r in p.table():
        print("   {:>3}  {:>8.0f}  {:>8.0f}  {:>8.0f}  {:>10.0f}  {:>13.1f}  {:>16.0f}  {:>8.2f}".format(*r))
    gaps = [p.clearance(q, pp) for q, pp, *_ in p.q]
    print("   jeu pilote :", [(int(d.hip(i)), round(g[0]), g[1]) for i, g in zip(p.ix, gaps)][::3])
    print("   jeu entre plaques fémur / metatarse {:.0f} mm ; entretoises, jeux {} / {}".format(p.apart(), [round(x[2]) for x in p.fem.spacers], [round(x[2]) for x in p.met.spacers]))
    return p, gaps


if __name__ == "__main__":
    import sys
    import st26_pilote_harnais as h
    d = s.Design(s.t.s4.Pack(2), h.V, n=481)
    p, _ = report(d)
    if len(sys.argv) > 1:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(1, 3, figsize=(16, 9))
        for a, n in zip(ax, (0, 12, 24)):
            q, pp, *_ = p.q[n]
            for pl, col in ((p.fem, "#2A78D6"), (p.met, "#174A8B")):
                for g in [pl.out] + pl.holes:
                    v = pl.back(q, g)
                    a.plot(*np.vstack([v, v[:1]]).T, color=col)
                for _, x, _ in pl.spacers:
                    a.add_patch(plt.Circle(pl.back(q, x), D_SP / 2, color="k"))
            A, B, r = s.pilot_caps(pp)
            for u, v, w in zip(A, B, r):
                for f in np.linspace(0, 1, 12):
                    a.add_patch(plt.Circle(((u + (v - u) * f)[[0, 2]]), w, color="#F0C9A8", zorder=0))
            a.plot(*np.array(q["blade"]).T, color="orange")
            for g in q["cams"]:
                a.fill(*np.array(g).T, alpha=.4)
            a.plot(*np.array(q["arc"]).T, "r-")
            a.set(aspect="equal", xlim=(-800, 700), ylim=(-300, 1900))
        fig.tight_layout()
        fig.savefig(sys.argv[1], dpi=75)
