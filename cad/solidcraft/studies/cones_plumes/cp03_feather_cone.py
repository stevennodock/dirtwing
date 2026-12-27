# DirtWing / SolidCraft — ÉTUDE cp03 : cône en plumes, voie B (squelette moulé + peau agrafée).
# Usage : py -3.13 cad/solidcraft/studies/cones_plumes/cp03_feather_cone.py
#
# Décision de Steven (2026-12-24, échange 5 de la session cônes) : tenter la voie B, la modéliser sous
# SolidCraft sans altérer les autres modèles, en restant dans l'étude.
# L'étude ouvre SA PROPRE instance SolidCraft sans fenêtre, sur un modèle VIDE (elle ne passe pas par
# dw.open_model, qui se brancherait sur le brouillon d'une autre session), et n'enregistre que
# model/cp03_feather_cone.sc et des captures model/cp03_*.png. Elle ne lit que la table de dw01.
#
# Repère de l'étude : l'axe du cône est X ; X = 0 au grand diamètre (côté bras), X = wing_cone_len au
# petit diamètre (côté extérieur). La plume n° 0 est dans le plan XZ, les autres tournent autour de X.
#
# Une plume =
#   -skel : squelette moulé d'une pièce : pied à plat sur le moyeu, rayon-ressort en biais, racine au
#           petit diamètre, rachis effilé qui revient sous la spatule ;
#   -skin : peau de spatule, tuile légèrement vrillée pour passer SUR la voisine d'un côté et SOUS
#           l'autre (sens du recouvrement : choix arbitraire, à décider avec le sens de rotation) ;
#   -clip-1..3 : agrafes en U qui tiennent la peau sur le rachis (peau séparable du squelette) ;
#   -pad-1, -pad-2 : pattes de caoutchouc RECTANGULAIRES sur le petit diamètre (appui de croisière). Demande de Steven
#           (échange 6) : les pattes forment DEUX bandes de roulement COMPLÈTES, séparées de 10 mm. Chaque patte couvre donc toute
#           la partie découverte de sa tuile, soit exactement un pas.
# Volumes THÉORIQUES, non dimensionnés : moyeu à 24 pans (cp-hub) et bague de serrage des pieds (cp-ring).
# Cotes du squelette : celles de cp01 pour une butée de 15 mm (lame 7,1 × 9,7 mm). HYPOTHÈSES partout.

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import dw_common as dw                               # noqa: E402
import cp01_constraint_chain as c1                   # noqa: E402

sc = dw.sc
OUT = os.path.join(dw.MODEL_DIR, "cp03_feather_cone.sc")
P = "cp-"
N = 24
A, R_SMALL, R_BIG, ALPHA = c1.A, c1.R_SMALL, c1.R_BIG, c1.ALPHA
R_HUB = c1.R_HUB                 # apothème du moyeu à 24 pans = dessous des pieds
H_BLADE, B_BLADE = 7.1, 9.7      # mm — épaisseur (plan méridien) et largeur du rayon-ressort (cp01, butée 15 mm)
H_TIP = 3.0                      # mm — épaisseur du rachis à son bout (grand diamètre)
FOOT = 22.0                      # mm — longueur du pied à plat sur le moyeu, vers le bras
ROOT_DEPTH = 16.0                # mm — hauteur de la racine (du dessus du rachis au dessous du rayon)
FILLET = 6.0                     # mm — rayon intérieur de l'épingle rayon / rachis
T_SKIN, OVERLAP, REST_GAP = 1.0, 0.5, 0.2    # mm, part du pas, mm entre deux tuiles au repos
SEAT_GAP = 0.35                  # mm — entre le dessus du rachis et la peau (portée souple, à dessiner)
PAD_T, PAD_PLAY = 5.0, 0.15     # mm, deg — pattes de caoutchouc ; jeu angulaire de chaque côté
BAND_W, BAND_GAP = 15.0, 10.0   # mm — DEUX bandes de roulement séparées de 10 mm (Steven, échange 6) ; largeur de bande : hypothèse
CLIP_AT, CLIP_LEN, CLIP_WALL, CLIP_PLAY = (40.0, 75.0, 105.0), 8.0, 1.5, 0.3
RING_T, RING_PLAY = 4.0, 0.4
HUB_BORE = 60.0                  # mm — alésage du moyeu théorique (roulements non dessinés)
RHO = {"skel": 1.9e-6, "skin": 1.9e-6, "pad": 1.2e-6, "clip": 1.1e-6, "hub": 2.7e-6, "ring": 2.7e-6}   # kg/mm3
PITCH = 360.0 / N
HALF = PITCH * (1 + OVERLAP) / 2                     # demi-ouverture angulaire d'une tuile (deg)
SLOPE = (T_SKIN + REST_GAP) / PITCH                  # mm de rayon par degré : la tuile monte d'un bord à l'autre
EDGE = SLOPE * HALF                                  # son bord haut est sur le cône d'enveloppe, son milieu EDGE dessous


def r_cone(x):
    return R_BIG + (R_SMALL - R_BIG) * x / A


def area(poly):
    return abs(sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(poly, poly[1:] + poly[:1]))) / 2


def cross2(a, b, c, d):
    """Intersection des droites (a, direction b) et (c, direction d), dans le plan."""
    den = b[0] * d[1] - b[1] * d[0]
    t = ((c[0] - a[0]) * d[1] - (c[1] - a[1]) * d[0]) / den
    return (a[0] + t * b[0], a[1] + t * b[1])


def unit(a, b):
    n = math.hypot(b[0] - a[0], b[1] - a[1])
    return ((b[0] - a[0]) / n, (b[1] - a[1]) / n)


def skeleton():
    """Contour du squelette dans le plan méridien (x axial, r radial), et repères utiles."""
    g, m = (-math.cos(ALPHA), math.sin(ALPHA)), (-math.sin(ALPHA), -math.cos(ALPHA))     # génératrice vers le grand diamètre ; normale vers l'axe
    drop = (EDGE + T_SKIN + SEAT_GAP) * math.cos(ALPHA)                                  # du cône d'enveloppe au dessus du rachis
    s0 = (A + drop * m[0], R_SMALL + drop * m[1])                                        # dessus du rachis, à la racine
    slant = math.hypot(A, R_BIG - R_SMALL) - 1.0
    top = lambda s: (s0[0] + s * g[0], s0[1] + s * g[1])
    h_at = lambda s: H_BLADE + (H_TIP - H_BLADE) * s / slant
    bot = lambda s: (top(s)[0] + h_at(s) * m[0], top(s)[1] + h_at(s) * m[1])
    q0 = (0.0, R_HUB)                                                                    # sortie du moyeu, dessous du rayon
    k = (s0[0] + ROOT_DEPTH * m[0], s0[1] + ROOT_DEPTH * m[1])                           # nez de la racine, dessous du rayon
    u = unit(q0, k)
    n = (-u[1], u[0])
    qi = (q0[0] + H_BLADE * n[0], q0[1] + H_BLADE * n[1])                                # dessus du rayon
    j = cross2(qi, u, bot(0), unit(bot(0), bot(slant)))                                  # creux de l'épingle
    i = cross2(qi, u, (0.0, R_HUB + H_BLADE), (1.0, 0.0))                                # pli du pied, dessus
    d1, d2 = unit(j, bot(slant)), unit(j, i)
    half = math.acos(d1[0] * d2[0] + d1[1] * d2[1]) / 2
    dt, dc = FILLET / math.tan(half), FILLET / math.sin(half)
    bis = unit((0, 0), (d1[0] + d2[0], d1[1] + d2[1]))
    c = (j[0] + dc * bis[0], j[1] + dc * bis[1])
    a1 = math.atan2(j[1] + dt * d1[1] - c[1], j[0] + dt * d1[0] - c[0])
    a2 = math.atan2(j[1] + dt * d2[1] - c[1], j[0] + dt * d2[0] - c[0])
    da = (a2 - a1 + math.pi) % (2 * math.pi) - math.pi
    arc = [(c[0] + FILLET * math.cos(a1 + da * t / 8), c[1] + FILLET * math.sin(a1 + da * t / 8)) for t in range(9)]
    poly = [(-FOOT, R_HUB), q0, k, s0, top(slant), bot(slant)] + arc + [i, (-FOOT, R_HUB + H_BLADE)]
    return {"poly": poly, "top": top, "h_at": h_at, "slant": slant, "g": g, "m": m, "lever": k[0], "beta": math.degrees(math.atan2(u[1], u[0])),
            "angle": math.degrees(2 * half), "j_s": (j[0] - bot(0)[0]) / g[0] if g[0] else 0.0}


def tile_section(x, lo, hi, r_in_off, r_out_off, steps=10):
    """Section à x d'une tuile vrillée : [y, z] du contour, entre les angles lo et hi (deg, sens direct autour de X)."""
    r_mid = lambda f: r_cone(x) - EDGE + SLOPE * f
    fs = [lo + (hi - lo) * k / steps for k in range(steps + 1)]
    pt = lambda f, off: [-(r_mid(f) + off) * math.sin(math.radians(f)), (r_mid(f) + off) * math.cos(math.radians(f))]
    return [pt(f, r_out_off) for f in fs] + [pt(f, r_in_off) for f in reversed(fs)]


def loft_volume(s0, s1, length):
    mid = [[(a[0] + b[0]) / 2, (a[1] + b[1]) / 2] for a, b in zip(s0, s1)]
    return length / 6 * (area(s0) + 4 * area(mid) + area(s1))


def loft(d, name, x0, x1, lo, hi, r_in_off, r_out_off):
    secs = []
    for tag, x in (("a", x0), ("b", x1)):
        sec = tile_section(x, lo, hi, r_in_off, r_out_off)
        d.call("sketch.create", name="{}-sk{}".format(name, tag), plane={"origin": [x, 0, 0], "x_dir": [0, 1, 0], "y_dir": [0, 0, 1]})
        d.call("sketch.line", points=sec, closed=True)
        d.call("sketch.finish")
        secs.append(sec)
    d.call("solid.loft", sections=[{"sketch": name + "-ska"}, {"sketch": name + "-skb"}], name=name, body_name=name, operation="new")
    return loft_volume(secs[0], secs[1], abs(x1 - x0))


def build_feather(d, sk):
    """La plume n° 0. Renvoie {corps: volume attendu}."""
    want = {}
    d.call("sketch.create", name=P + "skel-sk", plane={"origin": [0, 0, 0], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]})
    d.call("sketch.line", points=[list(p) for p in sk["poly"]], closed=True)
    d.call("sketch.finish")
    d.call("solid.extrude", sketch=P + "skel-sk", distance=B_BLADE, direction="symmetric", name=P + "skel", operation="new", body_name=P + "skel")
    want[P + "skel"] = area(sk["poly"]) * B_BLADE
    want[P + "skin"] = loft(d, P + "skin", A, 0.0, -HALF, HALF, -T_SKIN, 0.0)
    for k, x0 in enumerate((A, A - BAND_W - BAND_GAP), 1):                                    # de la tuile qui la recouvre à son bord haut
        want["{}pad-{}".format(P, k)] = loft(d, "{}pad-{}".format(P, k), x0, x0 - BAND_W, HALF - PITCH + PAD_PLAY, HALF - PAD_PLAY, 0.0, PAD_T)
    g, m = sk["g"], sk["m"]
    for k, s in enumerate(CLIP_AT, 1):
        name = "{}clip-{}".format(P, k)
        o = sk["top"](s)
        a1 = B_BLADE / 2 + CLIP_PLAY
        a2, b1 = a1 + CLIP_WALL, sk["h_at"](s - CLIP_LEN / 2) + CLIP_PLAY
        b2, y0 = b1 + CLIP_WALL, -0.3
        prof = [[-a2, y0], [-a1, y0], [-a1, -b1], [a1, -b1], [a1, y0], [a2, y0], [a2, -b2], [-a2, -b2]]
        d.call("sketch.create", name=name + "-sk", plane={"origin": [o[0], 0, o[1]], "x_dir": [0, 1, 0], "y_dir": [-m[0], 0, -m[1]]})
        d.call("sketch.line", points=prof, closed=True)
        d.call("sketch.finish")
        d.call("solid.extrude", sketch=name + "-sk", distance=CLIP_LEN, direction="symmetric", name=name, operation="new", body_name=name)
        want[name] = area(prof) * CLIP_LEN
    return want


def build_hub(d):
    """Moyeu théorique à 24 pans (un pan par pied) et bague de serrage des pieds."""
    want = {}
    rc = R_HUB / math.cos(math.radians(PITCH / 2))
    poly = [[-rc * math.sin(math.radians((k + 0.5) * PITCH)), rc * math.cos(math.radians((k + 0.5) * PITCH))] for k in range(N)]
    yz = {"origin": [-FOOT, 0, 0], "x_dir": [0, 1, 0], "y_dir": [0, 0, 1]}
    d.call("sketch.create", name=P + "hub-sk", plane=yz)
    d.call("sketch.line", points=poly, closed=True)
    d.call("sketch.circle.center", center=[0, 0], radius=HUB_BORE / 2)
    d.call("sketch.finish")
    d.call("solid.extrude", sketch=P + "hub-sk", distance=FOOT, direction="positive", name=P + "hub", operation="new", body_name=P + "hub")
    want[P + "hub"] = (area(poly) - math.pi * HUB_BORE ** 2 / 4) * FOOT
    r1 = math.hypot(R_HUB + H_BLADE, B_BLADE / 2) + RING_PLAY
    d.call("sketch.create", name=P + "ring-sk", plane=yz)
    d.call("sketch.circle.center", center=[0, 0], radius=r1)
    d.call("sketch.circle.center", center=[0, 0], radius=r1 + RING_T)
    d.call("sketch.finish")
    d.call("solid.extrude", sketch=P + "ring-sk", distance=FOOT - 2.0, direction="positive", name=P + "ring", operation="new", body_name=P + "ring")
    want[P + "ring"] = math.pi * ((r1 + RING_T) ** 2 - r1 ** 2) * (FOOT - 2.0)
    return want, r1 + RING_T


def kind(name):
    return next(k for k in ("skel", "skin", "pad", "clip", "hub", "ring") if P + k in name)


def main():
    c = dw.Checks()
    sk = skeleton()
    print("Squelette : bras de levier axial {:.1f} mm, rayon incline de {:.1f} deg sur l'axe, epingle de {:.1f} deg, creux a {:.1f} mm de la racine".format(
        sk["lever"], sk["beta"], sk["angle"], sk["j_s"]))
    print("Tuile : {:.1f} deg d'ouverture pour un pas de {:.1f} deg ; elle monte de {:.2f} mm d'un bord a l'autre".format(2 * HALF, PITCH, 2 * EDGE))
    os.makedirs(dw.MODEL_DIR, exist_ok=True)
    with sc.headless(design=None, allow_paths=[dw.MODEL_DIR]) as d:
        want = build_feather(d, sk)
        one = dw.bodies(d)
        for name, vol in want.items():
            c.equal("volume de {}".format(name), one[name]["volume_mm3"], vol, tol=2e-3)
        r = d.call("inspect.interference")
        hits = [(i["a"], i["b"], round(i["volume_mm3"], 2)) for i in r["interferences"] if i["volume_mm3"] > 0.5]
        c.true("une plume : squelette, peau, agrafes et patte ne se mordent pas", not hits, str(hits[:6]))
        colors = {"skel": ("#e8d9a0", 1), "skin": ("#3f8fd9", 0.55), "pad": ("#202020", 1), "clip": ("#d94f3f", 1)}
        for key, (color, opacity) in colors.items():
            d.call("appearance.assign", bodies=[b for b in one if P + key in b], color=color, opacity=opacity)
        dw.screenshot(d, "cp03_plume_iso.png", view="iso")
        dw.screenshot(d, "cp03_plume_profil.png", view="front")
        feats = [P + "skel", P + "skin", P + "pad-1", P + "pad-2"] + ["{}clip-{}".format(P, k) for k in range(1, len(CLIP_AT) + 1)]
        d.call("solid.pattern.circular", name=P + "feathers", features=feats, axis={"origin": [0, 0, 0], "dir": [1, 0, 0]}, count=str(N), angle="360")
        hub_want, r_ring = build_hub(d)
        d.call("appearance.assign", bodies=[P + "hub", P + "ring"], color="#8a8f98", opacity=1)
        b = dw.bodies(d)
        for key, (color, opacity) in colors.items():             # les copies du motif ne gardent pas la couleur de l'original
            d.call("appearance.assign", bodies=[x for x in b if P + key in x], color=color, opacity=1 if key != "skin" else 0.75)
        for name, vol in hub_want.items():
            c.equal("volume de {}".format(name), b[name]["volume_mm3"], vol, tol=2e-3)
        c.equal("nombre de corps : {} plumes de {} pieces, moyeu, bague".format(N, len(feats)), len(b), N * len(feats) + 2)
        lo = [min(dw.bbox(x)[k] for x in b.values()) for k in range(3)]
        hi = [max(dw.bbox(x)[k + 3] for x in b.values()) for k in range(3)]
        c.true("enveloppe : rien ne depasse le grand diametre", max(hi[1], hi[2], -lo[1], -lo[2]) <= R_BIG + 0.05,
               "rayon maxi {:.2f} pour {:.2f}".format(max(hi[1], hi[2], -lo[1], -lo[2]), R_BIG))
        c.equal("enveloppe : longueur axiale du cone", hi[0], A, tol=1e-3)
        room = c1.V["wing_cone_gap"] - c1.V["wing_arm_w"] / 2
        c.true("le moyeu depasse cote bras sans toucher la branche", -lo[0] <= room, "depasse de {:.0f} mm, {:.0f} mm libres jusqu'a la branche".format(-lo[0], room))
        # Le relevé complet des 146 corps dépasse le budget de inspect.interference (essai du 2026-12-24) :
        # par symétrie de révolution, il suffit de confronter la plume n° 0, le moyeu et la bague à TOUS les corps.
        hits, partial = [], []
        for group in ([n for n in feats], [P + "hub", P + "ring"]):
            r = d.call("inspect.interference", bodies=group, against="*")
            hits += [(i["a"], i["b"], round(i["volume_mm3"], 2)) for i in r["interferences"] if i["volume_mm3"] > 0.5]
            partial += [k for k in ("unchecked", "budget_exceeded", "truncated") if r.get(k)]
        hits.sort(key=lambda t: -t[2])
        c.true("cone complet : la plume 0, le moyeu et la bague ne mordent aucun des {} corps".format(len(b)), not hits and not partial,
               "{} paire(s) {} {}".format(len(hits), hits[:6], partial) if hits or partial else "")
        print("Corps d'une copie : " + ", ".join(sorted(n for n in b if n not in feats and "hub" not in n and "ring" not in n)[:7]))
        mass = {}
        for name, body in b.items():
            mass[kind(name)] = mass.get(kind(name), 0.0) + body["volume_mm3"] * RHO[kind(name)]
        dw.screenshot(d, "cp03_cone_iso.png", view="iso")
        dw.screenshot(d, "cp03_cone_face.png", view="right")
        dw.screenshot(d, "cp03_cone_profil.png", view="front")
        if not c.failures:
            d.call("file.save", path=OUT)
            print("Enregistre : " + OUT)
    label = {"skel": "squelettes", "skin": "peaux", "pad": "pattes", "clip": "agrafes", "hub": "moyeu (theorique)", "ring": "bague (theorique)"}
    print("Masse du cone : " + " + ".join("{} {:.0f} g".format(label[k], mass[k] * 1000) for k in label if k in mass) + " = {:.0f} g".format(sum(mass.values()) * 1000))
    print("Une plume : squelette {:.1f} g, peau {:.1f} g, agrafes {:.1f} g, patte {:.1f} g".format(*(mass[k] * 1000 / N for k in ("skel", "skin", "clip", "pad"))))
    return c.summary("cp03_feather_cone")


if __name__ == "__main__":
    sys.exit(main())
