"""st46 — Étude (temps 2) : TRAJET DU BRIN et place des poulies sur le châssis en échelle (rien d'enregistré).

Demande de Steven, 2026-12-27 (échange 187) : commencer le placement des poulies et du câble sur le châssis.
Données : un seul brin, vertical au centre du fût (X 530, Y 0), qui sort sous le socle (Skippy) ; talon 2 du bras
(axe d'ancrage à 135 mm du pivot) ; châssis en échelle (dw04b_frame) ; bras d'ailes sous le pont à partir de X 489
(moyeux Y 10 à 83, bras jusqu'à Z 524) ; roue et garde-roue dans le plan médian de X -368 à 417.

TRAJET PROPOSÉ, cinq poulies de 40 mm de fond de gorge :
  fût -> R (axe transversal, dans la chape sous le socle) -> vers l'arrière dans le plan médian -> B1 puis B2 (axes
  verticaux, devant le passage de roue, derrière les moyeux d'ailes) -> dans le longeron GAUCHE, le long de sa paroi
  intérieure, sous le tube du tampon de détente, en montant vers la queue -> C1 (axe vertical) -> brin transversal ->
  C2, poulie ORIENTABLE autour de ce brin (le guide de queue de st34) -> axe du talon du bras.
L'étude pose les poulies et le brin en gabarits, relève les contacts sur le débattement du bras et des ailes, compare la
courbe de charge à celle de st34, et chiffre les efforts sur les axes.
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dw_common as dw  # noqa: E402
import st34_heel2_route as r34  # noqa: E402

c = r34.c
SRC = os.path.join(dw.MODEL_DIR, "light", "dirtWing-light.sc")
PX, PZ = -551.2, 582.0
ZF, YR, R, FL = 483.5, 128.0, 20.0, 24.0          # hauteur du brin à l'avant, Y dans le longeron, rayon de gorge, rayon des joues
XL, ZL = PX - 220.0, r34.MID + PZ                 # guide de queue : le point de st34, pour garder la loi du câble de Skippy
X_CROSS, X_R = 440.0, 510.0
# LEÇON du premier essai : un guide de queue à Z 481 (brin au fond du longeron) fait tomber le levier en détente de
# 64 à 21 mm. Le guide reste donc au point de st34 ; le brin monte dans le longeron, de ZF à l'avant à ZL en queue,
# et le tube du tampon de détente passe sous la paroi du haut (dw11b_droop_stop).
T_CRUISE, T_MAX = 3700.0, 6000.0


def law(sx, sz):
    """Courbe de charge avec un point de guidage du brin en (sx, sz) par rapport au pivot (comme st34.study)."""
    ths = np.linspace(c.DROOP, c.TH_END, 601)
    rows = []
    for th in ths:
        px, pz = r34.pin(th)
        dx, dz = sx - px, sz - pz
        n = math.hypot(dx, dz)
        rows.append((th, n, (pz * dx - px * dz) / n))
    t = np.array(rows)
    ic = int(np.argmin(abs(t[:, 0] - c.CRUISE)))
    need = c.W * c.ARM * math.cos(math.radians(c.CRUISE)) / t[ic, 2]
    lo, hi = -60.0, 200.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if c.tension(mid) < need else (lo, mid)
    s = (lo + hi) / 2 + (t[:, 1] - t[ic, 1])
    load = np.array([c.tension(v) for v in s]) * t[:, 2] / (c.ARM * np.cos(np.radians(t[:, 0])))
    return t, s, load, ic


def main():
    print("st46 - trajet du brin : Z {:.1f} a l'avant, guide de queue a X {:.0f}, Z {:.0f}, dans le longeron gauche a Y {:.0f}".format(ZF, XL, ZL, YR))
    for name, g in (("guide au fond du longeron (ecarte)", (-184.0, -101.0)), ("guide retenu, celui de st34", (XL - PX, ZL - PZ))):
        t, s, load, ic = law(*g)
        print("  {} : charge a la roue {:.0f} N en detente, {:.0f} en croisiere, {:.0f} a la butee ; brin {:+.0f} a {:+.0f} mm ; levier {:.0f} / {:.0f} / {:.0f} mm".format(
            name, load[0], load[ic], load[-1], s[0], s[-1], t[0, 2], t[ic, 2], t[-1, 2]))
    length = 150.0 + (YR - 2 * R) + (X_CROSS - R - XL - R) + (YR - 2 * R) + (X_R - X_CROSS - R) + 5 * math.pi * R / 2
    print("  longueur du brin du talon au socle : environ {:.0f} mm ; cinq poulies a 90 deg : frottement de l'ordre de 10 % [H 2 % par poulie sur roulements]".format(length))
    print("  effort sur chaque axe de poulie (renvoi a 90 deg) : {:.1f} kN en croisiere, {:.1f} kN au maximum ; longeron gauche comprime de {:.1f} kN, soit {:.0f} MPa".format(
        math.sqrt(2) * T_CRUISE / 1e3, math.sqrt(2) * T_MAX / 1e3, T_MAX / 1e3, T_MAX / 396.0))
    print("  desaxage : le brin dans un seul longeron donne {:.0f} N.m en plan a chaque bout du chassis [au maximum]".format(T_MAX * YR / 1e3))
    with dw.sc.headless(design=SRC, allow_paths=[dw.MODEL_DIR]) as d:
        b = dw.bodies(d)
        new = []

        def cyl(n, base, axis, dia, h):
            d.call("solid.cylinder", base=base, axis=axis, diameter=dia, height=h, operation="new", body_name=n)
            d.call("appearance.assign", bodies=[n], color="#d9a21b")
            new.append(n)

        def seg(n, lo, hi):
            d.call("solid.box", corner=lo, length=hi[0] - lo[0], width=hi[1] - lo[1], height=hi[2] - lo[2], operation="new", body_name=n)
            d.call("appearance.assign", bodies=[n], color="#c0392b")
            new.append(n)

        def strand(n, p, q):
            v = [q[k] - p[k] for k in range(3)]
            ln = math.sqrt(sum(x * x for x in v))
            d.call("solid.cylinder", base=list(p), axis=[x / ln for x in v], diameter=5.0, height=ln, operation="new", body_name=n)
            d.call("appearance.assign", bodies=[n], color="#c0392b")
            new.append(n)

        cyl("st46-R", [X_R, -7.0, ZF + R], [0, 1, 0], 2 * FL, 14.0)                      # sous le socle, axe transversal
        cyl("st46-B1", [X_CROSS + R, R, ZF - 7.0], [0, 0, 1], 2 * FL, 14.0)                # devant le passage de roue
        cyl("st46-B2", [X_CROSS - R, YR - R, ZF - 7.0], [0, 0, 1], 2 * FL, 14.0)
        cyl("st46-C1", [XL + R, YR - R, ZL - 7.0], [0, 0, 1], 2 * FL, 14.0)                # en queue
        strand("st46-brin-fut", [530.0, 0, ZF + R], [530.0, 0, 534.0])
        strand("st46-brin-median", [X_CROSS + R, 0, ZF], [X_R, 0, ZF])
        strand("st46-brin-travers-av", [X_CROSS, R, ZF], [X_CROSS, YR - R, ZF])
        strand("st46-brin-longeron", [XL + R, YR, ZL], [X_CROSS - R, YR, ZF])
        strand("st46-brin-travers-ar", [XL, R, ZL], [XL, YR - R, ZL])
        # C2 : poulie ORIENTABLE, qui pivote autour du brin transversal ; le brin en sort dans le plan médian vers le talon
        for k, th in (("detente", c.DROOP), ("croisiere", c.CRUISE), ("butee", c.TH_END)):
            px, pz = r34.pin(th)
            ux, uz = px + PX - XL, pz + PZ - ZL
            n = math.hypot(ux, uz)
            ux, uz = ux / n, uz / n
            cyl("st46-C2-" + k, [XL + R * ux + 7.0 * uz, R, ZL + R * uz - 7.0 * ux], [-uz, 0, ux], 2 * FL, 14.0)
            print("  poulie orientable, bras en {} : brin de sortie a {:+.0f} deg de l'horizontale, {:.0f} mm jusqu'a l'axe du talon".format(k, math.degrees(math.atan2(uz, ux)), n))
        jl = {j["name"]: j["values"][0]["limits"] for j in d.call("joint.list", summary=True, moving_only=True)["joints"] if j["name"] in ("dw-j-pivot", "dw-j-wing-l")}
        lp, lw = jl["dw-j-pivot"], jl["dw-j-wing-l"]
        movers = sorted(k for k in b if k.startswith(("dw-swing-", "dw-wheel", "dw-guard-", "dw-wing-", "dw-droop-arm")))
        fixed = sorted(k for k in b if k.startswith(("dw-frame-", "dw-droop-", "dw-pod-", "dw-feet-")) and not k.startswith("dw-droop-arm"))
        worst = {}
        for k in range(9):
            a = lp[0] + (lp[1] - lp[0]) * k / 8
            d.call("joint.drive", joint="dw-j-pivot", value=a, quiet=True)
            for w in (lw[0], (lw[0] + lw[1]) / 2, lw[1]):
                for j in ("dw-j-wing-l", "dw-j-wing-r"):
                    d.call("joint.drive", joint=j, value=w, quiet=True)
                for i in d.call("inspect.interference", bodies=new, against=movers)["interferences"]:
                    if i["volume_mm3"] > 1:
                        key = (i["a"], i["b"])
                        worst[key] = max(worst.get(key, (0,)), (i["volume_mm3"], a, w))
        for j in ("dw-j-wing-l", "dw-j-wing-r", "dw-j-pivot"):
            d.call("joint.drive", joint=j, value=0.0, quiet=True)
        print("Poulies et brin contre bras, talon, roue, garde-roue, ailes, cones (9 positions du bras x 3 des ailes) :" + (" aucun contact" if not worst else ""))
        for (x, y), (vol, a, w) in sorted(worst.items()):
            print("  {} / {} : {:.1f} cm3 (bras {:+.0f}, ailes {:+.0f})".format(x, y, vol / 1e3, a, w))
        print("Pieces fixes a ouvrir ou a deplacer sur ce trajet :")
        for i in sorted(d.call("inspect.interference", bodies=new, against=fixed)["interferences"], key=lambda q: (q["a"], q["b"])):
            if i["volume_mm3"] > 1:
                bb = i["bbox"]
                print("  {} / {} : {:.1f} cm3 ; X {:.0f}..{:.0f}, Y {:.0f}..{:.0f}, Z {:.0f}..{:.0f}".format(i["a"], i["b"], i["volume_mm3"] / 1e3, bb["min"][0], bb["max"][0], bb["min"][1], bb["max"][1], bb["min"][2], bb["max"][2]))
        hide = [k for k in b if k.startswith(("dw-feet-", "dw-frame-deck", "dw-frame-mast", "dw-pod-", "dw-guard-", "dw-wheel"))]
        d.call("browser.visibility", items=hide, visible=False)
        d.call("appearance.assign", bodies=["dw-frame-rail-l", "dw-frame-rail-r", "dw-frame-tail"], color="#20242a", opacity=0.25)
        dw.screenshot(d, "st46_brin_top.png", view="top")
        dw.screenshot(d, "st46_brin_iso.png", view=None, camera={"target": [-100, 0, 480], "yaw": math.radians(30), "pitch": math.radians(40), "distance": 2300})
    print("st46 : rien n'est enregistre")


if __name__ == "__main__":
    main()
