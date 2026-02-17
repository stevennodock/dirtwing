# COMP-003 — Châssis arrière (ex-Pod)

## Fonction

Châssis arrière compact du DirtWing. Remplace le pod monolithique de 1528mm par un bloc de 250mm
concentrant les connexions mécaniques critiques : pivot cantilever, pivot bras de carré, fixation pied de mât,
ancrage grille structurelle (COMP-006) et binding pied AR.

Le pilote pose son pied AR sur le châssis, son pied AV sur la grille structurelle (COMP-006).

## Rôle dans le système

```
    PIED DE MÂT (COMP-001)
         │
         │ fixé sur le châssis AR
         │
    ┌────▼──────────────────────┐
    │     CHÂSSIS ARRIÈRE       │  250 × 381 × 83.2 mm
    │                           │
    │  [Pivot cantilever]       │  ← Axe commun COMP-002 + COMP-004
    │  [Pivot bras carré G/D]   │
    │  [Binding pied AR]        │
    │  [Ancrage grille AV]──────│──→ COMP-006 (grille structurelle)
    │  [Ancrage bras carré G/D] │──→ COMP-004 (×2)
    │                           │
    └───────────────────────────┘
         │
    [Espace libre]  ← Plus de slot : la roue 25" passe dans l'espace
         │              entre grille, châssis et bras de carré
        🛞
```

## Sous-composants

### SC-003.1 — Châssis (2 demi-coques symétriques)

Le châssis arrière conserve l'architecture en **2 demi-coques longitudinales symétriques** (gauche/droite).
La réduction à 250mm de longueur concentre toute la structure sur la zone mécanique critique.

```
Vue en coupe transversale (au niveau du pivot) :

    ┌─────────────────────────────┐
    │    DEMI-COQUE GAUCHE        │    DEMI-COQUE DROITE
    │                             │
    │          ┌───┐              │
    │          │ ⊕ │ ← Axe pivot │    (mi-hauteur châssis)
    │          │   │   bras osc.  │
    │          └───┘              │
    │                             │
    └─────────────────────────────┘
    ◄── Plan de joint longitudinal (Y-Z) ──►
```

| Paramètre | Valeur | Notes |
|---|---|---|
| Forme | Bloc compact trapézoïdal | Profil bas, rigide |
| Architecture | **2 demi-coques longitudinales symétriques** | Assemblage par boulonnage autour de l'axe pivot |
| Matériau structure | Composite carbone/kevlar ou FdV treillis | Rigidité + légèreté |
| Longueur | **250 mm** | Réduit de 1528mm (ex-pod monolithique) |
| Largeur | **381 mm** | Inchangé |
| Épaisseur | **83.2 mm** | Inchangé |
| Position axe pivot | **X = -382 mm, Y = pod_height/2 = 41.6 mm** | Mi-hauteur, dans le corps, à l'AR |
| Plan de joint | Plan longitudinal Y-Z (symétrie G/D) | Boulons traversants M6 ou M8 |

### SC-003.2 — Espace libre (ex-slot keyhole)

> **Note v7 (châssis ouvert)** : le slot keyhole du pod monolithique est supprimé. La roue 25" passe dans l'**espace libre** entre la grille structurelle (COMP-006), le châssis arrière et les bras de carré (COMP-004). Cet espace ouvert simplifie la maintenance et permet le passage d'une roue beaucoup plus grande (635mm vs 144mm).

| Paramètre | Valeur | Notes |
|---|---|---|
| Type | **Espace libre** (pas de slot) | Architecture châssis ouvert |
| Passage roue | Entre grille + châssis + bras de carré | ~200mm de largeur libre minimum |
| Accès roue | Direct par le dessous | Démontage roue sans ouvrir le châssis |
| Clearance latérale | > 30 mm de chaque côté | Marge pour débattement |

### SC-003.3 — Protection roue (→ COMP-006)

> La fonction de protection roue/pilote est assurée par la **grille structurelle** (COMP-006).
> Le châssis AR ne couvre pas la zone roue — voir COMP-006 pour les spécifications de protection.

### SC-003.4 — Binding pied AR

| Paramètre | Valeur | Notes |
|---|---|---|
| Type | Straps snowboard ou mountainboard | Dégagement rapide |
| Position | **Sur le châssis AR uniquement** | Pied AV sur la grille (COMP-006) |
| Angle | ~0-15° | Selon préférence pilote |
| Inserts | M6 filetés dans le châssis | Position réglable sur 250mm |

> **Note** : le pied AV est sur la grille structurelle (COMP-006, section élargie SC-006.2). La stance width est donc déterminée par la distance entre le binding AR (châssis) et le binding AV (grille), soit ~400-600mm ajustable.

### SC-003.5 — Semelle inférieure (châssis AR uniquement)

| Paramètre | Valeur | Notes |
|---|---|---|
| Matériau | UHMWPE (polyéthylène ultra-haut poids moléculaire) | Même matériau que semelles snowboard |
| Épaisseur | 1.5-2 mm | Standard snowboard |
| Surface | Lisse + structure micro-rainures | Glisse optimale sur sable |
| Couverture | **Face inférieure châssis AR uniquement** (250×381mm) | Réduite par rapport au pod monolithique |
| Mode snowboard | Châssis AR + grille + bras de carré = semelle continue | Voir ASSY-005 |

### SC-003.6 — Points de fixation (5 points)

| # | Fixation | Composant | Type |
|---|---|---|---|
| 1 | Avant-centre | **Pied de mât** (COMP-001) | Platine boulonnée |
| 2 | Face avant | **Grille structurelle** (COMP-006) | Platine 4-6 boulons M6 (SC-006.4) |
| 3 | Centre | **Cantilever** (COMP-002) | Paliers/roulements (axe pivot partagé) |
| 4 | Latéral G | **Bras de carré G** (COMP-004) | Paliers/roulements (axe pivot partagé) |
| 5 | Latéral D | **Bras de carré D** (COMP-004) | Paliers/roulements (axe pivot partagé) |

## Mode snowboard (compression maximale)

En compression maximale, le châssis AR + grille structurelle + bras de carré forment ensemble une **semelle de snowboard continue** :

```
Mode normal (roulage) :                Mode snowboard (compression max) :

        ╱╲ Étrave                             ╱╲
      ╱    ╲                                ╱    ╲
    ╱ GRILLE ╲                            ╱ GRILLE ╲
   ┃  (COMP-006) ┃                       ╠══════════╣
   ┃     🛞       ┃  ← Roue dépasse      ║ SEMELLE  ║  ← Roue rentrée
   ┃              ┃                       ║ CONTINUE ║
   ┃━━━CHÂSSIS━━━━┃                       ║          ║
   Bras G    Bras D   ← Écartés          ╚══════════╝
                                          (contracté, glisse)
```

### Contrainte de design — semelle continue

Le châssis ouvert forme une semelle continue en compression max par :
- **Grille structurelle** (COMP-006) : semelle avant et zone roue
- **Châssis AR** (COMP-003) : semelle arrière
- **Bras de carré** (COMP-004) : semelles latérales rabattues
- **Jonctions** : jeux < 0.5mm entre les surfaces en compression max

## Contraintes Fusion 360

- **Shell** : modélisation coque pour le châssis
- **Contact Set** : châssis ↔ bras de carré (surface de contact en compression)
- **Interference check** : roue 25" vs espace libre sur tout le débattement
- **Section Analysis** : validation semelle continue en compression max
- **Stress Analysis** : châssis sous charge pilote + impact

## Fichiers source associés

- `src/gnn_modules/structural.py` — Déformation sous charge
- `src/gnn_modules/contact.py` — Contact semelle/sol
