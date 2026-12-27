"""st45 — Étude (temps 2) : IMPLANTATION du châssis en échelle sur le modèle léger (gabarits en mémoire, rien d'enregistré).

DÉCISIONS Steven 2026-12-27 (échanges 174 et 175) : châssis en échelle carbone et aluminium ; longerons en tube
tressé à +/-45°, paroi de 2 mm. Contraintes de la session « pied de mât » (message du 2026-12-27) : fût à X 530, rien de
fixe au-dessus de Z 547 dans un rayon de 414 mm autour du fût, nageoires boulonnées au flanc Y 165 de X 320 à -600,
dessus plein entre les barreaux pour le pied arrière.

L'étude pose les pièces du châssis en gabarits à côté de la planche actuelle (qui reste en place pour comparaison),
vérifie qu'aucune ne touche le bras, la roue, le garde-roue, les ailes ni les cônes sur tout le débattement, relève ce
qui dépasse de l'enveloppe de la planche actuelle, et chiffre les efforts aux fixations.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import dw_common as dw  # noqa: E402

SRC = os.path.join(dw.MODEL_DIR, "light", "dirtWing-light.sc")
BASE, DECK, IN, OUT, TUBE_X = 474.0, 534.0, 122.0, 165.0, 530.0


def main():
    with dw.sc.headless(design=SRC, allow_paths=[dw.MODEL_DIR]) as d:
        b = dw.bodies(d)
        pod = dw.bbox(b["dw-pod-shell"])
        # où s'arrête la planche actuelle à l'avant, dans l'axe des longerons
        d.call("solid.box", corner=[600.0, 143.0, 500.0], length=400.0, width=1.0, height=1.0, operation="new", body_name="st45-probe")
        r = d.call("inspect.interference", bodies=["st45-probe"], against=["dw-pod-shell"])["interferences"]
        front = r[0]["bbox"]["max"][0] if r else pod[3]
        d.call("browser.visibility", items=["st45-probe"], visible=False)
        rail_end = math.floor(front / 5) * 5
        parts = {}

        def box(n, lo, hi, color):
            d.call("solid.box", corner=lo, length=hi[0] - lo[0], width=hi[1] - lo[1], height=hi[2] - lo[2], operation="new", body_name=n)
            d.call("appearance.assign", bodies=[n], color=color, opacity=0.9)
            parts[n] = (lo, hi)

        for s, sg in (("l", 1.0), ("r", -1.0)):
            y = sorted((sg * IN, sg * OUT))
            box("st45-rail-" + s, [pod[0], y[0], BASE], [rail_end, y[1], DECK], "#20242a")
            y = sorted((sg * IN, sg * (IN + 6.0)))                    # platine de pivot : équerre posée sur le longeron
            box("st45-pivot-" + s, [-611.0, y[0], DECK], [-491.0, y[1], 627.0], "#b8c0c8")
        box("st45-tail", [pod[0], -IN, BASE], [-745.0, IN, DECK], "#b8c0c8")              # traverse de queue, porte le renvoi du brin
        box("st45-deck-rear", [-745.0, -IN, DECK - 3.0], [-621.0, IN, DECK], "#2e9e5b")   # panneau de pont arrière (fente du talon non dessinée)
        box("st45-mast", [450.0, -IN, DECK - 5.0], [610.0, IN, DECK], "#b8c0c8")          # platine du pied de mât, entre les longerons
        box("st45-sheave", [TUBE_X - 25.0, -8.0, BASE + 4.0], [TUBE_X + 25.0, 8.0, DECK - 5.0], "#d9a21b")   # chape du renvoi sous le socle
        box("st45-deck-front", [402.0, -IN, DECK - 3.0], [450.0, IN, DECK], "#2e9e5b")
        box("st45-deck-nose", [610.0, -IN, DECK - 3.0], [rail_end, IN, DECK], "#2e9e5b")
        box("st45-nose", [rail_end - 40.0, -IN, BASE], [rail_end, IN, DECK - 15.0], "#b8c0c8")   # traverse de nez, sous la peau de la poche
        new = sorted(parts)
        print("Planche actuelle : X {:.0f}..{:.0f}, Y +/-{:.0f} ; a Y 143 elle s'arrete a X {:.0f} -> longerons de X {:.0f} a {:.0f} ({:.0f} mm)".format(
            pod[0], pod[3], pod[4], front, pod[0], rail_end, rail_end - pod[0]))
        jl = {j["name"]: j["values"][0]["limits"] for j in d.call("joint.list", summary=True, moving_only=True)["joints"] if j["name"] in ("dw-j-pivot", "dw-j-wing-l")}
        movers = sorted(k for k in b if k.startswith(("dw-swing-", "dw-wheel", "dw-guard-", "dw-wing-", "dw-droop-arm")))
        lp, lw = jl["dw-j-pivot"], jl["dw-j-wing-l"]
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
                        if i["volume_mm3"] > worst.get(key, (0,))[0]:
                            worst[key] = (i["volume_mm3"], a, w, i["bbox"])
        for j in ("dw-j-wing-l", "dw-j-wing-r", "dw-j-pivot"):
            d.call("joint.drive", joint=j, value=0.0, quiet=True)
        print("Gabarits contre bras, roue, garde-roue, ailes, cones (9 positions du bras x 3 des ailes) :" + (" aucun contact" if not worst else ""))
        for (x, y), (vol, a, w, bb) in sorted(worst.items()):
            print("  {} / {} : {:.1f} cm3 (bras {:+.0f}, ailes {:+.0f}) ; X {:.0f}..{:.0f}, Y {:.0f}..{:.0f}, Z {:.0f}..{:.0f}".format(
                x, y, vol / 1e3, a, w, bb["min"][0], bb["max"][0], bb["min"][1], bb["max"][1], bb["min"][2], bb["max"][2]))
        top = max(hi[2] for n, (lo, hi) in parts.items() if math.hypot(max(lo[0] - TUBE_X, 0, TUBE_X - hi[0]), 0) < 414.0 and not n.startswith("st45-pivot"))
        print("Plus haut point fixe dans le rayon de 414 mm du fut : Z {:.0f} (limite 547)".format(top))
        d.call("browser.visibility", items=["dw-pod-shell"] + [k for k in b if k.startswith(("dw-feet-", "dw-droop-tube", "dw-droop-buffer", "dw-droop-w", "dw-droop-pin"))], visible=False)
        dw.screenshot(d, "st45_chassis_iso.png", view=None, camera={"target": [60, 0, 500], "yaw": math.radians(35), "pitch": math.radians(30), "distance": 2600})
        dw.screenshot(d, "st45_chassis_top.png", view="top")
    # efforts aux fixations de la platine du pied de mât (quatre boulons, deux par longeron, écartés de 120 mm) [H]
    gauge, pitch, wall, bolt = 2 * (IN + 21.5), 120.0, 2.0, 6.0
    arm = math.hypot(gauge / 2, pitch / 2)
    for name, m in (("lacet au blocage, maximum theorique", 1500e3), ("lacet en usage a 40 deg", 240e3)):
        f = m / (4 * arm)
        print("Platine du pied de mat, {} ({:.0f} N.m) : {:.2f} kN de cisaillement par boulon, {:.0f} MPa de matage sur {:.0f} mm de carbone nu (M{:.0f})".format(
            name, m / 1e3, f / 1e3, f / (bolt * wall), wall, bolt))
    print("  moment du pied avant 520 N.m + avant/arriere 530 N.m : {:.2f} kN de traction par boulon au pire".format(520e3 / (2 * gauge) / 1e3 + 530e3 / (2 * pitch) / 1e3))
    print("  brin 6 kN referme entre le renvoi sous le socle et la traverse de queue : {:.0f} MPa de compression dans les deux longerons".format(6000.0 / (2 * 396.0)))
    print("st45 : rien n'est enregistre")


if __name__ == "__main__":
    main()
