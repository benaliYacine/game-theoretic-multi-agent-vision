import numpy as np
from .ball import Ball
from .player import TeamManager

class Field:
    def __init__(self, width=100, height=60):
        self.width = width
        self.height = height
        self.ball = Ball(width/2, height/2)
        self.team_a = TeamManager(num_players=3)
        self.interest_map_res = (20, 12) # Low res grid for game logic

    def step(self):
        self.ball.update(self.width, self.height)
        self.team_a.update(self.ball.pos)
        return self.get_state()

    def get_interest_map(self):
        # Generates a heatmap where higher values = better payoff
        grid_x, grid_y = self.interest_map_res
        heatmap = np.zeros((grid_y, grid_x))
        
        # 1. Ball Interest (Gaussian-like decay)
        bx, by = self.ball.pos
        for i in range(grid_y):
            for j in range(grid_x):
                cell_center = np.array([j * (self.width/grid_x), i * (self.height/grid_y)])
                dist = np.linalg.norm(cell_center - self.ball.pos)
                heatmap[i, j] += 10.0 / (1.0 + dist*0.5) # Strong ball focus
                
        # 2. Goal Interest (Fixed high value regions)
        heatmap[:, 0] += 2.0  # Left Goal
        heatmap[:, -1] += 2.0 # Right Goal
        
        return heatmap

    def get_state(self):
        return {
            "ball_pos": self.ball.pos,
            "player_positions": self.team_a.get_positions(),
            "interest_map": self.get_interest_map(),
            "field_dim": (self.width, self.height)
        }