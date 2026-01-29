import numpy as np

class Player:
    def __init__(self, player_id, team_id, initial_pos):
        self.id = player_id
        self.team = team_id
        self.pos = np.array(initial_pos, dtype=float)
        self.speed = 0.3

    def update(self, ball_pos):
        # Simple behavior: move slowly toward the ball
        direction = ball_pos - self.pos
        dist = np.linalg.norm(direction)
        if dist > 5:
            self.pos += (direction / dist) * self.speed
        
        # Add minor noise to movement
        self.pos += np.random.uniform(-0.1, 0.1, size=2)

class TeamManager:
    def __init__(self, num_players=5):
        self.players = [
            Player(i, team_id=1, initial_pos=[20, 10 + i*10]) 
            for i in range(num_players)
        ]

    def update(self, ball_pos):
        for p in self.players:
            p.update(ball_pos)

    def get_positions(self):
        return [p.pos.copy() for p in self.players]