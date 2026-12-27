# DirtWing — étude cp06 : SENS du chevauchement des plumes, sur trois cailloux de taille progressive.
# Usage : py -3.13 cad/solidcraft/studies/cones_plumes/cp06_overlap_direction.py
#
# Remarque de Steven (2026-12-24, échange 8 de la session cônes) : le chevauchement doit être dans l'autre
# sens. La plume comprimée par le sol doit agir sur ses PRÉDÉCESSEURS (celles qui sont déjà passées au sol),
# pas sur ses successeurs. Expérience de pensée : trois cailloux de taille croissante ; la roue se raidit
# quand le terrain se dégrade.
#
# Deux sens comparés, même plume d'aile que cp05 (rachis au bord, barbes, torsion du rayon comptée) :
#   sens +1 : la plume chargée appuie sur la SUIVANTE, celle qui arrive au sol (état de cp05) ;
#   sens -1 : la plume chargée appuie sur la PRÉCÉDENTE, celle qui vient de passer (demande de Steven).
# Terrains : cailloux croissants 5-10-15 mm, décroissants 15-10-5 mm, caillou seul de 15 mm ; un caillou par pas
# de plume ; axe tenu à sa hauteur de croisière (borne sévère).
# Correction par rapport à cp04 / cp05 : les cailloux défilent ici SANS GLISSER sous la roue (dans cp04 le
# caillou avançait de 150 mm pendant que la jante n'en parcourait que 87 ; chaque image restait un équilibre
# juste, mais l'enchaînement n'était pas un roulement).
# Même modèle réduit : quasi statique, sans inertie ni frottement. ORDRES DE GRANDEUR.
# Écrit model/cp06_*.gif.

import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cp01_constraint_chain as c1                   # noqa: E402
import cp04_rolling as r4                            # noqa: E402
import cp05_interlock as r5                          # noqa: E402

N, M, A, XS, RS, PAD, PITCH = r4.N, r4.M, r4.A, r4.XS, r4.RS, r4.PAD, r4.PITCH
STONE_R = 18.0                                       # mm — demi-largeur d'un caillou au sol
GAMMA = math.radians(8.0)                            # ouverture de croisière (proposée dans cp02)


def stones_height(stones, x, y):
    """Sol sous plusieurs cailloux : le plus haut l'emporte. Remplace r4.stone_height (un seul caillou)."""
    if not stones:
        return 0.0
    return max(hs * math.sqrt(max(0.0, 1 - ((x - xs) ** 2 + (y - ys) ** 2) / rs ** 2)) for hs, rs, xs, ys in stones)


r4.stone_height = stones_height                      # lu aussi par r5.ground et par r4.animate ; cp04 n'est pas modifié


def solve(h, roll, dsg, sense, stones=None):
    """sense = +1 : la plume i appuie sur i+1 (qui arrive au sol) ; -1 : sur i-1 (qui vient de passer)."""
    theta, need, kg = r5.ground(h, GAMMA, roll, stones)
    nu = N * M
    cg = r5.C_GEN.copy()
    cg[range(nu, nu + N), range(nu, nu + N)] = 1 / dsg["twist"]
    g_on, c_on = need > 0, np.zeros((N, M), bool)
    z = np.zeros(nu + N)
    for _ in range(80):
        a, b = np.zeros((nu + N, nu + N)), np.zeros(nu + N)
        sel = np.where(g_on)[0]
        a[sel, sel] += kg[sel]
        b[sel] += kg[sel] * need[sel]
        for i, p in zip(*np.where(c_on)):
            low = (i + sense) % N
            dof, coef, k = [i * M + p, low * M + p, nu + low], [1.0, -1.0, -dsg["lever"][p]], dsg["kb"][p]
            for r, cr in zip(dof, coef):
                b[r] += k * r4.REST_GAP * cr
                for s, cs in zip(dof, coef):
                    a[r, s] += k * cr * cs
        z = np.linalg.solve(np.eye(nu + N) + cg @ a, cg @ b)
        u, phi = z[:nu].reshape(N, M), z[nu:]
        g_new = (need - z[:nu]) > 0
        low_u = np.roll(u, -sense, axis=0) + np.roll(phi, -sense)[:, None] * dsg["lever"][None, :]
        c_new = ((u - low_u - r4.REST_GAP) > 0) & (dsg["kb"] > 0)
        if (g_new == g_on).all() and (c_new == c_on).all():
            break
        g_on, c_on = g_new, c_new
    fg = (kg * np.clip(need - z[:nu], 0, None)).reshape(N, M)
    return z[:nu].reshape(N, M), fg, theta, z[nu:]


def cruise_height(dsg, sense):
    lo, hi = -60.0, 0.0
    for _ in range(22):
        mid = (lo + hi) / 2
        _, fg, th, _ = solve(mid, 0.0, dsg, sense)
        lo, hi = (mid, hi) if np.sum(fg * np.cos(th)[:, None]) > c1.W_CRUISE else (lo, mid)
    return (lo + hi) / 2


def run(dsg, sense, heights, steps=64):
    """Les cailloux passent sous la première bande, un par pas de plume, sans glisser."""
    h0 = cruise_height(dsg, sense)
    hax = r4.axis_height(h0, GAMMA)
    r_roll = float(hax[0])                           # rayon de roulement au petit diamètre
    gap = PITCH * r_roll                             # un caillou par pas de plume
    start = 2 * gap                                  # chaque caillou arrive pile sous un rachis (cas le plus sévère)
    travel = 2 * start + gap * (len(heights) - 1)
    frames, twist, per_stone = [], 0.0, [0.0] * len(heights)
    for k in range(steps):
        d = travel * k / (steps - 1)
        stones = [(hs, STONE_R, A - 10.0, start + j * gap - d) for j, hs in enumerate(heights)]
        u, fg, th, phi = solve(h0, -d / r_roll, dsg, sense, stones)
        frames.append((u, fg, th, hax, stones))
        twist = max(twist, float(np.abs(phi).max()))
        j = int(np.argmin([abs(s[3]) for s in stones]))          # caillou le plus proche de l'aplomb de l'axe
        per_stone[j] = max(per_stone[j], r4.metrics(u, fg, th)["sigma"])
    return frames, twist, per_stone

def pname(i):
    """Nom de la plume dans la convention de Steven (cp07) : numérotation horaire, P12 en bas au départ."""
    return "P{}".format((N // 2 - i - 1) % N + 1)


def preload_view(name, title, frames, bare, sense=+1):
    """Vue rapprochée du contact : la plume de devant est-elle déjà rentrée avant de toucher le sol ?
    frames : avec chevauchement ; bare : même roulage, plumes indépendantes (référence)."""
    import matplotlib.pyplot as plt
    from matplotlib.animation import FuncAnimation, PillowWriter
    fig = plt.figure(figsize=(13, 6.0))
    ax1, ax2 = fig.add_axes([0.02, 0.05, 0.50, 0.80]), fig.add_axes([0.58, 0.14, 0.40, 0.66])
    cmap = plt.get_cmap("turbo")
    peak = [0.0]

    def draw(k):
        u, fg, theta, hax, stones = frames[k]
        u0 = bare[k][0]
        ax1.clear(); ax2.clear()
        for i in range(N):
            t = theta[i]
            if abs(t) > 4.5 * PITCH:
                continue
            col = cmap(min(1.0, max(0.0, u[i, 0] / r4.STOP)))
            r0, rf = r4.R_SMALL - u[i, 0], r4.R_SMALL - u0[i, 0]
            arc = np.linspace(t - 0.5 * PITCH, t + 0.5 * PITCH, 6)
            ax1.plot(rf * np.sin(arc), -rf * np.cos(arc), color="#a0a0a0", lw=1, ls=":")
            ax1.plot([70 * math.sin(t), (r0 - 3) * math.sin(t)], [-70 * math.cos(t), -(r0 - 3) * math.cos(t)], color=col, lw=5, solid_capstyle="round")
            tt = np.linspace(0, 1, 10)                      # du bord étroit Be (visible) au bord large Bi (recouvert), étagement dessiné exagéré
            wing, rw = t + sense * (0.30 - 1.42 * tt) * PITCH, r0 + 1.5 - 4.0 * tt
            ax1.plot(rw * np.sin(wing), -rw * np.cos(wing), color=col, lw=3)
            ax1.text(96 * math.sin(t), -96 * math.cos(t), pname(i), ha="center", va="center", fontsize=10, fontweight="bold", color="#1a1a1a", clip_on=True,
                     bbox={"facecolor": "white", "edgecolor": col, "lw": 1.5, "pad": 1.5})
            ax1.plot([(r0 + 0.5) * math.sin(t), (r0 + r4.PAD_T) * math.sin(t)], [-(r0 + 0.5) * math.cos(t), -(r0 + r4.PAD_T) * math.cos(t)], color="#202020", lw=7)
            if fg[i].sum() > 5:
                ax1.plot([(r0 + 9) * math.sin(t)], [-(r0 + 9) * math.cos(t)], marker="^", color="#d62828", ms=9)
        ys = np.linspace(-125, 125, 250)
        ax1.fill_between(ys, [-hax[0] + stones_height(stones, XS[0], y) for y in ys], -170, color="#c9b48a")
        ax1.annotate("", xy=(45, -56), xytext=(-45, -56), arrowprops={"arrowstyle": "-|>", "lw": 2.5, "color": "#1a1a1a"})
        ax1.text(0, -52, "la roue avance", ha="center", fontsize=10)
        ax1.text(122, -58, "DEVANT\nplumes qui vont\ntoucher le sol", ha="right", fontsize=9, color="#1a5fb4")
        ax1.text(-122, -58, "DERRIÈRE\nplumes qui ont\nquitté le sol", ha="left", fontsize=9, color="#555555")
        ax1.set_xlim(-125, 125); ax1.set_ylim(-165, -40); ax1.set_aspect("equal"); ax1.axis("off")
        ax1.set_title("Bas de la roue — couleur : rentrée de la plume ; triangle rouge : plume en appui ; pointillé : sans chevauchement", fontsize=8.5)
        near = [j for j in np.argsort(theta) if abs(theta[j]) < 4.5 * PITCH]
        xs = [math.degrees(theta[j]) for j in near]
        ax2.bar(xs, [u[j, 0] for j in near], width=10, color=[cmap(min(1.0, max(0.0, u[j, 0] / r4.STOP))) for j in near], label="avec chevauchement")
        ax2.bar(xs, [u0[j, 0] for j in near], width=10, fill=False, edgecolor="#202020", lw=1.6, ls="--", label="plumes indépendantes")
        for j, x in zip(near, xs):
            ax2.text(x, max(u[j, 0], u0[j, 0]) + 0.3, pname(j), ha="center", fontsize=8)
            if fg[j].sum() > 5:
                ax2.plot([x], [-0.6], marker="^", color="#d62828", ms=8)
        ahead = [u[j, 0] for j in near if theta[j] > 0 and fg[j].sum() < 1]
        peak[0] = max(peak[0], max(ahead) if ahead else 0.0)
        ax2.axvline(0, color="#808080", lw=0.8)
        ax2.set_xlim(-70, 70); ax2.set_ylim(-1.2, r4.STOP)
        ax2.set_xlabel("← derrière (déjà passées)        position autour du point bas (°)        devant (à venir) →", fontsize=8.5)
        ax2.set_ylabel("rentrée de la plume au petit diamètre (mm)", fontsize=9); ax2.legend(fontsize=8, loc="upper left")
        ax2.set_title("Plume de devant, pas encore au sol : déjà rentrée de {:.1f} mm".format(max(ahead) if ahead else 0.0), fontsize=10)
        fig.suptitle(title, fontsize=10.5)

    anim = FuncAnimation(fig, draw, frames=len(frames))
    anim.save(os.path.join(r4.OUT, name), writer=PillowWriter(fps=6))
    plt.close(fig)
    return peak[0]


def first_touch(frames):
    """Pour chaque plume qui vient toucher le sol : sa rentrée à l'image qui précède son premier appui."""
    out = []
    for i in range(N):
        on = [fr[1][i].sum() > 5 for fr in frames]
        ks = [k for k in range(1, len(frames)) if on[k] and not on[k - 1]]
        if ks:
            out.append(float(frames[ks[0] - 1][0][i, 0]))
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    terrains = (("croissants 5-10-15 mm", (5.0, 10.0, 15.0)), ("décroissants 15-10-5 mm", (15.0, 10.0, 5.0)), ("caillou seul de 15 mm", (15.0,)))
    senses = ((+1, "appui sur la SUIVANTE (qui arrive au sol) — cp05"), (-1, "appui sur la PRÉCÉDENTE (déjà passée) — demande"))
    keep = {}
    for kind in ("aile", "aile-raide"):
        dsg = r5.design(kind)
        print("\n" + dsg["label"])
        print("                                rentrée  | lame    | charge | plumes                           | demi-angle | torsion                        | lame, caillou par caillou")
        for sense, label in senses:
            print("  " + label)
            for name, heights in terrains:
                frames, twist, per_stone = run(dsg, sense, heights)
                keep[(kind, sense, name)] = frames
                print("     {:<25} {} | {}".format(name, r5.line(frames, twist), " / ".join("{:.0f}".format(s) for s in per_stone) + " MPa"))
    for sense, tag, txt in ((-1, "precedente", "appui sur la plume précédente"), (+1, "suivante", "appui sur la plume suivante")):
        r4.animate("cp06_cailloux_croissants_{}.gif".format(tag),
                   "Trois cailloux 5-10-15 mm, plume d'aile à rayon raide en torsion, {} — axe tenu à sa hauteur".format(txt),
                   keep[("aile-raide", sense, "croissants 5-10-15 mm")], "borne sévère")
    # Demande de Steven (échange 10) : voir la plume de DEVANT se contracter avant de toucher le sol.
    dsg = r5.design("aile-raide")
    free = dict(dsg, kb=np.zeros(M))
    bare, _, _ = run(free, +1, (5.0, 10.0, 15.0))
    for sense, tag, txt in ((+1, "devant", "la plume en appui pousse la plume de DEVANT"), (-1, "derriere", "la plume en appui pousse la plume de DERRIÈRE")):
        frames = keep[("aile-raide", sense, "croissants 5-10-15 mm")]
        peak = preload_view("cp06_appui_sur_plume_de_{}.gif".format(tag), "Trois cailloux 5-10-15 mm — {}".format(txt), frames, bare, sense)
        print("\n{} : plume de devant rentrée jusqu'à {:.1f} mm avant de toucher ; rentrée juste avant le premier appui, plume par plume : {} mm (indépendantes : {})".format(
            txt, peak, " / ".join("{:.1f}".format(v) for v in first_touch(frames)), " / ".join("{:.1f}".format(v) for v in first_touch(bare))))
    # Demande de Steven (échange 13) : refaire les trois cailloux et le caillou seul avec l'empilage OK de cp07
    # (Bi(n) sous Be(n+1), roue tournant dans le sens horaire) : c'est le sens +1, plumes nommées P(n).
    print("\nEMPILAGE OK (cp07), rayon raide en torsion — comparé aux plumes indépendantes")
    print("                                rentrée  | lame    | charge | plumes                           | demi-angle | torsion")
    for tag, name, heights in (("trois_cailloux", "cailloux 5-10-15 mm", (5.0, 10.0, 15.0)), ("caillou_seul", "caillou seul de 15 mm", (15.0,))):
        fr, tw, _ = run(dsg, +1, heights)
        br, btw, _ = run(free, +1, heights)
        print("   {:<28} {}".format(name + ", empilage OK", r5.line(fr, tw)))
        print("   {:<28} {}".format(name + ", indépendantes", r5.line(br, btw)))
        preload_view("cp06_empilage_ok_{}.gif".format(tag), "Empilage OK : Bi(n) sous Be(n+1) — {} — axe tenu à sa hauteur".format(name), fr, br, +1)
        for i in range(N):
            first = []
            for fs in (fr, br):                      # chaque cas avec SON propre instant de premier appui
                on = [f[1][i].sum() > 5 for f in fs]
                ks = [k for k in range(1, len(fs)) if on[k] and not on[k - 1]]
                first.append(fs[ks[0] - 1][0][i, 0] if ks else None)
            if first[0] is not None and first[1] is not None:
                print("      {} : rentrée de {:.1f} mm juste avant de toucher, {:.1f} mm au plus fort (indépendante : {:.1f} puis {:.1f})".format(
                    pname(i), first[0], max(f[0][i, 0] for f in fr), first[1], max(f[0][i, 0] for f in br)))


if __name__ == "__main__":
    main()
