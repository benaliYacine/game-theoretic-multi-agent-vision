"""
Game Theory Module for Multi-Agent Camera Coordination

This module provides game-theoretic tools for coordinating multiple PTZ cameras
in sports analytics scenarios.

Main Components:
- presets: View preset definitions (6 strategies per camera)
- payoff_calculator: Payoff computation based on interest/redundancy/diversity
- game_matrix: Normal-form game matrix construction
- equilibrium: Nash equilibrium and game analysis tools
- camera_agent: Intelligent camera agents with strategy selection
- director: Real-time optimal strategy selector
"""

from .presets import (
    ViewPreset,
    PresetType,
    STRATEGY_NAMES,
    STRATEGY_INDEX,
    NUM_STRATEGIES,
    PRESET_CONFIGS,
    create_preset,
    create_all_presets
)

from .payoff_calculator import (
    calculate_payoff,
    calculate_base_interest,
    calculate_redundancy_penalty,
    calculate_coordination_bonus,
    calculate_iou,
    get_optimal_presets_for_state,
    PayoffCalculator
)

from .game_matrix import (
    GameMatrix,
    create_game_matrix
)

from .equilibrium import (
    find_dominated_strategies,
    find_best_response,
    find_best_response_to_mixed,
    find_pure_nash_equilibria,
    find_mixed_nash_equilibrium,
    find_all_mixed_equilibria,
    is_pareto_efficient,
    find_pareto_frontier,
    find_social_optimum,
    compute_social_welfare,
    EquilibriumAnalyzer
)

from .camera_agent import (
    CameraAgent,
    CameraCoordinator
)

from .director import Director

from .n_player_game import (
    NPlayerGameMatrix,
    calculate_n_player_payoff,
    calculate_n_player_coordination
)

from .multi_camera_coordinator import (
    MultiCameraAgent,
    MultiCameraCoordinator,
    CameraConfig
)

__all__ = [
    # Presets
    "ViewPreset",
    "PresetType", 
    "STRATEGY_NAMES",
    "STRATEGY_INDEX",
    "NUM_STRATEGIES",
    "PRESET_CONFIGS",
    "create_preset",
    "create_all_presets",
    
    # Payoff Calculation
    "calculate_payoff",
    "calculate_base_interest",
    "calculate_redundancy_penalty",
    "calculate_coordination_bonus",
    "calculate_iou",
    "get_optimal_presets_for_state",
    "PayoffCalculator",
    
    # Game Matrix
    "GameMatrix",
    "create_game_matrix",
    
    # Equilibrium Analysis
    "find_dominated_strategies",
    "find_best_response",
    "find_best_response_to_mixed",
    "find_pure_nash_equilibria",
    "find_mixed_nash_equilibrium",
    "find_all_mixed_equilibria",
    "is_pareto_efficient",
    "find_pareto_frontier",
    "find_social_optimum",
    "compute_social_welfare",
    "EquilibriumAnalyzer",
    
    # Camera Agents
    "CameraAgent",
    "CameraCoordinator",
    
    # Real-time Director
    "Director",
    
    # N-Player Game (Multi-Camera)
    "NPlayerGameMatrix",
    "calculate_n_player_payoff",
    "calculate_n_player_coordination",
    "MultiCameraAgent",
    "MultiCameraCoordinator",
    "CameraConfig"
]
