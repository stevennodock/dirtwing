# DirtWing — étude cp04 : simulation du roulage du cône en plumes (voie B), compression des lames.
# Usage : py -3.13 cad/solidcraft/studies/cones_plumes/cp04_rolling.py
#
# Demande de Steven (2026-12-24, échange 6 de la session cônes) : voir la compression des lames au
# roulage, dans quatre cas : croisière ; pente, petit diamètre contre la pente (tension maxi) ; pente,
# grand diamètre contre la pente (tension mini) ; passage d'un caillou. Et : faut-il un recouvrement
# en diagonale, qui grandit en s'écartant du petit diamètre ?
#
# MODÈLE RÉDUIT, quasi statique (pas d'inertie, pas de frottement), Python pur + numpy :
# - chaque plume est une poutre : rayon-ressort (moyeu -> racine) + rachis effilé (racine -> grand
#   diamètre) ; M stations le long de la génératrice reçoivent les efforts ; souplesses par intégration ;
# - le sol est un plan (plus un caillou), contact unilatéral, raideur de contact : caoutchouc sous la
#   patte du petit diamètre, sol ferme ailleurs ;
# - recouvrement : la tuile i passe SUR la tuile i+1 ; à chaque station, si i s'enfonce plus que i+1
#   (jeu de repos déduit), un ressort les couple. Le même contact joue au grand diamètre dans l'autre
#   sens : la spatule d'une plume chargée à la racine BASCULE, son grand bout sort et soulève la voisine ;
# - cas 1 à 3 : la charge est imposée, la hauteur de l'axe s'ajuste. Cas 4 : l'axe reste à sa hauteur de
#   croisière (borne sévère : à grande vitesse le bras n'a pas le temps de monter).
# Cotes : celles de cp03. Ouvertures sous la génératrice et charges : HYPOTHÈSES à valider.
# Écrit model/cp04_*.gif. ORDRES DE GRANDEUR : ce n'est pas un calcul par éléments finis.

import math
import os
import sys

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt                                  # noqa: E402
from matplotlib.animation import FuncAnimation, PillowWriter     # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cp01_constraint_chain as c1                               # noqa: E402

OUT = os.path.join(HERE, "..", "..", "model")
N, M = 24, 12
A, R_SMALL, R_BIG, ALPHA, R_HUB = c1.A, c1.R_SMALL, c1.R_BIG, c1.ALPHA, c1.R_HUB
H_BLADE, B_BLADE, H_TIP = 7.1, 9.7, 3.0                          # squelette de cp03
T_SKIN, REST_GAP, PAD_T = 1.0, 0.2, 5.0
BAND_W, BAND_GAP = 15.0, 10.0                                   # mm — deux bandes de roulement en caoutchouc, séparées de 10 mm (Steven, échange 6) ; largeur : hypothèse
E_B, E_T = c1.E_BLADE, c1.E_TILE
K_PAD, K_GROUND = 40.0, 150.0                                    # N/mm par station (une tous les 10 mm) : bande caoutchouc, sol ferme
STOP = 15.0                                                      # mm — butée visée pour la racine (cp01)
PITCH = 2 * math.pi / N
XS = np.linspace(A, 0.0, M)                                      # stations, du petit diamètre (0) au grand (M-1)
RS = R_BIG + (R_SMALL - R_BIG) * XS / A
PAD = np.where((XS >= A - BAND_W) | ((XS <= A - BAND_W - BAND_GAP) & (XS >= A - 2 * BAND_W - BAND_GAP)), PAD_T, 0.0)
ROOT_R = R_SMALL - 12.0                                          # bout du rayon-ressort (ligne moyenne)
COS_B = math.cos(math.atan((ROOT_R - R_HUB) / A))
EI_S = E_B * B_BLADE * H_BLADE ** 3 / 12
XG = (np.arange(200) + 0.5) * A / 200                            # points d'intégration le long de l'axe
DXG = A / 200
EI_R = E_B * B_BLADE * (H_TIP + (H_BLADE - H_TIP) * XG / A) ** 3 / 12


def compliance():
    """Souplesse radiale (mm/N) entre stations d'une plume."""
    c = np.zeros((M, M))
    for p in range(M):
        for q in range(M):
            ms = (XS[p] - XG) * (XS[q] - XG)
            mr = ms * (XG >= XS[p]) * (XG >= XS[q])
            c[p, q] = np.sum(ms) * DXG / COS_B / EI_S + np.sum(mr / EI_R) * DXG / math.cos(ALPHA)
    return c


C_ONE = compliance()
C_BIG = np.kron(np.eye(N), C_ONE)


def coupling(profile):
    """Raideur de couplage par station (N/mm) : deux bandes de peau en porte-à-faux depuis leur rachis.
    profile(x) = part de recouvrement à l'abscisse x ; 0 = pas de couplage à cette station."""
    seg = np.full(M, A / (M - 1) / math.cos(ALPHA))
    seg[[0, -1]] /= 2
    lever = PITCH * RS / 2                                       # le contact se fait au milieu, entre les deux rachis
    k = 3 * E_T * (seg * T_SKIN ** 3 / 12) / lever ** 3 / 2
    return k * np.array([1.0 if profile(x) > 0 else 0.0 for x in XS])


def stone_height(stone, x, y):
    if stone is None:
        return 0.0
    hs, rs, xs, ys = stone
    return hs * math.sqrt(max(0.0, 1 - ((x - xs) ** 2 + (y - ys) ** 2) / rs ** 2))


def axis_height(h, gamma):
    """Hauteur de l'axe au droit de chaque station ; h = 0 au premier contact, négatif = enfoncé."""
    base = RS + (A - XS) * math.tan(gamma)
    return base + h - np.min(base - (RS + PAD))


def solve(h, gamma, roll, kc, stone=None):
    """Équilibre pour une hauteur d'axe donnée. Renvoie u (N, M) vers l'axe, efforts du sol (N, M), angles."""
    theta = (np.arange(N) * PITCH + roll + math.pi) % (2 * math.pi) - math.pi      # 0 = plume du bas
    hax = axis_height(h, gamma)
    need = np.zeros((N, M))
    kg = np.zeros((N, M))
    for i in range(N):
        ct = math.cos(theta[i])
        if ct < 0.3:
            continue
        for p in range(M):
            zg = stone_height(stone, XS[p], (RS[p] + PAD[p]) * math.sin(theta[i]))
            need[i, p] = ((RS[p] + PAD[p]) * ct + zg - hax[p]) / ct
            kg[i, p] = K_PAD if PAD[p] else K_GROUND
    need, kg = need.ravel(), kg.ravel()
    u = np.zeros(N * M)
    idx = lambda i, p: (i % N) * M + p
    g_on = need > 0
    c_on = np.zeros((N, M), bool)
    for _ in range(60):
        a, b = np.zeros((N * M, N * M)), np.zeros(N * M)
        sel = np.where(g_on)[0]
        a[sel, sel] += kg[sel]
        b[sel] += kg[sel] * need[sel]
        for i, p in zip(*np.where(c_on)):
            r, s, k = idx(i, p), idx(i + 1, p), kc[p]
            a[r, r] += k; a[r, s] -= k; a[s, s] += k; a[s, r] -= k
            b[r] += k * REST_GAP; b[s] -= k * REST_GAP
        u = np.linalg.solve(np.eye(N * M) + C_BIG @ a, C_BIG @ b)
        g_new = (need - u) > 0
        um = u.reshape(N, M)
        c_new = ((um - np.roll(um, -1, axis=0) - REST_GAP) > 0) & (kc > 0)
        if (g_new == g_on).all() and (c_new == c_on).all():
            break
        g_on, c_on = g_new, c_new
    fg = (kg * np.clip(need - u, 0, None)).reshape(N, M)
    return u.reshape(N, M), fg, theta


def loaded(load, gamma, roll, kc, stone=None):
    """Hauteur d'axe qui équilibre la charge verticale."""
    lo, hi = -60.0, 0.0
    for _ in range(22):
        mid = (lo + hi) / 2
        _, fg, th = solve(mid, gamma, roll, kc, stone)
        lo, hi = (mid, hi) if np.sum(fg * np.cos(th)[:, None]) > load else (lo, mid)     # trop de charge : l'axe remonte
    return (lo + hi) / 2


def metrics(u, fg, theta):
    f = fg.sum(axis=1)
    i = int(np.argmax(f))
    # Contrainte : à partir de l'effort NET sur chaque plume (sol + appuis des voisines), retrouvé par u = C f.
    # (Correction du 2026-12-24 : ne compter que l'effort du sol faussait la contrainte dès que le couplage est fort.)
    net = np.linalg.solve(C_ONE, u.T).T
    hubs, roots = np.abs(net @ XS), np.abs(net @ (A - XS))       # moment dans le rayon au moyeu, et à la racine (épingle)
    j = int(np.argmax(np.maximum(hubs, roots)))
    m_hub, m_root = float(hubs[j]), float(roots[j])
    sig = 6 * max(m_hub, m_root) / (B_BLADE * H_BLADE ** 2)
    half = math.atan(((R_BIG - u[i, -1]) - (R_SMALL - u[i, 0])) / A)
    total = float(np.sum(fg * np.cos(theta)[:, None]))
    return {"i": i, "f_max": float(f[i]), "total": total, "n_eff": total / f[i] if f[i] > 0 else 0.0, "u_root": float(u[:, 0].max()),
            "u_big": float(u[i, -1]), "sigma": sig, "half": math.degrees(half), "apex": (R_SMALL - u[i, 0]) / math.tan(half) if half > 0 else float("inf"),
            "where": "moyeu" if abs(m_hub) >= abs(m_root) else "racine", "lifted": int(np.sum(u[:, -1] < -0.3))}


def spoke_curve(forces):
    """Flèche radiale du rayon-ressort (vers l'axe) en 16 points, pour les efforts d'une plume."""
    xs = np.linspace(0, A, 16)
    w = [sum(f * np.sum((x0 - XG) * (xq - XG) * (XG <= x0)) * DXG / COS_B / EI_S for f, xq in zip(forces, XS)) for x0 in xs]
    return xs, np.array(w)


def animate(name, title, frames, note):
    """frames : liste de (u, fg, theta, hax, stone). Vue de face, plume la plus chargée, efforts par plume."""
    fig = plt.figure(figsize=(13, 6.2))
    ax1, ax2, ax3 = fig.add_axes([0.03, 0.08, 0.40, 0.80]), fig.add_axes([0.48, 0.42, 0.50, 0.46]), fig.add_axes([0.52, 0.08, 0.44, 0.24])
    cmap = plt.get_cmap("turbo")

    def draw(k):
        u, fg, theta, hax, stone = frames[k]
        mt = metrics(u, fg, theta)
        for ax in (ax1, ax2, ax3):
            ax.clear()
        # vue de face, côté petit diamètre : rayons-ressorts et bord des tuiles, couleur = rentrée de la racine
        for i in range(N):
            t = theta[i]
            col = cmap(min(1.0, max(0.0, u[i, 0] / STOP)))
            r0 = R_SMALL - u[i, 0]
            ax1.plot([R_HUB * math.sin(t), (r0 - 12) * math.sin(t)], [-R_HUB * math.cos(t), -(r0 - 12) * math.cos(t)], color=col, lw=3.5, solid_capstyle="round")
            arc = np.linspace(t - 0.75 * PITCH, t + 0.75 * PITCH, 8)
            ax1.plot(r0 * np.sin(arc), -r0 * np.cos(arc), color=col, lw=2)
            rb = R_BIG - u[i, -1]
            ax1.plot(rb * np.sin(arc), -rb * np.cos(arc), color="#9aa7b5", lw=1, alpha=0.7)
            ax1.plot([(r0 + 0.5) * math.sin(t), (r0 + PAD_T) * math.sin(t)], [-(r0 + 0.5) * math.cos(t), -(r0 + PAD_T) * math.cos(t)], color="#202020", lw=5)
        ax1.add_patch(plt.Circle((0, 0), R_HUB, color="#8a8f98"))
        ys = np.linspace(-190, 190, 200)
        ax1.fill_between(ys, [-hax[0] + stone_height(stone, XS[0], y) for y in ys], -230, color="#c9b48a")
        ax1.plot(ys, np.full_like(ys, -hax[-1]), color="#8a6f3a", lw=1, ls="--")
        ax1.text(-185, -hax[-1] + 3, "sol sous le grand diamètre", fontsize=7, color="#8a6f3a")
        ax1.set_xlim(-190, 190); ax1.set_ylim(-215, 175); ax1.set_aspect("equal"); ax1.axis("off")
        ax1.set_title("Vue de face (petit diamètre) — couleur : rentrée de la racine, 0 à {:.0f} mm".format(STOP), fontsize=9)
        # plume la plus chargée, dans son plan méridien
        i, ct = mt["i"], math.cos(theta[mt["i"]])
        xs, w = spoke_curve(fg[i])
        r_line = R_HUB + (ROOT_R - R_HUB) * xs / A
        ax2.plot(xs, r_line, color="#b0b0b0", lw=1.5, ls="--"); ax2.plot(XS, RS - 3, color="#b0b0b0", lw=1.5, ls="--")
        ax2.plot(xs, r_line - w, color="#c8a020", lw=4, solid_capstyle="round")
        ax2.plot(XS, RS - 3 - u[i], color="#c8a020", lw=3)
        ax2.plot(XS, RS - u[i], color="#3f8fd9", lw=2)
        for p in range(M):
            if PAD[p]:
                ax2.plot([XS[p] - 5, XS[p] + 5], [RS[p] - u[i, p] + PAD_T / 2] * 2, color="#202020", lw=6, solid_capstyle="butt")
        ax2.plot([A, A], [ROOT_R - w[-1], RS[0] - 3 - u[i, 0]], color="#c8a020", lw=4)
        xg = np.linspace(-25, A + 12, 80)
        hx = np.interp(xg, XS[::-1], hax[::-1], left=hax[-1] + (hax[-1] - hax[-2]) / (XS[-2] - XS[-1]) * (XS[-1] - xg[0]), right=hax[0])
        ground = [(hh - stone_height(stone, x, (R_SMALL + PAD_T) * math.sin(theta[i]))) / ct for hh, x in zip(hx, xg)]
        ax2.fill_between(xg, ground, 185, color="#c9b48a")
        for p in range(M):
            if fg[i, p] > 1:
                ax2.annotate("", xy=(XS[p], RS[p] - u[i, p] + PAD[p]), xytext=(XS[p], RS[p] - u[i, p] + PAD[p] + 8 + fg[i, p] / 12), arrowprops={"arrowstyle": "-|>", "color": "#d62828", "lw": 1.6})
                ax2.text(XS[p] + 1.5, RS[p] - u[i, p] + PAD[p] + 12 + fg[i, p] / 12, "{:.0f} N".format(fg[i, p]), fontsize=7, color="#d62828")
        ax2.plot([-22, 0], [R_HUB] * 2, color="#8a8f98", lw=6)
        ax2.set_xlim(-25, A + 12); ax2.set_ylim(185, 30); ax2.set_aspect("equal")
        ax2.set_xlabel("le long de l'axe (mm) — bras à gauche, extérieur à droite", fontsize=8); ax2.set_ylabel("distance à l'axe (mm)", fontsize=8)
        ax2.tick_params(labelsize=7)
        ax2.set_title("Plume la plus chargée (pointillé : au repos) — demi-angle {:.1f}° au lieu de {:.1f}°".format(mt["half"], math.degrees(ALPHA)), fontsize=9)
        order = np.argsort(theta)
        near = [j for j in order if abs(theta[j]) < 4.6 * PITCH]
        ax3.bar([math.degrees(theta[j]) for j in near], [fg[j].sum() for j in near], width=9, color=[cmap(min(1.0, max(0.0, u[j, 0] / STOP))) for j in near])
        ax3.set_xlim(-70, 70); ax3.set_ylim(0, max(60.0, max(m["f_max"] for m in all_m) * 1.15))
        ax3.set_xlabel("position de la plume autour du point bas (°)", fontsize=8); ax3.set_ylabel("effort du sol (N)", fontsize=8); ax3.tick_params(labelsize=7)
        fig.suptitle("{}\ncharge {:.0f} N — racine rentrée de {:.1f} mm (butée visée {:.0f}) — lame {:.0f} MPa au {} (limite 400) — {:.1f} plume(s) en appui — {}".format(
            title, mt["total"], mt["u_root"], STOP, mt["sigma"], mt["where"], mt["n_eff"], note), fontsize=9.5)

    all_m = [metrics(u, fg, th) for u, fg, th, _, _ in frames]
    anim = FuncAnimation(fig, draw, frames=len(frames))
    path = os.path.join(OUT, name)
    anim.save(path, writer=PillowWriter(fps=8))
    plt.close(fig)
    return all_m, path


def roll_case(load, gamma, kc, steps=24):
    frames = []
    for k in range(steps):
        roll = -2 * PITCH * k / steps                            # deux pas de plume
        h = loaded(load, gamma, roll, kc)
        u, fg, th = solve(h, gamma, roll, kc)
        frames.append((u, fg, th, axis_height(h, gamma), None))
    return frames


def summary(label, ms, frames):
    hs = [f[3][0] for f in frames]
    print("  {:<34} | {:5.0f} à {:4.0f} N | {:4.1f} à {:4.1f} mm | {:3.0f} à {:3.0f} MPa | {:3.1f} à {:3.1f} | {:4.1f}° | {:4.2f} m | {:4.2f} mm".format(
        label, min(m["total"] for m in ms), max(m["total"] for m in ms), min(m["u_root"] for m in ms), max(m["u_root"] for m in ms),
        min(m["sigma"] for m in ms), max(m["sigma"] for m in ms), min(m["n_eff"] for m in ms), max(m["n_eff"] for m in ms),
        max(m["half"] for m in ms), min(m["apex"] for m in ms) / 1000, max(hs) - min(hs)))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    uniform = lambda x: 0.5
    kc = coupling(uniform)
    print("Plume seule : {:.1f} N/mm au petit diamètre, {:.1f} N/mm au grand ; couplage par recouvrement {:.1f} à {:.1f} N/mm par station".format(
        1 / C_ONE[0, 0], 1 / C_ONE[-1, -1], kc.min(), kc.max()))
    print("Pour 1 mm de rentrée à la racine, le grand bout de la spatule SORT de {:.2f} mm".format(-C_ONE[-1, 0] / C_ONE[0, 0]))
    cases = (
        ("cp04_1_croisiere.gif", "1. Croisière, sol plat, appui au petit diamètre", c1.W_CRUISE, 8.0, "ouverture 8° (proposée)"),
        ("cp04_2_pente_amont.gif", "2. Pente, petit diamètre contre la pente — tension maxi", c1.F_STOP, 12.0, "ouverture 12° (hypothèse)"),
        ("cp04_3_pente_aval.gif", "3. Pente, grand diamètre contre la pente — tension mini", 60.0, -6.0, "ouverture 6° côté extérieur (hypothèse)"),
    )
    print("\n  cas                                | charge         | rentrée racine  | contrainte lame | plumes    | demi- | sommet | pompage")
    print("                                     |                |                 |                 | en appui  | angle | cône   | de l'axe")
    for name, title, load, gamma, note in cases:
        frames = roll_case(load, math.radians(gamma), kc)
        ms, path = animate(name, title, frames, note)
        summary(title[:34], ms, frames)
    # caillou : axe tenu à sa hauteur de croisière, le caillou passe sous le petit diamètre
    gamma = math.radians(8.0)
    h0 = loaded(c1.W_CRUISE, gamma, 0.0, kc)
    for hs in (8.0, 15.0):
        frames = []
        for k in range(36):
            roll = -2.4 * PITCH * k / 36
            stone = (hs, 18.0, A - 10.0, 75.0 - 150.0 * k / 35)
            u, fg, th = solve(h0, gamma, roll, kc, stone)
            frames.append((u, fg, th, axis_height(h0, gamma), stone))
        if hs == 15.0:
            ms, path = animate("cp04_4_caillou.gif", "4. Caillou de 15 mm sous le petit diamètre, en croisière — axe tenu à sa hauteur", frames, "borne sévère")
        else:
            ms = [metrics(u, fg, th) for u, fg, th, _, _ in frames]
        summary("4. Caillou de {:.0f} mm, axe tenu".format(hs), ms, frames)
    stiff = (1 / C_ONE[0, 0]) * ms[0]["n_eff"]
    print("\n  Même caillou de 15 mm, axe tenu, sur un pneu de {:.0f} N/mm : + {:.0f} N ; sur le cône : + {:.0f} N".format(
        c1.K_TYRE, c1.K_TYRE * 15, max(m["total"] for m in ms) - c1.W_CRUISE))

    print("\nRECOUVREMENT : effet sur le partage (modèle : seul compte le fait que deux tuiles se recouvrent à une station)")
    variants = (("uniforme, 50 % partout", uniform, 0.5),
                ("diagonal, 10 % au petit diamètre -> 90 % au grand", lambda x: 0.9 - 0.8 * x / A, None),
                ("diagonal, 0 % sur le premier tiers -> 80 % au grand", lambda x: max(0.0, 0.8 * (1 - x / (0.67 * A))), None),
                ("aucun recouvrement", lambda x: 0.0, 0.0))
    for label, prof, _ in variants:
        k2 = coupling(prof)
        out = []
        for load, g in ((c1.W_CRUISE, 8.0), (c1.F_STOP, 12.0)):
            fr = roll_case(load, math.radians(g), k2, steps=8)
            mm = [metrics(u, fg, th) for u, fg, th, _, _ in fr]
            out.append("{:4.1f} mm, {:3.0f} MPa, {:3.1f} plume(s)".format(max(m["u_root"] for m in mm), max(m["sigma"] for m in mm), min(m["n_eff"] for m in mm)))
        w = np.trapezoid([(1 + prof(x)) * (R_BIG + (R_SMALL - R_BIG) * x / A) for x in XG], XG) * 2 * math.pi / math.cos(ALPHA) * T_SKIN * c1.RHO
        print("  {:<52} croisière : {} | tension maxi : {} | peaux {:.0f} g".format(label, out[0], out[1], w * 1000))


if __name__ == "__main__":
    main()
