# DirtWing — étude st65 : maquette du tibia en arc à poulies, gorges de puissance excentriques (st64) : la tension double de la croisière à la butée des lames.
# Usage : py -3.13 cad/solidcraft/studies/st65_tibia_arc2.py [calcul | --sans]      (sans argument : construit, essaie, enregistre model/theoric/tibia-arc-2.sc ; calcul : positions seules)
# Suite de tibia-arc.sc, validé par Steven le 2026-12-27. Une seule commande : la compression du tibia, quand la planche tire le câble (roue qui monte), pilote en croisière.
# Les mouvements qui ne sont pas proportionnels passent par des cames de programme cachées (tb-prog) : une par loi. Animation : méthode de Gaspard (trois trous par poulie, câbles en deux tronçons).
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
import st64_gorge_durcie as gz   # noqa: E402

OUT = os.path.join(k.OUT_DIR, "tibia-arc-2.sc")
Y1, YD, YE, Y2 = -17.0, -5.0, 7.0, 13.0          # plans : puissance 1, tirage long, tirage de la came de cheville, puissance 2
N_SEG = 12
disc, hull = D.disc, D.hull
rot = lambda v, a: np.array([v[0] * math.cos(a) - v[1] * math.sin(a), v[0] * math.sin(a) + v[1] * math.cos(a)])


PAY = (-26.0, 80.0)              # course du brin commun chez Gaspard : -25,7 à +79,2 mm


def motion(n=54):
    """Toutes les positions de la maquette quand on tire le brin, attache tenue en croisière."""
    want = gz.Law()
    cs, r = gz.fitted(want, M.s4.Pack(2))
    law = gz.RealLaw(r, want.x0)
    c.eccentric, gz.Leg.law, c.Leg = g.lever_law, law, gz.Leg
    try:
        st = M.Study()
    finally:
        c.Leg = gz.BASE
    p, i = st.p, st.p["ic"]
    memo = {}
    q, F, I = None, None, None
    F, I, q, _, _ = g.solve(p, lambda j: memo.setdefault(j, D.Frame(st, j)))
    leg = gz.Leg(p, st.pk)
    pay = np.unique(np.append(np.linspace(*PAY, n), 0.0))
    pos = [c.settle(leg, i, pay=float(v)) for v in pay]
    k0 = int(np.argmin(abs(pay)))
    x = np.array([w["x"] for w in pos])
    ang = lambda a: np.unwrap(np.arctan2(a[:, 1], a[:, 0]))
    sgn = lambda a, w: np.sign(np.polyfit(w, a, 1)[0])                    # sens de l'angle local (de X vers Z) contre l'articulation
    sf, sm = sgn(ang(np.array([w["f"].fz for w in q])), p["kap"]), sgn(ang(np.array([w["f"].dm for w in q])), p["alp"])
    Q = np.array([w["q"] for w in pos])
    fem, met = sf * (Q[:, 0] - Q[k0, 0]), sm * (Q[:, 1] - Q[k0, 1])
    mob = pay + np.array([leg.wrap(2, v) for v in Q[:, 2]])
    mob -= mob[k0]
    f3 = lambda key: np.interp(x, r["x"], r[key])
    th, dl, h, phi = (f3(w) for w in ("th", "dl", "h", "phi"))
    th -= th[k0]
    b = c.REST - x
    K = np.column_stack([b, 0 * b])
    f = q[i]["f"]
    Fp = np.array([k_ + rot(q[i]["F"] - f.K, a) for k_, a in zip(K, fem)])
    Ip = np.array([rot(q[i]["I"], a) for a in met])
    e_ = g.RD_A * (th - met)                                              # câble rendu au métatarse par la came de cheville
    lay = np.array([float(cs(v, 1)) for v in phi])
    free = min((b * np.cos(dl) + s_ * lay for s_ in (1, -1)), key=lambda w: abs(np.linalg.norm(gz.points(cs, phi)[k0] + K[k0]) - w[k0]) if False else abs(w[k0] - (b[k0] * math.cos(dl[k0]) - lay[k0])))
    return {"st": st, "law": law, "cs": cs, "r": r, "p": p, "i": i, "q": q, "pay": pay, "x": x, "k0": k0, "fem": fem, "met": met, "mob": mob, "th": th, "dl": dl, "h": h, "phi": phi, "b": b,
            "F": Fp, "I": Ip, "free": free, "pf": g.RD_K * (th + fem) / g.R_F, "pi": (2 * mob - e_) / g.R_I, "rea": mob - e_, "tilt": np.degrees(Q[:, 2]), "ok": [w["ok"] for w in pos]}


def report(m, ck):
    x, k0 = m["x"], m["k0"]
    ck.true("equilibre trouve partout", all(m["ok"]))
    ck.true("course dans la limite des lames", x.max() < c.XM and np.diff(x).min() > 0, "{:.0f} a {:.0f} mm, croisiere {:.1f} mm".format(x.min(), x.max(), x[k0]))
    lg = np.linalg.norm(m["F"] - m["I"], axis=1)
    lay = m["free"] + np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(gz.points(m["cs"], m["phi"]), axis=0), axis=1))))
    ck.true("cables de puissance de longueur constante", np.ptp(lay) < .7, "{:.2f} mm".format(np.ptp(lay)))
    i_ = 2 * m["mob"] - g.RD_A * (m["th"] - m["met"])                      # brin rendu à la poulie mobile, et ce que le reste du câble de tirage rend
    out = g.RD_K * (m["th"] + m["fem"]) - (lg - lg[k0])
    print("   brin long {:.0f} a {:.0f} mm ; brin du metatarse : {} ; rendu par le genou, enroulements des petites poulies non comptes : {}".format(lg.min(), lg.max(), np.round(i_[::9]).tolist(), np.round(out[::9]).tolist()))
    for nom, v, u in (("genou", np.degrees(m["fem"]), "deg"), ("cheville", np.degrees(m["met"]), "deg"), ("cames", np.degrees(m["th"]), "deg"), ("inclinaison des cables", np.degrees(m["dl"]), "deg"), ("poulie mobile", m["mob"], "mm"), ("poulie du bras", np.degrees(m["pf"]), "deg"), ("poulie du metatarse", np.degrees(m["pi"]), "deg"), ("bascule du siege", m["tilt"], "deg")):
        e = np.polyval(np.polyfit(x, v, 1), x) - v
        print("   {} : {:.1f} a {:.1f} {} ; ecart a la droite {:.1f}".format(nom, v[0], v[-1], u, abs(e).max()))


def main(save=True):
    ck = dw.Checks()
    m = motion()
    report(m, ck)
    if save == "calcul":
        return len(ck.failures)
    st, p, i, q, cs, k0 = m["st"], m["p"], m["i"], m["q"], m["cs"], m["k0"]
    f, v = q[i]["f"], q[i]
    K, A, b0, x0 = f.K, f.A, f.b, float(p["x"][i])
    X_ = m["x"] - m["x"][k0]                                              # commande (mm)
    xs = np.linspace(m["x"][0], m["x"][-1], 12)
    ratio, _ = g.chain(st.pk, x0, f.side, xs, N_SEG)                     # deg par mm de compression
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
        oval("tb-cameh-roue", K, Y1, 1, first=True)
        cyl("tb-cameh-moyeu", K, -20, -1.5, 36, join="tb-cameh-roue")
        groove("tb-cameh-roue", K, YD, g.RD_K)
        cyl("tb-cameh-logement", K, -21, 0, 26, cut="tb-cameh-roue")
        ring("tb-cameh-roulement", K, -19, -3, 26, e.D_KNEE)
        groove("tb-cameb-roue", A, YE, g.RD_A, first=True)
        oval("tb-cameb-roue", A, Y2, -1)
        cyl("tb-cameb-logement", A, 3, 17, 32, cut="tb-cameb-roue")
        ring("tb-cameb-roulement", A, 4, 16, 32, e.D_ANK)
        for body, at, side, y_ in (("tb-cameh-roue", K, 1, Y1), ("tb-cameb-roue", A, -1, Y2)):      # trois trous : on voit la came tourner
            c_ = prof(0, side)
            for j, a in enumerate((2.55, 3.35, 5.6)):
                n_ = np.array([side * math.cos(a), math.sin(a)])
                rim = float((c_ @ n_)[np.argmax((c_ @ n_) / np.linalg.norm(c_, axis=1))])
                w_ = min(18.0, rim - 6 - 21 - 1)                          # entre le moyeu et le fond de gorge
                cyl("{}-jour{}".format(body, j), at + (21 + w_ / 2) * n_, y_ - 4, y_ + 4, w_, cut=body)
            pt = gz.points(cs, used) * [side, 1.0]
            for j, (u, w) in enumerate(zip(pt[:-1], pt[1:])):             # câble posé dans la gorge
                bar("{}-cablep{}".format(body[:-5], j), v3(at + u, y_), v3(at + w, y_), g.D_POW)
        groove("tb-poulf-roue", v["F"], YD, g.R_F, w=7, first=True)
        cyl("tb-poulf-alesage", v["F"], -10, 0, 22, cut="tb-poulf-roue")
        for body, at, r_, w_ in (("tb-poulf-roue", v["F"], 14.0, 3.4), ("tb-pouli-roue", v["I"], 11.0, 3.4)):
            pass
        ring("tb-poulf-roulement", v["F"], -8.5, -1.5, 22, 16)
        groove("tb-pouli-roue", v["I"], YD, g.R_I, w=7, first=True)
        cyl("tb-pouli-alesage", v["I"], -10, 0, 16, cut="tb-pouli-roue")
        ring("tb-pouli-roulement", v["I"], -8.5, -1.5, 16, 12)
        # ---- câbles de puissance, croisés : demi-longueurs qui coulissent l'une dans l'autre (chacune pivote à son bout)
        dl, L0, half = float(m["dl"][k0]), float(m["free"][k0]), float(m["free"].max()) / 2 + 3
        u1, u2 = np.array([math.cos(dl), math.sin(dl)]), np.array([-math.cos(dl), math.sin(dl)])      # de l'ancrage vers la came
        for nm, y, o_, u_, near, far, r_ in (("1", Y1, A, u1, "a", "k", 15), ("2", Y2, K, u2, "k", "a", 13)):
            bar("tb-puis{}{}-cable".format(nm, near), v3(o_ + r_ * u_, y), v3(o_ + half * u_, y), g.D_POW)
            bar("tb-puis{}{}-cable".format(nm, far), v3(o_ + (L0 - half) * u_, y), v3(o_ + L0 * u_, y), g.D_POW)
        cyl("tb-puis1a-ancre", A, Y1 - 3, Y1 + 3, 34)
        cyl("tb-puis1a-ancre-trou", A, Y1 - 4, Y1 + 4, e.D_ANK, cut="tb-puis1a-ancre")
        cyl("tb-puis2k-ancre", K, Y2 - 3, Y2 + 3, 30)
        cyl("tb-puis2k-ancre-trou", K, Y2 - 4, Y2 + 4, e.D_KNEE, cut="tb-puis2k-ancre")
        # ---- câble de tirage : brin long (deux demi-longueurs), retour vers la came de genou, boucle vers la poulie mobile
        m_ = (v["pI"] + v["pF"]) / 2
        lg = np.sqrt(np.clip(((m["F"] - m["I"]) ** 2).sum(1) - (g.R_F + g.R_I) ** 2, 1, None))
        half = float(lg.max()) / 2 + 6
        bar("tb-tirage-cable", v3(v["pI"], YD), v3(v["pI"] + half * v["u"], YD), g.D_PULL)
        bar("tb-tiraget-cable", v3(v["pF"] - half * v["u"], YD), v3(v["pF"], YD), g.D_PULL)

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
            l_ = float(np.linalg.norm(z_ - a_))
            ea = min(l_ + m["mob"].min(), (l_ + m["mob"].max()) / 2 + 3)
            bar("tb-meta-cable-" + nm, v3(a_, y), v3(a_ + ea * (z_ - a_) / np.linalg.norm(z_ - a_), y), g.D_PULL)
            bar("tb-mobile-cable-" + nm, v3(z_ - ea * (z_ - a_) / np.linalg.norm(z_ - a_), y), v3(z_, y), g.D_PULL)
        c0, c1 = v3(sD, YE), v3(sI, YD)
        cs_, wd = (c0 + c1) / 2, float(np.linalg.norm(c1 - c0))
        e1, e2 = (c1 - c0) / wd, v3(f.dm, 0)
        nx = np.cross(e1, e2)
        rs = wd / 2
        bar("tb-rea-roue", cs_ - 3.5 * nx, cs_ + 3.5 * nx, 2 * (rs - 2))
        for s in (1, -1):
            bar("tb-rea-flanc" + "gd"[s < 0], cs_ + s * 2.5 * nx, cs_ + s * 3.5 * nx, 2 * (rs + 2), join="tb-rea-roue")
        bar("tb-rea-alesage", cs_ - 5 * nx, cs_ + 5 * nx, 16, cut="tb-rea-roue")
        bar("tb-rea-roulement", cs_ - 3.5 * nx, cs_ + 3.5 * nx, 16)
        bar("tb-rea-roulement-trou", cs_ - 5 * nx, cs_ + 5 * nx, 10, cut="tb-rea-roulement")
        bar("tb-mobile-axe", cs_ - 9 * nx, cs_ + 9 * nx, 10)
        low = cs_ + (rs + 14) * e2
        for s in (1, -1):
            bar("tb-mobile-flasque" + "gd"[s < 0], cs_ + s * 6.5 * nx, low + s * 6.5 * nx, 5)
        bar("tb-mobile-pied", low - 9 * nx, low + 9 * nx, 8)
        w = np.linspace(0, math.pi, 9)
        pt = [cs_ - rs * math.cos(x) * e1 + rs * math.sin(x) * e2 for x in w]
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
        prog = []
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
        lo, hi = float(X_[0]), float(X_[-1])
        joint("slider", "commande", "tb-bas", "tb-haut", v3(K, 0), [-1, 0, 0], Y, (lo - .02, hi + .02))      # + : les lames se compriment
        O_, GAIN = np.array([300.0, -420.0]), 2.0                          # cames de programme, cachées sous la maquette ; deg par mm de compression
        cyl("tb-prog-moyeu", O_, -2, 2, 8)
        dw.to_component(d, "tb-prog", "tb-prog-", False)
        rev("programme", "tb-bas", "tb-prog", O_), link("programme", GAIN)

        def follow(name, val, tol):
            """La liaison `name` suit la table val(commande) : lien simple si elle est droite à tol près, sinon came de programme."""
            val = np.asarray(val, float) - float(np.interp(0, X_, val))
            r = float(X_ @ val / (X_ @ X_))
            if abs(r * X_ - val).max() < tol:
                return link(name, r)
            j, sc_ = len(prog), 60.0 / np.ptp(val)
            prog.append(name)
            y = 6.0 * j
            from scipy.interpolate import PchipInterpolator
            fv = PchipInterpolator(X_, val * sc_, extrapolate=True)
            xx = np.linspace(lo - 1, hi + 1, 361)
            R0 = 40.0 - float((val * sc_).min())
            # le disque tourne de Z vers X : le rayon lu par le suiveur (vers +X) est celui de l'angle +GAIN x dans le disque
            a_, r_ = np.radians(GAIN * xx), R0 + fv(xx)
            back = np.linspace(0, 1, 90)[1:-1]
            a_, r_ = np.concatenate([a_, a_[-1] + back * (2 * math.pi - a_[-1] + a_[0])]), np.concatenate([r_, r_[-1] + back * (r_[0] - r_[-1])])
            nm, sk = "tb-suiv{}".format(j), "tb-prog-loi{}".format(j)
            tip = [float(O_[0] + R0), y, float(O_[1])]
            d.call("solid.cylinder", base=[tip[0], y - 1, tip[2]], axis=Y, diameter=2, height=2.0, body_name=nm + "-repere", name=nm + "-repere-c")
            dw.to_component(d, nm, nm + "-", False)
            d.call("sketch.create", plane={"origin": [float(O_[0]), y, float(O_[1])], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]}, name=sk)
            d.call("sketch.line", points=[[float(u * math.cos(w)), float(u * math.sin(w))] for u, w in zip(r_, a_)], closed=True)
            d.call("sketch.finish")
            d.call("component.move_features", features=[sk], component="tb-prog")
            joint("slider", "suivi-" + name, "tb-bas", nm, tip, [1, 0, 0], Y)
            d.call("joint.cam", a="programme", b="suivi-" + name, profile={"sketch": sk}, tip={"occurrence": nm + ":1", "point": tip})
            d.call("joint.motion_link", a="suivi-" + name, b=name, ratio=float(1 / sc_))
        deg = np.degrees
        # une rotation positive autour de Y va de Z vers X : signe contraire à celui de l'angle mesuré de X vers Z
        rev("genou", "tb-haut", "tb-femur", K), follow("genou", -deg(m["fem"]), .1)
        rev("cheville", "tb-bas", "tb-meta", A), follow("cheville", -deg(m["met"]), .1)
        rev("came-genou", "tb-haut", "tb-cameh", K), follow("came-genou", deg(m["th"]), .1)
        rev("came-cheville", "tb-bas", "tb-cameb", A), d.call("joint.motion_link", a="came-genou", b="came-cheville", ratio=-1.0)
        rev("puissance-1", "tb-bas", "tb-puis1a", A), follow("puissance-1", -deg(m["dl"]), .02)
        rev("puissance-2", "tb-haut", "tb-puis2k", K), d.call("joint.motion_link", a="puissance-1", b="puissance-2", ratio=-1.0)
        joint("slider", "puissance-1-longueur", "tb-puis1a", "tb-puis1k", v3(A + L0 * u1, Y1), v3(u1, 0), Y), follow("puissance-1-longueur", m["free"], .1)
        joint("slider", "puissance-2-longueur", "tb-puis2k", "tb-puis2a", v3(K + L0 * u2, Y2), v3(u2, 0), Y), d.call("joint.motion_link", a="puissance-1-longueur", b="puissance-2-longueur", ratio=1.0)
        rev("tirage-bras", "tb-femur", "tb-tiraget", v["F"])
        rev("tirage-metatarse", "tb-meta", "tb-tirage", v["I"])
        joint("slider", "tirage-longueur", "tb-tirage", "tb-tiraget", v3(m_, YD), v3(v["u"], 0), Y)      # ferme la boucle : le brin suit les deux poulies
        joint("slider", "poulie-mobile", "tb-meta", "tb-mobile", cs_, e2, nx), follow("poulie-mobile", m["mob"], .1)
        joint("revolute", "rea-mobile", "tb-mobile", "tb-rea", cs_, nx, e2), follow("rea-mobile", deg(m["rea"] / rs), .5)
        rev("poulie-bras", "tb-femur", "tb-poulf", v["F"]), follow("poulie-bras", deg(m["pf"]), .5)
        rev("poulie-metatarse", "tb-meta", "tb-pouli", v["I"]), follow("poulie-metatarse", deg(m["pi"]), .5)
        print("   cames de programme : {}".format(prog))
        d.call("browser.visibility", items=["tb-prog-moyeu"] + ["tb-prog-loi{}".format(j) for j in range(len(prog))] + ["tb-suiv{}-repere".format(j) for j in range(len(prog))], visible=False)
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
        for n, key, col in (("cable-p", ("tb-puis", "cablep"), "#D02020"), ("cable-t", ("cable",), "#1A8A3A"), ("roul", ("roulement",), "#F2B21B"), ("bague", ("bague",), "#7A3FB5"), ("cameh", ("tb-cameh", "tb-cameb"), "#2F6FB5"), ("poul", ("tb-poul", "tb-rea"), "#E8E8E8"),
                            ("bras", ("tb-femur-bras",), "#4F8F89"), ("acier", ("axe", "joue-d", "joue-g", "mobile"), "#8A9098"), ("chape", ("semelle", "joue"), "#C2703D"), ("lame", ("ressort",), "#E0A020"), ("tige", ("tb-haut",), "#D9DEE3"), ("four", ("tb-bas",), "#7D8894"), ("plaque", ("tb-",), "#5FA8A0")):
            left = [x for x in names if x not in done and any(w in x for w in key)]
            done.update(left)
            if left:
                d.call("appearance.assign", bodies=left, color=col, name="tb-c-" + n)
        at0 = {n: np.array(w["bbox"]["min"]) / 2 + np.array(w["bbox"]["max"]) / 2 for n, w in dw.bodies(d).items()}
        pose = [(n_, float(X_[w]), w) for n_, w in (("croisiere", k0), ("haut", 0), ("quart", k0 + 13), ("mi-course", k0 + 26), ("fond", len(X_) - 1))]
        for nom, val, j in pose:
            r = d.call("joint.drive", joint="commande", value=val)
            got = {w["name"]: w["values"][0]["value"] for w in d.call("joint.list")["joints"] if w["values"]}
            ck.true(nom + " : la commande entraine tout", abs(got["commande"] - val) < .01 and not r.get("stopped_by_loop"), "{:+.0f} mm, genou {:+.0f}, cheville {:+.0f}, cames {:+.0f} / {:+.0f} deg".format(
                val, *(got[w] for w in ("genou", "cheville", "came-genou", "came-cheville"))))
            err = max(abs(got[w] - float(s_ * (u[j] - u[k0]))) for w, u, s_ in (("genou", deg(m["fem"]), -1), ("cheville", deg(m["met"]), -1), ("came-genou", deg(m["th"]), 1), ("came-cheville", deg(m["th"]), -1), ("poulie-mobile", m["mob"], 1), ("puissance-1-longueur", m["free"], 1), ("puissance-1", deg(m["dl"]), -1)))
            ck.true(nom + " : chaque piece suit sa loi", err < .25, "ecart {:.2f} au plus".format(err))
            bb = {n: np.array(w["bbox"]["min"]) / 2 + np.array(w["bbox"]["max"]) / 2 for n, w in dw.bodies(d).items()}
            Pt = g.blade_nodes(st.pk, x0 + val, f.side, N_SEG)[0]
            err = max(float(np.hypot(*(bb["tb-lame{:02d}-ressort-g".format(m)][[0, 2]] - (Pt[m] + Pt[m + 1]) / 2))) for m in (3, 4, 5, 6, 7, 8))
            ck.true(nom + " : lames a la deformee mesuree", err < 9, "centres des segments a {:.1f} mm au plus".format(err))
            if j is not None:
                eF, eI_ = (float(np.hypot(*(bb[n][[0, 2]] - w))) for n, w in (("tb-poulf-roue", m["F"][j]), ("tb-pouli-roue", m["I"][j])))
                ck.true(nom + " : poulies a leur place calculee", max(eF, eI_) < 5, "{:.1f} et {:.1f} mm".format(eF, eI_))
            if nom == "fond":
                still = sorted({n.split("-")[1] for n in names if not n.startswith("tb-bas")} - {n.split("-")[1] for n in names if np.linalg.norm(bb[n] - at0[n]) > .05 or not n.startswith("tb-")})
                ck.true("aucune piece oubliee entre croisiere et fond", set(still) <= {"cameb", "meta", "rea", "pouli"}, "immobiles (axe fixe) : {}".format(still))
            hit = clash()
            ck.true(nom + " : aucune piece ne se croise", not hit, "; ".join(hit)[:700])
            if save and nom in ("haut", "croisiere", "fond"):
                d.tool("screenshot", path=os.path.join(k.OUT_DIR, "st65_{}.png".format(nom)), source="model", width=1200, height=900, camera={"target": [290, 0, 40], "yaw": -.9, "pitch": .35, "distance": 1500})
        d.call("joint.drive", joint="commande", value=0.0)
        cp = d.call("edit.checkpoint")["checkpoint"]                      # essai à la souris : on tire le bras, tout doit suivre
        o_ = at0["tb-femur-entretoise-1"]
        d.call("joint.reach", occurrence="tb-haut:1", at=fl(v3(K, 0)), point=fl(v3(K, 0) - np.array([30, 0, 0])))
        got = {w["name"]: w["values"][0]["value"] for w in d.call("joint.list")["joints"] if w["values"]}
        ck.true("a la souris : tirer le tibia haut comprime tout", abs(got["commande"] - 30) < 1 and abs(got["came-genou"] - float(np.interp(30, X_, deg(m["th"])))) < 1.5, "commande {:.1f} mm, came {:.1f} deg".format(got["commande"], got["came-genou"]))
        d.call("edit.restore_checkpoint", checkpoint=cp)
        d.call("motion.study", name="compression", steps=40, keys=[{"joint": "commande", "points": [[0, 0.0], [10, lo], [20, 0.0], [32, hi], [40, 0.0]]}])
        if save:
            off = [x for x in names if ("lame" in x and x.endswith(("-d", "-d0", "-d1"))) or x in ("tb-femur-plaque-d", "tb-meta-plaque-d", "tb-bas-oeil-d", "tb-haut-oeil-d", "tb-femur-plaque-g", "tb-meta-plaque-g")]
            d.call("browser.visibility", items=off, visible=False)
            for vue, at, yaw, pitch, dist in (("cables", [300, 0, 40], -math.pi / 2, .12, 1100), ("genou", [b0 - 30, 0, 10], -1.1, .4, 480), ("cheville", [20, 0, 30], -1.1, .4, 520)):
                d.tool("screenshot", path=os.path.join(k.OUT_DIR, "st65_{}.png".format(vue)), source="model", width=1200, height=850, camera={"target": fl(at), "yaw": yaw + math.pi / 2 if vue == "cables" else yaw, "pitch": pitch, "distance": dist})
            d.call("browser.visibility", items=off, visible=True)
            if not ck.failures:
                d.call("file.save", path=OUT)
                print("modele : " + OUT)
    print("st65_tibia_arc2 : {} controles, {} ecart(s)".format(ck.count, len(ck.failures)))
    return len(ck.failures)


if __name__ == "__main__":
    sys.exit(main("calcul" if "calcul" in sys.argv else "--sans" not in sys.argv))
