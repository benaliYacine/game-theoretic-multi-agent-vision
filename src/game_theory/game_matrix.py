"""
Game Matrix for 2-Player Camera Coordination Game

Constructs and manages the 6x6 payoff matrices for both camera players
based on the current game state.
"""

import numpy as np
from typing import Tuple, List, Optional

from .presets import (
    ViewPreset, PresetType, 
    STRATEGY_NAMES, STRATEGY_INDEX, NUM_STRATEGIES,
    create_all_presets
)
from .payoff_calculator import calculate_payoff


class GameMatrix:
    """
    Represents the normal-form game between two cameras.
    
    Each camera chooses from 6 strategies (view presets).
    The payoff matrices are computed based on current game state.
    
    Attributes:
        camera1_presets: Dict of presets for camera 1
        camera2_presets: Dict of presets for camera 2
        payoff_matrix_p1: 6x6 payoff matrix for player 1 (row player)
        payoff_matrix_p2: 6x6 payoff matrix for player 2 (column player)
    """
    
    def __init__(self, camera1_goal_side: str = "right", 
                 camera2_goal_side: str = "left"):
        """
        Initialize the game matrix.
        
        Args:
            camera1_goal_side: Which goal camera 1 focuses on for goal presets
            camera2_goal_side: Which goal camera 2 focuses on for goal presets
        """
        self.camera1_presets = create_all_presets(camera1_goal_side)
        self.camera2_presets = create_all_presets(camera2_goal_side)
        
        self.payoff_matrix_p1 = np.zeros((NUM_STRATEGIES, NUM_STRATEGIES))
        self.payoff_matrix_p2 = np.zeros((NUM_STRATEGIES, NUM_STRATEGIES))
        
        self.strategy_names = STRATEGY_NAMES
        self.last_state = None
    
    def compute(self, state: dict) -> Tuple[np.ndarray, np.ndarray]:
        """
        Compute both payoff matrices for the current game state.
        
        Args:
            state: Game state dict with ball_pos, player_positions, etc.
        
        Returns:
            Tuple of (payoff_matrix_p1, payoff_matrix_p2)
        """
        self.last_state = state
        
        for i, strat1 in enumerate(STRATEGY_NAMES):
            for j, strat2 in enumerate(STRATEGY_NAMES):
                preset1 = self.camera1_presets[strat1]
                preset2 = self.camera2_presets[strat2]
                
                # Calculate payoffs for both players
                self.payoff_matrix_p1[i, j] = calculate_payoff(
                    preset1, preset2, state
                )
                self.payoff_matrix_p2[i, j] = calculate_payoff(
                    preset2, preset1, state
                )
        
        return self.payoff_matrix_p1.copy(), self.payoff_matrix_p2.copy()
    
    def get_payoff(self, p1_strategy: PresetType, p2_strategy: PresetType) -> Tuple[float, float]:
        """
        Get the payoff for a specific strategy pair.
        
        Args:
            p1_strategy: Player 1's strategy (PresetType)
            p2_strategy: Player 2's strategy (PresetType)
        
        Returns:
            Tuple of (p1_payoff, p2_payoff)
        """
        i = STRATEGY_INDEX[p1_strategy]
        j = STRATEGY_INDEX[p2_strategy]
        return (self.payoff_matrix_p1[i, j], self.payoff_matrix_p2[i, j])
    
    def get_strategy_name(self, index: int) -> PresetType:
        """Get strategy name from index."""
        return STRATEGY_NAMES[index]
    
    def get_strategy_index(self, strategy: PresetType) -> int:
        """Get index from strategy name."""
        return STRATEGY_INDEX[strategy]
    
    def format_matrix(self, player: int = 1) -> str:
        """
        Format the payoff matrix as a readable string.
        
        Args:
            player: 1 or 2, which player's payoff matrix to format
        
        Returns:
            Formatted string representation
        """
        matrix = self.payoff_matrix_p1 if player == 1 else self.payoff_matrix_p2
        
        # Header
        header = "         " + "  ".join([f"{s.value[:8]:>8}" for s in STRATEGY_NAMES])
        lines = [f"Player {player} Payoff Matrix:", header, "-" * len(header)]
        
        # Rows
        for i, strat in enumerate(STRATEGY_NAMES):
            row_values = "  ".join([f"{matrix[i, j]:>8.2f}" for j in range(NUM_STRATEGIES)])
            lines.append(f"{strat.value[:8]:>8} {row_values}")
        
        return "\n".join(lines)
    
    def format_combined_matrix(self) -> str:
        """
        Format both payoff matrices as (p1, p2) pairs.
        
        Returns:
            Formatted string with both payoffs shown together
        """
        # Header
        short_names = ["BallCl", "BallMd", "TactWd", "GoalWd", "GoalCl", "Crowd"]
        header = "           " + "    ".join([f"{n:>12}" for n in short_names])
        lines = ["Combined Payoff Matrix (P1, P2):", header, "-" * len(header)]
        
        # Rows
        for i, strat in enumerate(STRATEGY_NAMES):
            row_values = []
            for j in range(NUM_STRATEGIES):
                p1 = self.payoff_matrix_p1[i, j]
                p2 = self.payoff_matrix_p2[i, j]
                row_values.append(f"({p1:>4.1f},{p2:>4.1f})")
            lines.append(f"{short_names[i]:>10} " + "    ".join(row_values))
        
        return "\n".join(lines)
    
    def to_dict(self) -> dict:
        """Export matrices as a dictionary for serialization."""
        return {
            "payoff_p1": self.payoff_matrix_p1.tolist(),
            "payoff_p2": self.payoff_matrix_p2.tolist(),
            "strategies": [s.value for s in STRATEGY_NAMES],
            "state": self.last_state
        }


def create_game_matrix(state: dict, 
                       camera1_goal: str = "right",
                       camera2_goal: str = "left") -> GameMatrix:
    """
    Convenience function to create and compute a game matrix.
    
    Args:
        state: Game state dict
        camera1_goal: Which goal camera 1 focuses on
        camera2_goal: Which goal camera 2 focuses on
    
    Returns:
        Computed GameMatrix instance
    """
    game = GameMatrix(camera1_goal, camera2_goal)
    game.compute(state)
    return game
