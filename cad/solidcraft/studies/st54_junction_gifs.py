"""st54 — Démonstration (temps 2) : GIF SCHÉMATIQUES des trois montages de jonction des ailes au brin commun.

Demande de Steven, 2026-12-27 (échange 204) : visualiser les trois options de l'étude st53.
Ce sont des SCHÉMAS DE PRINCIPE, pas la géométrie du modèle : ils montrent le chemin du brin, ce qui bouge, et combien
de brin chaque levier prend aux lames. Les longueurs de brin sont exactes (conservation de la longueur du brin), les
formes sont symboliques. Même scénario pour les trois : la roue se comprime de la détente à la croisière puis à la
butée ; une aile seule monte (un cône sur une pente) ; puis tout se cumule (roue en butée et deux ailes à plat).
Loi du brin (session pied de mât, calcul seul) : 3,66 kN en croisière, 7,31 kN lames à fond 82 mm plus loin, puis
tampon de 0,25 kN par mm. Écrit model/st54_m1_poulie_mobile.gif, _m2_roue_poulie_mobile.gif, _m3_balancier.gif.
"""
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import dw_common as dw  # noqa: E402

W, H = 980, 600
CRUISE, FULL, END = 25.0, 107.0, 132.0          # mm de brin pris aux lames : croisière, lames à fond, fin du tampon
RED, BLUE, GREY, DARK, YEL, GREEN = "#c0392b", "#2a62b8", "#8a929c", "#20242a", "#f1c40f", "#2e9e5b"
MODES = {
    "m1": {"file": "st54_m1_poulie_mobile.gif", "title": "1. POULIE MOBILE (talons d'ailes de 50 mm)", "amax": 25.0, "share": 1.0,
           "note": "le brin fait demi-tour sur une poulie portée par le palonnier : 2 demi-tours ajoutés"},
    "m2": {"file": "st54_m2_roue_poulie_mobile.gif", "title": "2. ROUE EN POULIE MOBILE (talons d'ailes de 100 mm)", "amax": 50.0, "share": 0.5,
           "note": "le brin fait demi-tour au talon de la roue et finit sur le palonnier : 3 renvois ajoutés"},
    "m3": {"file": "st54_m3_balancier.gif", "title": "3. BALANCIER (talons d'ailes de 100 mm, talon de roue doublé)", "amax": 50.0, "share": 0.25,
           "note": "le brin finit sur un balancier : un bras vers la roue, l'autre vers les ailes ; aucun renvoi ajouté"},
}


def font(size):
    for name in ("segoeui.ttf", "arial.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


F_T, F_N, F_S = font(22), font(16), font(13)


def scenario():
    """(roue w, aile gauche, aile droite, légende) image par image ; ailes en part de leur course (0 à 1)."""
    out = []
    ease = lambda k, n: (1 - math.cos(math.pi * k / (n - 1))) / 2
    for k in range(14):
        out.append((25.0 * ease(k, 14), 0, 0, "roue : de la détente à la croisière"))
    for k in range(16):
        out.append((25.0 + 68.0 * ease(k, 16), 0, 0, "roue : de la croisière à la butée de compression"))
    for k in range(10):
        out.append((93.0 - 68.0 * ease(k, 10), 0, 0, "roue : retour en croisière"))
    for k in range(16):
        out.append((25.0, ease(k, 16), 0, "une aile seule monte (cône gauche sur une pente)"))
    out += [(25.0, 1, 0, "une aile seule à plat")] * 5
    for k in range(10):
        out.append((25.0, 1 - ease(k, 10), 0, "l'aile redescend"))
    for k in range(20):
        out.append((25.0 + 68.0 * ease(k, 20), ease(k, 20), ease(k, 20), "cumul : roue vers la butée, deux ailes vers le plat"))
    out += [(93.0, 1, 1, "cumul complet : roue en butée et deux ailes à plat")] * 8
    for k in range(12):
        out.append((93.0 - 68.0 * ease(k, 12), 1 - ease(k, 12), 1 - ease(k, 12), "retour en croisière"))
    return out


def tension(s):
    if s <= FULL:
        return 3.66 + (s - CRUISE) * (7.31 - 3.66) / 82.0
    return 7.31 + (s - FULL) * 0.25


def sheave(d, c, r=22, fixed=True):
    d.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], outline=DARK, width=3, fill="#e9ecef" if fixed else "#ffe9a8")
    d.ellipse([c[0] - 3, c[1] - 3, c[0] + 3, c[1] + 3], fill=DARK)


def spring(d, x0, x1, y, n=9, amp=16):
    pts = [(x0, y)] + [(x0 + (x1 - x0) * (k + 0.5) / n, y + (amp if k % 2 else -amp)) for k in range(n)] + [(x1, y)]
    d.line(pts, fill=GREEN, width=4, joint="curve")


def frame(mode, w, fl, fr, caption):
    m = MODES[mode]
    al, ar = fl * m["amax"], fr * m["amax"]
    pc = (al + ar) / 2                                  # déplacement du milieu du palonnier
    s = {"m1": w + 2 * pc, "m2": w + pc, "m3": w + pc / 2}[mode]
    s_real = min(s, END)
    img = Image.new("RGB", (W, H), "#f6f7f9")
    d = ImageDraw.Draw(img)
    d.text((20, 12), m["title"], fill=DARK, font=F_T)
    d.text((20, 42), m["note"], fill=DARK, font=F_N)
    d.text((20, 66), "Schéma de principe — " + caption, fill=BLUE, font=F_N)
    # lames (ressort) à gauche
    d.rectangle([20, 230, 30, 370], fill=DARK)
    xs = 150 + s_real
    spring(d, 30, xs, 300)
    d.text((40, 205), "lames (pied de mât)", fill=GREEN, font=F_S)
    # ailes en haut à droite : palonnier, talons, cônes
    xp = 600 + pc
    d.line([(xp + 40 + (al - pc), 110), (xp + 40 + (ar - pc), 210)], fill=DARK, width=7)        # palonnier
    d.line([(xp, 160), (xp + 40, 160)], fill=RED, width=3)
    for name, a, y, on in (("aile G", al, 110, fl > 0), ("aile D", ar, 210, fr > 0)):
        tip = (760 + a, y)
        d.line([(xp + 40 + (a - pc), y), tip], fill=RED, width=3)
        piv = (800, y + 34)
        d.line([piv, tip], fill=BLUE, width=7)                                                   # talon
        cone = (905, y + 34 + 30 - 0.9 * a * 50.0 / m["amax"])
        d.line([piv, cone], fill=BLUE, width=7)                                                   # branche
        d.ellipse([cone[0] - 20, cone[1] - 20, cone[0] + 20, cone[1] + 20], fill=YEL, outline=DARK, width=2)
        d.ellipse([piv[0] - 5, piv[1] - 5, piv[0] + 5, piv[1] + 5], fill=DARK)
        force = m["share"] * tension(s_real) * 1000.0 * 93.0 * (m["amax"] / 50.0) / 600.0
        d.text((790, y - 34), "{} : {}".format(name, "{:.0f} N au cône".format(force) if on else "butée basse"), fill=DARK, font=F_S)
    # roue en bas à droite
    dh = {"m1": w, "m2": w / 2, "m3": 2 * w}[mode]
    tip = (560 + dh, 400)
    piv = (800, 470)
    d.line([piv, tip], fill=DARK, width=8)                                                         # talon de la roue
    wheel = (880, 540 - 0.45 * w)
    d.line([piv, wheel], fill=DARK, width=8)
    d.ellipse([wheel[0] - 34, wheel[1] - 34, wheel[0] + 34, wheel[1] + 34], outline=DARK, width=8)
    d.ellipse([piv[0] - 6, piv[1] - 6, piv[0] + 6, piv[1] + 6], fill=RED)
    d.text((700, 560), "roue : {:.0f} mm de brin sur 93".format(w), fill=DARK, font=F_S)
    # chemin du brin
    if mode == "m1":
        p, f1, f2 = (xp - 22, 160), (430, 138), (430, 378)
        d.line([(xs, 300), (xs, 182)], fill=DARK, width=5)                                         # traverse en bout de lames
        d.line([(xs, 182), (p[0], 182)], fill=RED, width=3)
        d.arc([p[0] - 22, p[1] - 22, p[0] + 22, p[1] + 22], -90, 90, fill=RED, width=3)
        d.line([(p[0], 138), (f1[0], 116)], fill=RED, width=3)
        d.line([(f1[0] - 22, f1[1]), (f2[0] - 22, f2[1])], fill=RED, width=3)
        d.line([(f2[0], 400), tip], fill=RED, width=3)
        sheave(d, f1), sheave(d, f2), sheave(d, p, fixed=False)
        d.arc([f1[0] - 22, f1[1] - 22, f1[0] + 22, f1[1] + 22], 180, 270, fill=RED, width=3)
        d.arc([f2[0] - 22, f2[1] - 22, f2[0] + 22, f2[1] + 22], 90, 180, fill=RED, width=3)
        d.text((p[0] - 60, 196), "poulie mobile", fill=DARK, font=F_S)
    elif mode == "m2":
        h, g = (tip[0], 378), (430, 334)
        d.line([(xs, 300), (xs, 400), (h[0], 400)], fill=RED, width=3)
        d.line([(h[0], 356), (g[0], 356)], fill=RED, width=3)
        d.line([(g[0] - 22, g[1]), (g[0] - 22, 200), (xp, 160)], fill=RED, width=3)
        sheave(d, g), sheave(d, h, fixed=False)
        d.arc([h[0] - 22, h[1] - 22, h[0] + 22, h[1] + 22], -90, 90, fill=RED, width=3)
        d.arc([g[0] - 22, g[1] - 22, g[0] + 22, g[1] + 22], 90, 180, fill=RED, width=3)
        d.text((h[0] - 70, 410), "poulie au talon de roue", fill=DARK, font=F_S)
    else:
        xb = 330 + s_real
        top, bot = (330 + pc, 215), (330 + 2 * w, 385)
        d.line([(xs, 300), (xb, 300)], fill=RED, width=3)
        d.line([top, bot], fill=DARK, width=9)                                                     # balancier
        d.ellipse([xb - 6, 294, xb + 6, 306], fill=RED)
        d.line([top, (xp, 160)], fill=RED, width=3)
        d.line([bot, tip], fill=RED, width=3)
        d.text((xb - 30, 396), "balancier", fill=DARK, font=F_S)
    # jauge de course du brin
    gx, gy, gw = 60, 470, 500
    k = gw / END
    d.rectangle([gx, gy, gx + gw, gy + 26], outline=DARK, width=2, fill="white")
    d.rectangle([gx + FULL * k, gy + 2, gx + gw - 2, gy + 24], fill="#f5c6c0")
    d.rectangle([gx + 2, gy + 2, gx + max(2, s_real * k), gy + 24], fill=RED if s > FULL else GREEN)
    for x, label in ((CRUISE, "croisière"), (FULL, "lames à fond"), (END, "fin du tampon")):
        d.line([(gx + x * k, gy - 6), (gx + x * k, gy + 32)], fill=DARK, width=2)
        d.text((gx + x * k - 30, gy + 34), label, fill=DARK, font=F_S)
    d.text((gx, gy - 28), "brin pris aux lames : {:.0f} mm — tension {:.1f} kN".format(s, tension(s_real)), fill=DARK, font=F_N)
    if s > END:
        d.text((gx, gy + 56), "IMPOSSIBLE : il manque {:.0f} mm de brin, les ailes n'iraient pas à plat".format(s - END), fill=RED, font=F_N)
    elif s > FULL:
        d.text((gx, gy + 56), "lames à fond : le tampon s'écrase de {:.0f} mm".format(s - FULL), fill=RED, font=F_N)
    return img


def main():
    sc = scenario()
    for mode, m in MODES.items():
        frames = [frame(mode, *row) for row in sc]
        path = os.path.join(dw.MODEL_DIR, m["file"])
        frames[0].save(path, save_all=True, append_images=frames[1:], duration=90, loop=0, optimize=True)
        peak = max(row[0] + {"m1": 2.0, "m2": 1.0, "m3": 0.5}[mode] * (row[1] + row[2]) / 2 * m["amax"] for row in sc)
        frames[len(sc) - 15].save(os.path.join(dw.MODEL_DIR, m["file"].replace(".gif", "_cumul.png")))
        print("{} : {} images ; brin pris au cumul complet {:.0f} mm (lames a fond a {:.0f}, fin du tampon a {:.0f})".format(m["file"], len(frames), peak, FULL, END))
    print("st54 : schemas de principe, rien n'est enregistre dans le modele")


if __name__ == "__main__":
    main()
