"""
Multi-Camera Coordinator for N-Player Game-Theoretic Coordination

Extends the 2-player coordinator to support 3-6 cameras with
various coordination strategies.
"""

import numpy as np
from typing import List, Tuple, Optional, Dict
from dataclasses import dataclass

from .presets import (
    PresetType, STRATEGY_NAMES, STRATEGY_INDEX, NUM_STRATEGIES,
    create_all_presets
)
from .n_player_game import NPlayerGameMatrix, calculate_n_player_payoff


@dataclass
class CameraConfig:
    """Configuration for a single camera."""
    camera_id: int
    position: List[float]
    goal_side: str
    name: str


class MultiCameraAgent:
    """
    A camera agent for n-player coordination.
    
    Supports:
    - Best Response: Play best response to others' last actions
    - Nash: Play according to Nash equilibrium (if found)
    - Fictitious Play: Learn from historical opponent behavior
    """
    
    def __init__(self, config: CameraConfig):
        self.camera_id = config.camera_id
        self.position = np.array(config.position)
        self.goal_side = config.goal_side
        self.name = config.name
        
        self.presets = create_all_presets(config.goal_side)
        self.current_strategy = PresetType.TACTICAL_WIDE
        self.strategy_history: List[PresetType] = []
        
        # For fictitious play: track observed strategies of each other camera
        self.opponent_counts: Dict[int, np.ndarray] = {}
        
        self.mode = "best_response"
    
    def get_current_preset(self):
        return self.presets[self.current_strategy]
    
    def get_coverage_box(self, state: dict) -> tuple:
        return self.get_current_preset().get_coverage_box(state)
    
    def observe_others(self, camera_id: int, strategy: PresetType):
        """Update observation counts for fictitious play."""
        if camera_id not in self.opponent_counts:
            self.opponent_counts[camera_id] = np.ones(NUM_STRATEGIES)  # Laplace smoothing
        self.opponent_counts[camera_id][STRATEGY_INDEX[strategy]] += 1
    
    def select_best_response(
        self,
        game: NPlayerGameMatrix,
        other_strategies: List[PresetType],
        state: dict
    ) -> PresetType:
        """Select best response given others' strategies."""
        best_strategy, _ = game.find_best_response(
            self.camera_id, other_strategies, state
        )
        return best_strategy
    
    def select_fictitious_play(
        self,
        game: NPlayerGameMatrix,
        state: dict,
        other_camera_ids: List[int]
    ) -> PresetType:
        """
        Select strategy using fictitious play.
        
        Computes expected payoff against empirical distribution of opponents.
        """
        # Build expected opponent distributions
        expected_payoffs = np.zeros(NUM_STRATEGIES)
        
        for my_strat_idx, my_strategy in enumerate(STRATEGY_NAMES):
            # Sample opponent strategies based on observed frequencies
            # (simplified: use most likely opponent strategies)
            other_strategies = []
            for other_id in other_camera_ids:
                if other_id in self.opponent_counts:
                    dist = self.opponent_counts[other_id] / np.sum(self.opponent_counts[other_id])
                    most_likely_idx = np.argmax(dist)
                    other_strategies.append(STRATEGY_NAMES[most_likely_idx])
                else:
                    other_strategies.append(PresetType.TACTICAL_WIDE)  # Default
            
            # Compute payoff for this strategy
            full_strategies = (
                other_strategies[:self.camera_id] +
                [my_strategy] +
                other_strategies[self.camera_id:]
            )
            expected_payoffs[my_strat_idx] = game.get_payoff(
                self.camera_id, full_strategies, state
            )
        
        best_idx = np.argmax(expected_payoffs)
        return STRATEGY_NAMES[best_idx]
    
    def update(
        self,
        game: NPlayerGameMatrix,
        state: dict,
        other_strategies: Optional[List[PresetType]] = None,
        other_camera_ids: Optional[List[int]] = None,
        nash_profile: Optional[List[PresetType]] = None
    ) -> PresetType:
        """
        Update strategy based on mode.
        
        Args:
            game: N-player game matrix
            state: Current game state
            other_strategies: Current strategies of other cameras
            other_camera_ids: IDs of other cameras (for fictitious play)
            nash_profile: Precomputed Nash equilibrium (if available)
        
        Returns:
            Selected strategy
        """
        # Record history
        self.strategy_history.append(self.current_strategy)
        
        # Update observations for fictitious play
        if other_strategies and other_camera_ids:
            for oid, ostrat in zip(other_camera_ids, other_strategies):
                self.observe_others(oid, ostrat)
        
        # Select based on mode
        if self.mode == "best_response" and other_strategies:
            new_strategy = self.select_best_response(game, other_strategies, state)
        elif self.mode == "nash" and nash_profile:
            new_strategy = nash_profile[self.camera_id]
        elif self.mode == "fictitious" and other_camera_ids:
            new_strategy = self.select_fictitious_play(game, state, other_camera_ids)
        else:
            new_strategy = self.current_strategy
        
        self.current_strategy = new_strategy
        return new_strategy
    
    def reset(self):
        self.current_strategy = PresetType.TACTICAL_WIDE
        self.strategy_history = []
        self.opponent_counts = {}
    
    def set_mode(self, mode: str):
        if mode in ["best_response", "nash", "fictitious"]:
            self.mode = mode
        else:
            raise ValueError(f"Unknown mode: {mode}")


class MultiCameraCoordinator:
    """
    Coordinates N cameras using game-theoretic methods.
    
    Default: 4 cameras positioned around the field.
    """
    
    def __init__(self, num_cameras: int = 4):
        """
        Initialize coordinator with N cameras.
        
        Args:
            num_cameras: Number of cameras (3-6 recommended)
        """
        self.num_cameras = num_cameras
        
        # Default configurations
        configs = [
            CameraConfig(0, [0, 30], "right", "Camera 1 (Left Sideline)"),
            CameraConfig(1, [100, 30], "left", "Camera 2 (Right Sideline)"),
            CameraConfig(2, [50, 0], "right", "Camera 3 (Behind Goal A)"),
            CameraConfig(3, [50, 60], "left", "Camera 4 (Behind Goal B)"),
            CameraConfig(4, [25, 30], "right", "Camera 5 (Left-Center)"),
            CameraConfig(5, [75, 30], "left", "Camera 6 (Right-Center)"),
        ][:num_cameras]
        
        self.cameras = [MultiCameraAgent(cfg) for cfg in configs]
        self.game = NPlayerGameMatrix(num_cameras)
        
        self.step_count = 0
        self.strategy_history: List[List[PresetType]] = []
        self.payoff_history: List[List[float]] = []
        
        # Cache for Nash equilibrium (recomputed periodically)
        self._cached_nash: Optional[List[PresetType]] = None
        self._nash_cache_step = -10
    
    def step(self, state: dict) -> List[PresetType]:
        """
        Perform one coordination step.
        
        Args:
            state: Current game state
        
        Returns:
            List of strategies for all cameras
        """
        # Get current strategies
        current_strategies = [cam.current_strategy for cam in self.cameras]
        
        # Periodically recompute Nash (expensive, so cache it)
        if self.cameras[0].mode == "nash":
            if self.step_count - self._nash_cache_step > 20:
                nash_eqs = self.game.find_pure_nash_equilibria(state, max_check=500)
                if nash_eqs:
                    # Pick Nash with highest welfare
                    best_nash = max(nash_eqs, key=lambda ne: self.game.get_social_welfare(ne, state))
                    self._cached_nash = best_nash
                self._nash_cache_step = self.step_count
        
        # Update each camera
        new_strategies = []
        for i, cam in enumerate(self.cameras):
            other_strategies = current_strategies[:i] + current_strategies[i+1:]
            other_ids = [j for j in range(self.num_cameras) if j != i]
            
            new_strat = cam.update(
                self.game,
                state,
                other_strategies=other_strategies,
                other_camera_ids=other_ids,
                nash_profile=self._cached_nash
            )
            new_strategies.append(new_strat)
        
        # Record history
        payoffs = self.game.get_all_payoffs(new_strategies, state)
        self.strategy_history.append(new_strategies)
        self.payoff_history.append(payoffs)
        self.step_count += 1
        
        return new_strategies
    
    def get_current_strategies(self) -> List[PresetType]:
        return [cam.current_strategy for cam in self.cameras]
    
    def get_current_payoffs(self, state: dict) -> List[float]:
        strategies = self.get_current_strategies()
        return self.game.get_all_payoffs(strategies, state)
    
    def set_mode(self, mode: str):
        for cam in self.cameras:
            cam.set_mode(mode)
    
    def reset(self):
        for cam in self.cameras:
            cam.reset()
        self.step_count = 0
        self.strategy_history = []
        self.payoff_history = []
        self._cached_nash = None
        self._nash_cache_step = -10
    
    def get_strategy_summary(self) -> Dict[str, Dict[str, float]]:
        """Get strategy distribution summary for each camera."""
        summary = {}
        for cam in self.cameras:
            if cam.strategy_history:
                counts = {}
                for s in cam.strategy_history:
                    counts[s.value] = counts.get(s.value, 0) + 1
                total = len(cam.strategy_history)
                summary[cam.name] = {k: v/total for k, v in counts.items()}
            else:
                summary[cam.name] = {}
        return summary
    
    def analyze_convergence(self) -> dict:
        """Analyze whether cameras have converged to stable configuration."""
        if len(self.strategy_history) < 10:
            return {"converged": False, "reason": "Not enough history"}
        
        last_n = self.strategy_history[-10:]
        if all(s == last_n[0] for s in last_n):
            # Check if it's a Nash equilibrium
            state = self.game.last_state
            if state:
                nash_eqs = self.game.find_pure_nash_equilibria(state, max_check=100)
                is_nash = last_n[0] in nash_eqs
            else:
                is_nash = False
            
            return {
                "converged": True,
                "strategy_profile": [s.value for s in last_n[0]],
                "is_nash_equilibrium": is_nash,
                "steps_to_converge": self.step_count - 10
            }
        
        return {"converged": False, "reason": "Strategies still changing"}
    
    def compute_metrics(self, state: dict) -> dict:
        """Compute comprehensive metrics for current configuration."""
        strategies = self.get_current_strategies()
        payoffs = self.get_current_payoffs(state)
        
        # Compute pairwise IoU for redundancy
        from .payoff_calculator import calculate_iou
        ious = []
        for i in range(self.num_cameras):
            for j in range(i+1, self.num_cameras):
                box_i = self.cameras[i].get_coverage_box(state)
                box_j = self.cameras[j].get_coverage_box(state)
                ious.append(calculate_iou(box_i, box_j))
        
        avg_iou = np.mean(ious) if ious else 0.0
        
        # Price of Anarchy
        poa_analysis = self.game.compute_price_of_anarchy(state)
        
        return {
            "strategies": [s.value for s in strategies],
            "payoffs": payoffs,
            "total_welfare": sum(payoffs),
            "avg_redundancy": avg_iou,
            "diversity": 1.0 - avg_iou,
            "price_of_anarchy": poa_analysis.get("price_of_anarchy"),
            "num_nash_equilibria": poa_analysis.get("num_nash_equilibria", 0)
        }
