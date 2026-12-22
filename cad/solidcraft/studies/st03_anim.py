# DirtWing — ÉTUDE : animations GIF des options à choisir pour le bras oscillant (images seules).
# Usage : py -3.13 cad/solidcraft/studies/st03_anim.py
#   model/st03_choix1_appui.gif   : piste d'appui sur la came  /  chape articulée séparée
#   model/st03_choix2_course.gif  : course de lame 160 mm      /  80 mm
#   model/st03_choix3_reas.gif    : grands réas sur l'axe de pivot / petits réas devant le pivot
# Vue de profil dans le repère du bras : axe de la came fixe à l'origine, pivot à droite,
# ventre de la lame vers le haut. Mêmes calculs que l'étude (dw_blade, dw_cam), rien d'autre.
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from PIL import Image  # noqa: E402
import dw_blade  # noqa: E402
import dw_cam  # noqa: E402

MODEL = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "model")
FRAMES = 18
CIRCLE = [2 * math.pi * k / 90 for k in range(91)]
BLUE, RED, GREEN, AMBER, DARK = "#2f6fb5", "#c01818", "#1a8a3a", "#e0a020", "#1b1c1f"


def tangent(c1, r1, c2, r2, side):
    """Points de tangence de la tangente extérieure commune à deux cercles (side = +1 dessus, -1 dessous)."""
    dx, dy = c2[0] - c1[0], c2[1] - c1[1]
    dist = math.hypot(dx, dy)
    k = (r1 - r2) / dist
    q = math.sqrt(1 - k * k) * side
    n = (k * dx / dist - q * dy / dist, k * dy / dist + q * dx / dist)
    return (c1[0] + r1 * n[0], c1[1] + r1 * n[1]), (c2[0] + r2 * n[0], c2[1] + r2 * n[1])


def circle(ax, c, r, **kw):
    ax.plot([c[0] + r * math.cos(t) for t in CIRCLE], [c[1] + r * math.sin(t) for t in CIRCLE], **kw)


def draw(ax, blade, cam, x, sheaves, clevis=False, pivot_x=None):
    """Dessine le mécanisme pour une course de tirage x. sheaves : [(centre, rayon, côté)] fixe puis mobile."""
    phi, xb, cax, f, q = cam.at_draw(x)
    st = blade.state(xb)
    o = st.outline(every=2)
    ax.fill([p[0] - cam.inset for p in o] + [o[0][0] - cam.inset], [p[1] + cam.drop for p in o] + [o[0][1] + cam.drop], color=AMBER, zorder=3)
    i = min(range(len(cam.x_draw)), key=lambda k: abs(cam.x_draw[k] - x))
    c, s = math.cos(-phi), math.sin(-phi)
    tx, ty = cam.track[i]
    contact = (c * tx - s * ty, s * tx + c * ty)
    for mirror, centre in ((None, (0.0, 0.0)), (cax, (cax, 0.0))):
        if cam.seat_r:
            pts = cam.placed(phi, mirror_chord=mirror, seat=True)
            ax.fill([p[0] for p in pts], [p[1] for p in pts], color="#9a9a9a", alpha=0.6, zorder=1)
        pts = cam.placed(phi, mirror_chord=mirror)
        ax.fill([p[0] for p in pts], [p[1] for p in pts], color=BLUE, alpha=0.75, zorder=2)
        circle(ax, centre, cam.r_draw, color=DARK, lw=1.2, ls="--", zorder=2)
        a = phi if mirror is None else -phi                      # repère tournant sur la piste de tirage
        ax.plot([centre[0], centre[0] + cam.r_draw * math.sin(a)], [centre[1], centre[1] + cam.r_draw * math.cos(a)], color=DARK, lw=1, zorder=2)
        ax.plot([centre[0]], [centre[1]], "k+", ms=8, zorder=5)
    ax.plot([contact[0], cax - cam.r_min], [contact[1], 0], color=RED, lw=1.4, zorder=4)             # câbles de puissance croisés
    ax.plot([cax - contact[0], cam.r_min], [contact[1], 0], color=RED, lw=1.4, zorder=4)
    for centre, (sc, sr, side) in zip(((0.0, 0.0), (cax, 0.0)), sheaves):                            # câbles de tirage
        p1, p2 = tangent(centre, cam.r_draw, sc, sr, side)
        ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color=GREEN, lw=1.6, zorder=4)
        circle(ax, sc, sr, color=GREEN, lw=2, zorder=4)
        ax.plot([p2[0], p2[0] + 70], [p2[1], p2[1] + side * 25], color=GREEN, lw=1.6, ls=":", zorder=4)
    if clevis:                                                   # chape boulonnée sur les deux trous du bout de lame
        for mirror in (False, True):
            pts = [(p[0], p[1], p[2], p[3]) for p in st.points[:10]]
            xs = [p[0] + math.sin(p[2]) * (p[3] / 2 + 3) for p in pts]
            ys = [p[1] - math.cos(p[2]) * (p[3] / 2 + 3) for p in pts]
            if mirror:
                xs = [st.chord - v for v in xs]
            ax.plot(xs, ys, color=DARK, lw=5, solid_capstyle="butt", zorder=4)
            ax.plot([xs[0], (st.chord if mirror else 0)], [ys[0], 0], color=DARK, lw=5, zorder=4)
    if pivot_x is not None:
        ax.plot([pivot_x], [0], "o", color="#555", ms=7, zorder=6)
        ax.annotate("pivot", (pivot_x, 0), xytext=(pivot_x - 25, -38), fontsize=8)
    ax.set_aspect("equal")
    ax.grid(alpha=0.25)
    return phi, xb, f, q


def curve(ax, cams, x_frac, title):
    for label, cam, color in cams:
        ax.plot(cam.x_draw, cam.f_draw, color=color, lw=2.2, label=label)
        x = x_frac * cam.p["draw_length"]
        ax.plot([x], [cam.at_draw(x)[3]], "o", color=color, ms=9)
    ax.set_xlabel("course de tirage (mm)")
    ax.set_ylabel("effort au tirage, une lame (N)")
    ax.set_ylim(0, 3200)
    ax.grid(alpha=0.3)
    ax.legend(loc="upper right", fontsize=8)
    ax.set_title(title, fontsize=10)


def save(name, render):
    fracs = [0.5 - 0.5 * math.cos(math.pi * k / (FRAMES - 1)) for k in range(FRAMES)]
    frames = []
    for u in fracs + fracs[::-1][1:-1]:
        fig = render(u)
        fig.canvas.draw()
        frames.append(Image.frombuffer("RGBA", fig.canvas.get_width_height(), bytes(fig.canvas.buffer_rgba())).convert("P", palette=Image.ADAPTIVE, colors=64))
        plt.close(fig)
    out = os.path.join(MODEL, name)
    frames[0].save(out, save_all=True, append_images=frames[1:], duration=110, loop=0)
    print(out)


def chape(save):
    """Came montée sur l'axe de la chape du bout de lame, pour trois hauteurs de chape."""
    cases = []
    for h, inset in ((37.5, 0.0), (80.0, 60.0), (120.0, 100.0)):
        blade = dw_blade.Blade(pin_height=h, pin_inset=inset)
        cam = dw_cam.Cam(blade, bore_d=18.0, seat_cap=math.hypot(h, inset) + 40)
        cases.append((h, inset, blade, cam))
        print("chape {:.0f}/{:.0f} : pointe {:.0f} N, vallee {:.0f} N, {:.0f} J, rotation {:.0f} deg, appui r {:.0f}-{:.0f}, contact {:.0f}/{:.0f}/{:.0f} mm, lame {:.0f}..{:.0f}".format(
            h, inset, cam.f_peak, cam.f_valley, cam.energy_j, math.degrees(cam.phi[-1]), cam.seat_min, max(cam.seat_r),
            cam.hug_min, cam.hug_mean, cam.hug_max, cam.contact_from, cam.contact_to))

    def render(u):
        fig, ax = plt.subplots(1, 3, figsize=(15, 6.4), dpi=72)
        for a, (h, inset, blade, cam) in zip(ax, cases):
            x = u * cam.p["draw_length"]
            pivot = cam.chord[0] + cam.r_max + 90
            phi, xb, f, q = draw(a, blade, cam, x, [((pivot, 0.0), 80.0, 1), ((pivot, 0.0), 80.0, -1)])
            st = blade.state(xb)
            x0, y0, t0, h0 = st.points[0]
            a.plot([0, x0 + math.sin(t0) * h0 / 2], [0, y0 - math.cos(t0) * h0 / 2], color=DARK, lw=4, zorder=6)   # chape
            a.set_xlim(-230, 330)
            a.set_ylim(-230, 330)
            a.set_title("Axe de chape à {:.0f} mm de la lame, reculé de {:.0f} mm\npointe {:.0f} N, vallée {:.0f} N, {:.0f} J par lame\ncontact came / lame : {:.0f} mm en moyenne, sur les {:.0f} premiers mm".format(
                h, inset, cam.f_peak, cam.f_valley, cam.energy_j, cam.hug_mean, cam.contact_to), fontsize=9)
            a.set_xlabel("tirage {:3.0f} mm — came tournée de {:3.0f}°".format(x, math.degrees(phi)))
        fig.tight_layout()
        return fig

    save("st03_choix4_chape.gif", render)


def main():
    blade = dw_blade.Blade()
    cam = dw_cam.Cam(blade, bore_d=18.0)                                   # étude actuelle : piste d'appui sur la came
    bare = dw_cam.Cam(blade, bore_d=18.0, seat=False)                      # cames à deux pistes + chape articulée
    # course courte : axe de came de 10 (avec 18, la came ne tournerait que de 98° et sa piste serait creuse)
    short = dw_cam.Cam(blade, bore_d=10.0, stroke_max=80.0, draw_length=90.0)

    def reas(c, big):
        pivot = c.chord[0] + c.r_max + 3 + 80 + 5
        if big:
            return pivot, [((pivot, 0.0), 80.0, 1), ((pivot, 0.0), 80.0, -1)]
        h = c.r_draw + 10 - 22
        return pivot, [((pivot - 40, h), 22.0, 1), ((pivot - 40, -h), 22.0, -1)]

    def choix1(u):
        fig, ax = plt.subplots(1, 2, figsize=(13, 6.2), dpi=72)
        for a, c, clev, title in ((ax[0], cam, False, "Option 1a — piste d'appui sur la came (étude actuelle)\ncontact came / lame sur 2 à 14 mm seulement"),
                                  (ax[1], bare, True, "Option 1b — came à deux pistes + chape articulée séparée\nboulonnée sur les deux trous du bout de lame")):
            pivot, sh = reas(c, True)
            phi, xb, f, q = draw(a, blade, c, u * c.p["draw_length"], sh, clevis=clev)
            a.set_xlim(-120, 260)
            a.set_ylim(-110, 250)
            a.set_title(title, fontsize=10)
            a.set_xlabel("came tournée de {:3.0f}° — bout de lame à {:2.0f}° — tirage {:3.0f} mm".format(
                math.degrees(phi), math.degrees(blade.state(xb).tip_angle), u * c.p["draw_length"]))
        fig.tight_layout()
        return fig

    def choix2(u):
        fig = plt.figure(figsize=(13, 8.6), dpi=72)
        for k, (c, title) in enumerate(((cam, "Option 2a — course de lame 160 mm, tirage 180 mm"), (short, "Option 2b — course de lame 80 mm, tirage 90 mm (axe de came de 10)"))):
            a = fig.add_subplot(2, 2, k + 1)
            pivot, sh = reas(c, True)
            phi, xb, f, q = draw(a, blade, c, u * c.p["draw_length"], sh, pivot_x=pivot)
            a.set_xlim(-110, 1010)
            a.set_ylim(-130, 330)
            a.set_title("{}\npointe {:.0f} N, vallée {:.0f} N, {:.0f} J par lame".format(title, c.f_peak, c.f_valley, c.energy_j), fontsize=10)
            a.set_xlabel("tirage {:3.0f} mm — effort {:4.0f} N — lame comprimée de {:3.0f} mm".format(u * c.p["draw_length"], f, xb))
        curve(fig.add_subplot(2, 1, 2), (("2a : course 160", cam, DARK), ("2b : course 80", short, RED)), u, "Effort au tirage pour une lame (let-off 75 % dans les deux cas)")
        fig.tight_layout()
        return fig

    def choix3(u):
        fig, ax = plt.subplots(2, 1, figsize=(13, 9), dpi=72)
        for a, big, title in ((ax[0], True, "Option 3a — deux réas de 160 mm de diamètre sur l'axe de pivot"),
                              (ax[1], False, "Option 3b — deux petits réas de 44 mm, 40 mm devant le pivot")):
            pivot, sh = reas(cam, big)
            draw(a, blade, cam, u * cam.p["draw_length"], sh, pivot_x=pivot)
            a.set_xlim(-110, 1080)
            a.set_ylim(-130, 330)
            a.set_title(title, fontsize=10)
        ax[1].set_xlabel("vert : câbles de tirage vers la planche — rouge : câbles de puissance croisés — tirage {:3.0f} mm".format(u * cam.p["draw_length"]))
        fig.tight_layout()
        return fig

    if "chape" in sys.argv:
        chape(save)
        return
    save("st03_choix1_appui.gif", choix1)
    save("st03_choix2_course.gif", choix2)
    save("st03_choix3_reas.gif", choix3)
    print("2a pointe {:.0f} vallee {:.0f} J {:.0f} ; 2b pointe {:.0f} vallee {:.0f} J {:.0f} r_d {:.1f} rot {:.0f} rmax {:.0f} courb {:.1f}".format(
        cam.f_peak, cam.f_valley, cam.energy_j, short.f_peak, short.f_valley, short.energy_j, short.r_draw,
        math.degrees(short.phi[-1]), short.r_max, min(short.curvature_radius)))
    print("1b r_d {:.1f} rot {:.0f} rmax {:.0f} pointe {:.0f}".format(bare.r_draw, math.degrees(bare.phi[-1]), bare.r_max, bare.f_peak))


if __name__ == "__main__":
    main()
