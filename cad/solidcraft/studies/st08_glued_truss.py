# DirtWing / SolidCraft — ÉTUDE CONSERVÉE : le bras à treillis COLLÉ (état du 2026-12-22).
# Usage : py -3.13 cad/solidcraft/studies/st08_glued_truss.py      (construit en mémoire, n'enregistre rien)
#
# Copie de dw03_swingarm.py avant son remplacement par le bras à cinq joncs serrés (dw_rods.py).
# Treillis de tubes, connecteurs jaunes à pétales référencés, ligatures, platines en demi-coquilles :
# 51 contrôles, 3,36 kg. Il suppose les paramètres swing_* de cette époque (voir dw_arm.Slim) ;
# ceux que le bras à joncs a changés sont figés ci-dessous (FROZEN).
#
# Décisions de Steven (2026-12-22), détaillées en tête de dw_arm.py : bras fin près de l'axe de
# roue, sans lames ni cames ; treillis carbone en U à cinq longerons, dessus fermé par des
# traverses ; entraxe 600 mm ; connecteurs numérotés emmanchés, collés et ligaturés au fil kevlar ;
# poulie de talon derrière le pivot et poulie de pied devant ; platines alu moulées en deux
# demi-coquilles vissées. Étude qui a précédé : studies/st06_slim_arm.py.
# Ce script remplace le bras à lames du premier commit (ef8992b).
#
# Ce que le script garantit :
# - dw-swing-truss-l, -r : les tubes carbone d'un côté, en un seul corps (tubes dessinés PLEINS ;
#   la masse est calculée à part, par les longueurs et les sections) ;
# - dw-swing-conn-<l|r>-NN : un connecteur par nœud, dessiné par ses manchons ligaturés ; la
#   nomenclature (numéro, nœud, angles des branches) est écrite dans model/dw03_connectors.md ;
# - dw-swing-luga-<côté><a|b> : platine d'axe de roue ; dw-swing-lugp<i|o>-<côté><a|b> : platines de
#   pivot intérieure et extérieure ; deux demi-coquilles a et b chacune ; contours creusés, ajours,
#   faces bombées ; aucune vis dans un tube ; même longueur de tube enchâssée aux deux bouts ;
# - dw-swing-pulley-heel-<côté> : poulie de talon, déportée derrière le pivot (tendon d'Achille) ;
#   dw-swing-pulley-foot-<côté> : poulie de pied, en avant du pivot ; dw-swing-pin-* : leurs axes
#   (disques pleins ; gorge et évidements non dessinés) ;
# - dw-swing-axle, -pivot : les axes.
# POSE DESSINÉE : la croisière (axe de roue swing_axle_below_cruise sous la base de planche).
# Le composant dw-swing n'est lié à rien pour l'instant : pivot sur la planche à venir (point p1
# de dw-swing-refs-sk), le débattement se pilotera par cette liaison.
#
# La géométrie est PROCÉDURALE : calculée par dw_arm.Slim à partir des paramètres swing_*.
# Après un changement de paramètre, relancer ce script.

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import dw_arm  # noqa: E402
import dw_common as dw  # noqa: E402

FROZEN = {"swing_keel": 20.0, "swing_heel_offset": 75.0, "swing_heel_r": 40.0}

NAME = "dw-swing"
P = NAME + "-"
REFS_SK = P + "refs-sk"                         # p1 = pivot du bras, dans le plan médian
MID = {"origin": [0, 0, 0], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]}
WHEEL = ["dw-wheel-tire", "dw-wheel-rim", "dw-wheel-spokes", "dw-wheel-sprocket"]
RHO_ALU = 2.7e-3                                # g/mm3
MIN_ANGLE = 15.0                                # angle mini entre deux tubes d'un connecteur (deg)
MAX_SWING = 30.0                                # inclinaison maxi admise du bras de part et d'autre (deg)


def build(d, arm):
    built = dw_arm.build_slim(d, arm, P)
    pivot = arm.pivot()
    d.call("sketch.create", name=REFS_SK, plane=MID)
    d.call("sketch.point", point=[pivot[0], pivot[2]])
    d.call("sketch.finish")
    dw.to_component(d, NAME, P, grounded=False)
    mine = [x for x in dw.bodies(d) if x.startswith(P)]
    for key, color, pbr in (("truss", "#1b1c1f", {"metallic": 0.2, "roughness": 0.35, "dielectric_ior": 1.5}),
                            ("lock", "#d8a428", {"metallic": 0.0, "roughness": 0.6, "dielectric_ior": 1.5}),
                            ("conn", "#d8a428", {"metallic": 0.0, "roughness": 0.6, "dielectric_ior": 1.5}),
                            ("lug", "#b9bec6", {"metallic": 1.0, "roughness": 0.45, "dielectric_ior": 1.5}),
                            ("pulley", "#c0392b", {"metallic": 0.6, "roughness": 0.4, "dielectric_ior": 1.5})):
        d.call("appearance.assign", bodies=[x for x in mine if key in x], color=color, opacity=1, pbr=pbr)
    d.call("appearance.assign", bodies=[P + "axle", P + "pivot"] + [x for x in mine if "-pin-" in x], color="#8a8f98", opacity=1,
           pbr={"metallic": 1.0, "roughness": 0.3, "dielectric_ior": 1.5})
    return built, pivot


def connector_table(arm):
    lines = ["# Nomenclature des connecteurs du bras oscillant (dw03_swingarm)", "",
             "Côté gauche G ; le côté droit D porte les mêmes numéros, pièces en miroir.",
             "Nœuds : T dessus, B fond, K quille ; I panneau intérieur, O extérieur ; chiffre = rang (0 : bout avant, devant l'axe de roue ; 3 : pris dans une platine de pivot).",
             "La référence est en relief sur la protubérance de chaque connecteur.",
             "Angle : entre la branche et la première branche de longeron du connecteur.", "",
             "| N° | Nœud | Branches (vers nœud, diamètre du tube, angle) |", "|---|---|---|"]
    worst = 180.0
    for num, name, br in arm.connectors():
        ref = br[0][2]
        lines.append("| G-{:02d} | {} | {} |".format(num, name, " ; ".join(
            "{} Ø{:.0f} {:.1f}°".format(to, arm.dia[k], dw_arm.angle_between(u, ref)) for to, k, u, _ in br)))
        for i in range(len(br)):
            for j in range(i + 1, len(br)):
                worst = min(worst, dw_arm.angle_between(br[i][2], br[j][2]))
    for num, chord in arm.collars():
        lines.append("| G-{:02d} | {} | bague du longeron à la sortie arrière de la platine d'axe, Ø{:.0f} |".format(num, chord, arm.dia["chord"]))
    lines += ["", "## Serrage des platines", "",
              "Vis M{:.0f} numérotées en tournant autour de l'axe (repère du bras : s de l'axe de roue vers le pivot, h vers le dessus du U).".format(arm.a["screw_d"]),
              "Serrer en étoile, en trois passes (approche, demi-couple, couple), pour pincer également chaque longeron dans son connecteur.", ""]
    for spec in arm.lugs(1):
        ring, order, _ = dw_arm.star_order(spec["screws"], spec["center"])
        lines.append("- **{}** : {} ; ordre de serrage {}".format(spec["name"], " ; ".join(
            "{} ({:+.0f}, {:+.0f})".format(k + 1, p[0] - spec["center"][0], p[1] - spec["center"][1]) for k, p in enumerate(ring)),
            "-".join(str(x) for x in order)))
    return lines, worst


def check(d, c, arm, built, pivot):
    a, v = arm.a, dw.values(d)
    b = dw.bodies(d)
    mine = sorted(x for x in b if x.startswith(P))
    conns, lugs, truss = [x for x in mine if "conn" in x], [x for x in mine if "lug" in x], [P + "truss-l", P + "truss-r"]
    n_conn = len(arm.connectors()) + len(arm.collars())
    c.equal("nombre de corps", len(mine), 2 + 2 * n_conn + 12 + 4 + 4 + 2 + len(built["locks"]))
    c.true("tous les corps sont fermes", all(b[x]["closed"] for x in mine), str([x for x in mine if not b[x]["closed"]]))
    # pivot : à swing_length de l'axe de roue, à la hauteur de croisière, derrière le pneu
    z_pivot = v["wheel_axle_z"] + v["swing_axle_below_cruise"] + v["swing_pivot_above_base"]
    c.equal("pivot : hauteur en croisiere", pivot[2], z_pivot)
    c.equal("pivot : distance a l'axe de roue", math.hypot(pivot[0], pivot[2] - v["wheel_axle_z"]), v["swing_length"])
    front = arm.world(arm.st[0], 0, 0)
    c.true("les tubes depassent l'axe de roue vers l'avant", front[0] > v["wheel_axle_d"], "bout des tubes a X = {:+.0f}".format(front[0]))
    c.true("pivot derriere le pneu", pivot[0] < -v["wheel_tire_d"] / 2, "X = {:.0f}".format(pivot[0]))
    pts = {p["id"]: p["world"] for p in d.call("sketch.inspect", sketch=REFS_SK)["points"]}
    c.equal("pivot (reference de liaison)", pts["p1"], [pivot[0], 0, pivot[2]])
    pb, ab = dw.bbox(b[P + "pivot"]), dw.bbox(b[P + "axle"])
    c.equal("axe de pivot : centre", [(pb[0] + pb[3]) / 2, (pb[2] + pb[5]) / 2], [pivot[0], pivot[2]], tol=1e-4)
    c.equal("axe de roue : centre", [(ab[0] + ab[3]) / 2, (ab[2] + ab[5]) / 2], [0, v["wheel_axle_z"]], tol=1e-4)
    # les trois positions : le bras reste dans un débattement raisonnable
    angles = [arm.angle(v["swing_axle_below_cruise"]), arm.angle(v["swing_axle_below_tense"]), arm.angle(-v["wheel_axle_z"])]
    c.true("inclinaisons croisiere / tendue / planche au sol dans +/- {:.0f} deg".format(MAX_SWING),
           all(abs(x) <= MAX_SWING for x in angles), "{:+.1f} / {:+.1f} / {:+.1f} deg".format(*angles))
    c.equal("debattement symetrique autour de l'horizontale", angles[0], -angles[2], tol=1e-6)
    # symétrie gauche / droite, largeurs
    c.equal("treillis : volumes gauche et droite egaux", b[truss[0]]["volume_mm3"], b[truss[1]]["volume_mm3"], tol=1e-4)
    lb, rb = dw.bbox(b[truss[0]]), dw.bbox(b[truss[1]])
    c.equal("treillis : boites symetriques", lb, [rb[0], -rb[4], rb[2], rb[3], -rb[1], rb[5]], tol=1e-4)
    ya = a["panel_inner_y"] + a["w_axle"] / 2
    bulge = a["lug_bulge"]
    w_axle = 2 * dw.bbox(b[P + "luga-lb"])[4]
    la = dw.bbox(b[P + "luga-la"])
    c.true("largeur hors tout a l'axe de roue : platine + face bombee", 0 < w_axle - 2 * (ya + arm.lug_a_t / 2) <= 2 * bulge + 1e-6, "{:.1f} mm".format(w_axle))
    c.equal("platine d'axe : plan de joint", la[4], ya, tol=1e-4)
    c.true("platine d'axe : face interieure bombee", 0 < (ya - arm.lug_a_t / 2) - la[1] <= bulge + 1e-6, "{:.2f} mm".format((ya - arm.lug_a_t / 2) - la[1]))
    w_pivot = 2 * (a["panel_inner_y"] + a["w_pivot"] + arm.lug_p_t / 2)
    c.equal("largeur hors tout au pivot", pb[4] - pb[1], w_pivot, tol=1e-4)
    full = sum(built["carbon"][k] * math.pi * arm.dia[k] ** 2 / 4 for k in built["carbon"])
    got = b[truss[0]]["volume_mm3"] + b[truss[1]]["volume_mm3"]
    c.true("treillis : volume coherent avec les longueurs de tubes", 0.85 * full < got <= full * 1.0001,
           "{:.0f} mm3 pour {:.0f} sans recouvrement".format(got, full))
    # connecteurs : nombre, angles constructibles
    lines, worst = connector_table(arm)
    c.equal("connecteurs : nombre (deux cotes)", len(conns), 2 * n_conn)
    c.true("connecteurs : angle mini entre deux tubes >= {:.0f} deg".format(MIN_ANGLE), worst >= MIN_ANGLE, "{:.1f} deg".format(worst))
    c.equal("bouts de tube ligatures", sum(built["ends"].values()), 2 * (sum(len(br) for _, _, br in arm.connectors()) + len(arm.collars())))
    # chapes : demi-coquilles de même volume, évidées
    c.equal("conges et faces bombees poses sur les platines", built["fillets"], 12)
    c.equal("references en relief : une par connecteur, toutes differentes", [len(built["labels"]), len({x for x, _ in built["labels"]})], [2 * n_conn, 2 * n_conn])
    for g in built["lugs"]:
        name = g["name"]
        vols = [b[x]["volume_mm3"] for x in lugs if x.startswith(P + name + "-")]
        vols.sort()                                    # gauche et droite en miroir : les volumes vont par paires
        c.equal("{} : 4 demi-coquilles, egales deux a deux (miroir gauche / droite)".format(name), [vols[0], vols[2], len(vols)], [vols[1], vols[3], 4], tol=1e-3)
        c.true("{} : evidee (moins de 60 % du bloc plein)".format(name), vols[-1] < 0.6 * g["area"] * g["t"] / 2,
               "{:.0f} % ; {} vis, {} ajours, {} lumieres".format(100 * vols[0] / (g["area"] * g["t"] / 2), g["screws"], g["openings"], g["windows"]))
        c.true("{} : serrage en etoile (au moins 6 vis, en nombre pair, reparties autour de l'axe)".format(name),
               g["screws"] >= 6 and g["screws"] % 2 == 0 and g["gap"] <= 120, "{} vis, ecart angulaire maxi {:.0f} deg, ordre {}".format(
                   g["screws"], g["gap"], "-".join(str(x) for x in g["order"])))
        c.true("{} : aucune vis dans un tube (matiere >= 2 mm)".format(name), g["screw_margin"] >= 2, "{:.1f} mm".format(g["screw_margin"]))
    grips = {g["name"]: g["grip"] for g in built["lugs"]}
    c.true("platine de pivot : tubes enchasses au moins autant qu'a l'axe", grips["lugpi"] >= grips["luga"], "{:.0f} / {:.0f} mm".format(grips["lugpi"], grips["luga"]))
    # les longerons traversent les platines parallèles, habillés de leur fourreau ; entretoises à l'axe
    c.true("longerons paralleles dans les deux platines", arm.st[1] >= arm.grip_a[1] and arm.st[-1] <= arm.grip_p[0] + 1e-9,
           "noeuds a s = {:.0f} et {:.0f} ; platines jusqu'a {:.0f} et depuis {:.0f}".format(arm.st[1], arm.st[-1], arm.grip_a[1], arm.grip_p[0]))
    locks = [P + x for x in built["locks"]]
    c.equal("entretoises de verrouillage : deux par paire de longerons, quatre brins par cote", len(locks), 8)
    lv = [b[x]["volume_mm3"] for x in locks]
    c.true("entretoises : berceaux creuses (moins que le bloc plein)", all(0 < x < 0.95 * a["lock_w"] * a["w_axle"] * 40 for x in lv), "{:.0f} a {:.0f} mm3".format(min(lv), max(lv)))
    r = d.call("inspect.interference", bodies=lugs, against=truss + conns + locks)
    hits = sorted(((i["a"], i["b"], round(i["volume_mm3"])) for i in r["interferences"] if i["volume_mm3"] > 5), key=lambda t: -t[2])
    c.true("aucune platine ne mord un tube, un connecteur ou une entretoise", not hits, "{} paire(s) {}".format(len(hits), str(hits[:4])))
    r = d.call("inspect.interference", bodies=locks, against=truss + conns)
    hits = [(i["a"], i["b"], round(i["volume_mm3"])) for i in r["interferences"] if i["volume_mm3"] > 5]
    c.true("les entretoises epousent les fourreaux sans les mordre", not hits, str(hits[:4]))
    c.true("platine d'axe ajouree", next(g for g in built["lugs"] if g["name"] == "luga")["openings"] >= 2, "")
    # poulies : talon DERRIÈRE le pivot, pied devant, entre les deux platines de pivot
    for key, off, r in (("heel", v["swing_heel_offset"], v["swing_heel_r"]), ("foot", -v["swing_foot_offset"], v["swing_foot_r"])):
        ub, want = dw.bbox(b[P + "pulley-{}-l".format(key)]), arm.world(arm.L + off, 0, 0)
        c.equal("poulie {} : centre et rayon".format(key), [(ub[0] + ub[3]) / 2, (ub[2] + ub[5]) / 2, (ub[3] - ub[0]) / 2], [want[0], want[2], r], tol=1e-4)
        c.equal("poulie {} : entre les platines de pivot".format(key), (ub[1] + ub[4]) / 2, a["panel_inner_y"] + a["w_pivot"] / 2, tol=1e-4)
    c.true("poulie de talon derriere le pivot, poulie de pied devant",
           arm.world(arm.L + v["swing_heel_offset"], 0, 0)[0] < pivot[0] < arm.world(arm.L - v["swing_foot_offset"], 0, 0)[0], "")
    inner = [x for x in mine if "truss" in x or "conn" in x]
    r = d.call("inspect.interference", bodies=[x for x in mine if "pulley" in x], against=inner)
    hits = [(i["a"], i["b"], round(i["volume_mm3"])) for i in r["interferences"] if i["volume_mm3"] > 1]
    c.true("aucune collision poulies / treillis", not hits, str(hits)[:300])
    # collisions avec la roue, jeux
    r = d.call("inspect.interference", bodies=mine, against=WHEEL)
    hits = [(i["a"], i["b"], round(i["volume_mm3"])) for i in r["interferences"] if i["volume_mm3"] > 1]
    c.true("aucune collision bras / roue", not hits, str(hits)[:300])
    clear_hub = la[1] - v["wheel_hub_w"] / 2
    clear_tire = a["panel_inner_y"] - arm.hub_r - a["pad_h"] - a["text_relief"] - v["wheel_tire_w"] / 2
    c.true("jeu lateral moyeu / platine > 0", clear_hub > 0, "{:.1f} mm".format(clear_hub))
    c.true("jeu lateral pneu / bras >= 20", clear_tire >= 20, "{:.1f} mm".format(clear_tire))
    m = dw_arm.slim_masses(arm, built)
    m["cores"] += sum(b[x]["volume_mm3"] for x in locks) * 1.03e-3
    m["lugs"] = sum(b[x]["volume_mm3"] for x in lugs) * RHO_ALU
    m["pulleys"] = sum(b[x]["volume_mm3"] for x in mine if "pulley" in x) * RHO_ALU * dw_arm.PULLEY_FILL
    return m, lines, angles, (w_axle, w_pivot), min(b[x]["bbox"]["min"][2] for x in mine)


def main():
    c = dw.Checks()
    with dw.open_model() as d:
        v = dw.values(d)
        if "swing_length" not in v or "dw-wheel-tire" not in dw.bodies(d):
            print("Parametres ou roue absents : lancer dw01_parameters puis dw02_wheel.")
            return 1
        v.update(FROZEN)
        arm = dw_arm.Slim(v)
        print("Purge : {} element(s) retire(s)".format(dw.purge_swing(d)))
        built, pivot = build(d, arm)
        m, lines, angles, widths, low = check(d, c, arm, built, pivot)
        if not c.failures:
            with open(os.path.join(dw.MODEL_DIR, "st08_connectors.md"), "w", encoding="utf-8") as f:
                f.write("\n".join(lines) + "\n")
            dw.screenshot(d, "st08_glued_truss_iso.png", view="iso")
    print("Bras : entraxe {:.0f}, pivot a X = {:.0f}, Z = {:.0f} (croisiere) ; largeur {:.0f} a l'axe, {:.0f} au pivot ; point bas Z = {:.0f}".format(
        arm.L, pivot[0], pivot[2], widths[0], widths[1], low))
    print("Inclinaison du bras : croisiere {:+.1f}, tendue {:+.1f}, planche au sol {:+.1f} deg".format(*angles))
    print("Masse : carbone {:.0f} g ; connecteurs {:.0f} g ; ligatures {:.0f} g ; chapes alu {:.0f} g ; poulies alu {:.0f} g ; total {:.0f} g (hors axes, colle, vis)".format(
        m["carbon"], m["cores"], m["wraps"], m["lugs"], m["pulleys"], sum(m.values())))
    return c.summary("st08_glued_truss")


if __name__ == "__main__":
    sys.exit(main())
