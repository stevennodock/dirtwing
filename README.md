<p align="center"><img src="docs/images/logo-techno-dirt.png" width="360" alt="Logo Techno-Dirt : un pilote couché sous son aile, une roue au pied, entouré du nom en rouge"></p>

# Techno-Dirt

*Anciennement DirtWing. Le dépôt, les fichiers et la trace de licence gardent ce premier nom.*

**Véhicule monowheel tout terrain équilibré avec une aile, dont le pilote est porté par une patte repliable à lames de ressort.**

> **Projet en conception.** Tout ce qui suit est calculé ou dessiné. Aucun prototype n'a été construit ni essayé.

## ⚠ Techno-Dirt et Urban Techno-Dirt 0.13.0 : des pièces dessinées sont trop faibles

*Ajouté le 2 janvier 2027, après la publication de la version.*

> **Rien ne retient les lames dans leurs chapes : la fixation n'est pas dessinée. Ne mettez jamais les lames sous tension avec ces plans.**
>
> **Nothing holds the leaf springs in their brackets: the fastening is not drawn. Never put the leaf springs under tension with these plans.**

**Ne construisez pas cet engin.** De nouveaux calculs, faits après la publication, montrent que plusieurs pièces qui portent le pilote peuvent se tordre ou casser.

La marge est la résistance de la pièce divisée par l'effort calculé. **Sous 1, la pièce ne tient pas. Nous voulons au moins 2.**

| Pièce | Repère | Marge calculée, 12 kN dans le câble |
|---|---|---|
| Platine du pied de mât | DW-100-M03 | **0,6 à 0,8**, pilote appuyé d'un côté |
| Première entretoise de fémur | DW-600-M01 | **0,7** en tube, **1,0** pleine |
| Bras aminci du fémur | DW-600-M10 | **0,7** |
| Tourillon de galet | DW-500-S03 | **1,2**, pilote appuyé d'un côté |
| Axe de cheville plein, diamètre 25 | DW-600-S06 | **1,9** |

- **Le bras de la roue pourrait céder après un saut** (treillis en tubes de carbone, DW-200-C01). Pour une chute de 1 m, avec une aile qui porte 40 % du poids du pilote, la marge calculée est **entre 0,6 et 1,4** sur le Techno-Dirt et **entre 0,5 et 1,3** sur l'Urban. L'écart vient des connecteurs imprimés, jamais calculés. Pour de petites chutes, le calcul ne permet pas de conclure. Ce calcul suppose aussi une butée de roue qui n'existe pas dans nos plans. Sans l'aide de l'aile, l'effort serait plus grand. La tenue de côté de ce bras n'a pas été vérifiée, et une première estimation est mauvaise. **Ne sautez pas.**
- **Le chiffre de 12 kN écrit dans les carnets** (page 26, ou page 22 pour l'Urban) ne vaut pas pour toutes les pièces du câble.
- **Aucune pièce n'arrête la roue en fin de course.** Après un saut de 1 m, même avec l'aide de l'aile, l'effort dans le câble pourrait dépasser 12 kN. Ce calcul est en cours de vérification.
- **La fixation des nageoires** avait déjà une marge très faible. Cela ne change pas.

**Ce que ces calculs ne disent pas.** Rien n'a été essayé. L'usure n'est pas comptée. Cette liste n'est pas complète : une pièce absente du tableau n'est pas forcément solide.

La version 0.13.0 reste en ligne sans changement, pour garder la trace du travail. Les corrections viendront dans une nouvelle version. Une erreur dans ces calculs ? Dites-le-nous, elle sera publiée aussi.

## Films et documents

- [Le film](https://github.com/stevennodock/dirtwing/releases/download/ephen-v0.13.0/techno-dirt_film.mp4) (2 min 54, 30 Mo), ou [en qualité supérieure](https://github.com/stevennodock/dirtwing/releases/download/ephen-v0.13.0/techno-dirt_film_fullhd.mp4) (168 Mo). *Image de synthèse, mouvement imposé, non validé par essai.*
- Le film court (25 s) : [horizontal](https://github.com/stevennodock/dirtwing/releases/download/ephen-v0.13.0/techno-dirt_film_court.mp4) (26 Mo) ou [vertical, pour téléphone](https://github.com/stevennodock/dirtwing/releases/download/ephen-v0.13.0/techno-dirt_film_court_vertical.mp4) (25 Mo). *Image de synthèse, mouvement imposé, non validé par essai.*
- [Dossier scientifique](https://github.com/stevennodock/dirtwing/releases/download/ephen-v0.13.0/techno-dirt_dossier_scientifique.pdf) (PDF, 65 pages) : d'où vient l'idée, les calculs, les études et leurs limites. *Fourni en l'état, « AS IS ».*
- [Carnet de fabrication du Techno-Dirt](https://github.com/stevennodock/dirtwing/releases/download/ephen-v0.13.0/techno-dirt_carnet_fabrication.pdf) (PDF, 52 pages). ***AS IS, jamais construit ni essayé, ne pas construire pour rouler.***
- [Carnet de fabrication de l'Urban Techno-Dirt](https://github.com/stevennodock/dirtwing/releases/download/ephen-v0.13.0/urban-techno-dirt_carnet_fabrication.pdf) (PDF, 54 pages), la version de ville, avec l'aile en option. ***AS IS, jamais construit ni essayé, ne pas construire pour rouler.***
- [L'arbre des inventions de la glisse](https://stevennodock.github.io/arbre-des-inventions/) : la page web qui situe le Techno-Dirt parmi les inventions qui l'ont précédé.

Ces fichiers sont trop lourds pour le dépôt : ils accompagnent la version `ephen-v0.13.0`. Leurs empreintes SHA-256 sont dans
[`DOCUMENTS.sha256`](DOCUMENTS.sha256), pour vérifier qu'un fichier téléchargé est bien celui de cette version.

Crédits des films : musique et sons originaux, synthétisés par programme ; corps du pilote tiré des *Human Base Meshes* de Blender
(CC0) ; police Orbitron (OFL) ; photos de l'arbre des inventions, chacune sous la licence de son auteur, listées dans ses
[crédits](https://github.com/stevennodock/arbre-des-inventions/blob/main/CREDITS.md).

Les films sont sous Licence Éphénotype 0.4, sauf la musique, le logo et les photos de l'arbre des inventions. Musique : libre,
[CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/deed.fr). Logo au cheval : créé par l'auteur avec MidJourney ; l'auteur
n'y réserve aucun droit. Chaque photo, même recadrée ou floutée, reste sous la licence de son auteur.

## Le principe

Une planche roule sur une seule roue. Le pilote est assis sur une patte repliable, tient une aile, et dirige l'engin en déplaçant
son poids de côté, comme sur un surf ou un snowboard.

La patte est le cœur du projet. Elle se replie de 1603 à 534 mm et est conçue pour absorber l'atterrissage et restituer l'énergie :

1. **Les lames portent et font ressort.** Deux lames d'échasse forment le segment central. Elles sont chargées d'un axe à l'autre,
   et fléchissent.
2. **Deux câbles croisés** relient chacun une came à l'articulation opposée. Ils imposent le même angle aux deux articulations,
   sans bielle.
3. **Un guidage télescopique** tient les lames dans le plan des cames, sans porter la charge.

Les câbles croisés entre cames existent déjà sur les arcs à poulies. L'apport revendiqué est leur emploi dans une patte porteuse
repliable.

## État de la conception, décembre 2026

| Partie | État | Où regarder |
|---|---|---|
| Patte à lames et cames | Calculée ; se rejoue sans logiciel de CAO | `cad/solidcraft/studies/st25_tibia_arc.py` |
| Siège, version 12 | Dessiné, avec cames ovales à deux gorges | `studies/st64_*`, `st67_*`, `st74_*` |
| Roue de motocross, pneu 110/90-19 | Dessinée ; cotes à mesurer | `cad/solidcraft/dw01_parameters.py`, `dw02_wheel.py` |
| Bras oscillant de 600 mm en treillis carbone | Dessiné | `cad/solidcraft/dw_arm.py` |
| Liaison entre la patte, la roue et les ailes basses | Dessinée | `docs/INTERFACE_PIED_DE_MAT.md` |
| Siège, version 13, et moteur électrique qui entraîne la grande roue (option) | Dessinés ; scripts pas encore publiés ici | Dossier scientifique |
| Aile tenue par le pilote | Ébauche, 4 m² supposés | `studies/st27_kitewing.py` |
| Simulation par réseaux de graphes et agent coordinateur | Projet de février 2026, presque tout reste à écrire | `src/`, `docs/GNN_WORKFLOW.md` |

## Refaire le calcul

```bash
python -m pip install numpy==2.2.3 scipy==1.17.0
python cad/solidcraft/studies/st25_tibia_arc.py
```

Résultat attendu : `9 controles, 0 ecart(s)`, et 662,089 J pour le travail des lames comme pour celui du pilote.

L'effort que le pilote doit fournir avec la patte complète se rejoue aussi, en une minute environ :

```bash
python cad/solidcraft/studies/st100_patte_complete.py
```

Résultat attendu : 186 N.m au sommet, puis 32 à 50 N.m pour garder le mât en arrière.

Les autres scripts de `cad/solidcraft/` demandent SolidCraft. Les modèles 3D ne sont pas fournis.

## Ce qui n'est pas démontré

- Le module de flexion et la contrainte admise des lames ne sont pas mesurés.
- L'énergie réellement rendue et la durée de vie des lames ne sont pas démontrées.
- Le calcul des lames compte un frottement nul. La conception suppose moins de 10 % environ au total, non mesuré.
- La masse calculée est de 70,4 kg, moteur compris et sans l'aile, pour un objectif de départ de 20 kg.
- La fixation des nageoires a une marge calculée très faible.
- Le pilotage latéral et le rapport poids/puissance sont des effets visés.

**Ne construisez pas et n'utilisez pas cet engin en vous fiant à ces seuls calculs.**

## Lire le dépôt

- `cad/solidcraft/` : la conception actuelle, sous forme de scripts. Les études sont numérotées dans l'ordre.
- `docs/CONVERSATION_CONTEXT_*.md` : les journaux de travail, avec les décisions et les voies abandonnées.
- `docs/SYSTEM_MECHANICS.md`, `livrables/COMPOSANTS.md`, `specs/`, `artifacts/`, `config/` : **la conception de février 2026**, avec
  deux lames, des cames asymétriques et une poulie centrale. Elle est gardée comme trace du chemin, et n'est plus à jour.

« Skippy », « Gaspard » et « Auguste » sont des sessions d'IA. Les idées, relevés et décisions sont de l'auteur ; les études et les
scripts ont été écrits avec Claude (Anthropic).

## Licence

Licence Éphénotype 0.4 (`LicenseRef-Ephenotype-0.4`), à compter de la première version scellée, `ephen-v0.12.0`, et pour
chaque version scellée depuis ; la plus récente est `ephen-v0.13.0`. Voir
`NOTICE-EPHENOTYPE.md` (français) ou `NOTICE-EPHENOTYPE.en.md` (anglais).
