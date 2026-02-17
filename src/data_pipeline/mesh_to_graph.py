"""
Mesh-to-Graph conversion for DirtWing GNN pipeline.

Converts triangular meshes (from FEM or ActionMesh reconstruction)
into PyTorch Geometric Data objects suitable for MeshGraphNet training.
"""

import numpy as np
from dataclasses import dataclass
from typing import Optional, List

try:
    import torch
    from torch_geometric.data import Data
    HAS_PYG = True
except ImportError:
    HAS_PYG = False
    print("Warning: torch_geometric not installed. Install with: pip install torch-geometric")


@dataclass
class MeshData:
    """Raw mesh data container."""
    vertices: np.ndarray      # (N, 3) vertex positions
    faces: np.ndarray         # (F, 3) face indices
    velocities: Optional[np.ndarray] = None   # (N, 3)
    normals: Optional[np.ndarray] = None      # (N, 3) 
    materials: Optional[np.ndarray] = None    # (N,) material type indices
    thickness: Optional[np.ndarray] = None    # (N,) local thickness


def faces_to_edges(faces: np.ndarray) -> np.ndarray:
    """
    Convert face array to edge index array (undirected).
    
    Args:
        faces: (F, 3) array of face vertex indices
        
    Returns:
        edge_index: (2, E) array of edge pairs
    """
    edges = set()
    for f in faces:
        for i in range(3):
            e = tuple(sorted([f[i], f[(i + 1) % 3]]))
            edges.add(e)
    
    edge_array = np.array(list(edges), dtype=np.int64)
    # Make undirected: add both directions
    edge_index = np.concatenate([edge_array, edge_array[:, ::-1]], axis=0).T
    
    return edge_index


def compute_vertex_normals(vertices: np.ndarray, faces: np.ndarray) -> np.ndarray:
    """Compute per-vertex normals from mesh."""
    normals = np.zeros_like(vertices)
    
    for f in faces:
        v0, v1, v2 = vertices[f[0]], vertices[f[1]], vertices[f[2]]
        face_normal = np.cross(v1 - v0, v2 - v0)
        norm = np.linalg.norm(face_normal)
        if norm > 1e-10:
            face_normal /= norm
        for idx in f:
            normals[idx] += face_normal
    
    norms = np.linalg.norm(normals, axis=1, keepdims=True)
    norms = np.where(norms > 1e-10, norms, 1.0)
    normals /= norms
    
    return normals


def compute_edge_features(
    vertices: np.ndarray,
    edge_index: np.ndarray,
    rest_vertices: Optional[np.ndarray] = None,
    edge_types: Optional[np.ndarray] = None
) -> np.ndarray:
    """
    Compute edge features for the graph.
    
    Features per edge:
        - relative position (Δx, Δy, Δz)  : 3
        - euclidean distance                : 1
        - rest length (if available)        : 1
        - edge type (one-hot, if available) : K
        
    Returns:
        edge_attr: (E, D_edge) feature array
    """
    src, dst = edge_index[0], edge_index[1]
    
    # Relative position
    rel_pos = vertices[dst] - vertices[src]  # (E, 3)
    
    # Euclidean distance
    dist = np.linalg.norm(rel_pos, axis=1, keepdims=True)  # (E, 1)
    
    features = [rel_pos, dist]
    
    # Rest length
    if rest_vertices is not None:
        rest_rel = rest_vertices[dst] - rest_vertices[src]
        rest_dist = np.linalg.norm(rest_rel, axis=1, keepdims=True)
        features.append(rest_dist)
    
    return np.concatenate(features, axis=1)


def mesh_to_pyg_graph(
    mesh: MeshData,
    rest_mesh: Optional[MeshData] = None,
    add_world_edges: bool = False,
    world_edge_radius: float = 50.0
) -> "Data":
    """
    Convert a MeshData object to a PyTorch Geometric Data object.
    
    Args:
        mesh: Current mesh state
        rest_mesh: Rest/reference mesh (for rest lengths)
        add_world_edges: Add long-range edges for non-local interactions
        world_edge_radius: Radius for world edge connectivity
        
    Returns:
        PyG Data object
    """
    if not HAS_PYG:
        raise ImportError("PyTorch Geometric required. pip install torch-geometric")
    
    # Edge connectivity from faces
    edge_index = faces_to_edges(mesh.faces)
    
    # Node features
    node_features = [mesh.vertices]  # (N, 3) position
    
    if mesh.velocities is not None:
        node_features.append(mesh.velocities)  # (N, 3)
    else:
        node_features.append(np.zeros_like(mesh.vertices))
    
    if mesh.normals is not None:
        node_features.append(mesh.normals)
    else:
        node_features.append(compute_vertex_normals(mesh.vertices, mesh.faces))
    
    if mesh.thickness is not None:
        node_features.append(mesh.thickness.reshape(-1, 1))
    
    if mesh.materials is not None:
        # One-hot encode material types
        n_materials = int(mesh.materials.max()) + 1
        mat_onehot = np.eye(n_materials)[mesh.materials.astype(int)]
        node_features.append(mat_onehot)
    
    x = np.concatenate(node_features, axis=1)
    
    # Edge features
    rest_verts = rest_mesh.vertices if rest_mesh else None
    edge_attr = compute_edge_features(mesh.vertices, edge_index, rest_verts)
    
    # World edges (long-range connections)
    if add_world_edges:
        from scipy.spatial import KDTree
        tree = KDTree(mesh.vertices)
        pairs = tree.query_pairs(r=world_edge_radius)
        if pairs:
            world_edges = np.array(list(pairs), dtype=np.int64)
            world_edge_index = np.concatenate([world_edges, world_edges[:, ::-1]], axis=0).T
            world_edge_attr = compute_edge_features(mesh.vertices, world_edge_index)
            
            # Tag edge types: 0 = mesh edge, 1 = world edge
            mesh_tags = np.zeros((edge_index.shape[1], 1))
            world_tags = np.ones((world_edge_index.shape[1], 1))
            
            edge_index = np.concatenate([edge_index, world_edge_index], axis=1)
            edge_attr = np.concatenate([
                np.concatenate([edge_attr, mesh_tags], axis=1),
                np.concatenate([world_edge_attr, world_tags], axis=1)
            ], axis=0)
    
    # Build PyG Data
    data = Data(
        x=torch.tensor(x, dtype=torch.float32),
        edge_index=torch.tensor(edge_index, dtype=torch.long),
        edge_attr=torch.tensor(edge_attr, dtype=torch.float32),
        pos=torch.tensor(mesh.vertices, dtype=torch.float32),
        num_nodes=len(mesh.vertices),
    )
    
    return data


def temporal_mesh_sequence_to_graphs(
    vertex_sequence: np.ndarray,
    faces: np.ndarray,
    dt: float = 1.0 / 30.0,
) -> "List[Data]":
    """
    Convert a temporal mesh sequence {(V_k, F)} to a list of PyG graphs.
    
    This is the output format of ActionMesh Stage II:
    constant topology, varying vertex positions.
    
    Args:
        vertex_sequence: (T, N, 3) vertex positions over time
        faces: (F, 3) constant face connectivity
        dt: time step between frames
        
    Returns:
        List of PyG Data objects
    """
    T, N, _ = vertex_sequence.shape
    graphs = []
    
    rest_mesh = MeshData(vertices=vertex_sequence[0], faces=faces)
    
    for t in range(T):
        # Compute velocities via finite differences
        if t == 0:
            vel = (vertex_sequence[1] - vertex_sequence[0]) / dt
        elif t == T - 1:
            vel = (vertex_sequence[-1] - vertex_sequence[-2]) / dt
        else:
            vel = (vertex_sequence[t + 1] - vertex_sequence[t - 1]) / (2 * dt)
        
        mesh = MeshData(
            vertices=vertex_sequence[t],
            faces=faces,
            velocities=vel,
        )
        
        graph = mesh_to_pyg_graph(mesh, rest_mesh=rest_mesh)
        graph.t = torch.tensor([t * dt], dtype=torch.float32)
        graphs.append(graph)
    
    return graphs


if __name__ == "__main__":
    # Quick test with a simple quad mesh
    vertices = np.array([
        [0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0],
        [0.5, 0.5, 0.5]
    ], dtype=np.float64)
    
    faces = np.array([
        [0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]
    ], dtype=np.int64)
    
    mesh = MeshData(vertices=vertices, faces=faces)
    
    if HAS_PYG:
        graph = mesh_to_pyg_graph(mesh)
        print("DirtWing — Mesh-to-Graph Test")
        print(f"  Nodes: {graph.num_nodes}")
        print(f"  Edges: {graph.edge_index.shape[1]}")
        print(f"  Node features: {graph.x.shape[1]}")
        print(f"  Edge features: {graph.edge_attr.shape[1]}")
    else:
        print("PyG not installed — edge conversion test only")
        edges = faces_to_edges(faces)
        print(f"  Edges: {edges.shape[1]}")
