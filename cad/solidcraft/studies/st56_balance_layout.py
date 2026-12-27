"""st56 — Étude (temps 2) : IMPLANTATION DU BALANCIER 75 / 25, du palonnier des ailes et du talon de roue de 180 mm.

Décisions de Steven, 2026-12-27 (échanges 205 à 207) : balancier en bout de brin commun, 75 % pour la roue et 25 %
pour les ailes, avec plusieurs points d'accroche pour le réglage. Gabarits posés dans l'assemblage commun (rien
d'enregistré), sous le pont, à l'AVANT du fût :
  fût -> R (le brin part vers l'avant) -> BALANCIER (barre en travers, Z 483,5) ;
  bout « roue » du balancier -> demi-tour sur une poulie de nez -> longeron gauche (Y 128) -> C1 -> C2 orientable
      -> talon de roue de 180 mm (guide de queue de l'étude st55) ;
  bout « ailes » du balancier -> demi-tour sur une poulie de nez -> PALONNIER (barre en travers, Z 500) ;
  bouts du palonnier -> galets sous le pont -> têtes des talons d'ailes, à travers la platine du pied de mât.
Chaque pièce mobile est posée à ses positions extrêmes ; on relève les contacts avec tout le reste, sur le
débattement du bras, des ailes et du lacet. Les pièces fixes traversées sont listées : ce sont les ouvertures à faire.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dw_common as dw  # noqa: E402
import dw12_assembly as asm  # noqa: E402
import st34_heel2_route as r34  # noqa: E402
import st55_long_wheel_heel as s55  # noqa: E402

c = r34.c
PX, PZ = -551.2, 582.0
K = 0.75                                   # part de la roue
ZB, ZP = 483.5, 500.0                      # hauteur du balancier (et du brin commun), hauteur du palonnier
XB, XP, XN, GX = 720.0, 670.0, 920.0, 600.0   # 2e passe : tout recule, rien au-delà de X 980 (réserve du tampon)
#          # balancier et palonnier au repos, axe des poulies de nez
YW, YA = 30.0, -90.0     # 2e passe : bras de 30 et 90, le balancier ne touche plus le longeron droit
ZR = 512.0                # 2e passe : le brin de roue entre dans le longeron au-dessus de l'arbre d'aile
#                     # bouts « roue » et « ailes » du balancier ; brin commun à Y 0 : bras de 40 et 120
YR = 128.0                                 # brin de roue dans le longeron gauche
D_WHEEL, D_WING = 93.0 / K, 50.0           # course du bout « roue » et du milieu du palonnier
HEEL_Y, HEEL_LEN = 90.0, 100.0


def main():
    s55.REF["lv"] = [s55.lever(r34.A, r34.TH0, -220.0, r34.MID, th) for th in (c.DROOP, c.CRUISE, c.TH_END)]
    err, a, off, sx, sz, lv = s55.search(K, False)
    gx, gz = PX + sx, PZ + sz
    print("st56 - talon de roue : {} mm, calage {} deg, guide de queue a X {:.0f}, Z {:.0f} ; leviers {:.0f} / {:.0f} / {:.0f} mm".format(a, off, gx, gz, *lv))
    with dw.sc.headless(design=asm.OUT, allow_paths=[dw.MODEL_DIR]) as d:
        b = dw.bodies(d)
        hub = dw.bbox(b["dw-wing-l-hub"])
        wx, wz = (hub[0] + hub[3]) / 2, (hub[2] + hub[5]) / 2
        groups = {}

        def cyl(group, n, p, q, dia, color="#d9a21b"):
            v = [q[k] - p[k] for k in range(3)]
            ln = math.sqrt(sum(x * x for x in v))
            d.call("solid.cylinder", base=list(p), axis=[x / ln for x in v], diameter=dia, height=ln, operation="new", body_name="st56-" + n)
            d.call("appearance.assign", bodies=["st56-" + n], color=color)
            groups.setdefault(group, []).append("st56-" + n)

        disc = lambda g, n, x, y, z, dia, axis="z": cyl(g, n, [x, y, z - 7.0] if axis == "z" else [x, y - 7.0, z], [x, y, z + 7.0] if axis == "z" else [x, y + 7.0, z], dia)
        disc("poulies", "R", 550.0, 0.0, ZB + 20.0, 48.0, "y")
        rw, ra = (YR - YW) / 2, (0.0 - YA) / 2
        disc("poulies", "nez-roue", XN, YW + rw, ZB, 2 * rw + 8.0)
        disc("poulies", "nez-ailes", XN, YA + ra, (ZB + ZP) / 2, 2 * ra + 8.0)
        disc("poulies", "C1", gx + 20.0, YR - 20.0, gz, 48.0)
        for s, sg in (("l", 1.0), ("r", -1.0)):
            disc("poulies", "galet-" + s, GX, sg * HEEL_Y, ZP + 12.0, 24.0, "y")
        # balancier : repos ; roue en butée ; cumul complet (roue en butée, deux ailes à plat)
        for k, (dw_, dp) in enumerate(((0.0, 0.0), (D_WHEEL, 0.0), (D_WHEEL, D_WING), (0.0, D_WING))):
            cyl("balancier", "balancier-{}".format(k), [XB + dw_, YW, ZB], [XB + dp, YA, ZB], 18.0, "#20242a")
        # palonnier : repos ; aile gauche seule à plat ; deux ailes à plat ; aile droite seule
        for k, (al, ar) in enumerate(((0.0, 0.0), (50.0, 0.0), (50.0, 50.0), (0.0, 50.0))):
            cyl("palonnier", "palonnier-{}".format(k), [XP - al, HEEL_Y, ZP], [XP - ar, -HEEL_Y, ZP], 14.0, "#20242a")
        # brins (les plus longs)
        cyl("brins", "brin-commun", [570.0, 0.0, ZB], [XB + K * D_WHEEL + (1 - K) * D_WING, 0.0, ZB], 5.0, "#c0392b")
        cyl("brins", "brin-roue-nez", [XB, YW, ZB], [XN, YW, ZB], 5.0, "#c0392b")
        cyl("brins", "brin-roue-longeron", [XN, YR, ZR], [gx + 20.0, YR, gz], 5.0, "#c0392b")
        cyl("brins", "brin-roue-queue", [gx, YR - 20.0, gz], [gx, 20.0, gz], 5.0, "#c0392b")
        cyl("brins", "brin-ailes-nez", [XB, YA, ZB], [XN, YA, (ZB + ZP) / 2], 5.0, "#c0392b")
        cyl("brins", "brin-ailes-retour", [XN, 0.0, (ZB + ZP) / 2], [XP, 0.0, ZP], 5.0, "#c0392b")
        for s, sg in (("l", 1.0), ("r", -1.0)):
            cyl("brins", "brin-palonnier-" + s, [GX, sg * HEEL_Y, ZP], [XP, sg * HEEL_Y, ZP], 5.0, "#c0392b")
            for k, th in enumerate((0.0, 30.0)):      # aile à plat, aile en butée basse : de la tête du talon au galet
                t = math.radians(th)
                head = [wx + HEEL_LEN * math.sin(t), sg * HEEL_Y, wz + HEEL_LEN * math.cos(t)]
                cyl("brins", "brin-talon-{}{}".format(s, k), head, [GX - 8.0, sg * HEEL_Y, ZP + 20.0], 5.0, "#c0392b")
        # talon de roue de 180 mm et poulie orientable, à trois positions du bras
        for k, th in enumerate((c.DROOP, c.CRUISE, c.TH_END)):
            hx, hz = s55.pin(a, off, th)
            cyl("talon", "talon-{}".format(k), [PX, 0.0, PZ], [PX + hx, 0.0, PZ + hz], 30.0, "#555b63")
            u = [PX + hx - gx, PZ + hz - gz]
            n = math.hypot(*u)
            cyl("talon", "C2-{}".format(k), [gx + 20.0 * u[0] / n + 7.0 * u[1] / n, 20.0, gz + 20.0 * u[1] / n - 7.0 * u[0] / n],
                [gx + 20.0 * u[0] / n - 7.0 * u[1] / n, 20.0, gz + 20.0 * u[1] / n + 7.0 * u[0] / n], 48.0)
        new = [n for g in groups.values() for n in g]
        others = sorted(x for x in dw.bodies(d) if not x.startswith(asm.TEMPLATES) and not x.startswith(("st56-", "pi-jambe-d", "pi-pied-d", "pi-cuisse-d", "pi-cheville-d", "sa-pied-cable", "dw-swing-heel")))
        worst = {}
        jl = dw.joints(d)["by_name"]
        lp = [j["values"][0]["limits"] for j in d.call("joint.list", summary=True, moving_only=True)["joints"] if j["name"] == "dw-j-pivot"][0]
        for arm in (lp[0], 0.0, lp[1]):
            d.call("joint.drive", joint="dw-j-pivot", value=arm, quiet=True)
            for wing in (0.0, -30.0):
                for j in ("dw-j-wing-l", "dw-j-wing-r"):
                    d.call("joint.drive", joint=j, value=wing, quiet=True)
                for yaw in (-42.0, 0.0, 42.0):
                    d.call("joint.drive", joint="sa-lacet", value=yaw, quiet=True)
                    for i in d.call("inspect.interference", bodies=new, against=others)["interferences"]:
                        if i["volume_mm3"] > 1:
                            key = (i["a"][5:], i["b"])
                            worst[key] = max(worst.get(key, (0.0,)), (i["volume_mm3"], arm, wing, yaw))
        for j, val in (("sa-lacet", 0.0), ("dw-j-wing-l", 0.0), ("dw-j-wing-r", 0.0), ("dw-j-pivot", 0.0)):
            d.call("joint.drive", joint=j, value=val, quiet=True)
        fixed = lambda n: n.startswith(("dw-frame-", "dw-pod-", "dw-droop-")) and not n.startswith("dw-droop-arm")
        real = {k: v for k, v in worst.items() if not fixed(k[1])}
        print("Contacts avec des pieces mobiles ou avec le pied de mat (3 positions du bras x 2 des ailes x 3 de lacet) :" + (" AUCUN" if not real else ""))
        for (x, y), (vol, arm, wing, yaw) in sorted(real.items(), key=lambda q: -q[1][0])[:14]:
            print("  {} / {} : {:.1f} cm3 (bras {:+.0f}, ailes {:+.0f}, lacet {:+.0f})".format(x, y, vol / 1e3, arm, wing, yaw))
        print("Pieces fixes a ouvrir ou a redessiner :")
        seen = {}
        for (x, y), (vol, *_) in worst.items():
            if fixed(y):
                seen.setdefault(y, []).append((vol, x))
        for y, l in sorted(seen.items()):
            print("  {} : {}".format(y, ", ".join("{} {:.1f} cm3".format(x, vol / 1e3) for vol, x in sorted(l, reverse=True)[:6])))
        ext = [dw.bbox(v) for n, v in dw.bodies(d).items() if n.startswith("st56-") and not n.startswith(("st56-talon", "st56-C", "st56-brin-roue-l", "st56-brin-roue-q"))]
        print("Encombrement a l'avant : de X {:.0f} a {:.0f}, Y {:.0f} a {:.0f}, Z {:.0f} a {:.0f} (longerons jusqu'a X 765, nez actuel jusqu'a 946)".format(
            min(q[0] for q in ext), max(q[3] for q in ext), min(q[1] for q in ext), max(q[4] for q in ext), min(q[2] for q in ext), max(q[5] for q in ext)))
        low = min(dw.bbox(dw.bodies(d)["st56-talon-{}".format(k)])[2] for k in range(3))
        print("Talon de roue : descend a Z {:.0f} en croisiere de la planche (dessous de planche a 474)".format(low))
        d.call("browser.visibility", items=[x for x in b if x.startswith(("sa-aile", "pi-", "dw-frame-deck", "dw-frame-mast", "dw-pod-shell", "sa-plateau", "sa-tourelle", "sa-vis", "sa-croix"))], visible=False)
        dw.screenshot(d, "st56_balancier_top.png", view="top")
        dw.screenshot(d, "st56_balancier_iso.png", view=None, camera={"target": [700, 0, 480], "yaw": math.radians(-50), "pitch": math.radians(38), "distance": 1300})
    print("st56 : rien n'est enregistre")


if __name__ == "__main__":
    main()
