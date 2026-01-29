# Suggested Roles (4 people)

## Person A — Simulation & Environment Owner

### Tasks
- Build 2D field simulator: ball + players trajectories (simple scripted motion)
- Define regions/presets per camera (e.g., ball close, goal wide, midfield, tactical wide)
- Compute for each preset: FOV region on the field (rectangles/polygons)
- Produce a clean "state at time t" object used by others: positions + map

### Outputs to hand off
- `state_t` generator
- list of presets with their FOV geometry per camera
- optional visualization (matplotlib animation)

---

## Person B — Game Modeling + Equilibrium Analysis Owner

### Tasks
- Formalize payoff function (exact formula + weights)
- Implement payoff matrix for a small stage game (N cameras × presets)
- Compute:
  - dominated strategies (simple elimination)
  - best-response sets
  - pure Nash equilibria (brute-force over action profiles)

### Outputs to hand off
- functions: `payoff(profile, state_t)`, `best_responses(i, profile_-i)`, `find_pure_NE()`
- 2–3 "scenario snapshots" (attack/defense/set piece) with payoff tables + NE results

---

## Person C — Dynamics/Experiments + Evaluation Owner

### Tasks
- Implement repeated stage game:
  - for each time step t, compute best-response update rule (simultaneous or sequential)
  - add switching penalty (even if small) to reduce oscillations
- Design baselines:
  - all follow ball
  - fixed roles
  - greedy independent (max interest ignoring redundancy)
- Compute metrics over time:
  - coverage score (sum interest captured)
  - redundancy (avg overlap/IoU or simple overlap count)
  - switching rate
- Generate plots/tables for report + slides

### Outputs to hand off
- experiment script producing figures + summary table
- 1 short demo run (gif/mp4 optional)

---

## Person D — Report + Slides Owner (Integration Lead)

### Tasks
- Own structure + writing and collect content from A/B/C
- Report sections:
  - intro & motivation
  - model (players/strategies/payoffs)
  - equilibrium analysis (dominated, best responses, Nash)
  - dynamics + experiments + baselines
  - discussion/limits/future work
- Slides:
  - problem setup visual
  - payoff formula
  - equilibrium results
  - dynamics plots
  - conclusion

### Outputs
- final PDF report draft
- final slide deck

---

## VERIFY (Avoid Blockers)

### Key "interfaces" so people don't wait on each other:
- **A** defines presets + FOV geometry early → **B/C** can proceed.
- **B** finalizes payoff formula early → **C** can run experiments.
- **C** produces plots/tables → **D** drops them into report/slides.

### Risk control:
- Keep presets small: 4–6 per camera.
- Start with 2 or 3 cameras for full payoff enumeration; scale later only if time.
