# DirtWing — étude st18 : ESSAI d'assemblage par composants liés (un fichier par composant).
# Usage :
#   set DIRTWING_MODEL=parts/dw-wheel.sc  puis  py -3.13 cad/solidcraft/dw01_parameters.py  et  dw02_wheel.py
#   set DIRTWING_MODEL=parts/dw-swing.sc  puis  dw01_parameters.py, insertion de la roue par lien (référence
#       des contrôles de jeu), dw03_swingarm.py, retrait de la roue de référence
#   py -3.13 cad/solidcraft/studies/st18_assembly_trial.py
#
# Demande de Steven (2026-12-23, échanges 66 à 68) : comme les assemblies de Fusion, faire vivre chaque
# composant dans son fichier et les connecter dans un assemblage ; essai avec la roue et le bras
# oscillant, en définissant les liaisons, et faire TOURNER la roue.
# L'essai :
# - crée model/parts/dw-asm-trial.sc, y insère par lien dw-swing.sc et dw-wheel.sc ;
# - pose un bâti fixe (l'axe de pivot, qui tiendra lieu de pod), puis deux liaisons :
#   dw-j-pivot (bâti / bras, POSITIF = la roue monte) et dw-j-axle (bras / roue, POSITIF = la roue
#   roule vers l'avant) ;
# - vérifie par des nombres : rien ne bouge à la pose des liaisons, le bras amène la roue où le calcul
#   la prévoit, la roue tourne sur son axe sans se déplacer, pas d'interférence roue / bras ;
# - étude de mouvement dw-roule (pompage + deux tours de roue), animation model/st18_assemblage.gif ;
# - modifie le fichier de la roue, met les liens à jour, et regarde si les liaisons survivent.
# Les fichiers de model/parts/ sont des artefacts régénérables (non commités).

import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import dw01_parameters                               # noqa: E402
import dw04_pod                                      # noqa: E402
import dw_common as dw                               # noqa: E402
import dw_rods                                       # noqa: E402

PARTS = os.path.join(dw.MODEL_DIR, "parts")
ASM = os.path.join(PARTS, "dw-asm-trial.sc")
WHEEL, SWING = os.path.join(PARTS, "dw-wheel.sc"), os.path.join(PARTS, "dw-swing.sc")
J = "dw-j-"


def rotate_y(p, c, deg):
    a = math.radians(deg)
    x, z = p[0] - c[0], p[2] - c[2]
    return [c[0] + x * math.cos(a) - z * math.sin(a), p[1], c[2] + x * math.sin(a) + z * math.cos(a)]


def main():
    c = dw.Checks()
    if os.path.exists(ASM):
        os.remove(ASM)
    t0 = time.time()
    with dw.sc.headless(design=None, allow_paths=[dw.MODEL_DIR]) as d:
        dw.set_parameters(d, dw01_parameters.PARAMS)
        v = dw.values(d)
        arm = dw_rods.Rods(v)
        r1 = d.call("component.insert_design", path=SWING)
        r2 = d.call("component.insert_design", path=WHEEL)
        t_insert = time.time() - t0
        print("Insertion : {} ({} corps) et {} ({} corps) en {:.0f} s".format(r1["name"], len(r1["bodies"]), r2["name"], len(r2["bodies"]), t_insert))
        pv, axle = arm.pivot(), [0.0, 0.0, v["wheel_axle_z"]]
        d.call("solid.cylinder", name="dw-frame-shaft", body_name="dw-frame-shaft", base=[pv[0], -250.0, pv[2]], axis=[0, 1, 0], diameter=v["swing_pivot_d"] - 2.0, height=500.0, operation="new")
        dw.to_component(d, "dw-frame", "dw-frame-", grounded=True)
        for name in (r1["name"], r2["name"]):
            d.call("occurrence.ground", occurrence=name + ":1", grounded=False)
        before = {n: dw.center(d, n) for n in ("dw-swing", "dw-wheel")}
        ths, cruise = dw04_pod.poses(v, arm, 2)
        lim = [ths[0] - cruise, ths[1] - cruise]
        d.call("joint.as_built", type="revolute", a="dw-frame", b="dw-swing", name=J + "pivot", limits=[lim], at={"occurrence": "dw-frame", "point": pv, "z": [0, -1, 0]})
        d.call("joint.as_built", type="revolute", a="dw-swing", b="dw-wheel", name=J + "axle", at={"occurrence": "dw-swing", "point": axle, "z": [0, 1, 0]})
        jl = dw.joints(d)
        c.true("deux liaisons posees, sans conflit", J + "pivot" in jl["by_name"] and J + "axle" in jl["by_name"] and not jl.get("conflicts"), str(sorted(jl["by_name"])))
        print("  degres de liberte :", str(jl.get("dof"))[:300])
        after = {n: dw.center(d, n) for n in before}
        c.true("aucune piece n'a bouge en recevant sa liaison", all(math.dist(before[n], after[n]) < 1e-6 for n in before), "")
        for a in lim:
            r = d.call("joint.drive", joint=J + "pivot", value=a, quiet=True)
            got, want = dw.center(d, "dw-wheel"), rotate_y(before["dw-wheel"], pv, a)
            c.true("pivot a {:+.1f} deg : la roue suit le bras".format(a), r.get("moved", True) and math.dist(got, want) < 1e-3, "ecart {:.4f} mm".format(math.dist(got, want)))
        d.call("joint.drive", joint=J + "pivot", value=0.0, quiet=True)
        # la roue tourne : un point du pneu, à l'avant, doit descendre (elle roule vers l'avant)
        R = v["wheel_tire_d"] / 2
        r = d.call("joint.drive", joint=J + "axle", value=90.0, quiet=True)
        c.true("la roue tourne de 90 deg sur son axe sans se deplacer", r.get("moved", True) and math.dist(dw.center(d, "dw-wheel"), rotate_y(before["dw-wheel"], axle, -90.0)) < 1e-3,
               "centre de masse a {:.4f} mm de sa place".format(math.dist(dw.center(d, "dw-wheel"), rotate_y(before["dw-wheel"], axle, -90.0))))
        d.call("joint.drive", joint=J + "axle", value=0.0, quiet=True)
        try:
            tr = d.call("motion.trace", occurrence="dw-wheel", point=[R - 5.0, 0.0, axle[2]], joint=J + "axle", **{"from": 0, "to": 90})
            pts = tr.get("points") or tr.get("path") or []
            last = pts[-1] if pts else None
            last = last.get("point", last) if isinstance(last, dict) else last
            c.true("un point a l'avant du pneu descend sous l'axe : la roue roule vers l'AVANT", last is not None and math.dist(last, [0.0, 0.0, axle[2] - (R - 5.0)]) < 0.5, str(last))
        except Exception as e:                                           # la trace est un plus : le dire sans bloquer l'essai
            print("  (trace non obtenue : {})".format(str(e)[:200]))
        seq = [0, lim[1], lim[0], 0]
        d.call("motion.study", name="dw-roule", steps=60, keys=[
            {"joint": J + "pivot", "points": [[0, seq[0]], [20, seq[1]], [45, seq[2]], [60, seq[3]]]},
            {"joint": J + "axle", "points": [[0, 0], [60, 720]]}])
        wheel = [x for x in dw.bodies(d) if x.startswith("dw-wheel-")]
        swing = [x for x in dw.bodies(d) if x.startswith("dw-swing-")]
        worst = []
        for step in (0, 7, 20, 33, 45, 52):
            d.call("motion.play", study="dw-roule", step=step)
            worst += [(step, round(x[0]), x[1], x[2]) for x in dw04_pod.hits(d, wheel, swing)]
        c.true("pompage + roue qui tourne (6 poses) : roue / bras sans interference", not worst, str(worst[:4]))
        d.call("motion.play", study="dw-roule", step=0)
        d.call("motion.export_animation", study="dw-roule", path=os.path.join(dw.MODEL_DIR, "st18_assemblage.gif"))
        d.call("motion.play", study="dw-roule", step=0)
        dw.screenshot(d, "st18_assemblage_iso.png", view="iso")
        d.call("file.save", path=ASM)
    t_build = time.time() - t0
    # un composant change dans son fichier : le lien se met-il à jour, les liaisons tiennent-elles ?
    with dw.sc.headless(design=WHEEL, allow_paths=[dw.MODEL_DIR]) as d:
        d.call("appearance.assign", bodies=["dw-wheel-tire"], color="#3a3a3a")
        d.call("file.save", path=WHEEL)
    t1 = time.time()
    with dw.sc.headless(design=ASM, allow_paths=[dw.MODEL_DIR]) as d:
        t_open = time.time() - t1
        r = d.call("component.update_links")
        print("  mise a jour des liens :", str(r)[:300])
        jl = dw.joints(d)
        c.true("apres mise a jour du lien de la roue : les deux liaisons sont toujours la", J + "pivot" in jl["by_name"] and J + "axle" in jl["by_name"] and not jl.get("conflicts"), str(sorted(jl["by_name"])))
        r = d.call("joint.drive", joint=J + "axle", value=45.0, quiet=True)
        c.true("apres mise a jour : la roue tourne encore", r.get("moved", True), str(r)[:200])
        d.call("joint.drive", joint=J + "axle", value=0.0, quiet=True)
        d.call("file.save", path=ASM)
    size = lambda p: os.path.getsize(p) / 1e6
    print("Fichiers : roue {:.1f} Mo, bras {:.1f} Mo, assemblage {:.1f} Mo ; modele unique actuel {:.1f} Mo".format(size(WHEEL), size(SWING), size(ASM), size(os.path.join(dw.MODEL_DIR, "dirtWing.sc"))))
    print("Temps : assemblage construit en {:.0f} s (dont insertion {:.0f} s) ; reouverture de l'assemblage {:.0f} s".format(t_build, t_insert, t_open))
    return c.summary("st18_assembly_trial")


if __name__ == "__main__":
    sys.exit(main())
