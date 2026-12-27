"""st58 — Démonstration (temps 2) : GIF DE LA CONTRACTION DU GRÉEMENT dans le modèle léger.

PÉRIMÉ depuis l'échange 221 : le gréement est devenu un mécanisme (dw11c_rigging n'a plus de fonction build) ;
les GIF se font maintenant par studies/st59_rigging_drive.py. Gardé pour la trace des GIF st58_greement_*.gif.

Demande de Steven, 2026-12-27 (échange 218) : animer les palans lors de la contraction, pièces translucides.
Le gréement du modèle est figé à la croisière (dw11c_rigging) ; ici il est redessiné image par image par
dw11c_rigging.build, chaque brin gardant sa longueur, pendant que le bras et les ailes sont pilotés par leurs liaisons.
Scénario : roue de la détente à la butée de compression et retour ; aile gauche seule à plat et retour ; cumul roue en
butée et deux ailes à plat. Rien n'est enregistré dans le modèle. Écrit model/st58_greement_avant.gif (vue de l'avant)
et model/st58_greement_ensemble.gif (planche entière).
"""
import math
import os
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import dw_common as dw  # noqa: E402
import dw11c_rigging as rig  # noqa: E402

VIEWS = {"avant": {"target": [640, 0, 490], "yaw": math.radians(-55), "pitch": math.radians(48), "distance": 1100},
         "ensemble": {"target": [60, 0, 480], "yaw": math.radians(-35), "pitch": math.radians(42), "distance": 2700}}


def scenario(v):
    lo, hi = rig.TRAVEL
    flat = -v["wing_drop_max"]
    ease = lambda k, n: (1 - math.cos(math.pi * k / (n - 1))) / 2
    out = [(lo + (hi - lo) * ease(k, 12), 0.0, 0.0) for k in range(12)]
    out += [(hi + (0.0 - hi) * ease(k, 7), 0.0, 0.0) for k in range(7)]
    out += [(0.0, flat * ease(k, 8), 0.0) for k in range(8)]
    out += [(0.0, flat * (1 - ease(k, 6)), 0.0) for k in range(6)]
    out += [(hi * ease(k, 10), flat * ease(k, 10), flat * ease(k, 10)) for k in range(10)]
    out += [(hi, flat, flat)] * 3
    out += [(hi * (1 - ease(k, 8)), flat * (1 - ease(k, 8)), flat * (1 - ease(k, 8))) for k in range(8)]
    return out


def main():
    if not hasattr(rig, "build"):
        print("st58 est perime : utiliser studies/st59_rigging_drive.py")
        return
    frames = {name: [] for name in VIEWS}
    with dw.sc.headless(design=dw.MODEL, allow_paths=[dw.MODEL_DIR]) as d:
        v = dw.values(d)
        hide = [x for x in dw.bodies(d) if x.startswith(("dw-guard-", "dw-wheel-"))]
        sc = scenario(v)
        for i, (th, wl, wr) in enumerate(sc):
            dw.purge_rig(d)
            d.call("joint.drive", joint="dw-j-pivot", value=th, quiet=True)
            d.call("joint.drive", joint="dw-j-wing-l", value=wl, quiet=True)
            d.call("joint.drive", joint="dw-j-wing-r", value=wr, quiet=True)
            g = rig.build(d, v, th, wl, wr)
            if i == 0:
                print("st58 - detente : brin tire par le talon {:.0f} mm".format(g["take"]))
            for name, cam in VIEWS.items():
                if name == "avant" and hide:
                    d.call("browser.visibility", items=hide, visible=False)
                f = "st58_{}_{:03d}.png".format(name, i)
                dw.screenshot(d, f, view=None, camera=cam)
                frames[name].append(os.path.join(dw.MODEL_DIR, f))
                if name == "avant" and hide:
                    d.call("browser.visibility", items=hide, visible=True)
            if i in (11, 25, 36):
                print("  image {} : bras {:+.1f} deg, ailes {:+.0f} / {:+.0f} ; talon tire {:.0f} mm, bouts du palonnier recules de {:.0f} / {:.0f} mm, brin commun pris {:.1f} mm".format(
                    i, th, wl, wr, g["take"], g["pull"]["l"], g["pull"]["r"], g["k"] * g["take"] + (1 - g["k"]) * (g["pull"]["l"] + g["pull"]["r"]) / 2))
    for name, files in frames.items():
        imgs = [Image.open(f).convert("P", palette=Image.ADAPTIVE, colors=128) for f in files]
        out = os.path.join(dw.MODEL_DIR, "st58_greement_{}.gif".format(name))
        imgs[0].save(out, save_all=True, append_images=imgs[1:], duration=110, loop=0)
        for k, f in enumerate(files):
            if k not in (11, 25, 36):
                os.remove(f)
        print("{} : {} images".format(os.path.basename(out), len(imgs)))
    print("st58 : rien n'est enregistre dans le modele")


if __name__ == "__main__":
    main()
