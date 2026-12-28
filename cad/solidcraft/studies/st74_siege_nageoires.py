# DirtWing — étude st74 : siège version 12 = version 11 + nageoires légères de st73 (validées par Steven le 2026-12-27).
# Usage : py -3.13 cad/solidcraft/studies/st74_siege_nageoires.py pose [fichier.sc]   -> model/theoric/siege-selle-12.sc
#         ... lacet0..lacet4 | mouv0..mouv2 [fichier.sc]                              -> essais, rien n'est enregistré
# La version 11 est ouverte telle quelle : seules les nageoires, leur jonc, leur languette et leurs vis sont remplacés.
# Les vis restent en M6 : le passage en M8 des deux vis qui encadrent le pied attend le calcul du longeron (Gaspard).
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..")]
import st69_siege_calles as P    # noqa: E402
import st73_nageoire_dessin as N    # noqa: E402

M, B, dw = P.M, P.B, P.dw
SRC, OUT = (os.path.join(M.k.OUT_DIR, "siege-selle-{}.sc".format(n)) for n in (11, 12))
PRE = "sa-pont-nageoire-"
COLOR = (("mousse", "#F2D27A"), ("peau", "#D9E4DC"), ("entretoise", "#4F8F89"), ("patte", "#4F8F89"), ("insert", "#C8CCD0"), ("vis", "#8A9098"), ("bord", "#F07820"))


def wanted(a, b):
    """Les vis traversent le longeron, les pattes et la racine s'y appuient."""
    x = (a, b)
    return any(p.startswith(PRE) and q.startswith("sa-pont-dalle") for p, q in (x, x[::-1]))


def split(d):
    names = [n for n in dw.bodies(d) if not n.startswith("pi-crochet")]
    mine = [n for n in names if n.startswith(PRE)]
    return mine, [n for n in names if n not in mine and not n.startswith("sa-aile")]


def touch(d, mine, rest):
    """Contacts des nageoires avec le reste ; une liste trop longue pour un contrôle complet est coupée en deux."""
    def run(ms, vs):
        try:
            return B.full(d, bodies=ms, against=vs, limit=300)["interferences"]
        except RuntimeError:
            if len(vs) > 1:
                return run(ms, vs[:len(vs) // 2]) + run(ms, vs[len(vs) // 2:])
            if len(ms) > 1:
                return run(ms[:len(ms) // 2], vs) + run(ms[len(ms) // 2:], vs)
            raise
    out = [w for g in ("-g", "-d") for w in run([m for m in mine if g in m.replace(PRE, "")], rest)]
    lab = lambda w: "{} / {} ({:.1f} mm3)".format(w["a"], w["b"], P.vol(w))
    return sorted({lab(w) for w in out if P.vol(w) > .5 and not wanted(w["a"], w["b"])}), sorted({lab(w) for w in out if wanted(w["a"], w["b"])})


def pose(ck, out):
    with dw.sc.headless(design=None, allow_paths=[M.k.OUT_DIR, os.path.dirname(out)]) as d:
        d.call("doc.open", path=SRC)
        where = lambda: {n: b["bbox"]["min"] for n, b in dw.bodies(d).items() if n in ("pi-pied-g-os", "pi-pied-d-os", "pi-tronc", "sa-barre-coque", "sa-tourelle-tube", "sa-pont-dalle-g")}
        p0, v0, n0 = where(), P.values(d), len(dw.bodies(d))
        d.call("timeline.delete", features=dw.features(d, PRE))           # 202 fonctions en un seul appel ; une par une, 25 s chacune
        left = [n for n in dw.bodies(d) if "nageoire" in n]
        ck.true("anciennes nageoires retirees", not left and len(dw.bodies(d)) < n0, "{} pieces avant, {} apres ; {}".format(n0, len(dw.bodies(d)), left))
        before = set(dw.bodies(d))
        N.fin(d, "g", 1)
        new = sorted(n for n in dw.bodies(d) if n not in before)
        d.call("solid.mirror", bodies=new, plane="XZ", body_names=[w.replace("-g-", "-d-") for w in new], name="sa-nageoire-miroir")
        for w in [n for n in dw.bodies(d) if n.startswith("sa-nageoire-")]:      # sa-nageoire-g-vis-0 -> sa-pont-nageoire-vis-g0 : noms connus des contrôles de Gaspard
            _, _, side, part, *j = w.split("-")
            d.call("body.rename", body=w, name=PRE + part + "-" + side + "".join(j))
        mine, rest = split(d)
        d.call("component.move_bodies", bodies=mine, component="sa-pont")
        mine, rest = split(d)
        for k, c in COLOR:
            d.call("appearance.assign", bodies=[n for n in mine if n.startswith(PRE + k)], color=c, name="sa-n-" + k)
        J = d.call("joint.list")
        ck.true("liaisons : aucun conflit, rien de flottant", not J["conflicts"] and not J["floating"], str(J["conflicts"])[:300] + str(J["floating"])[:200])
        p1, v1 = where(), P.values(d)
        ck.true("le siege et le pilote n'ont pas bouge", max(abs(a - b) for n in p0 for a, b in zip(p0[n], p1[n])) < .05 and all(abs(v0[n] - x) < .1 for n, x in v1.items() if n in v0), "{} pieces suivies".format(len(p0)))
        s_ = d.call("motion.list")["studies"][0]
        ck.true("mouvement enregistre garde", s_["steps"] == 30, "{} commandes".format(len(s_["keys"])))
        b = dw.bodies(d)
        kg = {n: sum(v["volume_mm3"] * r / 1e3 for w, v in b.items() for k, r in N.RHO.items() if w.startswith(PRE + k + "-" + n)) for n in "gd"}
        ck.true("masse gardee, resine bue par la mousse en plus (16 g)", max(kg.values()) + 16 <= N.LIMIT, "{:.0f} et {:.0f} g, {} pieces".format(kg["g"] + 16, kg["d"] + 16, len(mine)))
        hard, ok = touch(d, mine, rest)
        ck.true("au repos : aucun contact", not hard and len(mine) == 2 * 23, "; ".join(hard)[:900] + " | voulu : " + "; ".join(ok)[:260])
        M.TAG = "st74"
        B.L.shots(d, "siege", (("ensemble", [-250, 0, 300], -2.3, .35, 3800), ("arriere", [-650, 0, -230], -2.4, .5, 1700), ("dessous", [-650, 0, -300], 2.2, -.5, 1500)))
        if not ck.failures:
            d.call("file.save", path=out)
            print("modele : " + out)


def trial(ck, mode, src):
    part = int(mode[-1])
    with dw.sc.headless(design=None, allow_paths=[M.k.OUT_DIR, os.path.dirname(src)]) as d:
        d.call("doc.open", path=src)
        mine, rest = split(d)

        def look(tag):
            v = P.values(d)
            hard, _ = touch(d, mine, rest)
            ck.true(tag, not hard, "lacet {:+.0f}, bascule {:+.1f}, cheville {:.0f} ; {}".format(v["sa-lacet"], v["sa-bascule"], v["sa-cheville"], "; ".join(hard)[:900]))
        if mode.startswith("lacet"):
            d.call("joint.drive", joint="pi-appui-g", value=0.0)
            d.call("joint.limits", joint="pi-appui-g", index=0, min=0.0, max=0.01)      # pied avant tenu par sa sangle, comme dans st69
            for y in P.YAW[part]:
                for t in P.LEAN:
                    d.call("joint.drive", joint="sa-lacet", value=float(y))
                    d.call("joint.drive", joint="sa-bascule", value=t)
                    look("lacet {} bascule {:.0f}".format(y, t))
                    v = P.values(d)
                    ck.true("lacet {} bascule {:.0f} : pose atteinte".format(y, t), abs(v["sa-lacet"] - y) < 1.5 and abs(v["sa-bascule"] - t) < 3, "{:+.1f}, {:+.1f}".format(v["sa-lacet"], v["sa-bascule"]))
        else:
            for a in range(1 + part, 31, 3):
                d.call("motion.play", study="mouvement", step=a)
                look("mouvement pas {}".format(a))


def main(args):
    ck, f = dw.Checks(), args[1] if len(args) > 1 else OUT
    pose(ck, f) if args[0] == "pose" else trial(ck, args[0], f)
    print("st74 {} : {} controles, {} ecart(s)".format(args[0], ck.count, len(ck.failures)))
    return len(ck.failures)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
