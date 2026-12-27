# DirtWing — étude st37 : pied de mât tourné en lacet puis couché, pilote solidaire du pied (suspendu et calé par la barre), pieds dans les calles.
# Usage : py -3.13 st37_couche.py <indice de siège>    (10 croisière, 30, 40, 50). Lacet + vers la gauche ; gîte + vers la droite.
# Hypothèses [H] : bassin fixe par rapport au siège ; semelle à plat sur la planche ; levée de la rampe de lacet négligée.
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import st26_core as s            # noqa: E402
import st31_core as c            # noqa: E402
import st31_mannequin as H       # noqa: E402
import st31_maquette as M        # noqa: E402

FRONT = {"gauche": [(x, 175.0, -15.0) for x in (-60, 100, 260)], "pres": [(x, y, t) for x in (180, 260) for y in (60, 0, -60) for t in (-15, -45)]}
REAR = [(x, y, t) for x in (-820, -620, -420) for y in (-245, 245) for t in (-90, -45)]


def frame(yaw, roll):
    a, b = math.radians(yaw), math.radians(roll)
    Rz = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
    return Rz @ np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]])


O = np.array([0, 0, M.Z_ROLL])


def leg(T, hip, kn, ank, e, nz, sd):
    """Comme st31_mannequin.leg, la planche ayant la normale nz et le pied la direction e."""
    th, sk = H.un(kn - hip), H.un(ank - kn)
    k = H.un(np.cross(th, sk))
    o = H.three(T, np.cross(k, -th), k, -th, sd, "hanche")
    o["genou"] = H.ang(th, sk, k)
    e = np.broadcast_to(e, kn.shape)
    fl = np.cross(nz, e)
    l2 = H.un(np.cross(-sk, e))
    o["tibia-rotation"], o["cheville-flexion"] = H.ang(k, l2, sk * sd), H.ang(np.cross(l2, -sk), e, -l2)
    o["cheville-inversion"] = H.ang(l2, fl, -e * sd)
    return o


def best(m, T, z, sd, foot, R, caps):
    x, y, toe = foot
    ank = R.T @ (np.array([x, y, s.DECK + s.Z["ankle"]]) - O) + O
    hip, d = m["hip" + z], float(np.linalg.norm(ank - m["hip" + z]))
    if d > s.Z["thigh"] + s.Z["shank"] - 3:
        return 999.0, -999.0
    K, _ = H.swing(hip, ank, s.Z["thigh"], s.Z["shank"], 120)
    t = math.radians(toe)
    o = leg(T, hip, K, ank, R.T @ np.array([math.cos(t), math.sin(t), 0]), R.T @ np.array([0, 0, 1.0]), sd)
    A, B = np.vstack([np.broadcast_to(hip, K.shape), K]), np.vstack([K, np.broadcast_to(ank, K.shape)])
    n, (b0, b1, rb) = len(K), caps
    g = (s.cap_dist(A, B, b0, b1) - np.r_[np.full(n, 75), np.full(n, 52)][:, None] - rb[None]).min(1)
    g = np.minimum(g[:n], g[n:])
    j = int((10 * H.sm(o) + 4 * np.maximum(0, 10 - g) ** 2).argmin())
    return float(np.sqrt(H.sm(o)[j])), float(g[j])


def main(i):
    st = M.Study()
    m, w, _ = st.rider(i)
    up, left = H.unit(m["chest"] - m["hip"]), H.unit(m["shl"] - m["shr"])
    T = (np.cross(left, up), left, up)
    leg_caps, wheel = c.caps(st.p, i), M.tyre(float(np.interp(st.p["hip"][i], (400, 488, 577, 665), (.28, .47, .65, .65))))
    tips = np.array([w.J + sd * 2170 * w.b for sd in (1, -1)]) if hasattr(w, "b") else np.array([w.J + [0, sd * 2170, 0] for sd in (1, -1)])
    print("hanches {:.0f} ; rotule d'aile a {:.0f} mm du sol, mat droit".format(st.p["hip"][i], w.J[2] - M.GROUND))
    for yaw in (0, 10, 20, 30, -10, -20, -30):
        for roll in ((0,) if yaw == 0 else (15, 30, 45, -15, -30, -45)):
            R = frame(yaw, roll)
            wh = tuple((q - O) @ R + O for q in wheel[:2]) + (wheel[2],)
            caps = tuple(np.concatenate(v) for v in zip(leg_caps, wh))
            f = {k: min(((*best(m, T, "l", 1, q, R, caps), q) for q in v), key=lambda r: r[0] + 2 * max(0.0, 8 - r[1])) for k, v in FRONT.items()}
            r = min(((*best(m, T, "r", -1, q, R, caps), q) for q in REAR), key=lambda r: r[0] + 2 * max(0.0, 8 - r[1]))
            world = lambda v: (np.asarray(v, float) - O) @ R.T + O
            wgap = (np.linalg.norm(s.cap_dist(*[np.asarray(v, float) for v in (leg_caps[0], leg_caps[1], wh[0], wh[1])])[..., None], axis=-1) - leg_caps[2][:, None] - wh[2][None]).min()
            txt = lambda q: "{:3.0f}/{:4.0f} {:>18s}".format(q[0], q[1], str(tuple(int(v) for v in q[2])))
            print("lacet {:+3d} gite {:+3d} | gauche {} | pres {} | arriere {} | patte-roue {:4.0f} | bout d'aile/sol {:5.0f} | tete/sol {:5.0f} | bassin y {:4.0f}".format(
                yaw, roll, txt(f["gauche"]), txt(f["pres"]), txt(r), wgap, world(tips)[:, 2].min() - M.GROUND, world(m["head"])[2] - M.GROUND, world(m["hip"])[1]), flush=True)


if __name__ == "__main__":
    main(int(sys.argv[1]))
