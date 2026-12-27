# DirtWing — étude st69 : siège version 11 = version 10 + cale-pieds avant de st68 (validés par Steven le 2026-12-27).
# Usage : py -3.13 cad/solidcraft/studies/st69_siege_calles.py pose [fichier.sc]   -> model/theoric/siege-selle-11.sc
#         ... lacet0..lacet4 | mouv0..mouv2 [fichier.sc]                            -> essais, rien n'est enregistré
# La version 10 est ouverte telle quelle : seuls les plateaux, rotules, vis et cols des anciennes calles sont remplacés.
# Le réglage n'est plus un mécanisme : les huit liaisons sa-reglage-* et sa-vis-* disparaissent, le pied avant du pilote
# se rattache à la tourelle, et chaque cale-pied est un composant (sa-cale-g, sa-cale-d) solidaire de la tourelle.
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..")]
import st68_cale_pied as C      # noqa: E402

M, B, dw = C.M, C.B, C.dw
SRC, OUT = (os.path.join(M.k.OUT_DIR, "siege-selle-{}.sc".format(n)) for n in (10, 11))
OLD = ("sa-plateau-", "sa-croix-", "sa-vis-")
YAW = ((0, 10), (21, -21), (30, -30), (42, -42), (-10,))
LEAN = (-15.0, 0.0, 10.0)
soft = lambda a, b: {True} == {any(n.startswith("pi-pied-g") for n in (a, b)), any(k in n for n in (a, b) for k in ("-tapis", "-coque", "sa-cale-sangle"))}      # pied dans sa sangle et sur sa mousse
vol = lambda w: float(w.get("volume_mm3", w.get("volume", 0)) or 0)


def values(d):
    return {w["name"]: w["values"][0]["value"] for w in d.call("joint.list")["joints"] if w["values"]}


def touch(d, mine, rest):
    """Contacts des cale-pieds avec le reste, par petits paquets pour que chaque contrôle soit complet."""
    out, groups = [], {}
    for n in mine:
        groups.setdefault(n.split("-connecteur")[0].split("-jonc")[0], []).append(n)
    for g in groups.values():
        def run(vs):
            try:
                return B.full(d, bodies=g, against=vs, limit=300)["interferences"]
            except RuntimeError:
                if len(vs) == 1:
                    raise
                return run(vs[:len(vs) // 2]) + run(vs[len(vs) // 2:])
        out += run(rest)
    hard = sorted({"{} / {} ({:.1f} mm3)".format(w["a"], w["b"], vol(w)) for w in out if vol(w) > .5 and not (soft(w["a"], w["b"]) and vol(w) < 3000)})
    return hard, sorted({"{} / {} ({:.0f})".format(w["a"], w["b"], vol(w)) for w in out if soft(w["a"], w["b"])})


def split(d):
    names = [n for n in dw.bodies(d) if not n.startswith("pi-crochet")]
    mine = [n for n in names if n.startswith("sa-cale-")]
    return mine, [n for n in names if n not in mine and not n.startswith("sa-aile")]


def pose(ck, out):
    with dw.sc.headless(design=None, allow_paths=[M.k.OUT_DIR, os.path.dirname(out)]) as d:
        d.call("doc.open", path=SRC)
        n0, v0 = len(dw.bodies(d)), values(d)
        where = lambda: {n: dw.bodies(d)[n]["bbox"]["min"] for n in ("pi-pied-g-os", "pi-tronc", "sa-barre-coque", "sa-tourelle-tube") if n in dw.bodies(d)}
        p0 = where()
        frame = [w for w in d.call("joint.list")["joints"] if w["name"] == "pi-appui-g"][0]
        d.call("joint.edit", joint="pi-appui-g", a={"occurrence": "sa-tourelle:1", "point": frame["frame_a"]["origin"], "z": frame["frame_a"]["z"]}, keep_in_place=True)
        d.call("selection.delete", components=["sa-plateau-g", "sa-plateau-d", "sa-croix-g", "sa-croix-d", "sa-vis-g0", "sa-vis-g1", "sa-vis-d0", "sa-vis-d1"])      # emporte leurs liaisons ; un par un, 20 s chacun
        dw.delete_features(d, "sa-tourelle-socle")
        dw.delete_features(d, "sa-tourelle-col")
        dw.delete_features(d, "sa-tourelle-taraud")
        dw.delete_features(d, "sa-tourelle-siege")
        left = [n for n in dw.bodies(d) if n.startswith(OLD + ("sa-tourelle-socle", "sa-tourelle-col"))]
        ck.true("anciennes calles retirees", not left, "{} pieces avant, {} apres ; {}".format(n0, len(dw.bodies(d)), left))
        p1 = where()
        ck.true("retrait : rien ne bouge", max(abs(a - b) for n in p0 for a, b in zip(p0[n], p1[n])) < .05, str({n: [round(b - a, 3) for a, b in zip(p0[n], p1[n])] for n in p0})[:300])
        for n, y in (("g", 1), ("d", -1)):
            S_ = C.Side(y)
            before = set(dw.bodies(d))
            C.footrest(d, n, S_)
            C.beams(d, n, S_)
            new = [w for w in dw.bodies(d) if w not in before]
            d.call("component.create", name="sa-cale-" + n, parent="root", activate=False)
            d.call("component.move_bodies", bodies=new, component="sa-cale-" + n)
            d.call("joint.as_built", type="rigid", a="sa-tourelle:1", b="sa-cale-{}:1".format(n), at={"occurrence": "sa-tourelle:1", "point": [0, 0, M.Z_BAR], "z": [0, 0, 1]}, name="sa-cale-fixe-" + n)
        C.paint(d)
        hide = [w for w in dw.features(d, "sa-cale-") if w.endswith("-esq") or w.endswith("-sk") or (w.split("-s")[-1].isdigit() and "connecteur" not in w)]
        for w in hide:
            try:
                d.call("browser.visibility", items=[w], visible=False)
            except Exception:
                pass
        J = d.call("joint.list")
        ck.true("liaisons : aucun conflit, rien de flottant", not J["conflicts"] and not J["floating"] and not [w for w in J["joints"] if w["name"].startswith(("sa-reglage", "sa-vis-"))], str(J["conflicts"])[:300] + str(J["floating"])[:200])
        p2, v2 = where(), values(d)
        ck.true("pose : le siege et le pilote n'ont pas bouge", max(abs(a - b) for n in p0 for a, b in zip(p0[n], p2[n])) < .05 and all(abs(v0[n] - x) < .1 for n, x in v2.items() if n in v0), "")
        st = d.call("motion.list")["studies"][0]
        ck.true("mouvement enregistre garde", st["steps"] == 30 and not [w for w in st["keys"] if "reglage" in w["joint_name"]], "{} commandes".format(len(st["keys"])))
        mine, rest = split(d)
        hard, ok = touch(d, mine, rest)
        ck.true("au repos : aucun contact", not hard, "; ".join(hard)[:900] + " | voulu : " + "; ".join(ok)[:300])
        M.TAG = "st69"
        B.L.shots(d, "siege", (("ensemble", [-100, 0, 400], -.8, .25, 3600), ("calles", [60, 0, -150], -.8, .4, 1250), ("dessous", [60, 0, -210], -.8, -.4, 1250)))
        if not ck.failures:
            d.call("file.save", path=out)
            print("modele : " + out)


def trial(ck, mode, src):
    part = int(mode[-1])
    with dw.sc.headless(design=None, allow_paths=[M.k.OUT_DIR, os.path.dirname(src)]) as d:
        d.call("doc.open", path=src)
        mine, rest = split(d)
        def look(tag):
            v = values(d)
            hard, _ = touch(d, mine, rest)
            gap = min(dw.bodies(d)[n]["bbox"]["min"][2] for n in mine) - C.D
            ck.true(tag, not hard and gap > 14, "lacet {:+.0f}, bascule {:+.1f}, cheville {:.0f}, {:.1f} mm au-dessus du pont ; {}".format(v["sa-lacet"], v["sa-bascule"], v["sa-cheville"], gap, "; ".join(hard)[:900]))
        if mode.startswith("lacet"):
            d.call("joint.drive", joint="pi-appui-g", value=0.0)
            d.call("joint.limits", joint="pi-appui-g", index=0, min=0.0, max=0.01)      # sangle fermée : sans cela la liaison laisse le pied monter de 97 mm à -15 deg et traverser la sangle
            for y in YAW[part]:
                for t in LEAN:
                    d.call("joint.drive", joint="sa-lacet", value=float(y))
                    d.call("joint.drive", joint="sa-bascule", value=t)
                    look("lacet {} bascule {:.0f}".format(y, t))
                    v = values(d)
                    ck.true("lacet {} bascule {:.0f} : pose atteinte, pied sur son plateau".format(y, t), abs(v["sa-lacet"] - y) < 1.5 and abs(v["sa-bascule"] - t) < 3 and abs(v["pi-appui-g"]) < .1,
                            "lacet {:+.1f}, bascule {:+.1f}, pied leve de {:.2f} mm".format(v["sa-lacet"], v["sa-bascule"], v["pi-appui-g"]))
        else:
            for a in range(1 + part, 31, 3):
                d.call("motion.play", study="mouvement", step=a)
                look("mouvement pas {}".format(a))


def main(args):
    ck, f = dw.Checks(), args[1] if len(args) > 1 else OUT
    pose(ck, f) if args[0] == "pose" else trial(ck, args[0], f)
    print("st69 {} : {} controles, {} ecart(s)".format(args[0], ck.count, len(ck.failures)))
    return len(ck.failures)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
