# COMP-003 — Pod (Board / Châssis)

## Fonction

Châssis principal de la planche. Le pilote se tient dessus en stance de snowboarder.
Le Pod intègre l'ouverture centrale pour le passage de la monowheel et la grille de protection aluminium.
Sa face inférieure, combinée avec les bras de carre, forme en compression maximale une semelle de snowboard continue.

## Rôle dans le système

```
    PIED DE MÂT (COMP-001)
         │
         │ fixé sur le Pod
         │
    ┌────▼──────────────────────────────────────┐
    │                  POD                        │
    │                                             │
    │  ┌─────┐    ┌──────────┐    ┌─────┐       │
    │  │Bind │    │ Ouverture│    │Bind │       │
    │  │ AV  │    │ Monowheel│    │ AR  │       │
    │  └─────┘    │  + Grille│    └─────┘       │
    │             │   Alu    │                   │
    │             └──────────┘                   │
    │                                             │
    │  ◄── Axe cantilever + bras carre (AR) ──► │
    │                                             │
    │  [SEMELLE PLASTIQUE INFÉRIEURE]            │
    └─────────────────────────────────────────────┘
```

## Sous-composants

### SC-003.1 — Châssis Pod

| Paramètre | Valeur | Notes |
|---|---|---|
| Forme | Planche type snowboard/mountainboard | Profil bas, aérodynamique |
| Matériau structure | Composite carbone/kevlar ou aluminium | Rigidité + légèreté |
| Longueur | 800-1200 mm | Selon stance pilote |
| Largeur | 250-350 mm | Selon diamètre roue + clearance |
| Épaisseur | 30-50 mm | Section centrale plus épaisse |

### SC-003.2 — Ouverture centrale monowheel

| Paramètre | Valeur | Notes |
|---|---|---|
| Forme | Oblongue (slot) | Permet débattement vertical de la roue |
| Longueur slot | 150-250 mm | Course débattement + clearance |
| Largeur slot | Diamètre roue + 2×20mm marge | Anti-friction |
| Renfort | Cadre aluminium intégré | Rigidité locale |

### SC-003.3 — Grille de protection aluminium

| Paramètre | Valeur | Notes |
|---|---|---|
| Position | Couvre l'ouverture côté dessus | Sous les pieds du pilote |
| Matériau | Aluminium 6061-T6 perforé | Léger, résistant |
| Charge admissible | > 150 kg statique | Poids pilote + impact |
| Aération | Perforations pour évacuer sable/terre | Anti-accumulation |

### SC-003.4 — Bindings (fixations pieds)

| Paramètre | Valeur | Notes |
|---|---|---|
| Type | Straps snowboard ou mountainboard | Dégagement rapide |
| Position AV | Devant la grille/ouverture | Angle ~15-25° |
| Position AR | Derrière la grille/ouverture | Angle ~0-15° |
| Stance width | 450-550 mm | Ajustable |
| Angles | Réglables ±30° | Selon préférence pilote |

### SC-003.5 — Semelle inférieure plastique

| Paramètre | Valeur | Notes |
|---|---|---|
| Matériau | UHMWPE (polyéthylène ultra-haut poids moléculaire) | Même matériau que semelles snowboard |
| Épaisseur | 1.5-2 mm | Standard snowboard |
| Surface | Lisse + structure micro-rainures | Glisse optimale sur sable |
| Couverture | Face inférieure Pod complète | Continue avec semelles bras de carre en compression max |
| Fonction | En compression max → semelle snowboard unifiée | Mode glisse dune |

### SC-003.6 — Points de fixation

| Fixation | Composant | Type |
|---|---|---|
| Avant-centre | Pied de mât (COMP-001) | Platine boulonnée ou rail |
| Arrière | Axe cantilever + bras carre | Paliers/roulements |
| Dessous AV/AR | Semelle plastique | Collée + rivetée |
| Dessus | Bindings pieds | Inserts filetés |

## Mode snowboard (compression maximale)

Concept clé : en compression maximale, le Pod + bras de carre + roue rentrée forment ensemble une **semelle de snowboard continue**.

```
Vue latérale — Mode normal (roulage)

    ╔══════ POD ══════╗
    ║                  ║
    ║        🛞        ║  ← Roue dépasse
    ╚══╗            ╔══╝
       ║  Bras G    ║  Bras D
       ⊳            ⊳      ← Roues coniques (écartées)


Vue latérale — Mode snowboard (compression max)

    ╔══════ POD ══════╗
    ║       🛞        ║  ← Roue rentrée
    ╠══════════════════╣
    ║ SEMELLE CONTINUE ║  ← Pod + bras = surface unique
    ╚══════════════════╝
         ═══════════
          Dune/Sol
```

### Contrainte de design critique

Le débattement entre les bras, le pod et la roue comprimée doit être conçu de telle sorte qu'en **compression maximale** :
- La roue est entièrement rentrée dans l'ouverture du pod
- Les bras de carre sont rabattus contre le pod
- La semelle plastique du pod + des bras forme une **surface unique continue**
- L'ensemble contracté ressemble à la partie inférieure d'une semelle de snowboard
- Permettant de glisser sur la dune comme un vrai snowboard

## Contraintes Fusion360

- **Shell** : modélisation coque pour le châssis
- **Contact Set** : pod ↔ bras de carre (surface de contact en compression)
- **Interference check** : roue vs ouverture sur tout le débattement
- **Section Analysis** : validation semelle continue en compression max
- **Stress Analysis** : grille alu sous charge pilote + impact

## Fichiers source associés

- `src/gnn_modules/structural.py` — Déformation sous charge
- `src/gnn_modules/contact.py` — Contact semelle/sol
