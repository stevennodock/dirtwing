# DirtWing — étude st38 : barre d'assise portée par le bras supérieur (fémur). Cherche place et largeur : contact derrière le bassin, cuisses libres.
# Repère du fémur : (n, f) depuis le genou, y à gauche. Pied gauche devant ; l'autre bord est le miroir. Usage : py -3.13 st38_barre.py
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import st26_core as s            # noqa: E402
import st31_core as c            # noqa: E402
import st31_mannequin as H       # noqa: E402
import st31_maquette as M        # noqa: E402

I = (0, 10, 30, 40, 50, 60)
R_BAR = 22.0                     # [H] tube de 30 et mousse


def body(m):
    """Capsules du pilote autour de la barre : bassin, dos, cuisses, jambes."""
    e = H.unit(m["shl"] - m["shr"])
    q = [("bassin", m["hip"] - 85 * e, m["hip"] + 85 * e, 95), ("dos", m["hip"] + .15 * (m["chest"] - m["hip"]), m["chest"], 125)]
    for z in "lr":
        q += [("cuisse", m["hip" + z], m["kn" + z], 75), ("jambe", m["kn" + z], m["ank" + z], 52)]
    return q


if __name__ == "__main__":
    H.STANCE.update(l=(100.0, 175.0, -15.0), r=(-540.0, -245.0, -90.0))
    st = M.Study()
    p, bodies = st.p, {}
    for i in I:
        m, _, _ = st.rider(i)
        f = p["fem"][i]
        n = np.array([f[1], -f[0]])
        loc = lambda v: np.array([(np.array([v[0], v[2]]) - p["K"][i]) @ n, v[1], (np.array([v[0], v[2]]) - p["K"][i]) @ f])
        bodies[i] = [(w, loc(np.asarray(a, float)), loc(np.asarray(b, float)), r) for w, a, b, r in body(m)]
        print("hanches {:.0f} : bassin {}, genou g {}, genou d {}, epaule {}".format(p["hip"][i], loc(m["hip"]).round(), loc(m["knl"]).round(), loc(m["knr"]).round(), loc(m["chest"]).round()))

    def gap(a, b, rad, parts):
        t = []
        for i in I:
            q = [w for w in bodies[i] if w[0] in parts]
            A, B, r = np.array([w[1] for w in q]), np.array([w[2] for w in q]), np.array([w[3] for w in q])
            t.append(float((s.cap_dist(np.array([a, b]) if np.ndim(a) > 1 else np.array([a]), np.array([b]), A, B)[0] - r - rad).min()))
        return t
    best = []
    for n_ in range(-1000, -740, 20):
        for f_ in range(-460, -180, 20):
            for w in (120, 200, 280):
                a, b = np.array([n_, -w, f_], float), np.array([n_, w, f_], float)
                torso, legs = gap(a, b, R_BAR, ("bassin", "dos")), gap(a, b, R_BAR, ("cuisse", "jambe"))
                best.append((max(torso) - min(torso), n_, f_, w, [round(v) for v in torso], [round(v) for v in legs], min(legs), min(torso)))
    for w in (120, 200, 280):
        ok = [v for v in best if v[3] == w and v[6] > 8 and v[7] > -12]
        print("largeur +/-{} : {} places".format(w, len(ok)))
        for v in sorted(ok, key=lambda v: max(v[4]))[:4]:
            print("   (n, f) = ({}, {}) ; jeu au bassin {} ; aux jambes {}".format(v[1], v[2], v[4], v[5]))
