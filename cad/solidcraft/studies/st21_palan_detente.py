# DirtWing — étude st21 : PALAN DE RETENUE EN DÉTENTE, complément du « palan trièdre » théorique.
# Usage : py -3.13 cad/solidcraft/studies/st21_palan_detente.py            (calcul + maquette SolidCraft)
#         py -3.13 cad/solidcraft/studies/st21_palan_detente.py --statique (calcul seul, Python pur)
#
# Demande de Steven du 2026-12-25 : analyser le modèle théorique de palan prévu pour la COMPRESSION
# (dépôt voisin foam-usinator-arm, etudes/palan-triedre : pt_statique.py, pt_modele.py, maquette
# outils/solidcraft/modele/palan-triedre.sc) et concevoir le système complémentaire qui RETIENT chaque
# composant lors de la DÉTENTE ; le ressort théorique (vert) est au milieu du modèle.
#
# Ce que fait le palan de compression : chaque câble tire un talon d'Achille vers le HAUT. Il ne
# travaille donc que dans un sens : dès que le ressort a rendu sa précharge, les câbles mollissent et
# rien ne retient les leviers (ailes G et D, bras oscillant).
#
# Système complémentaire construit ici (CHOIX DE CLAUDE, à valider par Steven) :
# - un tendon ANTAGONISTE par talon, attaché au même point, qui part vers le BAS (même bras de levier) ;
# - les deux tendons d'aile sont un seul câble, qui passe sur une moufle mobile (pt-retenue) : en roulis
#   une aile rend ce que l'autre prend, la retenue reste transparente, comme le câble 1 de compression ;
# - le brin de la moufle des ailes et le tendon du bras oscillant montent chacun vers l'AUTRE bout du
#   ressort : ils arrivent SÉPARÉMENT sur un palonnier rigide, qui pousse le plateau avant du ressort
#   vers l'arrière. Le ressort travaille ainsi dans les deux sens (compression par la tige et le plateau
#   arrière, détente par le palonnier et le plateau avant) ;
# - chaque brin a une COURSE LIBRE (noix coulissante dans le palonnier, [H]) : la retenue ne s'engage
#   qu'au-delà du débattement utile (Frontside, Backside, pompage).
# Pourquoi un palonnier rigide et pas une poulie qui égalise, en miroir exact de la compression : le
# calcul ci-dessous compare les deux. Avec la poulie, les leviers pendus s'échangent du câble et les
# ailes dépassent l'angle où leur coude touche les longerons.
#
# Dépend du dépôt voisin (variable PALAN_TRIEDRE, sinon ..\foam-usinator-arm\etudes\palan-triedre) :
# la maquette de compression est RECONSTRUITE par pt_modele.construire, le fichier .sc d'origine n'est
# ni ouvert ni modifié. Écrit dans cad/solidcraft/model/theoric/ : palan-triedre-detente.sc,
# st21_*.png, st21_detente.gif. Le modèle n'est enregistré que si tous les contrôles passent.
# [H] = hypothèse de Claude. Toutes les cotes de l'étude d'origine sont elles-mêmes des hypothèses.

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
SRC = os.environ.get("PALAN_TRIEDRE") or os.path.join(os.path.dirname(REPO), "foam-usinator-arm", "etudes", "palan-triedre")
OUT_DIR = os.path.join(HERE, "..", "model", "theoric")
OUT = os.path.abspath(os.path.join(OUT_DIR, "palan-triedre-detente.sc"))
sys.path.insert(0, SRC)
import pt_statique as st                    # noqa: E402

G = st.G
MM = 1000.0
# ---- hypothèses de la détente [H] : l'étude d'origine n'a pas de masse sur les leviers --------------
M_WING, LAMBDA_WING = 2.0, 0.70      # [H] masse d'une aile avec sa bille (kg), place de son centre de gravité le long de l'aile
M_ARM, LAMBDA_ARM = 4.0, 0.90        # [H] masse du bras oscillant avec la roue A (kg), place de son centre de gravité
DROP_WING = math.radians(26.0)       # [H] course libre des ailes : tombée MOYENNE des deux ailes au-delà du repos
DROP_ARM = math.radians(12.0)        # [H] course libre du bras oscillant au-delà du repos. Essai du 2026-12-25 à 20 deg : le talon
#                                      remonte dans le renvoi du tendon de compression (pt-pod-nez) ; limite calculée par arm_limit()
# ---- cotes reprises de pt_modele (coude d'aile, longerons) pour la limite géométrique des ailes
COUDE_R, LONGERON_Y, PLANCHE_Z = 18.0, 70.0, 130.0
NEZ_BOTTOM, ATTACHE_R = 55.0, 11.0   # bas du renvoi du tendon de compression au-dessus du talon du bras (115 - 30 - 30), rayon de l'attache


def arm_limit(rb):
    """Tombée du bras (au-delà du repos) où l'attache de son talon touche le renvoi du tendon de compression."""
    return math.asin((NEZ_BOTTOM - ATTACHE_R) / (rb * MM))


def wing_limit():
    """Tombée d'aile où le coude (diamètre 36) touche l'arête extérieure du longeron (y 70, z -130)."""
    lo, hi = 0.0, math.radians(89.0)
    for _ in range(60):
        mi = (lo + hi) / 2
        if PLANCHE_Z * math.cos(mi) - LONGERON_Y * math.sin(mi) > COUDE_R:
            lo = mi
        else:
            hi = mi
    return lo


class Retention:
    """Retenue de détente : mêmes talons que la compression (rayons r), course libre par brin."""

    def __init__(self, s):
        self.s = s
        self.rw, self.rb = s.r[0], s.r[2]
        self.a0, self.b0 = s.q0[0], s.q0[2]
        self.sw, self.sb = self.rw * DROP_WING, self.rb * DROP_ARM      # courses libres, au talon (m)
        self.cw = M_WING * G * LAMBDA_WING * st.L_AILE * st.SIN_P        # moment d'une aile pendue = cw . cos a
        self.cb = M_ARM * G * LAMBDA_ARM * st.L_BRAS                     # moment du bras pendu = cb . cos b

    def travel(self, q):
        """Câble pris par la retenue (m) : moufle des ailes, tendon du bras oscillant."""
        return self.rw * ((q[0] - self.a0) + (q[1] - self.a0)) / 2, self.rb * (q[2] - self.b0)

    def hang_rigid(self):
        """Leviers pendus, pod tenu en l'air, ressort déchargé : palonnier RIGIDE (deux brins séparés).
        Rend tombée des ailes, du bras, course e du plateau avant, tensions (aile, bras)."""
        def f(e):
            a, b = self.a0 + (self.sw + e) / self.rw, self.b0 + (self.sb + e) / self.rb
            return st.K * e - 2 * self.cw * math.cos(a) / self.rw - self.cb * math.cos(b) / self.rb, a, b
        lo, hi = 0.0, 0.05
        for _ in range(80):
            mi = (lo + hi) / 2
            if f(mi)[0] < 0:
                lo = mi
            else:
                hi = mi
        _, a, b = f(lo)
        return a, b, lo, self.cw * math.cos(a) / self.rw, self.cb * math.cos(b) / self.rb

    def hang_equalized(self):
        """Même situation avec une POULIE sur le plateau avant (miroir exact du câble 2) : même tension
        dans le brin des ailes et dans le tendon du bras, qui s'échangent donc du câble."""
        def f(t):
            a = math.acos(min(1.0, t * self.rw / (2 * self.cw)))
            b = math.acos(min(1.0, t * self.rb / self.cb))
            e = 2 * t / st.K
            return (self.rw * (a - self.a0) - self.sw) + (self.rb * (b - self.b0) - self.sb) - 2 * e, a, b, e
        lo, hi = 1e-9, min(2 * self.cw / self.rw, self.cb / self.rb)
        for _ in range(80):
            mi = (lo + hi) / 2
            if f(mi)[0] > 0:
                lo = mi
            else:
                hi = mi
        _, a, b, e = f(lo)
        return a, b, e, lo / 2, lo


def figure_pose(s, ff, i):
    """Pose i (0 à 140) de l'animation d'origine : (zA, tangage, roulis, gamma). Repris de pt_modele.pose."""
    def ramp(a, b):
        return 0.5 - 0.5 * math.cos(math.pi * (i - a) / (b - a))
    f, g, dz = 0.0, 0.0, 0.0
    if 10 <= i < 35:
        f = ff * ramp(10, 35)
    elif 35 <= i < 55:
        f = ff * (1 - ramp(35, 55))
    elif 55 <= i < 80:
        f = -ff * ramp(55, 80)
    elif 80 <= i < 100:
        f = -ff * (1 - ramp(80, 100))
    elif 100 <= i < 120:
        dz = -0.06 * math.sin(math.pi * (i - 100) / 20)
    elif i >= 120:
        g = math.radians(40) * math.sin(math.pi * (i - 120) / 20)
    if dz:
        return st.H_A + dz, 0.0, 0.0, 0.0
    zA, t = s.equilibre(f, g)
    return zA, t, f, g


def statics(c):
    """Calcul de la retenue. c : contrôleur (méthodes vrai / egal). Rend (système, retenue, résultats)."""
    s = st.Systeme()
    r = Retention(s)
    deg = math.degrees
    ff = s.roulis_figure(+1)
    lim = wing_limit()
    print("Compression (étude d'origine) : P {:.0f} N au repos, précharge {:.1f} mm, talons {:.1f} mm (ailes) et {:.1f} mm (bras)".format(
        s.p0, s.d0 * MM, r.rw * MM, r.rb * MM))
    # 1. sans retenue : le ressort ne suit les leviers que sur sa précharge
    db = s.d0 / (s.parts[2] * r.rb)
    print("\n1. Sans retenue")
    print("  le ressort a rendu sa précharge après {:.1f} deg de tombée du bras oscillant seul ({:.0f} mm à la roue A) ;".format(
        deg(db), st.L_BRAS * (math.sin(r.b0 + db) - math.sin(r.b0)) * MM))
    print("  au-delà les câbles mollissent : ailes et bras pendent librement. Le coude d'une aile touche le longeron à {:.1f} deg de tombée ;".format(deg(lim)))
    print("  le talon du bras touche le renvoi de son tendon {:.1f} deg après le repos.".format(deg(arm_limit(r.rb))))
    # 2. la retenue ne gêne pas les figures
    tw = tb = -1.0
    for i in range(141):
        zA, t, f, _ = figure_pose(s, ff, i)
        w, b = r.travel(st.tombees(zA, t, f))
        tw, tb = max(tw, w), max(tb, b)
    print("\n2. Débattement utile (141 poses : stable, Frontside, Backside, pompage, levier du ressort)")
    print("  câble pris au plus : moufle des ailes {:.1f} mm (course libre {:.1f}), tendon du bras {:.1f} mm (course libre {:.1f})".format(
        tw * MM, r.sw * MM, tb * MM, r.sb * MM))
    c.vrai("retenue des ailes jamais engagee sur les figures", tw < r.sw, "{:.1f} < {:.1f} mm".format(tw * MM, r.sw * MM))
    c.vrai("retenue du bras jamais engagee sur les figures", tb < r.sb, "{:.1f} < {:.1f} mm".format(tb * MM, r.sb * MM))
    q = st.tombees(*figure_pose(s, ff, 35)[:3])
    c.vrai("Frontside : une aile rend ce que l'autre prend (moufle de retenue immobile a 2 mm pres)", abs(r.travel(q)[0]) < 0.002,
           "{:.2f} mm".format(r.travel(q)[0] * MM))
    # 3. leviers pendus : palonnier rigide contre poulie égalisatrice
    a, b, e, t_w, t_b = r.hang_rigid()
    a2, b2, e2, t_w2, t_b2 = r.hang_equalized()
    print("\n3. Pod en l'air, leviers pendus (ailes {:.1f} kg, bras et roue A {:.1f} kg [H])".format(M_WING, M_ARM))
    print("  {:<34} {:>10} {:>10} {:>10} {:>12} {:>12}".format("", "ailes", "bras", "plateau", "T aile", "T bras"))
    for nom, v in (("palonnier rigide (retenu)", (a, b, e, t_w, t_b)), ("poulie égalisatrice (miroir exact)", (a2, b2, e2, t_w2, t_b2))):
        print("  {:<34} {:>8.1f}° {:>8.1f}° {:>8.2f} mm {:>10.0f} N {:>10.0f} N".format(nom, deg(v[0]), deg(v[1]), v[2] * MM, v[3], v[4]))
    c.vrai("palonnier : ailes retenues avant le longeron", a < lim, "{:.1f} < {:.1f} deg".format(deg(a), deg(lim)))
    c.vrai("palonnier : bras retenu avant le renvoi du tendon de compression", b - r.b0 < arm_limit(r.rb),
           "{:.1f} < {:.1f} deg".format(deg(b - r.b0), deg(arm_limit(r.rb))))
    c.vrai("palonnier : equilibre du plateau (K.e = 2 T aile + T bras)", abs(st.K * e - 2 * t_w - t_b) < 1e-3, "{:.1f} N".format(st.K * e))
    c.vrai("palonnier : les deux brins sont tendus", t_w > 0 and t_b > 0)
    c.vrai("poulie egalisatrice : meme tension dans les deux brins", abs(2 * t_w2 - t_b2) < 1e-6)
    eq_ok = a2 < lim
    print("  poulie égalisatrice : ailes à {:.1f} deg pour une limite de {:.1f} deg -> {}".format(
        deg(a2), deg(lim), "passe" if eq_ok else "le coude touche le longeron : NON retenu"))
    # 4. retenue engagée alors que le ressort est encore chargé, et détente brusque
    e_pre = 0.5 * st.K * s.d0 ** 2
    e_drop = 2 * r.cw * (math.sin(a) - math.sin(r.a0)) + r.cb * (math.sin(b) - math.sin(r.b0))
    e_dyn = math.sqrt(2 * (e_pre + e_drop) / st.K)
    print("\n4. Efforts")
    print("  brin engagé, ressort encore chargé : le plateau avant ne décolle qu'au-delà de {:.0f} N au palonnier ;".format(s.p0))
    print("    la retenue est alors une butée franche (le tendon du bras porte {:.0f} N en compression au repos).".format(s.parts[2] * s.p0))
    print("  détente brusque, borne haute : précharge {:.1f} J + chute des leviers {:.1f} J reprises par le ressort par l'autre bout :".format(e_pre, e_drop))
    print("    plateau avant {:.1f} mm, {:.0f} N au palonnier (du même ordre que la compression au repos, {:.0f} N).".format(e_dyn * MM, st.K * e_dyn, s.p0))
    return s, r, {"a": a, "b": b, "e": e, "ff": ff, "lim": lim}


# ====================================== maquette SolidCraft ======================================
ZD = -120.0                 # plan BAS des brins de retenue : sous la course des talons, au-dessus de la planche (-130)
ZH = 145.0                  # plan HAUT : au-dessus du ressort (115), sous la moufle de compression (150) et la masse
RP = 15.0                   # rayon des poulies de retenue
YW, YMR = -32.0, 15.0       # brin des ailes : à droite du plan médian ; demi-écartement des brins sur la moufle de retenue
YB = 32.0                   # tendon du bras : à gauche (le talon du bras est à gauche)
XM, XU = -85.0, -50.0       # moufle de retenue au repos ; poulie de pied de la remontée
RB, RT = 18.0, 12.0         # poulies du tendon du bras : sous le talon, en tête
ZBAS = -150.0               # axe de la poulie sous le talon du bras : sous sa course en compression (-119), à l'extérieur du longeron
LIFT = 300.0                # levée du pod pour la pose en l'air (mm)
VIOLET, GREY, GREEN = "#8030B0", "#8A9099", "#209040"


def build_retention(d, s, ptm, us):
    """Ajoute le circuit de retenue à la maquette de compression (pose de construction : repos)."""
    P, barre, X, Y, Z, HA = ptm.P, ptm.barre, ptm.X, ptm.Y, ptm.Z, ptm.HA
    cyl, box, origin = ptm.cylindre, ptm.boite, ptm.origine
    ra, rb, zb = s.r[0] * MM, s.r[2] * MM, ptm.ZB
    n = "pt-pod-det-"
    # ---- ailes : tendon antagoniste sous chaque talon, renvoi vers le centre, poulie de centre, moufle de retenue
    for k, sy in (("g", 1.0), ("d", -1.0)):
        xt, yt = ptm.X_AILE[k.upper()], -sy * ra
        yr = yt + sy * RP                                    # axe du renvoi (axe x)
        yc = YW - YMR - RP if k == "g" else YW + YMR + RP    # axe de la poulie de centre (axe z)
        yl = YW - YMR if k == "g" else YW + YMR              # brin qui part vers la moufle
        barre(d, n + "fil1{}a".format(k), P(xt, yt, 0), P(xt, yt, ZD + RP), 6)             # tendon antagoniste : du talon vers le bas
        cyl(d, n + "renvoi" + k, P(xt - 8, yr, ZD + RP), X, 2 * RP, 16)
        barre(d, n + "fil1{}b".format(k), P(xt, yr, ZD), P(xt, yc, ZD), 6)                 # vers le centre, sous les moyeux
        cyl(d, n + "centre" + k, P(xt + RP, yc, ZD - 8), Z, 2 * RP, 16)
        barre(d, n + "fil1{}c".format(k), P(xt + RP, yl, ZD), P(XM, yl, ZD), 6)            # vers la moufle de retenue
        # supports : console sortie du longeron, poteau et axe du renvoi ; axe de la poulie de centre
        y0, y1 = sorted((-sy * ptm.CREUX[1] - sy * 30, yr - sy * 6))
        box(d, n + "console" + k, xt + 10, y0, HA + zb - 15, 12, y1 - y0, 15)
        barre(d, n + "poteau" + k, P(xt + 16, yr, zb), P(xt + 16, yr, ZD + RP), 10)
        barre(d, n + "axe" + k, P(xt + 16, yr, ZD + RP), P(xt - 8, yr, ZD + RP), 8)
        barre(d, n + "pivot" + k, P(xt + RP, yc, zb - 15), P(xt + RP, yc, ZD + 8), 8)
    xd = ptm.X_AILE["D"] + RP                                                              # traverse sous la poulie de centre de l'aile D
    box(d, n + "traverse", xd - 6, -ptm.CREUX[1], HA + zb - 15, 12, 2 * ptm.CREUX[1], 15)
    # ---- brin de la moufle : remonte derrière la charnière A jusqu'au plan haut, puis va au palonnier
    barre(d, n + "fil2a", P(XM, YW, ZD), P(XU, YW, ZD), 6)
    cyl(d, n + "pied", P(XU, YW - 8, ZD + RP), Y, 2 * RP, 16)
    barre(d, n + "fil2b", P(XU + RP, YW, ZD + RP), P(XU + RP, YW, ZH - RP), 6)
    cyl(d, n + "tete", P(XU + 2 * RP, YW - 8, ZH - RP), Y, 2 * RP, 16)
    barre(d, n + "fil2c", P(XU + 2 * RP, YW, ZH), P(320, YW, ZH), 6)
    barre(d, n + "mat", P(XU + 2 * RP, -55, zb), P(XU + 2 * RP, -55, ZH - RP), 10)
    barre(d, n + "mat-axe", P(XU + 2 * RP, -55, ZH - RP), P(XU + 2 * RP, YW + 8, ZH - RP), 8)
    barre(d, n + "pied-poteau", P(XU, -55, zb), P(XU, -55, ZD + RP), 8)
    barre(d, n + "pied-axe", P(XU, -55, ZD + RP), P(XU, YW + 8, ZD + RP), 8)
    # ---- bras oscillant : tendon antagoniste sous le talon, demi-tour, remontée à l'extérieur, retour vers le plan médian
    yt, yo = 85.0, 85.0 + 2 * RB                              # talon du bras ; brin qui remonte
    barre(d, n + "fil3a", P(-rb, yt, 0), P(-rb, yt, ZBAS), 6)                              # tendon antagoniste du bras
    cyl(d, n + "renvoib", P(-rb - 8, yt + RB, ZBAS), X, 2 * RB, 16)
    barre(d, n + "fil3b", P(-rb, yo, ZBAS), P(-rb, yo, ZH - RT), 6)
    cyl(d, n + "teteb", P(-rb - 8, yo - RT, ZH - RT), X, 2 * RT, 16)                       # tient entre le renvoi de compression (z < 115) et le plan haut
    barre(d, n + "fil3c", P(-rb, yo - RT, ZH), P(-rb, YB + RB, ZH), 6)
    cyl(d, n + "coinb", P(-rb + RB, YB + RB, ZH - 8), Z, 2 * RB, 16)
    barre(d, n + "fil3d", P(-rb + RB, YB, ZH), P(320, YB, ZH), 6)
    box(d, n + "consoleb", -rb - 26, ptm.CREUX[1] + 30, HA + zb - 15, 12, 42, 15)
    barre(d, n + "matb", P(-rb - 20, 106, ZBAS - RB), P(-rb - 20, 106, ZH - RT), 10)
    barre(d, n + "matb-axe0", P(-rb - 20, yt + RB, ZBAS), P(-rb + 8, yt + RB, ZBAS), 8)
    barre(d, n + "matb-axe1", P(-rb - 20, yo - RT, ZH - RT), P(-rb + 8, yo - RT, ZH - RT), 8)
    barre(d, n + "coinb-pivot", P(-rb + RB, YB + RB, zb), P(-rb + RB, YB + RB, ZH + 8), 8)
    # ---- moufle de retenue (poulie mobile du câble des deux ailes)
    cyl(d, "pt-retenue", P(XM, YW, ZD - 8), Z, 2 * YMR, 16)
    # ---- ressort à double effet : plateaux, palonnier sur le plateau avant
    cyl(d, "pt-ressort-det-plateau-av", P(295, 0, ptm.Z2), X, 46, 4)
    cyl(d, "pt-ressort-det-plateau-ar", P(186, 0, ptm.Z2), X, 46, 4)
    barre(d, "pt-ressort-det-etrier", P(320, 0, ptm.Z2 + 8), P(320, 0, ZH), 10)
    cyl(d, "pt-ressort-det-palonnier", P(320, -40, ZH), Y, 12, 80)
    ptm.texte(d, "pt-sol-txt4", "RETENUE DE DETENTE (VIOLET)", -900, -100 - 70 * 4)
    # ---- rangement dans les composants existants, liaison de la moufle, couleurs
    d.call("component.move_features", features=us.fonctions(d, "pt-pod-det"), component="pt-pod")
    d.call("component.move_features", features=us.fonctions(d, "pt-ressort-det"), component="pt-ressort")
    d.call("component.move_features", features=us.fonctions(d, "pt-sol-txt4"), component="pt-sol")
    us.en_composant(d, "pt-retenue", "pt-retenue", fixe=False)
    o = P(XM, YW, ZD)
    d.call("joint.create", type="slider", name="pt-MR", a=origin("pt-pod", o, X, Y), b=origin("pt-retenue", o, X, Y), flip=True, quiet=True)
    co = sorted(us.corps(d))
    wheels = ("renvoi", "centre", "pied", "tete", "coinb")
    cables = [b for b in co if b.startswith(n) and ("fil" in b or b[len(n):].rstrip("gdb") in wheels or b[len(n):] in wheels)]
    d.call("appearance.assign", bodies=cables + ["pt-retenue", "pt-ressort-det-palonnier", "pt-ressort-det-etrier"], color=VIOLET, name="pt-c-retenue")
    d.call("appearance.assign", bodies=[b for b in co if b.startswith(n) and b not in cables], color=GREY, name="pt-c-retenue-supports")
    d.call("appearance.assign", bodies=["pt-ressort-det-plateau-av", "pt-ressort-det-plateau-ar"], color=GREEN, name="pt-c-plateaux")
    d.call("appearance.assign", bodies=["pt-sol-txt4"], color="#101010", name="pt-c-txt4")
    return len(cables)


JOINTS = ("pt-Z", "pt-T", "pt-R", "pt-AG", "pt-AD", "pt-BO", "pt-M", "pt-G", "pt-MR")


def model(c, s, r, res):
    sys.path.insert(0, os.path.join(SRC, "..", "..", "outils", "solidcraft"))
    import us_commun as us
    import pt_modele as ptm
    deg = math.degrees
    os.makedirs(OUT_DIR, exist_ok=True)

    def figure(i):
        zA, t, f, g = figure_pose(s, res["ff"], i)
        v = ptm.valeurs(s, zA, t, f, g)
        v["pt-MR"] = -max(0.0, r.travel(st.tombees(zA, t, f))[0]) * MM      # la moufle de retenue ne recule que si les deux ailes tombent
        return v

    def flight(k):
        """Pod levé, leviers qui tombent jusqu'à leur retenue (k de 0 à 1). Câbles de compression détendus : moufle laissée en place."""
        da, db = k * (res["a"] - r.a0), k * (res["b"] - r.b0)
        return {"pt-Z": k * LIFT, "pt-T": 0.0, "pt-R": 0.0, "pt-AG": -deg(da), "pt-AD": deg(da), "pt-BO": deg(db),
                "pt-M": 0.0, "pt-G": 0.0, "pt-MR": -r.rw * da * MM}

    with us.sc.headless(design=None, allow_paths=[os.path.abspath(OUT_DIR)]) as d:
        ptm.construire(d, s)
        n_cables = build_retention(d, s, ptm, us)
        c.egal("liaisons du schema", len([j for j in us.liaisons(d)["par_nom"] if j.startswith("pt-")]), 9)
        c.egal("corps violets (brins, poulies, moufle, palonnier)", n_cables + 3, 13 + 9 + 3)

        def pose(v):
            for j in JOINTS:
                d.call("joint.drive", joint=j, value=v[j], quiet=True)

        # ---- la maquette de compression est intacte : les trois roues touchent le sol aux poses d'origine
        for nom, i in (("stable", 0), ("Frontside", 35), ("Backside", 80), ("pompage", 110)):
            pose(figure(i))
            co = us.corps(d)
            low = [co[b]["bbox"]["min"][2] for b in ("pt-aileG-roue", "pt-aileD-roue", "pt-bras-roue")]
            c.vrai("{} : les trois roues touchent le sol".format(nom), max(abs(z) for z in low) < 0.05, "B {:.3f} C {:.3f} A {:.3f} mm".format(*low))
        # ---- pose en l'air : leviers pendus sur la retenue, aux angles du calcul
        pose(flight(1.0))
        co = us.corps(d)
        zw = LIFT + (st.H_A - st.L_AILE * st.SIN_P * math.sin(res["a"]) - st.R_ROUE) * MM
        za = LIFT + (st.H_A - st.L_BRAS * math.sin(res["b"]) - st.R_ROUE) * MM
        c.egal("en l'air : bas de la bille B", co["pt-aileG-roue"]["bbox"]["min"][2], zw, tol=0.05)
        c.egal("en l'air : bas de la bille C", co["pt-aileD-roue"]["bbox"]["min"][2], zw, tol=0.05)
        c.egal("en l'air : bas de la roue A", co["pt-bras-roue"]["bbox"]["min"][2], za, tol=0.05)
        bm = co["pt-retenue"]["bbox"]
        c.egal("en l'air : la moufle de retenue a recule de la course des talons d'aile", (bm["min"][0] + bm["max"][0]) / 2,
               XM - r.rw * (res["a"] - r.a0) * MM, tol=0.05)
        ptm_shot(d, "st21_en_l_air.png", {"target": [250, 0, 500], "yaw": 0.6, "pitch": 0.35, "distance": 2900})
        pose(figure(0))
        ptm_shot(d, "st21_repos.png", {"target": [200, 0, 330], "yaw": 0.6, "pitch": 0.45, "distance": 1600})
        ptm_shot(d, "st21_retenue_arriere.png", {"target": [-60, 0, 330], "yaw": 2.3, "pitch": 0.5, "distance": 1100})
        ptm_shot(d, "st21_retenue_dessus.png", {"target": [0, 0, 350], "yaw": 1.5708, "pitch": 1.45, "distance": 1300})
        # ---- étude de mouvement : les figures d'origine, puis l'envol et le retour
        steps, nf = ptm.PAS + 40, ptm.PAS
        seq = [figure(i) for i in range(nf + 1)] + [flight(0.5 - 0.5 * math.cos(math.pi * i / 20)) for i in range(1, 41)]
        d.call("motion.study", name="pt-detente", steps=steps,
               keys=[{"joint": j, "points": [[i, round(v[j], 4)] for i, v in enumerate(seq)]} for j in JOINTS])
        # ---- interférences : tous les corps mobiles contre tout le reste, sur les figures et sur l'envol
        mobiles = [b for b in us.corps(d) if b.startswith(("pt-aile", "pt-bras", "pt-ressort", "pt-moufle", "pt-retenue"))]

        def allowed(a, b):
            """Recouvrements voulus : contact au sol, pièce sur son axe, câble sur ce qu'il tire ou sur sa poulie."""
            for u, v in ((a, b), (b, a)):
                if u.startswith("pt-sol"):
                    return True
                if u == "pt-pod-axe" and v.startswith("pt-aile") and v.endswith(("-moyeu", "-coude", "-talon")):
                    return True
                if u == "pt-bras-axe" and v.startswith("pt-pod-oreille"):
                    return True
                if "-fil" in u and (v.endswith(("-attache", "-talon")) or v.startswith(("pt-moufle", "pt-ressort", "pt-retenue"))):
                    return True
            return False
        hits = {}
        checked = list(range(0, nf + 1, 5)) + list(range(nf + 4, steps + 1, 4))
        for i in checked:
            pose(seq[i])
            x = d.call("inspect.interference", bodies=mobiles, against="*", skip_within="occurrence", limit=300)
            if x["truncated"]:
                c.vrai("pas {} : releve d'interferences complet".format(i), False)
            for h in x["interferences"]:
                if not allowed(h["a"], h["b"]):
                    hits.setdefault("{} / {}".format(*sorted((h["a"], h["b"]))), []).append(i)
        for pair, at in sorted(hits.items()):
            print("  INTERFERENCE {} aux pas {}".format(pair, at))
        c.vrai("aucune interference sur {} poses (figures d'origine et envol)".format(len(checked)), not hits, "{} paire(s)".format(len(hits)))
        pose(figure(0))
        if c.echecs:
            return
        d.call("file.save", path=OUT)
        print("modele : " + OUT)
        gif = os.path.abspath(os.path.join(OUT_DIR, "st21_detente.gif")).replace("\\", "/")
        g = d.call("motion.export_animation", study="pt-detente", path=gif, samples=steps + 1, width=1280, height=720, fps=10,
                   grid=False, axes=False, camera={"target": [300, 0, 400], "yaw": 0.6, "pitch": 0.4, "distance": 2900})
        print("animation : {} ({} images, {:.0f} ko)".format(gif, g["frames"], g["bytes"] / 1024))


def ptm_shot(d, name, camera):
    path = os.path.abspath(os.path.join(OUT_DIR, name))
    try:
        d.tool("screenshot", path=path, source="model", width=1400, height=900, camera=camera)
    except Exception as e:                                   # une capture ratée n'est pas un écart du modèle
        print("  capture {} non ecrite : {}".format(name, e))


class Checks:
    """Même contrat que us_commun.Controles, pour le calcul seul (sans SolidCraft)."""

    def __init__(self):
        self.echecs, self.nb = [], 0

    def vrai(self, nom, cond, detail=""):
        self.nb += 1
        print("  {:<5} {} {}".format("OK" if cond else "ECART", nom, detail))
        if not cond:
            self.echecs.append(nom)
        return bool(cond)

    def egal(self, nom, mesure, attendu, tol=1e-6):
        return self.vrai(nom, abs(mesure - attendu) <= tol, "{:.4f} (attendu {:.4f})".format(mesure, attendu))


def main(argv):
    c = Checks()
    s, r, res = statics(c)
    if "--statique" not in argv and not c.echecs:
        print("\nMaquette SolidCraft")
        model(c, s, r, res)
    print("st21_palan_detente : {} controles, {} ecart(s){}".format(c.nb, len(c.echecs), "" if not c.echecs else " -> " + ", ".join(c.echecs)))
    return 1 if c.echecs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
