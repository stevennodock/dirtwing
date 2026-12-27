"""DirtWing — étude st30, noyau : BRAS EN S. Le filin du harnais est posé sur le haut du bras, bombé vers le pilote.

Demande de Steven (26 décembre 2026) : inverser la courbure du bras supérieur pour que le filin s'y appuie et que le
balancement du pilote soit bridé. Le rail et le chariot de st26 disparaissent : le filin s'enroule sur un arc de rayon R
porté par le fémur, et l'aile est attachée au bras (J). Croisière identique à st26 : même droite de filin, et J est posé
sur la droite de poussée de l'aile qui passe par P.
CONSTAT : st26 supposait une aile dont la poussée croît avec le choc. À poussée constante, la patte bascule vers le pilote
hors croisière, dans les deux versions. Ici la patte garde l'inclinaison de croisière et le moment repris au pied est chiffré.
[H] = hypothèse de Claude.
"""
import math

import numpy as np

import st26_core as s

R_ARC, FREE = 900.0, 540.0         # [H] rayon de l'arc ; brin libre en croisière, du crochet au premier contact (mm)
S_J = 211.0                        # [H] attache de l'aile, sous P le long de la poussée (mm) : aile à la même hauteur que dans st26
PHI = (-10.0, 18.0)                # [H] étendue de l'arc de part et d'autre du contact de croisière (deg)


class SDesign(s.Design):
    def __init__(self, pack, v, n=481, r_arc=R_ARC, free=FREE, s_j=S_J, phi=PHI):
        super().__init__(pack, v, n=n)
        self.r_arc, self.free0, self.phi = r_arc, free, phi
        rg, i = self.rig, self.ie
        self.F_rail, self.hp_rail = rg.F.copy(), rg.hp.copy()
        q = rg.pose(i, self.al)
        e = np.array([math.sin(self.als), math.cos(self.als)])
        self.hk0 = q["P"] - self.L * e
        c = self.hk0 + free * e + r_arc * np.array([e[1], -e[0]])
        ff = np.array([self.pull, s.LIFT]) / math.hypot(self.pull, s.LIFT)
        self.ang0 = self.als - self.fem_angle(q)                           # filin dans le repère du fémur, en croisière
        self.C_f, self.J_f = self.to_fem(q, c), self.to_fem(q, q["P"] - s_j * ff)
        # points dans le repère de la chaîne (avant bascule), pour tous les indices
        ch = [rg._chain(j) for j in range(n)]
        self.ch = {k: np.array([w[k] for w in ch]) for k in ("A", "K", "fem", "tib", "P")}
        fw = np.column_stack([self.ch["fem"][:, 1], -self.ch["fem"][:, 0]])
        for k, f in (("C", self.C_f), ("J", self.J_f)):
            self.ch[k] = self.ch["K"] + f[0] * fw + f[1] * self.ch["fem"]
        self.rot0 = float(self.al - math.atan2(*self.ch["P"][i]))
        self.use(self.case())

    @staticmethod
    def fem_angle(q):
        return math.atan2(*q["fem"])

    @staticmethod
    def to_fem(q, v):
        u = q["fem"]
        w = np.asarray(v, float) - q["K"]
        return np.array([w @ np.array([u[1], -u[0]]), w @ u])

    @staticmethod
    def back(q, f):
        u, f = q["fem"], np.asarray(f, float)
        return q["K"] + f[..., :1] * np.array([u[1], -u[0]]) + f[..., 1:] * u

    def case(self, wing=1.0):
        """Patte tenue à l'inclinaison de croisière (sangle), aile à poussée CONSTANTE (1) ou lâchée (0), filin de pente als.
        Tension du filin T (poids) par le travail virtuel ; moment repris au pied ; câbles par l'équilibre du fémur et des lames."""
        ch, g, i0, als = self.ch, self.g, self.ie, self.als
        e, fw = np.array([math.sin(als), math.cos(als)]), wing * np.array([self.pull, s.LIFT])
        nf = np.array([e[1], -e[0]])
        x = lambda p, f: p[..., 0] * f[..., 1] - p[..., 1] * f[..., 0]
        fem = np.arctan2(ch["fem"][:, 0], ch["fem"][:, 1])
        rot = fem[i0] + self.rot0 - fem
        c_, s_ = np.cos(rot), np.sin(rot)
        A, K, C, J, tib, P = (np.column_stack([ch[k][:, 0] * c_ + ch[k][:, 1] * s_, -ch[k][:, 0] * s_ + ch[k][:, 1] * c_]) for k in ("A", "K", "C", "J", "tib", "P"))
        tan = C - self.r_arc * nf
        hook = tan - self.free0 * e
        d = lambda a: np.gradient(a, axis=0)
        T = (d(g.E) * 1e3 / s.W - d(J) @ fw) / (d(hook) @ -e)
        fs = -T[:, None] * e
        S_k = (x(tan - K, fs) + x(J - K, fw)) * s.W / 1e3 / g.r
        S_a = (g.P + ((fs + fw) * tib).sum(1) * s.W) / np.cos(g.dl) - S_k
        R = np.linalg.norm(fs + fw, axis=1)
        return {"als": als, "T": T, "wing": fw, "F": R * s.W, "S_k": S_k, "S_a": S_a, "M_b": (x(tan, fs) + x(J, fw)) * s.W / 1e3, "alpha": np.arctan2(P[:, 0], P[:, 1]),
                "free": np.full(len(T), self.free0), "tan": tan, "hook": hook, "rot": rot, "J": J, "A": A}

    def use(self, c):
        """Charge le cas c : la suite (planches, jeux, plaques, maquette) s'en sert."""
        self.c = c
        rg = self.rig
        rg.F, rg.S_k, rg.S_a, rg.hp = c["F"], c["S_k"], c["S_a"], c["hook"][:, 1]
        self.fw = c["F"] / s.W

    def fall(self, i):
        """Chute (mm) absorbée de la croisière à l'indice i : énergie des lames moins ce que pilote et aile rendent en descendant."""
        c, j = self.c, self.ie
        e = np.array([math.sin(self.als), math.cos(self.als)])
        w = -self.share * float((c["hook"][i] - c["hook"][j]) @ e) + float((c["J"][i] - c["J"][j]) @ c["wing"])
        return ((self.g.E[i] - self.g.E[j]) * 1e3 / s.W - w) / self.load

    def pose(self, i):
        return self.rig.pose(i, float(self.c["alpha"][i]))

    def hip(self, i):
        return self.hh + self.c["hook"][i, 1] - self.hk0[1] if hasattr(self, "c") else super().hip(i)

    def guide(self, q, phi=None, m=25):
        """Points de l'arc : phi (deg) compté depuis le contact de croisière, positif vers le haut."""
        a = self.ang0 + np.radians(np.linspace(*self.phi, m) if phi is None else np.atleast_1d(phi))
        f = self.C_f - self.r_arc * np.column_stack([np.cos(a), -np.sin(a)])
        return self.back(q, f)

    def at(self, i):
        q = self.pose(i)
        q["arc"], q["trolley"], q["J"] = list(self.guide(q, m=13)), self.c["tan"][i], self.back(q, self.J_f)
        q["joint"] = q["arc"][-1]
        h = tuple(self.c["hook"][i])
        p, cg = s.pilot(h, self.rec, self.xf)
        c, w = s.clearance(self.rig, q, p)
        return q, p, cg, h, c, w

    def leg(self, i):
        p, _ = s.pilot(tuple(self.c["hook"][i]), self.rec, self.xf)
        return float(np.linalg.norm(np.array([self.xf, s.FEET_Y, s.DECK + s.Z["ankle"]]) - p["hipl"])) / (s.Z["thigh"] + s.Z["shank"])

    def sway(self, i, dx):
        """Crochet écarté de dx (mm, vers l'avant) à hauteur gardée, bras tenu : (effort horizontal N, tension supposée constante)."""
        T = self.share * s.W
        f0, r = float(self.c["free"][i]), self.r_arc
        th = np.linspace(-1.0, 1.0, 4000)               # + : le filin s'enroule (crochet vers l'avant)
        w = np.clip(th, -math.radians(self.phi[1]), -math.radians(self.phi[0]))      # au-delà des bouts de la gorge, le filin pivote sur le bout
        x = r * (1 - np.cos(w)) + (f0 - r * w) * np.sin(th) + 0 * th
        return float(np.interp(dx, x, T * np.tan(th))) if x.min() < dx < x.max() else math.inf
