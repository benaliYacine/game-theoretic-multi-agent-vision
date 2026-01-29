"""
Payoff Calculator for Game-Theoretic Camera Coordination

REDESIGNED for realistic equilibria where:
- Redundancy is HEAVILY penalized (cameras must diversify)
- Different ball positions favor different strategy combinations
- Complementary views provide significant bonuses

Payoff = Base Interest × Coverage Bonus - Redundancy Penalty + Coordination Bonus
"""

import numpy as np
from .presets import ViewPreset, PresetType, STRATEGY_NAMES


def calculate_intersection_area(box1: tuple, box2: tuple) -> float:
    """
    Calculate the intersection area between two bounding boxes.
    
    Args:
        box1, box2: Tuples of (x_min, y_min, x_max, y_max)
    
    Returns:
        Intersection area (0 if no overlap)
    """
    x_min = max(box1[0], box2[0])
    y_min = max(box1[1], box2[1])
    x_max = min(box1[2], box2[2])
    y_max = min(box1[3], box2[3])
    
    if x_max > x_min and y_max > y_min:
        return (x_max - x_min) * (y_max - y_min)
    return 0.0


def calculate_iou(box1: tuple, box2: tuple) -> float:
    """
    Calculate Intersection over Union (IoU) between two boxes.
    """
    intersection = calculate_intersection_area(box1, box2)
    if intersection == 0:
        return 0.0
    
    area1 = (box1[2] - box1[0]) * (box1[3] - box1[1])
    area2 = (box2[2] - box2[0]) * (box2[3] - box2[1])
    union = area1 + area2 - intersection
    
    return intersection / union if union > 0 else 0.0


def point_in_box(point: np.ndarray, box: tuple) -> bool:
    """Check if a point is inside a bounding box."""
    return box[0] <= point[0] <= box[2] and box[1] <= point[1] <= box[3]


def get_field_zone(ball_pos: np.ndarray, field_dim: tuple) -> str:
    """
    Determine which zone of the field the ball is in.
    
    Zones:
    - "left_goal": Ball in left penalty area (x < 20)
    - "right_goal": Ball in right penalty area (x > 80)
    - "left_attack": Ball in left third but not penalty area (20 <= x < 35)
    - "right_attack": Ball in right third but not penalty area (65 < x <= 80)
    - "midfield": Ball in middle third (35 <= x <= 65)
    """
    x = ball_pos[0]
    field_w = field_dim[0]
    
    # Normalize to percentage
    x_pct = (x / field_w) * 100
    
    if x_pct < 20:
        return "left_goal"
    elif x_pct > 80:
        return "right_goal"
    elif x_pct < 35:
        return "left_attack"
    elif x_pct > 65:
        return "right_attack"
    else:
        return "midfield"


def calculate_base_interest(preset: ViewPreset, state: dict) -> float:
    """
    Calculate base interest value for a preset based on what it captures.
    
    This is the "raw value" of the content in view, BEFORE coordination effects.
    """
    box = preset.get_coverage_box(state)
    ball_pos = np.array(state["ball_pos"])
    player_positions = state.get("player_positions", [])
    field_dim = state.get("field_dim", (100, 60))
    
    zone = get_field_zone(ball_pos, field_dim)
    interest = 0.0
    
    # Check if ball is in view
    ball_in_view = point_in_box(ball_pos, box)
    
    # Count players in view
    players_in_view = sum(1 for p in player_positions if point_in_box(np.array(p), box))
    
    preset_type = preset.preset_type
    
    # === BALL-TRACKING PRESETS ===
    if preset_type == PresetType.BALL_CLOSE:
        if ball_in_view:
            # High value for close-up, but only optimal during action
            if zone in ["left_goal", "right_goal"]:
                interest = 12.0  # Great during goal-mouth action
            elif zone in ["left_attack", "right_attack"]:
                interest = 10.0  # Good during attacks
            else:
                interest = 6.0   # Less valuable in midfield (tactical better)
        else:
            interest = 0.0
            
    elif preset_type == PresetType.BALL_MEDIUM:
        if ball_in_view:
            # Medium shot - good balance, especially for build-up
            if zone == "midfield":
                interest = 9.0   # Best for showing build-up play
            elif zone in ["left_attack", "right_attack"]:
                interest = 8.0   # Good for attacks
            else:
                interest = 6.0   # OK for goal zones
            # Bonus for multiple players in frame
            interest += min(players_in_view * 0.5, 2.0)
        else:
            interest = 0.0
    
    # === FIXED POSITION PRESETS ===
    elif preset_type == PresetType.TACTICAL_WIDE:
        # Always has some value for context
        interest = 4.0  # Base value
        if zone == "midfield":
            interest = 7.0  # Best during midfield play
        # Bonus for showing formations
        interest += min(players_in_view * 0.3, 2.0)
        
    elif preset_type == PresetType.GOAL_WIDE:
        # Depends on which goal we're watching and ball position
        goal_x = preset.fixed_center[0] if preset.fixed_center is not None else 90
        watching_right = goal_x > 50
        
        if (watching_right and zone == "right_goal") or \
           (not watching_right and zone == "left_goal"):
            interest = 10.0  # Watching the hot goal
        elif (watching_right and zone == "right_attack") or \
             (not watching_right and zone == "left_attack"):
            interest = 7.0   # Attack building toward this goal
        else:
            interest = 2.0   # Wrong side of field
            
    elif preset_type == PresetType.GOAL_MOUTH_CLOSE:
        goal_x = preset.fixed_center[0] if preset.fixed_center is not None else 97
        watching_right = goal_x > 50
        
        if (watching_right and zone == "right_goal") or \
           (not watching_right and zone == "left_goal"):
            interest = 11.0  # Critical for goal-line action
        else:
            interest = 1.0   # Useless when ball far away
            
    elif preset_type == PresetType.CROWD_REACTION:
        # Low base value, would be high after goals (event-driven)
        interest = 2.0
        # Slightly higher during goals for reaction shots
        if zone in ["left_goal", "right_goal"]:
            interest = 3.0
    
    return interest


def calculate_redundancy_penalty(preset1: ViewPreset, preset2: ViewPreset, 
                                  state: dict) -> float:
    """
    Calculate HEAVY redundancy penalty when cameras overlap.
    
    Key principle: Broadcasting the SAME view from two cameras is wasteful.
    The viewer gets no additional information from redundant coverage.
    """
    box1 = preset1.get_coverage_box(state)
    box2 = preset2.get_coverage_box(state)
    
    iou = calculate_iou(box1, box2)
    
    # === SEVERE PENALTY FOR IDENTICAL PRESETS ===
    if preset1.preset_type == preset2.preset_type:
        if preset1.tracks_ball and preset2.tracks_ball:
            # BOTH cameras doing close-up of ball = terrible redundancy
            # This should make (ball_close, ball_close) very unattractive
            return 20.0  # Massive penalty
        elif not preset1.tracks_ball:
            # Both on same fixed view = complete waste
            return 15.0
    
    # === PENALTY BASED ON OVERLAP ===
    # Even different presets get penalized for overlap
    if iou > 0.5:
        return 10.0 * iou  # Heavy penalty for high overlap
    elif iou > 0.2:
        return 5.0 * iou   # Moderate penalty
    else:
        return 2.0 * iou   # Small penalty for minimal overlap
    
    return 0.0


def calculate_coordination_bonus(preset1_type: PresetType, preset2_type: PresetType,
                                  state: dict) -> float:
    """
    Calculate bonus for COMPLEMENTARY camera setups.
    
    Good broadcasting requires diverse perspectives:
    - One close-up + one wide = excellent
    - Ball tracking + goal coverage = good during attacks
    - Tactical + close-up = professional setup
    """
    zone = get_field_zone(np.array(state["ball_pos"]), state.get("field_dim", (100, 60)))
    
    # Define complementary pairs with context-dependent bonuses
    # Format: (preset1, preset2): {zone: bonus}
    COORDINATION_BONUSES = {
        # Ball close + tactical = professional standard
        (PresetType.BALL_CLOSE, PresetType.TACTICAL_WIDE): {
            "midfield": 8.0,
            "left_attack": 7.0, "right_attack": 7.0,
            "left_goal": 6.0, "right_goal": 6.0
        },
        # Ball close + goal wide = attack coverage
        (PresetType.BALL_CLOSE, PresetType.GOAL_WIDE): {
            "midfield": 4.0,
            "left_attack": 8.0, "right_attack": 8.0,
            "left_goal": 9.0, "right_goal": 9.0
        },
        # Ball medium + tactical = build-up play
        (PresetType.BALL_MEDIUM, PresetType.TACTICAL_WIDE): {
            "midfield": 9.0,
            "left_attack": 7.0, "right_attack": 7.0,
            "left_goal": 5.0, "right_goal": 5.0
        },
        # Ball medium + goal mouth = goal action
        (PresetType.BALL_MEDIUM, PresetType.GOAL_MOUTH_CLOSE): {
            "midfield": 3.0,
            "left_attack": 6.0, "right_attack": 6.0,
            "left_goal": 10.0, "right_goal": 10.0
        },
        # Ball close + goal mouth = intense goal action
        (PresetType.BALL_CLOSE, PresetType.GOAL_MOUTH_CLOSE): {
            "midfield": 2.0,
            "left_attack": 5.0, "right_attack": 5.0,
            "left_goal": 11.0, "right_goal": 11.0
        },
        # Tactical + goal wide = defense coverage
        (PresetType.TACTICAL_WIDE, PresetType.GOAL_WIDE): {
            "midfield": 6.0,
            "left_attack": 7.0, "right_attack": 7.0,
            "left_goal": 5.0, "right_goal": 5.0
        },
        # Ball + crowd = celebration setup
        (PresetType.BALL_CLOSE, PresetType.CROWD_REACTION): {
            "midfield": 2.0,
            "left_attack": 3.0, "right_attack": 3.0,
            "left_goal": 6.0, "right_goal": 6.0
        },
        # Goal mouth + crowd = goal celebration setup
        (PresetType.GOAL_MOUTH_CLOSE, PresetType.CROWD_REACTION): {
            "midfield": 1.0,
            "left_attack": 2.0, "right_attack": 2.0,
            "left_goal": 7.0, "right_goal": 7.0
        },
    }
    
    # Check both orderings
    pair = (preset1_type, preset2_type)
    if pair in COORDINATION_BONUSES:
        return COORDINATION_BONUSES[pair].get(zone, 3.0)
    
    reversed_pair = (preset2_type, preset1_type)
    if reversed_pair in COORDINATION_BONUSES:
        return COORDINATION_BONUSES[reversed_pair].get(zone, 3.0)
    
    # Default small bonus for any different combination
    if preset1_type != preset2_type:
        return 2.0
    
    return 0.0


def calculate_payoff(my_preset: ViewPreset, opponent_preset: ViewPreset,
                     state: dict) -> float:
    """
    Calculate the total payoff for a camera.
    
    Payoff = Base Interest - Redundancy Penalty + Coordination Bonus
    
    The key insight is that BOTH cameras share the coordination bonus
    but each bears the redundancy penalty, making diversification
    mutually beneficial.
    """
    interest = calculate_base_interest(my_preset, state)
    redundancy = calculate_redundancy_penalty(my_preset, opponent_preset, state)
    coordination = calculate_coordination_bonus(
        my_preset.preset_type, 
        opponent_preset.preset_type,
        state
    )
    
    payoff = interest - redundancy + coordination
    
    # Ensure non-negative payoffs for cleaner analysis
    return max(0.0, payoff)


class PayoffCalculator:
    """
    Encapsulates payoff calculation with debugging support.
    """
    
    def __init__(self):
        self.last_breakdown = {}
    
    def compute(self, my_preset: ViewPreset, opponent_preset: ViewPreset,
                state: dict) -> float:
        """
        Compute payoff with breakdown for analysis.
        """
        interest = calculate_base_interest(my_preset, state)
        redundancy = calculate_redundancy_penalty(my_preset, opponent_preset, state)
        coordination = calculate_coordination_bonus(
            my_preset.preset_type,
            opponent_preset.preset_type,
            state
        )
        
        self.last_breakdown = {
            "my_preset": my_preset.preset_type.value,
            "opponent_preset": opponent_preset.preset_type.value,
            "interest": interest,
            "redundancy": redundancy,
            "coordination": coordination,
            "total": max(0.0, interest - redundancy + coordination),
            "zone": get_field_zone(np.array(state["ball_pos"]), state.get("field_dim", (100, 60)))
        }
        
        return self.last_breakdown["total"]
    
    def get_breakdown(self) -> dict:
        """Get the last calculation breakdown."""
        return self.last_breakdown.copy()


def get_optimal_presets_for_state(state: dict) -> dict:
    """
    Compute the optimal preset combination for the current game state.
    
    Returns a dict with:
    - camera1_preset: Optimal preset for camera 1
    - camera2_preset: Optimal preset for camera 2  
    - nash_equilibria: All pure Nash equilibria found
    - payoffs: Payoffs at optimal combination
    - zone: Current field zone
    - analysis: Full payoff breakdown
    """
    from .game_matrix import GameMatrix
    from .equilibrium import find_pure_nash_equilibria, find_social_optimum
    from .presets import STRATEGY_NAMES
    
    # Compute game matrix
    game = GameMatrix()
    game.compute(state)
    
    # Find Nash equilibria
    nash = find_pure_nash_equilibria(game.payoff_matrix_p1, game.payoff_matrix_p2)
    
    # Find social optimum (max total welfare)
    social_opt = find_social_optimum(game.payoff_matrix_p1, game.payoff_matrix_p2)
    
    # Determine field zone
    zone = get_field_zone(np.array(state["ball_pos"]), state.get("field_dim", (100, 60)))
    
    # Select best equilibrium (prefer Nash if exists, else social optimum)
    if nash:
        # Pick Nash equilibrium with highest social welfare
        best_nash = max(nash, key=lambda eq: 
            game.payoff_matrix_p1[eq[0], eq[1]] + game.payoff_matrix_p2[eq[0], eq[1]]
        )
        opt_c1 = STRATEGY_NAMES[best_nash[0]]
        opt_c2 = STRATEGY_NAMES[best_nash[1]]
        payoffs = (game.payoff_matrix_p1[best_nash[0], best_nash[1]],
                   game.payoff_matrix_p2[best_nash[0], best_nash[1]])
    else:
        # Fall back to social optimum
        opt_c1 = STRATEGY_NAMES[social_opt[0]]
        opt_c2 = STRATEGY_NAMES[social_opt[1]]
        payoffs = (game.payoff_matrix_p1[social_opt[0], social_opt[1]],
                   game.payoff_matrix_p2[social_opt[0], social_opt[1]])
    
    return {
        "camera1_preset": opt_c1,
        "camera2_preset": opt_c2,
        "nash_equilibria": [(STRATEGY_NAMES[i].value, STRATEGY_NAMES[j].value) for i, j in nash],
        "payoffs": payoffs,
        "zone": zone,
        "social_optimum": (STRATEGY_NAMES[social_opt[0]].value, 
                          STRATEGY_NAMES[social_opt[1]].value,
                          social_opt[2])
    }
