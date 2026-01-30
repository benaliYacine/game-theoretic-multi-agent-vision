# Payoff Formula Documentation

This document describes the payoff function used in the game-theoretic camera coordination system.

---

## Overview

The payoff function determines the reward each camera receives for its chosen view preset, given the opponent's choice and the current game state. The design ensures that:

1. **Redundancy is heavily penalized** — cameras must diversify
2. **Different game situations favor different strategy combinations**
3. **Complementary views provide coordination bonuses**

---

## Payoff Formula

```
Payoff(preset_i, preset_j, state) = Base Interest - Redundancy Penalty + Coordination Bonus
```

Where:
- `preset_i` = This camera's chosen view preset
- `preset_j` = Opponent camera's chosen view preset
- `state` = Current game state (ball position, players, field dimensions)

---

## Component 1: Base Interest

The **base interest** represents the raw value of the content captured by a camera's field of view.

### Formula

```
Base Interest = f(preset_type, ball_in_view, zone, players_in_view)
```

### Values by Preset Type and Zone

| Preset Type | Left/Right Goal | Left/Right Attack | Midfield |
|-------------|:---------------:|:-----------------:|:--------:|
| **Ball Close** | 12.0 | 10.0 | 6.0 |
| **Ball Medium** | 6.0 + players_bonus | 8.0 + players_bonus | 9.0 + players_bonus |
| **Tactical Wide** | 4.0 + players_bonus | 4.0 + players_bonus | 7.0 + players_bonus |
| **Goal Wide** (watching hot goal) | 10.0 | 7.0 | 2.0 |
| **Goal Wide** (watching cold goal) | 2.0 | 2.0 | 2.0 |
| **Goal Mouth Close** (watching hot goal) | 11.0 | 1.0 | 1.0 |
| **Crowd Reaction** | 3.0 | 2.0 | 2.0 |

**Players Bonus:** `min(players_in_view × 0.3-0.5, 2.0)`

**Ball Tracking Presets:** If the ball is NOT in the field of view, interest = 0.

### Rationale

- **Ball Close** is most valuable during goal-mouth action (captures key moments)
- **Ball Medium** is best for build-up play in midfield (shows context)
- **Tactical Wide** provides formation context, valuable in midfield
- **Goal presets** are only valuable when the action is near that goal
- **Crowd Reaction** has low base value (used for post-goal celebrations)

---

## Component 2: Redundancy Penalty

The **redundancy penalty** discourages cameras from showing the same or overlapping content.

### Formula

```
Redundancy Penalty = Identical Preset Penalty + Overlap Penalty
```

### Identical Preset Penalty

| Condition | Penalty |
|-----------|:-------:|
| Both cameras: same ball-tracking preset | **20.0** |
| Both cameras: same fixed preset | **15.0** |
| Different presets | 0.0 |

### Overlap Penalty (based on IoU)

```
IoU = |FOV_i ∩ FOV_j| / |FOV_i ∪ FOV_j|
```

| IoU Range | Penalty Formula |
|-----------|:---------------:|
| IoU > 0.5 | `10.0 × IoU` |
| 0.2 < IoU ≤ 0.5 | `5.0 × IoU` |
| IoU ≤ 0.2 | `2.0 × IoU` |

### Rationale

- **Identical presets = complete waste:** Two cameras showing the exact same view provides zero additional information to viewers
- **High overlap (>50%)** is also wasteful and heavily penalized
- **Small overlap is acceptable:** Some overlap is natural and even desirable for continuity

---

## Component 3: Coordination Bonus

The **coordination bonus** rewards complementary camera setups that together provide good broadcast coverage.

### Formula

```
Coordination Bonus = BONUS_TABLE[preset_i, preset_j][zone]
```

### Bonus Table (Selected Pairs)

| Preset Pair | Midfield | Attack Zones | Goal Zones |
|-------------|:--------:|:------------:|:----------:|
| Ball Close + Tactical Wide | **8.0** | 7.0 | 6.0 |
| Ball Close + Goal Wide | 4.0 | **8.0** | **9.0** |
| Ball Medium + Tactical Wide | **9.0** | 7.0 | 5.0 |
| Ball Medium + Goal Mouth Close | 3.0 | 6.0 | **10.0** |
| Ball Close + Goal Mouth Close | 2.0 | 5.0 | **11.0** |
| Tactical Wide + Goal Wide | 6.0 | 7.0 | 5.0 |
| Ball Close + Crowd Reaction | 2.0 | 3.0 | 6.0 |
| Goal Mouth + Crowd Reaction | 1.0 | 2.0 | 7.0 |
| Any different presets (default) | 2.0 | 2.0 | 2.0 |
| Same preset | 0.0 | 0.0 | 0.0 |

### Rationale

- **Ball + Tactical (midfield):** Professional standard for build-up play
- **Ball + Goal (attack):** Covers both action and goal context during attacks
- **Ball + Goal Mouth (goal zones):** Maximum goal-line coverage for critical moments
- **Goal Mouth + Crowd (goal zones):** Set up for goal celebrations

---

## Final Payoff Calculation

```python
def calculate_payoff(my_preset, opponent_preset, state):
    # Component 1: Base interest
    interest = calculate_base_interest(my_preset, state)
    
    # Component 2: Redundancy penalty
    redundancy = calculate_redundancy_penalty(my_preset, opponent_preset, state)
    
    # Component 3: Coordination bonus
    coordination = calculate_coordination_bonus(
        my_preset.preset_type, 
        opponent_preset.preset_type, 
        state
    )
    
    # Final payoff (clamped to non-negative)
    payoff = max(0.0, interest - redundancy + coordination)
    
    return payoff
```

---

## Example Calculations

### Example 1: Midfield, (Ball Close, Tactical Wide)

**State:** Ball at (50, 30), midfield zone

| Component | Camera 1 (Ball Close) | Camera 2 (Tactical Wide) |
|-----------|:---------------------:|:------------------------:|
| Base Interest | 6.0 | 7.0 + 1.5 = 8.5 |
| Redundancy | 0.0 (different presets, low IoU) | 0.0 |
| Coordination | +8.0 (complementary pair) | +8.0 |
| **Total** | **14.0** | **16.5** |

### Example 2: Goal Zone, (Ball Close, Ball Close)

**State:** Ball at (90, 30), right_goal zone

| Component | Camera 1 (Ball Close) | Camera 2 (Ball Close) |
|-----------|:---------------------:|:---------------------:|
| Base Interest | 12.0 | 12.0 |
| Redundancy | **-20.0** (identical ball-tracking) | **-20.0** |
| Coordination | 0.0 (same preset) | 0.0 |
| **Total** | **0.0** (clamped) | **0.0** (clamped) |

This example shows why both cameras following the ball is a dominated strategy.

### Example 3: Goal Zone, (Ball Close, Goal Mouth Close)

**State:** Ball at (90, 30), right_goal zone

| Component | Camera 1 (Ball Close) | Camera 2 (Goal Mouth) |
|-----------|:---------------------:|:---------------------:|
| Base Interest | 12.0 | 11.0 |
| Redundancy | ~1.0 (small overlap) | ~1.0 |
| Coordination | +11.0 (best pair for goals) | +11.0 |
| **Total** | **22.0** | **21.0** |

This is the optimal setup for goal-line action.

---

## Design Principles

1. **Incentive Compatibility:** Individual camera incentives (maximize own payoff) align with collective broadcast quality

2. **Context Awareness:** Optimal strategies change based on ball position and game phase

3. **Stability:** Heavy redundancy penalties ensure Nash equilibria involve diversified coverage

4. **Realism:** Bonus values reflect actual broadcast best practices (close-up + wide = professional standard)

---

## References

- Implementation: `src/game_theory/payoff_calculator.py`
- Presets: `src/game_theory/presets.py`
- Game Matrix: `src/game_theory/game_matrix.py`
