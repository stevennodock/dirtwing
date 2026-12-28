# DirtWing 🪁🛞

**Cantilever monowheel à cames compound avec double lame fibre de verre et couplage kitewing**

> Système mécanique hybride terre/air pour carving sur dune et vol de pente, 
> avec optimisation par réseaux de graphes (GNN) et agent coordinateur IA.

## Concept

Un snowboard/mountainboard monowheel équipé de :
- **2 lames de ressort en fibre de verre** (type échasses urbaines) disposées symétriquement
- **Cames excentriques asymétriques** (principe arc compound) pour let-off du poids pilote
- **Poulie centrale différentielle** couplant les deux lames (transfert d'énergie G/D)
- **2 bras cantilever articulés** reliant le monowheel aux lames
- **Harnais pilote** utilisant le poids (80kg) comme force de compression
- **Kitewing** (aile delta rigide) pour vols de pente et décollage catapulte

## Architecture technique

```
┌─────────────────────────────────────────────────────┐
│                    AGENT COORDINATEUR                │
│         (Claude API + MCP Skills + SpecKit)          │
│  Requête floue → Spec structurée → DAG simulation   │
└──────────────┬──────────────────────┬───────────────┘
               │                      │
    ┌──────────▼──────────┐ ┌────────▼────────────┐
    │   DATA PIPELINE     │ │  OPTIMIZATION LOOP   │
    │  Video → ActionMesh │ │  Optuna / NSGA-II    │
    │  FEM → PyG Graph    │ │  Pareto: mass/energy  │
    │  Capteurs → Calib   │ │         /fatigue      │
    └──────────┬──────────┘ └────────┬────────────┘
               │                      │
    ┌──────────▼──────────────────────▼───────────┐
    │              GNN MODULES (PyG)               │
    │                                              │
    │  gnn_cam_profile    → profil excentrique     │
    │  gnn_structural     → déformation lames      │
    │  gnn_contact        → impact & rebond        │
    │  gnn_kinematics     → cinématique multi-corps│
    │  gnn_aero           → forces kitewing        │
    │  gnn_fatigue        → durée de vie composite │
    └──────────────────────────────────────────────┘
```

## Structure du projet

```
DirtWing/
├── README.md                    # Ce fichier
├── docs/
│   ├── CONVERSATION_CONTEXT.md  # Contexte complet de la conversation initiale
│   ├── ACTIONMESH_ANALYSIS.md   # Analyse du papier ActionMesh (arxiv 2601.16148)
│   ├── SYSTEM_MECHANICS.md      # Mécanique détaillée du système DirtWing
│   └── GNN_WORKFLOW.md          # Workflow PyG/MeshGraphNets
├── specs/
│   ├── dunecantilever_v0.2.json # Spec JSON agent-ready
│   └── scenarios.json           # Scénarios de simulation
├── artifacts/
│   ├── workflow.jsx             # Architecture workflow interactive (React)
│   └── dunecantilever-spec.jsx  # Spec interactive v0.2 (React)
├── src/
│   ├── gnn_modules/             # Modules GNN PyTorch Geometric
│   │   ├── __init__.py
│   │   ├── cam_profile.py       # GNN optimisation profil de came
│   │   ├── structural.py        # GNN déformation lame (MeshGraphNet)
│   │   ├── contact.py           # GNN impact & rebond
│   │   ├── kinematics.py        # GNN cinématique multi-corps
│   │   ├── aero.py              # GNN forces aérodynamiques
│   │   └── fatigue.py           # GNN fatigue composite
│   ├── agent/                   # Agent coordinateur
│   │   ├── __init__.py
│   │   ├── parser.py            # Parseur requête floue → spec
│   │   ├── planner.py           # Planificateur DAG de simulation
│   │   └── router.py            # Router GNN (Mixture of Experts)
│   ├── data_pipeline/           # Acquisition et préparation données
│   │   ├── __init__.py
│   │   ├── video_extraction.py  # Video → mesh animé (ActionMesh pipeline)
│   │   ├── fem_generation.py    # Génération données FEM (FEniCS)
│   │   └── mesh_to_graph.py     # Mesh → PyG Graph Data
│   └── simulation/              # Simulation et optimisation
│       ├── __init__.py
│       ├── compound_cam.py      # Modèle mécanique came compound
│       ├── blade_spring.py      # Modèle lame fibre de verre
│       ├── pulley_coupling.py   # Modèle poulie différentielle
│       └── optimizer.py         # Boucle optimisation multi-objectif
├── config/
│   ├── default_params.yaml      # Paramètres par défaut du système
│   └── gnn_config.yaml          # Configuration des modules GNN
├── scripts/
│   ├── setup.sh                 # Installation des dépendances
│   └── train_gnn.py             # Script d'entraînement GNN
├── requirements.txt             # Dépendances Python
└── pyproject.toml               # Configuration projet Python
```

## Démarrage rapide

```bash
# Cloner et installer
cd DirtWing
chmod +x scripts/setup.sh
./scripts/setup.sh

# Ou manuellement
pip install -r requirements.txt
```

## Références

- **ActionMesh** : [arxiv.org/abs/2601.16148](https://arxiv.org/abs/2601.16148) — Animated 3D Mesh Generation with Temporal 3D Diffusion
- **MeshGraphNets** : [github.com/google-deepmind/deepmind-research/tree/master/meshgraphnets](https://github.com/google-deepmind/deepmind-research/tree/master/meshgraphnets)
- **MeshGraphNets PyTorch** : [github.com/echowve/meshGraphNets_pytorch](https://github.com/echowve/meshGraphNets_pytorch)
- **TripoSG** : Image-to-3D backbone utilisé par ActionMesh
- **PyTorch Geometric** : [pyg.org](https://pyg.org/)

## Contexte

Ce projet est issu d'une session de design avec Claude (Anthropic), partant de l'analyse du papier ActionMesh et évoluant vers la conception d'un système mécanique complet avec pipeline de simulation par GNN. Voir `docs/CONVERSATION_CONTEXT.md` pour le contexte détaillé.

## Licence

Licence Éphénotype 0.4 (`LicenseRef-Ephenotype-0.4`), à compter de la première version scellée `ephen-v0.12.0`. Voir `NOTICE-EPHENOTYPE.md`.

Projet en phase de conception : aucun essai physique n'a été fait.
