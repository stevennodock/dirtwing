# DirtWing — étude st63 : le puits à galets (st62) dans le siège complet (st40).
# Usage : py -3.13 cad/solidcraft/studies/st63_siege_puits.py <siege0|siege1|lacet0|lacet1|lacet2|lacet3|puits>   -> siege0 enregistre model/theoric/siege-selle-9.sc
# La construction et les essais sont ceux de siege-selle-7 ; juste avant les essais, l'axe de bascule et ses branches sont remplacés par le puits.
import math
import os
import sys

import numpy as np

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")]
import st40_maquette as B  # noqa: E402
import st62_puits_galets as z  # noqa: E402

M, dw = B.M, B.dw
ROLL = ("sa-meta-galet-av", "sa-meta-galet-ar-", "sa-chariot", "sa-palpeur")      # galets tangents à leur piste : contrôlés à part (st62 verif) ; repères cachés
ROLL = tuple(n for n in ROLL)
NEW = ("sa-puits", "sa-meta-galet")
OUT, TAG, AFTER = "siege-selle-9.sc", "st63", None                        # st67 : autre fichier, et suite de la construction (d, ck, st, i)
AHEAD, FIN_BACK = 560.0, 30.0                                             # axe du mât devant l'axe de roue (accord de Steven, 2026-12-27) ; il était à 530 : nageoires vissées aux longerons, donc reculées d'autant
PAD_LOW, E_META = 80.0, np.array([-.569, .822])                           # bourrelet de la patte coupé sous 80 mm le long du métatarse : garde-roue, roue en butée et mât tourné
X, Y, Z = [1., 0., 0.], [0., 1., 0.], [0., 0., 1.]


def is_roll(n):
    return n.startswith(ROLL) and not n.startswith("sa-meta-galet-arret")


def board():
    """Roue, planche et nageoires reculées par rapport au mât : chez Gaspard, elles ne bougent pas."""
    c, fin = B.c, B.fin
    c.WHEEL_X = -AHEAD
    c.WHEEL_PIVOT = (c.WHEEL_X - 551.2, c.WHEEL_PIVOT[1])
    B.fin = lambda x: fin(x + FIN_BACK)
    B.FIN_X, B.FIN_SCREWS = tuple(x - FIN_BACK for x in B.FIN_X), tuple(x - FIN_BACK for x in B.FIN_SCREWS)
    B.LIFT = 1.0 + max(B.fin_top(*(np.array(B.REAR[:2]) + u * B.e_ + v * np.array([-B.e_[1], B.e_[0]]))) for u in np.linspace(-15, 100, 9) for v in (-44, -25, 0, 25, 44))


def trim(d, ck):
    """Coupe le bas des deux bourrelets de la patte."""
    m = np.array([E_META[1], -E_META[0]])
    vol = lambda n: dw.bodies(d)["sa-meta-bourrelet-" + n]["volume_mm3"]
    for n, y1 in (("g0", 100.), ("d0", -60.)):
        v0, nm = vol(n), "sa-meta-coupe-" + n
        d.call("sketch.create", plane={"origin": [0, y1, 0], "x_dir": X, "y_dir": Z}, name=nm + "-esq")
        d.call("sketch.line", points=[[float(v) for v in E_META * a + m * b] for a, b in ((PAD_LOW, 300), (PAD_LOW, -300), (PAD_LOW - 300, -300), (PAD_LOW - 300, 300))], closed=True)
        d.call("sketch.finish")
        d.call("solid.extrude", sketch=nm + "-esq", distance=40., operation="cut", targets=["sa-meta-bourrelet-" + n], name=nm)
        ck.true("bourrelet {} retaille en bas".format(n), .8 < vol(n) / v0 < .95, "{:.0f} % garde".format(100 * vol(n) / v0))


def install(d, ck):
    trim(d, ck)
    dw.delete_joint(d, "sa-bascule")
    for p in ("sa-pivot-bascule", "sa-noix-bras"):
        dw.delete_features(d, p)
    ck.true("ancien axe de bascule et branches retires", not [n for n in dw.bodies(d) if n.startswith(("sa-pivot-bascule", "sa-noix-bras"))])
    z.build(d)
    z.hardware(d)
    a, y, *_ = z.law()
    y0 = float(np.interp(0, a, y))
    for n, x in (("sa-chariot", 0.), ("sa-palpeur", z.R0)):
        d.call("solid.cylinder", base=[x, -2., y0], axis=Y, diameter=3, height=4., body_name=n + "-repere", name=n + "-repere-c")
        dw.to_component(d, n, n, False)
    w = np.radians(np.arange(-18, 14.1, .5))
    rc = lambda v: z.R0 + float(np.interp(-math.degrees(v), a, y)) - y0
    prof = [(rc(v) * math.cos(v), rc(v) * math.sin(v)) for v in w]
    r1, r2 = rc(w[-1]), rc(w[0])
    prof += [((r1 + (r2 - r1) * v) * math.cos(g_), (r1 + (r2 - r1) * v) * math.sin(g_)) for v, g_ in zip(np.linspace(0, 1, 90)[1:-1], np.linspace(w[-1], 2 * math.pi + w[0], 90)[1:-1])]
    d.call("sketch.create", plane={"origin": [0, 0, y0], "x_dir": X, "y_dir": Z}, name="sa-meta-montee-loi")
    d.call("sketch.line", points=[[float(v[0]), float(v[1])] for v in prof], closed=True)
    d.call("sketch.finish")
    d.call("component.move_features", features=dw.features(d, "sa-puits"), component="sa-tourelle")
    d.call("component.move_features", features=dw.features(d, "sa-meta-galet") + ["sa-meta-montee-loi"], component="sa-meta")
    bad = []

    def joint(kind, name, p, q, at, z_, x_, lim=None):
        o = lambda c: {"occurrence": c, "point": [float(v) for v in at], "z": z_, "x": x_}
        bad.extend(d.call("joint.create", type=kind, name=name, a=o(p), b=o(q), flip=True).get("conflicts") or [])
        if lim:
            d.call("joint.limits", joint=name, index=0, min=float(lim[0]), max=float(lim[1]))
    joint("slider", "sa-leve", "sa-tourelle", "sa-chariot", (0, 0, y0), Z, X, (-y0 - .05, y.max() - y0 + .05))
    joint("revolute", "sa-bascule", "sa-chariot", "sa-meta", (0, 0, y0), Y, X, (-15, 10))
    joint("slider", "sa-palpe", "sa-chariot", "sa-palpeur", (z.R0, 0, y0), X, Y)
    d.call("joint.cam", a="sa-bascule", b="sa-palpe", profile={"sketch": "sa-meta-montee-loi"}, tip={"occurrence": "sa-palpeur:1", "point": [z.R0, 0., y0]})
    d.call("joint.motion_link", a="sa-palpe", b="sa-leve", ratio=1.0)
    ck.true("liaisons du puits sans conflit", not bad, str(bad)[:300])
    names = list(dw.bodies(d))
    # pièces d'un même ensemble : la suite des essais ne les compare pas entre elles
    mine = [n for n in names if n.startswith("sa-puits")]
    r = d.call("inspect.interference", bodies=mine, against=[n for n in names if n.startswith(("sa-tourelle", "sa-noix", "sa-pied"))], limit=200)
    h = {"{} / {}".format(q["a"], q["b"]): round(float(q.get("volume_mm3", q.get("volume", 0)) or 0), 1) for q in r["interferences"]}
    ck.true("puits pose sur la tourelle sans la mordre", not r.get("pairs_not_checked") and not {k_: v for k_, v in h.items() if v > .5}, str(h)[:900])
    err = 0.0
    val = lambda n: B.val0(d, n)
    cp = d.call("edit.checkpoint")["checkpoint"]          # la jambe du pilote suit le mât : on remet tout en place après l'essai
    for t in (10, 5, -4, -10, -15, 0):
        d.call("joint.drive", joint="sa-bascule", value=float(t))
        err = max(err, abs(val("sa-bascule") - t), abs(val("sa-leve") - (float(np.interp(-t, a, y)) - y0)))
    d.call("edit.restore_checkpoint", checkpoint=cp)
    ck.true("le mat monte selon la loi en basculant", err < .05, "{:.3f}".format(err))
    for n, pre, col in (("flasque", ("sa-puits-flasque", "sa-puits-traverse"), "#D9822B"), ("chemin", ("sa-puits-chemin", "sa-puits-vis", "sa-puits-tete"), "#4A5058"), ("tampon", ("sa-puits-tampon",), "#C8322B"), ("levre", ("sa-puits-levre",), "#E8EDF3"), ("souf", ("sa-puits-soufflet",), "#23262B"),
                        ("bras", ("sa-meta-galet-bras",), "#5FA8A0"), ("axe", ("sa-meta-galet-axe", "sa-meta-galet-av", "sa-meta-galet-ar", "sa-meta-galet-entretoise", "sa-meta-galet-clip"), "#8A93A0"), ("bague", ("sa-meta-galet-bague", "sa-meta-galet-rondelle"), "#C9A36A")):
        d.call("appearance.assign", bodies=[q for q in names if q.startswith(pre)], color=col, name="sa-p-" + n)
    d.call("browser.visibility", items=["sa-meta-montee-loi", "sa-chariot-repere", "sa-palpeur-repere"], visible=False)
    vol = {n: b["volume_mm3"] for n, b in dw.bodies(d).items() if n.startswith(NEW)}
    rho = lambda n: 7.85 if any(q in n for q in ("chemin", "vis", "tete", "axe", "galet-av", "galet-ar", "entretoise", "clip", "bague")) else 1.4 if any(q in n for q in ("levre", "soufflet", "tampon", "rondelle")) else 2.8
    print("   puits complet : {:.2f} kg".format(sum(v * rho(n) for n, v in vol.items()) / 1e6))


def main(mode):
    base, full, clash, legal = B.check, B.full, M.clash, None
    keep = lambda ns: [n for n in ns if not is_roll(n)]

    def full_(d, **kw):
        if "sa-noix-moyeu" in kw["bodies"]:            # liste des pièces nouvelles : y ajouter le puits
            kw["bodies"] = list(dict.fromkeys(list(kw["bodies"]) + [n for n in kw["against"] if n.startswith(NEW)]))
        return full(d, **{**kw, "bodies": keep(kw["bodies"]), "against": keep(kw["against"])})
    B.full, M.clash = full_, lambda d, names=None: clash(d, keep(names or list(dw.bodies(d))))

    def check(d, ck, *a):
        M.OUT, M.TAG = os.path.join(M.k.OUT_DIR, OUT), TAG
        install(d, ck)
        if AFTER:
            AFTER(d, ck, *a[1:3])
        ok_ = M.allowed
        M.allowed = lambda p, q: ok_(p, q) or all(n.startswith("sa-pied-cable") or n.startswith(("sa-puits-traverse",)) for n in (p, q))
        base(d, ck, *a)
        B.L.shots(d, "puits" + ("" if mode == "siege0" else "-" + mode), (("trois-quarts", [0, 0, -40], -.7, .3, 750), ("profil", [0, 0, -60], 0, 0, 750)))
    B.check = check
    board()
    return B.main(mode)


def trial():
    """Mise au point : le puits posé sur siege-selle-7 ouvert en lecture ; rien n'est enregistré."""
    ck = dw.Checks()
    M.TAG = "st63"
    with dw.sc.headless(design=None, allow_paths=[M.k.OUT_DIR]) as d:
        d.call("doc.open", path=os.path.join(M.k.OUT_DIR, "siege-selle-7.sc").replace("\\", "/"))
        install(d, ck)
        B.L.shots(d, "puits", (("trois-quarts", [0, 0, -40], -.7, .3, 750), ("profil", [0, 0, -60], 0, 0, 750)))
    return len(ck.failures)


if __name__ == "__main__":
    sys.exit(trial() if sys.argv[1] == "puits" else main(sys.argv[1]))
