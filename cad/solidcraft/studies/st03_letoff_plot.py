# DirtWing — ÉTUDE : courbes de let-off comparées pour deux hauteurs de chape (image seule).
# Usage : py -3.13 cad/solidcraft/studies/st03_letoff_plot.py  ->  model/st03_letoff_chape.png
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import dw_blade  # noqa: E402
import dw_cam  # noqa: E402

CASES = (("chape 80 mm, recul 60", 80.0, 60.0, "#2a78d6"), ("chape 120 mm, recul 100", 120.0, 100.0, "#eb6834"))


def main():
    fig, ax = plt.subplots(figsize=(10, 5.6), dpi=100)
    for label, h, inset, color in CASES:
        blade = dw_blade.Blade(pin_height=h, pin_inset=inset)
        cam = dw_cam.Cam(blade, bore_d=18.0, seat_cap=math.hypot(h, inset) + 40)
        ax.plot(cam.x_draw, cam.f_draw, color=color, lw=2.2, label=label)
        ax.plot(cam.x_draw, cam.p_blade, color=color, lw=1.2, ls="--")
        i = max(range(len(cam.f_draw)), key=lambda k: cam.f_draw[k])
        ax.annotate("{:.0f} N".format(cam.f_draw[i]), (cam.x_draw[i], cam.f_draw[i]), xytext=(4, 6), textcoords="offset points", color=color)
        ax.annotate("{:.0f} N".format(cam.f_draw[-1]), (cam.x_draw[-1], cam.f_draw[-1]), xytext=(-48, 8), textcoords="offset points", color=color)
        print(label, "| pointe {:.0f} N a {:.0f} mm | vallee {:.0f} N | depart {:.0f} N | {:.0f} J | effort lame fin {:.0f} N | contrainte {:.0f} MPa".format(
            cam.f_draw[i], cam.x_draw[i], cam.f_draw[-1], cam.f_draw[0], cam.energy_j, cam.p_blade[-1], blade.state(cam.x_blade[-1]).stress))
        for x in (0, 20, 40, 60, 90, 120, 150, 180):
            print("   tirage {:3d} : {:5.0f} N".format(x, cam.at_draw(x)[3]))
    ax.set_xlabel("course de tirage (mm)")
    ax.set_ylabel("effort pour une lame (N)")
    ax.set_title("Effort au tirage (trait plein) et effort de la lame (pointillé) — let-off 75 %", loc="left", fontsize=11)
    ax.set_ylim(0, None)
    ax.grid(alpha=0.25)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, loc="lower center")
    fig.tight_layout()
    out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "model", "st03_letoff_chape.png")
    fig.savefig(out)
    print(out)


if __name__ == "__main__":
    main()
