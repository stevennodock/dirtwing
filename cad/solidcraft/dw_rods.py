# DirtWing / SolidCraft — géométrie du bras oscillant À JONCS SERRÉS (module commun de dw03).
#
# Décisions de Steven (2026-12-22) :
# - plus de connecteurs collés ni de diagonales : de chaque côté de la roue, CINQ JONCS CARBONE
#   PLEINS de 12 mm, droits et d'un seul tenant, du bout avant jusqu'à la platine de pivot ;
# - ils s'appellent A, B, C, D, E en suivant le U depuis le haut, de gauche à droite (vu de
#   l'arrière : A haut gauche, B bas gauche, C jonc du bas, D bas droit, E haut droit) ;
# - ils sont enserrés par des pièces aluminium usinées dans du 7075 : une platine à l'axe de
#   roue, une platine au pivot, et TROIS cadres entre les deux, qui font les liaisons transversales ;
# - chaque pièce de serrage est un empilage NOYAU CENTRAL + DEUX CHAPEAUX. Le noyau est en deux
#   demi-noyaux (les « demi-entretoises »), qui enserrent entre eux le jonc du bas ; chaque chapeau
#   enserre contre son demi-noyau les deux joncs d'un panneau. Les vis traversent tout l'empilage ;
# - le panneau extérieur est OBLIQUE (le U s'élargit de l'axe de roue au pivot) : ses plans de
#   joint sont inclinés, le panneau intérieur reste parallèle au plan de roue ;
# - vis de part et d'autre de chaque jonc (une dedans, une dehors), serrage en étoile des platines ;
# - embouts jaunes à l'avant, en bouchons de protection des joncs, référence en relief.
# Étude qui a précédé : studies/st07_clamped_rods.py (flèche et contraintes d'un flanc).
# Le treillis collé qu'il remplace est conservé dans studies/st08_glued_truss.py.
#
# Repère du bras (s, h, y) : s de l'axe de roue vers le pivot, h vers le dessus du U, y compté
# depuis le panneau intérieur vers l'extérieur. Trois plans de joint contiennent les axes des
# joncs : y = 0 (panneau intérieur), y = W(s) / 2 (jonc du bas), y = W(s) (panneau extérieur).
#
# OS BIOMIMÉTIQUE (demande de Steven, 2026-12-22, échange 44) : chaque ensemble de serrage est
# fait de TROIS pièces, le NOYAU (d'un seul tenant) et DEUX CAPUCHONS vissés dessus. Le profil vu
# de côté est conservé ; les volumes sont des surfaces NURBS :
# - fourreaux en tonneau autour des joncs (révolution d'une spline), épaisseur mini de matière
#   swing_sleeve_wall, renflés à chaque noeud où arrive une entretoise ;
# - entretoises en forme d'os entre les deux flancs du noyau (révolution d'une spline, taille
#   fine, têtes évasées) : les vis de serrage passent DEDANS, on ne voit plus de colonne de vis ;
# - montants en os dans les plans de joint (révolution d'une spline, renflés à chaque vis),
#   coupés en deux par le joint : une moitié au capuchon, l'autre au noyau ; les vis les traversent ;
# - flancs et capuchons : une membrane mince au contour fondu (spline) relie fourreaux et montants ;
# - le centre du noyau est ouvert.
# Chaque pièce porte une référence unique en relief : côté (G, D), rang de l'ensemble depuis
# l'axe de roue (1 à 5), pièce (N noyau, I capuchon intérieur côté roue, E capuchon extérieur).
# CONSÉQUENCE : le jonc du bas traverse un alésage FERMÉ du noyau ; il s'enfile par le bout et
# n'est plus serré, il doit être collé.
# NON DESSINÉ : têtes de vis et écrous, lamages, congés d'arêtes.

# TREILLIS ENTRE LES PLATINES (décision de Steven, 2026-12-23, échange 48) : seules les platines
# d'axe de roue et de pivot restent en aluminium (version os, trois pièces ; le jonc du bas y est
# collé). Entre elles, les trois cadres alu sont remplacés par le treillis à CONNECTEURS JAUNES du
# modèle sauvegardé : à chaque rang, un connecteur enfilé sur chacun des cinq joncs, relié aux
# autres par des montants, des traverses et des jambes de quille en tube carbone ; diagonales de
# flanc entre les rangs. Connecteurs à manchons en étoile, numérotés, référence en relief.
# Les joncs restent pleins, droits, d'un seul tenant : les connecteurs s'enfilent dessus avant
# la pose des platines.

import math

import dw_arm
from dw_arm import _cross, _label, _sleeve, _tube, _unit, blob, contours, star_order, section, CORE_FILL, SLEEVE_PART

RANKS = [85.0, 280.0, 490.0]        # abscisses des trois rangs de connecteurs, entre les deux platines ; le dernier reste devant l'axe de la poulie de pied
PLATE_GAP = 3.0                     # jeu entre un manchon de connecteur et la platine voisine
NODE_SIGMA = 7.0                    # demi-largeur du renflement d'un fourreau à un noeud (mm)
BONE_FLARE = 2.5                    # une entretoise-os s'évase de cette valeur au rayon, à ses têtes
POST_WAIST = 3.6                    # rayon d'un montant-os entre deux vis
MARK_H = 4.3                        # hauteur du méplat de marquage, depuis le plan de joint
OUTLINE_OVER = 1.5                  # le contour d'une pièce déborde ses colonnes et ses bossages
BLEND = 4.0                         # fondu des contours (mm) : plus grand, plus galbé
COLUMN_WALL = 2.0                   # matière autour d'une vis
BOLT_MARGIN = 2.2                   # matière entre un trou de vis et le jonc voisin
WEB_T = 2.0                         # épaisseur d'une cloison de demi-noyau
FLANGE_T = 3.0                      # épaisseur d'un flasque de poulie
CLEAR = 0.1                         # jeu au rayon d'un berceau sur son jonc
HEEL_ROOT = (8.0, 15.0, 2.0, -15.0)  # départ des deux membrures du talon, depuis le pivot : (s, h) haute, (s, h) basse
HEEL_LIMB = 7.0                     # demi-largeur d'une membrure du talon
PIN_CLEAR = 1.5                     # jeu latéral entre une poulie et les bossages de son axe


class Rods:
    """Géométrie du bras à joncs, à partir des paramètres swing_* du modèle. Pose : croisière."""

    def __init__(self, v):
        a = {k[6:]: val for k, val in v.items() if k.startswith("swing_")}
        self.a, self.az, self.axle_d = a, v["wheel_axle_z"], v["wheel_axle_d"]
        self.L = a["length"]
        dz = a["axle_below_cruise"] + a["pivot_above_base"]
        self.e = (-math.sqrt(self.L ** 2 - dz ** 2) / self.L, dz / self.L)   # pivot DERRIÈRE la roue, au-dessus de l'axe
        self.n = (self.e[1], -self.e[0])
        self.r = a["rod_d"] / 2
        g = a["grip"]                                                         # longueur de jonc enchâssée, la même aux deux platines
        self.grip_a = (-(g / 2 - 5), g / 2 + 5)
        self.grip_p = (self.L - (g / 2 + 5), self.L + (g / 2 - 5))
        self.s_front, self.s_rear = -a["front"], self.grip_p[1] - 3
        self.cap_t = a["lug_skin"]                                            # membrane d'un capuchon et d'un flanc de noyau, depuis le plan de joint
        self.wall_r = self.r + a["sleeve_wall"]                               # rayon mini d'un fourreau
        self.rib_r = self.wall_r + a["sleeve_bulge"]                          # rayon d'un fourreau à un noeud
        self.col_r = a["screw_d"] / 2 + COLUMN_WALL
        self.bolt_off = self.r + BOLT_MARGIN + a["screw_d"] / 2 + 0.15         # d'un axe de jonc à une vis voisine

    def H(self, s):
        return (self.a["h_axle"] + (self.a["h_pivot"] - self.a["h_axle"]) * s / self.L) / 2

    def W(self, s):
        return self.a["w_axle"] + (self.a["w_pivot"] - self.a["w_axle"]) * s / self.L

    def keel_h(self, s):
        return -self.H(s) - self.a["keel"]

    def heel(self):
        """(s, h) de l'axe d'ancrage du tendon : talon COUDÉ, relevé de heel_rise au-dessus du prolongement du bras."""
        t = math.radians(self.a["heel_rise"])
        return self.L + self.a["heel_len"] * math.cos(t), self.a["heel_len"] * math.sin(t)

    def rod_point(self, name, s):
        """(s, h, y) d'un jonc : TI, BI panneau intérieur ; TO, BO panneau extérieur ; K jonc du bas."""
        h = self.keel_h(s) if name == "K" else (self.H(s) if name[0] == "T" else -self.H(s))
        y = self.W(s) / 2 if name == "K" else (0.0 if name[1] == "I" else self.W(s))
        return (s, h, y)

    def letters(self, sg):
        """{lettre: jonc} pour un côté : le U vu de l'arrière, de gauche à droite."""
        order = ("TO", "BO", "K", "BI", "TI") if sg > 0 else ("TI", "BI", "K", "BO", "TO")
        return dict(zip("ABCDE", order))

    def world(self, s, h, y, sg):
        yy = sg * (self.a["panel_inner_y"] + y)
        return [s * self.e[0] + h * self.n[0], yy, self.az + s * self.e[1] + h * self.n[1]]

    def pivot(self):
        return [self.L * self.e[0], 0.0, self.az + self.L * self.e[1]]

    def angle(self, axle_below_base):
        """Inclinaison du bras (deg, positif = la roue monte) pour une position de l'axe sous la base de planche."""
        return -math.degrees(math.asin((axle_below_base + self.a["pivot_above_base"]) / self.L))

    def stations(self):
        """Les pièces de serrage d'un côté. Chacune : name, s1, s2 (longueur de jonc enserrée),
        strips (axes des trois nervures-berceaux, s1, h1, s2, h2), skin (capsules de la peau des
        chapeaux, s1, h1, s2, h2, rayon), bolts (s, h), webs (s, h1, h2 : cloisons des demi-noyaux),
        bores (s, h, rayon, 'full' | 'pin'), spine (capsules des flasques de poulie), center (centre
        du serrage en étoile)."""
        a, H, off = self.a, self.H, self.bolt_off
        pad = self.col_r + OUTLINE_OVER
        kh = self.keel_h

        def strips(s1, s2):
            return [(s1, H(s1), s2, H(s2)), (s1, -H(s1), s2, -H(s2)), (s1, kh(s1), s2, kh(s2))]

        def inner(s):                 # vis DEDANS : entre les joncs hauts et bas, et sous le jonc du bas
            return [(s, H(s) - off), (s, -H(s) + off), (s, kh(s) - off)]

        def outer(s):                 # vis DEHORS : au-dessus des joncs hauts, et entre joncs bas et jonc du bas
            return [(s, H(s) + off), (s, (-H(s) + kh(s)) / 2)]

        def post(bolts, full=True):   # montants de la peau : sur toute la hauteur, ou une patte par vis
            s, hs = bolts[0][0], [h for _, h in bolts]
            if full:
                return [(s, min(hs), s, max(hs), pad)]
            return [(s, h, s, (H(s) if h > 0 else -H(s)), pad) for h in hs]

        def sleeves(s1, s2):          # la peau suit les demi-fourreaux, pour un contour fondu
            return [p + (self.rib_r,) for p in strips(s1, s2)[:2]]

        def web(bolts, full):         # cloison : sur toute la hauteur, ou seulement entre joncs bas et jonc du bas
            s = bolts[0][0]
            return (s, kh(s), H(s) if full else -H(s))

        out = []
        # platine d'axe de roue
        s1, s2 = self.grip_a
        bore_a = self.axle_d / 2
        cols = [inner(s1 + 6), outer(-23.0), inner(25.0), outer(s2 - 10)]
        skin = sleeves(s1, s2) + [q for k, c in enumerate(cols) for q in post(c, k % 2 == 0)]
        skin += [(0.0, 0.0, 0.0, 0.0, bore_a + a["lug_boss"] + OUTLINE_OVER)]
        out.append({"name": "a", "s1": s1, "s2": s2, "strips": strips(s1, s2), "skin": skin, "bolts": [b for c in cols for b in c],
                    "webs": [web(c, k == 0) for k, c in enumerate(cols)], "bores": [(0.0, 0.0, bore_a, "full")], "spine": [], "center": (0.0, 0.0), "rank": 1, "label": (cols[0][0][0], 0.0)})
        # platine de pivot : elle porte aussi les axes des poulies de talon et de pied
        s1, s2 = self.grip_p
        (hs, hh), foot = self.heel(), self.L - a["foot_offset"]
        bore_p, r_pin = a["pivot_d"] / 2, a["pulley_pin_d"] / 2
        cols = [inner(s1 + 8), outer(s1 + 34), inner(self.L + 22), outer(s2 - 8)]
        # talon coudé : deux membrures qui partent du bossage de pivot, de part et d'autre de l'axe,
        # et se rejoignent à l'axe du tendon (triangle ouvert, comme un os) ; elles sortent de la
        # platine entre les joncs du haut et ceux du bas
        spine = [(foot, 0.0, self.L, 0.0, 6.5), (self.L, 0.0, self.L, 0.0, bore_p + a["lug_boss"] + OUTLINE_OVER)]
        spine += [(self.L + HEEL_ROOT[0], HEEL_ROOT[1], hs, hh, HEEL_LIMB), (self.L + HEEL_ROOT[2], HEEL_ROOT[3], hs, hh, HEEL_LIMB)]
        spine += [(sv, hv, sv, hv, r_pin + a["lug_boss"] + OUTLINE_OVER) for sv, hv in ((hs, hh), (foot, 0.0))]
        out.append({"name": "p", "s1": s1, "s2": s2, "strips": strips(s1, s2),
                    "skin": sleeves(s1, s2) + [q for k, c in enumerate(cols) for q in post(c, k % 2 == 0)] + spine,
                    "bolts": [b for c in cols for b in c], "webs": [web(c, k == 0) for k, c in enumerate(cols)],
                    "bores": [(self.L, 0.0, bore_p, "full"), (hs, hh, r_pin, "pin"), (foot, 0.0, r_pin, "pin")], "spine": spine,
                    "center": (self.L, 0.0), "rank": 2, "label": (cols[0][0][0], 0.0)})
        return out

    def truss_nodes(self):
        """{nom: (s, h, y)} des noeuds du treillis d'un côté : jonc (TI, TO, BI, BO, K) + rang (1 à 3)."""
        return {"%s%d" % (name, k + 1): self.rod_point(name, s) for k, s in enumerate(RANKS) for name in ("TI", "TO", "BI", "BO", "K")}

    def truss_members(self):
        """(noeud, noeud, 'web' | 'diag') : tubes collés entre connecteurs, pour un côté."""
        m = []
        for k in range(1, len(RANKS) + 1):
            m += [("TI%d" % k, "BI%d" % k, "web"), ("TO%d" % k, "BO%d" % k, "web"), ("TI%d" % k, "TO%d" % k, "web"),
                  ("BI%d" % k, "K%d" % k, "web"), ("K%d" % k, "BO%d" % k, "web")]
        for pnl in ("I", "O"):
            for k in range(1, len(RANKS)):
                m.append(("B%s%d" % (pnl, k), "T%s%d" % (pnl, k + 1), "diag") if k % 2 else ("T%s%d" % (pnl, k), "B%s%d" % (pnl, k + 1), "diag"))
        return m

    def connectors(self):
        """[(numéro, noeud, [(vers, type, longueur entre noeuds)])] d'un côté, numérotés de l'axe de
        roue vers le pivot, puis dans l'ordre BI, BO, K, TI, TO."""
        nodes, out = self.truss_nodes(), []
        for name in sorted(nodes, key=lambda k: (nodes[k][0], k)):
            br = [(q if p == name else p, kind, math.dist(nodes[p], nodes[q])) for p, q, kind in self.truss_members() if name in (p, q)]
            out.append((len(out) + 1, name, br))
        return out

    def diag_angles(self):
        """Angle (deg) de chaque diagonale avec les joncs de son flanc."""
        nodes, out = self.truss_nodes(), []
        slope = math.degrees(math.atan((self.a["h_pivot"] - self.a["h_axle"]) / 2 / self.L))
        for p, q, kind in self.truss_members():
            if kind == "diag":
                (s1, h1, _), (s2, h2, _) = nodes[p], nodes[q]
                out.append(abs(math.degrees(math.atan2(h2 - h1, s2 - s1))) - slope)
        return out

    def bolt_margin(self, spec):
        """Matière mini entre un trou de vis et un jonc (la vis traverse tout l'empilage)."""
        best = 1e9
        for s, h in spec["bolts"]:
            for name in ("TI", "BI", "K"):                            # TO et BO sont aux mêmes hauteurs que TI et BI
                best = min(best, abs(h - self.rod_point(name, s)[1]) - self.r - self.a["screw_d"] / 2 - 0.15)
        return best


class _Face:
    """Un plan de joint d'un côté du bras : y = y0 + t * s, décalé de shift le long de sa normale,
    vu du côté facing (+1 vers l'extérieur du bras, -1 vers la roue). Une esquisse posée dessus
    s'extrude en « positive » vers facing."""

    def __init__(self, arm, sg, y0, t, facing, shift=0.0):
        E, N, Ly = [arm.e[0], 0.0, arm.e[1]], [arm.n[0], 0.0, arm.n[1]], [0.0, float(sg), 0.0]
        x = _unit([e + t * ly for e, ly in zip(E, Ly)])
        normal = _cross(x, N)                                          # vers +Y monde, à l'obliquité près
        if (normal[1] * sg > 0) != (facing > 0):
            x, normal = [-c for c in x], [-c for c in normal]
        self.k = math.sqrt(1 + t * t) * (1 if sum(p * q for p, q in zip(x, E)) > 0 else -1)
        origin = arm.world(0.0, 0.0, y0, sg)
        self.plane = {"origin": [o + shift * c for o, c in zip(origin, normal)], "x_dir": x, "y_dir": N}

    def pt(self, s, h):
        return [s * self.k, h]


def _extrude(d, prefix, name, body, face, depth, new, loops=(), circles=(), polys=(), op=None):
    d.call("sketch.create", name=prefix + name + "-sk", plane=face.plane)
    for pts in loops:
        d.call("sketch.spline.fit_point", points=[face.pt(s, h) for s, h in pts], periodic=True)
    for s, h, r in circles:
        d.call("sketch.circle.center", center=face.pt(s, h), radius=r)
    for pts in polys:
        d.call("sketch.line", points=[face.pt(s, h) for s, h in pts], closed=True)
    d.call("sketch.finish")
    if op:
        kw = {"operation": op, "targets": [prefix + b for b in body]}
    else:
        kw = {"operation": "new", "body_name": prefix + body} if new else {"operation": "join", "targets": [prefix + body]}
    d.call("solid.extrude", sketch=prefix + name + "-sk", distance=depth, direction="positive", name=prefix + name, **kw)


def _bone(d, prefix, name, body, p0, p1, radii, new=False):
    """Solide de révolution autour de p0 -> p1 ; radii = [(t de 0 à 1, rayon)], lissés par une spline."""
    ax = [q - c for c, q in zip(p0, p1)]
    length = math.sqrt(sum(c * c for c in ax))
    u = _unit(ax)
    ref = [0.0, 0.0, 1.0] if abs(u[2]) < 0.9 else [1.0, 0.0, 0.0]
    v = _unit(_cross(u, ref))
    pts = [[t * length, r] for t, r in radii]
    d.call("sketch.create", name=prefix + name + "-sk", plane={"origin": p0, "x_dir": u, "y_dir": v})
    d.call("sketch.spline.fit_point", points=pts)
    d.call("sketch.line", points=[pts[-1], [length, 0.0], [0.0, 0.0], pts[0]])
    d.call("sketch.finish")
    kw = {"operation": "new", "body_name": prefix + body} if new else {"operation": "join", "targets": [prefix + body]}
    d.call("solid.revolve", sketch=prefix + name + "-sk", axis={"origin": p0, "dir": u}, angle="360", name=prefix + name, **kw)


def _text(d, a, prefix, name, body, face, s, h, label):
    """Référence en relief sur une face plane, lue vers le dessus du U."""
    pl = face.plane
    origin = [o + s * face.k * x + h * y for o, x, y in zip(pl["origin"], pl["x_dir"], pl["y_dir"])]
    d.call("sketch.create", name=prefix + name + "-sk", plane={"origin": origin, "x_dir": pl["y_dir"], "y_dir": [-x for x in pl["x_dir"]]})
    d.call("sketch.text", text=label, at=[0, -a["text_h"] / 2], height=a["text_h"], align="center")
    d.call("sketch.finish")
    d.call("solid.extrude", sketch=prefix + name + "-sk", distance=a["text_relief"], direction="positive",
           operation="join", targets=[prefix + body], name=prefix + name)


def _stack(d, arm, prefix, side, sg, spec):
    """Les trois pièces d'un ensemble (capuchon intérieur, noyau, capuchon extérieur) ; retourne
    leurs noms de corps (sans préfixe) et leurs références."""
    a, st = arm.a, spec["name"]
    t_plate = arm.cap_t
    slope = (a["w_pivot"] - a["w_axle"]) / arm.L
    w0 = a["w_axle"]
    every = [p + (arm.rib_r,) for p in spec["strips"]] + list(spec["skin"])
    xs = [p[0] - p[4] for p in every] + [p[2] + p[4] for p in every]
    hs = [p[1] - p[4] for p in every] + [p[3] + p[4] for p in every]
    sa, sb, ha, hb = min(xs), max(xs), min(hs), max(hs)
    w_max = arm.W(sb)
    f0 = lambda facing, shift=0.0: _Face(arm, sg, 0.0, 0.0, facing, shift)                  # panneau intérieur
    fm = lambda facing, shift=0.0: _Face(arm, sg, w0 / 2, slope / 2, facing, shift)         # jonc du bas
    fw = lambda facing, shift=0.0: _Face(arm, sg, w0, slope, facing, shift)                 # panneau extérieur
    outline = contours(blob(spec["skin"], k=BLEND), spec["skin"], 0.0)
    full = [(s, h, r + a["lug_boss"]) for s, h, r, kind in spec["bores"] if kind == "full"]
    big = [[(sa - 40, ha - 60), (sb + 40, ha - 60), (sb + 40, hb + 60), (sa - 40, hb + 60)]]
    flange = contours(blob(spec["spine"], k=BLEND), spec["spine"], 0.0) if spec["spine"] else []
    f_off = a["pulley_t"] / 2 + PIN_CLEAR                                # du plan médian à la face d'un flasque de poulie
    names = {k: "lug-{}-{}-{}".format(st, side, k) for k in ("capi", "core", "capo")}
    letter = "G" if sg > 0 else "D"
    refs = {k: "{}{}-{}".format(letter, spec["rank"], c) for k, c in (("capi", "I"), ("core", "N"), ("capo", "E"))}
    nodes = sorted({s for s, _ in spec["bolts"]})
    s1, s2 = spec["s1"], spec["s2"]
    n_pts = max(7, int((s2 - s1) / 4) + 1)

    def sleeve_radii():               # tonneau : paroi mini aux bouts, renflé à chaque noeud
        out = []
        for i in range(n_pts):
            sv = s1 + (s2 - s1) * i / (n_pts - 1)
            bump = max(math.exp(-((sv - sk) / NODE_SIGMA) ** 2) for sk in nodes)
            out.append((i / (n_pts - 1), arm.wall_r + a["sleeve_bulge"] * bump))
        return out

    def sleeves(body, rods):
        """Fourreaux autour des joncs, sur la longueur enserrée ; l'arasement au plan de joint
        n'en garde que la moitié qui revient à cette pièce."""
        for name in rods:
            p0, p1 = (arm.world(*arm.rod_point(name, sv), sg) for sv in (s1, s2))
            _bone(d, prefix, "{}-sleeve-{}".format(body, name.lower()), body, p0, p1, sleeve_radii())

    pad = arm.col_r + OUTLINE_OVER
    posts = [q for q in spec["skin"] if q[0] == q[2] and q[1] != q[3] and abs(q[4] - pad) < 1e-9]

    def post_bones(body, y_of):
        """Montants en os, dans un plan de joint : renflés à chaque vis, effilés aux bouts."""
        for k, (sp, h1, _, h2, _) in enumerate(posts):
            lo, hi = min(h1, h2), max(h1, h2)
            knots = [h for sv, h in spec["bolts"] if sv == sp and lo - 1e-6 <= h <= hi + 1e-6]
            ext = pad
            ha_, hb_ = lo - ext, hi + ext
            n = max(9, int((hb_ - ha_) / 2.5) + 1)
            radii = []
            for i in range(n):
                h = ha_ + (hb_ - ha_) * i / (n - 1)
                r = POST_WAIST + (pad - POST_WAIST) * max(math.exp(-((h - hk) / 5.0) ** 2) for hk in knots)
                out = max(lo - h, h - hi, 0.0) / ext                      # au-delà des vis extrêmes : dôme
                radii.append((i / (n - 1), max(0.8, r * math.sqrt(max(0.0, 1 - out * out)))))
            _bone(d, prefix, "{}-post{}{}".format(body, k, "o" if y_of else "i"), body,
                  arm.world(sp, ha_, arm.W(sp) if y_of else 0.0, sg), arm.world(sp, hb_, arm.W(sp) if y_of else 0.0, sg), radii)

    def mark(body, face_at, key):
        """Méplat de marquage sur un montant, et référence en relief."""
        ls, lh = spec["label"]
        box = [[(ls - 2.6, lh - 6.5), (ls + 2.6, lh - 6.5), (ls + 2.6, lh + 6.5), (ls - 2.6, lh + 6.5)]]
        _extrude(d, prefix, body + "-mark", body, face_at(0.0), MARK_H, False, polys=box)
        _text(d, a, prefix, body + "-ref", body, face_at(MARK_H), ls, lh, refs[key])

    def trim(body, tag, face):
        _extrude(d, prefix, "{}-trim{}".format(body, tag), [body], face, 200.0, False, polys=big, op="cut")

    # capuchons : une plaque au contour fondu (elle noie les passages de vis), puis les demi-fourreaux
    for key, face, rods in (("capi", f0, ("TI", "BI")), ("capo", fw, ("TO", "BO"))):
        body, facing = names[key], (-1 if key == "capi" else 1)
        _extrude(d, prefix, body + "-plate", body, face(facing), t_plate, True, loops=outline)
        sleeves(body, rods)
        post_bones(body, key == "capo")
        mark(body, lambda shift, face=face, facing=facing: face(facing, shift), key)
        trim(body, "j", face(-facing))
    # noyau : flanc intérieur, entretoises-os (les vis passent dedans) et bossages d'axe d'un flanc
    # à l'autre, flanc extérieur, fourreaux, flasques de poulie ; arasé aux deux plans de joint
    body = names["core"]
    _extrude(d, prefix, body + "-plate-i", body, f0(1), t_plate, True, loops=outline)
    r_mid, r_end = arm.col_r, arm.col_r + BONE_FLARE
    for k, (s, h) in enumerate(spec["bolts"]):
        w = arm.W(s)
        radii = [(t, r_mid + (r_end - r_mid) * abs(2 * t - 1) ** 2.0) for t in (i / 10 for i in range(11))]
        _bone(d, prefix, "{}-bone{}".format(body, k), body, arm.world(s, h, -1.0, sg), arm.world(s, h, w + 1.0, sg), radii)
    for k, (s, h, r) in enumerate(full):
        _tube(d, prefix, "{}-boss{}".format(body, k), body, arm.world(s, h, -1.0, sg), arm.world(s, h, arm.W(s) + 1.5, sg), 2 * r, False)
    _extrude(d, prefix, body + "-plate-o", body, fw(-1), t_plate, False, loops=outline)
    sleeves(body, ("TI", "BI", "TO", "BO", "K"))
    post_bones(body, False)
    post_bones(body, True)
    mark(body, lambda shift: f0(1, shift), "core")
    if flange:
        _extrude(d, prefix, body + "-flange-i", body, fm(-1, f_off), FLANGE_T, False, loops=flange)
        _extrude(d, prefix, body + "-flange-o", body, fm(1, f_off), FLANGE_T, False, loops=flange)
    trim(body, "i", f0(-1))
    trim(body, "w", fw(1))
    cap_t = t_plate + arm.rib_r
    # berceaux : les cinq joncs creusent tout l'empilage
    targets = [prefix + n for n in names.values()]
    for name in ("TI", "TO", "BI", "BO", "K"):
        p0, p1 = (arm.world(*arm.rod_point(name, s), sg) for s in (s1 - 25, s2 + 15))     # pas au-delà : le talon passe derrière
        ax = [q - c for c, q in zip(p0, p1)]
        d.call("solid.cylinder", name="{}lug-{}-{}-seat-{}".format(prefix, st, side, name.lower()), base=p0, axis=ax,
               diameter=2 * (arm.r + CLEAR), height=math.sqrt(sum(c * c for c in ax)), operation="cut", targets=targets)
    # vis et axes : selon Y, à travers tout l'empilage
    holes = [(s, h, a["screw_d"] / 2 + 0.15) for s, h in spec["bolts"]] + [(s, h, r) for s, h, r, _ in spec["bores"]]
    for k, (s, h, r) in enumerate(holes):
        p0, p1 = arm.world(s, h, -cap_t - 5, sg), arm.world(s, h, w_max + cap_t + 8, sg)
        d.call("solid.cylinder", name="{}lug-{}-{}-hole{}".format(prefix, st, side, k), base=p0, axis=[q - c for c, q in zip(p0, p1)],
               diameter=2 * r, height=abs(p1[1] - p0[1]), operation="cut", targets=targets)
    return list(names.values()), refs


def _truss(d, arm, prefix, side, sg, letter):
    """Tubes collés (un corps chacun) et connecteurs jaunes (un corps chacun) d'un côté."""
    a, nodes = arm.a, arm.truss_nodes()
    dia = {"web": a["web_d"], "diag": a["diag_d"]}
    pos = lambda name: arm.world(*nodes[name], sg)
    tubes, conns, labels, ends = [], [], [], {"web": 0, "diag": 0}
    def rod_dir(name):
        rod, s0 = name.rstrip("0123456789"), nodes[name][0]
        return _unit([y - x for x, y in zip(pos(name), arm.world(*arm.rod_point(rod, s0 + 50.0), sg))])

    def setback(name, u, kind):       # un tube s'arrête au ras du jonc : plus il est couché, plus il s'arrête loin du noeud
        cs = abs(sum(x * y for x, y in zip(u, rod_dir(name))))
        sn = math.sqrt(max(1e-9, 1 - cs * cs))
        return (arm.r + 0.4) / sn + dia[kind] / 2 * cs / sn

    back = {}
    for k, (p, q, kind) in enumerate(arm.truss_members()):
        p0, p1 = pos(p), pos(q)
        u = _unit([y - x for x, y in zip(p0, p1)])
        back[(p, q)], back[(q, p)] = setback(p, u, kind), setback(q, u, kind)
        body = "tube-{}-{:02d}".format(side, k + 1)
        length = _tube(d, prefix, body, body, [c + x * back[(p, q)] for c, x in zip(p0, u)], [c - x * back[(q, p)] for c, x in zip(p1, u)], dia[kind], True)
        tubes.append((body, kind, length, p, q))
    hub_r = arm.r + a["wrap_t"] + 1
    up = [arm.n[0], 0.0, arm.n[1]]
    sleeve_len = 0.0
    for num, name, branches in arm.connectors():
        body, tag, c0 = "conn-{}-{:02d}".format(side, num), "c-{}-{:02d}".format(side, num), pos(name)
        d.call("solid.sphere", name=prefix + tag + "-hub", body_name=prefix + body, center=c0, diameter=2 * hub_r, operation="new")
        s0 = nodes[name][0]
        rod = name.rstrip("0123456789")
        k = 0
        for sgn in (-1, 1):                                           # deux manchons le long du jonc, qui traverse le connecteur
            room = (s0 - arm.grip_a[1]) if sgn < 0 else (arm.grip_p[0] - s0)
            reach = min(a["hub"] + a["wrap_len"], room - PLATE_GAP)
            sleeve = max(reach - (1 - SLEEVE_PART) * a["wrap_len"], 0.5 * reach)
            u = _unit([y - x for x, y in zip(c0, arm.world(*arm.rod_point(rod, s0 + sgn * 50.0), sg))])
            _sleeve(d, a, prefix, body, tag, k, c0, u, a["rod_d"], sleeve, reach - sleeve)
            sleeve_len += reach
            k += 1
        for to, kind, length in branches:
            u = _unit([y - x for x, y in zip(c0, pos(to))])
            reach = min(max(a["hub"], back[(name, to)] + 2) + a["wrap_len"], 0.45 * length)   # le manchon va chercher le tube là où il commence
            sleeve = max(reach - (1 - SLEEVE_PART) * a["wrap_len"], 0.5 * reach)
            _sleeve(d, a, prefix, body, tag, k, c0, u, dia[kind], sleeve, reach - sleeve)
            ends[kind] += 1
            k += 1
        pdir = [-x for x in up] if name.startswith("K") else [0.0, sg * (1.0 if name[1] == "O" else -1.0), 0.0]
        label = "{}-{:02d}".format(letter, num)
        _label(d, a, arm, prefix, body, tag, c0, pdir, hub_r + a["pad_h"], label)
        conns.append(body)
        labels.append((label, name, [(to, kind) for to, kind, _ in branches]))
    return {"tubes": tubes, "conns": conns, "labels": labels, "ends": ends, "sleeve_len": sleeve_len, "hub_r": hub_r}


def truss_masses(arm, truss, rho_carbon=1.6e-3, rho_core=1.03e-3, rho_wrap=1.35e-3):
    """Masses calculées (g) d'un côté du treillis : tubes, noyaux de connecteurs (polyamide),
    ligatures kevlar / époxy. Même modèle que le treillis collé (dw_arm.slim_masses)."""
    a, out = arm.a, {"tubes": 0.0, "cores": 0.0, "wraps": 0.0}
    for kind in ("web", "diag"):
        dd, wall = a[kind + "_d"], a[kind + "_wall"]
        inner, n = dd - 2 * wall, truss["ends"][kind]
        out["tubes"] += sum(t[2] for t in truss["tubes"] if t[1] == kind) * section(dd, wall) * rho_carbon
        out["cores"] += n * (math.pi * inner ** 2 / 4 * a["spigot"] * inner + math.pi * dd ** 2 / 4 * a["hub"]) * CORE_FILL * rho_core
        out["wraps"] += n * math.pi * (dd + a["wrap_t"]) * a["wrap_t"] * a["wrap_len"] * rho_wrap
    rod_d, n = a["rod_d"], len(truss["conns"])
    out["cores"] += truss["sleeve_len"] * math.pi * ((rod_d + 2 * a["wrap_t"]) ** 2 - rod_d ** 2) / 4 * rho_core       # manchons sur les joncs
    out["cores"] += n * (4 / 3 * math.pi * truss["hub_r"] ** 3 - math.pi * rod_d ** 2 / 4 * 2 * truss["hub_r"]) * CORE_FILL * rho_core
    return out


def build(d, arm, prefix):
    """Joncs, bouchons, empilages de serrage, poulies, axes. Retourne {"rods", "plugs", "lugs",
    "stations", "labels"} : noms de corps (sans préfixe) et données de contrôle."""
    a = arm.a
    rods, plugs, lugs, labels, info, parts, truss = [], [], [], [], [], [], {}
    for sg, side, letter in ((1, "l", "G"), (-1, "r", "D")):
        for ref, name in arm.letters(sg).items():
            p0, p1 = (arm.world(*arm.rod_point(name, s), sg) for s in (arm.s_front, arm.s_rear))
            body = "rod-{}-{}".format(side, ref.lower())
            _tube(d, prefix, body, body, p0, p1, a["rod_d"], True)
            rods.append(body)
            # bouchon jaune : il coiffe le bout avant du jonc
            u = _unit([q - c for c, q in zip(p0, p1)])
            plug, tag = "plug-{}-{}".format(side, ref.lower()), "plug-{}-{}".format(side, ref.lower())
            tip = [c - x * a["plug_over"] for c, x in zip(p0, u)]
            end = [c + x * a["plug_len"] for c, x in zip(p0, u)]
            _tube(d, prefix, tag + "-body", plug, tip, end, a["plug_d"], True)
            d.call("solid.sphere", name=prefix + tag + "-nose", center=tip, diameter=a["plug_d"], operation="join", targets=[prefix + plug])
            back = [c - x * 1.0 for c, x in zip(p0, u)]
            d.call("solid.cylinder", name=prefix + tag + "-bore", base=back, axis=u, diameter=a["rod_d"], height=a["plug_len"] + 3,
                   operation="cut", targets=[prefix + plug])
            pdir = [0.0, float(sg) * (1.0 if name in ("TO", "BO") else -1.0), 0.0] if name != "K" else [-arm.n[0], 0.0, -arm.n[1]]
            at = [c + x * a["plug_len"] / 2 + q * (a["plug_d"] / 2 - 0.5) for c, x, q in zip(p0, u, pdir)]
            label = "{}-{}".format(letter, ref)
            _label(d, a, arm, prefix, plug, tag, at, pdir, a["pad_h"] + 0.5, label)
            plugs.append(plug)
            labels.append((label, name))
        for spec in arm.stations():
            got, refs = _stack(d, arm, prefix, side, sg, spec)
            lugs += got
            parts.append((spec["name"], refs))
            if sg > 0:
                ring, order, gap = star_order(spec["bolts"], spec["center"])
                info.append({"name": spec["name"], "bolts": len(spec["bolts"]), "ring": ring, "order": order, "gap": gap,
                             "margin": arm.bolt_margin(spec), "grip": spec["s2"] - spec["s1"], "webs": len(spec["webs"])})
        truss[side] = _truss(d, arm, prefix, side, sg, letter)
        # cosse du tendon au bout du talon coudé, et poulie de pied (provisoire : brin de retour de la
        # boucle fermée, à redéfinir avec le pied de mât), entre les flasques
        for key, (sv, hv), r in (("heel", arm.heel(), a["heel_r"]), ("foot", (arm.L - a["foot_offset"], 0.0), a["foot_r"])):
            ym = arm.W(sv) / 2
            _tube(d, prefix, "pulley-{}-{}".format(key, side), "pulley-{}-{}".format(key, side), arm.world(sv, hv, ym - a["pulley_t"] / 2, sg),
                  arm.world(sv, hv, ym + a["pulley_t"] / 2, sg), 2 * r, True)
            _tube(d, prefix, "pin-{}-{}".format(key, side), "pin-{}-{}".format(key, side), arm.world(sv, hv, -arm.cap_t - 1, sg),
                  arm.world(sv, hv, arm.W(sv) + arm.cap_t + 1, sg), a["pulley_pin_d"], True)
    ya = a["panel_inner_y"] + arm.W(0) + arm.rib_r + 2
    yo = a["panel_inner_y"] + arm.W(arm.L) + arm.rib_r + 2
    _tube(d, prefix, "axle", "axle", [0.0, -ya, arm.az], [0.0, ya, arm.az], arm.axle_d, True)
    pv = arm.pivot()
    _tube(d, prefix, "pivot", "pivot", [pv[0], -yo, pv[2]], [pv[0], yo, pv[2]], a["pivot_d"], True)
    return {"rods": rods, "plugs": plugs, "lugs": lugs, "stations": info, "labels": labels, "parts": parts, "truss": truss, "half_width": (ya, yo)}


__all__ = ["Rods", "build", "truss_masses", "RANKS", "dw_arm"]
