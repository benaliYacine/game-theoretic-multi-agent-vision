"""
N-Player Game Matrix for Multi-Camera Coordination

Extends the game theory framework to support 3+ cameras.
For n players, we compute payoffs based on the full strategy profile.
"""

import numpy as np
from typing import List, Tuple, Dict, Optional
from itertools import product

from .presets import (
    ViewPreset, PresetType,
    STRATEGY_NAMES, STRATEGY_INDEX, NUM_STRATEGIES,
    create_all_presets
)
from .payoff_calculator import (
    calculate_base_interest,
    calculate_iou,
    get_field_zone
)


def calculate_n_player_payoff(
    my_preset: ViewPreset,
    other_presets: List[ViewPreset],
    state: dict,
    redundancy_weight: float = 1.0,
    coordination_weight: float = 1.0
) -> float:
    """
    Calculate payoff for a camera in an n-player game.
    
    The payoff considers:
    - Base interest captured by this camera
    - Redundancy with ALL other cameras (sum of IoU penalties)
    - Coordination bonus for complementary setups
    
    Args:
        my_preset: This camera's preset
        other_presets: List of other cameras' presets
        state: Current game state
        redundancy_weight: Weight for redundancy penalty
        coordination_weight: Weight for coordination bonus
    
    Returns:
        Payoff value
    """
    # Base interest
    interest = calculate_base_interest(my_preset, state)
    
    # Redundancy penalty: sum over all other cameras
    my_box = my_preset.get_coverage_box(state)
    total_redundancy = 0.0
    
    for other_preset in other_presets:
        other_box = other_preset.get_coverage_box(state)
        iou = calculate_iou(my_box, other_box)
        
        # Penalty for identical presets
        if my_preset.preset_type == other_preset.preset_type:
            if my_preset.tracks_ball and other_preset.tracks_ball:
                total_redundancy += 20.0  # Both tracking ball = very bad
            else:
                total_redundancy += 15.0  # Same fixed preset = bad
        
        # Overlap-based penalty
        if iou > 0.5:
            total_redundancy += 10.0 * iou
        elif iou > 0.2:
            total_redundancy += 5.0 * iou
        else:
            total_redundancy += 2.0 * iou
    
    # Coordination bonus: reward diversity in the camera setup
    coordination_bonus = calculate_n_player_coordination(
        my_preset.preset_type,
        [p.preset_type for p in other_presets],
        state
    )
    
    # Final payoff
    payoff = interest - (redundancy_weight * total_redundancy) + (coordination_weight * coordination_bonus)
    
    return max(0.0, payoff)


def calculate_n_player_coordination(
    my_type: PresetType,
    other_types: List[PresetType],
    state: dict
) -> float:
    """
    Calculate coordination bonus for n-player setup.
    
    Rewards:
    - Having diverse view types in the team
    - Professional broadcasting setups (close + wide + goal coverage)
    """
    zone = get_field_zone(np.array(state["ball_pos"]), state.get("field_dim", (100, 60)))
    
    all_types = [my_type] + other_types
    unique_types = set(all_types)
    
    bonus = 0.0
    
    # Diversity bonus: more unique types = better
    diversity_bonus = len(unique_types) * 2.0
    bonus += diversity_bonus
    
    # Professional setup bonus: check for good combinations
    has_ball_tracking = any(t in [PresetType.BALL_CLOSE, PresetType.BALL_MEDIUM] for t in all_types)
    has_tactical = PresetType.TACTICAL_WIDE in all_types
    has_goal_coverage = any(t in [PresetType.GOAL_WIDE, PresetType.GOAL_MOUTH_CLOSE] for t in all_types)
    
    if has_ball_tracking and has_tactical:
        bonus += 5.0  # Professional standard
    if has_ball_tracking and has_goal_coverage:
        if zone in ["left_goal", "right_goal", "left_attack", "right_attack"]:
            bonus += 6.0  # Good for attacks/goals
    if has_tactical and has_goal_coverage:
        bonus += 3.0  # Context coverage
    
    # Full coverage bonus: all three types present
    if has_ball_tracking and has_tactical and has_goal_coverage:
        bonus += 4.0  # Excellent setup
    
    return bonus


class NPlayerGameMatrix:
    """
    Game matrix for n-player camera coordination game.
    
    For n players with k strategies each, the full payoff tensor would be
    k^n entries per player. For tractability, we use a function-based approach
    rather than precomputing the full tensor.
    """
    
    def __init__(self, num_cameras: int = 4, camera_configs: Optional[List[dict]] = None):
        """
        Initialize n-player game.
        
        Args:
            num_cameras: Number of cameras (3-6 recommended)
            camera_configs: Optional list of camera configurations
                            Each config: {"position": [x, y], "goal_side": "left"/"right"}
        """
        self.num_cameras = num_cameras
        
        # Default camera configurations around the field
        if camera_configs is None:
            camera_configs = self._default_camera_configs(num_cameras)
        
        self.camera_configs = camera_configs
        self.presets_per_camera = [
            create_all_presets(cfg.get("goal_side", "right"))
            for cfg in camera_configs
        ]
        
        self.last_state = None
        self.strategy_names = STRATEGY_NAMES
    
    def _default_camera_configs(self, n: int) -> List[dict]:
        """Generate default camera configurations."""
        configs = [
            {"position": [0, 30], "goal_side": "right", "name": "Camera 1 (Left)"},
            {"position": [100, 30], "goal_side": "left", "name": "Camera 2 (Right)"},
            {"position": [50, 0], "goal_side": "right", "name": "Camera 3 (Top)"},
            {"position": [50, 60], "goal_side": "left", "name": "Camera 4 (Bottom)"},
            {"position": [25, 30], "goal_side": "right", "name": "Camera 5 (Left-Mid)"},
            {"position": [75, 30], "goal_side": "left", "name": "Camera 6 (Right-Mid)"},
        ]
        return configs[:n]
    
    def get_payoff(
        self,
        camera_idx: int,
        strategies: List[PresetType],
        state: dict
    ) -> float:
        """
        Get payoff for a specific camera given all strategies.
        
        Args:
            camera_idx: Index of the camera (0 to n-1)
            strategies: List of strategies for all cameras
            state: Current game state
        
        Returns:
            Payoff for the specified camera
        """
        self.last_state = state
        
        my_preset = self.presets_per_camera[camera_idx][strategies[camera_idx]]
        other_presets = [
            self.presets_per_camera[i][strategies[i]]
            for i in range(self.num_cameras) if i != camera_idx
        ]
        
        return calculate_n_player_payoff(my_preset, other_presets, state)
    
    def get_all_payoffs(self, strategies: List[PresetType], state: dict) -> List[float]:
        """Get payoffs for all cameras given strategy profile."""
        return [
            self.get_payoff(i, strategies, state)
            for i in range(self.num_cameras)
        ]
    
    def get_social_welfare(self, strategies: List[PresetType], state: dict) -> float:
        """Get total social welfare (sum of all payoffs)."""
        return sum(self.get_all_payoffs(strategies, state))
    
    def find_best_response(
        self,
        camera_idx: int,
        other_strategies: List[PresetType],
        state: dict
    ) -> Tuple[PresetType, float]:
        """
        Find best response for a camera given others' strategies.
        
        Args:
            camera_idx: Index of the camera
            other_strategies: Strategies of other cameras (in order, excluding this camera)
            state: Current game state
        
        Returns:
            (best_strategy, best_payoff)
        """
        best_strategy = STRATEGY_NAMES[0]
        best_payoff = -np.inf
        
        for strategy in STRATEGY_NAMES:
            # Construct full strategy profile
            strategies = (
                other_strategies[:camera_idx] + 
                [strategy] + 
                other_strategies[camera_idx:]
            )
            
            payoff = self.get_payoff(camera_idx, strategies, state)
            
            if payoff > best_payoff:
                best_payoff = payoff
                best_strategy = strategy
        
        return best_strategy, best_payoff
    
    def find_pure_nash_equilibria(self, state: dict, max_check: int = 1000) -> List[List[PresetType]]:
        """
        Find pure Nash equilibria by checking if any player can improve.
        
        For large games, we use sampling rather than exhaustive search.
        
        Args:
            state: Current game state
            max_check: Maximum strategy profiles to check
        
        Returns:
            List of Nash equilibrium strategy profiles
        """
        nash_equilibria = []
        
        # For small games, exhaustive search
        total_profiles = NUM_STRATEGIES ** self.num_cameras
        
        if total_profiles <= max_check:
            # Exhaustive search
            for profile in product(STRATEGY_NAMES, repeat=self.num_cameras):
                profile = list(profile)
                is_nash = True
                
                for i in range(self.num_cameras):
                    current_payoff = self.get_payoff(i, profile, state)
                    
                    # Check if any deviation improves payoff
                    other_strategies = profile[:i] + profile[i+1:]
                    best_strategy, best_payoff = self.find_best_response(i, other_strategies, state)
                    
                    if best_payoff > current_payoff + 1e-6:
                        is_nash = False
                        break
                
                if is_nash:
                    nash_equilibria.append(profile)
        else:
            # Sample-based search for large games
            np.random.seed(42)
            checked = set()
            
            for _ in range(max_check):
                profile = [STRATEGY_NAMES[np.random.randint(NUM_STRATEGIES)] 
                          for _ in range(self.num_cameras)]
                profile_tuple = tuple(profile)
                
                if profile_tuple in checked:
                    continue
                checked.add(profile_tuple)
                
                is_nash = True
                for i in range(self.num_cameras):
                    current_payoff = self.get_payoff(i, profile, state)
                    other_strategies = profile[:i] + profile[i+1:]
                    _, best_payoff = self.find_best_response(i, other_strategies, state)
                    
                    if best_payoff > current_payoff + 1e-6:
                        is_nash = False
                        break
                
                if is_nash:
                    nash_equilibria.append(profile)
        
        return nash_equilibria
    
    def find_social_optimum(self, state: dict, max_check: int = 1000) -> Tuple[List[PresetType], float]:
        """
        Find the strategy profile that maximizes social welfare.
        
        Args:
            state: Current game state
            max_check: Maximum profiles to check
        
        Returns:
            (best_profile, best_welfare)
        """
        best_profile = [STRATEGY_NAMES[0]] * self.num_cameras
        best_welfare = -np.inf
        
        total_profiles = NUM_STRATEGIES ** self.num_cameras
        
        if total_profiles <= max_check:
            for profile in product(STRATEGY_NAMES, repeat=self.num_cameras):
                profile = list(profile)
                welfare = self.get_social_welfare(profile, state)
                
                if welfare > best_welfare:
                    best_welfare = welfare
                    best_profile = profile
        else:
            np.random.seed(42)
            for _ in range(max_check):
                profile = [STRATEGY_NAMES[np.random.randint(NUM_STRATEGIES)] 
                          for _ in range(self.num_cameras)]
                welfare = self.get_social_welfare(profile, state)
                
                if welfare > best_welfare:
                    best_welfare = welfare
                    best_profile = profile
        
        return best_profile, best_welfare
    
    def compute_price_of_anarchy(self, state: dict) -> dict:
        """
        Compute Price of Anarchy: ratio of social optimum to worst Nash equilibrium.
        
        PoA = Social Optimum Welfare / Worst Nash Welfare
        
        Returns:
            Dict with PoA analysis
        """
        nash_eqs = self.find_pure_nash_equilibria(state)
        social_opt, opt_welfare = self.find_social_optimum(state)
        
        if not nash_eqs:
            return {
                "price_of_anarchy": None,
                "reason": "No pure Nash equilibria found",
                "social_optimum": social_opt,
                "social_optimum_welfare": opt_welfare
            }
        
        nash_welfares = [self.get_social_welfare(ne, state) for ne in nash_eqs]
        worst_nash_welfare = min(nash_welfares)
        best_nash_welfare = max(nash_welfares)
        
        poa = opt_welfare / worst_nash_welfare if worst_nash_welfare > 0 else np.inf
        poa_best = opt_welfare / best_nash_welfare if best_nash_welfare > 0 else np.inf
        
        return {
            "price_of_anarchy": poa,
            "price_of_anarchy_best": poa_best,
            "social_optimum": [s.value for s in social_opt],
            "social_optimum_welfare": opt_welfare,
            "num_nash_equilibria": len(nash_eqs),
            "worst_nash_welfare": worst_nash_welfare,
            "best_nash_welfare": best_nash_welfare,
            "nash_equilibria": [[s.value for s in ne] for ne in nash_eqs[:5]]  # First 5
        }
