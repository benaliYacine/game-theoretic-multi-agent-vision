import matplotlib.pyplot as plt
import numpy as np
from src.simulation.field import Field

def run_simulation(steps=200):
    # 1. Initialize the field
    field = Field(width=100, height=60)
    
    # 2. Set up the Matplotlib figure
    plt.ion() # Interactive mode on
    fig, ax = plt.subplots(figsize=(10, 6))
    
    for i in range(steps):
        # Update simulation and get new state
        state = field.step()
        
        # Clear previous frame
        ax.clear()
        
        # --- Visualization Logic ---
        
        # Draw the Interest Map (Heatmap)
        # origin='lower' ensures (0,0) is bottom-left
        im = ax.imshow(state["interest_map"], 
                       extent=[0, field.width, 0, field.height], 
                       origin='lower', 
                       cmap='hot', 
                       alpha=0.6, 
                       interpolation='gaussian')
        
        # Draw the Ball
        bx, by = state["ball_pos"]
        ax.scatter(bx, by, color='white', edgecolors='black', s=100, label='Ball', zorder=5)
        
        # Draw Players
        player_pos = np.array(state["player_positions"])
        ax.scatter(player_pos[:, 0], player_pos[:, 1], color='blue', s=80, marker='s', label='Team A')
        
        # Aesthetics
        ax.set_xlim(0, field.width)
        ax.set_ylim(0, field.height)
        ax.set_title(f"Sports Analytics Simulation - Step {i}")
        ax.set_xlabel("Meters")
        ax.set_ylabel("Meters")
        
        # Add a legend only once
        if i == 0:
            ax.legend(loc='upper right')
        
        plt.draw()
        plt.pause(0.05) # Control simulation speed

    plt.ioff()
    plt.show()

if __name__ == "__main__":
    # Ensure the src folder is in your python path or run from root
    run_simulation()