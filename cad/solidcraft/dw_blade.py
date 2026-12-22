# DirtWing / SolidCraft — modèle de flexion d'une lame de ressort (échasse urbaine PowerRiser).
#
# Lame « banane » en fibre de verre, d'épaisseur (et éventuellement de largeur) variable,
# comprimée entre ses deux bouts articulés par un effort P porté par la corde (élastica).
# Python pur, sans dépendance : le modèle 3D doit pouvoir se reconstruire depuis ce dépôt seul.
# Unités : mm, N, MPa (donc EI en N.mm2, énergie en N.mm, convertie en J à la sortie).
#
# Équation : EI(s) . (courbure - courbure au repos) = P . y(s), y = distance à la corde.
# Repère de la lame : axe de la chape du bout fixe à l'origine, ligne des deux axes de chape
# sur l'axe x, ventre du côté y > 0.
# Chape : l'effort passe par l'axe de la chape en U fixée au bout de lame, pas par la fibre
# moyenne. Cet axe est du côté creux, à `pin_height` de la fibre moyenne et à `pin_inset` du
# bout vers le milieu ; il tourne AVEC le bout de lame. L'effort excentré ajoute un moment au
# bout : il est pris en compte, y étant mesuré depuis la ligne des deux axes.
#
# Valeurs par défaut : RELEVÉ de Steven du 2026-12-22 sur une lame d'échasse PowerRiser,
# 18 photos au pied à coulisse et au mètre dans cad/echangeScan/lamePowerRiser/Cotelame,
# lues par Claude (verniers lus sur photo : +/- 0,5 mm ; mètre : +/- 5 mm).
#   - corde du bout nu au trou de la chape : ~795 mm ; flèche au repos : ~140 mm (photos 14, 15) ;
#     longueur développée déduite (arc de cercle) : ~860 mm ;
#   - largeur : 21 au bout (photos 1, 4, 6), 24,5 à 11 cm (photo 7), 37,5 à 21 cm (photos 8, 9),
#     45 à 41 cm, vers le milieu (photo 10) ;
#   - épaisseur : 15 au bout (photo 5) ; 14,5 au centre (cote donnée par Steven le
#     2026-12-22, hors photos). Entre les deux : interpolation linéaire. La lame est donc
#     presque d'épaisseur constante et c'est sa LARGEUR qui la rend plus raide au milieu.
#   - bout nu : deux trous, le premier à ~13 mm du bout (photo 3), ~38 mm entre les deux
#     (photo 2) ; autre bout : chape acier d'origine à un trou.
# L'ancienne référence (dépôt dirtShell : 780 x 50 x 4,5 à 9, flèche 30) ne correspond pas.

import math

DEFAULT = {
    "length": 860.0,        # longueur développée (mm)                      DEDUIT de la corde et de la flèche
    "rest_sag": 140.0,      # flèche au repos (mm)                          MESURE sur photo, +/- 10
    "width": [[0, 21.0], [110, 24.5], [215, 37.5], [410, 45.0]],     # [distance au bout, largeur] MESURE
    "thickness": [[0, 15.0], [430, 14.5]],                           # [distance au bout, épaisseur] MESURE
    "section_area": 315.0,  # mm2 ; ne sert que si "thickness" vaut None (section d'aire constante)
    "e_modulus": 40000.0,   # module de flexion verre E / époxy (MPa)       TYPIQUE (35 à 45 GPa)
    "pin_height": 37.5,     # axe de chape : 30 mm du dos de la lame (dit par Steven) + demi-épaisseur
    "pin_inset": 0.0,       # recul de l'axe de chape depuis le bout, vers le milieu de la lame
}
HALF_STEPS = 60             # pas d'intégration sur une demi-lame


class State:
    """Lame comprimée d'une course donnée : forme, effort, énergie, contrainte."""

    def __init__(self, stroke, chord, sag, force, energy_j, stress, tip_angle, points):
        self.stroke, self.chord, self.sag, self.force = stroke, chord, sag, force
        self.energy_j, self.stress, self.tip_angle = energy_j, stress, tip_angle
        self.points = points            # ligne moyenne : (x, y, angle de la tangente, épaisseur)

    def outline(self, every=3):
        """Contour fermé de la lame vue de profil (extrados puis intrados)."""
        pts = self.points[::every]
        if pts[-1] is not self.points[-1]:
            pts.append(self.points[-1])
        up = [[x - math.sin(t) * h / 2, y + math.cos(t) * h / 2] for x, y, t, h in pts]
        low = [[x + math.sin(t) * h / 2, y - math.cos(t) * h / 2] for x, y, t, h in pts]
        return up + low[::-1]

    def top_at(self, x):
        """Hauteur de l'extrados à l'abscisse x (None hors de la lame)."""
        p = self.points
        for a, b in zip(p, p[1:]):
            if a[0] <= x <= b[0] and b[0] > a[0]:
                k = (x - a[0]) / (b[0] - a[0])
                return a[1] + k * (b[1] - a[1]) + (a[3] + k * (b[3] - a[3])) / 2
        return None


class Blade:
    def __init__(self, **params):
        self.p = dict(DEFAULT, **params)
        self.L = self.p["length"]
        self._cache = {}                # états déjà calculés, par course
        self.k0 = self._rest_curvature()
        self.rest_tip = self.k0 * self.L / 2
        self.rest_chord = self.state(0).chord

    def _table(self, table, s):
        """Interpolation linéaire d'un profil donné depuis le bout, symétrique par rapport au milieu."""
        d = min(s, self.L - s)
        if d <= table[0][0]:
            return table[0][1]
        for (d0, v0), (d1, v1) in zip(table, table[1:]):
            if d <= d1:
                return v0 + (v1 - v0) * (d - d0) / (d1 - d0)
        return table[-1][1]

    def width(self, s):
        return self._table(self.p["width"], s)

    def thickness(self, s):
        if self.p["thickness"]:
            return self._table(self.p["thickness"], s)
        return self.p["section_area"] / self.width(s)

    @property
    def w_max(self):
        return max(w for _, w in self.p["width"])

    def ei(self, s):
        return self.p["e_modulus"] * self.width(s) * self.thickness(s) ** 3 / 12

    def _rest_curvature(self):
        f = self.p["rest_sag"]
        if f <= 0:
            return 0.0
        lo, hi = 1e-12, math.pi / self.L
        for _ in range(80):
            k = (lo + hi) / 2
            if (1 - math.cos(k * self.L / 2)) / k < f:
                lo = k
            else:
                hi = k
        return (lo + hi) / 2

    def _half(self, th0, force):
        """Intègre du bout fixe au milieu (Runge-Kutta 4). Renvoie les listes s, x, y, angle."""
        ds = self.L / 2 / HALF_STEPS
        a, h = self.p["pin_inset"], self.p["pin_height"]
        s, th = 0.0, th0
        x, y = -a * math.cos(th0) - h * math.sin(th0), -a * math.sin(th0) + h * math.cos(th0)
        out = [(s, x, y, th)]

        def rate(s_, th_, y_):
            return -(self.k0 + force * y_ / self.ei(s_)), math.cos(th_), math.sin(th_)

        for _ in range(HALF_STEPS):
            a = rate(s, th, y)
            b = rate(s + ds / 2, th + ds / 2 * a[0], y + ds / 2 * a[2])
            c = rate(s + ds / 2, th + ds / 2 * b[0], y + ds / 2 * b[2])
            e = rate(s + ds, th + ds * c[0], y + ds * c[2])
            th += ds / 6 * (a[0] + 2 * b[0] + 2 * c[0] + e[0])
            x += ds / 6 * (a[1] + 2 * b[1] + 2 * c[1] + e[1])
            y += ds / 6 * (a[2] + 2 * b[2] + 2 * c[2] + e[2])
            s += ds
            out.append((s, x, y, th))
        return out

    def _force(self, th0):
        """Effort pour lequel la tangente est horizontale au milieu (symétrie de la lame)."""
        if self._half(th0, 0.0)[-1][3] <= 1e-10:
            return 0.0
        lo, hi = 0.0, 100.0
        while self._half(th0, hi)[-1][3] > 0:
            lo, hi = hi, hi * 2
            if hi > 1e8:
                raise ValueError("lame : effort introuvable")
        for _ in range(42):
            mid = (lo + hi) / 2
            if self._half(th0, mid)[-1][3] > 0:
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2

    def _build(self, stroke, th0, force):
        half = self._half(th0, force)
        chord = 2 * half[-1][1]
        full = [(x, y, th, self.thickness(s), s) for s, x, y, th in half]
        full += [(chord - x, y, -th, self.thickness(s), self.L - s) for s, x, y, th in half[-2::-1]]
        ds = self.L / 2 / HALF_STEPS
        dens = [(force * y) ** 2 / (2 * self.ei(s)) for s, x, y, th in half]
        energy = 2 * ds * (sum(dens) - (dens[0] + dens[-1]) / 2)
        stress = max(6 * force * y / (self.width(s) * self.thickness(s) ** 2) for s, x, y, th in half)
        return State(stroke, chord, half[-1][2], force, energy / 1000, stress, th0,
                     [(x, y, th, h) for x, y, th, h, s in full])

    def state(self, stroke):
        """Lame dont les bouts sont rapprochés de `stroke` mm par rapport au repos."""
        key = round(stroke, 6)
        if key not in self._cache:
            self._cache[key] = self._solve(stroke)
        return self._cache[key]

    def _solve(self, stroke):
        if stroke <= 0:
            return self._build(0.0, self.rest_tip, 0.0)
        target = self.rest_chord - stroke
        lo, hi = self.rest_tip, 1.56
        for _ in range(34):
            th0 = (lo + hi) / 2
            if 2 * self._half(th0, self._force(th0))[-1][1] > target:
                lo = th0
            else:
                hi = th0
        th0 = (lo + hi) / 2
        return self._build(stroke, th0, self._force(th0))


def self_check():
    """Deux contrôles du solveur ; renvoie [(nom, mesuré, attendu, tolérance relative)]."""
    b = Blade()
    uni = Blade(length=780.0, width=[[0, 50.0]], thickness=[[0, 9.0]], rest_sag=0.0, pin_height=0.0)
    euler = math.pi ** 2 * uni.ei(0) / uni.L ** 2
    b = Blade(pin_height=0.0)
    return [("fleche au repos (mm)", b.state(0).sag, b.p["rest_sag"], 1e-3),
            ("charge d'Euler, lame droite uniforme, course 0,5 mm (N)", uni.state(0.5).force, euler, 5e-3)]
