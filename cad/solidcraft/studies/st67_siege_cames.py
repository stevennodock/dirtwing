# DirtWing — étude st67 : siège avec puits à galets (st63) ET cames ovales à deux gorges (st64, st65) ; lames qui plient.
# Usage : py -3.13 cad/solidcraft/studies/st67_siege_cames.py <siege0|siege1|lacet0|lacet1|lacet2|lacet3|pose0|pose1|pose2>   -> siege0 enregistre model/theoric/siege-selle-10.sc
# « pose » : construit et contrôle les cames sans les essais du siège. Version 9 et tibia-arc-2 validées par Steven le 2026-12-27.
# La patte est celle de la nouvelle loi de tension (st64). Une seule commande ici : la hauteur du siège (sa-cheville). Le tibia de st65 est posé dans le repère de la patte.
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..")]
import st63_siege_puits as W    # noqa: E402
import st35_cames_tibia as e    # noqa: E402
import st35_maquette as D       # noqa: E402
import st36_double_gorge as g   # noqa: E402
import st64_gorge_durcie as gz  # noqa: E402

B, M, dw, c = W.B, W.M, W.dw, W.B.c
Y1, YD, YE, Y2 = -17.0, -5.0, 7.0, 13.0          # plans : puissance 1, tirage long, tirage de la came de cheville, puissance 2
N_SEG = 12
disc, hull = D.disc, D.hull
rot = lambda v, a: np.array([v[0] * math.cos(a) - v[1] * math.sin(a), v[0] * math.sin(a) + v[1] * math.cos(a)])
LAW, RUN = {}, [True]
DIP = 6.5                                        # creux au dos de la coque de selle, au passage de la came de cheville (mm)
WIDER, EDGE = 25.0, 14.0                         # nageoires élargies, pied arrière écarté d'autant de la roue ; jonc souple du bord, diamètre (mm) [H]
LOW = 35.5                                       # deg de cheville depuis la croisière : arrêt bas du siège, avant que la selle touche la came de cheville
MOVING = ("sa-cameh", "sa-cameb", "sa-poulf", "sa-pouli", "sa-puis1a", "sa-puis1k", "sa-puis2a", "sa-puis2k", "sa-tirage", "sa-tiraget", "sa-mobile", "sa-rea", "sa-brinr", "sa-bring", "sa-brind", "sa-milr", "sa-milg", "sa-mild", "sa-mibr", "sa-mibg", "sa-mibd")
HEADS = (("r", "sa-brin-roue"), ("g", "sa-brin-aile-g"), ("d", "sa-brin-aile-d"))      # brin pris par la roue et par chaque aile : trois coulisses emboîtées, sans boucle, menées par le gréement de Gaspard
PULL = (-26.0, 80.0)                             # mm de brin commun depuis la croisière, somme des trois
SEGS = ["sa-lame{:02d}".format(j) for j in range(N_SEG)]
OLD = ("sa-femur-came", "sa-femur-cable", "sa-meta-poulie", "sa-meta-joue", "sa-meta-cable", "sa-bas-cable", "sa-bas-lame", "sa-bas-chape", "sa-haut-chape", "sa-bas-tube", "sa-haut-tige", "sa-pivot-genou", "sa-pivot-cheville")


class Study(M.Study):
    """Patte de la nouvelle loi ; la poulie de cheville de l'ancien câble n'est gardée que pour la construction, puis retirée."""

    def __init__(self):
        if not LAW:
            want = gz.Law()
            cs, r = gz.fitted(want, M.s4.Pack(2))
            LAW.update(cs=cs, r=r, law=gz.RealLaw(r, want.x0))
        keep = c.eccentric
        c.eccentric, gz.Leg.law, c.Leg = g.lever_law, LAW["law"], gz.Leg
        try:
            super().__init__()
        finally:
            c.eccentric, c.Leg = keep, gz.BASE
        self.pul = {**self.pul, "r": 11.8}


def motion(st, i):
    """Mouvements des cames, câbles et poulies le long de la descente du siège (indices de st.p)."""
    p, r, cs = st.p, LAW["r"], LAW["cs"]
    memo = {}
    F, I, q, _, _ = g.solve(p, lambda j: memo.setdefault(j, D.Frame(st, j)))
    x = np.asarray(p["x"])
    ang = lambda a: np.unwrap(np.arctan2(a[:, 1], a[:, 0]))
    fem, met = ang(np.array([w["f"].fz for w in q])), ang(np.array([w["f"].dm for w in q]))
    fem, met = fem - fem[i], met - met[i]
    leg = gz.Leg(p, st.pk)
    mob = np.array([leg.wrap(2, v) for v in p["th"]])
    mob -= mob[i]
    th, dl, h, phi = (np.interp(x, r["x"], r[w]) for w in ("th", "dl", "h", "phi"))
    th = th - th[i]
    b = c.REST - x
    e_ = g.RD_A * (th - met)
    return {"q": q, "x": x, "k0": i, "fem": fem, "met": met, "mob": mob, "th": th, "dl": dl, "h": h, "phi": phi, "b": b, "F": np.array([w["F"] for w in q]), "I": np.array([w["I"] for w in q]),
            "free": b * np.cos(dl) - np.array([float(cs(v, 1)) for v in phi]), "pf": g.RD_K * (th + fem) / g.R_F, "pi": (2 * mob - e_) / g.R_I, "rea": mob - e_}


def cams(d, ck, st, i):
    """Remplace l'ancien câble, sa came, sa poulie et les lames d'une pièce par le tibia de st65."""
    m, p, cs = motion(st, i), st.p, LAW["cs"]
    q, k0, x_ = m["q"], i, st.q(i)
    f, v = q[i]["f"], q[i]
    K, A, b0, x0 = f.K, f.A, f.b, float(p["x"][i])
    X_ = st.r[0] - st.r[0, i]                                             # commande : sa-cheville (deg), + quand le siège descend
    order = np.argsort(X_)
    xs = np.linspace(m["x"].min(), m["x"].max(), 12)
    ratio, _ = g.chain(st.pk, x0, f.side, xs, N_SEG)                     # deg par mm de compression
    P, th, _ = g.blade_nodes(st.pk, x0, f.side, N_SEG)
    A3, tw = np.array([x_["A"][0], 0, x_["A"][1]], float), np.array([x_["tib"][0], 0, x_["tib"][1]], float)
    nw = np.array([-tw[2], 0, tw[0]])
    if (x_["knee"] - x_["K"]) @ nw[[0, 2]] < 0:
        nw = -nw
    ch = float(np.sign(tw[0] * nw[2] - tw[2] * nw[0]))                    # -1 : repère retourné, les angles autour de Y changent de signe
    gone = [n for n in dw.bodies(d) if n.startswith(OLD)]
    vol0 = {n: dw.bodies(d)[n]["volume_mm3"] for n in gone}
    for w in OLD:
        dw.delete_features(d, w)
    ck.true("ancien cable, came et lames d'une piece retires", not [n for n in dw.bodies(d) if n.startswith(OLD)], "{} pieces".format(len(gone)))
    before, past = set(dw.bodies(d)), set(dw.features(d, ""))
    if True:
        fl = lambda a: [float(x) for x in a]
        v3 = lambda a, y: A3 + a[0] * tw + a[1] * nw + np.array([0, y, 0], float)      # repère du tibia vers le modèle
        vd = lambda a: a[0] * tw + a[1] * nw
        loc = lambda w: np.array([(np.asarray(w) - A3[[0, 2]]) @ tw[[0, 2]], (np.asarray(w) - A3[[0, 2]]) @ nw[[0, 2]]])

        def cut_join(name, cut, join):
            return {"operation": "cut", "targets": [cut]} if cut else {"operation": "join", "targets": [join]} if join else {"body_name": name, "operation": "new"}

        def bar(name, a, b, dia, cut=None, join=None):
            w = np.asarray(b, float) - np.asarray(a, float)
            lg = float(np.linalg.norm(w))
            d.call("solid.cylinder", base=fl(a), axis=fl(w / lg), diameter=float(dia), height=lg, name=name + "-cyl", **cut_join(name, cut, join))
        cyl = lambda name, at, y0, y1, dia, **kw: bar(name, v3(at, min(y0, y1)), v3(at, max(y0, y1)), dia, **kw)
        rod = lambda name, u0, u1, y, dia, **kw: bar(name, v3((u0, 0), y), v3((u1, 0), y), dia, **kw)

        def plate(name, pts, y0, y1, cut=None, join=None):
            y0, y1 = sorted((y0, y1))
            d.call("sketch.create", plane={"origin": [0, float(y1), 0], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]}, name=name + "-esq")
            d.call("sketch.line", points=[fl(v3(w, 0)[[0, 2]]) for w in pts], closed=True)
            d.call("sketch.finish")
            d.call("solid.extrude", sketch=name + "-esq", distance=float(y1 - y0), name=name + "-ext", **cut_join(name, cut, join))

        def ring(name, at, y0, y1, de, di):
            cyl(name, at, y0, y1, de)
            cyl(name + "-trou", at, min(y0, y1) - 1, max(y0, y1) + 1, di, cut=name)

        def groove(body, at, y, r, w=6.0, dia=4.0, first=False):
            """Gorge à flancs : fond au rayon r - demi-câble, flancs 2 mm au-dessus de l'axe du câble."""
            n = "{}-{:.0f}".format(body, y + 50)
            if first:
                cyl(body, at, y - w / 2, y + w / 2, 2 * (r - dia / 2))
            else:
                cyl(n + "-fond", at, y - w / 2, y + w / 2, 2 * (r - dia / 2), join=body)
            for s in (1, -1):
                cyl("{}-flanc{}".format(n, "gd"[s < 0]), at, y + s * w / 2, y + s * (w / 2 - 1), 2 * (r + 2), join=body)
        full = np.linspace(m["phi"][0], m["phi"][0] + 2 * math.pi, 145)[:-1]
        used = np.linspace(m["phi"][0] - .5, m["phi"][-1] + .05, 22)
        prof = lambda off, side: gz.points(cs, full, off) * [side, 1.0]

        def oval(body, at, y, side, w=6.0, dia=4.0, first=False):
            """Gorge excentrique : fond à une demi-épaisseur de câble sous le contour, flancs 2 mm au-dessus. side = -1 : came de cheville, en miroir."""
            plate(body + ("" if first else "-ovale"), at + prof(-dia / 2, side), y - w / 2, y + w / 2, join=None if first else body)
            for s in (1, -1):
                plate("{}-ovale-flanc{}".format(body, "gd"[s < 0]), at + prof(2.0, side), y + s * w / 2, y + s * (w / 2 - 1), join=body)
        # ---- tibia bas (fixe) : fourreaux, traverses, roulements
        for n, s in (("g", 1), ("d", -1)):
            y = s * e.Y_BL
            cyl("sa-bas-oeil-" + n, A, y - 12, y + 12, 41)
            plate("sa-bas-col-" + n, [(0, -19), (46, -19), (46, 19), (0, 19)], y - 12, y + 12, join="sa-bas-oeil-" + n)
            rod("sa-bas-fourreau-" + n, 44, e.MOUTH, y, e.TUBE[0], join="sa-bas-oeil-" + n)
            rod("sa-bas-creux-" + n, e.HEEL - 8, e.MOUTH + 1, y, e.TUBE[1], cut="sa-bas-oeil-" + n)
            cyl("sa-bas-logement-" + n, A, y - 13, y + 13, 32, cut="sa-bas-oeil-" + n)
            ring("sa-bas-roulement-" + n, A, y - 10, y + 10, 32, e.D_ANK)
            rod("sa-bas-bague-" + n, e.MOUTH - 30, e.MOUTH, y, e.TUBE[1])
            rod("sa-bas-bague-trou-" + n, e.MOUTH - 31, e.MOUTH + 1, y, e.ROD[0], cut="sa-bas-bague-" + n)
        for name, u0, z0 in (("pied", 240, -19), ("bouche", e.MOUTH - 45, -19)):
            plate("sa-bas-traverse-" + name, [(u0, z0), (u0 + 25, z0), (u0 + 25, z0 + 9), (u0, z0 + 9)], -26, 26)
        # ---- tibia haut : tiges serrées sur l'axe de genou
        for n, s in (("g", 1), ("d", -1)):
            y = s * e.Y_BL
            cyl("sa-haut-oeil-" + n, K, y - 12, y + 12, 38)
            plate("sa-haut-col-" + n, [(b0 - 40, -13), (b0, -13), (b0, 13), (b0 - 40, 13)], y - 12, y + 12, join="sa-haut-oeil-" + n)
            rod("sa-haut-tige-" + n, b0 - e.L_ROD, b0 - 38, y, e.ROD[0], join="sa-haut-oeil-" + n)
            rod("sa-haut-creux-" + n, b0 - e.L_ROD - 1, b0 - 48, y, e.ROD[1], cut="sa-haut-oeil-" + n)
            cyl("sa-haut-alesage-" + n, K, y - 13, y + 13, e.D_KNEE, cut="sa-haut-oeil-" + n)
            rod("sa-haut-bague-" + n, b0 - e.L_ROD, b0 - e.L_ROD + 30, y, e.TUBE[1])
            rod("sa-haut-bague-trou-" + n, b0 - e.L_ROD - 1, b0 - e.L_ROD + 31, y, e.ROD[0], cut="sa-haut-bague-" + n)
        cyl("sa-pivot-genou", K, -88, 88, e.D_KNEE)
        # ---- bras du siège : paliers dans ses plaques, bras central et poulie du bras
        for n, s in (("g", 1), ("d", -1)):
            cyl("sa-femur-logement-" + n, K, s * 71, s * 81, 26, cut="sa-femur-plaque-" + n)
            ring("sa-femur-roulement-" + n, K, s * 72, s * 80, 26, e.D_KNEE)
        plate("sa-femur-bras", hull(disc(K, 24), disc(v["F"], 13)), 0.5, 8.5)
        plate("sa-femur-bras-b", hull(disc(K, 24), disc(f.sp[0], 17)), 0.5, 8.5, join="sa-femur-bras")
        plate("sa-femur-bras-c", hull(disc(f.sp[0], 17), disc(f.sp[1], 17)), 0.5, 8.5, join="sa-femur-bras")
        cyl("sa-femur-bras-passage", K, 0, 9, 24, cut="sa-femur-bras")
        for j, w in enumerate(f.sp):
            cyl("sa-femur-bras-boulon{}".format(j), w, 0, 9, 20, cut="sa-femur-bras")
        cyl("sa-femur-bras-trou", v["F"], 0, 9, 16, cut="sa-femur-bras")
        cyl("sa-femur-axe-poulie", v["F"], -10, 8.5, 16)
        # ---- métatarse : axe de cheville d'une seule pièce, joues et poulie du métatarse
        for n, s in (("g", 1), ("d", -1)):
            cyl("sa-meta-plaque-trou-" + n, A, s * 71, s * 81, e.D_ANK, cut="sa-meta-plaque-" + n)
        cyl("sa-pivot-cheville", A, -88, 88, e.D_ANK)
        for n, y0, y1 in (("d", -13.5, -9.5), ("g", -0.5, 3.0)):
            nm = "sa-meta-joue-" + n
            plate(nm, hull(disc(A, 17), disc(v["I"], 10)), y0, y1)
            cyl(nm + "-a", A, y0 - 1, y1 + 1, e.D_ANK, cut=nm)
            cyl(nm + "-i", v["I"], y0 - 1, y1 + 1, 12, cut=nm)
        cyl("sa-meta-axe-poulie", v["I"], -13.5, 3.0, 12)
        # ---- cames : deux gorges chacune, folles sur aiguilles ; ancrages des câbles de puissance sur l'axe d'en face
        oval("sa-cameh-roue", K, Y1, 1, first=True)
        cyl("sa-cameh-moyeu", K, -20, -1.5, 36, join="sa-cameh-roue")
        groove("sa-cameh-roue", K, YD, g.RD_K)
        cyl("sa-cameh-logement", K, -21, 0, 26, cut="sa-cameh-roue")
        ring("sa-cameh-roulement", K, -19, -3, 26, e.D_KNEE)
        groove("sa-cameb-roue", A, YE, g.RD_A, first=True)
        oval("sa-cameb-roue", A, Y2, -1)
        cyl("sa-cameb-logement", A, 3, 17, 32, cut="sa-cameb-roue")
        ring("sa-cameb-roulement", A, 4, 16, 32, e.D_ANK)
        for body, at, side, y_ in (("sa-cameh-roue", K, 1, Y1), ("sa-cameb-roue", A, -1, Y2)):      # trois trous : on voit la came tourner
            c_ = prof(0, side)
            for j, a in enumerate((2.55, 3.35, 5.6)):
                n_ = np.array([side * math.cos(a), math.sin(a)])
                rim = float((c_ @ n_)[np.argmax((c_ @ n_) / np.linalg.norm(c_, axis=1))])
                w_ = min(18.0, rim - 6 - 21 - 1)                          # entre le moyeu et le fond de gorge
                cyl("{}-jour{}".format(body, j), at + (21 + w_ / 2) * n_, y_ - 4, y_ + 4, w_, cut=body)
            pt = gz.points(cs, used) * [side, 1.0]
            for j, (u, w) in enumerate(zip(pt[:-1], pt[1:])):             # câble posé dans la gorge
                bar("{}-cablep{}".format(body[:-5], j), v3(at + u, y_), v3(at + w, y_), g.D_POW)
        groove("sa-poulf-roue", v["F"], YD, g.R_F, w=7, first=True)
        cyl("sa-poulf-alesage", v["F"], -10, 0, 22, cut="sa-poulf-roue")
        for body, at, r_, w_ in (("sa-poulf-roue", v["F"], 14.0, 3.4), ("sa-pouli-roue", v["I"], 11.0, 3.4)):
            pass
        ring("sa-poulf-roulement", v["F"], -8.5, -1.5, 22, 16)
        groove("sa-pouli-roue", v["I"], YD, g.R_I, w=7, first=True)
        cyl("sa-pouli-alesage", v["I"], -10, 0, 16, cut="sa-pouli-roue")
        ring("sa-pouli-roulement", v["I"], -8.5, -1.5, 16, 12)
        # ---- câbles de puissance, croisés : demi-longueurs qui coulissent l'une dans l'autre (chacune pivote à son bout)
        dl, L0, half = float(m["dl"][k0]), float(m["free"][k0]), float(m["free"].max()) / 2 + 3
        u1, u2 = np.array([math.cos(dl), math.sin(dl)]), np.array([-math.cos(dl), math.sin(dl)])      # de l'ancrage vers la came
        for nm, y, o_, u_, near, far, r_ in (("1", Y1, A, u1, "a", "k", 15), ("2", Y2, K, u2, "k", "a", 13)):
            bar("sa-puis{}{}-cable".format(nm, near), v3(o_ + r_ * u_, y), v3(o_ + half * u_, y), g.D_POW)
            bar("sa-puis{}{}-cable".format(nm, far), v3(o_ + (L0 - half) * u_, y), v3(o_ + L0 * u_, y), g.D_POW)
        cyl("sa-puis1a-ancre", A, Y1 - 3, Y1 + 3, 34)
        cyl("sa-puis1a-ancre-trou", A, Y1 - 4, Y1 + 4, e.D_ANK, cut="sa-puis1a-ancre")
        cyl("sa-puis2k-ancre", K, Y2 - 3, Y2 + 3, 30)
        cyl("sa-puis2k-ancre-trou", K, Y2 - 4, Y2 + 4, e.D_KNEE, cut="sa-puis2k-ancre")
        # ---- câble de tirage : brin long (deux demi-longueurs), retour vers la came de genou, boucle vers la poulie mobile
        m_ = (v["pI"] + v["pF"]) / 2
        lg = np.sqrt(np.clip(((m["F"] - m["I"]) ** 2).sum(1) - (g.R_F + g.R_I) ** 2, 1, None))
        half = float(lg.max()) / 2 + 6
        bar("sa-tirage-cable", v3(v["pI"], YD), v3(v["pI"] + half * v["u"], YD), g.D_PULL)
        bar("sa-tiraget-cable", v3(v["pF"] - half * v["u"], YD), v3(v["pF"], YD), g.D_PULL)

        def arcs(name, o, r, a0, a1, y, dia, n=7):
            w = np.linspace(a0, a1, n)
            pt = [o + r * np.array([math.cos(x), math.sin(x)]) for x in w]
            for j, (u, z) in enumerate(zip(pt[:-1], pt[1:])):
                bar("{}-{}".format(name, j), v3(u, y), v3(z, y), dia)
        az = lambda w: math.atan2(w[1], w[0])
        kf = v["F"] - K                                                   # brin came de genou -> poulie du bras : moment du même signe que le brin long
        L = float(np.hypot(*kf))
        cand = []
        for sF in (1, -1):
            a_ = az(kf) + math.asin((g.RD_K * 1.0 - sF * g.R_F) / L)
            u_ = np.array([math.cos(a_), math.sin(a_)])
            n_ = np.array([-u_[1], u_[0]])
            for s_ in (1, -1):
                pk_, pf_ = K + s_ * g.RD_K * n_, v["F"] + s_ * sF * g.R_F * n_
                err = abs(float((pf_ - pk_) @ n_))
                cand.append((err > .01, g.cross(pk_ - K, -(pf_ - pk_)) < 0, sF, pk_, pf_))
        good = [w for w in cand if not w[0] and not w[1]]
        good = good or [w for w in cand if not w[0]]
        aF0 = az(v["pF"] - v["F"])
        wrap = lambda a: (az(a - v["F"]) - aF0)
        # le câble arrive par-dessus la poulie (sens horaire vu de Y-) : on garde le brin qui en repart sans se retourner
        best = min(good, key=lambda w: (-wrap(w[4])) % (2 * math.pi) if (-wrap(w[4])) % (2 * math.pi) > .3 else 9)
        bar("sa-femur-cable-retour", v3(best[3], YD), v3(best[4], YD), g.D_PULL)
        arcs("sa-femur-cable-arc", v["F"], g.R_F, aF0, aF0 - (-wrap(best[4])) % (2 * math.pi), YD, g.D_PULL)
        horn = loc(x_["horn_at"])                                        # le brin file vers la came du pied
        dm = horn / np.linalg.norm(horn)
        for _ in range(4):                                                # la poulie mobile glisse dans l'axe du brin : ses tronçons restent alignés
            w_ = np.array([-dm[1], dm[0]])
            w_ = w_ if g.cross(g.RD_A * w_, -dm) < 0 else -w_              # côté du métatarse où descend le tirage de la came de cheville
            off = float(v["I"] @ w_)
            out = off - g.R_I if off < 0 else off + g.R_I                     # l'autre brin quitte la poulie du métatarse du côté opposé
            eD, eI = A + g.RD_A * w_, v["I"] + (out - off) * w_
            dm = horn - (eD + eI) / 2
            dm = dm / np.linalg.norm(dm)
        aI0 = az(v["pI"] - v["I"])
        d_ = (az(eI - v["I"]) - aI0) % (2 * math.pi)
        d_ = d_ if d_ < math.pi else d_ - 2 * math.pi
        arcs("sa-meta-cable-arc", v["I"], g.R_I, aI0, aI0 + d_, YD, g.D_PULL)
        SH = 145.0                                                        # [H] poulie mobile, distance à la cheville le long du métatarse
        sD, sI = eD + (SH - eD @ dm) * dm, eI + (SH - eI @ dm) * dm
        for nm, a_, z_, y in (("e", eD, sD, YE), ("i", eI, sI, YD)):
            l_ = float(np.linalg.norm(z_ - a_))
            ea = min(l_ + m["mob"].min() + PULL[0] - 3, (l_ + m["mob"].max() + PULL[1]) / 2 + 3)
            bar("sa-meta-cable-" + nm, v3(a_, y), v3(a_ + ea * (z_ - a_) / np.linalg.norm(z_ - a_), y), g.D_PULL)
            bar("sa-mobile-cable-" + nm, v3(z_ - ea * (z_ - a_) / np.linalg.norm(z_ - a_), y), v3(z_, y), g.D_PULL)
        c0, c1 = v3(sD, YE), v3(sI, YD)
        cs_, wd = (c0 + c1) / 2, float(np.linalg.norm(c1 - c0))
        e1, e2 = (c1 - c0) / wd, vd(dm)
        nx = np.cross(e1, e2)
        rs = wd / 2
        bar("sa-rea-roue", cs_ - 3.5 * nx, cs_ + 3.5 * nx, 2 * (rs - 2))
        for s in (1, -1):
            bar("sa-rea-flanc" + "gd"[s < 0], cs_ + s * 2.5 * nx, cs_ + s * 3.5 * nx, 2 * (rs + 2), join="sa-rea-roue")
        bar("sa-rea-alesage", cs_ - 5 * nx, cs_ + 5 * nx, 16, cut="sa-rea-roue")
        bar("sa-rea-roulement", cs_ - 3.5 * nx, cs_ + 3.5 * nx, 16)
        bar("sa-rea-roulement-trou", cs_ - 5 * nx, cs_ + 5 * nx, 10, cut="sa-rea-roulement")
        bar("sa-mobile-axe", cs_ - 9 * nx, cs_ + 9 * nx, 10)
        low = cs_ + (rs + 14) * e2
        for s in (1, -1):
            bar("sa-mobile-flasque" + "gd"[s < 0], cs_ + s * 6.5 * nx, low + s * 6.5 * nx, 5)
        bar("sa-mobile-pied", low - 9 * nx, low + 9 * nx, 8)
        w = np.linspace(0, math.pi, 9)
        pt = [cs_ - rs * math.cos(x) * e1 + rs * math.sin(x) * e2 for x in w]
        for j, (u, z) in enumerate(zip(pt[:-1], pt[1:])):
            bar("sa-mobile-cable-arc{}".format(j), u, z, g.D_PULL)
        end = v3(horn, 0)
        gap_ = float(np.linalg.norm(end - low))
        top_ = float(m["mob"][X_ <= LOW + .5].max())
        ub, g0, g1 = (end - low) / gap_, gap_ - top_ - PULL[1], gap_ - float(m["mob"].min()) - PULL[0]      # le plus court, le plus long
        p_ = g0 - 6
        s1 = PULL[1] / 3 + top_ + 5                                       # débuts des deux tronçons du milieu, qui font 2/3 et 1/3 de la course
        s2 = gap_ - p_ - PULL[1] / 3 - .5
        cover = []
        for D_ in np.linspace(*PULL, 107):
            for mv in (float(m["mob"].min()), top_):
                a_ = np.array([D_ + mv, s1 + 2 * D_ / 3, s2 + D_ / 3, gap_ - p_])
                cover.append((float((a_[:-1] + p_ - a_[1:]).min()), float(a_[1:3].min() - a_[0]), float(gap_ - (a_[1:3] + p_).max())))
        cover = np.array(cover).min(0)
        ck.true("brin sous la poulie mobile couvert sur toute la course", cover[0] > .5 and cover[1] > 4.2 and cover[2] >= 0, "quatre troncons de {:.0f} mm pour {:.0f} a {:.0f} mm ; recouvrement {:.1f}, jeu a la poulie {:.1f}, au pied {:.1f}".format(p_, g0, g1, *cover))
        bar("sa-mobile-cable-brin", low, low + p_ * ub, e.D_CABLE)
        bar("sa-mild-cable", low + s1 * ub, low + (s1 + p_) * ub, e.D_CABLE)
        bar("sa-mibd-cable", low + s2 * ub, low + (s2 + p_) * ub, e.D_CABLE)
        bar("sa-meta-cable-brin", end - p_ * ub, end, e.D_CABLE)
        for n in ("brinr", "bring", "brind", "milr", "milg", "mibr", "mibg"):              # pièces de calcul, cachées dans le pied de la poulie mobile
            bar("sa-{}-point".format(n), low - 3 * nx, low + 3 * nx, 5)
        # ---- lames en segments articulés ; les chapes tiennent les segments du bout
        segs = SEGS
        for j, nm in enumerate(segs):
            u = (P[j + 1] - P[j]) / np.linalg.norm(P[j + 1] - P[j])
            z = np.array([-u[1], u[0]])
            poly = [P[j] - th[j] / 2 * z, P[j + 1] - th[j + 1] / 2 * z, P[j + 1] + th[j + 1] / 2 * z, P[j] + th[j] / 2 * z]
            for n, s in (("g", 1), ("d", -1)):
                y = s * e.Y_BL
                plate("{}-ressort-{}".format(nm, n), poly, y - 22.5, y + 22.5)
                if j < N_SEG - 1:                                         # rotule ronde : pas de jour entre segments
                    cyl("{}-rond-{}".format(nm, n), P[j + 1], y - 22.5, y + 22.5, float(th[j + 1]), join="{}-ressort-{}".format(nm, n))
        for nm, pin, di, de in ((segs[0], A, e.D_ANK, 32), (segs[-1], K, e.D_KNEE, 26)):
            face, inn = f.seat(pin)
            for n, s in (("g", 1), ("d", -1)):
                y = s * e.Y_BL
                plate("{}-semelle-{}".format(nm, n), np.vstack([face, (face + 9 * inn)[::-1]]), y - 23, y + 23)
                for j, o in enumerate((-18, 18)):
                    jo = "{}-joue-{}{}".format(nm, n, j)
                    plate(jo, hull(disc(pin, de / 2 + 4), face + 4 * inn), y + o - 5, y + o + 5)
                    cyl(jo + "-logement", pin, y + o - 6, y + o + 6, de, cut=jo)
                    ring(jo.replace("joue", "roulement"), pin, y + o - 5, y + o + 5, de, di)
        # ---- composants et liaisons
        prog = []
        for n in list(MOVING) + SEGS:
            dw.to_component(d, n, n + "-", False)
        made = [n for n in dw.bodies(d) if n not in before]
        for host, pre in (("sa-bas", ("sa-bas-",)), ("sa-haut", ("sa-haut-", "sa-pivot-genou")), ("sa-femur", ("sa-femur-",)), ("sa-meta", ("sa-meta-", "sa-pivot-cheville"))):
            fs = [w for w in dw.features(d, "") if w not in past and w.startswith(pre)]      # tout : aussi les ajouts et perçages, qui ne portent pas le nom d'un corps
            d.call("component.move_features", features=fs, component=host)
        X, Y, bad = [1, 0, 0], [0, 1, 0], []

        def joint(kind, name, a, b, at, z, x, lim=None):
            o = lambda w: {"occurrence": w + ":1", "point": fl(at), "z": fl(z), "x": fl(x)}
            r = d.call("joint.create", type=kind, name=name, a=o(a), b=o(b), flip=True)
            bad.extend(r.get("conflicts") or [])
            if lim:
                d.call("joint.limits", joint=name, index=0, min=float(lim[0]), max=float(lim[1]))
        d.call("joint.limits", joint="sa-cheville", index=0, min=float(X_.min()), max=LOW)
        link = lambda name, r: d.call("joint.motion_link", a="sa-cheville", b=name, ratio=float(r))
        bend = lambda name, r: d.call("joint.motion_link", a="sa-tiges", b=name, ratio=float(-ch * r))      # sa-tiges : + quand le tibia s'allonge
        rev = lambda name, a, b, at, y=0.0: joint("revolute", name, a, b, v3(at, y), Y, X)
        lo, hi = float(X_.min()), float(X_.max())
        O_, GAIN = np.array([-900.0, 900.0]), 3.4                           # cames de programme, cachées, loin derrière ; deg par degré de cheville
        d.call("solid.cylinder", base=[float(O_[0]), -2, float(O_[1])], axis=Y, diameter=8, height=4.0, body_name="sa-prog-moyeu", name="sa-prog-moyeu-c")
        dw.to_component(d, "sa-prog", "sa-prog-", False)
        joint("revolute", "sa-programme", "sa-bas", "sa-prog", (O_[0], 0, O_[1]), Y, X), link("sa-programme", GAIN)

        def follow(name, val, tol):
            """La liaison `name` suit la table val(commande) : lien simple si elle est droite à tol près, sinon came de programme."""
            u_, val = X_[order], np.asarray(val, float)[order]
            val = val - float(np.interp(0, u_, val))
            r = float(u_ @ val / (u_ @ u_))
            if abs(r * u_ - val).max() < tol:
                return link(name, r)
            j, sc_ = len(prog), 60.0 / np.ptp(val)
            prog.append(name)
            y = 6.0 * j
            from scipy.interpolate import PchipInterpolator
            fv = PchipInterpolator(u_, val * sc_, extrapolate=True)
            xx = np.linspace(lo - 1, hi + 1, 361)
            R0 = 40.0 - float((val * sc_).min())
            # le disque tourne de Z vers X : le rayon lu par le suiveur (vers +X) est celui de l'angle +GAIN x dans le disque
            a_, r_ = np.radians(GAIN * xx), R0 + fv(xx)
            back = np.linspace(0, 1, 90)[1:-1]
            a_, r_ = np.concatenate([a_, a_[-1] + back * (2 * math.pi - a_[-1] + a_[0])]), np.concatenate([r_, r_[-1] + back * (r_[0] - r_[-1])])
            nm, sk = "sa-suiv{}".format(j), "sa-prog-loi{}".format(j)
            tip = [float(O_[0] + R0), y, float(O_[1])]
            d.call("solid.cylinder", base=[tip[0], y - 1, tip[2]], axis=Y, diameter=2, height=2.0, body_name=nm + "-repere", name=nm + "-repere-c")
            dw.to_component(d, nm, nm + "-", False)
            d.call("sketch.create", plane={"origin": [float(O_[0]), y, float(O_[1])], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]}, name=sk)
            d.call("sketch.line", points=[[float(u * math.cos(w)), float(u * math.sin(w))] for u, w in zip(r_, a_)], closed=True)
            d.call("sketch.finish")
            d.call("component.move_features", features=[sk], component="sa-prog")
            joint("slider", "sa-suivi-" + name.replace("sa-", ""), "sa-bas", nm, tip, [1, 0, 0], Y)
            d.call("joint.cam", a="sa-programme", b="sa-suivi-" + name.replace("sa-", ""), profile={"sketch": sk}, tip={"occurrence": nm + ":1", "point": tip})
            d.call("joint.motion_link", a="sa-suivi-" + name.replace("sa-", ""), b=name, ratio=float(1 / sc_))
        deg = np.degrees
        # une rotation positive autour de Y va de Z vers X : signe contraire à celui de l'angle mesuré de X vers Z
        # le genou et la cheville gardent leurs liaisons du siège
        rev("sa-came-genou", "sa-haut", "sa-cameh", K), follow("sa-came-genou", ch * deg(m["th"]), .1)
        rev("sa-came-cheville", "sa-bas", "sa-cameb", A), d.call("joint.motion_link", a="sa-came-genou", b="sa-came-cheville", ratio=-1.0)
        rev("sa-puissance-1", "sa-bas", "sa-puis1a", A), follow("sa-puissance-1", -ch * deg(m["dl"]), .02)
        rev("sa-puissance-2", "sa-haut", "sa-puis2k", K), d.call("joint.motion_link", a="sa-puissance-1", b="sa-puissance-2", ratio=-1.0)
        joint("slider", "sa-puissance-1-longueur", "sa-puis1a", "sa-puis1k", v3(A + L0 * u1, Y1), vd(u1), Y), follow("sa-puissance-1-longueur", m["free"], .1)
        joint("slider", "sa-puissance-2-longueur", "sa-puis2k", "sa-puis2a", v3(K + L0 * u2, Y2), vd(u2), Y), d.call("joint.motion_link", a="sa-puissance-1-longueur", b="sa-puissance-2-longueur", ratio=1.0)
        rev("sa-tirage-bras", "sa-femur", "sa-tiraget", v["F"])
        rev("sa-tirage-metatarse", "sa-meta", "sa-tirage", v["I"])
        joint("slider", "sa-tirage-longueur", "sa-tirage", "sa-tiraget", v3(m_, YD), vd(v["u"]), Y)      # ferme la boucle : le brin suit les deux poulies
        host, mid, mib = "sa-meta", "sa-meta", "sa-meta"
        for n, nm in HEADS:
            joint("slider", nm, host, "sa-brin" + n, cs_, e2, nx)
            d.call("joint.limits", joint=nm, index=0, min=PULL[0], max=PULL[1])
            joint("slider", nm + "-milieu", mid, "sa-mil" + n, low, ub, nx)
            d.call("joint.motion_link", a=nm, b=nm + "-milieu", ratio=2 / 3)
            joint("slider", nm + "-milieu2", mib, "sa-mib" + n, low, ub, nx)
            d.call("joint.motion_link", a=nm, b=nm + "-milieu2", ratio=1 / 3)
            host, mid, mib = "sa-brin" + n, "sa-mil" + n, "sa-mib" + n
        d.call("browser.visibility", items=["sa-{}-point".format(n) for n in ("brinr", "bring", "brind", "milr", "milg", "mibr", "mibg")], visible=False)
        joint("slider", "sa-poulie-mobile", host, "sa-mobile", cs_, e2, nx), follow("sa-poulie-mobile", m["mob"], .1)
        joint("revolute", "sa-rea-mobile", "sa-mobile", "sa-rea", cs_, nx, e2), follow("sa-rea-mobile", deg(m["rea"] / rs), .5)
        rev("sa-poulie-bras", "sa-femur", "sa-poulf", v["F"]), follow("sa-poulie-bras", ch * deg(m["pf"]), .5)
        rev("sa-poulie-metatarse", "sa-meta", "sa-pouli", v["I"]), follow("sa-poulie-metatarse", ch * deg(m["pi"]), .5)
        print("   cames de programme : {}".format(prog))
        d.call("browser.visibility", items=["sa-prog-moyeu"] + ["sa-prog-loi{}".format(j) for j in range(len(prog))] + ["sa-suiv{}-repere".format(j) for j in range(len(prog))], visible=False)
        h = N_SEG // 2
        for j in range(h):                                                # depuis la cheville
            rev("sa-flexion-{:02d}".format(j), "sa-bas" if j == 0 else segs[j - 1], segs[j], A if j == 0 else P[j]), bend("sa-flexion-{:02d}".format(j), -(ratio[j] - (ratio[j - 1] if j else 0)))
        for j in range(N_SEG - 1, h - 1, -1):                             # depuis le genou
            top = j == N_SEG - 1
            rev("sa-flexion-{:02d}".format(j), "sa-haut" if top else segs[j + 1], segs[j], K if top else P[j + 1]), bend("sa-flexion-{:02d}".format(j), -(ratio[j] - (0 if top else ratio[j + 1])))
        ck.true("liaisons des cames sans conflit", not bad, str(bad)[:300])
        J = d.call("joint.list")
        ck.true("toutes les pieces des cames sont liees", not J.get("floating") and not J["conflicts"], "{} liaisons".format(len(J["joints"])))
        made = [n for n in dw.bodies(d) if n not in before]
        for n, key, col in (("arc-p", ("sa-puis", "cablep"), "#D02020"), ("arc-t", ("cable",), "#1A8A3A"), ("arc-roul", ("roulement",), "#F2B21B"), ("arc-bague", ("bague",), "#7A3FB5"), ("arc-came", ("sa-cameh", "sa-cameb"), "#2F6FB5"), ("arc-poul", ("sa-poul", "sa-rea"), "#E8E8E8"),
                            ("arc-bras", ("sa-femur-bras",), "#4F8F89"), ("arc-acier", ("axe", "pivot", "sa-meta-joue", "mobile"), "#8A9098"), ("arc-chape", ("semelle", "joue"), "#C2703D"), ("arc-lame", ("ressort",), "#E0A020"), ("arc-tige", ("sa-haut",), "#D9DEE3"), ("arc-four", ("sa-bas",), "#7D8894")):
            left = [n_ for n_ in made if any(w in n_ for w in key)]
            made = [n_ for n_ in made if n_ not in left]
            if left:
                d.call("appearance.assign", bodies=left, color=col, name="sa-p-" + n)
        rho = lambda n: 2.0 if "ressort" in n or "lame" in n else 7.85 if any(w in n for w in ("axe", "pivot", "roulement", "ancre", "chape")) else 1.0 if "cable" in n else 2.8
        vol = {n: b_["volume_mm3"] for n, b_ in dw.bodies(d).items() if n not in before}
        kg = lambda w, f_: sum(v_ * rho(n) for n, v_ in w.items() if f_(n)) / 1e6
        is_l = lambda n: "ressort" in n or "sa-bas-lame" in n
        print("   lames {:.2f} kg ; tibia, cames, poulies et cables {:.2f} kg (ancienne ebauche {:.2f})".format(kg(vol, is_l), kg(vol, lambda n: not is_l(n) and "prog" not in n and "suiv" not in n), kg(vol0, lambda n: not is_l(n))))
        ck.true("arret bas du siege", True, "cheville {:.1f} deg, hanches a {:.0f} mm, lames {:.0f} mm".format(LOW, *(float(np.interp(LOW, X_[order], np.asarray(w)[order])) for w in (p["hip"], m["x"]))))
        ck.true("poulie mobile dans l'axe du brin", float(np.linalg.norm(np.cross(e2, ub))) < .02, "{:.2f} deg".format(math.degrees(float(np.linalg.norm(np.cross(e2, ub))))))
        if RUN[0]:
            run(d, ck, st, i, m, X_, ch, K, A3, tw, nw)


def run(d, ck, st, i, m, X_, ch, K, A3, tw, nw):
    """Descente et remontée seules : chaque pièce suit sa loi, les lames leur déformée, rien ne se croise dans la patte."""
    cp = d.call("edit.checkpoint")["checkpoint"]
    deg, names = np.degrees, list(dw.bodies(d))
    if RUN[0] in (True, "2"):                                             # selle contre came et lames, par pas fins jusqu'à l'arrêt bas
        ph, o_, hit = np.degrees((st.p["free"] - c.FREE) / c.R_ARC), np.argsort(X_), []
        shell = [n for n in names if n.startswith("sa-barre-coque")]
        mine = [n for n in names if n.startswith(MOVING + ("sa-lame", "sa-bas", "sa-haut"))]
        bar_ = lambda u: float(np.interp(u, X_[o_], (ph - ph[i])[o_]))
        touch = lambda: sorted({w["a"] if w["b"] in shell else w["b"] for w in B.full(d, bodies=shell, against=mine, skip_within="occurrence", limit=50)["interferences"]})
        val = lambda n: {w["name"]: w["values"][0]["value"] for w in d.call("joint.list")["joints"] if w["values"]}[n]
        for u in (*np.arange(3.0, LOW, 3.0), LOW):                        # petits pas : un grand saut coince les jambes du pilote
            d.call("joint.drive", joint="sa-barre-tangage", value=bar_(u))
            d.call("joint.drive", joint="sa-cheville", value=float(u))
            d.call("joint.drive", joint="sa-barre-tangage", value=bar_(u))      # la descente entraîne la selle : on la remet à son angle
            if u > 26:
                hit += ["{:.1f} {}".format(u, n) for n in touch()]
        got, free = (val("sa-cheville"), val("sa-barre-tangage")), None
        ck.true("selle : descend jusqu'a l'arret bas sans toucher came ni lames", not hit and abs(got[0] - LOW) < .3 and abs(got[1] - bar_(LOW)) < .3, "cheville {:.1f}, selle {:.2f} pour {:.2f} ; {}".format(*got, bar_(LOW), "; ".join(hit)[:900]))
        for a in np.arange(.1, 1.6, .1):                                  # jeu : de combien la selle peut avancer avant de toucher
            d.call("joint.drive", joint="sa-barre-tangage", value=bar_(LOW) - float(a))
            if touch():
                break
            free = -(val("sa-barre-tangage") - bar_(LOW))
        ck.true("selle a l'arret bas : jeu mesure devant la came", free is not None and free > .15, "libre sur {} deg, soit {:.0f} mm environ ; touche ensuite {}".format(round(free or 0, 2), 700 * math.radians(free or 0), touch()[:3]))
        d.call("edit.restore_checkpoint", checkpoint=cp)
        cp = d.call("edit.checkpoint")["checkpoint"]
    fam = [n for n in names if n.startswith(("sa-meta", "sa-femur", "sa-bas", "sa-haut", "sa-pivot", "sa-barre", "sa-noix", "sa-puits") + MOVING) or n.startswith("sa-lame")]
    for nom, j in (("croisiere", i), ("haut", 0), ("bas", 40), ("fond", 52)) if RUN[0] in (True, "0") else ():
        d.call("joint.drive", joint="sa-cheville", value=float(X_[j]))
        got = {w["name"]: w["values"][0]["value"] for w in d.call("joint.list")["joints"] if w["values"]}
        u = float(got["sa-cheville"])
        at = lambda a: float(np.interp(u, X_, a)) - float(a[i])
        off = {n: round(got[n] - want, 2) for n, want in (("sa-came-genou", ch * at(deg(m["th"]))), ("sa-came-cheville", -ch * at(deg(m["th"]))), ("sa-poulie-mobile", at(m["mob"])), ("sa-puissance-1-longueur", at(m["free"])), ("sa-puissance-1", -ch * at(deg(m["dl"]))), ("sa-tiges", -at(m["x"])))}
        ck.true("cames, siege {} : chaque piece suit sa loi".format(nom), max(abs(v) for v in off.values()) < .3, "cheville {:+.1f}, lames {:.0f} mm, cames {:+.0f} deg ; ecarts {}".format(u, m["x"][i] + at(m["x"]), got["sa-came-genou"], off))
        W3 = lambda o: np.array(d.call("occurrence.properties", occurrence=o + ":1")["placement"]["world"]["matrix"], float)
        Mb = W3("sa-bas")
        P0, P1 = (g.blade_nodes(st.pk, float(v), m["q"][i]["f"].side, N_SEG)[0] for v in (m["x"][i], m["x"][i] + at(m["x"])))
        err = 0.0
        for w in (3, 5, 6, 8):
            mid = lambda P_: A3 + (P_[w][0] + P_[w + 1][0]) / 2 * tw + (P_[w][1] + P_[w + 1][1]) / 2 * nw
            S_ = W3("sa-lame{:02d}".format(w))
            err = max(err, float(np.linalg.norm(S_[:3, :3] @ mid(P0) + S_[:3, 3] - (Mb[:3, :3] @ mid(P1) + Mb[:3, 3]))))
        ck.true("cames, siege {} : lames a leur deformee".format(nom), err < 6, "{:.1f} mm au plus".format(err))
        r = B.full(d, bodies=[n for n in fam if n.startswith(NEW_)], against=fam, skip_within="occurrence", limit=400)
        hit = sorted({"{} / {} ({:.0f})".format(*sorted((w["a"], w["b"])), float(w.get("volume_mm3", w.get("volume", 0)) or 0)) for w in r["interferences"] if not M.allowed(w["a"], w["b"]) and float(w.get("volume_mm3", w.get("volume", 1)) or 0) > .5})
        ck.true("cames, siege {} : rien ne se croise".format(nom), not hit, "; ".join(hit)[:1500])
        if nom in ("croisiere", "fond"):
            B.L.shots(d, "patte-" + nom, (("", [-20, 0, 480], -.95, .2, 1900), ("profil", [-20, 0, 480], 0, 0, 1900)))
    # liaison avec le câble de la planche : chaque commande seule, puis ensemble ; les autres ne bougent pas
    P_ = lambda: np.array(d.call("occurrence.properties", occurrence="sa-mobile:1")["placement"]["world"]["matrix"], float)[:3, 3]
    heads = [n for _, n in HEADS]
    for nom, j, mm in (("croisiere", i, (50, 15, 15)), ("croisiere", i, (-26, 0, 0)), ("croisiere", i, (0, 20, 0)), ("fond", 52, (50, 15, 15)), ("haut", 0, (50, 15, 15))) if RUN[0] in (True, "1") else ():
        for n in heads:
            d.call("joint.drive", joint=n, value=0.0)
        d.call("joint.drive", joint="sa-cheville", value=float(X_[j]))
        a_ = P_()
        for n, v in zip(heads, mm):
            d.call("joint.drive", joint=n, value=float(v))
        got = {w["name"]: w["values"][0]["value"] for w in d.call("joint.list")["joints"] if w["values"]}
        gone = float(np.linalg.norm(P_() - a_))
        ck.true("cable, siege {}, roue et ailes {} mm : la poulie mobile additionne, chaque commande reste seule".format(nom, mm), abs(gone - abs(sum(mm))) < .05 and max(abs(got[n] - v) for n, v in zip(heads, mm)) < .01 and abs(got["sa-cheville"] - X_[j]) < .01, "poulie {:.1f} mm".format(gone))
        r = B.full(d, bodies=[n for n in fam if n.startswith(("sa-mobile", "sa-rea", "sa-mild", "sa-mibd", "sa-meta-cable"))], against=fam, skip_within="occurrence", limit=200)
        hit = sorted({"{} / {}".format(*sorted((w["a"], w["b"]))) for w in r["interferences"] if not M.allowed(w["a"], w["b"])})
        ck.true("cable, siege {}, {} mm : rien ne se croise".format(nom, mm), not hit, "; ".join(hit)[:900])
        if nom == "croisiere" and mm[0] == 50:
            B.L.shots(d, "cable-tire", (("", [-20, 0, 380], -.95, .2, 1300),))
    d.call("edit.restore_checkpoint", checkpoint=cp)


NEW_ = MOVING + ("sa-lame", "sa-femur-bras", "sa-femur-axe-poulie", "sa-femur-cable", "sa-femur-roulement", "sa-meta-joue", "sa-meta-axe-poulie", "sa-meta-cable", "sa-meta-butee", "sa-bas-", "sa-haut-", "sa-pivot-genou", "sa-pivot-cheville")


def edging(d, ck):
    """Jonc souple collé sur le bord des nageoires (demande de Steven) : couvre l'arête, amortit, reste léger."""
    D_, new = B.s.DECK, []
    xs = [x for x in np.linspace(B.FIN_X[0] + 4, B.FIN_X[-1], 40) if B.fin(x)[0] > B.ROOT + 20]
    for n, y in (("g", 1), ("d", -1)):
        nm = "sa-pont-nageoire-bord-" + n
        pt = [[float(x), float(y * (B.fin(x)[0] - 1)), float(D_ + B.fin_top(x, B.fin(x)[0]) - 4)] for x in xs]
        for j, (u, v) in enumerate(zip(pt[:-1], pt[1:])):
            w = np.subtract(v, u)
            lg = float(np.linalg.norm(w))
            op = {"operation": "join", "targets": [nm]} if j else {"operation": "new", "body_name": nm}
            d.call("solid.cylinder", base=u, axis=[float(q) for q in w / lg], diameter=EDGE, height=lg, name="{}-t{}".format(nm, j), **op)
            if j:
                d.call("solid.sphere", center=u, diameter=EDGE, operation="join", targets=[nm], name="{}-r{}".format(nm, j))
    d.call("component.move_features", features=dw.features(d, "sa-pont-nageoire-bord-"), component="sa-pont")
    for n in "gd":                                                         # rainure creusée une fois le jonc rangé avec la planche
        d.call("solid.combine", name="sa-pont-nageoire-bord-{}-rainure".format(n), operation="cut", target="sa-pont-nageoire-bord-" + n, tools=["sa-pont-nageoire-" + n], keep_tools=True)
    b_ = dw.bodies(d)
    d.call("appearance.assign", bodies=[n for n in b_ if n.startswith("sa-pont-nageoire-bord")], color="#F07820", name="sa-p-bord")
    g_ = [b_["sa-pont-nageoire-bord-" + n]["volume_mm3"] * .95e-3 for n in "gd"]
    ck.true("bord des nageoires couvert par un jonc souple", len(xs) > 20 and max(g_) < 150 and "sa-pont-nageoire-g" in b_, "{:.0f} mm de long, {:.0f} et {:.0f} g ; nageoire elargie de {:.0f} mm, demi-largeur {:.0f} mm au plus".format(xs[-1] - xs[0], *g_, WIDER, max(B.fin(x)[0] for x in xs)))
    B.L.shots(d, "nageoires", (("", [-560, 0, -250], -2.3, .5, 1900), ("bord", [-800, -230, -250], -2.6, .35, 500)))


def relief(d, ck, st, i):
    """Creux peu profond au dos de la coque, là où passe la came de cheville à l'arrêt bas : la selle garde sa descente."""
    X_, H0, e0 = st.r[0] - st.r[0, i], *B.geo(st, st.q(i), i, None)

    def seen(w):
        """Axe de cheville de la pose w, vu de la selle dessinée en croisière : la selle suit sa ligne de force (geo)."""
        q = st.q(w)
        H_, e_ = B.geo(st, q, w, None)
        v = np.asarray(q["A"], float) - H_
        return H0 + (v @ e_) * e0 + (v[1] * e_[0] - v[0] * e_[1]) * np.array([-e0[1], e0[0]])
    j = np.argsort(X_)
    a_ = np.array([np.interp(LOW, X_[j], np.array([seen(int(w))[k_] for w in j])) for k_ in (0, 1)])
    m, _, _ = st.rider(i)
    H, e_ = B.geo(st, st.q(i), i, m)
    P, N, _ = B.surface(H, e_, m["hip"][2])
    off = P[:, 0] - (H[0] - (H[1] - P[:, 1]) * e_[0] / e_[1])
    back = P + (B.foam(np.where(P[:, 1] < m["hip"][2] + 60, off, 99.0))[:, None] + B.T_SHELL) * N
    fine = np.column_stack([np.interp(np.linspace(0, len(back) - 1, 3000), np.arange(len(back)), back[:, w]) for w in (0, 1)])
    r0 = float(np.hypot(*(fine - a_).T).min())
    v0 = dw.bodies(d)["sa-barre-coque"]["volume_mm3"]
    w_ = np.array(d.call("occurrence.properties", occurrence="sa-barre:1")["placement"]["world"]["matrix"], float)[:3] @ np.array([a_[0], 0, a_[1], 1.0])      # la selle a pu bouger depuis son dessin
    d.call("solid.cylinder", base=[float(w_[0]), Y2 - 8, float(w_[2])], axis=[0, 1, 0], diameter=2 * (r0 + DIP), height=16.0, operation="cut", targets=["sa-barre-coque"], name="sa-barre-creux")
    d.call("component.move_features", features=["sa-barre-creux"], component="sa-barre")
    gone = v0 - dw.bodies(d)["sa-barre-coque"]["volume_mm3"]
    s_ = lambda h: (B.W_SHELL * h ** 3 - (B.W_SHELL - 6) * (h - 6) ** 3) / 6 / h
    ck.true("creux au dos de la coque", 200 < gone < 6000, "{:.0f} mm3, {:.1f} mm de fond, 16 mm de large sur {:.0f} ; dos a {:.1f} mm de l'axe ; contrainte au plus x{:.2f} a cet endroit".format(gone, DIP, B.W_SHELL, r0, s_(B.T_SHELL) / s_(B.T_SHELL - DIP)))


def program(*a):
    """Mouvement de st31, arrêté à LOW : les poses plus basses sont remplacées par celle de l'arrêt."""
    seq, k = PROGRAM(*a), "sa-cheville"
    low = [v for n, v in seq if n == "descente"]
    n = [j for j, v in enumerate(low) if v[k] > LOW][0]
    u = (LOW - low[n - 1][k]) / (low[n][k] - low[n - 1][k])
    end = {w: (1 - u) * low[n - 1][w] + u * x for w, x in low[n].items() if w in low[n - 1]}
    return [(nm, {**v, **end}) if v.get(k, 0) > LOW else (nm, v) for nm, v in seq]


PROGRAM = M.program


def main(mode):
    RUN[0] = mode[-1] if mode.startswith("pose") else mode == "siege0"      # pose0 : cames ; pose1 : câble ; siege0 : les deux
    M.program = program
    B.R_BAS = 20.0
    M.Study = Study
    W.OUT, W.TAG, W.AFTER = "siege-selle-10.sc", "st67", lambda d, ck, *a: (edging(d, ck), relief(d, ck, *a), cams(d, ck, *a))
    fin = B.fin

    def wider(x):
        w, *rest = fin(x)
        u = float(np.clip((x + 200) / -360, 0, 1))
        return (w + WIDER * u * u * (3 - 2 * u), *rest)
    B.fin, B.REAR = wider, (B.REAR[0], B.REAR[1] - WIDER, B.REAR[2])
    W.NEW = W.NEW + NEW_
    ok_ = M.allowed
    turn = ("cameh", "cameb", "poulf", "pouli", "rea")

    def allowed(a, b):
        if ok_(a, b) or any(n.startswith(("sa-brin", "sa-mil", "sa-mib")) and n.endswith("-point") for n in (a, b)):
            return True
        if any(n.startswith("sa-pont-nageoire-bord") for n in (a, b)) and any(n.startswith("pi-pied-d") for n in (a, b)):
            return True                                                   # les orteils posent sur le jonc souple : il s'écrase
        fa, fb = (n.split("-")[1].rstrip("0123456789") if "-" in n else n for n in (a, b))
        ca, cb = "cable" in a, "cable" in b
        return (fa == fb == "lame") or (ca and cb) or (ca and fb in turn) or (cb and fa in turn) or (ca and b.startswith("sa-noix-came")) or (cb and a.startswith("sa-noix-came"))
    M.allowed = allowed
    if mode.startswith("pose"):
        class Done(Exception):
            pass

        def after(d, ck, st, i):
            edging(d, ck)
            relief(d, ck, st, i)
            cams(d, ck, st, i)
            raise Done
        W.AFTER = after
        try:
            W.main("siege0")
        except Done:
            pass
        return 0
    return W.main(mode)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
