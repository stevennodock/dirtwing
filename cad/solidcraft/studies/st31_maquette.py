# DirtWing — étude st31, maquette SolidCraft : pied de mât à trois axes, câble unique, patte redessinée, planche et roue.
# Usage : py -3.13 st31_maquette.py <pose>            (croisiere, debout, accroupi, saut, couchee)
#         py -3.13 st31_maquette.py --course part parts   (rejoue le mouvement enregistré, collisions)
# Écrit dans model/theoric/ : siege-kangourou-pied.sc et variantes, st31_*.png. [H] = hypothèse de Claude.
# Pied, de bas en haut : fût creux -> bague qui monte de 6 mm -> tourelle en croix (lacet) -> fourche en Y (gîte) -> métatarse (bascule).
# Lacet : deux galets dans deux berceaux COURBES (pente nulle au centre) ; came et suiveur cachés donnent la même levée.
# Limites : lames et brins de câble dessinés rigides dans chaque pose ; le câble est contraint par la cinématique, pas simulé.
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..")]
import dw_common as dw          # noqa: E402
import st23_siege_kangourou as k                 # noqa: E402
import st24_lames_base as s4    # noqa: E402
import st26_core as s           # noqa: E402
import st27_kitewing as kw      # noqa: E402
import st28_plaques as pq       # noqa: E402
import st30_forme as f          # noqa: E402
import st31_mannequin as hm
import st31_core as c           # noqa: E402
import st31_pied_contraint as r3                 # noqa: E402

OUT = os.path.join(k.OUT_DIR, "siege-kangourou-pied.sc")
# pose : hauteur de hanches, gîte du pied, lacet, montée de roue
WHEEL_MAX = 0.65                # course de roue gardée en compression (décision de Steven du 2026-12-26 avec Gaspard : talon 2)
POSES = {"croisiere": (841.7, 0, 0, 0.0), "debout": (930, 0, 0, 0.0), "accroupi": (400, 0, 0, 0.0), "saut": (930, 0, 0, WHEEL_MAX), "couchee": (841.7, 0, 0, 0.0), "assemblage": (841.7, 0, 0, 0.0)}
BARE = "assemblage"             # variante pour l'assemblage DirtWing : croisière, sans planche ni roue, origine au centre du socle sur le dessus du pont
LIE = 58.0                      # gîte enregistrée dans la pose « couchee » (sans pilote) : 2 deg avant que le bout d'aile touche le sol
Z_ROLL, Z_V = -90.0, -150.0     # [H] axe de gîte ; fond des rampes de lacet
ROLL_MAX, YAW_MAX = 75.0, 10.0  # gîte : le bout d'aile touche le sol entre 45 et 70 deg, avant la butée
SLOT = 140.0                    # [H] demi-ouverture de la planche, roue et bras oscillant (modèle léger)
WING_ROLL = 20.0                # [H] butée de gîte de l'aile par rapport au bras : au-delà un avant-bras touche le bras
BAR, TOPS = (-140.0, 190.0), (60.0, 0.0)     # [H] barres : bouts arrière et avant ; hauts des montants sur la quille
Z_BAR, Z_GAL, R_GAL = -108.0, -133.0, 9.0           # [H] dessus de la tourelle, axe et rayon des galets de lacet
ROLLER = 3.75                   # galets du câble au-dessus de l'axe de gîte (mm) : la longueur du câble varie de moins de 0,5 mm jusqu'à 75 deg
ARM_W, RIM_A = (50.0, 46.0, 42.0, 34.0, 26.0), 14.0                    # [H] demi-largeurs du bras, du genou à l'attache ; bord des évidements
RIM_M = 22.0                    # [H] bord des évidements du métatarse
T_OFF, T_W, T_RIM, T_TH = 25.0, 18.0, 7.0, 16.0    # [H] lame du filin : axe en avant du filin, demi-largeur, bord, épaisseur
# entonnoir de la langue (dessin de Steven) : passé le col, le filin peut partir de côté ; les bords le guident sans l'écraser
SWAY, NECK, R_BEND, D_RIM = 15.0, 12.0, 150.0, 10.0                      # [H] départ latéral maxi du filin (deg), col (deg sur la gorge), rayon des bords au col, bourrelet (mm)
RIBS = ((110.0, 12.0), (215.0, 14.0), (333.0, 16.0))                     # trois traverses en U, petite, moyenne, grande : (distance au col, diamètre), mm
TILT = math.radians(50.0)                                                # le filin qui s'écarte monte aussi : axe de départ latéral incliné, les traverses en U suivent ce cône
FREE_SIDE = 12.0                                                        # butée du filin (deg de côté) ; l'entonnoir est dessiné pour SWAY, soit 3 deg de marge
SWING = math.degrees(math.asin(math.sin(math.radians(FREE_SIDE)) / math.cos(TILT)))    # angle de liaison correspondant
SWING_R = 12.0                                                           # vers la droite, 7,7 deg de côté : au-delà, la cuisse gauche du pilote touche la patte
R_BALL, H_RING, RING, WING_YAW = 20.0, 9.0, 27.0, 20.0                   # [H] rotule de l'aile : bille, demi-largeur et rayon de la bague (mm), butée de lacet (deg)
DARK = "#222222"
X_RAMP, W_RAMP, A_LAW = 13.0, 23.0, 14.0                                  # rampe de lacet : demi-course du galet et demi-largeur du berceau (mm), étendue de la came de calcul (deg)
POLE = None                                                              # st39 : barre d'assise rigide à la place du filin, fonction qui crée ses liaisons
POLE_PARTS, PEG = ("sa-barre", "sa-selle", "sa-cale"), None                # pièces de la barre ; st40 : pièce tournante qui porte le pied avant
BOARD_HALF, BEARING_Y = 225.0, 160.0                                    # demi-largeur de planche dessinée ; la vraie fait 165 (st40)
CONE, A_STEP = None, 1.0                                                   # st40 : couronne conique, tube tournant et goujon dessinés à part ; pas de la came de calcul (deg)
CHEEK = (6.0, 6.0)                                                       # joues des galets de lacet : demi-largeur, descente sous l'axe (st40 : 5 et 4,5)
REAR_FREE = False                                                        # st39/st40 : pied arrière libre à la souris, talon qui se lève (télémark)
TAG, EXTRA, CHECK = "st31", None, None                                   # variantes (st38) : préfixe des images, pièces ajoutées, contrôle remplaçant
GROUND = float(c.axle(0)[1] - 345)                                       # sol, roue chargée en croisière
kw.Y_BAR = c.GRIP[1]
kw.DOWN_BAR, kw.GRIP = -c.GRIP[2], {"l": c.GRIP[0][0], "r": c.GRIP[0][1]}


class Raised:
    """Session SolidCraft dont l'origine est remontée de dz : mêmes appels, même géométrie, seul le repère du fichier change."""
    KEYS = ("origin", "base", "center", "point")

    def __init__(self, d, dz):
        self._d, self._dz = d, float(dz)

    def __getattr__(self, name):
        return getattr(self._d, name)

    def _up(self, v):
        if isinstance(v, dict):
            return {n: [w[0], w[1], w[2] + self._dz] if n in self.KEYS else self._up(w) for n, w in v.items()}
        return v

    def call(self, cmd, **kw):
        r = self._d.call(cmd, **self._up(kw))
        if cmd == "occurrence.properties":                                  # placement rendu dans le repère de l'étude
            m = np.array(r["placement"]["world"]["matrix"], float)
            m[:3, 3] += self._dz * m[:3, 2] - [0, 0, self._dz]
            r["placement"]["world"]["matrix"] = m.tolist()
        return r


def own(seq, nom):
    """Mouvement sans la liaison de roue quand le modèle n'a pas de roue."""
    if nom != BARE:
        return seq
    return [(n, {{"pi-appui-g": "pi-leve-g"}.get(w, w): x for w, x in v.items() if w not in ("sa-bras-roue", "pi-appui-d")}) for n, v in seq]


class Shim:
    """Ce que les outils de plaques et d'aile de st28 / st30 attendent de l'étude."""
    pull = float(c.WING[0])
    phi, r_arc = (-10.0, 18.0), c.R_ARC


class Wing(f.SWing):
    """Aile près du pilote : barres et montants courts."""
    def __init__(self, d, q, roll=0.0, bar=BAR, tops=TOPS):
        super().__init__(d, q, roll)
        at = lambda x, y, z: self.J + x * self.a + y * self.l + z * self.n
        for h, y in ((self.half["g"], 1), (self.half["d"], -1)):
            b = lambda v, y=y: at(v, y * kw.Y_BAR, -kw.DOWN_BAR)
            h["bar"] = (b(bar[0]), b(bar[1]))
            h["struts"] = [(b(bar[1] - 20), at(tops[0], 0, kw.UP_SAIL)), (b(bar[0] + 20), at(tops[1], 0, kw.UP_SAIL))]


    def bodies(self, sc, bar):
        """Aile de st27 ; la bôme s'arrête à la bague, qui tourne librement sur la bille (rotule : trois axes)."""
        def cut(name, a, b, dia):
            a, b = np.asarray(a, float), np.asarray(b, float)
            if name.startswith("sa-aile-bome"):
                a, b = (w if np.linalg.norm(w - self.J) > 1 else self.J + (RING - 3) * (o - w) / np.linalg.norm(o - w) for w, o in ((a, b), (b, a)))
            bar(name, a, b, dia)
        super().bodies(sc, cut)
        bar("sa-aile-bague", self.J - H_RING * self.l, self.J + H_RING * self.l, 2 * RING)
        sc.call("solid.sphere", name="sa-aile-bague-creux", center=[float(w) for w in self.J], diameter=2 * R_BALL + .6, operation="cut", targets=["sa-aile-bague"])


def funnel(x):
    """Demi-largeur (mm) balayée par l'axe du filin à la distance x du col, à SWAY degrés : courbe de rayon R_BEND, puis droite."""
    w = math.radians(SWAY)
    x = np.asarray(x, float)
    k = R_BEND * math.sin(w)
    return np.where(x < k, R_BEND - np.sqrt(np.maximum(R_BEND ** 2 - np.clip(x, 0, k) ** 2, 0)), R_BEND * (1 - math.cos(w)) + (x - k) * math.tan(w))


def climb(x, y):
    """Montée (mm) du filin à la distance x du col quand il s'écarte de y : il parcourt un cône, le U le ramène au centre."""
    l = max(x - R_BEND * math.tan(math.radians(SWAY) / 2), 1.0)
    return l * math.sin(TILT) * math.cos(TILT) * (1 - math.sqrt(1 - min(abs(y) / l / math.cos(TILT), .42) ** 2))


class Pair(f.SPair):
    def arm(self, q, h0, h1, phj, tau):
        """Bras porteur en deux plaques ; à part, une seule lame centrale porte la gorge et se referme sur le bras."""
        old = super().arm(q, h0, h1, phj, tau)                             # tracé de st30 : lignes médianes du bras et de l'anse
        cam = pq.Plate("K", "T", [(0, 0), (0, 10)], [5, 5]).to(q, q["cams"][1])
        pl = pq.Plate("K", "T", old.line, np.interp(np.linspace(0, 1, len(old.line)), [0, .1, .45, .8, 1], ARM_W), cam)
        ring = self.along(np.linspace(self.d.phi[1] - .5, self.d.phi[0], 40), T_OFF)
        lb, ha, hb = f.LOOP[:3]
        ll = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(old.line, axis=0), axis=1))))
        end = np.array([np.interp(self.lj - lb, ll, old.line[:, j]) for j in (0, 1)])
        a0 = self.d.ang0 + math.radians(self.d.phi[0])
        b1, b2 = ring[-1] - ha * np.array([math.sin(a0), math.cos(a0)]), end - hb * np.array([f.LOOP[4], 1.0])
        u = np.linspace(0, 1, 50)[:, None]
        loop = (1 - u) ** 3 * ring[-1] + 3 * (1 - u) ** 2 * u * b1 + 3 * (1 - u) * u ** 2 * b2 + u ** 3 * end
        self.tng = pq.Plate("K", "T", np.vstack([ring, loop[1:]]), np.full(89, T_W))
        cs = sorted(pq.contour(lambda p: self.tng.soft(p), self.tng.box, 2.0), key=lambda w: -np.ptp(w[:, 1]))
        self.tng.out, self.tng.window = cs[0], [w for w in cs[1:] if np.ptp(w[:, 1]) > 60]
        self.loop, self.end = loop, end
        return pl

    def inner(self, pl):
        out = pq.Pair.inner(self, pl)
        for (q, *_), i in zip(self.q[::2], self.ids[::2]):
            w = np.vstack([np.linspace(a, b, 25) for a, b in zip(q["cable"][:-1], q["cable"][1:])])
            out.append((pl.to(q, w), 6.0))
            if pl is self.met:
                out.append((pl.to(q, q["horn"]), 10.0))
        return out

    def place(self):
        """Entretoises du bras ; trois d'entre elles portent la lame du filin ; évidements recalculés autour."""
        pl, tg = self.fem, self.tng
        self.want = [v for v in f.SPair.want if v < self.arcl - 60]
        pq.Pair.place(self)
        ab = lambda q, v: (lambda l, k: float(l[k]))(np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(q.line, axis=0), axis=1)))), int(np.argmin(np.linalg.norm(q.line - v, axis=1))))
        self.fix = [self.along(17.0, T_OFF)[0], self.along(14.2, T_OFF)[0], self.end]
        near = lambda v: min(float(np.linalg.norm(v - w)) for w in self.fix)
        sp = [x for x in pl.spacers if near(x[1]) > 70] + [(ab(pl, v), v, 9.0) for v in self.fix]
        pl.spacers, pl.holes, self.tongue = sorted(sp, key=lambda x: x[0]), [], []
        pl.cut([0] + [x[0] for x in pl.spacers] + [self.arcl], [56] + [pq.D_SP / 2 + 8] * len(sp) + [34], RIM_A)
        bad = lambda h: min(float(np.linalg.norm(h - x[1], axis=1).min()) for x in pl.spacers) < pq.D_SP / 2 + 4       # évidement trop près d'une entretoise décalée
        pl.holes = [h for h in pl.holes if not bad(h)]
        l = float(np.linalg.norm(np.diff(tg.line, axis=0), axis=1).sum())
        at = lambda v: ab(tg, v)
        u0, u1 = at(self.fix[0]), at(self.fix[1])
        n = 7
        mid = list(np.linspace(u1, l, n + 1)[1:-1])
        tg.cut([u0, u1] + mid + [l], [16, 16] + [5] * len(mid) + [20], T_RIM)
        tg.holes += tg.window
        m = self.met                                                       # métatarse : évidé comme le bras, entre ses entretoises
        l = float(np.linalg.norm(np.diff(m.line, axis=0), axis=1).sum())
        m.spacers, m.holes = [], []                                        # siège au fond, les lames balaient tout l'intérieur : aucune entretoise possible
        m.cut([0, l / 3, 2 * l / 3, l], [30, 9, 9, 44], RIM_M)
        self.side = 6 * pq.SIDE / 2 * l / 2 / (2 * RIM_M * self.t ** 2)    # MPa, plaques tenues par les deux axes, poussée latérale en bout

    def held(self):
        """Matière mini (mm) autour des entretoises, dans les plaques puis dans la lame du filin."""
        out = []
        for pl, pts in ((self.fem, [x[1] for x in self.fem.spacers]), (self.met, [x[1] for x in self.met.spacers]), (self.tng, self.fix)):
            for v in pts:
                v = np.asarray(v, float)[None]
                for h in pl.holes:
                    g = np.vstack([a + np.linspace(0, 1, 12)[:, None] * (b - a) for a, b in zip(h, np.roll(h, -1, 0))])
                    dd = float(np.linalg.norm(g - v, axis=1).min())
                    out.append((-dd if pq.inside(h, v)[0] else dd) - pq.D_SP / 2)
                out.append(-float(pq.field(v, pl.d)[0]) - pq.D_SP / 2)
        return min(out)

    def stress(self, p):
        """Contraintes (MPa) : bras, poussée de l'aile et filin réels à chaque position ; lame du filin, filin entièrement enroulé."""
        def section(pl, j, t):
            v, e = pl.line[j], pl.line[min(j + 1, len(pl.line) - 1)] - pl.line[max(j - 1, 0)]
            nn, u = np.array([e[1], -e[0]]) / np.linalg.norm(e), np.linspace(-80, 80, 641)
            pt = v + u[:, None] * nn
            ok = pq.field(pt, pl.d) < 0
            for h in pl.holes:
                ok &= ~pq.inside(h, pt)
            u = u[ok]
            y0 = u.mean()
            du = .25
            I = t * du * ((u - y0) ** 2).sum()
            return v + y0 * nn, I / abs(u - y0).max(), t * du * len(u)
        pl, worst = self.fem, (0, 0)
        x = lambda a, g, w: (a[0] - g[0]) * w[1] - (a[1] - g[1]) * w[0]
        l = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(pl.line, axis=0), axis=1))))
        for j in range(4, len(pl.line) - 2):
            v, W_, A = section(pl, j, 2 * self.t)
            for q, i in zip([w[0] for w in self.q], self.ids):
                g, fw, fs = pl.back(q, v), c.WING * c.W, -p["T"][i] * c.W * p["ee"]
                M = abs(x(q["J"], g, fw)) + (np.linalg.norm(fs) * 40 if l[j] > self.lj else 0)
                if l[j] <= self.lj:
                    M = abs(x(q["J"], g, fw) + x(q["trolley"], g, fs))
                sg = M / W_ + (np.linalg.norm(fs) + np.linalg.norm(fw)) / A
                worst = max(worst, (sg, l[j]))
        T, top = p["T"].max() * c.W, self.fix[1]
        w = max(T * c.R_ARC * (1 - math.cos(math.radians(14.2 - ph))) / section(self.tng, int(np.argmin(np.linalg.norm(self.tng.line - self.along(ph, T_OFF)[0], axis=1))), T_TH)[1] for ph in np.linspace(13, -9, 40))
        return worst, w                                                    # lame supposée libre en bas : cas le plus dur


def tyre(u):
    """Pneu en segments ronds, roue levée autant que le pilote le permet à cette hauteur de siège : les jambes doivent l'éviter."""
    o, w = c.axle(u), np.radians(np.arange(0, 361, 20))
    q = [np.column_stack([o[0] + 305 * np.cos(w), 0 * w + y, o[1] + 305 * np.sin(w)]) for y in (-45, 45)]
    return np.vstack([v[:-1] for v in q]), np.vstack([v[1:] for v in q]), np.full(2 * len(w) - 2, 52.0)


class Study:
    def __init__(self):
        self.pk = s4.Pack(2)
        self.p = p = c.round_ankle(c.path(c.SEED, self.pk, 61), self.pk)
        self.ic, n = p["ic"], 61
        self.feet, self.pul = r3.feet(p)
        fr = [(np.array([u[1], -u[0]]), u) for u in p["fem"]]
        # contours : enveloppe des droites de câble, dans le repère du fémur et dans celui de la noix
        self.knee, self.i_knee = self.envelope([[(q[0] - K) @ a, (q[0] - K) @ b] for q, K, (a, b) in zip(self.feet, p["K"], fr)], p["rk"])
        self.horn_pts, _ = self.envelope([q[3] for q in self.feet], p["rf"])
        from scipy.spatial import ConvexHull
        a = np.radians(np.linspace(0, 360, 25)[:-1])
        w = np.vstack([self.knee[::4], 34 * np.column_stack([np.cos(a), np.sin(a)]), [[62, 12], [66, -8]]])
        self.knee_loop = w[ConvexHull(w).vertices]
        low, top = (self.horn_pts[0], self.horn_pts[-1]) if self.horn_pts[0][1] < self.horn_pts[-1][1] else (self.horn_pts[-1], self.horn_pts[0])
        up = self.horn_pts[np.argsort(self.horn_pts[:, 1])][::6]
        d = up[0] - up[1]
        d /= np.linalg.norm(d)
        end = up[0] + d * (up[0][1] - 2) / -d[1]                         # tangente prolongée jusqu'à l'axe de bascule
        self.guide = [end, end + [4.5, -10], end + [5, -22], np.array([9.0, -44]), np.array([2.6, -62])]      # dessous de la came, vers le centre du pied
        self.horn = np.vstack([up[::-1], self.guide, [[-30, -62], [-34, -40], [-30, 0], [top[0] - 4, top[1] - 26], [top[0] - 9, top[1] - 6]]])
        d = self.d = Shim()
        fa = float(p["fa"][self.ic])
        d.ang0 = math.radians(p["v"]["als"]) - fa
        d.C_f, d.J_f = p["cf"], p["jf"]
        self.d.back = f.SPair.__mro__[0] and (lambda q, v: self.to_world(q, v))
        d.c = {}
        pr = self.pair = Pair.__new__(Pair)
        pr.d, pr.t, pr.ids = d, pq.THICK, list(range(0, n, 5))
        pr.q = [(self.q(i), None, None, p["hook"][i], None, None) for i in pr.ids]
        ext = p["v"]["ext"]
        pr.fem = pr.arm(pr.q[0][0], f.SHAPE[0] + .5 * ext, *f.SHAPE[1:])
        q0 = pr.q[0][0]
        z = np.linspace(0, p["v"]["c"], 21)
        pr.met = pq.Plate("B", "A", np.column_stack([-26 * np.sin(math.pi * z / z[-1]), z]), np.interp(z / z[-1], [0, .12, .5, 1], [24, 32, 42, 40]))
        pr.arcl = float(np.linalg.norm(np.diff(pr.fem.line, axis=0), axis=1).sum())
        pr.ends = []
        pr.place()
        self.r = np.degrees(np.array([p["alp"], p["kap"], p["fa"], p["th"]]))

    @staticmethod
    def envelope(foot, lev):
        foot = np.array(foot, float)
        nn = foot / lev[:, None]
        ps = np.unwrap(np.arctan2(nn[:, 1], nn[:, 0]))
        d = np.gradient(lev, ps)
        pts = foot + d[:, None] * np.column_stack([-np.sin(ps), np.cos(ps)])
        return pts, ps

    @staticmethod
    def to_world(q, v):
        u, v = q["fem"], np.asarray(v, float)
        return q["K"] + v[..., :1] * np.array([u[1], -u[0]]) + v[..., 1:] * u

    def q(self, i):
        p = self.p
        q = {"A": p["A"][i], "K": p["K"][i], "fem": p["fem"][i], "tib": p["tib"][i], "J": p["J"][i], "trolley": p["tan"][i], "blade": c.blade(p, i)}
        q["T"] = q["K"] + 500 * q["fem"]
        a = np.radians(np.linspace(0, 360, 17)[:-1])
        q["pulley"] = self.feet[i][4]
        q["cams"] = [q["pulley"] + (self.pul["r"] - 2.5) * np.column_stack([np.cos(a), np.sin(a)]), self.to_world(q, self.knee_loop)]
        q["knee"] = self.to_world(q, self.knee[i])
        q["horn"], q["horn_at"] = self.horn, self.horn_pts[i]
        q["cable"] = np.array([q["knee"], self.feet[i][1], self.feet[i][2], self.horn_pts[i]])
        return q

    def rider(self, i):
        m = c.rider(self.p, i)
        for a, b in (("l", "f"), ("r", "b")):
            for w in ("hip", "kn", "ank", "sh"):
                m[w + a] = np.asarray(m[w + b], float)
        w = Wing(self.d, self.q(i))
        ext = w.arms(m)
        self.fit = hm.pose(m, w, tuple(np.concatenate(v) for v in zip(c.caps(self.p, i), tyre(float(np.interp(self.p["hip"][i], (400, 488, 577, 665, 753, 798), (.28, .47, WHEEL_MAX, WHEEL_MAX, WHEEL_MAX, WHEEL_MAX)))))), s.cap_dist, s.Z, s.DECK)      # pieds, genoux et coudes dans les amplitudes humaines
        return m, w, ext


def lift(yaw):
    return float(r3.lift(yaw))


def allowed(a, b):
    """Recouvrements voulus : axes dans leurs paliers, câble sur ses cames, segments voisins du corps, dents de lacet en appui."""
    if a.startswith("pi-") and b.startswith("pi-"):
        return True
    x = (a, b)
    has = lambda u, *v: any(p.startswith(u) and q.startswith(v) for p, q in (x, x[::-1]))
    if has("sa-pivot", "sa-") and not any("lame" in v or v.startswith("pi-") for v in x):
        return True
    return any((has("sa-sol", "sa-roue"), has("sa-lien", "sa-bas", "sa-haut"),
        has("sa-haut-tige", "sa-bas-tube", "sa-bas-chape"), has("sa-haut-chape", "sa-bas-lame"), has("sa-meta-cable", "sa-noix-came", "sa-meta-poulie", "sa-bas-cable"), has("sa-bas-cable", "sa-femur-came", "sa-meta-poulie", "sa-femur-cable", "sa-haut"),
        has("sa-meta-cable", "sa-noix-cable"), has("sa-noix-cable", "sa-pied-cable", "sa-tourelle", "sa-levee"), has("sa-pied-cable", "sa-tourelle", "sa-levee", "sa-noix-rouleau", "sa-suiveur"),
        has("sa-pied-berceau", "sa-tourelle-galet"), has("sa-levee", "sa-tourelle", "sa-pied-fut", "sa-suiveur"), has("sa-suiveur", "sa-tourelle", "sa-pied"),
        has("sa-corde-brin", "sa-brin-contact", "pi-tronc", "pi-crochet", "sa-femur-gorge", "sa-femur-filin", "sa-filin-point"), has("sa-filin-point", "sa-brin", "sa-femur-gorge", "sa-femur-filin"), has("sa-brin-contact", "sa-femur-gorge", "sa-femur-filin"),
        has("sa-rotule-point", "sa-femur-attache", "sa-femur-bille", "sa-cardan-point"), has("sa-cardan-point", "sa-femur-attache", "sa-femur-bille"), has("sa-aile-barre", "pi-avbras", "pi-main"), has("pi-pied", "sa-pont-dalle")))


VIEWS = (("_langue", {"target": [-237, 0, 1170], "yaw": 0.9, "pitch": 0.6, "distance": 800}), ("", {"target": [-100, 0, 750], "yaw": -0.95, "pitch": 0.15, "distance": 5600}), ("_patte", {"target": [-150, 0, 450], "yaw": -1.1, "pitch": 0.12, "distance": 3300}),
         ("_profil", {"target": [-150, 0, 700], "yaw": 0.05, "pitch": 0.0, "distance": 5600}), ("_pied", {"target": [-30, 0, -80], "yaw": -0.8, "pitch": 0.2, "distance": 900}))


def build(nom, ck, shot=True, save=True):
    st = Study()
    p, d_, pair = st.p, st.d, st.pair
    hip, _, _, wheel = POSES[nom]
    man, board = nom != "couchee", nom != BARE
    ground = "sa-pont" if board else "sa-pied"                             # pièce fixe qui porte les pieds du pilote
    i = int(np.argmin(abs(p["hip"] - hip)))
    q, (m, wing, ext) = st.q(i), st.rider(i)
    Y3, X3, Z3 = [0, 1, 0], [1, 0, 0], [0, 0, 1]
    Y = np.array([0, 1.0, 0])
    v3 = lambda a, y=0.0: np.array([a[0], y, a[1]], float)
    fl = lambda a: [float(x) for x in a]
    ck.true(nom + " : mains sur les barres", max(ext.values()) < .97, "bras a {:.0f} % et {:.0f} %".format(*(100 * x for x in ext.values())))
    held = pair.held()
    ck.true(nom + " : entretoises prises dans la matiere", held > 2.5, "{:.0f} mm ; {} au bras, {} au metatarse".format(held, len(pair.fem.spacers), len(pair.met.spacers)))
    # pied : la patte tire le câble et porte le pilote ; F doublé pour le choc [H] ; moitié par branche, section au ras du moyeu
    F = 2 * (p["S"].max() + c.W)
    beam = lambda arm, b_, h_: F / 2 * arm * 6 / (b_ * h_ * h_)
    foot = {"fourche": beam(54, 26, 22), "tourelle": beam(39.5, 20, 27), "traverse": beam(33, 22, 16)}
    ck.true(nom + " : pied allege resiste (alu 7075, 500 MPa)", max(foot.values()) < 250, ", ".join("{} {:.0f} MPa".format(*w) for w in foot.items()) + ", choc x2")
    (sg, where_), sl = pair.stress(p)
    ck.true(nom + " : bras aminci et lame du filin resistent", max(sg, sl, pair.side) < pq.SIG_ADM, "bras {:.0f} MPa a {:.0f} mm du genou, lame {:.0f} MPa, metatarse pousse de cote {:.0f} MPa, admis {:.0f}".format(sg, where_, sl, pair.side, pq.SIG_ADM))
    # entonnoir, filin couché sur un bord à SWAY degrés, siège au fond : pression T / R sur chaque traverse, torsion de la lame reprise par ses deux bords
    T_, x_n = float(p["T"].max()) * c.W, np.linspace(0, c.R_ARC * math.radians(NECK - d_.phi[0]), 200)
    trav = max(T_ / c.R_ARC * 120 * float(funnel(x)) / (math.pi * dia ** 3 / 32) for x, dia in RIBS)
    twist = T_ / c.R_ARC * float(np.trapezoid(funnel(x_n), x_n)) / (2 * T_W - T_RIM) * 30 / (T_RIM * T_TH ** 2 / 6)
    ck.true(nom + " : entonnoir resiste, filin de cote (sans choc)", max(trav, twist) < pq.SIG_ADM, "traverse {:.0f} MPa, lame en torsion {:.0f} MPa, admis {:.0f}".format(trav, twist, pq.SIG_ADM))
    with dw.sc.headless(design=None, allow_paths=[k.OUT_DIR]) as d:
        d = d if board else Raised(d, -s.DECK)

        def bar(name, a, b, dia):
            v = np.array(b, float) - np.array(a, float)
            lg = float(np.linalg.norm(v))
            d.call("solid.cylinder", base=fl(a), axis=fl(v / lg), diameter=dia, height=lg, body_name=name, name=name + "-cyl")
        pin = lambda name, at, y0, y1, dia: bar(name, np.asarray(at) + y0 * Y, np.asarray(at) + y1 * Y, dia)

        def sketch(name, pts, y):
            d.call("sketch.create", plane={"origin": [0, float(y), 0], "x_dir": X3, "y_dir": Z3}, name=name)
            d.call("sketch.line", points=[fl(v) for v in pts], closed=True)
            d.call("sketch.finish")

        def plate(name, pts, y_mid, th, holes=()):
            sketch(name + "-esq", pts, y_mid + th / 2)
            d.call("solid.extrude", sketch=name + "-esq", distance=th, operation="new", body_name=name, name=name + "-ext")
            for j, h in enumerate(holes):
                sketch("{}-jour{}-esq".format(name, j), h, y_mid + th / 2 + th)
                d.call("solid.extrude", sketch="{}-jour{}-esq".format(name, j), distance=3 * th, operation="cut", targets=[name], name="{}-jour{}".format(name, j))

        def bore(name, target, z0, z1, dia):
            d.call("solid.cylinder", base=[0, 0, float(z0)], axis=Z3, diameter=dia, height=float(z1 - z0), operation="cut", targets=[target], name=name)

        def ball(name, at, dia):
            d.call("solid.sphere", name=name + "-sph", body_name=name, center=fl(at), diameter=dia, operation="new")
        # ---- planche et roue
        D, x0, x1 = s.DECK, c.WHEEL_PIVOT[0], c.WHEEL_X + 432.0
        if board:
            for n, y in (("g", 1), ("d", -1)):
                plate("sa-pont-dalle-" + n, [(x0 - 65, D - 60), (430, D - 60), (430, D), (x0 - 65, D)], y * (SLOT + BOARD_HALF) / 2, BOARD_HALF - SLOT)
                plate("sa-pont-palier-" + n, [(x0 - 40, D), (x0 + 40, D), (x0 + 22, D + 70), (x0 - 22, D + 70)], y * BEARING_Y, 16)
            plate("sa-pont-dalle-av", [(x1, D - 60), (430, D - 60), (430, D), (x1, D)], 0, 2 * SLOT)
            ax = c.axle(wheel)
            pin("sa-roue-pneu", v3(ax), -73, 73, 690)
            d.call("solid.cylinder", base=fl(v3(ax) - 80 * Y), axis=Y3, diameter=400, height=160, operation="cut", targets=["sa-roue-pneu"], name="sa-roue-creux")
            pin("sa-roue-jante", v3(ax), -36, 36, 398)
            pin("sa-roue-axe", v3(ax), -118, 118, 20)
            pin("sa-pivot-bras", v3(c.WHEEL_PIVOT), -172, 172, 20)
            for n, y in (("g", 1), ("d", -1)):
                bar("sa-roue-bras-" + n, v3(c.WHEEL_PIVOT, y * 100), v3(ax, y * 100), 40)
        # ---- pied : fût, berceaux courbes, bague, tourelle en croix, fourche en Y
        def across(name, pts, x0, x1):
            """Profil dessiné de face (y, z), extrudé de x0 à x1."""
            d.call("sketch.create", plane={"origin": [float(x0), 0, 0], "x_dir": Y3, "y_dir": Z3}, name=name + "-esq")
            d.call("sketch.line", points=[fl(v) for v in pts], closed=True)
            d.call("sketch.finish")
            d.call("solid.extrude", sketch=name + "-esq", distance=float(x1 - x0), operation="new", body_name=name, name=name + "-ext")

        def pocket(name, target, pts, y0, y1):
            sketch(name + "-esq", pts, y1)
            d.call("solid.extrude", sketch=name + "-esq", distance=float(y1 - y0), operation="cut", targets=[target], name=name)
        rect = lambda a, b, u, v: [(a, u), (b, u), (b, v), (a, v)]
        cyl = lambda name, z0, z1, dia: d.call("solid.cylinder", base=[0, 0, float(z0)], axis=Z3, diameter=dia, height=float(z1 - z0), body_name=name, name=name + "-cyl")
        cyl("sa-pied-socle", D, D + 9, 104)
        cyl("sa-pied-fut", D + 9, -166, 49)
        cyl("sa-pied-moyeu", -166, -150, 54)
        x_ = np.linspace(-X_RAMP, X_RAMP, 27)                                      # berceau : surface à R_GAL sous la course du galet
        zc, sl = Z_GAL + r3.lift(np.degrees(x_ / r3.R_CONE)), np.gradient(r3.lift(np.degrees(x_ / r3.R_CONE)), x_)
        gv = np.column_stack([x_ + R_GAL * sl / np.hypot(1, sl), zc - R_GAL / np.hypot(1, sl)])
        for n, x in (("av", 1), ("ar", -1)):                               # bras avant / arrière : les flancs restent libres pour coucher l'aile
            if CONE is None:
                plate("sa-pied-traverse-" + n, [(x * 22, -166), (x * 66, -159), (x * 66, -150), (x * 22, -150)], 0, 22)
                across("sa-pied-berceau-" + n, [(-W_RAMP, -150), (W_RAMP, -150), (W_RAMP, gv[-1][1])] + list(gv[::-1]) + [(-W_RAMP, gv[0][1])], *sorted((x * 55, x * 65)))
            plate("sa-tourelle-bras-" + n, [(x * v[0], Z_BAR - v[1]) for v in ((20.5, 27), (46, 14), (72, 14), (72, 5), (46, 0), (16, 0), (16, 14), (20.5, 14))], 0, 20)      # gousset : flexion maxi au ras du moyeu
            for m_, a_, b_ in (("i", 48, 52), ("e", 68, 72)):
                across("sa-tourelle-joue-{}{}".format(n, m_), rect(-CHEEK[0], CHEEK[0], Z_GAL - CHEEK[1], Z_BAR - 13), *sorted((x * a_, x * b_)))
            bar("sa-tourelle-tourillon-" + n, (x * 47, 0, Z_GAL), (x * 73, 0, Z_GAL), 8)
            bar("sa-tourelle-galet-" + n, (x * 54.5, 0, Z_GAL), (x * 65.5, 0, Z_GAL), 2 * R_GAL)
        plate("sa-tourelle-croix", rect(-36, 36, Z_BAR - 14, Z_BAR), 0, 36)
        if CONE is None:
            cyl("sa-levee-bague", -205, Z_BAR - 14, 38)
        else:
            CONE(d, cyl, bore, bar)
        for t_, z0, z1, dia in (("sa-pied-socle", D - 1, D + 10, 40), ("sa-pied-fut", D + 8, -165, 40), ("sa-pied-moyeu", -167, -149, 40), ("sa-tourelle-croix", Z_BAR - 15, Z_BAR + 1, 16), ("sa-levee-bague", -206, Z_BAR - 13, 27), ("sa-pont-dalle-av", D - 61, D + 1, 16)):
            if (board or not t_.startswith("sa-pont")) and not (CONE and t_ == "sa-levee-bague"):
                bore(t_ + "-alesage", t_, z0, z1, dia)
        for n, x in (("av", 1), ("ar", -1)) if ROLL_MAX else ():           # gîte, axe X : deux demi-axes, câble libre au milieu
            a_, b_ = sorted((x * 27, x * 35))
            plate("sa-tourelle-oreille-" + n, rect(a_, b_, Z_BAR, Z_ROLL + 11), 0, 24)
            bar("sa-pivot-gite-" + n, (x * 14, 0, Z_ROLL), (x * 36, 0, Z_ROLL), 12)
        a_ = np.radians(np.linspace(180, 360, 13))                         # moyeu : deux joues rondes, pont au-dessus des galets du câble
        round_ = [(-17, -78)] + [(16 * math.cos(w), Z_ROLL + 16 * math.sin(w)) for w in a_] + [(17, -78)]
        across("sa-noix-moyeu", [(17, -62), (-17, -62)] + (round_ if ROLL_MAX else [(-17, Z_BAR), (17, Z_BAR)]), -25, 25)      # st40 : sans gîte, bloc posé et vissé sur la tourelle
        pocket("sa-noix-moyeu-poche", "sa-noix-moyeu", rect(-14, 14, -110, -78), -20, 20)
        bore("sa-noix-moyeu-alesage", "sa-noix-moyeu", -80, -61, 14)
        for n, y in (("g", 1), ("d", -1)):                                 # branches : dessous relevé, dégagé du fût jusqu'à 75 deg
            across("sa-noix-bras-" + n, [(y * v[0], v[1]) for v in ((6, -62), (10, -46), (20, -42), (60, -40), (84, -29), (84, 8), (87, 13), (93, 13), (96, 8), (96, -42), (24, -66), (16, -77), (8, -77), (8, -62))], -13, 13)
            pin("sa-pivot-bascule-" + n, (0, 0, 0), *sorted((y * 71, y * 97)), 14)
            if ROLL_MAX:
                bar("sa-noix-rouleau-" + n, (-15, y * 8.5, Z_ROLL + ROLLER), (15, y * 8.5, Z_ROLL + ROLLER), 12)
        plate("sa-noix-came", st.horn, 0, 8)
        # ---- câble, du genou à la planche
        g_ = [q["horn_at"]] + [v for v in st.horn_pts[np.argsort(-st.horn_pts[:, 1])][::10] if v[1] < q["horn_at"][1] - 3] + st.guide
        off = lambda a: v3(a)
        for j, (u, v) in enumerate(zip(g_[:-1], g_[1:])):
            bar("sa-noix-cable-{}".format(j), off(u), off(v), 5)
        bar("sa-noix-cable-z", v3(st.guide[-1]), (0, 0, Z_ROLL), 5)
        bar("sa-pied-cable", (0, 0, Z_ROLL), (0, 0, D - 130), 5)
        bar("sa-meta-cable", v3(st.feet[i][2]), v3(q["horn_at"]), 5)
        bar("sa-bas-cable", v3(st.feet[i][1]), v3(q["knee"]), 5)
        aa = [st.feet[i][1] - q["pulley"], st.feet[i][2] - q["pulley"]]
        t0, t1 = (math.atan2(a[1], a[0]) for a in aa)
        t1 = t0 + (t1 - t0) % (2 * math.pi)
        wr = [q["pulley"] + st.pul["r"] * np.array([math.cos(a), math.sin(a)]) for a in np.linspace(t0, t1, 7)]
        for j, (u, v) in enumerate(zip(wr[:-1], wr[1:])):
            bar("sa-meta-cable-p{}".format(j), v3(u), v3(v), 5)
        kn = [st.to_world(q, v) for v in ([64.5, 12], [68, -8])] + [st.to_world(q, v) for v in st.knee[np.argsort(-st.knee[:, 1])][::12] if v[1] > st.knee[i][1] + 2] + [q["knee"]]
        for j, (u, v) in enumerate(zip(kn[:-1], kn[1:])):
            bar("sa-femur-cable-{}".format(j), v3(u), v3(v), 5)
        # ---- tibia : lames, tiges, chapes ; came et poulie
        A, K, t = v3(q["A"]), v3(q["K"]), v3(q["tib"])
        i_len = float(p["b"][i])
        nf = np.array([q["tib"][1], -q["tib"][0]])
        sh, _ = st.pk.shape(float(p["x"][i]))
        blade = np.array([q["A"] + w[0] * q["tib"] + w[1] * nf for w in sh])
        for n, y in (("g", 44.0), ("d", -44.0)):
            plate("sa-bas-lame-" + n, blade, y, s4.W_BL)
            for w, comp, at in (("a", "sa-bas", q["A"]), ("k", "sa-haut", q["K"])):
                tip = blade[np.argmin(np.hypot(*(blade - at).T))]
                bar("{}-chape-{}-{}".format(comp, w, n), v3(at, y), v3(tip, y), 16)
            bar("sa-bas-tube-" + n, A + y * Y, A + .72 * i_len * t + y * Y, 22)
            bar("sa-haut-tige-" + n, K + y * Y, K - .72 * i_len * t + y * Y, 16)
        for n, y in (("g", 1), ("d", -1)):                                 # cheville : axe en vilebrequin, la poulie en est le maneton
            pin("sa-pivot-cheville-" + n, A, *sorted((y * 13, y * 88)), 20)
            v = q["pulley"] - q["A"]
            v = v / np.linalg.norm(v)
            aa_ = math.atan2(v[1], v[0])
            half = lambda o, a, rr: [o + rr * np.array([math.cos(w), math.sin(w)]) for w in np.linspace(a - math.pi / 2, a + math.pi / 2, 13)]
            plate("sa-meta-joue-" + n, half(q["pulley"], aa_, st.pul["r"] + 2) + half(q["A"], aa_ + math.pi, 12), y * 10.5, 7)
        pin("sa-pivot-genou", K, -88, 88, 14)
        pin("sa-meta-poulie", v3(q["pulley"]), -7, 7, 2 * (st.pul["r"] - 2.5))
        plate("sa-femur-came", [st.to_world(q, v) for v in st.knee_loop - 2.5 * st.knee_loop / np.linalg.norm(st.knee_loop, axis=1)[:, None]], 0, 12)
        # ---- plaques, bourrelets, entretoises, gorge
        for lev, pl in (("sa-femur", pair.fem), ("sa-meta", pair.met)):
            for n, y in (("g", 1), ("d", -1)):
                plate("{}-plaque-{}".format(lev, n), pl.back(q, pl.out[:-1]), y * (pq.Y_IN + pair.t / 2), pair.t, [pl.back(q, h[:-1]) for h in pl.holes])
                for j, rib in enumerate(pl.edges()[:2] if lev == "sa-femur" else pl.edges()[:1]):
                    plate("{}-bourrelet-{}{}".format(lev, n, j), pl.back(q, rib), y * (pq.Y_IN + pq.PAD / 2), pq.PAD)
            for j, (_, at, _) in enumerate(pl.spacers):
                pin("{}-entretoise-{}".format(lev, j), v3(pl.back(q, at)), -pq.Y_IN, pq.Y_IN, pq.D_SP)
        tg = pair.tng
        plate("sa-femur-langue", tg.back(q, tg.out[:-1]), 0, T_TH, [tg.back(q, h[:-1]) for h in tg.holes])
        e_ = np.gradient(pair.loop, axis=0)
        e_ /= np.linalg.norm(e_, axis=1)[:, None]
        nn = np.column_stack([e_[:, 1], -e_[:, 0]])
        nn *= -np.sign((nn * (pair.tng.line.mean(0) - pair.loop)).sum(1))[:, None]                        # dehors de l'anse
        z_ = slice(4, 36)
        plate("sa-femur-bourrelet-l", tg.back(q, np.vstack([(pair.loop + (T_W + 7) * nn)[z_], (pair.loop + (T_W - 4) * nn)[z_][::-1]])), 0, 44)
        a = d_.ang0 + np.radians(np.linspace(*d_.phi, 40))
        ring = lambda o, a=a: list(st.to_world(q, d_.C_f - (c.R_ARC - o) * np.column_stack([np.cos(a), -np.sin(a)])))
        if not POLE:
            plate("sa-femur-gorge-fond", ring(4.4) + ring(9.5)[::-1], 0, 19)
            R_NECK = lambda ph: c.R_ARC * math.radians(NECK - ph)              # distance au col, le long de la gorge
            high = d_.ang0 + np.radians(np.linspace(NECK, d_.phi[1], 12))
            for n, y in (("g", 7.5), ("d", -7.5)):
                plate("sa-femur-gorge-joue-" + n, ring(-4.0, high) + ring(4.4, high)[::-1], y, 4)
            edge = lambda x: float(funnel(x)) + (4.5 + 3.5 * min(1, x / 60) + D_RIM / 2) / math.cos(math.radians(SWAY) if x > 30 else 0)

            put = lambda x, o: ring(o, np.array([d_.ang0 + math.radians(NECK) - x / c.R_ARC]))[0]
            x_ = np.concatenate([np.linspace(0, 40, 7), np.linspace(40, R_NECK(d_.phi[0]), 9)[1:]])
            for n, y in (("g", 1), ("d", -1)):
                at_ = [v3(put(x, 1.0 - climb(x, funnel(x)) - 7 * min(1, x / 60)), y * edge(x)) for x in x_]
                for j, (u, v) in enumerate(zip(at_[:-1], at_[1:])):
                    bar("sa-femur-rampe" if (n, j) == ("g", 0) else "sa-femur-rampe-lisse-{}{}".format(n, j), u, v, D_RIM)
                    if j:
                        ball("sa-femur-rampe-lisse-{}{}r".format(n, j), u, D_RIM)
                ball("sa-femur-rampe-lisse-{}bout".format(n), at_[-1], D_RIM + 2)
            for j, (x, dia) in enumerate(RIBS):                                # traverses rondes en U, d'un bord à l'autre
                ys = np.linspace(0, float(funnel(x)), 6)
                pts = [(b_, 4.4 + dia / 2 - climb(x, b_)) for b_ in ys]
                tip_ = (edge(x), 1.0 - climb(x, funnel(x)) - 7)
                pts += [(.35 * pts[-1][0] + .65 * tip_[0], .75 * pts[-1][1] + .25 * tip_[1]), tip_]
                for n, y in (("g", 1), ("d", -1)):
                    for m_, (u, v) in enumerate(zip(pts[:-1], pts[1:])):
                        bar("sa-femur-rampe-u{}{}{}".format(j, n, m_), v3(put(x, u[1]), y * u[0]), v3(put(x, v[1]), y * v[0]), dia)
                        ball("sa-femur-rampe-u{}{}{}r".format(j, n, m_), v3(put(x, v[1]), y * v[0]), dia)
            d.call("solid.combine", name="sa-femur-rampe-union", operation="join", target="sa-femur-rampe", tools=[w for w in dw.bodies(d) if w.startswith("sa-femur-rampe-")])
        pin("sa-femur-attache", v3(q["J"]), -80, 80, 16)
        phi = math.degrees((p["free"][i] - c.FREE) / c.R_ARC)               # contact du filin sur la gorge, depuis la croisière
        hook = m["hook"]
        if not POLE:
            pts = ring(0.0, d_.ang0 + np.radians(np.linspace(phi + .6, d_.phi[1], 9)))
            for j, (u, v) in enumerate(zip(pts[:-1], pts[1:])):
                bar("sa-femur-filin-{}".format(j), v3(u), v3(v), 7)
            pin("sa-brin-contact", v3(q["trolley"]), -5, 5, 8)
            ball("sa-filin-point", v3(q["trolley"]), 5)
            bar("sa-corde-brin", v3(q["trolley"]), hook, 7)
        ball("sa-femur-bille", wing.J, 2 * R_BALL)                         # serrée sur l'axe du bras ; la bague de l'aile tourne dessus
        ball("sa-cardan-point", wing.J, 8)                                 # pièces de calcul, noyées dans la bille
        ball("sa-rotule-point", wing.J, 6)
        wing.bodies(d, bar)
        # ---- pilote
        if man:
            side = m["shl"] - m["shr"]
            side /= np.linalg.norm(side)
            bar("pi-tronc-bassin", m["hip"] - 85 * side, m["hip"] + 85 * side, 190)
            bar("pi-tronc-dos", m["hip"] + .15 * (m["chest"] - m["hip"]), m["chest"], 250)
            bar("pi-tronc-epaules", m["shr"], m["shl"], 110)
            ball("pi-tronc-tete", m["head"], 220)
            if not POLE:
                bar("pi-tronc-boucle", m["hip"] + .3 * (m["chest"] - m["hip"]), hook, 30)
            toe, limbs = hm.TOE, hm.joints(hm.body(m, hm.TOE))
            for o_ in sorted({(q_[2], q_[3]) for q_ in limbs if q_[2][-1] in "12"}):      # pièces de calcul entre deux pivots, cachées dans les membres
                ball(o_[0] + "-point", m[o_[1]], 16)
            ball("pi-crochet-1-point", hook, 16)
            if not board:
                ball("pi-appui-g-1-point", m["ankl"], 16)
            ball("pi-crochet-2-point", hook, 14)
            if REAR_FREE:
                ball("pi-appui-d-1-point", m["ankr"], 16)
                ball("pi-appui-d-2-point", m["ankr"], 14)
            for n, z in (("g", "l"), ("d", "r")):
                for nm, a_, b_, dia in (("cuisse", "hip", "kn", 150), ("jambe", "kn", "ank", 104), ("bras", "sh", "el", 90), ("avbras", "el", "ha", 70)):
                    bar("pi-{}-{}-os".format(nm, n), m[a_ + z], m[b_ + z], dia)
                ball("pi-jambe-{}-genou".format(n), m["kn" + z], 116)
                e = hm.foot_axis(toe[z], z)
                up__ = np.cross(e, hm.unit(np.cross([0, 0, 1.0], e)))      # dessus du pied
                o = m["ank" + z] + (45 - s.Z["ankle"]) * up__
                if hm.HEEL.get(z):                                          # télémark : talon levé, orteils à plat devant l'appui
                    bar("pi-pied-{}-os".format(n), o - 80 * e, o + 130 * e, 88)
                    b_ = o + 130 * e - 45 * up__ + [0, 0, 26]
                    bar("pi-pied-{}-orteils".format(n), b_, b_ + 75 * np.array([math.cos(toe[z]), math.sin(toe[z]), 0]), 50)
                else:
                    bar("pi-pied-{}-os".format(n), o - 80 * e, o + 200 * e, 88)
        else:
            plate("sa-sol-plan", [(-2600, GROUND - 20), (2600, GROUND - 20), (2600, GROUND), (-2600, GROUND)], 0, 8000)
        if EXTRA:
            EXTRA(d, st, q, bar, plate, across, ball, board)
        # ---- esquisses de calcul : loi du tibia, came de lacet
        be, bb = np.degrees(p["alp"]), p["b"]
        o_ = np.argsort(be)
        a0 = math.atan2(*q["tib"])
        at = lambda w, ln: q["A"] + ln * np.array([math.sin(a0 + math.radians(w - be[i])), math.cos(a0 + math.radians(w - be[i]))])
        def beyond(ys):
            """Profil prolongé en droite de 4 deg à chaque bout : aucune pose sur un coin de la came."""
            xs, ys = be[o_], ys[o_]
            g0, g1 = (ys[1] - ys[0]) / (xs[1] - xs[0]), (ys[-1] - ys[-2]) / (xs[-1] - xs[-2])
            return lambda w: np.interp(w, xs, ys) + g0 * np.minimum(np.asarray(w) - xs[0], 0) + g1 * np.maximum(np.asarray(w) - xs[-1], 0)
        lo_, hi_ = be.min() - 4, be.max() + 4
        ws, fb = np.linspace(lo_, hi_, 120), beyond(bb)
        loi = [at(w, fb(w)) for w in ws]
        loi += [at(hi_ + v * (360 - hi_ + lo_), fb(hi_) + (fb(lo_) - fb(hi_)) * (1 - math.cos(math.pi * v)) / 2) for v in np.linspace(0, 1, 120)[1:-1]]
        sketch("sa-meta-loi", loi, 0)
        # genou selon la cheville : came de calcul, 1 mm par degré, et suiveur caché dans un tube du tibia
        kd = np.degrees(p["kap"])
        fk = beyond(kd)
        rk = lambda w: 60 + fk(w) - kd.min()
        lien = [at(w, rk(w)) for w in ws] + [at(hi_ + v * (360 - hi_ + lo_), rk(hi_) + (rk(lo_) - rk(hi_)) * (1 - math.cos(math.pi * v)) / 2) for v in np.linspace(0, 1, 120)[1:-1]]
        sketch("sa-meta-lien", lien, 0)
        r_k = float(rk(be[i]))
        bar("sa-lien-doigt", A + r_k * t + 44 * Y, A + (r_k + 6) * t + 44 * Y, 4)
        w = np.radians(np.arange(-A_LAW, A_LAW + .1, A_STEP))
        rc = lambda a: 14 + lift(math.degrees(a))
        cam = [(rc(a) * math.cos(a), rc(a) * math.sin(a)) for a in w]
        cam += [(rc(w[-1]) * math.cos(a), rc(w[-1]) * math.sin(a)) for a in np.linspace(math.radians(A_LAW), 2 * math.pi - math.radians(A_LAW), 60)[1:-1]]
        d.call("sketch.create", plane={"origin": [0, 0, Z_V + 10], "x_dir": X3, "y_dir": Y3}, name="sa-tourelle-loi")
        d.call("sketch.line", points=[fl(v) for v in cam], closed=True)
        d.call("sketch.finish")
        bar("sa-suiveur-doigt", (14, 0, Z_V + 10), (18, 0, Z_V + 10), 3)
        # pivots rangés avec la pièce qui les porte
        comps = ("sa-pont", "sa-roue", "sa-pied", "sa-levee", "sa-suiveur", "sa-tourelle", "sa-noix", "sa-meta", "sa-bas", "sa-lien", "sa-haut", "sa-femur", "sa-brin", "sa-filin", "sa-corde", "sa-cardan", "sa-rotule", "sa-aile") + ((("pi-tronc",) + \
            tuple("pi-{}-{}".format(a, n) for n in "gd" for a in ("cuisse", "jambe", "bras", "avbras", "pied")) + tuple(sorted({q_[2] for q_ in limbs if q_[2][-1] in "12"})) + ("pi-crochet-1", "pi-crochet-2") + (() if board else ("pi-appui-g-1",)) + (("pi-appui-d-1", "pi-appui-d-2") if REAR_FREE else ())) if man else ("sa-sol",))
        comps = comps if board else comps[2:]
        if POLE:
            comps = tuple(n for n in comps if n not in ("sa-brin", "sa-filin", "sa-corde")) + POLE_PARTS
        for n in comps:
            dw.to_component(d, n, n, n in ("sa-pont", "sa-pied", "sa-sol"))
        for host, names in ((("sa-roue", ("sa-pivot-bras",)),) if board else ()) + ((("sa-tourelle", ("sa-pivot-gite-av", "sa-pivot-gite-ar")),) if ROLL_MAX else ()) + (("sa-noix", ("sa-pivot-bascule-g", "sa-pivot-bascule-d")), ("sa-meta", ("sa-pivot-cheville-g", "sa-pivot-cheville-d")), ("sa-femur", ("sa-pivot-genou",))):
            d.call("component.move_features", features=[x for n in names for x in dw.features(d, n)], component=host)
        bad = []

        def joint(kind, name, a, b, at, z, x, lim=None, index=0):
            e = lambda o: {"occurrence": o, "point": fl(at), "z": fl(z), "x": fl(x)}
            r = d.call("joint.create", type=kind, name=name, a=e(a), b=e(b), flip=True)
            bad.extend(r.get("conflicts") or [])
            if lim:
                d.call("joint.limits", joint=name, index=index, min=float(min(lim[0], 0)), max=float(max(lim[1], 0)))
        R = st.r - st.r[:, i:i + 1]                                        # cheville, genou, bras, bascule : deg depuis la pose dessinée
        th = float(st.r[3, i])
        span = math.degrees(2 * c.SWING_A)
        if board:
            joint("revolute", "sa-bras-roue", "sa-pont", "sa-roue", v3(c.WHEEL_PIVOT), Y3, X3, (-span * (WHEEL_MAX - wheel), span * wheel))
        joint("slider", "sa-montee", "sa-pied", "sa-levee", (0, 0, Z_V), Z3, X3, (0, lift(YAW_MAX) + .05))
        joint("revolute", "sa-lacet", "sa-levee", "sa-tourelle", (0, 0, Z_V + 10), Z3, X3, (-YAW_MAX, YAW_MAX))
        joint("slider", "sa-suivi", "sa-levee", "sa-suiveur", (14, 0, Z_V + 10), X3, Y3)
        if ROLL_MAX:
            joint("revolute", "sa-gite", "sa-tourelle", "sa-noix", (0, 0, Z_ROLL), X3, Y3, (-ROLL_MAX, ROLL_MAX))
        else:
            joint("rigid", "sa-gite", "sa-tourelle", "sa-noix", (0, 0, Z_ROLL), X3, Y3)
        joint("revolute", "sa-bascule", "sa-noix", "sa-meta", (0, 0, 0), Y3, X3, (-15 + th, 10 + th))       # + vers l'avant
        joint("revolute", "sa-cheville", "sa-meta", "sa-bas", A, Y3, X3, (R[0].min(), R[0].max()))
        joint("slider", "sa-tiges", "sa-bas", "sa-haut", K, t, Y3)
        joint("revolute", "sa-genou", "sa-haut", "sa-femur", K, Y3, X3)
        d.call("joint.cam", a="sa-cheville", b="sa-tiges", profile={"sketch": "sa-meta-loi"}, tip={"occurrence": "sa-haut:1", "point": fl(K)})
        joint("slider", "sa-lien-genou", "sa-bas", "sa-lien", A + r_k * t, t, Y3)
        d.call("joint.cam", a="sa-cheville", b="sa-lien-genou", profile={"sketch": "sa-meta-lien"}, tip={"occurrence": "sa-lien:1", "point": fl(A + r_k * t)})
        d.call("joint.motion_link", a="sa-lien-genou", b="sa-genou", ratio=-1.0)
        d.call("joint.cam", a="sa-lacet", b="sa-suivi", profile={"sketch": "sa-tourelle-loi"}, tip={"occurrence": "sa-suiveur:1", "point": [14.0, 0.0, float(Z_V + 10)]})
        d.call("joint.motion_link", a="sa-suivi", b="sa-montee", ratio=1.0)
        if POLE:
            POLE(st, q, i, m, joint, phi)
        else:
            e = (v3(q["trolley"]) - hook) / np.linalg.norm(v3(q["trolley"]) - hook)
            joint("revolute", "sa-roulage", "sa-femur", "sa-brin", v3(st.to_world(q, d_.C_f)), Y3, X3, (-9.5 - phi, 16.0 - phi))
            joint("slider", "sa-enroule", "sa-brin", "sa-filin", v3(q["trolley"]), -e, Y3)
            d.call("joint.motion_link", a="sa-roulage", b="sa-enroule", ratio=c.R_ARC * math.pi / 180)
            far = float(np.linalg.norm(hook - v3(q["trolley"]))) + c.R_ARC * math.radians(NECK - phi) - R_BEND * math.tan(math.radians(SWAY) / 2)
            k_ = v3(ring(-10.0, np.array([d_.ang0 + math.radians(phi)]))[0]) - v3(ring(0.0, np.array([d_.ang0 + math.radians(phi)]))[0])
            k_ /= np.linalg.norm(k_)                                           # du fond de la gorge vers le filin
            joint("revolute", "sa-devers", "sa-filin", "sa-corde", hook + far * e, math.cos(TILT) * k_ - math.sin(TILT) * e, Y3, (-SWING, SWING_R))      # + : vers la droite      # surface déroulée : le filin part droit depuis le col
        if man:
            joint("revolute", "pi-crochet-tangage", ("sa-selle" if "sa-selle" in POLE_PARTS else "sa-barre") if POLE else "sa-corde", "pi-crochet-1", hook, Y3, X3, (-35, 35))      # [H] tronc autour du crochet : penché, gîté, tourné
            joint("revolute", "pi-crochet-gite", "pi-crochet-1", "pi-crochet-2", hook, X3, Y3, (-30, 30))
            joint("revolute", "pi-crochet-lacet", "pi-crochet-2", "pi-tronc", hook, Z3, X3, (-45, 45))
        joint("revolute", "sa-aile-tangage", "sa-femur", "sa-cardan", wing.J, Y3, X3, (-(R[2].max()) - 20, -(R[2].min()) + 20))
        if WING_ROLL:
            joint("revolute", "sa-aile-gite", "sa-cardan", "sa-rotule", wing.J, wing.a, Y3, (-WING_ROLL, WING_ROLL))
        else:                                                               # st38 : l'aile ne gîte plus seule
            joint("rigid", "sa-aile-gite", "sa-cardan", "sa-rotule", wing.J, wing.a, Y3)
        joint("revolute", "sa-aile-lacet", "sa-rotule", "sa-aile", wing.J, wing.n, Y3, (-WING_YAW, WING_YAW))
        for n, z in (("g", "l"), ("d", "r")) if man else ():
            up_ = float(m["ank" + z][2] - s.DECK - s.Z["ankle"] - hm.RISE.get(z, 0.0))
            if not board:                                                   # assemblage : pieds libres à plat sur la planche, Steven les place à la souris
                base = ground
                if n == "g":                                                # le pied avant se lève aussi : debout, la jambe est un peu courte
                    joint("slider", "pi-leve-g", ground, "pi-appui-g-1", m["ank" + z], Z3, X3, (-up_, 150 - up_))
                    base = "pi-appui-g-1"
                joint("planar", "pi-appui-" + n, base, "pi-pied-" + n, m["ank" + z], Z3, X3)
                # avant / arrière (mm), côté (mm), pivotement (deg) ; pied arrière : des deux côtés de la roue
                for j_, (lo_, hi_) in enumerate(((-300, 300), (-120, 250), (-75, 105)) if n == "g" else ((-500, 500), (-200, 550), (-90, 135))):
                    d.call("joint.limits", joint="pi-appui-" + n, index=j_, min=lo_, max=hi_)
            elif REAR_FREE and n == "d":                                    # hauteur, glisse à plat et pivot, puis talon qui se lève autour de l'avant du pied
                t_ = hm.TOE[z]
                ex, ey = [math.cos(t_), math.sin(t_), 0.0], [-math.sin(t_), math.cos(t_), 0.0]
                joint("slider", "pi-leve-d", ground, "pi-appui-d-1", m["ank" + z], Z3, X3, (-up_, 300 - up_))
                joint("planar", "pi-appui-d", "pi-appui-d-1", "pi-appui-d-2", m["ank" + z], Z3, X3)
                for j_, (lo_, hi_) in enumerate(((-800, 500), (-300, 750), (-180, 180))):
                    d.call("joint.limits", joint="pi-appui-d", index=j_, min=lo_, max=hi_)
                joint("revolute", "pi-talon-d", "pi-appui-d-2", "pi-pied-d", m["ank" + z] + 130 * hm.foot_axis(t_, z) - s.Z["ankle"] * np.cross(hm.foot_axis(t_, z), ey), ey, ex, (-hm.HEEL.get(z, 0.0), 65 - hm.HEEL.get(z, 0.0)))
            else:
                joint("slider", "pi-appui-" + n, PEG if PEG and n == "g" else ground, "pi-pied-" + n, m["ank" + z], Z3, X3, (-up_, 150 - up_))
        slides = []
        for nm, a_, b_, w, ax, z0, z1, v, lim in limbs if man else ():          # articulations du corps : valeur lue = angle depuis la position anatomique
            e = lambda o, x: {"occurrence": o, "point": fl(m[w]), "z": fl(ax), "x": fl(x)}
            r = d.call("joint.create", type="cylindrical" if nm.startswith("pi-prise") else "revolute", name=nm, a=e(a_, z0), b=e(b_, z1), flip=True, values=[float(v)] + [0.0] * nm.startswith("pi-prise"))
            bad.extend(r.get("conflicts") or [])
            if lim:
                d.call("joint.limits", joint=nm, index=0, min=float(lim[0]), max=float(lim[1]))
            if nm.startswith("pi-prise"):                                      # le poing glisse sur la barre (demande de Steven), butée à 45 mm des bouts
                ends = sorted(float((np.asarray(w_, float) - m[w]) @ ax) for w_ in wing.half[nm[-1]]["bar"])
                off = max(float(np.linalg.norm(np.cross(np.asarray(w_, float) - m[w], ax))) for w_ in wing.half[nm[-1]]["bar"])
                d.call("joint.limits", joint=nm, index=1, min=-(ends[1] - 45), max=-(ends[0] + 45))      # la valeur déplace l'aile : signe contraire à celui de la main
                slides.append((nm, off, round(-ends[0] - 45), round(ends[1] - 45)))
        if man:
            ck.true(nom + " : mains coulissantes sur les barres", len(slides) == 2 and all(q_[1] < 1 and min(q_[2:]) > 0 for q_ in slides), " ; ".join("{} : {} mm d'un cote, {} mm de l'autre".format(q_[0], *q_[2:]) for q_ in slides))
            got = {q_["name"]: q_["values"][0]["value"] for q_ in d.call("joint.list")["joints"] if q_["values"]}
            out_ = {q_[0]: round(got[q_[0]], 1) for q_ in limbs if abs(got[q_[0]] - q_[7]) > .1 or (q_[8] and not q_[8][0] - .1 <= q_[7] <= q_[8][1] + .1)}
            ck.true(nom + " : articulations dans les amplitudes humaines", not out_, str(out_) if out_ else "{} pivots lus comme calcules ; jeu des membres au siege {:.0f} mm".format(len(limbs), min(v[1] for v in st.fit.values())))
        ck.true(nom + " : liaisons sans conflit", not bad, str(bad)[:200])
        names = list(dw.bodies(d))
        for n, pre, col in (() if man else (("sol", "sa-sol", "#B8AD94"),)) + (("pont", "sa-pont", "#C8CCD0"), ("roue", "sa-roue", "#3A3D42"), ("acier", ("sa-pied", "sa-levee", "sa-pivot", "sa-haut", "sa-bas-tube", "sa-bas-chape", "sa-roue-bras", "sa-roue-axe", "sa-roue-jante"), "#8A9099"), ("tour", "sa-tourelle", "#D9822B"), ("noix", "sa-noix", "#7A2FB5"),
                            ("plq", ("sa-femur-plaque", "sa-meta-plaque", "sa-femur-langue"), "#5FA8A0"), ("bour", ("sa-femur-bourrelet", "sa-meta-bourrelet"), "#30343A"), ("entr", ("sa-femur-entretoise", "sa-meta-entretoise"), "#B8BEC4"), ("lame", "sa-bas-lame", "#E0A020"),
                            ("came", ("sa-noix-came", "sa-femur-came", "sa-meta-poulie", "sa-meta-joue"), "#209040"), ("cable", tuple(x + "-cable" for x in ("sa-noix", "sa-pied", "sa-meta", "sa-bas", "sa-femur")), "#D02020"), ("filin", ("sa-filin", "sa-corde", "sa-femur-filin", "sa-brin"), DARK), ("gorge", ("sa-femur-gorge", "sa-femur-rampe"), "#E07A1F"),
                            ("pi", "pi-", "#E8A878"), ("toile", "sa-aile-toile", "#7FB2E5"), ("tubes", ("sa-aile-a", "sa-aile-b", "sa-aile-c", "sa-aile-j", "sa-aile-l", "sa-aile-q", "sa-aile-tube"), "#174A8B")):
            if any(x.startswith(pre) for x in names):
                d.call("appearance.assign", bodies=[x for x in names if x.startswith(pre)], color=col, name="sa-c-" + n)
        d.call("browser.visibility", items=["sa-meta-loi", "sa-meta-lien", "sa-tourelle-loi"], visible=False)
        (CHECK or (extra_check if man else lie_check))(d, ck, nom, st, i, R, wheel, span)
        if shot:
            for vue, cam_ in VIEWS:
                d.tool("screenshot", path=os.path.join(k.OUT_DIR, "{}_{}{}.png".format(TAG, nom, vue)), source="model", width=900, height=1000, camera=cam_)
        if save and not ck.failures:
            out = OUT if nom == "croisiere" else OUT.replace(".sc", "-{}.sc".format(nom))
            d.call("file.save", path=out)
            print("modele : " + out)


def clash(d, names=None):
    names, found = names or list(dw.bodies(d)), []
    knob, ring = "sa-femur-bille", "sa-aile-bague"                         # même centre, jeu constant de 0,3 mm dans toute position : seule paire non recalculée (30 s)
    rest = [n for n in names if n != knob]
    for some, others in [(rest, rest)] + ([([knob], [n for n in rest if n != ring])] if knob in names else []):
        r = d.call("inspect.interference", bodies=some, against=others, skip_within="occurrence", limit=400)
        if r["truncated"] or r["pairs_not_checked"] or r["budget_exceeded"]:
            raise RuntimeError("controle de collision incomplet")
        found += r["interferences"]
    return sorted({"{} / {} ({:.1f})".format(*sorted((j["a"], j["b"])), float(j.get("volume", j.get("volume_mm3", 0)) or 0)) for j in found if not allowed(j["a"], j["b"])})


def lying(st, i, R):
    """Aile couchée, sans pilote : gîte jusqu'aux butées des deux côtés, siège haut et bas, aile gîtée sur le bras, lacet."""
    seat = lambda j: {"sa-cheville": R[0, j], "sa-bascule": -R[3, j], "sa-roulage": 0.0, "sa-aile-tangage": -R[2, j]}
    W_ = WING_ROLL
    out = [("depart", {**seat(i), "sa-gite": 0.0, "sa-aile-gite": 0.0, "sa-lacet": 0.0})]
    out += [("gite", {"sa-gite": v}) for v in (20, 40, 50, LIE, 65, ROLL_MAX, 0, -20, -40, -50, -LIE, -65, -ROLL_MAX)]
    out += [("gite, aile et lacet", {"sa-gite": g_, "sa-aile-gite": a_, "sa-lacet": l_}) for g_, a_, l_ in ((-ROLL_MAX, W_, 10), (-ROLL_MAX, -W_, -10), (ROLL_MAX, W_, 10), (ROLL_MAX, -W_, -10))]
    out += [("gite, siege", {**seat(j), "sa-gite": g_, "sa-aile-gite": 0.0, "sa-lacet": 0.0}) for j, g_ in ((60, 60), (60, ROLL_MAX), (60, -ROLL_MAX), (0, -ROLL_MAX), (0, ROLL_MAX))]
    return out + [("retour", {**seat(i), "sa-gite": 0.0})]


def lie_check(d, ck, nom, st, i, R, wheel, span):
    """Pose « couchee » : enregistre le mouvement, contrôle la gîte seule, puis laisse l'aile couchée."""
    seq = lying(st, i, R)
    last, keys = {}, {n: [] for n in JOINTS if not n.startswith("pi-")}
    for a, (_, v) in enumerate(seq):
        last.update(v)
        for n in keys:
            keys[n].append([a, float(last.get(n, 0.0))])
    d.call("motion.study", name="mouvement", steps=len(seq) - 1, keys=[{"joint": n, "points": v} for n, v in keys.items()])
    for v in (ROLL_MAX, -ROLL_MAX, LIE):
        d.call("joint.drive", joint="sa-gite", value=float(v))
        got = {q["name"]: q["values"][0]["value"] for q in d.call("joint.list")["joints"] if q["values"]}
        ck.true("{} : gite {:+.0f} deg, montee et lames inchangees".format(nom, v), abs(got["sa-gite"] - v) < .05 and abs(got["sa-montee"]) < .01 and abs(got["sa-tiges"]) < .01)
    bad = clash(d)
    ck.true(nom + " : aile couchee a {:.0f} deg, aucune collision, sol compris".format(LIE), not bad, "; ".join(bad)[:1200])
    lo = min(b["bbox"]["min"][2] for n, b in dw.bodies(d).items() if n.startswith("sa-aile"))
    ck.true(nom + " : bout d'aile au ras du sol", 0 <= lo - GROUND < 150, "{:.0f} mm".format(lo - GROUND))
    ck.true(nom + " : le cable garde sa longueur en gite", max(abs(slack(v)) for v in range(0, int(ROLL_MAX) + 1, 5)) < .5, "{:.2f} mm au plus".format(max(abs(slack(v)) for v in range(0, int(ROLL_MAX) + 1, 5))))


def slack(phi, r_=8.5, low=50.0):
    """Allongement (mm) du câble quand la fourche gîte de phi : il s'enroule sur le galet, puis descend au centre du fût."""
    w = math.radians(phi)
    o = np.array([r_ * math.cos(w) + ROLLER * math.sin(w), -r_ * math.sin(w) + ROLLER * math.cos(w)])
    e0, p0 = ROLLER * np.array([math.sin(w), math.cos(w)]), np.array([0.0, -low])
    v = o - p0
    D = math.hypot(*v)
    a, tl = math.atan2(v[1], v[0]) + math.asin(r_ / D), math.sqrt(D * D - r_ * r_)
    q = p0 + tl * np.array([math.cos(a), math.sin(a)])
    n0, n1 = (q - o) / r_, (e0 - o) / r_
    turn = -math.atan2(n0[0] * n1[1] - n0[1] * n1[0], n0 @ n1)
    return (tl + r_ * turn if turn > 0 else float(np.hypot(*(e0 - p0)))) - ROLLER - low


def program(st, i, R, wheel, span):
    """Mouvement enregistré, depuis la pose dessinée : [(nom, {liaison: valeur})], une ligne par pas."""
    ph = np.degrees((st.p["free"] - c.FREE) / c.R_ARC)
    # rotation des hanches des postures calculées : il place les genoux, qui sinon dérivent vers la patte
    js = sorted({*range(0, 61, 4), i})
    poses = [{"pi-{}-{}".format(q_[0], w_[-1]): q_[4] for w_, sq in hm.body(st.rider(j_)[0], hm.TOE).items() for q_ in sq} for j_ in js]
    hips = {n_: [q_[n_] for q_ in poses] for n_ in GUIDE}
    heel = lambda j, z: hm.heel(c.rider(st.p, j)["hip" + {"l": "f", "r": "b"}[z]], z, s.Z, s.DECK) - hm.heel(c.rider(st.p, i)["hip" + {"l": "f", "r": "b"}[z]], z, s.Z, s.DECK)
    lean = lambda j: math.degrees(math.atan2(*(np.asarray(st.p["tan"][j]) - st.p["hook"][j])))      # direction du filin dans le plan
    seat = lambda j: {"sa-cheville": R[0, j], "sa-bascule": -R[3, j], "sa-roulage": ph[j] - ph[i], "sa-aile-tangage": -R[2, j], "pi-crochet-tangage": lean(i) - lean(j), "pi-appui-g": heel(j, "l"), "pi-appui-d": heel(j, "r"), **{n: float(np.interp(j, js, v)) for n, v in hips.items()}}      # le pilote garde le tronc droit et les pieds posés
    run = lambda a, b, n: [int(round(v)) for v in np.linspace(a, b, n)]
    up = lambda u: {"sa-bras-roue": -span * (u - wheel)}
    out = [("depart", {**seat(i), **up(wheel)})]
    out += [("descente", {**seat(j), **up(wheel if wheel < .4 else 0)}) for j in run(i, 60, 10)[1:]] + [("remontee", seat(j)) for j in run(60, 0, 13)[1:]]
    out += [("saut, roue", {**seat(0), **up(u)}) for u in (.25, .4, .55, WHEEL_MAX, .4, 0)] + [("retour", {**seat(j), **up(wheel)}) for j in run(0, i, 4 if i < 30 else 13)[1:]]
    out += [("lacet", {**seat(i), "sa-lacet": v}) for v in (5, 10, 0, -10, 0)] + [("gite", {**seat(i), "sa-gite": v}) for v in (-8, -15, 0, 8, 15, 0)]
    out += [("gite de l'aile", {**seat(i), "sa-aile-gite": v}) for v in (-5, -WING_ROLL, 0, WING_ROLL, 0)]
    out += [("aile gitee, siege bas", {**seat(j), "sa-aile-gite": v}) for j, v in ((45, 0), (45, -WING_ROLL), (45, WING_ROLL), (60, WING_ROLL), (60, -WING_ROLL), (45, 0), (i, 0))]
    Y_ = WING_YAW
    out += [("lacet de l'aile", {**seat(i), "sa-aile-lacet": v}) for v in (Y_ / 2, Y_, 0, -Y_, 0)]
    out += [("aile en biais", {"sa-aile-gite": a_, "sa-aile-lacet": b_}) for a_, b_ in ((10, 10), (10, -10), (-10, -10), (-10, 10), (0, 0))]
    # pilote aux articulations humaines : vers la droite la cuisse gauche entre dans la patte, debout ou assis bas le corps bloque
    out += [("filin de cote", {**seat(i), "sa-devers": v}) for v in (-4, -8, -12, -6, 0)]
    out += [("bascule seule", {**seat(i), "sa-bascule": v}) for v in (-4, 0, 3, 0)]
    if i > 50:                                                            # accroupi : hauteur du siège et roue seulement, lacet et gîte non vérifiés si bas
        out = [w for w in out if w[0] in ("depart", "descente", "remontee", "saut, roue", "retour")]
    return out


GUIDE = ("pi-hanche-rotation-g", "pi-hanche-rotation-d")
JOINTS = ("sa-cheville", "sa-bascule", "sa-roulage", "sa-aile-tangage", "sa-bras-roue", "sa-lacet", "sa-gite", "sa-aile-gite", "sa-aile-lacet", "sa-devers", "pi-crochet-tangage", "pi-appui-g", "pi-appui-d") + GUIDE


def extra_check(d, ck, nom, st, i, R, wheel, span):
    bad = clash(d)
    ck.true(nom + " : aucune collision", not bad, "; ".join(bad)[:1500])
    seq = own(program(st, i, R, wheel, span), nom)
    last, keys = {}, {n: [] for n in own([("", dict.fromkeys(JOINTS, 0))], nom)[0][1]}
    for a, (_, v) in enumerate(seq):
        last.update(v)
        for n in keys:
            keys[n].append([a, float(last.get(n, 0.0))])
    d.call("motion.study", name="mouvement", steps=len(seq) - 1, keys=[{"joint": n, "points": v} for n, v in keys.items()]
           + [{"joint": "pi-appui-" + n_, "index": j_, "points": [[0, 0.0], [len(seq) - 1, 0.0]]} for n_ in "gd" for j_ in (range(3) if nom == BARE else ())]
           + [{"joint": "pi-prise-" + n_, "index": 1, "points": [[0, 0.0], [len(seq) - 1, 0.0]]} for n_ in "gd"])      # pieds libres : tenus à leur place dessinée pendant le mouvement enregistré
    back = d.call("edit.checkpoint")["checkpoint"]
    val = lambda: {q["name"]: [w["value"] for w in q["values"]] for q in d.call("joint.list")["joints"]}

    now_ = [0]

    def goto(a):
        """Avance pas à pas, comme le mouvement joué : un saut de plusieurs pas coince les jambes sur leurs butées."""
        for w in range(now_[0] + 1, a + 1):
            d.call("motion.play", study="mouvement", step=w)
        now_[0] = a

    def where(occ, at):
        w = np.array(d.call("occurrence.properties", occurrence=occ + ":1")["placement"]["world"]["matrix"], float)
        return w[:3, :3] @ np.array([at[0], at[1] if len(at) == 3 else 0.0, at[-1]], float) + w[:3, 3]
    p, q0, err = st.p, st.q(i), {}
    plane = lambda v: np.array([v[0], 0, v[1]], float)
    for a, j in ((9, 60), (21, 0)):
        goto(a)
        for occ, was, now in (("sa-haut", q0["K"], p["K"][j]), ("sa-femur", q0["J"], p["J"][j]), ("sa-corde", p["hook"][i], p["hook"][j])):
            err[occ] = max(err.get(occ, 0), float(np.linalg.norm(where(occ, was) - plane(now))))
    ck.true(nom + " : modele = etude, accroupi et debout", err["sa-haut"] < 1 and max(err.values()) < 2, "ecarts mm : genou {:.2f}, attache de l'aile {:.1f}, crochet {:.1f}".format(*(err[w] for w in ("sa-haut", "sa-femur", "sa-corde"))))
    if nom != BARE:
        goto(25)
        ck.true(nom + " : roue a sa butee (65 %), pilote debout", abs(where("sa-roue", c.axle(wheel))[2] - c.axle(WHEEL_MAX)[1]) < .5, "axe de roue {:.0f} mm au-dessus du pont".format(where("sa-roue", c.axle(wheel))[2] - s.DECK))
    if any(w == "lacet" for w, _ in seq):
        n0 = [a for a, (w, _) in enumerate(seq) if w == "lacet"][0]
        for a, y in ((n0 + 1, 10), (n0 + 3, -10)):
            goto(a)
            v = val()
            ck.true("{} : lacet {:+d} deg, le pied monte".format(nom, y), abs(v["sa-lacet"][0] - y) < .05 and abs(v["sa-montee"][0] - lift(y)) < .15, "{:.2f} mm (attendu {:.2f})".format(v["sa-montee"][0], lift(y)))
        n0 = [a for a, (w, _) in enumerate(seq) if w == "gite"][0]
        got = []
        for a, y in ((n0 + 1, -15), (n0 + 4, 15)):
            goto(a)
            v = val()
            got.append(v["sa-gite"][0])
            ck.true("{} : gite {:+d} deg, montee et lames inchangees".format(nom, y), abs(v["sa-gite"][0] - y) < .05 and abs(v["sa-montee"][0]) < .01 and abs(v["sa-tiges"][0]) < .01, "gite {:.1f}".format(v["sa-gite"][0]))
    d.call("edit.restore_checkpoint", checkpoint=back)
    ck.true(nom + " : retour a la pose enregistree", max(float(np.linalg.norm(where(o, (0, 0)))) for o in ("sa-aile", "pi-tronc", "pi-pied-g", "sa-femur")) < .01)


def course(part, parts, nom="croisiere"):
    bad, n = {}, 0
    with dw.sc.headless(design=None, allow_paths=[k.OUT_DIR]) as d:
        d.call("doc.open", path=OUT if nom == "croisiere" else OUT.replace(".sc", "-{}.sc".format(nom)))
        names = list(dw.bodies(d))
        st = Study()
        i = int(np.argmin(abs(st.p["hip"] - POSES[nom][0])))
        R = st.r - st.r[:, i:i + 1]
        seq, want = lying(st, i, R) if nom == "couchee" else program(st, i, R, POSES[nom][3], math.degrees(2 * c.SWING_A)), []
        seq = own(seq, nom)
        for _, v in seq:
            want.append({**(want[-1] if want else {}), **v})
        for step in range(len(seq)):                                       # tous les pas dans l'ordre : la posture du pilote dépend du chemin
            r = d.call("motion.play", study="mouvement", step=step)
            if step % parts != part:
                continue
            found = [w for w in clash(d, names) if not ("sa-sol" in w and "sa-aile" in w and abs(want[step].get("sa-gite", 0)) > LIE)]       # au-delà, le sol arrête l'aile avant la butée
            v = {q["name"]: q["values"][0]["value"] for q in d.call("joint.list")["joints"] if q["values"]}
            found += ["{} a {:.1f} au lieu de {:.1f}".format(w, v[w], x) for w, x in want[step].items() if abs(v[w] - x) > .1]
            print("pas {} : {}".format(step, found or "ok"), flush=True)
            for w in found:
                bad.setdefault(w.split(" (")[0], []).append(step)
            n += 1
    print("part {} : {} pas, {}".format(part, n, bad or "sans collision"))
    return bad


if __name__ == "__main__":
    if "--course" in sys.argv:
        sys.exit(1 if course(int(sys.argv[2]), int(sys.argv[3]), *sys.argv[4:]) else 0)
    ck_ = dw.Checks()
    build(sys.argv[1], ck_, save="--sans" not in sys.argv)
    ck_.summary("st31_maquette")
