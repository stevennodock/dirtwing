# DirtWing — Nomenclature des composants

> 4 assemblages principaux + 1 futur (kitewing adapter)

```
                          🪁 [FUTUR] Kitewing Adapter
                              |
                         [Spreader Bar]
                              |
              ┌───────── HARNAIS PILOTE (COMP-004) ──────────┐
              │          Assise éjectable                      │
              │               |                                │
              │     PIED DE MÂT ARTICULÉ (COMP-001)           │
              │      ┌── Lame G 🌿 ──┤── Lame D 🌿 ──┐       │
              │      │    Ressorts compression/détente │       │
              │      └────────┬───────────────────────┘       │
              │               |                                │
              │         CANTILEVER (COMP-002)                  │
              │          [Axe rotation arrière]                │
              │               |                                │
              │     ┌─── POD / BOARD (COMP-003) ───┐          │
              │     │  [Pied AV]  🛞  [Pied AR]    │          │
              │     │         Grille alu             │          │
              │     └────────────────────────────────┘          │
              │               |                                │
              │    BRAS DE CARRE G ◄──┤──► BRAS DE CARRE D    │
              │         (COMP-004b)                            │
              │     ⊳ roue conique    ⊳ roue conique           │
              └────────────────────────────────────────────────┘
                    ═══════════════════════════════════
                              Dune / Sol
```

## Liste des composants

| ID | Composant | Description | Priorité |
|---|---|---|---|
| COMP-001 | Pied de mât articulé | Connexion board↔pilote, 2 lames ressort, stockage énergie | CRITIQUE |
| COMP-002 | Cantilever + Monowheel | Suspension monowheel, axe arrière, compression pied de mât | CRITIQUE |
| COMP-003 | Pod (Board) | Châssis planche, ouverture roue, grille alu, semelle plastique | CRITIQUE |
| COMP-004 | Bras de carre (×2) | Stabilisation latérale, roues coniques, semelle snowboard | CRITIQUE |
| COMP-005 | Harnais pilote | Assise éjectable, compression pied de mât par poids pilote | HAUTE |
| COMP-006 | Kitewing Adapter [FUTUR] | Connexion aile delta/kite, compression vol au près | DIFFÉRÉ |

## Assemblages

| ID | Assemblage | Composants | Livrable Fusion360 |
|---|---|---|---|
| ASSY-001 | Suspension centrale | COMP-001 + COMP-002 + COMP-003 | Assembly + Motion Study |
| ASSY-002 | Stabilisation latérale | COMP-003 + COMP-004 (×2) | Assembly + Stress Analysis |
| ASSY-003 | Interface pilote | COMP-001 + COMP-005 | Assembly + Ergonomie |
| ASSY-004 | DirtWing complet | Tous | Master Assembly |
| ASSY-005 | Mode snowboard (compression max) | Tous en position contractée | Assembly + validation semelle |
