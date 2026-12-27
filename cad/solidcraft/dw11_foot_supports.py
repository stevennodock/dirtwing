# DirtWing / SolidCraft — CALLES DE PIED : il n'y en a plus sur la planche ; ce script RETIRE les anciens supports.
# Usage : py -3.13 cad/solidcraft/dw11_foot_supports.py      (après dw10_wheel_guard, avant dw11b_droop_stop et dw12_assembly)
#
# DÉCISIONS Steven
# - 2026-12-26 (échanges 146 à 151) : planche étroite (330 mm), calles en miroir, platine commune sous la calle du
#   près et le fût ;
# - 2026-12-27 (échange 170) : les deux CONSOLES ARRIÈRE sont retirées, remplacées par les nageoires de la session
#   « pied de mât » (corps sa-pont-nageoire-g / -d de son modèle, vissées au flanc des longerons, pied arrière libre) ;
# - 2026-12-27 (échange 189) : les calles avant sont PORTÉES PAR LE PIED DE MÂT (elles tournent avec lui) ; la platine
#   avant dw-feet-front est retirée. Elle touchait les molettes de réglage du pied de mât entre 10 et 21 deg de lacet
#   (étude st47).
# Les paramètres feet_* de dw01 ne servent plus ici.
#
# CE QU'IL GARANTIT : plus aucun corps ni composant dw-feet dans le modèle ; le reste du modèle est intact.
import sys

import dw_common as dw

P = "dw-feet-"
NAME = "dw-feet"


def main():
    c = dw.Checks()
    with dw.open_model() as d:
        before = sorted(x for x in dw.bodies(d) if not x.startswith(P))
        print("Purge : {} element(s) retire(s)".format(dw.delete_component(d, NAME) + dw.delete_features(d, P)))
        b = dw.bodies(d)
        c.true("plus aucun support de calle sur la planche", not [x for x in b if x.startswith(P)], "")
        c.true("le reste du modele est intact", sorted(b) == before, "{} corps".format(len(b)))
        if not c.failures:
            dw.save(d)
    return c.summary("dw11_foot_supports")


if __name__ == "__main__":
    sys.exit(main())
