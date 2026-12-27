"""DirtWing — étude st27 : ébauche d'aile type Kitewing, tenue par le chariot du rail de st26, et prise des mains.

Demande de Steven (26 décembre 2026) : une ébauche de l'aile dans SolidCraft et les postures avec elle, en attendant le
module DirtWing (train d'atterrissage). Aucune cote d'origine trouvée : surface de SPEC-007 (4 m2), proportions relevées
sur les photos model/kitewing pour un pilote supposé de 1,75 m (envergure vers 4,2 m). Tout est [H].
Charpente relevée sur la vue de dessous (photo 001819) : bord d'attaque courbe à nez arrondi, traverse, deux jambes et un
arceau venu du nez réunis en un SOMMET sous la toile, bôme centrale du sommet au bord de fuite. La boucle de harnais y est
attachée à la bôme : la rotule J du chariot prend sa place. Ajout DirtWing : deux barres de mains basses, de part et d'autre
du plan médian, car le rail et le levier occupent le milieu et la bôme est trop haute pour un pilote assis.

Repère de l'aile : a = avant (corde), l = gauche, n = normale à la toile ; origine J, rotule au-dessus du chariot.
"""
import math

import numpy as np

import st26_core as s

SPAN, ROOT, DIHEDRAL = 4340.0, 1400.0, 120.0                         # [H] mm
# contour d'une demi-aile : (fraction de demi-envergure, recul du bord d'attaque, recul du bord de fuite) en mm depuis le nez
EDGE = ((0.0, 0, 1400), (.07, 8, 1385), (.16, 35, 1345), (.33, 125, 1265), (.52, 275, 1200), (.70, 455, 1165), (.86, 650, 1150), (1.0, 860, 1150))
BATTENS, U_LEG, U_BAR = (.33, .60, .82), .30, .42                      # [H] lattes ; pied des jambes ; bouts de la traverse
APEX = 260.0                       # [H] sommet en avant de J, sur la bôme
AHEAD = 0.42                       # [H] centre de poussée à 42 % de la corde au plan médian
UP_J, UP_SAIL, DOWN_BAR = 130.0, 420.0, 550.0   # [H] rotule au-dessus du chariot ; toile au-dessus de J ; barres en dessous
Y_BAR = 200.0                      # [H] demi-écart des barres de mains
GRIP = {"l": -100.0, "r": -100.0}  # [H] mains le long des barres ; plus en avant, un avant-bras touche le brin à 30 deg de gîte


class Wing:
    def __init__(self, d, q, roll=0.0):
        """roll : gîte de l'aile autour de sa corde (deg, positif = aile gauche en haut)."""
        u, le_, te_ = np.array(EDGE, float).T
        self.area = 2 * float(np.trapezoid(te_ - le_, u)) * SPAN / 2 / 1e6
        ff = np.array([d.pull, 0, s.LIFT]) / math.hypot(d.pull, s.LIFT)   # la toile pousse suivant sa normale
        self.a = np.array([ff[2], 0, -ff[0]])
        w = math.radians(roll)
        side = np.array([0, 1.0, 0])
        self.n = ff * math.cos(w) - side * math.sin(w)
        self.l = side * math.cos(w) + ff * math.sin(w)
        self.foot = np.array([q["trolley"][0], 0, q["trolley"][1]])
        self.J = self.foot + UP_J * ff
        c = lambda x, y, z: self.J + x * self.a + y * self.l + z * self.n
        nose = AHEAD * ROOT
        self.nose, self.tail = c(nose, 0, UP_SAIL), c(nose - ROOT, 0, UP_SAIL)
        self.centre = c(0, 0, UP_SAIL)
        self.half = {}
        for x, y in (("g", 1), ("d", -1)):
            le = lambda v, y=y: c(nose - np.interp(v, u, le_), y * v * SPAN / 2, UP_SAIL + DIHEDRAL * v)
            te = lambda v, y=y: c(nose - np.interp(v, u, te_), y * v * SPAN / 2, UP_SAIL + DIHEDRAL * v)
            bar = lambda v, y=y: c(v, y * Y_BAR, -DOWN_BAR)
            self.half[x] = {"le": [le(v) for v in u], "te": [te(v) for v in u], "tip_l": le(1), "tip_t": te(1), "battens": [(le(v), te(v)) for v in BATTENS],
                            "leg": (c(APEX, 0, 0), le(U_LEG)), "cross": le(U_BAR), "bar": (bar(-300), bar(300)),
                            "struts": [(bar(280), .5 * (c(APEX, 0, 0) + le(U_LEG))), (bar(-260), c(-400, 0, UP_SAIL * 400 / (ROOT - nose)))]}
        self.boom = (c(APEX, 0, 0), self.J, self.tail)                     # coudée en J [H] ; droite sur l'original
        self.bow = [c(APEX, 0, 0), c(APEX + 150, 0, 60), c(APEX + 270, 0, 200), self.nose]
        self.grips = {"l": c(GRIP["l"], Y_BAR, -DOWN_BAR), "r": c(GRIP["r"], -Y_BAR, -DOWN_BAR)}

    def arms(self, p):
        """Mains sur les barres : coude vers le bas et l'extérieur. Rend le taux d'extension des bras."""
        out = {}
        for x, y in (("l", 1), ("r", -1)):
            sh, ha = p["sh" + x], self.grips[x]
            u, v, ln = s.Z["arm"], s.Z["forearm"], float(np.linalg.norm(ha - sh))
            out[x] = ln / (u + v)
            ln = min(ln, u + v - 1)
            ax = (ha - sh) / np.linalg.norm(ha - sh)
            m = (u * u - v * v + ln * ln) / (2 * ln)
            o = np.array([-.2, .7 * y, -1.0])
            o -= ax * float(o @ ax)
            p["el" + x] = sh + m * ax + math.sqrt(max(u * u - m * m, 0)) * o / np.linalg.norm(o)
            p["ha" + x] = sh + ln * ax
        return out

    def bodies(self, sc, bar):
        """Corps sa-aile-* ; bar(nom, a, b, diamètre)."""
        bar("sa-aile-quille", self.nose, self.tail, 32)
        for i, (u, v) in enumerate(zip(self.boom[:-1], self.boom[1:])):
            bar("sa-aile-bome-{}".format(i), u, v, 32)
        for i, (u, v) in enumerate(zip(self.bow[:-1], self.bow[1:])):
            bar("sa-aile-arceau-{}".format(i), u, v, 28)
        bar("sa-aile-croix", self.half["d"]["cross"], self.half["g"]["cross"], 26)
        for x, h in self.half.items():
            for i, (u, v) in enumerate(zip(h["le"][:-1], h["le"][1:])):
                bar("sa-aile-bord-{}{}".format(x, i), u, v, 36)
            bar("sa-aile-bout-" + x, h["tip_l"], h["tip_t"], 14)
            bar("sa-aile-jambe-" + x, *h["leg"], 28)
            for i, (u, v) in enumerate(h["battens"]):
                bar("sa-aile-latte-{}{}".format(x, i), u, v, 12)
            bar("sa-aile-barre-" + x, *h["bar"], 28)
            for i, (u, v) in enumerate(h["struts"]):
                bar("sa-aile-tube-{}{}".format(x, i), u, v, 24)
            pts = h["le"] + h["te"][::-1]
            ex = self.a
            ey = h["tip_l"] - self.nose
            ey = ey - ex * float(ey @ ex)
            ey /= np.linalg.norm(ey)
            n = "sa-aile-toile-" + x
            sc.call("sketch.create", plane={"origin": [float(w) for w in self.nose], "x_dir": [float(w) for w in ex], "y_dir": [float(w) for w in ey]}, name=n + "-esq")
            sc.call("sketch.line", points=[[float((w - self.nose) @ ex), float((w - self.nose) @ ey)] for w in pts], closed=True)
            sc.call("sketch.finish")
            sc.call("solid.extrude", sketch=n + "-esq", distance=4, operation="new", body_name=n, name=n + "-ext")
