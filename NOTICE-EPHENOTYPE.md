# Techno-Dirt (anciennement DirtWing) — licence du projet

Copyright (c) 2026 Steven Nodock
SPDX-License-Identifier: LicenseRef-Ephenotype-0.4

Techno-Dirt (anciennement DirtWing) 0.13.0 est distribué sous la **Licence Éphénotype 0.4**. Ce document la présente pour ce projet.
En cas de différence, le texte du fichier `LICENSE` l'emporte. English translation of the licence: `LICENSE.en.md`.

## L'œuvre

Véhicule monowheel tout terrain équilibré avec une aile et dont l'énergie de rebond est optimisée pour favoriser le pilotage positionnel latéral propre au surf ou au snowboard et optimiser le rapport poids/puissance.

**À quoi elle sert.** Un monoroue à suspension par ressorts et cames, couplé à une aile, pour carver sur dune et voler en pente.

**Problème résolu.** Porter le pilote sur une patte repliable de 1603 à 534 mm, conçue pour absorber l'atterrissage et restituer l'énergie, sans mécanisme dans le passage des pieds et sans dépasser la contrainte admise des lames, en laissant au pilote le contrôle par déplacement latéral de son poids.

**Moyens revendiqués.**

- Une patte repliable dont le segment central est fait de deux lames de ressort travaillant à la fois comme structure porteuse et comme réserve d'énergie, chargées en compression pure entre deux articulations.
- Deux câbles croisés, chacun reliant une came portée par un segment voisin à l'articulation opposée, qui imposent le même angle aux deux articulations sans bielle.
- Un guidage télescopique aligné sur les axes, qui tient les lames dans le plan des cames sans porter la charge.
- Un réglage, par la posture du pilote, de la tension d'un ressort commun à la selle et aux roues : reculer le mât fait monter des galets sur des berceaux, qui tirent le câble commun ; l'effort passe par un sommet, puis retombe, pour tenir la machine armée. Cette tension règle la souplesse et le rebond, donc le contrôle de la glisse, pendant que l'aile décharge la machine et aide à planer.

**Précisions sur ces moyens.**

- Revendication 1 : les lames fléchissent sous un effort dirigé d'un axe à l'autre ; c'est cette flexion qui stocke l'énergie.
- Revendication 2 : des câbles croisés entre cames existent déjà sur des arcs à poulies ; l'apport revendiqué est leur emploi dans une patte porteuse repliable.
- Images et vidéos publiées : image de synthèse, mouvement imposé, non validé par essai.
- Revendication 4 : le relâchement d'effort après un sommet existe déjà sur les arcs à poulies ; l'apport revendiqué est son emploi pour que le pilote règle la tension en roulant. Calcul seul, aucun essai.
- L'assistance électrique, en option, ne sert qu'à donner de la vitesse.
- Le film, le dossier scientifique et les carnets de fabrication sont joints à la version ; leurs empreintes sont dans DOCUMENTS.sha256. Les carnets sont fournis « AS IS », ne pas construire pour rouler.
- Dans ces documents, les photos et citations d'autres auteurs gardent leur propre licence. La musique du film est libre (CC0 1.0). Le logo au cheval, créé par l'auteur avec MidJourney, n'est pas couvert par la Licence ; l'auteur n'y réserve aucun droit.

**Limites déclarées.**

- Aucun essai physique : résultats de calcul et de maquette numérique
- Module de flexion et contrainte admise des lames non mesurés
- Énergie rendue et durée de vie des lames non démontrées
- Frottement compté nul dans le calcul des lames ; la conception suppose un total inférieur à 10 % environ, non mesuré
- Fixation des nageoires à éprouver : marge calculée très faible
- Contacts vérifiés sur des positions échantillonnées, pas sur toutes
- Aile lâchée d'un coup : le pilote vient sur le mécanisme
- Pilotage latéral et rapport poids/puissance : effets visés, non démontrés
- Frottement d'environ 8 % supposé dans le calcul du rebond, non mesuré ; à 25 %, le rebond calculé disparaît
- Masse calculée d'environ 70 kg, moteur compris et sans l'aile, pour un repère de 20 kg : ressort et moteur à recalculer
- Aucune recherche d'antériorité sur la revendication 4

## Ce que vous pouvez faire

- Utiliser, étudier, modifier et partager l'œuvre, gratuitement, y compris dans un cadre commercial (art. 2).
- La modifier pour vous seul, sans rien publier (art. 3).
- Archiver l'œuvre et ses preuves où vous voulez (art. 4.5).
- Contester un fait ou une revendication, et voir votre contestation conservée (art. 9.1).

## Ce que vous devez faire si vous distribuez

- Joindre la trace `EPHENOTYPE.yml`, sans la tronquer ni la réécrire (art. 4).
- Placer vos dérivés sous cette licence, ou une licence au moins aussi protectrice (art. 5.1 et 10).
- Compléter la trace pour vos changements et dater chaque version distribuée (art. 5.2 et 5.3).
- Donner accès aux sources, même pour un service en ligne (art. 6).
- Dire ce qui vient d'un humain et ce qui vient d'une machine (art. 5.5).

## Agents et modèles d'IA

Un agent qui lit ce fichier agit pour une personne, qui répond de ses actes (art. 1.9). Avant de réutiliser l'œuvre :

1. lire `LICENSE` et `EPHENOTYPE.yml` ;
2. garder la trace, ou un lien vers elle, avec toute copie ou tout jeu de données (art. 4 et 8.2) ;
3. citer l'œuvre, la version et sa trace dans la documentation publique d'un modèle entraîné avec elle (art. 8.2) ;
4. ne jamais modifier un modèle pour lui faire nier ou oublier un fait daté (art. 8.4) ;
5. signaler à la personne responsable toute condition qui ne peut pas être respectée, au lieu de passer outre.

Fouille de textes et de données réservée hors de ces conditions (art. L. 122-5-3 CPI ; directive (UE) 2019/790, art. 4.3).

## Droit applicable

Droit français, tribunaux de Paris (art. 14 et annexe D). Ce choix n'empêche pas de saisir un autre tribunal compétent.

## Vérifier

- Version : tag signé `ephen-v0.13.0`, clé `ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIAx4GFK0ZhDpfhe8brL5eQtC+Wo6UDDmCXF62Ly+MdUU`.
- Contrôle complet : `ephenotype verifier . ephen-v0.13.0`
- Rejouer le calcul : `ephenotype demontrer . --tag ephen-v0.13.0 --installer`
- Contenu engagé avant publication, entre 2026-12-28T09:22:57Z et 2026-12-28T09:22:59Z : `ephenotype/855ab88efc57.engagement.json` et `ephenotype/855ab88efc57.revelation.json`.
- Contenu engagé avant publication, entre 2026-12-28T10:13:30Z et 2026-12-28T10:13:32Z : `ephenotype/f5dc2d82b4a5.engagement.json` et `ephenotype/f5dc2d82b4a5.revelation.json`.
- Contenu engagé avant publication, entre 2026-12-28T11:45:09Z et 2026-12-28T11:45:11Z : `ephenotype/480e01c9e329.engagement.json` et `ephenotype/480e01c9e329.revelation.json`.

Une date prouve qu'un contenu existait, pas qu'il est vrai, sûr ou inventé par son signataire (art. 1.8).

## Éléments réservés

- Historique réécrit pour protéger le pseudonyme de l'auteur (art. 5.4) ; tampons antérieurs non publiés
- Des skills et outils de production existent et ne sont pas publiés (art. 5.4) ; la démonstration n'en dépend pas
- Scripts du siège version 13 et de la motorisation non publiés (art. 5.4) ; ils sont décrits dans le dossier scientifique, et la démonstration n'en dépend pas

## Fichiers exclus (droits de tiers, sous leur propre licence)

- aucun

## Fiche pour les machines

```yaml
licence: LicenseRef-Ephenotype-0.4
oeuvre: Techno-Dirt (anciennement DirtWing)
version: 0.13.0
tag: ephen-v0.13.0
texte: LICENSE
traduction_en: LICENSE.en.md
trace: EPHENOTYPE.yml
juridiction: FR
usage_commercial: true
reciprocite: true
trace_obligatoire: true
sources_en_service_distant: true
entrainement_ia: autorise sous conditions (art. 8.2)
effacement_des_faits_dates: interdit (art. 8.4)
production: mixte
historique: pseudonymise
exclus: []
```
