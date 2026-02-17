# CLAUDE.md — DirtWing Project

## Projet

**DirtWing** — Cantilever monowheel à cames compound avec double lame fibre de verre et couplage kitewing.
Système mécanique hybride terre/air pour carving sur dune et vol de pente, avec optimisation par réseaux de graphes (GNN) et agent coordinateur IA.

## Objectifs

1. **Concevoir** un monowheel à suspension compound bow (let-off 65-80%) capable d'absorber les impacts d'atterrissage et de restituer l'énergie en catapulte
2. **Simuler** le système complet (mécanique, aéro, fatigue) via un pipeline GNN (MeshGraphNets / PyTorch Geometric)
3. **Optimiser** les géométries critiques (profil came, épaisseur lame, ratio poulie) par optimisation multi-objectif Pareto (NSGA-II)
4. **Coordonner** le tout par un agent IA (Claude API) capable de transformer une requête floue en chaîne de simulation

## Stack technique

- **Langage** : Python 3.10+
- **DL** : PyTorch 2.2+ / PyTorch Geometric 2.5+
- **FEM** : FEniCS-dolfinx 0.8+ / Gmsh 4.12+
- **Optim** : Optuna 3.5+ / pymoo 0.6.1 (NSGA-II)
- **Agent** : Anthropic Claude API 0.40+
- **Vision** : SAM2 / ActionMesh pipeline
- **CAD** : CadQuery 2.4+

---

## Specs — SpecKit

### SPEC-001 : Système de cames compound

| Champ | Valeur |
|---|---|
| **ID** | `cam_system` |
| **Type** | Came excentrique asymétrique (principe arc compound) |
| **Let-off** | 65-80% (cible 75%) |
| **Force peak** | ~1200 N |
| **Force valley** | ~250 N |
| **Draw length** | 120-180 mm |
| **Rayon came** | 40 mm |
| **Câble** | Dyneema/Spectra, diamètre 2.5 mm |
| **Profil** | Polaire r(θ), 64 points de discrétisation |
| **Variable d'optimisation** | Profil r(θ) → courbe F(x) cible |
| **Modèle** | `F_pilote(x) = F_lame(x) × (r_eff(θ(x)) / r_câble)` |
| **GNN** | `gnn_cam_profile` |
| **Fichiers** | `src/gnn_modules/cam_profile.py`, `src/simulation/compound_cam.py` |
| **Statut** | 60% — modèle analytique fonctionnel, GNN non implémenté |

### SPEC-002 : Double lame fibre de verre

| Champ | Valeur |
|---|---|
| **ID** | `blades` |
| **Quantité** | 2 (symétriques : toeside + heelside) |
| **Matériau** | Fibre de verre S-glass (E = 55 GPa, densité 2500 kg/m³) |
| **Longueur** | 400-600 mm (nominal 500 mm) |
| **Largeur** | 40-60 mm (nominal 50 mm) |
| **Épaisseur** | 8-14 mm, profil variable (tapered) |
| **Précharge** | 785 N (poids pilote 80 kg stocké au let-off) |
| **Comportement** | Hardening spring, non-linéaire en grande flexion |
| **Variable d'optimisation** | Profil épaisseur e(l) le long de la lame |
| **GNN** | `gnn_structural` (MeshGraphNet) |
| **Fichier** | `src/simulation/blade_spring.py` |
| **Statut** | 0% — stub |

### SPEC-003 : Poulie centrale différentielle

| Champ | Valeur |
|---|---|
| **ID** | `central_pulley` |
| **Fonction** | Redistribution bilatérale d'énergie entre lames G/D |
| **Diamètre** | 60-80 mm (nominal 70 mm) |
| **Câble** | Dyneema/Spectra |
| **Friction** | < 0.02 |
| **Ratio transfert** | 1:1 (ajustable 0.8-1.2) |
| **Effet** | ABS mécanique passif — anti-verrouillage en carving |
| **Variable d'optimisation** | Ratio transfert pour carving fluide |
| **Fichier** | `src/simulation/pulley_coupling.py` |
| **Statut** | 0% — stub |

### SPEC-004 : Bras cantilever

| Champ | Valeur |
|---|---|
| **ID** | `cantilever_arms` |
| **Quantité** | 2 (symétriques bilatéraux) |
| **Matériau** | Aluminium 7075-T6 (yield 503 MPa) ou Titane Grade 5 |
| **Longueur** | 150-200 mm (nominal 180 mm) |
| **Section** | Tube rectangulaire 30×15 mm |
| **Articulations** | 3 pivots : sup (deck), inf (axe roue), attache lame (mid) |
| **Roulements** | Needle bearings |
| **Variable d'optimisation** | Topologie — masse min / rigidité max |
| **Fichier** | (pas de fichier dédié) |
| **Statut** | 0% |

### SPEC-005 : Monowheel

| Champ | Valeur |
|---|---|
| **ID** | `wheel` |
| **Type** | Monowheel pneumatique central |
| **Diamètre** | 200-300 mm (nominal 250 mm) |
| **Pneu** | Pneumatic knobby |
| **Pression** | 2.5 bar |
| **Raideur contact** | 200 N/mm |
| **GNN** | `gnn_contact` (impact & rebond) |
| **Fichier** | `src/gnn_modules/contact.py` |
| **Statut** | 0% — stub |

### SPEC-006 : Couplage pilote / harnais

| Champ | Valeur |
|---|---|
| **ID** | `pilot_coupling` |
| **Harnais** | Seat harness kitesurf |
| **Masse pilote** | 80 kg → 785 N |
| **Hauteur attache** | 900-1100 mm |
| **Utilisation poids** | Compression via let-off des cames |
| **Connexion kitewing** | Spreader bar |
| **Variable d'optimisation** | Hauteur et angle du point d'attache |
| **Statut** | 0% |

### SPEC-007 : Kitewing (aile delta rigide)

| Champ | Valeur |
|---|---|
| **ID** | `kitewing` |
| **Type** | Aile delta rigide carbone/aluminium |
| **Surface** | 3-5 m² (nominal 4 m²) |
| **CL cruise** | 0.8-1.2 (nominal 1.0) |
| **CD cruise** | 0.08 |
| **Masse** | 3.5 kg |
| **Plage vitesse** | 20-60 km/h |
| **Fonction** | 3e ressort aérodynamique |
| **GNN** | `gnn_aero` (surrogate model XFOIL/OpenFOAM) |
| **Fichier** | `src/gnn_modules/aero.py` |
| **Statut** | 0% — stub |

### SPEC-008 : GNN Structural (MeshGraphNet)

| Champ | Valeur |
|---|---|
| **ID** | `gnn_structural` |
| **Architecture** | MeshGraphNet (encode-process-decode) |
| **Entrée** | État mesh lame à t, forces appliquées |
| **Sortie** | Déformation Δvertex à t+1, contraintes von Mises |
| **Données** | FEniCS — flexion grande amplitude lame FdV |
| **Message passing** | 15 steps |
| **Latent dim** | 128 |
| **Edge dim** | 32, Node dim 64 |
| **Fichier** | `src/gnn_modules/structural.py` |
| **Statut** | 0% — stub |

### SPEC-009 : GNN Kinematics (Neural ODE + GNN)

| Champ | Valeur |
|---|---|
| **ID** | `gnn_kinematics` |
| **Architecture** | Neural ODE + GNN sur graphe grossier (~10 nœuds) |
| **Entrée** | États articulaires, forces externes |
| **Sortie** | Trajectoire cinématique, réactions articulaires |
| **Contraintes** | Liaisons mécaniques (pivots, longueurs fixes) |
| **Fichier** | `src/gnn_modules/kinematics.py` |
| **Statut** | 0% — stub |

### SPEC-010 : GNN Fatigue composite

| Champ | Valeur |
|---|---|
| **ID** | `gnn_fatigue` |
| **Entrée** | Historique contraintes, propriétés matériau |
| **Sortie** | Accumulation dommage, zones critiques, durée de vie restante |
| **Données** | Courbes S-N composites fibre de verre |
| **Fichier** | `src/gnn_modules/fatigue.py` |
| **Statut** | 0% — stub |

### SPEC-011 : Data Pipeline — Mesh to Graph

| Champ | Valeur |
|---|---|
| **ID** | `mesh_to_graph` |
| **Fonction** | Conversion mesh FEM/ActionMesh → PyG Data |
| **Features nœuds** | position, vitesse, normales, matériau (one-hot), épaisseur |
| **Features arêtes** | position relative, distance, longueur repos, type, raideur |
| **Multi-échelle** | Fin (~5000) → Moyen (~500) → Grossier (~10 nœuds) |
| **Fichier** | `src/data_pipeline/mesh_to_graph.py` |
| **Statut** | 85% — fonctionnel |

### SPEC-012 : Data Pipeline — FEM Generation

| Champ | Valeur |
|---|---|
| **ID** | `fem_generation` |
| **Outils** | Gmsh (maillage) → FEniCS-dolfinx (solveur) |
| **Données** | Balayage paramétrique (raideur, épaisseur, force) |
| **Sortie** | Trajectoires {positions, contraintes, déformations} |
| **Fichier** | `src/data_pipeline/fem_generation.py` |
| **Statut** | 0% — stub |

### SPEC-013 : Data Pipeline — Video Extraction (ActionMesh)

| Champ | Valeur |
|---|---|
| **ID** | `video_extraction` |
| **Pipeline** | Vidéo slow-mo → SAM2 → TripoSG → Temporal 3D Diffusion → Mesh animé |
| **Sortie** | Mesh à topologie constante {(V_k, F)} pour k = 1..T |
| **Fichier** | `src/data_pipeline/video_extraction.py` |
| **Statut** | 0% — stub |

### SPEC-014 : Agent Coordinateur

| Champ | Valeur |
|---|---|
| **ID** | `agent` |
| **Parser** | Requête floue → Claude API → Spec JSON structurée |
| **Planner** | Spec → DAG de simulation (chaîne GNN ordonnée) |
| **Router** | Mixture-of-Experts — score pertinence par GNN module |
| **Fichiers** | `src/agent/parser.py`, `planner.py`, `router.py` |
| **Statut** | 0% — stubs |

### SPEC-015 : Optimisation multi-objectif

| Champ | Valeur |
|---|---|
| **ID** | `optimizer` |
| **Méthode** | NSGA-II via Optuna + pymoo |
| **Trials** | 500 |
| **Objectifs Pareto** | min masse, max énergie rebond, max durée vie fatigue |
| **Contraintes** | stress < 400 MPa, let-off > 60%, masse totale < 8 kg |
| **Variables** | r(θ), e(l), ratio poulie, géométrie bras, point attache |
| **Évaluateur** | Chaîne GNN (~100ms vs ~10min FEM) |
| **Fichier** | `src/simulation/optimizer.py` |
| **Statut** | 0% — stub |

### SPEC-016 : Scénarios de simulation (chaînes GNN)

| Scénario | Chaîne GNN | Priorité |
|---|---|---|
| Réception vol de pente | `gnn_aero → gnn_contact → gnn_cam_profile → gnn_structural → gnn_kinematics` | PRIMARY |
| Carving frontside dune | `gnn_kinematics → gnn_cam_profile → gnn_structural → gnn_contact` | SECONDARY |
| Décollage catapulte | `gnn_cam_profile → gnn_structural → gnn_kinematics → gnn_aero` | TERTIARY |

---

## Conventions de travail

### Logging des sessions Claude Code

**OBLIGATOIRE** : À chaque nouvelle session Claude Code, créer un fichier de log :

```
docs/CONVERSATION_CONTEXT_{YYYYMMDD_HHMM}.md
```

- Logger **chaque échange** (question utilisateur + réponse Claude résumée)
- Numéroter les échanges séquentiellement (`## Échange N`)
- Séparer chaque échange par `---`
- Le fichier sert de traçabilité complète du projet pour la postérité
- Une session = un fichier. Nouveau fichier à chaque nouvelle session.

### Structure du log

```markdown
# DirtWing — Session de travail {date} {heure}

> Log automatique des échanges Claude Code pour traçabilité projet.

---

## Échange 1 — {titre court}

**User:**
> {question}

**Claude:**
{résumé de la réponse et actions effectuées}

---
```

### Conventions code

- Langue du code : anglais (noms de variables, fonctions, classes)
- Langue des commentaires et docs : français
- Config : YAML pour paramètres, JSON pour specs agent-ready
- Tests : pytest
- Formatage : black + ruff
