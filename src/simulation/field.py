"""
2D Football Field Simulation with Game Events

Simulates a football field with ball, players, and dynamic game events
(attacks, defense, set pieces, goals, etc.)
"""

import numpy as np
from enum import Enum
from typing import Optional, List, Tuple
from dataclasses import dataclass

from .ball import Ball
from .player import TeamManager


class GamePhase(Enum):
    """Game phases that affect camera strategy."""
    MIDFIELD_POSSESSION = "midfield_possession"
    ATTACK_LEFT = "attack_left"
    ATTACK_RIGHT = "attack_right"
    CORNER_KICK_LEFT = "corner_kick_left"
    CORNER_KICK_RIGHT = "corner_kick_right"
    FREE_KICK = "free_kick"
    GOAL_SCORED = "goal_scored"
    KICKOFF = "kickoff"


@dataclass
class GameEvent:
    """Represents a game event with duration and target."""
    phase: GamePhase
    duration: int  # Remaining timesteps
    target_pos: Optional[np.ndarray] = None  # Target position for ball
    intensity: float = 1.0  # How "exciting" the event is


class Field:
    """
    2D Football Field with dynamic game events.
    
    Features:
    - Ball and player simulation
    - Game phase transitions (midfield, attack, set pieces)
    - Interest map generation based on game state
    - Event-driven gameplay for realistic scenarios
    """
    
    def __init__(self, width: int = 100, height: int = 60, enable_events: bool = True):
        """
        Initialize the field.
        
        Args:
            width: Field width (default 100)
            height: Field height (default 60)
            enable_events: Whether to use dynamic game events
        """
        self.width = width
        self.height = height
        self.ball = Ball(width/2, height/2)
        self.team_a = TeamManager(num_players=5, team_id=1, side="left")
        self.team_b = TeamManager(num_players=5, team_id=2, side="right")
        self.interest_map_res = (20, 12)
        
        # Game event system
        self.enable_events = enable_events
        self.current_event: Optional[GameEvent] = None
        self.event_history: List[GamePhase] = []
        self.step_count = 0
        
        # Event probabilities (per step)
        self.event_probs = {
            "attack": 0.02,      # Chance to start an attack
            "corner": 0.005,    # Chance for corner kick
            "free_kick": 0.003, # Chance for free kick
            "goal": 0.001,      # Chance for goal (during attack)
        }
    
    def step(self) -> dict:
        """
        Advance simulation by one timestep.
        
        Returns:
            Current game state
        """
        self.step_count += 1
        
        if self.enable_events:
            self._update_events()
        
        # Update ball based on current event
        if self.current_event:
            self._update_ball_for_event()
        else:
            self.ball.update(self.width, self.height)
        
        # Update players
        self.team_a.update(self.ball.pos)
        self.team_b.update(self.ball.pos)
        
        return self.get_state()
    
    def _update_events(self):
        """Update game event state."""
        # Decrease duration of current event
        if self.current_event:
            self.current_event.duration -= 1
            if self.current_event.duration <= 0:
                self._end_event()
        
        # Maybe trigger new event
        if self.current_event is None:
            self._maybe_trigger_event()
    
    def _maybe_trigger_event(self):
        """Randomly trigger a game event based on probabilities."""
        roll = np.random.random()
        
        ball_x = self.ball.pos[0]
        
        # Attack event (more likely when ball is in opponent's half)
        if roll < self.event_probs["attack"]:
            if ball_x > 50:
                self._start_event(GamePhase.ATTACK_RIGHT, duration=40)
            else:
                self._start_event(GamePhase.ATTACK_LEFT, duration=40)
        
        # Corner kick
        elif roll < self.event_probs["attack"] + self.event_probs["corner"]:
            if np.random.random() > 0.5:
                self._start_event(GamePhase.CORNER_KICK_RIGHT, duration=30)
            else:
                self._start_event(GamePhase.CORNER_KICK_LEFT, duration=30)
        
        # Free kick
        elif roll < self.event_probs["attack"] + self.event_probs["corner"] + self.event_probs["free_kick"]:
            self._start_event(GamePhase.FREE_KICK, duration=25)
    
    def _start_event(self, phase: GamePhase, duration: int):
        """Start a new game event."""
        target_pos = self._get_event_target(phase)
        intensity = self._get_event_intensity(phase)
        
        self.current_event = GameEvent(
            phase=phase,
            duration=duration,
            target_pos=target_pos,
            intensity=intensity
        )
        self.event_history.append(phase)
    
    def _get_event_target(self, phase: GamePhase) -> np.ndarray:
        """Get target position for event."""
        if phase == GamePhase.ATTACK_RIGHT:
            return np.array([90.0 + np.random.uniform(-5, 5), 30.0 + np.random.uniform(-10, 10)])
        elif phase == GamePhase.ATTACK_LEFT:
            return np.array([10.0 + np.random.uniform(-5, 5), 30.0 + np.random.uniform(-10, 10)])
        elif phase == GamePhase.CORNER_KICK_RIGHT:
            return np.array([98.0, np.random.choice([2.0, 58.0])])  # Corner flag
        elif phase == GamePhase.CORNER_KICK_LEFT:
            return np.array([2.0, np.random.choice([2.0, 58.0])])
        elif phase == GamePhase.FREE_KICK:
            return np.array([np.random.uniform(30, 70), np.random.uniform(10, 50)])
        elif phase == GamePhase.GOAL_SCORED:
            return np.array([50.0, 30.0])  # Back to center
        elif phase == GamePhase.KICKOFF:
            return np.array([50.0, 30.0])
        else:
            return np.array([50.0, 30.0])
    
    def _get_event_intensity(self, phase: GamePhase) -> float:
        """Get intensity (excitement level) for event."""
        intensities = {
            GamePhase.MIDFIELD_POSSESSION: 0.5,
            GamePhase.ATTACK_LEFT: 0.8,
            GamePhase.ATTACK_RIGHT: 0.8,
            GamePhase.CORNER_KICK_LEFT: 0.9,
            GamePhase.CORNER_KICK_RIGHT: 0.9,
            GamePhase.FREE_KICK: 0.7,
            GamePhase.GOAL_SCORED: 1.0,
            GamePhase.KICKOFF: 0.4,
        }
        return intensities.get(phase, 0.5)
    
    def _update_ball_for_event(self):
        """Update ball movement based on current event."""
        if self.current_event is None:
            return
        
        target = self.current_event.target_pos
        if target is None:
            self.ball.update(self.width, self.height)
            return
        
        # Move ball toward target with some noise
        direction = target - self.ball.pos
        dist = np.linalg.norm(direction)
        
        if dist > 2:
            # Move toward target
            speed = min(2.0, dist / 10)
            direction = direction / dist
            self.ball.pos += direction * speed
            
            # Add noise
            self.ball.pos += np.random.uniform(-0.5, 0.5, 2)
        else:
            # Near target - add jitter
            self.ball.pos += np.random.uniform(-1, 1, 2)
        
        # Clamp to field
        self.ball.pos[0] = np.clip(self.ball.pos[0], 1, self.width - 1)
        self.ball.pos[1] = np.clip(self.ball.pos[1], 1, self.height - 1)
        
        # Check for goal during attack
        if self.current_event.phase in [GamePhase.ATTACK_LEFT, GamePhase.ATTACK_RIGHT]:
            if np.random.random() < 0.02:  # 2% chance per step during attack
                self._trigger_goal()
    
    def _trigger_goal(self):
        """Trigger a goal event."""
        self.current_event = GameEvent(
            phase=GamePhase.GOAL_SCORED,
            duration=50,  # Celebration time
            target_pos=np.array([50.0, 30.0]),
            intensity=1.0
        )
        self.event_history.append(GamePhase.GOAL_SCORED)
    
    def _end_event(self):
        """End current event and return to normal play."""
        self.current_event = None
    
    def get_current_phase(self) -> GamePhase:
        """Get current game phase."""
        if self.current_event:
            return self.current_event.phase
        return GamePhase.MIDFIELD_POSSESSION
    
    def get_interest_map(self) -> np.ndarray:
        """
        Generate interest heatmap.
        
        Higher values indicate more important regions to capture.
        """
        grid_x, grid_y = self.interest_map_res
        heatmap = np.zeros((grid_y, grid_x))
        
        # Ball interest (Gaussian-like decay)
        for i in range(grid_y):
            for j in range(grid_x):
                cell_center = np.array([
                    j * (self.width / grid_x) + self.width / grid_x / 2,
                    i * (self.height / grid_y) + self.height / grid_y / 2
                ])
                dist = np.linalg.norm(cell_center - self.ball.pos)
                heatmap[i, j] += 10.0 / (1.0 + dist * 0.5)
        
        # Goal interest
        heatmap[:, 0] += 2.0   # Left goal
        heatmap[:, -1] += 2.0  # Right goal
        
        # Event-based interest boost
        if self.current_event:
            intensity = self.current_event.intensity
            
            if self.current_event.phase in [GamePhase.ATTACK_RIGHT, GamePhase.CORNER_KICK_RIGHT]:
                heatmap[:, -3:] += 5.0 * intensity  # Right goal area
            elif self.current_event.phase in [GamePhase.ATTACK_LEFT, GamePhase.CORNER_KICK_LEFT]:
                heatmap[:, :3] += 5.0 * intensity   # Left goal area
            elif self.current_event.phase == GamePhase.GOAL_SCORED:
                # Crowd interest spike during goals
                heatmap[0:2, :] += 3.0   # Top crowd
                heatmap[-2:, :] += 3.0   # Bottom crowd
        
        # Player density interest
        all_positions = self.team_a.get_positions() + self.team_b.get_positions()
        for pos in all_positions:
            grid_j = int(np.clip(pos[0] / self.width * grid_x, 0, grid_x - 1))
            grid_i = int(np.clip(pos[1] / self.height * grid_y, 0, grid_y - 1))
            heatmap[grid_i, grid_j] += 1.0
        
        return heatmap
    
    def get_state(self) -> dict:
        """
        Get current game state.
        
        Returns comprehensive state for game theory computations.
        """
        return {
            "ball_pos": self.ball.pos.copy(),
            "player_positions": self.team_a.get_positions() + self.team_b.get_positions(),
            "team_a_positions": self.team_a.get_positions(),
            "team_b_positions": self.team_b.get_positions(),
            "interest_map": self.get_interest_map(),
            "field_dim": (self.width, self.height),
            "game_phase": self.get_current_phase().value,
            "event_intensity": self.current_event.intensity if self.current_event else 0.5,
            "step": self.step_count
        }
    
    def force_event(self, phase: GamePhase, duration: int = 30):
        """Force a specific game event (for testing/demos)."""
        self._start_event(phase, duration)
    
    def reset(self):
        """Reset field to initial state."""
        self.ball = Ball(self.width / 2, self.height / 2)
        self.team_a = TeamManager(num_players=5, team_id=1, side="left")
        self.team_b = TeamManager(num_players=5, team_id=2, side="right")
        self.current_event = None
        self.event_history = []
        self.step_count = 0
