# COMP-006 — Grille structurelle (étrave)

## Fonction

Élément structural principal du châssis ouvert. Remplace le pod monolithique comme plateforme avant.
En forme d'étrave (prow), la grille s'étend du châssis arrière (COMP-003) jusqu'à la pointe avant du DirtWing.
Elle sert simultanément de :
- **Plateforme pied AV** (stance snowboarder)
- **Protection roue** (empêche contact pied/roue 25")
- **Déflecteur de branches** (géométrie en V cisaillant avec les bras de carré)
- **Nervure structurelle longitudinale** (rigidité du châssis ouvert)

## Rôle dans le système

```
Vue de dessus — Grille structurelle dans le châssis ouvert :

     ◄──── AVANT (étrave) ────►              ◄── ARRIÈRE ──►

                  ╱╲  ← Pointe étrave (~20° demi-angle)
                ╱    ╲
              ╱        ╲
            ╱  ÉTRAVE    ╲
          ╱   Section      ╲
        ╱    rétrécie        ╲
      ╱                        ╲
    ┃     Section élargie        ┃   ← ~200mm au-dessus zone roue
    ┃    ┌──────────────────┐    ┃
    ┃    │    Zone roue     │    ┃   ← 🛞 635mm passe en-dessous
    ┃    │    (passage)     │    ┃
    ┃    └──────────────────┘    ┃
    ┃     Corps principal         ┃   ← ~96mm (= fork_spread)
    ┃━━━━━━━━━━━━━━━━━━━━━━━━━━━━┃
    │    CHÂSSIS AR (COMP-003)    │   ← Interface boulonnée
    └────────────────────────────┘
```

## Sous-composants

### SC-006.1 — Corps principal

Section arrière de la grille, du châssis AR jusqu'à la zone de passage roue.
Largeur constante alignée sur l'écartement de la fork cantilever.

| Paramètre | Valeur | Notes |
|---|---|---|
| Largeur | **96 mm** | = `cant_fork_spread` |
| Longueur | ~400 mm | Du châssis AR à la zone roue |
| Épaisseur | **8 mm** | Aluminium perforé |
| Matériau | Aluminium 6061-T6 perforé | Treillis triangulaire pour allègement |
| Fonction | Liaison structurelle châssis AR ↔ zone roue | Rigidité longitudinale |
| Perforations | Motif triangulaire, ∅10-15mm, pas 20mm | Ratio vide/plein ~50% |

### SC-006.2 — Section élargie (zone passage roue)

La grille s'élargit au-dessus de la zone de passage de la roue 25" pour :
- Couvrir et protéger le pilote de la roue
- Fournir une surface de marche/stance élargie
- Supporter le binding pied AV

| Paramètre | Valeur | Notes |
|---|---|---|
| Largeur max | **200 mm** | Au-dessus du sommet de la roue |
| Longueur section | ~400 mm | Zone de passage roue 635mm |
| Transition | Progressive (spline) | Raccord sans angle vif avec le corps 96mm |
| Charge admissible | **> 150 kg statique** | Poids pilote + impact |
| Binding pied AV | Inserts filetés M6 | Position réglable sur la section élargie |

### SC-006.3 — Étrave (prow)

Pointe avant de la grille, en forme de proue de navire.
Dévie les branches, débris et sable en mouvement.

| Paramètre | Valeur | Notes |
|---|---|---|
| Forme | Triangle isocèle | Pointe dirigée vers l'avant |
| Demi-angle | **~20°** | Compromis pénétration / déflexion |
| Longueur étrave | ~600 mm | De la section élargie à la pointe |
| Largeur base | 200 mm | = largeur section élargie |
| Largeur pointe | ~10 mm | Arrondi de sécurité (pas tranchant) |
| Profil bords | Biseauté vers l'extérieur | Guide les branches vers les zones de cisaillement |
| Épaisseur | **6-8 mm** | Allégée par rapport au corps |
| Renfort pointe | Doublage local 10mm | Zone d'impact potentiel |

### SC-006.4 — Interface châssis arrière

Jonction boulonnée entre la grille structurelle et le châssis arrière (COMP-003).
Point de transfert de charge principal.

| Paramètre | Valeur | Notes |
|---|---|---|
| Type | Platine boulonnée | Démontable pour transport/maintenance |
| Nombre de points | **4-6 boulons M6** | Répartis sur la largeur (96mm) |
| Charge transfert | > 2000 N en flexion | Poids pilote + dynamique |
| Alignement | Centré sur le plan médian | Coplanaire avec la fork cantilever |
| Joint | Aluminium usiné, surface rectifiée | Contact plan-plan |
| Couple de serrage | 10 N·m (M6 classe 8.8) | Avec frein-filet |

### SC-006.5 — Géométrie de cisaillement

Interface entre les bords de la grille/étrave et les bras de carré (COMP-004) en position de compression maximale.
Forme un mécanisme de cisaillement en V qui coupe les branches coincées.

| Paramètre | Valeur | Notes |
|---|---|---|
| Jeu nominal | **3 mm** | Entre étrave et bras en compression max |
| Plage jeu | 2-5 mm | Tolérance acceptable |
| Forme | **V cisaillant** | Angle complémentaire à l'étrave (~20°) |
| Bord grille | Biseauté 45° sur 2mm | Lèvre coupante passive |
| Bord bras | Biseauté 45° complémentaire | → effet cisaille croisée |
| Course de cisaillement | ~200 mm | Zone active du V (de la roue à l'étrave) |
| Matière coupée | Branches, herbes, débris | Diamètre max ~15mm |

```
Vue de dessus — Géométrie cisaillement (compression max) :

         ╱╲  Étrave
       ╱    ╲
     ╱  3mm   ╲        ← Jeu nominal
   ╱  ┃      ┃  ╲      ← Bras de carré (comprimés contre la grille)
 ╱    ┃  V   ┃    ╲
╱     ┃cisail┃     ╲    ← Zone active : les bords se croisent
      ┃lant  ┃           comme des ciseaux quand les bras
      ┃      ┃           se referment
```

> **Principe** : en carving ou compression max, les bras de carré se rapprochent de la grille. Si des branches sont coincées entre les deux, la géométrie en V les cisaille progressivement. Le jeu de 3mm empêche le contact métal-métal tout en gardant l'effet cisaillant efficace.

## Dimensions récapitulatives

| Paramètre | Valeur |
|---|---|
| **Longueur totale** | **~1400 mm** |
| Largeur min (corps AR) | **96 mm** |
| Largeur max (zone roue) | **200 mm** |
| Demi-angle étrave | **~20°** |
| Épaisseur corps | **8 mm** |
| Épaisseur étrave | **6-8 mm** |
| Charge admissible | **> 150 kg statique** |
| Masse cible | **< 1.5 kg** |
| Matériau | **Aluminium 6061-T6 perforé** |

## Budget masse estimé

| Sous-ensemble | Masse estimée | Notes |
|---|---|---|
| Corps principal (96×400mm) | ~0.35 kg | Perforé 50% |
| Section élargie (200×400mm) | ~0.45 kg | Perforé 50% |
| Étrave (triangle 200→10×600mm) | ~0.30 kg | Épaisseur réduite |
| Renforts + platine interface | ~0.20 kg | Zone jonction châssis |
| **Total** | **~1.30 kg** | Cible < 1.5 kg OK |

## Contraintes Fusion 360

- **Platine d'interface** : Surface de contact usinée sur châssis AR
- **Pattern perforations** : Motif triangulaire paramétrique
- **Spline transitions** : Raccords corps → section élargie → étrave
- **Interference Analysis** : Grille vs bras de carré sur tout le débattement
- **Stress Analysis** : Charge pilote 150kg statique + facteur dynamique 2.5
- **Clearance check** : Jeu 3mm grille/bras en compression max

## Fichiers source associés

- `src/gnn_modules/structural.py` — Déformation sous charge
- `src/gnn_modules/contact.py` — Contact grille/bras cisaillement
- `config/default_params.yaml` — Section `geometry.grille`
