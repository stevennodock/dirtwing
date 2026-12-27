# ÉCARTÉ (Steven, 2026-12-26) : traverse fermée derrière le pilote, il ne peut pas se dégager. Voir st38_appuis.py.
# DirtWing — étude st38 : berceau d'assise en U porté par le bras supérieur (deux bras latéraux au-dessus des cuisses, traverse derrière le bassin).
# La poutre centrale est exclue : cuisse arrière, lames et tubes la croisent. Repère du fémur (n, y, f). Pied gauche devant ; miroir sur l'autre bord.
# Usage : py -3.13 st38_barre_fermee.py
import itertools

import numpy as np

import st38_barre as b
from st38_barre import H, M, c, s

R = 17.0                                                                   # [H] tube de 30 et 2 mm de garde
if __name__ == "__main__":
    H.STANCE.update(l=(-40.0, 175.0, -15.0), r=(-540.0, -245.0, -90.0))
    st = M.Study()
    p, D = st.p, []
    for i in b.I:
        f = p["fem"][i]
        n = np.array([f[1], -f[0]])
        L = lambda v: np.array([(np.array([v[0], v[2]]) - p["K"][i]) @ n, v[1], (np.array([v[0], v[2]]) - p["K"][i]) @ f])
        m, w, _ = st.rider(i)
        q = b.body(m) + [("bras", m["sh" + z], m["el" + z], 45) for z in "lr"] + [("bras", m["el" + z], m["ha" + z], 35) for z in "lr"]
        q += [("tete", m["head"], np.asarray(m["head"]) + 1, 110)] + [("aile", *h["bar"], 15) for h in w.half.values()]
        q = [(k_, L(np.asarray(x, float)), L(np.asarray(y, float)), r) for k_, x, y, r in q]
        q += [(k_, x * [1, -1, 1], y * [1, -1, 1], r) for k_, x, y, r in q]          # l'autre bord
        D.append(q)
    names = ("bassin", "dos", "cuisse", "jambe", "bras", "tete", "aile")
    A, B, r = (np.array([[w[j] for w in q] for q in D]) for j in (1, 2, 3))
    kind = np.array([w[0] for w in D[0]])

    def gaps(P):
        g = np.array([s.cap_dist(P[:-1], P[1:], A[i], B[i]).min(0) - r[i] - R for i in range(len(D))])
        return {k_: g[:, kind == k_].min(1) for k_ in names}
    out = []
    for (n0, f0), (n1, f1), (n2, f2), y, (n3, f3) in itertools.product(((-54, 323), (-11, 169)), ((-350, 150), (-350, 50), (-500, 50), (-650, -50)), ((-960, -150), (-960, -220), (-1000, -200), (-940, -300)), (285, 300, 320), ((-870, -400), (-880, -400), (-860, -420), (-890, -380))):
        P = np.array([[n0, 85, f0], [n1, y, f1], [n2, y, f2], [n3, y, f3], [n3, 0, f3]], float)
        g = gaps(P)
        out.append((min(v.min() for k_, v in g.items() if k_ != "bassin"), float(g["bassin"].min()), float(g["bassin"].max()), P[:4].astype(int).tolist(), {k_: int(v.min()) for k_, v in g.items()}, g["bassin"].round().tolist()))
    good = [w for w in out if w[0] > 7 and w[1] > 0]
    print(len(out), "formes,", len(good), "libres")
    for w in sorted(good or out, key=lambda w: (w[2] - w[0] if good else -w[0]))[:8]:
        print("  libre {:.0f} | bassin {} | {} | {}".format(w[0], w[5], w[3], w[4]))
