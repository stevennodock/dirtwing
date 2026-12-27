# DirtWing — étude st36 : maquette du tibia en vrai arc à poulies (deux cames folles à deux gorges, câbles croisés), lames qui se déforment.
# Usage : py -3.13 st36_maquette.py            (construit en croisière, essaie toute la course, enregistre model/theoric/tibia-arc.sc)
# Tout suit UNE liaison, « commande » : la compression du tibia (mm). Tibia bas fixe. Repère local : voir st35_maquette.
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..")]
import dw_common as dw          # noqa: E402
import st23_siege_kangourou as k                 # noqa: E402
import st31_core as c           # noqa: E402
import st31_maquette as M       # noqa: E402
import st35_cames_tibia as e    # noqa: E402
import st35_maquette as D       # noqa: E402
import st36_double_gorge as g   # noqa: E402

OUT = os.path.join(k.OUT_DIR, "tibia-arc.sc")
Y1, YD, YE, Y2 = -17.0, -5.0, 7.0, 13.0          # plans : puissance 1, tirage long, tirage de la came de cheville, puissance 2
N_SEG = 12
disc, hull = D.disc, D.hull
rot = lambda v, a: np.array([v[0] * math.cos(a) - v[1] * math.sin(a), v[0] * math.sin(a) + v[1] * math.cos(a)])


def main(save=True):
    ck = dw.Checks()
    c.eccentric = g.lever_law
    st = M.Study()
    p, i = st.p, st.p["ic"]
    memo = {}
    fr = lambda j: memo.setdefault(j, D.Frame(st, j))
    F, I, q, _, _ = g.solve(p, fr)
    f, v = q[i]["f"], q[i]
    K, A, b0, x0 = f.K, f.A, f.b, float(p["x"][i])
    lev = g.RD_K + g.RD_A                                                 # gorge de puissance ronde : st36_double_gorge la trouve constante à 1 % près
    xs = np.linspace(p["x"][0], c.XM, 12)
    ratio, _ = g.chain(st.pk, x0, f.side, xs, N_SEG)                     # deg par mm de compression
    fit = lambda w: float(np.polyfit(p["x"] - x0, np.degrees(w - w[i]), 1)[0])
    ang = lambda a: np.unwrap(np.arctan2(a[:, 1], a[:, 0]))
    r_fem, r_met = fit(ang(np.array([w["f"].fz for w in q]))), fit(ang(np.array([w["f"].dm for w in q])))
    turn = math.degrees(1 / lev)
    P, th, _ = g.blade_nodes(st.pk, x0, f.side, N_SEG)
    with dw.sc.headless(design=None, allow_paths=[k.OUT_DIR]) as d:
        fl = lambda a: [float(x) for x in a]
        v3 = lambda a, y: np.array([a[0], y, a[1]], float)

        def cut_join(name, cut, join):
            return {"operation": "cut", "targets": [cut]} if cut else {"operation": "join", "targets": [join]} if join else {"body_name": name, "operation": "new"}

        def bar(name, a, b, dia, cut=None, join=None):
            w = np.asarray(b, float) - np.asarray(a, float)
            lg = float(np.linalg.norm(w))
            d.call("solid.cylinder", base=fl(a), axis=fl(w / lg), diameter=float(dia), height=lg, name=name + "-cyl", **cut_join(name, cut, join))
        cyl = lambda name, at, y0, y1, dia, **kw: bar(name, v3(at, min(y0, y1)), v3(at, max(y0, y1)), dia, **kw)
        rod = lambda name, u0, u1, y, dia, **kw: bar(name, (u0, y, 0), (u1, y, 0), dia, **kw)

        def plate(name, pts, y0, y1, cut=None, join=None):
            y0, y1 = sorted((y0, y1))
            d.call("sketch.create", plane={"origin": [0, float(y1), 0], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]}, name=name + "-esq")
            d.call("sketch.line", points=[fl(w) for w in pts], closed=True)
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
        # ---- tibia bas (fixe) : fourreaux, traverses, roulements
        for n, s in (("g", 1), ("d", -1)):
            y = s * e.Y_BL
            cyl("tb-bas-oeil-" + n, A, y - 12, y + 12, 41)
            plate("tb-bas-col-" + n, [(0, -19), (46, -19), (46, 19), (0, 19)], y - 12, y + 12, join="tb-bas-oeil-" + n)
            rod("tb-bas-fourreau-" + n, 44, e.MOUTH, y, e.TUBE[0], join="tb-bas-oeil-" + n)
            rod("tb-bas-creux-" + n, e.HEEL - 8, e.MOUTH + 1, y, e.TUBE[1], cut="tb-bas-oeil-" + n)
            cyl("tb-bas-logement-" + n, A, y - 13, y + 13, 32, cut="tb-bas-oeil-" + n)
            ring("tb-bas-roulement-" + n, A, y - 10, y + 10, 32, e.D_ANK)
            rod("tb-bas-bague-" + n, e.MOUTH - 30, e.MOUTH, y, e.TUBE[1])
            rod("tb-bas-bague-trou-" + n, e.MOUTH - 31, e.MOUTH + 1, y, e.ROD[0], cut="tb-bas-bague-" + n)
        for name, u0, z0 in (("pied", 240, -19), ("bouche", e.MOUTH - 45, -19)):
            plate("tb-bas-traverse-" + name, [(u0, z0), (u0 + 25, z0), (u0 + 25, z0 + 9), (u0, z0 + 9)], -26, 26)
        # ---- tibia haut : tiges serrées sur l'axe de genou
        for n, s in (("g", 1), ("d", -1)):
            y = s * e.Y_BL
            cyl("tb-haut-oeil-" + n, K, y - 12, y + 12, 38)
            plate("tb-haut-col-" + n, [(b0 - 40, -13), (b0, -13), (b0, 13), (b0 - 40, 13)], y - 12, y + 12, join="tb-haut-oeil-" + n)
            rod("tb-haut-tige-" + n, b0 - e.L_ROD, b0 - 38, y, e.ROD[0], join="tb-haut-oeil-" + n)
            rod("tb-haut-creux-" + n, b0 - e.L_ROD - 1, b0 - 48, y, e.ROD[1], cut="tb-haut-oeil-" + n)
            cyl("tb-haut-alesage-" + n, K, y - 13, y + 13, e.D_KNEE, cut="tb-haut-oeil-" + n)
            rod("tb-haut-bague-" + n, b0 - e.L_ROD, b0 - e.L_ROD + 30, y, e.TUBE[1])
            rod("tb-haut-bague-trou-" + n, b0 - e.L_ROD - 1, b0 - e.L_ROD + 31, y, e.ROD[0], cut="tb-haut-bague-" + n)
        cyl("tb-haut-axe", K, -88, 88, e.D_KNEE)
        # ---- fémur : plaques, paliers, bras central et poulie du bras
        for n, s in (("g", 1), ("d", -1)):
            plate("tb-femur-plaque-" + n, f.fem, s * 72, s * 80)
            cyl("tb-femur-bossage-" + n, K, s * 70, s * 86, 40, join="tb-femur-plaque-" + n)
            cyl("tb-femur-logement-" + n, K, s * 69, s * 87, 26, cut="tb-femur-plaque-" + n)
            ring("tb-femur-roulement-" + n, K, s * 70, s * 86, 26, e.D_KNEE)
        plate("tb-femur-bras", hull(disc(K, 24), disc(v["F"], 13)), 0.5, 8.5)
        plate("tb-femur-bras-b", hull(disc(K, 24), disc(f.sp[0], 17)), 0.5, 8.5, join="tb-femur-bras")
        plate("tb-femur-bras-c", hull(disc(f.sp[0], 17), disc(f.sp[1], 17)), 0.5, 8.5, join="tb-femur-bras")
        cyl("tb-femur-bras-passage", K, 0, 9, 24, cut="tb-femur-bras")
        for j, w in enumerate(f.sp):
            cyl("tb-femur-bras-boulon{}".format(j), w, 0, 9, 20, cut="tb-femur-bras")
            cyl("tb-femur-entretoise-{}".format(j), w, -72, 72, 20)
        cyl("tb-femur-bras-trou", v["F"], 0, 9, 16, cut="tb-femur-bras")
        cyl("tb-femur-axe-poulie", v["F"], -10, 8.5, 16)
        # ---- métatarse : plaques, axe de cheville d'une seule pièce, joues et poulie du métatarse
        met = D.clip(f.loc(st.pair.met.back(st.q(i), st.pair.met.out[:-1])), A, f.dm, 240)
        for n, s in (("g", 1), ("d", -1)):
            plate("tb-meta-plaque-" + n, met, s * 72, s * 80)
            cyl("tb-meta-plaque-trou-" + n, A, s * 71, s * 81, e.D_ANK, cut="tb-meta-plaque-" + n)
        cyl("tb-meta-axe", A, -88, 88, e.D_ANK)
        for n, y0, y1 in (("d", -13.5, -9.5), ("g", -0.5, 3.0)):
            nm = "tb-meta-joue-" + n
            plate(nm, hull(disc(A, 17), disc(v["I"], 10)), y0, y1)
            cyl(nm + "-a", A, y0 - 1, y1 + 1, e.D_ANK, cut=nm)
            cyl(nm + "-i", v["I"], y0 - 1, y1 + 1, 12, cut=nm)
        cyl("tb-meta-axe-poulie", v["I"], -13.5, 3.0, 12)
        # ---- cames : deux gorges chacune, folles sur aiguilles ; ancrages des câbles de puissance sur l'axe d'en face
        groove("tb-cameh-roue", K, Y1, lev, first=True)
        cyl("tb-cameh-moyeu", K, -20, -1.5, 36, join="tb-cameh-roue")
        groove("tb-cameh-roue", K, YD, g.RD_K)
        cyl("tb-cameh-logement", K, -21, 0, 26, cut="tb-cameh-roue")
        ring("tb-cameh-roulement", K, -19, -3, 26, e.D_KNEE)
        groove("tb-cameb-roue", A, YE, g.RD_A, first=True)
        groove("tb-cameb-roue", A, Y2, lev)
        cyl("tb-cameb-logement", A, 3, 17, 32, cut="tb-cameb-roue")
        ring("tb-cameb-roulement", A, 4, 16, 32, e.D_ANK)
        for body, at, r, a0 in (("tb-cameh-roue", K, lev, 2.6), ("tb-cameb-roue", A, lev, .5)):      # évidements : on voit la came tourner
            for j in range(4):
                w = at + 33.5 * np.array([math.cos(a0 + j * .95), math.sin(a0 + j * .95)])
                y_ = Y1 if at is K else Y2
                cyl("{}-jour{}".format(body, j), w, y_ - 4, y_ + 4, 17, cut=body)
        groove("tb-poulf-roue", v["F"], YD, g.R_F, w=7, first=True)
        cyl("tb-poulf-alesage", v["F"], -10, 0, 22, cut="tb-poulf-roue")
        ring("tb-poulf-roulement", v["F"], -8.5, -1.5, 22, 16)
        groove("tb-pouli-roue", v["I"], YD, g.R_I, w=7, first=True)
        cyl("tb-pouli-alesage", v["I"], -10, 0, 16, cut="tb-pouli-roue")
        ring("tb-pouli-roulement", v["I"], -8.5, -1.5, 16, 12)
        # ---- câbles de puissance, croisés : demi-longueurs qui coulissent l'une dans l'autre (chacune pivote à son bout)
        dl = math.asin(lev / b0)
        tK, tA = K + lev * np.array([-math.sin(dl), math.cos(dl)]), A + lev * np.array([math.sin(dl), math.cos(dl)])
        for nm, y, a_, k_ in (("1", Y1, A, tK), ("2", Y2, tA, K)):
            m_ = (a_ + k_) / 2
            u_ = (k_ - a_) / np.linalg.norm(k_ - a_)
            bar("tb-puis{}a-cable".format(nm), v3(a_ + (15 if nm == "1" else 0) * u_, y), v3(m_ + 40 * u_, y), g.D_POW)
            bar("tb-puis{}k-cable".format(nm), v3(m_ - 40 * u_, y), v3(k_ - (13 if nm == "2" else 0) * u_, y), g.D_POW)
        cyl("tb-puis1a-ancre", A, Y1 - 3, Y1 + 3, 34)
        cyl("tb-puis1a-ancre-trou", A, Y1 - 4, Y1 + 4, e.D_ANK, cut="tb-puis1a-ancre")
        cyl("tb-puis2k-ancre", K, Y2 - 3, Y2 + 3, 30)
        cyl("tb-puis2k-ancre-trou", K, Y2 - 4, Y2 + 4, e.D_KNEE, cut="tb-puis2k-ancre")
        # ---- câble de tirage : brin long (deux demi-longueurs), retour vers la came de genou, boucle vers la poulie mobile
        m_ = (v["pI"] + v["pF"]) / 2
        bar("tb-tirage-cable", v3(v["pI"], YD), v3(m_ + 40 * v["u"], YD), g.D_PULL)
        bar("tb-tiraget-cable", v3(m_ - 40 * v["u"], YD), v3(v["pF"], YD), g.D_PULL)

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
        bar("tb-femur-cable-retour", v3(best[3], YD), v3(best[4], YD), g.D_PULL)
        arcs("tb-femur-cable-arc", v["F"], g.R_F, aF0, aF0 - (-wrap(best[4])) % (2 * math.pi), YD, g.D_PULL)
        w_ = np.array([-f.dm[1], f.dm[0]])
        w_ = w_ if g.cross(g.RD_A * w_, -f.dm) < 0 else -w_              # côté du métatarse où descend le tirage de la came de cheville
        off = float(v["I"] @ w_)
        out = off - g.R_I if off < 0 else off + g.R_I                     # l'autre brin quitte la poulie du métatarse du côté opposé
        eD, eI = A + g.RD_A * w_, v["I"] + (out - off) * w_
        aI0 = az(v["pI"] - v["I"])
        d_ = (az(eI - v["I"]) - aI0) % (2 * math.pi)
        d_ = d_ if d_ < math.pi else d_ - 2 * math.pi
        arcs("tb-meta-cable-arc", v["I"], g.R_I, aI0, aI0 + d_, YD, g.D_PULL)
        SH = 150.0                                                        # [H] poulie mobile, distance à la cheville le long du métatarse
        sD, sI = eD + (SH - eD @ f.dm) * f.dm, eI + (SH - eI @ f.dm) * f.dm
        for nm, a_, z_, y in (("e", eD, sD, YE), ("i", eI, sI, YD)):
            bar("tb-meta-cable-" + nm, v3(a_, y), v3(a_ + .6 * (z_ - a_), y), g.D_PULL)
            bar("tb-mobile-cable-" + nm, v3(a_ + .4 * (z_ - a_), y), v3(z_, y), g.D_PULL)
        c0, c1 = v3(sD, YE), v3(sI, YD)
        cs, wd = (c0 + c1) / 2, float(np.linalg.norm(c1 - c0))
        e1, e2 = (c1 - c0) / wd, v3(f.dm, 0)
        nx = np.cross(e1, e2)
        rs = wd / 2
        bar("tb-rea-roue", cs - 3.5 * nx, cs + 3.5 * nx, 2 * (rs - 2))
        for s in (1, -1):
            bar("tb-rea-flanc" + "gd"[s < 0], cs + s * 2.5 * nx, cs + s * 3.5 * nx, 2 * (rs + 2), join="tb-rea-roue")
        bar("tb-rea-alesage", cs - 5 * nx, cs + 5 * nx, 16, cut="tb-rea-roue")
        bar("tb-rea-roulement", cs - 3.5 * nx, cs + 3.5 * nx, 16)
        bar("tb-rea-roulement-trou", cs - 5 * nx, cs + 5 * nx, 10, cut="tb-rea-roulement")
        bar("tb-mobile-axe", cs - 9 * nx, cs + 9 * nx, 10)
        low = cs + (rs + 14) * e2
        for s in (1, -1):
            bar("tb-mobile-flasque" + "gd"[s < 0], cs + s * 6.5 * nx, low + s * 6.5 * nx, 5)
        bar("tb-mobile-pied", low - 9 * nx, low + 9 * nx, 8)
        w = np.linspace(0, math.pi, 9)
        pt = [cs - rs * math.cos(x) * e1 + rs * math.sin(x) * e2 for x in w]
        for j, (u, z) in enumerate(zip(pt[:-1], pt[1:])):
            bar("tb-mobile-cable-arc{}".format(j), u, z, g.D_PULL)
        bar("tb-mobile-cable-brin", low, low + 70 * e2, e.D_CABLE)
        # ---- lames en segments articulés ; les chapes tiennent les segments du bout
        segs = ["tb-lame{:02d}".format(j) for j in range(N_SEG)]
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
        comps = ["tb-bas", "tb-haut", "tb-femur", "tb-meta", "tb-cameh", "tb-cameb", "tb-poulf", "tb-pouli", "tb-puis1a", "tb-puis1k", "tb-puis2a", "tb-puis2k", "tb-tirage", "tb-tiraget", "tb-mobile", "tb-rea"] + segs
        names = list(dw.bodies(d))
        for n in comps:
            dw.to_component(d, n, n + "-", n == "tb-bas")
        X, Y, bad = [1, 0, 0], [0, 1, 0], []

        def joint(kind, name, a, b, at, z, x, lim=None):
            o = lambda w: {"occurrence": w + ":1", "point": fl(at), "z": fl(z), "x": fl(x)}
            r = d.call("joint.create", type=kind, name=name, a=o(a), b=o(b), flip=True)
            bad.extend(r.get("conflicts") or [])
            if lim:
                d.call("joint.limits", joint=name, index=0, min=float(lim[0]), max=float(lim[1]))
        link = lambda name, r: d.call("joint.motion_link", a="commande", b=name, ratio=float(r))
        rev = lambda name, a, b, at, y=0.0: joint("revolute", name, a, b, v3(at, y), Y, X)
        lo, hi = float(p["x"][0] - x0), float(p["x"][-1] - x0)      # course du siège ; au-delà (roue), genou et cheville suivent une autre loi
        joint("slider", "commande", "tb-bas", "tb-haut", v3(K, 0), [-1, 0, 0], Y, (lo, hi))      # + : les lames se compriment
        # une rotation positive autour de Y va de Z vers X : signe contraire à celui de l'angle mesuré de X vers Z
        rev("genou", "tb-haut", "tb-femur", K), link("genou", -r_fem)
        rev("cheville", "tb-bas", "tb-meta", A), link("cheville", -r_met)
        rev("came-genou", "tb-haut", "tb-cameh", K), link("came-genou", turn)
        rev("came-cheville", "tb-bas", "tb-cameb", A), link("came-cheville", -turn)
        dA = np.degrees([math.asin(lev / w) for w in p["b"]])
        tilt = float(np.polyfit(p["x"] - x0, dA, 1)[0])                  # inclinaison des câbles de puissance
        for nm, sg in (("1", 1), ("2", -1)):
            rev("puissance-{}-bas".format(nm), "tb-bas", "tb-puis{}a".format(nm), A), link("puissance-{}-bas".format(nm), -sg * tilt)
            rev("puissance-{}-haut".format(nm), "tb-haut", "tb-puis{}k".format(nm), K), link("puissance-{}-haut".format(nm), -sg * tilt)
        rev("tirage-bras", "tb-femur", "tb-tiraget", v["F"])
        rev("tirage-metatarse", "tb-meta", "tb-tirage", v["I"])
        joint("slider", "tirage-longueur", "tb-tirage", "tb-tiraget", v3(m_, YD), v3(v["u"], 0), Y)      # ferme la boucle : le brin suit les deux poulies
        rf = np.concatenate(([0], np.cumsum((p["rf"][1:] + p["rf"][:-1]) / 2 * np.diff(p["th"]))))
        s_mob = float(np.polyfit(p["x"] - x0, rf, 1)[0])
        joint("slider", "poulie-mobile", "tb-meta", "tb-mobile", cs, e2, nx), link("poulie-mobile", s_mob)
        joint("revolute", "rea-mobile", "tb-mobile", "tb-rea", cs, nx, e2), link("rea-mobile", math.degrees(s_mob / rs))
        rev("poulie-bras", "tb-femur", "tb-poulf", v["F"]), link("poulie-bras", math.degrees(g.RD_K * (math.radians(turn) + math.radians(r_fem)) / g.R_F))
        rev("poulie-metatarse", "tb-meta", "tb-pouli", v["I"]), link("poulie-metatarse", math.degrees(s_mob / g.R_I))
        h = N_SEG // 2
        for j in range(h):                                                # depuis la cheville
            rev("lame-{:02d}".format(j), "tb-bas" if j == 0 else segs[j - 1], segs[j], A if j == 0 else P[j]), link("lame-{:02d}".format(j), -(ratio[j] - (ratio[j - 1] if j else 0)))
        for j in range(N_SEG - 1, h - 1, -1):                             # depuis le genou
            top = j == N_SEG - 1
            rev("lame-{:02d}".format(j), "tb-haut" if top else segs[j + 1], segs[j], K if top else P[j + 1]), link("lame-{:02d}".format(j), -(ratio[j] - (0 if top else ratio[j + 1])))
        ck.true("liaisons sans conflit", not bad, str(bad)[:300])
        J = d.call("joint.list")
        free = [o["name"] for o in (J.get("dof") or []) if isinstance(o, dict) and o.get("dof", 0) == 6]
        ck.true("toutes les pieces sont liees", not free and not J.get("floating") and not J["conflicts"], "{} liaisons, {} pieces ; libres {} ; {}".format(len(J["joints"]), len(comps), free, str(J["conflicts"])[:200]))

        def okay(a, b):
            fam = lambda s_: s_.split("-")[1].rstrip("0123456789")
            if fam(a) == "lame" and fam(b) == "lame":
                return True                                               # rotules voisines d'une même lame
            ca, cb = "cable" in a, "cable" in b
            tour = ("cameh", "cameb", "poulf", "pouli", "rea")
            return (ca and cb) or (ca and fam(b) in tour) or (cb and fam(a) in tour)

        def clash():
            r = d.call("inspect.interference", bodies=names, against=names, skip_within="occurrence", limit=400)
            if r["truncated"] or r["pairs_not_checked"] or r["budget_exceeded"]:
                raise RuntimeError("controle de collision incomplet")
            return sorted({"{} / {} ({:.0f})".format(*sorted((j_["a"], j_["b"])), float(j_.get("volume_mm3", j_.get("volume", 0)) or 0)) for j_ in r["interferences"]
                           if not okay(j_["a"], j_["b"]) and float(j_.get("volume_mm3", j_.get("volume", 1)) or 0) > .5})
        done = set()
        for n, key, col in (("cable-p", ("tb-puis",), "#D02020"), ("cable-t", ("cable",), "#1A8A3A"), ("roul", ("roulement",), "#F2B21B"), ("bague", ("bague",), "#7A3FB5"), ("cameh", ("tb-cameh", "tb-cameb"), "#2F6FB5"), ("poul", ("tb-poul", "tb-rea"), "#E8E8E8"),
                            ("bras", ("tb-femur-bras",), "#4F8F89"), ("acier", ("axe", "joue-d", "joue-g", "mobile"), "#8A9098"), ("chape", ("semelle", "joue"), "#C2703D"), ("lame", ("ressort",), "#E0A020"), ("tige", ("tb-haut",), "#D9DEE3"), ("four", ("tb-bas",), "#7D8894"), ("plaque", ("tb-",), "#5FA8A0")):
            left = [x for x in names if x not in done and any(w in x for w in key)]
            done.update(left)
            if left:
                d.call("appearance.assign", bodies=left, color=col, name="tb-c-" + n)
        at0 = {n: np.array(w["bbox"]["min"]) / 2 + np.array(w["bbox"]["max"]) / 2 for n, w in dw.bodies(d).items()}
        pose = (("croisiere", 0.0, i), ("haut", lo, 0), ("mi-course", float(p["x"][30] - x0), 30), ("fond", float(p["x"][-1] - x0), 60))
        for nom, val, j in pose:
            r = d.call("joint.drive", joint="commande", value=val)
            got = {w["name"]: w["values"][0]["value"] for w in d.call("joint.list")["joints"] if w["values"]}
            ck.true(nom + " : la commande entraine tout", abs(got["commande"] - val) < .01 and not r.get("stopped_by_loop"), "{:+.0f} mm, genou {:+.0f}, cheville {:+.0f}, cames {:+.0f} / {:+.0f} deg".format(
                val, *(got[w] for w in ("genou", "cheville", "came-genou", "came-cheville"))))
            bb = {n: np.array(w["bbox"]["min"]) / 2 + np.array(w["bbox"]["max"]) / 2 for n, w in dw.bodies(d).items()}
            Pt = g.blade_nodes(st.pk, x0 + val, f.side, N_SEG)[0]
            err = max(float(np.hypot(*(bb["tb-lame{:02d}-ressort-g".format(m)][[0, 2]] - (Pt[m] + Pt[m + 1]) / 2))) for m in (3, 4, 5, 6, 7, 8))
            ck.true(nom + " : lames a la deformee mesuree", err < 9, "centres des segments a {:.1f} mm au plus".format(err))
            if j is not None:
                eF, eI_ = (float(np.hypot(*(bb[n][[0, 2]] - w))) for n, w in (("tb-poulf-roue", q[j]["F"]), ("tb-pouli-roue", q[j]["I"])))
                ck.true(nom + " : poulies a leur place calculee", max(eF, eI_) < 5, "{:.1f} et {:.1f} mm".format(eF, eI_))
            if nom == "fond":
                still = sorted({n.split("-")[1] for n in names if not n.startswith("tb-bas")} - {n.split("-")[1] for n in names if np.linalg.norm(bb[n] - at0[n]) > .05 or not n.startswith("tb-")})
                ck.true("aucune piece oubliee entre croisiere et fond", set(still) <= {"cameb", "meta", "rea", "pouli"}, "immobiles (axe fixe) : {}".format(still))
            hit = clash()
            ck.true(nom + " : aucune piece ne se croise", not hit, "; ".join(hit)[:700])
            if save and nom in ("haut", "croisiere", "fond"):
                d.tool("screenshot", path=os.path.join(k.OUT_DIR, "st36_{}.png".format(nom)), source="model", width=1200, height=900, camera={"target": [290, 0, 40], "yaw": -.9, "pitch": .35, "distance": 1500})
        d.call("joint.drive", joint="commande", value=0.0)
        cp = d.call("edit.checkpoint")["checkpoint"]                      # essai à la souris : on tire le bras, tout doit suivre
        o_ = at0["tb-femur-entretoise-1"]
        d.call("joint.reach", occurrence="tb-haut:1", at=fl(v3(K, 0)), point=fl(v3(K, 0) - np.array([30, 0, 0])))
        got = {w["name"]: w["values"][0]["value"] for w in d.call("joint.list")["joints"] if w["values"]}
        ck.true("a la souris : tirer le tibia haut comprime tout", abs(got["commande"] - 30) < 1 and abs(got["came-genou"] - 30 * turn) < 1.5, "commande {:.1f} mm, came {:.1f} deg".format(got["commande"], got["came-genou"]))
        d.call("edit.restore_checkpoint", checkpoint=cp)
        d.call("motion.study", name="compression", steps=40, keys=[{"joint": "commande", "points": [[0, 0.0], [10, lo], [20, 0.0], [32, float(p["x"][-1] - x0)], [40, 0.0]]}])
        if save:
            off = [x for x in names if ("lame" in x and x.endswith(("-d", "-d0", "-d1"))) or x in ("tb-femur-plaque-d", "tb-meta-plaque-d", "tb-bas-oeil-d", "tb-haut-oeil-d", "tb-femur-plaque-g", "tb-meta-plaque-g")]
            d.call("browser.visibility", items=off, visible=False)
            for vue, at, yaw, pitch, dist in (("cables", [300, 0, 40], -math.pi / 2, .12, 1100), ("genou", [b0 - 30, 0, 10], -1.1, .4, 480), ("cheville", [20, 0, 30], -1.1, .4, 520)):
                d.tool("screenshot", path=os.path.join(k.OUT_DIR, "st36_{}.png".format(vue)), source="model", width=1200, height=850, camera={"target": fl(at), "yaw": yaw + math.pi / 2 if vue == "cables" else yaw, "pitch": pitch, "distance": dist})
            d.call("browser.visibility", items=off, visible=True)
            if not ck.failures:
                d.call("file.save", path=OUT)
                print("modele : " + OUT)
    print("st36_maquette : {} controles, {} ecart(s)".format(ck.count, len(ck.failures)))
    return len(ck.failures)


if __name__ == "__main__":
    sys.exit(main("--sans" not in sys.argv))
