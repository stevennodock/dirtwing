# DirtWing — étude st37 : où chaque pied peut se poser le long de la planche (repère du pied de mât : fût en 0, X avant, Y gauche ; mm).
# Usage : py -3.13 st37_zones_pieds.py <l|r> <y>     sortie : par angle de pied et par x, écart aux plages articulaires / jeu au mécanisme et à la roue
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

if __name__ == "__main__":
    import st31_mannequin as H
    import st31_maquette as M
    side, y = sys.argv[1], float(sys.argv[2])
    st = M.Study()
    seats = (10, 30, 40, 50)
    other = dict(H.STANCE)
    print("pied {} y {:.0f} ; hanches {}".format(side, y, [round(float(st.p["hip"][i])) for i in seats]), "autre pied", other)
    for toe in ((-15, -40) if side == "l" else (-60, -90)):
        for x in ((-60, 20, 100, 180, 260) if side == "l" else (-820, -720, -620, -520, -420)):
            H.STANCE[side] = (float(x), y, float(toe))
            r = []
            for i in seats:
                st.rider(i)
                r.append(st.fit["jambe-g" if side == "l" else "jambe-d"])
            print("  pied {:4d} deg x {:5d} :".format(toe, x), " ".join("{:3.0f}/{:4.0f}".format(*w) for w in r), flush=True)
