# Project Proposal – Game-Theoretic Approaches for Multi-Agent Vision Systems

## Students:

1. Benali Taha Yasine Ismail
2. Ilyes Abass
3. Younes Bensafia
4. MAAMERI Oussama

## Course context

In this project, we propose to apply the concepts studied in game theory (normal-form games, best responses, Nash equilibria, Pareto efficiency, etc.) to problems in computer vision involving multiple agents (or cameras) that must coordinate their decisions.

We suggest Camera networks for sports analytics (live directing as a coordination game). Designed to be:
- Simple enough to implement and analyze within the scope of the course,
- Clearly grounded in game-theoretic modeling,
- Directly connected to AI/computer vision tasks.

---

## Camera Networks for Sports Analytics

**"Sports Analytics Director": Cameras Competing to Capture Key Actions**

### 1 General concept

In modern sports broadcasting, multiple PTZ (pan-tilt-zoom) cameras are placed around a field or court. A key challenge is to decide where each camera should point and how to zoom in real time to capture the most informative and engaging views: the ball, attacking actions, tactical formations, crowd reactions, etc.

We propose to model the live directing problem as a game between cameras:
- They should collectively maximize viewer satisfaction and coverage of important actions,
- while avoiding wasting resources by all zooming on the same uninteresting region.

This is a coordination game with diversity: cameras must coordinate to cover different aspects of the game.

### 2 Players, environment, strategies

#### Players
- Several PTZ cameras positioned around a simplified sports field (e.g. a 2D rectangle).

#### Environment
- A 2D field with simulated players and a ball.
- At each time step, different regions of the field have different "interestingness" scores:
  - High when the ball is close to the goal,
  - High around potential fouls or duels,
  - Moderate around formations,
  - Lower elsewhere, etc.

#### Strategies

At each decision step, each camera chooses:

**A target region:**
- Ball region, goal area, star player area, midfield, crowd, coach bench, etc.

**A zoom level:**
- Close, medium, wide.

In the normal-form game for analysis, we will define a finite set of view presets per camera (e.g. {ball close-up, goal wide, tactical overhead, crowd view}).

### 3 Payoffs and game-theoretic structure

#### Payoff design

For each camera:
- It receives a higher reward when:
  - It captures a high-interest event (ball near goal, key action) within its field of view,
  - And its perspective is complementary to other cameras (e.g. one close-up of the ball, one medium tactical view, one wide overhead shot).
- It receives penalties when:
  - Several cameras choose almost the same view of a low-interest region (redundancy),
  - It switches views too erratically (optional penalty to encourage smoother directing).

We can define:
- A local payoff for each camera based on the interestingness of its chosen view and the redundancy with others.
- Optionally, a global payoff representing overall viewer satisfaction, as a combination of:
  - Coverage of key actions,
  - Diversity of perspectives,
  - Smoothness of transitions.

#### Game-theory angle

The interaction is a coordination game with an incentive to differentiate roles:
- One camera naturally becomes a "ball follower",
- Another keeps a "tactical view",
- Another focuses more on crowd/bench reactions.

Nash equilibria correspond to stable role assignments:
> Given what the other cameras are doing, no camera can unilaterally change its target/zoom and improve its payoff.

When game context changes (attack vs defense, set pieces, free kicks), it may be optimal for cameras to change strategies or randomize among a few presets, which can be analyzed as mixed strategies.

### 4 Proposed simulation and analysis

#### Simulation

- Implement a simple 2D sports field in Python.
- Simulate:
  - A moving ball,
  - A few players,
  - An "interestingness map" that is high near the ball and goals, and moderate in other action zones.
- Define for each camera:
  - A small set of view presets (centered at the ball, focused on the goal, wide shot, etc.),
  - A function that estimates the expected interestingness of each preset and the overlap with other cameras.

#### Game-theoretic analysis

- For a small number of cameras and view presets, construct the payoff matrix.
- Identify:
  - Dominated strategies (views that are never worth choosing),
  - Best responses for each camera given the others' choices,
  - Pure and/or mixed Nash equilibria.
- Simulate best-response dynamics as the game evolves (ball moves, attacks build up):
  - At each time step, cameras update their view to a best response,
  - Observe whether their behavior converges to stable roles or cycles,
  - Compare with intuitive "good directing" behavior.

---

## Conclusion

This project is strongly linked to the material covered in the game theory course and clearly situated in AI/computer vision.

It will allow us to:
- Define concrete players, strategies, and payoff functions,
- Use the course concepts (dominant strategies, best responses, Nash equilibria, Pareto efficiency) on non-trivial but manageable games,
- Implement simple simulations that illustrate how game-theoretic reasoning shapes the behavior of multi-agent vision systems.
