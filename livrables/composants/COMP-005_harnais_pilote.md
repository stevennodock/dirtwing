# COMP-005 — Harnais pilote

## Fonction

Permet au pilote de s'asseoir, connecté au pied de mât articulé, de telle sorte que son poids vienne comprimer le pied de mât et ses 2 ressorts.
Le harnais doit permettre une assise **non attachée** type parapente : le pilote peut se dégager (s'éjecter) à volonté en cas de problème.

## Rôle dans le système

```
                 Pilote 80 kg
                    │
              ┌─────┴─────┐
              │  HARNAIS   │
              │  (assise)  │
              │            │
              │  ← Non attaché : éjection libre
              │            │
              └─────┬──────┘
                    │
              [Compression par poids]
                    │ 785 N
                    ▼
              PIED DE MÂT (COMP-001)
```

## Principe : assise éjectable

**Ce n'est PAS un harnais de parapente** (attaché, impossible de se dégager vite).

C'est un **siège/sellette** sur lequel le pilote est **posé** :
- Le poids du pilote suffit à comprimer le système
- En cas de problème (fort vent, perte de contrôle), le pilote se lève et se dégage
- Aucun mécanisme de verrouillage ne retient le pilote
- Temps d'éjection cible : < 1 seconde (réflexe naturel de se lever)

## Sous-composants

### SC-005.1 — Sellette / assise

| Paramètre | Valeur | Notes |
|---|---|---|
| Type | Sellette semi-rigide | Coque + mousse |
| Matériau coque | Composite carbone/kevlar ou PE | Résistant aux impacts |
| Rembourrage | Mousse EVA + néoprène | Confort + absorption |
| Forme | Ergonomique, cuillère | Maintien latéral sans retenir |
| Masse | < 1.5 kg | Légèreté prioritaire |
| Largeur assise | 300-400 mm | Standard sellette kite |

### SC-005.2 — Sangle ventrale (optionnelle)

| Paramètre | Valeur | Notes |
|---|---|---|
| Type | Ceinture large type kitesurf | Pas de cuissardes |
| Largeur | 80-120 mm | Répartition pression |
| Fermeture | Boucle rapide à libération | Un geste pour ouvrir |
| Fonction | Stabilisation latérale uniquement | N'empêche PAS l'éjection |
| Alternative | Pas de sangle du tout | Si assise suffisamment profilée |

### SC-005.3 — Interface pied de mât

| Paramètre | Valeur | Notes |
|---|---|---|
| Type | Glissière + butée | La sellette s'emboîte sur le mât |
| Orientation | Pilote face AV de la board | Stance snowboarder |
| Dégagement | Vertical (se lever) | Mouvement naturel |
| Aucun crochet/mousqueton | **CRITIQUE** | Pas d'accroche qui pourrait retenir |

### SC-005.4 — [FUTUR] Interface kitewing / kite

| Paramètre | Valeur | Notes |
|---|---|---|
| Type | Spreader bar ou crochet chicken loop | Selon kite ou kitewing |
| Position | Devant le pilote, au niveau du ventre | Standard kitesurf |
| Compatibilité | Kitewing (delta rigide) ET voile de kite souple | Polyvalent |
| Spécification | DIFFÉRÉE → COMP-006 | À détailler plus tard |

## Scénarios de sécurité

### Éjection par vent fort
```
1. Rafale → pilote déstabilisé
2. Pilote lâche la kitewing (ou elle est arrachée)
3. Pilote se lève de la sellette → dégagement instantané
4. DirtWing tombe au sol (ressorts en détente)
5. Pilote debout, libre de ses mouvements
```

### Éjection par perte de contrôle
```
1. Virage trop serré / vitesse excessive
2. Pilote sent la perte de contrôle
3. Pilote se lève / se jette sur le côté
4. Aucune attache ne le retient
5. Séparation pilote ↔ DirtWing immédiate
```

### Non-éjection : fonctionnement normal
```
1. Pilote assis, poids compresse le système
2. Forces latérales (carve) → maintenu par la forme de la sellette
3. Forces verticales (rebond) → maintenu par la gravité + inertie
4. Le pilote CHOISIT activement de rester assis
```

## Ergonomie

### Stance pilote

```
Vue latérale :

              ┌─── Pilote ───┐
              │    debout/    │
              │    semi-assis │
              │               │
              └──┬────────┬───┘
                 │ Sellette│
                 │ (COMP-005)
                 │        │
            ┌────┴────────┴────┐
            │      POD         │
            │  [AV]  🛞  [AR] │
            └──────────────────┘
```

- Position : entre debout et assis (type tabouret haut)
- Le pilote peut passer de assis à debout fluidement
- Genoux fléchis pour absorption et contrôle
- Centre de gravité variable selon posture

## Contraintes Fusion360

- **Ergonomic study** : validation posture pilote (mannequin 80kg)
- **Contact Set** : sellette ↔ pied de mât (interface non rigide)
- **Gravity load** : 785N vertical sur la sellette
- **Dynamic analysis** : forces en carve latéral (centrifuge)
- **Clearance check** : dégagement vertical libre (éjection)

## Fichiers source associés

- `config/default_params.yaml` — Masse pilote, hauteur point attache
- `specs/dunecantilever_v0.2.json` — Spec harnais
