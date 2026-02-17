# COMP-004 — Bras de carre (×2)

## Fonction

Connectés au châssis arrière (COMP-003) sur le même axe que le cantilever.
Stabilisent l'ensemble en restituant sur chaque carre l'énergie de tension du système.
Structure ultra-légère et rigide avec à l'extrémité avant une roue conique ultra-légère servant de stabilisateur.

**Plateformes de marche latérales** : dans l'architecture châssis ouvert, les bras ont une section élargie à 120mm dans la zone de marche, offrant une surface d'appui pour la montée/descente du pilote et la navigation pied hors binding.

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

### SC-004.1 — Bras structurel (×2) — section variable

| Paramètre | Valeur | Notes |
|---|---|---|
| Matériau | Aluminium 7075-T6 ou carbone | Ultra-léger + rigide |
| Longueur | **1799 mm** | Du pivot AR (-800mm) à la roue conique AV (+995mm) |
| Section | **Variable** selon zone | Voir profil ci-dessous |
| Masse cible | < 700g par bras | Masse non-suspendue (bras 1799mm) |
| Rigidité | Maximale en torsion et flexion | Pas de jeu latéral |

#### Profil de section variable

```
Vue de dessus — Bras gauche (symétrique pour le droit) :

   ◄── AV (cône)                                    AR (pivot) ──►

   ⊳─────╲                                          ╱─────[⊕]
          ╲           Zone marche                   ╱
    ~40mm  ╲    ◄──── 120mm ────►                  ╱  ~40-60mm
            ╲═══════════════════════════════════════╱
             Zone cône    Zone marche       Zone pivot
             rétrécie     (plateforme)      (liaison châssis)
```

| Zone | Largeur | Longueur | Fonction |
|---|---|---|---|
| **Zone pivot** (AR) | 40-60 mm | ~200 mm | Liaison au châssis AR, concentre les efforts |
| **Zone marche** (centre) | **120 mm** | ~400 mm | Plateforme de marche, grip EVA |
| **Zone cône** (AV) | ~40 mm rétréci | ~200 mm | Transition vers roue conique, allégé |
| **Transitions** | Progressives (spline) | ~100 mm chaque | Raccords sans concentration de contraintes |

### SC-004.2 — Pivot arrière (partagé)

| Paramètre | Valeur | Notes |
|---|---|---|
| Axe | Commun avec cantilever (COMP-002) à **X = -800 mm** | Roulements indépendants |
| Mouvement | Rotation verticale (débattement) | Course ~20-40° |
| Liaison Pod | Butées réglables | Limitent course min/max |

### SC-004.3 — Roue conique ultra-légère (×2)

| Paramètre | Valeur | Notes |
|---|---|---|
| Type | Roue conique (tronc de cône) | Pas un cylindre classique |
| Petit diamètre (ext) | **42 mm** | Côté extérieur de la board |
| Grand diamètre (int) | **85 mm** | Côté intérieur de la board (diam total validé) |
| Angle de conicité | **~10°** | arctan((85-42)/(2×35)) |
| Matériau | Polyuréthane ou caoutchouc dur | Sur jante alu |
| Masse cible | < 100g par roue | Effet stabilisateur, pas moteur |
| Roulement | Micro roulements étanches | Anti-sable |

### SC-004.4 — Semelle plastique inférieure

| Paramètre | Valeur | Notes |
|---|---|---|
| Matériau | UHMWPE | Identique au châssis AR |
| Couverture | Face inférieure complète du bras | Continue avec châssis + grille en compression |
| Épaisseur | 1.5-2 mm | Standard snowboard |
| Raccord châssis | Joint souple ou recouvrement | Étanchéité semelle en compression max |

### SC-004.5 — Surface de marche (plateforme)

Surface antidérapante sur la zone élargie (120mm) des bras, servant de plateforme de marche
pour la montée/descente et la navigation hors binding.

| Paramètre | Valeur | Notes |
|---|---|---|
| Revêtement | **Grip EVA** (mousse éthylène-acétate de vinyle) | Antidérapant, confortable, léger |
| Zone utile | **~400 mm** de long × **120 mm** de large | Zone marche (section élargie) |
| Épaisseur grip | 3-5 mm | Collé sur la surface alu |
| Charge admissible | **785 N** (poids pilote 80kg) | Appui monopodal complet |
| Drainage | Rainures longitudinales | Évacuation sable et eau |
| Texture | Diamant ou gaufré | Accroche semelle de chaussure |

### SC-004.6 — Géométrie de cisaillement (interface étrave)

Bord interne du bras, biseauté pour créer un effet cisaille avec la grille structurelle (COMP-006, SC-006.5)
lorsque les bras se rapprochent de la grille en compression.

| Paramètre | Valeur | Notes |
|---|---|---|
| Bord interne | **Biseauté 45°** sur 2mm | Angle complémentaire au biseau de la grille |
| Jeu nominal | **3 mm** avec l'étrave en compression max | Empêche contact métal-métal |
| Plage jeu | 2-5 mm | Tolérance sur le débattement |
| Angle cisaillement | **Complémentaire à l'étrave (~20°)** | Les bords se croisent comme des ciseaux |
| Zone active | ~200 mm | De la zone roue vers l'étrave |
| Effet | Coupe branches/herbes ∅ < 15mm | Passif, par le mouvement de compression |

```
Vue de dessus — Cisaillement bras G vs étrave :

            Étrave (COMP-006)
                ╱
              ╱  ←3mm→  ┃  Bras G (COMP-004)
            ╱            ┃
          ╱    Biseau     ┃  Biseau
        ╱     grille 45°  ┃  bras 45°
      ╱                   ┃
               Compression →→→  Les 2 biseaux se rapprochent
                                = effet cisaille
```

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
    │  85mm   │   CÔNE       │42mm│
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

En compression maximale, les bras de carre se rabattent contre la grille structurelle et le châssis AR :

```
Mode normal (châssis ouvert) :       Mode snowboard (compression max) :

       ╱╲ Étrave                           ╱╲
     ╱    ╲                              ╱    ╲
   ╱ GRILLE ╲                         ╱════════╲
  ┃    🛞     ┃                       ╠══════════╣
  ┃           ┃                       ║ SEMELLE  ║
  ┃━CHÂSSIS━━━┃                       ║ CONTINUE ║
 Bras G    Bras D   ← Écartés        ╚══════════╝
   ⊳          ⊳     cônes au sol     (bras rabattus contre grille+châssis)
```

### Contrainte critique de débattement

Le design doit garantir qu'en **compression maximale** :
- Les bras sont rabattus contre la grille structurelle (COMP-006) et le châssis AR (COMP-003)
- Le jeu bras/grille est de **3mm** (géométrie cisaillement SC-004.6)
- Les roues coniques sont rentrées ou alignées
- La semelle plastique (grille + châssis + bras) forme une surface continue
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
