# COMP-004 — Bras de carre (×2)

## Fonction

Connectés à l'arrière du DirtWing sur le même axe que le cantilever.
Stabilisent l'ensemble en restituant sur chaque carre l'énergie de tension du système.
Structure ultra-légère et rigide avec à l'extrémité avant une roue conique ultra-légère servant de stabilisateur.

## Rôle dans le système

```
Vue de dessus :

                    ◄── AVANT ──►

    ⊳ Roue conique G                    ⊳ Roue conique D
     \                                    /
      \   BRAS CARRE G                  /   BRAS CARRE D
       \                                /
        \              POD             /
         ╲═══════════════════════════╱
                    │
              [AXE ARRIÈRE]  ← Commun avec cantilever
```

```
Vue arrière (coupe transversale en carve frontside) :

            Pilote
              │
         ┌────┴────┐
         │   POD   │
    ─────┤         ├─────
   Bras G│    🛞   │Bras D
    ╲    │         │    ╱
     ╲   └─────────┘   ╱
      ╲               ╱
       ⊳             ⊳
    Petit ∅       Grand ∅        ← Conicité inversée G/D
       │               │
    ═══╪═══════════════╪═══      ← Surface dune (inclinée)
       Contact          Contact
       frontside        backside
```

## Sous-composants

### SC-004.1 — Bras structurel (×2)

| Paramètre | Valeur | Notes |
|---|---|---|
| Matériau | Aluminium 7075-T6 ou carbone | Ultra-léger + rigide |
| Longueur | 400-600 mm | Du pivot AR à la roue conique AV |
| Section | Tube profilé ou treillis | Topologie optimisée |
| Masse cible | < 500g par bras | Masse non-suspendue |
| Rigidité | Maximale en torsion et flexion | Pas de jeu latéral |

### SC-004.2 — Pivot arrière (partagé)

| Paramètre | Valeur | Notes |
|---|---|---|
| Axe | Commun avec cantilever (COMP-002) | Roulements indépendants |
| Mouvement | Rotation verticale (débattement) | Course ~20-40° |
| Liaison Pod | Butées réglables | Limitent course min/max |

### SC-004.3 — Roue conique ultra-légère (×2)

| Paramètre | Valeur | Notes |
|---|---|---|
| Type | Roue conique (tronc de cône) | Pas un cylindre classique |
| Petit diamètre (ext) | 30-50 mm | Côté extérieur de la board |
| Grand diamètre (int) | 60-90 mm | Côté intérieur de la board |
| Angle de conicité | 5-15° | À optimiser |
| Matériau | Polyuréthane ou caoutchouc dur | Sur jante alu |
| Masse cible | < 100g par roue | Effet stabilisateur, pas moteur |
| Roulement | Micro roulements étanches | Anti-sable |

### SC-004.4 — Semelle plastique inférieure

| Paramètre | Valeur | Notes |
|---|---|---|
| Matériau | UHMWPE | Identique au Pod |
| Couverture | Face inférieure complète du bras | Continue avec Pod en compression |
| Épaisseur | 1.5-2 mm | Standard snowboard |
| Raccord Pod | Joint souple ou recouvrement | Étanchéité semelle en compression max |

## Mécanique de la roue conique

### Principe de conicité

La roue conique a le **petit diamètre du cône vers l'extérieur** et le **grand diamètre vers l'intérieur** de la board.

```
Vue de face d'une roue conique (bras gauche) :

    Intérieur board          Extérieur board
         │                        │
         ▼                        ▼
    ┌─────────┐              ┌────┐
    │         │              │    │
    │ Grand ∅ │──────────────│Pt ∅│
    │  80mm   │   CÔNE       │40mm│
    │         │              │    │
    └─────────┘              └────┘
```

### Comportement en carve latéral extrême (frontside)

Lors d'un surf de dune latéral extrême :

1. **Carre frontside (intérieur du virage)** :
   - Contact sur le **petit diamètre** du cône
   - Surface de contact réduite → pression élevée → **pénétration contrôlée** dans le sable
   - Angle d'attaque agressif

2. **Carre backside (extérieur du virage)** :
   - Contact sur le **grand diamètre** du cône
   - Surface de contact large → pression répartie → **stabilité**
   - Support étalé pour anti-dérapage

### Répartition des forces

La conicité permet de répartir la force de réaction de l'ensemble de façon **la plus étalée possible** :
- En ligne droite : contact symétrique sur les deux côtés
- En carve : différentiel automatique de pression G/D
- En réception : force d'impact distribuée sur la plus grande surface
- **Effet coussin d'air** : la répartition étalée crée une forme de glisse sur sable dur comparable à un coussin pneumatique

## Mode snowboard (compression maximale)

En compression maximale, les bras de carre se rabattent contre le Pod :

```
Mode normal :                    Mode snowboard :

   Bras G ╲    POD    ╱ Bras D      ╔═══════════════════╗
           ╲          ╱              ║ Bras G + POD +    ║
            ⊳        ⊳              ║    Bras D          ║
                                     ║ SEMELLE UNIQUE     ║
   (écartés, roues au sol)           ╚═══════════════════╝
                                     (contractés, semelle continue)
```

### Contrainte critique de débattement

Le design doit garantir qu'en **compression maximale** :
- Les bras sont parallèles et affleurants au Pod
- Les roues coniques sont rentrées ou alignées
- La semelle plastique (Pod + bras) forme une surface continue
- Aucune arête, gap ou décrochement ne gêne la glisse
- L'ensemble contracté = semelle de snowboard

## Contraintes Fusion360

- **Revolute Joint** : pivot arrière (axe partagé cantilever)
- **As-Built Joint** : si angle variable
- **Contact Set** : semelle bras ↔ semelle Pod (en compression)
- **Interference Analysis** : bras vs Pod sur toute la course
- **Motion Study** : débattement complet → validation mode snowboard
- **Stress Analysis** : bras sous charge latérale de carve

## Fichiers source associés

- `src/gnn_modules/kinematics.py` — Cinématique multi-corps
- `src/gnn_modules/contact.py` — Contact roue conique/sol
- `src/simulation/pulley_coupling.py` — Transfert énergie G/D
