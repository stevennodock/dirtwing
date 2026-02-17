# COMP-002 — Cantilever + Monowheel

## Fonction

Responsable de l'articulation du monowheel avec le pod de la planche.
Son axe de rotation est connecté à l'arrière de la planche.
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
    │       │          (arrière board)   │
    │       │                            │
    │       ▼                            │
    │   [Bras cantilever]               │
    │       │                            │
    │       ▼                            │
    │   [Axe monowheel]                 │
    │       │                            │
    │      🛞 Monowheel                 │
    │       │                            │
    │   [Dépasse du Pod par ouverture]  │
    └───────────────────────────────────┘
```

## Sous-composants

### SC-002.1 — Bras cantilever

| Paramètre | Valeur | Notes |
|---|---|---|
| Quantité | 2 (bilatéraux symétriques) | Un de chaque côté de la roue |
| Matériau | Aluminium 7075-T6 | Yield 503 MPa, densité 2810 kg/m³ |
| Longueur | 150-200 mm (nominal 180 mm) | Du pivot AR à l'axe roue |
| Section | Tube rectangulaire 30×15 mm | Optimisable par topologie |
| Masse cible | < 300g par bras | Masse non-suspendue critique |

### SC-002.2 — Axe de rotation arrière

| Paramètre | Valeur | Notes |
|---|---|---|
| Position | Arrière du pod | Point de pivot principal |
| Type | Axe traversant + roulements | Needle bearings |
| Partagé avec | COMP-004 (bras de carre) | Même axe, rotations indépendantes |
| Degrés de liberté | 1 rotation (débattement vertical) | Course angulaire ~30-45° |

### SC-002.3 — Liaison au pied de mât

| Paramètre | Valeur | Notes |
|---|---|---|
| Type | Biellette / câble | Transmet mouvement vertical → compression lames |
| Course | Synchronisée avec draw length (120-180 mm) | Rapport à définir |
| Position | Centre du cantilever | Au cœur du pied de mât |

### SC-002.4 — Monowheel

| Paramètre | Valeur | Notes |
|---|---|---|
| Type | Pneumatique knobby | Terrain sable/terre |
| Diamètre | 200-300 mm (nominal 250 mm) | Compromis débattement/stabilité |
| Pneu | Chambre à air | Pression 2.5 bar |
| Axe | Monté sur bras cantilever | Roulements étanches |
| Raideur contact | 200 N/mm | Absorption micro-impacts |

### SC-002.5 — Grille de protection aluminium

| Paramètre | Valeur | Notes |
|---|---|---|
| Position | Au-dessus de l'ouverture Pod | Protège le pilote du débattement roue |
| Matériau | Aluminium perforé ou grille soudée | Ultra-léger |
| Fonction | Sécurité pilote | Empêche contact pied/roue |
| Position pilote | Pied AV devant grille, pied AR derrière | Stance snowboarder |

## Cinématique du débattement

```
Position haute (détente max)        Position basse (compression max)

     [Pivot AR]                          [Pivot AR]
        \                                    |
         \  ~45°                             | ~0° (quasi vertical)
          \                                  |
           \                                 |
            🛞  (roue dépasse du pod)        🛞  (roue rentrée dans le pod)
```

### Stance pilote sur le Pod

```
Vue de dessus du Pod :

     ◄──── AVANT ────►          ◄──── ARRIÈRE ────►

    ┌──────────────────────────────────────────────┐
    │  [PIED AV]    ║ GRILLE ║    [PIED AR]        │
    │   binding      ║  ALU   ║     binding         │
    │               ║   🛞   ║                     │
    │               ║        ║                     │
    └──────────────────────────────────────────────┘
                         │
                    Ouverture Pod
                    pour monowheel
```

## Contraintes Fusion360

- **Revolute Joint** : axe arrière (partagé avec bras de carre)
- **Rigid Group** : bras cantilever + axe monowheel
- **Contact Set** : roue ↔ sol, roue ↔ ouverture pod (clearance)
- **Motion Study** : débattement complet (détente → compression max)
- **Interférence check** : roue vs pod vs grille sur toute la course

## Fichiers source associés

- `src/gnn_modules/contact.py` — GNN impact & rebond
- `src/gnn_modules/kinematics.py` — Cinématique multi-corps
- `config/default_params.yaml` — Paramètres géométriques
