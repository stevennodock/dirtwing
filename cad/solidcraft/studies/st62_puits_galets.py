# DirtWing — étude st62 : PUITS À GALETS du pied de mât (loi de st61, let-off sur le recul).
# Usage : py -3.13 cad/solidcraft/studies/st62_puits_galets.py <calcul|place0..3|maquette>
# Deux flasques sur la tourelle, chacun percé de deux lumières fermées (avant, arrière). Quatre galets portés par le métatarse y roulent : le bas de la lumière
# (chemin en acier trempé) porte et donne la loi, le haut empêche le galet de décoller, le bout haut (tampon) fait butée.
# Repère : X avant, Y gauche, Z haut, origine = axe de bascule de siege-selle-7 ; theta > 0 = recul. [H] = hypothèse de Claude.
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..")]
import st61_came_recul as k  # noqa: E402

PICK = (-5., 4., 13.)                                 # came : départ, sommet, creux (deg)
R, PHI_F, PHI_R, RG = 130.0, 55.0, 47.0, 15.0         # berceau avant : rayon ; place des galets avant et arrière (deg depuis le bas) ; rayon des galets avant
R_B, RG_B = 120.0, 13.0                               # berceau arrière, plus près de l'axe : la roue à fond passe à côté
Y0, Y1 = 54.0, 64.0                                   # flasque : faces intérieure et extérieure
YA = (72.0, 80.0)                                     # plaques du métatarse
AXLE, HOLE, BUSH = 16.0, 10.0, 20.0                   # axe traversant creux, alésage du galet (bague de 2 mm) [H]
PLAY, RAIL, PAD = .3, 4.0, 8.0                        # jeu au plafond, chemin trempé, tampon de butée [H]
RIM_F, RIM_R = 14.0, 8.0                              # alu sous le chemin, berceau avant et arrière
# treillis dicté par un calcul de répartition de matière : barre haute, deux diagonales vers les fixations ; fenêtres (X, Z), rayon des angles.
# Contraintes planes (pixels de 1 mm), brin 12 kN et 300 N.m de côté : 292 MPa au plus dans l'alu, flèche 0,8 mm ; première forme pleine : 559 MPa, 2,5 mm
WEB = ((104, -12), (4, -27), (-4, -27), (-105, -40), (-74, -80), (-58, -96), (-38, -104), (24, -104), (24, -90), (43, -90), (50, -104), (64, -104), (80, -84))      # à l'avant, le pied se pose sur le bras de la calle (dessus à -90)
WIN = (((101, -21), (78, -72), (67, -82), (12, -34)), ((-81, -44), (-70, -60), (-50, -76), (-11, -34)), ((0, -40), (25, -64), (25, -112), (-25, -112), (-25, -64)))
R_WIN = 5.0
S_C, W_M = 3656.0, 800.0                              # N : câble et poids sur le mât, croisière
# direction du brin libre, de la came fixe vers la poulie du métatarse (tangente commune, relevée sur siege-selle-7)
DIR_A = np.array([-10., -7.5, -5., -2.5, 0., 2.5, 5., 7.5, 10., 12.5, 15.])
DIR_X = np.array([-.438, -.488, -.537, -.584, -.629, -.616, -.659, -.700, -.739, -.775, -.809])


RADIUS = {"av": RG, "ar": RG_B}


def law():
    """theta (deg), montée y du mât (mm), levier de câble (mm/rad), moment total en croisière (N.m). Le brin est oblique : dL = y cos."""
    a, _, lev, _, M = k.cam(*PICK)
    dx = np.polyval(np.polyfit(DIR_A, DIR_X, 3), a)   # lissage du relevé
    l_ = lev / np.sqrt(1 - dx * dx)
    y = np.concatenate(([0], np.cumsum((l_[1:] + l_[:-1]) / 2 * np.diff(np.radians(a)))))
    return a, y, lev, M, dx


def paths():
    a, y, *_ = law()
    return a, y, [k.track(a, y, r, p, s) for r, p, s in ((R, PHI_F, 1), (R_B, PHI_R, -1))]


def loads(brin, side=0.0):
    """N par galet : [avant, arrière] x theta, côté le plus chargé ; side = moment de côté (N.m) repris par l'écart des flasques."""
    a, _, T = paths()
    dx = law()[4]
    N = k.loads(T[0][1], T[1][1], brin * np.sqrt(1 - dx * dx) + W_M * min(brin / S_C, 2), -brin * dx)
    push = side * 1e3 / (Y0 + Y1) / 2
    return [n / 2 + push for n in N], [n / 2 - push for n in N]


def arc(c, r, a0, a1, n=17):
    """Arc (X, Z) ; angles en deg, sens direct, 0 = vers l'avant."""
    w = np.radians(np.linspace(a0, a1, n))
    return np.column_stack([c[0] + r * np.cos(w), c[1] + r * np.sin(w)])


def hull(pts):
    p = sorted(map(tuple, np.round(pts, 4)))
    half = []
    for q in (p, p[::-1]):
        h = []
        for v in q:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (v[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (v[0] - h[-2][0]) <= 1e-9:
                h.pop()
            h.append(v)
        half += h[:-1]
    return np.array(half)


def rounded(p, r):
    """Contour fermé (segments et arcs) d'un polygone aux angles arrondis."""
    p, out, prev, first = np.asarray(p, float), [], None, None
    for i in range(len(p)):
        a, b, c = p[i - 1], p[i], p[(i + 1) % len(p)]
        u, v = (a - b) / np.linalg.norm(a - b), (c - b) / np.linalg.norm(c - b)
        h = math.acos(float(np.clip(u @ v, -1, 1))) / 2
        q = min(r / math.tan(h), .45 * np.linalg.norm(a - b), .45 * np.linalg.norm(c - b))
        rr, w = q * math.tan(h), (u + v) / np.linalg.norm(u + v)
        s, e, m = b + q * u, b + q * v, b + w * (rr / math.sin(h) - rr)
        if prev is not None:
            out.append(("line", prev, s))
        else:
            first = s
        out.append(("arc", s, m, e))
        prev = e
    return out + [("line", prev, first)]


def shapes():
    """Contours (X, Z) par lumière : secteur du flasque, lumière, chemin, tampon ; puis branches du métatarse et centres des galets au repos."""
    a, y, T = paths()
    out, arms, ctr = [], [], []
    i0 = int(np.argmin(abs(a)))
    for (P, n, _), sd, RG in zip(T, (1, -1), (RADIUS["av"], RADIUS["ar"])):
        P, n = (P[::50], n[::50]) if sd > 0 else (P[::-50], n[::-50])      # du bas vers le haut de la lumière
        d0, d1 = (P[0] - P[1]) / np.linalg.norm(P[0] - P[1]), (P[-1] - P[-2]) / np.linalg.norm(P[-1] - P[-2])
        N0 = n
        up, low, deep = P + N0 * (RG + PLAY), P - N0 * RG, P - N0 * (RG + RAIL)
        rr, rm = RG + PLAY / 2, PLAY / 2
        mid = lambda c, d, v: c + rm * v + rr * d                            # sommet de l'arc de bout, entre chemin et plafond
        n0, n1 = N0[0], N0[-1]
        E0, E1 = P[0] + 2 * d0, P[-1] + PAD * d1                           # 2 mm de garde en bas, tampon en haut
        slot = [("line", low[0] + 2 * d0, low[0]), ("spline", low), ("line", low[-1], low[-1] + PAD * d1), ("arc", low[-1] + PAD * d1, mid(E1, d1, n1), up[-1] + PAD * d1),
                ("line", up[-1] + PAD * d1, up[-1]), ("spline", up[::-1]), ("line", up[0], up[0] + 2 * d0), ("arc", up[0] + 2 * d0, mid(E0, d0, n0), low[0] + 2 * d0)]
        u0, u1 = 2 * d0, 6 * d1                                              # le chemin dépasse le dernier point de contact
        rail = [("line", low[0] + u0, low[0]), ("spline", low), ("line", low[-1], low[-1] + u1), ("line", low[-1] + u1, deep[-1] + u1), ("line", deep[-1] + u1, deep[-1]), ("spline", deep[::-1]), ("line", deep[0], deep[0] + u0), ("line", deep[0] + u0, low[0] + u0)]
        pad = [("arc", low[-1], mid(P[-1], d1, n1), up[-1]), ("line", up[-1], up[-1] + PAD * d1), ("arc", up[-1] + PAD * d1, mid(E1, d1, n1), low[-1] + PAD * d1), ("line", low[-1] + PAD * d1, low[-1])]
        rim = RG + RAIL + (RIM_F if sd > 0 else RIM_R)
        plate = hull(np.vstack([arc(v, rim, 0, 360, 73) for v in P[::3]] + [arc(E0, RG + 7, 0, 360, 73), arc(E1, RG + 7, 0, 360, 73), arc(P[-1], rim, 0, 360, 73)]))
        out.append({"plate": plate, "slot": slot, "rail": rail, "pad": pad})
        c = (T[0] if sd > 0 else T[1])[0][i0]
        ctr.append(c)
        arms.append(hull(np.vstack([arc((0, 0), 13, 0, 360, 49), arc(c, 13 if sd < 0 else 14, 0, 360, 49)])))
    return out, arms, ctr


START = [0]


def tools(d):
    def slab(name, g, y0, y1, op="new"):
        slab.n += 1
        e, m = "{}-e{}".format(name, slab.n), 1.0 if op == "cut" else 0.0
        d.call("sketch.create", plane={"origin": [0, float(y1 + m), 0], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]}, name=e)
        fl = lambda v: [round(float(v[0]), 5), round(float(v[1]), 5)]
        if isinstance(g[0], tuple) and isinstance(g[0][0], str):
            for kind, *q in g:
                if kind == "spline":
                    d.call("sketch.spline.fit_point", points=[fl(v) for v in q[0]])
                elif kind == "arc":
                    d.call("sketch.arc.three_point", start=fl(q[0]), through=fl(q[1]), end=fl(q[2]))
                else:
                    d.call("sketch.line", points=[fl(v) for v in q])
        else:
            d.call("sketch.line", points=[fl(v) for v in g], closed=True)
        d.call("sketch.finish")
        d.call("solid.extrude", sketch=e, distance=float(y1 - y0 + 2 * m), operation=op, name="{}-x{}".format(name, slab.n), **({"body_name": name} if op == "new" else {"targets": [name]}))
    slab.n = START[0]
    START[0] += 1000                                   # numéros distincts d'un appel à l'autre

    def rod(name, at, y0, y1, dia, bore=0):
        kw = dict(axis=[0, 1, 0])
        d.call("solid.cylinder", base=[float(at[0]), float(y0), float(at[1])], diameter=dia, height=float(y1 - y0), body_name=name, name=name + "-c", **kw)
        if bore:
            d.call("solid.cylinder", base=[float(at[0]), float(y0 - 1), float(at[1])], diameter=bore, height=float(y1 - y0 + 2), operation="cut", targets=[name], name=name + "-a", **kw)
    return slab, rod


def build(d, slim=0.0):
    """Pièces du puits, dans le repère du siège : sa-puits-* (tourelle), sa-meta-galet-* (mobile)."""
    sh, arms, ctr = shapes()

    slab, rod = tools(d)
    for n, y in (("g", 1), ("d", -1)):
        lo, hi = sorted((y * Y0, y * Y1))
        F, B = "sa-puits-flasque-" + n, "sa-meta-galet-bras-" + n
        slab(F, sh[0]["plate"], lo, hi)
        slab(F, np.array(WEB, float), lo, hi, "join")
        slab(F, sh[1]["plate"], lo, hi, "join")
        for q in WIN:
            slab(F, rounded(q, R_WIN), lo, hi, "cut")
        for q in sh:
            slab(F, q["slot"], lo, hi, "cut")
            slab(F, q["rail"], lo, hi, "cut")
        for t, q in zip(("av", "ar"), sh):
            slab("sa-puits-chemin-{}-{}".format(t, n), q["rail"], lo, hi)
            slab("sa-puits-tampon-{}-{}".format(t, n), q["pad"], lo, hi)
        w = sorted((y * YA[0], y * YA[1]))
        slab(B, arms[0], *w)
        slab(B, arms[1], *w, "join")
        for v in ctr:
            slab.n += 1
            d.call("solid.cylinder", base=[float(v[0]), float(w[0] - 1), float(v[1])], axis=[0, 1, 0], diameter=AXLE, height=float(w[1] - w[0] + 2), operation="cut", targets=[B], name="{}-a{}".format(B, slab.n))
        for t, v in zip(("av", "ar"), ctr):
            rod("sa-meta-galet-{}-{}".format(t, n), v, lo + 4 * slim, hi - 4 * slim, 2 * (RADIUS[t] - slim), BUSH)
            rod("sa-meta-galet-bague-{}-{}".format(t, n), v, *sorted((y * 51.8, y * 65.7)), BUSH, AXLE)
    for t, v in zip(("av", "ar"), ctr):
        rod("sa-meta-galet-axe-" + t, v, -YA[1] - 2, YA[1] + 2, AXLE, HOLE)
    for t, x in (("av", 25.5), ("ar", -37.5)):
        slab("sa-puits-traverse-" + t, [(x, -108), (x + 12, -108), (x + 12, -68), (x, -68)], -Y0, Y0)
        for q, pts in enumerate([[(-36, -97), (36, -97), (36, -79), (-36, -79)]] if x < 0 else [[(18, -110), (60, -110), (60, -90), (18, -90)], [(-60, -110), (-18, -110), (-18, -90), (-60, -90)]]):
            e = "sa-puits-traverse-{}-jour{}".format(t, q)
            d.call("sketch.create", plane={"origin": [x - 1, 0, 0], "x_dir": [0, 1, 0], "y_dir": [0, 0, 1]}, name=e + "-esq")
            d.call("sketch.line", points=[[float(u), float(v)] for u, v in pts], closed=True)
            d.call("sketch.finish")
            d.call("solid.extrude", sketch=e + "-esq", distance=14.0, operation="cut", targets=["sa-puits-traverse-" + t], name=e)


def hardware(d):
    """Vis, joints contre le sable, rondelles et entretoises. Lèvres fendues : dehors polyéthylène (la rondelle y glisse et centre le mât), dedans néoprène."""
    slab, rod = tools(d)
    ctr = shapes()[2]
    a, y, T = paths()
    h = BUSH / 2 + .3
    for t, (P, n, _), v in zip(("av", "ar"), T, ctr):
        P, n = P[::50], n[::50]
        d0, d1 = (P[0] - P[1]) / np.linalg.norm(P[0] - P[1]), (P[-1] - P[-2]) / np.linalg.norm(P[-1] - P[-2])
        up, low = P + n * h, P - n * h
        slit = [("spline", low), ("arc", low[-1], P[-1] + h * d1, up[-1]), ("spline", up[::-1]), ("arc", up[0], P[0] + h * d0, low[0])]
        ext = [P[0] + 2 * d0, *P[::3], P[-1], P[-1] + 2 * d1]
        lip = hull(np.vstack([arc(q, RADIUS[t] + 6.5, 0, 360, 37) for q in ext]))
        for m, s in (("g", 1), ("d", -1)):
            for nm, u0, u1 in (("levre", 64, 65.5), ("soufflet", 52, 54)):
                w = sorted((s * u0, s * u1))
                slab("sa-puits-{}-{}-{}".format(nm, t, m), lip, *w)
                slab("sa-puits-{}-{}-{}".format(nm, t, m), slit, *w, "cut")
            for nm, u0, u1, dia in (("rondelle", 65.7, 67.7, 34), ("entretoise", 67.7, 72, 22), ("arret", 50.4, 51.8, 24), ("clip", 80, 81.5, 22)):
                rod("sa-meta-galet-{}-{}-{}".format(nm, t, m), v, *sorted((s * u0, s * u1)), dia, AXLE)
    for m, s in (("g", 1), ("d", -1)):
        for j, (x, z) in enumerate(((31.5, -72.5), (31.5, -84), (-31.5, -73), (-31.5, -103))):
            w = sorted((s * 38, s * 64))
            for host in ("sa-puits-flasque-" + m, "sa-puits-traverse-" + ("av" if x > 0 else "ar")):
                d.call("solid.cylinder", base=[x, float(w[0]), float(z)], axis=[0, 1, 0], diameter=6.0, height=float(w[1] - w[0]), operation="cut", targets=[host], name="sa-puits-trou-{}{}-{}".format(m, j, host[9:11]))
            rod("sa-puits-vis-{}{}".format(m, j), (x, z), *w, 6)
            rod("sa-puits-tete-{}{}".format(m, j), (x, z), *sorted((s * 64, s * 70)), 10)


def calc():
    a, y, lev, M, dx = law()
    print("montee maxi {:.1f} mm, a 15 deg {:.1f} ; sommet {:.0f} N.m, tenue {:.0f}".format(y.max(), y[-1], M.max(), M[-1]))
    _, _, T = paths()
    s = slice(5, -5)
    F_, A_ = [max(q.max() for q in loads(12000, 300)[0][v:v + 1]) for v in (0, 1)], (Y0 + Y1) / 2 - 18
    print("traverse arriere : {:.0f} MPa (porte-a-faux de {:.0f} mm, brin 12 kN et 300 N.m)".format(F_[1] * A_ / (12 * (40 ** 3 - 18 ** 3) / 12 / 20), A_))
    for b, side in ((S_C, 0), (S_C, 300), (12000, 0), (12000, 300), (15500, 0)):
        up, dn = loads(b, side)
        hz = 0
        for (P, n, c), q, RG in zip(T, up, RADIUS.values()):
            hz = max(hz, float(np.sqrt(np.clip(q[s], 0, None) / (Y1 - Y0) * k.E_STAR * np.clip(1 / RG - k.surface(c[s], RG), 0, None) / np.pi).max()))
        big = max(q[s].max() for q in up)
        flex = big * (YA[0] + 4 - (Y0 + Y1) / 2) / (math.pi * (AXLE ** 4 - HOLE ** 4) / AXLE / 32)
        print("brin {:5.0f} N, cote {:3.0f} N.m | galet av {:.0f} a {:.0f}, ar {:.0f} a {:.0f} N | cote decharge mini av {:.0f} ar {:.0f} | contact {:.0f} MPa, axe {:.0f} MPa, bague {:.0f} MPa".format(
            b, side, up[0][s].min(), up[0][s].max(), up[1][s].min(), up[1][s].max(), dn[0][s].min(), dn[1][s].min(), hz, flex, big / AXLE / (Y1 - Y0)))


def place(part):
    """Les pièces du puits dans siege-selle-7 (lecture seule) : collisions sur bascule, lacet, hauteur du siège."""
    import dw_common as dw
    import st31_maquette as M
    import st40_maquette as B
    with dw.sc.headless(design=None, allow_paths=[M.k.OUT_DIR]) as d:
        d.call("doc.open", path=M.k.OUT_DIR.replace("\\", "/") + "/siege-selle-7.sc")
        old = [n for n in dw.bodies(d) if "-point" not in n and "mousse" not in n and not n.startswith(("sa-noix-bras", "sa-pivot-bascule", "sa-sol", "t-"))]
        build(d)
        new = [n for n in dw.bodies(d) if n.startswith(("sa-puits", "sa-meta-galet"))]
        for host, pre in (("sa-tourelle", "sa-puits"), ("sa-meta", "sa-meta-galet")):
            d.call("component.move_features", features=[x for n in new if n.startswith(pre) for x in dw.features(d, n)], component=host)
        new = [n for n in dw.bodies(d) if n.startswith(("sa-puits", "sa-meta-galet"))]
        print(len(new), "pieces")
        for c, t, y in (((0, 0, 0), (0, 10, 0), (0, -5, 0)), ((0, -15, 0), (0, 0, 42), (0, 10, 42)), ((0, 0, -42), (0, -15, -42), (0, -15, 42)), ((20, 0, 0), (44, -12, 0), (44, 0, 0)))[part]:
            for n, v in (("sa-lacet", y), ("sa-cheville", c), ("sa-bascule", t)):
                d.call("joint.drive", joint=n, value=float(v))
            r = B.full(d, bodies=new, against=old, skip_within="occurrence", limit=400)["interferences"]
            h = {}
            for w in r:
                p, o = (w["a"], w["b"]) if w["a"] in new else (w["b"], w["a"])
                h.setdefault(p, {})[o] = round(float(w.get("volume_mm3", w.get("volume", 0)) or 0))
            print("cheville {:.0f} bascule {:.0f} lacet {:.0f} |".format(*(B.val0(d, n) for n in ("sa-cheville", "sa-bascule", "sa-lacet"))), h or "LIBRE")


OUT = "puits-galets-2.sc"
SLIM = .05                                            # contrôle des contacts : galets affinés d'autant (rayon), un galet exactement tangent bloque le calcul
R0 = 60.0                                             # rayon de base du profil de montée (dessin de la liaison, pas une pièce)


def maquette(check=None):
    """Puits seul, à manipuler à la souris : sa-puits (fixe), chariot invisible qui monte, mobile qui bascule ; la montée suit la bascule par une came."""
    import dw_common as dw
    import st31_maquette as M
    X, Y, Z = [1., 0., 0.], [0., 1., 0.], [0., 0., 1.]
    out = os.path.join(M.k.OUT_DIR, OUT)
    a, y, *_ = law()
    y0 = float(np.interp(0, a, y))
    bad = []
    ok = lambda n, v, s="": (print(("  ok    " if v else "  ECART ") + n + (" : " + s if s else "")), v or bad.append(n))
    with dw.sc.headless(design=None, allow_paths=[M.k.OUT_DIR]) as d:
        build(d, SLIM if check is not None else 0.0)

        def box(name, x0, x1, y0_, y1_, z0, z1):
            d.call("sketch.create", plane={"origin": [0, 0, float(z0)], "x_dir": X, "y_dir": Y}, name=name + "-e")
            d.call("sketch.line", points=[[float(u), float(v)] for u, v in ((x0, y0_), (x1, y0_), (x1, y1_), (x0, y1_))], closed=True)
            d.call("sketch.finish")
            d.call("solid.extrude", sketch=name + "-e", distance=float(z1 - z0), operation="new", body_name=name, name=name + "-x")
        # rappel des pièces voisines : platine et moyeu de la tourelle ; montants du pied de patte
        box("sa-puits-platine", -45, 45, -62, 62, -122, -106)
        box("sa-puits-moyeu", -25, 25, -17, 17, -106, -62)
        d.call("solid.cylinder", base=[0., 0., -125.], axis=Z, diameter=14, height=70., operation="cut", targets=["sa-puits-platine", "sa-puits-moyeu"], name="sa-puits-cable")
        u = np.array([-236.5, 341.5])
        e = u / np.hypot(*u)
        m = np.array([-e[1], e[0]])
        for n, s in (("g", 1), ("d", -1)):
            lo, hi = sorted((s * YA[0], s * YA[1]))
            nm = "sa-meta-montant-" + n
            d.call("sketch.create", plane={"origin": [0, float(hi), 0], "x_dir": X, "y_dir": Z}, name=nm + "-e")
            d.call("sketch.line", points=[[float(v[0]), float(v[1])] for v in hull(np.vstack([arc((0, 0), 18, 0, 360, 49), arc(u, 24, 0, 360, 49)]))], closed=True)
            d.call("sketch.finish")
            d.call("solid.extrude", sketch=nm + "-e", distance=float(hi - lo), operation="new", body_name=nm, name=nm + "-x")
        d.call("solid.cylinder", base=[float(u[0]), -80., float(u[1])], axis=Y, diameter=20, height=160., body_name="sa-meta-cheville", name="sa-meta-cheville-c")
        for n in ("sa-chariot", "sa-suiveur"):         # repères de liaison, cachés
            d.call("solid.cylinder", base=[R0 if n[3] == "s" else 0., -2., y0], axis=Y, diameter=3, height=4., body_name=n + "-repere", name=n + "-repere-c")
        w = np.radians(np.arange(-18, 14.1, .5))       # profil : sous le doigt (vers l'avant) quand le mât a tourné de -w
        rc = lambda v: R0 + float(np.interp(-math.degrees(v), a, y)) - y0
        prof = [(rc(v) * math.cos(v), rc(v) * math.sin(v)) for v in w]
        r1, r2 = rc(w[-1]), rc(w[0])
        prof += [((r1 + (r2 - r1) * v) * math.cos(g_), (r1 + (r2 - r1) * v) * math.sin(g_)) for v, g_ in zip(np.linspace(0, 1, 90)[1:-1], np.linspace(w[-1], 2 * math.pi + w[0], 90)[1:-1])]
        d.call("sketch.create", plane={"origin": [0, 0, y0], "x_dir": X, "y_dir": Z}, name="sa-meta-loi")
        d.call("sketch.line", points=[[float(v[0]), float(v[1])] for v in prof], closed=True)
        d.call("sketch.finish")
        for n in ("sa-puits", "sa-chariot", "sa-suiveur", "sa-meta"):
            dw.to_component(d, n, n, n == "sa-puits")

        def joint(kind, name, p, q, at, z, x, lim=None):
            o = lambda c: {"occurrence": c, "point": [float(v) for v in at], "z": z, "x": x}
            r = d.call("joint.create", type=kind, name=name, a=o(p), b=o(q), flip=True)
            ok("liaison " + name, not r.get("conflicts"), str(r.get("conflicts") or ""))
            if lim:
                d.call("joint.limits", joint=name, index=0, min=float(lim[0]), max=float(lim[1]))
        joint("slider", "sa-montee", "sa-puits", "sa-chariot", (0, 0, y0), Z, X, (-y0 - .05, y.max() - y0 + .05))
        joint("revolute", "sa-bascule", "sa-chariot", "sa-meta", (0, 0, y0), Y, X, (-15, 10))      # + vers l'avant, comme dans le siège
        joint("slider", "sa-suivi", "sa-chariot", "sa-suiveur", (R0, 0, y0), X, Y)
        d.call("joint.cam", a="sa-bascule", b="sa-suivi", profile={"sketch": "sa-meta-loi"}, tip={"occurrence": "sa-suiveur:1", "point": [R0, 0., y0]})
        d.call("joint.motion_link", a="sa-suivi", b="sa-montee", ratio=1.0)
        val = lambda n: [w_["values"][0]["value"] for w_ in d.call("joint.list")["joints"] if w_["name"] == n][0]
        names, err = list(dw.bodies(d)), 0.0
        one = [n for n in names if n.startswith("sa-puits-flasque")]
        ok("flasques d'un seul bloc", len(one) == 2, str(one))
        if check is not None:
            return contacts(d, check)
        for t in (0, 3, 6, 10, 0, -2.5, -5, -7.5, -10, -12.5, -15, 0):
            d.call("joint.drive", joint="sa-bascule", value=float(t))
            err = max(err, abs(val("sa-montee") - (float(np.interp(-t, a, y)) - y0)), abs(val("sa-bascule") - t))
        ok("montee conforme a la loi", err < .05, "{:.3f} mm d'ecart".format(err))
        for t, want in ((40, 10), (-40, -15)):
            d.call("joint.drive", joint="sa-bascule", value=float(t))
            ok("butee a {} deg".format(want), abs(val("sa-bascule") - want) < .1, "{:.2f}".format(val("sa-bascule")))
        d.call("joint.drive", joint="sa-bascule", value=0.)
        far = 0.0
        for goal in (-8, 5):                           # main qui tire le haut du mât le long de son arc
            d.call("joint.drive", joint="sa-bascule", value=0.)
            w_ = math.radians(-goal)
            q_ = np.array([[math.cos(w_), -math.sin(w_)], [math.sin(w_), math.cos(w_)]]) @ u
            d.call("joint.reach", occurrence="sa-meta:1", at=[float(u[0]), 0., float(u[1])], point=[float(q_[0]), 0., float(q_[1])])
            far = max(far, abs(val("sa-bascule") - goal), 10 * abs(val("sa-montee") - (float(np.interp(-val("sa-bascule"), a, y)) - y0)))
        ok("mat tire a la souris, montee suivie", far < 1, "{:.2f}".format(far))
        d.call("joint.drive", joint="sa-bascule", value=0.)
        for n, pre, col in (("flasque", ("sa-puits-flasque", "sa-puits-traverse"), "#D9822B"), ("voisin", ("sa-puits-platine", "sa-puits-moyeu"), "#C8CCD0"), ("chemin", ("sa-puits-chemin",), "#4A5058"), ("tampon", ("sa-puits-tampon",), "#C8322B"),
                            ("bras", ("sa-meta-galet-bras", "sa-meta-montant"), "#6A3FB5"), ("axe", ("sa-meta-galet-axe", "sa-meta-cheville"), "#8A93A0"), ("bague", ("sa-meta-galet-bague",), "#C9A36A"), ("galet", ("sa-meta-galet-av", "sa-meta-galet-ar"), "#E8EDF3")):
            d.call("appearance.assign", bodies=[q for q in names if q.startswith(pre)], color=col, name="sa-c-" + n)
        d.call("browser.visibility", items=["sa-meta-loi", "sa-chariot-repere", "sa-suiveur-repere"], visible=False)
        for vue, t, yaw, pitch, hide in (("repos", 0, -.7, .35, ()), ("recul", -15, 0, 0, ("sa-meta-montant-d", "sa-meta-galet-bras-d")), ("avant", 10, 0, 0, ("sa-meta-montant-d", "sa-meta-galet-bras-d"))):
            d.call("joint.drive", joint="sa-bascule", value=float(t))
            if hide:
                d.call("browser.visibility", items=list(hide), visible=False)
            d.tool("screenshot", path=os.path.join(M.k.OUT_DIR, "st62_puits2_{}.png".format(vue)), source="model", width=900, height=900, camera={"target": [-20, 0, 10 if hide else 60], "yaw": yaw, "pitch": pitch, "distance": 620 if hide else 900})
            if hide:
                d.call("browser.visibility", items=list(hide), visible=True)
        d.call("joint.drive", joint="sa-bascule", value=0.)
        vol = {n: b["volume_mm3"] for n, b in dw.bodies(d).items()}
        m_ = lambda p, rho: sum(v for n, v in vol.items() if n.startswith(p)) * rho / 1e6
        print("  masse : flasques et traverses alu {:.2f} kg, chemins acier {:.2f}, galets et axes acier {:.2f}, bras alu {:.2f}".format(m_(("sa-puits-flasque", "sa-puits-traverse"), 2.8), m_("sa-puits-chemin", 7.85), m_(("sa-meta-galet-a",), 7.85), m_("sa-meta-galet-bras", 2.8)))
        d.call("file.save", path=out.replace("\\", "/"))
    print("ECARTS :", bad or "aucun", "|", out)


def contacts(d, part):
    """Galets, axes et bras contre flasques, chemins et tampons. Partie 4 = témoin : le mât bascule sans monter, le contrôle doit le voir."""
    import dw_common as dw
    for _ in (0,):
        names = [n for n in dw.bodies(d) if "repere" not in n]
        mob, fix = [n for n in names if n.startswith("sa-meta") and "bague" not in n and not n.endswith("-d")], [n for n in names if n.startswith("sa-puits") and not n.endswith("-d")]      # côté gauche : le droit est son miroir
        if part == 4:
            d.call("joint.delete", joint="sa-montee")
            d.call("occurrence.ground", occurrence="sa-chariot:1", grounded=True)
        for t in ((0, 5, 10), (-2.5, -5, -7.5), (-10, -12.5), (-14, -15), (-10,), (5, -2.5), (10, -5), (-7.5, -12.5), (-15,))[part]:
            d.call("joint.drive", joint="sa-bascule", value=float(t))
            r = d.call("inspect.interference", bodies=mob, against=fix, skip_within="occurrence", limit=200, budget_s=35)
            if r.get("truncated") or r.get("pairs_not_checked"):
                print("INCOMPLET", t, str(r)[:300])
                continue
            h = {(q["a"][8:], q["b"][9:]): round(float(q.get("volume_mm3", q.get("volume", 0)) or 0), 1) for q in r["interferences"]}
            big = {q: v for q, v in h.items() if v > 3}
            print("{} bascule {:+.1f} | {}".format("temoin" if part == 4 else "ECART " if big else "ok    ", t, big or "roulement seul, {} mm3 au plus".format(max(h.values(), default=0))), flush=True)


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "calcul"
    if mode == "calcul":
        calc()
    elif mode.startswith("place"):
        place(int(mode[-1]))
    elif mode == "maquette":
        maquette()
    elif mode.startswith("verif"):
        maquette(int(mode[-1]))
