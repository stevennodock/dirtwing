# DirtWing / SolidCraft — la STRUCTURE du bras oscillant : treillis carbone en U et chapes alu.
# Usage : py -3.13 cad/solidcraft/dw03_swingarm.py      (après dw01_parameters et dw02_wheel)
#
# Décisions de Steven (2026-12-21 et 22), détaillées en tête de dw_arm.py : de chaque côté
# de la roue deux panneaux jumeaux en treillis, U ouvert vers le haut, membrure intermédiaire
# de guidage, bras de profondeur conventionnelle, U deux fois moins haut à l'axe de roue,
# chapes en aluminium moulé, évidées, en deux sous-parties jointes et vissées.
# Étude qui a validé cette structure avec ses lames et ses cames, sans collision sur sept
# positions de la course : studies/st05_guided_cam.py (même module dw_arm).
#
# Ce que le script garantit :
# - dw-swing-truss-l, -r : les tubes carbone d'un côté, en un seul corps (tubes dessinés PLEINS ;
#   la masse est calculée à part, par les longueurs et les sections) ;
# - dw-swing-lug{a,p,f}-<panneau><a|b> : chapes d'axe de roue (a), de pivot (p), d'axe de came
#   fixe (f), en deux demi-coquilles a et b par panneau (li, lo, ri, ro) ;
# - dw-swing-axle, -pivot, -pinf-l/r, -passaxle-l/r : les axes.
# Les lames, les cames, les réas et les câbles viendront avec le script « lames et poulies ».
# Le composant dw-swing n'est lié à rien pour l'instant : pivot sur la planche à venir
# (point p1 de dw-swing-refs-sk), et liaison avec la roue sur son axe.
#
# La géométrie est PROCÉDURALE : calculée par dw_arm à partir des paramètres swing_*, de la
# lame (dw_blade) et de la came (dw_cam). Après un changement de paramètre, relancer ce script.

import math
import sys

import dw_arm
import dw_blade
import dw_cam
import dw_common as dw

NAME = "dw-swing"
P = NAME + "-"
REFS_SK = P + "refs-sk"                         # p1 = pivot du bras, dans le plan médian
MID = {"origin": [0, 0, 0], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]}
WHEEL = ["dw-wheel-tire", "dw-wheel-rim", "dw-wheel-spokes"]
RHO_CARBON, RHO_ALU = 1.6e-3, 2.7e-3            # g/mm3
MIN_GROUND = 150.0                              # garde au sol mini du bras, roue posée (mm)


def geometry(v):
    blade = dw_blade.Blade(**dict(dw_blade.DEFAULT, pin_height=v["blade_pin_height"], pin_inset=v["blade_pin_inset"]))
    cam = dw_cam.Cam(blade, **dict(dw_cam.DEFAULT, bore_d=v["cam_axle_d"], seat_trim=True,
                                   seat_cap=math.hypot(v["blade_pin_height"], v["blade_pin_inset"]) + 40))
    return dw_arm.Arm(v, blade, cam)


def build(d, arm):
    carbon, lugs = dw_arm.build_structure(d, arm, P)
    pivot = arm.world(arm.L, -arm.lift, 0)
    d.call("sketch.create", name=REFS_SK, plane=MID)
    d.call("sketch.point", point=[pivot[0], pivot[2]])
    d.call("sketch.finish")
    dw.to_component(d, NAME, P, grounded=False)
    b = dw.bodies(d)
    mine = [x for x in b if x.startswith(P)]
    d.call("appearance.assign", bodies=[x for x in mine if "truss" in x], color="#1b1c1f", opacity=1,
           pbr={"metallic": 0.2, "roughness": 0.35, "dielectric_ior": 1.5})
    d.call("appearance.assign", bodies=[x for x in mine if "lug" in x], color="#b9bec6", opacity=1,
           pbr={"metallic": 1.0, "roughness": 0.45, "dielectric_ior": 1.5})
    d.call("appearance.assign", bodies=[x for x in mine if "truss" not in x and "lug" not in x], color="#8a8f98", opacity=1,
           pbr={"metallic": 1.0, "roughness": 0.3, "dielectric_ior": 1.5})
    return carbon, lugs, pivot


def check(d, c, arm, carbon, lugs, pivot):
    a, v = arm.a, dw.values(d)
    b = dw.bodies(d)
    mine = sorted(x for x in b if x.startswith(P))
    halves = [x for x in mine if "lug" in x]
    truss = [P + "truss-l", P + "truss-r"]
    want = 2 + 8 * len(lugs) + 6
    c.equal("nombre de corps", len(mine), want)
    c.true("tous les corps sont fermes", all(b[x]["closed"] for x in mine), str([x for x in mine if not b[x]["closed"]]))
    # pivot : sur le cercle de rayon L autour de l'axe de roue, à la hauteur demandée, derrière la roue
    c.equal("pivot : hauteur", pivot[2], v["swing_pivot_z"])
    c.equal("pivot : distance a l'axe de roue", math.hypot(pivot[0], pivot[2] - v["wheel_axle_z"]), arm.L)
    c.true("pivot derriere la roue", pivot[0] < -v["wheel_tire_d"] / 2, "X = {:.0f}".format(pivot[0]))
    pts = {p["id"]: p["world"] for p in d.call("sketch.inspect", sketch=REFS_SK)["points"]}
    c.equal("pivot (reference de liaison)", pts["p1"], [pivot[0], 0, pivot[2]])
    pb = dw.bbox(b[P + "pivot"])
    c.equal("axe de pivot : centre", [(pb[0] + pb[3]) / 2, (pb[2] + pb[5]) / 2], [pivot[0], pivot[2]], tol=1e-4)
    ab = dw.bbox(b[P + "axle"])
    c.equal("axe de roue : centre", [(ab[0] + ab[3]) / 2, (ab[2] + ab[5]) / 2], [0, v["wheel_axle_z"]], tol=1e-4)
    # symétrie gauche / droite
    c.equal("treillis : volumes gauche et droite egaux", b[truss[0]]["volume_mm3"], b[truss[1]]["volume_mm3"], tol=1e-4)
    lb, rb = dw.bbox(b[truss[0]]), dw.bbox(b[truss[1]])
    c.equal("treillis : boites symetriques", [lb[0], lb[1], lb[2], lb[3], lb[4], lb[5]], [rb[0], -rb[4], rb[2], rb[3], -rb[1], rb[5]], tol=1e-4)
    width = 2 * (a["panel_inner_y"] + arm.gap + a["chord_d"] / 2)
    c.equal("treillis : largeur hors tout", lb[4] - rb[1], width, tol=1e-4)
    # le volume des tubes pleins ne peut pas dépasser la somme de leurs longueurs x sections (recouvrements aux nœuds)
    full = carbon["chord"] * math.pi * a["chord_d"] ** 2 / 4 + carbon["web"] * math.pi * a["web_d"] ** 2 / 4
    got = b[truss[0]]["volume_mm3"] + b[truss[1]]["volume_mm3"]
    c.true("treillis : volume coherent avec les longueurs de tubes", 0.85 * full < got <= full * 1.0001,
           "{:.0f} mm3 pour {:.0f} sans recouvrement".format(got, full))
    # bras conventionnel : membrure basse à swing_arm_depth sous la ligne axe - pivot, garde au sol
    low = min(b[x]["bbox"]["min"][2] for x in mine)
    c.equal("membrure basse sous la ligne axe - pivot", arm.base - arm.lift, v["swing_arm_depth"])
    c.true("garde au sol du bras >= {:.0f}".format(MIN_GROUND), low >= MIN_GROUND, "point bas a Z = {:.0f}".format(low))
    h_axle, h_full = arm.top(arm.stations[0]) + arm.base, arm.rail_h + arm.base
    c.equal("hauteur du U a l'axe de roue", h_axle, v["swing_axle_height_ratio"] * h_full)
    c.true("membrure haute a pleine hauteur sur la course du flasque", arm.s_full <= arm.s0 + arm.chord_end,
           "pleine hauteur a s = {:.0f}, course a partir de {:.0f}".format(arm.s_full, arm.s0 + arm.chord_end))
    # chapes : épaisseur, deux demi-coquilles de même volume, évidement réel
    for name, outline, bores, screws, windows in lugs:
        n = len(outline)
        area = abs(sum(outline[i][0] * outline[(i + 1) % n][1] - outline[(i + 1) % n][0] * outline[i][1] for i in range(n))) / 2
        vols = [b[x]["volume_mm3"] for x in halves if "-" + name.lower() + "-" in x]
        c.equal("{} : 8 demi-coquilles de meme volume".format(name), [min(vols), len(vols)], [max(vols), 8], tol=1e-3)
        limit = 0.40 if windows else 0.60            # une petite chape sans place pour une lumière reste plus pleine
        c.true("{} : evidee (moins de {:.0f} % du bloc plein)".format(name, 100 * limit), vols[0] < limit * area * a["lug_t"] / 2,
               "{:.0f} % ; {} vis, {} lumieres".format(100 * vols[0] / (area * a["lug_t"] / 2), len(screws), len(windows)))
        c.true("{} : au moins 2 vis en plus de l'axe".format(name), len(screws) >= 2, str(len(screws)))
        yb = [dw.bbox(b[x]) for x in halves if x.endswith("-lia") and "-" + name.lower() + "-" in x][0]
        c.equal("{} : demi-coquille interieure, cotes Y".format(name), [yb[1], yb[4]],
                [a["panel_inner_y"] - a["lug_t"] / 2, a["panel_inner_y"]], tol=1e-4)
    # collisions : la structure ne touche pas la roue ; l'axe de roue traverse le moyeu alésé
    r = d.call("inspect.interference", bodies=mine, against=WHEEL)
    hits = [(i["a"], i["b"], round(i["volume_mm3"])) for i in r["interferences"] if i["volume_mm3"] > 1]
    c.true("aucune collision bras / roue", not hits, str(hits)[:300])
    clear = a["panel_inner_y"] - a["lug_t"] / 2 - v["wheel_hub_w"] / 2
    c.true("jeu lateral moyeu / chape interieure > 0", clear > 0, "{:.1f} mm".format(clear))
    m_carbon = (carbon["chord"] * dw_arm.section(a["chord_d"], a["chord_wall"]) + carbon["web"] * dw_arm.section(a["web_d"], a["web_wall"])) * RHO_CARBON
    m_lugs = {name: sum(b[x]["volume_mm3"] for x in halves if "-" + name.lower() + "-" in x) * RHO_ALU for name, *_ in lugs}
    return m_carbon, m_lugs, low, width


def main():
    c = dw.Checks()
    with dw.open_model() as d:
        v = dw.values(d)
        if "swing_pivot_z" not in v or "dw-wheel-tire" not in dw.bodies(d):
            print("Parametres ou roue absents : lancer dw01_parameters puis dw02_wheel.")
            return 1
        arm = geometry(v)
        print("Purge : {} element(s) retire(s)".format(dw.purge_swing(d)))
        carbon, lugs, pivot = build(d, arm)
        m_carbon, m_lugs, low, width = check(d, c, arm, carbon, lugs, pivot)
        if not c.failures:
            for view in ("iso", "front", "top"):
                dw.screenshot(d, "dw03_swingarm_{}.png".format(view), view=view)
            dw.save(d)
    print("Bras : entraxe axe de roue - pivot {:.0f}, pivot a X = {:.0f}, Z = {:.0f} ; largeur {:.0f} ; point bas Z = {:.0f} ; ligne des cames remontee de {:.0f}".format(
        arm.L, pivot[0], pivot[2], width, low, arm.lift))
    print("Masse : carbone {:.0f} g ({:.1f} m de tubes) ; chapes alu {} = {:.0f} g ; total {:.0f} g (hors axes, colle, vis)".format(
        m_carbon, (carbon["chord"] + carbon["web"]) / 1000, ", ".join("{} {:.0f} g".format(k, m) for k, m in m_lugs.items()),
        sum(m_lugs.values()), m_carbon + sum(m_lugs.values())))
    return c.summary("dw03_swingarm")


if __name__ == "__main__":
    sys.exit(main())
