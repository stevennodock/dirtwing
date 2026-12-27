# DirtWing — étude st60 : DOMAINE DE TENSION DE CROISIÈRE du ressort commun (calcul seul, aucun modèle ouvert).
# Usage : py -3.13 cad/solidcraft/studies/st60_tension_croisiere.py
# Demande de Steven du 2026-12-27 : effet combiné de la montée du pilote, des leviers de la planche et du recul du mât
# pour armer le ressort en croisière ; ni trop mou (inconduisible), ni trop dur (pas de rebond) ; tenir bosses, saut, réception.
#
# Modèle vertical : sol -> pneu -> roue -> [ressort commun] -> planche -> [ressort commun + jambes] -> pilote. Un seul ressort : la même tension
# pousse la roue vers le bas et la selle vers le haut. Coordonnée commune w (J) = travail pris au ressort si la tension restait celle de croisière :
# w = N0 z + Q0 d (z : roue comprimée, d : hanches descendues, depuis la croisière). rho(w) = tension / tension de croisière.
# Cette écriture ne dépend ni du diamètre des cames ni des rapports de palan : elle fixe la LOI, les gorges se calculent après.
# Mesuré sur la patte actuelle (st31) : 672 J à 500 MPa, 216 J en croisière. [H] = hypothèse de Claude.
import numpy as np

G, MP, MB, MW = 9.81, 95.0, 20.0, 8.0                 # kg : pilote, planche et mât [H], roue et bras [H]
LIFT = 0.40 * MP * G                                 # [H] portance de l'aile, celle de st26
U_MAX = 672.0                                        # J, deux lames à 500 MPa
Q0 = 420.0                                           # N, part du poids portée par le ressort sous la selle (st31, croisière)
FOOT = MP * G - LIFT - Q0                            # N, part portée par les pieds
N0 = MP * G - LIFT + MB * G                          # N, poussée du ressort sur la roue en croisière
Z_UP, Z_DROOP, D_LOW, D_UP = 0.308, -0.140, 0.442, -0.088      # m : roue (65 % de 474 mm, limite de la selle), détente ; hanches 400 et 930 mm
K_T, C_T = 1.0e5, 400.0                              # [H] pneu
K_J, C_J, C_A = 1500.0, 350.0, 120.0                 # [H] jambes du pilote, amortissement de l'aile
FRIC = 0.08                                          # [H] frottement des câbles et des axes, part de la tension
K_STOP, C_STOP = 1.5e5, 900.0                        # [H] butées
W_D = N0 * Z_DROOP + Q0 * D_UP                       # J, ressort détendu : roue pendante, pilote debout


def law(ec, r, q, low, hump):
    """rho(w) et butée des lames we : montée de 1 à r jusqu'à l'énergie U_MAX, descente vers low en détente, bosse de let-off hump sur le câble."""
    we = (U_MAX - ec) / (1 + (r - 1) / (q + 1))

    def rho(w):
        up = 1 + (r - 1) * (np.clip(w, 0, None) / we) ** q
        t = np.clip(w / W_D, 0, 1.3)
        return np.where(w >= 0, up, 1 - (1 - low) * t + hump * np.sin(np.pi * np.clip(t, 0, 1)) ** 2)
    return rho, we


def run(ec, r, q, low, hump, ground, v0=0.0, drop=False, T=2.0, dt=2e-4, taken=0.0, pad=2.0):
    """taken : brin déjà pris par les ailes et le lacet (mm) ; pad : raideur du tampon des lames (kN par mm de brin). Intègre toutes les variantes à la fois. Rend un dictionnaire de maxima et de durées."""
    rho, we = law(ec, r, q, low, hump)
    n = np.broadcast(ec, r, q, low, hump, v0).shape
    ones = np.ones(n)
    sag = (N0 + MW * G) / K_T
    z0, d0 = (Z_DROOP, D_UP) if drop else (0.0, 0.0)
    yw = ones * (0.0 if drop else -sag)
    yb, yp = yw - z0, yw - z0 - d0                   # hauteurs comptées depuis la croisière
    vw = vb = vp = -ones * v0
    out = {w: np.zeros(n) for w in ("g", "z", "d", "w", "air", "stop", "rms", "apex")}
    out["w"] -= 1e9
    low_t = np.zeros(n, bool)
    for i in range(int(T / dt)):
        gy, gv = ground(i * dt)
        z, d, dz, dd = yw - yb, yb - yp, vw - vb, vb - vp
        w = N0 * z + Q0 * d + np.asarray(taken) * S_C / 1e3
        wd = N0 * dz + Q0 * dd
        S = rho(w) * (1 + FRIC * np.tanh(wd / 40))
        blade = np.clip(w - we, 0, None)             # lames à fond : la butée prend le relais
        S = S + blade / S_C * 1e3 * np.asarray(pad) * 1e3 / S_C      # J à la tension de croisière -> mm de brin -> tension
        Fw = N0 * S + K_STOP * (np.clip(z - Z_UP, 0, None) - np.clip(Z_DROOP - z, 0, None)) + C_STOP * dz * ((z > Z_UP) | (z < Z_DROOP))
        Fs = Q0 * S + K_STOP * (np.clip(d - D_LOW, 0, None) - np.clip(D_UP - d, 0, None)) + C_STOP * dd * ((d > D_LOW) | (d < D_UP))
        Fj = np.clip(FOOT + K_J * d + C_J * dd, 0, None)
        ft = np.clip(-K_T * (yw - gy) - C_T * (vw - gv), 0, None) * (yw < gy)
        ap = (Fs + Fj + LIFT - C_A * vp) / MP - G
        ab, aw = (Fw - Fs - Fj) / MB - G, (ft - Fw) / MW - G
        vp, vb, vw = vp + ap * dt, vb + ab * dt, vw + aw * dt
        yp, yb, yw = yp + vp * dt, yb + vb * dt, yw + vw * dt
        load = (ap + G) / G
        out["g"] = np.maximum(out["g"], load)
        out["z"], out["d"], out["w"] = np.maximum(out["z"], z), np.maximum(out["d"], d), np.maximum(out["w"], w)
        out["stop"] = np.maximum(out["stop"], np.maximum(np.maximum(z - Z_UP, d - D_LOW), 0) * 1e3)
        out["air"] += (ft <= 0) * dt / T
        out["rms"] += ap ** 2 * dt / T
        low_t |= (vp > 0)
        out["apex"] = np.where(low_t, np.maximum(out["apex"], yp - gy), out["apex"])
    out["rms"], out["we"], out["blade"] = np.sqrt(out["rms"]) / G, we, np.clip(out["w"] - we, 0, None)
    return out


def flat(t):
    return 0.0, 0.0


def bumps(a, lam, v):
    k = 2 * np.pi * v / lam
    return lambda t: (a * (1 - np.cos(k * t)) * min(1, t * 2), a * k * np.sin(k * t) * min(1, t * 2))


def fall(h):
    """Vitesse d'arrivée d'une chute de h mètres, aile portante."""
    m = MP + MB + MW
    return np.sqrt(2 * (G - LIFT / m) * h)


def sink(ec, r, q, extra=.3):
    """Enfoncement statique (mm de roue) pour extra de charge en plus : mesure du mou."""
    rho, we = law(ec, r, q, .75, 0.0)
    w = np.linspace(0, 700, 7001)
    i = np.argmax(rho(w[:, None]) >= 1 + extra, axis=0)
    return np.where(rho(w[:, None])[-1] >= 1 + extra, w[i] / N0 * 1e3, 999.0)


THETA_P, THETA_V, THETA_M = 6.0, 12.0, 15.0           # deg de recul du mât : passage du sommet, début du creux, butée [H]
ARM_UP, HOLD, SAFE_DEG = 380.0, 95.0, 4.0            # [H] N.m que le pilote peut fournir pour armer (poids reculé de 25 cm, bras, aile) ; pour tenir (poids déplacé de 10 cm) ; marge avant détente intempestive (deg)
JOLT = 1.5                                           # [H] tension sur les bosses courantes, en croisières


def tilt(let):
    """Came de recul : moment / sommet selon l'angle, et énergie / sommet (rad)."""
    a = np.linspace(0, THETA_M, 601)
    s = np.clip((a - THETA_P) / (THETA_V - THETA_P), 0, 1)
    m = np.where(a < THETA_P, np.sin(np.pi / 2 * a / THETA_P), 1 - let * s * s * (3 - 2 * s))
    return a, m, float(np.sum((m[1:] + m[:-1]) / 2) * np.radians(a[1] - a[0]))


def tilt_verdict(A, let):
    a, m, k = tilt(let)
    top = A / k
    hold = top * (1 - let)
    fwd = a[(a <= THETA_V + 1.5) & (top * m * JOLT > 2 * HOLD)]      # secousse : le pilote tient au plus deux fois le moment confortable
    return top, hold, (THETA_V + 1.5 - fwd.max()) if len(fwd) else 15.0


# Bosses courantes : 12 cm tous les 3 m et 24 cm tous les 8 m, de 18 à 32 km/h. Les longues bosses de 40 cm au-delà de 36 km/h font décoller TOUTES les lois :
# c'est un saut, jugé par la réception, pas par la tenue de sol.
COMMON = ((.06, 3., 7.), (.12, 8., 5.), (.12, 8., 7.), (.12, 8., 9.))
MOU, AIR, BOUNCE = 150.0, .05, .15                   # [H] critères : enfoncement pour +30 % de charge (mm), part du temps en l'air, rebond du pilote après 0,6 m (m)


def evaluate(E, R, q=1.0, low=.75, hump=0.0, dt=4e-4):
    air = np.max([run(E, R, q, low, hump, bumps(a, l, v), T=2.5, dt=dt)["air"] for a, l, v in COMMON], axis=0)
    l6, l10 = (run(E, R, q, low, hump, flat, v0=fall(h), drop=True, T=2.0, dt=dt) for h in (.6, 1.0))
    return air, l6, l10, sink(E, R, q)


E_C, R_C, A_C, LET, S_C = 220.0, 2.0, 30.0, .78, 3656.0      # loi proposée : J en croisière, tension au fond / croisière, J du recul, let-off du recul, N de brin en croisière


def groove(ec=E_C, r=R_C, low=.75):
    """Rapport de la gorge (course des lames / course du brin) qui donne la loi avec les lames mesurées. Rend (énergie, course, tension, rapport)."""
    import st24_lames_base as s4
    pk = s4.Pack(2)
    rho, we = law(ec, r, 1.0, low, 0.0)
    w = np.concatenate([np.linspace(W_D, 0, 60), np.linspace(0, we, 120)[1:]])
    s = rho(w)
    e = np.concatenate(([0], np.cumsum((s[1:] + s[:-1]) / 2 * np.diff(w))))
    e += ec - e[59]
    x = np.linspace(1, 194, 800)
    ex, px = np.array([pk.n * float(pk.u(v)) for v in x]), np.array([pk.n * float(pk.p(v)) for v in x])
    xs = np.interp(e, ex, x)
    return w / S_C * 1e3, e, xs, S_C * s, S_C * s / np.interp(xs, x, px)


def sheet():
    import os
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "model", "theoric", "st60_domaine_tension.png")
    Es, Rs = np.arange(140., 321., 20.), np.arange(1.4, 2.61, .1)
    E, R = [a.ravel() for a in np.meshgrid(Es, Rs, indexing="ij")]
    air, a, b, mou = evaluate(E, R)
    ink, mute = "#1f2328", "#6b7280"
    fig, ax = plt.subplots(1, 3, figsize=(17, 5.6), gridspec_kw={"width_ratios": [1.25, 1, 1]})
    for i in range(len(E)):
        v = "mou" if mou[i] > MOU else "lames\nà fond" if a["blade"][i] > 0 or a["g"][i] > 2.6 else "saute" if air[i] > AIR else "peu de\nrebond" if a["apex"][i] < BOUNCE else "bon"
        ax[0].add_patch(plt.Rectangle((R[i] - .048, E[i] - 9.4), .096, 18.8, color={"mou": "#cfe0f5", "saute": "#f7d9b5", "lames\nà fond": "#f2c0bc", "peu de\nrebond": "#e5e7eb", "bon": "#1a7f4b"}[v]))
        ax[0].text(R[i], E[i], v, ha="center", va="center", fontsize=7, color="white" if v == "bon" else ink)
    ax[0].plot([1.6], [216], "o", ms=11, mfc="none", mec=ink, mew=2)
    ax[0].plot([R_C], [E_C], "*", ms=17, color="white", mec=ink)
    ax[0].set(xlim=(1.33, 2.67), ylim=(128, 332), xlabel="durcissement : tension au fond / tension de croisière", ylabel="énergie armée en croisière (J, sur 672)", title="Domaine de tension   (rond : aujourd'hui, étoile : proposé)")
    s, e, x, S, g = groove()
    ax[1].plot(s, S / 1e3, color="#1f5fbf", lw=2)
    ax[1].axvline(0, color=mute, lw=.8)
    ax[1].plot([0], [S_C / 1e3], "o", color=ink)
    ax[1].annotate("croisière\n{:.1f} kN".format(S_C / 1e3), (0, S_C / 1e3), (6, 2.75), color=ink)
    ax[1].annotate("lames à fond\n{:.1f} kN".format(S[-1] / 1e3), (s[-1], S[-1] / 1e3), (s[-1] - 34, S[-1] / 1e3 - .35), color=ink)
    ax[1].set(xlabel="brin tiré depuis la croisière (mm)", ylabel="tension du câble (kN)", title="Loi du câble commun : pas de détente", ylim=(0, 8))
    an, m, k = tilt(LET)
    top = A_C / k
    ax[2].plot(an, top * m, color="#1f5fbf", lw=2)
    ax[2].annotate("sommet {:.0f} N.m".format(top), (THETA_P, top), (THETA_P - .5, top + 8), color=ink)
    ax[2].annotate("croisière, tenue\n{:.0f} N.m".format(top * (1 - LET)), (13.5, top * (1 - LET)), (10.6, top * (1 - LET) + 22), color=ink)
    ax[2].set(xlabel="recul du pied de mât (deg)", ylabel="moment à fournir par le pilote (N.m)", title="Recul du mât : la détente est ici ({:.0f} %)".format(100 * LET), ylim=(0, top * 1.2), xlim=(0, 15))
    for w in ax:
        w.spines[["top", "right"]].set_visible(False)
        w.tick_params(colors=mute)
        w.title.set_fontsize(11)
    fig.tight_layout()
    fig.savefig(out, dpi=95)
    ok = [(E[i], R[i]) for i in range(len(E)) if mou[i] <= MOU and air[i] <= AIR and a["blade"][i] <= 0 and a["g"][i] <= 2.6 and a["apex"][i] >= BOUNCE]
    print("bons :", sorted({(float(q), round(float(z), 1)) for q, z in ok}))
    j = [0, 59, 100, 140, -1]
    print("gorge : brin mm, J, course lames mm, tension N, rapport", [(round(s[w]), round(e[w]), round(x[w]), round(S[w]), round(g[w], 2)) for w in j])
    print("recul : sommet {:.0f} N.m, tenue {:.0f}, marge {:.1f} deg, levier de came {:.0f} mm au sommet, {:.0f} en croisiere, brin avale {:.1f} mm".format(*tilt_verdict(A_C, LET), top / S_C * 1e3, top * (1 - LET) / S_C * 1e3, A_C / S_C * 1e3))


def main():
    import sys
    part = sys.argv[1] if len(sys.argv) > 1 else "domaine"
    if part == "planche":
        return sheet()
    if part == "domaine":
        E, R = [a.ravel() for a in np.meshgrid(np.arange(140., 321., 20.), np.arange(1.4, 2.81, .2), indexing="ij")]
        air, a, b, mou = evaluate(E, R)
        print("E\\R : verdict = M trop mou (+30 % de charge : plus de 150 mm) ; D decolle plus de 5 % du temps sur les bosses ; L lames a fond des 0,6 m ; R rebond de moins de 15 cm apres 0,6 m ; G plus de 2,6 g a 0,6 m ; . bon")
        print("       " + "  ".join("{:4.1f}".format(r) for r in np.unique(R)))
        for e in np.unique(E):
            print("{:4.0f}   ".format(e) + "  ".join("{:>4}".format((("M" if mou[i] > 150 else "") + ("D" if air[i] > .05 else "") + ("L" if a["blade"][i] > 0 else "") + ("R" if a["apex"][i] < BOUNCE else "") + ("G" if a["g"][i] > 2.6 else "")) or ".") for i in np.where(E == e)[0]))
        for e, r in ((216, 1.6), (180, 2.0), (200, 2.0), (220, 2.0), (240, 2.0)):
            v = evaluate(np.array([float(e)]), np.array([r]))
            print("E {:.0f} R {:.1f} : mou {:.0f} mm, decolle {:.0f} %, 0,6 m {:.1f} g, roue {:.0f} mm, hanches -{:.0f}, talonnage {:.0f} mm ; 1,0 m {:.1f} g, lames en trop {:.0f} J, talonnage {:.0f} mm".format(e, r, v[3][0], 100 * v[0][0], v[1]["g"][0], 1e3 * v[1]["z"][0], 1e3 * v[1]["d"][0], v[1]["stop"][0], v[2]["g"][0], v[2]["blade"][0], v[2]["stop"][0]))
        v = [evaluate(np.array([220.]), np.array([2.0]), dt=d) for d in (4e-4, 1e-4)]
        print("convergence du pas de temps : decolle {:.3f} / {:.3f}, g {:.3f} / {:.3f}".format(v[0][0][0], v[1][0][0], v[0][1]["g"][0], v[1][1]["g"][0]))
    if part == "butee":
        P, K = [a.ravel() for a in np.meshgrid([0., 16., 25., 41., 50., 66.], [.25, .5, 1.0, 2.0], indexing="ij")]
        o = np.ones(len(P))
        for h in (.6, 1.0):
            v = run(E_C * o, R_C * o, 1.0, .75, 0.0, flat, v0=fall(h), drop=True, T=1.0, dt=2e-4, taken=P, pad=K)
            print("chute {:.1f} m : brin deja pris par ailes et lacet | raideur du tampon kN/mm : ecrasement mm, tension maxi kN, g pilote, roue mm".format(h))
            for p in np.unique(P):
                print("  {:3.0f} mm | ".format(p) + " | ".join("{:.2f}: {:.1f} mm {:.1f} kN {:.1f}g {:.0f}".format(K[i], v["blade"][i] / S_C * 1e3, (R_C * S_C + v["blade"][i] / S_C * 1e6 * K[i]) / 1e3 if v["blade"][i] > 0 else float(law(E_C, R_C, 1.0, .75, 0.0)[0](v["w"][i])) * S_C / 1e3, v["g"][i], 1e3 * v["z"][i]) for i in np.where(P == p)[0]))
    if part == "bosse":                                                  # let-off mis sur le câble commun, juste avant la croisière
        H = np.array([0., .1, .2, .35, .6, 1.0])
        o = np.ones(6)
        air, a, b, mou = evaluate(220 * o, 2.0 * o, 1.0, .75, H)
        rho, _ = law(220., 2.0, 1.0, .75, H[:, None])
        w = np.linspace(W_D, 0, 400)
        print("let-off sur le cable commun : %", (100 * (1 - 1 / rho(w[None]).max(1))).round(), "| decolle %", (100 * air).round(1), "| g 0,6 m", a["g"].round(2), "| rebond du pilote m", a["apex"].round(2))
        x = run(220 * o, 2.0 * o, 1.0, .75, H, bumps(.03, 3., 7.), T=4.0, dt=4e-4)
        print("petites bosses 6 cm : g efficace", x["rms"].round(3), "decolle %", (100 * x["air"]).round(1))
        print("equilibre stable en croisiere (pente de tension juste sous la croisiere, par J) :", ((rho(np.array([[0.]])) - rho(np.array([[-5.]]))) / 5).ravel().round(4))
    if part == "recul":
        Ls = (.4, .5, .6, .65, .7, .75, .8, .85, .9, .95)
        print("A (J) \\ let-off : sommet N.m / tenue N.m / marge deg ; verdict S sommet trop dur, T tenue fatigante, I detente intempestive, C creux colle (moins de 20 N.m)")
        for A in (25., 35., 45., 55., 65., 80.):
            r = []
            for l in Ls:
                top, hold, mg = tilt_verdict(A, l)
                r.append("{:.0f}%:{:.0f}/{:.0f}/{:.1f}{}".format(100 * l, top, hold, mg, " " + (("S" if top > ARM_UP else "") + ("T" if hold > HOLD else "") + ("I" if mg < SAFE_DEG else "") + ("C" if hold < 20 else "") or "ok")))
            print("{:3.0f} | ".format(A) + " | ".join(r))


if __name__ == "__main__":
    main()
