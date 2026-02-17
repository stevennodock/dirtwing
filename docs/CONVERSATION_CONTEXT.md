# Contexte de conversation — DirtWing

## Origine

Session Claude du 17 février 2026. Partant de l'analyse du papier ActionMesh (arxiv 2601.16148), la conversation a évolué organiquement vers la conception d'un système mécanique innovant avec simulation par GNN.

## Fil de la conversation

### 1. Analyse d'ActionMesh

**Papier** : "ActionMesh: Animated 3D Mesh Generation with Temporal 3D Diffusion"  
**Auteurs** : Remy Sabathier (Meta Reality Labs), David Novotny (SpAItial), Niloy J. Mitra (UCL), Tom Monnier (Meta Reality Labs)  
**Date** : Janvier 2026

**Contribution clé** : Modèle génératif feed-forward produisant des maillages 3D animés (topology-consistent, rig-free) en ~3 minutes.

**Architecture en 2 stages** :
- **Stage I — Temporal 3D Diffusion** : Extension d'un modèle de diffusion 3D pré-entraîné (TripoSG) avec "inflated attention" (self-attention cross-frame) et rotary positional embeddings temporels. Supporte la génération masquée (certains latents fixés).
- **Stage II — Temporal 3D Autoencoder** : Convertit la séquence de meshes indépendants en champs de déformation d'un mesh de référence. Topologie constante → texturing et retargeting triviaux.

**Résultats** : +21% CD-3D, +46% CD-4D, +45% CD-Motion vs SOTA, speedup 10×.

### 2. Workflow vidéo → physique du mouvement

Discussion sur comment créer un pipeline complet :
1. Extraction 4D depuis vidéo (ActionMesh)
2. Estimation des grandeurs physiques (cinématique, propriétés matérielles)
3. Apprentissage d'un prior de physique (PINN, Neural ODE, Hamiltonian Networks)
4. Modèle de simulation dédié (encodeur géométrique + dynamique latente + décodeur déformation)
5. Boucle d'entraînement (auto-supervisé sur reconstructions 4D)

### 3. PyTorch Geometric pour simulation mécanique

**Question** : PyG est-il adapté pour simuler un cantilever de moto ?

**Réponse** : 
- Pour la cinématique multi-corps (1-3 DDL) → **Non**, sur-ingénierie. Utiliser Lagrangien + Neural ODE.
- Pour les déformations FEM du mesh → **Oui**, c'est exactement le domaine de MeshGraphNets.
- Pour l'amortisseur non-linéaire → MLP simple ou PINN 1D suffit.

**Recommandation** : Modélisation Lagrangienne + Neural ODE pour amortisseur + PyG uniquement pour le surrogate FEM.

### 4. MeshGraphNets open source

- **Code officiel** : `google-deepmind/deepmind-research/tree/master/meshgraphnets` (TensorFlow, Python 3.6)
- **Port PyTorch/PyG** : `echowve/meshGraphNets_pytorch` (recommandé pour projet neuf)
- **Alternative** : `wwMark/meshgraphnets` (PyTorch, avec extensions attention/ripple)
- ~10 implémentations communautaires sur Papers with Code

### 5. Conception du système DirtWing

Évolution vers un système mécanique complet :

**v0.1** : Cantilever monowheel basique avec lame fibre de verre + kitewing

**v0.2** (actuelle) : Ajout du système de cames compound (arc à poulies), double lame symétrique, poulie centrale différentielle, couplage harnais-pilote.

**Innovations mécaniques clés** :
- **Cames compound** : Let-off 65-80% pour stocker le poids pilote sans effort
- **Poulie différentielle** : Transfert d'énergie G/D pour carving asymétrique
- **Anti-verrouillage passif** : Compression max frontside + détente flat backside
- **Catapulte** : Restitution explosive de l'énergie stockée pour le take-off

### 6. Architecture agent coordinateur

Pipeline complet pour transformer une requête floue en simulation :
1. **Parseur LLM** (Claude API) : requête naturelle → spec structurée
2. **Planificateur** : spec → DAG de tâches de simulation
3. **Router GNN** (Mixture of Experts) : sélection dynamique des modules
4. **Chaîne GNN** : exécution séquentielle des modules spécialisés
5. **Optimiseur** : boucle Optuna/NSGA-II sur les paramètres de design
6. **Synthèse** : rapport + animation + fichiers CAO

## Technologies identifiées

| Composant | Technologie | Rôle |
|-----------|-------------|------|
| Reconstruction 4D | ActionMesh / TripoSG | Vidéo → mesh animé |
| Segmentation | SAM2 | Extraction foreground vidéo |
| Suivi optique | CoTracker / RAFT | Trajectoires 2D |
| GNN framework | PyTorch Geometric | Message passing sur graphes |
| GNN architecture | MeshGraphNets (port PyTorch) | Simulation mesh-based |
| Solveur FEM | FEniCS / CalculiX | Génération données entraînement |
| Maillage | Gmsh | Génération maillages FEM |
| Neural ODE | torchdiffeq | Intégration dynamique |
| Optimisation | Optuna / NSGA-II | Multi-objectif |
| Agent | Claude API + MCP | Orchestration |
| CAO | CadQuery / FreeCAD | Export STEP/STL |
| Visualisation | Three.js / ParaView / Blender | Animation 3D |

## Prochaines étapes identifiées

1. Implémenter le modèle mécanique de la came compound (courbe F(x) avec let-off)
2. Créer le pipeline FEniCS pour la lame fibre de verre (données d'entraînement)
3. Adapter MeshGraphNets PyTorch pour la déformation de la lame
4. Implémenter le couplage poulie différentielle
5. Construire l'agent coordinateur avec MCP Skills (lien avec ephemEphen)
6. Boucle d'optimisation multi-objectif du profil de came
