import numpy as np
from .view_presets import ViewPreset, ViewType

class Camera:
    def __init__(self, camera_id, position):
        self.id = camera_id
        self.pos = np.array(position)
        self.presets = {
            "ball": ViewPreset(ViewType.BALL_FOLLOW, [0, 0], zoom_level=15),
            "wide": ViewPreset(ViewType.TACTICAL_WIDE, [50, 30], zoom_level=60),
            "goal": ViewPreset(ViewType.GOAL_A, [5, 30], zoom_level=25)
        }
        self.current_action = "wide"

    def calculate_interest_score(self, action_name, state):
        """Calculates the raw 'Interestingness' captured by this action."""
        preset = self.presets[action_name]
        box = preset.get_coverage_box(state)
        
        # Sample the interest map within the coverage box
        # (Simplified: check if ball is inside for this example)
        bx, by = state["ball_pos"]
        if box[0] <= bx <= box[2] and box[1] <= by <= box[3]:
            return 10.0 # High value if ball is captured
        return 2.0 # Baseline value for general coverage

    def get_overlap(self, action_name, other_camera, other_action, state):
        """Calculates 2D intersection area between two camera views."""
        box1 = self.presets[action_name].get_coverage_box(state)
        box2 = other_camera.presets[other_action].get_coverage_box(state)
        
        dx = min(box1[2], box2[2]) - max(box1[0], box2[0])
        dy = min(box1[3], box2[3]) - max(box1[1], box2[1])
        
        if dx > 0 and dy > 0:
            return dx * dy
        return 0.0