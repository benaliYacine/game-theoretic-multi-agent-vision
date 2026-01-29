"""
Real-Time Director for Game-Theoretic Camera Coordination

Responsible for determining the optimal camera presets in real-time
based on game state and game-theoretic equilibrium analysis.
"""

from typing import Tuple, Dict, Any, List

from .presets import PresetType, STRATEGY_NAMES
from .payoff_calculator import get_optimal_presets_for_state


class Director:
    """
    The Director acts as the central brain for the camera system.
    
    It receives the current game state (ball position, players, etc.)
    and returns the optimal configuration for all cameras.
    """
    
    def __init__(self):
        self.history = []
    
    def get_optimal_configuration(self, state: dict) -> Dict[str, Any]:
        """
        Calculate the optimal camera configuration for the current state.
        
        Args:
            state: Game state dict with ball_pos, player_positions, etc.
        
        Returns:
            Dict containing:
            - camera1_preset: PresetType
            - camera2_preset: PresetType
            - reasoning: Dict with Nash/Social analysis
        """
        # Determine optimal presets using game theory
        result = get_optimal_presets_for_state(state)
        
        config = {
            "camera1_preset": result["camera1_preset"],
            "camera2_preset": result["camera2_preset"],
            "zone": result["zone"],
            "all_nash_equilibria": result["nash_equilibria"],
            "payoffs": result["payoffs"],
            "social_optimum": result["social_optimum"]
        }
        
        self.history.append(config)
        return config

    def get_history(self) -> List[Dict]:
        return self.history
