# Étude — cônes de roue avant « en plumes »

> Résumé de départ pour une session Claude Code dédiée (ouverte dans ce répertoire).
> Rédigé le 2026-12-24 à partir des échanges 93 de `docs/CONVERSATION_CONTEXT_20261221_2110.md`.

## Le concept (Steven, 2026-12-24)

Fabrication **ultralégère** des cônes des deux ailes (roues avant du tricycle DirtWing).

- La surface du cône est faite de **tuiles imbriquées, comme les plumes d'un oiseau**. En rotation, la
  tuile au contact du sol répartit l'effort sur les plumes voisines.
- Les **rayons sont des ressorts en fibre de verre**. Ils oscillent entre le plan latéral parallèle au
  sol et le plan parallèle passant par le centre de l'axe de la roue.
- Chaque plume = une **lame de levier** + une **spatule**. Sa **racine** (la jonction lame / spatule)
  est sur le **bord externe** de la roue, c'est-à-dire au **petit diamètre** du cône.
- But : masse minimale, et amortissement des chocs à la traversée des dunes — le choc d'un caillou sur
  une lame est réparti sur l'élasticité des autres plumes, avec un lissage progressif.

Fait vérifié : les roues des rovers martiens Curiosity et Perseverance ont des rayons courbes en titane
qui travaillent en ressort, mais une bande de roulement d'un seul tenant en aluminium (pas de tuiles).

## Enveloppe à respecter (modèle actuel, `dw01_parameters.py`)

| Paramètre | Valeur | Statut |
|---|---|---|
| `wing_cone_small_d` | 268,4 mm | modèle Fusion d'origine |
| `wing_cone_large_d` | 313,28 mm | modèle Fusion d'origine |
| `wing_cone_len` | 110 mm (longueur axiale) | décision du 2026-12-24, cote = hypothèse |
| `wing_cone_large_out` | 0 : grand diamètre à l'INTÉRIEUR (côté bras), petit diamètre à l'extérieur | modèle Fusion |
| `wing_twist` | −7,27° = demi-angle du cône : la génératrice basse porte à plat sur le sol | à étudier |

Le cône tourne sur un axe porté par une platine au bout du bras d'aile (`dw05_wings.py`, corps
`dw-wing-<l|r>-cone`, `-axle`, `-plate`). La face avant du pod épouse le cône à 10 mm
(`wing_cone_clear`) : l'enveloppe extérieure ne doit pas grossir sans le dire.

## Questions ouvertes (à poser à Steven, ne pas trancher seul)

- Nombre de plumes, recouvrement entre tuiles, sens de recouvrement par rapport au sens de rotation.
- Section et longueur des rayons-ressorts, flèche admise sous charge, charge par cône.
- Où s'encastre la lame de levier côté moyeu ; ce qui tient les spatules entre elles (rien, un lien souple ?).
- Matériau des spatules.

## Règles de travail (rappel)

- Méthode du projet : skills `dirtwing-cao-solidcraft` et `methodo-binome-diy` ; CLAUDE.md à la racine.
- C'est une **étude** (temps 2) : elle chiffre et montre des options, Steven choisit ; le script
  définitif vient après. Une étude n'enregistre rien dans le modèle.
- **Ne pas toucher** aux fichiers `cad/solidcraft/model/light/` ni `model/parts/dw-swing.sc` /
  `dw-wheel.sc` : une autre session y rejoue l'assemblage léger. Travailler sur un fichier à soi,
  par exemple `DIRTWING_MODEL=parts/dw-cone.sc`.
- **Ne pas modifier** `dw01_parameters.py`, `dw04_pod.py`, `dw05_wings.py`, `dw06_mast.py`,
  `dw07_joints.py` ni `dw_common.py` pendant que l'autre session tourne : proposer les changements,
  ils seront intégrés ensuite.
- Rien n'est commité sans accord explicite de Steven.
