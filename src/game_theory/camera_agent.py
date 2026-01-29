"""
Camera Agent for Game-Theoretic Strategy Selection

Implements intelligent camera agents that use game theory to select
their viewing strategies in a multi-camera coordination scenario.
"""

import numpy as np
from typing import Optional, Tuple, List

from .presets import (
    ViewPreset, PresetType,
    STRATEGY_NAMES, STRATEGY_INDEX, NUM_STRATEGIES,
    create_all_presets
)
from .payoff_calculator import calculate_payoff
from .game_matrix import GameMatrix
from .equilibrium import (
    find_best_response, 
    find_pure_nash_equilibria,
    find_best_response_to_mixed
)


class CameraAgent:
    """
    A camera agent that selects viewing strategies using game theory.
    
    The agent can operate in different modes:
    - Best Response: Always play best response to opponent's last action
    - Nash Equilibrium: Play according to computed Nash equilibrium
    - Fictitious Play: Learn opponent's strategy over time
    
    Attributes:
        camera_id: Unique identifier for this camera
        position: Physical position of the camera [x, y]
        presets: Dict of available ViewPresets
        current_strategy: Current selected strategy (PresetType)
        strategy_history: History of strategies played
    """
    
    def __init__(self, camera_id: int, position: list, goal_side: str = "right"):
        """
        Initialize a camera agent.
        
        Args:
            camera_id: Unique ID (0 or 1 for 2-camera system)
            position: [x, y] position on field edge
            goal_side: Which goal this camera focuses on for goal presets
        """
        self.camera_id = camera_id
        self.position = np.array(position)
        self.presets = create_all_presets(goal_side)
        self.goal_side = goal_side
        
        # Current and historical state
        self.current_strategy = PresetType.TACTICAL_WIDE  # Default safe choice
        self.strategy_history: List[PresetType] = []
        
        # Opponent modeling (for fictitious play)
        self.opponent_strategy_counts = np.ones(NUM_STRATEGIES)  # Laplace smoothing
        
        # Mode settings
        self.mode = "best_response"  # "best_response", "nash", "fictitious"
    
    def get_current_preset(self) -> ViewPreset:
        """Get the ViewPreset for current strategy."""
        return self.presets[self.current_strategy]
    
    def get_coverage_box(self, state: dict) -> tuple:
        """Get current view coverage box."""
        return self.get_current_preset().get_coverage_box(state)
    
    def compute_payoffs(self, state: dict, opponent_agent: 'CameraAgent') -> np.ndarray:
        """
        Compute payoffs for all strategies against opponent's current strategy.
        
        Args:
            state: Current game state
            opponent_agent: The other camera agent
        
        Returns:
            Array of payoffs for each of our strategies
        """
        payoffs = np.zeros(NUM_STRATEGIES)
        opponent_preset = opponent_agent.get_current_preset()
        
        for i, strategy in enumerate(STRATEGY_NAMES):
            my_preset = self.presets[strategy]
            payoffs[i] = calculate_payoff(my_preset, opponent_preset, state)
        
        return payoffs
    
    def select_best_response(self, state: dict, opponent_strategy: PresetType) -> PresetType:
        """
        Select the best response strategy given opponent's choice.
        
        Args:
            state: Current game state
            opponent_strategy: Opponent's strategy
        
        Returns:
            Best response strategy
        """
        opponent_preset = self.presets[opponent_strategy]  # Assumes same presets
        
        best_payoff = -np.inf
        best_strategy = self.current_strategy
        
        for strategy in STRATEGY_NAMES:
            my_preset = self.presets[strategy]
            payoff = calculate_payoff(my_preset, opponent_preset, state)
            
            if payoff > best_payoff:
                best_payoff = payoff
                best_strategy = strategy
        
        return best_strategy
    
    def select_nash_strategy(self, game_matrix: GameMatrix) -> PresetType:
        """
        Select strategy according to Nash equilibrium.
        
        Args:
            game_matrix: Computed GameMatrix
        
        Returns:
            Strategy from Nash equilibrium (or best available)
        """
        pure_nash = find_pure_nash_equilibria(
            game_matrix.payoff_matrix_p1,
            game_matrix.payoff_matrix_p2
        )
        
        if pure_nash:
            # Pick the first Nash equilibrium
            if self.camera_id == 0:
                return STRATEGY_NAMES[pure_nash[0][0]]
            else:
                return STRATEGY_NAMES[pure_nash[0][1]]
        
        # No pure Nash found - fall back to best response to tactical
        return self.select_best_response(
            game_matrix.last_state, 
            PresetType.TACTICAL_WIDE
        )
    
    def select_fictitious_play_strategy(self, state: dict) -> PresetType:
        """
        Select strategy using fictitious play.
        
        Uses historical opponent strategy frequencies to compute
        expected best response.
        
        Args:
            state: Current game state
        
        Returns:
            Best response to empirical opponent distribution
        """
        # Compute opponent's empirical strategy distribution
        opponent_dist = self.opponent_strategy_counts / np.sum(self.opponent_strategy_counts)
        
        # Compute expected payoff for each of our strategies
        expected_payoffs = np.zeros(NUM_STRATEGIES)
        
        for i, my_strategy in enumerate(STRATEGY_NAMES):
            my_preset = self.presets[my_strategy]
            for j, opp_strategy in enumerate(STRATEGY_NAMES):
                opp_preset = self.presets[opp_strategy]
                payoff = calculate_payoff(my_preset, opp_preset, state)
                expected_payoffs[i] += opponent_dist[j] * payoff
        
        # Select best expected payoff
        best_idx = np.argmax(expected_payoffs)
        return STRATEGY_NAMES[best_idx]
    
    def update(self, state: dict, opponent_strategy: Optional[PresetType] = None,
               game_matrix: Optional[GameMatrix] = None) -> PresetType:
        """
        Update strategy based on current mode and information.
        
        Args:
            state: Current game state
            opponent_strategy: Opponent's last strategy (if known)
            game_matrix: Precomputed game matrix (if available)
        
        Returns:
            Selected strategy
        """
        # Update opponent model if we observed their action
        if opponent_strategy is not None:
            opp_idx = STRATEGY_INDEX[opponent_strategy]
            self.opponent_strategy_counts[opp_idx] += 1
        
        # Select strategy based on mode
        if self.mode == "best_response" and opponent_strategy is not None:
            new_strategy = self.select_best_response(state, opponent_strategy)
        elif self.mode == "nash" and game_matrix is not None:
            new_strategy = self.select_nash_strategy(game_matrix)
        elif self.mode == "fictitious":
            new_strategy = self.select_fictitious_play_strategy(state)
        else:
            # Default: stay with current strategy
            new_strategy = self.current_strategy
        
        # Update state
        self.strategy_history.append(self.current_strategy)
        self.current_strategy = new_strategy
        
        return new_strategy
    
    def set_mode(self, mode: str):
        """Set the strategy selection mode."""
        if mode in ["best_response", "nash", "fictitious"]:
            self.mode = mode
        else:
            raise ValueError(f"Unknown mode: {mode}")
    
    def reset(self):
        """Reset agent to initial state."""
        self.current_strategy = PresetType.TACTICAL_WIDE
        self.strategy_history = []
        self.opponent_strategy_counts = np.ones(NUM_STRATEGIES)
    
    def get_strategy_distribution(self) -> dict:
        """Get distribution of strategies played historically."""
        if not self.strategy_history:
            return {}
        
        counts = {}
        for s in self.strategy_history:
            counts[s.value] = counts.get(s.value, 0) + 1
        
        total = len(self.strategy_history)
        return {k: v / total for k, v in counts.items()}


class CameraCoordinator:
    """
    Coordinates multiple camera agents using game theory.
    
    Manages the interaction between cameras and computes equilibria.
    """
    
    def __init__(self, num_cameras: int = 2):
        """
        Initialize coordinator with camera agents.
        
        Args:
            num_cameras: Number of cameras (default 2)
        """
        if num_cameras != 2:
            raise ValueError("Currently only 2-camera coordination is supported")
        
        # Create two cameras at opposite sides of the field
        self.cameras = [
            CameraAgent(0, [0, 30], goal_side="right"),   # Left side, watches right goal
            CameraAgent(1, [100, 30], goal_side="left")   # Right side, watches left goal
        ]
        
        self.game_matrix = GameMatrix(
            camera1_goal_side="right",
            camera2_goal_side="left"
        )
        
        self.step_count = 0
        self.equilibrium_history: List[Tuple[PresetType, PresetType]] = []
    
    def step(self, state: dict) -> Tuple[PresetType, PresetType]:
        """
        Perform one coordination step.
        
        Args:
            state: Current game state
        
        Returns:
            Tuple of (camera1_strategy, camera2_strategy)
        """
        # Compute game matrix for current state
        self.game_matrix.compute(state)
        
        # Get opponent's current strategy for each camera
        opp_strategy_0 = self.cameras[1].current_strategy
        opp_strategy_1 = self.cameras[0].current_strategy
        
        # Update each camera
        strat_0 = self.cameras[0].update(
            state, 
            opponent_strategy=opp_strategy_0,
            game_matrix=self.game_matrix
        )
        strat_1 = self.cameras[1].update(
            state,
            opponent_strategy=opp_strategy_1,
            game_matrix=self.game_matrix
        )
        
        self.step_count += 1
        self.equilibrium_history.append((strat_0, strat_1))
        
        return (strat_0, strat_1)
    
    def get_current_strategies(self) -> Tuple[PresetType, PresetType]:
        """Get current strategies of both cameras."""
        return (
            self.cameras[0].current_strategy,
            self.cameras[1].current_strategy
        )
    
    def get_current_payoffs(self) -> Tuple[float, float]:
        """Get payoffs for current strategy combination."""
        s1, s2 = self.get_current_strategies()
        return self.game_matrix.get_payoff(s1, s2)
    
    def set_mode(self, mode: str):
        """Set mode for all cameras."""
        for cam in self.cameras:
            cam.set_mode(mode)
    
    def reset(self):
        """Reset all cameras."""
        for cam in self.cameras:
            cam.reset()
        self.step_count = 0
        self.equilibrium_history = []
    
    def analyze_convergence(self) -> dict:
        """
        Analyze whether cameras have converged to an equilibrium.
        
        Returns:
            Dict with convergence analysis
        """
        if len(self.equilibrium_history) < 5:
            return {"converged": False, "reason": "Not enough history"}
        
        # Check if last N steps are the same
        last_n = self.equilibrium_history[-5:]
        if all(s == last_n[0] for s in last_n):
            # Check if this is a Nash equilibrium
            pure_nash = find_pure_nash_equilibria(
                self.game_matrix.payoff_matrix_p1,
                self.game_matrix.payoff_matrix_p2
            )
            
            current = (
                STRATEGY_INDEX[last_n[0][0]],
                STRATEGY_INDEX[last_n[0][1]]
            )
            
            is_nash = current in pure_nash
            
            return {
                "converged": True,
                "strategy_pair": last_n[0],
                "is_nash_equilibrium": is_nash,
                "steps_to_converge": self.step_count - 5
            }
        
        return {"converged": False, "reason": "Strategies still changing"}
