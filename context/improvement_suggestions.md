# Project Improvement Suggestions

**Last Updated:** January 30, 2026  
**Status:** Tracking completed and remaining improvements

---

## IMPLEMENTED IMPROVEMENTS

### 1. Multi-Camera System (3-4+ Cameras)

**Status:** DONE

- Extended from 2-player to n-player game
- Created `NPlayerGameMatrix` for arbitrary camera counts
- Created `MultiCameraCoordinator` for n-camera coordination
- Default: 4 cameras positioned around the field
- Supports 3-6 cameras

**Files:**

- `src/game_theory/n_player_game.py` — N-player payoff and equilibrium
- `src/game_theory/multi_camera_coordinator.py` — Multi-camera agents

---

### 2. Game Events/Scenarios

**Status:** DONE

- Added dynamic game phases (attack, defense, set pieces)
- Events trigger automatically with configurable probabilities
- Ball movement responds to current event
- Interest map adjusts based on game phase

**Game Phases:**

- `MIDFIELD_POSSESSION` — Normal play
- `ATTACK_LEFT` / `ATTACK_RIGHT` — Attack toward goal
- `CORNER_KICK_LEFT` / `CORNER_KICK_RIGHT` — Corner kicks
- `FREE_KICK` — Free kick situations
- `GOAL_SCORED` — Goal celebration
- `KICKOFF` — Game restart

**Files:**

- `src/simulation/field.py` — Event system
- `src/simulation/player.py` — Team formations

---

### 3. Price of Anarchy Analysis

**Status:** DONE

- Computes PoA = Social Optimum / Worst Nash Welfare
- Included in multi-camera experiments
- Shows efficiency loss from selfish behavior

**Usage:**

```python
from src.game_theory.n_player_game import NPlayerGameMatrix

game = NPlayerGameMatrix(num_cameras=4)
poa = game.compute_price_of_anarchy(state)
print(f"Price of Anarchy: {poa['price_of_anarchy']}")
```

---

### 4. Multi-Camera Experiment Script

**Status:** DONE

- Runs 3-4 camera experiments
- Compares all methods and baselines
- Produces comparison plot with welfare, redundancy, etc.

**Usage:**

```bash
python -m src.analysis.run_multi_camera_experiments
```

---

## REMAINING SUGGESTIONS (Not Yet Implemented)

### 5. Interactive Web Dashboard (Streamlit)

**Priority:** HIGH  
**Effort:** 1-2 days  
**Impact:** High for presentation

**What it provides:**

- Real-time field visualization with camera FOVs
- Live payoff matrix (6×6) with Nash equilibria highlighted
- Strategy selection per camera
- Metrics graphs updating in real-time
- Parameter controls (switching penalty, method, speed)

**Why do it:**

- Very impressive for demos/presentations
- Professors love interactive demos
- Shows the game theory in action visually

---

### 6. No-Regret Learning (Advanced Learning Method)

**Priority:** MEDIUM  
**Effort:** 0.5-1 day  
**Impact:** Adds theoretical depth

**What it involves:**

- Implement Multiplicative Weights Update (MWU)
- Each camera maintains a weight vector over strategies
- Weights updated based on regret from past decisions
- Guarantees average play approaches coarse correlated equilibrium

**Why do it:**

- Shows advanced algorithmic game theory knowledge
- Different convergence properties than best response
- Good for comparison in report

---

### 7. Q-Learning Agents (RL Component)

**Priority:** MEDIUM  
**Effort:** 1-2 days  
**Impact:** Adds ML/RL angle

**What it involves:**

- Each camera has a Q-table: Q[state][action]
- State = discretized ball position + game phase
- Learn from repeated play
- Compare with game-theoretic methods

**Why do it:**

- Bridges game theory and reinforcement learning
- Shows ML knowledge
- Interesting comparison: GT vs RL approaches

---

### 8. Sensitivity Analysis on Payoff Weights

**Priority:** LOW  
**Effort:** 0.5 day  
**Impact:** Shows rigor

**What it involves:**

- Vary payoff weights (interest, redundancy, coordination)
- Show how equilibria and welfare change
- Plot sensitivity curves

**Why do it:**

- Demonstrates the payoff is robust or sensitive
- Shows you understand the design choices
- Easy to do, adds polish

---

### 9. Convergence Rate Analysis

**Priority:** LOW  
**Effort:** 0.5 day  
**Impact:** Theoretical depth

**What it involves:**

- Measure steps to convergence for each method
- Compare best response, Nash, fictitious play
- Analyze cycling patterns when they occur

**Already partially done:** `analyze_convergence()` exists

---

### 10. Synthetic CV Component

**Priority:** LOW (Optional)  
**Effort:** 1 day  
**Impact:** Medium

**What it involves:**

- Render field as images
- Use OpenCV color detection to "detect" ball/players
- Feed detections into game theory system

**Why do it:**

- Adds a CV pipeline without real video complexity
- Can claim "CV component" in report

---

### 11. YOLO + Real Video (Advanced CV)

**Priority:** LOW (Risky)  
**Effort:** 3-5 days  
**Impact:** High if done well

**What it involves:**

- Use real football video footage
- YOLO to detect players
- Map to 2D coordinates
- Run game theory on real data

**Risks:**

- Time-consuming to set up
- Ball detection in soccer is hard
- May not work well

**Only do if:** Lots of extra time and CV experience

---

## Recommendation Priority

| Priority           | Improvement          | Status   |
| ------------------ | -------------------- | -------- |
| Multi-camera (3-4) | DONE                 |
| Game events        | DONE                 |
| Price of Anarchy   | DONE                 |
| 1                  | Streamlit Dashboard  | TODO     |
| 2                  | No-Regret Learning   | TODO     |
| 3                  | Q-Learning           | TODO     |
| 4                  | Sensitivity Analysis | TODO     |
| 5                  | Convergence Analysis | Partial  |
| 6                  | Synthetic CV         | Optional |
| 7                  | YOLO                 | Risky    |

---

## Quick Decision Guide

**If you have 1 day:** Do Streamlit Dashboard

**If you have 2 days:** Dashboard + No-Regret Learning

**If you have 3 or more days:** Dashboard + No-Regret + Q-Learning

**Current state:** The project now has multi-camera support and game events, which significantly improves depth. The dashboard would be the highest-impact next step for presentation.
