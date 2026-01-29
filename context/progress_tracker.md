# Project Progress Tracker

**Last Updated:** January 29, 2026

---

## Overview

This document tracks the progress of each team role and identifies dependencies between tasks. Use this to understand what's been completed, what's in progress, and what's blocking other work.

---

## Quick Status Summary

| Role | Owner | Status | Progress |
|------|-------|--------|----------|
| **A** - Simulation & Environment | TBD | ✅ **COMPLETE** | 100% |
| **B** - Game Modeling + Equilibrium | TBD | 🟡 **MOSTLY DONE** | ~85% |
| **C** - Dynamics/Experiments | TBD | 🟡 **IN PROGRESS** | ~40% |
| **D** - Report + Slides | TBD | ⏳ **WAITING** | 0% |

---

## Dependency Flow

```
┌─────────────────┐
│   PERSON A      │
│  (Simulation)   │
│    ✅ DONE      │
└────────┬────────┘
         │ presets + FOV geometry + state_t
         ▼
┌─────────────────┐
│   PERSON B      │
│ (Game Modeling) │
│   🟡 ~85%       │
└────────┬────────┘
         │ payoff formula + equilibrium functions
         ▼
┌─────────────────┐
│   PERSON C      │
│  (Experiments)  │──────► Can START now! 
│   🟡 ~40%       │        (A & B deliverables ready)
└────────┬────────┘
         │ plots + tables + figures
         ▼
┌─────────────────┐
│   PERSON D      │
│ (Report/Slides) │──────► WAITING for C outputs
│   ⏳ 0%         │
└─────────────────┘
```

**Key Insight:** Person C can now fully proceed since A and B have delivered their core dependencies.

---

## Person A — Simulation & Environment Owner

### ✅ Completed Tasks

| Task | File(s) | Status |
|------|---------|--------|
| Build 2D field simulator | `src/simulation/field.py` | ✅ Done |
| Ball trajectories (bouncing + jitter) | `src/simulation/ball.py` | ✅ Done |
| Player movement (follow ball) | `src/simulation/player.py` | ✅ Done |
| Interest map generation | `src/simulation/field.py` → `get_interest_map()` | ✅ Done |
| `state_t` generator | `src/simulation/field.py` → `get_state()` | ✅ Done |
| Define 6 view presets | `src/game_theory/presets.py` | ✅ Done |
| FOV geometry (coverage box) | `src/game_theory/presets.py` → `get_coverage_box()` | ✅ Done |
| Basic visualization | `test_simulation.py` | ✅ Done |
| Stadium visualization (GIF) | `test_game_theory.py` | ✅ Done |

### Deliverables Handed Off

- [x] `state_t` generator → Returns `{ball_pos, player_positions, interest_map, field_dim}`
- [x] List of presets with FOV geometry:
  - `BALL_CLOSE` (zoom: 12, tracks ball)
  - `BALL_MEDIUM` (zoom: 25, tracks ball)
  - `TACTICAL_WIDE` (zoom: 60, fixed center)
  - `GOAL_WIDE` (zoom: 35, fixed on goal)
  - `GOAL_MOUTH_CLOSE` (zoom: 15, fixed on goal mouth)
  - `CROWD_REACTION` (zoom: 20, fixed on crowd)
- [x] Visualization: `stadium_viz.gif` generated

---

## Person B — Game Modeling + Equilibrium Analysis Owner

### ✅ Completed Tasks

| Task | File(s) | Status |
|------|---------|--------|
| Payoff function formalized | `src/game_theory/payoff_calculator.py` | ✅ Done |
| Payoff matrix (6×6) | `src/game_theory/game_matrix.py` | ✅ Done |
| Dominated strategies detection | `src/game_theory/equilibrium.py` → `find_dominated_strategies()` | ✅ Done |
| Best response calculation | `src/game_theory/equilibrium.py` → `find_best_response()` | ✅ Done |
| Pure Nash equilibria finder | `src/game_theory/equilibrium.py` → `find_pure_nash_equilibria()` | ✅ Done |
| Mixed Nash equilibria finder | `src/game_theory/equilibrium.py` → `find_mixed_nash_equilibrium()` | ✅ Done |
| Pareto frontier analysis | `src/game_theory/equilibrium.py` → `find_pareto_frontier()` | ✅ Done |
| Social optimum finder | `src/game_theory/equilibrium.py` → `find_social_optimum()` | ✅ Done |
| Complete analysis wrapper | `src/game_theory/equilibrium.py` → `EquilibriumAnalyzer` | ✅ Done |

### ❌ Remaining Tasks

| Task | Status | Notes |
|------|--------|-------|
| Scenario snapshots documentation | ❌ Not done | Need 2-3 scenarios (attack/defense/set piece) with payoff tables + NE results |
| Payoff formula documentation | ❌ Not done | Document exact weights and reasoning |

### Deliverables Handed Off

- [x] Functions available:
  - `payoff(profile, state_t)` → `calculate_payoff(my_preset, opponent_preset, state)`
  - `best_responses(i, profile_-i)` → `find_best_response(payoff_matrix, opponent_idx)`
  - `find_pure_NE()` → `find_pure_nash_equilibria(payoff_p1, payoff_p2)`
- [ ] Scenario snapshots (pending)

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

### ✅ Completed Tasks

| Task | File(s) | Status |
|------|---------|--------|
| Camera agent class | `src/game_theory/camera_agent.py` → `CameraAgent` | ✅ Done |
| Best-response mode | `camera_agent.py` → `select_best_response()` | ✅ Done |
| Nash mode | `camera_agent.py` → `select_nash_strategy()` | ✅ Done |
| Fictitious play mode | `camera_agent.py` → `select_fictitious_play_strategy()` | ✅ Done |
| Camera coordinator | `camera_agent.py` → `CameraCoordinator` | ✅ Done |
| Director (real-time) | `src/game_theory/director.py` | ✅ Done |
| Convergence analysis | `camera_agent.py` → `analyze_convergence()` | ✅ Done |

### ❌ Remaining Tasks

| Task | Priority | Status | Notes |
|------|----------|--------|-------|
| Switching penalty | Medium | ❌ Not done | Add penalty for erratic view changes |
| Baseline: All follow ball | High | ❌ Not done | Simple baseline |
| Baseline: Fixed roles | High | ❌ Not done | Static assignment baseline |
| Baseline: Greedy independent | High | ❌ Not done | Max interest ignoring redundancy |
| Coverage score metric | High | ❌ Not done | Sum of interest captured over time |
| Redundancy metric | High | ❌ Not done | Avg overlap/IoU |
| Switching rate metric | Medium | ❌ Not done | Track strategy changes |
| Experiment script | High | ❌ Not done | Main script for running comparisons |
| Generate plots/tables | High | ❌ Not done | For report |
| Demo run (GIF/video) | Low | 🟡 Partial | Basic GIF exists, may need enhancement |

### Suggested Implementation Order

1. **Implement baselines** (all_follow_ball, fixed_roles, greedy_independent)
2. **Implement metrics** (coverage_score, redundancy_score, switching_rate)
3. **Create experiment script** that runs all methods and collects metrics
4. **Generate comparison plots**

---

## Person D — Report + Slides Owner

### Status: ⏳ WAITING

Cannot proceed until Person C produces:
- [ ] Comparison plots (methods vs baselines)
- [ ] Summary metrics table
- [ ] Demo visualization

### Report Sections (Planned)

| Section | Source | Status |
|---------|--------|--------|
| Intro & Motivation | All | ⏳ Waiting |
| Model (players/strategies/payoffs) | B | Ready to write |
| Equilibrium Analysis | B | Ready to write |
| Dynamics + Experiments | C | ⏳ Waiting for outputs |
| Discussion/Limits/Future Work | All | ⏳ Waiting |

### Slides (Planned)

| Slide | Source | Status |
|-------|--------|--------|
| Problem setup visual | A | Ready (use stadium_viz.gif) |
| Payoff formula | B | Ready |
| Equilibrium results | B | Ready |
| Dynamics plots | C | ⏳ Waiting |
| Conclusion | All | ⏳ Waiting |

---

## Code Structure Overview

```
src/
├── simulation/
│   ├── field.py          ✅ Complete (Person A)
│   ├── ball.py           ✅ Complete (Person A)
│   └── player.py         ✅ Complete (Person A)
├── camera/
│   ├── camera.py         ✅ Complete (older version, superseded)
│   └── view_presets.py   ✅ Complete (older version, superseded)
├── game_theory/
│   ├── presets.py           ✅ Complete (Person A/B)
│   ├── payoff_calculator.py ✅ Complete (Person B)
│   ├── game_matrix.py       ✅ Complete (Person B)
│   ├── equilibrium.py       ✅ Complete (Person B)
│   ├── camera_agent.py      ✅ Complete (Person C)
│   └── director.py          ✅ Complete (Person C)
└── analysis/
    └── __init__.py       ⏳ Empty (Person C to add)
```

---

## Next Steps by Priority

### Immediate (Person C can start now)

1. **Create `src/analysis/metrics.py`**
   - `compute_coverage_score(history, states)`
   - `compute_redundancy_score(history, states)`
   - `compute_switching_rate(history)`

2. **Create `src/analysis/baselines.py`**
   - `AllFollowBallBaseline`
   - `FixedRolesBaseline`
   - `GreedyIndependentBaseline`

3. **Create `experiments/run_comparison.py`**
   - Run game-theoretic vs baselines
   - Output metrics CSV + plots

### Short-term (After C produces outputs)

4. **Person B**: Document scenario snapshots
5. **Person D**: Start report writing

### Before Deadline

6. **All**: Review and refine
7. **Person D**: Finalize report + slides

---

## Risk Alerts

⚠️ **Risk:** Baselines not implemented yet → C cannot produce comparison plots

⚠️ **Risk:** Metrics not defined → Cannot quantify improvement over baselines

✅ **Mitigated:** Core game theory engine is complete and working

✅ **Mitigated:** Visualization exists (stadium_viz.gif)

---

## Meeting Notes / Updates

*Add dated notes here as the project progresses*

### [Date TBD]
- Initial progress tracking created
- A: Complete, B: ~85%, C: ~40%, D: 0%
