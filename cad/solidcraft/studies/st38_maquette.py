# DirtWing — étude st38 : pied de mât qui se couche seulement après du lacet, berceau d'assise, calles de pied ouvertes.
# Usage : py -3.13 st38_maquette.py <pilote|couchee>    -> model/theoric/siege-au-pres.sc (avec pilote), siege-au-pres-couchee.sc (sans, 20 deg de lacet, 30 de gîte)
# Verrou : deux galets sous la fourche, un de chaque côté, posés sur une couronne FIXE. Pied droit : bloqué. De 10 à 20 deg de lacet la couronne s'abaisse.
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..")]
import dw_common as dw          # noqa: E402
import st23_siege_kangourou as k                 # noqa: E402
import st26_core as s           # noqa: E402
import st31_core as c           # noqa: E402
import st31_mannequin as hm     # noqa: E402
import st31_maquette as M       # noqa: E402
import st31_pied_contraint as r3                 # noqa: E402

YAW, ROLL, FREE = 20.0, 30.0, 10.0                                        # décision de Steven : lacet, gîte, lacet où le verrou commence à s'ouvrir
SOFT = 5.0                                                                # [H] au-delà, rampe de pente constante : le rappel ne grandit plus
Y_G, H_G, R_G = 62.0, 12.0, 6.0                                           # [H] galet : écart à l'axe, hauteur au-dessus de l'axe de gîte, rayon (mm)
TUBE = 50.0                                                               # [H] deux appuis de hanche séparés, tube 50 x 3, alu 7075
CRADLE = ((-54, 85, 323), (-500, 325, 50), (-960, 325, -150), (-870, 325, -380), (-830, 212, -380))      # repère du fémur (n, y, f) : st38_appuis.py ; ouvert au milieu
FEET = {"l": (-40.0, 175.0, -15.0), "r": (-540.0, -215.0, -90.0)}
NEAR = (200.0, 60.0)                                                      # cheville au près ; une seule calle centrale pour les deux pieds


def lift(yaw):
    a = np.abs(np.asarray(yaw, float))
    return np.where(a < SOFT, 6 * (a / 10) ** 2, 6 * (SOFT / 10) ** 2 + 2 * 6 * SOFT / 100 * (a - SOFT))


def free_roll(yaw):
    """Gîte permise (deg) par le verrou."""
    return ROLL * np.clip((np.abs(np.asarray(yaw, float)) - FREE) / (YAW - FREE), 0, 1)


def crown():
    """Dessus de la couronne (x, z), enveloppe du galet qui descend ; symétrique."""
    y = np.concatenate([np.linspace(-YAW - 5, YAW + 5, 1001)])
    g = np.radians(free_roll(y))
    R = Y_G * np.cos(g) + H_G * np.sin(g)
    px, pz = R * np.sin(np.radians(y)), M.Z_ROLL - Y_G * np.sin(g) + H_G * np.cos(g) + lift(y)
    x = np.linspace(-26, 26, 105)
    d = np.abs(x[:, None] - px[None])
    z = np.where(d < R_G, pz[None] - np.sqrt(np.maximum(R_G ** 2 - d ** 2, 0)), 1e9).min(1)
    return x, z - .1                                                      # 0,1 mm de jeu


def foot_hook(name, ank, toe, wide, bar, ball, z0):
    """Calle ouverte : arceau par-dessus l'avant du pied, talon libre."""
    e, D = np.array([math.cos(math.radians(toe)), math.sin(math.radians(toe)), 0]), s.DECK
    n, o = np.array([-e[1], e[0], 0]), np.array([ank[0], ank[1], D]) + 115 * e
    u = np.array([0, 0, 1.0])
    pts = [o + n * wide / 2 + z0 * u, o + n * wide / 2 + 78 * u, o + n * (wide / 2 - 26) + 101 * u, o - n * (wide / 2 - 26) + 101 * u, o - n * wide / 2 + 78 * u, o - n * wide / 2 + z0 * u]
    for j, (a, b) in enumerate(zip(pts[:-1], pts[1:])):
        bar("{}-arceau{}".format(name, j), a, b, 12)
        if j:
            ball("{}-coude{}".format(name, j), a, 12)


def extra(d, st, q, bar, plate, across, ball, board):
    x, z = crown()
    for n, y in (("g", 1), ("d", -1)):
        plate("sa-pied-couronne-" + n, [(-26, -182), (26, -182)] + list(zip(x[::-1], z[::-1])), y * 62, 14)
        across("sa-pied-console-" + n, [(y * v[0], v[1]) for v in ((23, -196), (55, -182), (55, -152), (23, -152))], -16, 16)
        at = np.array([0, y * Y_G, M.Z_ROLL + H_G])
        bar("sa-noix-verrou-tige-" + n, at, (0, y * Y_G, -48), 9)
        ball("sa-noix-verrou-galet-" + n, at, 2 * R_G)
    if CRADLE:                                                            # st39 s'en passe
        w = [np.append(st.to_world(q, (v[0], v[2])), v[1])[[0, 2, 1]] for v in CRADLE]
        for n, y in (("g", 1), ("d", -1)):
            p = [v * [1, y, 1] for v in w]
            for j, (a, b) in enumerate(zip(p[:-1], p[1:])):
                bar("sa-femur-berceau-{}{}".format(n, j), a, b, TUBE)
                if j:
                    ball("sa-femur-berceau-coude-{}{}".format(n, j), a, TUBE)
            ball("sa-femur-berceau-coude-{}4".format(n), p[-1], TUBE)          # bout rond : le pilote sort en reculant entre les deux
    if board:                                                             # supports de principe : ceux de Gaspard feront foi
        D = s.DECK
        for n, y in (("g", 1), ("d", -1)):
            fx, rx = (FEET["l"][0], y * FEET["l"][1], y * FEET["l"][2]), (FEET["r"][0], y * abs(FEET["r"][1]), y * 90.0)
            foot_hook("sa-pont-calle-av-" + n, fx, fx[2], 116, bar, ball, -4)
            foot_hook("sa-pont-calle-ar-" + n, rx, rx[2], 116, bar, ball, -4)
            plate("sa-pont-calle-talon-" + n, [(-600, D - 4), (-480, D - 4), (-480, D + 40), (-600, D + 40)], y * 130, 6)      # le pied ne glisse pas vers la roue (demande de Gaspard)
            plate("sa-pont-console-av-" + n, [(-150, D - 14), (240, D - 14), (240, D), (-150, D)], y * 226, 90)
            plate("sa-pont-console-ar-" + n, [(-660, D - 14), (-420, D - 14), (-420, D), (-660, D)], y * 320, 280)
        foot_hook("sa-pont-calle-pres", (NEAR[0], 0.0), 0.0, 180, bar, ball, -4)


def checks_static(ck):
    S = 5241.0
    tq = lambda y: S * float(lift(y + .01) - lift(y - .01)) / math.radians(.02) / 1e3
    ck.true("rappel de lacet adouci", max(tq(v) for v in (2.5, 5, 10, 15, 19)) < 185, "siege bas {:.0f} N.m de 5 a 20 deg, soit {:.0f} N au bassin (avant : 729 N a 10 deg)".format(tq(12), tq(12) / .494))
    F = 300e3 / Y_G * 2                                                   # [H] couple de gîte bloqué 300 N.m, choc x2
    arm, h = 62 - 27, 34.0
    ck.true("verrou resiste (alu 7075)", F * arm * 6 / (32 * h * h) < 250, "galet {:.1f} kN, console {:.0f} MPa".format(F / 1e3, F * arm * 6 / (32 * h * h)))
    W = lambda de, e: math.pi * (de ** 4 - (de - 2 * e) ** 4) / 32 / de
    a = c.W * 820 * 2 / W(TUBE, 3.0)                                      # pilote assis de tout son poids sur UN appui, choc x2
    side = 750 * 900 / W(TUBE, 3.0)
    ck.true("appui de hanche resiste, un seul charge (alu 7075, 500 MPa)", a + side < 460, "assis {:.0f} MPa + pousse de cote {:.0f}".format(a, side))
    ck.true("passage libre entre les appuis", 2 * (CRADLE[-1][1] - TUBE / 2) > 360, "{:.0f} mm, bassin de 360 de face".format(2 * (CRADLE[-1][1] - TUBE / 2)))


def limit_roll(d, ck, nom, names):
    """Cherche par collision la gîte réellement permise par la couronne, à chaque lacet."""
    foot, nut = [n for n in names if n.startswith("sa-pied") and "cable" not in n], [n for n in names if n.startswith("sa-noix") and "cable" not in n and n != "sa-noix-came"]

    def hits():
        r = d.call("inspect.interference", bodies=nut, against=foot, limit=50)
        return [w for w in r["interferences"] if float(w.get("volume_mm3", w.get("volume", 1)) or 0) > .05]
    res = []
    for y in (0, 5, 10, 13, 16, 20, -10, -16, -20):
        for sg in (1, -1):
            d.call("joint.drive", joint="sa-gite", value=0.0)
            d.call("joint.drive", joint="sa-lacet", value=float(y))
            want = float(free_roll(y))
            d.call("joint.drive", joint="sa-gite", value=sg * max(want - .5, 0.0))
            low = hits()
            over = None
            if want < ROLL:
                d.call("joint.drive", joint="sa-gite", value=sg * (want + (5.0 if abs(y) == 10 else 2.5)))       # à 10 deg le galet bute sur l'arête : 3 à 5 deg de jeu
                over = bool(hits())
            res.append((y, sg, not low, over, str(low)[:200]))
            d.call("joint.drive", joint="sa-gite", value=0.0)
    ck.true(nom + " : verrou libre jusqu'a la gite prevue", all(w[2] for w in res), str([w for w in res if not w[2]])[:600])
    ck.true(nom + " : verrou bloque au-dela (2,5 deg ; 5 deg au seuil)", all(w[3] is not False for w in res), str([w[:2] for w in res if w[3] is False]))
    d.call("joint.drive", joint="sa-lacet", value=0.0)


COL = (("calle", ("sa-pont-calle",), "#C8322B"), ("cons", ("sa-pont-console",), "#C9A36A"), ("berc", ("sa-femur-berceau",), "#6A3FB5"), ("couronne", ("sa-pied-couronne", "sa-pied-console"), "#1F6FC4"), ("verrou", ("sa-noix-verrou",), "#F2B21B"))


def paint(d, names):
    for n, pre, col in COL:
        b = [x for x in names if x.startswith(pre)]
        if b:
            d.call("appearance.assign", bodies=b, color=col, name="sa-d-" + n)


def shots(d, nom, views):
    for vue, at, yaw, pitch, dist in views:
        d.tool("screenshot", path=os.path.join(k.OUT_DIR, "{}_{}_{}.png".format(M.TAG, nom, vue)), source="model", width=1000, height=1000, camera={"target": at, "yaw": yaw, "pitch": pitch, "distance": dist})


def check_lie(d, ck, nom, st, i, R, wheel, span):
    names = list(dw.bodies(d))
    paint(d, names)
    limit_roll(d, ck, nom, names)
    pts = [(0, 0, 0), (1, -10, 0), (2, -20, 0), (3, -20, 28), (4, -20, 0), (5, -20, -28), (6, -20, 0), (7, 0, 0), (8, 20, 0), (9, 20, 28), (10, 20, -28), (11, 20, 0), (12, 0, 0)]
    d.call("motion.study", name="verrou", steps=12, keys=[{"joint": "sa-lacet", "points": [[a, float(b)] for a, b, _ in pts]}, {"joint": "sa-gite", "points": [[a, float(w)] for a, _, w in pts]}])
    for y, g in ((-20, 29.5), (-20, -29.5)):
        for j, seat in ((i, "croisiere"), (60, "bas")):
            for n, v in (("sa-gite", 0), ("sa-lacet", y), ("sa-cheville", R[0, j]), ("sa-bascule", -R[3, j]), ("sa-aile-tangage", -R[2, j]), ("sa-gite", g)):
                d.call("joint.drive", joint=n, value=float(v))
            hit = M.clash(d)
            low = min(b["bbox"]["min"][2] for n, b in dw.bodies(d).items() if n.startswith("sa-aile")) - M.GROUND
            ck.true("{} : lacet {}, gite {:+.0f}, siege {} : aucune collision".format(nom, y, g, seat), not hit, "; ".join(hit)[:700])
            ck.true("{} : bout d'aile au-dessus du sol, siege {}".format(nom, seat), low > 310, "{:.0f} mm, planche descendant de 310 mm roue a 65 %".format(low))
    for g in (29.5, 45.0):                                                # rappel : que donnerait 45 deg ?
        d.call("joint.drive", joint="sa-gite", value=0.0)
        d.call("joint.limits", joint="sa-gite", index=0, min=-46.0, max=46.0)
        d.call("joint.drive", joint="sa-gite", value=g)
        v = [w["values"][0]["value"] for w in d.call("joint.list")["joints"] if w["name"] == "sa-gite"][0]
        low = min(b["bbox"]["min"][2] for n, b in dw.bodies(d).items() if n.startswith("sa-aile")) - M.GROUND
        print("   siege bas, gite lue {:.1f} deg : bout d'aile a {:.0f} mm du sol, {:.0f} roue a 65 %".format(v, low, low - 310))
    d.call("joint.drive", joint="sa-gite", value=0.0)
    d.call("joint.limits", joint="sa-gite", index=0, min=-ROLL, max=ROLL)
    for n, v in (("sa-gite", 0), ("sa-cheville", 0), ("sa-bascule", 0), ("sa-aile-tangage", 0), ("sa-gite", 29.5)):
        d.call("joint.drive", joint=n, value=float(v))
    shots(d, nom, (("face", [0, 0, 500], 0.05, .1, 6500), ("", [0, 0, 500], -.9, .2, 6500), ("verrou", [0, 0, -110], -1.0, .35, 520)))


def check_man(d, ck, nom, st, i, R, wheel, span):
    names = list(dw.bodies(d))
    paint(d, names)
    hit = M.clash(d)
    ck.true(nom + " : aucune collision", not hit, "; ".join(hit)[:1500])
    seq = [(n, {a: b for a, b in v.items() if a in M.JOINTS and a != "sa-aile-gite"}) for n, v in M.program(st, i, R, wheel, span) if n in ("depart", "descente", "remontee", "saut, roue", "retour")]
    last, keys = {}, {n: [] for n in M.JOINTS if n != "sa-aile-gite"}
    for a, (_, v) in enumerate(seq):
        last.update(v)
        for n in keys:
            keys[n].append([a, float(last.get(n, 0.0))])
    d.call("motion.study", name="mouvement", steps=len(seq) - 1, keys=[{"joint": n, "points": v} for n, v in keys.items()] + [{"joint": "pi-prise-" + n, "index": 1, "points": [[0, 0.0], [len(seq) - 1, 0.0]]} for n in "gd"])
    cp = d.call("edit.checkpoint")["checkpoint"]
    new = [n for n in names if n.startswith(("sa-femur-berceau", "sa-pont-calle", "sa-pont-console", "sa-pied-co", "sa-noix-verrou"))]
    for a in range(1, 28):                                                # descente, remontée, roue à fond : les pièces nouvelles contre tout
        d.call("motion.play", study="mouvement", step=a)
        if a % 3 == 0 or a in (25, 26):
            r = d.call("inspect.interference", bodies=new, against=names, skip_within="occurrence", limit=200)
            h = sorted({"{} / {}".format(*sorted((w["a"], w["b"]))) for w in r["interferences"] if not M.allowed(w["a"], w["b"])})
            ck.true("{} : pas {} ({}), pieces nouvelles libres".format(nom, a, seq[a][0]), not h, "; ".join(h)[:600])
        if a == 9:
            shots(d, nom, (("bas", [-200, 0, 300], -1.2, .2, 2600),))
    d.call("edit.restore_checkpoint", checkpoint=cp)
    shots(d, nom, (("", [-100, 0, 600], -.95, .15, 5200), ("berceau", [-450, 0, 450], 2.3, .3, 2200), ("calles", [-150, 0, -200], -.9, .75, 2200), ("profil", [-150, 0, 500], -math.pi / 2, .05, 3600)))


def main(nom):
    r3.lift = lift
    M.YAW_MAX, M.ROLL_MAX, M.WING_ROLL, M.LIE = YAW, ROLL, 0.0, ROLL
    M.X_RAMP, M.W_RAMP, M.A_LAW = 22.0, 34.0, 24.0
    M.TAG, M.EXTRA = "st38", extra
    M.OUT = os.path.join(k.OUT_DIR, "siege-au-pres.sc")
    hm.STANCE.update(FEET)
    hm.TOE.update({z: math.radians(v[2]) for z, v in FEET.items()})
    ck = dw.Checks()
    checks_static(ck)
    M.CHECK = check_man if nom == "pilote" else check_lie
    M.build("croisiere" if nom == "pilote" else "couchee", ck, shot=False, save="--sans" not in sys.argv)
    print("st38_maquette {} : {} controles, {} ecart(s)".format(nom, ck.count, len(ck.failures)))
    return len(ck.failures)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
