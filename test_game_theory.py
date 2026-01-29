import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.animation import FuncAnimation, PillowWriter

# ==========================================
# 1. MOCK GAME THEORY ENGINE
# ==========================================
class Director:
    def get_optimal_configuration(self, state):
        phase = state['phase']
        # Game Theory Logic (Simplified)
        if phase == "build_up":
            return {'c1': 'ball_medium', 'c2': 'tactical_wide', 'welfare': 33.9}
        elif phase == "attack_right":
            return {'c1': 'ball_far', 'c2': 'tactical_wide', 'welfare': 35.0}
        elif phase == "goal_scramble":
            return {'c1': 'goal_mouth_close', 'c2': 'ball_close', 'welfare': 45.0}
        else:
            return {'c1': 'goal_wide', 'c2': 'player_focus', 'welfare': 32.5}

def get_camera_box(preset_name, ball_pos):
    bx, by = ball_pos
    if preset_name == 'tactical_wide': return (20, 5, 60, 50)
    elif preset_name == 'ball_medium': return (bx - 15, by - 12, 30, 24)
    elif preset_name == 'ball_close': return (bx - 8, by - 8, 16, 16)
    elif preset_name == 'ball_far': return (bx - 20, by - 15, 40, 30)
    elif preset_name == 'goal_mouth_close': return (88, 22, 12, 16)
    elif preset_name == 'goal_wide': return (80, 10, 20, 40)
    else: return (30, 15, 40, 30)

# ==========================================
# 2. ENTITY & LOGIC
# ==========================================
class Entity:
    def __init__(self, x, y):
        self.pos = np.array([float(x), float(y)])
        self.vel = np.zeros(2)

    def update(self, target=None, speed=1.0, noise=0.0):
        if target is not None:
            direction = target - self.pos
            dist = np.linalg.norm(direction)
            if dist > 0.1:
                direction /= dist
                self.vel = direction * speed
        self.vel += np.random.uniform(-noise, noise, 2)
        self.pos += self.vel
        self.pos[0] = np.clip(self.pos[0], 0, 100)
        self.pos[1] = np.clip(self.pos[1], 0, 60)

def create_mock_game_sequence(num_frames=60):
    states = []
    ball = Entity(50, 30)
    # Team A (Blue)
    team_a = [Entity(45, 30), Entity(45, 20), Entity(45, 40)] 
    # Team B (Red)
    team_b = [Entity(60, 30), Entity(60, 25), Entity(60, 35), Entity(98, 30)] 
    
    phases = [("midfield", 20), ("attack_right", 20), ("goal_scramble", 10), ("reset", 10)]
    
    current_frame = 0
    for phase_name, duration in phases:
        for t in range(duration):
            if phase_name == "midfield":
                target = team_a[1].pos if t % 10 < 5 else team_a[2].pos
                ball.update(target, speed=0.8, noise=0.2)
                for p in team_a: p.update(p.pos + np.array([0.3, 0]), speed=0.2)
                for p in team_b: p.update(ball.pos, speed=0.15)
            elif phase_name == "attack_right":
                target = np.array([92, 30])
                ball.update(target, speed=1.5)
                team_a[0].update(target + np.array([-2, 0]), speed=1.2)
                for p in team_b: p.update(np.array([90, 30]), speed=1.0)
            elif phase_name == "goal_scramble":
                target = np.array([100, 32])
                ball.update(target, speed=0.5, noise=1.0)
                team_b[3].update(ball.pos, speed=1.0) # Goalie
            elif phase_name == "reset":
                 ball.update(np.array([50,30]), speed=2.0)

            states.append({
                "ball_pos": ball.pos.tolist(),
                "player_positions": [p.pos.tolist() for p in team_a + team_b],
                "frame": current_frame,
                "phase": phase_name,
                "display_zone": phase_name.upper()
            })
            current_frame += 1
    return states, team_a, team_b

# ==========================================
# 3. STADIUM VISUALIZATION
# ==========================================
def draw_pitch(ax):
    """Draws a realistic looking football pitch"""
    
    # 1. Base Turf (Dark Green)
    # We use a dark concrete color for the area *outside* the pitch
    ax.set_facecolor('#222222') 
    
    # Draw the main grass area
    field_rect = patches.Rectangle((0, 0), 100, 60, linewidth=0, facecolor='#4b8f4b', zorder=0)
    ax.add_patch(field_rect)
    
    # 2. Mowing Stripes (Lighter Green)
    # Draw vertical stripes every 10 meters to simulate mowing pattern
    for i in range(10, 100, 10):
        if (i // 10) % 2 == 1:
            stripe = patches.Rectangle((i, 0), 10, 60, linewidth=0, facecolor='#5da35d', alpha=0.3, zorder=0)
            ax.add_patch(stripe)
            
    # 3. White Lines
    line_props = {'color': 'white', 'alpha': 0.8, 'linewidth': 2, 'zorder': 1}
    
    # Border
    ax.add_patch(patches.Rectangle((0, 0), 100, 60, fill=False, **line_props))
    # Halfway line
    ax.plot([50, 50], [0, 60], **line_props)
    # Center circle
    ax.add_patch(patches.Circle((50, 30), 9.15, fill=False, **line_props))
    ax.add_patch(patches.Circle((50, 30), 0.5, fill=True, color='white', zorder=1))
    
    # Boxes (Left & Right)
    for x_start, direction in [(0, 1), (100, -1)]:
        # Penalty Box
        ax.add_patch(patches.Rectangle((x_start, 13.84), 16.5 * direction, 32.32, fill=False, **line_props))
        # 6-yard Box
        ax.add_patch(patches.Rectangle((x_start, 24.84), 5.5 * direction, 10.32, fill=False, **line_props))
        # Goal
        ax.add_patch(patches.Rectangle((x_start, 26), -2 * direction, 8, fill=True, color='white', alpha=0.2))

def simulate_game_theory_visual():
    print("Running Stadium Simulation...")
    
    director = Director()
    game_sequence, team_a, team_b = create_mock_game_sequence(60)
    
    # Dark Figure Background (Stadium atmosphere)
    fig, ax = plt.subplots(figsize=(12, 7), facecolor='#1a1a1a')
    
    # Draw the realistic pitch
    draw_pitch(ax)
    
    ax.set_xlim(-5, 105)
    ax.set_ylim(-5, 65)
    ax.axis('off')
    
    # === Dynamic Elements ===
    
    # Camera Views (Rectangles)
    cam1_rect = patches.Rectangle((0,0), 0, 0, facecolor='#ff4757', alpha=0.2, edgecolor='#ff4757', lw=2, label='CAM 1')
    cam2_rect = patches.Rectangle((0,0), 0, 0, facecolor='#ffa502', alpha=0.2, edgecolor='#ffa502', lw=2, label='CAM 2')
    ax.add_patch(cam1_rect)
    ax.add_patch(cam2_rect)
    
    # Players (with outlines for contrast)
    team_a_dots, = ax.plot([], [], 'o', color='#3742fa', markeredgecolor='white', markeredgewidth=1.5, markersize=9, zorder=5)
    team_b_dots, = ax.plot([], [], 'o', color='#ff4757', markeredgecolor='white', markeredgewidth=1.5, markersize=9, zorder=5)
    
    # Ball (White with shadow)
    ball_dot, = ax.plot([], [], 'o', color='white', markeredgecolor='black', markersize=7, zorder=10)
    
    # === HUD (Broadcast Style) ===
    # Top Information Bar
    header_rect = patches.Rectangle((20, 62), 60, 6, facecolor='black', alpha=0.8, edgecolor='none', zorder=20)
    ax.add_patch(header_rect)
    hud_text = ax.text(50, 65, "INITIALIZING...", ha='center', va='center', color='white', 
                       fontsize=12, fontweight='bold', fontfamily='monospace', zorder=21)

    # Strategy Indicators (Bottom)
    t_c1 = ax.text(2, -2, "", color='#ff4757', fontsize=11, fontweight='bold', fontfamily='sans-serif')
    t_c2 = ax.text(98, -2, "", color='#ffa502', fontsize=11, fontweight='bold', ha='right', fontfamily='sans-serif')

    def update(frame_idx):
        if frame_idx >= len(game_sequence): return
        state = game_sequence[frame_idx]
        
        # 1. Strategy
        config = director.get_optimal_configuration(state)
        
        # 2. Terminal Log
        print(f"Frame {state['frame']:02d} | Zone: {state['display_zone']:<13} | "
              f"C1: {config['c1']:<15} | C2: {config['c2']:<15}")
        
        # 3. Update Positions
        bx, by = state["ball_pos"]
        ball_dot.set_data([bx], [by])
        
        num_a = len(team_a)
        all_pos = state["player_positions"]
        team_a_dots.set_data([p[0] for p in all_pos[:num_a]], [p[1] for p in all_pos[:num_a]])
        team_b_dots.set_data([p[0] for p in all_pos[num_a:]], [p[1] for p in all_pos[num_a:]])
        
        # 4. Update Cameras
        x1, y1, w1, h1 = get_camera_box(config['c1'], (bx, by))
        cam1_rect.set_bounds(x1, y1, w1, h1)
        
        x2, y2, w2, h2 = get_camera_box(config['c2'], (bx, by))
        cam2_rect.set_bounds(x2, y2, w2, h2)
        
        # 5. Update Text
        hud_text.set_text(f"LIVE | {state['display_zone']} | WELFARE: {config['welfare']:.1f}")
        t_c1.set_text(f"CAM 1: {config['c1'].upper()}")
        t_c2.set_text(f"CAM 2: {config['c2'].upper()}")
        
        return ball_dot, team_a_dots, team_b_dots, cam1_rect, cam2_rect, hud_text, t_c1, t_c2

    ani = FuncAnimation(fig, update, frames=len(game_sequence), interval=100, blit=False)
    
    try:
        ani.save('stadium_viz.gif', writer=PillowWriter(fps=10))
        print("Visualization saved to stadium_viz.gif")
    except Exception as e:
        print(f"Error saving GIF: {e}")
        plt.show()

if __name__ == "__main__":
    simulate_game_theory_visual()