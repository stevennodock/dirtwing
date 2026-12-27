# DirtWing / SolidCraft — ÉTUDE : bras oscillant AFFINÉ, sans lames ni cames (PAS le modèle).
# Usage : py -3.13 cad/solidcraft/studies/st06_slim_arm.py
#
# Décidé par Steven le 2026-12-22 :
# - le bras oscille dans l'ouverture de la planche ; à compression maximale la roue rentre presque
#   entièrement au-dessus du plan bas de la planche (glisse sur le sable, semelle téflon) : il faut
#   des bras FINS près de l'axe de roue ;
# - les lames et leurs cames quittent le bras : l'étude de compression (st03 à st05, dw_blade,
#   dw_cam) est conservée et sera reprise à la spécification du pied de mât ;
# - le bras reste un treillis carbone en U, avec un longeron supplémentaire à la base du U ;
# - les tubes sont reliés par des CONNECTEURS emmanchés dans les tubes, qui imposent l'angle,
#   collés à la résine et ligaturés au fil kevlar imprégné d'époxy (comme les poupées d'un arc) ;
#   chaque connecteur est numéroté.
# - (2026-12-22, suite) bras de 600 mm d'entraxe ; trois positions de l'axe de roue par rapport à
#   la base de la planche : croisière 200 mm dessous, tendue au niveau, compression maximale
#   345 mm dessus (planche au sol) ; on garde les deux lames existantes : la semelle téflon et
#   l'aile absorbent une partie du choc.
# - (suite) le dessus du U est FERMÉ par des traverses ; les chevrons du fond, trop fermés pour
#   un connecteur, sont supprimés ; optimiser le rapport robustesse / légèreté.
# La pose dessinée est la CROISIÈRE (position 1).
# Optimisation retenue par Claude, À VALIDER : trois mailles au lieu de quatre (moins de nœuds),
# diagonales sur le dessus là où leur angle dépasse 15 deg (le caisson fermé reprend la torsion),
# connecteurs creux. Les diamètres restent ceux du premier jet : ce sont les COLLAGES qui limitent,
# pas les tubes (voir l'estimation imprimée) ; les diagonales de flanc passent à 10 mm et les
# mailles s'allongent vers le pivot, comme la hauteur du U, pour garder des angles constructibles.
# - (suite) accroche du câble de ressort : une came arrondie, comme un tendon d'Achille sur un
#   talon. Ici : un TALON en secteur de disque centré sur le pivot, un par côté, pris entre les
#   deux chapes de pivot ; le câble s'y enroule, son bras de levier reste constant sur tout le
#   débattement. Rayon et orientation sont des HYPOTHÈSES tant que le trajet du câble vers le
#   pied de mât n'est pas défini.
# - (suite, précision de Steven) avec un rappel dans les DEUX sens : donc une POULIE complète,
#   centrée sur le pivot et solidaire du bras ; un brin de câble tire dans chaque sens
#   (compression et rappel). Le secteur est remplacé par un disque.
# Choix de Claude, À VALIDER (table SLIM) : pivot à 72,5 mm au-dessus de la base de la planche
# (débattement symétrique autour de l'horizontale), sections, diamètres des tubes,
# panneau intérieur droit et panneau extérieur qui s'écarte vers le pivot, les cinq longerons
# qui se rejoignent dans une chape alu moulée à l'axe de roue, connecteurs en polyamide 11.
# Ce script ouvre le modèle enregistré (roue), construit en mémoire, mesure, écrit des captures
# et la nomenclature des connecteurs dans model/, et N'ENREGISTRE RIEN.

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import dw_arm  # noqa: E402
import dw_common as dw  # noqa: E402

SLIM = {   # mm
    "length": 600.0,          # entraxe axe de roue - pivot               DÉCISION Steven 2026-12-22
    "axle_below_cruise": 200.0,    # axe de roue sous la base de planche, en croisière     DÉCISION Steven
    "axle_below_tense": 0.0,       # idem, position tendue après le let-off                DÉCISION Steven
    "pivot_above_base": 72.5,      # pivot au-dessus de la base de planche                 CHOIX Claude
    "bays": 3,                # mailles
    "min_angle": 25.0,        # angle mini entre deux tubes d'un même connecteur (deg)
    "core_fill": 0.55,        # part de matière d'un connecteur creux (parois de 2 mm)
    "bond_shear": 10.0,       # cisaillement admissible d'un collage époxy tube / connecteur (MPa)   TYPIQUE, prudent
    "impact_g": 3.0,          # pointe d'effort à la roue, monowheel SEULE au contact, en poids (120 kg)
    "lug": 45.0,              # de l'axe de roue au premier nœud
    "tail": 30.0,             # du dernier nœud au pivot
    "h_axle": 40.0, "h_pivot": 110.0,     # hauteur du U (entre axes de membrures) à l'axe, au pivot
    "w_pivot": 70.0,          # largeur du U au pivot ; nulle à l'axe de roue (les panneaux s'y rejoignent)
    "panel_inner_y": 92.0,    # plan du panneau intérieur, droit
    "chord_d": 14.0, "chord_wall": 1.5,   # les cinq longerons
    "web_d": 8.0, "web_wall": 1.0,        # montants, traverses, diagonale du dessus
    "diag_d": 10.0, "diag_wall": 1.0,     # diagonales de flanc (les plus chargées)
    "bay_weights": [1.0, 1.5, 2.0],       # longueurs relatives des mailles, de l'axe de roue au pivot
    "heel_r": 95.0,           # rayon du talon d'accroche du câble (190 pour un câble direct, 95 avec un mouflage 2:1)
    "heel_t": 12.0,           # épaisseur du talon
    "heel_fill": 0.4,         # part de matière de la poulie évidée (jante + rayons, non dessinés)
    "pivot_d": 20.0,
    "hub": 14.0,              # du centre d'un nœud au bout des tubes
    "spigot": 2.0,            # longueur d'emmanchement, en diamètres intérieurs du tube
    "wrap_len": 22.0,         # longueur ligaturée sur chaque tube
    "wrap_t": 1.5,            # épaisseur de la ligature kevlar / époxy
    # chapes alu moulées, en deux demi-coquilles (mêmes règles que dw_arm)
    "lug_t": 20.0, "lug_skin": 3.0, "lug_wall": 4.0, "lug_boss": 6.0, "lug_rib_h": 3.0, "lug_rib_w": 5.0,
    "lug_window_min": 5.0, "lug_window_max": 30.0, "screw_d": 5.0,
}
RHO_CARBON, RHO_ALU, RHO_PA11, RHO_WRAP = 1.6e-3, 2.7e-3, 1.03e-3, 1.35e-3      # g/mm3
PREFIX = "st-slim-"
WHEEL = ["dw-wheel-tire", "dw-wheel-rim", "dw-wheel-spokes"]


class Slim:
    def __init__(self, v, a):
        self.a, self.az, self.axle_d = a, v["wheel_axle_z"], v["wheel_axle_d"]
        self.L = a["length"]
        dz = a["axle_below_cruise"] + a["pivot_above_base"]          # pose dessinée : croisière
        self.e = (-math.sqrt(self.L ** 2 - dz ** 2) / self.L, dz / self.L)
        self.n = (self.e[1], -self.e[0])
        n = a["bays"]
        wts = a["bay_weights"]
        self.st = [a["lug"] + (self.L - a["tail"] - a["lug"]) * sum(wts[:i]) / sum(wts) for i in range(n + 1)]

    def frac(self, s):
        return (s - self.st[0]) / (self.st[-1] - self.st[0])

    def height(self, s):
        return self.a["h_axle"] + (self.a["h_pivot"] - self.a["h_axle"]) * self.frac(s)

    def width(self, s):
        return self.a["w_pivot"] * self.frac(s)

    def world(self, s, h, y):
        return [s * self.e[0] + h * self.n[0], y, self.az + s * self.e[1] + h * self.n[1]]

    def plane(self, y):
        return {"origin": [0, y, self.az], "x_dir": [self.e[0], 0, self.e[1]], "y_dir": [self.n[0], 0, self.n[1]]}

    def nodes(self):
        """{nom: (s, h, y local)} pour un côté ; y local compté depuis le panneau intérieur."""
        out = {"T0": (self.st[0], self.height(self.st[0]) / 2, 0.0), "B0": (self.st[0], -self.height(self.st[0]) / 2, 0.0)}
        for i, s in enumerate(self.st[1:], 1):
            h, w = self.height(s) / 2, self.width(s)
            out.update({"TI%d" % i: (s, h, 0.0), "TO%d" % i: (s, h, w), "BI%d" % i: (s, -h, 0.0),
                        "BO%d" % i: (s, -h, w), "BC%d" % i: (s, -h, w / 2)})
        return out

    def members(self):
        """(nœud, nœud, 'chord' ou 'web') pour un côté."""
        n, m = self.a["bays"], []
        for tag in ("TI", "TO"):
            m.append(("T0", tag + "1", "chord"))
        for tag in ("BI", "BO", "BC"):
            m.append(("B0", tag + "1", "chord"))
        for i in range(1, n):
            for tag in ("TI", "TO", "BI", "BO", "BC"):
                m.append(("%s%d" % (tag, i), "%s%d" % (tag, i + 1), "chord"))
            ds = self.st[i + 1] - self.st[i]                       # diagonale du dessus, si son angle est constructible
            if math.degrees(math.atan(self.width(self.st[i + 1]) / ds)) >= self.a["min_angle"]:
                m.append((("TI%d" % i, "TO%d" % (i + 1), "web") if i % 2 else ("TO%d" % i, "TI%d" % (i + 1), "web")))
        for p in ("I", "O"):                                          # flancs : diagonales alternées et montants
            m.append(("B0", "T%s1" % p, "diag"))
            for i in range(1, n):
                m.append((("T%s%d" % (p, i), "B%s%d" % (p, i + 1), "diag") if i % 2 else ("B%s%d" % (p, i), "T%s%d" % (p, i + 1), "diag")))
            for i in range(1, n + 1):
                m.append(("T%s%d" % (p, i), "B%s%d" % (p, i), "web"))
        for i in range(1, n + 1):                                     # traverses du dessus : le U est fermé
            m.append(("TI%d" % i, "TO%d" % i, "web"))
        for i in range(1, n + 1):                                     # traverses du fond, par le longeron central
            m.append(("BI%d" % i, "BC%d" % i, "web"))
            m.append(("BC%d" % i, "BO%d" % i, "web"))
        return m


def cyl(d, name, body, p, q, dia, first):
    ax = [v - u for u, v in zip(p, q)]
    length = math.sqrt(sum(c * c for c in ax))
    kw = {"operation": "new", "body_name": PREFIX + body} if first else {"operation": "join", "targets": [PREFIX + body]}
    d.call("solid.cylinder", name=PREFIX + name, base=p, axis=ax, diameter=dia, height=length, **kw)
    return length


def hits(d, bodies, against):
    r = d.call("inspect.interference", bodies=bodies, against=against)
    return [(i["a"], i["b"], round(i["volume_mm3"])) for i in r["interferences"] if i["volume_mm3"] > 1]


def main():
    a = SLIM
    with dw.open_model() as d:
        v = dw.values(d)
        dw.delete_features(d, PREFIX)
        arm = Slim(v, a)
        nodes, members = arm.nodes(), arm.members()
        carbon = {"chord": 0.0, "web": 0.0, "diag": 0.0}
        dia = {"chord": a["chord_d"], "web": a["web_d"], "diag": a["diag_d"]}
        wall = {"chord": a["chord_wall"], "web": a["web_wall"], "diag": a["diag_wall"]}
        table, m_core, m_wrap, count = [], 0.0, 0.0, 0
        for sg, side in ((1, "G"), (-1, "D")):
            def pos(name):
                s, h, y = nodes[name]
                return arm.world(s, h, sg * (a["panel_inner_y"] + y))
            first = True
            for p, q, kind in members:
                carbon[kind] += cyl(d, "t-{}-{}-{}".format(side, p, q), "truss-" + side, pos(p), pos(q), dia[kind], first)
                first = False
            # connecteurs : un par nœud, sauf les deux nœuds pris dans la chape d'axe de roue
            num = 0
            for name in sorted(nodes, key=lambda k: (nodes[k][0], k)):
                if name in ("T0", "B0"):
                    continue
                num += 1
                c0, branches, first = pos(name), [], True
                for p, q, kind in members:
                    if name not in (p, q):
                        continue
                    other = pos(q if p == name else p)
                    u = [o - c for c, o in zip(c0, other)]
                    ln = math.sqrt(sum(x * x for x in u))
                    u = [x / ln for x in u]
                    end = [c + x * (a["hub"] + a["wrap_len"]) for c, x in zip(c0, u)]
                    cyl(d, "c-{}-{}-{}".format(side, name, len(branches)), "conn-{}-{:02d}".format(side, num), c0, end,
                        dia[kind] + 2 * a["wrap_t"], first)
                    first = False
                    branches.append((q if p == name else p, kind, u))
                    inner = dia[kind] - 2 * wall[kind]
                    m_core += (math.pi * inner ** 2 / 4 * a["spigot"] * inner + math.pi * dia[kind] ** 2 / 4 * a["hub"]) * a["core_fill"] * RHO_PA11
                    m_wrap += math.pi * (dia[kind] + a["wrap_t"]) * a["wrap_t"] * a["wrap_len"] * RHO_WRAP
                count += 1
                if sg > 0:
                    main_u = next(u for _, k, u in branches if k == "chord")
                    table.append((num, name, [(to, k, math.degrees(math.acos(max(-1, min(1, sum(x * y for x, y in zip(u, main_u)))))))
                                              for to, k, u in branches]))
            # chapes alu moulées : une à l'axe de roue (plan du panneau intérieur), deux au pivot
            yi = sg * a["panel_inner_y"]
            s0, sn, L = arm.st[0], arm.st[-1], arm.L
            lugs = [("luga-" + side, yi, [[-28, -22], [s0 + 14, -arm.height(s0) / 2 - 11], [s0 + 14, arm.height(s0) / 2 + 11], [-28, 22]],
                     [(0, 0, arm.axle_d / 2)])]
            for k, y in (("i", yi), ("o", sg * (a["panel_inner_y"] + a["w_pivot"]))):
                lugs.append(("lugp-" + side + k, y, [[sn - 12, -a["h_pivot"] / 2 - 11], [L + 22, -20], [L + 22, 20], [sn - 12, a["h_pivot"] / 2 + 11]],
                             [(L, 0, a["pivot_d"] / 2)]))
            for name, y, outline, bores in lugs:
                screws, windows = dw_arm.lug_layout(a, outline, bores)
                holes = list(bores) + [(p[0], p[1], a["screw_d"] / 2 + 0.15) for p in screws]
                rings = [(s, h, r + a["lug_boss"]) for s, h, r in bores] + [(p[0], p[1], a["screw_d"] / 2 + 3.15) for p in screws]
                T, skin = a["lug_t"], a["lug_skin"]
                for half, o in (("a", -1), ("b", 1)):
                    body = name + half
                    depth = skin + a["lug_rib_h"]
                    dw_arm._plate(d, arm, PREFIX, body + "-skin", body, y + o * (T - skin) / 2, skin, outline=outline, circles=holes + list(windows), first=True)
                    dw_arm._plate(d, arm, PREFIX, body + "-wall", body, y + o * (T - depth) / 2, depth, outline=outline, hole=dw_arm.inset(outline, a["lug_wall"]))
                    dw_arm._plate(d, arm, PREFIX, body + "-boss", body, y + o * T / 4, T / 2, circles=rings + holes)
            # talon d'accroche du câble : secteur centré sur le pivot, entre les deux chapes de pivot
            yh = sg * (a["panel_inner_y"] + a["w_pivot"] / 2)
            cyl(d, "heel-" + side, "heel-" + side, arm.world(arm.L, 0, yh - a["heel_t"] / 2), arm.world(arm.L, 0, yh + a["heel_t"] / 2), 2 * a["heel_r"], True)
        yo = a["panel_inner_y"] + a["w_pivot"] + a["lug_t"] / 2
        cyl(d, "axle", "axle", arm.world(0, 0, -a["panel_inner_y"] - a["lug_t"] / 2), arm.world(0, 0, a["panel_inner_y"] + a["lug_t"] / 2), arm.axle_d, True)
        cyl(d, "pivot", "pivot", arm.world(arm.L, 0, -yo), arm.world(arm.L, 0, yo), a["pivot_d"], True)

        b = dw.bodies(d)
        mine = [x for x in b if x.startswith(PREFIX)]
        truss, conns, alu = ([x for x in mine if k in x] for k in ("truss", "conn", "lug"))
        heels = [x for x in mine if "heel" in x]
        d.call("appearance.assign", bodies=heels, color="#c0392b", opacity=1, pbr={"metallic": 0.6, "roughness": 0.4, "dielectric_ior": 1.5})
        d.call("appearance.assign", bodies=truss, color="#1b1c1f", opacity=1, pbr={"metallic": 0.2, "roughness": 0.35, "dielectric_ior": 1.5})
        d.call("appearance.assign", bodies=conns, color="#d8a428", opacity=1, pbr={"metallic": 0.0, "roughness": 0.6, "dielectric_ior": 1.5})
        d.call("appearance.assign", bodies=alu + [PREFIX + "axle", PREFIX + "pivot"], color="#b9bec6", opacity=1,
               pbr={"metallic": 1.0, "roughness": 0.4, "dielectric_ior": 1.5})
        m_carbon = (carbon["chord"] * dw_arm.section(a["chord_d"], a["chord_wall"]) + carbon["web"] * dw_arm.section(a["web_d"], a["web_wall"])
                    + carbon["diag"] * dw_arm.section(a["diag_d"], a["diag_wall"])) * RHO_CARBON
        m_heel = sum(b[x]["volume_mm3"] for x in heels) * RHO_ALU * a["heel_fill"]
        m_alu = sum(b[x]["volume_mm3"] for x in alu) * RHO_ALU
        box = [min(b[x]["bbox"]["min"][i] for x in mine) for i in range(3)] + [max(b[x]["bbox"]["max"][i] for x in mine) for i in range(3)]
        pv = arm.world(arm.L, 0, 0)
        print("Bras affine : entraxe {:.0f}, pivot a X = {:.0f}, Z = {:.0f} ; {} mailles".format(arm.L, pv[0], pv[2], a["bays"]))
        for label, below in (("1 croisiere", a["axle_below_cruise"]), ("2 tendue", a["axle_below_tense"]), ("3 compression maxi, planche au sol", -arm.az)):
            ang = math.degrees(math.asin((below + a["pivot_above_base"]) / arm.L))
            print("  position {:36s}: axe {:4.0f} sous la base, base a {:3.0f} du sol, bras incline de {:+5.1f} deg, pivot {:3.0f} derriere l'axe".format(
                label, below, arm.az + below, -ang, arm.L * math.cos(math.radians(ang))))
        print("Section du U (entre axes de tubes) : {:.0f} haut x 0 large a l'axe de roue ; {:.0f} x {:.0f} au pivot".format(a["h_axle"], a["h_pivot"], a["w_pivot"]))
        wa = 2 * (a["panel_inner_y"] + a["lug_t"] / 2)
        print("Largeur hors tout : {:.0f} a l'axe de roue, {:.0f} au pivot (bras a lames : 377 partout)".format(wa, box[4] - box[1]))
        print("Hauteur du bras a l'axe de roue : {:.0f} hors tout (bras a lames : 116 + tubes) ; point bas Z = {:.0f}".format(a["h_axle"] + 22, box[2]))
        print("Jeu lateral pneu / bras : {:.0f}".format(a["panel_inner_y"] - a["chord_d"] / 2 - a["wrap_t"] - v["wheel_tire_w"] / 2))
        print("Mailles : {} ; tubes : {:.1f} m de longerons de {:.0f}, {:.1f} m de diagonales de {:.0f}, {:.1f} m de montants et traverses de {:.0f} ; {} tubes par cote".format(
            ", ".join("{:.0f}".format(q - p) for p, q in zip(arm.st, arm.st[1:])), carbon["chord"] / 1000, a["chord_d"],
            carbon["diag"] / 1000, a["diag_d"], carbon["web"] / 1000, a["web_d"], len(members)))
        print("Connecteurs : {} ({} par cote, les deux cotes en miroir) ; {} bouts de tube ligatures".format(count, count // 2, 2 * sum(len(t[2]) for t in table)))
        print("Masse : carbone {:.0f} g + connecteurs PA11 {:.0f} g + ligatures kevlar/epoxy {:.0f} g + chapes alu {:.0f} g + poulies de rappel alu {:.0f} g = {:.0f} g (bras a lames : 3463 g)".format(
            m_carbon, m_core, m_wrap, m_alu, m_heel, m_carbon + m_core + m_wrap + m_alu + m_heel))
        # estimation à la louche : monowheel SEULE au contact ; le ressort tire sur les talons, au pivot
        force = a["impact_g"] * 120 * 9.81 / 2                           # par côté (N)
        moment = force * arm.L                                          # N.mm, maxi au pivot, repris par le talon
        swing = 2 * math.asin((a["axle_below_cruise"] + a["pivot_above_base"]) / arm.L)
        print("Estimation (monowheel seule, {:.0f} fois le poids) : {:.0f} N par cote a l'axe, moment {:.0f} N.m au pivot".format(a["impact_g"], force, moment / 1e3))
        print("  poulie de rappel de rayon {:.0f} : tension du cable {:.0f} N par cote ; course du cable {:.0f} mm sur les {:.0f} deg de debattement".format(
            a["heel_r"], moment / a["heel_r"], a["heel_r"] * swing, math.degrees(swing)))
        f_chord = moment / a["h_pivot"] / 2                             # par longeron du dessus (2), au pivot
        ds, hm = arm.st[-1] - arm.st[-2], (arm.height(arm.st[-1]) + arm.height(arm.st[-2])) / 2
        f_diag = force / 2 / math.sin(math.atan(hm / ds))
        for label, f, kind, ln in (("longeron du dessus", f_chord, "chord", ds), ("diagonale de flanc", f_diag, "diag", math.hypot(hm, ds))):
            dd, ww = dia[kind], wall[kind]
            di = dd - 2 * ww
            inertia = math.pi / 64 * (dd ** 4 - di ** 4)
            euler = math.pi ** 2 * 100000 * inertia / ln ** 2
            bond = math.pi * di * a["spigot"] * di * a["bond_shear"]
            print("  {} de {:.0f} : effort {:.0f} N ; contrainte {:.0f} MPa ; flambage a {:.0f} N (x {:.1f}) ; collage seul {:.0f} N (x {:.1f}), ligature en plus".format(
                label, dd, f, f / dw_arm.section(dd, ww), euler, euler / f, bond, bond / f))
        print("Collisions bras / roue : {}".format(hits(d, mine, WHEEL) or "aucune"))
        lines = ["# Nomenclature des connecteurs du bras oscillant affiné (étude st06)", "",
                 "Côté gauche G ; le côté droit D porte les mêmes numéros, pièces en miroir. Angle : entre la branche et le longeron de référence (première branche de longeron).", "",
                 "| N° | Nœud | Branches (vers nœud, tube, angle) |", "|---|---|---|"]
        for num, name, br in table:
            lines.append("| G-{:02d} | {} | {} |".format(num, name, " ; ".join("{} Ø{:.0f} {:.1f}°".format(to, dia[k], ang) for to, k, ang in br)))
        with open(os.path.join(dw.MODEL_DIR, "st06_connectors.md"), "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
        print("\n".join(lines[4:]))
        for view in ("iso", "front", "top"):
            dw.screenshot(d, "st06_slim_arm_{}.png".format(view), view=view)
    return 0


if __name__ == "__main__":
    sys.exit(main())
