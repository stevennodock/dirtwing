# DirtWing / SolidCraft — CHÂSSIS EN ÉCHELLE : la planche pleine de dw04_pod devient deux longerons creux, des pièces
# en aluminium boulonnées et des panneaux démontables.
# Usage : py -3.13 cad/solidcraft/dw04b_frame.py      (après dw04_pod ; peut aussi se rejouer seul en fin de chaîne,
#         suivi de dw11b_droop_stop puis dw12_assembly)
#
# DÉCISIONS Steven 2026-12-27 (journal, échanges 172 à 182) :
# - corps de la planche en châssis en échelle carbone et aluminium, « robuste, léger et réparable » ;
# - longerons en tube de carbone tressé à +/-45°, paroi de 2 mm, section RECTANGULAIRE : le congé du bord inférieur
#   (décision du 2026-12-24) n'est gardé que sur le carénage de nez ;
# - implantation de l'étude st45 : traverse de queue (renvoi du brin), platine du pied de mât avec le renvoi du brin
#   sous le socle, panneaux de pont ; pas de traverse basse à l'avant, la poche des ailes l'interdit ;
# - nageoires de la session « pied de mât » fixées par sept vis M6 par côté, vissées depuis l'ouverture du bras dans
#   les inserts de leur racine ; chaque vis traverse le longeron dans une entretoise.
#
# MÉTHODE. dw04_pod garde la forme extérieure (dw-pod-shell) : les scripts suivants s'en servent comme enveloppe pour
# leurs essais de collision, et le châssis tient tout entier dedans. Ce script-ci coupe dw-pod-shell derrière
# frame_rail_x1 (fonction dw-framecut-clear) : il n'en reste que le carénage de nez, avec son congé. Les longerons et
# les pièces rapportées sont des corps neufs, dans un composant fixe dw-frame.
#
# CE QU'IL GARANTIT
# - dw-frame-rail-l / -r : longerons, section rectangulaire creuse, paroi frame_wall, de la queue à frame_rail_x1 ;
# - dw-frame-pivot-l / -r : équerres de pivot en aluminium posées sur les longerons ;
# - dw-frame-tail (traverse de queue, fendue au milieu pour le talon du bras et le renvoi), dw-frame-mast (platine du
#   pied de mât, percée pour le brin), dw-frame-sheave (chape du renvoi sous le socle), dw-frame-deck-rear / -front /
#   -nose (panneaux), dw-frame-spacer-* (entretoises des vis de nageoires) ;
# - dw-pod-shell (le carénage de nez) reste d'un seul tenant ;
# - aucune pièce rapportée ne touche le bras, la roue, le garde-roue, les ailes ni les cônes sur tout le débattement ;
# - chaque vis de nageoire est accessible à la clé depuis l'ouverture du bras dans au moins une position du bras.
# CE QU'IL NE GARANTIT PAS : la tenue (ordres de grandeur dans st44 et st45) ; les platines des pivots d'ailes et les
#   inserts ne sont pas encore dessinés.
# Formes théoriques, cotes en paramètres (dw01) ; à rejouer après dw04_pod.
import math
import sys

import dw_common as dw
import dw04_pod
import dw11b_droop_stop
import dw_rods

P = "dw-frame-"
CUT = "dw-framecut-"
NAME = "dw-frame"
FIN_X = (180.0, 60.0, -170.0, -290.0, -410.0, -530.0, -585.0)            # vis des nageoires (convenu avec Skippy, échanges 179 et 186 : pas de vis à X 300, la nageoire y est trop étroite)
ALU, CARBON = "#b8c0c8", "#20242a"
GLASS = 0.3                                                               # opacité des pièces du châssis (échange 218)
KEY = 30.0                                                                # longueur de clé à loger devant une tête de vis


def purge(d):
    n = dw.purge_rig(d) + dw11b_droop_stop.purge(d)  # le gréement et la butée de détente s'accrochent aux longerons : ils partent d'abord
    return n + (1 if dw.delete_component(d, NAME) else 0) + dw.delete_features(d, P) + dw.delete_features(d, CUT)


def main():
    c = dw.Checks()
    with dw.open_model() as d:
        v = dw.values(d)
        arm = dw_rods.Rods(v)
        g = dw04_pod.layout(v, arm)
        if "frame_sole_t" not in v:
            print("Parametres absents : rejouer dw01_parameters d'abord.")
            return 1
        print("Purge : {} element(s) retire(s)".format(purge(d)))        # la purge rend dw-pod-shell entier (fonction dw-framecut-clear retirée)
        if "dw-pod-shell" not in dw.bodies(d):
            print("Planche absente : rejouer dw04_pod d'abord.")
            return 1
        jl = dw.joints(d)["by_name"]
        if "dw-j-pivot" in jl:
            d.call("joint.drive", joint="dw-j-pivot", value=0.0, quiet=True)
        b = dw.bodies(d)
        pod = dw.bbox(b["dw-pod-shell"])
        base = v["wheel_axle_z"] + v["swing_axle_below_cruise"]
        deck, half, inner, w, r = base + v["pod_thickness"], v["pod_width"] / 2, g["hw_p"], v["frame_wall"], v["pod_chine_r"]
        pv = dw.bbox(b["dw-swing-pivot"])
        px = (pv[0] + pv[3]) / 2
        x0, x1 = pod[0], v["frame_rail_x1"]
        x_open = px + g["u_back"] + 5.0              # début de l'ouverture du bras
        xt = x0 + v["frame_tail_len"]            # bout avant de la traverse de queue
        tube_x = v["asm_foot_ahead"]
        slot = v["pod_heel_slot_w"]

        def cut(name, lo, hi, op="cut"):
            d.call("solid.box", name=CUT + name, corner=lo, length=hi[0] - lo[0], width=hi[1] - lo[1], height=hi[2] - lo[2], operation=op, targets=["dw-pod-shell"])

        def part(name, lo, hi, color):
            n = P + name
            d.call("solid.box", name=n, body_name=n, corner=lo, length=hi[0] - lo[0], width=hi[1] - lo[1], height=hi[2] - lo[2], operation="new")
            # DEMANDE Steven 2026-12-27 (échange 218) : pièces du châssis translucides, pour voir le gréement dedans
            d.call("appearance.assign", bodies=[n], color=color, opacity=GLASS)
            return n

        # Premier essai : garder les longerons dans dw-pod-shell en remplissant le congé par une boîte ajoutée -> le booléen
        # échoue (faces confondues avec le congé). Les longerons sont donc des corps neufs, et dw-pod-shell ne garde que
        # le carénage de nez, devant frame_rail_x1.
        # ailes au bord (échange 195) : arbre de chaque aile à travers le longeron, talon intérieur à travers la platine du pied de mât
        edge = v.get("wing_edge", 0) > 0.5
        wp = dw04_pod.Frame(arm).point(g["u_wing"], 0.0, v["wing_pivot_w"])
        wd = v.get("wing_edge_hub_d", 0.0) + 2.0
        # Échange 216 : l'ancien carénage de nez (échancrure et poche des ailes centrales) disparaît lui aussi ; le nez
        # arrondi est un corps neuf du châssis (dw-frame-nose). Essai du 2026-12-27 : la coupe totale passe, le corps
        # dw-pod-shell disparaît et revient quand la fonction est purgée.
        cut("clear", [x0 - 5.0, -half - 5.0, base - 5.0], [pod[3] + 5.0, half + 5.0, pod[5] + 5.0])
        st, nt, nl, sd, sr = v["frame_sole_t"], v["frame_nose_plate_t"], v["frame_nose_plate_len"], v["rig_strand_d"], v["rig_sheave_r"]
        xn, pz = v["rig_nose_x"], (pv[2] + pv[5]) / 2
        gx, gz = px - v["rig_tail_back"], pz - v["rig_tail_below"]             # point de guidage de queue du brin de la roue
        nose_r = math.hypot(v["rig_rail_y"] - v["rig_bal_y"], v["rig_rail_z"] - v["rig_strand_z"]) / 2      # poulie de nez du brin de la roue
        win_nose = [[xn - 40.0, inner - 1.0, v["rig_rail_z"] - 16.0], [xn + 40.0, inner + w + 1.0, v["rig_rail_z"] + 16.0]]
        win_tail = [[x0 + 6.0, inner - 5.0, gz - 9.0], [gx + sr + 30.0, inner + w + 1.0, gz + 9.0]]
        rails = []
        for s, sg in (("l", 1.0), ("r", -1.0)):
            y = sorted((sg * inner, sg * half))
            n = part("rail-" + s, [x0, y[0], base], [x1, y[1], deck], CARBON)
            y = sorted((sg * (inner + w), sg * (half - w)))
            d.call("solid.box", name=n + "-bore", corner=[x0 + w, y[0], base + w], length=x1 - x0 - 2 * w, width=y[1] - y[0], height=deck - base - 2 * w, operation="cut", targets=[n])
            if edge:     # palier de l'aile : l'arbre traverse les deux parois du longeron
                d.call("solid.cylinder", name=n + "-wing", base=[wp[0], sg * (inner - 1.0), wp[2]], axis=[0, sg, 0], diameter=wd, height=half - inner + 2.0, operation="cut", targets=[n])
            if s == "l":       # fenêtres de la paroi intérieure : poulie de nez et poulie de queue du brin de la roue (étude st56)
                for wn, (lo, hi) in (("nose", win_nose), ("tail", win_tail)):
                    d.call("solid.box", name=n + "-win-" + wn, corner=lo, length=hi[0] - lo[0], width=hi[1] - lo[1], height=hi[2] - lo[2], operation="cut", targets=[n])
            rails.append(n)
            # équerre de pivot en aluminium, posée sur le longeron : elle remplace le palier de la planche pleine
            y = sorted((sg * inner, sg * (inner + 6.0)))
            rails.append(part("pivot-" + s, [px - 60.0, y[0], deck], [px + 60.0, y[1], pod[5]], ALU))
        new = []
        n = part("tail", [x0, -inner, base], [xt, inner, deck], ALU)
        # traverse pliée ou usinée, ouverte dessous : parois et dessus de 4 mm [H]
        d.call("solid.box", name=n + "-hollow", corner=[x0 + 4.0, -inner + 4.0, base - 1.0], length=xt - x0 - 8.0, width=2 * inner - 8.0, height=deck - base - 3.0, operation="cut", targets=[n])
        d.call("solid.box", name=n + "-slot", corner=[x0 + 20.0, -slot / 2, base - 1.0], length=xt - x0, width=slot, height=deck - base + 2.0, operation="cut", targets=[n])
        lo, hi = win_tail
        d.call("solid.box", name=n + "-win", corner=lo, length=hi[0] - lo[0], width=hi[1] - lo[1], height=hi[2] - lo[2], operation="cut", targets=[n])
        new.append(n)
        t, pt = v["frame_panel_t"], v["frame_plate_t"]
        n = part("deck-rear", [xt, -inner, deck - t], [x_open, inner, deck], "#2e9e5b")
        d.call("solid.box", name=n + "-slot", corner=[xt - 1.0, -slot / 2, deck - t - 1.0], length=x_open - xt + 2.0, width=slot, height=t + 2.0, operation="cut", targets=[n])
        new.append(n)
        n = part("mast", [v["frame_mast_x0"], -inner, deck - pt], [v["frame_mast_x1"], inner, deck], ALU)
        d.call("solid.cylinder", name=n + "-hole", base=[tube_x, 0.0, deck - pt - 1.0], axis=[0, 0, 1], diameter=16.0, height=pt + 2.0, operation="cut", targets=[n])
        if edge:         # lumières des talons : du talon vertical (aile à plat) au talon penché de wing_drop_max vers l'avant
            reach = (v["wing_edge_heel_len"] + v["wing_heel_r"]) * math.sin(math.radians(v["wing_drop_max"]))
            # la lumière va jusqu'au galet du brin du talon, logé dedans (échange 216)
            reach = max(reach, v["rig_galet_x"] + v["rig_galet_r"] + 2.0 - (wp[0] + v["wing_heel_d"] / 2 + 4.0))
            for s, sg in (("l", 1.0), ("r", -1.0)):
                y = sorted((sg * (v["wing_edge_heel_y"] - v["wing_heel_w"] / 2 - 4.0), sg * (v["wing_edge_heel_y"] + v["wing_heel_w"] / 2 + 4.0)))
                d.call("solid.box", name=n + "-heel-" + s, corner=[wp[0] - v["wing_heel_d"] / 2 - 4.0, y[0], deck - pt - 1.0], length=reach + v["wing_heel_d"] + 8.0, width=y[1] - y[0], height=pt + 2.0, operation="cut", targets=[n])
        new.append(n)
        # chape de la poulie sous le socle : deux joues, le brin part vers l'AVANT (échanges 207 et 213) ; 17 kN à 12 kN de tension
        for s, sg in (("l", 1.0), ("r", -1.0)):
            y = sorted((sg * 8.0, sg * 13.0))
            new.append(part("sheave-" + s, [tube_x - 10.0, y[0], v["rig_strand_z"] + 2.0], [tube_x + 2 * sr + 10.0, y[1], deck - pt], ALU))
        new.append(part("deck-front", [v["frame_deck_x0"], -inner, deck - t], [v["frame_mast_x0"], inner, deck], "#2e9e5b"))
        new.append(part("deck-nose", [v["frame_mast_x1"], -inner, deck - t], [x1, inner, deck], "#2e9e5b"))
        # semelles en polyéthylène UHMW, pleine longueur (décisions des échanges 211 et 212)
        for s, sg in (("l", 1.0), ("r", -1.0)):
            y = sorted((sg * inner, sg * half))
            new.append(part("sole-" + s, [x0, y[0], base - st], [x1, y[1], base], "#f2f2ee"))
        # nez arrondi, court, plein entre les longerons (décision de l'échange 202) : demi super-ellipse en plan
        nz = P + "nose"
        d.call("sketch.create", name=nz + "-sk", plane={"origin": [x1, 0.0, base - st], "x_dir": [1, 0, 0], "y_dir": [0, 1, 0]})
        d.call("sketch.line", points=[[0.0, -half]] + [[v["frame_nose_len"] * math.cos(math.radians(a)) ** v["frame_nose_blunt"], half * math.sin(math.radians(a))] for a in range(-88, 89, 4)] + [[0.0, half]], closed=True)
        d.call("sketch.finish")
        d.call("solid.extrude", sketch=nz + "-sk", distance=deck - base + st, name=nz, operation="new", body_name=nz)
        d.call("appearance.assign", bodies=[nz], color="#8a929c", opacity=GLASS)
        new.append(nz)
        # traverse de nez : deux platines d'aluminium qui prennent les poulies de nez en chape (étude st57), percées de
        # trois positions d'axe par poulie (réglage, échange 207)
        axes = ((v["rig_bal_y"] + v["rig_rail_y"]) / 2, (v["rig_bal_y"] - v["rig_bal_len"]) / 2)
        for name, z in (("nose-bottom", base), ("nose-top", deck - t - nt)):
            n = part(name, [xn - nl / 2, -inner, z], [x1, inner, z + nt], ALU)                 # jusqu'au bout des longerons : elles tiennent la cloison du tampon
            for i, ya in enumerate(axes):
                if i == 0:
                    continue            # poulie du brin de roue : son axe coulisse dans une lumière (tampon de tension, plus bas) ; plus de trous de réglage ici
                for k in (-1, 0, 1):
                    d.call("solid.cylinder", name="{}-axis-{}{}".format(n, i, k + 1), base=[xn + k * 2 * v["rig_hole_pitch"], ya, z - 1.0], axis=[0, 0, 1], diameter=10.0, height=nt + 2.0, operation="cut", targets=[n])
            new.append(n)
        # TAMPON DE TENSION DANS LE NEZ (décision de Steven, 2026-12-27, échange 240 ; étude st62). Le tampon de fin de
        # course du ressort commun ne loge pas dans le pied de mât. Il est ici, sur le demi-tour du brin de roue : l'axe de
        # la poulie de nez (20 mm) coulisse vers l'arrière dans une lumière de chaque platine ; un étrier (un plat dessus,
        # un plat dessous, une plaque d'appui) écrase le tampon contre une cloison fixe au bout des platines. Le fond des
        # lumières est la butée franche. Chariot immobile sous 11,0 kN, 23,3 kN au bout de 23,5 mm [H : comportement du
        # polyuréthane à confirmer par un fournisseur]. Pièces dessinées AU REPOS, fixes : aucune liaison ne les mène.
        bs, bl, bw, bh, pd = v["frame_buf_stroke"], v["frame_buf_len"], v["frame_buf_w"], v["frame_buf_h"], v["frame_buf_pin_d"]
        cy, cz = axes[0], (v["rig_strand_z"] + v["rig_rail_z"]) / 2
        tilt = -(v["rig_rail_z"] - v["rig_strand_z"]) / (v["rig_rail_y"] - v["rig_bal_y"])       # dy/dz de l'axe incliné de la poulie
        z_lo, z_hi = base - st, deck
        y_lo, y_hi = cy + tilt * (z_lo - cz), cy + tilt * (z_hi - cz)
        n = P + "buf-pin"
        d.call("solid.cylinder", name=n, body_name=n, base=[xn, y_lo + tilt * 3.5, z_lo + 3.5], axis=[0.0, y_hi - y_lo, z_hi - z_lo], diameter=pd, height=math.hypot(y_hi - y_lo, z_hi - z_lo) * (1 - 7.0 / (z_hi - z_lo)), operation="new")       # 3,5 mm de retrait à chaque bout : l'axe est incliné, le coin de son bout dépasserait le pont
        d.call("appearance.assign", bodies=[n], color="#5d6d7e")
        new.append(n)
        x_push = x1 + bl
        for name, zc, plate in (("bottom", base + nt / 2, "nose-bottom"), ("top", deck - t - nt / 2, "nose-top")):
            yc = cy + tilt * (zc - cz)
            d.call("solid.box", name="{}{}-slot".format(P, plate), corner=[xn - bs, yc - pd / 2 - 1.0, zc - nt], length=bs, width=pd + 2.0, height=2 * nt, operation="cut", targets=[P + plate])
            for k, x in enumerate((xn - bs, xn)):
                d.call("solid.cylinder", name="{}{}-slot-end{}".format(P, plate, k), base=[x, yc, zc - nt], axis=[0, 0, 1], diameter=pd + 2.0, height=2 * nt, operation="cut", targets=[P + plate])
        BAR_W = 44.0                # plats de l'étrier : 30 mm à l'étude st62, élargis pour la section nette au droit de l'axe de 20
        bars = []
        for name, z0, yb in (("bottom", z_lo, y_lo), ("top", deck - t, y_hi)):
            bars.append(part("buf-bar-" + name, [xn - BAR_W / 2, yb - BAR_W / 2, z0], [x_push + 5.0, yb + BAR_W / 2, z0 + st if name == "bottom" else deck], "#e67e22"))
        new += bars
        new.append(part("buf-push", [x_push, cy - bw / 2 - 3.0, z_lo], [x_push + 5.0, cy + bw / 2 + 3.0, z_hi], "#e67e22"))
        new.append(part("buf-wall", [x1 - 8.0, cy - bw / 2 - 12.0, base + nt], [x1, cy + bw / 2 + 12.0, deck - t - nt], ALU))
        new.append(part("buf-pad", [x1, cy - bw / 2, cz - bh / 2], [x_push, cy + bw / 2, cz + bh / 2], "#27ae60"))
        # logement dans le nez (ouvert dessus et dessous : capot à dessiner) et passage du plat du dessus dans la tôle de pont
        pocket = [[x1 - 1.0, cy - bw / 2 - 6.0, z_lo - 1.0], [x_push + 6.0, cy + bw / 2 + 6.0, z_hi + 1.0]]
        d.call("solid.box", name=P + "nose-pocket", corner=pocket[0], length=pocket[1][0] - pocket[0][0], width=pocket[1][1] - pocket[0][1], height=pocket[1][2] - pocket[0][2], operation="cut", targets=[P + "nose"])
        d.call("solid.box", name=P + "deck-nose-slot", corner=[xn - BAR_W / 2 - bs - 2.0, y_hi - BAR_W / 2 - 2.0, deck - t - 1.0], length=x1 - (xn - BAR_W / 2 - bs - 2.0) + 1.0, width=BAR_W + 4.0, height=t + 2.0, operation="cut", targets=[P + "deck-nose"])
        spacers = []
        for s, sg in (("l", 1.0), ("r", -1.0)):
            for k, x in enumerate(FIN_X):
                n = "{}spacer-{}{}".format(P, s, k)
                d.call("solid.cylinder", name=n, body_name=n, base=[x, sg * (inner + w), v["frame_fin_z"]], axis=[0, sg, 0], diameter=v["frame_spacer_d"], height=half - inner - 2 * w, operation="new")
                d.call("appearance.assign", bodies=[n], color=ALU)
                spacers.append(n)
        dw.to_component(d, NAME, P, grounded=True)

        b = dw.bodies(d)
        nose = dw.bbox(b[P + "nose"])
        c.true("la planche pleine a disparu, toutes les pieces rapportees existent", all(x in b for x in new + spacers + rails) and not [x for x in b if x.startswith("dw-pod-shell")],
               "{} pieces".format(len(new + spacers + rails)))
        c.equal("nez arrondi : devant les longerons, sur toute la largeur, de la semelle au pont", nose, [x1, -half, base - st, x1 + v["frame_nose_len"], half, deck], tol=2e-3)
        c.equal("semelle gauche : sous tout le longeron", dw.bbox(b[P + "sole-l"]), [x0, inner, base - st, x1, half, base], tol=1e-3)
        np_ = dw.bbox(b[P + "nose-bottom"])
        c.true("traverse de nez : entre les longerons, derriere leur bout, la poulie de nez du brin de roue tient entre les platines",
               np_[3] < x1 + 1e-6 and abs(np_[1] + inner) < 1e-3 and xn + nose_r + sd < x1 and base + nt < v["rig_strand_z"] - 5.0 - 0.5,
               "platines de X {:.0f} a {:.0f} ; poulie de rayon {:.0f} jusqu'a X {:.0f}".format(np_[0], np_[3], nose_r, xn + nose_r))
        # tampon de tension : il tient dans le nez et entre les platines, gonflé ; étrier, axe et matage à 23,3 kN (st62)
        f1, f0 = 23.3e3, 11.0e3
        pre = f0 / ((f1 - f0) / bs)
        swell = math.sqrt(bl / (bl - bs))                                      # volume constant : côtés de la section au bout
        gap_z = (deck - t - nt) - (base + nt)
        side = x1 + v["frame_nose_len"] * math.cos(math.asin((cy + bw / 2 + 6.0) / half)) ** v["frame_nose_blunt"]
        c.true("tampon de tension : gonfle au bout de sa course, il garde du jeu entre les platines ; son logement tient dans le nez",
               bh * swell <= gap_z - 3.0 and side - (x_push + 6.0) >= 3.0 and (pre + bs) / (bl + pre) <= 0.35,
               "{:.0f} x {:.0f} mm au bout pour {:.0f} mm entre platines ; ecrasement {:.0f} % au repos, {:.0f} % au bout [H polyurethane] ; {:.0f} mm de paroi de nez au coin du logement".format(bw * swell, bh * swell, gap_z, 100 * pre / (bl + pre), 100 * (pre + bs) / (bl + pre), side - (x_push + 6.0)))
        span = gap_z + 2 * nt + st
        hub = 30.0                                                             # [H] longueur de moyeu qui répartit la charge sur l'axe
        pin_bend = (f1 / 2 * (span / 2 - hub / 4)) / (math.pi * pd ** 3 / 32)
        bar_net = f1 / 2 / (st * (BAR_W - pd))
        c.true("tampon de tension : axe de la poulie et etrier tiennent 23,3 kN [H acier 640 MPa, 7075 503 MPa, calcul a la main]", pin_bend < 640.0 / 1.5 and bar_net < 503.0 / 1.5,
               "axe de {:.0f} : {:.0f} MPa en flexion sur {:.0f} mm ; plats : {:.0f} MPa en section nette".format(pd, pin_bend, span, bar_net))
        # tenue en compression (étude st57) : flambage vertical du longeron entre la platine du pied de mât et la queue
        i_v = ((half - inner) * (deck - base) ** 3 - (half - inner - 2 * w) * (deck - base - 2 * w) ** 3) / 12
        ei = 17000.0 * i_v + 120000.0 * 2 * (half - inner) * v["frame_ud_t"] * ((deck - base) / 2) ** 2
        pcr = math.pi ** 2 * ei / (v["frame_mast_x1"] - gx) ** 2 / 1e3
        c.true("longeron gauche : flambage vertical avec les plis en long, marge >= 2,5 sur la compression a 15,5 kN de tension [H modules 17 et 120 GPa]",
               pcr / 13.8 >= 2.5, "{:.0f} kN pour 13,8 kN ; plis de {:.1f} mm, {:.2f} kg les deux longerons".format(pcr, v["frame_ud_t"], 4 * (half - inner) * v["frame_ud_t"] * (x1 - x0) * 1.55e-6))
        rail_section = (half - inner) * (deck - base) - (half - inner - 2 * w) * (deck - base - 2 * w)
        rail_vol = (x1 - x0) * (half - inner) * (deck - base) - (x1 - x0 - 2 * w) * (half - inner - 2 * w) * (deck - base - 2 * w)
        rail_r_vol = rail_vol - (2 * w * math.pi * wd * wd / 4 if edge else 0.0)
        rail_vol -= w * sum((hi[0] - lo[0]) * (hi[2] - lo[2]) for lo, hi in (win_nose, win_tail))
        if edge:
            rail_vol -= 2 * w * math.pi * wd * wd / 4
            c.true("ailes au bord : le palier de l'aile tient dans la hauteur creuse du longeron, les lumieres des talons restent dans la platine du pied de mat",
                   wp[2] - wd / 2 >= base + w - 0.6 and v["frame_mast_x0"] < wp[0] - v["wing_heel_d"] / 2 - 4.0 and wp[0] + reach + v["wing_heel_d"] / 2 + 4.0 < v["frame_mast_x1"],
                   "axe d'aile a X {:.0f}, Z {:.1f} ; lumieres de X {:.0f} a {:.0f}".format(wp[0], wp[2], wp[0] - v["wing_heel_d"] / 2 - 4.0, wp[0] + reach + v["wing_heel_d"] / 2 + 4.0))
        c.equal("longeron gauche : tube rectangulaire creux, paroi de {:.0f} mm, bouts fermes, deux fenetres".format(w), b[P + "rail-l"]["volume_mm3"], rail_vol, tol=1e-3 * rail_vol)
        c.equal("longeron gauche : de la queue a frame_rail_x1, de Y {:.0f} a {:.0f}, de la base au pont".format(inner, half), dw.bbox(b[P + "rail-l"]), [x0, inner, base, x1, half, deck], tol=1e-3)
        c.equal("longeron droit : le meme, sans fenetre", b[P + "rail-r"]["volume_mm3"], rail_r_vol, tol=1e-3 * rail_r_vol)
        carbon = 2 * rail_vol * 1.55e-6
        tl, ms = dw.bbox(b[P + "tail"]), dw.bbox(b[P + "mast"])
        c.equal("traverse de queue : entre les longerons, sur toute l'epaisseur", tl, [x0, -inner, base, xt, inner, deck], tol=1e-3)
        c.equal("platine du pied de mat : entre les longerons, dessus au niveau du pont", ms, [v["frame_mast_x0"], -inner, deck - pt, v["frame_mast_x1"], inner, deck], tol=1e-3)
        c.true("le fut tombe au milieu de la platine du pied de mat", v["frame_mast_x0"] + 52.0 <= tube_x <= v["frame_mast_x1"] - 52.0, "fut a X {:.0f}, socle de 104".format(tube_x))
        top = max(dw.bbox(b[x])[5] for x in new)
        c.true("rien de rapporte au-dessus du pont", top <= deck + 1e-6, "Z {:.0f} au plus haut, pont a {:.0f}".format(top, deck))
        c.true("entretoises des vis de nageoires : dans le tube, sous la paroi du haut", v["frame_fin_z"] + v["frame_spacer_d"] / 2 <= deck - w and all(x0 + w < x < x1 - w for x in FIN_X),
               "de Z {:.0f} a {:.0f}, interieur jusqu'a {:.0f}".format(v["frame_fin_z"] - v["frame_spacer_d"] / 2, v["frame_fin_z"] + v["frame_spacer_d"] / 2, deck - w))

        if "dw-j-pivot" in jl:
            lim = jl["dw-j-pivot"]["values"][0]["limits"]
            wings = "dw-j-wing-l" in jl
            lw = jl["dw-j-wing-l"]["values"][0]["limits"] if wings else (0.0, 0.0)
            movers = sorted(x for x in b if x.startswith(("dw-swing-", "dw-wheel-", "dw-guard-", "dw-wing-")))
            # gabarits d'accès : devant chaque tête de vis, côté ouverture, la place d'une clé
            keys = []
            for k, x in enumerate(FIN_X):
                n = "dw-frame-key-{}".format(k)
                d.call("solid.cylinder", name=n, body_name=n, base=[x, inner - KEY, v["frame_fin_z"]], axis=[0, 1, 0], diameter=12.0, height=KEY, operation="new")
                keys.append(n)
            worst, free = [], set()
            for k in range(9):
                a = lim[0] + (lim[1] - lim[0]) * k / 8
                d.call("joint.drive", joint="dw-j-pivot", value=a, quiet=True)
                for wv in ((lw[0], (lw[0] + lw[1]) / 2, lw[1]) if wings else (0.0,)):
                    for j in ("dw-j-wing-l", "dw-j-wing-r"):
                        if wings:
                            d.call("joint.drive", joint=j, value=wv, quiet=True)
                    worst += [(i["volume_mm3"], i["a"], i["b"], a, wv) for i in d.call("inspect.interference", bodies=new + spacers + rails, against=movers)["interferences"] if i["volume_mm3"] > 1]
                blocked = {i["a"] for i in d.call("inspect.interference", bodies=keys, against=movers)["interferences"] if i["volume_mm3"] > 1}
                free |= set(keys) - blocked
            for j in ("dw-j-wing-l", "dw-j-wing-r", "dw-j-pivot"):
                if j in jl:
                    d.call("joint.drive", joint=j, value=0.0, quiet=True)
            dw.delete_features(d, "dw-frame-key-")
            c.true("aucun contact des pieces rapportees avec bras, roue, garde-roue, ailes et cones (9 positions du bras x 3 des ailes)", not worst,
                   " ; ".join("{}/{} {:.1f} cm3 (bras {:+.0f}, ailes {:+.0f})".format(h[1], h[2], h[0] / 1e3, h[3], h[4]) for h in sorted(worst, reverse=True)[:5]))
            c.true("chaque vis de nageoire est accessible a la cle dans au moins une position du bras", len(free) == len(keys),
                   "inaccessibles : {}".format(sorted(set(keys) - free)) if len(free) != len(keys) else "{} vis par cote".format(len(keys)))
        else:
            print("Liaisons absentes : controles de collision et d'acces reportes (rejouer ce script apres dw07_joints et dw10_wheel_guard).")
        sole = 2 * b[P + "sole-l"]["volume_mm3"] * 0.94e-6
        alu = sum(b[x]["volume_mm3"] for x in (P + "tail", P + "mast", P + "sheave-l", P + "sheave-r", P + "nose-top", P + "nose-bottom")) * 2.70e-6
        if not c.failures:
            dw.save(d)
            dw.screenshot(d, "dw04b_frame.png", view=None, camera={"target": [60, 0, 500], "yaw": math.radians(35), "pitch": math.radians(30), "distance": 2600})
            dw.screenshot(d, "dw04b_frame_top.png", view="top")
    print("Chassis en echelle : longerons de X {:.0f} a {:.0f}, {:.2f} kg de carbone [H densite 1,55] ; traverse de queue, platine du pied de mat, chape et traverse de nez : {:.2f} kg d'aluminium avant ajourage [H] ; semelles {:.2f} kg".format(x0, x1, carbon, alu, sole))
    return c.summary("dw04b_frame")


if __name__ == "__main__":
    sys.exit(main())
