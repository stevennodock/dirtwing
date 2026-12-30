# Techno-Dirt

*Anciennement DirtWing. Le dépôt, les fichiers et la trace de licence gardent ce premier nom.*

**Véhicule monowheel tout terrain équilibré avec une aile, dont le pilote est porté par une patte repliable à lames de ressort.**

> **Projet en conception.** Tout ce qui suit est calculé ou dessiné. Aucun prototype n'a été construit ni essayé.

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
| Aile tenue par le pilote | Ébauche, 4 m² supposés | `studies/st27_kitewing.py` |
| Simulation par réseaux de graphes et agent coordinateur | Projet de février 2026, presque tout reste à écrire | `src/`, `docs/GNN_WORKFLOW.md` |

## Refaire le calcul

```bash
python -m pip install numpy==2.2.3 scipy==1.17.0
python cad/solidcraft/studies/st25_tibia_arc.py
```

Résultat attendu : `9 controles, 0 ecart(s)`, et 662,089 J pour le travail des lames comme pour celui du pilote.

Les autres scripts de `cad/solidcraft/` demandent SolidCraft. Les modèles 3D ne sont pas fournis.

## Ce qui n'est pas démontré

- Le module de flexion et la contrainte admise des lames ne sont pas mesurés.
- L'énergie réellement rendue et la durée de vie des lames ne sont pas démontrées.
- Le calcul des lames compte un frottement nul. La conception suppose moins de 10 % environ au total, non mesuré.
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

Licence Éphénotype 0.4 (`LicenseRef-Ephenotype-0.4`), à compter de la première version scellée, `ephen-v0.12.0`. Voir
`NOTICE-EPHENOTYPE.md` (français) ou `NOTICE-EPHENOTYPE.en.md` (anglais).
