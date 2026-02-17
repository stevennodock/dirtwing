# COMP-002 — Cantilever + Monowheel

## Fonction

Responsable de l'articulation du monowheel avec le châssis arrière (COMP-003).
Son axe de rotation est logé dans le châssis arrière compact.
Connecté en compression/détente au cœur du pied de mât pour mettre en tension les 2 lames de ressort.

## Rôle dans le système

```
              PIED DE MÂT (COMP-001)
                    │
            [Liaison compression/détente]
                    │
    ┌───────────────▼───────────────────┐
    │         CANTILEVER                 │
    │                                    │
    │   [Pivot AR] ◄── Axe rotation     │ ← Commun avec COMP-004
    │       │          (châssis AR)      │
    │       │                            │
    │       ▼                            │
    │   [Bras cantilever — fork]        │
    │       │                            │
    │       ▼                            │
    │   [Axe monowheel 25"]            │
    │       │                            │
    │      🛞 Monowheel 635mm           │
    │       │                            │
    │   [Roue dans espace libre]        │
    └───────────────────────────────────┘
```

## Sous-composants

### SC-002.1 — Bras cantilever (fork)

| Paramètre | Valeur | Notes |
|---|---|---|
| Quantité | 2 (bilatéraux symétriques) | Un de chaque côté de la roue |
| Matériau | Aluminium 7075-T6 | Yield 503 MPa, densité 2810 kg/m³ |
| Longueur | **399 mm** | `cant_arm_length` — validé Fusion 360 |
| Section | Tube rectangulaire 30×15 mm | Optimisable par topologie |
| Masse cible | < 300g par bras | Masse non-suspendue critique |

#### Paramètres fork (validés Fusion 360)

| Paramètre | Valeur | Notes |
|---|---|---|
| `cant_fork_spread` | **96 mm** | Écartement entre les 2 bras de fork |
| `cant_fork_split_x` | **75 mm** | Distance du pivot au point de séparation des bras |
| `cant_fork_gap` | **60 mm** | Espace libre entre les 2 bras (passage roue) |
| `cant_fork_thickness` | **25 mm** | Épaisseur de chaque bras de fork |

### SC-002.2 — Axe de rotation arrière (intégré dans le châssis AR)

| Paramètre | Valeur | Notes |
|---|---|---|
| Position X | **-382 mm** (dans le châssis arrière COMP-003) | Point de pivot principal |
| Position Y | **pod_height / 2 = 41.6 mm** | **Mi-hauteur du châssis** (dans le corps) |
| Type | Axe traversant + roulements | Needle bearings, pris entre les 2 demi-coques du châssis AR |
| Partagé avec | COMP-004 (bras de carre) | Même axe, rotations indépendantes |
| Degrés de liberté | 1 rotation (débattement vertical) | Course angulaire limitée (~10-20° vu la géométrie) |
| Assemblage | Démontage par séparation des 2 demi-coques du châssis | Accès à l'axe et aux roulements |

> **Note conception v7 (chassis ouvert)** : le pivot est désormais logé dans le châssis arrière compact (COMP-003, 250mm) et non plus dans un pod monolithique. La roue 25" passe dans l'espace libre entre la grille structurelle (COMP-006), le châssis AR et les bras de carré — plus de slot keyhole nécessaire.

### SC-002.3 — Liaison au pied de mât

| Paramètre | Valeur | Notes |
|---|---|---|
| Type | Biellette / câble | Transmet mouvement vertical → compression lames |
| Course | Synchronisée avec draw length (120-180 mm) | Rapport à définir |
| Position | Centre du cantilever | Au cœur du pied de mât |

### SC-002.4 — Monowheel 25"

| Paramètre | Valeur | Notes |
|---|---|---|
| Type | Pneumatique knobby | Terrain sable/terre |
| Diamètre | **635 mm** (25") | Redimensionné Fusion 360 (ex-144mm) |
| Largeur pneu | **100 mm** | Section large pour sable |
| Rayon pneu | **317.5 mm** | |
| Rayon jante | **~250 mm** | Estimé (jante 20") |
| Pneu | Chambre à air | Pression 2.5 bar |
| Axe | Monté sur fork cantilever | Roulements étanches |
| Position X | **-401 mm** | axe_AR (-800) + cantilever (399) |
| Raideur contact | 200 N/mm | Absorption micro-impacts |
| Masse estimée | **~0.9 kg** | Jante + pneu 25" (vs 0.5kg pour 144mm) |

### SC-002.5 — Grille structurelle (→ COMP-006)

> **Note v7** : la grille de protection locale est remplacée par la **grille structurelle** (COMP-006), élément principal du châssis ouvert. Elle forme l'étrave du DirtWing et sert de plateforme pied AV.

| Paramètre | Valeur | Notes |
|---|---|---|
| Composant | **COMP-006 — Grille structurelle** | Voir spec dédiée |
| Fonction | Étrave + plateforme pied AV + protection roue | Élément structural principal |
| Position pilote | **Pied AV sur la grille structurelle**, pied AR sur le châssis | Stance snowboarder élargie |

## Cinématique du débattement

### Contrainte fondamentale : non-dépassement de la roue au-dessus du pod

> **RÈGLE CRITIQUE** : à aucune position du débattement, le sommet de la roue ne doit dépasser le plan supérieur du pod (Y = pod_height). En compression maximale, la roue est entièrement rentrée dans le slot, son sommet est AU MAXIMUM au niveau du dessus du pod.

**Justification** : le pilote se tient en stance snowboarder (pieds perpendiculaires à la trajectoire, un pied AV un pied AR de part et d'autre du slot). Une roue dépassant du pod interférerait avec la posture du pilote et rendrait la stance impossible.

| Contrainte | Valeur | Notes |
|---|---|---|
| Roue max au-dessus du pod | **0 mm** (flush ou en-dessous) | Sommet roue ≤ pod_height en toute position |
| Roue en détente max | Dépasse sous le pod | Contact sol, position de roulage |
| Roue au sag (équilibre) | Axe au niveau ou sous le dessus du pod | Pilote debout, poids appliqué |
| Roue en compression max | Rentrée dans le slot | Mode snowboard / réception d'impact |

### Pré-compression au sag — caractéristique DirtWing

Le système de suspension du DirtWing fonctionne **en pré-compression permanente** :

```
                    Course complète du débattement

    Détente max ──────────── Sag (équilibre) ──── Compression max
    (sans pilote)            (poids pilote)        (impact/réception)
         │                        │                      │
         │   Course de DÉTENTE    │  Course COMPRESSION  │
         │   (grande: ~65-70%)    │  (réduite: ~30-35%)  │
         │◄───────────────────────┼──────────────────────►│
         │                        │                      │
    Roue dépasse max         Roue mi-course          Roue rentrée
    sous le pod              (sag = pré-comprimé)    dans le pod
```

**Le sag (point d'équilibre sous le poids du pilote) se situe à ~65-70% de la course de compression**, pas au milieu. Cela signifie :
- **Grande course de détente** (~65-70%) : marge importante pour le rebond, sauts, catapulte
- **Course de compression résiduelle réduite** (~30-35%) : la roue ne remonte que de quelques cm supplémentaires lors des impacts
- **La roue ne dépasse JAMAIS au-dessus du pod** : même en détente max, le bras est calibré pour que le sommet de roue reste sous le plan du pod

### Diagramme de positions

```
Position haute (détente max)        Position basse (compression max)

     [Pivot AR]                          [Pivot AR]
        \                                    |
         \  ~45°                             | ~0° (quasi vertical)
          \                                  |
           \                                 |
            🛞  (roue dépasse du pod)        🛞  (roue rentrée dans le pod)
             ↕ vers le bas                    ↕ rentrée dans slot
```

### Stance pilote — Architecture châssis ouvert

```
Vue de dessus :

     ◄──── AVANT (étrave) ────►          ◄──── ARRIÈRE ────►

               ╱╲
             ╱    ╲          GRILLE STRUCTURELLE (COMP-006)
           ╱        ╲
         ╱  [PIED AV] ╲     ← Pied AV sur la grille
       ╱    binding      ╲
     ┃                      ┃
     ┃        🛞 635mm       ┃   ← Roue 25" dans espace libre
     ┃                      ┃
     ┃━━━━━━━━━━━━━━━━━━━━━━┃
     │   CHÂSSIS AR (250mm)  │   COMP-003
     │  [PIED AR] binding    │   ← Pied AR sur le châssis
     └──────────────────────┘
```

> **Note** : l'espace libre entre la grille, le châssis AR et les bras de carré permet le passage de la roue 25" sans slot keyhole. Le pied AV repose sur la grille structurelle (COMP-006), le pied AR sur le châssis arrière (COMP-003).

## Propriété anti-friction par rebond

Le débattement du cantilever procure au DirtWing une propriété de **glisse par rebond** unique :

### Mécanisme

1. **Impact au sol** : la roue rencontre une irrégularité du terrain (bosse, ondulation de dune)
2. **Compression** : le cantilever comprime les lames via le pied de mât → énergie absorbée
3. **Rebond** : les lames restituent l'énergie → la roue repousse le sol → force verticale ascendante
4. **Composante horizontale** : grâce à l'angle du bras cantilever, la force de rebond a une composante vers l'avant
5. **Annulation friction** : cette composante avant compense partiellement les forces de frottement de roulage

```
    Force de rebond (résultante)
           ↗ F_rebond
          ╱
         ╱ angle α (angle du bras)
        ╱
    ───🛞───────────► trajectoire
        ↓ F_contact_sol
        ←── F_friction (roulage)

    F_anti_friction = F_rebond × sin(α)
    Si F_anti_friction ≈ F_friction → le DirtWing "flotte" au-dessus des irrégularités
```

### Conditions d'efficacité

- **Terrain ondulé** (dunes) : fréquence d'ondulation ↔ fréquence naturelle du système → résonance favorable
- **Vitesse suffisante** (>15 km/h) : les impacts sont assez fréquents pour maintenir le rebond continu
- **Pré-compression optimale** : le sag doit être calibré pour que le système oscille autour de l'équilibre
- **Couplage kitewing** : la force aéro de la voile amplifie l'effet en réduisant la charge normale au sol

> **Analogie** : le DirtWing sur dune ondulée fonctionne comme un galet ricochant sur l'eau — chaque rebond entretient le mouvement au lieu de le freiner.

## Contraintes Fusion360

- **Revolute Joint** : axe arrière (partagé avec bras de carre)
- **Rigid Group** : bras cantilever + axe monowheel
- **Contact Set** : roue ↔ sol, roue ↔ ouverture pod (clearance)
- **Motion Study** : débattement complet (détente → compression max)
- **Interférence check** : roue vs pod vs grille sur toute la course
- **Contrainte non-dépassement** : sommet roue ≤ pod_height en toute position du débattement

## Fichiers source associés

- `src/gnn_modules/contact.py` — GNN impact & rebond
- `src/gnn_modules/kinematics.py` — Cinématique multi-corps
- `config/default_params.yaml` — Paramètres géométriques
