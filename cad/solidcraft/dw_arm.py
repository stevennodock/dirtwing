# DirtWing — géométrie et construction de la STRUCTURE du bras oscillant.
#
# 1. BRAS AFFINÉ (classe Slim, build_slim) : c'est le bras du MODÈLE, construit par dw03_swingarm.
#    Décisions de Steven du 2026-12-22 :
#    - le bras oscille dans l'ouverture de la planche ; à compression maximale la roue rentre
#      presque entièrement au-dessus du plan bas de la planche (glisse sur semelle téflon) : bras
#      FIN près de l'axe de roue ; les lames et leurs cames quittent le bras (étude conservée,
#      à reprendre avec le pied de mât) ;
#    - treillis carbone en U avec un longeron supplémentaire à la base, dessus fermé par des
#      traverses ; entraxe 600 mm ; trois positions de l'axe de roue par rapport à la base de la
#      planche : croisière 200 mm dessous (pose dessinée), tendue au niveau, compression maximale
#      345 mm dessus (planche au sol) ;
#    - les tubes sont reliés par des CONNECTEURS numérotés, emmanchés dans les tubes, qui imposent
#      l'angle, collés à la résine et ligaturés au fil kevlar imprégné d'époxy ;
#    - le câble de ressort s'accroche façon tendon d'Achille : une poulie de TALON déportée
#      derrière l'axe de pivot, et une poulie de PIED un peu en avant, avec rappel dans les deux
#      sens ; les platines de pivot les portent ;
#    - chapes d'axe en aluminium moulé, évidées, en deux demi-coquilles jointes et vissées.
#    - (suite) des connecteurs relient aussi les tubes aux platines alu ; chaque connecteur est
#      unique et porte sa référence en relief sur une petite protubérance ; les manchons s'ouvrent
#      en étoile, des pétales qui se referment sur le tube (ils seront résinés et polis) ; les
#      platines alu prolongent les brins carbone : contours arrondis qui enveloppent les
#      connecteurs sur plusieurs centimètres, congés, formes organiques.
#    - (suite) près de l'axe de roue les tubes DÉPASSENT l'axe vers l'avant et ne fusionnent
#      pas : ils restent distincts, côte à côte, et leurs entretoises sont visibles à l'avant.
#    - (suite) les vis des platines ne passent jamais dans un tube ; la platine de pivot enchâsse
#      les tubes sur la même longueur que la platine d'axe (les longerons sont prolongés au-delà
#      du pivot) ; platines à contours creusés, faces bombées, platine d'axe ajourée.
#    Dessiné : une platine = un champ de capsules fondues (gaines des tubes, bossages d'axes,
#    entretoises), dont la ligne de niveau donne le contour et les ajours ; face extérieure
#    bombée par une calotte sphérique.
#    Choix de Claude, À VALIDER : la platine d'axe enserre les quatre longerons au passage de
#    l'axe (ils y entrent et en ressortent) ; panneau intérieur droit et panneau extérieur qui s'écarte vers le
#    pivot ; le longeron de base est une QUILLE, placée sous
#    les deux longerons bas et reliée à eux par des jambes en V (section triangulée) ; mailles de
#    longueurs 1 : 1,5 : 2 ; diamètres des tubes ; pivot à 72,5 mm au-dessus de la base de planche ;
#    rayon de la poulie ; connecteurs creux en polyamide 11.
#    Dessiné : un connecteur = un noyau sphérique, un manchon par tube terminé par des pétales
#    (cônes couchés sur le tube), une protubérance avec la référence en relief. Platines : contour
#    = enveloppe de cercles (axe, connecteurs, languettes le long des tubes), en spline.
#
# 2. BRAS À LAMES (classe Arm, build_structure) : l'ancien bras, qui logeait les lames et les
#    cames. Il ne fait plus partie du modèle ; il sert à l'étude studies/st05_guided_cam.py.
#    Ses décisions d'origine :
#    Module commun : dw03_swingarm.py construit le modèle avec lui, et les études
#    (studies/st05_guided_cam.py) construisent la même structure en mémoire pour y essayer les
#    lames et les cames. Une seule définition, pour que l'étude valide ce que le modèle construit.
#
#    Décisions de Steven (2026-12-21 et 22) :
#    - de chaque côté de la roue, deux panneaux de treillis jumeaux (tubes carbone) enchâssent
#      une lame ; le treillis est un U ouvert vers le haut, lames ventre vers le haut ;
#    - pas de rails dédiés : membrure haute et membrure INTERMÉDIAIRE de chaque panneau guident
#      les flasques de la came mobile (bande de téflon) ; la membrure intermédiaire renforce le
#      bas du U ;
#    - bras conventionnel : la membrure basse reste à `swing_arm_depth` sous la ligne axe de
#      roue - pivot ; la ligne des cames est remontée d'autant qu'il faut (`lift`, calculé) ;
#    - le U est deux fois moins haut à l'axe de roue (`swing_axle_height_ratio`), ses deux
#      embases restent parallèles, la membrure haute monte jusqu'à sa hauteur de guidage ;
#    - chapes en aluminium MOULÉ, évidées, en deux sous-parties jointes et vissées.
#    Choix de Claude, À VALIDER : chaque chape est faite de deux demi-coquilles nervurées, plan de
#    joint = plan du panneau. Une demi-coquille : une peau à lumières rondes (noyaux simples au
#    moulage, tailles choisies pour enlever le plus de matière en gardant des nervures), une
#    nervure de pourtour, des bossages d'axe et de vis qui viennent en appui sur ceux de l'autre
#    moitié. Les tubes carbone sont pris (et collés) entre les deux peaux.
#    Non dessiné, à porter au plan de moulage : dépouilles (2 deg), congés (R3), ouvertures de la
#    paroi au passage des tubes, taraudages. Épaisseurs mini prévues pour un moulage par gravité.
#
#    Repère du bras : s de l'axe de roue vers le pivot, h vers le haut du U, compté depuis la
#    LIGNE DES CAMES (parallèle à la ligne axe de roue - pivot, `lift` au-dessus).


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


def lug_layout(a, outline, bores, screws=None):
    """Vis et lumières d'une chape : (centres des vis, lumières [(s, h, rayon)]).
    Lumières : les plus grands cercles possibles, posés un à un, en gardant `lug_rib_w` de
    matière entre deux lumières, et autour des bossages et du pourtour."""
    boss, rib = a["lug_boss"], a["lug_rib_w"]
    if screws is None:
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


# --- bras affiné ----------------------------------------------------------------

# longueurs des mailles, de l'axe de roue au pivot : la première porte la platine d'axe à section
# constante ; les deux suivantes gardent chaque diagonale de flanc à plus de 15 deg des longerons
BAY_WEIGHTS = [120.0, 165.0, 255.0]
CORE_FILL = 0.55                  # part de matière d'un connecteur creux (parois de 2 mm)
PULLEY_FILL = 0.4                 # part de matière de la poulie évidée (jante + rayons, non dessinés)
SLEEVE_PART = 0.4                 # part cylindrique du manchon, le reste de la ligature est en pétales
TONGUE = 26.0                     # une platine suit chaque longeron sur cette longueur (centre de la languette)


class Slim:
    """Géométrie du bras affiné, à partir des paramètres swing_* du modèle. Pose : croisière."""

    def __init__(self, v):
        a = {k[6:]: val for k, val in v.items() if k.startswith("swing_")}
        self.a, self.az, self.axle_d = a, v["wheel_axle_z"], v["wheel_axle_d"]
        self.L = a["length"]
        dz = a["axle_below_cruise"] + a["pivot_above_base"]
        self.e = (-math.sqrt(self.L ** 2 - dz ** 2) / self.L, dz / self.L)   # pivot DERRIÈRE la roue, au-dessus de l'axe
        self.n = (self.e[1], -self.e[0])
        n = self.bays = len(BAY_WEIGHTS)
        # rang 0 : bout avant des tubes, DEVANT l'axe de roue ; rangs 1 à n : vers le pivot
        self.st = [-a["front"]] + [(self.L - a["tail"]) * sum(BAY_WEIGHTS[:i]) / sum(BAY_WEIGHTS) for i in range(1, n + 1)]
        self.dia = {"chord": a["chord_d"], "web": a["web_d"], "diag": a["diag_d"]}
        self.wall = {"chord": a["chord_wall"], "web": a["web_wall"], "diag": a["diag_wall"]}
        self.hub_r = a["chord_d"] / 2 + a["wrap_t"] + 1                      # noyau sphérique d'un connecteur
        self.sleeve_d = a["chord_d"] + 2 * a["wrap_t"]                       # fourreau plastique d'un longeron dans une platine
        self.lug_a_t = a["w_axle"] + self.sleeve_d + 2 * a["lug_skin"]       # platine d'axe : les deux panneaux entre ses peaux
        self.lug_p_t = self.sleeve_d + 2 * a["lug_skin"]                     # platine de pivot : un panneau entre ses peaux
        self.r_tongue = a["chord_d"] / 2 + a["wrap_t"] + 2                   # la platine autour d'un tube
        g = a["grip"]                                                         # longueur de tube enchâssée, la même aux deux platines
        self.grip_a = (-(g / 2 - 5), g / 2 + 5)                               # platine d'axe : de part et d'autre de l'axe de roue
        self.grip_p = (self.L - (g / 2 + 5), self.L + (g / 2 - 5))            # platine de pivot : les longerons dépassent le pivot
        self.exit = self.grip_a[1] + self.r_tongue
        # COLONNE DE VIS = ENTRETOISE (demande de Steven, 2026-12-22) : les colonnes des deux
        # demi-coquilles viennent en butée au plan de joint, le carbone n'est donc pas écrasé ; chaque
        # colonne mord de 1 mm sur le passage du fourreau, qui y creuse un berceau arrondi.
        self.r_ring = a["screw_d"] / 2 + 3.5                                  # rayon d'une colonne de vis
        self.r_pad = self.r_ring + 1.5                                        # matière de la platine autour d'une colonne
        self.ear = self.sleeve_d / 2 + self.r_ring - 1.0                      # d'un axe de longeron à une vis voisine

    def frac(self, s):
        # section CONSTANTE du rang 0 au rang 1 : les tubes traversent la platine d'axe parallèles
        return max(0.0, s - self.st[1]) / (self.st[-1] - self.st[1])

    def height(self, s):
        return self.a["h_axle"] + (self.a["h_pivot"] - self.a["h_axle"]) * self.frac(s)

    def width(self, s):
        return self.a["w_axle"] + (self.a["w_pivot"] - self.a["w_axle"]) * self.frac(s)

    def world(self, s, h, y):
        return [s * self.e[0] + h * self.n[0], y, self.az + s * self.e[1] + h * self.n[1]]

    def plane(self, y):
        return {"origin": [0, y, self.az], "x_dir": [self.e[0], 0, self.e[1]], "y_dir": [self.n[0], 0, self.n[1]]}

    def pivot(self):
        return self.world(self.L, 0, 0)

    def angle(self, axle_below_base):
        """Inclinaison du bras (deg, positif = la roue monte) pour une position de l'axe sous la base de planche."""
        return -math.degrees(math.asin((axle_below_base + self.a["pivot_above_base"]) / self.L))

    def nodes(self):
        """{nom: (s, h, y compté depuis le panneau intérieur)} pour un côté.
        T dessus, B fond, K quille ; I panneau intérieur, O extérieur ; chiffre = rang (0 = devant l'axe)."""
        out = {}
        for i, s in enumerate(self.st):
            h, w = self.height(s) / 2, self.width(s)
            out.update({"TI%d" % i: (s, h, 0.0), "TO%d" % i: (s, h, w), "BI%d" % i: (s, -h, 0.0),
                        "BO%d" % i: (s, -h, w), "K%d" % i: (s, -h - self.a["keel"], w / 2)})
        return out

    def members(self):
        """(nœud, nœud, 'chord' | 'diag' | 'web') pour un côté."""
        n, m = self.bays, []
        for i in range(n):
            m += [("%s%d" % (tag, i), "%s%d" % (tag, i + 1), "chord") for tag in ("TI", "TO", "BI", "BO", "K")]
        for p in ("I", "O"):                                          # flancs ; la maille de l'axe est triangulée par la platine
            for i in range(1, n):
                m.append((("T%s%d" % (p, i), "B%s%d" % (p, i + 1), "diag") if i % 2 == 0 else ("B%s%d" % (p, i), "T%s%d" % (p, i + 1), "diag")))
            m += [("T%s%d" % (p, i), "B%s%d" % (p, i), "web") for i in range(n + 1)]
        for i in range(n + 1):                                        # entretoises : dessus fermé, jambes en V de la quille
            m += [("TI%d" % i, "TO%d" % i, "web"), ("BI%d" % i, "K%d" % i, "web"), ("K%d" % i, "BO%d" % i, "web")]
        return m

    def root(self, name):
        """Vrai pour un connecteur pris dans une platine de pivot."""
        return name.endswith(str(self.bays)) and not name.startswith("K")

    def connectors(self):
        """[(numéro, nœud, [(vers, type, direction unitaire (s, h, y), longueur du tube)])], un côté."""
        nodes, out = self.nodes(), []
        for name in sorted(nodes, key=lambda k: (nodes[k][0], k)):
            br = []
            for p, q, kind in self.members():
                if name in (p, q):
                    o = nodes[q if p == name else p]
                    u = [x - c for c, x in zip(nodes[name], o)]
                    ln = math.sqrt(sum(x * x for x in u))
                    br.append((q if p == name else p, kind, [x / ln for x in u], ln))
            br.sort(key=lambda t: t[1] != "chord")                    # les longerons d'abord
            out.append((len(out) + 1, name, br))
        return out

    def collars(self):
        """[(numéro, longeron)] : bagues à la sortie arrière de la platine d'axe (à l'avant, les
        connecteurs de bout de tube plongent eux-mêmes dans la platine)."""
        n0 = len(self.nodes())
        return [(n0 + 1 + k, tag) for k, tag in enumerate(("BI", "BO", "TI", "TO"))]

    def flat_members(self):
        """Tous les tubes d'un côté, vus dans le plan du bras : (s1, h1, s2, h2, rayon)."""
        nodes, n = self.nodes(), self.bays
        out = [(nodes[p][0], nodes[p][1], nodes[q][0], nodes[q][1], self.dia[k] / 2) for p, q, k in self.members()]
        hn = nodes["TI%d" % n][1]
        return out + [(self.st[-1], sg * hn, self.grip_p[1], sg * hn, self.dia["chord"] / 2) for sg in (1, -1)]

    def members_3d(self):
        """Tous les tubes d'un côté : ((s, h, y), (s, h, y), rayon), y compté depuis le panneau intérieur."""
        nodes, n = self.nodes(), self.bays
        out = [(nodes[p], nodes[q], self.dia[k] / 2) for p, q, k in self.members()]
        for tag in ("TI", "TO", "BI", "BO"):
            s, h, y = nodes[tag + str(n)]
            out.append(((s, h, y), (self.grip_p[1], h, y), self.dia["chord"] / 2))
        return out

    def lugs(self, sg):
        """Platines d'un côté. Chacune : nom, ordonnée du plan de joint y (et yrel, comptée depuis
        le panneau intérieur), épaisseur t, capsules du champ prims (s1, h1, s2, h2, rayon),
        alésages bores (s, h, r), vis screws (s, h), centre du serrage en étoile, longueur de tube
        enchâssée grip.
        VIS (demande de Steven, 2026-12-22) : réparties AUTOUR de l'axe pour un serrage en étoile,
        et de part et d'autre de chaque longeron, qu'elles pincent dans son connecteur."""
        a, n = self.a, self.bays
        rt, rp, ear = self.r_tongue, self.r_pad, self.ear
        bore_a, bore_p, r_pin = self.axle_d / 2, a["pivot_d"] / 2, a["pulley_pin_d"] / 2
        sf, sr = self.grip_a
        H = lambda s: self.height(s) / 2
        # vis en quinconce le long de chaque longeron : dedans, dehors, dedans, dehors
        pa = [(0.0, 0.0, 0.0, 0.0, bore_a + a["lug_boss"] + 3)]
        pa += [(sf, sgn * H(sf), sr, sgn * H(sr), rt) for sgn in (1, -1)]             # gaines des longerons
        pa.append((sr - 3, -H(sr), sr - 3, H(sr), 4.5))                               # pont arrière, sans vis : il ferme le second ajour
        screws_a = []
        for si in (sf + 6, 24.0):                                                     # dedans : pont entre les deux gaines
            hi = H(si) - ear
            pa.append((si, -hi, si, hi, rp))
            screws_a += [(si, hi), (si, -hi)]
        for se in (-22.0, sr - 12):                                                   # dehors
            pa.append((se, H(se) + ear, se, H(se) + ear, rp))                         # oreille au-dessus du longeron haut
            low = -H(se) - a["keel"] - ear                                            # griffe : la vis passe SOUS la quille
            pa.append((se, -H(se) - rt + 3, se, low, rp))
            screws_a += [(se, H(se) + ear), (se, low)]
        out = [{"name": "luga", "y": sg * (a["panel_inner_y"] + a["w_axle"] / 2), "yrel": a["w_axle"] / 2, "t": self.lug_a_t, "prims": pa,
                "bores": [(0.0, 0.0, bore_a)], "screws": screws_a, "center": (0.0, 0.0), "grip": sr - sf}]
        sa, sb = self.grip_p
        sn, hn = self.st[-1], H(self.st[-1])
        heel, foot = self.L + a["heel_offset"], self.L - a["foot_offset"]             # talon derrière le pivot, pied devant
        inner, outer = (sn + 15, sn + 72), (sn + 44, sb - 8)                          # quinconce le long des longerons
        pp = [(foot, 0.0, heel, 0.0, 7.5),                                            # épine pied - pivot - talon
              (self.L, 0.0, self.L, 0.0, bore_p + a["lug_boss"] + 3), (heel, 0.0, heel, 0.0, r_pin + a["lug_boss"] + 2.5),
              (foot, 0.0, foot, 0.0, r_pin + a["lug_boss"] + 2.5),
              (sn, -hn, sn, hn, 7.0), (inner[1], -hn, inner[1], hn, 5.5)]             # entretoises (la première gaine le montant)
        screws = []
        for sgn in (1, -1):
            pp.append((sa, sgn * hn, sb, sgn * hn, rt))
            for si in inner:
                pp.append((si, sgn * (hn - ear), si, sgn * (hn - ear), rp))
                screws.append((si, sgn * (hn - ear)))
            for se in outer:
                pp.append((se, sgn * (hn + ear), se, sgn * (hn + ear), rp))
                screws.append((se, sgn * (hn + ear)))
        for k, y in (("i", 0.0), ("o", a["w_pivot"])):
            out.append({"name": "lugp" + k, "y": sg * (a["panel_inner_y"] + y), "yrel": y, "t": self.lug_p_t, "prims": pp,
                        "bores": [(self.L, 0.0, bore_p), (heel, 0.0, r_pin), (foot, 0.0, r_pin)], "screws": screws,
                        "center": (self.L, 0.0), "grip": sb - sa})
        return out


def star_order(screws, center):
    """Vis numérotées en tournant autour du centre ; retourne (vis dans l'ordre des numéros,
    ordre de serrage en étoile par numéros, plus grand écart angulaire en degrés)."""
    ring = sorted(screws, key=lambda p: math.atan2(p[1] - center[1], p[0] - center[0]))
    n = len(ring)
    ang = [math.degrees(math.atan2(p[1] - center[1], p[0] - center[0])) for p in ring]
    gap = max((ang[(k + 1) % n] - ang[k]) % 360 for k in range(n))
    order, half = [], (n + 1) // 2
    for k in range(half):                                             # une vis, puis celle d'en face
        order += [k + 1] + ([k + half + 1] if k + half < n else [])
    return ring, order, gap


def screw_margin(arm, spec):
    """Matière mini entre un trou de vis (sur toute l'épaisseur de la platine) et un tube carbone."""
    best = 1e9
    for sx, hx in spec["screws"]:
        for k in range(11):
            y = spec["yrel"] + spec["t"] * (k / 10 - 0.5)
            for p, q, r in arm.members_3d():
                u = [b - c for c, b in zip(p, q)]
                w = [sx - p[0], hx - p[1], y - p[2]]
                qq = sum(x * x for x in u)
                t = max(0.0, min(1.0, sum(x * z for x, z in zip(u, w)) / qq))
                dist = math.sqrt(sum((z - t * x) ** 2 for x, z in zip(u, w)))
                best = min(best, dist - r - arm.a["screw_d"] / 2)
    return best


def seg_dist(x, y, x1, y1, x2, y2):
    dx, dy = x2 - x1, y2 - y1
    q = dx * dx + dy * dy
    t = 0.0 if q == 0 else max(0.0, min(1.0, ((x - x1) * dx + (y - y1) * dy) / q))
    return math.hypot(x - x1 - t * dx, y - y1 - t * dy)


def blob(prims, k=3.0):
    """Champ d'une platine : union fondue de capsules ; négatif dans la matière, proche d'une distance."""
    def f(x, y):
        return -k * math.log(sum(math.exp(-(seg_dist(x, y, x1, y1, x2, y2) - r) / k) for x1, y1, x2, y2, r in prims))
    return f


def contours(f, prims, level, step=1.5, spacing=5.0):
    """Lignes de niveau fermées de f (carrés mobiles), rééchantillonnées, la plus grande d'abord."""
    pad = 12.0
    x0 = min(min(p[0], p[2]) - p[4] for p in prims) - pad
    y0 = min(min(p[1], p[3]) - p[4] for p in prims) - pad
    nx = int((max(max(p[0], p[2]) + p[4] for p in prims) + pad - x0) / step) + 1
    ny = int((max(max(p[1], p[3]) + p[4] for p in prims) + pad - y0) / step) + 1
    v = [[f(x0 + i * step, y0 + j * step) - level for j in range(ny + 1)] for i in range(nx + 1)]
    link = {}

    def join(e1, e2):
        link.setdefault(e1, []).append(e2)
        link.setdefault(e2, []).append(e1)
    for i in range(nx):
        for j in range(ny):
            c = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            e = [(c[0], c[1]), (c[1], c[2]), (c[3], c[2]), (c[0], c[3])]
            cut = [k for k in range(4) if (v[e[k][0][0]][e[k][0][1]] < 0) != (v[e[k][1][0]][e[k][1][1]] < 0)]
            if len(cut) == 2:
                join(e[cut[0]], e[cut[1]])
            elif len(cut) == 4:
                centre = sum(v[q[0]][q[1]] for q in c) / 4
                if (v[i][j] < 0) == (centre < 0):
                    join(e[0], e[1]); join(e[2], e[3])
                else:
                    join(e[0], e[3]); join(e[1], e[2])

    def point(e):
        (i1, j1), (i2, j2) = e
        t = v[i1][j1] / (v[i1][j1] - v[i2][j2])
        return (x0 + (i1 + t * (i2 - i1)) * step, y0 + (j1 + t * (j2 - j1)) * step)
    loops, seen = [], set()
    for start in link:
        if start in seen:
            continue
        loop, prev, cur = [], None, start
        while cur not in seen:
            seen.add(cur)
            loop.append(point(cur))
            nxt = [q for q in link[cur] if q != prev]
            prev, cur = cur, (nxt[0] if nxt else start)
        n = len(loop)
        seglen = [math.hypot(loop[(k + 1) % n][0] - loop[k][0], loop[(k + 1) % n][1] - loop[k][1]) for k in range(n)]
        per = sum(seglen)
        area = abs(sum(loop[k][0] * loop[(k + 1) % n][1] - loop[(k + 1) % n][0] * loop[k][1] for k in range(n))) / 2
        if per < 30 or area < 60:                                     # trop petit pour un ajour de fonderie
            continue
        m, pts, k, acc = max(10, int(round(per / spacing))), [], 0, 0.0
        for q in range(m):                                            # points régulièrement espacés le long de la ligne
            target = per * q / m
            while acc + seglen[k] < target:
                acc += seglen[k]
                k += 1
            t = (target - acc) / seglen[k] if seglen[k] else 0.0
            pts.append([loop[k][0] + t * (loop[(k + 1) % n][0] - loop[k][0]), loop[k][1] + t * (loop[(k + 1) % n][1] - loop[k][1])])
        loops.append((area, pts))
    return [pts for _, pts in sorted(loops, key=lambda t: -t[0])]


def pack_windows(a, f, prims, keep_circles, keep_segs):
    """Lumières rondes dans les grandes plages de peau : jamais sur un tube, un bossage ou une paroi."""
    xs = [p[0] for p in prims] + [p[2] for p in prims]
    ys = [p[1] for p in prims] + [p[3] for p in prims]
    cand = []
    x = min(xs)
    while x <= max(xs):
        y = min(ys)
        while y <= max(ys):
            r = min(-f(x, y) - a["lug_wall"] - 1.5, a["lug_window_max"])
            r = min([r] + [math.hypot(x - cx, y - cy) - cr - a["lug_rib_w"] for cx, cy, cr in keep_circles])
            r = min([r] + [seg_dist(x, y, x1, y1, x2, y2) - sr - 3.0 for x1, y1, x2, y2, sr in keep_segs])
            if r >= a["lug_window_min"]:
                cand.append((r, x, y))
            y += 2.0
        x += 2.0
    out = []
    for r, x, y in sorted(cand, reverse=True):
        r = min([r] + [math.hypot(x - wx, y - wy) - wr - a["lug_rib_w"] for wx, wy, wr in out])
        if r >= a["lug_window_min"]:
            out.append((x, y, r))
    return out


def angle_between(u, w):
    return math.degrees(math.acos(max(-1.0, min(1.0, sum(x * y for x, y in zip(u, w))))))


def _spline_plate(d, arm, prefix, name, body, y, width, loops=(), circles=(), op="join"):
    """Extrusion centrée sur l'ordonnée y : contours en splines fermées (pair / impair), cercles."""
    d.call("sketch.create", name=prefix + name + "-sk", plane=arm.plane(y))
    for pts in loops:
        d.call("sketch.spline.fit_point", points=pts, periodic=True)
    for x, h, r in circles:
        d.call("sketch.circle.center", center=[x, h], radius=r)
    d.call("sketch.finish")
    kw = {"operation": "new", "body_name": prefix + body} if op == "new" else {"operation": op, "targets": [prefix + body]}
    d.call("solid.extrude", sketch=prefix + name + "-sk", distance=width, direction="symmetric", name=prefix + name, **kw)


def _organic_half(d, arm, prefix, body, spec, o, levels, windows):
    """Une demi-coquille de platine : peau ajourée, nervure de pourtour, bossages, congé,
    face extérieure bombée, puis perçages (axes, vis, lumières) hors des tubes."""
    a, y, T = arm.a, spec["y"], spec["t"]
    skin, depth, bulge = a["lug_skin"], a["lug_skin"] + a["lug_rib_h"], a["lug_bulge"]
    outer = levels[0][0]
    holes = list(spec["bores"]) + [(p[0], p[1], a["screw_d"] / 2 + 0.15) for p in spec["screws"]]
    rings = [(s, h, r + a["lug_boss"]) for s, h, r in spec["bores"]] + [(p[0], p[1], arm.r_ring) for p in spec["screws"]]
    _spline_plate(d, arm, prefix, body + "-skin", body, y + o * (T - skin) / 2, skin, loops=levels[0], op="new")
    _spline_plate(d, arm, prefix, body + "-wall", body, y + o * (T - depth) / 2, depth, loops=levels[0] + levels[1])
    _spline_plate(d, arm, prefix, body + "-boss", body, y + o * T / 4, T / 2, circles=rings)
    d.call("solid.fillet", name=prefix + body + "-fillet", edges=[arm.world(outer[0][0], outer[0][1], y + o * T / 2)], radius=a["lug_fillet"])
    # face bombée : un prisme en retrait du congé, limité par une grande sphère, puis uni à la coquille
    cs = (min(p[0] for p in outer) + max(p[0] for p in outer)) / 2
    ch = (min(p[1] for p in outer) + max(p[1] for p in outer)) / 2
    rho = max(math.hypot(p[0] - cs, p[1] - ch) for p in outer) + 1
    R = rho * rho / (2 * (bulge - 0.3))
    _spline_plate(d, arm, prefix, body + "-dome", body + "-dome", y + o * (T / 2 + bulge / 2 - 0.25), bulge + 0.5, loops=levels[2], op="new")
    d.call("solid.sphere", name=prefix + body + "-domecap", center=arm.world(cs, ch, y + o * (T / 2 + bulge - R)), diameter=2 * R,
           operation="intersect", targets=[prefix + body + "-dome"])
    d.call("solid.combine", name=prefix + body + "-domejoin", operation="join", target=prefix + body, tools=[prefix + body + "-dome"])
    _spline_plate(d, arm, prefix, body + "-holes", body, y + o * (T / 4 + bulge / 2), T / 2 + bulge + 2, circles=holes + list(windows), op="cut")


def _cross(u, w):
    return [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]]


def _unit(u):
    ln = math.sqrt(sum(x * x for x in u))
    return [x / ln for x in u]


def _sleeve(d, a, prefix, body, tag, k, c0, u, dd, sleeve, petal, first=False):
    """Manchon d'un connecteur sur un tube : un fût, puis des pétales (cônes couchés sur le tube,
    larges au fût, qui meurent sur le carbone) : la forme en étoile de la ligature résinée."""
    p_end = [c + x * sleeve for c, x in zip(c0, u)]
    _tube(d, prefix, "{}-s{}".format(tag, k), body, c0, p_end, dd + 2 * a["wrap_t"], first)
    w1 = _unit(_cross(u, [0.0, 1.0, 0.0]) if abs(u[1]) < 0.9 else _cross(u, [1.0, 0.0, 0.0]))
    w2 = _cross(u, w1)
    count = 5 if dd >= 12 else 4
    b = max(0.3 * dd, a["wrap_t"] + 1.5)
    for j in range(count):
        t = 2 * math.pi * (j + 0.5) / count
        rad = [math.cos(t) * x + math.sin(t) * y for x, y in zip(w1, w2)]
        base = [q + r * (dd / 2 + a["wrap_t"] - b) for q, r in zip(p_end, rad)]
        tip = [q + x * petal + r * dd / 2 for q, x, r in zip(p_end, u, rad)]
        axis = [t2 - b2 for b2, t2 in zip(base, tip)]
        d.call("solid.cone", name="{}{}-p{}{}".format(prefix, tag, k, j), base=base, axis=axis, radius=b, top_radius=0.15,
               height=math.sqrt(sum(x * x for x in axis)), operation="join", targets=[prefix + body])


def _label(d, a, arm, prefix, body, tag, at, pdir, reach, label):
    """Protubérance et référence en relief, lue le long du bras."""
    ex = [arm.e[0], 0.0, arm.e[1]]
    top = [c + x * reach for c, x in zip(at, pdir)]
    _tube(d, prefix, tag + "-pad", body, at, top, a["pad_d"], False)
    d.call("sketch.create", name=prefix + tag + "-tx-sk", plane={"origin": top, "x_dir": ex, "y_dir": _cross(pdir, ex)})
    d.call("sketch.text", text=label, at=[0, -a["text_h"] / 2], height=a["text_h"], align="center")
    d.call("sketch.finish")
    d.call("solid.extrude", sketch=prefix + tag + "-tx-sk", distance=a["text_relief"], direction="positive",
           operation="join", targets=[prefix + body], name=prefix + tag + "-tx")


def build_slim(d, arm, prefix):
    """Treillis (un corps par côté), connecteurs (un corps chacun), platines, poulies, axes.
    Retourne {"carbon", "ends", "lugs", "fillets", "labels"}."""
    a, nodes, members = arm.a, arm.nodes(), arm.members()
    carbon, ends = {"chord": 0.0, "web": 0.0, "diag": 0.0}, {"chord": 0, "web": 0, "diag": 0}
    lug_info, fillets, labels, sleeves, locks = [], 0, [], 0.0, []
    up = [arm.n[0], 0.0, arm.n[1]]
    for sg, side, letter in ((1, "l", "G"), (-1, "r", "D")):
        def pos(name):
            s, h, y = nodes[name]
            return arm.world(s, h, sg * (a["panel_inner_y"] + y))
        first = True
        for p, q, kind in members:
            carbon[kind] += _tube(d, prefix, "t-{}-{}-{}".format(side, p.lower(), q.lower()), "truss-" + side, pos(p), pos(q), arm.dia[kind], first)
            first = False
        for num, name, branches in arm.connectors():
            body, c0, root = "conn-{}-{:02d}".format(side, num), pos(name), arm.root(name)
            tag = "c-{}-{:02d}".format(side, num)
            d.call("solid.sphere", name=prefix + tag + "-hub", body_name=prefix + body, center=c0,
                   diameter=a["chord_d"] + 2 * a["wrap_t"] if root else 2 * arm.hub_r, operation="new")
            pad_at, pad_reach = c0, arm.hub_r + a["pad_h"]
            for k, (to, kind, _, length) in enumerate(branches):
                u = _unit([x - c for c, x in zip(c0, pos(to))])
                hub = a["root_hub"] if root and kind == "chord" else a["hub"]
                reach = min(hub + a["wrap_len"], 0.45 * length)       # deux connecteurs ne se touchent pas sur un tube court
                sleeve = max(reach - (1 - SLEEVE_PART) * a["wrap_len"], 0.5 * reach)
                _sleeve(d, a, prefix, body, tag, k, c0, u, arm.dia[kind], sleeve, reach - sleeve)
                ends[kind] += 1
                if root and k == 0:                                   # référence portée par le manchon, au-delà de la platine
                    pad_at = [c + x * (hub + 2) for c, x in zip(c0, u)]
                    pad_reach = arm.dia[kind] / 2 + a["wrap_t"] + a["pad_h"]
            pdir = [-x for x in up] if name.startswith("K") else [0.0, sg * (1.0 if "O" in name else -1.0), 0.0]
            label = "{}-{:02d}".format(letter, num)
            _label(d, a, arm, prefix, body, tag, pad_at, pdir, pad_reach, label)
            labels.append((label, name))
        for num, chord in arm.collars():                              # bagues à la sortie arrière de la platine d'axe
            body, tag = "conn-{}-{:02d}".format(side, num), "c-{}-{:02d}".format(side, num)
            p0, p1 = pos(chord + "0"), pos(chord + "1")
            u = _unit([x - c for c, x in zip(p0, p1)])
            at = lambda sv: [c + (x - c) * (sv - arm.st[0]) / (arm.st[1] - arm.st[0]) for c, x in zip(p0, p1)]
            # fourreau : il habille le longeron sur toute la traversée de la platine, qui serre sur lui
            _sleeve(d, a, prefix, body, tag, 0, at(arm.grip_a[0]), u, a["chord_d"], arm.exit + 9 - arm.grip_a[0],
                    (1 - SLEEVE_PART) * a["wrap_len"], first=True)
            ends["chord"] += 1
            sleeves += arm.exit + 9 - arm.grip_a[0]
            label = "{}-{:02d}".format(letter, num)
            _label(d, a, arm, prefix, body, tag, at(arm.exit + 7.5), [0.0, sg * (1.0 if "O" in chord else -1.0), 0.0],
                   a["chord_d"] / 2 + a["wrap_t"] + a["pad_h"], label)
            labels.append((label, chord + " sortie de platine"))
        hn = nodes["TI%d" % arm.bays][1]                                 # longerons prolongés au-delà du pivot, dans les platines
        for tag in ("TI", "TO", "BI", "BO"):
            s0, h0, y0 = nodes[tag + str(arm.bays)]
            end = arm.world(arm.grip_p[1] - 3, h0, sg * (a["panel_inner_y"] + y0))
            carbon["chord"] += _tube(d, prefix, "t-{}-{}-stub".format(side, tag.lower()), "truss-" + side, pos(tag + str(arm.bays)),
                                     end, arm.dia["chord"], False)
            num = next(k for k, name, _ in arm.connectors() if name == tag + str(arm.bays))
            sleeves += _tube(d, prefix, "c-{}-{:02d}-stub".format(side, num), "conn-{}-{:02d}".format(side, num), pos(tag + str(arm.bays)),
                             end, arm.sleeve_d, False)                 # le connecteur de pied habille le longeron dans la platine
        # entretoises de verrouillage (demande de Steven, 2026-12-22) : entre les deux fourreaux de
        # chaque paire de longerons, à berceaux arrondis ; le vissage de la platine d'axe pince
        # peau - fourreau - entretoise - fourreau - peau. Deux par paire, devant et derrière l'axe.
        ya, hb = sg * (a["panel_inner_y"] + a["w_axle"] / 2), a["lock_w"] / 2
        clear = arm.axle_d / 2 + a["lug_boss"] + 3.5
        for tb, sgn in (("t", 1), ("b", -1)):
            hc = sgn * arm.height(0) / 2
            for fr, (sx1, sx2) in (("f", (arm.grip_a[0] + 4, -clear)), ("r", (clear, arm.grip_a[1] - 4))):
                body = "lock-{}-{}{}".format(side, tb, fr)
                d.call("sketch.create", name=prefix + body + "-sk", plane=arm.plane(ya))
                d.call("sketch.line", points=[[sx1, hc - hb], [sx2, hc - hb], [sx2, hc + hb], [sx1, hc + hb]], closed=True)
                d.call("sketch.finish")
                d.call("solid.extrude", sketch=prefix + body + "-sk", distance=a["w_axle"], direction="symmetric", name=prefix + body,
                       operation="new", body_name=prefix + body)
                for k, yy in enumerate((0.0, a["w_axle"])):             # berceaux : au rayon du fourreau
                    p0 = arm.world(sx1 - 5, hc, sg * (a["panel_inner_y"] + yy))
                    p1 = arm.world(sx2 + 5, hc, sg * (a["panel_inner_y"] + yy))
                    d.call("solid.cylinder", name="{}{}-cradle{}".format(prefix, body, k), base=p0, axis=[q - c for c, q in zip(p0, p1)],
                           diameter=arm.sleeve_d, height=sx2 - sx1 + 10, operation="cut", targets=[prefix + body])
                locks.append(body)
        flat = arm.flat_members()
        for spec in arm.lugs(sg):
            f = blob(spec["prims"])
            levels = [contours(f, spec["prims"], lv) for lv in (0.0, -a["lug_wall"], -a["lug_fillet"] - 0.8)]
            keep = [(s, h, r + a["lug_boss"]) for s, h, r in spec["bores"]] + [(p[0], p[1], arm.r_ring) for p in spec["screws"]]
            windows = pack_windows(a, f, spec["prims"], keep, flat)
            if sg > 0:
                outer = levels[0][0]
                area = abs(sum(outer[k][0] * outer[(k + 1) % len(outer)][1] - outer[(k + 1) % len(outer)][0] * outer[k][1] for k in range(len(outer)))) / 2
                ring, order, gap = star_order(spec["screws"], spec["center"])
                lug_info.append({"name": spec["name"], "area": area, "t": spec["t"], "screws": len(spec["screws"]), "windows": len(windows),
                                 "openings": len(levels[0]) - 1, "screw_margin": screw_margin(arm, spec), "grip": spec["grip"],
                                 "ring": ring, "order": order, "gap": gap})
            for half, o in (("a", -1), ("b", 1)):
                _organic_half(d, arm, prefix, "{}-{}{}".format(spec["name"], side, half), spec, o, levels, windows)
                fillets += 1
            # passages : la platine est creusée au diamètre des fourreaux et des manchons qui la traversent
            halves = [prefix + "{}-{}{}".format(spec["name"], side, half) for half in "ab"]
            runs = []
            if spec["name"] == "luga":
                for tag in ("TI", "TO", "BI", "BO"):
                    s0, h0, y0 = nodes[tag + "0"]
                    runs.append(((arm.grip_a[0] - 15, h0, y0), (arm.exit + 15, h0, y0), arm.sleeve_d))
            else:
                for _, name, branches in arm.connectors():
                    if arm.root(name) and abs(nodes[name][2] - spec["yrel"]) < 1e-6:
                        s0, h0, y0 = nodes[name]
                        runs.append(((s0, h0, y0), (arm.grip_p[1] + 15, h0, y0), arm.sleeve_d))
                        for to, kind, u, length in branches:
                            reach = min(0.45 * length, 45.0)
                            runs.append(((s0, h0, y0), (s0 + u[0] * reach, h0 + u[1] * reach, y0 + u[2] * reach), arm.dia[kind] + 2 * a["wrap_t"]))
            for k, (p0, p1, dd) in enumerate(runs):
                w0, w1 = (arm.world(q[0], q[1], sg * (a["panel_inner_y"] + q[2])) for q in (p0, p1))
                ax = [q - c for c, q in zip(w0, w1)]
                d.call("solid.cylinder", name="{}{}-{}-pass{}".format(prefix, spec["name"], side, k), base=w0, axis=ax, diameter=dd + 0.4,
                       height=math.sqrt(sum(x * x for x in ax)), operation="cut", targets=halves)
        yh = sg * (a["panel_inner_y"] + a["w_pivot"] / 2)                # poulies de talon et de pied, entre les deux platines de pivot
        y1, y2 = sg * (a["panel_inner_y"] - arm.lug_p_t / 2), sg * (a["panel_inner_y"] + a["w_pivot"] + arm.lug_p_t / 2)
        for key, sv, r in (("heel", arm.L + a["heel_offset"], a["heel_r"]), ("foot", arm.L - a["foot_offset"], a["foot_r"])):
            _tube(d, prefix, "pulley-{}-{}".format(key, side), "pulley-{}-{}".format(key, side), arm.world(sv, 0, yh - a["pulley_t"] / 2),
                  arm.world(sv, 0, yh + a["pulley_t"] / 2), 2 * r, True)
            _tube(d, prefix, "pin-{}-{}".format(key, side), "pin-{}-{}".format(key, side), arm.world(sv, 0, y1), arm.world(sv, 0, y2), a["pulley_pin_d"], True)
    yo = a["panel_inner_y"] + a["w_pivot"] + arm.lug_p_t / 2
    ya = a["panel_inner_y"] + a["w_axle"] / 2 + arm.lug_a_t / 2
    _tube(d, prefix, "axle", "axle", arm.world(0, 0, -ya), arm.world(0, 0, ya), arm.axle_d, True)
    _tube(d, prefix, "pivot", "pivot", arm.world(arm.L, 0, -yo), arm.world(arm.L, 0, yo), a["pivot_d"], True)
    return {"carbon": carbon, "ends": ends, "lugs": lug_info, "fillets": fillets, "labels": labels, "sleeves": sleeves, "locks": locks}


def slim_masses(arm, built, rho_carbon=1.6e-3, rho_core=1.03e-3, rho_wrap=1.35e-3):
    """Masses calculées (g) : carbone, noyaux de connecteurs (polyamide 11), ligatures kevlar / époxy."""
    a, out = arm.a, {"carbon": 0.0, "cores": 0.0, "wraps": 0.0}
    for kind, length in built["carbon"].items():
        dd, inner = arm.dia[kind], arm.dia[kind] - 2 * arm.wall[kind]
        out["carbon"] += length * section(dd, arm.wall[kind]) * rho_carbon
        out["cores"] += built["ends"][kind] * (math.pi * inner ** 2 / 4 * a["spigot"] * inner + math.pi * dd ** 2 / 4 * a["hub"]) * CORE_FILL * rho_core
        out["wraps"] += built["ends"][kind] * math.pi * (dd + a["wrap_t"]) * a["wrap_t"] * a["wrap_len"] * rho_wrap
    dd = arm.dia["chord"]                                               # fourreaux dans les platines
    out["cores"] += built["sleeves"] * math.pi * (arm.sleeve_d ** 2 - dd ** 2) / 4 * rho_core
    return out
