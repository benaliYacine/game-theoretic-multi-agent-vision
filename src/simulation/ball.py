import numpy as np

class Ball:
    def __init__(self, x=50, y=30):
        self.pos = np.array([float(x), float(y)])
        self.vel = np.array([0.5, 0.2])
        self.interest_radius = 15.0  # Radius of high interest

    def update(self, field_width, field_height):
        # Update position with simple physics
        self.pos += self.vel
        
        # Bounce off the walls
        if self.pos[0] <= 0 or self.pos[0] >= field_width:
            self.vel[0] *= -1
        if self.pos[1] <= 0 or self.pos[1] >= field_height:
            self.vel[1] *= -1
            
        # Add a bit of random jitter to make it dynamic
        self.vel += np.random.uniform(-0.05, 0.05, size=2)
        self.vel = np.clip(self.vel, -1.5, 1.5)

    def get_state(self):
        return {"pos": self.pos.copy(), "interest": 1.0}