# DirtWing — géométrie et construction de la STRUCTURE du bras oscillant (treillis et chapes).
# Module commun : dw03_swingarm.py construit le modèle avec lui, et les études
# (studies/st05_guided_cam.py) construisent la même structure en mémoire pour y essayer les
# lames et les cames. Une seule définition, pour que l'étude valide ce que le modèle construit.
#
# Décisions de Steven (2026-12-21 et 22) :
# - de chaque côté de la roue, deux panneaux de treillis jumeaux (tubes carbone) enchâssent
#   une lame ; le treillis est un U ouvert vers le haut, lames ventre vers le haut ;
# - pas de rails dédiés : membrure haute et membrure INTERMÉDIAIRE de chaque panneau guident
#   les flasques de la came mobile (bande de téflon) ; la membrure intermédiaire renforce le
#   bas du U ;
# - bras conventionnel : la membrure basse reste à `swing_arm_depth` sous la ligne axe de
#   roue - pivot ; la ligne des cames est remontée d'autant qu'il faut (`lift`, calculé) ;
# - le U est deux fois moins haut à l'axe de roue (`swing_axle_height_ratio`), ses deux
#   embases restent parallèles, la membrure haute monte jusqu'à sa hauteur de guidage ;
# - chapes en aluminium MOULÉ, évidées, en deux sous-parties jointes et vissées.
# Choix de Claude, À VALIDER : chaque chape est faite de deux demi-coquilles nervurées, plan de
# joint = plan du panneau. Une demi-coquille : une peau à lumières rondes (noyaux simples au
# moulage, tailles choisies pour enlever le plus de matière en gardant des nervures), une
# nervure de pourtour, des bossages d'axe et de vis qui viennent en appui sur ceux de l'autre
# moitié. Les tubes carbone sont pris (et collés) entre les deux peaux.
# Non dessiné, à porter au plan de moulage : dépouilles (2 deg), congés (R3), ouvertures de la
# paroi au passage des tubes, taraudages. Épaisseurs mini prévues pour un moulage par gravité.
#
# Repère du bras : s de l'axe de roue vers le pivot, h vers le haut du U, compté depuis la
# LIGNE DES CAMES (parallèle à la ligne axe de roue - pivot, `lift` au-dessus).

import math


class Arm:
    """Géométrie du bras, à partir des paramètres swing_* du modèle, de la lame et de la came."""

    def __init__(self, v, blade, cam):
        a = {k[6:]: val for k, val in v.items() if k.startswith("swing_")}
        self.a, self.blade, self.cam, self.az = a, blade, cam, v["wheel_axle_z"]
        self.axle_d = v["wheel_axle_d"]
        t = cam.p["track_t"]
        self.cam_r = cam.r_max + a["cam_flange"]
        self.base = self.cam_r + a["tie_clear"] + a["web_d"] / 2             # membrure basse et fond du U sous la ligne des cames
        self.lift = max(0.0, self.base - a["arm_depth"])                     # ligne des cames au-dessus de la ligne axe - pivot
        self.guide_r = cam.r_draw + a["flange_lip"]                          # rayon du flasque de guidage
        self.rail_h = self.guide_r + a["chord_d"] / 2 - a["flange_overlap"]  # membrures haute et intermédiaire, à +/- rail_h
        self.zone_r = max(self.cam_r, self.guide_r)
        need = self.cam_r + self.axle_d / 2 + 5                              # la came fixe ne doit pas toucher l'axe de roue
        self.s0 = max(a["cam_s0"], math.sqrt(max(0.0, need ** 2 - self.lift ** 2)))
        self.blade_s, self.blade_h = self.s0 - cam.inset, cam.drop           # axe de chape côté roue
        self.chord_rest, self.chord_end = cam.chord[0], cam.chord[-1]
        # réas de passage : assez grands pour que le câble de la came fixe, qui part du dessus
        # de sa piste de tirage, survole la piste de tirage de la came mobile
        need = cam.r_draw + a["cable_d"] + a["pass_clear"]
        self.pass_r = cam.r_draw
        while True:
            self.L = self.s0 + self.chord_rest + self.zone_r + self.pass_r + 5
            span = self.L - self.s0
            if cam.r_draw + (self.pass_r - cam.r_draw) * self.chord_end / span >= need:
                break
            self.pass_r += 0.5
        dz = a["pivot_z"] - self.az
        self.e = (-math.sqrt(self.L ** 2 - dz ** 2) / self.L, dz / self.L)   # pivot DERRIÈRE la roue
        self.n = (self.e[1], -self.e[0])
        self.w_max = blade.w_max
        self.track_y = self.w_max / 2 + a["cam_side_gap"] + t / 2            # pistes, de part et d'autre de la lame
        self.flange_y = self.track_y + t / 2 + a["flange_gap"] + a["flange_t"] / 2
        self.gap = 2 * (self.flange_y + a["flange_t"] / 2 + a["ptfe_t"] + a["guide_play"]) + a["chord_d"]   # entre panneaux jumeaux
        self.bays = max(3, round((self.L - a["lug"]) / a["bay"]))
        self.stations = [a["lug"] + (self.L - a["lug"]) * i / self.bays for i in range(self.bays + 1)]
        want = self.s0 + self.chord_end - self.guide_r                       # début de la course du flasque
        self.s_full = min(self.stations[1:], key=lambda x: abs(x - want))    # nœud de pleine hauteur
        self.panels = [(sg, k, sg * (a["panel_inner_y"] + k * self.gap), ("l" if sg > 0 else "r") + ("o" if k else "i"))
                       for sg in (-1, 1) for k in (0, 1)]

    def top(self, s):
        if s >= self.s_full:
            return self.rail_h
        low = -self.base + self.a["axle_height_ratio"] * (self.rail_h + self.base)
        return low + (self.rail_h - low) * (s - self.stations[0]) / (self.s_full - self.stations[0])

    def bottom(self, s):
        return -self.base

    def world(self, s, h, y):
        h += self.lift                               # h est compté depuis la ligne des cames
        return [s * self.e[0] + h * self.n[0], y, self.az + s * self.e[1] + h * self.n[1]]

    def plane(self, y):
        return {"origin": [self.lift * self.n[0], y, self.az + self.lift * self.n[1]],
                "x_dir": [self.e[0], 0, self.e[1]], "y_dir": [self.n[0], 0, self.n[1]]}

    def lugs(self):
        """Chapes d'un panneau : (nom, contour convexe, alésages [(s, h, rayon)])."""
        st, L, lift, s0 = self.stations, self.L, self.lift, self.s0
        s1 = st[0] + 12
        out = [("lugA", [[-30, -lift - 24], [s1, self.bottom(st[0]) - 12], [s1, self.top(st[0]) + 12], [-30, -lift + 24]],
                [(0, -lift, self.axle_d / 2)]),
               ("lugP", [[L - 14, self.bottom(L) - 12], [L + 26, -lift - 34], [L + 26, 34], [L - 14, self.top(L) + 12]],
                [(L, -lift, self.a["pivot_d"] / 2), (L, 0, self.a["pass_axle_d"] / 2)])]
        if self.top(s0) < 0:                         # l'axe de la came fixe est au-dessus de la membrure haute
            out.append(("lugF", [[s0 - 32, self.top(s0 - 32) - 8], [s0 + 32, self.top(s0 + 32) - 8], [s0 + 16, 16], [s0 - 16, 16]],
                        [(s0, 0, self.cam.p["bore_d"] / 2)]))
        return out


# --- petits outils de géométrie plane ---------------------------------------

def inset(poly, d):
    """Contour convexe décalé de d vers l'intérieur."""
    n = len(poly)
    area = sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n))
    sg = 1 if area > 0 else -1
    lines = []
    for i in range(n):
        (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % n]
        ln = math.hypot(x1 - x0, y1 - y0)
        nx, ny = -sg * (y1 - y0) / ln, sg * (x1 - x0) / ln            # normale intérieure
        lines.append((nx, ny, nx * x0 + ny * y0 + d))
    out = []
    for i in range(n):
        (a1, b1, c1), (a2, b2, c2) = lines[i - 1], lines[i]
        det = a1 * b2 - a2 * b1
        out.append([(c1 * b2 - c2 * b1) / det, (a1 * c2 - a2 * c1) / det])
    return out


def inside(poly, p):
    n = len(poly)
    signs = [(poly[(i + 1) % n][0] - poly[i][0]) * (p[1] - poly[i][1]) - (poly[(i + 1) % n][1] - poly[i][1]) * (p[0] - poly[i][0])
             for i in range(n)]
    return all(x >= 0 for x in signs) or all(x <= 0 for x in signs)


def lug_layout(a, outline, bores):
    """Vis et lumières d'une chape : (centres des vis, lumières [(s, h, rayon)]).
    Lumières : les plus grands cercles possibles, posés un à un, en gardant `lug_rib_w` de
    matière entre deux lumières, et autour des bossages et du pourtour."""
    boss, rib = a["lug_boss"], a["lug_rib_w"]
    screws = [p for p in inset(outline, a["lug_wall"] + a["screw_d"] / 2 + 3)
              if all(math.hypot(p[0] - s, p[1] - h) > r + boss + a["screw_d"] / 2 + 3 for s, h, r in bores)]
    n = len(outline)
    area = sum(outline[i][0] * outline[(i + 1) % n][1] - outline[(i + 1) % n][0] * outline[i][1] for i in range(n))
    sg = 1 if area > 0 else -1
    edges = []
    for i in range(n):
        (x0, y0), (x1, y1) = outline[i], outline[(i + 1) % n]
        ln = math.hypot(x1 - x0, y1 - y0)
        edges.append((-sg * (y1 - y0) / ln, sg * (x1 - x0) / ln, x0, y0))
    keep = [(s, h, r + boss + rib) for s, h, r in bores] + [(p[0], p[1], a["screw_d"] / 2 + 3.15 + rib) for p in screws]
    xs, ys = [p[0] for p in outline], [p[1] for p in outline]
    grid = [(min(xs) + 2 * i, min(ys) + 2 * j) for i in range(int((max(xs) - min(xs)) / 2) + 1)
            for j in range(int((max(ys) - min(ys)) / 2) + 1)]
    windows = []
    while len(windows) < 16:
        best = (0.0, None)
        for x, y in grid:
            r = min(nx * (x - x0) + ny * (y - y0) for nx, ny, x0, y0 in edges) - a["lug_wall"] - rib
            if r <= best[0]:
                continue
            r = min([r] + [math.hypot(x - cx, y - cy) - cr for cx, cy, cr in keep])
            if r > best[0]:
                best = (r, (x, y))
        if best[0] < a["lug_window_min"]:
            break
        r = min(best[0], a["lug_window_max"])
        windows.append((best[1][0], best[1][1], r))
        keep.append((best[1][0], best[1][1], r + rib))
    return screws, windows


# --- construction -------------------------------------------------------------

def _tube(d, prefix, name, body, p, q, dia, first):
    ax = [v - u for u, v in zip(p, q)]
    length = math.sqrt(sum(c * c for c in ax))
    kw = {"operation": "new", "body_name": prefix + body} if first else {"operation": "join", "targets": [prefix + body]}
    d.call("solid.cylinder", name=prefix + name, base=p, axis=ax, diameter=dia, height=length, **kw)
    return length


def _plate(d, arm, prefix, name, body, y, width, outline=None, hole=None, circles=(), first=False):
    """Extrusion centrée sur l'ordonnée y : contour (et contour intérieur), cercles."""
    d.call("sketch.create", name=prefix + name + "-sk", plane=arm.plane(y))
    if outline:
        d.call("sketch.line", closed=True, points=outline)
    if hole:
        d.call("sketch.line", closed=True, points=hole)
    for x, h, r in circles:
        d.call("sketch.circle.center", center=[x, h], radius=r)
    d.call("sketch.finish")
    kw = {"operation": "new", "body_name": prefix + body} if first else {"operation": "join", "targets": [prefix + body]}
    d.call("solid.extrude", sketch=prefix + name + "-sk", distance=width, direction="symmetric", name=prefix + name, **kw)


def build_structure(d, arm, prefix):
    """Treillis carbone (un corps par côté), chapes alu en deux demi-coquilles, axes.
    Retourne les longueurs de tubes {"chord", "web"} et la liste des chapes posées."""
    a, st, n, L, s0 = arm.a, arm.stations, arm.bays, arm.L, arm.s0
    carbon = {"chord": 0.0, "web": 0.0}
    started = set()

    def tube(side, name, p, q, dia, kind):
        body = "truss-" + side
        carbon[kind] += _tube(d, prefix, name, body, p, q, dia, body not in started)
        started.add(body)

    for sg, k, y, tag in arm.panels:
        side = tag[0]
        top = [arm.world(s, arm.top(s), y) for s in st]
        bot = [arm.world(s, arm.bottom(s), y) for s in st]
        mid = [arm.world(s, -arm.rail_h, y) for s in st]
        for i in range(n):
            tube(side, "top-{}{}".format(tag, i), top[i], top[i + 1], a["chord_d"], "chord")
            tube(side, "bot-{}{}".format(tag, i), bot[i], bot[i + 1], a["chord_d"], "chord")
            tube(side, "mid-{}{}".format(tag, i), mid[i], mid[i + 1], a["chord_d"], "chord")
            p, q = (bot[i], top[i + 1]) if i % 2 == 0 else (top[i], bot[i + 1])
            tube(side, "dia-{}{}".format(tag, i), p, q, a["web_d"], "web")
        for i in range(1, n):
            tube(side, "post-{}{}".format(tag, i), bot[i], top[i], a["web_d"], "web")
    for sg in (-1, 1):                               # fond du U : traverses + diagonales en zigzag
        side = "l" if sg > 0 else "r"
        y0, y1 = sg * a["panel_inner_y"], sg * (a["panel_inner_y"] + arm.gap)
        for i in range(n + 1):
            tube(side, "base-{}{}".format(side, i), arm.world(st[i], -arm.base, y0), arm.world(st[i], -arm.base, y1), a["web_d"], "web")
            if i < n:
                ya, yb = (y0, y1) if i % 2 == 0 else (y1, y0)
                tube(side, "zig-{}{}".format(side, i), arm.world(st[i], -arm.base, ya), arm.world(st[i + 1], -arm.base, yb), a["web_d"], "web")

    # chapes : deux demi-coquilles par chape, plan de joint = plan du panneau
    T, skin, wall, boss = a["lug_t"], a["lug_skin"], a["lug_wall"], a["lug_boss"]
    lugs = []
    for name, outline, bores in arm.lugs():
        screws, windows = lug_layout(a, outline, bores)
        lugs.append((name, outline, bores, screws, windows))
        holes = [(s, h, r) for s, h, r in bores] + [(p[0], p[1], a["screw_d"] / 2 + 0.15) for p in screws]
        rings = [(s, h, r + boss) for s, h, r in bores] + [(p[0], p[1], a["screw_d"] / 2 + 3.15) for p in screws]
        for sg, k, y, tag in arm.panels:
            for half, o in (("a", -1), ("b", 1)):
                body = "{}-{}{}".format(name.lower(), tag, half)
                _plate(d, arm, prefix, body + "-skin", body, y + o * (T - skin) / 2, skin, outline=outline,
                       circles=holes + list(windows), first=True)
                depth = skin + a["lug_rib_h"]             # nervure de pourtour, moins haute que la demi-épaisseur
                _plate(d, arm, prefix, body + "-wall", body, y + o * (T - depth) / 2, depth, outline=outline, hole=inset(outline, wall))
                _plate(d, arm, prefix, body + "-boss", body, y + o * T / 4, T / 2, circles=rings + holes)

    # axes : axe de roue, pivot sur la planche, axes des cames fixes, axes des réas de passage
    yo = a["panel_inner_y"] + arm.gap + T / 2
    _tube(d, prefix, "axle", "axle", arm.world(0, -arm.lift, -yo), arm.world(0, -arm.lift, yo), arm.axle_d, True)
    _tube(d, prefix, "pivot", "pivot", arm.world(L, -arm.lift, -yo), arm.world(L, -arm.lift, yo), a["pivot_d"], True)
    for sg in (-1, 1):
        side = "l" if sg > 0 else "r"
        y0, y1 = sg * (a["panel_inner_y"] - T / 2), sg * (a["panel_inner_y"] + arm.gap + T / 2)
        _tube(d, prefix, "pinf-" + side, "pinf-" + side, arm.world(s0, 0, y0), arm.world(s0, 0, y1), arm.cam.p["bore_d"], True)
        _tube(d, prefix, "passaxle-" + side, "passaxle-" + side, arm.world(L, 0, y0), arm.world(L, 0, y1), a["pass_axle_d"], True)
    return carbon, lugs


def section(dia, wall):
    return math.pi * ((dia / 2) ** 2 - (dia / 2 - wall) ** 2)
