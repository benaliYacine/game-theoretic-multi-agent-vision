from enum import Enum

class ViewType(Enum):
    BALL_FOLLOW = "ball_follow"    # Tight zoom on ball
    TACTICAL_WIDE = "tactical"     # Wide view of midfield
    GOAL_A = "goal_a"              # Fixed focus on Goal A
    CROWD = "crowd"                # Pan to the stands

class ViewPreset:
    def __init__(self, view_type, center_coords, zoom_level):
        self.view_type = view_type
        self.center = center_coords # [x, y]
        self.zoom = zoom_level      # Smaller = tighter zoom (e.g. 10 units wide)

    def get_coverage_box(self, state):
        """Returns [x_min, y_min, x_max, y_max] based on the preset logic."""
        target = self.center
        if self.view_type == ViewType.BALL_FOLLOW:
            target = state["ball_pos"]
        
        half_w = self.zoom / 2
        half_h = (self.zoom * 0.6) / 2 # Assuming 16:9 aspect ratio
        
        return [target[0]-half_w, target[1]-half_h, target[0]+half_w, target[1]+half_h]