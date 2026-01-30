"""
Player Simulation for Football Field

Simulates players with team-aware movement and formations.
"""

import numpy as np
from typing import List, Optional


class Player:
    """
    Individual player with position and movement behavior.
    
    Attributes:
        id: Player ID
        team: Team ID (1 or 2)
        pos: Current position [x, y]
        role: Player role (goalkeeper, defender, midfielder, forward)
        speed: Movement speed
    """
    
    def __init__(
        self,
        player_id: int,
        team_id: int,
        initial_pos: List[float],
        role: str = "midfielder",
        speed: float = 0.3
    ):
        self.id = player_id
        self.team = team_id
        self.pos = np.array(initial_pos, dtype=float)
        self.role = role
        self.speed = speed
        self.home_pos = np.array(initial_pos, dtype=float)
    
    def update(self, ball_pos: np.ndarray, field_width: float = 100, field_height: float = 60):
        """
        Update player position based on ball and role.
        
        Args:
            ball_pos: Current ball position
            field_width: Field width
            field_height: Field height
        """
        # Movement behavior based on role
        if self.role == "goalkeeper":
            # Stay near goal, move slightly toward ball on y-axis
            target_y = np.clip(ball_pos[1], 20, 40)
            self.pos[1] += (target_y - self.pos[1]) * 0.1
        
        elif self.role == "defender":
            # Stay between ball and goal, don't go too far forward
            target = self._defend_position(ball_pos)
            self._move_toward(target)
        
        elif self.role == "midfielder":
            # Follow ball moderately
            direction = ball_pos - self.pos
            dist = np.linalg.norm(direction)
            if dist > 15:  # Only move if far from ball
                self._move_toward(ball_pos)
            else:
                # Jitter around current position
                self.pos += np.random.uniform(-0.2, 0.2, 2)
        
        elif self.role == "forward":
            # Aggressively follow ball
            self._move_toward(ball_pos, speed_mult=1.5)
        
        else:
            # Default: slowly follow ball
            direction = ball_pos - self.pos
            dist = np.linalg.norm(direction)
            if dist > 5:
                self.pos += (direction / dist) * self.speed
        
        # Add noise
        self.pos += np.random.uniform(-0.1, 0.1, 2)
        
        # Clamp to field
        self.pos[0] = np.clip(self.pos[0], 2, field_width - 2)
        self.pos[1] = np.clip(self.pos[1], 2, field_height - 2)
    
    def _move_toward(self, target: np.ndarray, speed_mult: float = 1.0):
        """Move toward a target position."""
        direction = target - self.pos
        dist = np.linalg.norm(direction)
        if dist > 0.5:
            self.pos += (direction / dist) * self.speed * speed_mult
    
    def _defend_position(self, ball_pos: np.ndarray) -> np.ndarray:
        """Calculate defensive position between ball and home."""
        # Stay between ball and home position
        defend_x = (self.home_pos[0] + ball_pos[0]) / 2
        defend_y = ball_pos[1]  # Track ball on y-axis
        
        # Don't go too far from home
        defend_x = np.clip(defend_x, self.home_pos[0] - 20, self.home_pos[0] + 20)
        
        return np.array([defend_x, defend_y])


class TeamManager:
    """
    Manages a team of players with formation.
    
    Attributes:
        players: List of Player objects
        team_id: Team identifier
        side: Which side of the field ("left" or "right")
    """
    
    def __init__(
        self,
        num_players: int = 5,
        team_id: int = 1,
        side: str = "left"
    ):
        """
        Initialize team with formation.
        
        Args:
            num_players: Number of players (3-11)
            team_id: Team identifier
            side: "left" or "right" side of field
        """
        self.team_id = team_id
        self.side = side
        self.players = self._create_formation(num_players, side)
    
    def _create_formation(self, num_players: int, side: str) -> List[Player]:
        """Create players in a formation based on team size."""
        players = []
        
        # Base x position depending on side
        if side == "left":
            base_x = 15
            forward_x = 45
            gk_x = 3
        else:
            base_x = 85
            forward_x = 55
            gk_x = 97
        
        # Formation based on team size
        if num_players >= 1:
            # Goalkeeper
            players.append(Player(0, self.team_id, [gk_x, 30], "goalkeeper", 0.2))
        
        if num_players >= 3:
            # Defenders
            players.append(Player(1, self.team_id, [base_x, 20], "defender", 0.25))
            players.append(Player(2, self.team_id, [base_x, 40], "defender", 0.25))
        
        if num_players >= 5:
            # Midfielders
            mid_x = (base_x + forward_x) / 2
            players.append(Player(3, self.team_id, [mid_x, 15], "midfielder", 0.3))
            players.append(Player(4, self.team_id, [mid_x, 45], "midfielder", 0.3))
        
        if num_players >= 7:
            # More midfielders
            players.append(Player(5, self.team_id, [mid_x, 30], "midfielder", 0.3))
            players.append(Player(6, self.team_id, [mid_x + 5, 25], "midfielder", 0.3))
        
        if num_players >= 9:
            # Forwards
            players.append(Player(7, self.team_id, [forward_x, 25], "forward", 0.35))
            players.append(Player(8, self.team_id, [forward_x, 35], "forward", 0.35))
        
        if num_players >= 11:
            # Full team
            players.append(Player(9, self.team_id, [forward_x - 5, 20], "forward", 0.35))
            players.append(Player(10, self.team_id, [forward_x - 5, 40], "forward", 0.35))
        
        return players[:num_players]
    
    def update(self, ball_pos: np.ndarray, field_width: float = 100, field_height: float = 60):
        """Update all players."""
        for player in self.players:
            player.update(ball_pos, field_width, field_height)
    
    def get_positions(self) -> List[np.ndarray]:
        """Get positions of all players."""
        return [p.pos.copy() for p in self.players]
    
    def get_player_info(self) -> List[dict]:
        """Get detailed info for all players."""
        return [
            {
                "id": p.id,
                "team": p.team,
                "pos": p.pos.copy(),
                "role": p.role
            }
            for p in self.players
        ]
