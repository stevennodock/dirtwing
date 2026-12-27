# DirtWing / SolidCraft — reconstruction des composants DÉTAILLÉS, un fichier par composant (model/parts/).
# Usage : py -3.13 cad/solidcraft/dw_parts.py [wheel] [swing]        (sans argument : les deux)
#
# Approche « un fichier par composant » (Steven, 2026-12-23, échanges 66 à 68 ; essai : étude st18).
# - parts/dw-wheel.sc : dw01 puis dw02 ;
# - parts/dw-swing.sc : dw01, insertion de la roue PAR LIEN (dw03 s'en sert comme référence pour ses
#   contrôles de jeu), dw03, puis retrait de cette roue de référence : le fichier ne garde que le bras.
# Ce script remplace les gestes faits à la main jusqu'ici : le modèle doit se reconstruire par le seul
# rejeu des scripts. Suite : dw_light.py (versions légères), dw_sweep.py, dw_light.py --assemble.
# Les fichiers de model/parts/ sont des artefacts régénérables (non commités).

import os
import subprocess
import sys

import dw_common as dw

PARTS = os.path.join(dw.MODEL_DIR, "parts")


def run(script, rel):
    """Rejoue un script sur le fichier model/<rel> ; rend son code de sortie."""
    env = dict(os.environ, DIRTWING_MODEL=rel, PYTHONIOENCODING="utf-8")
    r = subprocess.run([sys.executable, os.path.join(dw.HERE, script)], env=env, capture_output=True, text=True, encoding="utf-8")
    print("\n".join(ln for ln in r.stdout.splitlines()[-4:] if not ln.startswith("  OK")))
    if r.returncode:
        print("\n".join(ln for ln in r.stdout.splitlines() if ln.startswith("  ECART")))
        print(r.stderr[-800:])
    return r.returncode


def wheel():
    rel = os.path.join("parts", "dw-wheel.sc")
    return run("dw01_parameters.py", rel) or run("dw02_wheel.py", rel)


def swing():
    rel = os.path.join("parts", "dw-swing.sc")
    path = os.path.join(dw.MODEL_DIR, rel)
    if run("dw01_parameters.py", rel):
        return 1
    with dw.sc.headless(design=path, allow_paths=[dw.MODEL_DIR]) as d:
        if "dw-wheel-sprocket" not in dw.bodies(d):
            d.call("component.insert_design", path=os.path.join(PARTS, "dw-wheel.sc"))
            d.call("file.save", path=path)
    code = run("dw03_swingarm.py", rel)
    with dw.sc.headless(design=path, allow_paths=[dw.MODEL_DIR]) as d:
        dw.delete_component(d, "dw-wheel")
        left = [x for x in dw.bodies(d) if x.startswith("dw-wheel-")]
        print("Roue de reference retiree" if not left else "ATTENTION : roue de reference encore presente : {}".format(left[:3]))
        d.call("file.save", path=path)
    return code or (1 if left else 0)


def main():
    os.makedirs(PARTS, exist_ok=True)
    todo = [a for a in sys.argv[1:] if a in ("wheel", "swing")] or ["wheel", "swing"]
    code = 0
    for name in todo:
        code = code or {"wheel": wheel, "swing": swing}[name]()
    return code


if __name__ == "__main__":
    sys.exit(main())
