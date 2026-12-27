# DirtWing / SolidCraft — espace de paramètres du modèle (conception reprise le 2026-12-21).
# Usage : py -3.13 cad/solidcraft/dw01_parameters.py
# Ré-exécutable. La table PARAMS est la SOURCE DE VÉRITÉ des cotes du modèle 3D. Elle
# grandit avec la conception, sous-ensemble par sous-ensemble, en remontant de la roue
# vers l'aile : roue -> bras oscillant -> pod -> bras d'équilibrage -> lames et poulies ->
# pied de mât -> aile. Chaque cote porte sa justification en commentaire.
# Code de sortie 0 si tout est posé et si les dérivés ont la valeur attendue.
#
# REPÈRE (Z vertical natif SolidCraft) : X vers l'AVANT, Y vers la GAUCHE, Z vers le HAUT.
# ORIGINE : le point de contact de la monowheel avec le sol. Sol à Z = 0, plan médian Y = 0,
# axe de roue à la verticale de l'origine.

import sys

import dw_common as dw

# (nom, unité, expression, commentaire). Longueurs en mm, angles en deg, "" = sans unité.
PARAMS = [
    # --- monowheel : roue ARRIERE de motocross, jante alu 19 x 2.15, pneu sable 110/90-19 ---
    # Decision de Steven (2026-12-21) : la roue de fat bike est trop fragile pour les chocs.
    # Roue arriere type Yamaha YZ (jante alu a rayons), SANS disque de frein ni flasque de
    # freinage (ni couronne : pas de transmission), pneu sable robuste (Michelin StarCross Sand).
    ("wheel_tire_d", "mm", "690", "TYPIQUE - diametre exterieur d'un pneu cross 110/90-19 (483 + 2 x 99, crampons en plus) ; A MESURER"),
    ("wheel_tire_w", "mm", "110", "NOMINAL - largeur de section du 110/90-19 ; A MESURER gonfle"),
    ("wheel_rim_d", "mm", "483", "NORME - diametre nominal d'une jante de 19 pouces"),
    ("wheel_rim_w", "mm", "73", "TYPIQUE - largeur hors tout d'une jante 2.15 (54,6 entre rebords) ; A MESURER"),
    ("wheel_hub_w", "mm", "150", "ESTIME - largeur du moyeu arriere nu, sans entretoises ; A MESURER sur la roue"),
    ("wheel_hub_d", "mm", "60", "ESTIME - diametre du corps de moyeu ; A MESURER"),
    ("wheel_hub_flange_d", "mm", "100", "ESTIME - diametre des flasques a rayons du moyeu ; A MESURER"),
    ("wheel_axle_d", "mm", "25", "TYPIQUE - axe de roue arriere de motocross moderne ; A MESURER (22 sur les anciens modeles)"),
    ("wheel_sprocket_teeth", "", "52", "DECISION Steven 2026-12-22 - couronne de motocross, cote droit du moyeu, pour reserver la place d'une transmission future"),
    ("wheel_chain_pitch", "mm", "15.875", "NORME - pas d'une chaine 520 (5/8 de pouce)"),
    ("wheel_sprocket_t", "mm", "6", "TYPIQUE - epaisseur d'une couronne pour chaine 520"),
    ("wheel_sprocket_bore", "mm", "130", "DE MEMOIRE - alesage central d'une couronne de type Yamaha YZ ; A VERIFIER sur la piece"),
    ("wheel_sprocket_pcd", "mm", "150", "DE MEMOIRE - cercle de percage (6 trous de 8,5) d'une couronne de type Yamaha YZ ; A VERIFIER sur la piece"),
    ("wheel_sprocket_y", "mm", "66", "CHOIX Claude a valider - plan median de la couronne, a droite du plan de roue (ligne de chaine)"),
    ("wheel_axle_z", "mm", "wheel_tire_d / 2", "Hauteur de l'axe de roue : la roue est posee sur le sol Z = 0"),
    # --- lames et cames : decisions de l'etude de compression, a reprendre avec le pied de mat (cotes de lame : dw_blade.DEFAULT) ---
    ("blade_pin_height", "mm", "80", "DECISION Steven 2026-12-22 - axe de la chape de bout de lame, distance a la fibre moyenne de la lame"),
    ("blade_pin_inset", "mm", "60", "DECISION Steven 2026-12-22 (chape intermediaire) - recul de l'axe de chape depuis le bout de lame"),
    ("cam_axle_d", "mm", "18", "CHOIX Claude a valider - axe dedie des cames (variante B retenue par Steven)"),
    # --- bras oscillant AFFINE : treillis carbone, connecteurs ligatures, poulie de rappel (geometrie : dw_arm.Slim) ---
    ("swing_length", "mm", "600", "DECISION Steven 2026-12-22 - entraxe axe de roue - pivot (taille d'un bras de motocross)"),
    ("swing_axle_below_cruise", "mm", "129", "DECISION Steven 2026-12-24 (echange 95 : dessous du pod a 474 mm en croisiere, pour retrouver un debattement symetrique de +/-23,3 deg avec l'axe du bras a 108 ; = wheel_axle_z - 2 x swing_pivot_above_base) - remplace 200, DECISION Steven 2026-12-22 - axe de roue sous la base de planche, en croisiere (pose dessinee)"),
    ("swing_axle_below_tense", "mm", "0", "DECISION Steven 2026-12-22 - axe de roue sous la base de planche, position tendue apres le let-off"),
    ("swing_pivot_above_base", "mm", "108", "DECISION Steven 2026-12-24 (echange 89 : axe du bras remonte pour un plan de glisse unique) - pivot au-dessus de la base de planche ; a 72,5 les platines de pivot descendaient de 32 mm sous le dessous du pod, planche au sol ; cote : choix Claude"),
    ("swing_front", "mm", "100", "DECISION Steven 2026-12-22 (principe) - les tubes depassent l'axe de roue vers l'avant ; cote : choix Claude"),
    ("swing_tail", "mm", "60", "Du dernier noeud du treillis au pivot : le noeud est a l'entree de la platine de pivot (swing_grip / 2 + 5), les longerons la traversent paralleles"),
    ("swing_h_axle", "mm", "46", "Hauteur du U entre axes de longerons, a l'axe de roue (bras fin pres de la roue)"),
    ("swing_h_pivot", "mm", "110", "Hauteur du U entre axes de longerons, au pivot"),
    ("swing_w_pivot", "mm", "70", "Largeur du U au pivot, entre axes des deux panneaux"),
    ("swing_w_axle", "mm", "26", "Largeur du U a l'axe de roue : les tubes des deux panneaux restent distincts, entretoise visible"),
    ("swing_keel", "mm", "26", "CHOIX Claude a valider - le jonc du bas sous les deux joncs bas ; 26 laisse passer une vis entre eux"),
    ("swing_panel_inner_y", "mm", "92", "Plan du panneau interieur, droit : demi-moyeu 75 + 17"),
    ("swing_chord_d", "mm", "14", "Longerons carbone (cinq par cote) : diametre exterieur"),
    ("swing_chord_wall", "mm", "1.5", "Longerons carbone : epaisseur de paroi"),
    ("swing_diag_d", "mm", "10", "Diagonales de flanc carbone : diametre exterieur"),
    ("swing_diag_wall", "mm", "1", "Diagonales de flanc carbone : epaisseur de paroi"),
    ("swing_web_d", "mm", "8", "Montants et traverses carbone : diametre exterieur"),
    ("swing_web_wall", "mm", "1", "Montants et traverses carbone : epaisseur de paroi"),
    ("swing_pivot_d", "mm", "20", "HYPOTHESE - axe de pivot du bras sur la planche"),
    ("swing_hub", "mm", "14", "Connecteur : du centre du noeud au bout des tubes"),
    ("swing_spigot", "", "2", "Connecteur : longueur d'emmanchement, en diametres interieurs du tube"),
    ("swing_wrap_len", "mm", "22", "Connecteur : longueur ligaturee au fil kevlar sur chaque tube"),
    ("swing_wrap_t", "mm", "1.5", "Connecteur : epaisseur de la ligature kevlar / epoxy"),
    ("swing_root_hub", "mm", "50", "Connecteur pris dans une platine alu : longueur du fut le long du longeron"),
    ("swing_pad_d", "mm", "11", "Connecteur : diametre de la protuberance qui porte la reference"),
    ("swing_pad_h", "mm", "2.5", "Connecteur : saillie de la protuberance"),
    ("swing_text_h", "mm", "3.2", "Connecteur : hauteur des caracteres de la reference en relief"),
    ("swing_text_relief", "mm", "0.6", "Connecteur : relief des caracteres"),
    ("swing_heel_len", "mm", "200", "DECISION Steven 2026-12-23 - talon COUDE : du pivot a l'axe d'ancrage du tendon d'Achille (etude st09, option C)"),
    ("swing_heel_rise", "deg", "23.3", "RECALE 2026-12-24 (axe du bras remonte a 108 : planche au sol le bras est a +23,3 deg, plus +27) - DECISION Steven 2026-12-23 - talon releve par rapport au prolongement du bras : horizontal planche au sol"),
    ("swing_heel_r", "mm", "14", "HYPOTHESE - rayon de la cosse du tendon sur l'axe du talon"),
    ("swing_foot_offset", "mm", "85", "DECISION Steven 2026-12-22 (principe) - poulie de pied, un peu en AVANT du pivot ; cote : hypothese"),
    ("swing_foot_r", "mm", "28", "HYPOTHESE - rayon de la poulie de pied"),
    ("swing_pulley_t", "mm", "12", "Poulies de talon et de pied : epaisseur"),
    ("swing_pulley_pin_d", "mm", "10", "Poulies de talon et de pied : axe, porte par les deux platines de pivot"),
    ("swing_rod_d", "mm", "12", "DECISION Steven 2026-12-22 - joncs carbone PLEINS, cinq par cote, d'un seul tenant"),
    ("swing_sleeve_wall", "mm", "2.5", "DECISION Steven 2026-12-22 (principe) - epaisseur MINIMALE de matiere autour d'un jonc ; cote : choix Claude"),
    ("swing_sleeve_bulge", "mm", "1.3", "Fourreau : renflement au droit d'un noeud (arrivee d'une entretoise-os)"),
    ("swing_frame_len", "mm", "22", "Cadre : longueur de jonc enserree"),
    ("swing_plug_d", "mm", "16", "Bouchon jaune de bout de jonc : diametre"),
    ("swing_plug_len", "mm", "18", "Bouchon jaune : longueur emmanchee sur le jonc"),
    ("swing_plug_over", "mm", "4", "Bouchon jaune : depassement devant le bout du jonc"),
    ("swing_lock_w", "mm", "13", "DECISION Steven 2026-12-22 (principe) - entretoise de verrouillage a berceaux arrondis entre les deux longerons d'une paire, dans la platine d'axe ; largeur : choix Claude"),
    ("swing_lug_fillet", "mm", "2", "Platine moulee : conge du pourtour exterieur"),
    ("swing_lug_bulge", "mm", "2", "Platine moulee : fleche de la face exterieure bombee"),
    ("swing_grip", "mm", "110", "DECISION Steven 2026-12-22 (principe) - longueur de tube enchassee, la meme dans la platine d'axe et dans celle de pivot ; cote : choix Claude"),
    ("swing_lug_skin", "mm", "2", "DECISION Steven 2026-12-22 - platines commandees usinees dans du 7075, peau de 2 mm par demi-coquille"),
    ("swing_lug_wall", "mm", "3", "Chape moulee : paroi de pourtour"),
    ("swing_lug_boss", "mm", "3.5", "Chape moulee : matiere autour d'un alesage d'axe"),
    ("swing_lug_rib_h", "mm", "2.5", "Chape moulee : hauteur de la nervure de pourtour au-dessus de la peau"),
    ("swing_lug_rib_w", "mm", "5", "Chape moulee : matiere mini entre deux lumieres, et autour des bossages"),
    ("swing_lug_window_min", "mm", "5", "Chape moulee : plus petit rayon de lumiere d'allegement"),
    ("swing_lug_window_max", "mm", "30", "Chape moulee : plus grand rayon de lumiere d'allegement"),
    ("swing_screw_d", "mm", "4", "Vis d'assemblage des deux demi-coquilles (M4, huit par platine, serrees en etoile)"),
    # --- pod THEORIQUE : volume simple, pour placer les organes et relever les collisions ---
    ("pod_hull", "", "0", "DECISION Steven 2026-12-25 (echange 106) - 0 : planche PLATE theorique pour raisonner sur le placement des palans (ni coque, ni cale-pieds, ni membrane ; quelques sections de la coque en lignes de construction) ; 1 : coque complete, a reconstruire a la fin"),
    ("guard_t", "mm", "0.5", "DECISION Steven 2026-12-26 (echange 122, principe) - garde-roue : une TOILE plastique transparente tendue sur des guides en tiges carbone, sans fonction mecanique ; cote : hypothese (film polycarbonate de 0,5)"),
    ("guard_rod_d", "mm", "3", "DECISION Steven 2026-12-26 (echange 122, principe) - garde-roue : guides en tiges carbone pleines ; diametre : hypothese"),
    ("guard_clear_r", "mm", "20", "HYPOTHESE - garde-roue : jeu au rayon entre le pneu (crampons en plus) et la coquille"),
    ("guard_clear_y", "mm", "6", "HYPOTHESE - garde-roue : jeu lateral entre le flanc du pneu et la joue"),
    ("guard_r_in", "mm", "130", "HYPOTHESE - garde-roue : les joues descendent jusqu'a ce rayon, vers le moyeu (les platines d'axe du bras les portent)"),
    ("guard_margin", "deg", "6", "HYPOTHESE - garde-roue : il couvre un peu plus que l'arc du pneu qui sort au-dessus du pont"),
    ("swing_slim", "", "1", "DECISION Steven 2026-12-26 (echange 142) - 1 = bras oscillant en treillis ETROIT, sans lames ni cames (le ressort unique est dans le pied de mat), avec le talon 2 ; construit par dw03_slim_arm ; 0 = bras a lames et cames du 22 decembre (dw03_swingarm)"),
    ("swing_slim_w", "mm", "20", "HYPOTHESE (echange 142) - bras etroit : largeur de chaque flanc (joncs carbone et platines alu), a l'exterieur du plan swing_panel_inner_y"),
    ("swing_slim_h_pivot", "mm", "90", "HYPOTHESE (echange 142) - bras etroit : hauteur du flanc au pivot"),
    ("swing_slim_h_axle", "mm", "45", "HYPOTHESE (echange 142) - bras etroit : hauteur du flanc a l'axe de roue"),
    ("swing_stop", "", "0.65", "DECISION Steven 2026-12-26 (echange 137) - butee de compression : part de la course de roue entre la croisiere et la planche au sol ; la planche ne vient plus glisser au sol sur le seul ressort"),
    ("heel2_len", "mm", "180", "DECISION Steven 2026-12-27 (echanges 207 et 216, etudes st55 et st56 : balancier 75 / 25, le brin de roue ne recoit que 75 % de la tension ; 135 avant, etude st33) - talon du bras : du pivot a l'axe d'ancrage du brin"),
    ("heel2_th0", "deg", "20", "RECALE 2026-12-27 (etude st55, talon de 180 ; 19 avant) - angle du bras (par rapport au pont) ou l'axe du talon est droit sous le pivot"),
    ("heel2_w", "mm", "24", "HYPOTHESE (echange 142) - talon 2 : largeur de la barre, dans le plan median"),
    ("heel2_pin_d", "mm", "16", "HYPOTHESE (echange 142) - talon 2 : diametre de l'axe d'ancrage du brin"),
    # --- reserve d'une motorisation electrique eventuelle (DECISIONS Steven 2026-12-27, echanges 183 a 185 : on reserve seulement l'espace) ---
    ("motor_bay_s0", "mm", "60", "RELEVE (echange 184) - reserve moteur : debut des platines, distance au pivot le long du bras (platines COTE PIVOT, decision de l'echange 185)"),
    ("motor_bay_s1", "mm", "200", "RELEVE (echange 184) - reserve moteur : fin des platines, distance au pivot le long du bras"),
    ("motor_plate_t", "mm", "4", "HYPOTHESE - reserve moteur : epaisseur des deux platines d'aluminium, sur la face interieure des flancs"),
    ("motor_chain_y0", "mm", "64", "RELEVE (echange 184) - couloir de chaine, a droite : bord cote roue"),
    ("motor_chain_y1", "mm", "92", "RELEVE (echange 184) - couloir de chaine, a droite : bord cote flanc"),
    ("rolling_only", "", "1", "DECISION Steven 2026-12-26 (echange 133) - 1 = module de roulage seul : ni pied de mat ni mannequin, ils viennent de l'assemblage commun (dw12) avec le modele de la session pied de mat ; 0 = pied de mat et mannequin theoriques (dw06, dw08)"),
    ("asm_foot_ahead", "mm", "560", "DECISION Steven 2026-12-27 (echange 229 : on avance le mat de 3 cm et on allonge la planche d'autant, pour degager le puits a galets du garde-roue ; 530 avant) - HYPOTHESE (echange 133) - assemblage commun : axe du fut du pied de mat devant l'axe de roue en croisiere ; la session pied de mat donne 520 a 560 possibles, 530 a 540 au mieux"),
    ("guard_ground", "mm", "20", "HYPOTHESE - garde-roue : garde au sol de ses bords, sur tout le debattement du bras (il tourne avec le bras, le point de contact du pneu se deplace sous lui)"),
    ("guard_pass", "mm", "8", "HYPOTHESE - jeu entre le garde-roue et le bord de l'ouverture de la planche qu'il traverse en oscillant"),
    ("pod_open_ease", "mm", "120", "HYPOTHESE (echange 114 : ouverture en courbes, sans angle vif) - longueur du raccord en S entre l'ouverture du bras et le passage de roue"),
    ("pod_open_cap", "mm", "60", "HYPOTHESE (echange 114) - longueur du bout arrondi du passage de roue"),
    ("pod_open_flare", "mm", "12", "HYPOTHESE (echange 114) - evasement de l'ouverture a l'arriere, au bout des deux rails"),
    ("pod_width", "mm", "330", "DECISION Steven 2026-12-26 (echange 144 : les poulies et palans ne demandent pas la largeur, on recalcule avec le gain du bras etroit ; 450 depuis le 2026-12-23) - largeur de la planche. 330 = ouverture du bras etroit (2 x 122) + une bande pleine de 43 mm de chaque cote, comme avant le bras etroit [valeur calculee par Claude]"),
    ("pod_thickness", "mm", "60", "DECISION Steven 2026-12-23 (cote de depart confirmee) - epaisseur de la planche"),
    ("pod_wheel_slot_w", "mm", "130", "DECISION Steven 2026-12-23 (cote de depart confirmee) - largeur du passage de roue"),
    ("pod_rear", "mm", "265", "DECISION Steven 2026-12-26 (echange 141 : planche prolongee de 200 mm vers l'arriere pour le renvoi de queue du brin ; 65 avant) - longueur de planche derriere l'axe de pivot du bras"),
    ("feet_t", "mm", "12", "HYPOTHESE (echange 151) - supports des calles de pied : epaisseur des platines"),
    ("feet_rear_x0", "mm", "-10", "DECISION Steven 2026-12-26 (echange 151, zones calculees par Skippy) - calle arriere : cheville la plus en arriere, depuis l'axe de roue"),
    ("feet_rear_x1", "mm", "90", "DECISION Steven 2026-12-26 (echange 151, zones calculees par Skippy) - calle arriere : cheville la plus en avant, depuis l'axe de roue"),
    ("feet_rear_y", "mm", "215", "DECISION Steven 2026-12-26 (echange 151 : principe valide ; 200 propose par Skippy, 215 demande par Claude pour garder 15 mm entre le talon et le bout de l'axe de roue, confirme par Skippy a l'echange 152) - calle arriere : cheville, depuis le plan median, des deux cotes"),
    ("feet_rear_ext", "mm", "150", "HYPOTHESE (echange 151) - console arriere : appui sur la bande pleine prolonge de cette longueur devant et derriere la zone du pied"),
    ("feet_heel_stop_h", "mm", "40", "HYPOTHESE (echange 151) - butee de talon cote roue sur la console arriere : hauteur"),
    ("feet_front_x0", "mm", "470", "DECISION Steven 2026-12-26 (echange 151, zones calculees par Skippy) - calles avant : cheville la plus en arriere, depuis l'axe de roue"),
    ("feet_front_x1", "mm", "935", "DECISION Steven 2026-12-26 (echange 151) - limite avant des supports et des orteils : 15 mm devant le balayage des cones, qui montent au-dessus du pont a partir de X 950 aile relevee (etude st36)"),
    ("feet_front_y", "mm", "175", "DECISION Steven 2026-12-26 (echange 151, zones calculees par Skippy) - calles avant : cheville, depuis le plan median, des deux cotes"),
    ("feet_front_gap", "mm", "14", "HYPOTHESE (echange 151) - platine avant : dessous a cette hauteur au-dessus du pont plat, pour passer le bossage de la poche des ailes (12 mm au fut)"),
    ("feet_front_notch_x", "mm", "430", "HYPOTHESE (echange 151) - platine avant : echancrure du milieu jusqu'a cette abscisse (en compression le garde-roue sort du passage de roue jusqu'a X 413)"),
    ("feet_front_notch_half", "mm", "80", "HYPOTHESE (echange 151) - platine avant : demi-largeur de l'echancrure (garde-roue : 64,5)"),
    ("feet_socle_hole_d", "mm", "110", "HYPOTHESE (echange 151) - platine avant : trou autour du socle du fut (diametre 104)"),
    ("foot_heel", "mm", "80", "RELEVE Skippy 2026-12-26 - pied du pilote : du talon a la cheville"),
    ("foot_toe", "mm", "205", "RELEVE Skippy 2026-12-26 - pied du pilote : de la cheville au bout des orteils"),
    ("foot_half_w", "mm", "44", "RELEVE Skippy 2026-12-26 - pied du pilote : demi-largeur"),
    ("frame_wall", "mm", "2", "DECISION Steven 2026-12-27 (echanges 174, 175, 180 et 182 ; etudes st44, st45) - chassis en echelle carbone et aluminium : paroi des longerons, tube de carbone tresse a +/-45 deg, section rectangulaire (le conge du bord inferieur n'est garde qu'au nez)"),
    ("frame_rail_x1", "mm", "910", "RECALE 2026-12-27 (echange 229, mat avance de 30 ; 880 a l'echange 216) - RECALE 2026-12-27 (echange 216 : les longerons vont jusqu'au caisson des poulies de nez ; 765 avant, releve st45) - chassis : bout avant des longerons ; devant, le nez arrondi"),
    ("frame_tail_len", "mm", "70", "HYPOTHESE (st45) - chassis : longueur de la traverse de queue en aluminium, qui porte le renvoi du brin"),
    ("frame_plate_t", "mm", "5", "HYPOTHESE (st44) - chassis : epaisseur de la platine du pied de mat"),
    ("frame_mast_x0", "mm", "450", "HYPOTHESE (st45) - chassis : platine du pied de mat, bord arriere"),
    ("frame_mast_x1", "mm", "640", "RECALE 2026-12-27 (echange 229, mat avance de 30 ; 610 avant) - HYPOTHESE (st45) - chassis : platine du pied de mat, bord avant"),
    ("frame_panel_t", "mm", "3", "HYPOTHESE (st44) - chassis : epaisseur des panneaux de pont demontables"),
    ("frame_deck_x0", "mm", "420", "RELEVE st45 - chassis : debut du panneau de pont avant ; plus pres, le garde-roue le touche en compression"),
    # --- consolidation du chassis, semelles et nez (DECISIONS Steven 2026-12-27, echanges 210 a 216) ---
    ("frame_sole_t", "mm", "3", "DECISION Steven 2026-12-27 (echanges 211 et 212) - semelles en polyethylene UHMW vissees sous toute la longueur des longerons : epaisseur (tetes de vis noyees)"),
    ("frame_ud_t", "mm", "0.5", "CHOIX Claude suivi par Steven (echanges 211 et 216, etude st57) - plis de carbone unidirectionnels en long, dessus et dessous de chaque longeron, par-dessus la tresse : epaisseur. Non dessines : comptes dans la masse et le flambage"),
    ("frame_nose_len", "mm", "144", "RECALE 2026-12-27 (echange 240 : tampon de tension dans le nez, planche allongee de 74 mm ; 70 avant) - DECISION Steven 2026-12-27 (echange 202 : nez arrondi, court, plein entre les longerons) - longueur du nez devant les longerons ; cote : hypothese"),
    ("frame_nose_plate_t", "mm", "3", "HYPOTHESE (etude st57) - traverse de nez : deux platines d'aluminium, dessus et dessous, qui prennent les poulies de nez en chape"),
    ("frame_nose_plate_len", "mm", "110", "HYPOTHESE (etude st57) - traverse de nez : longueur des platines"),
    # --- tampon de tension dans le nez (DECISION Steven 2026-12-27, echange 240 : tampon dans le nez, axe de poulie de 20 mm ; etude st62) ---
    ("frame_nose_blunt", "", "0.2", "CHOIX Claude (echange 240) - nez arrondi : exposant du profil en plan (0,8 avant) ; plus petit = nez plus carre, pour que le logement du tampon tienne dans 144 mm"),
    ("frame_buf_stroke", "mm", "23.5", "RELEVE (session pied de mat, echange 237) - tampon de tension : course du chariot de la poulie de nez du brin de roue (47 mm de brin)"),
    ("frame_buf_len", "mm", "125", "HYPOTHESE (session pied de mat ; caoutchouc a confirmer par un fournisseur) - tampon : longueur sous precharge (146 a vide)"),
    ("frame_buf_w", "mm", "51", "HYPOTHESE (echange 238, gonflement a volume constant) - tampon : largeur sous precharge (47 a vide, 56 au bout)"),
    ("frame_buf_h", "mm", "42", "HYPOTHESE (echange 238) - tampon : hauteur sous precharge (39 a vide, 47 au bout : 2 mm de jeu aux platines)"),
    ("frame_buf_pin_d", "mm", "20", "DECISION Steven 2026-12-27 (echange 240 : un axe de poulie consequent a 20 mm) - axe de la poulie de nez du brin de roue"),
    # --- greement sous le pont : balancier, palonnier des ailes, poulies et brins (DECISIONS Steven 2026-12-27, echanges 205 a 216) ---
    ("rig_share", "", "0.75", "DECISION Steven 2026-12-27 (echange 207 : une monowheel equilibree par des ailes) - balancier : part de la tension du brin commun donnee au brin de la roue ; le reste va au palonnier des ailes"),
    ("rig_bal_len", "mm", "120", "CHOIX Claude (etude st56, 2e passe) - balancier : distance entre ses deux bouts ; le brin commun s'attache a (1 - rig_share) x cette longueur du bout cote roue"),
    ("rig_bal_x", "mm", "650", "RECALE 2026-12-27 (echange 229, mat avance de 30 ; 620 avant) - CHOIX Claude (echange 216) - balancier : position du bout cote ailes, ailes en butee basse"),
    ("rig_bal_y", "mm", "30", "CHOIX Claude (etude st56) - balancier : bout cote roue, a gauche du plan median"),
    ("rig_strand_z", "mm", "483.5", "RELEVE st46 - hauteur du brin commun sous le pont, a la sortie de la poulie sous le socle"),
    ("rig_sheave_r", "mm", "20", "HYPOTHESE (st46) - rayon de fond de gorge des poulies de renvoi sous le socle et en queue"),
    ("rig_pal_x", "mm", "700", "RECALE 2026-12-27 (echange 229, mat avance de 30 ; 670 avant : oublie au premier rejeu, le palonnier touchait la chape) - CHOIX Claude (etude st56) - palonnier des ailes : position, ailes en butee basse ; il recule quand une aile monte"),
    ("rig_pal_z", "mm", "510", "CHOIX Claude (echange 216) - palonnier des ailes : hauteur, au-dessus du balancier pour le croiser"),
    ("rig_nose_x", "mm", "845", "RECALE 2026-12-27 (echange 229, mat avance de 30 ; 815 avant) - CHOIX Claude (echange 216) - axe des deux poulies de nez, ou les brins de la roue et des ailes font demi-tour"),
    ("rig_galet_x", "mm", "585", "CHOIX Claude (echange 216) - galets des brins des talons d'ailes, loges dans les lumieres de la platine du pied de mat"),
    ("rig_galet_r", "mm", "12", "HYPOTHESE - galets des brins des talons d'ailes : rayon de fond de gorge"),
    ("rig_rail_y", "mm", "128", "RELEVE st46 - brin de la roue dans le longeron gauche : le long de la paroi interieure"),
    ("rig_rail_z", "mm", "512", "RELEVE st56 (2e passe) - brin de la roue a l'entree du longeron : au-dessus de l'arbre de l'aile, sous le tube de la butee de detente"),
    ("rig_tail_back", "mm", "256", "RELEVE st55 - point de guidage de queue du brin de la roue : distance derriere le pivot du bras"),
    ("rig_tail_below", "mm", "100", "RELEVE st55 - point de guidage de queue du brin de la roue : distance sous le pivot du bras"),
    ("rig_strand_d", "mm", "5", "HYPOTHESE - diametre des brins (Dyneema)"),
    ("rig_hole_pitch", "mm", "10", "DECISION Steven 2026-12-27 (echange 207 : plusieurs points d'accroche pour le reglage fin) - pas des trous de reglage du balancier et du talon de la roue"),
    ("frame_fin_z", "mm", "523", "DECISION Steven 2026-12-27 (echange 180, cote convenue avec Skippy) - nageoires : hauteur de la rangee de sept vis M6 par cote (huit a l'echange 180 ; celle de X 300 est retiree a l'echange 186, la nageoire y est trop etroite), vissees depuis l'ouverture du bras dans les inserts de la racine"),
    ("frame_spacer_d", "mm", "10", "HYPOTHESE (Skippy) - nageoires : diametre des entretoises des vis dans le longeron"),
    ("droop_arm_r", "mm", "400", "DECISION Steven 2026-12-27 (echanges 167 et 170, etudes st41 a st43) - butee de detente : deux liens non elastiques, un par flanc du bras, tampon long en compression couche dans la bande pleine ; ici distance du pivot a l'attache du lien sur le flanc"),
    ("droop_anchor_ahead", "mm", "425", "CALCUL st41 - butee de detente : axe de renvoi du lien devant le pivot ; a moins de 374 mm le lien se retendrait en compression"),
    ("droop_tube_d", "mm", "34", "HYPOTHESE (etude st43) - butee de detente : diametre exterieur du tube noye dans la bande pleine"),
    ("droop_tube_wall", "mm", "1.5", "HYPOTHESE - butee de detente : paroi du tube"),
    ("droop_buf_d", "mm", "30", "HYPOTHESE (etude st43) - butee de detente : diametre du tampon en polyurethane cellulaire"),
    ("droop_buf_len", "mm", "120", "DECISION Steven 2026-12-27 (echange 167 : tampon long) - butee de detente : longueur du tampon au repos ; ecrase de 60 % au plus [H]"),
    ("droop_pin_d", "mm", "10", "HYPOTHESE - butee de detente : diametre de l'axe de renvoi du lien"),
    ("droop_link_d", "mm", "6", "CHOIX Claude 2026-12-27 - butee de detente : le lien est un cordage Dyneema de ce diametre plutot qu'une sangle plate, pour une lumiere etroite dans la bande"),
    ("droop_slot_w", "mm", "12", "HYPOTHESE - butee de detente : largeur de la lumiere du dessous de la bande par ou entre le lien"),
    ("pod_open_back", "mm", "70", "HYPOTHESE (echange 145 : planche refermee a l'arriere) - l'ouverture du bras commence a cette distance DERRIERE l'axe de pivot : le bout arriere des flancs du bras (40 mm derriere le pivot, hauts de 90) y tourne librement"),
    ("pod_open_back_cap", "mm", "60", "HYPOTHESE (echange 145) - longueur du bout arrondi arriere de l'ouverture du bras"),
    ("pod_heel_slot_w", "mm", "40", "HYPOTHESE (echange 142) - fente mediane de la langue et de la chape centrale, ou oscille le talon 2 du bras"),
    ("pod_arm_clear", "mm", "10", "HYPOTHESE - jeu lateral entre le bras oscillant et l'ouverture de la planche"),
    # --- pod MONOBLOC (cahier de Steven 2026-12-23, echanges 60 a 64 ; ebauche validee : etude st15). Toutes les cotes sont des hypotheses de depart ---
    # --- avant en U (DECISION Steven 2026-12-24, echanges 78 a 82) : deux cornes, une echancrure au milieu ou logent les ailes ; cornes arrondies en etrave vers les bras et les cones ---
    ("pod_chine_r", "mm", "25", "DECISION Steven 2026-12-24 (echange 84 : conge du bord inferieur, effet de carre et forme d'etrave a l'avant) - rayon du conge ; cote : hypothese. 30 (la moitie de l'epaisseur) jusqu'a l'echange 144 : sur la planche de 330 mm les cornes sont plus cintrees et la geometrie limite le conge a 27,9 mm"),
    ("pod_notch_clear", "mm", "6", "DECISION Steven 2026-12-24 (echange 85 : combler le vide entre les bras des ailes et le pod) - jeu entre le flanc de l'echancrure et la branche oblique des ailes ; cote : hypothese"),
    ("pod_heel_len", "mm", "120", "DECISION Steven 2026-12-24 (echange 86 : avant de la coque arrondi, qui repond au cale-pied) - longueur de la descente du nez de la gangue vers le plateau du pied avant ; cote : hypothese"),
    ("pod_lip_w", "mm", "60", "DECISION Steven 2026-12-24 (echange 86 : remontee progressive sur la peripherie du plateau) - largeur de la remontee ; cote : hypothese"),
    ("pod_lip_h", "mm", "25", "HYPOTHESE - hauteur de la remontee au bord de la planche"),
    ("pod_pocket_clear", "mm", "8", "DECISION Steven 2026-12-24 (echange 91 : la membrane avant n'a plus d'interet) - les ailes logent dans une poche sous le pont ; jeu au-dessus des branches ; cote : hypothese"),
    ("pod_notch_half", "mm", "85", "HYPOTHESE - demi-largeur de l'echancrure de l'avant en U"),
    ("pod_notch_back", "mm", "35", "HYPOTHESE - l'echancrure commence a cette distance derriere l'axe des ailes"),
    ("pod_horn_round", "mm", "450", "HYPOTHESE - longueur de l'arrondi regulier des cornes (quart d'ellipse, du bord de la planche a l'echancrure)"),
    ("pod_hump_h", "mm", "250", "DECISION Steven 2026-12-23 (20 a 30 cm) - hauteur de l'hiloire au-dessus du pont, autour du passage de roue"),
    ("pod_hump_rear", "mm", "150", "HYPOTHESE - debut de l'hiloire, devant l'axe de pivot"),
    ("pod_hump_front", "mm", "50", "HYPOTHESE - fin de l'hiloire, devant le bout du passage de roue"),
    ("pod_hump_half", "mm", "190", "HYPOTHESE - demi-largeur exterieure de l'hiloire : flancs droits, les jambes de la fourche passent dehors"),
    ("pod_rim_h", "mm", "110", "DECISION Steven 2026-12-24 (echange 84 : cale-pied de freesurf a l'avant) - hauteur de la crete du cale-pied au-dessus du pont ; cote : hypothese"),
    ("pod_rim_len", "mm", "220", "DECISION Steven 2026-12-24 (echange 84) - longueur du cale-pied : courbe fluide qui prolonge le plateau du pied avant jusqu'au bout des cornes ; cote : hypothese"),
    ("pod_lug_r", "mm", "45", "HYPOTHESE - chape centrale qui relie la coque a l'axe du bras oscillant : rayon autour de l'axe de pivot"),
    # --- coque MONOBLOC tenue a l'axe du bras AU MILIEU seulement (DECISION Steven 2026-12-23, echanges 66 et 73 : retour a la conception d'origine) ---
    ("pod_rail_rear", "mm", "60", "HYPOTHESE - le pont ne commence qu'a cette distance DEVANT l'axe de pivot : rien du pod a l'exterieur du bras au droit de l'axe"),
    # --- coque ENVELOPPANTE (DECISION Steven 2026-12-23, echange 74) : une gangue fermee autour du debattement du bras et de la roue, ouverte en haut pour la seule roue ; sa forme est deduite du volume balaye (dw_sweep) ---
    ("pod_shell_step", "mm", "90", "HYPOTHESE - coque enveloppante : pas des sections le long du pod"),
    ("pod_shell_clear", "mm", "8", "HYPOTHESE - coque enveloppante : jeu entre le volume balaye par le bras et la roue et l'interieur de la coque"),
    ("pod_shell_wall", "mm", "5", "HYPOTHESE - coque enveloppante : epaisseur de la paroi"),
    ("pod_shell_min", "mm", "60", "HYPOTHESE - coque enveloppante : hauteur minimale au-dessus du pont, la ou seul le pneu passe"),
    ("pod_post_u", "mm", "150", "HYPOTHESE - montant central qui relie la langue au toit de la coque : debut, devant le pivot"),
    ("pod_post_len", "mm", "40", "HYPOTHESE - montant central : longueur"),
    ("pod_tongue_half", "mm", "swing_panel_inner_y - 22", "HYPOTHESE - demi-largeur de la langue centrale : elle passe entre les deux flancs du bras oscillant"),
    ("pod_tongue_front", "mm", "190", "HYPOTHESE - bout avant de la langue centrale, devant le pivot : le pneu passe a 255 mm du pivot au plus pres"),
    ("pod_shell_rear", "mm", "150", "DECISION Steven 2026-12-24 (echanges 80 et 82 : membrane a plat posee sur les bras) - la coque enveloppante ne commence qu'a cette distance devant l'axe de pivot ; derriere, c'est la membrane ; cote : hypothese (le pneu passe a 255 mm)"),
    ("pod_shin_d", "mm", "110", "HYPOTHESE - diametre du tibia du mannequin, que le creux epouse"),
    ("pod_shin_clear", "mm", "14", "HYPOTHESE - jeu entre le tibia et son creux"),
    ("pod_shin_depth", "mm", "30", "HYPOTHESE (echange 102 : le creux rappelle la posture du surfeur ; Steven l'affinera avec le mannequin) - profondeur du creux du tibia"),
    ("pod_shin_pad", "mm", "25", "HYPOTHESE - largeur du bossage de part et d'autre du creux"),
    ("pod_shin_blend", "mm", "90", "HYPOTHESE (echange 103 : lisser) - largeur sur laquelle le toit redescend en douceur de chaque cote du creux du tibia"),
    ("pod_shin_end", "mm", "60", "HYPOTHESE - le bossage s'arrete a cette distance du genou"),
    ("pod_membrane_t", "mm", "3", "HYPOTHESE - epaisseur figuree des membranes en accordeon"),
    ("pod_membrane_pitch", "mm", "30", "DECISION Steven 2026-12-24 (echange 85 : accordeon, pour garder une raideur longitudinale) - pas des plis, qui courent dans le sens de la longueur ; cote : hypothese"),
    ("pod_membrane_wave", "mm", "12", "HYPOTHESE - hauteur des plis des membranes"),
    ("pod_membrane_side", "mm", "40", "DECISION Steven 2026-12-24 (echange 87 : panneau plat rectangulaire dessus, accordeon cote charniere sur les deux cotes relies a la planche) - largeur de chaque soufflet ; cote : hypothese"),
    # --- appuis de tibia (DECISION Steven 2026-12-24, echange 88) : en position de snowboardeur, la jambe arriere s'appuie sur l'arriere de la coque, a gauche ou a droite ; toutes les cotes sont des hypotheses ---
    # --- bras d'aile THEORIQUES. DECISION Steven 2026-12-23 (precisee a l'echange 58) : chaque aile est un L ;
    #     la petite branche sort du pod sur le cote et sert d'AXE DE ROTATION, TRANSVERSAL ; la grande branche est le
    #     bras, vers l'avant, qui debat de haut en bas ; roue conique en bout, comme les bras de carre du modele Fusion ---
    ("wing_twist", "deg", "-7.27", "A ETUDIER (vrillage) - inclinaison de l'axe du cone en croisiere, positif = bout exterieur releve ; -7,27 = demi-angle du cone : generatrice a plat sur sol plat"),
    # --- echanges 78 a 82 (Steven, 2026-12-24) : ailes A L'INTERIEUR de l'avant en U ; deux branches PLATES par aile (une droite pres du plan median, une oblique dont le pied est cote corne) ;
    #     planche au sol, le dessous des bras prolonge le dessous du pod (plan de glisse unique) : le cone est sureleve sur sa platine ---
    ("wing_pivot_ahead", "mm", "100", "HYPOTHESE (etude st20) - axe des ailes devant le bout du passage de roue : laisse un pont de matiere entre le passage de roue et l'echancrure"),
    ("wing_arm_h", "mm", "25", "HYPOTHESE - branches plates des ailes : epaisseur"),
    ("wing_arm_h_root", "mm", "2 * wing_arm_h", "DECISION Steven 2026-12-25 (echange 115 : les ailes sont des stabilisateurs, mais elles semblent fragiles) - hauteur des branches a la charniere de la planche : le double de leur hauteur au cone, reduction progressive jusqu'a wing_arm_h cote axe des cones ; dessous a plat dans le plan de glisse"),
    ("pod_pocket_skin", "mm", "15", "HYPOTHESE (echange 115 : epaissir la planche a l'avant au passage des bras d'aile, en sections arrondies) - matiere gardee au-dessus de la poche des ailes ; la ou le pont de 60 n'y suffit pas, un bossage arrondi le surmonte"),
    ("pod_bump_half", "mm", "130", "HYPOTHESE - demi-largeur du bossage arrondi au-dessus de la poche des ailes"),
    ("wing_arm_w", "mm", "30", "HYPOTHESE - branches plates des ailes : largeur"),
    ("wing_pivot_w", "mm", "wing_arm_h / 2", "DECISION Steven 2026-12-24 (echange 81, plan de glisse) - axe des ailes au-dessus de la base : bras a plat, son dessous prolonge le dessous du pod"),
    ("wing_length", "mm", "605", "HYPOTHESE - branche droite : de l'axe de rotation a l'axe du cone (cones a la meme place qu'avant l'avancee de l'axe)"),
    ("wing_arm_y", "mm", "25", "HYPOTHESE (etude st20, variante miroir retenue par Steven) - ligne moyenne de la branche droite, depuis le plan median"),
    ("wing_web_t", "mm", "8", "DECISION Steven 2026-12-24 (echange 85 : combler le vide entre les bras des ailes) - voile plein entre les deux branches, a fleur de leur dessous (il agrandit le patin de glisse) ; epaisseur : hypothese"),
    ("wing_drop_max", "deg", "30", "DECISION Steven 2026-12-24 (echange 90, croquis mAxDebatement-cones) - butee basse des ailes sous le plan de glisse ; butee haute : a plat. En croisiere les cones ne touchent plus le sol"),
    ("wing_cone_clear", "mm", "10", "HYPOTHESE - jeu entre les cones et la face avant du pod, qui les epouse"),
    ("wing_cone_below", "mm", "20", "DECISION Steven 2026-12-25 (echange 113) - axe des cones abaisse : aile a plat, le bas du cone passe a cette distance SOUS le plan de glisse du pod et des branches ; les cones portent plus tot, le plan de glisse unique de l'echange 81 n'est plus tenu a l'avant"),
    ("wing_skid", "", "0", "DECISION Steven 2026-12-25 (echange 111 : supprimer les arceaux bleus derriere les roues) - 0 : pas de coin de remplissage derriere les cones ; 1 : coin de remplissage de l'echange 90"),
    ("wing_skid_clear", "mm", "4", "HYPOTHESE - jeu entre le cone et le coin de remplissage fixe a l'aile, derriere lui"),
    ("wing_gusset_len", "mm", "150", "DECISION Steven 2026-12-24 (echange 92 : platine a l'angle du L qui remonte l'axe du cone) - longueur de la platine le long du bras ; cote : hypothese (elle reste devant la face avant du pod)"),
    ("wing_heel_r", "mm", "11", "HYPOTHESE - talon d'Achille des ailes : rayon de la cosse des tendons"),
    ("wing_heel_len", "mm", "wing_arm_h_root + pod_pocket_clear - wing_pivot_w - wing_heel_r - 4", "DECISION Steven 2026-12-25 (echange 110, etude st22 option C) - talon d'Achille des ailes : DRESSE a 90 deg de la branche, COURT, de l'axe de l'aile a l'axe de la cosse ; RECALE echange 115 (30,5 au lieu de 32,5) : aile a plat la cosse reste 4 mm sous le plafond de la poche des ailes, devenue assez haute pour lui (plus de puits a travers le pont) : les tendons (compression vers l'avant, retenue vers l'arriere) courent dans l'epaisseur du pont"),
    ("wing_heel_y", "mm", "45", "HYPOTHESE (etude st22) - talon des ailes : distance au plan median, sur le moyeu de l'aile"),
    ("wing_heel_d", "mm", "20", "HYPOTHESE - talon des ailes : diametre du barreau"),
    ("wing_heel_w", "mm", "16", "HYPOTHESE - talon des ailes : largeur de la cosse"),
    ("wing_heel_clear", "mm", "4", "HYPOTHESE - jeu du talon des ailes dans son puits, a travers le pont"),
    ("wing_edge", "", "1", "DECISION Steven 2026-12-27 (echanges 195 et 196, etudes st51 et st52) - 1 : bras d'ailes AU BORD de la planche, le long du flanc des longerons, cones A L'EXTERIEUR des bras, talon de 100 mm a l'INTERIEUR sur un arbre qui traverse le longeron ; 0 : ailes dans la poche centrale (decisions du 2026-12-24)"),
    ("wing_edge_clear", "mm", "5", "HYPOTHESE - ailes au bord : jeu entre le flanc du longeron et la branche droite"),
    ("wing_edge_strut", "mm", "20", "HYPOTHESE - ailes au bord : pied de la branche oblique, en dehors de la branche droite (enveloppe de 50 mm validee par l'etude st51)"),
    ("wing_edge_heel_y", "mm", "90", "DECISION Steven 2026-12-27 (echange 196, etudes st50 et st52) - ailes au bord : talon a l'interieur, a cette distance du plan median (aucun contact avec le pied de mat a partir de 75 ; zone reservee par la session pied de mat)"),
    ("wing_edge_heel_len", "mm", "100", "DECISION Steven 2026-12-27 (echanges 192 et 193) - ailes au bord : talon de 100 mm, dresse au-dessus du pont, ressort partage avec la roue et le pied de mat ; la butee des lames est acceptee quand les leviers se cumulent"),
    ("wing_edge_hub_d", "mm", "20", "HYPOTHESE - ailes au bord : diametre de l'arbre qui traverse le longeron (il passe au-dessus de la paroi du dessous)"),
    ("wing_gusset_t", "mm", "8", "HYPOTHESE - platine d'angle : epaisseur"),
    ("wing_strut_y", "mm", "63", "HYPOTHESE (etude st20) - pied de la branche oblique, cote corne"),
    ("wing_cone_gap", "mm", "40", "HYPOTHESE - de la ligne moyenne de la branche droite au bout interieur du cone (le bas de la grande face, inclinee par le vrillage, passe a cote du bras)"),
    ("wing_cone_len", "mm", "110", "DECISION Steven 2026-12-24 (echange 82 : cones moins larges, pour un avant en etrave) - longueur axiale du cone ; cote : hypothese (176 dans le modele Fusion)"),
    ("wing_cone_small_d", "mm", "268.4", "Modele Fusion d'origine - petit diametre du cone"),
    ("wing_cone_large_d", "mm", "313.28", "Modele Fusion d'origine - grand diametre du cone"),
    ("wing_cone_large_out", "", "0", "Modele Fusion d'origine - 0 : grand diametre a l'INTERIEUR ; 1 : a l'exterieur"),
    # --- pied de mat THEORIQUE (depuis l'echange 60 : une FOURCHE a cheval sur l'ouverture de la roue, un seul axe transversal) : levier articule sur la planche, perpendiculaire a elle ---
    ("pilot_height", "mm", "1960", "DECISION Steven 2026-12-24 (echange 100 : le mannequin mesure 196 cm) - taille du pilote"),
    ("pilot_knee_flex", "deg", "30", "HYPOTHESE - flexion du genou arriere dans la pose de depart du mannequin"),
    ("pilot_facing", "", "-1", "HYPOTHESE - cote regarde par le pilote : -1 vers la droite (Y negatif), 1 vers la gauche"),
    ("mast_height", "mm", "1000", "DECISION Steven 2026-12-23 (cote de depart confirmee) - de l'articulation au point de harnais"),
    ("mast_tube_d", "mm", "50", "HYPOTHESE - diametre du pied de mat theorique"),
    ("mast_hinge_above_top", "mm", "95", "RECALE 2026-12-24 (echange 98 : la fourche est posee sur le replat du nez de la coque, plus sur le pont ; 20 avant) - DECISION Steven 2026-12-23 (echange 61 : au niveau du pont) - axe de la fourche au-dessus du pont ; cote : hypothese"),
    ("mast_hinge_ahead", "mm", "0", "DECISION Steven 2026-12-24 (echange 94, croquis AvancerLePiedDeMat ; echange 98, capture 193326 : recule sur le replat du nez de la coque) - axe de la fourche devant le bout du passage de roue ; cote : hypothese"),
    ("mast_fork_y_low", "mm", "85", "DECISION Steven 2026-12-24 (echange 94, croquis ModifierLePiedDeMat) - jambes de la fourche en V : distance au plan median a l'articulation ; cote : hypothese (largeur de la poche des ailes)"),
    ("mast_fork_y", "mm", "208", "HYPOTHESE - jambes de la fourche : distance au plan median (hors de l'hiloire, dans la largeur du pod)"),
    ("mast_fork_rise", "mm", "660", "HYPOTHESE - de l'axe a la traverse de la fourche : elle franchit le pneu planche au sol"),
    ("mast_fork_d", "mm", "30", "HYPOTHESE - diametre des jambes de la fourche"),
    ("mast_tendon_arm", "mm", "200", "HYPOTHESE (etude st10) - de l'articulation au point d'attache des tendons"),
    ("mast_swing", "deg", "20", "HYPOTHESE - debattement du pied de mat, vers l'avant et vers l'arriere"),
]


def expected(v):
    """Dérivés recalculés en Python pur : test de fidélité des expressions."""
    return {"wheel_axle_z": v["wheel_tire_d"] / 2}


def main():
    c = dw.Checks()
    with dw.open_model() as d:
        created, changed, errors = dw.set_parameters(d, PARAMS)
        v = dw.values(d)
        c.true("tous les parametres poses", not errors and all(p[0] in v for p in PARAMS),
               "{} dans la table, {} dans le modele".format(len(PARAMS), len(v)))
        if not errors:
            for name, target in expected(v).items():
                c.equal(name, v[name], target)
        if not c.failures:
            dw.save(d)

    print("Parametres : {} crees, {} modifies, {} erreurs".format(
        len(created), len(changed), len(errors)))
    for line in changed + errors:
        print("  " + line)
    return c.summary("dw01_parameters")


if __name__ == "__main__":
    sys.exit(main())
