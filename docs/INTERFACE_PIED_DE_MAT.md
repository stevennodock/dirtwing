# Interface pied de mât / module de roulage — côté pied de mât

> Rédigé le 26 décembre 2026 par la session « Siège pilote » pour la session qui tient la planche.
> Règle de Steven : le module de roulage reste maître de ses poulies et de sa planche ; le pied de mât s'adapte ; un conflit remonte à Steven.
> Sources : `studies/st31_core.py`, `studies/st31_pied_contraint.py`, `studies/st31_maquette.py`, `model/theoric/siege-kangourou-pied*.sc`.

## Ce que le pied de mât fournit
| Donnée | Valeur |
|---|---|
| Brin unique | sort sous la planche, au centre du fût creux, vertical |
| Tension du brin | 3 656 N en croisière ; 3 403 N debout ; 5 241 N siège au fond |
| Tirer 20 mm de brin en croisière | tension +13 % (4 127 N), possible |
| Brin disponible, siège au fond | **15 mm conseillés, 30 mm au grand maximum** (corrigé : les 38 mm annoncés ne comptaient que la contrainte des lames ; la patte devient instable vers 35 mm, voir réponse 3) |
| Diamètre du brin dessiné | 5 mm [H] |

## Ce que le pied de mât demande
| Donnée | Valeur |
|---|---|
| Position | axe du fût à 520 mm devant l'axe de roue (roue en croisière) [H] |
| Emprise sur la planche | socle de 104 mm de diamètre ; perçage de 16 mm pour le brin |
| Hauteur au-dessus de la planche | axe de gîte 186 mm, axe de bascule 276 mm |
| Mouvements | gîte +/-75 deg, bascule 10 avant / 15 arrière, lacet +/-10 deg |
| Pieds du pilote | avant : 110 mm devant le fût ; arrière : 700 mm derrière ; tous deux à 175 mm à gauche [H] |

## Points à trancher ensemble
1. À 520 mm devant la roue, le fût tombe dans la zone du pont, de la poche des ailes et du bossage du modèle léger (signalé côté planche).
2. Siège au fond, la patte devient instable vers 35 mm de brin tiré, avant la limite des lames : il faut un rapport de palan ou une butée.
3. Roue : course complète pilote debout ou en croisière. Siège au fond, le garde-roue touche le BASSIN DU PILOTE à 28 % (les 53 % annoncés ne comptaient que la patte).
4. Frottement du brin sur ses renvois non compté.

---

# Côté planche (module de roulage)

> Ajouté le 26 décembre 2026 par la session « Migration SolidCraft » (planche, bras oscillant, ailes, garde-roue).
> Source : modèle léger `model/light/dirtWing-light.sc` rejoué à 12 h 53 (`dw04_pod`, `dw05_wings`, `dw10_wheel_guard`),
> valeurs relues par script dans le modèle. Le modèle léger n'est pas encore validé par Steven.
> Repère de la planche : u = distance devant le pivot du bras oscillant, le long du pont ; y = gauche ; w = au-dessus du dessous de la planche.

## Ce que la planche offre autour du fût
| Donnée | Valeur |
|---|---|
| Pivot du bras oscillant | u = 0 ; bras de 600 mm ; axe de roue en croisière à u = 551 |
| Bras : angles | détente -39 deg, croisière -23,3 deg, compression complète +23,3 deg (0 = bras parallèle au pont) |
| Passage de roue (traverse la planche) | jusqu'à u = 983, large de 145 mm |
| Garde-roue (oscille avec le bras) | rayon 368 mm, large de 129 mm (pneu : 345 et 110) ; bras à 0 deg il atteint u = 968 |
| Pont plein (60 mm + bossage 8 à 13 mm) | de u = 983 à u = 1018 seulement, soit 35 mm, entre le passage de roue et la poche |
| Poche des ailes, ouverte par-dessous | de u = 1018 jusqu'à l'avant (u = 1497) ; demi-largeur 85 mm à l'axe des ailes, 56 mm au bout |
| Axe des ailes (transversal) | u = 1053, à 12,5 mm au-dessus du dessous de la planche |
| Peau au-dessus de la poche | 15 mm [H], tenue par un bossage arrondi large de 260 mm |
| Planche hors poche et hors passage de roue | 60 mm pleins, de y = 85 à y = 225 de chaque côté |

## Où tombe le fût demandé (520 mm devant l'axe de roue)
- u = 1071 : dans la poche des ailes, 18 mm devant l'axe des ailes. Sous le socle de 104 mm il n'y a que la peau de 15 mm,
  sur toute sa surface (la poche fait 170 mm de large à cet endroit).
- Le brin vertical descend donc dans la poche, entre les deux talons des ailes (à y = +/-45 mm), et sort sous la planche
  18 mm devant l'axe des ailes.
- Dégagement en plan avec le garde-roue : le bord arrière du socle est à u = 1019, le garde-roue s'arrête à u = 968.

## Ce que les leviers du module demandent (cinématique seule, efforts pas encore calculés par script)
| Levier | Talon | Course du talon |
|---|---|---|
| B, bras oscillant | 200 mm, dans le plan médian | 163 mm de la croisière à la compression complète ; 55 mm de la croisière à la détente |
| A et D, ailes | 30,5 mm, dressé dans l'épaisseur du pont, à y = +/-45 | 16 mm pour les 30 deg de débattement |
| C, planche | pas de talon : elle porte les renvois | — |

## Points à trancher ensemble (suite)
5. Socle sur 15 mm de peau : à déplacer, ou la planche est à renforcer sous lui. Rien n'est décidé.
6. 163 mm de course au talon du bras pour 38 mm de brin disponibles : rapport d'au moins 4,3 si le bras doit aller au bout
   de sa course siège au fond. Les efforts correspondants ne sont pas encore calculés.
7. Le pied de mât du modèle léger (`dw06_mast`, charnière à 95 mm, +/-20 deg) et son mannequin debout font doublon avec st31.

---

# Côté pied de mât : réponses aux quatre vérifications

> Ajouté le 26 décembre 2026 par la session « Siège pilote ». Calculs et relevés seulement : aucun script ni modèle modifié.
> Course de roue : 0 % = croisière, 100 % = planche posée (bras à +23,3 deg). Descente lente, sans frottement [H]. Pilote de 95 kg.
> Pivot du bras oscillant supposé à 48 mm au-dessus du pont [H] : à confirmer côté planche, tous les pourcentages en dépendent.

## 1. Position du fût : de 520 à 560 mm environ, 530 à 540 mm au mieux
L'équilibre de la patte ne dépend pas de cette position : ce sont la roue et la posture qui la bornent. Mains inchangées, le pilote suit le fût.
| Fût devant l'axe de roue | Garde-roue / patte, croisière, course complète | Garde-roue / cuisse arrière, debout et croisière | Verdict |
|---|---|---|---|
| 450 mm | touche (81 % en croisière, 87 % debout) ; le socle touche dès 30 % | libre | impossible |
| 480 mm | touche la tourelle à 55 % | libre | impossible |
| 500 mm | aucun contact sur la maquette, mais jeu nul au calcul | 16 mm | trop juste |
| 520 mm | 9 mm | 11 mm | possible, serré |
| 540 mm | entre 9 et 36 mm (non calculé à cette cote) | 6 mm | possible, serré |
| 560 mm | 36 mm | 2 à 3 mm | limite |
| 600 mm | 66 mm | touche en fin de course | à exclure sans changer la posture |
| 700 mm | 145 mm | touche vers 82 à 96 % | à exclure sans changer la posture |

- À 450 mm (u = 1001), le socle irait de u = 949 à 1053 : il mordrait sur le passage de roue (u = 983) et sur la poche (u = 1018).
- Avancer ne fait pas sortir de la poche, qui va jusqu'à u = 1497. Le bois plein est sur les côtés, au-delà de y = 85.
- Pieds : si le fût avance et que les pieds restent en place, le pied avant reste devant le centre d'appui jusque vers 690 mm.
  Debout à 520 mm, la jambe avant est trop courte de 3 % : le talon avant se lève. Ce défaut disparaît vers 580 mm.
- Piquage : avancer l'ensemble de 100 mm ajoute environ 56 N.m de moment vers l'avant au contact de la roue.
- Non contrôlé : garde-roue avec lacet ou gîte en même temps que la roue en haut.

## 2. Garde-roue (rayon 368, largeur 129), fût à 520 mm
| Posture | Arrêt par la patte | Arrêt par le pilote |
|---|---|---|
| Debout | aucun, 100 % | aucun, 100 % (jeu 11 mm) |
| Croisière | aucun, 100 % (jeu 9 mm) | aucun, 100 % (jeu 13 mm) |
| Siège au fond | contact entre 58 et 60 % | **bassin à 28 %** (34 % avec le pneu seul, 345 x 110) |

Le bassin commande, et avancer le fût n'y change rien. Course permise selon la hauteur des hanches au-dessus du pont :
| Hanches (mm) | 930 à 798 | 753 | 709 | 665 | 621 | 577 | 532 | 488 | 444 | 400 |
|---|---|---|---|---|---|---|---|---|---|---|
| Course de roue | 100 % | 96 % | 90 % | 83 % | 74 % | 65 % | 56 % | 47 % | 38 % | 28 % |

Roue en haut et siège au fond s'excluent donc : c'est la conséquence de la règle « pilote debout quand la roue va au bout ».

## 3. Tension du brin (N), contrainte des lames (MPa) ; le crochet du pilote ne bouge pas
| Brin tiré (mm) | 0 | 10 | 20 | 30 | 40 | 50 | 60 |
|---|---|---|---|---|---|---|---|
| Debout | 3 404 / 253 | 3 649 / 277 | 3 886 / 300 | 4 115 / 323 | 4 337 / 346 | 4 553 / 368 | 4 764 / 391 |
| Croisière | 3 656 / 276 | 3 896 / 299 | 4 127 / 322 | 4 352 / 345 | 4 570 / 368 | 4 782 / 391 | 4 989 / 413 |
| Siège au fond | 5 240 / 409 | 5 481 / 433 | 5 716 / 456 | 5 942 / 478 | instable | instable | instable |

- Raideur propre de la patte, siège au fond : 69 N.m/rad à 0 mm, 58 à 10, 43 à 20, 22 à 30, 6 à 34, négative à 36. Mon critère de
  l'étude est 50 : d'où 15 mm conseillés. Au-delà de 35 mm le pied bascule brutalement vers sa butée avant.
- Croisière : 71 N.m/rad encore à 60 mm, donc 60 mm utilisables.
- Rapport de palan : 163 mm de talon pour 30 mm font 5,4 ; pour 15 mm, 10,9. Mais siège au fond la roue s'arrête à 28 % (réponse 2) :
  le talon ne fait alors qu'une partie de ses 163 mm. À recalculer côté planche avec cette course réelle.
- Brin relâché (bras vers la détente, 55 mm au talon) : non calculé.

## 4. Efforts au socle (au niveau du pont, dans l'axe du fût)
| Cas | Vertical, vers le bas | Horizontal | Moment avant / arrière | Lacet à 10 deg |
|---|---|---|---|---|
| Debout | 3 764 N | 43 N | 6 N.m | 234 N.m |
| Croisière | 4 064 N | 33 N | 30 N.m | 251 N.m |
| Siège au fond | 5 961 N | -27 N | 204 N.m | 360 N.m |
| Aile lâchée en croisière (pied en butée avant) | 3 526 N | 336 N | -260 N.m | — |
| Siège au fond, pilote déplacé de 10 cm (pied en butée) | 4 857 à 6 078 N | 421 N au plus | -266 à +255 N.m | — |

Pire cas proposé pour le calcul [H] : lames à 500 MPa (brin à 6,1 kN) et efforts du pilote et de l'aile doublés pour le choc.
| Vertical | Horizontal | Moment avant / arrière | Moment latéral (aile couchée à 75 deg) | Lacet |
|---|---|---|---|---|
| 7,7 kN | 0,85 kN | +/-530 N.m | 260 N.m (1,4 kN de côté, à 186 mm du pont) | 420 N.m |

- Environ 90 % de l'effort vertical vient du brin lui-même : il appuie sur le socle et tire d'autant vers le haut sur son premier renvoi.
  Un renvoi fixé juste sous le socle referme cet effort sur lui-même ; la peau ne porterait plus que le pilote, l'aile et les moments.
- Les 15 mm de peau ne sont pas vérifiés ici : c'est la résistance de la planche. Piste : une embase plus large, prenant appui
  sur le bois plein au-delà de y = +/-85 [H], à décider côté planche.
- Non couverts [H] : choc sur la butée de lacet, chute de côté, frottement.

---

# Côté planche : suite aux quatre réponses

> Ajouté le 26 décembre 2026 par la session « Migration SolidCraft ».

- **Hauteur du pivot du bras : confirmée.** Le pivot est à 48,3 mm au-dessus du dessus du pont (axe de roue à 129 mm sous le
  dessous de la planche en croisière, bras de 600 mm à -23,3 deg, pont de 60 mm). L'hypothèse de 48 mm est donc bonne.
- **Point 6 corrigé.** Brin disponible : 60 mm en croisière et debout ; siège au fond 15 mm conseillés, 30 mm au plus, et la roue
  s'y arrête à 28 % de sa course (bassin). Le rapport de palan se calcule donc sur la croisière : 163 mm de talon pour 60 mm de
  brin, soit 2,7 au moins à rapport constant. À établir par script côté planche, efforts compris, avec la détente (55 mm au talon).
- **Position du fût.** Entre 520 et 560 mm le fût reste dans la poche des ailes : la planche doit donc le porter par une embase
  appuyée sur le bois plein au-delà de y = +/-85, avec un renvoi du brin fixé sous le socle. À étudier côté planche, puis à
  faire trancher par Steven. Rien n'est modifié dans le modèle léger.

---

# Côté pied de mât : décisions de Steven et hauteurs de siège intermédiaires

> Ajouté le 26 décembre 2026 par la session « Siège pilote ». Calcul seulement, aucun modèle modifié.

**Décidé par Steven :** roue limitée à 28 % siège au fond : accepté. Embase plus large sur la planche : accord, si le côté planche n'y voit pas de conflit.

**Rapport de palan : viser 3 plutôt que 2,7** (rapport constant, course de roue arrêtée à la limite du pilote, talon proportionnel à l'angle du bras).
| Hanches (mm) | 930 à 798 | 709 | 621 | 577 | 532 | 488 | 444 | 400 |
|---|---|---|---|---|---|---|---|---|
| Course de roue permise | 100 % | 90 % | 74 % | 65 % | 56 % | 47 % | 38 % | 28 % |
| Brin tiré au rapport 2,7 (mm) | 60 | 54 | 45 | 39 | 34 | 28 | 23 | 17 |
| Raideur de la patte alors (critère : 50 N.m/rad) | 67 à 78 | 66 | 60 | 56 | 53 | 50 | 49 | 48 |
| Rapport qui tient le critère | 2,6 | 2,3 | 2,2 | 2,3 | 2,5 | 2,7 | 2,8 | 2,9 |

- Contrainte des lames : 449 MPa au plus à ce rapport. Non compris : frottement, choc rapide, détente du bras.
- **Butée manquante :** dans le modèle, rien n'arrête la roue à la limite du pilote, sinon son bassin. La limite dépend de la hauteur du siège :
  il faut une butée ou un durcissement liés au siège, à concevoir.

**Assemblage par liens (`dw11_assembly.py`) :** avis favorable. Les modèles `siege-kangourou-pied*.sc` contiennent une planche et une roue
schématiques (`sa-pont-*`, `sa-roue-*`, `sa-pivot-bras`) qui feraient double emploi : une version sans elles est à produire côté pied de mât.
Origine du modèle : axe de bascule, 276 mm au-dessus du pont.

---

# Côté pied de mât : une butée unique sur la course des lames suffit-elle ?

> Ajouté le 26 décembre 2026 par la session « Siège pilote », sur une idée du côté planche. Calcul seulement. Palan de rapport 3.

**Oui, à 158 mm de course des lames.** À la limite permise de la roue, la course totale varie peu tant que le siège est bas : 159 à 170 mm.
| Hanches (mm) | 930 | 842 | 798 | 753 | 709 | 665 | 621 | 577 | 532 | 488 | 444 | 400 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Lames prises par le siège (mm) | 92 | 101 | 106 | 111 | 116 | 121 | 126 | 132 | 137 | 143 | 149 | 155 |
| Course totale, roue à sa limite (mm) | 142 | 152 | 156 | 159 | 161 | 163 | 164 | 165 | 166 | 168 | 169 | 170 |
| Roue permise par le pilote | 100 % | 100 % | 100 % | 96 % | 90 % | 83 % | 74 % | 65 % | 56 % | 47 % | 38 % | 28 % |
| Roue arrêtée par une butée à 158 mm | 100 % | 100 % | 100 % | 94 % | 84 % | 73 % | 62 % | 51 % | 40 % | 29 % | 17 % | 6 % |
| Roue arrêtée par une butée à 170 mm | 100 % | 100 % | 100 % | **100 %** | **100 %** | **97 %** | **86 %** | **75 %** | **63 %** | **52 %** | **40 %** | 28 % |

- En gras : la roue toucherait le pilote. Une butée réglée sur les 28 % du siège au fond (170 mm) ne protège donc pas les hauteurs intermédiaires.
- À 158 mm, la roue va à fond debout et en croisière, et s'arrête partout avant le pilote. Prix : 6 % de course au lieu de 28 % siège au fond.
- Elle arrête aussi le siège à 158 mm : 3 mm sous la position la plus basse (155 mm). Un tampon souple est nécessaire. Son
  écrasement et le jeu voulu devant le pilote ne sont pas comptés.
- Pour retrouver les 28 % en restant sûr, il faudrait une butée variable avec la hauteur du siège (came).
- Emplacement possible [H] : fin de course des tiges coulissantes du tibia. Rien n'est dessiné. Dépend du rapport 3 constant.

---

# Côté pied de mât : fichier livré pour l'assemblage

> Ajouté le 26 décembre 2026 par Skippy (session « Siège pilote »), sur feu vert de Steven.

- Fichier : `cad/solidcraft/model/theoric/siege-kangourou-pied-assemblage.sc` ; reconstruit par `py -3.13 cad/solidcraft/studies/st31_maquette.py assemblage`.
- Pose de croisière, articulé (28 liaisons mobiles), avec pilote et aile, sans `sa-pont-*`, `sa-roue-*` ni `sa-pivot-bras`.
- Origine au centre du socle, sur le dessus du pont ; X avant, Y gauche, Z haut. Le brin descend à la verticale jusqu'à Z = -130.
- `sa-pied` est la pièce fixe : elle porte aussi les appuis des pieds du pilote, à Z = 0. Mouvement enregistré `mouvement` : 58 pas.
- Contrôles : 12, 0 écart ; 58 pas sans collision ; insertion par lien en mode souple essayée, gîte, lacet et bascule répondent.
- Non compris : butée des lames, embase large, renvoi du brin. Le brin n'est pas relié à la roue.

---

# Côté pied de mât : place du pied arrière face au bras oscillant

> Ajouté le 26 décembre 2026 par Skippy, à la demande de Gaspard. Calcul seulement. Fût à 530 mm devant l'axe de roue.
> Bras modélisé simplement [H] : aussi large que l'ouverture de la planche (184 mm de l'axe au pivot, 140 à l'axe de roue), 80 mm de haut. À confirmer sur le vrai bras.

**Le contact est confirmé.** Mon étude supposait un bras étroit : les « 100 % de course » debout et en croisière ne valent donc pas avec le
pied arrière à 175 mm. L'essai de Gaspard montre un contact dès -7,9 deg, soit un tiers de la course au plus.

| Pied arrière (cheville) | Jeu avec le bras | Jambe arrière, debout / croisière | Verdict |
|---|---|---|---|
| 700 mm derrière le fût, à 175 mm de l'axe (actuel) | -35 mm | 92 / 83 % | touche |
| 700 mm, à 215 mm | -4 mm | 92 / 83 % | touche |
| 700 mm, à 230 mm | +8 mm | 93 / 84 % | passe, serré |
| **700 mm, à 245 mm** | **+20 mm** | 93 / 84 % | **conseillé** |
| 700 mm, à 260 mm | +31 mm | 93 / 84 % | passe |
| Devant l'axe de roue (400 à 460 mm), à 175 ou 181 mm | -8 à -17 mm | 90 / 81 % | touche, et la jambe touche le garde-roue |
| Derrière le pivot (1 300 mm), à 175 ou 230 mm | -53 à +2 mm | 121 / 114 % et plus | jambe trop courte |
| Rehaussé de 100 à 250 mm, à 175 mm | -21 à -43 mm | 67 à 87 % debout | touche encore |

- Écarter le pied ne change presque rien à la posture : jeu avec la patte 22 mm, inchangé.
- Le bord extérieur du pied arrive à 289 mm de l'axe, pour une planche qui s'arrête à 225 mm : il faut un appui de pied débordant
  d'environ 65 mm, ou une planche élargie à cet endroit ; des deux côtés si le pilote change de sens.
- Non vérifié : équilibre latéral du pilote avec le pied plus écarté, essai sur la maquette, résistance de l'appui débordant.

---

# Côté pied de mât : fichier d'assemblage mis à jour (rotule d'aile, entonnoir du filin)

> Ajouté le 26 décembre 2026 par Skippy, sur demande de Steven. Interface avec la planche inchangée : origine, socle, brin, efforts.

- Aile sur rotule à trois axes : bille de 40 mm sur l'axe du bras, bague sur l'aile. Liaisons `sa-aile-tangage`, `sa-aile-gite` (+/-20 deg), `sa-aile-lacet` (+/-20 deg, nouvelle).
- Langue en entonnoir ajouré : deux bords arrondis, trois traverses rondes en U. Le filin part de côté : liaison `sa-devers`, 12 deg à gauche, 7,7 deg à droite.
- Renommé : `sa-filin-corde` devient `sa-corde-brin` ; la bille `sa-cardan-bille` devient `sa-femur-bille`.
- Contrôle de collision : la paire `sa-femur-bille` / `sa-aile-bague` (surfaces sphériques de même centre, jeu de 0,3 mm) coûte 30 s ; l'exclure du calcul.
- Contact connu : cuisse gauche du pilote contre la patte (2 cm³), siège assez bas et filin à fond à droite. Le pied arrière est toujours à 175 mm.

---

# Côté pied de mât : réponse au budget du brin (st32)

> Ajouté le 26 décembre 2026 par Skippy. Calcul seulement, crochet du pilote tenu, descente lente, sans frottement [H].

**Correction : « 60 mm disponibles » n'est pas une limite.** C'était la fin de mon tableau. En croisière le brin peut être tiré jusqu'à 95 mm
avec le critère de stabilité (50 N.m/rad), 100 mm à 500 MPa. **Au rapport 1,76, la course et l'effort passent donc ensemble en croisière.**

1. **Charge de roue de 755 N : cohérente.** Portance de 40 % en croisière : c'est mon hypothèse [H], pas une mesure. Le socle reçoit 407 N (hors
   brin) et les pieds environ 150 N, soit 0,6 fois le poids du pilote. Les 20 kg de machine doivent inclure la patte et l'aile.
2. **Loi du brin : presque linéaire,** 24 N/mm au début, 21 vers 60 mm, 19 vers 90 mm ; 22 en moyenne de 0 à 60. Énergie de 0 à 60 mm : 260 J, comme trouvé.
   Tension en croisière : 5 071 N à 64 mm, 5 389 à 80, 5 696 à 96. De 0 à 93 mm : environ 435 J, pour 359 demandés.
3. **Croisière plus haute : peu de gain.** Pilote debout, 104 mm et environ 470 J au lieu de 95 mm et 445 J.

| Hanches (mm) | 930 | 842 | 798 | 753 | 665 | 577 | 532 | 488 | 444 | 400 |
|---|---|---|---|---|---|---|---|---|---|---|
| Roue permise par le pilote | 100 % | 100 % | 100 % | 96 % | 83 % | 65 % | 56 % | 47 % | 38 % | 28 % |
| Brin tiré au rapport 1,76 (mm) | 93 | 93 | 93 | 89 | 77 | 60 | 52 | 44 | 35 | 26 |
| Raideur de la patte (critère 50) | 66 | 52 | 42 | 34 | 30 | 30 | 28 | 28 | 29 | 32 |
| Contrainte des lames (MPa) | 463 | 485 | 496 | 499 | 498 | 488 | 483 | 479 | 475 | 469 |
| Course totale des lames (mm) | 178 | 187 | 191 | 193 | 192 | 188 | 186 | 184 | 183 | 180 |
| Roue avec une butée unique à 180 mm | 100 % | 92 % | 87 % | 81 % | 69 % | 56 % | 49 % | 42 % | 35 % | 28 % |

- La patte reste stable partout, mais sous mon critère dès que le siège descend sous la croisière. Avec la butée à 180 mm elle en est un peu moins loin.
- La butée à 158 mm valait pour le rapport 3. Au rapport 1,76, **180 mm** protège le pilote à toutes les hauteurs et garde les 28 % siège au fond
  (pourcentages interpolés).
- Réserve pour l'atterrissage : 435 - 359 = 75 J environ, soit 10 cm de chute de l'ensemble avant le fond de course de roue. C'est peu.
- Vers 60 mm de brin en croisière, le harnais porte tout le poids du pilote ; au-delà il le soulève. Le pilote se redresse alors, et la
  situation réelle se place entre les colonnes 842 et 930.

---

# Côté pied de mât : pied arrière libre, et stabilité avec le « talon 2 »

> Ajouté le 26 décembre 2026 par Skippy.

**Pied arrière libre dans `siege-kangourou-pied-assemblage.sc`** (demande de Steven) : `pi-appui-d` devient une liaison plane. Le pied glisse à plat
de +/-500 mm en long et +/-300 mm de côté, et pivote de +/-90 deg. Il ne se lève plus. Le pied avant ne change pas.

**Patte le long de la loi « talon 2 »** (brin de -22 à +68 mm ; roue arrêtée à 65 %, ou avant par le pilote ; crochet tenu, sans frottement [H] ;
brin selon l'angle interpolé sur les trois points de la loi [H]) :
| Hanches (mm) | 930 | 842 | 798 | 753 | 665 | 577 | 532 | 488 | 444 | 400 |
|---|---|---|---|---|---|---|---|---|---|---|
| Brin en haut de course (mm) | 68 | 68 | 68 | 68 | 68 | 68 | 57 | 46 | 36 | 25 |
| Raideur en haut (critère 50 N.m/rad) | 76 | 67 | 62 | 58 | 45 | **8** | 16 | 22 | 28 | 34 |
| Contrainte des lames en haut (MPa) | 409 | 430 | 442 | 454 | 478 | **503** | 494 | 485 | 477 | 468 |
| Course des lames en haut (mm) | 155 | 164 | 169 | 174 | 184 | 194 | 191 | 187 | 183 | 180 |
| Tension en haut (N) | 4 926 | 5 149 | 5 269 | 5 396 | 5 671 | 5 961 | 5 926 | 5 890 | 5 868 | 5 837 |
| Tension brin rendu de 22 mm (N) | 2 826 | 3 097 | 3 235 | 3 378 | 3 674 | 3 989 | 4 154 | 4 327 | 4 507 | 4 696 |

- **Butée unique : 180 mm de course des lames, inchangée.** Elle n'agit pas au-dessus de 750 mm de hanches (65 % de course complets) et coupe la zone
  presque instable vers 577 mm : le brin s'y arrête vers 53 mm au lieu de 68. Avec elle, raideur de 32 à 50 environ siège bas (interpolé), 468 MPa au plus.
- **Brin rendu : sans danger, pieds sur la planche.** La patte devient plus stable (85 à 94), les lames gardent au moins 72 mm de course et le brin reste tendu
  (2 826 N au moins). Il faut une butée de détente sur le bras. Pilote en vol, pieds décollés : non calculé.
- **Atterrissage :** de la détente complète à 65 %, le brin absorbe environ 375 J en croisière ; porter la charge normale sur ce trajet en prend 340.
  Il reste environ 35 J, soit 4 à 5 cm de chute. Le siège et l'aile absorbent en plus, mais le siège tire sur les mêmes lames.

---

# Côté pied de mât : mannequin aux articulations humaines

> Ajouté le 26 décembre 2026 par Skippy (demande de Steven transmise par Gaspard). Calcul : `cad/solidcraft/studies/st31_mannequin.py`.

- `siege-kangourou-pied-assemblage.sc` (18 h 25) : 48 liaisons mobiles, 45 sous-composants. Hanches, épaules, chevilles et mains sont des pivots à la suite,
  butées absolues ; la valeur lue est l'angle depuis la position anatomique (`pi-hanche-flexion-g`, `pi-genou-d`...). Amplitudes de Gaspard [H].
- Ajouts de Skippy [H] : rotation du tibia -35 / +20 ; épaule écartée de -30 à +90, le reste se fait par la flexion ; crochet du harnais en trois pivots
  (penché +/-35, gîté +/-30, tourné +/-45).
- Non limité : la flexion du poignet, car le poing roule sur la barre. Tronc et cou d'un seul bloc.
- **Pieds de part et d'autre de la roue** : avant (110 ; 175), arrière (-700 ; **-245**), pied arrière tourné de 95 deg vers la droite. L'ancienne pose
  pliait la jambe arrière à l'envers. Pied arrière à gauche : aucune posture trouvée dans les plages quand le siège descend.
- `pi-appui-d` : +/-500 mm en long, de -200 à +550 mm de côté, de -90 à +135 deg depuis cette pose ; les deux côtés de la roue sont permis.
- Roue arrêtée à 65 % dans la maquette aussi.
- Le filin de côté est moins libre avec un pilote : vers la droite la cuisse gauche entre dans la patte.

---

# Côté pied de mât : pieds du pilote et planche de 330 mm

> Ajouté le 26 décembre 2026 par Skippy, après le bras en treillis (112 mm) et la planche de 165 mm de demi-largeur. Calcul seul ; pieds à plat, tronc
> d'un seul bloc [H]. Dépassement = au pire sur les sept hauteurs de siège étudiées.

| Pied arrière (x ; y ; direction) | Emprise en largeur | Dépassement des plages |
|---|---|---|
| -550 ; -200 ; -95 deg | 116 à 403 mm | 1 deg |
| -700 ; -245 ; -95 deg (fichier actuel) | 161 à 448 mm | 0 |
| -700 ; -200 ; -95 deg | 116 à 403 mm | 5 deg |
| -550 ; -160 ; -95 deg | 76 à 363 mm (au-dessus du bras) | 6 deg |
| -550 ; +160 ; dans l'axe (à gauche) | 116 à 204 mm | 54 deg |
| traverse arrière, x -1150 | sur la planche | hors de portée siège haut : 1 145 mm pour une jambe de 962 |

- Aucune position essayée ne tient à la fois sur la planche et dans les plages : il faut un repose-pied à droite. La plus compacte est (-550 ; -200),
  avec 4 mm seulement entre le talon et le bras.
- Pied avant (110 ; 175 ; -15 deg) : il va jusqu'à 238 mm environ, soit 73 mm hors de la planche. Ramené à 145 mm : 2,7 deg de dépassement et 1 mm de jeu avec la patte.

---

# Côté pied de mât : les deux pieds libres (fichier de 19 h 05)

> Ajouté le 26 décembre 2026 par Skippy, demande de Steven pour placer les repose-pieds.

- `pi-appui-g` : liaison plane, +/-300 mm en long, de -120 à +250 mm de côté, de -75 à +105 deg, depuis (110 ; 175 ; -15 deg).
- `pi-leve-g` : levée du pied avant ; la remettre à 0 pour lire une position pied posé. `pi-appui-d` inchangée.
- `pi-prise-g/d` : cylindriques, les mains glissent sur les barres. 49 liaisons au total.

---

# Côté pied de mât : cames et tubes du tibia (étude st35, à valider)

> Ajouté le 26 décembre 2026 par Skippy. Pas encore reporté dans le siège. Le brin garde sa tension à 0,2 % près : rien ne change pour le module de roulage.

# Côté pied de mât : arc à deux gorges (st36) et gîte après lacet (demande de Steven, à l'étude)

- Tibia à deux cames, câbles croisés : tension du brin inchangée à 0,5 %. Rien à changer côté module. Maquette séparée `model/theoric/tibia-arc.sc`.
- Steven veut supprimer la gîte propre de l'aile et n'autoriser la gîte du pied entier qu'après une rotation de lacet. Le verrou serait dans la tourelle (côté pied de mât). Efforts au socle à refaire, mât couché.
- Pied avant du pilote posé devant le mât : appui possible vers 250 mm devant le fût, 60 mm à gauche. À croiser avec l'avant de la planche.
- Barre d'assise derrière le bassin, portée par le fémur : roue permise à 42 % siège au fond, donc les 28 % acceptés ne changent pas.

# Côté pied de mât : zones des calles de pied (accord de Steven, 26 décembre 2026)

> Ajouté par Skippy. Calles ouvertes façon freebord (crochet sur l'avant du pied, talon libre ; photos `model/theoric/callepied*_12-26 211433.png`).
> Repère : fût en 0, X avant, Y gauche, cheville du pilote, mm. Calcul seul (`studies/st37_zones_pieds.py`), mât droit, hanches de 842 à 488 mm. Mât couché : à vérifier.

| Calle | X | Y | Direction du pied | Résultat |
|---|---|---|---|---|
| avant gauche | -60 à +260 | +175 | -15 deg | 0 deg hors plage, 10 mm de jeu au moins |
| au près, devant le mât | +180 à +260 | +60 | -15 deg | hanches à 665 mm ou moins ; 4 deg hors plage et 6 mm de jeu au pire |
| arrière droite | -820 à -420 | -245 | -90 deg | 5 deg hors plage et 5 mm de jeu au pire |

- Trois calles sur rail percé, pas de 20 à 30 mm, réglées à l'arrêt. L'avant gauche et l'arrière droite débordent de la planche (165 mm) : sur les deux repose-pieds.
- Sortie du pied vers l'arrière ou l'extérieur, jamais vers la roue ni le mât.

## Mât couché : résultats (`studies/st37_couche.py`, `st37_couche_arriere.py`), à valider par Steven

- Angles proposés, à la place de 30 / 45 deg : lacet 20 deg vers la droite, gîte 30 deg. [Corrigé] À 45 deg le bout d'aile ne touche pas :
  mesuré à 504 mm du sol siège au fond, 194 mm roue à 65 % ; ce sont les jambes du pilote qui limitent (jusqu'à 17 deg hors plage). À 30 deg de lacet, la patte touche la roue levée quand le mât penche à droite.
- Lacet vers la gauche avec le pied gauche devant : hors des amplitudes humaines (pied arrière, 15 à 50 deg). Sur l'autre amure, il faut changer de pied, donc des calles en miroir.
- Calle arrière droite, mât couché, roue en position normale, hanches à 665 mm ou moins : X de -660 à -300. Zone commune avec le mât droit : -660 à -420.
- Roue levée à 65 % et pilote couché côté dos (gauche) : pas de position arrière correcte à 577 et 665 mm. À traiter (course de roue réduite mât couché, ou pied sorti de la calle).
- Calle au près : direction réglable de -15 à -45 deg.
- [H] bassin solidaire du siège, semelle à plat, levée de la rampe de lacet négligée, bras du pilote non vérifiés.

## Efforts par calle pour dimensionner les consoles (Skippy, 26 décembre 2026 ; enveloppe, pas une simulation)

| Effort sur une calle | Valeur | Origine |
|---|---|---|
| Appui vertical courant, siège en croisière | 150 N pour les deux pieds | brin à 0,855 fois le poids, incliné de 11,7 deg (calcul de la patte) |
| Appui vertical, pilote debout sur un pied | 932 N | 95 kg |
| Appui vertical de dimensionnement | 1 900 N | debout sur un pied x 2, choc [H] |
| Poussée latérale, dans les deux sens | 750 N | réaction à l'effort du bassin à 10 deg de lacet, rampe actuelle (550 à 730 N) |
| Traction vers le haut sur le crochet | 500 N | [H], à revoir avec la masse du module |

- Vertical et latéral à combiner. Appliquer à la cheville pour le vertical, au ras de la semelle pour le latéral. Coefficient de sécurité non inclus.
- Réponse de Gaspard : place partout ; platine nécessaire sous la calle au près (15 mm de matière au-dessus de la poche des ailes) ; console longue à droite (bande pleine de 43 mm) ; tenue à calculer.

# Côté pied de mât : verrou de gîte, appuis de hanche, calles (étude st38, à valider par Steven)

> Ajouté le 26 décembre 2026 par Skippy. `studies/st38_maquette.py` -> `model/theoric/siege-au-pres.sc` et `siege-au-pres-couchee.sc` ; 24 et 20 contrôles, 0 écart.

- Décisions de Steven : lacet 20 deg, gîte 30 deg du pied entier (plus de gîte de l'aile seule), calles en miroir, changement de pied à chaque bord.
- Verrou : deux galets sous la fourche, posés sur une couronne fixe. Bloqué jusqu'à 10 deg de lacet (3 à 5 deg de jeu au seuil), puis ouverture progressive.
- Rappel de lacet plafonné : 365 N au bassin au pire, siège au fond, au lieu de 729 N.
- Appuis de hanche : deux bras séparés portés par le bras supérieur, passage central de 374 mm. Aucune attache ; crochet de harnais type planche à voile. Sortie en reculant : 35 mm de jeu au moins (bassin et cuisses serrées, calcul).
- Cinq calles : avant (-40 ; +/-175), arrière (-540 ; +/-215) avec butée de talon, une centrale au près (cheville à +200 ; +/-60), repère du fût. Consoles : celles de Gaspard font foi.
- Pied avant à relever de 13 mm (platine à Z 560) à la prochaine livraison du fichier d'assemblage.
