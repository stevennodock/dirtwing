# DirtWing / SolidCraft — conception des cames à let-off (principe de l'arc à poulies).
#
# Par lame : deux cames identiques en miroir, une sur chaque axe de bout de lame (came fixe
# côté roue, came mobile sur ses rails). Chaque came a deux pistes solidaires :
#   - une piste de TIRAGE, ronde, de rayon r_d : le câble de tirage s'en déroule vers le
#     reste du système (poulies de la planche) ;
#   - une piste de PUISSANCE, de bras de levier variable l : son câble va s'ancrer sur l'axe
#     de l'AUTRE came ; en tournant, la came l'enroule et rapproche les deux bouts de la lame.
#   - une piste d'APPUI, large comme la lame, qui « épouse la lame » : l'axe de la came est
#     déporté du bout de lame, côté creux (vers l'autre came et côté dos) ; la piste est
#     l'enveloppe de toutes les positions de la face creuse de la lame vues depuis la came
#     qui tourne. La came ne pénètre donc jamais la lame et la suit au jeu du patin près :
#     c'est un GUIDE, il ne charge pas la lame (le calcul de flexion reste valable).
# Sortie des câbles de tirage : les deux partent vers une poulie de passage située près du
# pivot du bras (décision du 2026-12-22), et sont supposés réunis ensuite par un palonnier
# (tensions égales T_d, effort de sortie F = 2 . T_d). La came mobile s'ÉLOIGNE de cette
# poulie quand la lame se comprime : son câble rend de la longueur et tire sur le chariot.
# Équilibres : T_d . r_d = T . l sur chaque came ; 2 . T . cos(d) = P + T_d sur le chariot.
# D'où T_d = P . l' / (2 . r_d - l'), avec l' = l / cos(d), et une course de sortie
# x = r_d . rotation - (course de lame) / 2. (`mobile_exit` = 0 : sortie perpendiculaire
# aux rails, sans cet effet.)
# Le let-off vient de l : grand au début (le tirage « voit » toute la lame), petit à la fin.
#
# Démarche : on se donne la loi du bras de levier l(rotation), en cosinus de l_max à l_min :
# cette forme garantit une piste CONVEXE (un câble ne suit pas une piste creuse). l_min est
# imposé par l'axe qui traverse la came ; l_max est résolu pour obtenir le let-off demandé ;
# la rotation totale est résolue pour que la lame fasse toute sa course ; le rayon de tirage
# en découle par la course de tirage voulue. L'effort au tirage F(x) est alors un RÉSULTAT.
# Le profil de la piste est l'enveloppe des positions du câble (fonction d'appui). Python pur.
# Unités : mm, N, J. Hypothèses : pas de frottement, câbles inextensibles.

import math

DEFAULT = {
    "draw_length": 180.0,     # course de tirage pour la course complète de la lame (mm)   SPEC-001 : 120 à 180
    "let_off": 0.75,          # 1 - effort final / effort de pointe                        SPEC-001 : cible 75 %
    "mobile_exit": -1,        # -1 : câble de la came mobile vers le pivot ; 0 : perpendiculaire aux rails
    "hold": 0.0,              # fraction de la rotation où le levier reste à l_max avant de décroître
    "preload": 10.0,          # course de lame déjà prise au repos, sur butée (mm)
    "stroke_max": 160.0,      # course de lame en fin de tirage (mm)
    "bore_d": 25.0,           # diamètre de l'axe qui traverse la came (mm)
    "hub_wall": 5.0,          # matière mini entre l'axe et le fond de la piste de puissance (mm)
    "seat": True,             # piste d'appui qui épouse la lame
    "seat_inset": 0.0,        # déport de l'axe de came par rapport à l'axe de chape : 0, la came est SUR
    "seat_drop": 0.0,         # l'axe de la chape du bout de lame (hauteur de chape : voir dw_blade)
    "seat_trim": False,       # True : la piste d'appui est ramenée au rayon mini là où la lame ne vient jamais
    "seat_sense": 1,          # +1 : la piste d'appui tourne avec les pistes à câbles ; -1 : en sens inverse
    "seat_cap": 60.0,         # rayon maxi de la piste d'appui (mm)
    "seat_clear": 2.0,        # épaisseur de la bande de contact (ABS ou PTFE) entre jante et lame (mm)
    "track_t": 4.0,           # épaisseur d'une joue à gorge de câble, en plaque composite (mm)
    "samples": 120,
}


def _interp(xs, ys, x):
    if x <= xs[0]:
        return ys[0]
    for i in range(1, len(xs)):
        if x <= xs[i]:
            k = (x - xs[i - 1]) / (xs[i] - xs[i - 1])
            return ys[i - 1] + k * (ys[i] - ys[i - 1])
    return ys[-1]


class Cam:
    def __init__(self, blade, **params):
        p = self.p = dict(DEFAULT, **params)
        n = self.n = p["samples"]
        # table de la lame : effort, énergie, corde en fonction de sa course
        self._xb = [p["preload"] + (p["stroke_max"] - p["preload"]) * i / 30 for i in range(31)]
        st = [blade.state(x) for x in self._xb]
        self.blade = blade
        self.inset = p["seat_inset"] if p["seat"] else 0.0
        self.drop = p["seat_drop"] if p["seat"] else 0.0
        self._force = [s.force for s in st]
        self._chord = [s.chord - 2 * self.inset for s in st]     # entraxe des deux cames
        self.energy_j = st[-1].energy_j - st[0].energy_j
        self.r_min = p["bore_d"] / 2 + p["hub_wall"]
        lo, hi = self.r_min, 40 * self.r_min
        for _ in range(40):                      # l_max : le let-off croît avec lui
            mid = (lo + hi) / 2
            self._solve(mid)
            if 1 - self.f_draw[-1] / max(self.f_draw) < p["let_off"]:
                lo = mid
            else:
                hi = mid
        self._solve((lo + hi) / 2)
        self.f_peak, self.f_valley = max(self.f_draw), self.f_draw[-1]
        self.let_off = 1 - self.f_valley / self.f_peak
        self.seat_r = self._seat(st) if p["seat"] else None
        n = self.n
        # profil de la piste de puissance : enveloppe des droites du câble, dans le repère came.
        # Repère came au repos = repère lame (x vers l'autre came, y vers le ventre) ; le câble
        # passe côté dos ; la came tourne dans le sens horaire quand on tire.
        psi = [-math.acos(l / c) + f for l, c, f in zip(self.lever, self.chord, self.phi)]
        dl = [(self.lever[min(i + 1, n)] - self.lever[max(i - 1, 0)]) / (psi[min(i + 1, n)] - psi[max(i - 1, 0)])
              for i in range(n + 1)]
        ddl = [(dl[min(i + 1, n)] - dl[max(i - 1, 0)]) / (psi[min(i + 1, n)] - psi[max(i - 1, 0)]) for i in range(n + 1)]
        self.curvature_radius = [l + q for l, q in zip(self.lever, ddl)]
        self.track = [[l * math.cos(a) - q * math.sin(a), l * math.sin(a) + q * math.cos(a)]
                      for l, q, a in zip(self.lever, dl, psi)]
        self.r_max = max(max(math.hypot(x, y) for x, y in self.track), self.r_draw)
        if self.seat_r:
            self.r_max = max(self.r_max, max(self.seat_r))

    def _blade_views(self, states, sub=8, first=46, dense=12):
        """Face creuse de la lame près du bout, vue du repère de la came, tout au long du tirage."""
        def low(st):
            # face en bout de la lame (du coin extrados au coin intrados), puis face creuse
            x, y, t, h = st.points[0]
            face = [(x - math.sin(t) * h / 2 * k / 4, y + math.cos(t) * h / 2 * k / 4) for k in range(4, -4, -1)]
            return face + [(x + math.sin(t) * h / 2, y - math.cos(t) * h / 2) for x, y, t, h in st.points[:first]]
        lows = [low(st) for st in states]
        for j in range(len(states) - 1):
            for k in range(sub + (1 if j == len(states) - 2 else 0)):
                w = k / sub
                phi = self.p["seat_sense"] * _interp(self.x_blade, self.phi, self._xb[j] + w * (self._xb[j + 1] - self._xb[j]))
                c, sn = math.cos(phi), math.sin(phi)
                pts = [(a[0] + w * (b[0] - a[0]), a[1] + w * (b[1] - a[1])) for a, b in zip(lows[j], lows[j + 1])]
                view = []
                for a, b in zip(pts, pts[1:]):
                    for m in range(dense):
                        u = a[0] + (b[0] - a[0]) * m / dense - self.inset
                        v = a[1] + (b[1] - a[1]) * m / dense + self.drop
                        view.append((u * c - v * sn, u * sn + v * c))
                yield view

    def _seat(self, states):
        """Rayon de la piste d'appui par degré : plus petite distance axe - lame, moins la bande.

        Retient aussi, pour chaque degré de came, l'abscisse de lame qui vient au contact :
        la largeur de la bande de contact s'en déduit (elle suit la largeur de la lame)."""
        cap, clear = self.p["seat_cap"], self.p["seat_clear"]
        reach, where = [cap + clear] * 360, [None] * 360
        views = list(self._blade_views(states))
        step = math.hypot(views[0][-1][0] - views[0][-2][0], views[0][-1][1] - views[0][-2][1])
        face = 8 * 12                                # points de la face en bout (voir _blade_views)
        for view in views:
            for i, (x, y) in enumerate(view):
                r = math.hypot(x, y)
                k = int(math.degrees(math.atan2(y, x)) % 360)
                if r < reach[k]:
                    reach[k], where[k] = r, max(0.0, (i - face) * step)
        reach = [min(reach[k - 1], reach[k], reach[(k + 1) % 360]) for k in range(360)]
        seat = [r - clear for r in reach]
        self.seat_min = min(seat)
        self.seat_arc = sum(1 for r in seat if r < cap - 0.01)            # degrés de piste réellement actifs
        self.seat_station = where                                          # abscisse de lame au contact, par degré
        self.seat_width = [self.blade.width(w) if w is not None else None for w in where]
        hug, lo, hi = [], [], []
        for view in views:
            near = [i for i, (x, y) in enumerate(view)
                    if math.hypot(x, y) - seat[int(math.degrees(math.atan2(y, x)) % 360)] <= clear + 1.0]
            hug.append(step * len(near))
            if near:
                lo.append(max(0.0, (min(near) - face) * step))
                hi.append(max(0.0, (max(near) - face) * step))
        self.hug_min, self.hug_max, self.hug_mean = min(hug), max(hug), sum(hug) / len(hug)
        self.contact_from, self.contact_to = (min(lo), max(hi)) if lo else (0.0, 0.0)
        if self.p.get("seat_trim"):          # secteurs où la lame ne vient jamais : pas de matière
            seat = [r if r < cap - 0.01 else self.seat_min for r in seat]
        return seat

    def seat_outline(self, step=2, offset=0.0):
        """Contour de la piste d'appui, décalé radialement de `offset` (jante, bande de contact)."""
        return [[(min(self.seat_r[k], self.seat_r[(k + step) % 360]) + offset) * math.cos(math.radians(k)),
                 (min(self.seat_r[k], self.seat_r[(k + step) % 360]) + offset) * math.sin(math.radians(k))]
                for k in range(0, 360, step)]

    def _lever_law(self, l_max, u):
        h = self.p["hold"]
        k = 0.0 if u <= h else (u - h) / (1 - h)
        return self.r_min + (l_max - self.r_min) * (1 + math.cos(math.pi * k)) / 2

    def _travel(self, l_max, total):
        """Course de lame obtenue pour une rotation totale donnée ; remplit les tables."""
        n, x = self.n, self.p["preload"]
        self.phi, self.lever, self.x_blade = [], [], []
        for i in range(n + 1):
            lev = self._lever_law(l_max, i / n)
            c = _interp(self._xb, self._chord, x)
            self.phi.append(total * i / n)
            self.lever.append(lev)
            self.x_blade.append(x)
            nxt = self._lever_law(l_max, (i + 0.5) / n)
            x += nxt / math.sqrt(1 - (nxt / c) ** 2) * total / n
        return self.x_blade[-1]

    def _solve(self, l_max):
        lo, hi = 0.05, 4 * math.pi
        for _ in range(40):                      # rotation totale : la lame doit finir sa course
            mid = (lo + hi) / 2
            if self._travel(l_max, mid) < self.p["stroke_max"]:
                lo = mid
            else:
                hi = mid
        self._travel(l_max, (lo + hi) / 2)
        self.l_max = l_max
        sg = self.p["mobile_exit"]
        travel = self.x_blade[-1] - self.x_blade[0]
        self.r_draw = (self.p["draw_length"] - sg * travel / 2) / self.phi[-1]
        self.x_draw = [f * self.r_draw + sg * (x - self.x_blade[0]) / 2 for f, x in zip(self.phi, self.x_blade)]
        self.p_blade = [_interp(self._xb, self._force, x) for x in self.x_blade]
        self.chord = [_interp(self._xb, self._chord, x) for x in self.x_blade]
        eff = [l / math.sqrt(1 - (l / c) ** 2) for l, c in zip(self.lever, self.chord)]
        self.f_draw = [2 * q * e / (2 * self.r_draw + sg * e) for q, e in zip(self.p_blade, eff)]
        self.t_power = [(q - sg * f / 2) / (2 * math.sqrt(1 - (l / c) ** 2))
                        for q, f, l, c in zip(self.p_blade, self.f_draw, self.lever, self.chord)]

    def outline(self, steps=24):
        """Contour fermé de la piste de puissance : arc utile, refermé par le moyeu."""
        a0 = math.atan2(self.track[0][1], self.track[0][0])
        a1 = math.atan2(self.track[-1][1], self.track[-1][0])
        while a1 < a0:
            a1 += 2 * math.pi
        hub = [[self.r_min * math.cos(a), self.r_min * math.sin(a)]
               for a in (a1 + (a0 + 2 * math.pi - a1) * i / steps for i in range(1, steps))]
        return self.track[::2] + [self.track[-1]] + hub if len(self.track) % 2 == 0 else self.track[::2] + hub

    def at_draw(self, x):
        """État pour une course de tirage x : (rotation, course lame, corde, effort tirage, effort lame)."""
        g = lambda ys: _interp(self.x_draw, ys, x)
        return g(self.phi), g(self.x_blade), g(self.chord), g(self.f_draw), g(self.p_blade)

    def placed(self, phi, mirror_chord=None, seat=False, offset=0.0):
        """Contour tourné de phi (sens horaire) ; en miroir autour du milieu de l'entraxe si demandé."""
        c, s = math.cos(-phi), math.sin(-phi)
        pts = [[c * x - s * y, s * x + c * y] for x, y in (self.seat_outline(offset=offset) if seat else self.outline())]
        if mirror_chord is not None:
            pts = [[mirror_chord - x, y] for x, y in pts][::-1]
        return pts


if __name__ == "__main__":
    import dw_blade
    b = dw_blade.Blade()
    for label, over in (("axe de roue 25", {}), ("axe dedie 12", {"bore_d": 12.0})):
        c = Cam(b, **over)
        work = sum((c.f_draw[i] + c.f_draw[i + 1]) / 2 * (c.x_draw[i + 1] - c.x_draw[i]) for i in range(c.n)) / 1000
        print("{} : pointe {:.0f} N, vallee {:.0f} N, let-off {:.0f} %, travail du tirage {:.1f} J pour {:.1f} J dans la lame".format(
            label, c.f_peak, c.f_valley, 100 * c.let_off, work, c.energy_j))
        print("   r tirage {:.1f}, rotation {:.0f} deg, levier {:.1f} a {:.1f}, r max {:.0f}, rayon de courbure mini {:.1f}".format(
            c.r_draw, math.degrees(c.phi[-1]), min(c.lever), max(c.lever), c.r_max, min(c.curvature_radius)))
        print("   piste d'appui : rayon {:.1f} a {:.1f} (moyeu {:.1f}), {} deg actifs, lame epousee sur {:.0f} a {:.0f} mm (moyenne {:.0f})".format(
            c.seat_min, max(c.seat_r), c.r_min, c.seat_arc, c.hug_min, c.hug_max, c.hug_mean))
