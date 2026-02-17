import { useState } from "react";

const workflowData = {
  phases: [
    {
      id: "data",
      title: "Phase 1 — Acquisition des données",
      subtitle: "Vidéo · Simulation · Capteurs",
      color: "#0f766e",
      bg: "#f0fdfa",
      border: "#99f6e4",
      nodes: [
        {
          name: "Extraction vidéo",
          desc: "Capture ou vidéo existante de comportement cantilever moto (slow-motion 240fps+). Segmentation foreground via SAM2. Extraction de trajectoires 2D avec suivi optique (RAFT/CoTracker).",
          tools: ["SAM2", "CoTracker", "RAFT", "OpenCV"],
          output: "Séquences de frames segmentées + trajectoires 2D"
        },
        {
          name: "Reconstruction 4D (ActionMesh)",
          desc: "Pipeline ActionMesh : image-to-3D (TripoSG) sur frame clé → Temporal 3D Diffusion → Temporal 3D Autoencoder. Produit un mesh animé à topologie constante avec correspondances vertex-à-vertex.",
          tools: ["TripoSG", "ActionMesh", "Marching Cubes"],
          output: "Mesh animé {(V_k, F)} — topologie constante"
        },
        {
          name: "Simulation FEM classique",
          desc: "Génération de données d'entraînement synthétiques via solveur FEM. Modélisation du cantilever (bras oscillant + biellette + lame fibre de verre) avec propriétés matériaux connues. Balayage paramétrique : raideur, amortissement, masse pilote, angle d'attaque.",
          tools: ["FEniCS", "Abaqus/CalculiX", "Gmsh", "ParaView"],
          output: "Trajectoires FEM + champs de contraintes/déformations"
        },
        {
          name: "Données capteurs (optionnel)",
          desc: "IMU sur prototype physique, jauges de contrainte sur la lame fibre de verre, accéléromètres. Corrélation avec les données vidéo pour calibration du modèle.",
          tools: ["Arduino/ESP32", "IMU MPU6050", "Jauges HX711"],
          output: "Séries temporelles forces/accélérations/déformations"
        }
      ]
    },
    {
      id: "graph",
      title: "Phase 2 — Construction du graphe mécanique",
      subtitle: "Mesh → Graphe PyG · Features physiques",
      color: "#7c3aed",
      bg: "#faf5ff",
      border: "#d8b4fe",
      nodes: [
        {
          name: "Mesh-to-Graph",
          desc: "Conversion du maillage FEM/ActionMesh en graphe PyG : chaque vertex devient un nœud, chaque arête du mesh devient une arête du graphe. Ajout d'arêtes longue distance (world edges) pour les interactions non-locales (contact sol, liaison harnais).",
          tools: ["PyTorch Geometric", "torch_geometric.data.Data"],
          output: "Graph Data(x, edge_index, edge_attr)"
        },
        {
          name: "Features des nœuds",
          desc: "Position (x,y,z), vitesse, accélération, normales, type de matériau (one-hot : alu, fibre de verre, composite), épaisseur locale, distance au pivot. Pour la lame : courbure locale et contrainte estimée.",
          tools: ["NumPy", "trimesh", "libigl"],
          output: "Node features [N × D_node]"
        },
        {
          name: "Features des arêtes",
          desc: "Vecteur relatif (Δx, Δy, Δz), distance euclidienne, longueur au repos (pour ressorts), type de liaison (rigide/élastique/pivot/contact), raideur locale, coefficient d'amortissement.",
          tools: ["PyTorch Geometric", "torch_scatter"],
          output: "Edge features [E × D_edge]"
        },
        {
          name: "Multi-scale graph",
          desc: "Hiérarchie de graphes à résolutions multiples : fin (mesh FEM complet ~5000 nœuds) → moyen (mesh simplifié ~500 nœuds) → grossier (graphe cinématique ~10 nœuds). Pooling/unpooling entre niveaux.",
          tools: ["torch_geometric.nn.pool", "voxel_grid", "graclus"],
          output: "Pyramide de graphes multi-résolution"
        }
      ]
    },
    {
      id: "gnn",
      title: "Phase 3 — GNN spécialisés",
      subtitle: "MeshGraphNets · Modules experts",
      color: "#dc2626",
      bg: "#fef2f2",
      border: "#fca5a5",
      nodes: [
        {
          name: "GNN Structural (déformation)",
          desc: "MeshGraphNet entraîné sur données FEM : prédit le champ de déformation (Δvertex) et les contraintes de von Mises à t+1 étant donné l'état à t et les forces appliquées. Spécialisé lame fibre de verre : capture le comportement non-linéaire de flexion grande amplitude.",
          tools: ["MeshGraphNets (PyTorch port)", "PyG MessagePassing"],
          output: "Prédiction déformation + contraintes"
        },
        {
          name: "GNN Contact/Impact",
          desc: "Réseau spécialisé détection et résolution de contacts. Gère la réception d'atterrissage : contact roue-sol, propagation du choc à travers la lame, interaction avec le harnais pilote. Entraîné sur simulations d'impact avec rebond.",
          tools: ["PyG + custom collision detection", "Signed Distance Fields"],
          output: "Forces de contact + rebond"
        },
        {
          name: "GNN Fluide-Structure (aéro)",
          desc: "Couplage simplifié avec l'aérodynamique du kitewing. Prédit les forces de portance/traînée en fonction de l'angle d'attaque et de la vitesse. Pas un CFD complet — plutôt un surrogate model entraîné sur des simulations XFOIL/OpenFOAM du profil de l'aile.",
          tools: ["XFOIL", "OpenFOAM (données)", "PyG"],
          output: "Forces aéro sur le système"
        },
        {
          name: "GNN Cinématique multi-corps",
          desc: "Opère sur le graphe grossier (~10 nœuds). Prédit la cinématique globale : débattement cantilever, compression lame, angle harnais, position CG pilote. Contraint par les liaisons mécaniques (pivots, glissières).",
          tools: ["Neural ODE + PyG", "torchdiffeq"],
          output: "Trajectoire cinématique globale"
        },
        {
          name: "GNN Matériaux (fatigue/rupture)",
          desc: "Modèle de dégradation progressive. Prédit l'accumulation de fatigue dans la lame fibre de verre après N cycles de rebond. Estime la durée de vie et les zones critiques. Entraîné sur des données de fatigue composite (S-N curves).",
          tools: ["PyG", "données fatigue composite"],
          output: "Carte de fatigue + prédiction durée de vie"
        }
      ]
    },
    {
      id: "agent",
      title: "Phase 4 — Agent coordinateur",
      subtitle: "Orchestration · Requête floue → Simulation",
      color: "#d97706",
      bg: "#fffbeb",
      border: "#fcd34d",
      nodes: [
        {
          name: "Parseur de requête (LLM)",
          desc: "Un LLM (Claude via API) analyse la requête floue en langage naturel et extrait : objectif (conception/simulation/optimisation), composants impliqués (cantilever, lame, harnais, kitewing), contraintes (masse pilote 80kg, ultra-léger), scénario (réception vol de pente, décollage). Produit une spécification structurée.",
          tools: ["Claude API", "SpecKit/Skills"],
          output: "Spécification structurée JSON/YAML"
        },
        {
          name: "Planificateur de simulation",
          desc: "Traduit la spec en DAG (graphe acyclique dirigé) de tâches de simulation. Identifie quels GNN activer, dans quel ordre, avec quels paramètres. Ex: pour 'réception de vol de pente' → GNN Aéro (phase vol) → GNN Contact (impact) → GNN Structural (déformation lame) → GNN Cinématique (rebond).",
          tools: ["LangGraph / Agent Framework", "DAG scheduler"],
          output: "Plan d'exécution ordonné"
        },
        {
          name: "Router de GNN",
          desc: "Sélectionne dynamiquement les nœuds GNN pertinents et configure leurs paramètres d'entrée. Gère le passage de données entre GNN (output du GNN aéro = input du GNN cinématique). Mécanisme de type Mixture-of-Experts : chaque GNN a un score de pertinence calculé par le routeur.",
          tools: ["Mixture of Experts", "MCP Server", "Tool Use"],
          output: "Chaîne de GNN configurée"
        },
        {
          name: "Boucle d'optimisation",
          desc: "Pour la conception : optimisation paramétrique automatique. L'agent itère sur les paramètres de design (épaisseur lame, géométrie cantilever, point de fixation harnais) en utilisant la chaîne de GNN comme simulateur rapide. Objectif multi-critères : minimiser masse, maximiser énergie de rebond, respecter contraintes de fatigue.",
          tools: ["Optuna", "Bayesian Optimization", "NSGA-II"],
          output: "Design optimisé Pareto-optimal"
        },
        {
          name: "Synthèse & Visualisation",
          desc: "Génère le rapport de simulation : animation 3D du système (Three.js/Blender), courbes force-débattement, carte de contraintes, comparaison des designs. Produit aussi les fichiers CAO (STEP/STL) pour prototypage.",
          tools: ["Three.js", "Plotly", "Blender (bpy)", "CadQuery"],
          output: "Rapport + fichiers CAO + animation"
        }
      ]
    }
  ]
};

const PhaseCard = ({ phase, isExpanded, onToggle }) => {
  const [selectedNode, setSelectedNode] = useState(null);

  return (
    <div
      style={{
        marginBottom: 16,
        borderRadius: 12,
        border: `2px solid ${phase.border}`,
        background: phase.bg,
        overflow: "hidden",
        transition: "all 0.3s ease"
      }}
    >
      <div
        onClick={onToggle}
        style={{
          padding: "16px 20px",
          cursor: "pointer",
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
          borderBottom: isExpanded ? `1px solid ${phase.border}` : "none"
        }}
      >
        <div>
          <div style={{ fontFamily: "'JetBrains Mono', monospace", fontSize: 18, fontWeight: 700, color: phase.color, letterSpacing: -0.5 }}>
            {phase.title}
          </div>
          <div style={{ fontSize: 13, color: "#6b7280", marginTop: 2, fontFamily: "'IBM Plex Sans', sans-serif" }}>
            {phase.subtitle}
          </div>
        </div>
        <div style={{
          width: 28, height: 28, borderRadius: "50%", background: phase.color,
          color: "white", display: "flex", alignItems: "center", justifyContent: "center",
          fontSize: 14, fontWeight: 700, transform: isExpanded ? "rotate(180deg)" : "rotate(0deg)",
          transition: "transform 0.2s ease"
        }}>
          ▾
        </div>
      </div>

      {isExpanded && (
        <div style={{ padding: "12px 16px 16px" }}>
          <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(200px, 1fr))", gap: 8 }}>
            {phase.nodes.map((node, i) => (
              <div
                key={i}
                onClick={() => setSelectedNode(selectedNode === i ? null : i)}
                style={{
                  padding: "10px 14px",
                  borderRadius: 8,
                  background: selectedNode === i ? phase.color : "white",
                  color: selectedNode === i ? "white" : phase.color,
                  border: `1.5px solid ${selectedNode === i ? phase.color : phase.border}`,
                  cursor: "pointer",
                  fontSize: 13,
                  fontWeight: 600,
                  fontFamily: "'IBM Plex Sans', sans-serif",
                  transition: "all 0.15s ease",
                  lineHeight: 1.3
                }}
              >
                {node.name}
              </div>
            ))}
          </div>

          {selectedNode !== null && (
            <div style={{
              marginTop: 12,
              padding: 16,
              background: "white",
              borderRadius: 10,
              border: `1.5px solid ${phase.border}`,
              animation: "fadeIn 0.2s ease"
            }}>
              <div style={{ fontSize: 15, fontWeight: 700, color: phase.color, marginBottom: 8, fontFamily: "'JetBrains Mono', monospace" }}>
                {phase.nodes[selectedNode].name}
              </div>
              <p style={{ fontSize: 13, lineHeight: 1.65, color: "#374151", margin: "0 0 12px 0", fontFamily: "'IBM Plex Sans', sans-serif" }}>
                {phase.nodes[selectedNode].desc}
              </p>
              <div style={{ marginBottom: 8 }}>
                <span style={{ fontSize: 11, fontWeight: 700, color: "#9ca3af", textTransform: "uppercase", letterSpacing: 1 }}>Outils</span>
                <div style={{ display: "flex", flexWrap: "wrap", gap: 4, marginTop: 4 }}>
                  {phase.nodes[selectedNode].tools.map((t, j) => (
                    <span key={j} style={{
                      padding: "3px 8px", borderRadius: 4, background: phase.bg,
                      border: `1px solid ${phase.border}`, fontSize: 11, color: phase.color,
                      fontFamily: "'JetBrains Mono', monospace", fontWeight: 500
                    }}>{t}</span>
                  ))}
                </div>
              </div>
              <div>
                <span style={{ fontSize: 11, fontWeight: 700, color: "#9ca3af", textTransform: "uppercase", letterSpacing: 1 }}>Output</span>
                <div style={{
                  marginTop: 4, padding: "6px 10px", borderRadius: 4,
                  background: "#f9fafb", border: "1px solid #e5e7eb",
                  fontSize: 12, color: "#4b5563", fontFamily: "'JetBrains Mono', monospace"
                }}>
                  → {phase.nodes[selectedNode].output}
                </div>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
};

const SpecExample = () => {
  const spec = `{
  "intent": "design_optimization",
  "system": {
    "type": "cantilever_monowheel",
    "base": "snowboard/mountainboard",
    "spring": {
      "type": "fiberglass_blade",
      "reference": "urban_stilts",
      "nonlinear": true
    },
    "aero": {
      "type": "kitewing_rigid_delta",
      "coupling": "harness"
    }
  },
  "constraints": {
    "pilot_mass_kg": 80,
    "objective": "minimize_weight",
    "scenario": "slope_flight_landing"
  },
  "gnn_chain": [
    "gnn_aero → gnn_contact → gnn_structural → gnn_kinematics"
  ],
  "optimize": ["blade_thickness", "cantilever_geometry", 
               "harness_attach_point", "blade_curvature"]
}`;

  return (
    <div style={{
      padding: 16, borderRadius: 10, background: "#1e1b2e", color: "#e2e8f0",
      fontFamily: "'JetBrains Mono', monospace", fontSize: 11, lineHeight: 1.6,
      overflow: "auto", whiteSpace: "pre", border: "2px solid #4c1d95"
    }}>
      <div style={{ color: "#a78bfa", fontWeight: 700, marginBottom: 8, fontSize: 12 }}>
        // Spec générée par l'agent depuis la requête floue
      </div>
      {spec}
    </div>
  );
};

export default function App() {
  const [expandedPhases, setExpandedPhases] = useState(new Set(["data"]));

  const togglePhase = (id) => {
    setExpandedPhases(prev => {
      const next = new Set(prev);
      if (next.has(id)) next.delete(id);
      else next.add(id);
      return next;
    });
  };

  const expandAll = () => setExpandedPhases(new Set(workflowData.phases.map(p => p.id)));
  const collapseAll = () => setExpandedPhases(new Set());

  return (
    <div style={{
      minHeight: "100vh",
      background: "linear-gradient(135deg, #fafafa 0%, #f0f0f0 100%)",
      padding: "24px 16px",
      fontFamily: "'IBM Plex Sans', -apple-system, sans-serif"
    }}>
      <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;600;700&family=IBM+Plex+Sans:wght@400;500;600;700&display=swap" rel="stylesheet" />

      <div style={{ maxWidth: 720, margin: "0 auto" }}>
        <div style={{ textAlign: "center", marginBottom: 28 }}>
          <div style={{
            fontFamily: "'JetBrains Mono', monospace",
            fontSize: 11, fontWeight: 600, color: "#7c3aed",
            textTransform: "uppercase", letterSpacing: 3, marginBottom: 6
          }}>
            Architecture Workflow
          </div>
          <h1 style={{
            fontFamily: "'JetBrains Mono', monospace",
            fontSize: 22, fontWeight: 700, color: "#1f2937",
            lineHeight: 1.3, margin: 0
          }}>
            GNN + Agent Coordinateur
          </h1>
          <h2 style={{
            fontFamily: "'IBM Plex Sans', sans-serif",
            fontSize: 14, fontWeight: 400, color: "#6b7280",
            margin: "6px 0 0"
          }}>
            Cantilever Monowheel Kitewing — Simulation mécanique par réseaux de graphes
          </h2>
        </div>

        <div style={{ display: "flex", gap: 8, justifyContent: "center", marginBottom: 16 }}>
          <button onClick={expandAll} style={{
            padding: "6px 14px", borderRadius: 6, border: "1px solid #d1d5db",
            background: "white", fontSize: 12, cursor: "pointer", fontFamily: "'JetBrains Mono', monospace",
            color: "#4b5563", fontWeight: 500
          }}>
            ⊞ Tout ouvrir
          </button>
          <button onClick={collapseAll} style={{
            padding: "6px 14px", borderRadius: 6, border: "1px solid #d1d5db",
            background: "white", fontSize: 12, cursor: "pointer", fontFamily: "'JetBrains Mono', monospace",
            color: "#4b5563", fontWeight: 500
          }}>
            ⊟ Tout fermer
          </button>
        </div>

        {workflowData.phases.map((phase, i) => (
          <div key={phase.id}>
            <PhaseCard
              phase={phase}
              isExpanded={expandedPhases.has(phase.id)}
              onToggle={() => togglePhase(phase.id)}
            />
            {i < workflowData.phases.length - 1 && (
              <div style={{
                textAlign: "center", padding: "4px 0", fontSize: 18, color: "#9ca3af"
              }}>
                ↓
              </div>
            )}
          </div>
        ))}

        <div style={{ marginTop: 24 }}>
          <div style={{
            fontFamily: "'JetBrains Mono', monospace",
            fontSize: 13, fontWeight: 700, color: "#4c1d95", marginBottom: 10
          }}>
            Exemple : requête floue → spécification structurée
          </div>
          <SpecExample />
        </div>

        <div style={{
          marginTop: 20, padding: 16, borderRadius: 10,
          background: "white", border: "1.5px solid #e5e7eb"
        }}>
          <div style={{
            fontFamily: "'JetBrains Mono', monospace",
            fontSize: 13, fontWeight: 700, color: "#1f2937", marginBottom: 8
          }}>
            Flux de données complet
          </div>
          <div style={{
            fontFamily: "'JetBrains Mono', monospace",
            fontSize: 11, color: "#4b5563", lineHeight: 2
          }}>
            <span style={{ color: "#0f766e" }}>Vidéo/FEM/Capteurs</span>
            {" → "}
            <span style={{ color: "#7c3aed" }}>Graphe PyG multi-scale</span>
            {" → "}
            <span style={{ color: "#dc2626" }}>GNN experts (MoE)</span>
            {" → "}
            <span style={{ color: "#d97706" }}>Agent coord. → Optim → CAO</span>
          </div>
        </div>
      </div>
    </div>
  );
}
