# DirtWing / SolidCraft — GRÉEMENT SOUS LE PONT : balancier, palonnier des ailes, poulies et brins.
# Usage : py -3.13 cad/solidcraft/dw11c_rigging.py      (après dw04b_frame et dw11b_droop_stop ; avant dw12_assembly)
#
# DÉCISIONS Steven 2026-12-27 (journal, échanges 192 à 216) :
# - un seul brin, un seul ressort (les lames du pied de mât) partagé par la roue, les ailes et le pied de mât ;
# - le brin commun finit sur un BALANCIER : 75 % de la tension vont au brin de la roue, 25 % au palonnier des deux
#   ailes (« une monowheel équilibrée par des ailes ») ; aucun renvoi ajouté sur le brin commun ;
# - plusieurs points d'accroche percés, pour régler le partage à l'essai ;
# - tracé du brin de la roue dans le longeron gauche (étude st46), repris par l'avant (étude st56).
#
# DEMANDE Steven 2026-12-27 (échange 221) : « suis la directive de SolidCraft pour les chaînes avec des tronçons de
#   câbles solides et animons la rotation des poulies en lien avec la flexion des leviers ».
#
# TRACÉ (pose de croisière, ailes en butée basse)
#   fût -> poulie R sous le socle -> brin commun vers l'avant -> balancier (barre plate en travers) ;
#   bout « roue » -> poulie de nez (demi-tour, inclinée) -> longeron gauche, au-dessus de l'arbre de l'aile et sous le
#       tube de la butée de détente -> poulie de queue C1 -> brin en travers -> poulie orientable C2 -> talon de la roue ;
#   bout « ailes » -> poulie de nez (demi-tour) -> palonnier (barre plate en travers, au-dessus du balancier) ;
#   bouts du palonnier -> galets logés dans les lumières de la platine du pied de mât -> têtes des talons des ailes.
#
# CE QU'IL GARANTIT
# - un MÉCANISME (demande de Steven, échange 221) : le gréement suit le bras et les ailes quand on les pilote ou
#   qu'on les tire à la souris. Têtes de chaîne : dw-j-pivot, dw-j-wing-l, dw-j-wing-r, et elles seules ;
# - chaque brin dont la longueur libre change est fait de tronçons pleins qui coulissent l'un dans l'autre (deux ou
#   trois tronçons) ; les brins qui ne font que défiler entre deux poulies fixes sont des corps fixes ;
# - trois boucles fermées donnent les courses exactes : le brin du talon de la roue (dw-j-rig-take) et les brins des
#   talons des ailes (dw-j-rig-pull-l / -r) ; chacune ne dépend que d'une tête de chaîne ;
# - le balancier, le palonnier et le brin commun suivent par liens, sans boucle, pour que le bras et les ailes restent
#   indépendants à la souris ; l'angle du balancier est approché (sécante), écart contrôlé ;
# - tout le reste suit par liens de mouvement : chariots des bouts de brin, tronçons du milieu (demi-course), et
#   rotation de chaque poulie (course du brin / rayon de gorge) ;
# - le partage du balancier (rig_share) par ses bras de levier, et ses trous de réglage ;
# - aucun contact des pièces fixes du gréement avec le châssis ni la butée de détente, ni avec les pièces mobiles.
# CE QU'IL NE GARANTIT PAS : les axes, chapes et cosses ne sont pas dessinés ; les rayons de poulie sont des
#   hypothèses ; la poulie orientable de queue pivote mais ne tourne pas sur son axe ; les brins ne s'enroulent pas
#   sur les poulies (tronçons droits seulement).
import math
import sys

import dw_common as dw
import dw03_slim_arm
import dw04_pod
import dw_rods

P, J = "dw-rig-", "dw-j-rig-"
TRAVEL = dw03_slim_arm.TRAVEL     # débattement du bras autour de la croisière
WHEEL_STRAND = 93.0               # brin commun pris par la roue de la détente à la butée de compression (étude st34)
BLADES_FULL = 107.0               # course du brin commun jusqu'aux lames à fond, repère « roue en détente » (session pied de mât, calcul seul)
SHEAVE_T, STRAND, STEEL, BRASS = 10.0, "#c0392b", "#20242a", "#d9a21b"
WIDE = [[-400.0, 400.0]]


def unit(a, b):
    v = [b[k] - a[k] for k in range(3)]
    n = math.sqrt(sum(x * x for x in v))
    return [x / n for x in v], n


def main():
    c = dw.Checks()
    with dw.open_model() as d:
        v = dw.values(d)
        b = dw.bodies(d)
        if "dw-frame-nose-top" not in b or "dw-droop-tube-l" not in b:
            print("Chassis ou butee de detente absents : rejouer dw04b_frame puis dw11b_droop_stop d'abord.")
            return 1
        jl = dw.joints(d)["by_name"]
        if not all(j in jl for j in ("dw-j-pivot", "dw-j-wing-l", "dw-j-wing-r")):
            print("Liaisons du bras et des ailes absentes : rejouer dw07_joints d'abord.")
            return 1
        print("Purge : {} element(s) retire(s)".format(dw.purge_rig(d)))
        for j in ("dw-j-pivot", "dw-j-wing-l", "dw-j-wing-r"):
            d.call("joint.drive", joint=j, value=0.0, quiet=True)
        arm = dw_rods.Rods(v)
        g = dw04_pod.layout(v, arm)
        (px, pz), _, _ = dw03_slim_arm.frame(v, arm)
        hx, hz, _ = dw03_slim_arm.heel_pin(v, arm)
        wp = dw04_pod.Frame(arm).point(g["u_wing"], 0.0, v["wing_pivot_w"])
        base = v["wheel_axle_z"] + v["swing_axle_below_cruise"]
        deck = base + v["pod_thickness"]
        k, L, sd, sr = v["rig_share"], v["rig_bal_len"], v["rig_strand_d"], v["rig_sheave_r"]
        zs, zp, xn, tube_x, xp = v["rig_strand_z"], v["rig_pal_z"], v["rig_nose_x"], v["asm_foot_ahead"], v["rig_pal_x"]
        yw, ya = v["rig_bal_y"], v["rig_bal_y"] - L                       # bouts « roue » et « ailes » du balancier
        yc = yw - (1 - k) * L                                             # attache du brin commun
        yr, zr = v["rig_rail_y"], v["rig_rail_z"]
        gx, gz = px - v["rig_tail_back"], pz - v["rig_tail_below"]
        hy, gr, gxl, hl = v["wing_edge_heel_y"], v["rig_galet_r"], v["rig_galet_x"], v["wing_edge_heel_len"]
        # courses exactes : chaque brin garde sa longueur
        a0 = math.atan2(hz - pz, hx - px)
        pin = lambda th: (px + v["heel2_len"] * math.cos(a0 + math.radians(th)), pz + v["heel2_len"] * math.sin(a0 + math.radians(th)))
        dh = lambda th: math.dist(pin(th), (gx, gz))
        take, take_max = dh(0.0) - dh(TRAVEL[0]), dh(TRAVEL[1]) - dh(TRAVEL[0])     # brin tiré par le talon : en croisière, en butée
        t0 = math.radians(v["wing_drop_max"])
        q = (gxl - gr * 0.9, zp + gr * 1.4)                               # tangence du brin du talon d'aile sur son galet
        head = lambda w: (wp[0] + hl * math.sin(t0 + math.radians(w)), wp[2] + hl * math.cos(t0 + math.radians(w)))
        dq = lambda w: math.dist(head(w), q)
        pull_max = dq(-v["wing_drop_max"]) - dq(0.0)                      # recul d'un bout du palonnier, aile à plat
        A = [v["rig_bal_x"] + take, yw, zs]                               # bout « roue », en croisière
        B = [v["rig_bal_x"], ya, zs]                                      # bout « ailes », ailes en butée basse
        C = [A[i] + (B[i] - A[i]) * (yw - yc) / L for i in range(3)]      # attache du brin commun
        parts, fixed, links = {}, [], []

        def cyl(part, name, p, q_, dia, color):
            ax, ln = unit(p, q_)
            n = "{}{}-{}".format(P, part, name)
            d.call("solid.cylinder", name=n, body_name=n, base=list(p), axis=ax, diameter=dia, height=ln, operation="new")
            d.call("appearance.assign", bodies=[n], color=color)
            parts.setdefault(part, []).append(n)
            return n

        def strand(part, name, p, q_):
            return cyl(part, name, p, q_, sd, STRAND)

        def sheave(part, center, axis, radius, bore=0.0):
            """Poulie : disque au diamètre de fond de gorge, percé de trois trous pour qu'on la voie tourner."""
            ax, _ = unit([0, 0, 0], axis)
            n = cyl(part, "disc", [center[i] - ax[i] * SHEAVE_T / 2 for i in range(3)], [center[i] + ax[i] * SHEAVE_T / 2 for i in range(3)], 2 * radius - sd, BRASS)
            e1 = unit([0, 0, 0], [ax[1], -ax[0], 0.0] if abs(ax[2]) < 0.9 else [1.0, 0.0, 0.0])[0]
            e2 = [ax[1] * e1[2] - ax[2] * e1[1], ax[2] * e1[0] - ax[0] * e1[2], ax[0] * e1[1] - ax[1] * e1[0]]
            for i in range(3):
                t = 2 * math.pi * i / 3
                o = [center[j] + 0.55 * radius * (math.cos(t) * e1[j] + math.sin(t) * e2[j]) - ax[j] * (SHEAVE_T / 2 + 1.0) for j in range(3)]
                d.call("solid.cylinder", name="{}-hole-{}".format(n, i), base=o, axis=ax, diameter=0.5 * radius, height=SHEAVE_T + 2.0, operation="cut", targets=[n])
            if bore:                # alésage : l'axe est une pièce du châssis (tampon de tension, dw04b_frame, échange 240)
                d.call("solid.cylinder", name="{}-bore".format(n), base=[center[j] - ax[j] * (SHEAVE_T / 2 + 1.0) for j in range(3)], axis=ax, diameter=bore, height=SHEAVE_T + 2.0, operation="cut", targets=[n])
            return center, ax

        def bar(part, p, q_, width, thick, holes):
            """Barre plate horizontale de p à q (elle dépasse d'une demi-largeur à chaque bout), percée de trous verticaux."""
            ax, ln = unit(p, q_)
            nx = [-ax[1], ax[0]]
            n = "{}{}-bar".format(P, part)
            pts = [[p[0] - ax[0] * width / 2 + s * nx[0] * width / 2, p[1] - ax[1] * width / 2 + s * nx[1] * width / 2] for s in (1, -1)]
            pts += [[q_[0] + ax[0] * width / 2 + s * nx[0] * width / 2, q_[1] + ax[1] * width / 2 + s * nx[1] * width / 2] for s in (-1, 1)]
            d.call("sketch.create", name=n + "-sk", plane={"origin": [0.0, 0.0, p[2] - thick / 2], "x_dir": [1, 0, 0], "y_dir": [0, 1, 0]})
            d.call("sketch.line", points=pts, closed=True)
            d.call("sketch.finish")
            d.call("solid.extrude", sketch=n + "-sk", distance=thick, name=n, operation="new", body_name=n)
            for i, h in enumerate(holes):
                d.call("solid.cylinder", name="{}-hole-{}".format(n, i), base=[h[0], h[1], p[2] - thick / 2 - 1.0], axis=[0, 0, 1], diameter=6.0, height=thick + 2.0, operation="cut", targets=[n])
            d.call("appearance.assign", bodies=[n], color=STEEL)
            parts.setdefault(part, []).append(n)

        mids = []

        def telescope(name, part_f, F, part_m, M, dmin, dmax, mid=None, pieces=0):
            """Brin de longueur libre variable, du point fixe F (ou porté par part_f) au point mobile M : un tronçon
            tenu en F, un tronçon tenu en M, et, quand la course dépasse la moitié de la longueur, un tronçon du milieu
            qui fait la demi-course. Rend (direction F -> M, longueur d'un tronçon)."""
            u, dcur = unit(F, M)
            n = pieces or (2 if 2 * dmin >= dmax - 1.0 else 3)
            ln = min(dmin, dmax / n + 3.0)
            strand(part_f, name + "-f", F, [F[i] + u[i] * ln for i in range(3)])
            strand(part_m, name + "-m", [M[i] - u[i] * ln for i in range(3)], M)
            if n == 3:
                s0 = max(0.0, (dmax + dmin) / 2 - 2 * ln) + (dcur - dmin) / 2
                strand(mid, name, [F[i] + u[i] * s0 for i in range(3)], [F[i] + u[i] * (s0 + ln) for i in range(3)])
                mids.append((mid, part_f, F, u))
            return u, n

        # --- pièces fixes : poulies portées par le châssis exceptées, brins qui ne font que défiler ---
        strand("fix", "wheel-rail", [xn, yr, zr], [gx + sr, yr, gz])
        strand("fix", "wheel-tail", [gx, yr - sr, gz], [gx, sr, gz])
        # --- brin du talon de la roue : boucle fermée, poulie orientable de queue ---
        u_h, _ = unit([gx, 0.0, gz], [hx, 0.0, hz])
        telescope("heel", "sw", [gx, 0.0, gz], "hs", [hx, 0.0, hz], dh(TRAVEL[0]), dh(TRAVEL[1]), mid="hsm")
        cyl("sw", "c2", [gx + sr * u_h[0], sr - SHEAVE_T / 2, gz + sr * u_h[2]], [gx + sr * u_h[0], sr + SHEAVE_T / 2, gz + sr * u_h[2]], 2 * sr - sd, BRASS)
        # --- bout « roue » du balancier : chariot, brin vers la poulie de nez ---
        telescope("wheel-nose", "fix", [xn, yw, zs], "a", A, xn - v["rig_bal_x"] - take_max, xn - v["rig_bal_x"], mid="am")
        cyl("a", "pin", [A[0], A[1], zs - 8.0], [A[0], A[1], zs + 8.0], 8.0, STEEL)
        # --- bout « ailes » : deux chariots emboîtés (demi-recul de chaque aile), brin vers la poulie de nez ---
        telescope("wing-nose", "fix", [xn, ya, zs], "b", B, xn - v["rig_bal_x"] - pull_max, xn - v["rig_bal_x"])
        cyl("b", "pin", [B[0], B[1], zs - 8.0], [B[0], B[1], zs + 8.0], 8.0, STEEL)
        cyl("b1", "slide", [B[0] - 6.0, B[1], zs - 12.0], [B[0] + 6.0, B[1], zs - 12.0], 6.0, STEEL)
        # --- balancier : pivot au bout « roue », coulisseau au bout « ailes » ; trous de réglage (échange 207) ---
        pitch = v["rig_hole_pitch"]
        along = lambda dist: [A[i] + (B[i] - A[i]) * dist / L for i in range(2)]
        tune = [(1 - k) * L + s * pitch for s in (-1, 0, 1)]
        bar("bal", A, B, 24.0, 8.0, [along(x) for x in tune if abs(x - (1 - k) * L) > 1e-6])
        # --- brin commun : de la poulie sous le socle à l'attache du balancier, sur trois chariots emboîtés ---
        R0 = [tube_x + sr, 0.0, zs]
        dc0 = C[0] - take * k - R0[0]                                     # longueur à la détente (le balancier est alors en travers)
        lc = dc0 + 8.0                                                    # tronçons un peu plus longs que le brin à la détente : le bout se cache dans la poulie
        strand("fix", "common-f", R0, [R0[0] + lc, 0.0, zs])
        strand("c", "common-m", [C[0] - lc, 0.0, zs], [C[0], 0.0, zs])
        strand("csm", "common", [R0[0] + k * take / 2, 0.0, zs], [R0[0] + k * take / 2 + lc, 0.0, zs])
        cyl("c", "pin", [C[0], 0.0, zs - 8.0], [C[0], 0.0, zs + 8.0], 6.0, STEEL)
        cyl("c1", "slide", [C[0] - 6.0, 0.0, zs - 12.0], [C[0] + 6.0, 0.0, zs - 12.0], 5.0, STEEL)
        cyl("c2", "slide", [C[0] - 6.0, 0.0, zs - 18.0], [C[0] + 6.0, 0.0, zs - 18.0], 5.0, STEEL)
        cyl("balh1", "hub", [A[0], A[1], zs + 8.0], [A[0], A[1], zs + 10.0], 12.0, STEEL)
        cyl("balh2", "hub", [A[0], A[1], zs + 10.0], [A[0], A[1], zs + 12.0], 10.0, STEEL)
        # --- palonnier des ailes : chariots des bouts, barre, brin du milieu vers la poulie de nez ---
        pe = {"l": [xp, hy, zp], "r": [xp, -hy, zp]}
        bar("pal", pe["l"], pe["r"], 20.0, 8.0, [[xp, 0.0]])
        cyl("palh", "hub", [xp, hy, zp + 8.0], [xp, hy, zp + 10.0], 10.0, STEEL)
        telescope("wing-back", "fix", [xn, 0.0, zp], "m", [xp, 0.0, zp], xn - xp, xn - xp + pull_max)
        cyl("m1", "slide", [xp - 6.0, 0.0, zp + 12.0], [xp + 6.0, 0.0, zp + 12.0], 6.0, STEEL)
        for s, sg in (("l", 1.0), ("r", -1.0)):
            telescope("spreader-" + s, "fix", [gxl, sg * hy, zp], "e" + s, pe[s], xp - gxl - pull_max, xp - gxl)
            cyl("e" + s, "pin", [xp, sg * hy, zp - 8.0], [xp, sg * hy, zp + 8.0], 6.0, STEEL)
            h0 = head(0.0)
            telescope("heel-" + s, "q" + s, [q[0], sg * hy, q[1]], "h" + s, [h0[0], sg * hy, h0[1]], dq(0.0), dq(-v["wing_drop_max"]), mid="h" + s + "m", pieces=3)      # trois tronçons : celui du galet reste loin de la tête du talon
            cyl("q" + s, "eye", [q[0], sg * hy - 4.0, q[1]], [q[0], sg * hy + 4.0, q[1]], 8.0, STEEL)
        # --- poulies ---
        rw, ra = math.hypot(yr - yw, zr - zs) / 2, math.hypot(0.0 - ya, zp - zs) / 2
        for i, part in enumerate(("prh1", "prh2")):
            cyl(part, "hub", [tube_x + sr, -3.0 + 3.0 * i, zs + sr], [tube_x + sr, 3.0 * i, zs + sr], 8.0, STEEL)
        sheaves = {"pr": sheave("pr", [tube_x + sr, 0.0, zs + sr], [0, 1, 0], sr),
                   "pnw": sheave("pnw", [xn, (yw + yr) / 2, (zs + zr) / 2], [0.0, -(zr - zs), yr - yw], rw, bore=v["frame_buf_pin_d"] + 1.0),
                   "pc1": sheave("pc1", [gx + sr, yr - sr, gz], [0, 0, 1], sr),
                   "png": sheave("png", [xn, ya / 2, (zs + zp) / 2], [0.0, -(zp - zs), -ya], ra),
                   "pgl": sheave("pgl", [gxl, hy, zp + gr], [0, 1, 0], gr),
                   "pgr": sheave("pgr", [gxl, -hy, zp + gr], [0, 1, 0], gr)}
        cyl("pngh", "hub", [xn, ya / 2, (zs + zp) / 2 - 3.0], [xn, ya / 2, (zs + zp) / 2 + 3.0], 8.0, STEEL)

        dw.to_component(d, "dw-rig", P + "fix-", grounded=True)
        for part in dw.RIG_PARTS:
            if part in parts:
                dw.to_component(d, P + part, "{}{}-".format(P, part), grounded=False)
        missing = [x for x in parts if x != "fix" and x not in dw.RIG_PARTS]

        def joint(kind, a, b_, name, point, z, limits=None):
            kw = {"limits": limits} if limits else {}
            return d.call("joint.as_built", type=kind, a=a, b=b_, name=J + name, at={"occurrence": b_, "point": list(point), "z": list(z)}, **kw)

        def link(a, b_, ratio, offset=0.0):
            links.append((a, b_, ratio))
            return d.call("joint.motion_link", a=J + a, b=J + b_, ratio=ratio, offset=offset)

        X, Y, Z = [1, 0, 0], [0, 1, 0], [0, 0, 1]
        RIG = "dw-rig"
        # boucle du talon de la roue : dw-j-rig-take = brin tiré depuis la croisière
        joint("revolute", "dw-swing", P + "hs", "heel-pin", [hx, 0.0, hz], Y)
        joint("revolute", RIG, P + "sw", "swivel", [gx, 0.0, gz], Y)
        joint("slider", P + "sw", P + "hs", "take", [gx, 0.0, gz], u_h, WIDE)
        joint("slider", P + "sw", P + "hsm", "take-mid", [gx, 0.0, gz], u_h, WIDE)
        link("take", "take-mid", 0.5)
        # boucles des talons des ailes : dw-j-rig-pull-l / -r = recul du bout du palonnier
        for s, sg in (("l", 1.0), ("r", -1.0)):
            h0 = head(0.0)
            uq, _ = unit([q[0], sg * hy, q[1]], [h0[0], sg * hy, h0[1]])
            joint("revolute", "dw-wing-" + s, P + "h" + s, "head-" + s, [h0[0], sg * hy, h0[1]], Y)
            joint("revolute", RIG, P + "q" + s, "eye-" + s, [q[0], sg * hy, q[1]], Y)
            joint("slider", P + "q" + s, P + "h" + s, "pull-" + s, [q[0], sg * hy, q[1]], uq, WIDE)
            if "h" + s + "m" in parts:
                joint("slider", P + "q" + s, P + "h" + s + "m", "pull-mid-" + s, [q[0], sg * hy, q[1]], uq, WIDE)
                link("pull-" + s, "pull-mid-" + s, 0.5)
            joint("slider", RIG, P + "e" + s, "end-" + s, pe[s], X, WIDE)
            link("pull-" + s, "end-" + s, -1.0)
            joint("revolute", RIG, P + "pg" + s, "galet-" + s, sheaves["pg" + s][0], Y)
            link("pull-" + s, "galet-" + s, math.degrees(1.0 / gr))
        # chariots : bout « roue » (course du talon), bout « ailes » et milieu du palonnier (demi-recul de chaque aile)
        joint("slider", RIG, P + "a", "a", A, X, WIDE)
        link("take", "a", 1.0)
        joint("slider", RIG, P + "am", "a-mid", A, X, WIDE)
        link("take", "a-mid", 0.5)
        joint("slider", RIG, P + "b1", "b1", B, X, WIDE)
        joint("slider", P + "b1", P + "b", "b", B, X, WIDE)
        joint("slider", RIG, P + "m1", "m1", [xp, 0.0, zp], X, WIDE)
        joint("slider", P + "m1", P + "m", "m", [xp, 0.0, zp], X, WIDE)
        link("pull-l", "b1", 0.5), link("pull-r", "b", 0.5), link("pull-l", "m1", -0.5), link("pull-r", "m", -0.5)
        # Balancier, palonnier et brin commun : PAS de boucle fermée. Essai du 2026-12-27 : une boucle qui relie le bras
        # aux ailes (barre pivotée à un bout, coulisseau à l'autre) laisse le solveur partager le mouvement entre toutes
        # les liaisons non pilotées : piloter le bras faisait monter les ailes. Chaque barre tourne donc par liens, sur
        # des moyeux emboîtés (un par tête de chaîne) ; son angle est une droite ajustée sur l'angle exact, l'écart au
        # bout de la barre est contrôlé plus bas.
        phi = lambda dx: math.degrees(math.atan2(-L, -dx))                # direction de la barre, du bout « roue » au bout « ailes »
        # droite qui approche le mieux l'angle exact sur toute la course (écart au bout de la barre le plus petit) :
        # pente rb en degrés par mm d'écart entre les deux bouts, décalage ob à la croisière
        xs = [-pull_max + (take_max + pull_max) * i / 60 for i in range(61)]
        miss = lambda r_, o_: max(abs(math.hypot(L, x) * math.sin(math.radians(phi(x) - (phi(take) + o_ + r_ * (x - take))))) for x in xs)
        r0 = (phi(take_max) - phi(-pull_max)) / (take_max + pull_max)
        gap, rb, ob = min((miss(r0 * (0.8 + 0.01 * i), 0.25 * j), r0 * (0.8 + 0.01 * i), 0.25 * j) for i in range(41) for j in range(-40, 41))
        joint("revolute", P + "a", P + "balh1", "bal-wheel", A, Z)
        joint("revolute", P + "balh1", P + "balh2", "bal-wing-l", A, Z)
        joint("revolute", P + "balh2", P + "bal", "bal-wing-r", A, Z)
        link("take", "bal-wheel", rb, ob), link("pull-l", "bal-wing-l", -rb / 2), link("pull-r", "bal-wing-r", -rb / 2)
        rp = math.degrees(1.0 / (2 * hy))
        joint("revolute", P + "el", P + "palh", "pal-l", pe["l"], Z)
        joint("revolute", P + "palh", P + "pal", "pal-r", pe["l"], Z)
        link("pull-l", "pal-l", -rp), link("pull-r", "pal-r", rp)
        joint("slider", RIG, P + "c1", "c1", C, X, WIDE)
        joint("slider", P + "c1", P + "c2", "c2", C, X, WIDE)
        joint("slider", P + "c2", P + "c", "common", C, X, WIDE)
        link("take", "c1", k), link("pull-l", "c2", (1 - k) / 2), link("pull-r", "common", (1 - k) / 2)
        joint("slider", RIG, P + "csm", "common-mid", R0, X, WIDE)
        link("take", "common-mid", k / 2)
        # rotation des poulies : course du brin / rayon de fond de gorge
        for part, name, drv, radius in (("pnw", "sheave-nose-wheel", "take", rw), ("pc1", "sheave-c1", "take", sr)):
            joint("revolute", RIG, P + part, name, sheaves[part][0], sheaves[part][1])
            link(drv, name, math.degrees(1.0 / radius))
        joint("revolute", RIG, P + "prh1", "sheave-r-wheel", sheaves["pr"][0], Y)
        joint("revolute", P + "prh1", P + "prh2", "sheave-r-wing-l", sheaves["pr"][0], Y)
        joint("revolute", P + "prh2", P + "pr", "sheave-r", sheaves["pr"][0], Y)
        link("take", "sheave-r-wheel", math.degrees(k / sr)), link("pull-l", "sheave-r-wing-l", math.degrees((1 - k) / 2 / sr)), link("pull-r", "sheave-r", math.degrees((1 - k) / 2 / sr))
        joint("revolute", RIG, P + "pngh", "sheave-nose-wing-l", sheaves["png"][0], sheaves["png"][1])
        joint("revolute", P + "pngh", P + "png", "sheave-nose-wing", sheaves["png"][0], sheaves["png"][1])
        link("pull-l", "sheave-nose-wing-l", math.degrees(0.5 / ra)), link("pull-r", "sheave-nose-wing", math.degrees(0.5 / ra))
        jr = d.call("joint.list", summary=True, moving_only=True)
        b = dw.bodies(d)
        rig = [x for l in parts.values() for x in l]
        c.true("toutes les pieces du greement existent, chacune dans son composant", all(x in b for x in rig) and not missing, "{} corps, {} composants ; hors liste : {}".format(len(rig), len(parts), missing))
        c.true("aucune liaison en conflit", not jr.get("conflicts"), str(jr.get("conflicts"))[:300])
        c.true("balancier : sa barre tourne par liens (pas de boucle) ; son axe reste a 10 mm au plus de l'axe du bout cote ailes", gap <= 10.0, "{:.1f} mm au pire sur toute la course ; {:.3f} deg par mm, decalage {:+.2f} deg en croisiere".format(gap, rb, ob))
        c.equal("balancier : part du brin de la roue par les bras de levier", (yc - ya) / L, k, tol=1e-9)
        c.true("balancier : le brin commun s'attache dans le plan median, a l'aplomb du fut", abs(yc) < 1e-9, "Y {:.1f}".format(yc))
        shares = [1 - x / L for x in tune]
        c.true("balancier : trois points d'attache du brin commun, parts de la roue de 67 a 83 %", len(tune) == 3 and 0.6 < shares[-1] < shares[0] < 0.9,
               " / ".join("{:.0f} %".format(100 * x) for x in shares))
        travel = WHEEL_STRAND / k
        c.true("brin tire par le talon : en croisiere et en butee, il rend la course de l'etude st34 divisee par la part de la roue (a 10 % pres)",
               abs(take - 25.0 / k) < 6.0 and abs(take_max / travel - 1.0) < 0.10, "{:.0f} mm en croisiere (33 vises), {:.0f} mm en butee ({:.0f} vises)".format(take, take_max, travel))
        both = k * take_max + (1 - k) * pull_max
        c.true("course du brin commun : roue en butee et deux ailes a plat restent sous les lames a fond (selle en croisiere, lacet nul)", both <= BLADES_FULL,
               "roue {:.1f} mm, deux ailes {:.1f} mm, cumul {:.1f} mm pour {:.0f} mm".format(k * take_max, (1 - k) * pull_max, both, BLADES_FULL))
        c.true("balancier : roue en butee, son bout reste derriere la poulie de nez", v["rig_bal_x"] + take_max + 12.0 < xn - rw - sd, "bout a X {:.0f}, poulie a partir de {:.0f}".format(v["rig_bal_x"] + take_max + 12.0, xn - rw - sd))
        c.true("palonnier : deux ailes a plat, il reste devant les galets ; il croise le balancier par-dessus", xp - pull_max - 10.0 > gxl + gr + sd and zp - 4.0 > zs + 4.0 + 10.0,
               "palonnier recule a X {:.0f}, galets jusqu'a {:.0f} ; {:.0f} mm entre les deux barres".format(xp - pull_max - 10.0, gxl + gr + sd, zp - zs - 8.0))
        zat = lambda x: zr + (gz - zr) * (xn - x) / (xn - gx - sr)
        tb = dw.bbox(b["dw-droop-tube-l"])
        ty, tz, tr = (tb[1] + tb[4]) / 2, (tb[2] + tb[5]) / 2, (tb[5] - tb[2]) / 2
        under = tz - math.sqrt(max(0.0, tr ** 2 - (ty - yr) ** 2)) - (zat(tb[3]) + sd / 2)
        over = zat(wp[0]) - sd / 2 - (wp[2] + v["wing_edge_hub_d"] / 2 + 1.0)
        c.true("brin de la roue dans le longeron : passe au-dessus de l'arbre de l'aile et sous le tube de la butee de detente", over >= 3.0 and under >= 3.0,
               "{:.1f} mm au-dessus de l'arbre, {:.1f} mm sous le tube".format(over, under))

        # --- le mécanisme suit : on pilote les trois têtes de chaîne et on relit les courses ---
        def val(name):
            return dw.joints(d)["by_name"][name if name.startswith("dw-j-") and not name.startswith(J) and name in ("dw-j-pivot", "dw-j-wing-l", "dw-j-wing-r") else J + name]["values"][0]["value"]

        def total():
            return val("c1") + val("c2") + val("common")

        still = sorted(x for x in b if x.startswith(("dw-frame-", "dw-droop-")) and not x.startswith("dw-droop-arm"))
        movers = sorted(x for x in b if x.startswith(("dw-swing-", "dw-wheel-", "dw-guard-", "dw-wing-", "dw-droop-arm")))
        mine = [x for x in rig if not x.startswith((P + "hs-", P + "hl-", P + "hr-"))]     # les tronçons tenus par le talon et les têtes touchent leur attache
        flat = -v["wing_drop_max"]
        worst, rows, held = [], [], True
        for th, wl, wr in ((TRAVEL[0], 0.0, 0.0), (0.0, 0.0, 0.0), (TRAVEL[1], 0.0, 0.0), (0.0, flat, 0.0), (TRAVEL[1], flat, flat)):
            for j, x in (("dw-j-pivot", th), ("dw-j-wing-l", wl), ("dw-j-wing-r", wr)):
                if abs(val(j) - x) > 1e-9:
                    d.call("joint.drive", joint=j, value=x, quiet=True)
            got = (val("dw-j-pivot"), val("dw-j-wing-l"), val("dw-j-wing-r"))
            held = held and all(abs(x - y) < 0.05 for x, y in zip(got, (th, wl, wr)))      # piloter une tête ne déplace pas les deux autres
            rows.append((th, wl, wr, val("take"), val("pull-l"), val("pull-r"), total(), val("sheave-r-wheel") + val("sheave-r-wing-l") + val("sheave-r")))
            worst += [(i["volume_mm3"], i["a"], i["b"], th, wl) for i in d.call("inspect.interference", bodies=mine, against=still + movers)["interferences"] if i["volume_mm3"] > 1]
        for j in ("dw-j-wing-l", "dw-j-wing-r", "dw-j-pivot"):
            d.call("joint.drive", joint=j, value=0.0, quiet=True)
        for row in rows:
            print("  bras {:+5.1f}, ailes {:+3.0f} / {:+3.0f} : talon {:+6.1f} mm, palonnier {:+5.1f} / {:+5.1f} mm, brin commun {:+6.1f} mm, poulie sous le socle {:+6.0f} deg".format(*row))
        c.true("les trois tetes de chaine restent independantes : piloter le bras ne deplace pas les ailes, et inversement", held, "")
        c.equal("boucle du talon : course de la detente a la butee", rows[2][3] - rows[0][3], take_max, tol=2e-3)
        c.equal("boucle du talon : zero en croisiere", rows[1][3], 0.0, tol=1e-6)
        c.equal("boucle du talon d'aile : recul du bout du palonnier, aile gauche a plat", rows[3][4], pull_max, tol=2e-3)
        exp = k * (take_max - take) + (1 - k) * pull_max
        c.equal("brin commun : au cumul il sort de la part de la roue plus la part des ailes", rows[4][6], exp, tol=2e-3)
        c.equal("poulie sous le socle : tourne de la course du brin commun / rayon", rows[4][7], math.degrees(rows[4][6] / sr), tol=1e-3)
        c.true("aucun contact du greement avec le chassis, la butee de detente, le bras, la roue, le garde-roue ni les ailes (5 poses)", not worst,
               " ; ".join("{}/{} {:.2f} cm3 (bras {:+.0f}, aile {:+.0f})".format(h[1], h[2], h[0] / 1e3, h[3], h[4]) for h in sorted(worst, reverse=True)[:8]))
        c.equal("retour a la croisiere", [val("take"), val("pull-l"), total()], [0.0, 0.0, 0.0], tol=1e-6)
        if not c.failures:
            dw.save(d)
            dw.screenshot(d, "dw11c_rigging_iso.png", view=None, camera={"target": [650, 0, 480], "yaw": math.radians(-50), "pitch": math.radians(38), "distance": 1300})
    print("Greement : balancier {:.0f} / {:.0f} ; mecanisme a {} composants et {} liens, pilote par dw-j-pivot, dw-j-wing-l et dw-j-wing-r".format(100 * k, 100 * (1 - k), len(parts), len(links)))
    return c.summary("dw11c_rigging")


if __name__ == "__main__":
    sys.exit(main())
