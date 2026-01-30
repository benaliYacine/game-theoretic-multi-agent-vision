# Game-Theoretic Approaches for Multi-Agent Vision Systems

## Project Overview

This project applies game theory concepts (normal-form games, best responses, Nash equilibria, Pareto efficiency, etc.) to problems in computer vision involving multiple agents (cameras) that must coordinate their decisions.

## Project Description

### Camera Networks for Sports Analytics

**"Sports Analytics Director": Cameras Competing to Capture Key Actions**

In modern sports broadcasting, multiple PTZ (pan-tilt-zoom) cameras are placed around a field. A key challenge is deciding where each camera should point and how to zoom in real time to capture the most informative and engaging views.

We model the live directing problem as a **coordination game** between cameras:
- They should collectively maximize viewer satisfaction and coverage of important actions
- While avoiding wasting resources by all zooming on the same region
- This is a coordination game with diversity: cameras must coordinate to cover different aspects

### Game-Theoretic Structure

**Players:** PTZ cameras positioned around a 2D sports field

**Strategies (6 View Presets):**
- `BALL_CLOSE` - Tight zoom following the ball
- `BALL_MEDIUM` - Medium zoom following the ball
- `TACTICAL_WIDE` - Wide view of midfield
- `GOAL_WIDE` - Wide view of goal area
- `GOAL_MOUTH_CLOSE` - Close-up on goal mouth
- `CROWD_REACTION` - View of crowd/bench area

**Payoff Structure:**
```
Payoff = Base Interest - Redundancy Penalty + Coordination Bonus
```
- **Base Interest:** Value of content captured (depends on ball position, zone)
- **Redundancy Penalty:** Heavy penalty for overlapping or identical views
- **Coordination Bonus:** Reward for complementary camera setups

**Nash Equilibria:** Stable role assignments where no camera can unilaterally improve its payoff by changing strategy.

---

## Project Structure

```
game-theoretic-multi-agent-vision/
├── src/
│   ├── simulation/              # Environment simulation (Person A)
│   │   ├── field.py             # 2D field with interest map
│   │   ├── ball.py              # Ball movement with bouncing
│   │   └── player.py            # Player movement
│   ├── game_theory/             # Core game theory engine (Person B)
│   │   ├── presets.py           # 6 view presets with FOV geometry
│   │   ├── payoff_calculator.py # Payoff function implementation
│   │   ├── game_matrix.py       # 6x6 payoff matrix computation
│   │   ├── equilibrium.py       # Nash equilibria, dominated strategies, Pareto
│   │   ├── camera_agent.py      # Intelligent camera agents (Person C)
│   │   └── director.py          # Real-time coordination
│   ├── analysis/                # Experiments and evaluation (Person C)
│   │   └── run_experiments.py   # Full experiment suite
│   └── camera/                  # Legacy camera code
├── docs/                        # Documentation (Person B)
│   ├── scenario_snapshots.md    # Payoff tables and NE for 3 scenarios
│   └── payoff_formula.md        # Detailed payoff formula documentation
├── context/                     # Project management
│   ├── progress_tracker.md      # Progress tracking
│   ├── team_roles.md            # Role assignments
│   ├── project_proposal.md      # Original proposal
│   └── project_feedback_summary.md  # Feedback from review
├── test_simulation.py           # Simulation tests
├── test_game_theory.py          # Game theory visualization
├── stadium_viz.gif              # Demo animation
├── experiment_comparison.png    # Comparison plot (generated)
├── requirements.txt             # Dependencies
└── README.md
```

---

## Installation

```bash
# Clone the repository
git clone <repository-url>
cd game-theoretic-multi-agent-vision

# Install dependencies
pip install -r requirements.txt
```

**Requirements:**
- Python 3.8+
- NumPy
- Matplotlib
- SciPy

---

## Usage

### Run Full Experiment Suite

```bash
python -m src.analysis.run_experiments
```

This runs:
- **Game-theoretic methods:** Best Response, Best Response + Penalty, Nash Equilibrium, Fictitious Play
- **Baselines:** All Follow Ball, Fixed Roles, Greedy Independent

**Outputs:**
- Summary metrics table (printed to console)
- `experiment_comparison.png` - 4-panel comparison plot

### Generate Visualization Demo

```bash
python test_game_theory.py
```

**Output:** `stadium_viz.gif` - Animation showing cameras coordinating in real-time

### Run Equilibrium Analysis

```python
from src.game_theory.game_matrix import GameMatrix
from src.game_theory.equilibrium import EquilibriumAnalyzer

# Define game state
state = {
    "ball_pos": [85, 30],  # Attack scenario
    "player_positions": [[80, 25], [82, 35], [88, 30]],
    "field_dim": (100, 60)
}

# Compute game matrix
game = GameMatrix()
game.compute(state)

# Run full analysis
analyzer = EquilibriumAnalyzer(game.payoff_matrix_p1, game.payoff_matrix_p2)
print(analyzer.format_analysis())
```

---

## Key Results

### Metrics Comparison

| Method | Avg Coverage | Avg Redundancy | Diversity | Switch Rate |
|--------|:------------:|:--------------:|:---------:|:-----------:|
| Best Response | High | Low | High | Medium |
| Nash Equilibrium | High | Low | High | Low |
| Fictitious Play | High | Low | High | Medium |
| All Follow Ball | Low | **Very High** | Low | Low |
| Fixed Roles | Medium | Low | High | None |
| Greedy | Medium | Medium | Medium | High |

### Key Findings

1. **Game-theoretic methods outperform baselines** in coverage while maintaining diversity
2. **All Follow Ball is dominated** - heavy redundancy penalty makes it suboptimal
3. **Nash equilibria provide stable, diverse coverage** with minimal switching
4. **Switching penalty improves smoothness** without significantly reducing coverage

---

## Documentation

- **[Payoff Formula](docs/payoff_formula.md)** - Detailed explanation of the payoff function with weights and rationale
- **[Scenario Snapshots](docs/scenario_snapshots.md)** - Payoff tables and Nash equilibria for midfield, attack, and set piece scenarios
- **[Progress Tracker](context/progress_tracker.md)** - Development progress and task tracking

---

## Team

| Role | Responsibility |
|------|----------------|
| **Person A** | Simulation & Environment (field, ball, players, presets) |
| **Person B** | Game Modeling & Equilibrium (payoff, Nash, Pareto, documentation) |
| **Person C** | Dynamics & Experiments (agents, baselines, metrics, plots) |
| **Person D** | Report & Slides (integration, writing) |

---

## Course Context

This project is part of a Game Theory course, demonstrating:
- Normal-form games with finite strategy sets
- Best response dynamics and convergence
- Pure and mixed Nash equilibria
- Dominated strategy elimination
- Pareto efficiency and social optimum
- Coordination games with diversity incentives

---

## License

MIT License - See LICENSE file for details.
