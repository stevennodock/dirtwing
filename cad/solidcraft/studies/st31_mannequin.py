# DirtWing — étude st31 : ARTICULATIONS HUMAINES du mannequin (demande de Steven, 2026-12-26, transmise par Gaspard).
# Usage : py -3.13 cad/solidcraft/studies/st31_mannequin.py      (calcul seul : angles des postures dessinées, écarts aux butées)
#
# Chaque angle se compte depuis la position anatomique : debout, bras le long du corps, paumes vers les cuisses.
# Amplitudes [H] : valeurs cliniques usuelles d'un adulte, données de mémoire, PAS mesurées sur Steven.
# Une articulation à trois axes = trois pivots à la suite (flexion, puis écartement, puis rotation) : butées absolues.
# La main n'est pas dessinée : le poing serre la barre et roule autour d'elle. La flexion du poignet se confond avec
# ce roulement, elle n'est donc pas limitée ; l'inclinaison du poignet et la rotation de l'avant-bras le sont.
import math
import sys

import numpy as np

LIMITS = {                                             # (mini, maxi) en deg ; + = le mot de gauche
    "hanche-flexion": (-20, 120),                      # flexion / extension
    "hanche-ecart": (-30, 45),                         # abduction / adduction
    "hanche-rotation": (-45, 40),                      # interne / externe
    "genou": (0, 140),
    "tibia-rotation": (-35, 20),                       # [H Skippy] interne / externe, genou plié : absente de la liste de Gaspard
    "cheville-flexion": (-45, 20),                     # dorsale / plantaire
    "cheville-inversion": (-15, 30),                   # inversion / éversion
    "epaule-flexion": (-50, 180),
    "epaule-ecart": (-30, 90),                         # 90 puis flexion : les deux ensemble couvrent l'abduction de 180
    "epaule-rotation": (-90, 70),                      # interne / externe
    "coude": (0, 145),
    "avant-bras-rotation": (-80, 80),                  # pronation / supination
    "poignet-inclinaison": (-30, 20),                  # radiale / ulnaire
}
unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)


def turn(v, ax, deg):
    a = math.radians(deg)
    return v * math.cos(a) + np.cross(ax, v) * math.sin(a) + ax * float(ax @ v) * (1 - math.cos(a))


def angle(a, b, ax):
    """Angle signé de a vers b autour de ax (deg)."""
    a, b = a - ax * float(a @ ax), b - ax * float(b @ ax)
    return math.degrees(math.atan2(float(np.cross(a, b) @ ax), float(a @ b)))


def cardan(F0, F1, side):
    """Trois pivots de la base (avant, gauche, haut) F0 vers F1 : [(axe, repère du zéro, repère actuel, angle)].
    side = +1 à gauche. Signes : + flexion (membre vers l'avant), + écartement (vers l'extérieur), + rotation interne."""
    f, l, u = F0
    f1, l1, u1 = F1
    flex = math.degrees(math.atan2(-float(u1 @ f), float(u1 @ u)))         # le bas du membre part vers l'avant
    a1 = -l
    fa = turn(f, a1, flex)
    ua = turn(u, a1, flex)
    a2 = fa * side
    ab = angle(ua, u1, a2)
    a3 = -u1 * side
    rot = angle(fa, f1, a3)
    return [(a1, f, fa, flex), (a2, l, turn(l, a2, ab), ab), (a3, fa, f1, rot)]


HEEL = {}                                            # st40 : talon levé (deg), pied en appui sur l'avant, façon télémark


def foot_axis(t, z):
    """Direction du pied (unitaire), t en rad ; elle plonge vers l'avant quand le talon est levé."""
    a = math.radians(HEEL.get(z, 0.0))
    return np.array([math.cos(a) * math.cos(t), math.cos(a) * math.sin(t), -math.sin(a)])


def body(m, toe):
    """Toutes les articulations d'un pilote dessiné. {nom-côté: [pivots (nom, axe, zéro, actuel, angle)]}."""
    up = unit(m["chest"] - m["hip"])
    left = unit(m["shl"] - m["shr"])
    trunk = (np.cross(left, up), left, up)
    out = {}
    for n, z, sd in (("g", "l", 1), ("d", "r", -1)):
        th, sk = unit(m["kn" + z] - m["hip" + z]), unit(m["ank" + z] - m["kn" + z])
        kn = unit(np.cross(th, sk))                                       # axe du genou : vers la gauche du corps quand la jambe plie en arrière
        thigh, shank = (np.cross(kn, -th), kn, -th), (np.cross(kn, -sk), kn, -sk)
        out["hanche-" + n] = [(w,) + q for w, q in zip(("hanche-flexion", "hanche-ecart", "hanche-rotation"), cardan(trunk, thigh, sd))]
        out["genou-" + n] = [("genou", kn, th, sk, angle(th, sk, kn))]
        e = foot_axis(toe[z], z)
        zz = np.array([0, 0, 1.0])
        fl = unit(np.cross(zz, e))
        # cheville : rotation du tibia, flexion, inversion
        a1 = -shank[2] * sd
        # après la rotation, l'axe de flexion est perpendiculaire au tibia et à l'avant du pied
        l2 = unit(np.cross(shank[2], e))
        r1 = angle(shank[1], l2, a1)
        f2 = np.cross(l2, shank[2])
        a2 = -l2
        d2 = angle(f2, e, a2)
        a3 = -e * sd
        r3 = angle(l2, fl, a3)
        out["cheville-" + n] = [("tibia-rotation", a1, shank[1], l2, r1), ("cheville-flexion", a2, f2, e, d2), ("cheville-inversion", a3, l2, fl, r3)]
        ua, fa = unit(m["el" + z] - m["sh" + z]), unit(m["ha" + z] - m["el" + z])
        ne = unit(np.cross(ua, fa))                                       # flexion du coude, + ; axe vers la droite du corps bras pendant
        arm = (np.cross(-ne, -ua), -ne, -ua)
        out["epaule-" + n] = [(w,) + q for w, q in zip(("epaule-flexion", "epaule-ecart", "epaule-rotation"), cardan(trunk, arm, sd))]
        out["coude-" + n] = [("coude", ne, ua, fa, angle(ua, fa, ne))]
        # avant-bras : pouce vers l'avant au repos, coude pendant ; pronation = pouce vers l'intérieur
        thumb = unit(np.cross(-ne, -fa))
        best = None
        for g in (unit(m["bar" + z]), -unit(m["bar" + z])):
            a1 = -(-fa) * sd                                              # comme la rotation interne : le pouce tourne vers l'intérieur
            g1 = unit(g - fa * float(g @ fa))
            pr = angle(thumb, g1, a1)
            a2 = unit(np.cross(fa, g1))                                   # la main penche vers le pouce : inclinaison radiale
            dv = angle(g1, g, a2)
            t = [("avant-bras-rotation", a1, thumb, g1, pr), ("poignet-inclinaison", a2, g1, g, dv)]
            if best is None or abs(pr) < abs(best[0][4]):
                best = t + [("prise", g, a2, a2, 0.0)]
        out["main-" + n] = best
    return out


def excess(b):
    """{articulation-côté: (angle, écart à la butée)} des angles hors plage."""
    out = {}
    for w, seq in b.items():
        for nm, *_, v in seq:
            lo, hi = LIMITS.get(nm, (-360, 360))
            if v < lo or v > hi:
                out[nm + w[-2:]] = (round(v, 1), round(v - (hi if v > hi else lo), 1))
    return out


# ---- choix de la posture : genoux et coudes tournés autour de la droite hanche-cheville ou épaule-main
STANCE = {"l": (110.0, 175.0, -15.0), "r": (-700.0, -245.0, -95.0)}      # [H] chevilles (x, y en mm) et direction du pied (deg) : un pied de chaque côté de la roue
MARGIN, CLEAR = 3.0, 12.0                              # marge aux butées (deg) et jeu aux pièces du siège (mm) visés


dot=lambda a,b:(a*b).sum(-1); un=lambda v:v/np.linalg.norm(v,axis=-1,keepdims=True)
def ang(a,b,x):
    a=a-x*dot(a,x)[...,None]; b=b-x*dot(b,x)[...,None]
    return np.degrees(np.arctan2(dot(np.cross(a,b),x),dot(a,b)))
def turns(v,x,d):
    a=np.radians(d)[...,None]; return v*np.cos(a)+np.cross(x,v)*np.sin(a)+x*dot(x,v)[...,None]*(1-np.cos(a))
def ex(v,nm):
    lo,hi=LIMITS[nm]; return np.maximum(0,np.maximum(lo-v,v-hi))
def three(T,f1,l1,u1,sd,pre):
    f,l,u=T; fl=np.degrees(np.arctan2(-dot(u1,f),dot(u1,u))); fa=turns(np.broadcast_to(f,u1.shape),-l,fl); ua=turns(np.broadcast_to(u,u1.shape),-l,fl)
    return {pre+"-flexion":fl,pre+"-ecart":ang(ua,u1,fa*sd),pre+"-rotation":ang(fa,f1,-u1*sd)}
def swing(o,e,l0,l1,n=72):
    d=e-o; ln=np.linalg.norm(d); ok=ln<l0+l1-1; ln=min(ln,l0+l1-1); ax=d/np.linalg.norm(d); a=(l0*l0-l1*l1+ln*ln)/(2*ln); r=math.sqrt(max(l0*l0-a*a,0))
    b=un(np.cross(ax,[0,0,1.])); cc=np.cross(ax,b); w=np.arange(n)*2*math.pi/n
    return o+a*ax+r*(np.cos(w)[:,None]*b+np.sin(w)[:,None]*cc), ok
def leg(T,hip,kn,ank,toe,sd,z=""):
    th,sk=un(kn-hip),un(ank-kn); k=un(np.cross(th,sk)); o=three(T,np.cross(k,-th),k,-th,sd,"hanche"); o["genou"]=ang(th,sk,k)
    e=np.broadcast_to(foot_axis(toe,z),kn.shape); fl=un(np.cross([0,0,1.],e)); l2=un(np.cross(-sk,e)); f2=np.cross(l2,-sk)
    o["tibia-rotation"]=ang(k,l2,sk*sd); o["cheville-flexion"]=ang(f2,e,-l2); o["cheville-inversion"]=ang(l2,fl,-e*sd); return o
def arm(T,sh,el,ha,bar,sd):
    ua,fa=un(el-sh),un(ha-el); ne=un(np.cross(ua,fa)); o=three(T,np.cross(-ne,-ua),-ne,-ua,sd,"epaule"); o["coude"]=ang(ua,fa,ne)
    t=un(np.cross(-ne,-fa)); best=None
    for g in (bar,-bar):
        g=np.broadcast_to(g,fa.shape); g1=un(g-fa*dot(g,fa)[:,None]); pr=ang(t,g1,fa*sd); dv=ang(g1,g,un(np.cross(fa,g1)))
        if best is None: best=[pr,dv]
        else: w=ex(pr,"avant-bras-rotation")**2+ex(dv,"poignet-inclinaison")**2<ex(best[0],"avant-bras-rotation")**2+ex(best[1],"poignet-inclinaison")**2; best=[np.where(w,pr,best[0]),np.where(w,dv,best[1])]
    o["avant-bras-rotation"],o["poignet-inclinaison"]=best; return o
sm=lambda o:sum(ex(v,k)**2 for k,v in o.items())


RISE = {}                                            # st40 : pied posé plus haut que le pont (mm)


def heel(hip, z, Z, deck):
    """Pied posé (0), ou levé du strict nécessaire (mm) quand la jambe tendue est trop courte, pilote debout."""
    far = math.hypot(hip[0] - STANCE[z][0], hip[1] - STANCE[z][1])
    return max(0.0, float(hip[2]) - math.sqrt((Z["thigh"] + Z["shank"] - 3) ** 2 - far ** 2) - deck - RISE.get(z, 0.0) - Z["ankle"])


def pose(m, wing, caps, dist, Z, deck):
    """Place pieds, genoux et coudes de m dans les amplitudes humaines, sans toucher le siège. Rend {membre: (écart restant, jeu)}."""
    up, left = unit(m["chest"] - m["hip"]), unit(m["shl"] - m["shr"])
    T, (b0, b1, rb), out = (np.cross(left, up), left, up), caps, {}
    near = lambda o: sum(np.maximum(0, np.maximum(LIMITS[k][0] + MARGIN - v, v - LIMITS[k][1] + MARGIN)) ** 2 for k, v in o.items() if k not in ("genou", "coude"))
    # à égalité, la posture la plus au milieu des amplitudes et la plus loin du siège : elle varie régulièrement avec la hauteur
    mid = lambda o, g: sum(((2 * v - sum(LIMITS[k])) / (LIMITS[k][1] - LIMITS[k][0])) ** 4 for k, v in o.items() if k not in ("genou", "coude")) + (np.maximum(0, 45 - g) / 20) ** 2
    for z, sd, h in (("l", 1, "g"), ("r", -1, "d")):
        x, y, toe = STANCE[z]
        hip, ank = m["hip" + z], np.array([x, y, deck + RISE.get(z, 0.0) + Z["ankle"] + heel(m["hip" + z], z, Z, deck)])
        K, _ = swing(hip, ank, Z["thigh"], Z["shank"], 180)
        o, n = leg(T, hip, K, ank, math.radians(toe), sd, z), len(K)
        A, B = np.vstack([np.broadcast_to(hip, K.shape), K]), np.vstack([K, np.broadcast_to(ank, K.shape)])
        g = (dist(A, B, b0, b1) - np.r_[np.full(n, 75), np.full(n, 52)][:, None] - rb[None]).min(1)
        g = np.minimum(g[:n], g[n:])
        j = int((10 * sm(o) + near(o) + 4 * np.maximum(0, CLEAR - g) ** 2 + mid(o, g)).argmin())
        m["ank" + z], m["kn" + z] = ank, K[j]
        out["jambe-" + h] = (float(np.sqrt(sm(o)[j])), float(g[j]))
        sh, ha, br = m["sh" + z], m["ha" + z], wing.half[h]["bar"]
        m["bar" + z] = np.asarray(br[1], float) - np.asarray(br[0], float)
        E, _ = swing(sh, ha, Z["arm"], Z["forearm"], 180)
        o = arm(T, sh, E, ha, unit(m["bar" + z]), sd)
        A, B = np.vstack([np.broadcast_to(sh, E.shape), E]), np.vstack([E, np.broadcast_to(ha, E.shape)])
        r_ = np.r_[np.full(n, 45), np.full(n, 35)]
        g = (dist(A, B, b0, b1) - r_[:, None] - rb[None]).min(1)
        g = np.minimum(g[:n], g[n:])
        body_ = dist(E, .5 * E + .5 * ha, np.array([m["hip"]]), np.array([m["chest"]]))[:, 0] - 125 - 40      # le coude et l'avant-bras hors du tronc
        j = int((10 * sm(o) + near(o) + 4 * np.maximum(0, CLEAR - g) ** 2 + 4 * np.maximum(0, -body_) ** 2 + mid(o, g)).argmin())
        m["el" + z] = E[j]
        out["bras-" + h] = (float(np.sqrt(sm(o)[j])), float(g[j]))
    return out


def joints(b):
    """Liaisons à créer : (nom, pièce portante, pièce portée, membre, axe, zéro, actuel, angle, butées). Pièces intermédiaires : pi-<articulation>-<côté>-1, -2."""
    ends = {"hanche": ("pi-tronc", "pi-cuisse-{}", "hip"), "genou": ("pi-cuisse-{}", "pi-jambe-{}", "kn"), "cheville": ("pi-jambe-{}", "pi-pied-{}", "ank"),
            "epaule": ("pi-tronc", "pi-bras-{}", "sh"), "coude": ("pi-bras-{}", "pi-avbras-{}", "el"), "main": ("pi-avbras-{}", "sa-aile", "ha")}
    out = []
    for w, seq in b.items():
        nm, n = w.rsplit("-", 1)
        a_, b_, at = ends[nm]
        chain = [a_.format(n)] + ["pi-{}-{}-{}".format(nm, n, j + 1) for j in range(len(seq) - 1)] + [b_.format(n)]
        for (q, ax, z0, z1, v), u0, u1 in zip(seq, chain, chain[1:]):
            out.append(("pi-{}-{}".format(q, n), u0, u1, at + {"g": "l", "d": "r"}[n], ax, z0, z1, v, LIMITS.get(q)))
    return out


TOE = {z: math.radians(q[2]) for z, q in STANCE.items()}

if __name__ == "__main__":
    import st31_maquette as M
    st = M.Study()
    rows = {}
    for i in range(0, 61, 5):
        m, w, _ = st.rider(i)
        rows.setdefault("jeu jambes, bras..", []).append(min(v[1] for v in st.fit.values()))
        for k_, seq in body(m, TOE).items():
            for nm, *_, v in seq:
                rows.setdefault(nm + k_[-2:], []).append(v)
    print("{:24s}{:>12s}  ".format("hanches (mm)", "plage") + " ".join("{:5.0f}".format(st.p["hip"][i]) for i in range(0, 61, 5)))
    for nm, v in rows.items():
        lo, hi = LIMITS.get(nm[:-2], (-360, 360))
        print("{:24s}{:>12s}  ".format(nm, "{} a {}".format(lo, hi)) + " ".join("{:5.0f}".format(x) + ("*" if x < lo or x > hi else " ") for x in v).replace("* ", "*").replace("  ", "  "))
