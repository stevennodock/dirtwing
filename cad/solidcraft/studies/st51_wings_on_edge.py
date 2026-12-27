"""st51 — Étude (temps 2) : BRAS D'AILES AU BORD DE LA PLANCHE, en gabarits dans l'assemblage (rien d'enregistré).

Demande de Steven, 2026-12-27 (échanges 193 et 194) : placer les bras d'ailes à l'extérieur, sur le bord de la
planche, plutôt que dans la poche centrale ; talon de 100 mm dressé au-dessus du pont.
Deux variantes, l'axe des ailes restant où il est (X et Z inchangés) et le bras longeant le flanc du longeron :
  E1  cône À L'EXTÉRIEUR du bras : voie large ;
  E2  cône À L'INTÉRIEUR du bras, devant le nez, à sa place actuelle : voie inchangée, seuls les bras sortent.
Gabarits par aile, balayés sur les 30 deg (7 positions) : bras (barreau rond de 50 mm, enveloppe de la branche), cône
(cylindre au grand diamètre), talon de 100 mm ; plus un cône GROSSI de 20 mm pour juger la marge. Contacts relevés
contre tout l'assemblage, lacet du mât de -42 à +42 deg (9 positions). Les ailes actuelles et la jambe droite du
mannequin sont exclues ; le carénage de nez (dw-pod-shell), dessiné autour des cônes actuels, est compté à part.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import dw_common as dw  # noqa: E402
import dw12_assembly as asm  # noqa: E402

ARM_D, ARM_GAP, HEEL = 50.0, 5.0, 111.0
MINE = ("dw-pod-shell", "dw-frame-")


def main():
    with dw.sc.headless(design=asm.ROLLING, allow_paths=[dw.MODEL_DIR]) as d:
        v = dw.values(d)                 # les paramètres sont dans le module de roulage, pas dans l'assemblage
    with dw.sc.headless(design=asm.OUT, allow_paths=[dw.MODEL_DIR]) as d:
        b = dw.bodies(d)
        hub, rail = dw.bbox(b["dw-wing-l-hub"]), dw.bbox(b["dw-frame-rail-l"])
        px, pz = (hub[0] + hub[3]) / 2, (hub[2] + hub[5]) / 2
        for j in ("dw-j-wing-l", "dw-j-wing-r"):
            d.call("joint.drive", joint=j, value=-30.0, quiet=True)                 # aile à plat : repère du cône
        ax = dw.bbox(dw.bodies(d)["dw-wing-l-axle"])
        cx, cz = (ax[0] + ax[3]) / 2 - px, (ax[2] + ax[5]) / 2 - pz
        for j in ("dw-j-wing-l", "dw-j-wing-r"):
            d.call("joint.drive", joint=j, value=0.0, quiet=True)
        ya = rail[4] + ARM_GAP + ARM_D / 2                                          # ligne moyenne du bras, hors du longeron
        cl, cd, gap = v["wing_cone_len"], v["wing_cone_large_d"], v["wing_cone_gap"]
        variants = {"E1": ya + gap, "E2": ya - gap - cl}                             # bout intérieur du cône
        print("st51 - axe d'aile X {:.0f}, Z {:.1f} ; bras a Y +/-{:.0f} (de {:.0f} a {:.0f}) ; axe du cone a {:.0f} mm devant et {:.0f} au-dessus de l'axe d'aile, aile a plat".format(
            px, pz, ya, ya - ARM_D / 2, ya + ARM_D / 2, cx, cz))
        groups = {}

        def cyl(group, n, base, axis, dia, h):
            d.call("solid.cylinder", base=base, axis=axis, diameter=dia, height=h, operation="new", body_name=n)
            groups.setdefault(group, []).append(n)

        for k in range(7):
            th = math.radians(30.0 * k / 6)                                         # aile descendue de th sous le plan de glisse
            ca, sa = math.cos(th), math.sin(th)
            ex, ez = px + cx * ca + cz * sa, pz - cx * sa + cz * ca                 # axe du cône
            for s, sg in (("l", 1.0), ("r", -1.0)):
                cyl("bras", "st51-bras-{}{}".format(s, k), [px, sg * ya, pz], [ca, 0.0, -sa], ARM_D, cx)
                cyl("talon", "st51-talon-{}{}".format(s, k), [px, sg * ya, pz], [sa, 0.0, ca], 20.0, HEEL)
                for name, y0 in variants.items():
                    cyl(name, "st51-{}-{}{}".format(name, s, k), [ex, sg * y0, ez], [0.0, sg, 0.0], cd, cl)
                    cyl(name + "+20", "st51-{}g-{}{}".format(name, s, k), [ex, sg * (y0 - 20.0), ez], [0.0, sg, 0.0], cd + 40.0, cl + 40.0)
        others = sorted(x for x in dw.bodies(d) if not x.startswith(asm.TEMPLATES) and not x.startswith(("dw-wing-", "pi-jambe-d", "pi-pied-d", "pi-cuisse-d", "pi-cheville-d", "st51-")))
        hits = {g: {} for g in groups}
        for k in range(9):
            yaw = -42.0 + 84.0 * k / 8
            d.call("joint.drive", joint="sa-lacet", value=yaw, quiet=True)
            for g, names in groups.items():
                for i in d.call("inspect.interference", bodies=names, against=others)["interferences"]:
                    if i["volume_mm3"] > 1:
                        hits[g][i["b"]] = max(hits[g].get(i["b"], (0.0, yaw, "")), (i["volume_mm3"], yaw, i["a"]))
        for g in ("bras", "talon", "E1", "E1+20", "E2", "E2+20"):
            real = sorted(((q[0], n, q[1], q[2]) for n, q in hits[g].items() if not n.startswith(MINE)), reverse=True)
            mine = sorted(((q[0], n) for n, q in hits[g].items() if n.startswith(MINE)), reverse=True)
            print("  {:6s}: {} ; chez moi, a redessiner : {}".format(
                g, "AUCUN CONTACT avec le pied de mat ni le pilote" if not real else " ; ".join("{} {:.1f} cm3 (lacet {:+.0f}, {})".format(n, vol / 1e3, w, a.split("-")[-1]) for vol, n, w, a in real[:7]),
                ", ".join("{} {:.0f} cm3".format(n, vol / 1e3) for vol, n in mine[:4]) or "rien"))
        for name, y0 in variants.items():
            print("  {} : cone de Y {:.0f} a {:.0f}, milieu a {:.0f} (aujourd'hui 118) ; largeur hors tout {:.0f} mm ; rappel en roulis x {:.1f}".format(
                name, y0, y0 + cl, y0 + cl / 2, 2 * max(y0 + cl, ya + ARM_D / 2), ((y0 + cl / 2) / 118.0) ** 2))
        d.call("joint.drive", joint="sa-lacet", value=0.0, quiet=True)
        keep = [n for g in ("bras", "talon", "E1") for n in groups[g] if n[-1] in "06"]
        d.call("browser.visibility", items=[n for g in groups for n in groups[g] if n not in keep] + [x for x in b if x.startswith(("dw-wing-", "sa-aile", "pi-"))], visible=False)
        d.call("appearance.assign", bodies=keep, color="#e67e22", opacity=0.6)
        dw.screenshot(d, "st51_bras_au_bord_top.png", view="top")
        dw.screenshot(d, "st51_bras_au_bord_iso.png", view=None, camera={"target": [600, 0, 500], "yaw": math.radians(35), "pitch": math.radians(30), "distance": 2600})
    print("st51 : rien n'est enregistre")


if __name__ == "__main__":
    main()
