# FIGÉE le 2026-12-23 (échange 64) : ébauche d'avant les scripts dw04 à dw07 du pod monobloc ; elle lit des paramètres retirés depuis et ne se rejoue plus telle quelle.
# DirtWing — étude st14 : avancer l'axe de rotation des ailes au bout du passage de roue ?
# Usage : py -3.13 cad/solidcraft/studies/st14_wing_axis_forward.py
#
# Proposition de Steven (2026-12-23, échange 59) : avancer l'axe transversal des ailes vers l'avant du
# pod, juste devant le passage de roue. Attendus : ailes plus courtes et plus légères, réception « du
# chat » (la roue d'abord, puis on roule sur les ailes), place libérée à l'arrière pour les tendons.
# Options comparées (le bras part toujours vers l'avant, ouvert de wing_toe) :
#   A  axe à l'arrière (modèle actuel, dw05) ;
#   B  axe devant le passage de roue, cônes au MÊME endroit qu'en A ;
#   C  axe devant le passage de roue, axe des cônes au nez de la planche.
# Pour chacune : longueur du bras, tombée sur tout le débattement, recul du cône, voie, et la
# « marche de blocage » : hauteur d'obstacle dont l'effort passe par l'axe de rotation (le bras, poussé
# vers l'avant et vers le bas, ne se replie plus : il arc-boute). Puis relevé des collisions de B et C
# dans SolidCraft. L'étude N'ENREGISTRE RIEN. Écrit model/st14_axe_avance.gif et model/st14_<B|C>_iso.png.

import math
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt                      # noqa: E402
from matplotlib.animation import FuncAnimation, PillowWriter   # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import dw04_pod                                      # noqa: E402
import dw05_wings as wg                              # noqa: E402
import dw_common as dw                               # noqa: E402
import dw_rods                                       # noqa: E402

OUT = os.path.join(HERE, "..", "model")
AXIS_AHEAD = 40.0                    # [H] axe des ailes devant le bout du passage de roue (mm)
P = "dw-wing-"


def length_for(v, arm, g, u_tip):
    """Longueur de bras qui met le bout du bras à u_tip en croisière."""
    lo, hi = 300.0, 2500.0
    for _ in range(50):
        mid = (lo + hi) / 2
        vo = dict(v, wing_length=mid)
        reach = vo["wing_pivot_u"] + wg.geometry(vo, 1, wg.cruise_drop(vo, arm, g), 0.0)[2][0]
        lo, hi = (mid, hi) if reach < u_tip else (lo, mid)
    return (lo + hi) / 2


def metrics(v, arm, g, ths, cruise):
    r_mean = (v["wing_cone_large_d"] + v["wing_cone_small_d"]) / 4
    bc = wg.cruise_drop(v, arm, g)
    rows = {}
    for key, th in (("pendue", ths[0]), ("croisiere", cruise), ("au sol", ths[-1])):
        b = wg.drop(v, arm, g, th)
        _, _, tip, c = wg.geometry(v, 1, b, bc)
        hz = wg.hub_height(v, arm, g, th)
        lever = c[0]                                                   # du pivot d'aile au contact, à l'horizontale
        lock = math.atan2(lever, hz)                                   # inclinaison de l'effort qui passe par l'axe
        rows[key] = {"beta": math.degrees(b), "base": v["wing_pivot_u"] + c[0] - arm.L * math.cos(math.radians(th)), "hz": hz, "tip": tip, "c": c,
                     "lock": math.degrees(lock), "step": r_mean * (1 - math.cos(lock)), "th": th}
    y_mid = wg.hub(v, g)[1] + rows["croisiere"]["c"][1]
    return rows, 2 * y_mid, bc


def relieve(d, v, arm, g, ths, cruise, tag):
    """Collisions de l'option, pose par pose (ailes au sol, puis une aile montée et l'autre descendue)."""
    fixed, out = dw04_pod.others(d), []
    own = lambda x: x[1].rsplit("-", 1)[0] == x[2].rsplit("-", 1)[0]
    roll = math.radians(min(25.0, 10.0 * 1600.0 / v["wing_length"]))    # même dénivelé au cône qu'en A à 10 deg
    for th in ths:
        phi, beta = math.radians(th - cruise), wg.drop(v, arm, g, th)
        fr = dw04_pod.Frame(arm, phi)
        dw04_pod.board(d, v, arm, g, P + "pose-pod", phi)
        for a, b in ((beta, beta), (min(beta + roll, 1.5), beta - roll)):
            mine = wg.build(d, v, g, fr, "pose-", (a, b), arm)
            h = [x for x in dw04_pod.hits(d, mine, fixed + [P + "pose-pod"] + mine) if not own(x)]
            out.append((th, math.degrees(a), math.degrees(b), h))
            for name in mine:
                dw.delete_features(d, name)
        dw.delete_features(d, P + "pose-pod")
    beta = wg.drop(v, arm, g, cruise)
    mine = wg.build(d, v, g, dw04_pod.Frame(arm), "st14-", (beta, beta), arm)
    hc = dw04_pod.hits(d, mine, fixed + ["dw-pod-board"] + [x for x in dw.bodies(d) if x.startswith("dw-mast-")])
    d.call("appearance.assign", bodies=[m for m in mine if not m.endswith("cone")], color="#2e6fd6")
    d.call("appearance.assign", bodies=[m for m in mine if m.endswith("cone")], color="#f2c200")
    dw.screenshot(d, "st14_{}_iso.png".format(tag), view="iso")
    dw.screenshot(d, "st14_{}_top.png".format(tag), view="top")
    for name in mine:
        dw.delete_features(d, name)
    return out, hc


def animate(opts, v, arm, g, ths, cruise):
    fig, axes = plt.subplots(1, len(opts), figsize=(14, 4.6))
    fig.subplots_adjust(left=0.02, right=0.98, top=0.84, bottom=0.04, wspace=0.05)
    fig.suptitle("Axe des ailes : à l'arrière ou devant le passage de roue ? Vue de côté, pod horizontal, de la roue pendue à la planche au sol", fontsize=11)
    n = 40
    seq = [ths[0] + (ths[-1] - ths[0]) * (0.5 - 0.5 * math.cos(2 * math.pi * k / n)) for k in range(n)]
    r_mean = (v["wing_cone_large_d"] + v["wing_cone_small_d"]) / 4

    def update(k):
        th = seq[k]
        for ax, (name, vo) in zip(axes, opts):
            ax.clear()
            bc, b = wg.cruise_drop(vo, arm, g), wg.drop(vo, arm, g, th)
            hz = wg.hub_height(vo, arm, g, th)
            base = hz - vo["wing_pivot_w"]
            pz = base + vo["swing_pivot_above_base"]
            ax_x = arm.L * math.cos(math.radians(th))
            _, _, tip, c = wg.geometry(vo, 1, b, bc)
            ax.plot([-900, 2100], [0, 0], color="#777777", lw=2)
            ax.add_patch(plt.Rectangle((g["rear"], base), vo["pod_length"], vo["pod_thickness"], color="#d9d2c0"))
            ax.add_patch(plt.Circle((ax_x, v["wheel_axle_z"]), v["wheel_tire_d"] / 2, color="black", fill=False, lw=4))
            ax.plot([0, ax_x], [pz, v["wheel_axle_z"]], color="#444444", lw=4)
            u0 = vo["wing_pivot_u"]
            ax.plot([u0, u0 + tip[0]], [hz, hz + tip[2]], color="#2e6fd6", lw=4)
            ax.plot([u0], [hz], "o", color="#2e6fd6", ms=8)
            ax.add_patch(plt.Circle((u0 + c[0], hz + c[2]), r_mean, color="#f2c200", ec="black"))
            ax.set_title("{}\nbras d'aile {:.0f} mm ; tombée {:+.0f} deg ; planche à {:.0f} mm du sol".format(name, vo["wing_length"], math.degrees(b), base), fontsize=9)
            ax.set_xlim(-750, 2050)
            ax.set_ylim(-150, 1050)
            ax.set_aspect("equal")
            ax.set_xticks([])
            ax.set_yticks([])
    anim = FuncAnimation(fig, update, frames=n, interval=90)
    path = os.path.join(OUT, "st14_axe_avance.gif")
    anim.save(path, writer=PillowWriter(fps=11))
    plt.close(fig)
    return path


def main():
    ok = True
    with dw.open_model() as d:
        v = dw.values(d)
        arm = dw_rods.Rods(v)
        g = dw04_pod.layout(v, arm)
        ths, cruise = dw04_pod.poses(v, arm, 4)
        u_axis = g["u_wheel"] + AXIS_AHEAD
        tip_a = v["wing_pivot_u"] + wg.geometry(v, 1, wg.cruise_drop(v, arm, g), 0.0)[2][0]
        vb = dict(v, wing_pivot_u=u_axis)
        vb["wing_length"] = length_for(vb, arm, g, tip_a)
        vc = dict(v, wing_pivot_u=u_axis)
        vc["wing_length"] = length_for(vc, arm, g, g["front"])
        opts = [("A - axe à l'arrière (actuel)", v), ("B - axe avancé, cônes au même endroit", vb), ("C - axe avancé, cônes au nez", vc)]
        px = arm.pivot()[0]
        print("Bout du passage de roue à X = {:.0f} ; axe avancé à X = {:.0f} ; pied de mât à X = {:.0f} ; nez de la planche à X = {:.0f}".format(
            px + g["u_wheel"], px + u_axis, px + g["rear"] + v["pod_mast_ratio"] * v["pod_length"], px + g["front"]))
        print("Débattement exploré : bras oscillant de {:+.0f} (roue pendue) à {:+.0f} deg (planche au sol), croisière à {:+.0f} deg".format(ths[0], ths[-1], cruise))
        for name, vo in opts:
            rows, track, _ = metrics(vo, arm, g, ths, cruise)
            print("\n{} : axe à X = {:.0f}, bras de {:.0f} mm ({:.0f} % de A), voie {:.0f} mm".format(
                name, px + vo["wing_pivot_u"], vo["wing_length"], 100 * vo["wing_length"] / v["wing_length"], track))
            print("  {:>10} {:>11} {:>26} {:>24} {:>22}".format("pose", "tombée deg", "cône devant l'axe de roue", "effort de blocage deg", "marche de blocage mm"))
            for key, r in rows.items():
                print("  {:>10} {:>+11.1f} {:>26.0f} {:>24.0f} {:>22.0f}".format(key, r["beta"], r["base"], r["lock"], r["step"]))
            top = rows["au sol"]["hz"] + rows["au sol"]["tip"][2] - (rows["au sol"]["hz"] - vo["wing_pivot_w"] + vo["pod_thickness"])
            print("  débattement angulaire {:.0f} deg ; recul du cône sur le débattement {:.0f} mm ; planche au sol, bout du bras à {:+.0f} mm du dessus de la planche".format(
                rows["pendue"]["beta"] - rows["au sol"]["beta"], rows["au sol"]["base"] - rows["pendue"]["base"], top))
        print("\nRelevé des collisions dans SolidCraft (ailes du modèle retirées en mémoire, rien n'est enregistré)")
        dw.purge_wings(d)
        for tag, vo in (("B", vb), ("C", vc)):
            out, hc = relieve(d, vo, arm, g, ths, cruise, tag)
            bad = [o for o in out if o[3]]
            ok = ok and len(out) == 8
            print("  option {} : {} poses relevées, {} en collision ; croisière contre bras, roue, planche et pied de mât : {}".format(
                tag, len(out), len(bad), "aucune collision" if not hc else hc[:3]))
            for th, a, b, h in bad:
                print("    bras à {:+.0f} deg, ailes à {:.0f} / {:.0f} deg : {} paire(s), {:.0f} mm3 ; {}".format(th, a, b, len(h), sum(x[0] for x in h), [(x[1], x[2]) for x in h[:2]]))
    print("\nAnimation :", os.path.relpath(animate(opts, v, arm, g, ths, cruise), os.path.join(HERE, "..", "..", "..")))
    print("\nst14_wing_axis_forward : {}".format("contrôles passés" if ok else "ECART"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
