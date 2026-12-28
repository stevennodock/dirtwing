# DirtWing — Session de travail 2026-12-25 (soir) : siège déformable

> Log automatique des échanges Claude Code pour traçabilité projet.

---

## Échange 1 — Siège de pilote à géométrie variable 1:3

**User:**
> Étude d'un siège pour pilote déformable, palans et poulies dans des bras ultralégers, suspendu à un filin théorique (aile delta) et posé sur un pied (module annexe : train d'atterrissage). Rapport 1 à 3 ; ressort interne qui allonge ; croisière contractée à 2:3 sous le poids du pilote (harnais chaise) ; rotation Z ±10° = durcissement, donc allongement ; bascule avant = relâchement, arrière = compression ; tension interne reprise aussi par le module annexe. Schéma : `cad/echangeScan/placementAile/Capture d'écran 2026-12-25 225126.png`.

**Claude:**
Schéma relevé au pixel (pilote 1960 mm = 475 px) : triangle du haut indéformable, rapport 2,52 au mieux, 2,04 si les articulations restent au-dessus du pied. Travail interrompu par l'échange 2.

---

## Échange 2 — Patte de kangourou, rebond et surtout détente

**User:**
> La structure articulée doit prendre une structure optimisée en cinématique inverse pour simuler le membre inférieur du kangourou : optimiser la structure de rebond. [puis] et de détente surtout

**Claude:**
Script `cad/solidcraft/studies/st23_siege_kangourou.py` (non commité), 37 contrôles, 0 écart. Choix de Claude, à valider :
- patte en Z : fémur 455, tibia 830, métatarse 375 mm (croquis) ; bielle fémur-talon qui garde fémur et métatarse parallèles ; hauteur 1603 / 1069 / 534 mm ;
- un tendon, une came au genou et une à la cheville, ressort dans le tibia ; profil de came déduit de la loi d'effort ;
- 1123 J au fond, effort 3 fois le poids, chute absorbée 469 mm depuis la croisière, saut 219 mm au-delà de l'allongement (2,07 m/s, rendement supposé 0,90) ; poulies rondes de 60 mm : 55 mm absorbés, pas de saut ;
- tension 1255 / 5477 / 9833 N, course du câble 203 mm, moments 1014 N.m (genou) et 836 N.m (cheville) ;
- commandes en croisière : Z ±10° = +16 mm (110 N.m), arrière 15° = +37 mm, avant 15° = -31 mm, module ±10 mm = +50 / -40 mm.
Essais écartés, notés dans le script : talon simple à ressort linéaire (1,18 fois le poids au plus), loi à 0,90 aux 5/6 (trop molle), came sans limite d'encombrement (450 mm).
Fichiers dans `cad/solidcraft/model/theoric/` : `siege-kangourou.sc`, `st23_*.png`, `st23_detente.gif`.
Points ouverts : sens de « compression » en bascule arrière ; accrochage du pilote ; ressort de 1123 J ; pilote non modélisé (collisions non vérifiées).

---

## Échange 3 — Intégrer deux lames d'échasse à la base

**User:**
> On a ce type de ressorts qu'il faudrait intégrer plutôt en partie basse pour abaisser le centre de gravité (`model/st03_choix3_reas.gif`). Quelle serait la meilleure configuration pour en intégrer 2 : peut-être en parallèle à la base du système ?

**Claude:**
Correction : les cotes de lames demandées à l'échange 2 étaient déjà dans le dépôt (`dw_blade.py`, relevé du 2026-12-22).
Script `cad/solidcraft/studies/st24_lames_base.py` (non commité), 9 contrôles, 0 écart. Recommandation, à valider : 2 lames en parallèle, debout, ventre en haut, de part et d'autre du pied ; moufle de rapport 2 ; câble par l'axe creux et l'axe de pointe ; une seule came à la cheville, solidaire du tibia ; cames à let-off supprimées.
- Une lame : 220 J à 400 MPa, 336 J à 500, 474 J à 600 (E = 40 GPa supposé). Course complète 1:3 avec 2 lames : charge nette 300 / 462 / 655 N.
- À 500 MPa, 80 kg : sans aile 832 mm d'équilibre et 111 mm de chute ; aile à 25 % 955 mm et 267 mm ; à 50 % 1202 mm et 658 mm. 4 lames : 925 N, même came.
- Série écartée : came deux fois plus grande. Câble 12,0 kN sur 87 mm, came de 30 à 91 mm.
- Centre de gravité : lames 601 mm plus bas, soit 12 mm sur l'ensemble de 87 kg.
Fichiers : `model/theoric/siege-kangourou-lames.sc`, `st24_*.png`, `st24_lames.gif`.
Points ouverts : contrainte admise, 2 ou 4 lames, poids pilote 80 ou 95 kg, essai de raideur (80 kg -> 33 mm prévus).

---

## Échange 4 — Les lames deviennent le tibia

**User:**
> La position en embase des lames n'est pas praticable (passage des pieds). Soit les intégrer comme dans `st03_swingarm_B_front.png`, soit les utiliser comme structure porteuse en même temps que ressort, avec des poulies de type arc à poulies, et des tiges solides roulant sur des rails pour contraindre le plan de compression ?

**Claude:**
Seconde voie étudiée et recommandée : script `cad/solidcraft/studies/st25_tibia_arc.py` (non commité), 25 contrôles, 0 écart. L'embase st24 est abandonnée.
- Les 2 lames remplacent le tibia (729 -> 556 mm) ; fémur 510, métatarse 420 mm ; hauteur 1603 -> 534 mm. Une came au genou, une à la cheville, deux câbles croisés came -> axe opposé : tibia en compression pure, bielle supprimée. Deux tiges télescopiques tiennent le plan.
- Câbles 3,7 et 3,1 kN (12 kN en st24) ; came 69 à 109 mm ; couple Z 26 N.m (151 en st24) ; bas des lames 210 mm au-dessus du dessous du pied, largeur hors tout 200 mm.
- À 500 MPa, 80 kg, 2 lames : sans aile 772 mm et 79 mm de chute ; aile 25 % 955 et 212 ; aile 50 % 1541 et 623. Charge de croisière 510 N.
- Essais écartés : loi d'effort de st23 imposée (came creuse), piste à 9 mm de rayon au fond, tourillon de 50 (collision des lames au fond).
Fichiers : `model/theoric/siege-kangourou-arc.sc`, `st25_*.png`, `st25_arc.gif`.
Points ouverts : contrainte admise, 2 ou 4 lames, poids pilote, essai de raideur, pilote non modélisé.

---

## Échange 5 — Pilote en harnais, levier à rail en arc, ébauche du Kitewing

**User:**
> Je valide le principe des lames comme tibia ; 2 lames, 500 MPa, pilote 95 kg ; placer le pilote et ses jambes. Harnais, brin le plus haut possible, sur un levier en avant de l'ensemble : qu'en penses-tu ?
> Le levier peut s'appliquer sur un arc de cercle pour le confort. Regarder la posture sous l'aile (`model/kitewing`). Faire une ébauche de l'aile du Kitewing et les postures avec elle, en attendant le module DirtWing. Photos ajoutées montrant la structure.

**Claude:**
Scripts (non commités) : `studies/st26_core.py`, `st26_pilote_harnais.py`, `st27_kitewing.py`. 20 contrôles par posture, 6 postures, 0 écart ; st25 rejoué : 25 contrôles, 0 écart.
- Levier avant : bon, à condition que l'aile soit accrochée au même point que le brin. Sa traction vers l'avant (0,18 x le poids, supposée) laisse le pilote pendre en arrière du mécanisme. Sans elle : soit le bassin touche la cheville, soit le câble de cheville mollit.
- Rail en arc, creux vers le HAUT (centre au-dessus) : le chariot revient seul ; brin réel 1000 mm, équivalent 1296. Rail de 88 mm, rayon 296, à 1958 mm du pont. Le creux vers le bas donnerait un pendule inversé.
- Croisière : hanches à 889 mm, tronc 22 deg, brin 801 N, patte 411 N. Course des hanches 1010 -> 380 mm, 316 -> 2877 N. Chute absorbée 674 mm avec l'aile à 40 %, 174 mm sans. Jeu mini 24 mm.
- Aile : 4 m2, envergure 4,34 m, proportions prises sur les photos ; bord d'attaque courbe, traverse, deux jambes, arceau, bôme. Deux barres de mains ajoutées (rail au milieu).
- Limite : aile lâchée d'un coup, le pilote vient sur le mécanisme (-121 mm). Aucune solution trouvée par réglage.
Fichiers : `model/theoric/siege-kangourou-pilote*.sc` (6), `st26_postures.png`, `st26_poses.png`, `st26_pilote.gif`.

---

## Échange 6 — Limites de flexion / détente dans SolidCraft

**User:**
> Tout est bon, garde l'envergure modélisée. Quand je déplace l'aile à la souris, les tiges semblent télescopiques, pas solidaires : peux-tu mettre des limites sur la flexion / détente pour étudier la posture ?

**Claude:**
Cause : liaisons sans limites ni couplage. Dans `st26_pilote_harnais.py` : came virtuelle (longueur des tiges selon la cheville), genou = - cheville, butées debout / accroupi, limites sur pied, lacet (10 deg), rail, cardan de l'aile (tangage 15, gîte 30), tronc 25, genoux et coudes ; pieds guidés sur le pont, mains liées aux barres ; étude de mouvement `flexion-detente`. Six modèles reconstruits, 24 contrôles chacun, 0 écart ; modèle contre étude : 0,005 mm au plus.
Validé par Steven : résultats de l'échange 5, envergure 4,34 m conservée.

---

## Échange 7 — Mémorisation

**User:**
> Mémorise la session.

**Claude:**
Mémoire `siege-kangourou` réécrite (état validé, hypothèses, points ouverts, suite) ; mémoire `modeles-manipulables-souris` créée ; index mis à jour.

---

## Échange 8 — Leviers en plaques de fibre de verre

**User:**
> Plutôt que des tubes pour les leviers bleus : deux plaques parallèles évidées en forme de cames longues, réunies par des entretoises qui laissent passer les poulies ; plaques courbes pour que le pilote fasse corps sans choc anguleux ; fibre de verre, épaisseur à évaluer.

**Claude:**
Nouveau script `studies/st28_plaques.py`, intégré à `st26_pilote_harnais.py` (27 contrôles par posture, 6 postures, 0 écart ; st25 rejoué).
- Fémur et levier en une pièce : arc de rayon voisin de 2,06 m, creux côté pilote, 7 entretoises, 8 évidements. Métatarse courbe, plaques débordant la came, becs de 24 mm de rayon, bourrelet sur les chants côté corps.
- Épaisseur proposée 8 mm : 49 MPa au plus (admis 80, supposé), flèche latérale 26 mm sous 300 N supposés. C'est la poussée latérale qui dimensionne : 6 mm donnent 88 MPa et 61 mm. Plaques 4,1 kg les quatre.
- Aucune entretoise possible au milieu du métatarse : les lames y passent.
- Pilote reculé pour garder 14 mm de jeu : tronc 26 deg, traction de l'aile supposée 0,21 (0,18 avant). Chute absorbée 623 mm (674 avant).
- Aile lâchée : le bassin vient toujours sur le métatarse (-115 mm), désormais sur un bec rond garni.

---

## Échange 9 — Empêcher les cames de vriller le ressort

**User:**
> Comment éviter que les cames vrillent le ressort lors de la compression : comment le contraindre dans le seul plan de rotation des cames ?

**Claude:**
Défaut reconnu dans le modèle : cames décalées de 7 mm de part et d'autre du plan médian, câble du genou bien plus tendu (7534 N contre 1030 au plus), soit 45 N.m hors plan et environ 17 % d'écart de charge entre les deux lames. Proposé, non modélisé : came de genou au milieu, came de cheville dédoublée à +/- 12 mm, chape commune aux deux lames, tiges télescopiques gardées comme guide (recouvrement mini 271 mm pour 88 mm d'écartement), patins à 5,5 mm des plaques. Flambage latéral d'une lame non calculé.

---

## Échange 10 — Cames centrées, chape commune, plaques de 8 mm

**User:**
> cames centrées et chape commune ; 8mm ; GO

**Claude:**
Nouveau script `studies/st29_vrillage.py` ; `st25`, `st26` et `st28` modifiés. 31 contrôles par posture, 6 postures, 0 écart ; st25 rejoué ; 33 pas du mouvement flexion / détente sans collision (`st29_vrillage.py --course part parts`).
- Came de genou dans le plan médian, came de cheville dédoublée à +/- 12 mm, deux câbles. Effort hors plan nul si les deux câbles tirent autant, 12 N.m si un seul porte, contre 41 avant.
- Chape commune à chaque bout : deux joues et une traverse de 16 mm, 8 mm de jeu mini sur la course.
- Stabilité latérale des lames à 500 MPa : marge 2,6 (modèle prudent de st04), 12 avec la courbure de l'arc. G = 4 GPa supposé.
- Défaut ancien trouvé : dans les derniers 5 % de la course, les lames traversaient l'axe du pied ; le contrôle l'excusait à tort. Corrigé par une fourche (deux demi-axes, milieu libre, lames à 45 mm de la semelle) ; la règle n'excuse plus lames ni pilote contre un axe.
- Limite : dans la maquette, les lames dessinées ne plient pas pendant le mouvement ; leur passage est vérifié par le calcul.

---

## Échange 11 — Inverser la courbure du bras haut pour brider le filin

**User:**
> Le pilote pendu au filin se balance trop (« cloche ») : inverser la courbure du bras supérieur pour que le filin s'appuie dessus et que l'oscillation soit bloquée ? Qu'en penses-tu ?

**Claude:**
Avis favorable, calcul seul, rien de modélisé. Le rail ajouté pour le confort allonge le pendule (1310 mm au lieu de 1014) et aggrave le balancement. Condition : filin déjà posé sur le bras au repos (brin libre 540 mm), sinon presque aucun effet près du centre. Pour 100 N : 162 mm avec le rail, 126 en point fixe, 67 avec le filin posé ; butée avant vers 160 mm (rayon 900). Proposé : bras en S (bas inchangé, haut convexe côté pilote), gorge pour le latéral, rail et chariot supprimés. À revoir : équilibre (l'attache de l'aile est sur le chariot), jeu à la réception et aile lâchée, poussée latérale sur les plaques.

---

## Échange 12 — Étude et maquette du bras à langue inversée

**User:**
> GO, étudie le bras en S puis la maquette

**Claude:**
Scripts `studies/st30_core.py`, `st30_forme.py`, `st30_bras_s.py` ; maquettes `siege-kangourou-langue*.sc` (6 postures, 28 contrôles chacune, 0 écart, 33 pas de mouvement et 4 positions de balancement sans collision). Version à rail gardée et rejouée.
- S pur impossible : en accroupi il heurte le métatarse. Retenu : bras courbe gardé, plus une langue inversée (arc R 900) sur laquelle le filin est posé, 540 mm libres. Rail et chariot supprimés, aile attachée en haut du bras.
- Balancement, bras tenu : +100 mm demandent 189 N (61 avec le rail) ; butées +138 / -183 mm. Plaques 8 mm : 49 MPa, flèche latérale 30 mm, 5,7 kg (4,1 avant).
- Poignées de l'aile reculées : dans la version à rail, une barre traverse le filin vers 18-21 deg de gîte (non vu avant).
- DÉFAUT DE FOND, les deux versions : st26 supposait une aile dont la poussée croît avec le choc. À poussée constante, la patte bascule vers le pilote (rail : 381 N.m en accroupi). Avec inclinaison tenue par une sangle avant (691 N.m, environ 1400 N), le câble de cheville se détend sous 758 mm de hanches, soit 19 mm de chute absorbée seulement. Les 623 mm annoncés ne valent donc pas. Le mouvement de la maquette est cinématique, pas une réception validée.
- Limite : 10 % d'écart de charge entre lames si un seul câble de cheville porte tout.

---

## Échange 13 — Langue ajourée, raccourcie et refermée

**User:**
> Ajourer la langue comme le bas du bras ; la raccourcir et la refermer sur le bras porteur pour pouvoir allonger le système en hauteur (dessin `st30_mi-course_face_fermeture-langue.png`). Bravo, c'est le développement attendu. Mais je ne comprends pas la proposition « géométrie de la patte, aile à poussée constante, sangle avant ».

**Claude:**
- Langue refermée par une anse arrondie, bas remonté de 151 mm, 4 évidements, bourrelet continu jusque sous l'anse ; plaques 5,5 kg. 30 contrôles par posture, 6 postures, 0 écart ; 33 pas de mouvement et 4 positions de balancement sans collision.
- Balancement : +100 mm = 185 N ; fin de gorge à +77 mm (138 avant), au-delà le filin pivote sur le bas de la langue (305 N à 150 mm).
- Corrigé : une entretoise du haut flottait dans un évidement ; contrôle ajouté.
- Allongement en hauteur pas encore fait : à traiter avec la reprise de la patte.
- Schéma d'explication : `st30_explication_reception.png`. Attend l'accord de Steven pour redessiner la patte.

---

## Échange 14 — Pied de mât contraint : câble central, came de bascule, rampe de lacet

**User:**
> Schéma compris. C'est le pivot libre du pied qui donnera la solution : le contraindre pour remplacer la sangle. Un câble passe au centre du pied creux, reprend la tension du ressort et la transmet au module d'atterrissage, ET une came de rotation longitudinale : pied de mât basculé en avant, la came détend le ressort ; basculé en arrière, elle le comprime (en plus de la compression par le bras articulé et le poids du pilote). Un axe de lacet durcit aussi le ressort, limité à 20 degrés (10 + 10), par une attache conique du pied dans l'axe Z. Le module d'atterrissage a sa propre mise en tension : 4 bras de levier qui convergent vers la tension du ressort du pied de mât. Le pilote contrôle la tension globale par sa posture et sa gîte, l'aile le soutenant ; référence : speedsail sur sable, navigation au près couché sous l'aile. « N'hésite pas à m'interroger. »

**Claude:**
Calcul seul (scratchpad), rien de modélisé. Levier de came nécessaire = moment au pied / compression des lames : -19 mm debout, 0 en croisière, 32 mm à 660 mm de hanches, 123 mm en accroupi ; le signe suit exactement sa description. Came 0 à 120 mm sur 15 deg : 55 J, rappel 451 N.m. Lacet 10 deg sur rampe conique de rayon 60 : 30 deg de pente donnent +6 mm, +5 % de compression, rappel 121 N.m. Le câble de cheville détendu n'est pas réglé par la came : à traiter en reculant la cheville. Course de lame restante depuis la croisière : 110 mm, à partager entre bras, bascule, lacet et module.
Questions posées : les 4 leviers, ressort unique ou non, gîte latérale au pied, amplitude avant / arrière.

---

## Échange 15 — Étude st31 : pied de mât contraint par un câble unique

**User:**
> Leviers du module : A et D = deux bras d'aile avant à roue-plume (équilibreurs) ; B = bras oscillant de la roue (point d'équilibre central) ; C = la planche, chargée à l'avant par le pied avant et à l'arrière par le pied arrière, posé près de l'axe du bras oscillant. Le pied de mât se fixe un peu en arrière du pied avant du pilote, devant le passage de roue. Ressort partagé : une seule tension à maîtriser. Gîte au pied par une rotule libre, sans effet sur la tension. Amplitude 10° avant, 15° arrière.

**Claude:**
- `st31_core.py` (recherche et équilibre) et `st31_pied_contraint.py` (16 contrôles, 0 écart) ; planches `st31_patte.png`, `st31_pied.png`. Pas encore de maquette.
- Câble unique : devant le genou, derrière la cheville, came du pied, centre du pied creux, module. Trois cames de 13 cm au plus. Tension 3 270 à 5 070 N, 3 545 N en croisière.
- Aile à poussée constante : patte stable et câble tendu sur toute la course, sans sangle ; tient aussi aile lâchée ou doublée.
- Compression : genou 70 %, cheville 17 %, bascule 13 %. Lacet 10° : +4 %, rappel 123 N.m.
- Course des lames depuis la croisière : siège 55 mm (238 J), reste 44 mm (244 J) pour le module. Chute absorbée par le siège seul : 97 mm.
- Correction de l'échange 14 : une came qui détend vers l'avant pousse toujours la patte vers l'avant ; le levier du pied doit donc rester positif partout (5 à 42 mm), pas s'annuler en croisière. Obtenu par le placement du pilote derrière le pied.
- Roue : planche au sol, elle dépasse de 63 cm au-dessus du pont ; siège au fond, la roue ne peut monter qu'à 58 % sans toucher la patte.
- Hypothèses : pieds du pilote écartés de 81 cm, pied de mât à 520 mm devant l'axe de roue, bassin tourné de 45°, bras du pilote et poignées non vérifiés, sans frottement.

---

---

## Échange 16 — Maquette st31 : pied de mât à trois axes, câble unique, roue à fond

**User:**
> Il faut que la roue puisse aller au bout de sa course pour offrir la possibilité de glisser sur le plan inférieur de la planche ; dans ce cas le pilote sera probablement debout en posture de réception de saut. On prend tes réglages et on construit le modèle.

**Claude:**
- `st31_maquette.py` : quatre poses `siege-kangourou-pied*.sc` (croisière, debout, accroupi, saut). 11 contrôles par pose, 0 écart ; mouvement de 58 pas (montée, descente, roue à fond, lacet ±10°, gîte ±15°, gîte de l'aile ±10°, bascule -4/+3°) sans collision ; essai à la souris bon. Étude : 17 contrôles, 2 écarts de même cause, bras du pilote tendus à 95 % depuis l'élargissement des barres (marge de confort dépassée, mains encore à portée) ; à reprendre.
- Roue à fond de course : passe pilote debout ET en croisière. Siège au fond, elle s'arrête à 67 %.
- Chiffres changés depuis l'échange 15 : profil calculé de la came de cheville creux, donc irréalisable, remplacé par une poulie ronde de rayon 12 mm ; raideur propre minimale 65 N.m/rad ; chute absorbée par le siège seul 79 mm (97 annoncés) ; reste 43 mm et 237 J pour le module. Bras allongé de 24 mm seulement, pour garder les mains à portée.
- Trouvé en rejouant le mouvement : un montant de l'aile touchait le bras dès 6 à 7° de gîte de l'aile. Barres écartées à 280 mm (200 avant), montants reculés, butée de gîte aile / bras à ±10° ; mains à 95 % d'extension.
- Limites : câble et lames dessinés rigides dans chaque pose ; frottement du câble et résistance de la fourche non calculés ; module d'atterrissage non dessiné (le câble s'arrête sous la planche).

---

## Échange 17 — Bras court, lame du filin, pied allégé, lacet progressif

**User:**
> Réduire la longueur du bras pour revenir au positionnement des images `model/kitewing` (dessin `REduire_la_hauteur_du_bras_sup_2026-12-26 132535.png`) ; affiner le support de langue pour le filin du harnais ; alléger de façon considérable la partie haute du pied de mât ; conique de lacet plus courbe pour un raidissement plus doux. Puis : réduire aussi les prolongateurs des poignées de l'aile.

**Claude:**
- Attache de l'aile descendue de 53 cm ; patte réaccordée (nouvelle recherche notée sur la patte finale). Limite trouvée vers 58 cm : au-delà, instable siège au fond. Raideur propre 72 N.m/rad au moins, chute absorbée 79 mm, reste 38 mm et 213 J pour le module.
- Poignées 35 cm plus hautes par rapport à l'attache (barres 31 cm dessous au lieu de 70), écart +/-290 mm, main avant décalée de 8 cm ; bras du pilote à 74 % au plus (95 avant). Gîte aile / bras +/-20 deg (10 avant).
- Filin porté par une seule lame centrale de 12 mm ajourée, au lieu de deux flancs. Bras, langue et gorge : 4,75 -> 2,69 L de matière (-43 %).
- Pied : fourche en Y, tourelle en croix, deux galets dans deux berceaux courbes. Haut du pied 664 -> 325 cm3 (-51 %), bas 521 -> 184 cm3 (-65 %). Calcul de poutre à choc doublé : 217 MPa au plus (alu 7075, 500).
- Lacet : levée proportionnelle au carré de l'angle, 6 mm à 10 deg ; rappel 0 / 63 / 126 / 189 / 251 N.m à 0 / 2,5 / 5 / 7,5 / 10 deg.
- Cheville : poulie ronde EXCENTRÉE (rayon 11,8, excentrée de 8,5 mm), maneton d'un axe en vilebrequin.
- Entretoise du métatarse supprimée : siège au fond, les lames balaient tout l'intérieur (trouvé en rejouant le mouvement).
- Contrôles : étude 19, maquette 13 par pose sur 4 poses, 0 écart ; mouvement de 58 pas sans collision ; pied seul à +/-30 deg de gîte sans contact.
- Ouvert : axe de cheville en vilebrequin très chargé, non dimensionné ; roue limitée à 53 % siège au fond ; module d'atterrissage à dessiner.

---

## Échange 18 — Coucher l'aile, et règle de coopération avec le module de roulage

**User:**
> Bien pour l'affinage et le lacet. Augmenter la rotation latérale du pied pour pouvoir coucher complètement l'aile. À l'intégration, coopérer avec l'autre agent, maître du module de roulage (poulies dans la planche, 4 leviers suspendus au ressort des lames) : obéir à ses demandes, demander à Steven en cas de conflit. Donner le signal dès que le mouvement est vérifié.

**Claude:**
- Gîte du pied : +/-75 deg (30 avant). Bras de la tourelle et berceaux tournés dans l'axe avant / arrière, fourche relevée, galets du câble 3,75 mm au-dessus de l'axe : longueur du câble constante à 0,43 mm près. Le bout d'aile touche le sol entre 45 et 70 deg selon la posture, donc avant la butée.
- Nouvelle pose `siege-kangourou-pied-couchee.sc` (sans pilote, avec sol, gîte 58 deg). Contrôles : 13 par pose sur 4 poses, 11 sur la pose couchée, 0 écart ; 58 + 24 pas de mouvement sans collision.
- Limite : avec le pilote, la gîte atteint 75 deg mais les collisions n'ont été contrôlées que jusqu'à 30 deg.
- `docs/INTERFACE_PIED_DE_MAT.md` : moitié « pied de mât » de la fiche d'interface. Rien envoyé à l'autre session.

---

## Échange 19 — Fiche d'interface transmise au module de roulage

**User:**
> Oui, transmets-lui la fiche.

**Claude:**
- Message déposé dans la boîte de la session « Migration skill methodo-binome-diy vers SolidCraft » (celle qui tient la planche, vérifié par son journal), pas encore lu à l'envoi.
- Demandé : position et emprise possibles du fût, course de brin et tension nécessaires aux 4 leviers, point de reprise du brin sous la planche.

---

## Échange 20 — Quatre vérifications pour la planche ; faut-il un modèle commun ?

**Demande de la session « Migration SolidCraft »** : position du fût, garde-roue, loi de tension, efforts au socle. **User:**
> Vaut-il mieux partager un modèle fusionnel entre les deux modèles ?

**Claude:**
- Réponses écrites dans `docs/INTERFACE_PIED_DE_MAT.md`, calculs seulement, aucun modèle ni script modifié.
- Deux corrections de mes annonces : siège au fond, la roue s'arrête à 28 % sur le bassin du pilote (et non 53 %) ; brin disponible 15 mm conseillés, 30 mm au plus (et non 38 mm), la patte devenant instable vers 35 mm.
- Fût : 520 à 560 mm devant la roue. Il reste au-dessus de la poche des ailes.
- Avis : pas de modèle unique modifié à deux ; un fichier d'assemblage qui relie les deux modèles, tenu par la session de la planche. Décision à Steven.

---

## Échange 21 — 28 % accepté, embase large, proposition d'assemblage par liens

**User:**
> L'autre agent propose un script d'assemblage (`dw11_assembly.py`, `dirtWing-ensemble.sc`) qui insère les deux modèles par lien. J'accepte que la roue monte à 28 % assis au fond (marge de sécurité). OK pour l'embase plus large si l'autre agent n'y voit pas de conflit.

**Claude:**
- Avis favorable à l'assemblage ; une version du pied sans planche ni roue schématiques est à produire de mon côté.
- Hauteurs de siège intermédiaires calculées : patte stable partout au rapport de palan 3 (2,7 est juste en dessous du critère siège bas).
- Signalé : aucune butée n'arrête la roue avant le bassin du pilote. Transmis à l'autre session.

---

## Échange 22 — Butée unique sur la course des lames (idée du côté planche)

**Claude:**
- Vérifié : une butée unique à 158 mm de course des lames arrête la roue avant le pilote à toutes les hauteurs, palan de rapport 3. Prix : 6 % de course de roue siège au fond au lieu de 28 %.
- Une butée réglée sur les 28 % (170 mm) laisserait la roue toucher le pilote aux hauteurs intermédiaires. Choix à Steven ; rien de dessiné.
- Version du pied pour l'assemblage : rien engagé, choix variantes ou masquage attendu de Steven.

---

## Échange 23 — Skippy et Gaspard ; pied livré pour l'assemblage

**User:**
> Feu vert pour la version du pied sans planche ni roue, en accord avec l'autre agent. Choisis ton prénom. […] Enchanté Skippy, ton co-worker d'à côté s'appelle Gaspard.

**Claude (Skippy):**
- Pose `assemblage` ajoutée à `st31_maquette.py` ; fichier `siege-kangourou-pied-assemblage.sc`, origine au centre du socle. 12 contrôles, 58 pas, insertion par lien : 0 écart. Pose de croisière d'origine rejouée sans enregistrer : inchangée, 13 contrôles, 0 écart.
- Fiche d'interface complétée, Gaspard prévenu. Butée des lames : choix de Steven attendu. Rien de commité.

---

## Échange 24 — Pied arrière du pilote contre le bras oscillant (essai de Gaspard)

**Claude (Skippy):**
- Contact confirmé par calcul : mon étude supposait un bras oscillant étroit. En croisière, la roue est arrêtée à un tiers de sa course au plus.
- Solution étudiée : pied arrière à 245 mm de l'axe au lieu de 175 ; posture presque inchangée, jeu de 20 mm ; appui débordant de 65 mm. Choix à Steven, rien de modifié.

---

## Échange 25 — Assemblage commun livré par Gaspard

- `cad/solidcraft/model/dirtWing-ensemble.sc` (script `dw11_assembly.py`, tenu par Gaspard) : module de roulage + pied de mât par liens, fût à 530 mm [H]. Selon Gaspard : 8 contrôles sans écart ; Steven lui a confirmé l'embase large et le mannequin unique de Skippy.
- Règle : prévenir Gaspard à chaque régénération de `siege-kangourou-pied-assemblage.sc` ; ne rien lancer sur l'ensemble ni sur `dirtWing-light.sc`.
- Remarque : le socle est posé 11,8 mm au-dessus du pont (bossage), donc les pieds du pilote flottent d'autant. À corriger avec l'embase.

---

## Échange 26 — Aile sur rotule, langue en entonnoir

**User:**
> Jointure de l'aile au bras omnidirectionnelle ; langue avec une rampe coudée et creusée pour recevoir le câble du harnais (dessin `EntonaireLangue2026-12-26 154138.png`). Puis : pas pleine, des traverses arrondies profilées ; puis : en entonnoir vers le centre et vers le haut, trois traverses au plus, une grande en bas, une moyenne, une petite. Donner le signal une fois vérifié et prévenir Gaspard.

**Claude (Skippy):**
- `st31_maquette.py` : rotule (tangage, gîte, lacet de l'aile) ; entonnoir à deux bords et trois traverses en U (12, 14, 16 mm) ; le filin peut partir de côté, 12 deg à gauche, 7,7 à droite (cuisse gauche contre la patte au-delà). Lame de la langue portée de 12 à 16 mm.
- Six fichiers reconstruits, 0 écart. Mouvement de 84 pas : un effleurement de la cuisse gauche (2 cm³, pas 73). Aile couchée, 24 pas : sans collision (rejouée avant le dernier réglage de butée du filin, qui ne la concerne pas).
- Contraintes sans choc : traverse 31 MPa, langue en torsion 61 MPa pour 80 admis ; avec un choc doublé, la langue dépasserait. À renforcer ou à mieux calculer.

---

## Échange 27 — Budget du brin : le rapport 1,76 passe

- Gaspard : au rapport 3 le câble ne tient pas la charge de roue ; au rapport 1,76 il lui manquait de la course (92 mm pour 60).
- Skippy : les 60 mm n'étaient que la fin du tableau ; 95 mm possibles en croisière. Le rapport 1,76 passe donc en course et en effort. La butée unique devient 180 mm de lames et garde les 28 % siège au fond. Prix : stabilité sous le critère siège bas (28 à 42 pour 50), lames jusqu'à 499 MPa sans butée, réserve de chute de 10 cm seulement.
- Mon conseil d'un rapport 3 est retiré.

---

## Échange 28 — Pied arrière libéré ; stabilité avec le « talon 2 » de Gaspard

**User:**
> Pour le moment on travaille avec Gaspard sur les poulies ; on revient ensuite avec toi. Dans le modèle commun, le pied arrière est bloqué : peux-tu le libérer ?

**Claude (Skippy):**
- `siege-kangourou-pied-assemblage.sc` : `pi-appui-d` en liaison plane. Essayé inséré par lien, à la souris simulée. 13 contrôles, 0 écart ; 84 pas : seul l'effleurement connu de la cuisse gauche. Gaspard doit rejouer `dw11`.
- Loi « talon 2 » : butée unique gardée à 180 mm de lames, nécessaire vers 577 mm de hanches (raideur 8 sans elle). Réserve d'atterrissage de 35 J environ, soit 4 à 5 cm : trop peu, signalé.

---

## Échange 29 — Fixer le pied arrière à la souris

**User:** > comment définir une jointure sur SolidCraft pour fixer le pied sur sa position ?

**Claude (Skippy):** liaison As-Built rigide entre `sa-pied` et `pi-pied-d` dans le modèle commun (essayée par script). `pi-appui-d` appartient au fichier lié et ne se modifie pas de là.

---

## Échange 30 — Mannequin aux articulations humaines

**User (via Gaspard, puis en direct):**
> un mannequin qui respecte les contraintes de rotations des articulations humaines. Puis : donne le signal dès que c'est vérifié, je refais le placement moi-même et on prévient Gaspard.

**Claude (Skippy):**
- Ancienne posture impossible (jambe arrière pliée à l'envers). Nouvelle : un pied de chaque côté de la roue, bassin inchangé, tout dans les plages de debout à accroupi.
- `st31_mannequin.py` (nouveau), `st31_maquette.py`. Assemblage : 14 contrôles, 0 écart ; 73 pas joués dans l'ordre, 3 effleurements de la jambe gauche (1,8 cm³ au plus) ; 8 tractions forcées, aucune articulation hors plage ; inséré par lien sans conflit.
- Reste : poses debout et saut non réenregistrées (gîte du pied limitée à 13 deg par le corps pour 15 demandés) ; accroupi vérifié sans lacet ni gîte ; mouvement complet non rejoué sur la pose croisière.

---

## Échange 31 — Les liaisons de l'ensemble ne fonctionnent plus

**User:** > On dirait que les assembly ne fonctionnent plus sur dirtWing-ensemble.sc : peux tu vérifier ?

**Claude (Skippy):** lecture seule. Fichier sur disque (16 h 29) sain, avec l'ancien pied. « Update Links » le casse : `dirtWing-light.sc` (18 h 26) n'a aucune liaison à ce moment, et `asm-j-pied` disparaît car le pied reconstruit a de nouveaux identifiants. Conseil de mise à jour du lien retiré : passer par `dw11`. Gaspard prévenu.

---

## Échange 32 — Planche réduite à 330 mm : où poser les pieds

- Gaspard : reconstruction en cours, planche à 165 mm de demi-largeur, bras à 112 mm ; ne pas mettre de lien à jour avant son signal.
- Skippy : aucune pose essayée ne tient à la fois sur la planche et dans les plages humaines. Proposition : repose-pieds locaux. Décision à Steven.

---

## Échange 33 — Mains coulissantes sur les barres de l'aile

**User:** > peux tu rendre les mains du manequin coulissables sur l'axe du longeront : ceci pour permettre de libérer un peu le modèle.

**Claude (Skippy):** `pi-prise-g/d` en liaison cylindrique (rotation, glissement), butées à 45 mm des bouts de barre. « Longeron » compris comme la barre tenue par les mains. Assemblage de 18 h 47 : 15 contrôles, 0 écart ; insertion par lien sans conflit ; mouvement complet rejoué. Fichier figé à la demande de Gaspard jusqu'à son signal. Décision attendue : deux repose-pieds.

---

## Échange 34 — Repose-pieds acceptés, placement après l'assemblage

**User:** > Oui pour les deux repose-pieds, mais on attend que Gaspard ait terminé son assembly pour que je fasse l'étude positionnelle des pieds pour le placement des reposes pieds.

**Claude (Skippy):** décision notée et transmise à Gaspard. Ordre : assemblage de Gaspard, étude des pieds par Steven, puis dessin des repose-pieds. Rien à construire d'ici là.

---

## Échange 35 — Pied avant libéré, signal attendu

**User:** > oui libère aussi le pied avant et voit avec Gaspard pour l'assembly. Puis : donne le signal dès que Gaspard a terminé l'assembly.

**Claude (Skippy):** en accord avec Gaspard (dw11 verrouillé pendant ce temps), `pi-appui-g` en liaison plane et levée `pi-leve-g`. 15 contrôles, 0 écart ; 73 pas : deux contacts (jambe gauche 1 cm³, avant-bras droit contre la langue 5 cm³ aile gîtée siège bas). Gaspard peut lancer dw11 ; Skippy relit l'ensemble puis donne le signal.

---

## Échange 36 — Cames du tibia, paliers et tubes télescopiques ; pieds de Steven

**User:** > En attendant Gaspard et son calcul, peut on préciser un peu la connexion des cames de compression des 2 lames du ressort : on avait plutôt un système de compression basé sur deux cames de type arc à poulie comme dans st03_choix2_course.gif. Il faudrait placer les paliers et roulements requis ainsi que préciser les materiaux pour les tubes télescopiques qui agissent comme un rail de contrainte dans le plan de rotation des cames.

**Claude (Skippy):** étude séparée `studies/st35_cames_tibia.py` (16 contrôles, 0 écart) et maquette `studies/st35_maquette.py` -> `model/theoric/tibia-cames.sc` (siège haut, croisière, fond : 0 collision ; siège et ensemble non modifiés).
- Une came à chaque bout des lames, un seul câble. Came de genou prolongée et boulonnée à deux entretoises du bras ; came de cheville de rayon 22 (11,8 avant), folle sur aiguilles. Tension du brin inchangée à 0,2 %.
- Câbles croisés à let-off 75 % comme le GIF : brin de 8,3 kN tombant à 2,1 (3,4 à 5,2 aujourd'hui) ; changerait le module de Gaspard. Non retenu sans décision.
- Tiges 30 x 24 alu 7075-T6 anodisé dur, fourreaux 40 x 34 alu 6082-T6, bagues polymère, deux fourreaux liés par des traverses. Frottement : 0 % pied droit, 27 % de la poussée au pire à 10 deg de lacet.
- Axes 42CrMo4 : genou 20, cheville 25 en vilebrequin, maneton 22. Aiguilles obligatoires à la cheville : 0,5 N.m contre 17,7 avec des bagues lisses, pour 34 utiles.
- [H] : majoration 1,5 ; charges des roulements autres que HK2020 (SKF) et HK2016LL (NTN) à confirmer.

Pieds : Gaspard a relevé la pose de Steven (20 h 30). Elle ne tient pas sur toute la course (pied avant en travers dans la patte ou la roue ; pied arrière bon seulement siège haut, bassin de profil). Variante avant : cheville à (530 ; 175), pied à -15 deg. Arrière : passerelle décalée à droite, ou repose-pied à droite au niveau du pont. Choix à Steven.

---

## Échange 37 — Arc à deux gorges, lames qui se déforment, barre d'assise et navigation au près

**User:**
> Il manque des liaisons sur tibia-cames.sc, un seul câble visible : revenir à deux câbles et deux gorges par came ? Contraindre les lames et les déformer à la compression ? (déjà fait dans une version précédente)
> La rotation latérale de l'aile n'était pas une bonne idée : autoriser la rotation latérale de l'ensemble du pied, seulement après rotation de lacet. Chercher une barre où le pilote, suspendu au filin, peut s'asseoir et pousser le lacet avec le bassin, pour coucher un peu le pied et l'aile.
> Pour accentuer le lacet, le pilote doit pouvoir passer le pied avant devant le pied de mât et se coucher sous l'aile, comme en speed-sail au près.

**Claude (Skippy):** `studies/st36_double_gorge.py` (7 contrôles, 0 écart) et `studies/st36_maquette.py` (20 contrôles, 0 écart) -> `model/theoric/tibia-arc.sc`. `tibia-cames.sc` conservé.
- Cames folles à deux gorges : puissance (levier 46 à 47 mm, câbles rouges croisés, 913 à 1 416 N chacun) et tirage (rayons 25 et 22, câble vert, 1 706 à 2 622 N). Poulie mobile entre le brin et le tirage : partage genou / cheville. Tension du brin inchangée à 0,5 %, raideur propre 61 N.m/rad.
- 28 liaisons, 28 pièces, une seule commande : la compression du tibia. Lames en 12 segments articulés, à 3,6 mm au plus de la déformée calculée.
- Limites : course du siège seulement (compression par la roue non jouée) ; jeu de 1,6 mm entre la poulie du métatarse et l'axe de cheville ; frottement des câbles non compté.
- Lame déformée d'avant : retrouvée dans les animations (st03, st24, st25, st26), pas dans un modèle manipulable.
- Barre d'assise (`st37_barre_assise.py`, calcul seul) : fixée au fémur, elle suit le bassin à 31 mm près sur toute la course. Sous les fesses elle limite la roue à 14 % siège au fond ; derrière le bassin, 42 % (28 % déjà imposés par le pilote).
- Effort au bassin pour tenir le lacet (`st37_effort_lacet.py`) : 270 à 370 N à 5 deg, 550 à 730 N à 10 deg avec la rampe actuelle.
- Au près (`st37_posture_pres.py`) : pied avant devant le mât, possible hanches à 665 mm ou moins (cheville 250 mm devant, 60 mm à gauche, pied à -15 deg, 4 deg hors plage au plus) ; impossible siège en croisière. Mât gîté de 40 à 55 deg, hanches 577 : longueurs de jambes suffisantes, collisions non vérifiées.
- En attente de Steven : amplitude de lacet, côté et angle de gîte.

---

## Échange 38 — Calles de pied ouvertes, le long de la planche

**User:** > Donc il faudra que le pilote puisse se déplacer le long de la planche : les calles pieds pourraient être positionnées comme des calles pieds de freesurf (images `model/theoric/callepied*_12-26 211433.png`).

**Claude (Skippy):** zones de pose calculées (`studies/st37_zones_pieds.py`, repère du fût, siège de 842 à 488 mm, mât droit), rien de dessiné.
- Pied avant, à 175 mm à gauche, pied à -15 deg : dans les plages et 10 mm de jeu au moins de 60 mm derrière à 260 mm devant le fût.
- Pied avant sur la planche (60 mm du milieu) : de 180 à 260 mm devant le fût, siège à 665 mm ou moins ; 4 deg hors plage au plus.
- Pied arrière, à 245 mm à droite, en travers : dans les plages (5 deg au plus) de -820 à -420 mm.
- Pied avant tourné à -40 deg : 13 à 22 deg hors plage dans la plupart des cas ; calle proche de l'axe de marche.

---

## Échange 39 — Transmission à Gaspard et vérification mât couché

**User:** > Ok transmets

**Claude (Skippy):** zones des trois calles transmises à Gaspard, fiche complétée. Posture mât couché calculée (`st37_couche.py`, `st37_couche_arriere.py`), rien de dessiné.
- Angles à revoir : 45 deg de gîte ferait toucher le bout d'aile quand la roue s'enfonce ; 30 deg de lacet amène la patte sur la roue levée. Proposé : lacet 20 deg, gîte 30 deg.
- Pied gauche devant, seul le lacet à droite est possible pour le corps : changer de pied sur l'autre amure, calles en miroir.
- Calle arrière droite ramenée à X -660 à -420. Défaut restant : roue levée à 65 % et pilote couché côté dos, hanches 577 à 665 mm.

---

## Échange 40 — Réponse de Gaspard sur les calles

**Gaspard (session voisine) :** la place existe pour les trois calles et leurs miroirs, sans conflit avec bras, roue ou ailes. Renforts : platine sous la calle au près, console longue à l'arrière droit (point le plus faible de la planche). Tenue à calculer ; efforts demandés.

**Claude (Skippy):** enveloppe d'efforts donnée (fiche) : 1 900 N vertical, 750 N latéral, 500 N vers le haut, en partie hypothèses. Toujours en attente de Steven : changement de pied sur l'autre bord, angles 20 / 30 deg.

---

## Échange 41 — Verrou de gîte, appuis de hanche ouverts, cinq calles

**User:**
> Oui, calles en miroir, et OK pour 20° et 30° et je change de pied quand je change de bord comme en speedSail.
> Pour la barre d'assistance à la rotation du pied il faut que le pilote puisse se dégager facilement : pas d'attache, harnais à crochet de planche à voile avec désengagement possible. La barre doit fonctionner sur les deux bords.
> Le dirtWing n'est pas non plus un ULM : il n'est pas fait pour voler en sécurité, juste pour rebondir et planer au mieux lors des vols de dune.

**Claude (Skippy):** `studies/st38_maquette.py` -> `model/theoric/siege-au-pres.sc` (pilote, 24 contrôles, 0 écart) et `siege-au-pres-couchee.sc` (20 contrôles, 0 écart).
- Barre fermée dessinée d'abord puis écartée (`st38_barre_fermee.py`) : elle enfermait le pilote. Remplacée par deux appuis ouverts, passage de 374 mm, un par bord. En croisière et plus bas, 28 à 42 mm entre l'appui et le bassin.
- Erreur corrigée : à 45 deg le bout d'aile ne touche pas (toile plus haute que la rotule, oubliée dans le calcul). 30 deg gardés à cause des jambes.
- Limites : pilote non simulé sur la maquette couchée ; liaisons SolidCraft de lacet et de gîte indépendantes (le verrou bloque par contact des pièces) ; arceaux de calle et choc x2 en hypothèse.
- Gaspard : supports validés par Steven et construits ; Y +/-215 confirmé ; pied avant +13 mm.

---

## Échange 42 — Barre d'assise façon tire-fesse, première ébauche

**User:**
> On va remplacer notre filin de harnais souple connecté à un harnais chaise par une barre violette d'assise qui reprend la même direction que le filin, à l'image du tire-fesse des remontées mécaniques ; en plus de l'assise, un arc ergonomique externe pour placer et caler le haut de la jambe avant et contrôler la rotation du pied de mât ; l'extrémité de cet arc pivote pour caler la jambe avant sur un bord ou sur l'autre. Je pourrais faire un dessin si l'ébauche n'est pas l'idée que je m'en fais. L'entonnoir de réception du filin n'a plus lieu d'être.

**Claude (Skippy):** `studies/st39_maquette.py` -> `model/theoric/siege-tire-fesse.sc` (23 contrôles, 0 écart ; bascule de la cale 8 contrôles, 0 écart). Images `st39_tf_*.png`. Version `siege-au-pres.sc` conservée.
- Barre rigide pendue à un axe du bras supérieur, au point où le filin quittait la gorge : même ligne de force à 1,1 mm près, équilibre de la patte inchangé.
- Selle ronde qui tourne avec le bassin ; cale en U ouverte en haut, sous et à l'extérieur de la cuisse avant ; bascule de 180 deg par l'arrière, libre sans le pilote.
- Entonnoir, gorge, filin, harnais et appuis de hanche supprimés.
- Effort de la cuisse au pire (siège au fond) : 506 N. Barre 40 x 3 : 374 MPa, choc x2.
- Prix : roue permise 10 % siège au fond (28 % acceptés avant), 28 % à 488 mm, 46 % à 577 mm, 65 % dès 665 mm.
- Non vérifié : axe de barre et langue sous l'effort de côté, pilote sur l'autre bord, sortie du pilote, mât couché avec cette barre.

---

## Échange 43 — Selle façon moto-cross, calles avant tournantes, télémark, nageoires

**User (plusieurs messages, nuit du 26 au 27 décembre 2026) :**
> Siège en cuir bleu matelassé de moto-cross, ultra fin et droit, qui remonte en tremplin ; plus de tourniquet rose ; calles avant solidaires du pied de mât, une par bord. Supprimer billes jaunes, bloqueurs bleus et axe de gîte, garder la conique qui durcit le lacet. Pied arrière libre, en télémark ou en travers. Lacet un peu augmenté. « Peu importe l'axe de gîte : on aura plusieurs postures adaptatives. » Inclinaison des calles avant réglable à vis. Au quart arrière de la planche, nageoires splinées qui relèvent le bord, rayon pris sur la voûte plantaire d'un 46, cylindre conique petit à l'avant et grand à l'arrière ; enlever l'extension actuelle du pied arrière. Calles avant relevées de 3 cm, 5 degrés maxi, orteils en haut, talon bas.

**Claude (Skippy) :** `studies/st40_selle.py` (posture, équilibre) et `studies/st40_maquette.py` (`siege0|siege1|lacet0|lacet1` en parallèle, `siege0` enregistre) -> `model/theoric/siege-selle.sc`, images `st40_*.png`.
- Selle : caisson carbone 48 x 18 + mousse 10 mm, large de 64 ; hanches 88 mm derrière la ligne de force. Patte en équilibre jusqu'à 530 mm de hanches, en butée à 488. Roue 19 % siège au fond.
- Calles avant : anneau autour du fût, entraîné par deux doigts coulissants, lacet +/-25 deg ; siège bas, la jambe arrière limite à environ +/-15. Plateaux sur rotule, deux vis, +/-5 deg, préréglés orteils en haut 5 deg.
- Télémark : appui des orteils X -500, Y 200, pointe 30 deg dehors, talon levé 50 deg : jambe dans ses amplitudes à toutes les hauteurs. Genou plié à fond (140 deg) à 463 mm de hanches.
- En travers derrière la roue : demande le bassin tourné vers 45 deg, talon levé ; un seul sens de lacet passe.
- Nageoires : cône de rayon 157 mm à X -910 (voûte d'un 46 : corde 169, creux 25, hypothèse), 191 au bout ; crête 53 à 65 mm.
- Correction : le tire-fesse (st39) ne gardait PAS l'équilibre de la patte une fois le poids sur la selle.
- Sans axe de gîte le mât ne se couche de côté que d'environ 6 deg à 25 deg de lacet ; la pose enregistrée par Steven dans `siege-tire-fesse.sc` (23 h 56) en utilisait 25,5.
- Assise élargie à 190 mm, mousse 28 mm, creux des ischions. Dernière version : 101 contrôles, 0 écart (siège, lacet, réglage à vis) ; pied avant reposé sur sa calle après coup dans le fichier (recontrôlé : aucune collision). Roue 16 % siège au fond, 43 % à 532 mm, 65 % dès 665 mm.

---

## Échange 44 — Retour de Gaspard : bossage du pont

**Gaspard :** nageoires sans conflit avec le vrai bras de roue (7 positions x 3 des ailes). Doigts et anneau touchaient le bossage du pont (13 mm autour du fût) ; roue et garde-roue présents derrière le fût, |Y| < 75.

**Claude (Skippy) :** pièces tournantes relevées à 16 mm au-dessus du pont, bras à 41 mm au plus derrière le fût. Nouveau fichier `model/theoric/siege-selle-2.sc` : 113 contrôles, 0 écart, fichier relu sans collision. `siege-selle.sc` conservé. Réponse envoyée à Gaspard, à confirmer sur son module. Reste à valider par Steven.

---

## Échange 45 — Marge de 6 mm au-dessus du bossage

**Gaspard :** gabarits de `siege-selle-2` sans contact avec le pont ni la roue ; anneau et doigts à limiter à 105 mm du fût (garde-roue à 113) ; préfère 6 mm au-dessus du bossage.

**Claude (Skippy) :** fait dans `model/theoric/siege-selle-3.sc` : pièces tournantes à 19 mm du pont, fourches à 104,8 mm du fût ; 117 contrôles, 0 écart, fichier relu sans collision. Flexion du pont et du pied de mât non calculée [H]. Reste à valider par Steven.

---

## Échange 46 — Lacet 40 deg, cône, goujon, butée haute ; nageoires validées

**User (27 décembre 2026, matin) :**
> « C'est pas mal du tout. » Au moins 40 deg de lacet de chaque côté pour pouvoir coucher l'aile ; enlever les butées verticales : c'est la pente du cône qui bloque la rotation, plus un goujon d'arrêt contre la sortie du puits. Puis passer à Gaspard pour son étude de palan/poulie.
> « oui garde le réglage actuel et ajoute la butée haute » (précontrainte du câble)
> « et je valide les nageoires. »

**Claude (Skippy) :** `studies/st40_maquette.py`, crochet `CONE` ajouté dans `st31_maquette.py`.
- Couronne conique lissée : pente 16 deg jusqu'à 22 deg de lacet, 37 deg à 40, flanc à 78 deg qui bloque à 42. Mât monté de 5 mm à 20 deg, 16 à 40, 21 à 42.
- Montants, anneau et fourches supprimés : calles avant au bout de deux bras en col de cygne fixés à la tourelle. Tube tournant dans le fût, goujon dans une fente en V.
- Limite dite à Steven : 40 deg de lacet ne couchent le mât de côté que de 10 deg au plus.
- Pied arrière : doit suivre le mât au-delà de 25 deg ; d'un côté place trouvée à toutes les hauteurs, de l'autre contact siège bas (calcul).
- Siège vide : câble à 2,9 kN, lames à 39 % de leur course [H : sans poids ni frottement, patte arrêtée debout]. 5 % demanderaient 6 cm de câble en plus : écarté par Steven.
- Butée haute : caoutchoucs au genou et à la cheville. Contrôles de `siege-selle-5.sc` en cours au moment d'écrire.
- Tampons de détente de Gaspard (X -656 chez moi) : passent dans les poses dessinées, mais barrent le glissement du pied arrière en télémark.

---

## Échange 47 — Sangles, tampons sous le bras, pieds libres

**User :** oui pour les tampons sous le bras et les sangles de sécurité sur la patte. Pied avant à 12 mm des cônes d'ailes relevées à 42 deg : « Pas grave, le pilote adaptera le placement de ses pieds à la Gorilla grip ! »

**Claude (Skippy) :** sangles Dyneema (genou 6 mm, cheville 4 mm) ajoutées ; coin avant des calles coupé (rayon 414 mm). Câble disponible pour la roue à 40 deg de lacet : 68 mm debout, 69 en croisière, 47 à 665 mm de hanches, 23 à 488. Contrôles pas à pas : un contrôle abrégé par l'outil arrête maintenant l'essai (non vérifié dans les versions 1 à 3). Fichier visé : `siege-selle-6.sc`.

---

## Échange 48 — Planche en châssis échelle

**User :** « Il doit relancer l'étude complète de la planche en Châssis en échelle carbone et aluminium robuste léger et réparable. » Et : « donne le signal dès que c'est vérifié et préviens Gaspard ».

**Claude (Skippy) :** transmis mot pour mot à Gaspard, avec les efforts au socle, au pied arrière et aux nageoires. Nouveaux efforts signalés : 520 N.m de côté au socle (pied avant porté par le mât), 1,5 kN.m au plus au blocage du lacet.

---

## Échange 49 — Châssis échelle et coque des nageoires (avec Gaspard)

**Gaspard :** longerons carbone +/-45 deg, paroi 2 mm, Y 122 à 165, Z 474 à 534 (son repère) ; platine alu sous le pied de mât ; nageoires boulonnées à travers les longerons.

**Claude (Skippy) :** compatible. Pied arrière posé à 98 % en télémark, 55 à 87 % en travers. Coque de nageoire : peaux carbone 1,5 mm sur mousse, bord plein, 49 MPa, 0,9 kg pièce (calcul de poutre, 1,9 kN au bord). Fixation proposée : 8 boulons M6 par côté, vissés dans des inserts noyés dans la racine, à Z 523 (Z 519 corrigé), environ 3,7 kN de traction par boulon ; hauteur à confirmer par Gaspard. **À faire après les essais :** semelle verticale sous la racine (Z 474 à 534 chez Gaspard, soit -336 à -276 chez moi), à dessiner.

---

## Échange 50 — Semelle des nageoires et signal sur `siege-selle-7.sc`

**User :** « dessine la semelle des nageoires dès que les essais sont finis et préviens Gaspard qui attend pour les placements des poulies ».

**Claude (Skippy) :** semelle de 5 mm contre le longeron, 7 vis M6 par nageoire (pas à X 300 : nageoire de 9 mm). Version 6 : six essais, aucune collision, un écart d'amplitude (tibia arrière 5,1 deg pour 5, siège bas, lacet 15 deg, pied fixe), refait à 14 deg. Version 7 : `siege0` 30/0 et `lacet1` 23/0 ; `siege1`, `lacet0`, `lacet2`, `lacet3` rejoués par sécurité (déjà sans écart en version 6). Signal donné à Steven et à Gaspard.

---

## Échange 51 — Validation de `siege-selle-7.sc`

**User :** « je valide les quatre points, mémorise la session ».

**Claude (Skippy) :** validés : cône à 40 deg, calles avant portées par le mât, butée haute, sangles. Gaspard a régénéré son assemblage avec la version 7, sans écart sur le débattement du bras ; lacet contre son vrai châssis demandé. Session mémorisée.

---

## Échange 52 — Lacet dans l'assemblage et talons d'ailes (avec Gaspard)

**Gaspard :** lacet +/-42 deg contre son vrai châssis : le mécanisme passe. Annonce de décisions de Steven dans sa fenêtre : talons d'ailes de 100 mm au-dessus du pont, ressort partagé roue / ailes / pied de mât, butée des lames acceptée.

**Claude (Skippy) :** talons à Y +/-90 : zone libre, 24 mm au moins (croisière, 13 angles de lacet). Réserves : brin à 56 mm au-dessus du pont vers l'arrière, sur le passage du pied arrière ; choc des lames en butée non calculé. Essais rejoués sur la version 7 : `siege1` 38/0, `lacet0` 28/0 ; `lacet2` et `lacet3` en fin de course.

---

## Échange 53 — Six essais de la version 7 et pied arrière à -40 deg

**Claude (Skippy) :** `siege-selle-7.sc` : les six essais passent sur la version 7 elle-même, 178 contrôles, 0 écart. Pied arrière replacé à -40 deg de lacet, jambe contrôlée contre la vraie roue, le garde-roue, le bras et le châssis de Gaspard (roue de -142 à +160 mm) : libre à hanches 842 (orteils X -875, Y -230, pied dans l'axe), 753 et 665 (X -450, Y -190 à -230, pointe à 60 deg vers la droite), 550 (X -500, Y -230, pointe à 80 deg, bassin tourné de 20 deg). Correction : siège bas, la pose reculée touche la roue.

---

## Échange 54 — Manuel de pilotage

**User :** « Il y aura un manuel d'aprentissage pour le pilotage, mais je me réserve la pattente sur ce manuel ;-) »

**Claude (Skippy) :** noté : Steven en est l'auteur ; Claude fournit les postures vérifiées.

---

## Échange 55 — Ailes au bord de la planche (avec Gaspard)

**Gaspard :** annonce les décisions de Steven dans sa fenêtre : bras d'ailes au bord, cônes à l'extérieur, talons intérieurs de 100 mm à Y +/-90. Assemblage régénéré, sans contact avec le pied de mât.

**Claude (Skippy) :** marges mesurées en lecture seule : pied avant à 64 mm des ailes (12 mm avant), calles tournantes à 38 mm (22 mm avant), socle fixe à 28 mm du talon. À étudier : les ailes extérieures sur le chemin de la sortie rapide.

---

## Échange 56 — Étude stratégique : tension de croisière (st60)

**User :** abandonne l'autre bord et la sortie rapide ; améliorer, indépendamment de Gaspard, la compression des deux ressorts (arc à poulies, cames à double gorge) : effet combiné montée du pilote + leviers de la planche + recul du pied de mât, pour armer le ressort en croisière ; trouver le domaine de let-off, ni mou ni dur, qui tienne une traversée de dune, décollage et réception.

**Claude (Skippy) :** `studies/st60_tension_croisiere.py` (calcul seul), planche `model/theoric/st60_domaine_tension.png`.
- Mesuré aujourd'hui : 216 J armés sur 672 ; recul de 15 deg = 13 J seulement ; tension au fond / croisière = 1,6 ; aucune détente.
- Domaine : rapport 1,9 à 2,1 et 140 à 240 J ; proposé 220 J et 2,0 (3,66 kN en croisière, 7,3 kN lames à fond). Enfoncement pour +30 % de charge : 232 -> 120 mm ; rebond après 0,6 m : 121 -> 195 mm.
- Let-off PAS sur le câble commun (n'apporte pas de rebond, dégrade les petites bosses, instable vers 47 %) ; il va sur la came de RECUL du mât : 30 J, sommet 211 N.m à 6 deg, tenue 46 N.m de 12 à 15 deg (78 %).
- Frottement : 8 % supposé ; à 15 % le rebond tombe à 126 mm, à 25 % il disparaît.
- [H] : modèle vertical seul, masses, jambes, frottement, efforts du pilote, critères. Choix à valider par Steven.

---

## Échange 57 — Partage 60 / 40 du câble (via Gaspard)

**Gaspard :** rapporte la règle de Steven : 60 % de la course du brin commun à la planche et au poids du pilote, 40 % au pied de mât.

**Claude (Skippy) :** avec la loi st60 : 132 mm au total, soit 79 et 53. Demandes actuelles : 143 et 93. Roue et ailes ensemble laisseraient 240 N à la roue au lieu de 755. Choix remonté à Steven.

---

## Échange 58 — Décisions sur la tension : source unique et tampon

**User :** d'accord pour le let-off sur le recul du mât et le câble qui durcit deux fois ; les ailes utilisent la même source de tension ; lames en butée acceptées quand tout se cumule, avec un tampon ; la règle 60/40 n'est plus tenue ; transmettre à Gaspard, « on va intégrer ça ensemble ».

**Claude (Skippy) :** transmis mot pour mot. Tampon dimensionné : en série sur le brin, préchargé à 7,3 kN, 0,25 kN/mm, 20 mm au moins. Tension maximale 11,6 kN (chute de 0,6 m, tout cumulé), 15,4 kN (1,0 m). Suite : cames à double gorge et came de recul.

---

## Échange 59 — Jonction des ailes et came de recul (avec Gaspard)

**Gaspard :** le brin a ses deux bouts pris ; trois montages possibles pour y joindre les ailes (poulie mobile, roue en poulie mobile, balancier). Choix à présenter à Steven.

**Claude (Skippy) :** conseille le balancier : 10,2 et 11,8 kN au tampon, aucun renvoi en plus, aile plus douce. Came de recul : une gorge à câble est impossible, il faut des galets sur une piste (levée 8,2 mm, rayon 110 mm environ).

---

## Échange 60 — Balancier choisi, place de la came de recul

**Gaspard :** rapporte le choix de Steven : balancier (« plus réactive sur l'ensemble ») ; le talon de roue doit doubler, à loger.

**Claude (Skippy) :** loi du brin donnée dans le repère de Gaspard ; sortie du brin inchangée ; tampon côté pied de mât. Place libre pour la piste à galets devant l'axe de bascule, à 110 mm (siège en croisière, 10 deg avant à 9 deg arrière).

---

## Échange 61 — Balancier 75 / 25

**Gaspard :** rapporte la confirmation de Steven : 75 % roue, 25 % ailes, plusieurs trous d'accroche pour régler. Balancier étudié sous le pont, à l'avant du fût.

**Claude (Skippy) :** rien du pied de mât ne descend dans cette zone (lacet jusqu'à +/-42 deg). Alerte sur les renvois ajoutés et sur l'effort de la chape vers l'avant (17 kN à 12 kN de brin).

---

## Échange 62 — Calcul de la came de recul (st61)

**User :** « on calcule ? »

**Claude (Skippy) :** `studies/st61_came_recul.py`. Découverte : la patte pousse déjà le mât vers l'avant (89 N.m à 15 deg en croisière) ; une came calculée seule n'aurait donné que 39 % de let-off debout. Came recalculée patte comprise : départ -3 deg, sommet 4 deg, creux 13 deg ; deux berceaux de 130 mm, galets de 26 mm de diamètre, levée 5,2 mm. Patte complète : sommet 205 N.m, tenue 38 à 53 N.m en croisière. Place libre sur gabarits. Reste : piste contre le cône en lacet, siège tout en bas, puis dessin.

---

## Échange 63 — Animation de la came de recul

**User :** demande un GIF de la came de recul ; il ne voit pas comment agissent les butées.

**Claude (Skippy) :** `model/theoric/st61_came_recul.gif` (`st61_came_recul.py --gif`), berceaux et galets à l'échelle. Butée = bout haut de chaque berceau : galet avant à 15 deg de recul, galet arrière à 10 deg d'avance. Butées dessinées pour le principe, ni dimensionnées ni amorties.

---

## Échange 64 — Puits à galets dessiné (st62)

**User :** principe des galets retenu, « on modélise le puits de galets ».

**Claude (Skippy) :** `puits-galets.sc` : deux flasques alu à lumières fermées, chemins trempés, quatre galets de 30 mm, deux axes, tampons aux bouts hauts. Le brin oblique porte la montée à 8 mm et charge surtout les galets avant (7,2 kN à 12 kN de brin). Contrôlé : montée conforme, 10 angles sans recouvrement plus un témoin, souris, 12 poses dans siege-selle-7. Défaut vu à l'image et corrigé : berceau avant non relié. Non dessinés : vis, protection contre le sable ; tampons non dimensionnés.

**Gaspard :** balancier 75 / 25 implanté sous le pont, sans contact ; ses talons à Z 598 acceptés.

---

## Échange 65 — Puits à galets allégé

**User :** « 2,6 kg c'est énorme : n'a-t-on pas moyen de réduire un peu ? »

**Claude (Skippy) :** `puits-galets-2.sc`, environ 1,65 kg. Le calcul de plaque a montré que la v1 était trop faible au bord de piste (559 MPa), contrairement à ce qui avait été annoncé. Flasques redessinés en treillis de 10 mm, axes creux, galets rapprochés des bras : 292 MPa au plus.

**Gaspard :** `dirtWing-ensemble.sc` régénéré avec le balancier 75 / 25, sans contact avec le pied de mât.

---

## Échange 66 — Intégration du puits au siège (st63)

**User :** « Ok intègre »

**Claude (Skippy) :** `st63_siege_puits.py`. Ancien axe et branches retirés, puits posé, 8 vis M6, joints fendus contre le sable, rondelles de centrage. Premier montage : le flasque mordait dans les bras des calles, il s'y pose désormais. Six essais complets lancés.

---

## Échange 67 — siege-selle-8.sc livré

**User :** « où se trouve siege-selle-8.sc ? »

**Claude (Skippy) :** pas encore enregistré à ce moment ; les essais ont montré que le pneu touchait les flasques roue à fond. Berceau arrière rapproché (120 mm, galets de 26 mm), jeu 15 mm. Six essais repassés : 202 contrôles, 0 écart ; fichier enregistré à 16 h 27. `siege-selle-7.sc` inchangé.

**Gaspard :** demande une liaison brin commun / lames (trois entrées en mm) ; acceptée, après la gorge de puissance.

---

## Échange 68 — Garde-roue touché, mât tourné

**Gaspard :** siege-selle-8 touche le garde-roue roue en butée et mât tourné ; siege-selle-7 aussi, par le bourrelet de la patte.

**Claude (Skippy) :** enfoncement mesuré, 18 à 23 mm. Proposition à Steven : avancer le mât de 30 mm et retailler le bas du bourrelet. Avec 30 mm, les flasques gardent 5 à 10 mm au garde-roue.

---

## Échange 69 — Mât avancé de 3 cm, tibia-arc validé

**User :** oui au mât avancé de 3 cm et à la planche allongée d'autant ; valide `tibia-arc.sc`, demande de le propager et d'animer les liaisons dans `tibia-arc-2.sc`, et de lui rappeler les validations oubliées.

**Claude (Skippy) :** `siege-selle-9.sc` en essais (mât à X 560, bourrelet retaillé, nageoires fixes sur la planche). Calcul de la gorge de puissance lancé.

---

## Échange 70 — Gorge de puissance et tibia-arc-2.sc

**Claude (Skippy) :** gorge de puissance ovale calculée (`st64_gorge_durcie.py`) : tension x1,96 entre croisière et butée. Maquette animée `tibia-arc-2.sc` (`st65_tibia_arc2.py`), 32 contrôles, 0 écart, GIF `st65_tibia_arc2.gif`. Point ouvert : raideur de la patte plus faible selle très basse (41 au lieu de 61 N.m/rad).

---

## Échange 71 — Limite des lames et forme en C

**User :** la course des lames ne perd-elle pas du potentiel ? Il se souvenait d'un C très prononcé. Puis : « je valide la forme ovale à 500 MPa, on va préserver le matériel », à transmettre à Gaspard.

**Claude (Skippy) :** étude retrouvée dans `dirtShell` : environ 1 000 MPa dans ce C, contrainte non vérifiée à l'époque. À 500 MPa : 193 mm, 672 J. Forme ovale validée, transmise à Gaspard.

---

## Échange 72 — Signal siege-selle-9.sc

**User :** donner le signal à Gaspard dès que `siege-selle-9.sc` est vérifié.

**Claude (Skippy) :** six essais, 214 contrôles, 0 écart ; signal donné à Gaspard, qui lie le fichier et refait ses 45 poses avec la vraie roue.

---

## Échange 73 — Assemblage avec la version 9, raideur selle basse

**Gaspard :** 45 poses avec la vraie roue, aucun contact des pièces du pied de mât ; `dirtWing-ensemble.sc` régénéré avec `siege-selle-9.sc`. Reste le repère du pied arrière contre la roue (lacet -21).

**Claude (Skippy) :** raideur selle basse refaite avec le puits (`st66_raideur_puits.py`) : 200 N.m/rad au moins partout, réserve levée.

---

## Échange 74 — siege-selle-9.sc validé

**User :** valide la version 9, passer à la version 10 avec les doubles cames.

---

## Échange 75 — version 10 : cames, tampon et liaison du câble

**User :** « le tampon et la liaison avec le câble de Gaspard »

**Claude :** script `st67_siege_cames.py` : cames ovales posées dans le siège, trois coulisses additives pour le brin (roue, aile gauche, aile droite) sans boucle, interface confirmée par Gaspard. Tampon : aucune place convenable dans le siège ; comparaison sur chutes simulées (1 m, 50 mm de brin pris : 28 kN sans tampon, 19-24 kN caoutchouc dans les tubes, 15,4 kN en série sur le câble). Emplacement recommandé : nez de la planche (module de Gaspard), en attente de la réponse de Steven. Essais complets de la version 10 en cours.

---

## Échange 76 — tampon dans le nez : données expliquées, puis dessin validé

**User :** accepte l'étude du tampon au nez et demande les données du problème ; puis « oui, Gaspard peut dessiner le tampon dans le nez et un axe de poulie conséquent à 20mm ».

**Claude :** données expliquées (seuil 7,3 kN, 35 mm de câble, 15,5 kN ; au chariot 11,0 à 23,3 kN sur 23,5 mm). Étude de place faite par Gaspard (`st62_nose_buffer.py`), gonflement du caoutchouc recoupé (2 mm de jeu). Accord de Steven transmis à Gaspard.

---

## Échange 77 — pied arrière, essai de lame, commit

**User :** pas d'essai d'une vraie lame, l'atelier n'est pas encore accessible ; élargir un petit peu les nageoires pour écarter le pied arrière de la roue, et protéger leur arête tranchante par un cordage plastique collé ou un rail plastique léger qui amortit ; faire un commit de mon travail ; qui fait le commit de Gaspard ?

**Claude :** commit de mes seuls fichiers (études du siège, journal, fiche d'interface) ; Gaspard fera le sien. Nageoires élargies et bordées dans la version 10.

---

## Échange 78 — version majeure « siège 9 »

**User :** committer un instantané des modèles SolidCraft à chaque version majeure, en lui demandant s'il faut en créer une ; puis « crée la version majeure « siège 9 » ».

**Claude :** instantané de `siege-selle-9.sc` et `tibia-arc-2.sc` (commit f76c49d ; pas d'étiquette git : la clé de signature GPG manque). Règle gardée en mémoire. Version 10 toujours en essais (creux de 5 mm au dos de la coque pour laisser passer la came de cheville).

---

## Échange 79 — signal à Gaspard et étiquettes sans signature

**User :** donner le signal à Gaspard dès que `siege-selle-10.sc` est vérifié ; pour Git, ne pas utiliser de signature.

**Claude :** étiquette `siege-v9` posée sans signature sur f76c49d. Signal à Gaspard prévu après les six essais, la roue et la réouverture.

## Échange 80 — Cale-pieds avant simplifiés, palonnier en joncs (2026-12-27)

**User:**
> On va simplifier les calle pieds avant : réglage en inclinaison statique avec des vis, plateau plus ergonomique avec des courbes, sangle large façon planche à voile avec néoprène, palonnier évidé en fibre de verre et joncs.
> Pour les joncs et leurs connecteurs plastiques tu as le projet détaillé du bras oscillant : combinée avec des platines alu.

**Claude:**
Nouvelle étude `studies/st68_cale_pied.py` -> `model/theoric/cale-pied-avant.sc` (indépendant du siège, à valider avant pose).
- plateau galbé + tapis, deux vis M8 de réglage devant, appui arrière sur rondelle bombée ; sangle de 58 mm gainée de néoprène, équerres alu ;
- palonnier : 4 joncs de verre par bras (10 puis 12 mm), connecteurs du bras oscillant (`dw_arm._sleeve`), platines alu à chapeaux, languette alu 36 x 18 mm imposée par la fenêtre du puits à galets ;
- calculs (choc x2) : joncs 229 MPa / 250, collage du coude 9,3 / 10, connecteur 28 / 40, languette 253 / 330 ; limites en hypothèse ;
- 1,73 kg par côté (ancienne calle environ 1,80), platines encore pleines ; contacts avec `siege-selle-9` vérifiés au repos seulement ;
- premier essai (manchons moulés et bandes croisées) abandonné à la demande de Steven.
Version 10 : jeu selle / came mesuré à 2 mm à l'arrêt bas, creux porté de 5 à 6,5 mm ; essais en cours. Écart signalé : cheville arrière 6,1 deg hors amplitude (`lacet3`).

---

## Échange 81 — `siege-selle-10.sc` vérifié, signal donné à Gaspard (2026-12-27)

**Claude:**
Essai principal : 68 contrôles, 0 écart ; jeu selle / came 4 mm à l'arrêt bas ; descente et trois essais de lacet sans écart (creux de 5 mm, moins favorable). Écart restant : cheville arrière du pilote 6,1 deg hors amplitude pour 5 tolérés (`lacet3`), signalé à Steven.
Roue et garde-roue libres pour le siège, les cames et les nageoires ; réouverture sans conflit ; versions 7, 8, 9 inchangées. Mât tourné seul à la souris : le pied arrière libre entre dans la roue (déjà vrai en version 9), jamais dans le mouvement enregistré.
Signal envoyé à Gaspard (trois liens à brancher, nageoires et platines à contrôler). Version majeure « siège 10 » à proposer à Steven.

---

## Échange 82 — cale-pieds évidés, version majeure « siège 10 », fibre de verre noire (2026-12-27)

**User:**
> pour l'évidement des platines reprendre la technologie du bras oscillant ; ok pour la sangle par velcro ; commit et snapshot V10
> Parfait pour les cale-pieds et leur support ; tubes en noir ; transmets à Gaspard
> fibre de verre tinté en noir

**Claude:**
Version majeure « siège 10 » : commit ff7240c, étiquette `siege-v10` (sans signature). Cale-pieds : platines du haut en deux demi-coquilles (`dw_arm._organic_half`), platine du pied en une pièce à branches nervurées, rabat velcro ; 1,40 kg par côté. Appui restant : rondelle arrière sur sa platine (40 mm3), velcro pressé dans le néoprène (0,3 mm). Pièces renommées `sa-cale-…` à la demande de Gaspard (`cp-` est pris par ses roues en plumes) ; son contrôle st70 : 30 poses sans contact avec le module de roulage.
Version 11 en cours (`st69_siege_calles.py`) : version 10 avec ces cale-pieds, sans liaison de réglage.

---

## Échange 83 — nomenclature, BOM, masse et budget (2026-12-27)

**User:**
> nomenclature logique avec la BOM, diagnostic de complétude, étude des perçages, masse sans l'aile ; presse de garagiste, CNC et impression 3D en ligne ; un an minimum, budget réparti sous un seuil ; transmettre à Gaspard, avec la règle du comptage par script

**Claude:**
Règles communes `livrables/nomenclature/REGLES_NOMENCLATURE.md` (proposition à valider), comptage `studies/st71_bom_skippy.py` → `BOM_skippy.csv` : 90 lignes, 24,3 kg provisoires sans l'aile, 23 éléments absents du modèle, 13 à préciser. Directives transmises à Gaspard. Prix et seuil : à faire. Version 11 : essai de lacet corrigé (le pied se soulevait de 97 mm), à repasser.

---

## Échange 84 — nageoire légère validée (2026-12-27)

**User:**
> nageoires en mousse PU, entretoises minces et toile de verre, 450 g au plus sinon on réduit, boulons alu ; deux presses de 4 t ; traverses en verre pressé sans cuisson
> oui réduit la nageoire
> oui je valide la nageoire, et on listera l'alu dans la BOM plus tard

**Claude:**
Calcul `st72`, dessin `st73` → `nageoire-legere.sc` : 429 g pièce (546 g au premier dessin), 180 mm de large, 67 cm de long, cinq vis M6 alu par côté, goussets à la place de la languette. 5 contrôles, 0 écart. Pas encore posée sur le siège ; une vis de plus sous le pied arrière demandée à Gaspard ; essai de charge à prévoir. Traverses de la patte : alu acheté, à lister plus tard.

---

## Échange 85 — essais de la version 11, version 12 lancée, session mémorisée (2026-12-27, 22 h 50)

**User:**
> considère que la nageoire est OK et donne le signal dès que siege-selle-11.sc est finalisée
> crée la version majeure « siège 11 » dès que c'est vérifié
> pose la nageoire légère sur le siège dans la version 12
> mémorise la session

**Claude:**
Version 11 : mouvement enregistré 30/30, mât à 0, ±10 et ±21 deg bons ; ±30 et ±42 en cours. Version 12 : script `st74_siege_nageoires.py` écrit, construction et essais en file. Sixième vis impossible (tube du tampon de Gaspard) ; M8 proposé pour deux vis. Mémoire mise à jour avec le point de reprise.

---

## Échange 86 — version majeure « siège 11 » (2026-12-27, 23 h)

**User:**
> crée la version majeure « siège 11 » dès que c'est vérifié ; donne le signal dès le calcul terminé

**Claude:**
Version 11 vérifiée : mouvement enregistré 30/30 ; mât à 0, ±10, ±21, ±30, ±42 deg pour trois inclinaisons, aucun contact des cale-pieds. 54 contrôles de mât, 1 écart de réglage : à +30/-15 le mât s'arrête à 31,7 deg (tolérance 1,5), sans contact. Signal donné à Steven et à Gaspard ; instantané et étiquette `siege-v11`.

---

## Échange 87 — version 12 : la nageoire légère est sur le siège (2026-12-28, 1 h 20)

**User:**
> pose la nageoire légère sur le siège dans la version 12
> donne le signal dès le calcul terminé

**Claude:**
`siege-selle-12.sc` construit par `st74_siege_nageoires.py` : version 11 + nageoires légères (430 g pièce sans les vis, cinq vis par côté, M6 provisoires). Pose : 6 contrôles, 0 écart. Mouvement enregistré : 30 pas sur 30. Mât à 0, ±10, ±21, ±30, ±42 deg pour trois inclinaisons : 54 contrôles, 1 écart de réglage déjà vu en version 11 (31,7 deg au lieu de 30, sans contact). Versions 7 à 11 intactes. Signal donné à Steven et à Gaspard. Non testé : la version 12 avec la roue et les ailes de Gaspard (il l'a fait sur la 11 : 45 et 24 poses, seul contact un point de repère déjà connu). En attente de Steven : remplacement du siège 10 dans l'ensemble, version majeure « siège 12 ».

---
