# DirtWing — étude st39 : barre d'assise rigide façon tire-fesse à la place du filin et du harnais ; cale-cuisse qui bascule d'un bord à l'autre.
# Usage : py -3.13 st39_maquette.py <pilote|nue>   -> model/theoric/siege-tire-fesse.sc ; « nue » essaie la bascule de la cale sans pilote (rien d'enregistré)
# La barre pend à un axe du bras supérieur (tangage libre). L'axe est au point moyen où le filin quittait la gorge : même ligne de force à 1 mm près.
# Première ébauche demandée par Steven le 2026-12-26 ; toutes les cotes de l'assise et de la cale sont des hypothèses.
import math
import os
import sys

import numpy as np

import st38_maquette as L        # verrou, rampe adoucie, calles
from st38_maquette import M, c, dw, hm, k, r3, s    # noqa: F401

HINGE = np.array([-662.0, 384.0])                                         # repère du fémur
D_POLE, FORK = 40.0, 330.0                                                # tube 40 x 3 ; longueur de la chape qui enjambe la langue
DOWN, OUT, SEAT_R, SEAT_TH = 127.0, 38.0, 62.0, 24.0                      # nœud sous l'axe des hanches ; avancée du pivot de cale ; selle
SEAT_D = 190.0                                                            # centre de la selle, de la barre vers l'arrière du pilote
ARC = ((0, -43), (200, -43), (285, -15), (306, 62), (306, 140))  # cale : (côté, hauteur depuis le nœud), ouverte en haut
FACE = math.radians(45.0)


def geo(st, q, i, m):
    H = st.to_world(q, HINGE)
    t, h = np.asarray(st.p["tan"][i]), np.asarray(st.p["hook"][i])
    e = (t - h) / np.linalg.norm(t - h)
    N = H - (H[1] - (m["hip"][2] - DOWN)) / e[1] * e
    v = lambda a, y=0.0: np.array([a[0], y, a[1]], float)
    return v(H), v(e), v(N), v(N) + [OUT, 0, 0], np.array([-math.cos(FACE), math.sin(FACE), 0])


def extra(d, st, q, bar, plate, across, ball, board):
    keep, L.CRADLE = L.CRADLE, None
    L.extra(d, st, q, bar, plate, across, ball, board)
    L.CRADLE = keep
    i = int(np.argmin(abs(st.p["hip"] - M.POSES["croisiere"][0])))
    m, _, _ = st.rider(i)
    H, e, N, P, u = geo(st, q, i, m)
    Y, Z = np.array([0, 1.0, 0]), np.array([0, 0, 1.0])
    bar("sa-femur-axe-barre", H - 38 * Y, H + 38 * Y, 16)
    for n, y in (("g", 1), ("d", -1)):
        bar("sa-barre-chape-" + n, H + y * 31 * Y + 12 * e, H + y * 31 * Y - FORK * e, 14)
        d.call("solid.cylinder", base=[float(w) for w in H + y * 31 * Y - 7 * Y], axis=[0, 1, 0], diameter=34, height=14, operation="join", targets=["sa-barre-chape-" + n], name="sa-barre-oeil-" + n)
        d.call("solid.cylinder", base=[float(w) for w in H + y * 31 * Y - 8 * Y], axis=[0, 1, 0], diameter=16, height=16, operation="cut", targets=["sa-barre-chape-" + n], name="sa-barre-alesage-" + n)
    bar("sa-barre-traverse", H - FORK * e - 40 * Y, H - FORK * e + 40 * Y, 30)
    bar("sa-barre-tube", H - FORK * e, N, D_POLE)
    ball("sa-barre-noeud", N, D_POLE + 6)
    bar("sa-barre-bec", N, P, 28)
    bar("sa-barre-pivot", P + 14 * Z, P - 27 * Z, 24)
    C = N + SEAT_D * u
    top = m["hip"][2] - 97 - N[2]                                         # dessus de selle sous le bassin
    # la selle tourne librement autour du noeud de la barre
    bar("sa-selle-bras", N + 12 * u - 14 * Z + 14 * u, C + (top - SEAT_TH - 18) * Z, 22)
    bar("sa-selle-pied", C + (top - SEAT_TH - 18) * Z, C + (top - SEAT_TH) * Z, 30)
    bar("sa-selle-coussin", C + (top - SEAT_TH) * Z, C + top * Z, 2 * SEAT_R)
    for j, (a, b) in enumerate(zip(ARC[:-1], ARC[1:])):
        a_, b_ = (P + [0, w[0], w[1]] for w in (a, b))
        bar("sa-cale-arc{}".format(j), a_, b_, 24)
        if j:
            ball("sa-cale-coude{}".format(j), a_, 24)
    bar("sa-cale-moyeu", P - 28 * Z, P - 56 * Z, 32)
    ball("sa-cale-bout", P + [0, *ARC[-1]], 24)
    bar("sa-cale-mousse", P + [-50, ARC[-1][0] - 3, 80], P + [50, ARC[-1][0] - 3, 80], 40)


def joints(st, q, i, m, joint, phi):
    H, e, N, P, u = geo(st, q, i, m)
    X, Y, Z = [1, 0, 0], [0, 1, 0], [0, 0, 1]
    joint("revolute", "sa-barre-tangage", "sa-femur", "sa-barre", H, Y, X, (-9.5 - phi, 16.0 - phi))
    joint("revolute", "sa-selle-pivot", "sa-barre", "sa-selle", N, Z, X, (-95, 5))      # suit le bassin : 0 pied gauche devant, -90 pied droit devant
    joint("revolute", "sa-cale-bord", "sa-barre", "sa-cale", P, Z, X, (-180, 180))


def static(ck):
    W = lambda de, t: math.pi * (de ** 4 - (de - 2 * t) ** 4) / 32 / de
    torque = 5241.0 * 2 * 6 * L.SOFT / 100 / math.radians(1) / 1e3
    F = torque / .356
    st_ = F * 760 * 2 / W(D_POLE, 3.0) + c.W * SEAT_D * 2 / W(D_POLE, 3.0)
    ck.true("barre resiste (alu 7075, 500 MPa)", st_ < 460, "cuisse {:.0f} N au pire pour tourner le mat, barre {:.0f} MPa, choc x2".format(F, st_))
    arc = F * 290 / W(24.0, 2.5)
    ck.true("cale-cuisse resiste", arc < 460, "{:.0f} MPa a sa racine, tube 24 x 2,5, sans choc".format(arc))


def line_check(ck, st):
    p, out, wheel = st.p, [], []
    for i in range(0, 61, 5):
        f, t, h = p["fem"][i], p["tan"][i], p["hook"][i]
        e = (t - h) / np.linalg.norm(t - h)
        H = p["K"][i] + HINGE[0] * np.array([f[1], -f[0]]) + HINGE[1] * f
        out.append((abs((H - h)[0] * e[1] - (H - h)[1] * e[0]), float(np.linalg.norm(H - h))))
        hip = c.rider(p, i)["hip"]
        z = hip[2] - DOWN
        N = H - (H[1] - z) / e[1] * e
        pts = np.array([N + [w, -18 - 20 * (w < 0)] for w in (-200, -120)] + [N + [w, -56] for w in (20, OUT, 56)])
        wheel.append((p["hip"][i], max([w for w in np.linspace(0, .65, 66) if (np.linalg.norm(pts - c.axle(w), axis=1) - c.WHEEL_R > 5).all()] or [0])))
    off, ln = np.array(out).T
    ck.true("meme ligne de force que le filin", off.max() < 3 and np.ptp(ln) < 4, "ecart {:.1f} mm, longueur a {:.1f} mm pres".format(off.max(), np.ptp(ln)))
    print("   roue permise par l'assise : " + ", ".join("hanches {:.0f} : {:.0f} %".format(a, 100 * b) for a, b in wheel))


def check(d, ck, nom, st, i, R, wheel, span):
    names = [n for n in dw.bodies(d) if not n.startswith("pi-crochet")]      # pi-crochet : points de calcul du tronc, pas des pièces
    L.paint(d, names)
    for n, pre, col in (("barre", "sa-barre", "#6A3FB5"), ("selle", "sa-selle", "#6A3FB5"), ("cale", "sa-cale", "#E0218A")):
        d.call("appearance.assign", bodies=[x for x in names if x.startswith(pre)], color=col, name="sa-e-" + n)
    hit = M.clash(d, names)
    ck.true(nom + " : aucune collision", not hit, "; ".join(hit)[:1500])
    new = [n for n in names if n.startswith(("sa-barre", "sa-selle", "sa-cale", "sa-femur-axe-barre"))]
    ph = np.degrees((st.p["free"] - c.FREE) / c.R_ARC)
    if nom == "couchee":                                                  # sans pilote : la cale passe d'un bord à l'autre
        res = {}
        for sg in (1, -1):
            for a in range(0, 181, 15):
                d.call("joint.drive", joint="sa-cale-bord", value=float(sg * a))
                r = d.call("inspect.interference", bodies=[n for n in new if "cale" in n], against=names, skip_within="occurrence", limit=100)
                h = sorted({"{} / {}".format(*sorted((w["a"], w["b"]))) for w in r["interferences"]})
                if h:
                    res["{:+d}".format(sg * a)] = h
        for s_ in "+-":
            print("   bascule sens {} : {}".format(s_, {a: h[:3] for a, h in res.items() if a[0] == s_} or "libre"))
        ck.true("cale : un sens de bascule est libre", any(not any(q.startswith(s_) for q in res) for s_ in "+-"))
        return
    seq = []
    for n, v in M.program(st, i, R, wheel, span):
        if n in ("depart", "descente", "remontee", "saut, roue", "retour"):
            v = {{"sa-roulage": "sa-barre-tangage", "pi-appui-d": "pi-leve-d"}.get(a, a): b for a, b in v.items() if a not in ("sa-aile-gite", "sa-devers")}
            seq.append((n, v))
    last, keys = {}, {n: [] for n in seq[0][1]}
    for a, (_, v) in enumerate(seq):
        last.update(v)
        for n in keys:
            keys[n].append([a, float(last.get(n, 0.0))])
    d.call("motion.study", name="mouvement", steps=len(seq) - 1, keys=[{"joint": n, "points": v} for n, v in keys.items()] + [{"joint": "pi-prise-" + n, "index": 1, "points": [[0, 0.0], [len(seq) - 1, 0.0]]} for n in "gd"])
    cp = d.call("edit.checkpoint")["checkpoint"]
    for a in range(1, 28):
        d.call("motion.play", study="mouvement", step=a)
        if a % 3 == 0 or a in (25, 26):
            r = d.call("inspect.interference", bodies=new, against=names, skip_within="occurrence", limit=200)
            h = sorted({"{} / {}".format(*sorted((w["a"], w["b"]))) for w in r["interferences"] if not M.allowed(w["a"], w["b"])})
            hard = [w for w in h if not any(x in w for x in ("coussin", "mousse"))]      # la mousse épouse la cuisse et le bassin
            ck.true("{} : pas {} ({})".format(nom, a, seq[a][0]), not hard, "; ".join(hard)[:500] + (" ; mousse : " + "; ".join(w for w in h if w not in hard) if h != hard else ""))
        if a == 9:
            L.shots(d, "tf", (("bas", [-250, 0, 200], -1.2, .2, 2400),))
    d.call("edit.restore_checkpoint", checkpoint=cp)
    L.shots(d, "tf", (("ensemble", [-100, 0, 600], -.95, .15, 5200), ("assise", [-400, 60, 560], .9, .3, 2000), ("devant", [-400, 60, 600], -.6, .1, 2000), ("gauche", [-300, 0, 650], math.pi / 2, .08, 2600)))


def main(nom):
    r3.lift = L.lift
    M.YAW_MAX, M.ROLL_MAX, M.WING_ROLL, M.LIE = L.YAW, L.ROLL, 0.0, L.ROLL
    M.X_RAMP, M.W_RAMP, M.A_LAW = 22.0, 34.0, 24.0
    M.TAG, M.EXTRA, M.POLE, M.CHECK = "st39", extra, joints, check
    M.REAR_FREE = True                                                    # demande de Steven : pied arrière libéré de sa calle
    M.OUT = os.path.join(k.OUT_DIR, "siege-tire-fesse.sc")
    hm.STANCE.update(L.FEET)
    hm.TOE.update({z: math.radians(v[2]) for z, v in L.FEET.items()})
    ck = dw.Checks()
    if nom == "pilote":
        static(ck)
        line_check(ck, M.Study())
    M.build("croisiere" if nom == "pilote" else "couchee", ck, shot=False, save=nom == "pilote" and "--sans" not in sys.argv)
    print("st39_maquette {} : {} controles, {} ecart(s)".format(nom, ck.count, len(ck.failures)))
    return len(ck.failures)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
