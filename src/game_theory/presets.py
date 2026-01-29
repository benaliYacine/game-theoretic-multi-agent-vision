"""
View Presets for Game-Theoretic Camera Coordination

Defines 6 camera view presets:
- P1: Ball Close - Tight zoom following the ball
- P2: Ball Medium - Medium zoom following the ball  
- P3: Tactical Wide - Wide view of midfield
- P4: Goal Wide - Wide view of goal area
- P5: Goal Mouth Close - Close-up on goal mouth
- P6: Crowd Reaction - View of crowd/bench area
"""

import numpy as np
from enum import Enum


class PresetType(Enum):
    BALL_CLOSE = "ball_close"
    BALL_MEDIUM = "ball_medium"
    TACTICAL_WIDE = "tactical_wide"
    GOAL_WIDE = "goal_wide"
    GOAL_MOUTH_CLOSE = "goal_mouth_close"
    CROWD_REACTION = "crowd_reaction"


class ViewPreset:
    """
    Represents a camera view preset with coverage area calculation.
    
    Attributes:
        preset_type: The type of preset (from PresetType enum)
        zoom_level: The width of the view in field units (smaller = tighter zoom)
        fixed_center: For non-tracking presets, the fixed center point [x, y]
        tracks_ball: Whether this preset follows the ball
        aspect_ratio: Width to height ratio (default 16:9)
    """
    
    def __init__(self, preset_type: PresetType, zoom_level: float, 
                 fixed_center=None, tracks_ball=False, aspect_ratio=16/9):
        self.preset_type = preset_type
        self.zoom_level = zoom_level
        self.fixed_center = np.array(fixed_center) if fixed_center else None
        self.tracks_ball = tracks_ball
        self.aspect_ratio = aspect_ratio
        
    def get_center(self, state: dict) -> np.ndarray:
        """Get the center point of this view based on game state."""
        if self.tracks_ball:
            return np.array(state["ball_pos"])
        return self.fixed_center.copy()
    
    def get_coverage_box(self, state: dict) -> tuple:
        """
        Returns [x_min, y_min, x_max, y_max] coverage area.
        
        Args:
            state: Game state dict with 'ball_pos', 'field_dim', etc.
        
        Returns:
            Tuple of (x_min, y_min, x_max, y_max)
        """
        center = self.get_center(state)
        half_w = self.zoom_level / 2
        half_h = (self.zoom_level / self.aspect_ratio) / 2
        
        # Clamp to field dimensions if available
        field_w, field_h = state.get("field_dim", (100, 60))
        
        x_min = max(0, center[0] - half_w)
        y_min = max(0, center[1] - half_h)
        x_max = min(field_w, center[0] + half_w)
        y_max = min(field_h, center[1] + half_h)
        
        return (x_min, y_min, x_max, y_max)
    
    def get_area(self, state: dict) -> float:
        """Calculate the area covered by this view."""
        box = self.get_coverage_box(state)
        return (box[2] - box[0]) * (box[3] - box[1])


# Define the 6 standard presets for a 100x60 field
PRESET_CONFIGS = {
    PresetType.BALL_CLOSE: {
        "zoom_level": 12,
        "fixed_center": None,
        "tracks_ball": True,
        "description": "Tight zoom following the ball"
    },
    PresetType.BALL_MEDIUM: {
        "zoom_level": 25,
        "fixed_center": None,
        "tracks_ball": True,
        "description": "Medium zoom following the ball"
    },
    PresetType.TACTICAL_WIDE: {
        "zoom_level": 60,
        "fixed_center": [50, 30],  # Center of field
        "tracks_ball": False,
        "description": "Wide tactical view of midfield"
    },
    PresetType.GOAL_WIDE: {
        "zoom_level": 35,
        "fixed_center": [90, 30],  # Right goal area (configurable)
        "tracks_ball": False,
        "description": "Wide view of goal area"
    },
    PresetType.GOAL_MOUTH_CLOSE: {
        "zoom_level": 15,
        "fixed_center": [97, 30],  # Right goal mouth
        "tracks_ball": False,
        "description": "Close-up on goal mouth"
    },
    PresetType.CROWD_REACTION: {
        "zoom_level": 20,
        "fixed_center": [50, -5],  # Below field (crowd area)
        "tracks_ball": False,
        "description": "View of crowd/bench area"
    }
}


def create_preset(preset_type: PresetType, goal_side: str = "right") -> ViewPreset:
    """
    Factory function to create a preset with appropriate settings.
    
    Args:
        preset_type: The type of preset to create
        goal_side: "left" or "right" - which goal to focus on for goal-related presets
    
    Returns:
        ViewPreset instance
    """
    config = PRESET_CONFIGS[preset_type].copy()
    
    # Adjust goal-related presets based on which goal we're watching
    if goal_side == "left" and preset_type in [PresetType.GOAL_WIDE, PresetType.GOAL_MOUTH_CLOSE]:
        if preset_type == PresetType.GOAL_WIDE:
            config["fixed_center"] = [10, 30]
        elif preset_type == PresetType.GOAL_MOUTH_CLOSE:
            config["fixed_center"] = [3, 30]
    
    return ViewPreset(
        preset_type=preset_type,
        zoom_level=config["zoom_level"],
        fixed_center=config["fixed_center"],
        tracks_ball=config["tracks_ball"]
    )


def create_all_presets(goal_side: str = "right") -> dict:
    """
    Create all 6 presets as a dictionary.
    
    Args:
        goal_side: "left" or "right" - which goal to focus on
    
    Returns:
        Dict mapping PresetType to ViewPreset
    """
    return {pt: create_preset(pt, goal_side) for pt in PresetType}


# Strategy names for game matrix (ordered list for indexing)
STRATEGY_NAMES = [
    PresetType.BALL_CLOSE,
    PresetType.BALL_MEDIUM,
    PresetType.TACTICAL_WIDE,
    PresetType.GOAL_WIDE,
    PresetType.GOAL_MOUTH_CLOSE,
    PresetType.CROWD_REACTION
]

STRATEGY_INDEX = {name: idx for idx, name in enumerate(STRATEGY_NAMES)}
NUM_STRATEGIES = len(STRATEGY_NAMES)
