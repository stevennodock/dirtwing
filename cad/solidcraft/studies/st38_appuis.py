# DirtWing — étude st38 : deux demi-appuis de hanche, ouverts au milieu : le pilote décroche son harnais et sort en reculant, sans rien ouvrir (demande de Steven).
# Symétriques : l'appui gauche sert pied gauche devant, le droit sur l'autre bord. Repère du fémur (n, y, f). Usage : py -3.13 st38_appuis.py
import itertools

import numpy as np

import st38_barre as b
from st38_barre import H, M, s

R, HALF = 27.0, 185.0                                                      # [H] tube de 50 et 2 mm ; demi-passage libre entre les bouts d'appui (axe + rayon compris ci-dessous)


def scene():
    H.STANCE.update(l=(-40.0, 175.0, -15.0), r=(-540.0, -215.0, -90.0))
    st = M.Study()
    p, D = st.p, []
    for i in b.I:
        f = p["fem"][i]
        n = np.array([f[1], -f[0]])
        L = lambda v: np.array([(np.array([v[0], v[2]]) - p["K"][i]) @ n, v[1], (np.array([v[0], v[2]]) - p["K"][i]) @ f])
        m, _, _ = st.rider(i)
        q = b.body(m) + [("bras", m["sh" + z], m["el" + z], 45) for z in "lr"] + [("bras", m["el" + z], m["ha" + z], 35) for z in "lr"]
        q = [(k_, L(np.asarray(x, float)), L(np.asarray(y, float)), r) for k_, x, y, r in q]
        D.append(q + [(k_, x * [1, -1, 1], y * [1, -1, 1], r) for k_, x, y, r in q])
    return st, D


def gaps(P, D):
    kind = np.array([w[0] for w in D[0]])
    g = np.array([s.cap_dist(P[:-1], P[1:], np.array([w[1] for w in q]), np.array([w[2] for w in q])).min(0) - np.array([w[3] for w in q]) - R for q in D])
    return {k_: g[:, kind == k_].min(1) for k_ in ("bassin", "dos", "cuisse", "jambe", "bras")}


if __name__ == "__main__":
    st, D = scene()
    out = []
    y1 = HALF + R
    for (n1, f1), y, (n2, f2), (n3, f3), (n4, f4) in itertools.product(((-500, 50), (-350, 150)), (325, 345), ((-960, -150), (-920, -150)), ((-900, -400), (-870, -380), (-840, -350), (-870, -330)), itertools.product((-920, -890, -860, -830, -800), (-420, -380, -340, -300, -260))):
        P = np.array([[-54, 85, 323], [n1, y, f1], [n2, y, f2], [n3, y, f3], [n4, y1, f4]], float)
        g = gaps(P, D)
        out.append((min(v.min() for k_, v in g.items() if k_ != "bassin"), g["bassin"], P[1:].astype(int).tolist(), {k_: int(v.min()) for k_, v in g.items()}))
    good = [w for w in out if w[0] > 7 and w[1].min() > 0]
    print(len(out), "formes,", len(good), "libres")
    for w in sorted(good or out, key=lambda w: (w[1].max() if good else -w[0]))[:6]:
        print("  bassin {} | {} | {}".format(w[1].round().tolist(), w[2], w[3]))
    # sortie : bassin centré, recul de 600 mm, jambes serrées ; à 45 deg puis de face
    P = np.array(sorted(good, key=lambda w: w[1].max())[0][2] if good else out[0][2], float)
    for turn in (45, 20, 0):
        worst = []
        for back in np.arange(0, 601, 30):
            for sg in (1, -1):
                e = np.array([-np.sin(np.radians(turn)), np.cos(np.radians(turn)), 0]) * 85
                c0 = np.array([-740 - back, 0, -288.0])
                A, B, r = np.array([c0 - e, c0 - [0, 0, 0], c0 + e * .7, c0 - e * .7]), np.array([c0 + e, c0 + [-150, 0, 530], c0 + e * .7 + [60, 0, -480], c0 - e * .7 + [60, 0, -480]]), np.array([95, 125, 75, 75])
                Q = np.vstack([[[-54, 85, 323]], P]) * [1, sg, 1]
                worst.append(float((s.cap_dist(Q[:-1], Q[1:], A, B) - r - R).min()))
        print("sortie en reculant, bassin tourne de {} deg : jeu mini {:.0f} mm".format(turn, min(worst)))
