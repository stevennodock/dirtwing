# DirtWing — étude st40 : selle façon moto-cross au bout de la barre rigide, pilote à cheval ; calles avant (une par bord) portées par un anneau qui tourne avec le mât ; plus d'axe de gîte.
# Usage : py -3.13 st40_maquette.py <siege0|siege1|lacet0|lacet1|lacet2|lacet3>   (en parallèle) -> « siege0 » enregistre model/theoric/siege-selle.sc ; « lacet » essaie la rotation du mât (rien d'enregistré)
# Demandes de Steven du 2026-12-26 : cuir bleu matelassé ultra fin qui remonte en tremplin ; calles avant solidaires du pied de mât ; billes jaunes, bloqueurs bleus et axe de gîte supprimés ; rampe conique du lacet gardée.
import math
import os
import sys

import numpy as np

import st38_maquette as L
import st40_selle as g
from st39_maquette import FORK, HINGE
from st38_maquette import M, c, dw, hm, k, r3, s

g.BACK, g.YAW = 88.0, 0.0                                                 # hanches 88 mm derrière la ligne de force, bassin droit
UP = 30.0                                                                 # calles avant surélevées de 3 cm (demande de Steven)
LOW = 19.0                                                                # rien de tournant plus bas : le pont a un bossage de 13 mm autour du fût (relevé de Gaspard)
RISE, TILT = 36.0 + UP, 5.0                                                               # dessus de la calle avant au-dessus du pont
PRE = {("pointe", "g"): -5.0, ("pointe", "d"): -5.0, ("cote", "g"): 0.0, ("cote", "d"): 0.0}      # préréglage : orteils en haut, talon en bas (demande de Steven)
PEG, REAR = (50.0, 255.0, 18.0), (-500.0, -200.0, -30.0)                  # cheville avant (x, y, pointe) ; arrière : appui des orteils, à côté de la roue
HEEL = 50.0                                                               # talon arrière levé, télémark (demande de Steven)
PAD = ((-285, 48), (-272, 76), (-240, 94), (-205, 95), (-170, 80), (-135, 58), (-100, 40), (-70, 32))      # assise évasée façon selle de vélo : (devant la ligne de force, demi-largeur) [H]
PUFF = ((0, .16, .3, .56, .8, .93, 1), (-5, 0, 3, -7, 5, 5, -3))          # relief de la mousse, du milieu au bord (mm) : canal, bourrelet, creux de l'ischion à 53 mm, rebord rond [H]
T_SEAT, T_WING = 28.0, 6.0                                                # mousse épaisse sous les fesses ; coque sous les ailes de l'assise
FOOT_L = 292.0                                                            # pied chaussant du 46 (tableaux de fabricants : 284 à 300 mm)
ARCH_C, ARCH_H = .58 * FOOT_L, 25.0                                       # [H] voûte : du centre du talon à l'avant-pied, et son creux sous la plante
R_ARCH = ARCH_C ** 2 / 8 / ARCH_H + ARCH_H / 2                            # cylindre de la voûte, 157 mm : rayon du creux et du bord arrondi des nageoires (demande de Steven)
ROOT, FIN_A = 165.0, math.radians(34.0)                                   # nageoires arrière : flanc de la planche, pente maxi [H]
X_ARCH, X_TIP = -910.0, 60.0                                              # abscisse où le rayon vaut celui de la voûte ; pointe du cône : le rayon grandit vers l'arrière (demande de Steven)
FIN_X = (-1130, -1040, -940, -850, -760, -670, -590, -510, -430, -350, -270, -210)
W_SHELL, W_FOAM, T_SHELL, T_FOAM = 48.0, 64.0, 18.0, 10.0                 # largeur et épaisseur : caisson carbone, mousse
SURF = ((-286, -68), (-250, -77), (-185, -91), (-115, -100), (-60, -97), (-18, -76), (4, -38), (11, 15), (10, 80), (-3, 170), (-18, 250), (-20, 335))      # dessus de selle : (devant la ligne de force, au-dessus des hanches)
L.YAW = 42.0                                                              # 40 deg libres de chaque côté (demande de Steven), le flanc du cône bloque à 42
SLOPE = ((0, 5, 22, 40, 42, 90), (0, .30, .30, .80, 5.0, 5.0))            # [H] pente du cône (mm par deg) : douce, puis de plus en plus raide, puis flanc à 78 deg
LAW_A = np.linspace(0, 60, 6001)
LAW_Z = np.r_[0, np.cumsum(np.interp((LAW_A[1:] + LAW_A[:-1]) / 2, *SLOPE) * np.diff(LAW_A))]
Z_PIN, TUBE_LOW = -225.0, -262.0                                          # goujon d'arrêt ; bas du tube tournant


def cone_lift(yaw):
    """Montée du mât (mm) selon le lacet (deg)."""
    return np.interp(np.abs(np.asarray(yaw, float)), LAW_A, LAW_Z)


L.lift = cone_lift


def cone(d, cyl, bore, bar):
    """Couronne conique à deux creux, tube tournant long dans le fût, goujon d'arrêt dans sa fente en V."""
    cyl("sa-pied-assiette", -160, -150, 134)
    bore("sa-pied-assiette-alesage", "sa-pied-assiette", -161, -149, 40)
    ph = np.radians(np.arange(-L.YAW, L.YAW + .01, .25))
    zc = M.Z_GAL + cone_lift(np.degrees(ph))
    th = np.r_[np.linspace(-51, -38, 9), np.linspace(-34, 34, 13), np.linspace(38, 51, 9)]
    top = []
    for a in np.radians(th):                                              # enveloppe du galet, du bord intérieur au bord extérieur
        z = 1e9
        for r in (54.5, 60.0, 65.5):
            u = r * np.sin(a - ph)
            z = min(z, np.where(np.abs(u) < M.R_GAL, zc - np.sqrt(np.maximum(M.R_GAL ** 2 - u ** 2, 0)), 1e9).min())
        top.append(min(z - .08, M.Z_GAL + 23.0))
    for n, a0 in (("av", 0.0), ("ar", 180.0)):
        secs = []
        for j, (a, z) in enumerate(zip(th, top)):
            w = math.radians(a0 + a)
            nm = "sa-pied-berceau-{}-s{}".format(n, j)
            d.call("sketch.create", plane={"origin": [0, 0, 0], "x_dir": [math.cos(w), math.sin(w), 0], "y_dir": [0, 0, 1]}, name=nm)
            d.call("sketch.line", points=[[53.0, -151.0], [67.0, -151.0], [67.0, float(z)], [53.0, float(z)]], closed=True)
            d.call("sketch.finish")
            secs.append({"sketch": nm})
        d.call("solid.loft", sections=secs, operation="new", body_name="sa-pied-berceau-" + n, name="sa-pied-berceau-{}-lisse".format(n))
    cyl("sa-tourelle-tube", TUBE_LOW, M.Z_BAR - 14, 38)
    bore("sa-tourelle-tube-alesage", "sa-tourelle-tube", TUBE_LOW - 1, M.Z_BAR - 13, 27)
    a_, w = [0.0], 0.0                                                    # fente en V : même loi que le cône, 0,5 mm de jeu
    while w < L.YAW + .4:                                                 # une coupe tous les 3 mm : relief de 0,2 mm entre deux
        w += .02
        if math.hypot(19 * math.radians(w - a_[-1]), float(cone_lift(w) - cone_lift(a_[-1]))) > 3.0:
            a_.append(w)
    a_.append(w)
    for j, a in enumerate([-w for w in a_[:0:-1]] + a_):
        w = math.radians(-a)
        d.call("solid.cylinder", base=[10 * math.cos(w), 10 * math.sin(w), float(Z_PIN - cone_lift(min(abs(a), L.YAW + .1)))], axis=[math.cos(w), math.sin(w), 0], diameter=11, height=12, operation="cut", targets=["sa-tourelle-tube"], name="sa-tourelle-fente-{}".format(j))
    bar("sa-pied-goujon", (14.3, 0, Z_PIN), (32, 0, Z_PIN), 10)
    bar("sa-pied-goujon-tete", (25, 0, Z_PIN), (32, 0, Z_PIN), 17)
    bar("sa-levee-repere", (-18, 0, M.Z_V + 10), (-14, 0, M.Z_V + 10), 3)      # pièce de calcul cachée dans le tube




def fin(x):
    """Nageoire à l'abscisse x : (demi-largeur, pente maxi en rad, rayon du cône, bord arrondi au-delà de la crête)."""
    st_ = lambda a, b: float(np.clip((x - a) / (b - a), 0, 1)) ** 2 * (3 - 2 * float(np.clip((x - a) / (b - a), 0, 1)))
    R = R_ARCH * (X_TIP - x) / (X_TIP - X_ARCH)
    wide = 2 * R * math.sin(FIN_A) + .32 * R
    return ROOT + 8 + (wide - 8) * st_(-200, -560), FIN_A * st_(-380, -800), R, .32 * R


def fin_top(x, y):
    """Dessus de nageoire (mm au-dessus du pont) : plat, creux de rayon R, crête du même rayon."""
    w, a, R, lip = fin(x)
    if a < 1e-3:
        return 0.0
    crest, half = w - lip * a / FIN_A, R * math.sin(a)
    u = min(abs(y), w) - (crest - 2 * half)
    if u <= 0:
        return 0.0
    if u <= half:
        return R - math.sqrt(R ** 2 - u ** 2)
    return 2 * R * (1 - math.cos(a)) - R + math.sqrt(R ** 2 - (u - 2 * half) ** 2)


def geo(st, q, i, m):
    H = st.to_world(q, HINGE)
    t, h = np.asarray(st.p["tan"][i]), np.asarray(st.p["hook"][i])
    return H, (t - h) / np.linalg.norm(t - h)


def foam(off):
    """Épaisseur de mousse selon l'avancée devant la ligne de force : épaisse sous les fesses, fine devant."""
    u = np.clip((np.asarray(off, float) + 110) / 110, 0, 1)
    return T_SEAT + (T_FOAM - T_SEAT) * u * u * (3 - 2 * u)


def surface(H, e, hip_z, n=90):
    from scipy.interpolate import CubicSpline
    a = np.array(SURF, float)
    u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(a, axis=0), axis=1))]
    v = np.linspace(0, u[-1], n)
    p = CubicSpline(u, a)(v)
    d = CubicSpline(u, a)(v, 1)
    d /= np.linalg.norm(d, axis=1)[:, None]
    z = hip_z + p[:, 1]
    x = H[0] - (H[1] - z) * e[0] / e[1] + p[:, 0]
    return np.column_stack([x, z]), np.column_stack([d[:, 1], -d[:, 0]]), v      # normale vers l'extérieur du pilote


def extra(d, st, q, bar, plate, across, ball, board):
    i = int(np.argmin(abs(st.p["hip"] - M.POSES["croisiere"][0])))
    m, _, _ = st.rider(i)
    H, e = geo(st, q, i, m)
    P, N, v = surface(H, e, m["hip"][2])
    w3 = lambda a, y=0.0: np.array([a[0], y, a[1]], float)
    Y, Z = np.array([0, 1.0, 0]), np.array([0, 0, 1.0])
    F = H - FORK * e
    # ---- selle : mousse matelassée (un bourrelet tous les 26 mm) sur caisson mince
    f = v < v[-1] - 75
    off = P[:, 0] - (H[0] - (H[1] - P[:, 1]) * e[0] / e[1])                # avancée devant la ligne de force
    off = np.where(P[:, 1] < m["hip"][2] + 60, off, 99.0)
    TF = foam(off)[:, None]
    v0 = float(np.interp(PAD[-1][0], off[:40], v[:40]))
    rows = np.linspace(v0, v[f][-1], 230)
    ip = lambda A: np.column_stack([np.interp(rows, v, A[:, j]) for j in (0, 1)])
    Pf, Nf = ip(P), ip(N)
    plate("sa-barre-mousse", [tuple(w) for w in Pf + Nf * (2.5 - 2.5 * np.abs(np.sin(np.pi * rows / 26)))[:, None]] + [tuple(w) for w in (Pf + np.interp(rows, v, TF[:, 0])[:, None] * Nf)[::-6]], 0, W_FOAM)
    plate("sa-barre-coque", [tuple(w) for w in (P + TF * N)[::3]] + [tuple(w) for w in (P + (TF + T_SHELL) * N)[::-3]], 0, W_SHELL)
    from scipy.interpolate import PchipInterpolator
    # assise : deux surfaces lissées sur les mêmes sections, mousse puis coque ; bords relevés, creux au milieu
    def section(nm, o_, half, z_top, z_low):
        a_ = float(np.interp(o_, off[:40], v[:40]))
        p_, n_ = (np.array([np.interp(a_, v, A[:, j_]) for j_ in (0, 1)]) for A in (P, N))
        d.call("sketch.create", plane={"origin": [float(p_[0]), 0, float(p_[1])], "x_dir": [0, 1, 0], "y_dir": [float(-n_[0]), 0, float(-n_[1])]}, name=nm)
        s_, k_, tf_ = np.linspace(-1, 1, 25), float(np.clip((half - 32) / 55, 0, 1)), float(foam(o_))
        up_ = z_top * tf_ + (k_ * PchipInterpolator(*PUFF)(np.abs(s_)) if z_top == 0 else 0 * s_) + 5 * k_ * s_ ** 4
        lo_ = z_low - tf_ + 5 * k_ * s_ ** 4                               # les bords de la coque remontent un peu, comme une coque de vélo
        d.call("sketch.spline.fit_point", points=[[float(half * a), float(b)] for a, b in zip(s_, up_)])
        d.call("sketch.line", points=[[float(half), float(up_[-1])], [float(half), float(lo_[-1])]])
        d.call("sketch.spline.fit_point", points=[[float(half * a), float(b)] for a, b in zip(s_[::-1], lo_[::-1])])
        d.call("sketch.line", points=[[float(-half), float(lo_[0])], [float(-half), float(up_[0])]])
        d.call("sketch.finish")
        return {"sketch": nm}
    d.call("solid.loft", sections=[section("sa-barre-mousse-s{}".format(j), o_, h_, 0, 0.0) for j, (o_, h_) in enumerate(PAD)], operation="new", body_name="sa-barre-mousse-assise", name="sa-barre-mousse-lisse")
    d.call("solid.loft", sections=[section("sa-barre-coque-s{}".format(j), o_, h_ - 5, -1, -T_WING) for j, (o_, h_) in enumerate(PAD)], operation="join", targets=["sa-barre-coque"], name="sa-barre-coque-lisse")
    bar("sa-femur-axe-barre", w3(H) - 38 * Y, w3(H) + 38 * Y, 16)
    for n, y in (("g", 1), ("d", -1)):
        a = w3(H, y * 31)
        bar("sa-barre-chape-" + n, a + 12 * w3(e), a - FORK * w3(e), 14)
        d.call("solid.cylinder", base=[float(w) for w in a - 7 * Y], axis=[0, 1, 0], diameter=34, height=14, operation="join", targets=["sa-barre-chape-" + n], name="sa-barre-oeil-" + n)
        d.call("solid.cylinder", base=[float(w) for w in a - 8 * Y], axis=[0, 1, 0], diameter=16, height=16, operation="cut", targets=["sa-barre-chape-" + n], name="sa-barre-alesage-" + n)
    bar("sa-barre-traverse", w3(F, -40), w3(F, 40), 30)
    stops(st, q, bar)
    # ---- anneau tournant autour du fût : le poids du pied va au fût, pas à la rampe conique
    D = s.DECK

    def flat(name, pts, z0, th):
        d.call("sketch.create", plane={"origin": [0, 0, float(z0)], "x_dir": [1, 0, 0], "y_dir": [0, 1, 0]}, name=name + "-esq")
        d.call("sketch.line", points=[[float(a), float(b)] for a, b in pts], closed=True)
        d.call("sketch.finish")
        d.call("solid.extrude", sketch=name + "-esq", distance=float(th), operation="new", body_name=name, name=name + "-ext")
    M_ = M.Z_BAR
    flat("sa-tourelle-platine", [(-20, -45), (20, -45), (20, 45), (-20, 45)], M_ - 14, 14)
    up = np.array([0, 0, RISE])
    bar_, ball_ = (lambda n, a, b, dia: bar(n, np.asarray(a, float) + up, np.asarray(b, float) + up, dia)), (lambda n, a, dia: ball(n, np.asarray(a, float) + up, dia))
    for n, y in (("g", 1), ("d", -1)):
        ank, t = np.array([PEG[0], y * PEG[1]]), y * PEG[2]
        a, b = np.array([math.cos(math.radians(t)), math.sin(math.radians(t))]), np.array([-math.sin(math.radians(t)), math.cos(math.radians(t))])
        # plateau posé sur une rotule, incliné par deux vis à molette (pointe, côté) ; le socle est au bout du bras de l'anneau
        c_ = ank + 55 * a
        flat("sa-plateau-{}-dessus".format(n), [ank + u * a + y * w * b for u, w in ((-88, -40), (-70, -56), (190, -64), (190, 40), (160, 64), (-70, 56), (-88, 40))], D + UP + 28, 8)
        flat("sa-tourelle-socle-" + n, [tuple(c_ + u * a + y * w * b) for u, w in ((62, -40), (62, 40), (40, 62), (-40, 62), (-62, 40), (-62, -40))], D + UP + 11, 8.6)
        # col de cygne : passe au-dessus du cône, descend dehors, finit sous le plateau
        e_r = c_ / np.linalg.norm(c_)
        z1, z2 = M_, D + UP + 11
        d.call("sketch.create", plane={"origin": [float(18 * -e_r[1]), float(18 * e_r[0]), 0], "x_dir": [float(e_r[0]), float(e_r[1]), 0], "y_dir": [0, 0, 1]}, name="sa-tourelle-col-{}-esq".format(n))
        d.call("sketch.line", points=[[float(u), float(w)] for u, w in GOOSE(z1, z2)], closed=True)
        d.call("sketch.finish")
        d.call("solid.extrude", sketch="sa-tourelle-col-{}-esq".format(n), distance=36.0, operation="new", body_name="sa-tourelle-col-" + n, name="sa-tourelle-col-" + n)
        r_ = [float(c_[0]), float(c_[1]), float(D + UP + 24.5)]
        ball("sa-croix-{}-rotule".format(n), r_, 18)
        for w_, nm in (("sa-plateau-{}-dessus".format(n), "sa-plateau-{}-siege"), ("sa-tourelle-socle-" + n, "sa-tourelle-siege-{}")):
            d.call("solid.sphere", center=r_, diameter=18.4, operation="cut", targets=[w_], name=nm.format(n))
        for j, p_ in enumerate(screws(c_, a, b, y)):
            d.call("solid.cylinder", base=[*map(float, p_), float(D + UP + 5)], axis=[0, 0, 1], diameter=10.4, height=20, operation="cut", targets=["sa-tourelle-socle-" + n], name="sa-tourelle-taraud-{}{}".format(n, j))
            bar("sa-vis-{}{}-tige".format(n, j), (*p_, D + UP - 1), (*p_, D + UP + 27.6), 10)
            bar("sa-vis-{}{}-molette".format(n, j), (*p_, D + UP - 11), (*p_, D + UP - 1), 26)
        L.foot_hook("sa-plateau-{}-calle".format(n), ank, t, 116, bar_, ball_, -4)
    # ---- nageoires : la planche s'élargit en épaulement plat, puis relève son bord sur le quart arrière
    for n, y in (("g", 1), ("d", -1)):
        secs = []
        for q_, x in enumerate(FIN_X):
            w = fin(x)[0]
            s_ = np.linspace(0, 1, 21)
            yy = ROOT + s_ * (w - ROOT)
            top = np.array([fin_top(x, v) for v in yy])
            low = top - (22 - 14 * s_)
            nm = "sa-pont-nageoire-{}-s{}".format(n, q_)
            d.call("sketch.create", plane={"origin": [float(x), 0, 0], "x_dir": [0, 1, 0], "y_dir": [0, 0, 1]}, name=nm)
            U = lambda a, b: [float(y * a), float(D + b)]
            d.call("sketch.spline.fit_point", points=[U(a, b) for a, b in zip(yy, top)])
            d.call("sketch.line", points=[U(yy[-1], top[-1]), U(yy[-1], low[-1])])
            d.call("sketch.spline.fit_point", points=[U(a, b) for a, b in zip(yy[::-1], low[::-1])])
            d.call("sketch.line", points=[U(yy[0], low[0]), U(yy[0], top[0])])
            d.call("sketch.finish")
            secs.append({"sketch": nm})
        d.call("solid.loft", sections=secs, operation="new", body_name="sa-pont-nageoire-" + n, name="sa-pont-nageoire-{}-lisse".format(n))
        # semelle plaquée contre le longeron de Gaspard, d'un seul tenant avec la racine ; vis M6 depuis l'intérieur, dans des inserts noyés
        flat("sa-pont-nageoire-semelle-" + n, [(FIN_X[0], y * ROOT), (FIN_X[-1], y * ROOT), (FIN_X[-1], y * (ROOT + 5)), (FIN_X[0], y * (ROOT + 5))], D - 60, 60 - 21)
        for j, x in enumerate(FIN_SCREWS):
            bar("sa-pont-nageoire-insert-{}{}".format(n, j), (x, y * (ROOT + 2), D - 11), (x, y * (ROOT + 17), D - 11), 10)
            bar("sa-pont-nageoire-vis-{}{}".format(n, j), (x, y * 124, D - 11), (x, y * (ROOT + 15), D - 11), 6)


R_BAS = 11.0                                                              # rayon du tube du tibia à la cheville (20 avec les cames ovales, st67)
STOP_K, STOP_A, R_RUB = 70.0, 52.0, 14.0                                  # butée haute : distances au genou et à la cheville, rayon des caoutchoucs (mm) [H]


def stops(st, q, bar):
    """Butée haute de la patte (demande de Steven) : siège vide, le câble tendu la déplierait. Un appui en caoutchouc au genou, un à la cheville."""
    p = st.p
    i = int(np.argmin(np.linalg.norm(p["A"] - q["A"], axis=1) + np.linalg.norm(p["K"] - q["K"], axis=1)))
    A, K, t = q["A"], q["K"], np.asarray(q["tib"])
    d_, w3 = (lambda w: np.array([math.sin(w), math.cos(w)])), (lambda v, y=0.0: np.array([v[0], y, v[1]], float))
    ta, fa = math.atan2(*t), math.atan2(*p["fem"][i])
    wa = ta + float(p["alp"][0] - p["alp"][i])                            # direction des tubes, position debout, vue du métatarse
    wk = fa + float(p["kap"][0])                                          # direction des tiges, position debout, vue du bras
    gk = K + STOP_K * d_(wk - math.asin((8 + R_RUB + .3) / STOP_K))
    ga = A + STOP_A * d_(wa) + (R_BAS + R_RUB + .3) * np.array([-math.cos(wa), math.sin(wa)])
    for n, y in (("g", 1), ("d", -1)):
        bar("sa-haut-butee-" + n, w3(K, y * 44), w3(K + (STOP_K + 10) * t, y * 44), 16)
        bar("sa-femur-butee-axe-" + n, w3(gk, y * 33), w3(gk, y * 76), 12)
        bar("sa-femur-butee-gomme-" + n, w3(gk, y * 34), w3(gk, y * 70), 2 * R_RUB)
        bar("sa-meta-butee-axe-" + n, w3(ga, y * 32), w3(ga, y * 80), 12)
        bar("sa-meta-butee-gomme-" + n, w3(ga, y * 33), w3(ga, y * 70), 2 * R_RUB)
        bar("sa-meta-butee-oreille-" + n, w3(A + 14 * (ga - A) / np.linalg.norm(ga - A), y * 76), w3(ga, y * 76), 8)
    straps(st, q, bar)
    return gk, ga


STRAP = {"k": (60.0, 140.0, 62.0, 6.0), "a": (80.0, 80.0, 69.5, 4.0)}     # sangles de sécurité : distances des deux attaches au pivot, écart au plan, diamètre (mm) [H]
SAFE = 4.0                                                                # la sangle arrête la patte 4 deg après le tampon, s'il casse


def strap_ends(q):
    """Attaches des sangles : genou (tige, bras), cheville (tube, métatarse)."""
    A, K, t, f = (np.asarray(q[w], float) for w in ("A", "K", "tib", "fem"))
    m = -A / np.linalg.norm(A)
    return {"k": (K - STRAP["k"][0] * t, K + STRAP["k"][1] * f), "a": (A + STRAP["a"][0] * t, A + STRAP["a"][1] * m)}


def strap_law(st, n, extra=0.0):
    """Distance entre attaches (mm) à chaque hauteur ; extra : extension en plus (deg)."""
    a, b = STRAP[n][:2]
    w = math.pi - st.p["kap" if n == "k" else "alp"] + math.radians(extra)
    return np.sqrt(a * a + b * b - 2 * a * b * np.cos(w))


def straps(st, q, bar):
    """Lien Dyneema dessiné en deux brins qui coulissent : détendu en route, sa longueur varie avec la patte."""
    w3 = lambda v, y=0.0: np.array([v[0], y, v[1]], float)
    for n, (u, v) in strap_ends(q).items():
        y_, dia = STRAP[n][2:]
        e, l = (v - u) / np.linalg.norm(v - u), float(np.linalg.norm(v - u))
        for s_, y in (("g", 1), ("d", -1)):
            bar("sa-sangle-{}1-{}".format(n, s_), w3(u, y * y_), w3(u + .62 * l * e, y * y_), dia)
            bar("sa-sangle-{}2-{}".format(n, s_), w3(v, y * y_), w3(v - .62 * l * e, y * y_), dia)
            bar(("sa-haut" if n == "k" else "sa-bas") + "-attache-" + s_, w3(u, y * 48), w3(u, y * (y_ + dia / 2)), 8)
            bar(("sa-femur" if n == "k" else "sa-meta") + "-attache-sangle-" + s_, w3(v, y * (y_ - dia / 2)), w3(v, y * 76), 8)


def strap_joints(st, q, joint):
    Y = [0, 1, 0]
    for n, (u, v) in strap_ends(q).items():
        e = (v - u) / np.linalg.norm(v - u)
        U, V, E_ = [u[0], 0, u[1]], [v[0], 0, v[1]], [e[0], 0, e[1]]
        one, two = "sa-sangle-{}1".format(n), "sa-sangle-{}2".format(n)
        joint("revolute", one + "-axe", "sa-haut" if n == "k" else "sa-bas", one, U, Y, E_)
        joint("slider", "sa-sangle-{}-longueur".format(n), one, two, U, E_, Y)
        joint("revolute", two + "-axe", "sa-femur" if n == "k" else "sa-meta", two, V, Y, E_)


def stop_gaps(st):
    """Jeu (mm) des deux appuis selon la hauteur, calculé sur la géométrie."""
    p, out = st.p, []
    for i in (0, 5, p["ic"]):
        a = math.asin((8 + R_RUB + .3) / STOP_K) + float(p["kap"][i] - p["kap"][0])
        b = math.hypot(STOP_A, R_BAS + R_RUB + .3)
        v = math.atan2(R_BAS + R_RUB + .3, STOP_A) + float(p["alp"][i] - p["alp"][0])
        out.append((float(p["hip"][i]), STOP_K * math.sin(min(a, math.pi / 2)) - 8 - R_RUB, b * math.sin(min(v, math.pi / 2)) - R_BAS - R_RUB))
    return out


def GOOSE(z1, z2):
    """Profil du bras de calle avant (distance au mât, hauteur)."""
    return [(27, z1), (84, z1), (152, z2), (268, z2), (268, z2 + 8.6), (196, z2 + 8.6), (170, z2 + 20), (98, z1 + 18), (27, z1 + 18)]


FIN_SCREWS = tuple(x - 530.0 for x in (180, 60, -170, -290, -410, -530, -585))      # rangée accordée avec Gaspard ; à X 300 la nageoire n'a que 9 mm de large, pas de vis


def screws(c_, a, b, y):
    return c_ + 46 * a, c_ + y * 46 * b


def peg_frame(y):
    t = math.radians(y * PEG[2])
    a, b = np.array([math.cos(t), math.sin(t)]), np.array([-math.sin(t), math.cos(t)])
    return np.array([PEG[0], y * PEG[1]]) + 55 * a, a, b


def joints(st, q, i, m, joint, phi):
    H, e = geo(st, q, i, m)
    X, Y, Z = [1, 0, 0], [0, 1, 0], [0, 0, 1]
    strap_joints(st, q, joint)
    joint("revolute", "sa-barre-tangage", "sa-femur", "sa-barre", [H[0], 0, H[1]], Y, X, (-9.5 - phi, 16.0 - phi))
    for n, y in (("g", 1), ("d", -1)):
        c_, a, b = peg_frame(y)
        at, a3, b3 = [*c_, s.DECK + UP + 24.5], [*a, 0], [*b, 0]
        joint("revolute", "sa-reglage-pointe-" + n, "sa-tourelle", "sa-croix-" + n, at, b3, a3, (-TILT, TILT))
        joint("revolute", "sa-reglage-cote-" + n, "sa-croix-" + n, "sa-plateau-" + n, at, a3, b3, (-TILT, TILT))
        for j, p_ in enumerate(screws(c_, a, b, y)):
            joint("slider", "sa-vis-{}{}".format(n, j), "sa-tourelle", "sa-vis-{}{}".format(n, j), [*p_, s.DECK], Z, X, (-7, 7))


def static(ck):
    box = lambda b, h, t: (b * h ** 3 - (b - 2 * t) * (h - 2 * t) ** 3) / 6 / h
    torque = 5241.0 * .80 / math.radians(1) / 1e3        # N.m, siège au fond
    lat, flex = box(T_SHELL, W_SHELL, 3.0), box(W_SHELL, T_SHELL, 3.0)
    F = torque / .54
    a, b = torque / .33 * 760 / lat, 2 * c.W * 110 / flex
    ck.true("barre-selle resiste (carbone, admis 400 MPa)", a + b < 400, "de cote {:.0f} MPa + assis x2 {:.0f} MPa, caisson {:.0f} x {:.0f} x 3".format(a, b, W_SHELL, T_SHELL))
    P = 1900.0
    ck.true("bras de calle avant resiste (alu 7075)", P * 248 / (36 * 18 ** 2 / 6) < 460, "{:.0f} MPa, 1 900 N a la reception".format(P * 248 / (36 * 18 ** 2 / 6)))
    W_T = math.pi * (38 ** 4 - 27 ** 4) / 32 / 38
    ck.true("tube tournant resiste, appui sur un seul pied", P * 272 / W_T < 460, "{:.0f} MPa, {:.0f} mm guides dans le fut a 40 deg".format(P * 272 / W_T, -150 - TUBE_LOW - float(cone_lift(40))))
    ck.true("goujon d'arret resiste", 2 * 5000 / (math.pi * 25) < 300, "{:.0f} MPa pour 5 000 N d'arrachement, choc x2".format(2 * 5000 / (math.pi * 25)))
    ck.true("goujon pris a tous les lacets", Z_PIN - float(cone_lift(42)) - 5.5 > TUBE_LOW + 5, "{:.1f} mm de tube sous la fente".format(Z_PIN - float(cone_lift(42)) - 5.5 - TUBE_LOW))
    tq = lambda a: 5241.0 * float(np.interp(a, *SLOPE)) * 180 / math.pi / 1e3
    print("   cone : " + ", ".join("{} deg : montee {:.1f} mm, pente {:.0f} deg, rappel {:.0f} N.m".format(a, float(cone_lift(a)), math.degrees(math.atan(float(np.interp(a, *SLOPE)) / 1.047)), tq(a)) for a in (10, 20, 30, 40, 42)))
    ck.true("noix soudee a la tourelle resiste", 2 * 300e3 / (22 * 34 ** 2 / 6) < 250, "{:.0f} MPa, 300 N.m de cote, choc x2".format(2 * 300e3 / (22 * 34 ** 2 / 6)))
    print("   lacet : {:.0f} N.m au pire, soit {:.0f} N de cote au pied ARRIERE (540 mm de levier ; {:.0f} N a 400 mm)".format(torque, F, torque / .40))
    lay = lambda y, b_: math.degrees(math.asin(math.sin(math.radians(y)) * math.sin(math.radians(b_))))
    print("   mat couche de cote, sans axe de gite : " + ", ".join("lacet {} : {:.1f} deg en arriere, {:.1f} en avant".format(y, lay(y, 15), lay(y, 10)) for y in (20, 30, 40)))


def ranges(ck, st):
    p, S_ = st.p, 4926.0                                                  # siège vide, brin tiré à fond : pire cas de tension debout
    gaps = stop_gaps(st)
    ck.true("butee haute : appui des deux articulations debout seulement", all(0 <= v < .5 for v in gaps[0][1:]) and all(v > 3 for g_ in gaps[1:] for v in g_[1:]), ", ".join("{:.0f} : {:.1f} et {:.1f} mm".format(*g_) for g_ in gaps))
    for n, nm, r_, br in (("k", "genou", "rk", 30e3), ("a", "cheville", "ra", 14e3)):      # [H] rupture d'une corde SK78 : 6 mm 30 kN, 4 mm 14 kN
        d0, dm = strap_law(st, n), float(strap_law(st, n, SAFE)[0])
        a_, b_ = STRAP[n][:2]
        F = S_ * float(p[r_][0]) / (a_ * b_ * math.sin(math.pi - float(p["kap" if n == "k" else "alp"][0]) + math.radians(SAFE)) / dm) / 2
        ck.true("sangle {} : tendue seulement si le tampon casse, choc x3".format(nm), dm > d0.max() + 1 and int(np.argmax(d0)) == 0 and 3 * F < br, "corde de {:.0f} mm, mou {:.1f} mm debout, {:.0f} mm au plus bas ; {:.0f} N par sangle, rupture {:.0f} N".format(dm, dm - d0[0], dm - d0.min(), F, br))
    Fk, Fa = S_ * float(p["rk"][0]) / STOP_K / 2, S_ * float(p["ra"][0]) / STOP_A / 2
    ck.true("butee haute resiste (acier, admis 600 MPa)", max(Fk * (STOP_K - 0) / (math.pi * 16 ** 3 / 32), Fk * 32 / (math.pi * 12 ** 3 / 32)) < 600 / 1.5, "ergot {:.0f} MPa, axe {:.0f} MPa ; genou {:.0f} N et cheville {:.0f} N par cote".format(Fk * STOP_K / (math.pi * 16 ** 3 / 32), Fk * 32 / (math.pi * 12 ** 3 / 32), Fk, Fa))
    p, wheel, th = st.p, [], []
    leg = c.Leg(p, st.pk)
    for i in range(0, 61, 5):
        f = p["fem"][i]
        H = p["K"][i] + HINGE[0] * np.array([f[1], -f[0]]) + HINGE[1] * f
        e = (p["tan"][i] - p["hook"][i]) / np.linalg.norm(p["tan"][i] - p["hook"][i])
        hip = g._rider(p, i)["hip"]
        P, N, _ = surface(H, e, hip[2])
        low = (P + (foam(np.where(P[:, 1] < hip[2] + 60, P[:, 0] - (H[0] - (H[1] - P[:, 1]) * e[0] / e[1]), 99.0))[:, None] + T_SHELL) * N)[:60]
        wheel.append((p["hip"][i], max([w for w in np.linspace(0, .65, 66) if (np.linalg.norm(low - c.axle(w), axis=1) - c.WHEEL_R > 5).all()] or [0])))
        if i in (10, 30, 40, 45, 50):
            at = np.array([H[0] - (H[1] - hip[2] + 97) * e[0] / e[1] - g.BACK, hip[2] - 97])
            u = (H - at) / np.linalg.norm(H - at)
            dx = H - np.linalg.norm(H - p["hook"][i]) * u - p["hook"][i]
            r = c.settle(leg, i, dx=dx[0], dz=dx[1])
            th.append((p["hip"][i], r["th"], r["stop"], (r["S"] / leg_s(p, i))))
    print("   roue permise par la selle : " + ", ".join("hanches {:.0f} : {:.0f} %".format(a, 100 * b) for a, b in wheel))
    ck.true("patte en equilibre, assis sur la selle, hanches 577 a 842", not any(w[2] for w in th if w[0] > 570), ", ".join("{:.0f} : bascule {:.1f} deg{}".format(w[0], w[1], " EN BUTEE" if w[2] else "") for w in th))


def leg_s(p, i):
    return float(p["S"][i])


COL = (("mousse", ("sa-barre-mousse",), "#1450C8"), ("coque", ("sa-barre-coque", "sa-barre-chape", "sa-barre-traverse"), "#23262B"), ("anneau", ("sa-tourelle", "sa-plateau"), "#D9822B"), ("goujon", ("sa-pied-goujon",), "#D0202A"), ("sangle", ("sa-sangle",), "#E8D020"), ("gomme", ("sa-femur-butee-gomme", "sa-meta-butee-gomme"), "#101214"), ("cone", ("sa-pied-berceau", "sa-pied-assiette"), "#8C96A0"), ("vis", ("sa-vis", "sa-croix"), "#C9CDD2"), ("calle", ("sa-plateau-g-calle", "sa-plateau-d-calle"), "#C8322B"), ("nage", ("sa-pont-nageoire",), "#E8E4DA"), ("nagevis", ("sa-pont-nageoire-vis", "sa-pont-nageoire-insert"), "#B8963C"))
SIGN = (-1.0, 1.0)                                                         # sens des vis, contrôlé par essai
MODE, REAR_LEG = "siege", tuple("pi-{}-{}".format(a, n) for n in "gd" for a in ("hanche-flexion", "hanche-ecart", "hanche-rotation", "tibia-rotation", "cheville-flexion", "cheville-inversion"))


def full(d, **kw):
    """Collision complète : refuse un contrôle que l'outil aurait abrégé."""
    r = d.call("inspect.interference", **kw)
    if r.get("truncated") or r.get("pairs_not_checked") or r.get("budget_exceeded"):
        raise RuntimeError("controle de collision incomplet : {} ; {}".format({w: r.get(w) for w in ("truncated", "budget_exceeded")}, str(r.get("pairs_not_checked"))[:600]))
    return r


def val0(d, n):
    return [w["values"][0]["value"] for w in d.call("joint.list")["joints"] if w["name"] == n][0]


def check(d, ck, nom, st, i, R, wheel, span):
    for n, y in (("g", 1), ("d", -1)):                                    # la vis suit l'inclinaison : 46 mm de bras, 0,8 mm par degré
        for j, (w, sg) in enumerate((("pointe", 1), ("cote", -1 if y < 0 else 1))):
            d.call("joint.motion_link", a="sa-reglage-{}-{}".format(w, n), b="sa-vis-{}{}".format(n, j), ratio=SIGN[j] * sg * 46 * math.pi / 180, offset=0.0)
    have = {w["name"] for w in d.call("joint.list")["joints"]}
    for n in REAR_LEG:                                                    # on mesure le dépassement au lieu de bloquer la jambe, puis on remet les butées
        if n in have:
            lo, hi = hm.LIMITS[n[3:-2]]
            d.call("joint.limits", joint=n, index=0, min=float(lo - 60), max=float(hi + 60))
    over = {}
    names = [n for n in dw.bodies(d) if not n.startswith("pi-crochet")]
    for n, pre, col in COL:
        d.call("appearance.assign", bodies=[x for x in names if x.startswith(pre)], color=col, name="sa-f-" + n)
    # tube tournant et fût : cylindres concentriques, jeu constant en rotation et en montée ; contrôlé par les cotes (la paire exacte prend plus d'une minute par pose)
    TUBE = "sa-tourelle-tube"
    b_ = {n: dw.bodies(d)[n]["bbox"] for n in (TUBE, "sa-pied-fut")}
    wide, mid = [b_[TUBE]["max"][a] - b_[TUBE]["min"][a] for a in (0, 1)], [abs(b_[w]["max"][a] + b_[w]["min"][a]) / 2 for w in b_ for a in (0, 1)]
    ck.true(nom + " : tube centre dans le fut, 1 mm de jeu au rayon", max(wide) < 38.1 and max(mid) < .05, "tube {:.1f} mm, alesage 40".format(max(wide)))
    names = [n for n in names if n != TUBE]
    names = [n for n in names if not n.startswith("sa-barre-mousse")]     # la mousse s'écrase sous le pilote : son recouvrement est voulu, on ne le calcule plus
    hit = M.clash(d, names)
    r = full(d, bodies=[TUBE], against=[n for n in names if not n.startswith(("sa-pied-fut", "sa-pied-moyeu", "sa-pied-socle", "sa-pied-assiette", "sa-tourelle"))], skip_within="occurrence", limit=50)
    hit += ["{} / {}".format(w["a"], w["b"]) for w in r["interferences"] if not M.allowed(w["a"], w["b"])]
    ck.true(nom + " : aucune collision", not hit, "; ".join(hit)[:1800])
    new = [n for n in names if n.startswith(("sa-barre", "sa-plateau", "sa-croix", "sa-vis", "sa-tourelle", "sa-noix", "sa-pont-nageoire", "sa-femur-axe-barre", "sa-femur-butee", "sa-sangle", "sa-haut-attache", "sa-bas-attache", "sa-femur-attache-s", "sa-meta-attache-s", "sa-haut-butee", "sa-meta-butee", "pi-cuisse", "pi-jambe"))]
    seq = []
    for n, v in M.program(st, i, R, wheel, span):
        if n in ("depart", "descente", "remontee", "saut, roue", "retour"):
            seq.append((n, {{"sa-roulage": "sa-barre-tangage", **({"pi-appui-d": "pi-leve-d"} if M.REAR_FREE else {})}.get(a, a): b for a, b in v.items() if a not in ("sa-aile-gite", "sa-devers", "sa-gite")}))
    if MODE == "lacet":
        J = i if PART in (0, 2) else 43                                         # croisière, puis siège bas (hanches vers 550)
        base = min((v for n, v in seq if n in ("depart", "descente")), key=lambda v: abs(v["sa-cheville"] - R[0, J]))
        J = int(np.argmin(abs(R[0] - base["sa-cheville"])))
        x0, y0, t0 = hm.STANCE["r"]
        turn = {}
        for y in (*range(-30, 31, 5), -14, 14):                                        # vu du mât qui tourne, le pied arrière resté sur la planche tourne à l'envers
            b = math.radians(-y)
            hm.STANCE["r"], hm.TOE["r"] = (x0 * math.cos(b) - y0 * math.sin(b), x0 * math.sin(b) + y0 * math.cos(b), t0 - y), math.radians(t0 - y)
            mm, _, _ = st.rider(J)
            turn[y] = {q_[0]: q_[4] for q_ in hm.body(mm, hm.TOE)["hanche-d"]}["hanche-rotation"]
            print("   lacet {:+d}, hanches {:.0f} : jambe arriere, ecart {:.0f} deg, jeu {:.0f} mm".format(y, st.p["hip"][J], *st.fit["jambe-d"]))
        hm.STANCE["r"], hm.TOE["r"] = (x0, y0, t0), math.radians(t0)
        seq = [seq[0]] + ([("siege", {**base})] if PART == 1 else []) + [("lacet", {**base, "sa-lacet": float(y), "pi-hanche-rotation-d": turn[y]}) for y in ((5, 10, 14, 0, -5, -10, -14, 0) if PART else (*range(5, 26, 5), 10, 0, *range(-5, -26, -5), -10, 0))] if PART < 2 else [seq[0]] + ([("siege", {**base})] if PART == 3 else []) + [("lacet", {**base, "sa-lacet": float(y)}) for y in (10, 20, 30, 35, 40, 42, 20, 0, -10, -20, -30, -35, -40, -42, 0)]
    last, keys = {}, {n: [] for n in {**seq[-1][1], **seq[0][1]}}
    keys.setdefault("sa-lacet", [])
    for a, (_, v) in enumerate(seq):
        last.update(v)
        for n in keys:
            keys[n].append([a, float(last.get(n, 0.0))])
    d.call("motion.study", name="mouvement", steps=len(seq) - 1, keys=[{"joint": "sa-reglage-{}-{}".format(*q_), "points": [[0, x], [len(seq) - 1, x]]} for q_, x in PRE.items()] + [{"joint": n, "points": v} for n, v in keys.items()] + [{"joint": "pi-prise-" + n, "index": 1, "points": [[0, 0.0], [len(seq) - 1, 0.0]]} for n in "gd"]
           + [{"joint": n, "index": w, "points": [[0, 0.0], [len(seq) - 1, 0.0]]} for n, w in [("pi-crochet-gite", 0), ("pi-crochet-lacet", 0)] + ([("pi-appui-d", 0), ("pi-appui-d", 1), ("pi-appui-d", 2), ("pi-talon-d", 0)] if M.REAR_FREE and MODE == "siege" else [])])      # assis d'aplomb
    def preset():
        for _ in range(4):                                                # la jambe et le plateau se répondent : on alterne jusqu'à ce que les deux tiennent
            d.call("joint.drive", joint="pi-appui-g", value=0.0)          # le pied reste posé sur le plateau incliné
            for (w, n), x in PRE.items():
                d.call("joint.drive", joint="sa-reglage-{}-{}".format(w, n), value=x)
    z0 = {n: dw.bodies(d)["sa-plateau-{}-calle-arceau2".format(n)]["bbox"]["max"][2] for n in "gd"}      # l'arceau est du côté des orteils
    preset()
    val = {z["name"]: z["values"][0]["value"] for z in d.call("joint.list")["joints"] if z["values"]}
    ck.true(nom + " : calles prereglees, orteils en haut", all(abs(val["sa-reglage-{}-{}".format(*q_)] - x) < .1 for q_, x in PRE.items()) and all(val["sa-vis-{}0".format(n)] > 3.5 and dw.bodies(d)["sa-plateau-{}-calle-arceau2".format(n)]["bbox"]["max"][2] > z0[n] + 3 for n in "gd"), ", ".join("{} {:+.1f} mm".format(n, val["sa-vis-" + n]) for n in ("g0", "g1", "d0", "d1")))
    ck.true(nom + " : pied avant pose sur sa calle", abs(val0(d, "pi-appui-g")) < .3, "{:.1f} mm".format(val0(d, "pi-appui-g")))
    turn_ = {n: b["bbox"] for n, b in dw.bodies(d).items() if n.startswith(("sa-tourelle-socle", "sa-tourelle-col", "sa-plateau", "sa-croix", "sa-vis"))}
    low_ = min(b["min"][2] for b in turn_.values()) - s.DECK
    ck.true(nom + " : pieces tournantes au-dessus du bossage du pont", low_ > 18.9, "{:.1f} mm au-dessus du pont, bossage 13".format(low_))
    cp = d.call("edit.checkpoint")["checkpoint"]
    legal = {n: hm.LIMITS[n[3:-2]] for n in REAR_LEG if n in have}
    for a in range(1, len(seq) if MODE == "lacet" else 28):
        d.call("motion.play", study="mouvement", step=a)
        if MODE == "siege" and not (a % 3 == 0 or a in (25, 26)):
            continue
        if MODE == "siege" and a % 2 != PART:
            continue
        slim = [n for n in names if not n.startswith("sa-tourelle-galet")]
        FIX = ("sa-croix", "sa-vis")                                      # vis et rotules ne bougent pas dans leur socle ici : paire contrôlée au repos et pendant le réglage
        core = [n for n in slim if not n.startswith(FIX)]
        r = full(d, bodies=[n for n in new if n in core], against=core, skip_within="occurrence", limit=200)
        r["interferences"] += full(d, bodies=[n for n in slim if n.startswith(FIX)], against=[n for n in core if not n.startswith("sa-tourelle-socle")], skip_within="occurrence", limit=50)["interferences"]
        r["interferences"] += full(d, bodies=[TUBE], against=["sa-pied-goujon", "sa-pied-goujon-tete"], skip_within="occurrence", limit=20)["interferences"]
        if MODE == "lacet":
            r["interferences"] += full(d, bodies=[n for n in names if n.startswith("sa-tourelle-galet")], against=[n for n in names if n.startswith("sa-pied-berceau")], skip_within="occurrence", limit=20)["interferences"]
        h = sorted({"{} / {} ({:.1f} mm3)".format(*sorted((w["a"], w["b"])), float(w.get("volume_mm3", w.get("volume", 0)) or 0)) for w in r["interferences"] if not M.allowed(w["a"], w["b"]) and float(w.get("volume_mm3", w.get("volume", 1)) or 0) > .05})      # galet posé sur sa rampe
        if val0(d, "pi-appui-g") > .5:                                    # debout, le talon avant se lève : le pied bascule sur sa pointe, il ne monte pas dans l'arceau
            h = [w for w in h if not ("pi-pied-g" in w and "arceau" in w or "pi-pied-g" in w and "coude" in w)]
        if MODE == "lacet" and PART > 1:                                  # le pied arrière se replace avec le mât : sa jambe est étudiée à part (scratch pied40)
            h = [w for w in h if not any("pi-{}-d".format(q_) in w for q_ in ("cuisse", "jambe", "pied"))]
            g_ = [float(w.get("volume_mm3", w.get("volume", 0)) or 0) for w in r["interferences"] if {w["a"][:16], w["b"][:16]} == {"sa-pied-berceau-", "sa-tourelle-gale"}]
            if max(g_ or [0]) > 3:
                h.append("galet dans le cone : {:.1f} mm3 ({:.1f} mm3)".format(max(g_), max(g_)))
        soft = [w for w in h if "cuisse" in w and "bourrelet" in w and float(w.split("(")[1].split()[0]) < 2000]      # bourrelet souple qui effleure la cuisse, moins de 2 cm3
        hard = [w for w in h if "mousse" not in w and w not in soft]
        val = {w["name"]: w["values"][0]["value"] for w in d.call("joint.list")["joints"] if w["values"]}
        for n, (lo, hi) in legal.items():
            x = max(val[n] - hi, lo - val[n])
            if x > .5 and x > over.get(n, (0, 0))[0]:
                over[n] = (round(x, 1), "pas {} {}".format(a, seq[a][0]))
        if MODE == "siege" and a % 9 in (0, 3):                            # la sangle dessinée suit la longueur calculée
            i_ = int(np.argmin(abs(R[0] - val["sa-cheville"])))
            for n in "ka":
                gap_ = abs(abs(val["sa-sangle-{}-longueur".format(n)]) - abs(float(strap_law(st, n)[i_] - strap_law(st, n)[i])))
                if gap_ > 2.5:
                    hard.append("sangle {} : {:.1f} mm d'ecart avec le calcul".format(n, gap_))
        off = ["{} {:.1f} au lieu de {:.1f}".format(n, val[n], keys[n][a][1]) for n in keys if abs(val[n] - keys[n][a][1]) > .2]
        if keys["sa-cheville"][a][1] > 41 and off and val["sa-cheville"] > 38:
            print("   siege arrete a la cheville {:.1f} deg (hanches vers {:.0f}) : genou arriere {:.0f} deg, maxi 140".format(val["sa-cheville"], float(np.interp(val["sa-cheville"], R[0], st.p["hip"])), val["pi-genou-d"]))
            off = []
        ck.true("{} : pas {} ({}{})".format(nom, a, seq[a][0], " {:+.0f}".format(val["sa-lacet"]) if MODE == "lacet" else ""), not hard and not off, "; ".join(hard + off)[:700] + (" ; effleure : " + "; ".join(soft) if soft else ""))
        if MODE == "lacet" and seq[a][1].get("sa-lacet") in (25.0, -25.0, 40.0, -40.0):
            L.shots(d, "lacet{}{:+.0f}".format("-bas" if PART in (1, 3) else "", seq[a][1]["sa-lacet"]), (("", [-100, 0, 100], -.7, .45, 3000), ("cone", [0, 0, -150], -.9, .35, 700)))
        if MODE == "siege" and a == 6 and not PART:
            L.shots(d, "selle", (("bas", [-250, 0, 200], -1.2, .2, 2400),))
    print("   jambes, depassement des amplitudes (deg) :", over or "aucun")
    d.call("edit.restore_checkpoint", checkpoint=cp)
    ck.true(nom + " : jambes dans leurs amplitudes a 5 deg pres", all(w[0] <= 5 for w in over.values()), str(over))
    for n, (lo, hi) in legal.items():
        d.call("joint.limits", joint=n, index=0, min=float(lo), max=float(hi))
    if MODE == "siege" and PART:                                          # réglage : toutes les inclinaisons, pied posé dessus
        d.call("joint.drive", joint="sa-lacet", value=0.0)
        d.call("joint.limits", joint="pi-appui-g", index=0, min=0.0, max=0.01)      # pied tenu sur son plateau
        for n in "gd":
            for u, v in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, 1), (1, -1), (-1, -1), (0, 0)):
                for w, x in (("pointe", u), ("cote", v), ("pointe", u), ("cote", v)):
                    d.call("joint.drive", joint="sa-reglage-{}-{}".format(w, n), value=float(x * (TILT if abs(u) + abs(v) < 2 else 3.5)))
                mine = [z for z in names if z.startswith(("sa-croix-" + n, "sa-vis-" + n))]      # seul ce côté bouge
                rest_ = [z for z in names if z not in mine]
                r = full(d, bodies=mine, against=rest_, skip_within="occurrence", limit=100)
                r["interferences"] += full(d, bodies=[z for z in rest_ if z.startswith("sa-plateau-" + n)] + (["pi-pied-g-os"] if n == "g" and "pi-pied-g-os" in names else []), against=rest_, skip_within="occurrence", limit=100)["interferences"]
                h = sorted({"{} / {} ({:.1f} mm3)".format(*sorted((z["a"], z["b"])), float(z.get("volume_mm3", z.get("volume", 0)) or 0)) for z in r["interferences"] if not M.allowed(z["a"], z["b"])})
                val = {z["name"]: z["values"][0]["value"] for z in d.call("joint.list")["joints"] if z["values"]}
                ck.true("reglage {} : pointe {:+.1f}, cote {:+.1f}, vis {:+.1f} et {:+.1f} mm".format(n, val["sa-reglage-pointe-" + n], val["sa-reglage-cote-" + n], val["sa-vis-{}0".format(n)], val["sa-vis-{}1".format(n)]), not h and abs(abs(val["sa-reglage-pointe-" + n]) - abs(u) * (TILT if abs(u) + abs(v) < 2 else 3.5)) < .3, "; ".join(h)[:500])
                if (n, u, v) == ("d", 1, 0):
                    L.shots(d, "selle", (("reglage", [100, -250, -260], -1.2, .12, 700),))
    if MODE == "siege" and not PART:
        L.shots(d, "selle", (("ensemble", [-100, 0, 600], -.95, .15, 5200), ("devant", [-250, 60, 500], -.6, .15, 2400), ("butees", [-150, 0, 560], -2.3, .25, 1000), ("semelle", [-650, 100, -300], 1.1, -.25, 1500), ("profil", [-250, 0, 500], -math.pi / 2, .03, 2600), ("pied", [0, 0, -170], -.75, .45, 1100)))
        man = [n for n in names if n.startswith("pi-")]
        d.call("browser.visibility", items=man, visible=False)
        L.shots(d, "selle", (("seule", [-330, 0, 620], -2.2, .3, 1300),))
        d.call("browser.visibility", items=man, visible=True)


e_ = np.array([math.cos(math.radians(REAR[2])), math.sin(math.radians(REAR[2]))])      # le pied se pose sur la nageoire : point le plus haut sous l'avant du pied
LIFT = 1.0 + max(fin_top(*(np.array(REAR[:2]) + u * e_ + v * np.array([-e_[1], e_[0]]))) for u in np.linspace(-15, 100, 9) for v in (-44, -25, 0, 25, 44))


def main(mode):
    global MODE, PART
    MODE, PART = mode.rstrip("0123"), int(mode[-1]) if mode[-1] in "0123" else 0
    mode = {"siege0": "siege"}.get(mode, mode)                            # siege0 : pas pairs, enregistre ; siege1 : pas impairs
    r3.lift = L.lift
    c.rider = g.rider
    M.YAW_MAX, M.ROLL_MAX, M.WING_ROLL, M.LIE = L.YAW, 0.0, 0.0, 0.0
    M.CONE, M.A_LAW, M.A_STEP = cone, 46.0, .25
    M.CHEEK = (5.0, 4.5)
    M.SLOT, M.BOARD_HALF, M.BEARING_Y = 122.0, 165.0, 145.0               # vraie planche de 330 mm (relevé de Gaspard)
    M.REAR_FREE = mode.startswith("siege") or PART > 1                                # pied arrière libre à la souris ; en lacet on le tient pour mesurer la jambe
    allowed_ = M.allowed
    M.allowed = lambda a, b: allowed_(a, b) or ("sa-sangle" in a and ("sa-sangle" in b or "-attache-" in b)) or ("sa-sangle" in b and "-attache-" in a)
    M.TAG, M.EXTRA, M.POLE, M.CHECK, M.POLE_PARTS, M.PEG = "st40", extra, joints, check, ("sa-barre", "sa-sangle-k1", "sa-sangle-k2", "sa-sangle-a1", "sa-sangle-a2") + tuple("sa-{}-{}".format(a_, n) for a_ in ("croix", "plateau", "vis") for n in (("g", "d") if a_ != "vis" else ("g0", "g1", "d0", "d1"))), "sa-plateau-g"
    M.OUT = os.path.join(k.OUT_DIR, "siege-selle-7.sc")
    a, t = math.radians(HEEL), math.radians(REAR[2])
    u = 130 * math.cos(a) - s.Z["ankle"] * math.sin(a)
    feet = {"l": PEG, "r": (REAR[0] - u * math.cos(t), REAR[1] - u * math.sin(t), REAR[2])}
    hm.HEEL["r"], hm.RISE["r"] = HEEL, 130 * math.sin(a) + s.Z["ankle"] * (math.cos(a) - 1) + LIFT
    hm.STANCE.update(feet)
    hm.RISE["l"] = RISE
    hm.TOE.update({z: math.radians(v[2]) for z, v in feet.items()})
    ck = dw.Checks()
    if mode == "siege":
        static(ck)
        ranges(ck, M.Study())
    M.build("croisiere", ck, shot=False, save=mode == "siege" and "--sans" not in sys.argv)
    print("st40_maquette {} : {} controles, {} ecart(s)".format(mode, ck.count, len(ck.failures)))
    return len(ck.failures)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
