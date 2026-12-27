# DirtWing — étude st40 : selle façon moto-cross portée par la barre, pilote à cheval au centre ; cale-pied avant solidaire de la tourelle (tourne en lacet, pas en gîte).
# Usage : py -3.13 st40_selle.py posture <lacet du bassin deg> | equilibre
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import st26_core as s            # noqa: E402
import st31_core as c            # noqa: E402
import st31_mannequin as H       # noqa: E402
import st31_maquette as M        # noqa: E402

HINGE = np.array([-662.0, 384.0])                                         # axe de la barre, repère du fémur (st39)
BACK, YAW = 143.0, 20.0                                                   # axe des hanches derrière la barre (mm) ; bassin tourné vers le large (deg) [H]
PEG, REAR = (140.0, 165.0, -15.0), (-540.0, -215.0, -90.0)                # cale-pied avant (tourne avec la tourelle) ; pied arrière provisoire
_rider = c.rider


def rider(p, i):
    """Pilote assis au centre de la selle : hanches sur l'axe de l'engin, à la même hauteur qu'avant."""
    c.YAW = math.radians(YAW)
    q = _rider(p, i)
    t, h = p["tan"][i], p["hook"][i]
    line = t[0] + (q["hip"][2] - t[1]) * (t - h)[0] / (t - h)[1]
    d = np.array([line - BACK - q["hip"][0], -q["hip"][1], 0])
    for k_ in ("hip", "chest", "head", "hipf", "hipb", "shf", "shb"):
        q[k_] = q[k_] + d
    return q


def posture(yaw):
    global YAW
    YAW = yaw
    c.rider = rider
    for front in ((60., 165., -15.), (140., 165., -15.), (140., 150., -5.), (180., 150., -15.), (200., 130., -5.)):
        H.STANCE.update(l=front, r=REAR)
        st = M.Study()
        r = []
        for i in (0, 10, 30, 40, 50, 60):
            _, _, ext = st.rider(i)
            r.append(" ".join("{:.0f}/{:.0f}".format(*st.fit[w]) for w in ("jambe-g", "jambe-d")) + " bras {:.0f}%".format(100 * max(ext.values())))
        print("bassin {:.0f} deg, pied avant {} (ecart deg / jeu mm, gauche droite) : {}".format(yaw, front, " | ".join(r)), flush=True)


def equilibre():
    """Patte quand la charge passe de l'axe de barre au centre de selle : même longueur de filin équivalente, crochet déplacé vers l'arrière."""
    st = M.Study()
    p, g = st.p, c.Leg(st.p, st.pk)
    for i in (2, 10, 20, 30, 40, 50, 58):
        f = p["fem"][i]
        h = p["K"][i] + HINGE[0] * np.array([f[1], -f[0]]) + HINGE[1] * f
        c.rider = rider
        hip = c.rider(p, i)["hip"]
        a = math.degrees(math.atan2(h[0] - hip[0], h[1] - hip[2] + 97))
        L = float(np.linalg.norm(h - p["hook"][i]))
        dx, dz = (h - L * np.array([math.sin(math.radians(a)), math.cos(math.radians(a))])) - p["hook"][i]
        r0, r = c.settle(g, i), c.settle(g, i, dx=dx, dz=dz)
        show = lambda w: {k_: (round(float(v), 2) if np.ndim(v) == 0 else np.degrees(v).round(1).tolist()) for k_, v in w.items() if not isinstance(v, (bool, np.bool_))} if isinstance(w, dict) else w
        print("hanches {:.0f} : ligne de charge {:.1f} deg au lieu de {:.1f}, decalage {:.0f} mm\n    avant {}\n    selle {} {}".format(p["hip"][i], a, math.degrees(math.atan2(*(p["tan"][i] - p["hook"][i]))), dx, show(r0), show(r), {k_: v for k_, v in r.items() if isinstance(v, (bool, np.bool_))}), flush=True)


if __name__ == "__main__":
    posture(float(sys.argv[2])) if sys.argv[1] == "posture" else equilibre()
