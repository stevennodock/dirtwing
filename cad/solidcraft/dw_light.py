# DirtWing / SolidCraft — versions LÉGÈRES des composants, et assemblage léger.
# Usage :
#   py -3.13 cad/solidcraft/dw_light.py              déduit model/light/<composant>.sc de model/parts/<composant>.sc
#   py -3.13 cad/solidcraft/dw_light.py --assemble   monte model/light/dirtWing-light.sc et y rejoue dw04 à dw07
#
# Demande de Steven (2026-12-23, échange 69) : pour chaque composant déjà modélisé, déduire une version
# légère — un SOLIDE ENVELOPPANT — qui garde ses POINTS D'AXE caractéristiques, pour assembler et
# régler les placements sur des formes légères ; la haute résolution reviendra ensuite, composant par
# composant.
# Méthode (aucune forme n'est dessinée à la main : tout est déduit du composant détaillé) :
# - le maillage de chaque corps du composant détaillé est lu (model.mesh) ;
# - les corps sont rangés par côté : à gauche du plan médian, à droite, ou à cheval ; un groupe de côté
#   donne une enveloppe, chaque corps à cheval donne la sienne et garde son nom ;
# - l'enveloppe d'un groupe est un QUADRILLAGE de cellules, en tranches le long de X et en couches le
#   long de Y : dans chaque cellule, l'enveloppe convexe de la silhouette de côté (triangles recoupés
#   aux bords de la cellule), gonflée de MARGIN, extrudée sur l'épaisseur de la couche. Les couches
#   gardent le profil en largeur (le moyeu large, le pneu étroit) et les tranches le profil en long
#   (le talon relevé du bras) ; (leçon de l'essai : une seule extrusion sur toute la largeur
#   donnait de fausses collisions avec le passage de roue et la chape centrale) ;
# - les points d'axe (pivot, axe de roue, talons...) viennent des paramètres, comme dans les scripts
#   détaillés ; ils sont posés dans l'esquisse <composant>-axes du fichier léger et écrits dans
#   model/light/<composant>.axes.json ;
# - contrôles : l'enveloppe contient le détail (boîte englobante, volume), chaque point d'axe est à
#   sa place ; le fichier léger n'est enregistré que si tout passe.
# Le pod, les ailes et le pied de mât sont déjà des volumes simples : l'assemblage léger les construit
# avec leurs scripts (dw04 à dw06), puis dw07 pose LES MÊMES liaisons que sur le modèle détaillé.
# Les fichiers de model/light/ sont des artefacts régénérables (non commités).

import json
import math
import os
import pickle
import subprocess
import sys

import dw01_parameters
import dw_common as dw
import dw_rods

PARTS = os.path.join(dw.MODEL_DIR, "parts")
LIGHT = os.path.join(dw.MODEL_DIR, "light")
MARGIN = 0.4                         # l'enveloppe déborde le détail de cette valeur (mm)
MESH_TOL = 0.2                       # tolérance de corde du maillage lu (mm)
MAX_POINTS = 48                      # sommets au plus par contour de tranche


def axes_wheel(v, arm):
    return {"axle": {"point": [0.0, 0.0, v["wheel_axle_z"]], "dir": [0, 1, 0], "role": "axe de roue : la roue y tourne sur le bras"}}


def axes_swing(v, arm):
    pv = arm.pivot()
    cruise = math.radians(arm.angle(v["swing_axle_below_cruise"]))
    full = math.radians(arm.angle(-v["wheel_axle_z"]))
    e = full - cruise                                                   # le talon est horizontal planche au sol
    heel = [pv[0] - v["swing_heel_len"] * math.cos(e), 0.0, pv[2] + v["swing_heel_len"] * math.sin(e)]
    foot = [pv[0] + v["swing_foot_offset"] * math.cos(cruise), 0.0, pv[2] + v["swing_foot_offset"] * math.sin(cruise)]
    return {"pivot": {"point": pv, "dir": [0, -1, 0], "role": "pivot du bras sur le pod"},
            "axle": {"point": [0.0, 0.0, v["wheel_axle_z"]], "dir": [0, 1, 0], "role": "axe de roue"},
            "heel": {"point": heel, "dir": [0, 1, 0], "role": "axe d'ancrage des tendons, au bout du talon coude"},
            "foot": {"point": foot, "dir": [0, 1, 0], "role": "poulie de pied (brin de retour)"}}


COMPONENTS = {
    "dw-wheel": {"prefix": "dw-wheel-", "slab_x": None, "slab_y": 15.0, "points": 36, "single": True, "axes": axes_wheel},
    "dw-swing": {"prefix": "dw-swing-", "slab_x": 80.0, "slab_y": 35.0, "points": 16, "single": False, "axes": axes_swing},
}


def hull(points):
    """Enveloppe convexe 2D (chaîne monotone), sens trigonométrique."""
    pts = sorted(set((round(x, 3), round(z, 3)) for x, z in points))
    if len(pts) < 3:
        return pts
    cross = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lower, upper = [], []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def kdop(points, k, margin):
    """Polygone enveloppant à k côtés de directions fixes : chaque côté est tangent au nuage de points,
    décalé de margin. Il contient toujours les points (une homothétie autour du centre, essayée d'abord,
    faisait déborder les formes minces de plusieurs centaines de mm)."""
    ns = [(math.cos(2 * math.pi * i / k), math.sin(2 * math.pi * i / k)) for i in range(k)]
    hs = [max(x * nx + z * nz for x, z in points) + margin for nx, nz in ns]
    out = []
    for i in range(k):
        (a1, b1), (a2, b2), h1, h2 = ns[i], ns[(i + 1) % k], hs[i], hs[(i + 1) % k]
        det = a1 * b2 - a2 * b1
        p = ((h1 * b2 - h2 * b1) / det, (a1 * h2 - a2 * h1) / det)
        if not out or math.dist(p, out[-1]) > 1e-3:
            out.append(p)
    if len(out) > 1 and math.dist(out[0], out[-1]) <= 1e-3:
        out.pop()
    return out


def clip(poly, axis, lo, hi):
    """Polygone recoupé à lo <= coordonnée[axis] <= hi : liste de sommets (peut être vide)."""
    for bound, keep in ((lo, lambda p: p[axis] >= lo), (hi, lambda p: p[axis] <= hi)):
        out = []
        for a, b in zip(poly, poly[1:] + poly[:1]):
            ka, kb = keep(a), keep(b)
            if ka:
                out.append(a)
            if ka != kb:
                t = (bound - a[axis]) / (b[axis] - a[axis])
                out.append(tuple(a[i] + t * (b[i] - a[i]) for i in range(3)))
        poly = out
        if not poly:
            break
    return poly


def read_component(path, prefix):
    """{corps: {bbox, volume, tris}} du composant détaillé (gardé en cache tant que le fichier source ne change pas)."""
    cache = os.path.join(LIGHT, os.path.basename(path) + ".mesh.pkl")
    if os.path.exists(cache) and os.path.getmtime(cache) > os.path.getmtime(path):
        with open(cache, "rb") as f:
            return pickle.load(f)
    out = {}
    with dw.sc.headless(design=path, allow_paths=[dw.MODEL_DIR]) as d:
        for name, b in sorted(dw.bodies(d).items()):
            if not name.startswith(prefix):
                continue
            bb, tris = dw.bbox(b), None
            for tol in (MESH_TOL, 2.0, 8.0, 30.0):                      # un corps très fin dépasse le budget de lecture : maillage plus grossier
                try:
                    m = d.call("model.mesh", body=name, tolerance=tol)
                except dw.sc.SolidCraftError:
                    continue
                pos, tri = m["positions"], m["triangles"]
                if tri and isinstance(tri[0], int):
                    tri = [tri[i:i + 3] for i in range(0, len(tri), 3)]
                tris = [tuple(tuple(pos[i]) for i in t) for t in tri]
                break
            if tris is None:                                             # dernier repli : la boîte englobante du corps
                cs = [(bb[i], bb[j], bb[k]) for i in (0, 3) for j in (1, 4) for k in (2, 5)]
                tris = [(cs[a], cs[b2], cs[c2]) for a in range(8) for b2 in range(a + 1, 8) for c2 in range(b2 + 1, 8)]
                print("  {} : maillage illisible, remplace par sa boite englobante".format(name))
            out[name] = {"bbox": bb, "volume": b["volume_mm3"], "tris": tris, "tol": tol}
    with open(cache, "wb") as f:
        pickle.dump(out, f)
    return out


def groups(bodies, prefix, single=False):
    """Groupes d'enveloppe : (nom du corps léger, [corps détaillés])."""
    if single:
        return [(prefix + "env", sorted(bodies))]
    left = [n for n, b in bodies.items() if b["bbox"][1] > 0]
    right = [n for n, b in bodies.items() if b["bbox"][4] < 0]
    span = [n for n in bodies if n not in left and n not in right]
    out = [(n, [n]) for n in span]
    if left:
        out.append((prefix + "side-l", left))
    if right:
        out.append((prefix + "side-r", right))
    return out


def cells(bodies, members, slab_x, slab_y, points=MAX_POINTS):
    """Cellules de l'enveloppe : [(contour gonflé [(x, z)], ymin, ymax)]."""
    tris = [(t, bodies[m]["tol"] if bodies[m]["tol"] > MESH_TOL else 0.0) for m in members for t in bodies[m]["tris"]]
    lo = [min(p[i] for t, _ in tris for p in t) for i in range(3)]
    hi = [max(p[i] for t, _ in tris for p in t) for i in range(3)]
    nx = 1 if not slab_x else max(1, int(math.ceil((hi[0] - lo[0]) / slab_x)))
    ny = 1 if not slab_y else max(1, int(math.ceil((hi[1] - lo[1]) / slab_y)))
    dx, dy = (hi[0] - lo[0]) / nx or 1.0, (hi[1] - lo[1]) / ny or 1.0
    bins = {}
    for t, pad in tris:
        i0, i1 = [min(nx - 1, max(0, int((f(p[0] for p in t) - lo[0]) / dx))) for f in (min, max)]
        j0, j1 = [min(ny - 1, max(0, int((f(p[1] for p in t) - lo[1]) / dy))) for f in (min, max)]
        for i in range(i0, i1 + 1):
            px = clip(list(t), 0, lo[0] + i * dx, lo[0] + (i + 1) * dx) if i0 != i1 else list(t)
            for j in range(j0, j1 + 1):
                py = clip(px, 1, lo[1] + j * dy, lo[1] + (j + 1) * dy) if (j0 != j1 and px) else px
                if py:
                    cell = bins.setdefault((i, j), [[], 0.0, 1e30, -1e30])
                    cell[2], cell[3] = min(cell[2], min(p[1] for p in py)), max(cell[3], max(p[1] for p in py))
                    cell[0] += [(p[0] + sx * pad, p[2] + sz * pad) for p in py for sx, sz in (((0, 0),) if not pad else ((-1, -1), (-1, 1), (1, -1), (1, 1)))]
                    cell[1] = max(cell[1], pad)
    out = []
    for (i, j), (pts, pad, y_lo, y_hi) in sorted(bins.items()):
        if y_hi - y_lo < 0.5:                                           # cellule sans épaisseur : rien à envelopper
            continue
        full = hull(pts)
        if len(full) < 3:
            continue
        poly = kdop(full, points, MARGIN)
        if len(poly) < 3:
            continue
        out.append((poly, y_lo - MARGIN - pad, y_hi + MARGIN + pad))        # la largeur réellement occupée, pas toute la couche
    return out


def build(d, name, spec, bodies):
    made = []
    for light, members in groups(bodies, spec["prefix"], spec["single"]):
        first, several = True, len(members) > 1
        for k, (poly, y0, y1) in enumerate(cells(bodies, members, spec["slab_x"] if several else None, spec["slab_y"] if several else None, spec["points"])):
            sk = "{}-s{}".format(light, k)
            d.call("sketch.create", name=sk + "-sk", plane={"origin": [0.0, y1, 0.0], "x_dir": [1.0, 0.0, 0.0], "y_dir": [0.0, 0.0, 1.0]})
            d.call("sketch.line", points=[list(p) for p in poly], closed=True)
            d.call("sketch.finish")
            kw = {"operation": "new", "body_name": light} if first else {"operation": "join", "targets": [light]}
            d.call("solid.extrude", sketch=sk + "-sk", distance=y1 - y0, direction="positive", name=sk, **kw)
            first = False
        made.append((light, members))
    return made


def derive(name, spec, c):
    src = os.path.join(PARTS, name + ".sc")
    if not os.path.exists(src):
        print("{} : {} absent (le construire avec DIRTWING_MODEL=parts/{}.sc)".format(name, src, name))
        return 1
    bodies = read_component(src, spec["prefix"])
    v = {n: None for n in ()}
    out = os.path.join(LIGHT, name + ".sc")
    if os.path.exists(out):
        os.remove(out)
    with dw.sc.headless(design=None, allow_paths=[dw.MODEL_DIR]) as d:
        dw.set_parameters(d, dw01_parameters.PARAMS)
        v = dw.values(d)
        arm = dw_rods.Rods(v)
        made = build(d, name, spec, bodies)
        lb = dw.bodies(d)
        for light, members in made:
            want = [min(bodies[m]["bbox"][i] for m in members) for i in range(3)] + [max(bodies[m]["bbox"][i] for m in members) for i in range(3, 6)]
            got = dw.bbox(lb[light])
            inside = all(got[i] <= want[i] + 1e-3 for i in range(3)) and all(got[i] >= want[i] - 1e-3 for i in range(3, 6))
            slack = max(max(want[i] - got[i] for i in range(3)), max(got[i] - want[i] for i in range(3, 6)))
            vol = sum(bodies[m]["volume"] for m in members)
            c.true("{} : l'enveloppe contient {} corps detaille(s), sans deborder de plus de 25 mm".format(light, len(members)), inside and slack <= 25.0 and lb[light]["volume_mm3"] >= vol,
                   "deborde de {:.1f} mm au plus ; {:.0f} cm3 pour {:.0f} cm3 de matiere".format(slack, lb[light]["volume_mm3"] / 1000, vol / 1000))
        axes = spec["axes"](v, arm)
        d.call("sketch.create", name=name + "-axes", plane={"origin": [0.0, 0.0, 0.0], "x_dir": [1.0, 0.0, 0.0], "y_dir": [0.0, 0.0, 1.0]})
        for key, a in axes.items():
            d.call("sketch.point", point=[a["point"][0], a["point"][2]])
        d.call("sketch.finish")
        pts = [p["world"] for p in d.call("sketch.inspect", sketch=name + "-axes")["points"]]
        for key, a in axes.items():
            c.true("{} : point d'axe '{}' a sa place".format(name, key), any(math.dist(p, [a["point"][0], 0.0, a["point"][2]]) < 1e-6 for p in pts),
                   "X = {:.1f}, Z = {:.1f} ({})".format(a["point"][0], a["point"][2], a["role"]))
        d.call("appearance.assign", bodies=[m[0] for m in made], color="#8a8f98" if name == "dw-swing" else "#1a1a1a", opacity=0.9)
        if not c.failures:
            dw.to_component(d, name, spec["prefix"], grounded=False)
            dw.screenshot(d, "light_{}.png".format(name), view="iso")
            d.call("file.save", path=out)
            with open(os.path.join(LIGHT, name + ".axes.json"), "w", encoding="utf-8") as f:
                json.dump(axes, f, indent=1, ensure_ascii=False)
    if not c.failures:
        print("{} : {} corps detailles ({} triangles) -> {} enveloppe(s) ; fichier {:.2f} Mo contre {:.2f} Mo".format(
            name, len(bodies), sum(len(b["tris"]) for b in bodies.values()), len(made), os.path.getsize(out) / 1e6, os.path.getsize(src) / 1e6))
    return 0


def assemble():
    """Assemblage léger : composants légers insérés par lien, puis dw04 à dw07 rejoués dessus."""
    rel = os.path.join("light", "dirtWing-light.sc")
    path = os.path.join(dw.MODEL_DIR, rel)
    if os.path.exists(path):
        os.remove(path)
    with dw.sc.headless(design=None, allow_paths=[dw.MODEL_DIR]) as d:
        dw.set_parameters(d, dw01_parameters.PARAMS)
        for name in ("dw-wheel", "dw-swing"):
            r = d.call("component.insert_design", path=os.path.join(LIGHT, name + ".sc"))
            d.call("occurrence.ground", occurrence=r["name"] + ":1", grounded=False)
        d.call("file.save", path=path)
    env = dict(os.environ, DIRTWING_MODEL=rel, PYTHONIOENCODING="utf-8")
    code = 0
    for script in ("dw04_pod.py", "dw05_wings.py", "dw06_mast.py", "dw07_joints.py"):
        r = subprocess.run([sys.executable, os.path.join(dw.HERE, script)], env=env, capture_output=True, text=True, encoding="utf-8")
        lines = [ln for ln in r.stdout.splitlines() if not ln.startswith("  OK")]
        print("\n".join(lines[-6:]))
        code = code or r.returncode
        if r.returncode:
            print(r.stderr[-600:])
            break
    if not code:
        print("Assemblage leger : {} ({:.2f} Mo)".format(path, os.path.getsize(path) / 1e6))
    return code


def main():
    os.makedirs(LIGHT, exist_ok=True)
    if "--assemble" in sys.argv:
        return assemble()
    c = dw.Checks()
    for name, spec in COMPONENTS.items():
        if derive(name, spec, c):
            return 1
    return c.summary("dw_light")


if __name__ == "__main__":
    sys.exit(main())
