# DirtWing — étude st68 : cale-pieds avant simplifiés (demande de Steven, 2026-12-27) et leur palonnier en joncs de verre.
# Usage : py -3.13 cad/solidcraft/studies/st68_cale_pied.py [calcul|siege|--sans]   -> model/theoric/cale-pied-avant.sc
# - plateau galbé (cuvette, voûte, talon et orteils relevés) sous un tapis de mousse ;
# - inclinaison réglée à l'arrêt par trois vis M8 bloquées par contre-écrous : ni rotule, ni molette, ni liaison ;
# - sangle large de planche à voile : sangle tissée dans une gaine de néoprène, ouverte vers l'arrière, le talon reste libre ;
# - palonnier évidé, technique du bras oscillant de la monoroue (dw_arm, dw_truss) : quatre joncs de verre par bras,
#   (fibre de verre pultrudée TEINTÉE EN NOIR, décision de Steven du 2026-12-27 : ni carbone, ni verre clair)
#   connecteurs plastiques à manchons en étoile, collés et ligaturés, diagonales sur les quatre faces, et une platine
#   d'aluminium évidée à chaque bout (demande de Steven : technologie des platines du bras oscillant) :
#   en haut deux demi-coquilles organiques (peau ajourée, nervure de pourtour, colonnes de vis), chacune avec sa
#   demi-languette ; au pied une pièce usinée, deux gaines de joncs et une semelle en branches nervurées.
#   Les joncs sont enfilés et collés dans des gaines fermées ;
# - serrage de la sangle par rabat velcro sur un passant, côté extérieur.
# « siege » : pose l'ensemble dans siege-selle-9 ouvert en mémoire et cherche les contacts ; rien n'est enregistré.
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..")]
import st40_maquette as B      # noqa: E402
import dw_arm                  # noqa: E402  (fonctions de dessin des connecteurs, lues sans être modifiées)

M, dw, s = B.M, B.dw, B.s
D, TILT = s.DECK, 5.0                             # pont ; orteils relevés (réglage validé)
TOP = D + B.RISE                                  # dessus du plateau, au centre
T_PL, T_EVA = 7.0, 4.0                            # coque du plateau en verre, tapis de mousse (mm) [H]
#        u : avant (+) / arrière depuis la cheville ; bord intérieur (côté mât), bord extérieur
EDGE = ((-94, -20, 20), (-86, -35, 34), (-65, -44, 42), (-20, -49, 46), (30, -51, 50), (80, -55, 54), (120, -56, 55), (158, -56, 52), (182, -46, 38), (196, -22, 15))
SCREWS = ((-42.0, 4.0), (46.0, -34.0), (46.0, 34.0))                       # vis de réglage, depuis le centre du plateau
U_STRAP, W_STRAP, T_WEB, T_NEO = 112.0, 58.0, 2.5, 5.0                    # sangle : place depuis la cheville, largeur, tissu, néoprène
ROD, ROD2, DIAG = 10.0, 12.0, 8.0                             # joncs de verre : membrures, diagonales et montants
A_ = {"wrap_t": 1.5}                              # ligature des connecteurs, comme sur le bras oscillant
HUB, GLUE = 6.0, 22.0                             # connecteur : du noeud au bout du jonc collé, longueur collée
HALF_W = 19.0                                     # demi-écart des deux panneaux
UPPER = np.array([(110.0, -96.0), (152.0, -164.5), (194.0, -233.0), (300.0, -233.0)])      # membrure haute : distance au mât, hauteur
LOWER = np.array([(82.0, -114.0), (124.0, -182.5), (166.0, -251.0), (300.0, -251.0)])      # membrure basse
TONGUE = (36.0, 18.0)                             # languette alu 7075 : la fenêtre du puits à galets ne laisse pas passer plus
CLAMP = 44.0                                      # longueur collée dans la platine du haut
LUG = {"lug_skin": 2.0, "lug_rib_h": 2.5, "lug_bulge": 2.0, "lug_boss": 3.5, "lug_fillet": 1.5, "lug_wall": 3.0, "lug_rib_w": 4.0, "lug_window_min": 4.0, "lug_window_max": 30.0, "screw_d": 4.0}      # réglages du bras oscillant (dw01)
LUG_T, GAINE = 51.0, 8.0                          # épaisseur des deux demi-coquilles ; rayon d'une gaine de jonc
FOOT_G, FOOT_Z = 8.5, 14.0                        # platine du pied : rayon des gaines, hauteur d'une branche nervurée
FOOT_R = (228.0, 302.0)                           # platine du pied : début et fin
SIG_ROD, TAU, SIG_PLA = 250.0, 10.0, 40.0         # MPa admis, choc compris : jonc, collage, plastique chargé [H]
FOOT = -6.0                                       # bas de la sangle, le long du bord du plateau
CENTER = 55.0                                     # centre du plateau devant la cheville
st_ = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))


def height(u, w, a, b):
    """Dessus de la coque (mm, au-dessus du fond) : cuvette, voûte côté mât, talon et orteils relevés."""
    q = np.where(w > 0, w / b, w / a)
    return 6 * q ** 4 + 8 * np.exp(-((u - 22) / 36.0) ** 2) * st_(.25, 1, np.where(w < 0, q, 0)) + 4 * float(st_(-68, -96, u)) + 4 * float(st_(128, 198, u))


class Side:
    """Repère d'un pied : u vers les orteils, w vers l'extérieur, h vers le haut, incliné du réglage."""

    def __init__(self, y):
        self.y, self.c = y, None
        c_, a, b = B.peg_frame(y)
        t = math.radians(TILT)
        self.c = np.array([*c_, TOP])
        self.a = np.array([a[0] * math.cos(t), a[1] * math.cos(t), math.sin(t)])
        self.b = np.array([b[0] * y, b[1] * y, 0.0])
        self.h = np.array([-a[0] * math.sin(t), -a[1] * math.sin(t), math.cos(t)])
        self.r = np.array([*(c_ / np.linalg.norm(c_)), 0.0])
        self.t = np.array([-self.r[1], self.r[0], 0.0])
        self.dist = float(np.linalg.norm(c_))

    def at(self, u, w, h=0.0):
        return self.c + (u - CENTER) * self.a + w * self.b + h * self.h

    def arm(self, r, z, t=0.0):
        return r * self.r + t * self.t + np.array([0, 0, z])


fl = lambda v: [float(x) for x in v]


def loft(d, name, sections):
    """Lisse entre sections fermées : chacune = (origine, axe x, axe y, courbe du dessus, courbe du dessous)."""
    secs = []
    for j, (o, x, y, up, low) in enumerate(sections):
        nm = "{}-s{}".format(name, j)
        d.call("sketch.create", plane={"origin": fl(o), "x_dir": fl(x), "y_dir": fl(y)}, name=nm)
        d.call("sketch.spline.fit_point", points=[fl(v) for v in up])
        d.call("sketch.line", points=[fl(up[-1]), fl(low[-1])])
        d.call("sketch.spline.fit_point", points=[fl(v) for v in low[::-1]])
        d.call("sketch.line", points=[fl(low[0]), fl(up[0])])
        d.call("sketch.finish")
        secs.append({"sketch": nm})
    d.call("solid.loft", sections=secs, operation="new", body_name=name, name=name + "-lisse")


def bar(d, name, a, b, dia, **kw):
    v = np.asarray(b, float) - np.asarray(a, float)
    lg = float(np.linalg.norm(v))
    op = {"operation": "new", "body_name": name} if not kw else {"operation": list(kw)[0], "targets": [list(kw.values())[0]]}
    d.call("solid.cylinder", base=fl(a), axis=fl(v / lg), diameter=float(dia), height=lg, name=name + "-cyl", **op)


def prism(d, name, o, x, y, loops, th, **kw):
    """Plaque(s) d'épaisseur th dans le plan (x, y), centrées sur o ; plusieurs contours séparés dans la même esquisse."""
    n = np.cross(x, y)
    d.call("sketch.create", plane={"origin": fl(np.asarray(o) - n * th / 2), "x_dir": fl(x), "y_dir": fl(y)}, name=name + "-esq")
    for pts in loops:
        d.call("sketch.line", points=[fl(v) for v in pts], closed=True)
    d.call("sketch.finish")
    op = {"operation": "new", "body_name": name} if not kw else {"operation": list(kw)[0], "targets": [list(kw.values())[0]]}
    d.call("solid.extrude", sketch=name + "-esq", distance=float(th), name=name + "-ext", **op)


def footrest(d, n, S_):
    """Plateau, tapis, sangle, vis."""
    q = np.linspace(-1, 1, 21)
    shell, mat = [], []
    for u, a, b in EDGE:
        w = np.where(q < 0, -q * a, q * b)
        z = height(u, w, a, b) - T_EVA
        shell.append((S_.at(u, 0), S_.b, S_.h, np.column_stack([w, z]), np.column_stack([w, z - T_PL])))
        if -90 < u < 190:
            v = np.where(q < 0, -q * (a + 7), q * (b - 7))
            z = height(u, v, a, b)
            mat.append((S_.at(u, 0), S_.b, S_.h, np.column_stack([v, z]), np.column_stack([v, z - T_EVA])))
    loft(d, "sa-cale-plateau-{}-coque".format(n), shell)
    loft(d, "sa-cale-plateau-{}-tapis".format(n), mat)
    # sangle : arche au-dessus du cou-de-pied, un peu plus haute et inclinée vers la cheville ; bouts vissés sur le bord du plateau
    k = np.linspace(-1, 1, 25)
    def arch(u, off, low=None):
        hw, hh = 61.0 + off, 102.0 + .16 * (U_STRAP - u) + off
        t = k * (np.pi / 2 if low is None else math.acos(((low - FOOT) / hh) ** (1 / .62)))
        return np.column_stack([hw * np.sign(np.sin(t)) * abs(np.sin(t)) ** .82, FOOT + hh * np.maximum(np.cos(t), 0) ** .62])
    us = np.linspace(U_STRAP - W_STRAP / 2, U_STRAP + W_STRAP / 2, 5)
    bell = lambda u: 1 - .55 * abs((u - U_STRAP) / W_STRAP * 2) ** 4         # gaine plus mince sur ses bords : pas d'arête sur le pied
    loft(d, "sa-cale-sangle-{}-tissu".format(n), [(S_.at(u, 0), S_.b, S_.h, arch(u, T_WEB), arch(u, 0)) for u in us[1:-1]])
    loft(d, "sa-cale-sangle-{}-dessus".format(n), [(S_.at(u, 0), S_.b, S_.h, arch(u, T_WEB + T_NEO * bell(u), 15), arch(u, T_WEB + .1, 15)) for u in us])
    loft(d, "sa-cale-sangle-{}-dessous".format(n), [(S_.at(u, 0), S_.b, S_.h, arch(u, -.1, 15), arch(u, -T_NEO * .7 * bell(u), 15)) for u in us])
    for m, sg in (("i", -1), ("e", 1)):                                    # équerre alu sous le plateau : la sangle est serrée contre son aile
        w = 61 + T_WEB + .3
        prism(d, "sa-cale-patte-{}{}".format(n, m), S_.at(U_STRAP, 0), S_.b, S_.h, [[(sg * p, q_) for p, q_ in ((42, -9.7), (w, -9.7), (w, 12), (w + 4, 12), (w + 4, -14.7), (42, -14.7))]], 40)
        for j, u in enumerate((-12, 12)):
            bar(d, "sa-cale-vis-sangle-{}{}{}".format(n, m, j), S_.at(U_STRAP + u, sg * 48, -14.7), S_.at(U_STRAP + u, sg * 48, -2.2), 5)
            bar(d, "sa-cale-vis-serrage-{}{}{}".format(n, m, j), S_.at(U_STRAP + u, sg * 59.5, 3), S_.at(U_STRAP + u, sg * (w + 6), 3), 5)
    # serrage : le brin extérieur passe dans un passant puis se rabat vers le haut sur la gaine, tenu par velcro
    def flap(off, lo, hi):
        hw, hh = 61.0 + off, 102.0 + off
        t0, t1 = (math.acos(((z_ - FOOT) / hh) ** (1 / .62)) for z_ in (lo, hi))
        th = np.linspace(t0, t1, 15)
        return np.column_stack([hw * np.sin(th) ** .82, FOOT + (hh + .16 * 0) * np.cos(th) ** .62])
    vs = np.linspace(U_STRAP - 20, U_STRAP + 20, 5)
    top_ = T_WEB + T_NEO + .8
    lift = lambda u: .16 * (U_STRAP - u)
    for nm_, a_, b_, lo, hi in (("velcro", top_, top_ + 1.8, 26, 84), ("rabat", top_ + 1.9, top_ + 4.2, 21, 90)):
        loft(d, "sa-cale-sangle-{}-{}".format(n, nm_), [(S_.at(u, 0), S_.b, S_.h, flap(b_ + lift(u), lo, hi), flap(a_ + lift(u), lo, hi)) for u in vs])
    bar(d, "sa-cale-passant-{}".format(n), S_.at(U_STRAP - 25, 72.5, 16), S_.at(U_STRAP + 25, 72.5, 16), 5)
    for j, u in enumerate((-23, 23)):
        bar(d, "sa-cale-passant-{}-cote{}".format(n, j), S_.at(U_STRAP + u, 72.5, 16), S_.at(U_STRAP + u, 69.5, 2), 4, join="sa-cale-passant-{}".format(n))
    bar(d, "sa-cale-passant-{}-axe".format(n), S_.at(U_STRAP - 25, 69.9, 1), S_.at(U_STRAP + 25, 69.9, 1), 4, join="sa-cale-passant-{}".format(n))
    # réglage fixe : trois vis M8, écrou et contre-écrou de part et d'autre de la semelle du palonnier
    for j, (u, w) in enumerate(SCREWS):
        u += CENTER
        a, b = [float(np.interp(u, [v[0] for v in EDGE], [v[i] for v in EDGE])) for i in (1, 2)]
        z = float(height(u, np.array(w), a, b)) - T_EVA
        head, foot = S_.at(u, w, z - .3), S_.at(u, w, z - 27.0)
        bar(d, "sa-cale-reglage-{}{}-vis".format(n, j), head, foot, 8)
        bar(d, "sa-cale-reglage-{}{}-tete".format(n, j), S_.at(u, w, z - 4.3), head, 16, join="sa-cale-reglage-{}{}-vis".format(n, j))
        bar(d, "sa-cale-reglage-{}{}-percage".format(n, j), S_.at(u, w, z - T_PL - 3), S_.at(u, w, z + 1), 8.4, cut="sa-cale-plateau-{}-coque".format(n))
        bar(d, "sa-cale-reglage-{}{}-fraisage".format(n, j), S_.at(u, w, z - 4.5), S_.at(u, w, z + 4), 16.6, cut="sa-cale-plateau-{}-coque".format(n))
        if j:                                                              # à l'arrière : rondelle bombée, posée par beams
            bar(d, "sa-cale-reglage-{}{}-ecrou".format(n, j), S_.at(u, w, z - T_PL - 5.2), S_.at(u, w, z - T_PL - .7), 15)


def frame():
    """Repère du tronçon oblique : point de départ, direction, normale vers le haut (plan distance, hauteur)."""
    x = (UPPER[2] - UPPER[0]) / np.linalg.norm(UPPER[2] - UPPER[0])
    return x, np.array([-x[1], x[0]])


def rods():
    """Noeuds et barres du treillis : nom -> (r, z, t) ; barres (a, b, diamètre)."""
    x, _ = frame()
    P = {}
    for s_, w in (("a", -HALF_W), ("b", HALF_W)):
        for k in (1, 2):
            P["U{}{}".format(k, s_)] = (*UPPER[k], w)
            P["L{}{}".format(k, s_)] = (*LOWER[k], w)
    bars = [("U1a", "L1a"), ("U1b", "L1b"), ("U2a", "L2a"), ("U2b", "L2b"), ("U1a", "U1b"), ("L1a", "L1b"), ("U2a", "U2b"), ("L2a", "L2b"),
            ("L1a", "U2a"), ("L1b", "U2b"), ("U1a", "U2b"), ("L1b", "L2a")]
    return P, bars


def beams(d, n, S_):
    """Palonnier : joncs, connecteurs, platine du haut avec sa languette, platine du pied."""
    P, bars = rods()
    nm = "sa-cale-palonnier-{}".format(n)
    W = lambda p: S_.arm(p[0], p[1], p[2])
    # membrures : un jonc droit par tronçon, collé dans le connecteur du coude ; il traverse le connecteur du milieu
    x, nv = frame()
    ends = {}
    for c_, line in (("U", UPPER), ("L", LOWER)):
        for s_, w in (("a", -HALF_W), ("b", HALF_W)):
            u1 = (line[2] - line[0]) / np.linalg.norm(line[2] - line[0])
            p0, p1 = line[0], line[2] - HUB * u1
            bar(d, "{}-jonc-{}1{}".format(nm, c_.lower(), s_), S_.arm(*p0, w), S_.arm(*p1, w), ROD)
            bar(d, "{}-jonc-{}2{}".format(nm, c_.lower(), s_), S_.arm(line[2][0] + HUB, line[2][1], w), S_.arm(*line[3], w), ROD2)
            ends["{}2{}".format(c_, s_)] = [(-u1, ROD), (np.array([1.0, 0.0]), ROD2)]
            ends["{}1{}".format(c_, s_)] = [(-u1, ROD), (u1, ROD)]
    for k, (a, b) in enumerate(bars):
        pa, pb = W(P[a]), W(P[b])
        v = (pb - pa) / np.linalg.norm(pb - pa)
        bar(d, "{}-jonc-t{}".format(nm, k), pa + (HUB + 1) * v, pb - (HUB + 1) * v, DIAG)
    # connecteurs : moyeu, un manchon en étoile par jonc
    for name, p in P.items():
        body, c0 = "{}-connecteur-{}".format(nm, name.lower()), W(p)
        d.call("solid.sphere", name=body + "-moyeu", body_name=body, center=fl(c0), diameter=17.0, operation="new")
        arms_ = [(v[0] * S_.r + np.array([0, 0, v[1]]), dia, 200.0) for v, dia in ends[name]]
        for a, b in bars:
            if name in (a, b):
                v = W(P[b if name == a else a]) - c0
                arms_.append((v / np.linalg.norm(v), DIAG, float(np.linalg.norm(v))))
        for k, (v, dia, lg) in enumerate(arms_):
            reach = min(HUB + (GLUE if name[1] == "2" or dia < ROD else 12.0), .45 * lg)
            dw_arm._sleeve(d, A_, "", body, body, k, fl(c0), fl(v), dia, .72 * reach, .28 * reach)
    top_lug(d, n, S_, nm)
    foot_lug(d, n, S_, nm)


class Frame:
    """Repère demandé par les fonctions de platine de dw_arm : s = distance au mât, h = hauteur, y = travers du bras."""

    def __init__(self, S_):
        self.S_, self.a, self.r_ring = S_, LUG, LUG["screw_d"] / 2 + 3.5

    def world(self, r, z, t_):
        return fl(self.S_.arm(r, z, t_))

    def plane(self, t_):
        return {"origin": self.world(0, 0, t_), "x_dir": fl(self.S_.r), "y_dir": [0, 0, 1]}


def bores(d, S_, nm, line, p0, p1, dia, targets, tag):
    """Gaines des joncs, fermées : le jonc s'enfile et se colle sur tout son tour."""
    for s_, w in (("a", -HALF_W), ("b", HALF_W)):
        v = p1 - p0
        d.call("solid.cylinder", base=fl(S_.arm(*p0, w)), axis=fl(S_.arm(*v)), diameter=dia + .2, height=float(np.linalg.norm(v)), operation="cut", targets=targets(s_), name="{}-gaine-{}{}".format(nm, tag, s_))


def top_lug(d, n, S_, nm):
    """Platine du haut : deux demi-coquilles organiques vissées, chacune porte ses deux joncs et sa demi-languette."""
    x, nv = frame()
    u0, l0 = UPPER[0], LOWER[0]
    s1 = CLAMP + float((u0 - l0) @ x)
    end = lambda p, s_: p + s_ * x
    mid = lambda s_: (end(u0, s_) + end(l0, s_ + float((u0 - l0) @ x))) / 2
    fr = Frame(S_)
    gu, gl = (*(end(u0, 3)), *(end(u0, CLAMP - 6)), GAINE), (*(end(l0, 3)), *(end(l0, s1 - 6)), GAINE)
    prims = [gu, gl, (104.0, -99.0, 104.0, -99.0, 9.0), (*end(u0, CLAMP - 6), *end(l0, s1 - 6), 5.0), (*end(u0, 8), *end(l0, 12), 6.0)]
    screws = [(97.0, -99.0), tuple(mid(14.0)), tuple(mid(33.0))]
    prims += [(*p, *p, fr.r_ring + 1.5) for p in screws[1:]]
    f = dw_arm.blob(prims)
    levels = [dw_arm.contours(f, prims, lv) for lv in (0.0, -LUG["lug_wall"], -LUG["lug_fillet"] - .8)]
    keep = [(p[0], p[1], fr.r_ring) for p in screws]
    windows = dw_arm.pack_windows(LUG, f, prims, keep, [(*gu[:4], ROD / 2), (*gl[:4], ROD / 2), (85.0, -99.0, 108.0, -99.0, 9.0)])
    spec = {"name": "haut", "y": 0.0, "t": LUG_T, "bores": [], "screws": screws}
    for k, o in (("1", -1), ("2", 1)):
        body = nm + "-platine-demi" + k
        dw_arm._organic_half(d, fr, nm + "-platine-", "demi" + k, spec, o, levels, windows)
        for g, cap in (("u", gu), ("l", gl)):                              # gaine pleine autour du jonc, percée ensuite
            dw_arm._spline_plate(d, fr, nm + "-platine-", "demi{}-gaine{}".format(k, g), "demi" + k, o * 18.4, 12.6, loops=dw_arm.contours(dw_arm.blob([cap]), [cap], 0.0)[:1])
        prism(d, "{}-languette{}".format(nm, k), S_.t * o * TONGUE[0] / 4, S_.r, np.array([0, 0, 1.0]), [[(27, -108), (112, -108), (106, -90), (27, -90)]], TONGUE[0] / 2, join=body)
        bar(d, "{}-languette{}-trou".format(nm, k), S_.arm(97, -99, 0), S_.arm(97, -99, o * 40), LUG["screw_d"] + .3, cut=body)
    for g, p, lg in (("u", u0, CLAMP), ("l", l0, s1)):
        bores(d, S_, nm, None, end(p, -14 if g == "l" else -9), end(p, lg + 20), ROD, lambda s_: [nm + "-platine-demi" + ("1" if s_ == "a" else "2")], "h" + g)
    for j, p in enumerate(screws):
        bar(d, "sa-cale-vis-platine-{}{}".format(n, j), S_.arm(*p, -LUG_T / 2 - 1), S_.arm(*p, LUG_T / 2 + 1), 4)


def foot_points(S_):
    """Vis de réglage dans le repère du bras : (distance au mât, travers)."""
    out = []
    for u, w in SCREWS:
        v = np.array([S_.c[0], S_.c[1], 0]) + u * math.cos(math.radians(TILT)) * np.array([S_.a[0], S_.a[1], 0]) / math.hypot(*S_.a[:2]) + w * S_.b
        out.append((float(v @ S_.r), float(v @ S_.t)))
    return out


def foot_arms(S_):
    """Branches de la semelle, de chaque vis à la gaine de jonc la plus proche : (r, t) de la vis, (r, t) sur la gaine."""
    f0, f1 = FOOT_R
    out = []
    for r, t_ in foot_points(S_):
        out.append(((r, t_), (min(max(r, f0 + 8), f1 - 6), math.copysign(HALF_W, t_))))
    return out


def foot_lug(d, n, S_, nm):
    """Platine du pied, une pièce : deux gaines hautes pour les joncs, traverses, semelle en branches nervurées."""
    zu, zl = UPPER[2][1], LOWER[2][1]
    f0, f1 = FOOT_R
    body, fr = nm + "-platine-pied", Frame(S_)
    ez = np.array([0, 0, 1.0])
    cap = [(f0 + FOOT_G, z_, f1 - FOOT_G, z_, FOOT_G) for z_ in (zu, zl)]
    loop = dw_arm.contours(dw_arm.blob(cap), cap, 0.0)[:1]
    for j, t_ in enumerate((-HALF_W, HALF_W)):
        dw_arm._spline_plate(d, fr, "", "{}-joue{}".format(body, j), body, t_, 2 * FOOT_G, loops=loop, op="join" if j else "new")
        if not j:                                                          # semelle et traverses relient les deux gaines
            arms_ = foot_arms(S_)
            flat = [(f0 + 7, w, f1 - 7, w, FOOT_G) for w in (-HALF_W, HALF_W)] + [(f0 + 7, -HALF_W, f0 + 7, HALF_W, 5.0), (f1 - 6, -HALF_W, f1 - 6, HALF_W, 5.0)]
            flat += [(*p, *q, 8.0) for p, q in arms_] + [(*p, *p, 10.5) for p, _ in arms_] + [(*arms_[1][0], *arms_[2][0], 5.0)]
            lay = lambda pr: dw_arm.contours(dw_arm.blob(pr), pr, 0.0)

            def layer(tag, z0, z1, loops):
                d.call("sketch.create", plane={"origin": [0, 0, float(z0)], "x_dir": fl(S_.r), "y_dir": fl(S_.t)}, name=body + tag + "-esq")
                for pts in loops:
                    d.call("sketch.spline.fit_point", points=[fl(v) for v in pts], periodic=True)
                d.call("sketch.finish")
                d.call("solid.extrude", sketch=body + tag + "-esq", distance=float(z1 - z0), operation="join", targets=[body], name=body + tag)
            up = 1 if float(np.cross(S_.r, S_.t)[2]) > 0 else -1
            assert up == 1
            layer("-semelle", zu + 2, zu + 8, lay(flat))
            rib = []
            for p, q in arms_[1:]:                                         # nervure sous chaque branche avant, arrêtée devant l'écrou
                v = (np.array(q) - p) / np.linalg.norm(np.array(q) - p)
                rib.append((*(np.array(p) + 15 * v), *q, 5.5))
            for j2, pr in enumerate(rib):
                layer("-nervure{}".format(j2), zu + 8 - FOOT_Z, zu + 3, lay([pr]))
            for j2, r_ in enumerate((f0 + 7, f1 - 6)):
                pr = (r_, -HALF_W, r_, HALF_W, 4.5)
                layer("-traverse{}".format(j2), zl, zu + 3, lay([pr]))
    z = zu + 2.0
    c2 = np.array([S_.c[0], S_.c[1], z + 3.0])
    ua = np.array([S_.a[0], S_.a[1], 0]) / math.hypot(*S_.a[:2])
    for j, (u, w) in enumerate(SCREWS):
        q = S_.at(u + CENTER, w)
        q = q + (c2[2] - q[2]) / S_.h[2] * S_.h                            # la vis est inclinée comme le plateau : trou centré sur son axe
        d.call("solid.cylinder", base=fl(q - [0, 0, 6]), axis=[0, 0, 1], diameter=10.2, height=12, operation="cut", targets=[body], name="{}-trou{}".format(body, j))
        if j == 0:                                                         # appui arrière : rondelle bombée au-dessus, logement d'écrou au-dessous
            low = float(S_.at(u + CENTER, w, float(height(u + CENTER, np.array(w), 49.0, 46.0)) - T_EVA - T_PL)[2]) - 1.2
            bar(d, "sa-cale-reglage-{}0-rondelle".format(n), q + [0, 0, 3.1], [q[0], q[1], low], 15)
        d.call("solid.cylinder", base=fl(q - [0, 0, 30]), axis=[0, 0, 1], diameter=16.0, height=26.9, operation="cut", targets=[body], name="{}-logement{}".format(body, j))
        for g, z_ in (("a", 3.2), ("b", -7.4))[j == 0:]:
            bar(d, "sa-cale-reglage-{}{}-contre{}".format(n, j, g), q + [0, 0, z_], q + [0, 0, z_ + 4.2], 15)
    prism(d, body + "-pente", S_.at(CENTER, 0, -T_EVA - T_PL + 4.2), S_.a, S_.b, [[(-110, -70), (110, -70), (110, 70), (-110, 70)]], 10, cut=body)      # dessus à la pente du plateau
    for g, line in (("u", UPPER), ("l", LOWER)):
        bores(d, S_, nm, None, np.array([f0 - 9, line[3][1]]), np.array([f1 + 9, line[3][1]]), ROD2, lambda s_: [body], "p" + g)


def strength(ck, S_):
    """Barres du treillis. Cas 1 : tout le pilote sur un pied, choc x2, au centre du plateau ; cas 2 : tout son poids, sans choc, 80 mm hors du centre (torsion)."""
    F = s.MASS * 9.81
    A, Ad = math.pi * ROD ** 2 / 4, math.pi * DIAG ** 2 / 4
    x, nv = frame()
    deep = float((UPPER[1] - LOWER[1]) @ nv)
    chord = {}
    for nom, r, dep in (("sortie de la platine du haut", UPPER[0][0], deep), ("coude", LOWER[2][0], abs(UPPER[2][1] - LOWER[2][1])), ("entree de la platine du pied", FOOT_R[0], abs(UPPER[2][1] - LOWER[2][1]))):
        chord[nom] = 2 * F * (S_.dist - r) / dep / 2
    q = {k: F * 80 / (2 * 2 * HALF_W * dep) for k, dep in (("oblique", deep), ("pied", 18.0))}
    P, bars = rods()
    pos = {k: np.array(v) for k, v in P.items()}
    side = pos["U2a"] - pos["L1a"]
    lean = abs(float(np.array([side[0], side[1]]) @ nv)) / float(np.linalg.norm(side))
    shear1, shear2 = 2 * F * abs(x[0]) / 2, F * abs(x[0]) / 2 + q["oblique"] * deep
    dg = max(shear1, shear2) / lean
    top = pos["U2b"] - pos["U1a"]
    dt = q["oblique"] * 2 * HALF_W / (2 * HALF_W / float(np.linalg.norm(top)))
    kink = 2 * chord["coude"] * math.sin(math.acos(x[0]) / 2)               # poussée du coude, prise par le montant
    ck.true("membrures", max(chord.values()) / A < SIG_ROD, "{:.0f} MPa au plus, admis {:.0f} ; ".format(max(chord.values()) / A, SIG_ROD) + ", ".join("{} {:.1f} kN".format(k, v / 1000) for k, v in chord.items()))
    ck.true("diagonales et montants", max(dg, dt, kink) / Ad < SIG_ROD, "{:.0f} MPa au plus : diagonale {:.1f} kN, dessus {:.1f}, montant du coude {:.1f}".format(max(dg, dt, kink) / Ad, dg / 1000, dt / 1000, kink / 1000))
    g = {"membrure au coude": chord["coude"] / (math.pi * ROD * GLUE), "membrure dans la platine du haut": max(chord.values()) / (math.pi * ROD * CLAMP), "diagonale": max(dg, dt) / (math.pi * DIAG * min(GLUE, .45 * float(np.linalg.norm(side)) - HUB))}
    ck.true("collages", max(g.values()) < TAU, ", ".join("{} {:.1f}".format(*w) for w in g.items()) + " MPa, admis {:.0f}".format(TAU))
    ck.true("moyeu plastique du coude", chord["coude"] / (math.pi * 17 ** 2 / 4) < SIG_PLA, "{:.0f} MPa, admis {:.0f}".format(chord["coude"] / (math.pi * 17 ** 2 / 4), SIG_PLA))
    room = 80.0                                                             # entre la platine et le coude, le tronçon du pied n'a pas de diagonale : flexion locale des joncs
    bay = FOOT_R[0] - (UPPER[2][0] + LOWER[2][0]) / 2                        # moyenne des deux nappes
    A2 = math.pi * ROD2 ** 2 / 4
    loc = max(2 * F, F + 2 * F * room / (2 * HALF_W)) / 4 * bay / 2 / (math.pi * ROD2 ** 3 / 32)
    ck.true("joncs entre coude et pied, flexion locale comprise", loc + chord["coude"] / A2 < SIG_ROD, "{:.0f} MPa sur {:.0f} mm libres, admis {:.0f}".format(loc + chord["coude"] / A2, bay, SIG_ROD))
    arm_ = max(float(np.linalg.norm(np.array(p) - q)) - FOOT_G for p, q in foot_arms(S_)[1:])
    sb = 2 * F / 2 * arm_ / (11.0 * FOOT_Z ** 2 / 6)
    near = 2 * F / 2 * 17.0 / ((21.0 - 10.2) * 6.0 ** 2 / 6)
    ck.true("branches de la platine du pied (7075)", max(sb, near) < 330, "{:.0f} MPa sur {:.0f} mm avec la nervure, {:.0f} MPa au droit du trou, admis 330".format(sb, arm_, near))
    root = 2 * F * (S_.dist - 27) / (TONGUE[0] * TONGUE[1] ** 2 / 6)
    ck.true("languette alu 7075", root < 330, "{:.0f} MPa, admis 330".format(root))


def clash(d, n, vs):
    """Contacts d'une pièce ; un contrôle trop long est coupé en deux jusqu'à être complet."""
    try:
        return B.full(d, bodies=[n], against=vs, limit=400)["interferences"]
    except RuntimeError:
        if len(vs) == 1:
            raise
        k = len(vs) // 2
        return clash(d, n, vs[:k]) + clash(d, n, vs[k:])


def paint(d):
    names = list(dw.bodies(d))
    for n, key, col in (("sa-cale-coque", ("-coque",), "#D9822B"), ("sa-cale-tapis", ("-tapis",), "#3A4048"), ("sa-cale-neo", ("-dessus", "-dessous"), "#22262C"), ("sa-cale-tissu", ("-tissu", "-rabat", ), "#C8202A"), ("sa-cale-vis", ("sa-cale-reglage", "sa-cale-vis", "sa-cale-patte", "sa-cale-passant"), "#C9CED3"),
                        ("sa-cale-jonc", ("-jonc",), "#15171A"), ("sa-cale-connecteur", ("-connecteur",), "#F2C230"), ("sa-cale-platine", ("-platine", "-pied", "-semelle"), "#AEB6BE")):
        got = [w for w in names if w.startswith("sa-cale-") and any(k in w for k in key)]
        names = [w for w in names if w not in got]
        if got:
            d.call("appearance.assign", bodies=got, color=col, name=n)


VIEWS = (("dessus", [60, 0, -210], -.9, .55, 1150), ("dessous", [60, 0, -210], -.9, -.45, 1150), ("pied", [110, 270, -190], -.35, .35, 520), ("cote", [100, 270, -190], -1.35, .08, 520), ("bras", [70, 150, -190], .75, .25, 520))


def main(args):
    ck = dw.Checks()
    sides = {"g": Side(1), "d": Side(-1)}
    strength(ck, sides["g"])
    if "calcul" in args:
        return len(ck.failures)
    M.TAG = "st68"
    seat = "siege" in args
    left_ = next((a[7:] for a in args if a.startswith("gauche=")), None)       # fichier de travail : le côté gauche seul, construit une fois
    with dw.sc.headless(design=None, allow_paths=[M.k.OUT_DIR] + ([os.path.dirname(left_)] if left_ else [])) as d:
        ready = bool(left_) and os.path.exists(left_)
        if ready and not seat:
            d.call("doc.open", path=left_)
        if seat:
            d.call("doc.open", path=os.path.join(M.k.OUT_DIR, "siege-selle-9.sc").replace("\\", "/"))
        old = list(dw.bodies(d)) if seat else []
        if seat and ready:                                                 # le siège reçoit le côté gauche déjà construit
            d.call("component.insert_design", path=left_, translate=[0, 0, 0])
        for n in () if ready else ("g",) if seat or left_ else ("g", "d"):
            footrest(d, n, sides[n])
            beams(d, n, sides[n])
        if left_ and not ready:
            d.call("file.save", path=left_)
        names = dw.bodies(d)
        mine = [n for n in names if "sa-cale-" in n and n not in old]
        if seat:
            gone = ("sa-plateau", "sa-croix", "sa-vis", "sa-tourelle-socle", "sa-tourelle-col")
            rest = [n for n in old if not n.startswith(gone + ("pi-crochet", "sa-aile", "sa-pont-nageoire"))]
            r = B.full(d, bodies=mine, against=rest, limit=300)
            hit = sorted({"{} / {} ({:.0f})".format(w["a"], w["b"], float(w.get("volume_mm3", w.get("volume", 0)) or 0)) for w in r["interferences"]})
            print("contacts avec le siege :", hit or "aucun")
            return 0
        if not any(n.startswith("sa-repere") for n in names):
          # contexte : fût, cône et pieds du pilote, à titre de repère
          for nm, z0, z1, dia in (("sa-repere-socle", D, D + 9, 104), ("sa-repere-fut", D + 9, -160, 49), ("sa-repere-assiette", -160, -150, 134), ("sa-repere-platine", -122, -108, 60)):
              bar(d, nm, (0, 0, z0), (0, 0, z1), dia)
        low = min(names[n]["bbox"]["min"][2] for n in mine) - D
        ck.true("pieces tournantes au-dessus du bossage du pont", low > 14.5, "{:.1f} mm au-dessus du pont, bossage 13".format(low))
        part = [a for a in args if a.startswith("croise")]
        if not part:
          paint(d)
          d.call("browser.visibility", items=[n for n in dw.features(d, "sa-cale-") if n.endswith("-esq") or (n.split("-s")[-1].isdigit() and "connecteur" not in n)], visible=False)
          B.L.shots(d, "cale", VIEWS)
        left = [n for n in mine if "-g" in n]
        top = [n for n in left if "palonnier" not in n]                    # joncs et bandes du palonnier se recouvrent exprès : collés
        pick = lambda *k_: [n for n in left if any(w in n for w in k_)]
        r, late = {"interferences": []}, []
        sets = ((pick("-coque", "-tapis"), pick("sa-cale-sangle", "sa-cale-patte", "palonnier", "reglage")), (pick("sa-cale-sangle", "sa-cale-patte", "sa-cale-vis", "sa-cale-passant"), pick("palonnier", "reglage")), (pick("sa-cale-patte", "sa-cale-passant"), pick("sa-cale-sangle", "sa-cale-plateau")), (pick("-rabat", "-velcro"), pick("-dessus", "-tissu")), (pick("reglage"), pick("palonnier")), (pick("-platine", "-pied", "-semelle"), pick("palonnier")), (pick("sa-cale-vis-p"), pick("-jonc", "-connecteur")))
        jobs = [(n, vs) for who, vs in sets for n in who] if part else []
        for n, vs in jobs[int(part[0][-1])::6] if part else []:
            t0 = time.time()
            r["interferences"] += clash(d, n, vs)
            late.append((round(time.time() - t0, 1), n))
        print("   controles les plus longs (s) :", sorted(late)[-4:])
        okay = (("-jonc", "-connecteur"), ("-connecteur", "-connecteur"), ("sa-cale-vis-", "sa-cale-patte"), ("sa-cale-vis-sangle", "-coque"), ("sa-cale-vis-serrage", "-tissu"), ("sa-cale-vis-p", "-platine"), ("sa-cale-vis-p", "-pied"), ("sa-cale-vis-p", "-semelle"), ("-contre", "-vis"), ("-ecrou", "-vis"), ("-rondelle", "-vis"), ("-tapis", "-coque"), ("-tapis", "-vis"))
        fits = lambda a, b: any((p in a and q in b) or (p in b and q in a) for p, q in okay)
        hit = sorted({"{} / {} ({:.0f})".format(w["a"], w["b"], float(w.get("volume_mm3", w.get("volume", 0)) or 0)) for w in r["interferences"] if not fits(w["a"], w["b"])})
        if part:
            ck.true("cale-pied gauche : rien ne se croise hors collages et vissages", not hit, "; ".join(hit)[:900])
            return len(ck.failures)
        rho = lambda n: 1.0 if "velcro" in n or "rabat" in n else 2.8 if any(w in n for w in ("patte", "platine", "palonnier-g-pied", "semelle", "palonnier-d-pied")) and "sa-cale-vis" not in n else 1.1 if "connecteur" in n else 7.9 if "reglage" in n or "sa-cale-vis" in n else .15 if "tapis" in n else .25 if "-dessus" in n or "-dessous" in n else 1.0 if "tissu" in n else 1.95
        kg = lambda *k_: sum(names[n]["volume_mm3"] * rho(n) for n in mine if "-g" in n and any(w in n for w in k_)) / 1e6
        buried = kg("connecteur") * .35                                    # joncs comptés deux fois dans les connecteurs [H]
        old = 1.80                                                         # calle d'avant, de ce côté : 602 cm3 d'alu et ses vis
        ck.true("masse par cote, plus legere que l'ancienne", kg("sa-cale-") - buried < old, "{:.2f} kg contre {:.2f} : plateau {:.2f}, sangle {:.2f}, vis {:.2f}, palonnier {:.2f}".format(kg("sa-cale-") - buried, old, kg("sa-cale-plateau"), kg("sa-cale-sangle", "sa-cale-patte", "sa-cale-vis", "sa-cale-passant"), kg("reglage"), kg("palonnier") - buried))
        if "--sans" not in args and not left_:
            out = os.path.join(M.k.OUT_DIR, "cale-pied-avant.sc")
            d.call("file.save", path=out)
            print("modele : " + out)
    return len(ck.failures)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
