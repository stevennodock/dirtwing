# Techno-Dirt — étude st100 : effort du pilote pour reculer le mât, PATTE COMPLÈTE comprise (contrôle de la came de st62).
# Usage : py -3.13 cad/solidcraft/studies/st100_patte_complete.py            (environ une minute, calcul seul, sans SolidCraft)
# st62 emploie une table simplifiée de la poussée de la patte ; ici, la patte de st31 est remise en équilibre à chaque angle, filin d'aile compris.
# Mât tenu à un angle donné ; le moment du pilote est la dérivée de l'énergie totale par rapport à cet angle, genou et cheville à l'équilibre.
import math
import os
import sys
import types
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy.interpolate import CubicSpline

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..")]
import st31_core as c  # noqa: E402
import st61_came_recul as k  # noqa: E402
from st62_puits_galets import PICK  # noqa: E402

ANGLES = np.arange(-10, 15.1, 1.0)                    # recul du mât, deg


class Leg(c.Leg):
    """Patte de st31, dont le mât monte de Y(angle) sur les berceaux."""
    a, y, *_ = k.cam(*PICK)
    lift = CubicSpline(a, y)

    def y_(self, th):
        return float(self.lift(min(max(math.degrees(th), -10), 15)))

    def x(self, q, i):
        return super().x(q, i) + self.y_(q[2]) / self.cos[i]

    def points(self, q, i):
        A, K, C, J, fa = super().points(q, i)
        u = np.array([0.0, self.y_(q[2])])
        return A + u, K + u, C + u, J + u, fa


def run(job):
    p, pk, i, angles = job
    g, out, step = Leg(p, pk), [], np.array([0, 0, 1e-3])
    for t in angles:
        c.STOPS = (math.radians(t - .02), math.radians(t + .02))
        q = c.settle(g, i)
        f = lambda v: g.energy(v, i, q["T"])
        out.append((float(t), float((f(q["q"] + step) - f(q["q"] - step)) / 2e-3)))
    return i, out


def main():
    try:
        import solidcraft  # noqa: F401
    except ImportError:
        sys.modules["solidcraft"] = types.ModuleType("solidcraft")      # st31_maquette l'importe pour dessiner ; le calcul ne s'en sert pas
    import st31_maquette as m
    s = m.Study()
    ic = s.p["ic"]                                    # rang de la croisière
    with ProcessPoolExecutor(6) as ex:
        parts = list(ex.map(run, [(s.p, s.pk, ic, a) for a in np.array_split(ANGLES, 6)]))
    r = [x for _, o in parts for x in o]
    print("croisiere, hanches a {:.0f} mm, came {}".format(s.p["hip"][ic], PICK))
    print(" ".join("{:+.0f}:{:.0f}".format(*x) for x in r))
    print("sommet {:.0f} N.m ; tenue de 12 a 15 deg : {:.0f} a {:.0f} N.m".format(max(v for _, v in r), min(v for t, v in r if t >= 12), max(v for t, v in r if t >= 12)))


if __name__ == "__main__":
    main()
