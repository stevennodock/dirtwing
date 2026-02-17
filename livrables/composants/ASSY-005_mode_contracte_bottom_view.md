# ASSY-005 — Vue de dessous mode contracté (compression maximale)

> Spécification du contour unifié Châssis AR + Grille structurelle + Bras de carre en compression maximale,
> avec triangle de stabilité 3 points et dimensionnement complet.
>
> **Architecture : châssis ouvert** (v7) — la grille structurelle (COMP-006) remplace le pod monolithique.

## 1. Contour global — Vue de dessous

Architecture châssis ouvert : étrave + grille structurelle + châssis AR + bras larges (120mm).

```
                            ◄── NOSE (AVANT) ──►

                                  ╱╲
                                ╱    ╲
                              ╱  ÉTRAVE╲               ← Pointe déflectrice (~20°)
                            ╱   COMP-006 ╲
                          ╱ · · · · · · · · ╲
                        ╱ · · · · · · · · · · ╲
          ⊳G ────── ╱· · GRILLE STRUCTURELLE · ·╲ ────── ⊳D
        BRAS G    ╱ · · · (plateforme pied AV) · · ╲    BRAS D
        120mm   ╱  · · · · · · · · · · · · · · · · · ╲   120mm
              ┃ · · · · · ┃━━━━━━━━━━━┃ · · · · · · · ┃
              ┃ · · · · · ┃  SECTION  ┃ · · · · · · · ┃
              ┃ · · · · · ┃  ÉLARGIE  ┃ · · · · · · · ┃  ← Zone roue 25" (635mm)
              ┃ · · · · · ┃  200mm    ┃ · · · · · · · ┃
              ┃ · · · · · ┃━━━━━━━━━━━┃ · · · · · · · ┃
              ┃ · · · · · ┃  CORPS    ┃ · · · · · · · ┃
              ┃ · · · · · ┃  96mm     ┃ · · · · · · · ┃
                ╲· · · · ·┃━━━━━━━━━━━┃· · · · · · ╱
                  ╲ · · · │ CHÂSSIS   │ · · · · ╱
                    ╲  · ·│ ARRIÈRE   │· · · ·╱
                      ╲ · │ COMP-003  │ · · ╱
                        ╲ │  250mm    │ · ╱
                          ╲│ PIED AR  │╱
                            ╲ · · · ╱                ← ⊳D Cône stabilisation Droit
                              ╲  ╱
                                ╲╱

                            ◄── TAIL (ARRIÈRE) ──►
                              [AXE PIVOT ARRIÈRE]

        · · · = Semelle de glisse FdV treillis + PTFE
        ⊳G/⊳D = Cônes de stabilisation (contact sol #2 et #3)
        🛞    = Monowheel pneumatique 25" (contact sol #1)
```

**Note** : en mode contracté, les bras (120mm de large) sont rabattus contre la grille et le châssis.
La semelle forme une surface continue unique, couverte de PTFE (`teflonBoardGlide`).
L'espace libre entre grille/châssis/bras laisse passer la roue 25" (plus de slot keyhole).

## 2. Dimensionnement global

### Cotes principales (v7 châssis ouvert)

```
     ◄────────────────── L_total = 2496 mm ──────────────────►

                    ◄── L_grille = 1400 ──►◄ L_châssis = 250 ►
              ┌──────────────────────────────┬──────────┐
              │                              │          │
     W_max    │    GRILLE STRUCTURELLE       │ CHÂSSIS  │  W_châssis
     525 mm   │       (COMP-006)             │   AR     │  381 mm
              │                              │(COMP-003)│
              └──────────────────────────────┴──────────┘
                                    ◄── L_tail = ~700 ──►
     ◄── L_nose (cones) = ~995 ──►

     Elongation x1.95 / Largeur x0.75 → profil tres allonge (ratio 4.75:1)
```

| Dimension | Valeur | Justification |
|---|---|---|
| **L_total** | 2496 mm | Longueur totale nose-to-tail (inchangé) |
| **L_grille** | 1400 mm | Grille structurelle COMP-006 (étrave → châssis) |
| **L_châssis** | 250 mm | Châssis arrière compact COMP-003 (ex-pod 1528mm) |
| **W_châssis** | 381 mm | Largeur châssis AR (inchangé) |
| **W_grille_min** | 96 mm | Corps grille = fork_spread |
| **W_grille_max** | 200 mm | Section élargie zone roue |
| **W_bras** | 120 mm | Largeur zone marche des bras de carré |
| **W_max** | 525 mm | Envergure totale (inchangé) |
| **L_bras** | 1799 mm | Longueur de chaque bras (axe AR → cône) |
| **L_cantilever** | 399 mm | Longueur cantilever (axe AR → monowheel) |
| **Axe AR** | -800 mm | Pivot partagé cantilever + bras de carre |
| **H_contracté** | 45 mm | Épaisseur totale en compression max |
| **Angle bras** | ±4.1° | Angle de flèche des bras (profil flèche) |

### Espace libre (ex-ouverture monowheel)

| Dimension | Valeur | Notes |
|---|---|---|
| Type | **Espace libre** (pas de slot) | Architecture châssis ouvert |
| Passage roue | ~200 mm de largeur libre | Entre grille, châssis et bras |
| Diamètre roue | **635 mm** (25") | Ex-144mm (×4.4 plus grand) |
| Clearance latérale | > 30 mm de chaque côté | Marge débattement |
| Position centre roue | X = -401 mm | axe_AR (-800) + cantilever (399) |

## 3. Triangle de stabilité — 3 points de contact

> **INCHANGÉ** — les 3 points de contact restent identiques au design v6.

### Géométrie du triangle

```
Vue de dessous — Triangle de stabilité :

              ⊳G (Cône Gauche)                 ⊳D (Cône Droit)
              Contact #2                        Contact #3
                 ╲                                ╱
                  ╲       d_base             ╱
                   ╲ ◄─── 255 mm ───► ╱
                    ╲                        ╱
                     ╲     d_CG_repos      ╱
                      ╲  ◄─ 400 mm ─►    ╱
                       ╲      ⊕         ╱        ← CG pilote (repos)
                        ╲   (CG)      ╱
                         ╲          ╱
                          ╲  d_h  ╱
                           ╲1385 ╱
                            ╲mm╱
                             ╲╱
                             🛞               ← Contact #1 (Monowheel 25")

```

### Coordonnées des 3 points de contact (origine = centre Pod)

| Point | X (AV+/AR-) | Y (G+/D-) | Z | Rôle |
|---|---|---|---|---|
| **#1 Monowheel** | -401 mm | 0 mm | 0 (sol) | Porteur principal (70-80% charge) |
| **#2 Cône G** | +995 mm | +128 mm | 0 (sol) | Stabilisateur AV gauche |
| **#3 Cône D** | +995 mm | -128 mm | 0 (sol) | Stabilisateur AV droit |

### Paramètres du triangle

| Paramètre | Valeur | Notes |
|---|---|---|
| **Base** (cône↔cône) | 255 mm | Écartement latéral (inchangé) |
| **Hauteur** (cônes→roue) | 1396 mm | 995 + 401 (légère correction vs 1385) |
| **Surface triangle** | ~178 000 mm² | Aire de la zone de stabilité |
| **Marge CG statique** | > 80 mm | Distance CG au bord le plus proche |

### Répartition des charges

#### Au repos (pilote monté, immobile)

```
                 ⊳G ──────────── ⊳D
                   ╲    ⊕ CG   ╱         CG = (0, 0) centre pod
                    ╲  repos  ╱
                     ╲       ╱
                      ╲     ╱
                       🛞

Répartition :
  🛞 Monowheel : 75% → 589 N (60 kg_eq)
  ⊳G Cône G   : 12.5% → 98 N (10 kg_eq)
  ⊳D Cône D   : 12.5% → 98 N (10 kg_eq)
  TOTAL        : 100% → 785 N (80 kg)
```

- Le CG du pilote au repos est **au centre du pod**, au-dessus de la zone entre la monowheel et les cônes
- Le triangle est dimensionné pour que le CG tombe bien à l'intérieur avec **> 80 mm de marge** par rapport à chaque bord
- La montée sur le châssis ne modifie pas les 3 points de contact : la compression du pied de mât absorbe le poids sans déplacer les points d'appui

#### En vitesse (poids déplacé vers l'arrière)

```
                 ⊳G ──────────── ⊳D
                   ╲            ╱
                    ╲          ╱
                     ╲  ⊕ CG ╱         CG décalé AR de ~100-150 mm
                      ╲speed╱
                       🛞

Répartition :
  🛞 Monowheel : 85-90% → 667-707 N
  ⊳G Cône G   : 5-7.5% → 39-59 N
  ⊳D Cône D   : 5-7.5% → 39-59 N
```

- Le pilote se recule de **100-150 mm** pour charger la monowheel (meilleure motricité/grip)
- Les cônes deviennent de purs stabilisateurs (charge réduite)
- Le CG reste dans le triangle → **stabilité garantie**
- Si le pilote se recule trop (CG passe derrière la monowheel) → basculement arrière = signal naturel de limite

## 4. Degrés de liberté (DDL) par composant

> **INCHANGÉ** — 11 DDL au total.

### Tableau DDL complet

| Composant | DDL relatif au Châssis | Type | Axe/Plan | Course | Verrouillage |
|---|---|---|---|---|---|
| **Châssis AR** (réf.) | 0 (châssis de référence) | — | — | — | — |
| **Grille struct.** | 0 (fixe au châssis) | Rigide | — | — | Boulons M6 |
| **Cantilever** | **1 rotation** | Revolute | Axe AR transversal (Y) | 0° (contracté) → 45° (détendu) | Butées mécaniques |
| **Monowheel** | 1 rotation (via cantilever) + **1 spin** | Revolute + Spin | Y (débattement) + X (roulement) | Débattement: 0-120mm / Spin: libre | Butée haute par grille |
| **Bras carre G** | **1 rotation** | Revolute | Axe AR transversal (Y) | 0° (contracté) → 35° (déployé) | Butées + amortisseur |
| **Bras carre D** | **1 rotation** | Revolute | Axe AR transversal (Y) | 0° (contracté) → 35° (déployé) | Butées + amortisseur |
| **Cône G** | **1 spin** | Rotation libre | Axe du cône (local) | Libre (roulement) | Roulements étanches |
| **Cône D** | **1 spin** | Rotation libre | Axe du cône (local) | Libre (roulement) | Roulements étanches |
| **Pied de mât** | **3 DDL** | Revolute + Levier + Torsion | Axe Y (flexion AV/AR) + Levier Y⊥traj (raidissage) + Rotation Z (torsion) | AV/AR: ±15° / Levier: ±25° / Torsion: ±20° | Lames ressort + cames + couplage harnais |
| **Harnais/Pilote** | **2 DDL** | Sphérique contraint | Lean AV/AR + Lean G/D | AV/AR: ±15° / G/D: ±42° | Gravité + forme sellette |

### Schéma cinématique (vue latérale)

```
                    [Pilote] ── 2 DDL (lean AV/AR + G/D)
                        │
                   [Harnais]
                        │
                  [Pied de mât] ── 3 DDL :
                        │           ① rotation AV/AR (±15°)
                        │           ② levier ⊥ trajectoire (±25°, raidissage)
                        │           ③ torsion Z (±20°, raidissage)
                        │
                   ┌────┴────┐
                   │CHÂSSIS  │ ── 0 DDL (référence)
                   │  AR     │
         1 DDL ── [Bras G]  [Bras D] ── 1 DDL
           │                      │
     1 DDL ⊳G                    ⊳D 1 DDL ── spin
           spin
                   │
         [GRILLE STRUCT.] ── 0 DDL (fixe au châssis)
                   │
             [Cantilever] ── 1 DDL rotation
                   │
                  🛞 ── 1 DDL spin


Total DDL système : 11 (sans compter les DDL rigides du Châssis dans l'espace)
    dont 2 DDL de raidissage dynamique (levier Y⊥ + torsion Z) sur le pied de mât
```

### Contrainte critique : montée au repos

Quand le pilote monte sur le DirtWing **à l'arrêt** :

```
Phase 1 : DirtWing au sol, pilote à côté
  → 3 points de contact stables
  → Ressorts détendus, monowheel déployée

Phase 2 : Pilote pose un pied (AV sur la grille)
  → CG pilote entre dans le triangle par l'avant
  → Cônes portent la charge initiale
  → Début compression pied de mât

Phase 3 : Pilote monte complètement
  → CG pilote au centre du triangle
  → Compression complète : pied de mât + cames → valley
  → Les 3 points de contact ne bougent PAS (pas de déplacement)
  → Seules les forces internes changent (compression ressorts)

Phase 4 : Début de mouvement
  → Pilote se penche légèrement AR → CG recule de 100-150 mm
  → Monowheel prend 85-90% de la charge
  → Cônes deviennent stabilisateurs purs
```

## 5. Dimensionnement des cônes de stabilisation

### Géométrie conique

```
Vue en coupe (cône gauche) :

    ◄── Intérieur board          Extérieur board ──►

         Grand ∅                    Petit ∅
    ┌───────────┐              ┌─────────┐
    │           │              │         │
    │   85mm    │──── CÔNE ────│  42mm   │
    │           │   angle 10°  │         │
    └───────────┘              └─────────┘
    │◄────────── Largeur 35mm ──────────►│
```

| Paramètre | Valeur | Notes |
|---|---|---|
| ∅ grand (intérieur) | **85 mm** | Côté board |
| ∅ petit (extérieur) | **42 mm** | Côté sol en ligne droite |
| Largeur | 35 mm | Épaisseur du cône |
| Angle conicité | **~10°** | arctan((85-42)/(2×35)) |
| Matériau bandage | PU Shore 85A | Dur, résistant à l'abrasion sable |
| Matériau jante | FdV treillis ou nylon PA12 | Ultra-léger |
| Masse cible | **< 60g** par cône | Priorité légèreté |
| Roulement | 608-2RS (∅8×∅22×7) | Micro roulement étanche |
| Axe | ∅8 mm acier inox | Monté sur bras |

## 6. Matériau : Fibre de verre en treillis (lattice)

### Philosophie : LÉGÈRETÉ ABSOLUE

> **Contrainte #1 du DirtWing : optimiser le rapport robustesse/poids.**

Au lieu de panneaux composites pleins, la structure utilise un **réseau de treillis en fibre de verre** (lattice structure) : les fibres sont disposées en maillage géodésique ou Voronoi, laissant des ouvertures entre les nervures.

### Spécifications matériau

| Propriété | FdV pleine | FdV treillis DirtWing | Gain |
|---|---|---|---|
| Densité effective | 2500 kg/m³ | 1000-1400 kg/m³ | **-44 à -60%** |
| Module E effectif | 55 GPa | 35-45 GPa | -18 à -36% |
| Résistance spécifique | 1.0 (ref) | **1.4-1.9** | **+40 à +90%** |
| Épaisseur nécessaire | 3-5 mm | 6-10 mm (plus épais mais plus léger) | — |

### Application par zone (châssis ouvert)

```
Vue de dessous — Zones de treillis :

              ╱╲
            ╱ G  ╲                    G = Géodésique (étrave courbe)
          ╱ E      ╲
        ╱ O          ╲               P = Perforé triangulaire (grille struct.)
      ╱ D  ┌──P──┐    ╲
    ╱ E    │PERFO │     ╲            V = Voronoi (bras larges, organique)
  ┃ S  V   │GRILLE│   V  ┃
  ┃ VORONOI┃  🛞  ┃VORONOI┃          T = Triangulaire (châssis AR)
  ┃ BRAS G │      │BRAS D ┃
    ╲      │PERFO │     ╱
      ╲    └──P──┘   ╱
        ╲  ┌──T──┐  ╱
          ╲│CHÂSS│╱                   T = Triangulaire (zone pivot)
            └────┘
```

### Nervures principales (load paths)

```
Vue de dessous — Chemins de force :

                    ╱╲
                  ╱    ╲
                ╱ ╲    ╱ ╲
              ╱    ╲  ╱    ╲
            ╱  CÔNE ╲╱  CÔNE ╲         ← Cônes : terminaison nervures
          ╱    G   ╱  ╲   D    ╲
        ╱────────╱──────╲────────╲     ← Nervure transversale grille
      ╱        ╱    🛞    ╲        ╲
    ╱────────╱──────────────╲────────╲ ← Nervure transversale roue
      ╲    ╱                  ╲    ╱
        ╲╱      NERVURES       ╲╱
         ╲    LONGITUDINALES    ╱
          ╲    (2 principales) ╱       ← 2 nervures G/D continues
            ╲                ╱
              ╲  CHÂSSIS AR╱
                ╲════════╱             ← Axe pivot (nœud de force)
```

4 nervures principales :
1. **Nervure longitudinale G** : cône G → axe AR (continue, 1799mm)
2. **Nervure longitudinale D** : cône D → axe AR (continue, 1799mm)
3. **Nervure transversale grille** : interface grille ↔ bras (zone roue)
4. **Nervure transversale châssis** : renfort autour de l'axe pivot

Section des nervures principales : **8×4 mm** (FdV S-glass, section rectangulaire)
Section des nervures secondaires (treillis) : **4×2 mm**

## 7. Budget masse (objectif — v7 châssis ouvert)

| Composant | Masse v6 (pod) | Masse v7 (ouvert) | Cible v7 | Delta |
|---|---|---|---|---|
| ~~Pod structure~~ | ~~1.2 kg~~ | — | — | supprimé |
| **Châssis AR** (COMP-003) | — | **0.45 kg** | < 0.5 kg | nouveau (250mm) |
| **Grille structurelle** (COMP-006) | — | **1.30 kg** | < 1.5 kg | nouveau (1400mm alu perf.) |
| Bras carre G (120mm) | 0.60 kg | **0.70 kg** | < 0.8 kg | +0.10 (section élargie) |
| Bras carre D (120mm) | 0.60 kg | **0.70 kg** | < 0.8 kg | +0.10 (section élargie) |
| Semelle PTFE | 0.30 kg | 0.30 kg | 0.3 kg | inchangé |
| ~~Grille alu protection~~ | ~~0.25 kg~~ | — | — | intégré dans COMP-006 |
| **Monowheel 25"** (jante+pneu) | 0.50 kg | **0.90 kg** | < 1.0 kg | +0.40 (635mm vs 144mm) |
| Cônes (×2) | 0.12 kg | 0.12 kg | < 0.15 kg | inchangé |
| Cantilever (bras ×2) | 0.35 kg | 0.35 kg | < 0.4 kg | inchangé |
| Axe AR + roulements | 0.30 kg | 0.30 kg | 0.3 kg | inchangé |
| Pied de mât + cames | 1.00 kg | 1.00 kg | < 1.2 kg | inchangé |
| Lames FdV (×2) | 0.80 kg | 0.80 kg | 0.8 kg | inchangé |
| Harnais sellette | 0.80 kg | 0.80 kg | < 1.0 kg | inchangé |
| Visserie, câbles, axes | 0.50 kg | 0.55 kg | 0.6 kg | +0.05 (boulons grille) |
| Grip EVA bras (×2) | — | **0.10 kg** | < 0.15 kg | nouveau |
| **TOTAL** | **7.32 kg** | **8.37 kg** | **< 9.0 kg** | **+1.05 kg** |

> **Note** : le budget masse augmente de ~1.05 kg par rapport au v6 treillis, principalement à cause de :
> - Roue 25" (+0.40 kg)
> - Grille structurelle 1400mm (+1.05 kg net vs grille locale + part pod)
> - La cible est révisée à **< 9.0 kg** (vs 8.0 kg en v6) pour accueillir la roue 25" et la grille structurelle.
> - Axes d'allègement possibles : grille en treillis alu agressif, matériau composite pour la grille, réduction épaisseur.

## 8. Propriétés dynamiques du système complet

### 8.1 Pré-compression par le poids du pilote

Le DirtWing fonctionne **en permanence en état de pré-compression**. Ce n'est pas un véhicule qui roule librement avec une suspension réactive — c'est un système où le poids du pilote est **activement stocké** dans les ressorts pour être restitué.

**Séquence de mise en tension :**

```
Phase 0 : DirtWing au sol, sans pilote
  → Cantilever en détente max → roue dépasse sous la grille
  → Lames détendues → aucune énergie stockée
  → Système "mou"

Phase 1 : Pied AV sur la grille structurelle
  → Pression pied AV → début compression cantilever via mât
  → Lames commencent à fléchir
  → Montée en tension progressive

Phase 2 : Pilote debout (sag)
  → 785N (80kg) compresse le système au-delà du peak
  → Cames compound passent le let-off → valley (250N de maintien)
  → ~60-90 J d'énergie stockée dans les lames
  → Roue en position sag : ~65-70% de la course de compression
  → Sensation de rebond élastique sous les pieds

Phase 3 : Navigation
  → Pré-compression permanente = le système "vibre" autour du sag
  → Chaque impact sol → compression supplémentaire → rebond
  → Le pilote module la raideur via levier Y⊥ et torsion Z du mât
```

### 8.2 Propriété anti-friction par rebond

Les impacts répétés sur le terrain (ondulations de dune, irrégularités) activent un cycle de compression/détente qui **compense les forces de frottement de roulage** :

```
                Impact sol          Compression         Rebond
                   │                    │                  │
    terrain ~~ ───🛞─── ~~    →    ───🛞↓── comprime  →  ───🛞↑── détente
                                     lames                 force ↗ avant
                   │                    │                  │
              F_friction ←        énergie absorbée    F_rebond × sin(α)
              (perte)              dans les lames      (gain vers l'avant)

    Si terrain ondulé à la bonne fréquence :
    F_rebond_avg × sin(α) ≈ F_friction → GLISSE quasi-passive
```

**Conditions optimales** :
- Vitesse > 15 km/h (fréquence d'impacts suffisante)
- Terrain ondulé (dunes = cas idéal)
- Pré-compression calibrée (sag ≈ 65-70% course)
- Assistance kitewing (réduit charge normale → amplifie l'effet rebond)

### 8.3 Raidissage dynamique par posture pilote

Le pilote dispose de **3 leviers de contrôle** pour moduler la raideur en temps réel :

| Levier | DDL | Effet raideur | Usage typique |
|---|---|---|---|
| Poids AV/AR (shift CG) | Lean AV/AR | Charge la roue ou les cônes | Motricité / stabilité |
| Inclinaison mât au vent | Levier Y⊥ | ×1.5-2.0 | Navigation au près, carving |
| Torsion mât vers trajectoire | Rotation Z | ×1.3-1.8 | Jump prep, réception, rafales |
| Combinaison Y⊥ + Z | Couplé | ×2.5-3.5 | Conditions extrêmes, planing |

## 9. Résumé des contraintes de design

| # | Contrainte | Critère | Vérification |
|---|---|---|---|
| C1 | **Légèreté** | Masse totale < 9.0 kg | Pesée + calcul FEM |
| C2 | **Stabilité 3 points** | CG dans triangle, marge > 80mm | Géométrie + test statique |
| C3 | **Montée sans déplacement contacts** | 3 points fixes lors de la compression | Motion Study Fusion360 |
| C4 | **Shift AR en vitesse** | Pilote recule 100-150mm → CG reste dans triangle | Calcul statique |
| C5 | **Semelle continue** | Gap < 0.5mm en compression max | Interference check Fusion360 |
| C6 | **Robustesse/poids** | Résistance spécifique > 1.4× vs plein | Stress Analysis |
| C7 | **Débattement sans interférence** | 0° → 45° cantilever, 0° → 35° bras | Motion Study |
| C8 | **Angle carve max** | 42° sans basculement | Calcul stabilité dynamique |
| C9 | **Non-dépassement roue** | Sommet roue ≤ surface grille en toute position | Interference check Fusion360 |
| C10 | **Pré-compression sag** | Sag à 65-70% de la course de compression | Calcul cinématique + test |
| C11 | **Compatibilité stance** | Pieds pilote dégagés sur grille/châssis sur tout le débattement | Motion Study + pilote virtuel |
| C12 | **Cisaillement branches** | Jeu 2-5mm grille/bras en compression max | Interference check Fusion360 |
| C13 | **Charge grille** | > 150 kg statique sur section élargie | Stress Analysis Fusion360 |
