# DirtWing — étude st35 : maquette de détail du tibia (cames, paliers, roulements, guide télescopique). Fichier séparé du siège.
# Usage : py -3.13 st35_maquette.py <haut|croisiere|fond> [--sans]      (--sans : ni image ni enregistrement)
# Repère local : cheville à l'origine, X le long du tibia vers le genou, Y à gauche, Z du côté du câble. Plaques coupées près des axes.
import math
import os
import sys

import numpy as np
from scipy.spatial import ConvexHull

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..")]
import dw_common as dw          # noqa: E402
import st23_siege_kangourou as k                 # noqa: E402
import st31_core as c           # noqa: E402
import st31_maquette as M       # noqa: E402
import st31_pied_contraint as pq                 # noqa: E402
import st35_cames_tibia as e    # noqa: E402

OUT = os.path.join(k.OUT_DIR, "tibia-cames.sc")
POSES = {"haut": 0, "croisiere": 10, "fond": 60}
c.eccentric = e.fixed_wheel
KEEP = {}


def feet(p):
    KEEP["w"] = w = e.wheel(p)
    return w["feet"], {"r": w["r"], "c": w["c"], "err": w["err"]}


pq.feet = feet


def disc(o, r, n=24):
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    return np.asarray(o, float) + r * np.column_stack([np.cos(a), np.sin(a)])


def hull(*pts):
    v = np.vstack(pts)
    return v[ConvexHull(v).vertices]


def clip(poly, o, d_, lim):
    """Garde la partie du contour où (v - o).d <= lim."""
    poly, out = np.asarray(poly, float), []
    s = (poly - o) @ d_ - lim
    for a, b, u, v in zip(poly, np.roll(poly, -1, 0), s, np.roll(s, -1)):
        if u <= 0:
            out.append(a)
        if (u < 0) != (v < 0) and u != v:
            out.append(a + (b - a) * u / (u - v))
    return np.array(out)


class Frame:
    """Une position du siège, ramenée dans le repère local du tibia."""

    def __init__(self, st, i):
        p, q = st.p, st.q(i)
        t = q["tib"]
        n = np.array([-t[1], t[0]])
        if (q["knee"] - q["K"]) @ n < 0:
            n = -n
        self.loc = lambda v: np.column_stack([(np.atleast_2d(v) - q["A"]) @ t, (np.atleast_2d(v) - q["A"]) @ n])
        one = lambda v: self.loc(v)[0]
        self.b, self.K, self.A = float(p["b"][i]), np.array([float(p["b"][i]), 0.0]), np.zeros(2)
        self.cam, self.wheel = self.loc(q["cams"][1]), one(st.feet[i][4])
        sp = self.loc(st.pair.fem.back(q, np.array([v[1] for v in st.pair.fem.spacers], float)))
        self.sp = sp[np.argsort(np.linalg.norm(sp - self.K, axis=1))][:2]  # les deux premières entretoises du bras, au-dessus du genou
        self.fem = clip(self.loc(st.pair.fem.back(q, st.pair.fem.out[:-1])), self.K, one(q["K"] + q["fem"]) - self.K, float(np.linalg.norm(self.sp[1] - self.K)) + 40)
        dm = one(np.zeros(2)) / np.linalg.norm(one(np.zeros(2)))
        self.met = clip(self.loc(st.pair.met.back(q, st.pair.met.out[:-1])), self.A, dm, 170)
        self.dm = dm
        sh = np.array(st.pk.shape(float(p["x"][i]))[0])                   # contour mesuré ; les lames sont du côté (t1, -t0) du tibia
        self.side = float(np.sign(np.array([t[1], -t[0]]) @ n))
        self.blade = sh * [1.0, self.side]
        a, b, x, y, _ = (one(v) for v in st.feet[i])
        t0, t1 = (math.atan2(*(v - self.wheel)[::-1]) for v in (b, x))
        arc = (t1 - t0 + math.pi) % (2 * math.pi) - math.pi
        if np.dot(self.wheel + e.R_CAM * np.array([math.cos(t0 + arc / 2), math.sin(t0 + arc / 2)]) - self.wheel, (b + x) / 2 - self.wheel) < 0:
            arc -= math.copysign(2 * math.pi, arc)
        self.cable = [a] + [self.wheel + e.R_CAM * np.array([math.cos(w), math.sin(w)]) for w in np.linspace(t0, t0 + arc, 9)] + [x + 130 * (y - x) / np.linalg.norm(y - x)]
        u = one(q["K"] + np.array([q["fem"][1], -q["fem"][0]])) - self.K
        self.fx, self.fz = u, one(q["K"] + q["fem"]) - self.K
        o = self.blade                                                    # contour fermé : une face à l'aller, l'autre au retour
        m = len(o) // 2
        self.faces = (o[:m], o[::-1][:m])

    def in_fem(self, v):
        """Repère du fémur vers repère local."""
        v = np.atleast_2d(v)
        return self.K + v[:, :1] * self.fx + v[:, 1:] * self.fz

    def seat(self, pin):
        """Semelle : 45 mm de la face intérieure de la lame, près de l'axe `pin`."""
        near = min(self.faces, key=lambda f: np.linalg.norm(f - pin, axis=1).min())
        d = np.linalg.norm(near - pin, axis=1)
        ix = np.argsort(d)[:max(3, int((d < 62).sum()))]
        s = near[np.sort(ix)]
        inn = pin - s.mean(0)
        g = s[-1] - s[0]
        g /= np.linalg.norm(g)
        nn = np.array([-g[1], g[0]])
        return s, nn * np.sign(nn @ inn)


def allowed(a, b):
    has = lambda s: s in a or s in b
    return has("tb-cable") and (has("tb-came") or has("tb-femur-came"))    # câble posé dans sa gorge


def build(nom, save):
    ck, st = dw.Checks(), M.Study()
    f = Frame(st, POSES[nom])
    A, K, b = f.A, f.K, f.b
    ck.true(nom + " : came de genou boulonnee a deux entretoises du bras", len(f.sp) == 2, "a {:.0f} et {:.0f} mm du genou, effort par boulon {:.1f} kN".format(
        *np.linalg.norm(f.sp - K, axis=1), st.p["Mk"].max() / np.linalg.norm(f.sp[1] - f.sp[0]) + st.p["S"].max() / 2e3))
    with dw.sc.headless(design=None, allow_paths=[k.OUT_DIR]) as d:
        fl = lambda a: [float(x) for x in a]

        def cyl(name, at, y0, y1, dia, cut=None, join=None):
            y0, y1 = sorted((y0, y1))
            kw = {"operation": "cut", "targets": [cut]} if cut else {"operation": "join", "targets": [join]} if join else {"body_name": name}
            d.call("solid.cylinder", base=fl((at[0], y0, at[1])), axis=[0, 1, 0], diameter=float(dia), height=float(y1 - y0), name=name + "-cyl", **kw)

        def rod(name, x0, x1, y, dia, cut=None, join=None, z=0.0):
            kw = {"operation": "cut", "targets": [cut]} if cut else {"operation": "join", "targets": [join]} if join else {"body_name": name}
            d.call("solid.cylinder", base=fl((x0, y, z)), axis=[1, 0, 0], diameter=float(dia), height=float(x1 - x0), name=name + "-cyl", **kw)

        def plate(name, pts, y0, y1, join=None):
            y0, y1 = sorted((y0, y1))
            d.call("sketch.create", plane={"origin": [0, float(y1), 0], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]}, name=name + "-esq")
            d.call("sketch.line", points=[fl(v) for v in pts], closed=True)
            d.call("sketch.finish")
            kw = {"operation": "join", "targets": [join]} if join else {"operation": "new", "body_name": name}
            d.call("solid.extrude", sketch=name + "-esq", distance=float(y1 - y0), name=name + "-ext", **kw)

        def ring(name, at, y0, y1, de, di):
            cyl(name, at, y0, y1, de)
            cyl(name + "-trou", at, y0 - 1 if y0 < y1 else y0 + 1, y1 + 1 if y0 < y1 else y1 - 1, di, cut=name)
        # ---- fémur : came de genou, plaques, paliers étanches
        plate("tb-femur-came", hull(f.cam + 2.5 * (K - f.cam) / np.linalg.norm(f.cam - K, axis=1)[:, None], disc(f.sp[0], 17)), -6, 6)
        plate("tb-femur-came-bras", hull(disc(f.sp[0], 17), disc(f.sp[1], 17)), -6, 6, join="tb-femur-came")
        for j, v in enumerate(f.sp):
            cyl("tb-femur-came-boulon{}".format(j), v, -7, 7, 20, cut="tb-femur-came")
            cyl("tb-femur-entretoise-{}".format(j), v, -72, 72, 20)
        cyl("tb-femur-came-passage", K, -7, 7, 26, cut="tb-femur-came")
        for n, s in (("g", 1), ("d", -1)):
            plate("tb-femur-plaque-" + n, f.fem, s * 72, s * 80)
            cyl("tb-femur-bossage-" + n, K, s * 70, s * 86, 40, join="tb-femur-plaque-" + n)
            cyl("tb-femur-logement-" + n, K, s * 69, s * 87, 26, cut="tb-femur-plaque-" + n)
            ring("tb-femur-roulement-" + n, K, s * 70, s * 86, 26, e.D_KNEE)
            # ---- tiges, serrées sur l'axe de genou
            y = s * e.Y_BL
            cyl("tb-haut-oeil-" + n, K, y - 12, y + 12, 38)
            plate("tb-haut-col-" + n, [(b - 40, -13), (b, -13), (b, 13), (b - 40, 13)], y - 12, y + 12, join="tb-haut-oeil-" + n)
            rod("tb-haut-tige-" + n, b - e.L_ROD, b - 38, y, e.ROD[0], join="tb-haut-oeil-" + n)
            rod("tb-haut-creux-" + n, b - e.L_ROD - 1, b - 48, y, e.ROD[1], cut="tb-haut-oeil-" + n)
            cyl("tb-haut-alesage-" + n, K, y - 13, y + 13, e.D_KNEE, cut="tb-haut-oeil-" + n)
            rod("tb-haut-bague-" + n, b - e.L_ROD, b - e.L_ROD + 30, y, e.TUBE[1])
            rod("tb-haut-bague-trou-" + n, b - e.L_ROD - 1, b - e.L_ROD + 31, y, e.ROD[0], cut="tb-haut-bague-" + n)
            # ---- fourreaux : pied sur aiguilles, bague de bouche
            cyl("tb-bas-oeil-" + n, A, y - 12, y + 12, 41)
            plate("tb-bas-col-" + n, [(0, -19), (46, -19), (46, 19), (0, 19)], y - 12, y + 12, join="tb-bas-oeil-" + n)
            rod("tb-bas-fourreau-" + n, 44, e.MOUTH, y, e.TUBE[0], join="tb-bas-oeil-" + n)
            rod("tb-bas-creux-" + n, e.HEEL - 8, e.MOUTH + 1, y, e.TUBE[1], cut="tb-bas-oeil-" + n)
            cyl("tb-bas-logement-" + n, A, y - 13, y + 13, 32, cut="tb-bas-oeil-" + n)
            ring("tb-bas-roulement-" + n, A, y - 10, y + 10, 32, e.D_ANK)
            rod("tb-bas-bague-" + n, e.MOUTH - 30, e.MOUTH, y, e.TUBE[1])
            rod("tb-bas-bague-trou-" + n, e.MOUTH - 31, e.MOUTH + 1, y, e.ROD[0], cut="tb-bas-bague-" + n)
            # ---- métatarse : plaques, demi-axes et joues du vilebrequin
            plate("tb-meta-plaque-" + n, f.met, s * 72, s * 80)
            cyl("tb-meta-plaque-trou-" + n, A, s * 71, s * 81, e.D_ANK, cut="tb-meta-plaque-" + n)
            cyl("tb-meta-axe-" + n, A, s * 17.5, s * 86, e.D_ANK)
            plate("tb-meta-joue-" + n, hull(disc(A, 17), disc(f.wheel, 15)), s * 10.5, s * 17.5)
        cyl("tb-haut-axe", K, -88, 88, e.D_KNEE)
        cyl("tb-meta-maneton", f.wheel, -10.5, 10.5, e.D_CRANK)
        # traverses qui lient les deux fourreaux : une paire au pied, de part et d'autre du câble, une à la bouche
        for name, x0, x1, z0, z1 in (("pied-h", 46, 72, 12, 19), ("pied-b", 46, 72, -22, -15), ("bouche", e.MOUTH - 45, e.MOUTH - 20, -19, -9)):
            plate("tb-bas-traverse-" + name, [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], -26, 26)
        # ---- came de cheville : folle sur aiguilles
        w = f.wheel
        cyl("tb-came-roue", w, -9.5, 9.5, 2 * (e.R_CAM - 2.5))
        for s in (1, -1):
            cyl("tb-came-flanc" + "gd"[s < 0], w, s * 3.5, s * 9.5, 2 * (e.R_CAM + 2.5), join="tb-came-roue")
        cyl("tb-came-logement", w, -11, 11, 28, cut="tb-came-roue")
        ring("tb-came-roulement", w, -9.5, 9.5, 28, e.D_CRANK)
        # ---- lames et chapes : deux joues sur aiguilles, une semelle sous la lame
        for n, s in (("g", 1), ("d", -1)):
            y = s * e.Y_BL
            plate("tb-lame-ressort-" + n, f.blade, y - 22.5, y + 22.5)
            for m_, pin, host, di, de in (("a", A, "tb-lame", e.D_ANK, 32), ("k", K, "tb-chape", e.D_KNEE, 26)):
                face, inn = f.seat(pin)
                sole = np.vstack([face, (face + 9 * inn)[::-1]])
                plate("{}-semelle-{}{}".format(host, m_, n), sole, y - 23, y + 23)
                for j, o in enumerate((-18, 18)):
                    nm = "{}-joue-{}{}{}".format(host, m_, n, j)
                    plate(nm, hull(disc(pin, de / 2 + 4), face + 4 * inn), y + o - 5, y + o + 5)
                    cyl(nm + "-logement", pin, y + o - 6, y + o + 6, de, cut=nm)
                    d.call("solid.cylinder", base=fl((pin[0], y + o - 5, pin[1])), axis=[0, 1, 0], diameter=float(de), height=10.0, body_name=nm.replace("joue", "roulement"), name=nm + "-r")
                    cyl(nm + "-rt", pin, y + o - 6, y + o + 6, di, cut=nm.replace("joue", "roulement"))
        for j, (u, v) in enumerate(zip(f.cable[:-1], f.cable[1:])):
            g = np.array([v[0] - u[0], 0, v[1] - u[1]])
            lg = float(np.linalg.norm(g))
            d.call("solid.cylinder", base=fl((u[0], 0, u[1])), axis=fl(g / lg), diameter=e.D_CABLE, height=lg, body_name="tb-cable-{}".format(j), name="tb-cable-{}-cyl".format(j))
        names = list(dw.bodies(d))
        for n in ("tb-meta", "tb-bas", "tb-haut", "tb-femur", "tb-came", "tb-lame", "tb-chape", "tb-cable"):
            dw.to_component(d, n, n + "-", n == "tb-meta")
        r = d.call("inspect.interference", bodies=names, against=names, skip_within="occurrence", limit=400)
        if r["truncated"] or r["pairs_not_checked"] or r["budget_exceeded"]:
            raise RuntimeError("controle de collision incomplet")
        bad = sorted({"{} / {} ({:.0f})".format(*sorted((j["a"], j["b"])), float(j.get("volume", j.get("volume_mm3", 0)) or 0)) for j in r["interferences"] if not allowed(j["a"], j["b"])})
        print("   lames cote", f.side, "roue", f.wheel.round(1), "came z", f.cam[:, 1].min().round(), f.cam[:, 1].max().round())
        ck.true(nom + " : aucune piece ne se croise", not bad, "; ".join(bad)[:900])

        def joint(kind, name, a, b_, at, z, x, lim=None):
            o = lambda w_: {"occurrence": w_ + ":1", "point": fl((at[0], 0, at[1])), "z": z, "x": x}
            r = d.call("joint.create", type=kind, name=name, a=o(a), b=o(b_), flip=True)
            if lim:
                d.call("joint.limits", joint=name, index=0, min=float(lim[0]), max=float(lim[1]))
            return r.get("conflicts") or []
        Y, X = [0, 1, 0], [1, 0, 0]
        i = POSES[nom]
        da, dk = (np.degrees(st.p[w_] - st.p[w_][i]) for w_ in ("alp", "kap"))
        cf = joint("revolute", "tb-j-cheville", "tb-meta", "tb-bas", A, Y, X, (-abs(da).max(), abs(da).max()))
        cf += joint("slider", "tb-j-coulisse", "tb-bas", "tb-haut", K, X, Y, (e.B_MIN + 6 - b, c.REST - b))
        cf += joint("revolute", "tb-j-genou", "tb-haut", "tb-femur", K, Y, X, (-abs(dk).max(), abs(dk).max()))
        cf += joint("revolute", "tb-j-came", "tb-meta", "tb-came", f.wheel, Y, X)
        cf += joint("revolute", "tb-j-lame", "tb-bas", "tb-lame", A, Y, X)
        cf += joint("revolute", "tb-j-chape", "tb-haut", "tb-chape", K, Y, X)
        ck.true(nom + " : liaisons sans conflit", not cf, str(cf)[:200])
        cp = d.call("edit.checkpoint")["checkpoint"]
        out = []
        for n, v in (("tb-j-coulisse", e.B_MIN + 6 - b), ("tb-j-coulisse", 40.0), ("tb-j-cheville", 15.0), ("tb-j-genou", 15.0), ("tb-j-came", 90.0)):
            d.call("joint.drive", joint=n, value=float(v))
            got = {q["name"]: q["values"][0]["value"] for q in d.call("joint.list")["joints"] if q["values"]}[n]
            out.append(abs(got - v) < .05)
            if n == "tb-j-coulisse":                                      # tubes seuls : lames et câble ne se déforment pas dans SolidCraft
                tb = [x for x in names if x.startswith(("tb-bas", "tb-haut", "tb-femur-came", "tb-chape"))]
                q_ = d.call("inspect.interference", bodies=tb, against=tb, skip_within="occurrence", limit=50)
                out.append(not q_["interferences"])
        d.call("edit.restore_checkpoint", checkpoint=cp)
        ck.true(nom + " : liaisons mobiles, tubes libres jusqu'a la limite des lames", all(out), str(out))
        for n, key, col in (("acier", ("axe", "maneton", "joue-g", "joue-d"), "#8A9098"), ("roul", ("roulement",), "#F2B21B"), ("bague", ("bague",), "#7A3FB5"), ("came", ("came",), "#209040"), ("tige", ("tb-haut-oeil",), "#D9DEE3"),
                            ("fourreau", ("tb-bas-oeil", "traverse"), "#3B6EA8"), ("lame", ("ressort",), "#E0A020"), ("cable", ("tb-cable",), "#D02020"), ("plaque", ("plaque", "entretoise"), "#5FA8A0"), ("chape", ("semelle", "tb-lame-joue", "tb-chape-joue"), "#C2703D")):
            left = [x for x in names if any(w_ in x for w_ in key) and x not in KEEP.setdefault("done", set())]
            KEEP["done"].update(left)
            if left:
                d.call("appearance.assign", bodies=left, color=col, name="tb-c-" + n)
        if save:
            shots = (("", [b / 2, 0, -60], -.9, .35, 1500, ()), ("_genou", [b - 20, 0, 0], -.9, .5, 480, ("g",)), ("_cheville", [30, 0, 0], -.9, .5, 480, ("g",)))
            for vue, at, yaw, pitch, dist, hide in shots:
                off = [x for x in names if hide and (x.startswith(("tb-femur-plaque", "tb-meta-plaque")) or "ressort" in x) and x.endswith("-d")]
                if off:
                    d.call("browser.visibility", items=off, visible=False)
                d.tool("screenshot", path=os.path.join(k.OUT_DIR, "st35_{}{}.png".format(nom, vue)), source="model", width=1100, height=850, camera={"target": fl(at), "yaw": yaw, "pitch": pitch, "distance": dist})
                if off:
                    d.call("browser.visibility", items=off, visible=True)
            if not ck.failures and nom == "croisiere":
                d.call("file.save", path=OUT)
                print("modele : " + OUT)
    print("st35_maquette {} : {} controles, {} ecart(s)".format(nom, ck.count, len(ck.failures)))
    return len(ck.failures)


if __name__ == "__main__":
    sys.exit(build(sys.argv[1] if len(sys.argv) > 1 else "croisiere", "--sans" not in sys.argv))
