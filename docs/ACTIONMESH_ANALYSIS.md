# Analyse : ActionMesh (arxiv 2601.16148)

**Titre** : ActionMesh: Animated 3D Mesh Generation with Temporal 3D Diffusion  
**Auteurs** : Remy Sabathier¹³, David Novotny², Niloy J. Mitra³, Tom Monnier¹  
¹Meta Reality Labs, ²SpAItial, ³University College London  
**Date** : Janvier 2026  
**Lien** : https://arxiv.org/abs/2601.16148  
**Page projet** : https://remysabathier.github.io/actionmesh/

## Problème

Générer des maillages 3D animés (topology-consistent) à partir de vidéo monoculaire. Les approches existantes souffrent de :
1. Setups limités (catégories spécifiques, modalité d'entrée fixe)
2. Optimisation longue (30-45 min par scène)
3. Qualité insuffisante pour la production

## Insight clé

Ajouter un **axe temporel** aux modèles de diffusion 3D existants avec des modifications minimales → "temporal 3D diffusion". Appliquer un image-to-3D frame par frame produit des incohérences sévères (orientations, flickering géométrique).

## Architecture

### Stage I — Temporal 3D Diffusion

Base : modèle 3D pré-entraîné TripoSG (3DShape2VecSet + rectified flow).

**Modifications** :
- **Inflated attention** : self-attention étendue pour que les tokens de toutes les frames s'attendent mutuellement. Reshape (N×T×D) → (1×NT×D), self-attention, reshape inverse. Complexité (NT)² gérée par FlashAttention2.
- **Rotary positional embeddings** : injection de la position temporelle relative dans l'attention inflatée → mouvements plus lisses.
- **Masked generation** : certains latents 3D fixés (noise-free, flow step=0), les autres générés. Permet de partir de meshes connus.

**Sortie** : Séquence de latents 3D synchronisés → meshes indépendants (topologies différentes).

### Stage II — Temporal 3D Autoencoder

**Entrée** : Séquence de meshes indépendants du Stage I.  
**Sortie** : Champs de déformation d'un mesh de référence → animation à topologie constante.

- Encodeur 3D gelé (même que Stage I) pour cohérence latente
- Décodeur modifié : ingère toute la séquence, prédit déplacements vertex
- Injection (t_i, t_j) par Fourier embedding comme token supplémentaire
- Attention inflatée + rotary embeddings (même principe que Stage I)
- Points de requête augmentés avec normales (désambiguïsation topologique)

## Résultats

### Quantitatif (Objaverse, 32 scènes)

| Méthode | Temps | CD-3D↓ | CD-4D↓ | CD-M↓ |
|---------|-------|--------|--------|-------|
| LIM | 15min | 0.095 | 0.127 | 0.258 |
| DreamMesh4D | 35min | 0.095 | 0.140 | 0.247 |
| V2M4 | 35min | 0.063 | 0.223 | 0.500 |
| **ActionMesh** | **3min** | **0.050** | **0.069** | **0.137** |

Amélioration : CD-3D +21%, CD-4D +46%, CD-M +45%, speedup ~10×.

## Applications

- **Video-to-4D** : pipeline principal
- **{3D+text}-to-animation** : render mesh → video model → ActionMesh
- **{Image+text}-to-4D** : image-to-3D → {3D+text}-to-animation
- **Text-to-4D** : image gen → image-to-3D → animation
- **Motion transfer** : video objet A → déformation objet B
- **Animation extrapolation** : autorégressif par chunks

## Limitations

- Changements topologiques (fusion/séparation) non supportés
- Occlusions fortes (parties manquantes dans la frame de référence)

## Pertinence pour DirtWing

ActionMesh est le composant d'acquisition de données du pipeline :
1. **Filmer** un prototype de cantilever en action (slow-motion)
2. **Reconstruire** le mesh animé 4D avec ActionMesh
3. **Extraire** les trajectoires vertex-à-vertex (correspondances temporelles)
4. **Alimenter** les GNN avec ces données de mouvement réel

Le mesh à topologie constante est essentiel pour le training des GNN : les features de nœuds restent cohérentes à travers le temps.
