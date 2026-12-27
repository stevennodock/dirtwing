# DirtWing — étude st37 : calle arrière quand le pied de mât est tourné à droite (lacet -20) et couché ; recherche fine. Usage : <indice de siège>
import sys

import numpy as np

import st37_couche as q
from st37_couche import H, M, O, c, best, frame

if __name__ == "__main__":
    i = int(sys.argv[1])
    st = M.Study()
    m, w, _ = st.rider(i)
    up, left = H.unit(m["chest"] - m["hip"]), H.unit(m["shl"] - m["shr"])
    T = (np.cross(left, up), left, up)
    u = float(np.interp(st.p["hip"][i], (400, 488, 577, 665), (.28, .47, .65, .65)))
    print("hanches {:.0f}, roue levee a {:.0f} % ; planche plus basse de {:.0f} mm a cette levee".format(st.p["hip"][i], 100 * u, c.axle(u)[1] - c.axle(0)[1]))
    for lev in (u, 0.0):
        for roll in (-20, -30, 20, 30):
            R, wh = frame(-20, roll), M.tyre(lev)
            caps = tuple(np.concatenate(v) for v in zip(c.caps(st.p, i), ((wh[0] - O) @ R + O, (wh[1] - O) @ R + O, wh[2])))
            r = [(*best(m, T, "r", -1, (x, y, t), R, caps), (x, y, t)) for x in (-900, -780, -660, -540, -420, -300) for y in (-300, -245, 245, 300) for t in (-60, -90, -115)]
            ok = [v for v in r if v[0] <= 5 and v[1] >= 5]
            b = min(r, key=lambda v: v[0] + 2 * max(0.0, 8 - v[1]))
            right, lft = ([v[2] for v in ok if v[2][1] * sg > 0] for sg in (-1, 1))
            print("  roue {:3.0f} % gite {:+d} : meilleur {:.0f} deg / {:.0f} mm {} ; bons a droite x {} ; a gauche x {}".format(100 * lev, roll, b[0], b[1], b[2], sorted({v[0] for v in right if v[1] == -245}), sorted({v[0] for v in lft if v[1] == 245})), flush=True)
