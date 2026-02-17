# Workflow GNN pour DirtWing

## Pipeline complet

```
Vidéo / FEM / Capteurs
    ↓
Mesh-to-Graph (PyG)
    ↓
GNN Modules spécialisés (MeshGraphNets)
    ↓
Agent coordinateur (Claude API + MCP)
    ↓
Optimisation multi-objectif
    ↓
Design + CAO + Animation
```

## 1. Acquisition des données d'entraînement

### Source vidéo (ActionMesh pipeline)
```
Vidéo slow-motion → SAM2 (segmentation) → TripoSG (image-to-3D)
→ Temporal 3D Diffusion → Temporal 3D Autoencoder
→ Mesh animé à topologie constante {(V_k, F)}
```

### Source FEM (données synthétiques)
```
Gmsh (maillage) → FEniCS/CalculiX (solveur FEM)
→ Balayage paramétrique (raideur, épaisseur, force)
→ Trajectoires {positions, contraintes, déformations}
```

### Source capteurs (calibration)
```
IMU + jauges de contrainte + accéléromètres
→ Séries temporelles synchronisées
→ Corrélation avec données vidéo
```

## 2. Construction du graphe PyG

### Mesh → Graph
```python
import torch
from torch_geometric.data import Data

# Conversion mesh → graphe
def mesh_to_pyg_graph(vertices, faces, velocities, materials):
    # Nœuds = vertices du mesh
    # Arêtes = arêtes du mesh + world edges (contact, harnais)
    edge_index = faces_to_edges(faces)  # [2, E]
    
    # Features des nœuds
    x = torch.cat([
        vertices,           # position (x,y,z)
        velocities,         # vitesse (vx,vy,vz)  
        normals,            # normales (nx,ny,nz)
        materials,          # type matériau (one-hot)
        thickness,          # épaisseur locale
    ], dim=-1)  # [N, D_node]
    
    # Features des arêtes
    edge_attr = torch.cat([
        relative_pos,       # Δx, Δy, Δz
        distances,          # distance euclidienne
        rest_lengths,       # longueur au repos
        edge_types,         # rigide/élastique/pivot
        stiffness,          # raideur locale
    ], dim=-1)  # [E, D_edge]
    
    return Data(x=x, edge_index=edge_index, edge_attr=edge_attr)
```

### Graphe multi-échelle
```
Fin (~5000 nœuds)  ← mesh FEM complet
    ↓ pooling
Moyen (~500 nœuds) ← mesh simplifié  
    ↓ pooling
Grossier (~10 nœuds) ← graphe cinématique (articulations)
```

## 3. Modules GNN

### gnn_cam_profile — Optimisation profil de came

**Entrée** : Profil polaire r(θ), paramètres de lame  
**Sortie** : Courbe F(x) résultante  
**Entraînement** : Simulations analytiques came + lame  
**Objectif** : Trouver r(θ) pour F(x) cible (let-off 65-80%)

### gnn_structural — Déformation lame (MeshGraphNet)

**Entrée** : État du mesh lame à t, forces appliquées  
**Sortie** : Déformation Δvertex à t+1, contraintes von Mises  
**Entraînement** : Données FEniCS (flexion grande amplitude)  
**Architecture** : MeshGraphNet (encode-process-decode)

### gnn_contact — Impact & rebond

**Entrée** : Positions roue + sol, vitesse d'approche  
**Sortie** : Forces de contact, coefficient de restitution  
**Entraînement** : Simulations d'impact avec rebond  
**Spécificité** : Gestion de l'activation/désactivation du contact

### gnn_kinematics — Cinématique multi-corps

**Entrée** : État du graphe grossier (articulations)  
**Sortie** : Trajectoire cinématique globale  
**Architecture** : Neural ODE + GNN sur graphe grossier  
**Contraintes** : Liaisons mécaniques (pivots, longueurs fixes)

### gnn_aero — Forces kitewing

**Entrée** : Angle d'attaque, vitesse, configuration aile  
**Sortie** : Forces de portance/traînée  
**Entraînement** : Données XFOIL/OpenFOAM (profil aile delta)  
**Note** : Surrogate model, pas CFD complet

### gnn_fatigue — Durée de vie composite

**Entrée** : Historique de contraintes sur la lame  
**Sortie** : Accumulation de dommage, zones critiques  
**Entraînement** : Courbes S-N de composites fibre de verre  
**Application** : Estimation durée de vie après N cycles

## 4. Agent coordinateur

### Parsing de requête floue
```
Requête naturelle → Claude API → Spec structurée JSON
```

### Planification DAG
```python
# Exemple pour "réception vol de pente"
dag = {
    "gnn_aero": {"inputs": ["wing_config", "velocity"], "next": "gnn_contact"},
    "gnn_contact": {"inputs": ["aero_forces", "landing_velocity"], "next": "gnn_cam_profile"},
    "gnn_cam_profile": {"inputs": ["contact_forces"], "next": "gnn_structural"},
    "gnn_structural": {"inputs": ["cam_forces"], "next": "gnn_kinematics"},
    "gnn_kinematics": {"inputs": ["deformations"], "output": True}
}
```

### Routage Mixture-of-Experts
Chaque GNN a un score de pertinence calculé par le routeur. Seuls les modules pertinents sont activés pour une requête donnée.

## 5. Optimisation

### Variables
- Profil de came r(θ)
- Épaisseur variable lame e(l)
- Ratio poulie
- Géométrie bras (topologie)
- Point d'attache harnais

### Objectifs (Pareto)
1. Minimiser masse totale
2. Maximiser énergie de rebond
3. Maximiser durée de vie fatigue

### Méthode
Optuna avec NSGA-II, utilisant la chaîne GNN comme évaluateur rapide (~100ms vs ~10min FEM).

## Références MeshGraphNets

- **Officiel DeepMind** : https://github.com/google-deepmind/deepmind-research/tree/master/meshgraphnets
- **Port PyTorch/PyG** : https://github.com/echowve/meshGraphNets_pytorch
- **Port PyTorch alternatif** : https://github.com/wwMark/meshgraphnets
- **Papier** : Pfaff et al., "Learning Mesh-Based Simulation with Graph Networks", ICLR 2021
