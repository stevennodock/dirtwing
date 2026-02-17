import { useState } from "react";

const systemSpec = {
  name: "DuneCantilever MK1",
  version: "0.2.0",
  description: "Cantilever monowheel à cames compound avec double lame fibre de verre et couplage kitewing",
  
  subsystems: [
    {
      id: "cam_compound",
      title: "Système de cames compound",
      icon: "⚙",
      color: "#dc2626",
      principle: "Arc à poulies (compound bow)",
      detail: `Le principe fondamental est emprunté à l'arc compound : des cames excentriques 
transforment la courbe force-débattement linéaire de la lame en une courbe avec "let-off". 
Au repos (pilote debout sur la board), les cames sont en position de let-off maximum — 
l'énergie potentielle du poids du pilote (80kg × 9.81 = ~785N) est stockée dans la 
déformation des lames SANS effort de maintien par le pilote. C'est le "valley" de l'arc compound.

La came est excentrique et asymétrique : 
• Phase compression (atterrissage) : rampe progressive puis let-off → stockage d'énergie
• Phase détente (décollage) : restitution rapide → effet catapulte pour le take-off

Chaque came a un profil calculé pour que la force ressentie par le pilote suive 
une courbe cible : pic initial → valley (maintien sans effort) → restitution contrôlée.`,
      params: [
        { name: "let_off_ratio", value: "65-80%", desc: "Ratio de let-off (comme un arc compound ~65-80%)" },
        { name: "cam_profile", value: "excentrique asymétrique", desc: "Profil non-circulaire, optimisé par GNN" },
        { name: "peak_force_N", value: "~1200N", desc: "Force pic en compression (réception)" },
        { name: "valley_force_N", value: "~250N", desc: "Force au valley (maintien pilote debout)" },
        { name: "draw_length_mm", value: "120-180", desc: "Course totale de compression" },
      ]
    },
    {
      id: "dual_blade",
      title: "Double lame fibre de verre",
      icon: "🌿",
      color: "#059669",
      principle: "Échasses urbaines × symétrie latérale",
      detail: `Deux lames de ressort en fibre de verre (type PowerBocks/échasses urbaines) disposées 
symétriquement de part et d'autre de l'axe longitudinal central de la board.

CONFIGURATION :
• Lame gauche (toeside) — connectée au bras cantilever gauche
• Lame droite (heelside) — connectée au bras cantilever droit  
• Les deux lames sont COUPLÉES entre elles par le système de poulie central

Le couplage par poulie centrale crée un différentiel mécanique :
Quand le pilote engage la carre toeside (frontside), la lame toeside entre en 
compression MAXIMUM → force de contact élevée sur la carre d'attaque.
Simultanément, via la poulie, la lame heelside se DÉTEND partiellement → 
restitution "lâche" de l'énergie excédentaire côté backside.

EFFET SUR LE CARVING :
• Carre frontside : compression max → contact ferme → grip sur la dune
• Carre backside : détente progressive → force étalée (flat) → 
  surface de contact maximisée → pas de verrouillage → trajectoire fluide

C'est essentiellement un système anti-lock pour le carving sur sable/neige.`,
      params: [
        { name: "blade_material", value: "fibre de verre E/S", desc: "Composite stratifié, layup optimisé" },
        { name: "blade_length_mm", value: "400-600", desc: "Longueur active de chaque lame" },
        { name: "blade_thickness_mm", value: "8-14 (variable)", desc: "Épaisseur variable le long de la lame" },
        { name: "blade_width_mm", value: "40-60", desc: "Largeur de la lame" },
        { name: "coupling_ratio", value: "ajustable via poulie", desc: "Ratio de couplage gauche/droite" },
        { name: "preload_N", value: "785 (80kg)", desc: "Précharge = poids pilote au let-off" },
      ]
    },
    {
      id: "central_pulley",
      title: "Poulie centrale de couplage",
      icon: "🔄",
      color: "#7c3aed",
      principle: "Différentiel mécanique gauche/droite",
      detail: `La poulie centrale est l'élément clé qui couple les deux lames. 
Elle agit comme un différentiel mécanique :

• En ligne droite : les deux lames sont en compression égale (poids pilote réparti 50/50)
• En virage toeside : la poulie transfère de l'énergie de la lame heelside vers la toeside
• En virage heelside : transfert inverse

Le câble/courroie passe sur les deux cames excentriques puis sur la poulie centrale.
La poulie peut être à rapport fixe (1:1) ou variable (came additionnelle) 
pour moduler le ratio de transfert selon l'angle d'inclinaison.

Ce couplage garantit que l'énergie totale du système est conservée : 
ce qui est retiré d'un côté est ajouté de l'autre. 
Pas de perte, juste une redistribution dynamique.`,
      params: [
        { name: "pulley_diameter_mm", value: "60-80", desc: "Diamètre de la poulie centrale" },
        { name: "cable_type", value: "Dyneema/Spectra", desc: "Câble haute résistance, faible élongation" },
        { name: "transfer_ratio", value: "1:1 (ajustable)", desc: "Ratio de transfert G/D" },
        { name: "friction_coeff", value: "<0.02", desc: "Friction minimale pour réactivité" },
      ]
    },
    {
      id: "cantilever_arms",
      title: "Bras cantilever articulés",
      icon: "🦾",
      color: "#0369a1",
      principle: "Double bras symétrique + monowheel central",
      detail: `Le monowheel central est monté sur un axe qui se prolonge latéralement 
en deux bras articulés symétriques :

STRUCTURE :
    [Lame G] ←→ [Bras G] ←→ [Axe Monowheel] ←→ [Bras D] ←→ [Lame D]
                              ↕
                        [Poulie centrale]
                              ↕
                    [Cames G] ←→ [Cames D]

Chaque bras est articulé sur :
• Un pivot supérieur (fixation au deck de la board)
• Un pivot inférieur (connexion à l'axe de roue)
• Un point d'attache à la lame de ressort correspondante

Les bras transmettent les forces verticales (poids, impact) aux lames 
et les forces latérales (carving) au différentiel poulie.

MATÉRIAU : aluminium 7075-T6 ou titane Grade 5 (ultra-léger)
Objectif : minimiser la masse non-suspendue pour maximiser la réactivité.`,
      params: [
        { name: "arm_material", value: "Alu 7075-T6 / Ti Gr.5", desc: "Ultra-léger, haute résistance" },
        { name: "arm_length_mm", value: "150-200", desc: "Distance pivot-axe roue" },
        { name: "arm_width_mm", value: "80-120", desc: "Entraxe board - largeur utile" },
        { name: "pivot_type", value: "roulement aiguilles", desc: "Pivot sans jeu, faible friction" },
        { name: "wheel_diameter_mm", value: "200-300", desc: "Monowheel pneumatique" },
      ]
    },
    {
      id: "harness_coupling",
      title: "Couplage harnais-pilote",
      icon: "🪂",
      color: "#b45309",
      principle: "Utilisation du poids pilote dans la compression",
      detail: `Le pilote est relié au système via un harnais (type kitesurf/parapente) 
qui permet d'utiliser son poids comme force de compression active.

MÉCANIQUE DU COUPLAGE :
• Position debout neutre : poids pilote → stocké dans les lames via let-off des cames
• Réception d'atterrissage : poids + inertie → compression au-delà du valley → 
  absorption d'énergie cinétique par les lames
• Préparation décollage : le pilote se "charge" en fléchissant → 
  les cames passent le valley → restitution explosive de l'énergie stockée
• Décollage : effet catapulte + portance kitewing → prise d'altitude

Le harnais transfère aussi les forces latérales de la kitewing 
au centre de gravité du système, stabilisant l'ensemble en vol.`,
      params: [
        { name: "harness_type", value: "seat harness (kite)", desc: "Harnais culotte pour contrôle bas" },
        { name: "attach_point_height_mm", value: "900-1100", desc: "Hauteur point d'attache au-dessus du deck" },
        { name: "pilot_mass_kg", value: "80", desc: "Masse de référence pilote" },
        { name: "kitewing_attach", value: "spreader bar", desc: "Barre de harnais pour aile delta rigide" },
      ]
    },
    {
      id: "kitewing",
      title: "Kitewing (aile delta rigide)",
      icon: "🪁",
      color: "#6d28d9",
      principle: "Micro-aile delta rigide portative",
      detail: `L'aile delta rigide (type Kitewing) fournit la portance pour les vols de pente.
Le pilote tient l'aile et est connecté via le harnais.

RÔLE DANS LE SYSTÈME :
• En descente : portance réduit la charge sur les lames → 
  les cames se rapprochent du let-off max → confort
• En saut : portance + énergie restituée par les lames → 
  gain d'altitude et de distance
• En réception : l'aile est cabrée → frein aérodynamique → 
  réduit la vitesse verticale d'impact → 
  les lames n'encaissent que la force résiduelle

L'aile agit comme un "troisième ressort" aérodynamique 
qui module la charge sur le système mécanique.`,
      params: [
        { name: "wing_area_m2", value: "3-5", desc: "Surface alaire" },
        { name: "wing_type", value: "delta rigide", desc: "Structure carbone/alu" },
        { name: "lift_coeff_cruise", value: "~0.8-1.2", desc: "Coefficient de portance en croisière" },
        { name: "speed_range_kmh", value: "20-60", desc: "Plage de vitesse opérationnelle" },
      ]
    }
  ],

  scenarios: [
    {
      name: "🏔 Réception vol de pente",
      sequence: [
        "Phase vol : portance kitewing porte le pilote, lames au let-off minimum",
        "Approche : pilote cabre l'aile → frein aéro → réduction Vz",
        "Impact : roue touche le sol → force transmise aux bras → lames compriment",
        "Cames : passent la rampe → pic de force absorbé → let-off valley atteint",
        "Rebond : énergie excédentaire restituée → pilote repoussé vers le haut",
        "Stabilisation : oscillations amorties par hystérésis des cames"
      ],
      gnn_chain: ["gnn_aero", "gnn_contact", "gnn_cam_profile", "gnn_structural", "gnn_kinematics"]
    },
    {
      name: "🏄 Carving frontside sur dune",
      sequence: [
        "Engagement carre toeside : poids transféré côté front",
        "Poulie centrale : transfère énergie heelside → toeside",
        "Lame toeside : compression max → grip carre d'attaque",
        "Lame heelside : détente progressive → force étalée (flat)",
        "Résultat : surface de contact backside maximisée → anti-verrouillage",
        "Trajectoire : courbe fluide sans accrochage ni dérapage"
      ],
      gnn_chain: ["gnn_kinematics", "gnn_cam_profile", "gnn_structural", "gnn_contact"]
    },
    {
      name: "🚀 Décollage catapulte",
      sequence: [
        "Précharge : pilote debout, poids stocké au valley des cames",
        "Chargement : pilote fléchit → compression additionnelle au-delà du valley",
        "Orientation aile : angle d'attaque max → portance maximum",
        "Déclenchement : extension jambes → cames passent le pic → restitution explosive",
        "Catapulte : énergie lames + poussée pilote + portance aile → take-off",
        "Vol : transition vers vol plané, lames reviennent au let-off minimum"
      ],
      gnn_chain: ["gnn_cam_profile", "gnn_structural", "gnn_kinematics", "gnn_aero"]
    }
  ],

  optimization_targets: [
    { name: "Profil de came", desc: "Forme excentrique optimale pour courbe F(x) cible avec let-off 65-80%", priority: "CRITIQUE" },
    { name: "Épaisseur lame variable", desc: "Profil d'épaisseur le long de la lame pour réponse non-linéaire souhaitée", priority: "HAUTE" },
    { name: "Ratio poulie", desc: "Ratio de transfert G/D optimal pour carving fluide sans verrouillage", priority: "HAUTE" },
    { name: "Géométrie bras", desc: "Topologie bras cantilever pour masse min / rigidité max", priority: "MOYENNE" },
    { name: "Point d'attache harnais", desc: "Hauteur et angle pour couplage optimal poids-compression", priority: "MOYENNE" },
    { name: "Durée de vie fatigue", desc: "Cycles avant rupture lame sous chargement dynamique", priority: "HAUTE" },
  ]
};

const SubsystemCard = ({ sub, isOpen, onToggle }) => (
  <div style={{
    marginBottom: 10, borderRadius: 10,
    border: `1.5px solid ${sub.color}22`,
    background: "white", overflow: "hidden"
  }}>
    <div onClick={onToggle} style={{
      padding: "12px 16px", cursor: "pointer",
      display: "flex", alignItems: "center", gap: 10,
      background: isOpen ? `${sub.color}08` : "white"
    }}>
      <span style={{ fontSize: 20 }}>{sub.icon}</span>
      <div style={{ flex: 1 }}>
        <div style={{ fontFamily: "'JetBrains Mono', monospace", fontSize: 14, fontWeight: 700, color: sub.color }}>
          {sub.title}
        </div>
        <div style={{ fontSize: 11, color: "#9ca3af", fontFamily: "'IBM Plex Sans', sans-serif" }}>
          Principe : {sub.principle}
        </div>
      </div>
      <span style={{ color: sub.color, fontSize: 12, transform: isOpen ? "rotate(90deg)" : "rotate(0deg)", transition: "transform 0.2s" }}>▶</span>
    </div>
    {isOpen && (
      <div style={{ padding: "0 16px 16px" }}>
        <pre style={{
          fontFamily: "'IBM Plex Sans', sans-serif", fontSize: 12, lineHeight: 1.7,
          color: "#374151", whiteSpace: "pre-wrap", margin: "8px 0 12px",
          padding: 12, background: "#f9fafb", borderRadius: 8, border: "1px solid #f3f4f6"
        }}>
          {sub.detail}
        </pre>
        <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 6 }}>
          {sub.params.map((p, i) => (
            <div key={i} style={{
              padding: "8px 10px", borderRadius: 6,
              background: `${sub.color}06`, border: `1px solid ${sub.color}15`
            }}>
              <div style={{ fontFamily: "'JetBrains Mono', monospace", fontSize: 11, color: sub.color, fontWeight: 600 }}>
                {p.name}
              </div>
              <div style={{ fontSize: 13, fontWeight: 700, color: "#1f2937", margin: "2px 0" }}>{p.value}</div>
              <div style={{ fontSize: 10, color: "#9ca3af" }}>{p.desc}</div>
            </div>
          ))}
        </div>
      </div>
    )}
  </div>
);

const ScenarioCard = ({ scenario }) => {
  const [open, setOpen] = useState(false);
  return (
    <div style={{
      marginBottom: 8, borderRadius: 8, border: "1px solid #e5e7eb",
      background: "white", overflow: "hidden"
    }}>
      <div onClick={() => setOpen(!open)} style={{
        padding: "10px 14px", cursor: "pointer",
        display: "flex", justifyContent: "space-between", alignItems: "center"
      }}>
        <span style={{ fontFamily: "'JetBrains Mono', monospace", fontSize: 13, fontWeight: 600 }}>
          {scenario.name}
        </span>
        <span style={{ fontSize: 10, color: "#9ca3af" }}>{open ? "▼" : "▶"}</span>
      </div>
      {open && (
        <div style={{ padding: "0 14px 12px" }}>
          {scenario.sequence.map((step, i) => (
            <div key={i} style={{
              display: "flex", gap: 8, alignItems: "flex-start",
              padding: "4px 0", fontSize: 12, color: "#4b5563",
              fontFamily: "'IBM Plex Sans', sans-serif"
            }}>
              <span style={{
                fontFamily: "'JetBrains Mono', monospace", fontSize: 10,
                color: "#9ca3af", minWidth: 16, marginTop: 2
              }}>{i + 1}.</span>
              {step}
            </div>
          ))}
          <div style={{
            marginTop: 8, padding: "6px 10px", borderRadius: 6,
            background: "#fef3c7", border: "1px solid #fcd34d",
            fontFamily: "'JetBrains Mono', monospace", fontSize: 10, color: "#92400e"
          }}>
            GNN chain: {scenario.gnn_chain.join(" → ")}
          </div>
        </div>
      )}
    </div>
  );
};

export default function App() {
  const [openSubs, setOpenSubs] = useState(new Set(["cam_compound"]));
  const [activeTab, setActiveTab] = useState("system");

  const toggleSub = (id) => {
    setOpenSubs(prev => {
      const next = new Set(prev);
      next.has(id) ? next.delete(id) : next.add(id);
      return next;
    });
  };

  const tabs = [
    { id: "system", label: "Sous-systèmes" },
    { id: "scenarios", label: "Scénarios" },
    { id: "optim", label: "Optimisation" },
    { id: "spec", label: "JSON Spec" },
  ];

  const jsonSpec = JSON.stringify({
    system: "DuneCantilever_MK1",
    version: "0.2.0",
    architecture: {
      type: "dual_blade_compound_cam_cantilever",
      symmetry: "bilateral_longitudinal",
      wheel: "monowheel_central",
      coupling: "central_pulley_differential"
    },
    cam_system: {
      type: "compound_bow_eccentric",
      let_off_percent: "65-80",
      profile: "asymmetric_eccentric",
      peak_force_N: 1200,
      valley_force_N: 250,
      draw_length_mm: "120-180"
    },
    blades: {
      count: 2,
      layout: "symmetric_lateral",
      material: "fiberglass_E_S_composite",
      length_mm: "400-600",
      thickness_mm: "8-14_variable",
      coupling: "central_pulley_dyneema_cable",
      behavior: {
        frontside_carve: "max_compression_blade_toeside",
        backside_carve: "progressive_release_blade_heelside",
        effect: "anti_lock_force_distribution_flat"
      }
    },
    cantilever: {
      arms: {
        count: 2,
        layout: "symmetric_bilateral",
        material: "alu_7075_T6_or_titanium_Gr5",
        articulation: ["pivot_upper_deck", "pivot_lower_axle", "blade_attach"]
      },
      wheel: {
        type: "monowheel_pneumatic",
        diameter_mm: "200-300",
        position: "central"
      }
    },
    pilot_coupling: {
      harness: "seat_harness_kite",
      mass_kg: 80,
      kitewing: {
        type: "rigid_delta",
        area_m2: "3-5",
        attach: "spreader_bar"
      },
      weight_utilization: "compression_via_cam_letoff"
    },
    constraints: {
      objective_primary: "minimize_total_mass",
      objective_secondary: "maximize_rebound_energy",
      objective_tertiary: "maximize_fatigue_life",
      scenario_primary: "slope_flight_landing_rebound",
      scenario_secondary: "frontside_dune_carving",
      scenario_tertiary: "catapult_takeoff"
    },
    gnn_modules_required: [
      "gnn_cam_profile_optimizer",
      "gnn_structural_blade_deformation",
      "gnn_contact_impact_rebound",
      "gnn_kinematics_multibody",
      "gnn_aero_kitewing",
      "gnn_fatigue_composite"
    ]
  }, null, 2);

  return (
    <div style={{
      minHeight: "100vh",
      background: "linear-gradient(180deg, #0f172a 0%, #1e293b 100%)",
      padding: "20px 12px",
      fontFamily: "'IBM Plex Sans', -apple-system, sans-serif"
    }}>
      <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;600;700&family=IBM+Plex+Sans:wght@400;500;600;700&display=swap" rel="stylesheet" />

      <div style={{ maxWidth: 700, margin: "0 auto" }}>
        <div style={{ textAlign: "center", marginBottom: 24 }}>
          <div style={{
            fontFamily: "'JetBrains Mono', monospace",
            fontSize: 10, fontWeight: 600, color: "#f59e0b",
            textTransform: "uppercase", letterSpacing: 4, marginBottom: 6
          }}>
            SPEC v0.2.0
          </div>
          <h1 style={{
            fontFamily: "'JetBrains Mono', monospace",
            fontSize: 22, fontWeight: 700, color: "#f1f5f9",
            lineHeight: 1.3, margin: 0
          }}>
            DuneCantilever MK1
          </h1>
          <p style={{
            fontSize: 13, color: "#94a3b8", margin: "6px 0 0",
            fontFamily: "'IBM Plex Sans', sans-serif"
          }}>
            Cantilever monowheel · Cames compound · Double lame FV · Poulie différentielle · Kitewing
          </p>

          <div style={{
            display: "inline-block", marginTop: 12, padding: "8px 14px",
            borderRadius: 8, background: "#1e293b", border: "1px solid #334155",
            fontFamily: "'JetBrains Mono', monospace", fontSize: 11, color: "#94a3b8"
          }}>
            <span style={{ color: "#f59e0b" }}>⚙ Cames</span>
            {" → "}
            <span style={{ color: "#059669" }}>🌿 2× Lames</span>
            {" ↔ "}
            <span style={{ color: "#7c3aed" }}>🔄 Poulie</span>
            {" → "}
            <span style={{ color: "#0369a1" }}>🦾 2× Bras</span>
            {" → "}
            <span style={{ color: "#b45309" }}>🪂 Harnais</span>
            {" + "}
            <span style={{ color: "#6d28d9" }}>🪁 Kitewing</span>
          </div>
        </div>

        {/* Schéma ASCII du système */}
        <div style={{
          padding: 16, borderRadius: 10, marginBottom: 16,
          background: "#0f172a", border: "1px solid #334155",
          fontFamily: "'JetBrains Mono', monospace", fontSize: 10,
          color: "#cbd5e1", lineHeight: 1.6, overflowX: "auto",
          whiteSpace: "pre"
        }}>
{`                        🪁 Kitewing
                           |
                     [Spreader Bar]
                           |
                      🪂 Harnais ←── Pilote 80kg
                           |
        ┌──────────────────┼──────────────────┐
        │              [Deck Board]            │
        │                  │                   │
   [Pivot Sup G]      [Poulie 🔄]       [Pivot Sup D]
        │              /       \\              │
   [Bras G 🦾]    [Câble]   [Câble]     [Bras D 🦾]
        │           /             \\           │
   [Came G ⚙]←────┘               └────→[Came D ⚙]
        │                                     │
   [Lame G 🌿]                         [Lame D 🌿]
        │                                     │
   [Pivot Inf G]                       [Pivot Inf D]
        └──────────[Axe Monowheel]────────────┘
                        🛞
                   ═══════════════
                     Dune / Sol`}
        </div>

        {/* Tabs */}
        <div style={{ display: "flex", gap: 4, marginBottom: 12 }}>
          {tabs.map(tab => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              style={{
                flex: 1, padding: "8px 4px", borderRadius: 6,
                border: activeTab === tab.id ? "1.5px solid #f59e0b" : "1px solid #334155",
                background: activeTab === tab.id ? "#f59e0b15" : "#1e293b",
                color: activeTab === tab.id ? "#f59e0b" : "#64748b",
                fontFamily: "'JetBrains Mono', monospace",
                fontSize: 11, fontWeight: 600, cursor: "pointer"
              }}
            >
              {tab.label}
            </button>
          ))}
        </div>

        {/* Tab content */}
        <div style={{
          padding: 16, borderRadius: 10,
          background: "#f8fafc", border: "1px solid #e2e8f0"
        }}>
          {activeTab === "system" && (
            <>
              {systemSpec.subsystems.map(sub => (
                <SubsystemCard
                  key={sub.id}
                  sub={sub}
                  isOpen={openSubs.has(sub.id)}
                  onToggle={() => toggleSub(sub.id)}
                />
              ))}
              <button
                onClick={() => {
                  const all = new Set(systemSpec.subsystems.map(s => s.id));
                  setOpenSubs(prev => prev.size === all.size ? new Set() : all);
                }}
                style={{
                  width: "100%", padding: 8, borderRadius: 6,
                  border: "1px solid #d1d5db", background: "white",
                  fontSize: 11, cursor: "pointer", color: "#6b7280",
                  fontFamily: "'JetBrains Mono', monospace"
                }}
              >
                {openSubs.size === systemSpec.subsystems.length ? "⊟ Tout fermer" : "⊞ Tout ouvrir"}
              </button>
            </>
          )}

          {activeTab === "scenarios" && (
            <>
              <div style={{ fontSize: 12, color: "#6b7280", marginBottom: 10, fontFamily: "'IBM Plex Sans', sans-serif" }}>
                Scénarios de simulation avec chaîne de GNN associée
              </div>
              {systemSpec.scenarios.map((s, i) => (
                <ScenarioCard key={i} scenario={s} />
              ))}
            </>
          )}

          {activeTab === "optim" && (
            <>
              <div style={{ fontSize: 12, color: "#6b7280", marginBottom: 10, fontFamily: "'IBM Plex Sans', sans-serif" }}>
                Variables d'optimisation pour le design Pareto-optimal
              </div>
              {systemSpec.optimization_targets.map((t, i) => (
                <div key={i} style={{
                  padding: "10px 14px", marginBottom: 6, borderRadius: 8,
                  background: "white", border: "1px solid #e5e7eb",
                  display: "flex", justifyContent: "space-between", alignItems: "center"
                }}>
                  <div>
                    <div style={{ fontFamily: "'JetBrains Mono', monospace", fontSize: 13, fontWeight: 600, color: "#1f2937" }}>
                      {t.name}
                    </div>
                    <div style={{ fontSize: 11, color: "#6b7280", marginTop: 2 }}>{t.desc}</div>
                  </div>
                  <span style={{
                    padding: "3px 8px", borderRadius: 4, fontSize: 10, fontWeight: 700,
                    fontFamily: "'JetBrains Mono', monospace",
                    background: t.priority === "CRITIQUE" ? "#fef2f2" : t.priority === "HAUTE" ? "#fffbeb" : "#f0fdf4",
                    color: t.priority === "CRITIQUE" ? "#dc2626" : t.priority === "HAUTE" ? "#d97706" : "#059669",
                    border: `1px solid ${t.priority === "CRITIQUE" ? "#fca5a5" : t.priority === "HAUTE" ? "#fcd34d" : "#86efac"}`
                  }}>
                    {t.priority}
                  </span>
                </div>
              ))}
            </>
          )}

          {activeTab === "spec" && (
            <div style={{
              padding: 14, borderRadius: 8, background: "#1e1b2e",
              fontFamily: "'JetBrains Mono', monospace", fontSize: 10,
              color: "#e2e8f0", lineHeight: 1.5, overflow: "auto",
              whiteSpace: "pre", maxHeight: 500
            }}>
              <div style={{ color: "#a78bfa", fontWeight: 700, marginBottom: 6, fontSize: 11 }}>
                // DuneCantilever_MK1 — Agent-ready specification
              </div>
              {jsonSpec}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
