# DirtWing — st73 : nageoire légère dessinée (décision de Steven, 2026-12-27) : mousse polyuréthane, une entretoise mince par vis en verre, peaux en verre.
# Même surface sous le pied arrière et même rangée de vis que siege-selle-10 (cinq sur sept) ; largeur plafonnée à 180 mm, arrière affiné et raccourci de 15 cm. Calcul : st72.
# Fichier à part : model/theoric/nageoire-legere.sc ; le siège n'est pas modifié. Usage : py -3.13 st73_nageoire_dessin.py
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..")]
import st40_maquette as B         # noqa: E402

dw, M, L = B.dw, B.M, B.L
OUT = os.path.join(M.k.OUT_DIR, "nageoire-legere.sc")
D, ROOT, BACK = B.s.DECK, B.ROOT, 30.0
SCREWS = [x - BACK for x in B.FIN_SCREWS][:5]      # les deux vis du bout arrière disparaissent avec les 15 derniers centimètres (546 g sinon)
X = (-1008., -970., -930., -890., -850., -810., -770., -730., -690., -640., -580., -500., -440., -380., -340.)      # une section au droit de chaque entretoise
W_MAX, T, RIB, LIMIT = 180.0, .5, 1.0, 450.0      # mm, mm, mm, g
RHO = {"mousse": .06, "peau": 1.86, "entretoise": 1.86, "patte": 1.86, "insert": 2.8, "bord": .95}
smooth = lambda u: float(np.clip(u, 0, 1)) ** 2 * (3 - 2 * float(np.clip(u, 0, 1)))


FIN0 = B.fin


def old(x):
    """Demi-largeur du modèle actuel (st40, reculée par st63, élargie par st67)."""
    return FIN0(x + BACK)[0] + 25.0 * smooth((x + 200) / -360)


SURF = lambda x: (old(x), *FIN0(x + BACK)[1:])


def top(x, y):
    B.fin = SURF
    try:
        return B.fin_top(x, y)
    finally:
        B.fin = FIN0


def width(x):
    return min(old(x) - ROOT, W_MAX) * (1 - .8 * smooth((-700 - x) / 310))


def skin(x, s):
    """Épaisseur de peau : 1,2 mm à la racine sous le pied, 0,5 mm au bord et ailleurs."""
    return T + (.7 if -765 < x < -330 else .25) * max(0.0, 1 - s / 140)


def section(x, inner=False):
    w, a = width(x), 0.0
    if inner:
        a, w = 1.0, w - 1.0
    yy = np.linspace(a, w, 15)
    wd = width(x)
    hi = np.array([top(x, ROOT + v) for v in yy])
    lo = hi - (22 - 14 * yy / wd)
    if inner:
        t = np.array([skin(x, v) for v in yy])
        hi, lo = hi - t, lo + t
    return yy + ROOT, hi, lo


def loft(d, name, y, inner):
    secs = []
    for q, x in enumerate(X):
        yy, hi, lo = section(x, inner)
        x_ = x + (.6 if q == 0 else -.6 if q == len(X) - 1 else 0) * inner
        nm = "{}-s{}".format(name, q)
        d.call("sketch.create", plane={"origin": [float(x_), 0, 0], "x_dir": [0, 1, 0], "y_dir": [0, 0, 1]}, name=nm)
        U = lambda a, b: [float(y * a), float(D + b)]
        d.call("sketch.spline.fit_point", points=[U(a, b) for a, b in zip(yy, hi)])
        d.call("sketch.line", points=[U(yy[-1], hi[-1]), U(yy[-1], lo[-1])])
        d.call("sketch.spline.fit_point", points=[U(a, b) for a, b in zip(yy[::-1], lo[::-1])])
        d.call("sketch.line", points=[U(yy[0], lo[0]), U(yy[0], hi[0])])
        d.call("sketch.finish")
        secs.append({"sketch": nm})
    d.call("solid.loft", sections=secs, operation="new", body_name=name, name=name + "-lisse")


def plate(d, name, x, pts, th):
    d.call("sketch.create", plane={"origin": [float(x - th / 2), 0, 0], "x_dir": [0, 1, 0], "y_dir": [0, 0, 1]}, name=name + "-esq")
    d.call("sketch.line", points=[[float(a), float(b)] for a, b in pts], closed=True)
    d.call("sketch.finish")
    d.call("solid.extrude", sketch=name + "-esq", distance=float(th), operation="new", body_name=name, name=name + "-ext")


def cyl(d, name, a, b, dia, **kw):
    v = np.subtract(b, a)
    lg = float(np.linalg.norm(v))
    d.call("solid.cylinder", base=[float(q) for q in a], axis=[float(q) for q in v / lg], diameter=dia, height=lg, name=kw.pop("tag", name), **(kw or {"operation": "new", "body_name": name}))


def edge(d, name, y, dia):
    """Jonc souple du bord, d'un seul trait : un méplat collé sur la tranche de 8 mm, sans déborder dessus ni dessous."""
    pt = [[float(x), float(y * (ROOT + width(x) + 2.8)), float(D + top(x, ROOT + width(x)) - 4)] for x in np.linspace(X[0] + 8, X[-1] - 8, 16)]
    d.call("sketch.create3d", name=name + "-fil")
    path = d.call("sketch.spline3d", points=pt)["curves"]
    d.call("sketch.finish")
    d.call("solid.pipe", path_sketch=name + "-fil", path=path, diameter=float(dia), operation="new", body_name=name, name=name + "-tube")


def cut(d, target, tools, keep=True):
    print("   decoupe", target, tools[0], flush=True)
    d.call("solid.combine", name="{}-moins-{}-{}".format(target, tools[0], len(dw.features(d, target))), operation="cut", target=target, tools=tools, keep_tools=keep)


def fin(d, n, y):
    p = "sa-nageoire-{}-".format(n)
    loft(d, p + "peau", y, False)
    loft(d, p + "mousse", y, True)
    edge(d, p + "bord", y, 8.0)                                        # jonc plein de 8 mm
    cut(d, p + "bord", [p + "peau"])
    cut(d, p + "peau", [p + "mousse"])
    ribs = []
    for j, x in enumerate(SCREWS):
        yy, hi, lo = section(x, True)
        g = min(60.0, width(x) - 12)                                      # gousset : descend de 39 mm contre le longeron
        low = lambda v: float(np.interp(v, yy, lo))
        c = .6                                                            # joint de colle entre l'entretoise et la peau
        a0, a1, y1 = ROOT + 2, ROOT + g, yy[-1] - c
        under = low(a1) - 2.0
        inn = [v for v in yy if a0 < v < y1]
        pts = [(a0, hi[0] - c), *[(v, float(np.interp(v, yy, hi)) - c) for v in inn], (y1, float(np.interp(y1, yy, hi)) - c), (y1, low(y1) + c)]
        pts += [(v, low(v) + c) for v in inn[::-1] if v > a1 + 1] + [(a1, low(a1) + c), (a1, under), (a0, -60.0)]
        nm = "{}entretoise-{}".format(p, j)
        plate(d, nm, x, [(y * a, D + b) for a, b in pts], RIB)
        plate(d, "{}fente{}".format(p, j), x, [(y * a, D + b) for a, b in ((a0, lo[0] + 4), (a1, low(a1) + 4), (a1, under), (a0, -60.0))], RIB)
        cut(d, p + "peau", ["{}fente{}".format(p, j)], keep=False)                     # la peau du dessous est fendue au passage du gousset
        zlo = float(lo[0]) - 1.6
        plate(d, "{}patte-{}".format(p, j), x, [(y * ROOT, D + zlo), (y * (ROOT + 2), D + zlo), (y * (ROOT + 2), D - 60), (y * ROOT, D - 60)], 40.0)
        cyl(d, "{}insert-{}".format(p, j), (x, y * ROOT, D - 11), (x, y * (ROOT + 17), D - 11), 10)
        cyl(d, "{}vis-{}".format(p, j), (x, y * 124, D - 11), (x, y * (ROOT + 15), D - 11), 6)
        cut(d, nm, ["{}insert-{}".format(p, j)])
        cyl(d, "{}foret{}".format(p, j), (x, y * (ROOT - 5), D - 11), (x, y * (ROOT + 9), D - 11), 10)
        cut(d, p + "peau", ["{}foret{}".format(p, j)], keep=False)        # outil qui dépasse : un cylindre affleurant bloque la découpe
        ribs += [nm, "{}insert-{}".format(p, j)]
    cut(d, p + "mousse", ribs)
    for j in range(len(SCREWS)):                                          # l'insert est percé en dernier, sinon un bouchon reste dans son trou
        cut(d, "{}insert-{}".format(p, j), ["{}vis-{}".format(p, j)])


def main():
    ck = dw.Checks()
    with dw.sc.headless(design=None, allow_paths=[M.k.OUT_DIR]) as d:
        fin(d, "g", 1)
        left = sorted(dw.bodies(d))
        d.call("solid.mirror", bodies=left, plane="XZ", body_names=[w.replace("-g-", "-d-") for w in left], name="sa-nageoire-miroir")      # côté droit : miroir exact
        b = dw.bodies(d)
        for n in "gd":
            m = {k: sum(v["volume_mm3"] for w, v in b.items() if w.startswith("sa-nageoire-{}-{}".format(n, k))) * r / 1e3 for k, r in RHO.items()}
            m["resine bue"] = 2 * np.trapezoid([width(x) for x in np.linspace(X[0], X[-1], 200)], np.linspace(X[0], X[-1], 200)) * 1e-4
            ck.true("nageoire {} sous 450 g, vis a part".format(n), sum(m.values()) <= LIMIT, "{:.0f} g : {}".format(sum(m.values()), {k: round(v) for k, v in m.items()}))
        ck.true("cinq vis en alu par cote", sum("-vis-" in w for w in b) == 10, "{:.0f} g les 10".format(sum(v["volume_mm3"] for w, v in b.items() if "-vis-" in w) * 2.8e-3))
        xs = np.linspace(-638, -448, 20)
        ck.true("largeur inchangee sous le pied arriere (X -638 a -448)", all(abs(width(x) - (old(x) - ROOT)) < .5 for x in xs), "{:.0f} a {:.0f} mm ; maxi {:.0f}".format(width(-448), width(-638), max(width(x) for x in np.linspace(X[0], X[-1], 200))))
        names, hit = [w for w in b if "-g-" in w], []
        for w in names:                                                   # côté droit : miroir
            r = B.full(d, bodies=[w], against=[v for v in names if v > w], limit=100)["interferences"]
            hit += ["{} / {} ({:.1f})".format(q["a"], q["b"], float(q.get("volume_mm3", q.get("volume", 0)) or 0)) for q in r if float(q.get("volume_mm3", q.get("volume", 0)) or 0) > 1]
        ck.true("aucune piece ne se croise", not hit, "; ".join(hit)[:900])
        for k, c in (("mousse", "#F2D27A"), ("peau", "#D9E4DC"), ("entretoise", "#4F8F89"), ("patte", "#4F8F89"), ("insert", "#C8CCD0"), ("vis", "#8A9098"), ("bord", "#F07820")):
            d.call("appearance.assign", bodies=[w for w in b if "-{}".format(k) in w], color=c, name="nl-" + k)
        L.shots(d, "nageoire", (("dessus", [-670, 0, -260], -2.3, .75, 1250), ("dessous", [-670, 250, -290], 2.2, -.5, 800)))
        d.call("file.save", path=OUT.replace("\\", "/"))
    print("st73 : {} controles, {} ecart(s)".format(ck.count, len(ck.failures)))
    return len(ck.failures)


if __name__ == "__main__":
    sys.exit(main())
