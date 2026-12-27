# DirtWing — étude st34 : TALON 2 du bras oscillant (135 mm) et trajet du brin de compression dans la planche.
# Usage : py -3.13 cad/solidcraft/studies/st34_heel2_route.py     (Python pur ; écrit model/st34_trajet.png, aucun modèle)
#
# DÉCISION Steven 2026-12-26 (échange 138) : « Ok pour ton expérimentation avec le talon 2 » (étude st33 :
# talon à axe simple de 135 mm, bras de levier maximal quand le bras est à +19 deg, butée à 65 % de la compression).
#
# Ce que l'étude établit, avant tout script de modélisation :
# - où est l'axe du talon sur toute la course, dans le repère de la planche ;
# - où poser le renvoi de queue, et de combien la planche doit être prolongée derrière le pivot ;
# - la courbe de charge RÉELLE, avec un brin qui va de l'axe du talon au renvoi (il n'est horizontal qu'à peu près) ;
# - un trajet du brin jusqu'au fût, en deux brins symétriques le long des flancs, et la longueur de câble.
#
# Repère : origine au pivot du bras oscillant, x vers l'avant, z vers le haut, y à gauche. Dessus du pont à
# z = -48, dessous de la planche à z = -108. Compression = le bras tourne dans le sens qui lève la roue.
# Hypothèses [H] : celles de st33 (charge de croisière 755 N, loi du brin de la session pied de mât), réas de
# 40 mm de diamètre de fond de gorge, renvoi de queue au milieu de l'épaisseur, sans frottement.
import math
import os

import numpy as np

import st33_heel_cam as c

A, TH0 = c.HEELS["2  talon de 135 mm, levier maxi a +19 deg"]
TOP, BOTTOM = -48.0, -108.0
TAIL = -65.0                                         # arrière actuel de la planche (dw04 : pod_rear)
SHEAVE_R = 20.0                                      # [H] rayon de fond de gorge des réas
FOOT_U = 551.2 + 530.0                               # axe du fût : 530 mm devant l'axe de roue en croisière (asm_foot_ahead)
FLANK_Y = 204.0                                      # [H] milieu de la bande pleine au pivot (184 à 225 mm de l'axe)
MID = (TOP + BOTTOM) / 2


def pin(th):
    """Axe du talon : droit sous le pivot quand le bras est à TH0, il y arrive par l'arrière."""
    a = math.radians(270.0 + th - TH0)
    return A * math.cos(a), A * math.sin(a)


def study(sx):
    """Renvoi de queue en (sx, MID) : le brin arrive par-dessous le réa (tangence prise au centre, à SHEAVE_R près)."""
    ths = np.linspace(c.DROOP, c.TH_END, 601)
    rows = []
    for th in ths:
        px, pz = pin(th)
        dx, dz = sx - px, MID - pz
        n = math.hypot(dx, dz)
        rows.append((th, px, pz, n, (pz * dx - px * dz) / n))          # longueur axe -> renvoi ; bras de levier, positif s'il retient la compression
    t = np.array(rows)
    ic = int(np.argmin(abs(t[:, 0] - c.CRUISE)))
    need = c.W * c.ARM * math.cos(math.radians(c.CRUISE)) / t[ic, 4]
    lo, hi = -60.0, 200.0
    for _ in range(60):                                                 # brin déjà tiré en croisière pour l'équilibre
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if c.tension(mid) < need else (lo, mid)
    s = (lo + hi) / 2 + (t[:, 3] - t[ic, 3])
    load = np.array([c.tension(v) for v in s]) * t[:, 4] / (c.ARM * np.cos(np.radians(t[:, 0])))
    return t, s, load, ic


def main():
    print("Talon 2 : axe a {:.0f} mm du pivot. Position de l'axe (x devant le pivot, profondeur sous le pivot) :".format(A))
    for name, th in (("detente", c.DROOP), ("croisiere", c.CRUISE), ("bras a 0 deg", 0.0), ("butee 65 %", c.TH_END)):
        x, z = pin(th)
        where = "dans l'epaisseur" if BOTTOM <= z <= TOP else ("{:.0f} mm sous la planche".format(BOTTOM - z) if z < BOTTOM else "{:.0f} mm au-dessus du pont".format(z - TOP))
        print("   {:12s} bras {:+5.1f} deg : x {:+6.1f}, {:5.1f} mm sous le pivot ({})".format(name, th, x, -z, where))
    back = min(pin(th)[0] for th in np.linspace(c.DROOP, c.TH_END, 200))
    print("L'axe recule jusqu'a x = {:.0f} : la planche s'arrete a x = {:.0f}.".format(back, TAIL))
    print()
    print("Renvoi de queue, au milieu de l'epaisseur : effet de sa position")
    print("   renvoi a x | planche prolongee de | charge detente | butee | raideur croisiere | brin croisiere -> butee")
    best = None
    for sx in (-180.0, -220.0, -260.0, -320.0):
        t, s, load, ic = study(sx)
        x = np.array([c.x_of(th) for th in t[:, 0]])
        stiff = (load[ic + 5] - load[ic - 5]) / (x[ic + 5] - x[ic - 5])
        ext = TAIL - (sx - SHEAVE_R - 25.0)                              # réa, puis 25 mm de matière derrière lui [H]
        print("   {:8.0f}   | {:6.0f} mm            | {:4.0f} N ({:3.0f} %) | {:4.0f} N ({:.2f} x) | {:+.2f} N/mm | {:3.0f} -> {:3.0f} mm (limite {:.0f})".format(
            sx, ext, load[0], 100 * load[0] / c.W, load[-1], load[-1] / c.W, stiff, s[ic], s[-1], c.S_MAX))
        if sx == -220.0:
            best = (sx, t, s, load, ic, ext)
    sx, t, s, load, ic, ext = best
    # trajet : axe du talon -> renvoi de queue (plan médian) -> palonnier -> deux brins vers les flancs -> le long
    # des flancs -> renvois avant -> sous le fût -> brin vertical. Longueurs en plan.
    run = [("axe du talon -> renvoi de queue", t[ic, 3]),
           ("renvoi de queue -> renvois de flanc (un par cote)", math.hypot(40.0, FLANK_Y)),
           ("le long du flanc, jusqu'a hauteur du fut", FOOT_U - (sx + 40.0)),
           ("flanc -> sous le fut", FLANK_Y)]
    print()
    print("Trajet propose (renvoi de queue a x = {:.0f}, planche prolongee de {:.0f} mm) :".format(sx, ext))
    for name, length in run:
        print("   {:50s} {:6.0f} mm".format(name, length))
    print("   longueur par cote : {:.0f} mm ; 3 renvois par cote entre le talon et le fut, plus le renvoi sous le socle".format(sum(v for _, v in run)))
    print("   allongement d'un cable de 5 mm en Dyneema sous 5 kN, sur cette longueur : environ {:.0f} mm [H : 1 % a 5 kN]".format(sum(v for _, v in run) * 0.01))
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return 0
    fig, ax = plt.subplots(1, 3, figsize=(18, 5.2))
    a = ax[0]
    a.fill_between([TAIL, 420.0], BOTTOM, TOP, color="#d9e2ec", label="planche actuelle")
    a.fill_between([sx - SHEAVE_R - 25.0, TAIL], BOTTOM, TOP, color="#f6c177", label="prolongement de queue")
    for name, th, col in (("détente", c.DROOP, "#2a9d8f"), ("croisière", c.CRUISE, "#264653"), ("butée 65 %", c.TH_END, "#e76f51")):
        px, pz = pin(th)
        ex, ez = 300.0 * math.cos(math.radians(th)), 300.0 * math.sin(math.radians(th))
        a.plot([0, ex], [0, ez], color=col, lw=3, alpha=0.5)
        a.plot([0, px], [0, pz], color=col, lw=3)
        a.plot([px, sx], [pz, MID], color=col, lw=1, ls="--")
        a.plot(px, pz, "o", color=col, label="axe du talon, " + name)
    a.add_patch(plt.Circle((sx, MID), SHEAVE_R, fill=False, color="k"))
    a.plot(0, 0, "k+", ms=12)
    a.set(title="Vue de côté, autour du pivot (mm)", xlabel="devant le pivot →", aspect="equal", xlim=(sx - 80, 330), ylim=(-200, 160))
    a.legend(fontsize=7, loc="upper right")
    b = ax[1]
    b.fill([sx - 45, 1500, 1500, sx - 45], [-225, -225, 225, 225], color="#d9e2ec")
    b.fill([-20, 983, 983, -20], [-150, -72, 72, 150], color="white")
    b.fill([sx - 45, TAIL, TAIL, sx - 45], [-225, -225, 225, 225], color="#f6c177")
    for sg in (1, -1):
        b.plot([sx, sx + 40, FOOT_U, FOOT_U], [0, sg * FLANK_Y, sg * FLANK_Y, 0], color="#c1121f", lw=1.5)
        for q in ((sx + 40, sg * FLANK_Y), (FOOT_U, sg * FLANK_Y)):
            b.add_patch(plt.Circle(q, SHEAVE_R, fill=False, color="k"))
    b.plot([pin(c.CRUISE)[0], sx], [0, 0], color="#c1121f", lw=1.5, label="brin de compression")
    b.add_patch(plt.Circle((sx, 0), SHEAVE_R, fill=False, color="k"))
    b.add_patch(plt.Circle((FOOT_U, 0), 52, fill=False, color="#264653", lw=2, label="socle du fût"))
    b.plot(0, 0, "k+", ms=12)
    b.plot([551, 551], [-64, 64], color="gray", lw=6, alpha=0.5, label="roue")
    b.set(title="Vue de dessus : deux brins le long des flancs (schéma)", xlabel="devant le pivot →", aspect="equal")
    b.legend(fontsize=7, loc="upper right")
    d = ax[2]
    x = np.array([c.x_of(th) for th in t[:, 0]]) - c.X_C
    ideal = c.heel(A, TH0)
    d.plot(ideal[:, 1] - c.X_C, ideal[:, 2], color="gray", ls="--", label="st33 : brin horizontal")
    d.plot(x, load, color="#c1121f", label="avec le renvoi de queue à x = {:.0f}".format(sx))
    d.axhline(c.W, color="gray", ls=":")
    d.axvline(0, color="gray", ls=":")
    d.set(title="Charge de roue tenue (N)", xlabel="course de la roue depuis la croisière (mm)")
    d.grid(alpha=0.3)
    d.legend(fontsize=8)
    fig.suptitle("st34 — talon 2 (135 mm) : position, renvoi de queue, trajet du brin. Hypothèses : charge de croisière 755 N, réas de 40 mm")
    fig.tight_layout()
    path = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "model", "st34_trajet.png"))
    fig.savefig(path, dpi=110)
    print("Figure :", path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
