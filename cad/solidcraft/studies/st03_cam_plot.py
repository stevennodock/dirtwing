# DirtWing — ÉTUDE : tracé de la loi de let-off et du profil des cames (image seule).
# Usage : py -3.13 cad/solidcraft/studies/st03_cam_plot.py   ->  model/st03_cam_law.png
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import dw_blade  # noqa: E402
import dw_cam  # noqa: E402

blade = dw_blade.Blade()
cams = [("A : axe de roue 25", dw_cam.Cam(blade), "#2f6fb5"), ("B : axe dédié 18", dw_cam.Cam(blade, bore_d=18.0), "#d04a1c")]
fig, ax = plt.subplots(1, 3, figsize=(16, 5))
c = cams[1][1]
ax[0].plot(c.x_draw, c.f_draw, color="#1b1c1f", lw=2.5, label="effort au tirage (avec cames)")
ax[0].plot(c.x_draw, c.p_blade, color="#e0a020", lw=2, ls="--", label="effort de la lame seule")
ax[0].set_xlabel("course de tirage (mm)"); ax[0].set_ylabel("effort (N), pour une lame")
ax[0].set_title("Let-off {:.0f} % : pointe {:.0f} N, vallée {:.0f} N".format(100 * c.let_off, c.f_peak, c.f_valley))
ax[0].set_ylim(0, 1800); ax[0].grid(alpha=0.3); ax[0].legend(loc="lower left")
for i, (label, cam, color) in enumerate(cams):
    a = ax[i + 1]
    pts = cam.outline() + [cam.outline()[0]]
    a.fill([p[0] for p in pts], [p[1] for p in pts], color=color, alpha=0.35)
    a.plot([p[0] for p in cam.track], [p[1] for p in cam.track], color=color, lw=2.5, label="piste de puissance")
    t = [2 * math.pi * k / 200 for k in range(201)]
    a.plot([cam.r_draw * math.cos(x) for x in t], [cam.r_draw * math.sin(x) for x in t], color="#1b1c1f", lw=1.5, ls="--", label="piste de tirage r = {:.0f}".format(cam.r_draw))
    a.plot([cam.p["bore_d"] / 2 * math.cos(x) for x in t], [cam.p["bore_d"] / 2 * math.sin(x) for x in t], color="#777", lw=1, label="axe")
    a.set_aspect("equal"); a.set_xlim(-100, 100); a.set_ylim(-100, 100); a.grid(alpha=0.3)
    a.set_title("Came {} (au repos), rotation {:.0f}°".format(label, math.degrees(cam.phi[-1])))
    a.set_xlabel("vers l'autre came →  (mm)"); a.legend(loc="upper right", fontsize=8)
fig.tight_layout()
model = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "model")
fig.savefig(os.path.join(model, "st03_cam_law.png"), dpi=90)

# Came fixe et bout de lame, à trois moments du tirage : la piste d'appui épouse la lame
fig, ax = plt.subplots(2, 3, figsize=(16, 10))
for row, (label, cam, color) in enumerate(cams):
    D = cam.p["draw_length"]
    for col, x in enumerate((0, D / 2, D)):
        a = ax[row][col]
        phi, xb, c, f, q = cam.at_draw(x)
        for pts, col2, alpha, lab in ((cam.placed(phi, seat=True), "#888888", 0.45, "piste d'appui (largeur de la lame)"),
                                      (cam.placed(phi), color, 0.55, "piste de puissance")):
            pts = pts + [pts[0]]
            a.fill([p[0] for p in pts], [p[1] for p in pts], color=col2, alpha=alpha, label=lab)
        a.plot([cam.r_draw * math.cos(u) for u in t], [cam.r_draw * math.sin(u) for u in t], color="#1b1c1f", lw=1.2, ls="--", label="piste de tirage")
        lv = _lever = dw_cam._interp(cam.x_draw, cam.lever, x)
        ang = -math.acos(lv / c)
        a.plot([lv * math.cos(ang), c], [lv * math.sin(ang), 0], color="#1a8a3a", lw=1.5, label="câble de puissance vers l'autre axe")
        o = blade.state(xb).outline(every=1) + [blade.state(xb).outline(every=1)[0]]
        a.fill([p[0] - cam.inset for p in o], [p[1] + cam.drop for p in o], color="#e0a020", label="lame")
        a.plot([0], [0], "k+", ms=10)
        a.set_aspect("equal"); a.set_xlim(-110, 190); a.set_ylim(-110, 160); a.grid(alpha=0.3)
        a.set_title("{} — tirage {:.0f} mm, came tournée de {:.0f}°".format(label, x, math.degrees(phi)), fontsize=10)
        if col == 0:
            a.legend(loc="upper left", fontsize=7)
fig.tight_layout()
out = os.path.join(model, "st03_cam_seat.png")
fig.savefig(out, dpi=90)
print(out)
