# DirtWing / SolidCraft — MANNEQUIN du pilote, articulé, pour l'étude posturale.
# Usage : py -3.13 cad/solidcraft/dw08_pilot.py      (après dw01 à dw07)
#
# DEMANDE Steven 2026-12-24 (échanges 97 et 98) : un mannequin posturé en snowboardeur pour visualiser le
# passage de la jambe arrière et en déduire l'empreinte du tibia à creuser dans la coque ; Steven le
# positionne lui-même dans l'application.
# Garanties :
# - un composant par segment : dw-pilot-pelvis, -trunk (tronc, épaules, tête), -thigh-<b|f>, -shank-<b|f>,
#   -foot-<b|f> (b = jambe arrière, f = jambe avant), -arm-<b|f>, -forearm-<b|f> ;
# - liaisons dw-j-pilot-* : rotules aux hanches, aux chevilles, aux épaules et à la taille ; pivots aux
#   genoux et aux coudes, avec butées ;
# - le pied arrière est tenu sur la planche par un appui plan (dw-j-pilot-stand) : toute la chaîne part de
#   lui, on tire le bassin, les genoux, le pied avant à la souris ;
# - posture : celle que Steven a donnée dans l'application (pilot_posture.json) si elle existe pour cette
#   taille ; sinon la pose de départ calculée : pieds en travers de la planche, pied arrière sur la membrane, pied avant au milieu
#   de son plateau, genoux par cinématique inverse.
# Proportions : Drillis et Contini, pour pilot_height. Segments = cylindres et sphères (volumes théoriques).
# Le script CONSTATE le volume commun jambe arrière / coque dans la pose de départ ; ce n'est pas un écart.
# Forme procédurale : relancer après un changement de paramètre.

import json
import math
import os
import sys

import dw04_pod
import dw_common as dw
import dw_rods

P, J = "dw-pilot-", "dw-j-pilot-"
PARTS = ("pelvis", "trunk", "thigh-b", "thigh-f", "shank-b", "shank-f", "foot-b", "foot-f", "arm-b", "arm-f", "forearm-b", "forearm-f")
HIPS, SHOULDERS = 170.0, 360.0       # entre les articulations de hanche, d'épaule (mm)


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def add(a, b, k=1.0):
    return tuple(x + k * y for x, y in zip(a, b))


def norm(a):
    return math.sqrt(sum(x * x for x in a))


def unit(a):
    n = norm(a)
    return tuple(x / n for x in a)


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def sizes(v):
    h = v["pilot_height"]
    return {"shank": 0.246 * h, "thigh": 0.245 * h, "ankle": 0.039 * h, "trunk": 0.288 * h, "head": 0.182 * h, "foot": 0.152 * h,
            "arm": 0.186 * h, "forearm": 0.146 * h + 0.5 * 0.108 * h}


def knee(z, hip, ankle, toward):
    """(genou, angle intérieur du genou en deg) par cinématique inverse à deux segments ; il plie vers « toward »."""
    d = min(norm(sub(ankle, hip)), z["thigh"] + z["shank"] - 1.0)
    a = (z["thigh"] ** 2 - z["shank"] ** 2 + d ** 2) / (2 * d)
    h = math.sqrt(max(z["thigh"] ** 2 - a ** 2, 0.0))
    ax = unit(sub(ankle, hip))
    side = unit(cross(cross(ax, toward), ax))
    return add(add(hip, ax, a), side, h), math.degrees(math.acos((z["thigh"] ** 2 + z["shank"] ** 2 - d ** 2) / (2 * z["thigh"] * z["shank"])))


def given(v, arm):
    """Posture donnée par Steven dans l'application (pilot_posture.json, échange 101), ramenée au repère du
    pod ; None si le fichier n'existe pas ou vaut pour une autre taille de pilote."""
    path = os.path.join(dw.HERE, "pilot_posture.json")
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    if abs(data.get("pilot_height", 0) - v["pilot_height"]) > 1:
        return None
    pvx = -arm.L * math.cos(math.radians(arm.angle(v["swing_axle_below_cruise"])))
    base = v["wheel_axle_z"] + v["swing_axle_below_cruise"]
    q = {k: (p[0] - pvx, p[1], p[2] - base) for k, p in data["points"].items()}
    z, face = sizes(v), (0.0, -1.0 if v["pilot_facing"] < 0 else 1.0, 0.0)
    m = dict(q)
    m["chest"] = tuple((a + b) / 2 for a, b in zip(q["sh-b"], q["sh-f"]))
    m["head"] = add(m["chest"], unit(sub(m["chest"], q["waist"])), z["head"] - 110.0)
    inner = {}
    for s in ("b", "f"):
        a, b = sub(q["hip-" + s], q["knee-" + s]), sub(q["ank-" + s], q["knee-" + s])
        inner[s] = math.degrees(math.acos(sum(x * y for x, y in zip(unit(a), unit(b)))))
        fore = unit(add(unit(sub(q["el-" + s], q["sh-" + s])), (0.0, face[1] * 0.2, -0.1)))       # avant-bras : presque dans le prolongement du bras
        m["hand-" + s] = add(q["el-" + s], fore, z["forearm"])
    m.update({"face": face, "inner": inner, "stance": q["ank-f"][0] - q["ank-b"][0], "reach": z["thigh"] + z["shank"], "given": True})
    return m


def posture(v, g):
    """Points articulaires de la pose de départ, dans le repère du pod (u, y, w depuis le dessous du pod)."""
    z, T, face = sizes(v), v["pod_thickness"], (0.0, -1.0 if v["pilot_facing"] < 0 else 1.0, 0.0)
    u_b = (g["tail"] + g["shell_rear"]) / 2 - 50.0                 # pied arrière : sur la membrane, derrière la coque
    u_f = (g["h1"] + v["pod_heel_len"] + g["front"] - v["pod_rim_len"]) / 2           # pied avant : au milieu de son plateau
    ank_b = (u_b, 0.0, T + dw04_pod.membrane_height(v, g, "cruise", u_b) + v["pod_membrane_t"] + z["ankle"])
    ank_f = (u_f, 0.0, T + z["ankle"])
    um, reach = (u_b + u_f) / 2, z["thigh"] + z["shank"]
    flex = math.radians(v["pilot_knee_flex"])
    d = math.sqrt(z["thigh"] ** 2 + z["shank"] ** 2 + 2 * z["thigh"] * z["shank"] * math.cos(flex))
    span = um - HIPS / 2 - u_b
    d = max(d, min(span + 40.0, reach - 1.0))                                           # pieds très écartés : jambes presque tendues
    wp = ank_b[2] + math.sqrt(max(d ** 2 - span ** 2, 1.0))
    hip_b, hip_f = (um - HIPS / 2, 0.0, wp), (um + HIPS / 2, 0.0, wp)
    knee_b, in_b = knee(z, hip_b, ank_b, face)
    knee_f, in_f = knee(z, hip_f, ank_f, face)
    waist = (um, 0.0, wp + 60.0)
    chest = add(waist, (0.0, face[1] * 0.17, 0.985), z["trunk"] - 60.0)
    m = {"ank-b": ank_b, "ank-f": ank_f, "hip-b": hip_b, "hip-f": hip_f, "knee-b": knee_b, "knee-f": knee_f, "waist": waist, "chest": chest,
         "head": add(chest, (0.0, 0.0, 1.0), z["head"] - 110.0), "face": face, "inner": {"b": in_b, "f": in_f}, "stance": u_f - u_b, "reach": reach}
    for s, sg in (("b", -1), ("f", 1)):
        sh = add(chest, (sg * SHOULDERS / 2, 0.0, 0.0))
        el = add(sh, unit((sg * 0.25, face[1] * 0.2, -1.0)), z["arm"])
        m.update({"sh-" + s: sh, "el-" + s: el, "hand-" + s: add(el, unit((0.0, face[1], -0.35)), z["forearm"])})
    return m


def build(d, v, fr, m, tag=""):
    """Construit les corps à la racine ; rend {segment: [noms des corps]}."""
    z, face, out = sizes(v), m["face"], {k: [] for k in PARTS}

    def seg(part, name, a, b, dia):
        n = P + tag + part + "-" + name
        d.call("solid.cylinder", name=n, body_name=n, base=fr.point(*a), axis=fr.vector(*unit(sub(b, a))), diameter=dia, height=norm(sub(b, a)), operation="new")
        out[part].append(n)

    def ball(part, name, c, dia):
        n = P + tag + part + "-" + name
        d.call("solid.sphere", name=n, body_name=n, center=fr.point(*c), diameter=dia, operation="new")
        out[part].append(n)

    for s in ("b", "f"):
        ank, kn, hip = m["ank-" + s], m["knee-" + s], m["hip-" + s]
        seg("shank-" + s, "bone", ank, kn, 110.0)
        ball("shank-" + s, "knee", kn, 120.0)
        seg("thigh-" + s, "bone", kn, hip, 160.0)
        low = -z["ankle"] + 45.0
        seg("foot-" + s, "sole", add(add(ank, face, -0.28 * z["foot"]), (0, 0, 1), low), add(add(ank, face, 0.72 * z["foot"]), (0, 0, 1), low), 90.0)
        ball("foot-" + s, "ankle", ank, 90.0)
        seg("arm-" + s, "bone", m["sh-" + s], m["el-" + s], 90.0)
        ball("arm-" + s, "shoulder", m["sh-" + s], 110.0)
        seg("forearm-" + s, "bone", m["el-" + s], m["hand-" + s], 70.0)
        ball("forearm-" + s, "hand", m["hand-" + s], 90.0)
    seg("pelvis", "hips", add(m["hip-b"], (1, 0, 0), -60.0), add(m["hip-f"], (1, 0, 0), 60.0), 200.0)
    seg("trunk", "spine", m["waist"], m["chest"], 260.0)
    seg("trunk", "shoulders", m["sh-b"], m["sh-f"], 110.0)
    ball("trunk", "head", m["head"], 220.0)
    return out


def purge(d):
    n = 0
    for name in sorted(x["name"] for x in dw.joints(d)["joints"] if x["name"].startswith(J)):
        n += dw.delete_joint(d, name) or 0
    for k in PARTS:
        n += dw.delete_component(d, P + k) or 0
    return n + (dw.delete_features(d, P) or 0)


def main():
    c = dw.Checks()
    with dw.open_model() as d:
        v = dw.values(d)
        if "pilot_height" not in v or dw04_pod.BODIES[0] not in dw.bodies(d):
            print("Parametres ou coque absents : lancer dw01 a dw07.")
            return 1
        arm = dw_rods.Rods(v)
        g = dw04_pod.layout(v, arm)
        fr = dw04_pod.Frame(arm)
        n = purge(d)
        print("Purge : {} element(s) retire(s)".format(n))
        if v.get("rolling_only", 0) > 0.5:
            # DÉCISION Steven 2026-12-26 (échange 133) : « le mannequin est unique », c'est celui de la session
            # « pied de mât », posé dans l'assemblage commun (dw12). Ce script retire donc le sien, puis s'arrête.
            c.true("module de roulage seul : plus de mannequin debout", not [x for x in dw.bodies(d) if x.startswith(P)], "{} element(s) retire(s)".format(n))
            if not c.failures:
                dw.save(d)
            return c.summary("dw08_pilot")
        pod = [x for x in dw.bodies(d) if x.startswith("dw-pod-")]
        z, m = sizes(v), given(v, arm) or posture(v, g)
        parts = build(d, v, fr, m)
        b = dw.bodies(d)
        vol = lambda dia, ln: math.pi * dia * dia / 4 * ln
        c.equal("cuisse et jambe : longueurs de Drillis et Contini", [b[P + "thigh-b-bone"]["volume_mm3"], b[P + "shank-f-bone"]["volume_mm3"]],
                [vol(160.0, z["thigh"]), vol(110.0, z["shank"])], tol=2.0)
        deck_top = dw.bbox(b[dw04_pod.BODIES[0]])[2] + v["pod_thickness"]
        if m.get("given"):
            c.equal("posture de Steven : segments a la longueur du mannequin (cuisse, jambe, a 2 mm pres)",
                    [math.dist(m["hip-b"], m["knee-b"]), math.dist(m["knee-b"], m["ank-b"]), math.dist(m["hip-f"], m["knee-f"]), math.dist(m["knee-f"], m["ank-f"])],
                    [z["thigh"], z["shank"], z["thigh"], z["shank"]], tol=2.0)
        else:
            c.equal("pied avant pose sur le pont", dw.bbox(b[P + "foot-f-sole"])[2] - deck_top, 0.0, tol=0.5)
            c.equal("pied arriere pose sur la membrane, en croisiere", dw.bbox(b[P + "foot-b-sole"])[2] - deck_top,
                    dw04_pod.membrane_height(v, g, "cruise", m["ank-b"][0]) + v["pod_membrane_t"], tol=0.5)
        leg = parts["shank-b"] + parts["thigh-b"]
        h = dw04_pod.hits(d, leg, pod)
        rest = dw04_pod.hits(d, [x for k in PARTS for x in parts[k] if x not in leg], pod)
        allb = [x for k in PARTS for x in parts[k]]
        d.call("appearance.assign", bodies=allb, color="#e67e22")
        for k in PARTS:
            dw.to_component(d, P + k, P + k + "-", grounded=False)

        def joint(kind, name, a, b_, point, zdir, limits=None):
            kw = {"limits": [limits]} if limits else {}
            return d.call("joint.as_built", type=kind, a=P + a, b=P + b_, name=J + name, at={"occurrence": P + a, "point": fr.point(*point), "z": fr.vector(*zdir)}, **kw)

        # le pied arrière est tenu sur la planche par un appui plan (il glisse et pivote dessus) : sans attache à
        # une pièce fixe, la chaîne est « flottante » et rien ne se laisse tirer à la souris (échange 100)
        sole = add(m["ank-b"], (0, 0, 1), -z["ankle"])
        d.call("joint.as_built", type="planar", a="dw-pod", b=P + "foot-b", name=J + "stand", at={"occurrence": "dw-pod", "point": fr.point(*sole), "z": fr.vector(0, 0, 1)})
        joint("ball", "waist", "pelvis", "trunk", m["waist"], (0, 0, 1))
        for s in ("b", "f"):
            axis = unit(cross(sub(m["knee-" + s], m["hip-" + s]), sub(m["ank-" + s], m["knee-" + s])))
            flex = 180.0 - m["inner"][s]
            joint("ball", "hip-" + s, "pelvis", "thigh-" + s, m["hip-" + s], (0, 0, 1))
            joint("revolute", "knee-" + s, "thigh-" + s, "shank-" + s, m["knee-" + s], axis, [-flex - 5.0, 150.0 - flex])
            joint("ball", "ankle-" + s, "shank-" + s, "foot-" + s, m["ank-" + s], (0, 0, 1))
            joint("ball", "shoulder-" + s, "trunk", "arm-" + s, m["sh-" + s], (0, 0, 1))
            el = unit(cross(sub(m["el-" + s], m["sh-" + s]), sub(m["hand-" + s], m["el-" + s])))
            joint("revolute", "elbow-" + s, "arm-" + s, "forearm-" + s, m["el-" + s], el, [-150.0, 150.0])
        jl = dw.joints(d)
        mine = sorted(x for x in jl["by_name"] if x.startswith(J))
        c.equal("liaisons du mannequin : 12 (appui du pied arriere, taille, 2 hanches, 2 genoux, 2 chevilles, 2 epaules, 2 coudes)", len(mine), 12)
        c.true("mannequin relie a la planche : aucune chaine flottante", not [f for f in jl.get("floating") or [] if any(o.startswith(P) for o in f.get("occurrences", []))], str(jl.get("floating"))[:300])      # ne regarde que les chaînes du mannequin (le bras flotte tant que dw07 n'a pas été rejoué)
        r = d.call("joint.drive", joint=J + "knee-f", value=20.0)
        c.true("le genou avant se laisse conduire (la chaine bouge)", bool(r.get("moved")), str(r)[:300])
        d.call("joint.drive", joint=J + "knee-f", value=0.0)
        c.true("aucun conflit de liaison", not jl.get("conflicts"), str(jl.get("conflicts"))[:300])
        if not c.failures:
            for view in ("iso", "right", "top", "back"):
                dw.screenshot(d, "dw08_pilot_{}.png".format(view), view=view)
            dw.save(d)
    print("Mannequin : taille {:.0f} mm ; cuisse {:.0f}, jambe {:.0f}, cheville a {:.0f} de la semelle ; regarde vers Y {}".format(
        v["pilot_height"], z["thigh"], z["shank"], z["ankle"], "negatif (droite)" if m["face"][1] < 0 else "positif (gauche)"))
    print("Posture : {}".format("celle de Steven (pilot_posture.json)" if m.get("given") else "pose de depart calculee"))
    print("Pose de depart : ecart des pieds {:.0f} mm (jambe tendue : {:.0f}) ; bassin a {:.0f} mm du pont ; flexion du genou arriere {:.0f} deg, avant {:.0f} deg".format(
        m["stance"], m["reach"], m["hip-b"][2] - v["pod_thickness"], 180 - m["inner"]["b"], 180 - m["inner"]["f"]))
    print("CONSTAT, pose de depart : jambe arriere / coque {:.0f} cm3 en commun ({}) ; reste du corps / coque {:.0f} cm3".format(
        sum(x[0] for x in h) / 1000, ", ".join(sorted({x[2] for x in h})) or "aucun contact", sum(x[0] for x in rest) / 1000))
    return c.summary("dw08_pilot")


if __name__ == "__main__":
    sys.exit(main())
