# DirtWing — ÉTUDE : risque de torsion de la lame à la compression, tenue par les cames et les rails.
# Usage : py -3.13 cad/solidcraft/studies/st04_torsion.py          (calcul seul, n'écrit rien)
#
# Question : la lame comprimée peut-elle sortir de son plan (se coucher en vrillant), et que
# doivent tenir les cames et les rails pour l'empêcher ?
# Modèle : déversement d'une poutre fléchie (flexion latérale + torsion), sections mesurées,
# moment de flexion M(s) = P x y(s) tiré du solveur de lame. Deux cas d'appui aux bouts :
#   - "lacet libre"  : la chape empêche le bout de vriller, mais le laisse pivoter en lacet ;
#   - "lacet bloqué" : came et rails empêchent aussi le lacet (bout encastré latéralement).
# SIMPLIFICATIONS, à garder en tête : la courbure propre de l'arc est négligée (poutre droite
# équivalente), le gauchissement aussi ; module de cisaillement G = 4 GPa TYPIQUE pour du verre
# unidirectionnel (3 à 5), non mesuré. Le résultat est un ordre de grandeur, pas une garantie.
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np  # noqa: E402
import dw_blade  # noqa: E402

G_MODULUS = 4000.0          # MPa, cisaillement verre UD / époxy                         TYPIQUE
STROKE = 160.0              # course de lame étudiée (mm)
MISALIGN_MM = 2.0           # défaut latéral supposé entre la ligne d'effort et le plan de la lame
MISALIGN_DEG = 1.0          # défaut de vrillage supposé d'une chape par rapport à l'autre
PLAY = 0.3                  # jeu fonctionnel par patin (mm)
RAILS = {                   # nom : (E MPa, D ext, épaisseur ou None si plein, masse volumique g/mm3)
    "tige alu pleine de 8 (étude actuelle)": (70000.0, 8.0, None, 2.7e-3),
    "tube alu 7075 de 20 x 1,5": (70000.0, 20.0, 1.5, 2.7e-3),
    "tube carbone de 16 x 1,5 (membrure du treillis)": (100000.0, 16.0, 1.5, 1.6e-3),
    "tube carbone de 20 x 1,5": (100000.0, 20.0, 1.5, 1.6e-3),
}


def torsion_constant(w, t):
    a, b = max(w, t), min(w, t)
    return a * b ** 3 * (1 / 3 - 0.21 * b / a * (1 - b ** 4 / (12 * a ** 4)))


def buckling(blade, stroke):
    """Rapport moment critique / moment appliqué, lacet libre puis lacet bloqué."""
    st = blade.state(stroke)
    n = len(st.points)
    h = blade.L / (n - 1)
    e = blade.p["e_modulus"]
    s = [i * h for i in range(n)]
    ei_lat = np.array([e * blade.thickness(v) * blade.width(v) ** 3 / 12 for v in s])
    gj = np.array([G_MODULUS * torsion_constant(blade.width(v), blade.thickness(v)) for v in s])
    m0 = np.array([st.force * p[1] for p in st.points])                      # N.mm
    k = np.zeros((n - 2, n - 2))                                             # -(GJ phi')' , phi = 0 aux bouts
    for i in range(1, n - 1):
        g0, g1 = (gj[i - 1] + gj[i]) / 2 / h, (gj[i] + gj[i + 1]) / 2 / h
        k[i - 1, i - 1] = g0 + g1
        if i > 1:
            k[i - 1, i - 2] = -g0
        if i < n - 2:
            k[i - 1, i] = -g1
    b = np.diag((m0 ** 2 / ei_lat * h)[1:-1])
    c = (m0 / ei_lat * h)[1:-1]
    d = float(np.sum(h / ei_lat))
    out = []
    for mat in (b, b - np.outer(c, c) / d):
        vals = np.linalg.eigvals(np.linalg.solve(k, mat)).real
        out.append(1 / math.sqrt(max(vals)))
    twist = float(np.sum(h / gj)) / 4                                         # rad par N.mm, couple au milieu, bouts tenus
    return st, max(m0), out[0], out[1], twist, ei_lat, gj


def main():
    for label, hgt, inset in (("chape 120, recul 100 (hypothèse retenue)", 120.0, 100.0), ("chape 80, recul 60 (pour mémoire)", 80.0, 60.0)):
        blade = dw_blade.Blade(pin_height=hgt, pin_inset=inset)
        print("\n=== " + label + " ===")
        print("  rigidité au bout / au milieu : flexion utile {:.0f} / {:.0f} N.m2 ; flexion latérale {:.0f} / {:.0f} N.m2 ; torsion {:.0f} / {:.0f} N.m2".format(
            blade.ei(0) / 1e6, blade.ei(blade.L / 2) / 1e6,
            *[v / 1e6 for v in (blade.p["e_modulus"] * blade.thickness(0) * blade.width(0) ** 3 / 12,
                                blade.p["e_modulus"] * blade.thickness(blade.L / 2) * blade.width(blade.L / 2) ** 3 / 12,
                                G_MODULUS * torsion_constant(blade.width(0), blade.thickness(0)),
                                G_MODULUS * torsion_constant(blade.width(blade.L / 2), blade.thickness(blade.L / 2)))]))
        print("  course   effort   moment maxi   marge lacet libre   marge lacet bloqué")
        for stroke in (40.0, 80.0, 120.0, 160.0):
            st, m_max, free, fixed, twist, _, _ = buckling(blade, stroke)
            print("  {:5.0f}   {:5.0f} N   {:6.0f} N.m        x {:4.2f}              x {:4.2f}".format(stroke, st.force, m_max / 1e3, free, fixed))
        st, m_max, free, fixed, twist, _, _ = buckling(blade, STROKE)
        print("  souplesse en torsion de la lame seule : {:.1f} deg par N.m appliqué au milieu, bouts tenus".format(math.degrees(twist * 1e3)))
        if hgt != 120.0:
            continue
        # Moments que chaque came doit rendre aux rails, défauts supposés, amplifiés près du déversement
        amp = 1 / (1 - 1 / fixed) if fixed > 1 else float("inf")
        yaw = st.force * MISALIGN_MM / 1e3 * amp                              # N.m
        roll = m_max / 1e3 * math.radians(MISALIGN_DEG) * amp                 # N.m
        print("  défauts supposés : {:.0f} mm de désaxage, {:.0f} deg de vrillage ; amplification x {:.2f} (lacet bloqué)".format(MISALIGN_MM, MISALIGN_DEG, amp))
        print("  moments à tenir par came : lacet {:.0f} N.m, roulis {:.0f} N.m".format(yaw, roll))
        print("  base d'appui   effort par patin (lacet / roulis)   jeu angulaire pour {:.1f} mm de jeu".format(PLAY))
        forces = {}
        for name, base in (("flancs de came, rayon mini 100 : base 200", 200.0), ("flancs de came, chape 80, rayon mini 67 : base 134", 134.0),
                           ("chariot, patins espacés de 120", 120.0), ("chariot, patins espacés de 250", 250.0)):
            f = max(yaw, roll) * 1e3 / base
            forces[name] = f
            print("  {:52s} {:4.0f} N / {:4.0f} N    {:.2f} deg".format(name, yaw * 1e3 / base, roll * 1e3 / base, math.degrees(2 * PLAY / base)))
        load = forces["flancs de came, rayon mini 100 : base 200"]
        print("  rails : flèche sous {:.0f} N au milieu d'une portée de 150 (entre noeuds) et de 300 mm, et masse au mètre".format(load))
        for name, (e, d, t, rho) in RAILS.items():
            di = 0.0 if t is None else d - 2 * t
            inertia = math.pi / 64 * (d ** 4 - di ** 4)
            mass = rho * math.pi / 4 * (d ** 2 - di ** 2) * 1000
            print("  {:50s} {:.2f} mm / {:.2f} mm   {:4.0f} g/m".format(name, load * 150 ** 3 / (48 * e * inertia), load * 300 ** 3 / (48 * e * inertia), mass))


if __name__ == "__main__":
    main()
