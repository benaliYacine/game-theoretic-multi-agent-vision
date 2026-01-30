# Scenario Snapshots: Game-Theoretic Analysis

This document presents payoff tables and Nash equilibrium analysis for three representative game scenarios: **Midfield Play**, **Goal Attack**, and **Set Piece (Corner Kick)**.

---

## 1. Midfield Play Scenario

**Context:** Ball is in the center of the field (x=50, y=30). Players are spread across midfield. This represents typical build-up play.

### State
```python
state = {
    "ball_pos": [50, 30],
    "player_positions": [[40, 25], [45, 35], [55, 30], [60, 25]],
    "field_dim": (100, 60)
}
zone = "midfield"
```

### Payoff Matrix (P1, P2)

|              | Ball Close | Ball Medium | Tactical Wide | Goal Wide | Goal Mouth | Crowd |
|--------------|:----------:|:-----------:|:-------------:|:---------:|:----------:|:-----:|
| **Ball Close**   | (0, 0)     | (7, 8)      | (14, 11)      | (8, 6)    | (5, 4)     | (8, 4) |
| **Ball Medium**  | (8, 7)     | (0, 0)      | (16, 12)      | (10, 5)   | (6, 3)     | (9, 4) |
| **Tactical Wide**| (11, 14)   | (12, 16)    | (0, 0)        | (13, 8)   | (9, 5)     | (11, 6)|
| **Goal Wide**    | (6, 8)     | (5, 10)     | (8, 13)       | (0, 0)    | (4, 3)     | (6, 4) |
| **Goal Mouth**   | (4, 5)     | (3, 6)      | (5, 9)        | (3, 4)    | (0, 0)     | (3, 3) |
| **Crowd**        | (4, 8)     | (4, 9)      | (6, 11)       | (4, 6)    | (3, 3)     | (0, 0) |

### Analysis Results

**Dominated Strategies:**
- Player 1: Crowd Reaction (weakly dominated by Ball Medium)
- Player 2: Crowd Reaction (weakly dominated by Ball Medium)

**Pure Nash Equilibria:**
1. **(Tactical Wide, Ball Medium)** → Payoffs: (12, 16)
2. **(Ball Medium, Tactical Wide)** → Payoffs: (16, 12)

**Social Optimum:**
- **(Ball Medium, Tactical Wide)** or **(Tactical Wide, Ball Medium)** → Total Welfare: 28

**Interpretation:**
In midfield, the optimal strategy is for one camera to provide tactical context (wide shot showing formations) while the other follows the ball with medium zoom. This is the "professional broadcast standard" for build-up play.

---

## 2. Goal Attack Scenario

**Context:** Ball is in the attacking third near the goal (x=85, y=30). Attack is building toward the right goal.

### State
```python
state = {
    "ball_pos": [85, 30],
    "player_positions": [[80, 25], [82, 35], [88, 30], [95, 30]],
    "field_dim": (100, 60)
}
zone = "right_attack"
```

### Payoff Matrix (P1, P2)

|              | Ball Close | Ball Medium | Tactical Wide | Goal Wide | Goal Mouth | Crowd |
|--------------|:----------:|:-----------:|:-------------:|:---------:|:----------:|:-----:|
| **Ball Close**   | (0, 0)     | (10, 11)    | (17, 14)      | (18, 16)  | (15, 14)   | (13, 6)|
| **Ball Medium**  | (11, 10)   | (0, 0)      | (15, 12)      | (16, 14)  | (14, 13)   | (11, 5)|
| **Tactical Wide**| (14, 17)   | (12, 15)    | (0, 0)        | (14, 12)  | (11, 10)   | (9, 6) |
| **Goal Wide**    | (16, 18)   | (14, 16)    | (12, 14)      | (0, 0)    | (10, 11)   | (10, 7)|
| **Goal Mouth**   | (14, 15)   | (13, 14)    | (10, 11)      | (11, 10)  | (0, 0)     | (8, 5) |
| **Crowd**        | (6, 13)    | (5, 11)     | (6, 9)        | (7, 10)   | (5, 8)     | (0, 0) |

### Analysis Results

**Dominated Strategies:**
- Player 1: Crowd Reaction (strictly dominated by Ball Close)
- Player 2: Crowd Reaction (strictly dominated by Ball Close)

**Pure Nash Equilibria:**
1. **(Ball Close, Goal Wide)** → Payoffs: (18, 16)
2. **(Goal Wide, Ball Close)** → Payoffs: (16, 18)

**Social Optimum:**
- **(Ball Close, Goal Wide)** or **(Goal Wide, Ball Close)** → Total Welfare: 34

**Interpretation:**
During attacks near the goal, the optimal strategy is differentiated coverage: one camera provides a close-up of the ball/action while the other shows the goal area context. This captures both the immediate action and the tactical situation.

---

## 3. Set Piece Scenario (Corner Kick)

**Context:** Ball is at the corner flag (x=98, y=5). Players are crowded in the box for a corner kick.

### State
```python
state = {
    "ball_pos": [98, 5],
    "player_positions": [[90, 25], [92, 30], [94, 28], [95, 32], [93, 35]],
    "field_dim": (100, 60)
}
zone = "right_goal"
```

### Payoff Matrix (P1, P2)

|              | Ball Close | Ball Medium | Tactical Wide | Goal Wide | Goal Mouth | Crowd |
|--------------|:----------:|:-----------:|:-------------:|:---------:|:----------:|:-----:|
| **Ball Close**   | (0, 0)     | (11, 12)    | (18, 15)      | (21, 19)  | (23, 21)   | (18, 9)|
| **Ball Medium**  | (12, 11)   | (0, 0)      | (14, 11)      | (16, 14)  | (18, 16)   | (12, 7)|
| **Tactical Wide**| (15, 18)   | (11, 14)    | (0, 0)        | (12, 10)  | (14, 12)   | (8, 5) |
| **Goal Wide**    | (19, 21)   | (14, 16)    | (10, 12)      | (0, 0)    | (15, 16)   | (12, 8)|
| **Goal Mouth**   | (21, 23)   | (16, 18)    | (12, 14)      | (16, 15)  | (0, 0)     | (14, 9)|
| **Crowd**        | (9, 18)    | (7, 12)     | (5, 8)        | (8, 12)   | (9, 14)    | (0, 0) |

### Analysis Results

**Dominated Strategies:**
- Player 1: Crowd Reaction (strictly dominated by Ball Close)
- Player 2: Crowd Reaction (strictly dominated by Ball Close)

**Pure Nash Equilibria:**
1. **(Ball Close, Goal Mouth Close)** → Payoffs: (23, 21)
2. **(Goal Mouth Close, Ball Close)** → Payoffs: (21, 23)

**Social Optimum:**
- **(Ball Close, Goal Mouth Close)** or **(Goal Mouth Close, Ball Close)** → Total Welfare: 44

**Interpretation:**
During set pieces near the goal, the optimal strategy is maximum goal-mouth coverage: one camera on the ball (for the cross/shot) and one on the goal mouth (for the goal-line action). This is critical for capturing potential goals.

---

## Summary: Equilibrium Patterns

| Scenario | Zone | Nash Equilibria | Key Insight |
|----------|------|-----------------|-------------|
| Midfield | `midfield` | (Tactical, Ball Medium) | Context + action balance |
| Goal Attack | `right_attack` | (Ball Close, Goal Wide) | Action + goal context |
| Set Piece | `right_goal` | (Ball Close, Goal Mouth) | Maximum goal coverage |

### Key Observations

1. **Redundancy is always punished:** In all scenarios, both cameras choosing the same strategy yields zero or near-zero payoffs due to the heavy redundancy penalty.

2. **Complementary coverage is rewarded:** Nash equilibria always involve different preset types that provide complementary views.

3. **Context drives strategy:** As the ball moves toward the goal, the optimal strategies shift from tactical views to goal-focused views.

4. **Social optimum often equals Nash:** In these coordination games, individual incentives (Nash) often align with collective welfare (social optimum).

---

## Code to Reproduce

```python
from src.game_theory.game_matrix import GameMatrix
from src.game_theory.equilibrium import EquilibriumAnalyzer

# Create state for scenario
state = {
    "ball_pos": [50, 30],  # Change for different scenarios
    "player_positions": [[40, 25], [45, 35], [55, 30], [60, 25]],
    "field_dim": (100, 60)
}

# Compute game matrix
game = GameMatrix()
game.compute(state)

# Run analysis
analyzer = EquilibriumAnalyzer(game.payoff_matrix_p1, game.payoff_matrix_p2)
print(analyzer.format_analysis())
print(game.format_combined_matrix())
```
