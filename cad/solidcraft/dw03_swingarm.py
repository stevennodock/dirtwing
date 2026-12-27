# DirtWing / SolidCraft — le bras oscillant À JONCS SERRÉS : cinq joncs carbone par côté, platines et cadres alu.
# Usage : py -3.13 cad/solidcraft/dw03_swingarm.py      (après dw01_parameters et dw02_wheel)
#
# Décisions de Steven (2026-12-22), détaillées en tête de dw_rods.py : cinq joncs carbone pleins
# de 12 mm par côté (A à E), droits et d'un seul tenant ; ils sont enserrés par une platine à l'axe
# de roue, trois cadres et une platine au pivot, en aluminium 7075 usiné ; chaque pièce de serrage
# est un empilage noyau central (deux demi-noyaux) + deux chapeaux, traversé par ses vis ; panneau
# extérieur oblique ; bouchons jaunes à l'avant. Étude qui a précédé : studies/st07_clamped_rods.py.
# Ce script remplace le treillis collé (conservé dans studies/st08_glued_truss.py).
#
# Ce que le script garantit :
# - dw-swing-rod-<l|r>-<a..e> : les joncs, un corps chacun ;
# - dw-swing-plug-<côté>-<a..e> : bouchons jaunes des bouts avant, référence en relief (G-A … D-E) ;
# - dw-swing-lug-<pièce>-<côté>-<capi|corei|coreo|capo> : empilages de serrage ; pièce = a (axe de
#   roue), f1 à f3 (cadres), p (pivot) ; capi chapeau côté roue, corei et coreo demi-noyaux, capo
#   chapeau extérieur ;
# - dw-swing-pulley-heel/foot-<côté>, dw-swing-pin-* : poulies de talon et de pied et leurs axes,
#   PROVISOIRES (disques pleins), en attente de l'analyse fonctionnelle ;
# - dw-swing-axle, -pivot : les axes.
# La nomenclature et l'ordre de serrage sont écrits dans model/dw03_serrage.md.
# POSE DESSINÉE : la croisière (axe de roue swing_axle_below_cruise sous la base de planche).
# Le composant dw-swing n'est lié à rien pour l'instant : pivot sur la planche à venir (point p1
# de dw-swing-refs-sk).
#
# La géométrie est PROCÉDURALE : calculée par dw_rods.Rods à partir des paramètres swing_*.
# Après un changement de paramètre, relancer ce script.

import math
import os
import sys

import dw_common as dw
import dw_rods

NAME = "dw-swing"
P = NAME + "-"
REFS_SK = P + "refs-sk"                         # p1 = pivot du bras, dans le plan médian
MID = {"origin": [0, 0, 0], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]}
WHEEL = ["dw-wheel-tire", "dw-wheel-rim", "dw-wheel-spokes", "dw-wheel-sprocket"]
RHO_ALU, RHO_CARBON, RHO_PLUG = 2.8e-3, 1.6e-3, 1.03e-3      # g/mm3 : 7075, jonc pultrudé, polyamide
MAX_SWING = 30.0                                # inclinaison maxi admise du bras de part et d'autre (deg)
CHAIN_HALF_W = 8.5                              # demi-largeur d'une chaîne 520


def build(d, arm):
    built = dw_rods.build(d, arm, P)
    pivot = arm.pivot()
    d.call("sketch.create", name=REFS_SK, plane=MID)
    d.call("sketch.point", point=[pivot[0], pivot[2]])
    d.call("sketch.finish")
    dw.to_component(d, NAME, P, grounded=False)
    mine = [x for x in dw.bodies(d) if x.startswith(P)]
    for key, color, pbr in (("-rod-", "#1b1c1f", {"metallic": 0.2, "roughness": 0.35, "dielectric_ior": 1.5}),
                            ("-plug-", "#d8a428", {"metallic": 0.0, "roughness": 0.6, "dielectric_ior": 1.5}),
                            ("-conn-", "#f2c200", {"metallic": 0.0, "roughness": 0.55, "dielectric_ior": 1.5}),
                            ("-tube-", "#1b1c1f", {"metallic": 0.2, "roughness": 0.35, "dielectric_ior": 1.5}),
                            ("-lug-", "#b9bec6", {"metallic": 1.0, "roughness": 0.45, "dielectric_ior": 1.5}),
                            ("-pulley-", "#c0392b", {"metallic": 0.6, "roughness": 0.4, "dielectric_ior": 1.5})):
        d.call("appearance.assign", bodies=[x for x in mine if key in x], color=color, opacity=1, pbr=pbr)
    d.call("appearance.assign", bodies=[P + "axle", P + "pivot"] + [x for x in mine if "-pin-" in x], color="#8a8f98", opacity=1,
           pbr={"metallic": 1.0, "roughness": 0.3, "dielectric_ior": 1.5})
    return built, pivot


TITLE = {"a": "Platine d'axe de roue", "p": "Platine de pivot"}
ROD_OF = {"TI": "haut, panneau intérieur", "TO": "haut, panneau extérieur", "BI": "bas, panneau intérieur", "BO": "bas, panneau extérieur", "K": "jonc du bas"}
KIND = {"web": "montant / traverse", "diag": "diagonale"}


def table(arm, built):
    lines = ["# Bras oscillant à joncs serrés : nomenclature et serrage (dw03_swingarm)", "",
             "## Joncs", "",
             "Cinq joncs carbone pleins de {:.0f} mm par côté, longueur {:.0f} mm, d'un seul tenant.".format(arm.a["rod_d"], arm.s_rear - arm.s_front),
             "Lettres : le U vu de l'arrière, de gauche à droite. La référence est en relief sur le bouchon jaune du bout avant.", "",
             "| Référence | Position |", "|---|---|"]
    where = {"TI": "haut, panneau intérieur (côté roue)", "TO": "haut, panneau extérieur", "BI": "bas, panneau intérieur (côté roue)",
             "BO": "bas, panneau extérieur", "K": "jonc du bas"}
    lines += ["| {} | {} |".format(label, where[name]) for label, name in built["labels"]]
    lines += ["", "## Pièces de serrage", "",
              "Chaque ensemble a trois pièces : un noyau d'un seul tenant (N) et deux capuchons vissés dessus, intérieur côté roue (I) et extérieur (E). Vis M{:.0f} traversantes, noyées dans les entretoises.".format(arm.a["screw_d"]),
              "Référence en relief sur chaque pièce : côté (G gauche, D droite), rang depuis l'axe de roue (1 à 5), pièce (N, I, E).",
              "Le jonc du bas (C) traverse un alésage fermé du noyau : il s'enfile par le bout et se colle.", "",
              "| Ensemble | Noyau | Capuchon intérieur | Capuchon extérieur |", "|---|---|---|---|"] + [
                  "| {} ({}) | {} | {} | {} |".format(TITLE[n], "gauche" if r["core"][0] == "G" else "droite", r["core"], r["capi"], r["capo"]) for n, r in built["parts"]] + ["",
              "Positions des vis dans le repère du bras, depuis le centre de la pièce : (le long du bras vers le pivot, vers le dessus du U), en mm.",
              "Serrer dans l'ordre indiqué, en trois passes (approche, demi-couple, couple) : les colonnes de vis viennent en butée, les joncs ne sont pas écrasés.", ""]
    title = TITLE
    for spec, g in zip(arm.stations(), built["stations"]):
        c = spec["center"]
        lines.append("- **{}** : {} ; ordre de serrage {}".format(title[g["name"]], " ; ".join(
            "{} ({:+.0f}, {:+.0f})".format(k + 1, p[0] - c[0], p[1] - c[1]) for k, p in enumerate(g["ring"])), "-".join(str(x) for x in g["order"])))
    letters = {sd: {v: k for k, v in arm.letters(sg).items()} for sd, sg in (("l", 1), ("r", -1))}
    lines += ["", "## Connecteurs jaunes", "",
              "Trois rangs de cinq connecteurs par côté, à {} mm de l'axe de roue. Chaque connecteur est enfilé sur son jonc et collé ; il reçoit les tubes indiqués.".format(
                  " / ".join("{:.0f}".format(x) for x in dw_rods.RANKS)),
              "Numérotation : de l'axe de roue vers le pivot ; dans un rang : bas intérieur, bas extérieur, jonc du bas, haut intérieur, haut extérieur.", "",
              "| Référence | Rang | Jonc | Position | Tubes reçus (vers le connecteur) |", "|---|---|---|---|---|"]
    for sd, lt in (("l", "G"), ("r", "D")):
        num = {name: label for label, name, _ in built["truss"][sd]["labels"]}
        for label, name, br in built["truss"][sd]["labels"]:
            rod = name.rstrip("0123456789")
            lines.append("| {} | {} | {}-{} | {} | {} |".format(label, name[len(rod):], lt, letters[sd][rod], ROD_OF[rod],
                                                           ", ".join("{} {}".format(KIND[k].split(" / ")[0] if k == "diag" else "tube", num[to]) for to, k in br)))
    lines += ["", "## Tubes collés", "", "Longueur entre joncs, avant emmanchement. Côté droit identique (références D).", "",
              "| Repère | Type | Diamètre | Longueur (mm) | Entre |", "|---|---|---|---|---|"]
    num = {name: label for label, name, _ in built["truss"]["l"]["labels"]}
    for body, kind, length, p, q in built["truss"]["l"]["tubes"]:
        lines.append("| T{} | {} | {:.0f} x {:.0f} | {:.0f} | {} et {} |".format(body[-2:], KIND[kind], arm.a[kind + "_d"], arm.a[kind + "_wall"], length, num[p], num[q]))
    return lines


def check(d, c, arm, built, pivot):
    a, v = arm.a, dw.values(d)
    b = dw.bodies(d)
    mine = sorted(x for x in b if x.startswith(P))
    rods, plugs, lugs = ([P + x for x in built[k]] for k in ("rods", "plugs", "lugs"))
    pulleys = [x for x in mine if "-pulley-" in x]
    known = set(rods + plugs + lugs + pulleys + [P + "axle", P + "pivot"] + [x for x in mine if "-pin-" in x])
    tubes = [P + t[0] for sd in "lr" for t in built["truss"][sd]["tubes"]]
    conns = [P + x for sd in "lr" for x in built["truss"][sd]["conns"]]
    known |= set(tubes + conns)
    c.true("nombre de corps : 110, aucun corps inattendu", len(mine) == 110 and not set(mine) - known,
           "{} corps ; inattendus : {}".format(len(mine), sorted(set(mine) - known)[:12]))
    c.true("tous les corps sont fermes", all(b[x]["closed"] for x in mine), str([x for x in mine if not b[x]["closed"]]))
    # pivot : à swing_length de l'axe de roue, à la hauteur de croisière, derrière le pneu
    z_pivot = v["wheel_axle_z"] + v["swing_axle_below_cruise"] + v["swing_pivot_above_base"]
    c.equal("pivot : hauteur en croisiere", pivot[2], z_pivot)
    c.equal("pivot : distance a l'axe de roue", math.hypot(pivot[0], pivot[2] - v["wheel_axle_z"]), v["swing_length"])
    c.true("pivot derriere le pneu", pivot[0] < -v["wheel_tire_d"] / 2, "X = {:.0f}".format(pivot[0]))
    pts = {p["id"]: p["world"] for p in d.call("sketch.inspect", sketch=REFS_SK)["points"]}
    c.equal("pivot (reference de liaison)", pts["p1"], [pivot[0], 0, pivot[2]])
    pb, ab = dw.bbox(b[P + "pivot"]), dw.bbox(b[P + "axle"])
    c.equal("axe de pivot : centre", [(pb[0] + pb[3]) / 2, (pb[2] + pb[5]) / 2], [pivot[0], pivot[2]], tol=1e-4)
    c.equal("axe de roue : centre", [(ab[0] + ab[3]) / 2, (ab[2] + ab[5]) / 2], [0, v["wheel_axle_z"]], tol=1e-4)
    angles = [arm.angle(v["swing_axle_below_cruise"]), arm.angle(v["swing_axle_below_tense"]), arm.angle(-v["wheel_axle_z"])]
    c.true("inclinaisons croisiere / tendue / planche au sol dans +/- {:.0f} deg".format(MAX_SWING),
           all(abs(x) <= MAX_SWING for x in angles), "{:+.1f} / {:+.1f} / {:+.1f} deg".format(*angles))
    c.equal("debattement symetrique autour de l'horizontale", angles[0], -angles[2], tol=1e-6)
    # joncs : cinq par côté, pleins, d'un seul tenant, du bout avant à la platine de pivot
    c.equal("joncs : cinq par cote", len(rods), 10)
    for sg, side in ((1, "l"), (-1, "r")):
        for ref, name in arm.letters(sg).items():
            p0, p1 = (arm.rod_point(name, s) for s in (arm.s_front, arm.s_rear))
            length = math.dist(p0, p1)
            c.equal("jonc {}-{} : volume d'un cylindre plein de {:.0f} x {:.0f}".format(side, ref, a["rod_d"], length),
                    b[P + "rod-{}-{}".format(side, ref.lower())]["volume_mm3"], math.pi * a["rod_d"] ** 2 / 4 * length, tol=1e-4)
    front = arm.world(arm.s_front, 0, 0, 1)
    c.true("les joncs depassent l'axe de roue vers l'avant", front[0] > v["wheel_axle_d"], "bout des joncs a X = {:+.0f}".format(front[0]))
    lv = sum(b[P + "rod-l-" + k]["volume_mm3"] for k in "abcde")
    rv = sum(b[P + "rod-r-" + k]["volume_mm3"] for k in "abcde")
    c.equal("joncs : volumes gauche et droite egaux", lv, rv, tol=1e-6)
    oblique = math.degrees(math.atan((a["w_pivot"] - a["w_axle"]) / arm.L))
    lo = dw.bbox(b[P + "rod-l-a"])
    c.equal("panneau exterieur oblique : ecartement des joncs au bout avant et au bout arriere",
            [lo[1], lo[4]], [a["panel_inner_y"] + arm.W(arm.s_front) - arm.r, a["panel_inner_y"] + arm.W(arm.s_rear) + arm.r], tol=0.2)
    li = dw.bbox(b[P + "rod-l-e"])
    c.equal("panneau interieur parallele au plan de roue", [li[1], li[4]], [a["panel_inner_y"] - arm.r, a["panel_inner_y"] + arm.r], tol=1e-3)
    # bouchons : un par jonc, référence en relief
    c.equal("bouchons jaunes : un par jonc, references toutes differentes", [len(plugs), len({x for x, _ in built["labels"]})], [10, 10])
    r = d.call("inspect.interference", bodies=plugs, against=rods)
    hits = [(i["a"], i["b"], round(i["volume_mm3"])) for i in r["interferences"] if i["volume_mm3"] > 1]
    c.true("les bouchons coiffent les joncs sans les mordre", not hits, str(hits[:4]))
    # empilages : quatre pièces par station, vis, serrage
    c.true("pieces alu : une platine d'axe et une platine de pivot par cote",
           [g["name"] for g in built["stations"]] == ["a", "p"], str([g["name"] for g in built["stations"]]))
    for g in built["stations"]:
        name = g["name"]
        for part in ("capi", "core", "capo"):
            vl, vr = (b[P + "lug-{}-{}-{}".format(name, side, part)]["volume_mm3"] for side in "lr")
            c.equal("{} {} : gauche et droite en miroir (a la reference en relief pres)".format(name, part), vl, vr, tol=2e-3)
        c.true("{} : aucune vis dans un jonc (matiere >= 2 mm)".format(name), g["margin"] >= 2, "{:.2f} mm, {} vis".format(g["margin"], g["bolts"]))
        if name in ("a", "p"):
            c.true("{} : serrage en etoile (au moins 8 vis, en nombre pair, reparties autour de l'axe)".format(name),
                   g["bolts"] >= 8 and g["bolts"] % 2 == 0 and g["gap"] <= 120, "{} vis, ecart angulaire maxi {:.0f} deg".format(g["bolts"], g["gap"]))
            c.equal("{} : longueur de jonc enserree".format(name), g["grip"], a["grip"])
        else:
            c.true("{} : vis de part et d'autre de chaque jonc".format(name), g["bolts"] == 5, "{} vis".format(g["bolts"]))
    refs = [x for _, r in built["parts"] for x in r.values()]
    c.true("trois pieces par platine, 12 references toutes differentes", len(lugs) == 12 and len(set(refs)) == 12, "{} pieces, {} references".format(len(lugs), len(set(refs))))
    c.true("matiere autour des joncs >= swing_sleeve_wall", arm.wall_r - arm.r >= a["sleeve_wall"] - 1e-9 and arm.rib_r >= arm.wall_r,
           "{:.1f} mm aux bouts des fourreaux, {:.1f} aux noeuds".format(arm.wall_r - arm.r, arm.rib_r - arm.r))
    r = d.call("inspect.interference", bodies=lugs, against=rods)
    hits = sorted(((i["a"], i["b"], round(i["volume_mm3"])) for i in r["interferences"] if i["volume_mm3"] > 1), key=lambda t: -t[2])
    c.true("les berceaux epousent les joncs sans les mordre", not hits, "{} paire(s) {}".format(len(hits), str(hits[:4])))
    r = d.call("inspect.interference", bodies=lugs)
    hits = sorted(((i["a"], i["b"], round(i["volume_mm3"])) for i in r["interferences"] if i["volume_mm3"] > 5), key=lambda t: -t[2])
    c.true("les pieces d'un empilage se touchent sans se mordre", not hits, "{} paire(s) {}".format(len(hits), str(hits[:4])))
    # treillis entre les platines : connecteurs jaunes et tubes collés
    tl = built["truss"]["l"]
    cl = [x for x, _, _ in tl["labels"]] + [x for x, _, _ in built["truss"]["r"]["labels"]]
    c.true("connecteurs jaunes : 15 par cote, 30 references toutes differentes", len(conns) == 30 and len(set(cl)) == 30, "{} connecteurs, {} references".format(len(conns), len(set(cl))))
    c.equal("tubes colles par cote : 15 montants et traverses, 4 diagonales", [sum(1 for t in tl["tubes"] if t[1] == k) for k in ("web", "diag")], [15, 4])
    c.true("diagonales a plus de 15 deg des joncs", min(arm.diag_angles()) >= 15, " / ".join("{:.1f}".format(x) for x in arm.diag_angles()))
    for sd in "lr":
        for kind in ("web", "diag"):
            vol = sum(b[P + t[0]]["volume_mm3"] for t in built["truss"][sd]["tubes"] if t[1] == kind)
            want = sum(t[2] for t in built["truss"][sd]["tubes"] if t[1] == kind) * math.pi * a[kind + "_d"] ** 2 / 4
            c.equal("tubes {} {} : volume des cylindres dessines".format(kind, sd), vol, want, tol=1e-4)
    r = d.call("inspect.interference", bodies=tubes + conns, against=lugs + pulleys + [x for x in mine if "-pin-" in x])
    hits = [(i["a"], i["b"], round(i["volume_mm3"])) for i in r["interferences"] if i["volume_mm3"] > 1]
    c.true("le treillis ne touche ni les platines ni les poulies", not hits, str(hits)[:300])
    r = d.call("inspect.interference", bodies=tubes, against=rods)
    hits = [(i["a"], i["b"], round(i["volume_mm3"])) for i in r["interferences"] if i["volume_mm3"] > 1]
    c.true("les tubes s'arretent au ras des joncs", not hits, str(hits)[:300])
    # talon COUDÉ (décision du 2026-12-23) : cosse du tendon derrière et au-dessus du pivot ; poulie de pied devant
    hs, hh = arm.heel()
    heel_w = arm.world(hs, hh, 0, 1)
    c.equal("talon : du pivot a l'axe du tendon", math.hypot(heel_w[0] - pivot[0], heel_w[2] - pivot[2]), v["swing_heel_len"], tol=1e-6)
    full = math.radians(arm.angle(-v["wheel_axle_z"]) - arm.angle(v["swing_axle_below_cruise"]))      # rotation croisière -> planche au sol
    dx, dz = heel_w[0] - pivot[0], heel_w[2] - pivot[2]
    z_full = pivot[2] + dx * math.sin(full) + dz * math.cos(full)        # quand la roue monte, le talon descend
    c.true("talon horizontal planche au sol (a 1 deg pres)", abs(z_full - pivot[2]) < v["swing_heel_len"] * math.sin(math.radians(1.0)),
           "axe du tendon a {:+.1f} mm du pivot en hauteur".format(z_full - pivot[2]))
    c.true("talon au-dessus de la base de planche, planche au sol", z_full - v["swing_heel_r"] > pivot[2] - v["swing_pivot_above_base"],
           "bas de la cosse {:.0f} mm au-dessus de la base".format(z_full - v["swing_heel_r"] - (pivot[2] - v["swing_pivot_above_base"])))
    for key, (sv, hv), rr in (("heel", (hs, hh), v["swing_heel_r"]), ("foot", (arm.L - v["swing_foot_offset"], 0.0), v["swing_foot_r"])):
        ub, want = dw.bbox(b[P + "pulley-{}-l".format(key)]), arm.world(sv, hv, 0, 1)
        c.equal("poulie {} : centre et rayon".format(key), [(ub[0] + ub[3]) / 2, (ub[2] + ub[5]) / 2, (ub[3] - ub[0]) / 2], [want[0], want[2], rr], tol=1e-4)
    r = d.call("inspect.interference", bodies=pulleys, against=lugs + rods)
    hits = [(i["a"], i["b"], round(i["volume_mm3"])) for i in r["interferences"] if i["volume_mm3"] > 1]
    c.true("les poulies tournent librement dans la platine de pivot", not hits, str(hits)[:300])
    # roue, couronne, jeux
    r = d.call("inspect.interference", bodies=mine, against=WHEEL)
    hits = [(i["a"], i["b"], round(i["volume_mm3"])) for i in r["interferences"] if i["volume_mm3"] > 1]
    c.true("aucune collision bras / roue / couronne", not hits, str(hits)[:300])
    cap_face = min(dw.bbox(b[x])[1] for x in lugs if "-l-" in x)
    c.equal("capuchon cote roue : crete des demi-fourreaux", cap_face, a["panel_inner_y"] - arm.rib_r, tol=0.05)
    inner = min(dw.bbox(b[x])[1] for x in mine if "-l-" in x)          # point du bras gauche le plus proche du plan de roue (bouchons compris)
    c.true("jeu lateral moyeu / bras >= 5", inner - v["wheel_hub_w"] / 2 >= 5, "{:.1f} mm".format(inner - v["wheel_hub_w"] / 2))
    c.true("jeu lateral pneu / bras >= 20", inner - v["wheel_tire_w"] / 2 >= 20, "{:.1f} mm".format(inner - v["wheel_tire_w"] / 2))
    chain = inner - (v["wheel_sprocket_y"] + CHAIN_HALF_W)
    c.true("place reservee a la chaine, cote droit >= 5", chain >= 5, "{:.1f} mm entre la chaine et le bras".format(chain))
    w_axle = 2 * max(dw.bbox(b[x])[4] for x in mine if "-lug-a-l-" in x)
    w_pivot = 2 * max(dw.bbox(b[x])[4] for x in mine if "-lug-p-l-" in x)
    m = {"rods": sum(b[x]["volume_mm3"] for x in rods) * RHO_CARBON, "plugs": sum(b[x]["volume_mm3"] for x in plugs) * RHO_PLUG,
         "pulleys": sum(b[x]["volume_mm3"] for x in pulleys) * RHO_ALU * 0.4}
    tm = dw_rods.truss_masses(arm, tl)
    m.update({"tubes": 2 * tm["tubes"], "cores": 2 * tm["cores"], "wraps": 2 * tm["wraps"]})
    for key in ("a", "p"):
        m["lug-" + key] = sum(b[x]["volume_mm3"] for x in lugs if "-lug-{}-".format(key) in x) * RHO_ALU
    return m, angles, (w_axle, w_pivot), min(b[x]["bbox"]["min"][2] for x in mine), oblique


def main():
    c = dw.Checks()
    with dw.open_model() as d:
        v = dw.values(d)
        if "swing_rod_d" not in v or "dw-wheel-sprocket" not in dw.bodies(d):
            print("Parametres ou roue absents : lancer dw01_parameters puis dw02_wheel.")
            return 1
        arm = dw_rods.Rods(v)
        print("Purge : {} element(s) retire(s)".format(dw.purge_swing(d)))
        built, pivot = build(d, arm)
        m, angles, widths, low, oblique = check(d, c, arm, built, pivot)
        if not c.failures:
            with open(os.path.join(dw.MODEL_DIR, "dw03_serrage.md"), "w", encoding="utf-8") as f:
                f.write("\n".join(table(arm, built)) + "\n")
            for view in ("iso", "front", "top"):
                dw.screenshot(d, "dw03_swingarm_{}.png".format(view), view=view)
            dw.save(d)
    print("Bras : entraxe {:.0f}, pivot a X = {:.0f}, Z = {:.0f} (croisiere) ; largeur {:.0f} a l'axe, {:.0f} au pivot ; point bas Z = {:.0f} ; oblique {:.1f} deg".format(
        arm.L, pivot[0], pivot[2], widths[0], widths[1], low, oblique))
    print("Inclinaison du bras : croisiere {:+.1f}, tendue {:+.1f}, planche au sol {:+.1f} deg".format(*angles))
    lug = sum(val for k, val in m.items() if k.startswith("lug-"))
    print("Masse : joncs {:.0f} g ; tubes colles {:.0f} g ; connecteurs {:.0f} g ; ligatures {:.0f} g ; bouchons {:.0f} g ; alu {:.0f} g (platines d'axe {:.0f}, platines de pivot {:.0f}) ; poulies {:.0f} g ; total {:.0f} g (hors axes et vis)".format(
        m["rods"], m["tubes"], m["cores"], m["wraps"], m["plugs"], lug, m["lug-a"], m["lug-p"], m["pulleys"], sum(m.values())))
    return c.summary("dw03_swingarm")


if __name__ == "__main__":
    sys.exit(main())
