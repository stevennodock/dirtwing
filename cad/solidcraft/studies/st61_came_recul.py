# DirtWing — étude st61 : CAME DE RECUL du pied de mât, galets sur berceau (calcul seul).
# Usage : py -3.13 cad/solidcraft/studies/st61_came_recul.py
# Décision de Steven du 2026-12-27 : le let-off est sur le recul du mât (loi de st60 : 30 J, 78 %). Une gorge à câble est impossible (profil creux).
# Principe : la noix ne tourne plus sur un axe ; elle repose par deux paires de galets (avant, arrière) dans deux pistes de la tourelle. En reculant,
# le mât monte de y(theta) et tire d'autant le brin, comme le cône de lacet. Le brin tendu plaque toujours les galets.
# Repère : X avant, Z haut, origine = axe de bascule d'aujourd'hui ; theta > 0 = recul. [H] = hypothèse de Claude.
import numpy as np

import st60_tension_croisiere as t60

FWD, BACK = -10.0, 15.0
F_C, F_MAX = 4064.0, 12000.0 + 400.0                  # N sur l'axe : croisière (fiche d'interface), dimensionnement à 12 kN de brin
E_STAR, WIDTH = 115e3, 14.0                          # MPa acier sur acier ; largeur de portée d'un galet [H]


# Moment (N.m) que la patte SANS came demande déjà au pilote, crochet tenu : il pousse le mât vers l'avant quand il recule (calcul du 27 décembre, patte de st31)
LEG_A = (-10., -7.5, -5., -2.5, 0., 2.5, 5., 7.5, 10., 12.5, 15.)
LEG = {930: (3404, (-29, -20, -10, 0, 12, 25, 39, 54, 70, 86, 104)), 842: (3656, (-37, -30, -21, -11, 0, 13, 26, 41, 56, 71, 89)), 753: (3923, (-43, -38, -31, -22, -12, 0, 13, 27, 42, 57, 74)),
       665: (4209, (-45, -42, -38, -32, -23, -12, 0, 13, 27, 42, 59)), 577: (4519, (-39, -40, -40, -37, -32, -23, -13, -1, 12, 27, 44)), 488: (4860, (-16, -24, -30, -34, -34, -30, -22, -13, -1, 12, 28)),
       400: (5240, (37, 21, 5, -11, -21, -26, -25, -20, -11, 0, 14))}


def leg(h, a):
    from scipy.interpolate import CubicSpline
    return CubicSpline(LEG_A, LEG[h][1])(a)


def smooth(u):
    u = np.clip(u, 0, 1)
    return u ** 3 * (10 - 15 * u + 6 * u * u)


def cam(start, top, valley, let=t60.LET, A=t60.A_C):
    """theta (deg), levée y (mm), levier y' (mm/rad), y'' et moment TOTAL patte + came en croisière (N.m). La came fournit la différence avec la patte."""
    a = np.arange(FWD, BACK + .001, .02)
    r = np.radians(a)
    m = np.where(a < top, smooth((a - start) / (top - start)), 1 - let * smooth((a - top) / (valley - top)))
    g = leg(842, a) * smooth((a - start) / (top - start))          # la patte est compensée progressivement, à partir du départ de la came
    tot = m * A / float(np.sum((m[1:] + m[:-1]) / 2 * np.diff(r)))
    lev = (tot - g) / t60.S_C * 1e3
    y = np.concatenate(([0], np.cumsum((lev[1:] + lev[:-1]) / 2 * np.diff(r))))
    return a, y, lev, np.gradient(lev, r), leg(842, a) + lev * t60.S_C / 1e3


def heights(start, top, valley, **kw):
    """Moment total à chaque hauteur : {hanches: (repos deg, sommet, tenue à 12 deg, tenue à 15 deg)}."""
    a, y, lev, _, _ = cam(start, top, valley, **kw)
    out = {}
    for h, (S, _) in LEG.items():
        M = leg(h, a) + lev * S / 1e3
        z = [round(float(a[k]), 1) for k in np.where((M[:-1] < 0) & (M[1:] >= 0))[0]]
        out[h] = (z, M.max(), float(np.interp(12, a, M)), M[-1])
    return out


def track(a, y, R, phi, side):
    """Chemin du centre du galet dans la tourelle, normale vers l'axe et courbure (> 0 : piste creuse)."""
    w = np.radians(phi + side * a)
    P = np.column_stack([side * R * np.sin(w), y - R * np.cos(w)])
    d = np.gradient(P, np.radians(a), axis=0)
    dd = np.gradient(d, np.radians(a), axis=0)
    v = np.linalg.norm(d, axis=1)
    n = np.column_stack([-d[:, 1], d[:, 0]]) / v[:, None]
    n *= np.sign(n[:, 1:])                           # la piste pousse vers le haut
    c = (dd * n).sum(1) / v ** 2
    return P, n, c


def loads(n1, n2, F, H):
    """Efforts normaux des deux paires pour une charge F vers le bas et H vers l'avant."""
    det = n1[:, 0] * n2[:, 1] - n2[:, 0] * n1[:, 1]
    return (-H * n2[:, 1] - n2[:, 0] * F) / det, (n1[:, 0] * F + H * n1[:, 1]) / det


def judge(start, top, valley, R, phi, rg):
    a, y, lev, _, M = cam(start, top, valley)
    s = slice(5, -5)
    out = {"M": M.max(), "hold": M[-1], "lift": y[-1]}
    hz, mini, small = 0.0, 1e9, 1e9
    T = [track(a, y, R, phi, k) for k in (1, -1)]
    for F, H in ((F_C, 0.0), (F_MAX, 0.0), (F_MAX, 850.0), (F_MAX, -850.0)):
        for (P, n, c), N in zip(T, loads(T[0][1], T[1][1], F, H)):
            mini = min(mini, N[s].min() / F)
            k = 1 / rg - surface(c[s], rg)
            hz = max(hz, float(np.sqrt(np.clip(N[s], 0, None) / 2 / WIDTH * E_STAR * np.clip(k, 0, None) / np.pi).max()))
    cc = np.concatenate([T[0][2][s], T[1][2][s]])
    out.update(hertz=hz, nmin=mini, hollow=1 / max(cc.max(), 1e-9), bump=-1 / min(cc.min(), -1e-9), nmax=max(N_.max() for N_ in loads(T[0][1], T[1][1], F_MAX, 850.0)) / 2e3)
    fwd = a[(a <= valley + 1.5) & (a >= top) & (M * t60.JOLT > 2 * t60.HOLD)]
    out["margin"] = valley + 1.5 - fwd.max() if len(fwd) else 15.0
    return out


def surface(c, rg):
    """Courbure de la piste (creuse > 0) sous un galet de rayon rg dont le centre suit une courbure c."""
    return c / (1 + c * rg)                          # la piste est à rg au-delà du centre


PICK, R_T, PHI, R_G = (-3., 4., 13.), 130.0, 50.0, 13.0      # came retenue : départ, sommet, creux (deg) ; rayon du berceau, place des galets, rayon des galets (mm)


def animate(still=None):
    """GIF de la came à l'échelle : berceaux fixes, noix et galets mobiles, butées au bout de chaque berceau, effort du pilote en croisière."""
    import os
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.animation import FuncAnimation, PillowWriter
    a, y, lev, _, M = cam(*PICK)
    T = {k: track(a, y, R_T, PHI, k) for k in (1, -1)}
    ink, mute, blue, orange, red, green, steel = "#1f2328", "#6b7280", "#1f5fbf", "#d9822b", "#c62828", "#1a7f4b", "#8a93a0"
    rest = float(a[np.where((M[:-1] < 0) & (M[1:] >= 0))[0][0]])
    hold = lambda v, n: np.full(n, float(v))
    go = lambda u, v, n: u + (v - u) * smooth(np.linspace(0, 1, n))
    th = np.concatenate([hold(rest, 8), go(rest, FWD, 14), hold(FWD, 14), go(FWD, rest, 12), go(rest, 4, 18), hold(4, 8), go(4, 13, 18), go(13, BACK, 6), hold(BACK, 18), go(BACK, 9, 10), go(9, rest, 7), hold(rest, 8)])
    if still is not None:
        th = np.array(still, float)
    fig = plt.figure(figsize=(11.6, 6.2), dpi=80)
    ax, bx = fig.add_axes([.01, .02, .56, .86]), fig.add_axes([.65, .14, .33, .62])

    def draw(n):
        q = float(th[n])
        ax.clear()
        bx.clear()
        w, dy, m = np.radians(q), float(np.interp(q, a, y)), float(np.interp(q, a, M))
        back, fwd = q > BACK - .15, q < FWD + .15
        for k in (1, -1):
            P, nn, _ = T[k]
            s, o = P - nn * R_G, P - nn * (R_G + 11)
            e = -1 if k == 1 else 0                  # bout HAUT du berceau : recul maxi devant, avance maxi derrière
            d = P[e] - P[e - 1 if e else 1]
            d = d / np.linalg.norm(d)
            u = nn[e]
            s, o = [np.vstack([v, v[e] + d * (R_G + 12)]) if e else np.vstack([v[e] + d * (R_G + 12), v]) for v in (s, o)]      # le berceau se prolonge jusqu'à sa butée
            ax.fill(*np.vstack([s, o[::-1]]).T, color=orange, zorder=2)
            c = P[e] + d * R_G
            hit = back if k == 1 else fwd
            ax.fill(*np.array([c - u * R_G, c + u * 13, c + d * 12 + u * 13, c + d * 12 - u * R_G]).T, color=red if hit else "#7a4a12", zorder=2)
            if hit:
                ax.annotate("BUTÉE", c + d * 12, c + d * 26 + [0, 14], color=red, weight="bold", fontsize=13, ha="center")
        ax.fill([-34, 34, 34, -34], [-190, -190, -160, -160], color=orange, zorder=1)
        for k in (1, -1):
            P, nn, _ = T[k]
            mid = (P - nn * (R_G + 16))[len(a) // 2]
            ax.plot([k * 26, mid[0]], [-172, mid[1]], color=orange, lw=13, solid_capstyle="round", zorder=1)
        ax.text(-42, -178, "tourelle, fixe", ha="right", va="center", color=mute, fontsize=10)
        R = np.array([[np.cos(w), -np.sin(w)], [np.sin(w), np.cos(w)]])      # recul : le haut part vers l'arrière (gauche)
        at = lambda x, z: R @ np.array([x, z], float) + [0, dy]
        for k in (1, -1):
            g = np.array([np.interp(q, a, T[k][0][:, 0]), np.interp(q, a, T[k][0][:, 1])])
            ax.plot(*np.array([at(0, 0), g]).T, color="#7b3fa0", lw=12, solid_capstyle="round", zorder=3)
            ax.add_patch(plt.Circle(g, R_G, fc="#e8edf3", ec=ink, lw=1.6, zorder=5))
            z = g + R_G * .75 * np.array([np.cos(k * w * R_T / R_G), np.sin(k * w * R_T / R_G)])
            ax.plot(*np.array([g, z]).T, color=ink, lw=1.4, zorder=6)
        ax.fill(*np.array([at(-17, -8), at(17, -8), at(12, 178), at(-12, 178)]).T, color="#7b3fa0", zorder=4)
        ax.plot(*np.array([at(0, 178), at(0, 0), [0, -190]]).T, color=red, lw=2, zorder=7)
        ax.annotate("", (0, -232), (0, -190), arrowprops=dict(arrowstyle="-|>", color=red, lw=2))
        ax.text(9, -226, "le câble tire vers le bas", color=red, fontsize=10, va="center")
        ax.text(168, -150, "AVANT", color=mute, ha="right")
        ax.text(-168, -150, "ARRIÈRE", color=mute)
        ax.plot([126, 126], [60, 60 + 5.2 * 16], color="#d5dae1", lw=11, solid_capstyle="butt")
        ax.plot([126, 126], [60, 60 + max(dy, .02) * 16], color=blue, lw=11, solid_capstyle="butt")
        ax.text(126, 152, "le mât monte\n{:.1f} mm".format(dy), ha="center", color=ink, fontsize=10)
        ax.set(xlim=(-180, 180), ylim=(-240, 200), aspect="equal")
        ax.axis("off")
        msg = ("Butée avant : le galet arrière touche le bout de son berceau", red) if fwd else ("Butée arrière : le galet avant touche le bout de son berceau", red) if back else \
            ("Repos : aucun effort", green) if abs(q - rest) < .3 else ("On pousse le mât vers l'avant", ink) if q < rest else ("Point dur : les galets montent, le ressort s'arme", ink) if q < 5 else \
            ("La pente s'adoucit : l'effort retombe", ink) if q < 11.5 else ("Zone de croisière : ressort armé, effort faible", green)
        fig.suptitle(msg[0], x=.5, y=.955, fontsize=15, color=msg[1], weight="bold")
        bx.axvspan(12, 15, color="#dff1e6")
        bx.axhline(0, color=mute, lw=.8)
        bx.plot(a, M, color=blue, lw=2.2)
        for x, s in ((FWD, "butée\navant"), (BACK, "butée\narrière")):
            bx.axvline(x, color=red, lw=4 if (fwd if x < 0 else back) else 1.5)
            bx.text(x + (.5 if x < 0 else -.5), 222, s, color=red, fontsize=9, ha="left" if x < 0 else "right", va="top")
        bx.plot([q], [m], "o", ms=12, color=ink)
        bx.text(0, 1.06, "angle {:+.0f}°   effort du pilote {:.0f} N.m".format(q, abs(m)), transform=bx.transAxes, color=ink, fontsize=12)
        bx.set(xlim=(-11, 16), ylim=(-50, 230), xlabel="avance  <-  angle du mât (deg)  ->  recul", ylabel="effort du pilote pour reculer (N.m)")
        bx.spines[["top", "right"]].set_visible(False)

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "model", "theoric", "st61_came_recul")
    if still is not None:
        for n in range(len(th)):
            draw(n)
            fig.savefig("{}_{}.png".format(still_dir(), n))
        return
    FuncAnimation(fig, draw, frames=len(th)).save(out + ".gif", writer=PillowWriter(fps=11))
    print(out + ".gif", len(th), "images")


def still_dir():
    import sys
    return sys.argv[2]


if __name__ == "__main__":
    import sys
    if "--gif" in sys.argv:
        animate()
        raise SystemExit
    if "--vues" in sys.argv:
        animate([FWD, 3.0, 13.5, BACK])
        raise SystemExit
    print("depart, sommet, creux deg | R, phi, galet | moment sommet / tenue N.m, marge deg | levee | creux mini, bosse mini (centre) | appui mini / charge | galet le plus charge kN | pression MPa")
    res = []
    for st in (-1., -3., -5.):
        for top in (4., 5., 6.):
            for va in (11., 12., 13.):
                for R in (90., 110., 130.):
                    for ph in (40., 50., 60.):
                        for rg in (9., 11., 13.):
                            q = judge(st, top, va, R, ph, rg)
                            if q["bump"] > 3 + 0 and q["hollow"] > rg * 1.15 and q["nmin"] > .05 and q["margin"] >= 4:
                                res.append((q["hertz"], st, top, va, R, ph, rg, q))
    res.sort(key=lambda w: w[0])
    print(len(res), "solutions")
    seen = {}
    for w in res:
        seen.setdefault((w[1], w[4], w[5]), w)
    for w in list(seen.values())[:26]:
        q = w[7]
        print("{:3.0f} {:.0f} {:.0f} | R{:.0f} {:.0f} r{:.0f} | {:.0f}/{:.0f} marge {:.1f} | {:.1f} | {:.0f} {:.0f} | {:.2f} | {:.1f} | {:.0f}".format(*w[1:7], q["M"], q["hold"], q["margin"], q["lift"], q["hollow"], q["bump"], q["nmin"], q["nmax"], q["hertz"]))
    for w in ((-3., 4., 13.), (-5., 4., 13.), (-3., 5., 13.)):
        print(w, {h: "repos {} sommet {:.0f} tenue {:.0f}/{:.0f}".format(*v) for h, v in heights(*w).items()})
