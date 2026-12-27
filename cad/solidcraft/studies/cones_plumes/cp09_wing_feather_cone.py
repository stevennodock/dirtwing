# DirtWing / SolidCraft — ÉTUDE cp09 : cône en plumes ASYMÉTRIQUES, nervure côté axe, empilage OK.
# Usage : py -3.13 cad/solidcraft/studies/cones_plumes/cp09_wing_feather_cone.py
#
# Décisions de Steven (2026-12-24, échanges 9 à 15 de la session cônes) :
# - les plumes sont enchevêtrées comme celles d'une aile, nervure ASYMÉTRIQUE, côté large recouvert ;
# - convention (cp07) : plumes numérotées dans le sens horaire vu du petit diamètre ; Bi(n) = bord intérieur (large),
#   côté horaire ; Be(n) = bord extérieur (étroit) ; règle : Bi(n) SOUS Be(n+1) pour tout n ;
# - nervure PROTÉGÉE, côté axe ; la surface extérieure est donc en écailles ;
# - plume (étendard) en TÉFLON ; nervure en fibre de verre, ressort ARQUÉ relié au téflon aux deux bouts de son arc,
#   avec le marteau près du petit diamètre comme dans cp03.
# Ce modèle remplace cp03 (rachis au milieu de la tuile, conception déclarée erronée) ; cp03 reste pour mémoire.
#
# L'étude ouvre SA PROPRE instance SolidCraft sans fenêtre, sur un modèle VIDE, et n'enregistre que
# model/cp09_wing_feather_cone.sc et des captures model/cp09_*.png. Elle ne lit que la table de dw01.
# Repère : axe du cône = X ; X = 0 au grand diamètre (côté bras), X = wing_cone_len au petit diamètre.
# La plume n° 0 a sa nervure dans le plan XZ. Vue du petit diamètre (depuis +X), le sens horaire est celui des
# angles f DÉCROISSANTS : Bi est donc du côté f < 0, Be du côté f > 0, et la plume n+1 est à f = -pas.
#
# Une plume =
#   -skel   : nervure en fibre de verre d'une pièce : pied sur le moyeu, rayon-ressort en biais, marteau au petit
#             diamètre, rachis ARQUÉ qui ne touche l'étendard qu'à ses deux bouts, et BARBES de verre sous le côté
#             large (décision de Steven, échange 16) : une tous les 10 mm, corps cp-barb-k collés au flanc du rachis, hautes à leur
#             pied (elles descendent jusqu'au rachis, donc plus dans le creux de l'arc) et fines au bord Bi.
#             Pas de barbe côté étroit : sous Be(n+1) il y a Bi(n) ; l'appui y est direct, sol -> patte -> étendard
#             n+1 -> étendard n -> barbe n ;
#   -vane   : étendard en téflon, tuile vrillée, étroite côté Be, large côté Bi ;
#   -seat-1, -seat-2 : portées de liaison nervure / étendard, au marteau et au bout du rachis (fixation NON dessinée :
#             le téflon ne se colle pas, rivets ou sertissage à étudier) ;
#   -pad-1, -pad-2 : pattes de caoutchouc, deux bandes de roulement complètes séparées de 10 mm (échange 6).
# Volumes THÉORIQUES : moyeu à 24 pans et bague (repris de cp03). Cotes de la nervure : celles de cp01. HYPOTHÈSES partout.

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import dw_common as dw                               # noqa: E402
import cp01_constraint_chain as c1                   # noqa: E402
import cp03_feather_cone as c3                       # noqa: E402  (moyeu, bague et petites fonctions de géométrie)

sc = dw.sc
OUT = os.path.join(dw.MODEL_DIR, "cp09_wing_feather_cone.sc")
P = "cp-"
N = 24
A, R_SMALL, R_BIG, ALPHA, R_HUB = c1.A, c1.R_SMALL, c1.R_BIG, c1.ALPHA, c1.R_HUB
H_BLADE, B_BLADE, H_TIP = c3.H_BLADE, c3.B_BLADE, c3.H_TIP
FOOT, ROOT_DEPTH, FILLET = c3.FOOT, c3.ROOT_DEPTH, c3.FILLET
PITCH = 360.0 / N
NARROW, WIDE = 0.40, 0.82        # en pas : côté étroit (de la nervure à Be) et côté large (de la nervure à Bi)
T_VANE, REST_GAP = 1.0, 0.2      # mm — étendard en téflon ; jeu entre deux étendards au repos
SEAT_T, SEAT_PLAY, CLEAR = 1.0, 0.03, 0.4            # mm — portée de liaison ; jeux de dessin
SAG = 4.0                        # mm — flèche de l'arc du rachis (HYPOTHÈSE)
BARB_W, BARB_TIP, BARB_BITE, BARB_GRIP = 2.0, 2.0, -0.05, 4.0  # mm — épaisseur, hauteur au bord Bi, jeu de dessin au flanc du rachis (négatif = jeu), hauteur de prise sur le flanc
BARB_PLAY = 0.15                 # mm — jeu de dessin entre barbe et étendard
BARB_AT = tuple(4.0 + 10.0 * k for k in range(11))             # mm — abscisses des barbes (une tous les 10 mm)
SEAT_HALF = B_BLADE / 2 - 1.0                                  # mm — demi-largeur des portées (elles laissent le flanc du rachis aux barbes)
TIP_FLAT = 16.0                  # mm — longueur de la portée au bout du rachis
PAD_T, PAD_PLAY = c3.PAD_T, c3.PAD_PLAY
BAND_W, BAND_GAP = c3.BAND_W, c3.BAND_GAP
E_PTFE, E_GLASS = 500.0, c1.E_BLADE                  # MPa
RHO = {"skel": 1.9e-6, "barb": 1.9e-6, "vane": 2.2e-6, "seat": 1.4e-6, "pad": 1.2e-6, "hub": 2.7e-6, "ring": 2.7e-6}   # kg/mm3 (téflon 2,2)
F_BE, F_BI = NARROW * PITCH, -WIDE * PITCH           # deg — angles des deux bords
SLOPE = (T_VANE + REST_GAP) / PITCH                  # mm de rayon par degré : l'étendard descend de Be vers Bi
DROP_R = SLOPE * F_BE + T_VANE + SEAT_T + CLEAR      # mm — du cône d'enveloppe au dessus du rachis, à la nervure


def r_out(x, f):
    """Rayon de la face extérieure de l'étendard n° 0, à l'abscisse x et à l'angle f (deg)."""
    return c3.r_cone(x) - SLOPE * (F_BE - f)


def stacking_ok():
    """Règle de Steven : Bi(n) sous Be(n+1). La plume n+1 est la plume n tournée de -pas."""
    out = []
    for x in (0.0, A / 2, A):
        for f in (F_BI, F_BE - PITCH):               # aux deux bouts du recouvrement : à Bi(n) et à Be(n+1)
            upper_in = r_out(x, f + PITCH) - T_VANE  # face intérieure de l'étendard n+1 au même angle
            out.append(upper_in - r_out(x, f))       # jeu radial entre les deux étendards : positif = Bi(n) dessous
    return out


def section(x, lo, hi, in_off, out_off, steps):
    fs = [lo + (hi - lo) * k / steps for k in range(steps + 1)]
    pt = lambda f, off: [-(r_out(x, f) + off) * math.sin(math.radians(f)), (r_out(x, f) + off) * math.cos(math.radians(f))]
    return [pt(f, out_off) for f in fs] + [pt(f, in_off) for f in reversed(fs)]


def loft(d, name, x0, x1, span, in_off, out_off, steps=10):
    """Lissage de deux sections ; span(x) -> (lo, hi) en degrés. Renvoie le volume attendu."""
    secs = []
    for tag, x in (("a", x0), ("b", x1)):
        lo, hi = span(x)
        sec = section(x, lo, hi, in_off, out_off, steps)
        d.call("sketch.create", name="{}-sk{}".format(name, tag), plane={"origin": [x, 0, 0], "x_dir": [0, 1, 0], "y_dir": [0, 0, 1]})
        d.call("sketch.line", points=sec, closed=True)
        d.call("sketch.finish")
        secs.append(sec)
    d.call("solid.loft", sections=[{"sketch": name + "-ska"}, {"sketch": name + "-skb"}], name=name, body_name=name, operation="new")
    return c3.loft_volume(secs[0], secs[1], abs(x1 - x0))


def barb_section(x, d_root):
    """Section d'une barbe à l'abscisse x : sous l'étendard, du flanc du rachis (côté Bi, f < 0) au bord Bi."""
    # Leçon (2026-12-24) : à 0,03 mm de l'étendard, une barbe copiée par le motif (fonction « join ») a fusionné nervure et étendard.
    r_in = lambda f: r_out(x, f) - T_VANE - BARB_PLAY
    f0 = -math.degrees(math.asin((B_BLADE / 2 - BARB_BITE) / (r_in(0.0) - d_root)))      # face de pied radiale : le jeu se règle au BAS du pied, sinon il mord le flanc
    f1 = F_BI + 0.3
    fs = [f0 + (f1 - f0) * k / 6 for k in range(7)]
    depth = lambda f: d_root + (BARB_TIP - d_root) * (f - f0) / (f1 - f0)
    pt = lambda f, r: [-r * math.sin(math.radians(f)), r * math.cos(math.radians(f))]
    return [pt(f, r_in(f)) for f in fs] + [pt(f, r_in(f) - depth(f)) for f in reversed(fs)]


def barb_stiffness(x):
    """Raideur d'une barbe (N/mm) pour un appui au milieu du recouvrement : poutre de verre effilée, encastrée au rachis."""
    r = c3.r_cone(x)
    length = math.radians(WIDE * PITCH) * r - B_BLADE / 2                                # du flanc du rachis au bord Bi
    load_at = length - math.radians((NARROW + WIDE - 1) * PITCH) * r / 2
    d_root, n, flex = SEAT_T + CLEAR + SAG / 2 + BARB_GRIP, 200, 0.0
    for k in range(n):
        y = (k + 0.5) * load_at / n
        d = d_root + (BARB_TIP - d_root) * y / length
        flex += (load_at - y) ** 2 / (E_GLASS * BARB_W * d ** 3 / 12) * load_at / n
    return 1 / flex


def skeleton():
    """Contour de la nervure dans le plan méridien (x axial, r radial). Comme cp03, mais rachis ARQUÉ : il porte sur
    l'étendard au marteau (de 0 à s1) et au bout (les TIP_FLAT derniers millimètres), et s'en écarte de SAG entre les deux."""
    g, m = (-math.cos(ALPHA), math.sin(ALPHA)), (-math.sin(ALPHA), -math.cos(ALPHA))     # génératrice vers le grand diamètre ; normale vers l'axe
    drop = DROP_R * math.cos(ALPHA)
    s0 = (A + drop * m[0], R_SMALL + drop * m[1])
    slant = math.hypot(A, R_BIG - R_SMALL) - 1.0
    h_at = lambda s: H_BLADE + (H_TIP - H_BLADE) * s / slant
    flat_top = lambda s: (s0[0] + s * g[0], s0[1] + s * g[1])
    flat_bot = lambda s: (flat_top(s)[0] + h_at(s) * m[0], flat_top(s)[1] + h_at(s) * m[1])
    q0 = (0.0, R_HUB)
    k = (s0[0] + ROOT_DEPTH * m[0], s0[1] + ROOT_DEPTH * m[1])                           # nez du marteau
    u = c3.unit(q0, k)
    n = (-u[1], u[0])
    qi = (q0[0] + H_BLADE * n[0], q0[1] + H_BLADE * n[1])
    j = c3.cross2(qi, u, flat_bot(0), c3.unit(flat_bot(0), flat_bot(slant)))             # creux de l'épingle
    i = c3.cross2(qi, u, (0.0, R_HUB + H_BLADE), (1.0, 0.0))
    d1, d2 = c3.unit(j, flat_bot(slant)), c3.unit(j, i)
    half = math.acos(d1[0] * d2[0] + d1[1] * d2[1]) / 2
    dt, dc = FILLET / math.tan(half), FILLET / math.sin(half)
    bis = c3.unit((0, 0), (d1[0] + d2[0], d1[1] + d2[1]))
    c = (j[0] + dc * bis[0], j[1] + dc * bis[1])
    a1 = math.atan2(j[1] + dt * d1[1] - c[1], j[0] + dt * d1[0] - c[0])
    a2 = math.atan2(j[1] + dt * d2[1] - c[1], j[0] + dt * d2[0] - c[0])
    da = (a2 - a1 + math.pi) % (2 * math.pi) - math.pi
    arc = [(c[0] + FILLET * math.cos(a1 + da * t / 8), c[1] + FILLET * math.sin(a1 + da * t / 8)) for t in range(9)]
    s1 = math.hypot(j[0] - flat_bot(0)[0], j[1] - flat_bot(0)[1]) + dt + 2.0             # fin du marteau : l'arc commence après le congé
    s2 = slant - TIP_FLAT

    def sag(s):
        t = min(1.0, max(0.0, (s - s1) / (s2 - s1)))
        return SAG * 4 * t * (1 - t)

    top = lambda s: (flat_top(s)[0] + sag(s) * m[0], flat_top(s)[1] + sag(s) * m[1])
    bot = lambda s: (flat_bot(s)[0] + sag(s) * m[0], flat_bot(s)[1] + sag(s) * m[1])
    ss = [s1 + (s2 - s1) * t / 14 for t in range(15)]
    poly = [(-FOOT, R_HUB), q0, k, s0] + [top(s) for s in ss] + [top(slant), bot(slant)] + [bot(s) for s in reversed(ss)] + arc + [i, (-FOOT, R_HUB + H_BLADE)]
    return {"poly": poly, "top": top, "s1": s1, "s2": s2, "slant": slant, "sag": sag, "h_at": h_at, "beta": math.degrees(math.atan2(u[1], u[0]))}


def build_feather(d, sk):
    """La plume n° 0. Renvoie {corps: volume attendu}."""
    want = {}
    d.call("sketch.create", name=P + "skel-sk", plane={"origin": [0, 0, 0], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]})
    d.call("sketch.line", points=[list(p) for p in sk["poly"]], closed=True)
    d.call("sketch.finish")
    d.call("solid.extrude", sketch=P + "skel-sk", distance=B_BLADE, direction="symmetric", name=P + "skel", operation="new", body_name=P + "skel")
    want[P + "skel"] = c3.area(sk["poly"]) * B_BLADE
    for k, x0 in enumerate(BARB_AT, 1):
        s = (A - x0 - BARB_W / 2) / math.cos(ALPHA)
        d_root = SEAT_T + CLEAR + sk["sag"](s) + min(sk["h_at"](s), BARB_GRIP)          # le pied de la barbe prend le flanc du rachis
        secs = []
        for tag, x in (("a", x0), ("b", x0 + BARB_W)):
            sec = barb_section(x, d_root)
            d.call("sketch.create", name="{}barb-{}-sk{}".format(P, k, tag), plane={"origin": [x, 0, 0], "x_dir": [0, 1, 0], "y_dir": [0, 0, 1]})
            d.call("sketch.line", points=sec, closed=True)
            d.call("sketch.finish")
            secs.append(sec)
        # Leçon (2026-12-24) : des barbes en « join » sur la nervure passent sur la plume 0, mais le motif circulaire fusionne alors
        # une nervure copiée avec un étendard voisin (145 corps au lieu de 146). Barbes en corps séparés, à 0,05 mm du rachis.
        name = "{}barb-{}".format(P, k)
        d.call("solid.loft", sections=[{"sketch": name + "-ska"}, {"sketch": name + "-skb"}], name=name, body_name=name, operation="new")
        want[name] = c3.loft_volume(secs[0], secs[1], BARB_W)
    want[P + "vane"] = loft(d, P + "vane", A, 0.0, lambda x: (F_BI, F_BE), -T_VANE, 0.0, steps=24)
    rib = lambda x: (-math.degrees(SEAT_HALF / c3.r_cone(x)), math.degrees(SEAT_HALF / c3.r_cone(x)))            # largeur des portées, en angle
    ends = ((sk["top"](0.0)[0], sk["top"](sk["s1"])[0]), (sk["top"](sk["s2"])[0], max(0.0, sk["top"](sk["slant"])[0])))
    for k, (x0, x1) in enumerate(ends, 1):
        want["{}seat-{}".format(P, k)] = loft(d, "{}seat-{}".format(P, k), x0, x1, rib, -T_VANE - SEAT_T, -T_VANE - SEAT_PLAY, steps=4)
    exposed = lambda x: (F_BE - PITCH + PAD_PLAY, F_BE - PAD_PLAY)                       # partie découverte de l'étendard : exactement un pas
    for k, x0 in enumerate((A, A - BAND_W - BAND_GAP), 1):
        want["{}pad-{}".format(P, k)] = loft(d, "{}pad-{}".format(P, k), x0, x0 - BAND_W, exposed, SEAT_PLAY, PAD_T)
    return want


def kind(name):
    return next(k for k in ("skel", "barb", "vane", "seat", "pad", "hub", "ring") if P + k in name)


def main():
    c = dw.Checks()
    sk = skeleton()
    pitch_mm = math.radians(PITCH) * R_SMALL
    print("Plume : étroite de {:.1f} mm côté Be, large de {:.1f} mm côté Bi (au petit diamètre), recouvrement {:.1f} mm ; elle descend de {:.2f} mm de Be à Bi".format(
        NARROW * pitch_mm, WIDE * pitch_mm, (NARROW + WIDE - 1) * pitch_mm, SLOPE * (F_BE - F_BI)))
    print("Nervure : rayon incliné de {:.1f}° sur l'axe ; marteau en appui sur {:.0f} mm, arc de {:.0f} mm de corde et {:.0f} mm de flèche, portée de bout {:.0f} mm".format(
        sk["beta"], sk["s1"], sk["s2"] - sk["s1"], SAG, TIP_FLAT))
    gaps = stacking_ok()
    c.true("règle d'empilage : Bi(n) sous Be(n+1), pour tout n (symétrie de révolution)", min(gaps) > 0, "jeu radial {:.2f} à {:.2f} mm".format(min(gaps), max(gaps)))
    c.equal("jeu entre deux étendards au repos", min(gaps), REST_GAP, tol=1e-6)
    os.makedirs(dw.MODEL_DIR, exist_ok=True)
    with sc.headless(design=None, allow_paths=[dw.MODEL_DIR]) as d:
        want = build_feather(d, sk)
        one = dw.bodies(d)
        barbs = sum(v for name, v in want.items() if P + "barb" in name)
        for name, vol in want.items():
            c.equal("volume de {}".format(name), one[name]["volume_mm3"], vol, tol=2e-3)
        r = d.call("inspect.interference")
        hits = [(i["a"], i["b"], round(i["volume_mm3"], 2)) for i in r["interferences"] if i["volume_mm3"] > 0.5]
        c.true("une plume : nervure, étendard, portées et pattes ne se mordent pas", not hits, str(hits[:6]))
        colors = {"skel": ("#e8d9a0", 1), "barb": ("#c8a020", 1), "vane": ("#f2f2ee", 0.6), "seat": ("#d94f3f", 1), "pad": ("#202020", 1)}
        for key, (color, opacity) in colors.items():
            d.call("appearance.assign", bodies=[b for b in one if P + key in b], color=color, opacity=opacity)
        dw.screenshot(d, "cp09_plume_iso.png", view="iso")
        dw.screenshot(d, "cp09_plume_profil.png", view="front")
        dw.screenshot(d, "cp09_plume_face.png", view="right")
        feats = [P + "skel", P + "vane", P + "seat-1", P + "seat-2", P + "pad-1", P + "pad-2"] + ["{}barb-{}".format(P, k) for k in range(1, len(BARB_AT) + 1)]
        d.call("solid.pattern.circular", name=P + "feathers", features=feats, axis={"origin": [0, 0, 0], "dir": [1, 0, 0]}, count=str(N), angle="360")
        hub_want, _ = c3.build_hub(d)
        d.call("appearance.assign", bodies=[P + "hub", P + "ring"], color="#8a8f98", opacity=1)
        b = dw.bodies(d)
        for key, (color, opacity) in colors.items():             # les copies du motif ne gardent pas la couleur de l'original
            d.call("appearance.assign", bodies=[x for x in b if P + key in x], color=color, opacity=1 if key != "vane" else 0.8)
        for name, vol in hub_want.items():
            c.equal("volume de {}".format(name), b[name]["volume_mm3"], vol, tol=2e-3)
        c.equal("nombre de corps : {} plumes de {} pièces, moyeu, bague".format(N, len(feats)), len(b), N * len(feats) + 2)
        n_barbs = sum(1 for name in b if P + "barb" in name)
        c.equal("les {} plumes portent toutes leurs {} barbes".format(N, len(BARB_AT)), n_barbs, N * len(BARB_AT))
        lo = [min(dw.bbox(x)[k] for x in b.values()) for k in range(3)]
        hi = [max(dw.bbox(x)[k + 3] for x in b.values()) for k in range(3)]
        c.true("enveloppe : rien ne dépasse le grand diamètre", max(hi[1], hi[2], -lo[1], -lo[2]) <= R_BIG + 0.05,
               "rayon maxi {:.2f} pour {:.2f}".format(max(hi[1], hi[2], -lo[1], -lo[2]), R_BIG))
        c.equal("enveloppe : longueur axiale du cône", hi[0], A, tol=1e-3)
        room = c1.V["wing_cone_gap"] - c1.V["wing_arm_w"] / 2
        c.true("le moyeu dépasse côté bras sans toucher la branche", -lo[0] <= room, "dépasse de {:.0f} mm, {:.0f} mm libres jusqu'à la branche".format(-lo[0], room))
        # Relevé par symétrie (leçon de cp03) : la plume n° 0, le moyeu et la bague contre TOUS les corps.
        hits, partial = [], []
        for group in [feats[k:k + 6] for k in range(0, len(feats), 6)] + [[P + "hub", P + "ring"]]:
            r = d.call("inspect.interference", bodies=group, against="*")
            hits += [(i["a"], i["b"], round(i["volume_mm3"], 2)) for i in r["interferences"] if i["volume_mm3"] > 0.5]
            partial += [k for k in ("unchecked", "budget_exceeded", "truncated") if r.get(k)]
        hits.sort(key=lambda t: -t[2])
        c.true("cône complet : la plume 0, le moyeu et la bague ne mordent aucun des {} corps".format(len(b)), not hits and not partial,
               "{} paire(s) {} {}".format(len(hits), hits[:6], partial) if hits or partial else "")
        mass = {}
        for name, body in b.items():
            mass[kind(name)] = mass.get(kind(name), 0.0) + body["volume_mm3"] * RHO[kind(name)]
        dw.screenshot(d, "cp09_cone_iso.png", view="iso")
        dw.screenshot(d, "cp09_cone_face.png", view="right")
        dw.screenshot(d, "cp09_cone_profil.png", view="front")
        if not c.failures:
            d.call("file.save", path=OUT)
            print("Enregistré : " + OUT)
    label = {"skel": "nervures", "barb": "barbes", "vane": "étendards téflon", "seat": "portées", "pad": "pattes", "hub": "moyeu (théorique)", "ring": "bague (théorique)"}
    print("Masse du cône : " + " + ".join("{} {:.0f} g".format(label[k], mass[k] * 1000) for k in label if k in mass) + " = {:.0f} g".format(sum(mass.values()) * 1000))
    print("Une plume : nervure {:.1f} g, barbes {:.1f} g, étendard {:.1f} g, portées {:.1f} g, pattes {:.1f} g".format(*(mass[k] * 1000 / N for k in ("skel", "barb", "vane", "seat", "pad"))))
    # Raideur du recouvrement, par station de 10 mm : sans barbe (deux languettes de téflon), puis avec la barbe de verre.
    inertia = 10.0 * T_VANE ** 3 / 12
    l_be, l_bi = NARROW * pitch_mm, WIDE * pitch_mm
    k_ptfe = 1 / (l_be ** 3 / (3 * E_PTFE * inertia) + l_bi ** 3 / (3 * E_PTFE * inertia))
    k_ref = 3 * E_GLASS * (2.0 * 5.0 ** 3 / 12) / pitch_mm ** 3
    print("Recouvrement : {:.3f} N/mm sans barbe (téflon seul) ; avec la barbe de verre {:.0f} N/mm au petit diamètre, {:.0f} N/mm au grand ; la simulation cp05 / cp06 suppose {:.0f} N/mm".format(
        k_ptfe, barb_stiffness(A), barb_stiffness(0.0), k_ref))
    print("Barbes : {} par plume, {:.0f} mm3 par plume".format(len(BARB_AT), barbs))
    return c.summary("cp09_wing_feather_cone")


if __name__ == "__main__":
    sys.exit(main())
