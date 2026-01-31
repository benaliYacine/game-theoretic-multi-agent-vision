# Project Progress Tracker

**Last Updated:** January 30, 2026 (v2 - Multi-Camera Update)

---

## Overview

This document tracks the progress of each team role and identifies dependencies between tasks. Use this to understand what's been completed, what's in progress, and what's blocking other work.

---

## Quick Status Summary

| Role                                | Owner | Status   | Progress    |
| ----------------------------------- | ----- | -------- | ----------- |
| **A** - Simulation & Environment    | TBD   | COMPLETE | 100%        |
| **B** - Game Modeling + Equilibrium | TBD   | COMPLETE | 100%        |
| **C** - Dynamics/Experiments        | TBD   | COMPLETE | 100%        |
| **D** - Report + Slides             | TBD   | READY    | Can proceed |

---

## Dependency Flow

```
┌─────────────────┐
│   PERSON A      │
│  (Simulation)   │
│    DONE      │
└────────┬────────┘
         │ presets + FOV geometry + state_t
         ▼
┌─────────────────┐
│   PERSON B      │
│ (Game Modeling) │
│    DONE      │
└────────┬────────┘
         │ payoff formula + equilibrium functions + docs
         ▼
┌─────────────────┐
│   PERSON C      │
│  (Experiments)  │
│    DONE      │
└────────┬────────┘
         │ plots + tables + figures
         ▼
┌─────────────────┐
│   PERSON D      │
│ (Report/Slides) │──────► All inputs ready!
│   READY      │
└─────────────────┘
```

**All technical work is complete. Person D can now write the report and slides.**

---

## Person A — Simulation & Environment Owner

### Completed Tasks (100%)

| Task                                  | File(s)                                             | Status |
| ------------------------------------- | --------------------------------------------------- | ------ |
| Build 2D field simulator              | `src/simulation/field.py`                           | Done   |
| Ball trajectories (bouncing + jitter) | `src/simulation/ball.py`                            | Done   |
| Player movement (follow ball)         | `src/simulation/player.py`                          | Done   |
| Interest map generation               | `src/simulation/field.py` → `get_interest_map()`    | Done   |
| `state_t` generator                   | `src/simulation/field.py` → `get_state()`           | Done   |
| Define 6 view presets                 | `src/game_theory/presets.py`                        | Done   |
| FOV geometry (coverage box)           | `src/game_theory/presets.py` → `get_coverage_box()` | Done   |
| Basic visualization                   | `test_simulation.py`                                | Done   |
| Stadium visualization (GIF)           | `test_game_theory.py`                               | Done   |

### Deliverables Handed Off

- `state_t` generator → Returns `{ball_pos, player_positions, interest_map, field_dim}`
- List of presets with FOV geometry:
  - `BALL_CLOSE` (zoom: 12, tracks ball)
  - `BALL_MEDIUM` (zoom: 25, tracks ball)
  - `TACTICAL_WIDE` (zoom: 60, fixed center)
  - `GOAL_WIDE` (zoom: 35, fixed on goal)
  - `GOAL_MOUTH_CLOSE` (zoom: 15, fixed on goal mouth)
  - `CROWD_REACTION` (zoom: 20, fixed on crowd)
- Visualization: `stadium_viz.gif` generated

---

## Person B — Game Modeling + Equilibrium Analysis Owner

### Completed Tasks (100%)

| Task                                 | File(s)                                                            | Status |
| ------------------------------------ | ------------------------------------------------------------------ | ------ |
| Payoff function formalized           | `src/game_theory/payoff_calculator.py`                             | Done   |
| Payoff matrix (6×6)                  | `src/game_theory/game_matrix.py`                                   | Done   |
| Dominated strategies detection       | `src/game_theory/equilibrium.py` → `find_dominated_strategies()`   | Done   |
| Best response calculation            | `src/game_theory/equilibrium.py` → `find_best_response()`          | Done   |
| Pure Nash equilibria finder          | `src/game_theory/equilibrium.py` → `find_pure_nash_equilibria()`   | Done   |
| Mixed Nash equilibria finder         | `src/game_theory/equilibrium.py` → `find_mixed_nash_equilibrium()` | Done   |
| Pareto frontier analysis             | `src/game_theory/equilibrium.py` → `find_pareto_frontier()`        | Done   |
| Social optimum finder                | `src/game_theory/equilibrium.py` → `find_social_optimum()`         | Done   |
| Complete analysis wrapper            | `src/game_theory/equilibrium.py` → `EquilibriumAnalyzer`           | Done   |
| **Scenario snapshots documentation** | `docs/scenario_snapshots.md`                                       | Done   |
| **Payoff formula documentation**     | `docs/payoff_formula.md`                                           | Done   |

### Deliverables Handed Off

- Functions available:
  - `payoff(profile, state_t)` → `calculate_payoff(my_preset, opponent_preset, state)`
  - `best_responses(i, profile_-i)` → `find_best_response(payoff_matrix, opponent_idx)`
  - `find_pure_NE()` → `find_pure_nash_equilibria(payoff_p1, payoff_p2)`
- Scenario snapshots (3 scenarios: midfield, goal attack, set piece)
- Payoff formula documentation with weights and rationale

### Payoff Formula Summary (Implemented)

```
Payoff = Base Interest - Redundancy Penalty + Coordination Bonus
```

**Base Interest:** Depends on preset type and ball zone (0-12 points)
**Redundancy Penalty:**

- Same preset type: 15-20 points penalty
- High IoU (>50%): 10×IoU penalty
  **Coordination Bonus:** Complementary pairs get 2-11 points bonus depending on zone

---

## Person C — Dynamics/Experiments + Evaluation Owner

### Completed Tasks (100%)

| Task                             | File(s)                                                 | Status |
| -------------------------------- | ------------------------------------------------------- | ------ |
| Camera agent class               | `src/game_theory/camera_agent.py` → `CameraAgent`       | Done   |
| Best-response mode               | `camera_agent.py` → `select_best_response()`            | Done   |
| Nash mode                        | `camera_agent.py` → `select_nash_strategy()`            | Done   |
| Fictitious play mode             | `camera_agent.py` → `select_fictitious_play_strategy()` | Done   |
| Camera coordinator               | `camera_agent.py` → `CameraCoordinator`                 | Done   |
| Director (real-time)             | `src/game_theory/director.py`                           | Done   |
| Convergence analysis             | `camera_agent.py` → `analyze_convergence()`             | Done   |
| **Baseline: All follow ball**    | `src/analysis/run_experiments.py`                       | Done   |
| **Baseline: Fixed roles**        | `src/analysis/run_experiments.py`                       | Done   |
| **Baseline: Greedy independent** | `src/analysis/run_experiments.py`                       | Done   |
| **Experiment script**            | `src/analysis/run_experiments.py`                       | Done   |
| **Coverage metric**              | Sum of payoffs per step                                 | Done   |
| **Redundancy/IoU metric**        | `iou_history` computed each step                        | Done   |
| **Switching rate metric**        | `switch_count` per camera                               | Done   |
| **Switching penalty applied**    | Subtracted from adjusted payoffs                        | Done   |
| **Summary table**                | Printed with all metrics                                | Done   |
| **Combined comparison plot**     | `images/experiment_comparison.png`                      | Done   |

### Experiment Methods Implemented

**Game-Theoretic Methods:**

- Best Response
- Best Response + Switching Penalty
- Nash Equilibrium
- Fictitious Play

**Baselines:**

- All Follow Ball (naive redundancy)
- Fixed Roles (static assignment)
- Greedy Independent (max interest, ignores redundancy)

### Metrics Computed

- **Coverage Score:** Sum of both cameras' payoffs (higher = better)
- **Redundancy (IoU):** Intersection over Union of camera FOVs (lower = better)
- **Diversity:** 1 - Avg IoU (higher = better)
- **Switch Rate:** Fraction of steps with strategy changes (lower = smoother)

---

## Person D — Report + Slides Owner

### Status: READY TO PROCEED

All inputs are now available:

- Comparison plots (methods vs baselines) → `experiment_comparison.png`
- Summary metrics table → printed by `run_experiments.py`
- Demo visualization → `stadium_viz.gif`
- Payoff formula documentation → `docs/payoff_formula.md`
- Scenario snapshots → `docs/scenario_snapshots.md`

### Report Sections (Ready)

| Section                            | Source | Status                               |
| ---------------------------------- | ------ | ------------------------------------ |
| Intro & Motivation                 | All    | Ready to write                       |
| Model (players/strategies/payoffs) | B      | Ready (`docs/payoff_formula.md`)     |
| Equilibrium Analysis               | B      | Ready (`docs/scenario_snapshots.md`) |
| Dynamics + Experiments             | C      | Ready (`experiment_comparison.png`)  |
| Discussion/Limits/Future Work      | All    | Ready to write                       |

### Slides (Ready)

| Slide                | Source | Status                               |
| -------------------- | ------ | ------------------------------------ |
| Problem setup visual | A      | Ready (`stadium_viz.gif`)            |
| Payoff formula       | B      | Ready (`docs/payoff_formula.md`)     |
| Equilibrium results  | B      | Ready (`docs/scenario_snapshots.md`) |
| Dynamics plots       | C      | Ready (`experiment_comparison.png`)  |
| Conclusion           | All    | Ready to write                       |

---

## Code Structure Overview

```
project/
├── src/
│   ├── simulation/
│   │   ├── field.py          ✅ Complete (Person A)
│   │   ├── ball.py           ✅ Complete (Person A)
│   │   └── player.py         ✅ Complete (Person A)
│   ├── camera/
│   │   ├── camera.py         ✅ Complete (legacy)
│   │   └── view_presets.py   ✅ Complete (legacy)
│   ├── game_theory/
│   │   ├── presets.py           ✅ Complete (Person A/B)
│   │   ├── payoff_calculator.py ✅ Complete (Person B)
│   │   ├── game_matrix.py       ✅ Complete (Person B)
│   │   ├── equilibrium.py       ✅ Complete (Person B)
│   │   ├── camera_agent.py      ✅ Complete (Person C)
│   │   └── director.py          ✅ Complete (Person C)
│   └── analysis/
│       ├── __init__.py          ✅ Present
│       └── run_experiments.py   ✅ Complete (Person C)
├── docs/
│   ├── scenario_snapshots.md    ✅ Complete (Person B)
│   └── payoff_formula.md        ✅ Complete (Person B)
├── test_simulation.py           ✅ Complete
├── test_game_theory.py          ✅ Complete
├── stadium_viz.gif              ✅ Generated
└── experiment_comparison.png    ✅ Generated (run experiments)
```

---

## How to Run

### Run Experiments and Generate Comparison Plot

```bash
python -m src.analysis.run_experiments
```

This will:

1. Run all game-theoretic methods (Best Response, Nash, Fictitious Play)
2. Run all baselines (All Follow Ball, Fixed Roles, Greedy)
3. Print a summary metrics table
4. Generate `images/experiment_comparison.png` in the project root

### Run Visualization Demo

```bash
python test_game_theory.py
```

This generates `stadium_viz.gif` showing camera coordination in action.

---

## Risk Alerts

**All risks mitigated:**

- Baselines implemented
- Metrics defined and computed (coverage, IoU, diversity, switch rate)
- Switching penalty applied
- Combined comparison plot generated
- Documentation complete (payoff formula, scenario snapshots)
- Core game theory engine complete and working
- Visualization exists

---

## Meeting Notes / Updates

### [Date TBD]

- Initial progress tracking created
- A: Complete, B: ~85%, C: ~40%, D: 0%

### [2026-01-30 - First Update]

- **Audit vs codebase:** Progress tracker updated to match actual code.
- **Person C:** Baselines (all three), experiment script, coverage + switch rate, and summary table are implemented. C progress revised from ~40% to ~70%.
- **Remaining for C:** Apply switching penalty in payoff; compute redundancy/IoU; single comparison plot for report.

### [2026-01-30 - Final Update]

- **All technical work complete!**
- **Person B:** Scenario snapshots (`docs/scenario_snapshots.md`) and payoff formula documentation (`docs/payoff_formula.md`) created.
- **Person C:** Experiment script fully updated with:
  - Switching penalty applied to payoffs
  - IoU/redundancy computed each step
  - Greedy baseline fixed to use interest (not area)
  - Combined 4-panel comparison plot for report
- **Person D:** Can now proceed with report and slides using all available outputs.
- **Project status: 100% COMPLETE (technical implementation)**

### [2026-01-30 - Multi-Camera Enhancement]

- **Major Enhancement: Scaled from 2 to 4 cameras**
  - New `NPlayerGameMatrix` class for n-player games
  - New `MultiCameraCoordinator` for 3-6 camera coordination
  - Price of Anarchy analysis added
- **Added Dynamic Game Events:**
  - Game phases: attacks, corner kicks, free kicks, goals, kickoff
  - Ball movement responds to events
  - Interest map adjusts based on phase
  - Team formations with 10 players (5 per team)
- **New Experiment Script:** `run_multi_camera_experiments.py`
- **New Files Created:**
  - `src/game_theory/n_player_game.py`
  - `src/game_theory/multi_camera_coordinator.py`
  - `src/analysis/run_multi_camera_experiments.py`
- **Results with 4 cameras:**
  - Nash Equilibrium: 117.25 avg welfare, 0.177 redundancy
  - Fixed Roles: 109.67 avg welfare, 0.095 redundancy
  - Price of Anarchy ≈ 1.0 (Nash is nearly socially optimal)
- **Remaining optional improvements:** See `context/improvement_suggestions.md`
