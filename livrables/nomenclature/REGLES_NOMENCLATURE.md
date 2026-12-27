# DirtWing — Règles communes de nomenclature et de préparation à la fabrication

> Version 1 du 2026-12-27, écrite par Skippy à la demande de Steven, pour Skippy et Gaspard.
> **[D]** décision de Steven ; **[C]** proposition à valider ; **[H]** hypothèse à vérifier.

## 1. Directives de Steven **[D]**

- Une nomenclature logique est créée en même temps que la BOM ; l'aile (kitewing) est exclue de la masse.
- À chaque plan de fabrication : manque-t-il des vis, roulements, paliers ou autres composants du commerce ?
- Étude des perçages adaptée aux vis et écrous choisis.
- Composites (nageoires par exemple) : moulage précontraint à la **presse de garagiste**.
- Pièces en aluminium : **usinage CNC commandé en ligne**. Pièces plastiques : **impression 3D commandée en ligne**, plastique robuste.
- Construction étalée sur **un an minimum**, budget réparti également dans le temps, sans dépasser un **seuil** à évaluer avec les BOM.

## 2. Code d'une pièce **[C]**

`DW-EEE-TNN[-G|-D]`, par exemple `DW-810-M02-G`.

| EEE | Ensemble | Responsable |
|---|---|---|
| 100 | Planche, châssis en échelle, semelle | Gaspard |
| 200 | Bras oscillant, roue, garde-roue | Gaspard |
| 300 | Ailes et roues en plumes | Gaspard |
| 400 | Gréement : palans, balancier, tampon de nez, câble commun | Gaspard |
| 450 | Motorisation électrique, si Steven la garde (maquette st71_electric) | Gaspard |
| 500 | Pied de mât : fût, cône, tourelle | Skippy |
| 510 | Puits à galets et noix | Skippy |
| 600 | Patte : fémur, tibia, métatarse, pivots, butées, sangles | Skippy |
| 610 | Ressorts à lames | Skippy |
| 620 | Cames, poulies et câbles de la patte | Skippy |
| 700 | Selle | Skippy |
| 800 | Nageoires | Skippy |
| 810 | Cale-pieds avant et palonnier | Skippy |
| 900 | Consommables et outillage communs (moules, colle, freinfilet) | les deux |

| T | Nature | Voie de fabrication |
|---|---|---|
| M | métal usiné | CNC en ligne |
| C | composite | moulage à la presse, ou jonc du commerce débité |
| P | plastique | impression 3D en ligne |
| S | composant standard | achat |
| K | câble, corde, sangle, textile | achat et confection |
| X | consommable, outillage | achat |

- `-G` / `-D` seulement si la pièce est vraiment miroir. Une pièce identique des deux côtés garde un seul code, quantité 2.
- Un code n'est jamais réutilisé. Une pièce modifiée change d'indice sur son plan (A, B, C), pas de code.
- Les anciens repères COMP-00x restent ceux des dossiers ; ce code désigne les pièces à l'intérieur.
- **Une pièce appartient à une seule BOM.** Les pièces de l'autre dessinées comme repère sont exclues. À une interface, la visserie appartient à celui dont la pièce porte la **tête de vis**.

## 3. Fichier BOM commun

CSV en UTF-8, séparateur `;`, décimale `.`, un par responsable : `BOM_skippy.csv`, `BOM_gaspard.csv`, mêmes colonnes, produit **par script depuis le modèle** :

`code;designation;quantite;matiere;fabrication;masse_unitaire_g;masse_totale_g;origine_masse;corps_cad;etat;remarque;prix_bas_eur;prix_haut_eur;source_prix;lot`

- `origine_masse` : `modele` (volume × densité), `corrige` (pièce creuse dessinée pleine), `calcul`, `fiche` (fournisseur).
- `etat` : `ok`, `a_preciser` (matière ou dimension), `manque` (absent du modèle mais nécessaire).
- `prix` : vide tant qu'il n'y a pas de source ; **jamais un prix de mémoire**.
- Tout volume du modèle est affecté à une ligne ou exclu avec un motif : le script échoue s'il en reste un.

## 4. Densités communes (g/cm³)

| Matière | Densité | Matière | Densité |
|---|---|---|---|
| Aluminium 7075-T6 | 2.80 | Verre / époxy | 1.95 |
| Acier, inox | 7.85 | Carbone / époxy | 1.55 |
| PA12 imprimé | 1.01 | PA chargé carbone, imprimé | 1.10 |
| POM | 1.41 | PE-UHMW | 0.95 |
| Polyuréthane, caoutchouc | 1.20 | Corde Dyneema | 0.97 |
| Mousse EVA | 0.15 | Âme mousse structurelle | 0.08 |

Roulements : masse de la fiche du fabricant ; à défaut volume × 5.5 **[H]**.

## 5. Questions à se poser à chaque plan : complétude

1. **Chaque liaison mobile** : axe, roulement ou palier, entretoise, arrêt de chaque côté (circlip, vis en bout, épaulement), étanchéité au sable.
2. **Chaque assemblage fixe** : vis, écrou ou filetage, rondelle, freinage, au moins deux vis ou une vis et un pion s'il faut empêcher de tourner.
3. **Longueur de vis** = pièces serrées + rondelles + écrou + 1 à 2 filets qui dépassent, arrondie à une longueur du commerce.
4. **Accès** de la clé et de la douille, ordre de montage, démontage possible sans détruire une pièce collée.
5. **Câble** : terminaison, rayon mini de poulie, réglage de longueur, protection contre le saut de gorge.
6. **Corrosion** : carbone jamais au contact direct de l'aluminium (pli de verre ou bague) ; inox dans l'aluminium avec graisse anti-grippage.
7. **Collage** : jeu de colle (0,1 à 0,2 mm au rayon), surface préparée, évent, gabarit.
8. **Sécurité** : la rupture d'une seule vis lâche-t-elle le pilote ? Si oui, doubler ou freiner mécaniquement.

## 6. Perçages (vis métriques à pas gros)

| Vis | Avant-trou de taraudage | Passage (série moyenne) | Lamage tête cylindrique : Ø × profondeur | Bord mini, alu (2 d) | Bord mini, composite (3 d) | Entraxe mini (4 d) |
|---|---|---|---|---|---|---|
| M4 | 3.3 | 4.5 | 8 × 4.4 | 8 | 12 | 16 |
| M5 | 4.2 | 5.5 | 10 × 5.4 | 10 | 15 | 20 |
| M6 | 5.0 | 6.6 | 11 × 6.4 | 12 | 18 | 24 |
| M8 | 6.8 | 9.0 | 15 × 8.6 | 16 | 24 | 32 |
| M10 | 8.5 | 11.0 | 18 × 10.6 | 20 | 30 | 40 |

- Taraudage dans l'aluminium : au moins 2 d de filet, avec **insert hélicoïdal** si la vis se démonte. L'avant-trou d'un insert est celui de sa fiche, pas celui du tableau.
- Composite : pas de taraudage ; insert collé, ou vis traversante avec rondelle large. Percer avec un martyr de chaque côté.
- Plastique imprimé : pas de taraudage direct ; insert laiton à chaud ou écrou noyé.
- Vis qui travaille en cisaillement : passage ajusté (H7 et axe), et **pas de filet dans le plan de cisaillement**.
- Logements de roulements : H7 dans l'aluminium [H], à confirmer avec la fiche.
- Limiter les diamètres : **M4, M5, M6, M8** autant que possible, tête cylindrique six pans creux, écrous freinés, inox A4 ; classe 12.9 seulement si le calcul l'exige.

## 7. Voies de fabrication

- **Presse de garagiste** : avant de dessiner un moule, relever la force, la **largeur entre montants** et la course de la presse. Pression = force / surface projetée. Une pièce plus longue que le plateau demande des poutres de répartition ou plusieurs pressées. Prévoir dépouille, démoulant, jauge d'épaisseur, serrage maintenu pendant la prise.
- **CNC en ligne** : fichier STEP et plan PDF (tolérances, filetages, état de surface, ébavurage). Rayon intérieur au moins égal au tiers de la profondeur de poche. Regrouper les pièces d'une même épaisseur de brut.
- **3D en ligne** : STEP ou STL fin, PA12 ou PA chargé ; paroi 2 mm au moins ; pièce d'essai avant la série pour les ajustements.

## 8. Masse et budget

- Masse à annoncer : total de chaque BOM, part `ok` et part `a_preciser`, plus une marge de 10 % **[C]** pour colle, visserie oubliée et peinture. Repère existant : 20 kg pour la machine, patte et aile comprises (`docs/INTERFACE_PIED_DE_MAT.md`).
- Prix : fourchette basse / haute avec source et date. Aléas : +20 % **[C]**.
- **Seuil mensuel** = (total haut + aléas) / nombre de mois, 12 au minimum. Un lot qui le dépasse est découpé, ou l'étalement est allongé. Steven fixe le seuil après avoir vu les deux BOM chiffrées.
- Lots : d'abord une pièce d'essai par technique (jonc collé, lame moulée, connecteur imprimé), puis les ensembles qui s'essaient seuls, enfin l'assemblage. Rien n'est commandé avant un plan relu avec la liste du § 5.

## 9. Décisions de fabrication de Steven (2026-12-27, soir) **[D]**

- **Nageoires** : âme en mousse polyuréthane entre des entretoises minces en fibre de verre, peaux en tissu de verre. Au plus **450 g**, sinon on réduit la nageoire. Boulons en aluminium.
  Forme validée le 2026-12-27 : `nageoire-legere.sc` (st73), 429 g pièce sans vis, 180 mm de large, 67 cm de long, cinq vis M6 alu par côté ; une sixième vis sous le pied arrière est à l'étude avec Gaspard.
- **Presse** : modèle économique de 4 tonnes ; deux presses côte à côte pour les pièces longues (8 t en tout). Une même poutre rigide sous les deux vérins, et des cales d'épaisseur qui fixent la cote.
- **Traverses** : verre / époxy pressé, sans cuisson d'abord. Claude signale les pièces où la cuisson s'impose.
  Précision de Steven transmise par Gaspard : « on commandera du solide, mais on pressera ce qui nécessite moins de robustesse », certaines traverses ou les rayons des roues en plumes. Lecture **[C]**, à confirmer : traverse chargée = achetée, traverse peu chargée = pressée.
- **Traverses de la patte** : alu acheté ; à détailler dans la BOM plus tard (Steven).
- Mousse : elle s'écrase sous la presse à pleine force ; les cales d'épaisseur portent l'effort, pas la mousse **[C]**.
- **Calculs** : deux sessions SolidCraft au plus par personne en même temps (mémoire de la machine) **[C]**.
