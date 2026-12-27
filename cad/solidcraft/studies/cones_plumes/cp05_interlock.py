# DirtWing — étude cp05 : plumes ENCHEVÊTRÉES comme celles d'une aile d'oiseau.
# Usage : py -3.13 cad/solidcraft/studies/cones_plumes/cp05_interlock.py
#
# Remarque de Steven (2026-12-24, échange 7 de la session cônes) sur l'animation du caillou de cp04 :
# erreur de conception, les plumes y sont indépendantes. Chaque plume doit APPUYER SUR LA PRÉCÉDENTE,
# comme des écailles de poisson, ou plutôt comme les plumes d'une aile d'oiseau.
# Constat : dans cp03 / cp04 les tuiles ne se touchent que par leur peau de 1 mm, à mi-distance entre deux
# rachis (rachis au milieu de la tuile) : le couplage est une lame de 1 mm en porte-à-faux, bien trop molle.
#
# Proposition étudiée ici, la « plume d'aile » :
# - le rachis est au BORD de la plume, côté dessus ; l'étendard (la partie plane) part d'un seul côté et passe
#   SOUS le rachis de la plume suivante ;
# - l'étendard est raidi par des BARBES : nervures qui partent du rachis vers la voisine, une tous les 10 mm ;
# - quand le sol enfonce une plume, son rachis écrase l'étendard de la précédente, qui porte par ses barbes
#   jusqu'à son propre rachis : l'effort passe de plume en plume, dans un seul sens ;
# - effort excentré : le rayon-ressort de la plume qui reçoit se VRILLE. C'est compté (un angle de torsion par
#   plume). Variante : rayon raide en torsion (deux lames en V, ou caisson).
# Même modèle réduit que cp04 (quasi statique, sans frottement). ORDRES DE GRANDEUR.
# Écrit model/cp05_*.gif.

import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cp01_constraint_chain as c1                   # noqa: E402
import cp04_rolling as r4                            # noqa: E402

N, M, A, XS, RS, PAD = r4.N, r4.M, r4.A, r4.XS, r4.RS, r4.PAD
PITCH = r4.PITCH
BARB_W, BARB_H = 2.0, 5.0                            # mm — section d'une barbe (une par station de 10 mm)
G_BLADE = c1.G_BLADE
J_SPOKE = 0.19 * r4.B_BLADE * r4.H_BLADE ** 3        # mm4 — torsion du rayon 9,7 x 7,1
K_TWIST = G_BLADE * J_SPOKE / (A / r4.COS_B)         # N.mm/rad — rayon-ressort vrillé sur sa longueur
C_GEN = np.zeros((N * M + N, N * M + N))             # souplesse généralisée : flexion des plumes, puis torsion
C_GEN[:N * M, :N * M] = r4.C_BIG


def design(kind):
    """kb : raideur du contact par station (N/mm) ; lever : bras de levier du contact sur la plume qui reçoit (mm) ;
    twist : raideur de torsion de la plume qui reçoit (N.mm/rad) ; on : stations où les plumes se recouvrent."""
    pitch = PITCH * RS
    if kind == "tuiles":                              # cp03 / cp04 : peau de 1 mm, contact à mi-distance, pas de torsion comptée
        return {"kb": r4.coupling(lambda x: 0.5), "lever": np.zeros(M), "twist": 1e12, "label": "tuiles de cp03 (rachis au milieu, peau de 1 mm)"}
    kb = 3 * r4.E_B * (BARB_W * BARB_H ** 3 / 12) / pitch ** 3
    if kind == "aile":
        return {"kb": kb, "lever": pitch, "twist": K_TWIST, "label": "plume d'aile : rachis au bord, barbes 2 x 5 mm"}
    if kind == "aile-racine":
        return {"kb": kb * (XS >= A / 2), "lever": pitch, "twist": K_TWIST, "label": "plume d'aile, barbes sur la moitié côté petit diamètre"}
    if kind == "aile-raide":
        return {"kb": kb, "lever": pitch, "twist": 8 * K_TWIST, "label": "plume d'aile, rayon 8 fois plus raide en torsion"}
    raise ValueError(kind)


def ground(h, gamma, roll, stone):
    theta = (np.arange(N) * PITCH + roll + math.pi) % (2 * math.pi) - math.pi
    hax = r4.axis_height(h, gamma)
    need, kg = np.zeros((N, M)), np.zeros((N, M))
    for i in range(N):
        ct = math.cos(theta[i])
        if ct < 0.3:
            continue
        for p in range(M):
            zg = r4.stone_height(stone, XS[p], (RS[p] + PAD[p]) * math.sin(theta[i]))
            need[i, p] = ((RS[p] + PAD[p]) * ct + zg - hax[p]) / ct
            kg[i, p] = r4.K_PAD if PAD[p] else r4.K_GROUND
    return theta, need.ravel(), kg.ravel()


def solve(h, gamma, roll, dsg, stone=None):
    """La plume i est AU-DESSUS de la plume i+1 : son rachis appuie sur l'étendard de i+1."""
    theta, need, kg = ground(h, gamma, roll, stone)
    nu = N * M
    C_GEN[range(nu, nu + N), range(nu, nu + N)] = 1 / dsg["twist"]
    g_on, c_on = need > 0, np.zeros((N, M), bool)
    z = np.zeros(nu + N)
    for _ in range(80):
        a, b = np.zeros((nu + N, nu + N)), np.zeros(nu + N)
        sel = np.where(g_on)[0]
        a[sel, sel] += kg[sel]
        b[sel] += kg[sel] * need[sel]
        for i, p in zip(*np.where(c_on)):
            low = (i + 1) % N
            dof, coef, k = [i * M + p, low * M + p, nu + low], [1.0, -1.0, -dsg["lever"][p]], dsg["kb"][p]
            for r, cr in zip(dof, coef):
                b[r] += k * r4.REST_GAP * cr
                for s, cs in zip(dof, coef):
                    a[r, s] += k * cr * cs
        z = np.linalg.solve(np.eye(nu + N) + C_GEN @ a, C_GEN @ b)
        u, phi = z[:nu].reshape(N, M), z[nu:]
        g_new = (need - z[:nu]) > 0
        low_u = np.roll(u, -1, axis=0) + np.roll(phi, -1)[:, None] * dsg["lever"][None, :]
        c_new = ((u - low_u - r4.REST_GAP) > 0) & (dsg["kb"] > 0)
        if (g_new == g_on).all() and (c_new == c_on).all():
            break
        g_on, c_on = g_new, c_new
    fg = (kg * np.clip(need - z[:nu], 0, None)).reshape(N, M)
    return z[:nu].reshape(N, M), fg, theta, z[nu:]


def loaded(load, gamma, roll, dsg):
    lo, hi = -60.0, 0.0
    for _ in range(22):
        mid = (lo + hi) / 2
        _, fg, th, _ = solve(mid, gamma, roll, dsg)
        lo, hi = (mid, hi) if np.sum(fg * np.cos(th)[:, None]) > load else (lo, mid)
    return (lo + hi) / 2


def roll_case(load, gamma, dsg, steps):
    frames, twist = [], 0.0
    for k in range(steps):
        roll = -2 * PITCH * k / steps
        h = loaded(load, gamma, roll, dsg)
        u, fg, th, phi = solve(h, gamma, roll, dsg)
        frames.append((u, fg, th, r4.axis_height(h, gamma), None))
        twist = max(twist, float(np.abs(phi).max()))
    return frames, twist


def stone_case(dsg, height, steps=36):
    gamma = math.radians(8.0)
    h0 = loaded(c1.W_CRUISE, gamma, 0.0, dsg)
    frames, twist = [], 0.0
    for k in range(steps):
        stone = (height, 18.0, A - 10.0, 75.0 - 150.0 * k / (steps - 1))
        u, fg, th, phi = solve(h0, gamma, -2.4 * PITCH * k / steps, dsg, stone)
        frames.append((u, fg, th, r4.axis_height(h0, gamma), stone))
        twist = max(twist, float(np.abs(phi).max()))
    return frames, twist


def line(frames, twist):
    ms = [r4.metrics(u, fg, th) for u, fg, th, _, _ in frames]
    worst = max(ms, key=lambda m: m["sigma"])
    carried = max(np.sum(fg.sum(axis=1) > 5) for _, fg, _, _, _ in frames)
    moved = max(np.sum(u[:, 0] > 0.5) for u, _, _, _, _ in frames)
    shear = G_BLADE * r4.H_BLADE * twist / (A / r4.COS_B)          # cisaillement de torsion dans le rayon vrillé
    return "{:5.1f} mm | {:3.0f} MPa | {:4.0f} N | {:2d} au sol, {:2d} qui fléchissent | {:4.1f}° | vrillage {:4.1f}°, cisaillement {:3.0f} MPa".format(
        max(m["u_root"] for m in ms), worst["sigma"], max(m["total"] for m in ms), int(carried), int(moved), max(m["half"] for m in ms), math.degrees(twist), shear)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    print("Raideur d'une plume au petit diamètre : {:.1f} N/mm ; torsion du rayon : {:.0f} N.mm/rad, soit {:.1f} N/mm vus à un pas ({:.0f} mm)".format(
        1 / r4.C_ONE[0, 0], K_TWIST, K_TWIST / (PITCH * RS[0]) ** 2, PITCH * RS[0]))
    print("Barbe de {:.0f} x {:.0f} mm : {:.0f} N/mm au petit diamètre, contre {:.1f} N/mm pour la peau de 1 mm de cp03\n".format(
        BARB_W, BARB_H, design("aile")["kb"][0], design("tuiles")["kb"][0]))
    print("                       rentrée  | lame    | charge | plumes                           | demi-angle | torsion")
    for kind in ("tuiles", "aile", "aile-racine", "aile-raide"):
        dsg = design(kind)
        print(dsg["label"])
        for name, runner in (("croisière 129 N", lambda: roll_case(c1.W_CRUISE, math.radians(8.0), dsg, 8)),
                             ("tension maxi 432 N", lambda: roll_case(c1.F_STOP, math.radians(12.0), dsg, 8)),
                             ("caillou de 15 mm", lambda: stone_case(dsg, 15.0, 24))):
            frames, twist = runner()
            print("   {:<19} {}".format(name, line(frames, twist)))
    dsg = design("aile")
    frames, _ = stone_case(dsg, 15.0)
    r4.animate("cp05_caillou_plumes_aile.gif", "Caillou de 15 mm, plumes enchevêtrées (rachis au bord, barbes) — axe tenu à sa hauteur", frames, "borne sévère")
    frames, _ = roll_case(c1.F_STOP, math.radians(12.0), dsg, 24)
    r4.animate("cp05_pente_amont_plumes_aile.gif", "Pente, petit diamètre contre la pente, plumes enchevêtrées — tension maxi", frames, "ouverture 12° (hypothèse)")
    barbs = N * M * BARB_W * BARB_H * float(np.mean(PITCH * RS)) * c1.RHO
    print("\nMasse des barbes : {:.0f} g pour le cône ({} par plume) ; une peau de 0,5 mm entre les barbes au lieu de 1 mm rend {:.0f} g".format(
        barbs * 1000, M, c1.skin_mass(0.5, 0.5) * 1000))


if __name__ == "__main__":
    main()
