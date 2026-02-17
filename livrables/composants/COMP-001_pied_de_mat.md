# COMP-001 — Pied de mât articulé

## Fonction

Assure la connexion mécanique entre la Board (cantilever + pod + bras de carre) et le pilote.
Contient les 2 lames de ressort compressibles qui stockent l'énergie de compression pour la restitution lors de la détente.

## Rôle dans le système

```
         HARNAIS (COMP-005)
              │
         [Compression poids pilote 80kg = 785N]
              │
    ┌─────────▼─────────┐
    │  PIED DE MÂT      │
    │  ARTICULÉ          │
    │                    │
    │  ┌──Lame G 🌿──┐  │
    │  │              │  │
    │  └──────┬───────┘  │
    │         │          │
    │  ┌──Lame D 🌿──┐  │
    │  │              │  │
    │  └──────┬───────┘  │
    │         │          │
    │    [Articulation]  │
    └─────────┬──────────┘
              │
         CANTILEVER (COMP-002)
```

## Sous-composants

### SC-001.1 — Structure mât

| Paramètre | Valeur | Notes |
|---|---|---|
| Type | Tube articulé | Articulation en partie basse |
| Matériau | Aluminium 7075-T6 ou acier CrMo | À valider par stress analysis |
| Hauteur totale | 400-600 mm | Ajustable selon taille pilote |
| Section | Tube rond ou ovale | Profilé aérodynamique optionnel |
| Articulation basse | Pivot axe transversal | Permet flexion AV/AR |

### SC-001.2 — Lames de ressort (×2)

| Paramètre | Valeur | Notes |
|---|---|---|
| Matériau | Fibre de verre S-glass | E = 55 GPa, densité 2500 kg/m³ |
| Disposition | Symétriques G/D dans le mât | Compression bilatérale |
| Longueur | 400-600 mm | Selon course souhaitée |
| Largeur | 40-60 mm | Nominal 50 mm |
| Épaisseur | 8-14 mm, profil variable (tapered) | Plus épais à l'encastrement |
| Précharge | 785 N (poids pilote au repos) | Stockée au let-off |
| Course compression | 120-180 mm | Draw length total |
| Comportement | Hardening spring (non-linéaire) | Raideur croissante en compression |

### SC-001.3 — Système de came compound (×2)

| Paramètre | Valeur | Notes |
|---|---|---|
| Type | Came excentrique asymétrique | Principe arc compound |
| Rayon | 40 mm | Profil polaire r(θ) |
| Let-off | 65-80% | Force valley / force peak |
| Force peak | ~1200 N | Compression max (réception) |
| Force valley | ~250 N | Maintien au repos |
| Câble | Dyneema/Spectra ∅2.5 mm | Quasi inextensible |

### SC-001.4 — Connectique pilote (haut)

| Paramètre | Valeur | Notes |
|---|---|---|
| Interface | Plaque d'assise + rails | Connexion rapide harnais |
| Mécanisme éjection | Libération par traction | Non attaché type parapente |
| Hauteur point attache | 900-1100 mm du sol | Selon harnais |

### SC-001.5 — Connectique board (bas)

| Paramètre | Valeur | Notes |
|---|---|---|
| Interface | Pivot transversal | Connexion au cantilever |
| Axe | Commun avec axe cantilever arrière | Coaxial |
| Degrés de liberté | 1 rotation (flexion AV/AR) | Verrouillé en torsion |

## Comportement mécanique

### Repos (pilote assis)
- Poids pilote → compression → let-off des cames → **valley** (250N maintien sans effort)
- Énergie stockée dans les lames : ~60-90 J

### Réception d'impact
- Poids + inertie → compression au-delà du valley → **peak** (1200N)
- Lames fléchissent, énergie absorbée progressivement

### Détente / catapulte
- Extension rapide → restitution énergie lames + cames
- Effet catapulte pour décollage ou rebond

## Contraintes Fusion360

- Joints de type **Revolute** pour l'articulation basse
- **Contact set** entre cames et câbles
- **Spring** non-linéaire pour modéliser les lames
- Motion Study nécessaire pour valider courbe F(x)

## Fichiers source associés

- `src/gnn_modules/cam_profile.py` — Optimisation profil came
- `src/simulation/compound_cam.py` — Modèle analytique
- `src/simulation/blade_spring.py` — Modèle lame (à implémenter)
- `config/default_params.yaml` — Paramètres par défaut
