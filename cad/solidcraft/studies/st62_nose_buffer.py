"""st62 — Étude (temps 2) : LE TAMPON DE TENSION DANS LE NEZ, sur le demi-tour du brin de roue.

Demande du 2026-12-27 (échanges 234 à 237) : le tampon de fin de course du ressort commun ne loge pas dans le pied de
mât. Variante (e) : l'axe de la poulie de nez du brin de roue coulisse vers l'arrière dans des lumières des platines de
nez ; un étrier (deux plats, un dessus et un dessous) tire une plaque d'appui qui écrase le tampon contre une butée
fixe, devant les platines. Données de la session pied de mât [estimations de caoutchouc à confirmer par un fournisseur] :
chariot immobile sous 11,0 kN, puis 23,5 mm de course, 23,3 kN au bout ; 265 cm3 de polyuréthane, 125 mm de long.

L'étude pose des GABARITS en mémoire dans le modèle léger, relève la place et les contacts, et n'enregistre rien.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import dw_common as dw  # noqa: E402
import dw04_pod  # noqa: E402

F0, F1, STROKE = 11.0e3, 23.3e3, 23.5                 # N, N, mm : au chariot
VOL, LEN = 265e3, 125.0                               # mm3, mm : caoutchouc
BAR_T, BAR_W = 3.0, 30.0                              # plats de l'étrier (aluminium 7075-T6 [H 503 MPa])
PIN_D = 12.0                                          # axe de la poulie (acier [H 640 MPa])
G = "st62-"


def box(d, name, lo, hi, color):
    d.call("solid.box", name=G + name, body_name=G + name, corner=lo, length=hi[0] - lo[0], width=hi[1] - lo[1], height=hi[2] - lo[2], operation="new")
    d.call("appearance.assign", bodies=[G + name], color=color, opacity=0.6)
    return G + name


def main():
    with dw.sc.headless(design=dw.MODEL, allow_paths=[dw.MODEL_DIR]) as d:
        v = dw.values(d)
        b = dw.bodies(d)
        disc = dw.bbox(b["dw-rig-pnw-disc"])
        top, bot, nose = dw.bbox(b["dw-frame-nose-top"]), dw.bbox(b["dw-frame-nose-bottom"]), dw.bbox(b["dw-frame-nose"])
        cx, cy, r = (disc[0] + disc[3]) / 2, (disc[1] + disc[4]) / 2, (disc[3] - disc[0]) / 2
        gap = top[2] - bot[5]
        print("st62 - poulie de nez du brin de roue : centre X {:.0f}, Y {:.0f}, rayon {:.0f} ; platines X {:.0f} a {:.0f}, {:.0f} mm entre elles ; nez de X {:.0f} a {:.0f}".format(cx, cy, r, top[0], top[3], gap, nose[0], nose[3]))
        # --- chiffres ---
        k = (F1 - F0) / STROKE
        sect = VOL / LEN
        # GONFLEMENT (remarque de la session pied de mât, échange 238) : le polyuréthane garde son volume ; sa section passe de
        # VOL / (LEN + précharge) à vide à VOL / (LEN - STROKE) au bout. La hauteur est choisie pour garder 2 mm de jeu AU BOUT.
        hgt = (gap - 4.0) / math.sqrt((LEN + F0 / ((F1 - F0) / STROKE)) / (LEN - STROKE)) * math.sqrt((LEN + F0 / ((F1 - F0) / STROKE)) / LEN)   # hauteur sous précharge
        wid = sect / hgt
        x_stop = top[3] + 5.0                                             # butée fixe : une cloison derrière le tampon
        x_push0 = x_stop + 8.0 + LEN                                      # plaque d'appui, au repos (8 mm de cloison)
        x_end = x_push0 + 6.0 + 10.0                                      # plaque de 6, puis 10 mm de paroi de nez
        pre = F0 / k
        print("  raideur au chariot {:.2f} kN/mm ; precharge = {:.1f} mm d'ecrasement, soit {:.0f} % au repos et {:.0f} % au bout sur {:.0f} mm".format(k / 1e3, pre, 100 * pre / (LEN + pre), 100 * (pre + STROKE) / (LEN + pre), LEN + pre))
        print("  tampon : {:.0f} cm2, soit {:.0f} x {:.0f} mm sur {:.0f} mm de long ; de X {:.0f} a {:.0f} ; le nez devrait aller jusqu'a X {:.0f} a Y {:.0f} (aujourd'hui {:.0f} au milieu)".format(sect / 100, wid, hgt, LEN, x_stop + 8, x_push0, x_end, cy, nose[3]))
        bar_stress = F1 / 2 / (BAR_T * (BAR_W - PIN_D))                   # section nette au droit de l'axe
        pin_shear = F1 / 2 / (math.pi * PIN_D ** 2 / 4)
        # l'axe porte la poulie au milieu, repris par les deux plats : flexion sur la portée entre plats
        span = gap + 2 * 3.0 + BAR_T
        pin_bend = (F1 * span / 4) / (math.pi * PIN_D ** 3 / 32)
        print("  etrier : deux plats de {:.0f} x {:.0f} : {:.0f} MPa en section nette [H 503] ; axe de {:.0f} : {:.0f} MPa en cisaillement, {:.0f} MPa en flexion sur {:.0f} mm de portee [H 640] (poulie supposee au milieu, moyeu court)".format(BAR_W, BAR_T, bar_stress, PIN_D, pin_shear, pin_bend, span))
        slot_bearing = F0 / 2 / (PIN_D * 3.0)
        print("  au repos l'axe appuie sur le bout des lumieres des platines de 3 mm : {:.0f} MPa de matage a 11 kN [H 503] ; au-dela c'est le tampon qui porte".format(slot_bearing))
        # --- gabarits ---
        gab = []
        deck = top[5] + 3.0
        for s in (0.0, STROKE):
            tag = "repos" if s == 0 else "fond"
            d.call("solid.cylinder", name=G + "poulie-" + tag, body_name=G + "poulie-" + tag, base=[cx - s, cy, disc[2]], axis=[0, 0, 1], diameter=2 * r, height=disc[5] - disc[2], operation="new")
            gab.append(G + "poulie-" + tag)
        hi_bar = [top[5], top[5] + BAR_T]
        lo_bar = [bot[2] - BAR_T, bot[2]]
        for nm, z in (("plat-haut", hi_bar), ("plat-bas", lo_bar)):
            gab.append(box(d, nm, [cx - STROKE - BAR_W / 2, cy - BAR_W / 2, z[0]], [x_push0 + 6.0, cy + BAR_W / 2, z[1]], "#e67e22"))
        gab.append(box(d, "tampon", [x_stop + 8.0, cy - wid / 2, bot[5] + 3.0], [x_push0, cy + wid / 2, top[2] - 3.0], "#27ae60"))
        gab.append(box(d, "appui", [x_push0 - STROKE, cy - wid / 2, bot[2] - BAR_T, ], [x_push0 + 6.0, cy + wid / 2, top[5] + BAR_T], "#e67e22"))
        gab.append(box(d, "cloison", [x_stop, cy - wid / 2 - 10.0, bot[5]], [x_stop + 8.0, cy + wid / 2 + 10.0, top[2]], "#7f8c8d"))
        print("  plat du dessus de Z {:.0f} a {:.0f} : dessus du pont a Z {:.0f} ; plat du dessous de Z {:.0f} a {:.0f} : semelles jusqu'a Z {:.0f}".format(hi_bar[0], hi_bar[1], deck, lo_bar[0], lo_bar[1], bot[2] - 3.0))
        # --- contacts : tout le module, sauf ce qui sera redessiné (nez, platines à lumières, poulie et ses brins) ---
        # le gabarit de poulie est un cylindre droit alors que la vraie est inclinée : ses contacts avec le longeron et les brins
        # qui s'y enroulent sont des artefacts, écartés
        skip = ("dw-frame-nose", "dw-rig-pnw-", "dw-rig-fix-wheel-", "dw-rig-a-wheel-nose", "dw-rig-am-wheel-nose", "dw-frame-rail-l", "st62-")
        mine = sorted(x for x in dw.bodies(d) if x.startswith("dw-") and not x.startswith(skip))
        lim = dw.joints(d)["by_name"]["dw-j-pivot"]["values"][0]["limits"]
        seen = {}
        for arm in (lim[0], 0.0, lim[1]):
            d.call("joint.drive", joint="dw-j-pivot", value=arm, quiet=True)
            for wl, wr in ((0.0, 0.0), (-30.0, -30.0), (-30.0, 0.0), (0.0, -30.0)):
                d.call("joint.drive", joint="dw-j-wing-l", value=wl, quiet=True)
                d.call("joint.drive", joint="dw-j-wing-r", value=wr, quiet=True)
                for vol, a, bb in dw04_pod.hits(d, gab, mine):
                    if vol > seen.get((a, bb), (0,))[0]:
                        seen[(a, bb)] = (vol, arm, wl, wr)
        print("  12 poses (bras x ailes), gabarits contre le module de roulage (hors nez, platines de nez redessinees, poulie et ses brins) : {} paire(s)".format(len(seen)))
        for (a, bb), (vol, arm, wl, wr) in sorted(seen.items(), key=lambda q: -q[1][0])[:12]:
            print("    {} / {} : {:.2f} cm3 (bras {:+.0f}, ailes {:+.0f} / {:+.0f})".format(a, bb, vol / 1e3, arm, wl, wr))
        # jeu de la poulie reculée au bout du balancier le plus avancé (roue en butée)
        d.call("joint.drive", joint="dw-j-wing-l", value=0.0, quiet=True)
        d.call("joint.drive", joint="dw-j-wing-r", value=0.0, quiet=True)
        d.call("joint.drive", joint="dw-j-pivot", value=lim[1], quiet=True)
        # (la boîte englobante du balancier ne dit rien : il est en biais ; le contact est jugé par les gabarits ci-dessus)
        bal = [(vol, a, bb) for (a, bb), (vol, *_) in seen.items() if "bal" in bb or "pal" in bb]
        print("  balancier et palonnier contre la poulie reculee, l'etrier et le tampon : {}".format(bal or "aucun contact sur les 12 poses"))
        d.call("joint.drive", joint="dw-j-pivot", value=0.0, quiet=True)
        d.call("browser.visibility", items=["dw-frame-nose", "dw-frame-nose-top"], visible=False)
        dw.screenshot(d, "st62_tampon_nez.png", view=None, camera={"target": [cx + 60, cy - 40, 500], "yaw": -1.0, "pitch": 0.7, "distance": 700})
    print("st62 : rien n'est enregistre")


if __name__ == "__main__":
    main()
