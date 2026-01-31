"""
Experiment Runner for Game-Theoretic Camera Coordination

Compares game-theoretic methods (Best Response, Nash, Fictitious Play) 
against baselines (All Follow Ball, Fixed Roles, Greedy Independent).

Produces:
- Metrics: Coverage score, Redundancy (IoU), Switching rate
- Summary table
- Combined comparison plot for report
"""

import numpy as np
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend for headless environments
import matplotlib.pyplot as plt
from typing import Dict, List, Tuple, Optional
import os

# Add src to path
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from src.simulation.field import Field
from src.game_theory.camera_agent import CameraCoordinator
from src.game_theory.presets import PresetType, STRATEGY_NAMES, create_all_presets
from src.game_theory.payoff_calculator import calculate_iou, calculate_base_interest


def compute_interest_captured(preset_type: PresetType, presets: dict, state: dict) -> float:
    """
    Compute the interest captured by a preset (for greedy baseline).
    Uses the actual interest calculation, not just geometric area.
    """
    preset = presets[preset_type]
    return calculate_base_interest(preset, state)


def run_experiment(
    steps: int = 200,
    mode: Optional[str] = "best_response",
    switching_penalty: float = 0.0,
    baseline: Optional[str] = None,
    verbose: bool = False
) -> Dict:
    """
    Run a single experiment with the specified configuration.
    
    Args:
        steps: Number of simulation steps
        mode: Camera agent mode ("best_response", "nash", "fictitious") or None for baseline
        switching_penalty: Penalty applied when camera switches strategy
        baseline: Baseline type ("all_follow_ball", "fixed_roles", "greedy") or None
        verbose: Print debug info
    
    Returns:
        Dict with experiment results
    """
    field = Field()
    coordinator = CameraCoordinator()
    
    if mode is not None and baseline is None:
        coordinator.set_mode(mode)
    
    # History tracking
    state_history = []
    strategy_history = []
    payoff_history = []
    iou_history = []
    adjusted_payoff_history = []  # Payoffs with switching penalty applied
    
    switch_count = [0, 0]
    prev_strategies = [None, None]
    
    # Create presets for baseline lookups
    presets_cam1 = create_all_presets(goal_side="right")
    presets_cam2 = create_all_presets(goal_side="left")
    
    for t in range(steps):
        state = field.step()
        
        # === Apply Baseline Overrides ===
        if baseline == "all_follow_ball":
            # Both cameras follow the ball with close-up
            coordinator.cameras[0].current_strategy = PresetType.BALL_CLOSE
            coordinator.cameras[1].current_strategy = PresetType.BALL_CLOSE
            
        elif baseline == "fixed_roles":
            # Camera 1: Tactical wide, Camera 2: Goal wide (static assignment)
            coordinator.cameras[0].current_strategy = PresetType.TACTICAL_WIDE
            coordinator.cameras[1].current_strategy = PresetType.GOAL_WIDE
            
        elif baseline == "greedy":
            # Each camera picks max-interest ignoring redundancy
            # Uses actual interest calculation (not just geometric area)
            for idx, (cam, presets) in enumerate([
                (coordinator.cameras[0], presets_cam1),
                (coordinator.cameras[1], presets_cam2)
            ]):
                interests = [
                    compute_interest_captured(s, presets, state) 
                    for s in STRATEGY_NAMES
                ]
                best_idx = np.argmax(interests)
                cam.current_strategy = STRATEGY_NAMES[best_idx]
        
        # === Step the coordinator (for game-theoretic methods) ===
        if baseline is None:
            strategies = coordinator.step(state)
        else:
            # For baselines, still call step to update history tracking
            # but strategies are already set above
            coordinator.game_matrix.compute(state)
            strategies = (
                coordinator.cameras[0].current_strategy,
                coordinator.cameras[1].current_strategy
            )
        
        # === Track switching ===
        for i in range(2):
            if prev_strategies[i] is not None and strategies[i] != prev_strategies[i]:
                switch_count[i] += 1
        prev_strategies = list(strategies)
        
        # === Compute metrics ===
        # Get payoffs from game matrix
        payoffs = coordinator.game_matrix.get_payoff(strategies[0], strategies[1])
        
        # Apply switching penalty to payoffs
        adjusted_payoffs = list(payoffs)
        for i in range(2):
            if t > 0 and strategy_history and strategy_history[-1][i] != strategies[i]:
                adjusted_payoffs[i] -= switching_penalty
        
        # Compute IoU (redundancy) between camera FOVs
        box1 = coordinator.cameras[0].get_coverage_box(state)
        box2 = coordinator.cameras[1].get_coverage_box(state)
        iou = calculate_iou(box1, box2)
        
        # Store history
        state_history.append(state)
        strategy_history.append(strategies)
        payoff_history.append(payoffs)
        adjusted_payoff_history.append(tuple(adjusted_payoffs))
        iou_history.append(iou)
        
        if verbose and t % 50 == 0:
            print(f"Step {t}: {strategies[0].value}, {strategies[1].value} | "
                  f"Payoffs: {payoffs} | IoU: {iou:.3f}")
    
    # === Compute summary metrics ===
    total_coverage = sum(p[0] + p[1] for p in payoff_history)
    avg_coverage = np.mean([p[0] + p[1] for p in payoff_history])
    avg_adjusted_coverage = np.mean([p[0] + p[1] for p in adjusted_payoff_history])
    avg_iou = np.mean(iou_history)
    total_switches = sum(switch_count)
    switch_rate = total_switches / (2 * steps)
    
    # Diversity score (1 - avg_iou)
    diversity = 1.0 - avg_iou
    
    return {
        "strategy_history": strategy_history,
        "payoff_history": payoff_history,
        "adjusted_payoff_history": adjusted_payoff_history,
        "iou_history": iou_history,
        "switch_count": switch_count,
        "metrics": {
            "total_coverage": total_coverage,
            "avg_coverage": avg_coverage,
            "avg_adjusted_coverage": avg_adjusted_coverage,
            "avg_redundancy": avg_iou,
            "diversity": diversity,
            "total_switches": total_switches,
            "switch_rate": switch_rate
        }
    }


def run_all_experiments(steps: int = 200, switching_penalty: float = 1.0) -> Dict[str, Dict]:
    """
    Run all experiment configurations and return results.
    
    Args:
        steps: Number of simulation steps per experiment
        switching_penalty: Penalty for switching strategies
    
    Returns:
        Dict mapping config name to results
    """
    configs = [
        # Game-theoretic methods
        {"name": "Best Response", "mode": "best_response", "baseline": None, "penalty": 0.0},
        {"name": "Best Response + Penalty", "mode": "best_response", "baseline": None, "penalty": switching_penalty},
        {"name": "Nash Equilibrium", "mode": "nash", "baseline": None, "penalty": 0.0},
        {"name": "Fictitious Play", "mode": "fictitious", "baseline": None, "penalty": 0.0},
        
        # Baselines
        {"name": "All Follow Ball", "mode": None, "baseline": "all_follow_ball", "penalty": 0.0},
        {"name": "Fixed Roles", "mode": None, "baseline": "fixed_roles", "penalty": 0.0},
        {"name": "Greedy Independent", "mode": None, "baseline": "greedy", "penalty": 0.0},
    ]
    
    results = {}
    print("Running experiments...")
    print("-" * 60)
    
    for cfg in configs:
        print(f"  Running: {cfg['name']}...")
        results[cfg['name']] = run_experiment(
            steps=steps,
            mode=cfg['mode'],
            switching_penalty=cfg['penalty'],
            baseline=cfg['baseline']
        )
    
    print("-" * 60)
    print("All experiments complete.\n")
    
    return results


def print_summary_table(results: Dict[str, Dict]):
    """
    Print a formatted summary table of all experiment results.
    """
    print("=" * 90)
    print("EXPERIMENT RESULTS SUMMARY")
    print("=" * 90)
    print(f"{'Method':<25} {'Avg Coverage':>12} {'Avg Redundancy':>15} {'Diversity':>10} {'Switch Rate':>12}")
    print("-" * 90)
    
    for name, res in results.items():
        m = res['metrics']
        print(f"{name:<25} {m['avg_coverage']:>12.2f} {m['avg_redundancy']:>15.3f} "
              f"{m['diversity']:>10.3f} {m['switch_rate']:>12.3f}")
    
    print("=" * 90)
    print("\nMetric definitions:")
    print("  - Avg Coverage: Average sum of both cameras' payoffs per step (higher = better)")
    print("  - Avg Redundancy: Average IoU between camera FOVs (lower = better)")
    print("  - Diversity: 1 - Avg Redundancy (higher = better)")
    print("  - Switch Rate: Fraction of steps where a camera changed strategy (lower = smoother)")
    print()


def plot_comparison(results: Dict[str, Dict], save_path: Optional[str] = None):
    """
    Create a combined comparison plot for the report.
    
    Shows coverage over time for all methods on the same axes.
    """
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    
    # Define colors for different method types
    gt_colors = ['#1f77b4', '#2ca02c', '#9467bd', '#17becf']  # Game-theoretic methods
    bl_colors = ['#d62728', '#ff7f0e', '#8c564b']  # Baselines
    
    gt_methods = ["Best Response", "Best Response + Penalty", "Nash Equilibrium", "Fictitious Play"]
    bl_methods = ["All Follow Ball", "Fixed Roles", "Greedy Independent"]
    
    # === Plot 1: Coverage Over Time ===
    ax1 = axes[0, 0]
    for i, name in enumerate(gt_methods):
        if name in results:
            coverage = [p[0] + p[1] for p in results[name]['payoff_history']]
            # Apply smoothing for readability
            smoothed = np.convolve(coverage, np.ones(10)/10, mode='valid')
            ax1.plot(smoothed, color=gt_colors[i], label=name, linewidth=1.5)
    
    for i, name in enumerate(bl_methods):
        if name in results:
            coverage = [p[0] + p[1] for p in results[name]['payoff_history']]
            smoothed = np.convolve(coverage, np.ones(10)/10, mode='valid')
            ax1.plot(smoothed, color=bl_colors[i], label=name, linewidth=1.5, linestyle='--')
    
    ax1.set_xlabel('Time Step')
    ax1.set_ylabel('Coverage Score')
    ax1.set_title('Coverage Over Time (smoothed)')
    ax1.legend(loc='upper right', fontsize=8)
    ax1.grid(True, alpha=0.3)
    
    # === Plot 2: Redundancy (IoU) Over Time ===
    ax2 = axes[0, 1]
    for i, name in enumerate(gt_methods):
        if name in results:
            iou = results[name]['iou_history']
            smoothed = np.convolve(iou, np.ones(10)/10, mode='valid')
            ax2.plot(smoothed, color=gt_colors[i], label=name, linewidth=1.5)
    
    for i, name in enumerate(bl_methods):
        if name in results:
            iou = results[name]['iou_history']
            smoothed = np.convolve(iou, np.ones(10)/10, mode='valid')
            ax2.plot(smoothed, color=bl_colors[i], label=name, linewidth=1.5, linestyle='--')
    
    ax2.set_xlabel('Time Step')
    ax2.set_ylabel('Redundancy (IoU)')
    ax2.set_title('Redundancy Over Time (smoothed)')
    ax2.legend(loc='upper right', fontsize=8)
    ax2.grid(True, alpha=0.3)
    
    # === Plot 3: Bar Chart - Average Metrics ===
    ax3 = axes[1, 0]
    all_methods = gt_methods + bl_methods
    all_colors = gt_colors + bl_colors
    
    # Filter to methods that exist in results
    methods = [m for m in all_methods if m in results]
    colors = [all_colors[all_methods.index(m)] for m in methods]
    
    avg_coverages = [results[m]['metrics']['avg_coverage'] for m in methods]
    x = np.arange(len(methods))
    bars = ax3.bar(x, avg_coverages, color=colors, edgecolor='black', linewidth=0.5)
    ax3.set_xticks(x)
    ax3.set_xticklabels(methods, rotation=45, ha='right', fontsize=8)
    ax3.set_ylabel('Average Coverage')
    ax3.set_title('Average Coverage Comparison')
    ax3.grid(True, alpha=0.3, axis='y')
    
    # === Plot 4: Bar Chart - Diversity and Switch Rate ===
    ax4 = axes[1, 1]
    diversities = [results[m]['metrics']['diversity'] for m in methods]
    switch_rates = [results[m]['metrics']['switch_rate'] for m in methods]
    
    width = 0.35
    x = np.arange(len(methods))
    ax4.bar(x - width/2, diversities, width, label='Diversity', color='steelblue', edgecolor='black')
    ax4.bar(x + width/2, switch_rates, width, label='Switch Rate', color='coral', edgecolor='black')
    ax4.set_xticks(x)
    ax4.set_xticklabels(methods, rotation=45, ha='right', fontsize=8)
    ax4.set_ylabel('Score')
    ax4.set_title('Diversity vs Switch Rate')
    ax4.legend()
    ax4.grid(True, alpha=0.3, axis='y')
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"Plot saved to: {save_path}")
    
    # Only show if running interactively
    try:
        import sys
        if sys.stdout.isatty():
            plt.show()
        else:
            plt.close()
    except:
        plt.close()


def main():
    """
    Main entry point for running experiments.
    """
    print("\n" + "=" * 60)
    print("GAME-THEORETIC CAMERA COORDINATION EXPERIMENTS")
    print("=" * 60 + "\n")
    
    # Run all experiments
    results = run_all_experiments(steps=200, switching_penalty=2.0)
    
    # Print summary table
    print_summary_table(results)
    
    # Generate comparison plot
    # Save to project root for easy access
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.join(script_dir, '..', '..')
    plot_path = os.path.join(project_root, 'images', 'experiment_comparison.png')
    
    plot_comparison(results, save_path=plot_path)
    
    return results


if __name__ == "__main__":
    main()
