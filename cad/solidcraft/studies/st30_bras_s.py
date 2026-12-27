"""DirtWing — étude st30 : bras à LANGUE INVERSÉE. Le filin du harnais est posé sur le haut du bras, ce qui bride le pilote.

Demande de Steven (26 décembre 2026). Noyau : st30_core.py ; plaques et poignées de l'aile : st30_forme.py.
La version à rail (st26) reste reproductible ; celle-ci écrit ses propres maquettes. [H] = hypothèse de Claude.

    python st30_bras_s.py [--figures] [--maquette pose] [--course part parts]
"""
import math
import os
import sys

import numpy as np

import st26_core as s
import st26_pilote_harnais as h
import st28_plaques as pq
import st29_vrillage as vr
import st30_core as z
import st30_forme as f

k, t = s.t.k, s.t
OUT = os.path.join(k.OUT_DIR, "siege-kangourou-langue.sc")
OFF_TONGUE = -16.0                  # bord arrière de la langue, en arrière du filin (mm, à 8 mm près)
ROLL_PLAY = (-9.5, 16.0)          # [H] étendue utile du contact sur la gorge (deg depuis la croisière) : butées du balancement


def full(d, i, roll=0.0):
    q, p, cg, hk, _, _ = d.at(i)
    w = f.SWing(d, q, roll)
    ext = w.arms(p)
    return q, p, cg, hk, d.pair.clearance(q, p)[0], w, ext


def report(c):
    d = z.SDesign(t.s4.Pack(2), h.V)
    g, r = d.g, d.rig
    lo, hi = max(2, d.index(s.STAND)), d.index(s.SQUAT)
    c.near("croisiere identique a la version a rail (N)", r.F[d.ie], d.F_rail[d.ie], 3)
    T, M, Sa = d.c["T"], d.c["M_b"], d.c["S_a"]
    c.true("tension du filin croissante de la croisiere a l'accroupi", bool((np.diff(T[d.ie:hi]) > 0).all()), "{:.2f} -> {:.2f} fois le poids".format(T[d.ie], T[hi]))
    c.true("effort sous 3 fois le poids", r.F[hi] < 3 * s.W, "{:.2f}".format(r.F[hi] / s.W))
    c.near("croisiere : aucun moment au pied (N.m)", M[d.ie], 0, 3)
    c.near("croisiere : tension du filin = part du pilote", T[d.ie], d.share, .01)
    old = s.Design(t.s4.Pack(2), h.V, n=481)
    ro = old.rig
    c.near("croisiere : cables comme dans la version a rail (N)", r.S_a[d.ie] + r.S_k[d.ie], ro.S_a[d.ie] + ro.S_k[d.ie], 30)
    slack = next((i for i in range(d.ie, hi + 1) if Sa[i] < s.TAUT), hi)
    d.taut = slack                                                         # au-dela, le cable de cheville est mou : ses efforts calcules n'ont plus de sens
    print("   AILE A POUSSEE CONSTANTE, patte tenue : moment au pied {:.0f} N.m en accroupi ; sangle vers l'avant, bras de levier 0.5 m : {:.0f} N".format(M[hi], M[hi] / .5))
    print("   LIMITE : cable de cheville detendu sous {:.0f} mm de hanches ; chute absorbee jusque-la {:.0f} mm, jusqu'a l'accroupi {:.0f} mm si la cheville etait tenue".format(d.hip(slack), d.fall(slack), d.fall(hi)))
    print("   genou {:.0f} N au plus".format(r.S_k[lo:hi].max()))
    # même épreuve pour la version à rail : pose de l'étude, moment du genou gardé, aile constante
    m = lambda a, b: a[0] * b[1] - a[1] * b[0]
    e = np.array([math.sin(old.als), math.cos(old.als)])
    fw = np.array([old.pull, s.LIFT])
    for hip in (660, s.SQUAT):
        i = old.index(hip)
        q = old.at(i)[0]
        P, u = q["P"], q["P"] / np.linalg.norm(q["P"])
        tt = (m(P - q["K"], -ro.F[i] / s.W * u) - m(P - q["K"], fw)) / m(P - q["K"], -e)
        print("   version a rail, meme epreuve, hanches {:.0f} : moment de bascule {:.0f} N.m".format(hip, m(P, fw - tt * e) * s.W / 1e3))
    q, p, cg, hk, *_ = d.at(d.ie)
    e = np.array([math.sin(d.als), math.cos(d.als)])
    c.near("pilote en equilibre sur ses pieds (N.m)", (d.share * ((hk[0] - d.xf) * e[1] - (hk[1] - s.DECK) * e[0]) - (cg[0] - d.xf)) * s.W / 1e3, 0, 5)
    c.true("croisiere : les pieds touchent le pont", d.leg(d.ie) <= .98, "jambe a {:.0%}".format(d.leg(d.ie)))
    # plaques
    d.pair = P = f.SPair(d)
    gaps = [P.clearance(q_, p_) for q_, p_, *_ in P.q]
    m_ = min(gaps)
    c.true("jeu pilote / structure, bourrelets compris, {} positions".format(len(gaps)), m_[0] >= pq.GAP, "mini {:.0f} mm ({})".format(*m_))
    c.true("plaques du femur et du metatarse ne se croisent pas", P.apart() > 20, "{:.0f} mm".format(P.apart()))
    tb = {x[0]: x for x in P.table()}
    for th in (6, 8, 10):
        print("   ep. {} : femur {:.0f}, meta {:.0f}, axes {:.0f}, lateral {:.0f} MPa ; fleche laterale {:.0f} mm ; {:.1f} kg ; langue plan {:.0f}, lateral {:.0f} MPa, {:.1f} mm".format(th, *tb[th][1:6], tb[th][7], *P.tongue_loads(th)))
    x = tb[int(pq.THICK)]
    lg = P.tongue_loads(pq.THICK)
    c.true("plaques et langue de {:.0f} mm".format(pq.THICK), max(*x[1:5], *lg[:2]) <= pq.SIG_ADM and x[5] + lg[2] <= 35, "{:.0f} MPa au plus (admis {:.0f}), fleche laterale {:.0f} mm".format(max(*x[1:5], *lg[:2]), pq.SIG_ADM, x[5] + lg[2]))
    rear = P.along(np.linspace(-9, 8, 8), OFF_TONGUE)
    ribs = np.vstack(P.fem.edges())
    c.true("bourrelet present sur la langue, cote torse", max(np.linalg.norm(ribs - v, axis=1).min() for v in rear) < 25)
    c.true("langue refermee sur le bras, ajouree comme lui", len(P.window) == 1 and len(P.cut2) >= 2, "{} evidements, fenetre de {:.0f} mm de haut".format(len(P.cut2), np.ptp(P.window[0][:, 1]) if P.window else 0))
    c.true("entretoises toutes prises dans la matiere", P.held() >= 3, "{:.0f} mm de matiere au moins autour".format(P.held()))
    # balancement
    fr = d.c["free"]
    c.true("filin toujours pose sur la gorge pendant la course", all(ROLL_PLAY[0] < math.degrees((fr[i] - d.free0) / d.r_arc) < ROLL_PLAY[1] for i in range(lo, hi + 1)), "brin libre {:.0f} a {:.0f} mm".format(fr[lo:hi + 1].min(), fr[lo:hi + 1].max()))
    rail = lambda dx: d.share * s.W * math.tan(math.asin(dx / d.L))
    print("   balancement en croisiere, bras tenu : {}".format(" ; ".join("{:+d} mm : {:.0f} N (rail {:.0f})".format(v, d.sway(d.ie, v), rail(v)) for v in (50, 100, 150, -100, -200))))
    amp = [d.r_arc * (1 - math.cos(a_)) + (fr[d.ie] - d.r_arc * a_) * math.sin(a_) for a_ in np.radians([-ROLL_PLAY[0], -ROLL_PLAY[1]])]
    print("   butees du modele : {:+.0f} mm vers l'avant, {:+.0f} mm vers l'arriere (au crochet)".format(*amp))
    lost = d.case(0.0)
    j = int(np.argmin(abs(lost["T"][2:hi] - d.share))) + 2
    print("   aile lachee, patte tenue : pilote porte a {:.0f} mm, moment au pied {:.0f} N.m, cheville {:.0f} N, jeu {:.0f} mm ({})".format(d.hip(j), lost["M_b"][j], lost["S_a"][j], *P.clearance(*d.at(j)[:2])))
    vr.check(d, c, strict=False)                                             # limite levée par un câble de cheville unique, en boucle
    for nom, hip, _ in h.POSES[:4]:
        i = h.index(d, nom, hip)
        q_, p_, *_ = d.at(i)
        row = []
        for ro in range(0, 31, 3):
            pp = dict(p_)
            w = f.SWing(d, q_, ro)
            ext = w.arms(pp)
            row.append((f.wing_gap(q_, f.handles(w, pp), P.fem, (q_["trolley"], d.c["hook"][i])), max(ext.values())))
        c.true("{} : poignees et bras contre bras de la patte et filin, gite 0 a 30 deg".format(nom), min(v[0] for v in row) >= 15 and max(v[1] for v in row) < .97, "jeu mini {:.0f} mm, bras a {:.0%} au plus".format(min(v[0] for v in row), max(v[1] for v in row)))
    return d


def draw(ax, d, i, nom=""):
    from matplotlib.patches import Polygon
    keep = h.full
    h.full = full
    try:
        h.draw(ax, d, i, nom)
    finally:
        h.full = keep
    q = d.at(i)[0]
    for rib in d.pair.fem.edges()[1:]:
        ax.add_patch(Polygon(d.pair.fem.back(q, rib), fc="#222222", ec="none", zorder=4))
    ax.plot(*d.guide(q, np.linspace(math.degrees((d.c["free"][i] - d.free0) / d.r_arc), d.phi[1], 12)).T, color="#222222", lw=1.8, zorder=6)


def figures(d):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 4, figsize=(17, 7.2), sharey=True)
    for a, (nom, hip, _) in zip(ax, h.POSES):
        draw(a, d, h.index(d, nom, hip), nom.capitalize())
    fig.tight_layout()
    fig.savefig(os.path.join(k.OUT_DIR, "st30_poses.png"), dpi=95)
    plt.close(fig)


class SExtra(h.Extra):
    """Maquette : le filin roule sur la gorge = rotation autour du centre de l'arc, plus glissement R x angle (liaison couplée)."""
    comps = ("sa-pont", "sa-brin", "sa-filin", "sa-cardan", "sa-aile", "pi-tronc") + h.Extra.comps[5:]

    def __init__(self, d, i, roll):
        self.q, self.p, self.cg, self.h, self.gap, self.w, _ = full(d, i, roll)
        self.d, self.i, self.roll = d, i, roll
        self.y_ax = pq.Y_IN + d.pair.t + 12
        self.be = np.degrees(d.g.beta)
        self.top, self.low = max(2, d.index(s.STAND)), d.index(s.SQUAT)

    def phi(self, j):
        return math.degrees((self.d.c["free"][j] - self.d.free0) / self.d.r_arc)

    def bodies(self, sc, bar, pin, plate, p):
        q, d, w = self.q, self.d, self.w
        v3 = lambda a, y=0.0: np.array([a[0], y, a[1]], float)
        pair = d.pair

        def skip(name, *a, **kw):                                          # pièces du rail de st26, sans objet ici
            return None if name.startswith(("sa-femur-rail", "sa-brin")) else None
        # plaques, évidements, bourrelets, entretoises, pont, aile, pilote : mêmes corps que st26, sans rail ni chariot
        only = lambda fn: (lambda name, *a: None if name.startswith(("sa-femur-rail", "sa-brin")) else fn(name, *a))
        d.arc, keep = type("NoRail", (), {"rho": 100.0})(), d.arc
        pair.ends = [np.zeros(2), np.array([1.0, 0.0])]
        super().bodies(sc, only(bar), only(pin), only(plate), p)
        d.arc = keep
        for j, rib in enumerate(pair.fem.edges()[1:]):                     # bourrelet de la langue, côté torse
            for x, y in (("g", 1), ("d", -1)):
                plate("sa-femur-bourrelet-l{}-{}".format(j, x), pair.fem.back(q, rib), y * (pq.Y_IN + pq.PAD / 2), pq.PAD)
        for j, at in enumerate(pair.tongue):
            pin("sa-femur-entretoise-l{}".format(j), v3(pair.fem.back(q, at)), -pq.Y_IN, pq.Y_IN, 16)
        # gorge : fond et deux joues
        a = d.ang0 + np.radians(np.linspace(*d.phi, 40))
        ring = lambda o: list(d.back(q, d.C_f - (d.r_arc - o) * np.column_stack([-(-np.cos(a)), -np.sin(a)])))
        plate("sa-femur-gorge-fond", ring(4.6) + ring(16.0)[::-1], 0, 24)
        for x, y in (("g", 9.0), ("d", -9.0)):
            plate("sa-femur-gorge-joue-" + x, ring(-8.0) + ring(4.6)[::-1], y, 6)
        for j, y in enumerate((-1, 1)):                                    # gorge tenue par ses équerres sur les plaques
            pin("sa-femur-attache-{}".format("dg"[j]), v3(q["J"]) + np.array([0, y * 49.5, 0]), -30.5, 30.5, 16)
        pts = d.guide(q, np.linspace(self.phi(self.i) + .6, d.phi[1], 9))
        for j, (u, v) in enumerate(zip(pts[:-1], pts[1:])):
            bar("sa-femur-filin-{}".format(j), v3(u), v3(v), 7)
        pin("sa-brin-contact", v3(q["trolley"]), -5, 5, 8)
        bar("sa-filin-corde", v3(q["trolley"]), v3(self.h), 8)
        sc.call("solid.sphere", name="sa-cardan-bille-sph", body_name="sa-cardan-bille", center=[float(x) for x in w.J], diameter=40, operation="new") if False else None

    def joints(self, sc, joint):
        q, m, d = self.q, self.p, self.d
        Y, X = (0, 1, 0), (1, 0, 0)
        fl = lambda a: tuple(float(x) for x in a)
        e = np.array([math.sin(d.als), math.cos(d.als)])
        C = d.back(q, d.C_f)
        made = []

        def redirect(kind, name, a, b, at, zz, x):
            """Mêmes liaisons que st26, sauf le filin (arc de la gorge) et l'aile (sur le bras)."""
            if name == "sa-rail":
                made.append(joint("revolute", "sa-roulage", "sa-femur", "sa-brin", (C[0], 0.0, C[1]), Y, X))
                r = joint("slider", "sa-enroule", "sa-brin", "sa-filin", (q["trolley"][0], 0.0, q["trolley"][1]), fl((-e[0], 0, -e[1])), Y)
                return r
            if name == "pi-crochet":
                a = "sa-filin"
            if name == "sa-aile-tangage":
                a = "sa-femur"
            return joint(kind, name, a, b, at, zz, x)
        out = super().joints(sc, redirect)
        out["conflicts"] += [y for r in made for y in r.get("conflicts") or []]
        return out

    def couple(self, sc):
        call = sc.call

        class Tap:
            """Laisse passer les limites de st26 sauf celles du rail."""
            @staticmethod
            def call(cmd, **kw):
                return None if kw.get("joint") == "sa-rail" else call(cmd, **kw)
        self.d.arc.lo, self.d.arc.hi = 0.0, 0.0
        super().couple(Tap)
        d, cur = self.d, self.phi(self.i)
        call("joint.motion_link", a="sa-roulage", b="sa-enroule", ratio=d.r_arc * math.pi / 180)
        call("joint.limits", joint="sa-roulage", min=ROLL_PLAY[0] - cur, max=ROLL_PLAY[1] - cur)
        tw = [self.path(j)["sa-aile-tangage"] for j in range(self.top, self.low, 6)]
        call("joint.limits", joint="sa-aile-tangage", min=min(tw) - 15.0, max=max(tw) + 15.0)

    def meta(self, j):
        return math.degrees(math.atan2(*self.d.pose(j)["A"]))

    def path(self, j):
        d = self.d
        fem = lambda i: math.degrees(d.fem_angle(d.pose(i)))
        return {"sa-cheville": self.be[j] - self.be[self.i], "sa-pointe": self.meta(j) - self.meta(self.i), "sa-roulage": self.phi(j) - self.phi(self.i), "sa-aile-tangage": fem(self.i) - fem(j)}

    def check(self, sc, c, nom):
        d = self.d
        seq = list(np.linspace(self.i, self.low, 13).astype(int)) + list(np.linspace(self.low, self.top, 17).astype(int))[1:] + list(np.linspace(self.top, self.i, 5).astype(int))[1:]
        keys = {n: [[a, float(self.path(j).get(n, 0))] for a, j in enumerate(seq)] for n in ("sa-cheville", "sa-pointe", "sa-roulage", "sa-Z", "sa-aile-tangage", "sa-aile-gite")}
        sc.call("motion.study", name="flexion-detente", steps=len(seq) - 1, keys=[{"joint": n, "points": v} for n, v in keys.items()])
        back = sc.call("edit.checkpoint")["checkpoint"]

        def where(occ, at):
            w = np.array(sc.call("occurrence.properties", occurrence=occ + ":1")["placement"]["world"]["matrix"], float)
            return (w[:3, :3] @ np.array([at[0], 0, at[1]], float) + w[:3, 3])[[0, 2]]
        worst = 0.0
        for a in (12, 28, len(seq) - 1):
            sc.call("motion.play", study="flexion-detente", step=a)
            j = seq[a]
            want = d.pose(j)
            for occ, was, now in (("sa-haut", self.q["K"], want["K"]), ("sa-femur", self.q["T"], want["T"]), ("sa-femur", self.q["J"], d.back(want, d.J_f)), ("sa-filin", self.h, d.c["hook"][j])):
                worst = max(worst, float(np.linalg.norm(where(occ, was) - now)))
        c.true("{} : modele = etude (genou, bras, attache de l'aile, crochet du filin)".format(nom), worst < 0.5, "ecart maxi {:.3f} mm".format(worst))
        for v, want in ((-90, ROLL_PLAY[0]), (90, ROLL_PLAY[1])):
            sc.call("joint.drive", joint="sa-roulage", value=v)
            got = {q["name"]: q["values"][0]["value"] for q in sc.call("joint.list")["joints"] if q["name"] in ("sa-roulage", "sa-enroule")}
            c.near("{} : butee du balancement {} (deg)".format(nom, "avant" if v < 0 else "arriere"), got["sa-roulage"], want - self.phi(self.i), .05)
            c.near("{} : filin enroule d'autant (mm)".format(nom), got["sa-enroule"], got["sa-roulage"] * d.r_arc * math.pi / 180, .1)
            sc.call("joint.drive", joint="sa-roulage", value=0)
        sc.call("edit.restore_checkpoint", checkpoint=back)
        c.true("{} : retour a la pose enregistree".format(nom), max(float(np.linalg.norm(where(o, (0, 0)))) for o in ("sa-aile", "pi-tronc", "pi-pied-g", "pi-pied-d")) < 0.01)

    def allowed(self, a, b):
        if super().allowed(a, b):
            return True
        x = {a, b}
        has = lambda *n: all(any(v.startswith(m) for v in x) for m in n)
        return has("sa-filin-corde", "sa-brin-contact") or has("sa-filin-corde", "pi-tronc-boucle") or has("sa-filin-corde", "sa-femur-gorge") or has("sa-filin-corde", "sa-femur-filin") or has("sa-brin-contact", "sa-femur-gorge") \
            or has("sa-brin-contact", "sa-femur-filin") or has("sa-cardan-bille", "sa-femur-attache") or has("sa-cardan-bille", "sa-aile-bome")

    def colours(self, sc, dw):
        super().colours(sc, dw)
        b = list(dw.bodies(sc))
        sc.call("appearance.assign", bodies=[x for x in b if x.startswith(("sa-filin", "sa-femur-filin"))], color="#222222", name="sa-c-filin")
        sc.call("appearance.assign", bodies=[x for x in b if x.startswith("sa-femur-gorge")], color="#E07A1F", name="sa-c-gorge")


def course(part, parts):
    """Rejoue le mouvement de la maquette pas à pas ; collisions non voulues."""
    import dw_common as dw
    bad, n, x = {}, 0, SExtra.__new__(SExtra)
    with dw.sc.headless(design=None, allow_paths=[k.OUT_DIR]) as d:
        d.call("doc.open", path=OUT)
        names = list(dw.bodies(d))
        for step in range(part, 33, parts):
            d.call("motion.play", study="flexion-detente", step=step)
            r = d.call("inspect.interference", bodies=names, against="*", skip_within="occurrence", limit=300)
            for i in r["interferences"]:
                if not t.allowed_pair(i["a"], i["b"], x):
                    bad.setdefault(" / ".join(sorted((i["a"], i["b"]))), []).append(step)
            if r.get("truncated"):
                bad.setdefault("calcul tronque", []).append(step)
            n += 1
    print("   mouvement complet, part {} : {} pas sans collision".format(part, n) if not bad else "ECART mouvement, part {} : {}".format(part, bad))


def main(argv):
    if "--course" in argv:
        course(int(argv[-2]), int(argv[-1]))
        return 0
    c = k.Checks()
    d = report(c)
    if "--figures" in argv:
        figures(d)
    if "--maquette" in argv:
        only = argv[argv.index("--maquette") + 1]
        nom, hip, roll = [v for v in h.POSES if v[0] == only][0]
        i = h.index(d, nom, hip)
        x = SExtra(d, i, roll)
        t.model(d.g, c, nom, float(d.g.h[i]), x.q["tilt"], True, True, extra=x, out=OUT if nom == "croisiere" else OUT.replace(".sc", "-{}.sc".format(nom)), tag="st30")
    print("st30_bras_s : {} controles, {} ecart(s) {}".format(c.n, len(c.bad), "; ".join(c.bad)))
    return 1 if c.bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
