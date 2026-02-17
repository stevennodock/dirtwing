# Mécanique du système DirtWing

## Vue d'ensemble

```
                        🪁 Kitewing
                           |
                     [Spreader Bar]
                           |
                      🪂 Harnais ←── Pilote 80kg
                           |
        ┌──────────────────┼──────────────────┐
        │              [Deck Board]            │
        │                  │                   │
   [Pivot Sup G]      [Poulie 🔄]       [Pivot Sup D]
        │              /       \              │
   [Bras G 🦾]    [Câble]   [Câble]     [Bras D 🦾]
        │           /             \           │
   [Came G ⚙]←────┘               └────→[Came D ⚙]
        │                                     │
   [Lame G 🌿]                         [Lame D 🌿]
        │                                     │
   [Pivot Inf G]                       [Pivot Inf D]
        └──────────[Axe Monowheel]────────────┘
                        🛞
                   ═══════════════
                     Dune / Sol
```

## 1. Système de cames compound

### Principe

Emprunté à l'arc compound (arc à poulies de chasse/tir). Une came excentrique transforme la relation force-débattement d'un ressort linéaire en une courbe non-linéaire avec :

- **Draw** : Phase de mise en tension (compression initiale)
- **Peak** : Force maximale transitoire
- **Let-off** : Chute de force → maintien sans effort (65-80% de réduction)
- **Valley** : Zone de repos à effort minimal
- **Restitution** : Libération rapide de l'énergie stockée

### Courbe force-débattement cible

```
Force (N)
  1200 │        ╱╲ Peak
       │       ╱  ╲
  1000 │      ╱    ╲
       │     ╱      ╲
   800 │    ╱        ╲
       │   ╱    Draw  ╲  Let-off
   600 │  ╱            ╲
       │ ╱              ╲
   400 │╱                ╲
       │                  ╲__________ Valley (250N)
   250 │                  :          :
       │                  :          :
     0 └──────────────────:──────────:────→ Débattement (mm)
       0        60       100   140  180
                    Zone de let-off
```

### Paramètres

| Paramètre | Valeur | Description |
|-----------|--------|-------------|
| let_off_ratio | 65-80% | Force valley / force peak |
| peak_force | ~1200N | Force max en compression (réception) |
| valley_force | ~250N | Force de maintien au repos |
| draw_length | 120-180mm | Course totale |
| cam_profile | excentrique asymétrique | Profil non-circulaire |

### Modélisation

La came est modélisée comme un profil polaire r(θ) où θ est l'angle de rotation de la came. Le rayon effectif détermine le rapport de transmission variable :

```
F_pilote(x) = F_lame(x) × (r_effectif(θ(x)) / r_câble)
```

Le profil r(θ) est la variable d'optimisation principale du GNN `gnn_cam_profile`.

## 2. Double lame fibre de verre

### Configuration

Deux lames identiques disposées symétriquement par rapport à l'axe longitudinal de la board :
- **Lame toeside** (frontside) : côté orteils
- **Lame heelside** (backside) : côté talons

### Matériau

Composite fibre de verre E ou S, layup stratifié. Comportement non-linéaire en flexion grande amplitude (hardening spring). Référence : lames d'échasses urbaines (PowerBocks/Air-Trekkers).

### Épaisseur variable

Le profil d'épaisseur le long de la lame module la raideur locale :
- **Encastrement** (fixation) : épaisseur max → rigidité max
- **Zone médiane** : épaisseur progressive → flexion contrôlée
- **Extrémité libre** : épaisseur min → souplesse pour grands débattements

```
Épaisseur (mm)
  14 │█████
     │█████████
  11 │█████████████
     │█████████████████
   8 │█████████████████████
     └────────────────────────→ Position le long de la lame
     Encastrement          Extrémité libre
```

### Couplage par poulie

Les deux lames sont mécaniquement couplées par un câble Dyneema passant sur la poulie centrale. Ce couplage crée un **différentiel mécanique** :

- **Ligne droite** : compression 50/50 → poids réparti également
- **Carve toeside** : transfert heelside → toeside → compression max carre d'attaque
- **Carve heelside** : transfert toeside → heelside → compression max carre backside

### Effet anti-verrouillage

En carving frontside :
1. Carre toeside sous compression maximale → **grip ferme** sur la dune
2. Carre heelside en détente progressive → **force étalée (flat)**
3. Surface de contact backside maximisée → pas de verrouillage
4. Trajectoire fluide sans accrochage ni dérapage

C'est un **ABS mécanique passif** pour le carving sur sable/neige.

## 3. Poulie centrale

### Rôle

Différentiel mécanique couplant les deux lames. Conservation de l'énergie totale avec redistribution dynamique.

### Spécifications

| Paramètre | Valeur |
|-----------|--------|
| Diamètre | 60-80mm |
| Câble | Dyneema/Spectra (haute résistance, faible élongation) |
| Ratio transfert | 1:1 (ajustable) |
| Friction | < 0.02 |

## 4. Bras cantilever

### Structure

Deux bras articulés symétriques reliant le monowheel central au deck et aux lames :

```
[Deck] ── Pivot Sup ── [Bras] ── Pivot Inf ── [Axe Roue]
                          │
                    [Attache Lame]
```

### Matériau

Aluminium 7075-T6 ou Titane Grade 5. Objectif : minimiser la masse non-suspendue.

## 5. Couplage harnais-pilote

### Mécanique

Le harnais (type kitesurf, seat harness) permet d'utiliser le poids du pilote comme force active :

- **Repos** : 80kg × 9.81 = 785N stockés au valley des cames (sans effort)
- **Réception** : poids + inertie → compression au-delà du valley
- **Décollage** : extension + restitution cames → effet catapulte

### Connexion kitewing

La kitewing est connectée via un spreader bar sur le harnais. Elle agit comme un "troisième ressort" aérodynamique modulant la charge sur le système.

## 6. Scénarios mécaniques

### Réception de vol de pente

```
Phase vol → Approche (cabré) → Impact → Compression → Let-off → Valley → Rebond → Stabilisation
```

GNN chain : `gnn_aero → gnn_contact → gnn_cam_profile → gnn_structural → gnn_kinematics`

### Carving frontside sur dune

```
Engagement carre → Transfert poulie → Compression max toeside → Détente flat heelside → Trajectoire fluide
```

GNN chain : `gnn_kinematics → gnn_cam_profile → gnn_structural → gnn_contact`

### Décollage catapulte

```
Précharge valley → Chargement (flexion) → Orientation aile → Extension → Restitution explosive → Take-off
```

GNN chain : `gnn_cam_profile → gnn_structural → gnn_kinematics → gnn_aero`
