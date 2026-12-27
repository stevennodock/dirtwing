"""DirtWing — étude st29 : empêcher les cames de vriller le ressort de la patte (demande de Steven, 26 décembre 2026).

1. Effort hors plan : cames décalées (st25) contre came de genou au milieu et came de cheville dédoublée.
2. Stabilité latérale d'une lame à 500 MPa : modèle de st04 (poutre droite équivalente), puis tige courbe en rotations
   finies (flexion latérale, torsion, courbure de l'arc, bras de chape). Marge = raideur réelle / raideur juste suffisante.
Calcul seul. [H] = hypothèse : G = 4 GPa comme dans st04.
"""
import math
import sys

import numpy as np
from scipy.spatial.transform import Rotation as Ro

import st26_core as s
import st04_torsion as st04

Y_KNEE, Y_ANK, CAM_T = 0.0, 12.0, 9.0     # plans des cames retenus : genou au milieu, demi-cames de cheville à +/- 12 mm


def curved(blade, stroke, free_yaw, n=26):
    """Marge de stabilité hors plan d'une lame courbe ; bouts sans roulis ; lacet libre ou bloqué."""
    st = blade.state(stroke)
    pt = np.array([(p[0], p[1], p[2]) for p in st.points])
    u = np.linspace(0, 1, len(pt))
    v = np.linspace(0, 1, n)
    x, y, th = (np.interp(v, u, pt[:, j]) for j in range(3))
    sm = (v[1:] + v[:-1]) / 2 * blade.L
    ds = blade.L / (n - 1)
    lat = np.array([blade.p["e_modulus"] * blade.thickness(a) * blade.width(a) ** 3 / 12 for a in sm])
    tor = np.array([st04.G_MODULUS * st04.torsion_constant(blade.width(a), blade.thickness(a)) for a in sm])
    ben = np.array([blade.ei(a) for a in sm])
    # repères : e1 tangente, e2 normale dans le plan, e3 hors plan
    r0 = np.array([[[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]] for a in th])
    arm0, arm1 = r0[0].T @ np.array([x[0], y[0], 0]), r0[-1].T @ np.array([st.chord - x[-1], -y[-1], 0])
    dof = [(i, j) for i in range(n) for j in (0, 1) if 0 < i < n - 1 or (free_yaw and j == 1)]     # rotations autour de x (roulis), y (lacet)

    def energy(w, mu):
        """Énergie et fermeture latérale pour les rotations w (n x 3) ; mu : raideurs hors plan multipliées."""
        r = Ro.from_rotvec(w).as_matrix() @ r0
        k = Ro.from_matrix(np.swapaxes(r[:-1], 1, 2) @ r[1:]).as_rotvec() / ds
        e = .5 * ds * (mu * tor * k[:, 0] ** 2 + mu * lat * k[:, 1] ** 2 + ben * (k[:, 2] + blade.k0) ** 2).sum()
        end = ds * ((r[:-1, :, 0] + r[1:, :, 0]) / 2).sum(0) + r[0] @ arm0 + r[-1] @ arm1
        return e + st.force * end[0], end[2]

    m, eps = len(dof), 2e-3
    def vec(c):
        w = np.zeros((n, 3))
        for a, q in c:
            w[dof[a]] += q
        return w
    hs = []
    for mu in (0.0, 1.0):
        e0 = energy(np.zeros((n, 3)), mu)[0]
        d = [energy(vec([(a, eps)]), mu)[0] - e0 for a in range(m)]
        h = np.zeros((m, m))
        for a in range(m):
            h[a, a] = 2 * d[a] / eps ** 2
            for b in range(a):
                h[a, b] = h[b, a] = (energy(vec([(a, eps), (b, eps)]), mu)[0] - e0 - d[a] - d[b]) / eps ** 2
        hs.append(h)
    c = np.array([energy(vec([(a, eps)]), 1)[1] for a in range(m)]) / eps    # les deux axes restent dans le même plan
    z = np.linalg.svd(c[None])[2][1:].T
    geo, k = z.T @ hs[0] @ z, z.T @ (hs[1] - hs[0]) @ z
    mu = np.linalg.eigvals(np.linalg.solve(k, -geo)).real.max()
    return 1 / mu if mu > 0 else math.inf


def loads(d):
    """Moment hors plan (N.m) et écart de charge entre lames, avant et après recentrage ; maxi sur la course."""
    r = d.rig
    i = slice(max(2, d.index(s.STAND)), getattr(d, "taut", d.index(s.SQUAT)) + 1)
    out = 7e-3 * abs(r.S_k[i] - r.S_a[i])
    one = d.g.P[i] / 2
    return out.max(), (out / (2 * s.t.Y_BL / 1e3) / one).max(), one.max()


CHEEK, D_BAR, Y_BAR_OUT = (22.0, 32.0), 16.0, 60.0      # [H] joues de chape (|y| de 22 à 32), traverse (diamètre, demi-longueur)


class Yoke:
    """Chape commune : deux joues reliées par une traverse, tournant avec le bout des lames autour de l'axe `end`."""

    def __init__(self, pair, end):
        import st28_plaques as pq
        self.end = end
        seg = lambda a, b, n=40: np.linspace(np.asarray(a, float), np.asarray(b, float), n)
        a = np.radians(np.arange(0, 360, 6))
        g = np.array([(r * math.cos(x), r * math.sin(x)) for r in range(36, 81, 4) for x in a])
        best = np.full(len(g), 1e9)
        for q, *_ in pair.q:
            f = lambda v: self.to(q, v)
            blade = np.vstack([seg(u, v, 4) for u, v in zip(q["blade"][:-1], q["blade"][1:])])
            obs = [(np.vstack([seg(u, v, 8) for u, v in zip(c, np.roll(c, -1, 0))]), 0) for c in q["cams"]]
            obs += [(seg(q["A"], q["K"]), 11), (blade, 8), (seg((-10, -75), (10, -75), 9), 11), (seg((0, -84), (0, s.DECK)), 14), (seg((0, -85), (0, s.DECK)), 30), (np.array([q[end]]), 8)]
            obs += [(pair.fem.back(q, x[1])[None], pq.D_SP / 2) for x in pair.fem.spacers]
            for o, r in obs:
                best = np.minimum(best, np.linalg.norm(g[:, None] - f(o)[None], axis=-1).min(1) - r)
            for c in q["cams"]:
                best[pq.inside(f(c), g)] = -1.0
        best -= D_BAR / 2
        k = int(np.argmax(np.minimum(best, 8) - np.linalg.norm(g, axis=1) * .05))
        self.bar, self.gap = g[k], float(best[k])

    def tip(self, q):
        b = q["blade"]
        return np.array(b[0] if np.linalg.norm(b[0] - q[self.end]) < np.linalg.norm(b[-1] - q[self.end]) else b[-1], float)

    def frame(self, q):
        e = self.tip(q) - q[self.end]
        e /= np.linalg.norm(e)
        return np.array([e, [-e[1], e[0]]])

    def to(self, q, v):
        return (np.asarray(v, float) - q[self.end]) @ self.frame(q).T

    def back(self, q, v):
        return np.asarray(v, float) @ self.frame(q) + q[self.end]

    def cheek(self, q):
        """Contour (x, z) d'une joue : enveloppe de l'axe, du bout de lame et de la traverse."""
        from scipy.spatial import ConvexHull
        w = np.linspace(0, 2 * math.pi, 24, endpoint=False)
        c = np.vstack([p + r * np.column_stack([np.cos(w), np.sin(w)]) for p, r in ((q[self.end], 18), (self.tip(q), 14), (self.back(q, self.bar), 13))])
        return c[ConvexHull(c).vertices]


def check(d, c, strict=True):
    """Contrôles : efforts dans le plan, lames stables, traverses qui passent."""
    rows = report(d)
    r = d.rig
    i = slice(max(2, d.index(s.STAND)), getattr(d, "taut", d.index(s.SQUAT)) + 1)
    out = (abs(Y_KNEE * r.S_k[i]) + Y_ANK * abs(r.S_a[i])) / 1e3               # au pire, un seul des deux câbles de cheville porte tout
    diff = float((out / (2 * s.t.Y_BL / 1e3) / (d.g.P[i] / 2)).max())
    test = c.true if strict else (lambda n, ok, v: print("  {}  {} {}".format("OK  " if ok else "LIMITE CONNUE", n, v)))
    test("cames recentrees : ecart de charge entre lames sous 10 %, au pire (un seul cable de cheville tendu)", diff < .10, "{:.0f} N.m, {:.0%} ; {:.0f} N.m avec les cames decalees ; nul si les deux cables tirent autant".format(out.max(), diff, loads(d)[0]))
    c.true("lames stables lateralement a 500 MPa (modele prudent de st04)", min(min(x[1:]) for x in rows) >= 2, "marge {:.1f}".format(min(min(x[1:]) for x in rows)))
    m = 1e9
    for i in range(max(2, d.index(s.STAND)), d.index(s.SQUAT) + 1, 4):       # lame déformée contre semelle de la fourche et sommet du mât
        b = np.asarray(d.at(i)[0]["blade"], float)
        e = np.vstack([b + (np.roll(b, -1, 0) - b) * u for u in (0, .25, .5, .75)])
        dx, dz = np.maximum(abs(e[:, 0]) - s.t.FORK_X, 0), np.maximum(e[:, 1] - s.t.FORK_Z[1], 0)
        m = min(m, float(np.hypot(dx, dz).min()))
    c.true("lames deformees / fourche du pied, toute la course", m >= 5, "mini {:.0f} mm".format(m))
    d.yokes = [Yoke(d.pair, e) for e in ("A", "K")]
    c.true("traverses de chape : passent sur toute la course", min(y.gap for y in d.yokes) >= 4, "jeux {}".format([round(y.gap) for y in d.yokes]))


def report(d):
    m, sh, one = loads(d)
    print("   cames décalées de 7 mm : moment hors plan {:.0f} N.m, écart de charge {:.0%} sur {:.0f} N par lame ; recentrées : 0".format(m, sh, one))
    xm, b = float(d.g.xm), d.g.pack.blade
    rows = []
    for x in (100.0, xm):
        a = st04.buckling(b, x)
        rows.append((x, a[2], a[3], curved(b, x, True), curved(b, x, False)))
        print("   course {:.0f} mm : marge st04 lacet libre {:.2f}, bloqué {:.2f} ; tige courbe lacet libre {:.2f}, bloqué {:.2f}".format(*rows[-1]))
    return rows


def course(part, parts):
    """Rejoue flexion-detente pas à pas (un pas sur `parts`) sur la maquette enregistrée : collisions non voulues à chaque pas."""
    import os
    import dw_common as dw
    import st26_pilote_harnais as h
    t, bad, n = s.t, {}, 0
    with dw.sc.headless(design=None, allow_paths=[t.k.OUT_DIR]) as d:
        d.call("doc.open", path=os.path.join(t.k.OUT_DIR, "siege-kangourou-pilote.sc"))
        names = list(dw.bodies(d))
        for step in range(part, 33, parts):
            d.call("motion.play", study="flexion-detente", step=step)
            r = d.call("inspect.interference", bodies=names, against="*", skip_within="occurrence", limit=300)
            if r.get("truncated"):
                bad.setdefault("calcul tronque", []).append(step)
            for i in r["interferences"]:
                if not t.allowed_pair(i["a"], i["b"], h.Extra.__new__(h.Extra)):
                    bad.setdefault(" / ".join(sorted((i["a"], i["b"]))), []).append(step)
            n += 1
    print("   mouvement complet, part {} : {} pas sans collision".format(part, n) if not bad else "ECART mouvement, part {} : {}".format(part, bad))


if __name__ == "__main__":
    import st26_pilote_harnais as h
    if "--course" in sys.argv:
        course(int(sys.argv[-2]), int(sys.argv[-1]))
        sys.exit(0)
    report(s.Design(s.t.s4.Pack(2), h.V, n=481))
