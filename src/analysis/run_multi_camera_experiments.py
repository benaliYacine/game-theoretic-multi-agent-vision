"""
Multi-Camera Experiment Runner

Runs experiments with 4 cameras to demonstrate n-player game theory.
Compares game-theoretic methods with baselines and computes Price of Anarchy.
"""

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from typing import Dict, List, Optional
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from src.simulation.field import Field, GamePhase
from src.game_theory.multi_camera_coordinator import MultiCameraCoordinator
from src.game_theory.presets import PresetType, STRATEGY_NAMES
from src.game_theory.payoff_calculator import calculate_iou


def run_multi_camera_experiment(
    num_cameras: int = 4,
    steps: int = 200,
    mode: str = "best_response",
    baseline: Optional[str] = None,
    enable_events: bool = True,
    verbose: bool = False
) -> Dict:
    """
    Run experiment with n cameras.
    
    Args:
        num_cameras: Number of cameras (3-6)
        steps: Simulation steps
        mode: "best_response", "nash", or "fictitious"
        baseline: "all_follow_ball", "fixed_roles", "greedy", or None
        enable_events: Use dynamic game events
        verbose: Print debug info
    """
    field = Field(enable_events=enable_events)
    coordinator = MultiCameraCoordinator(num_cameras=num_cameras)
    
    if baseline is None:
        coordinator.set_mode(mode)
    
    # History tracking
    strategy_history = []
    payoff_history = []
    iou_history = []
    welfare_history = []
    phase_history = []
    switch_counts = [0] * num_cameras
    prev_strategies = [None] * num_cameras
    
    for t in range(steps):
        state = field.step()
        
        # Apply baselines
        if baseline == "all_follow_ball":
            for cam in coordinator.cameras:
                cam.current_strategy = PresetType.BALL_CLOSE
        elif baseline == "fixed_roles":
            # Assign fixed roles based on camera position
            role_assignments = [
                PresetType.BALL_MEDIUM,      # Camera 1: Ball tracker
                PresetType.TACTICAL_WIDE,    # Camera 2: Tactical
                PresetType.GOAL_WIDE,        # Camera 3: Goal coverage
                PresetType.BALL_CLOSE,       # Camera 4: Close-up
                PresetType.GOAL_MOUTH_CLOSE, # Camera 5: Goal mouth
                PresetType.CROWD_REACTION,   # Camera 6: Crowd
            ]
            for i, cam in enumerate(coordinator.cameras):
                cam.current_strategy = role_assignments[i % len(role_assignments)]
        elif baseline == "greedy":
            # Each camera picks max interest ignoring others
            for cam in coordinator.cameras:
                from src.game_theory.payoff_calculator import calculate_base_interest
                best_interest = -1
                best_strat = PresetType.TACTICAL_WIDE
                for strat in STRATEGY_NAMES:
                    preset = cam.presets[strat]
                    interest = calculate_base_interest(preset, state)
                    if interest > best_interest:
                        best_interest = interest
                        best_strat = strat
                cam.current_strategy = best_strat
        
        # Step coordinator (for game-theoretic methods)
        if baseline is None:
            strategies = coordinator.step(state)
        else:
            strategies = [cam.current_strategy for cam in coordinator.cameras]
            # Manually compute payoffs for baselines
            payoffs = coordinator.game.get_all_payoffs(strategies, state)
            coordinator.payoff_history.append(payoffs)
            coordinator.strategy_history.append(strategies)
        
        # Track switches
        for i in range(num_cameras):
            if prev_strategies[i] is not None and strategies[i] != prev_strategies[i]:
                switch_counts[i] += 1
        prev_strategies = list(strategies)
        
        # Compute metrics
        payoffs = coordinator.game.get_all_payoffs(strategies, state)
        welfare = sum(payoffs)
        
        # Compute average pairwise IoU
        ious = []
        for i in range(num_cameras):
            for j in range(i+1, num_cameras):
                box_i = coordinator.cameras[i].get_coverage_box(state)
                box_j = coordinator.cameras[j].get_coverage_box(state)
                ious.append(calculate_iou(box_i, box_j))
        avg_iou = np.mean(ious) if ious else 0.0
        
        strategy_history.append([s.value for s in strategies])
        payoff_history.append(payoffs)
        welfare_history.append(welfare)
        iou_history.append(avg_iou)
        phase_history.append(state["game_phase"])
        
        if verbose and t % 50 == 0:
            print(f"Step {t}: Phase={state['game_phase']}, Welfare={welfare:.1f}, IoU={avg_iou:.3f}")
    
    # Compute final metrics
    avg_welfare = np.mean(welfare_history)
    avg_iou = np.mean(iou_history)
    total_switches = sum(switch_counts)
    switch_rate = total_switches / (num_cameras * steps)
    
    # Compute Price of Anarchy for final state
    final_state = field.get_state()
    poa_analysis = coordinator.game.compute_price_of_anarchy(final_state)
    
    return {
        "strategy_history": strategy_history,
        "payoff_history": payoff_history,
        "welfare_history": welfare_history,
        "iou_history": iou_history,
        "phase_history": phase_history,
        "switch_counts": switch_counts,
        "metrics": {
            "avg_welfare": avg_welfare,
            "avg_redundancy": avg_iou,
            "diversity": 1.0 - avg_iou,
            "switch_rate": switch_rate,
            "price_of_anarchy": poa_analysis.get("price_of_anarchy"),
            "num_nash_equilibria": poa_analysis.get("num_nash_equilibria", 0),
        },
        "poa_analysis": poa_analysis
    }


def run_all_experiments(
    num_cameras: int = 4,
    steps: int = 200
) -> Dict[str, Dict]:
    """Run all experiment configurations."""
    configs = [
        {"name": "Best Response", "mode": "best_response", "baseline": None},
        {"name": "Nash Equilibrium", "mode": "nash", "baseline": None},
        {"name": "Fictitious Play", "mode": "fictitious", "baseline": None},
        {"name": "All Follow Ball", "mode": None, "baseline": "all_follow_ball"},
        {"name": "Fixed Roles", "mode": None, "baseline": "fixed_roles"},
        {"name": "Greedy Independent", "mode": None, "baseline": "greedy"},
    ]
    
    results = {}
    print(f"\nRunning {num_cameras}-camera experiments ({steps} steps)...")
    print("-" * 60)
    
    for cfg in configs:
        print(f"  Running: {cfg['name']}...")
        results[cfg['name']] = run_multi_camera_experiment(
            num_cameras=num_cameras,
            steps=steps,
            mode=cfg['mode'] or "best_response",
            baseline=cfg['baseline'],
            enable_events=True
        )
    
    print("-" * 60)
    return results


def print_summary_table(results: Dict[str, Dict], num_cameras: int):
    """Print formatted summary table."""
    print("\n" + "=" * 100)
    print(f"MULTI-CAMERA EXPERIMENT RESULTS ({num_cameras} CAMERAS)")
    print("=" * 100)
    print(f"{'Method':<22} {'Avg Welfare':>12} {'Redundancy':>12} {'Diversity':>10} "
          f"{'Switch Rate':>12} {'PoA':>8} {'#Nash':>6}")
    print("-" * 100)
    
    for name, res in results.items():
        m = res['metrics']
        poa = m.get('price_of_anarchy')
        poa_str = f"{poa:.2f}" if poa and poa != np.inf else "N/A"
        nash_count = m.get('num_nash_equilibria', 0)
        
        print(f"{name:<22} {m['avg_welfare']:>12.2f} {m['avg_redundancy']:>12.3f} "
              f"{m['diversity']:>10.3f} {m['switch_rate']:>12.3f} {poa_str:>8} {nash_count:>6}")
    
    print("=" * 100)
    print("\nMetric definitions:")
    print("  - Avg Welfare: Average sum of all cameras' payoffs per step")
    print("  - Redundancy: Average pairwise IoU between camera FOVs")
    print("  - Diversity: 1 - Redundancy")
    print("  - Switch Rate: Fraction of camera-steps with strategy changes")
    print("  - PoA: Price of Anarchy (Social Optimum / Worst Nash)")
    print("  - #Nash: Number of pure Nash equilibria found")


def plot_multi_camera_comparison(results: Dict[str, Dict], num_cameras: int, save_path: Optional[str] = None):
    """Create comparison plot for multi-camera experiments."""
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle(f'{num_cameras}-Camera Game-Theoretic Coordination', fontsize=14, fontweight='bold')
    
    gt_methods = ["Best Response", "Nash Equilibrium", "Fictitious Play"]
    baselines = ["All Follow Ball", "Fixed Roles", "Greedy Independent"]
    
    gt_colors = ['#1f77b4', '#2ca02c', '#9467bd']
    bl_colors = ['#d62728', '#ff7f0e', '#8c564b']
    
    # Plot 1: Welfare over time
    ax1 = axes[0, 0]
    for i, name in enumerate(gt_methods):
        if name in results:
            welfare = results[name]['welfare_history']
            smoothed = np.convolve(welfare, np.ones(10)/10, mode='valid')
            ax1.plot(smoothed, color=gt_colors[i], label=name, linewidth=1.5)
    for i, name in enumerate(baselines):
        if name in results:
            welfare = results[name]['welfare_history']
            smoothed = np.convolve(welfare, np.ones(10)/10, mode='valid')
            ax1.plot(smoothed, color=bl_colors[i], label=name, linewidth=1.5, linestyle='--')
    ax1.set_xlabel('Time Step')
    ax1.set_ylabel('Total Welfare')
    ax1.set_title('Social Welfare Over Time')
    ax1.legend(fontsize=8)
    ax1.grid(True, alpha=0.3)
    
    # Plot 2: Redundancy over time
    ax2 = axes[0, 1]
    for i, name in enumerate(gt_methods):
        if name in results:
            iou = results[name]['iou_history']
            smoothed = np.convolve(iou, np.ones(10)/10, mode='valid')
            ax2.plot(smoothed, color=gt_colors[i], label=name, linewidth=1.5)
    for i, name in enumerate(baselines):
        if name in results:
            iou = results[name]['iou_history']
            smoothed = np.convolve(iou, np.ones(10)/10, mode='valid')
            ax2.plot(smoothed, color=bl_colors[i], label=name, linewidth=1.5, linestyle='--')
    ax2.set_xlabel('Time Step')
    ax2.set_ylabel('Avg Pairwise IoU')
    ax2.set_title('Redundancy Over Time')
    ax2.legend(fontsize=8)
    ax2.grid(True, alpha=0.3)
    
    # Plot 3: Bar chart of average metrics
    ax3 = axes[1, 0]
    all_methods = gt_methods + baselines
    methods = [m for m in all_methods if m in results]
    colors = [gt_colors[gt_methods.index(m)] if m in gt_methods else bl_colors[baselines.index(m)] for m in methods]
    
    welfares = [results[m]['metrics']['avg_welfare'] for m in methods]
    x = np.arange(len(methods))
    ax3.bar(x, welfares, color=colors, edgecolor='black', linewidth=0.5)
    ax3.set_xticks(x)
    ax3.set_xticklabels(methods, rotation=45, ha='right', fontsize=8)
    ax3.set_ylabel('Average Welfare')
    ax3.set_title('Average Welfare Comparison')
    ax3.grid(True, alpha=0.3, axis='y')
    
    # Plot 4: Game phase distribution (for one method)
    ax4 = axes[1, 1]
    if "Nash Equilibrium" in results:
        phases = results["Nash Equilibrium"]["phase_history"]
        phase_counts = {}
        for p in phases:
            phase_counts[p] = phase_counts.get(p, 0) + 1
        
        labels = list(phase_counts.keys())
        sizes = list(phase_counts.values())
        ax4.pie(sizes, labels=[l.replace('_', ' ').title() for l in labels], autopct='%1.1f%%')
        ax4.set_title('Game Phase Distribution')
    else:
        # Price of Anarchy comparison
        poas = []
        labels = []
        for m in methods:
            poa = results[m]['metrics'].get('price_of_anarchy')
            if poa and poa != np.inf:
                poas.append(poa)
                labels.append(m)
        if poas:
            ax4.bar(range(len(poas)), poas, color='steelblue')
            ax4.set_xticks(range(len(poas)))
            ax4.set_xticklabels(labels, rotation=45, ha='right', fontsize=8)
            ax4.set_ylabel('Price of Anarchy')
            ax4.set_title('Price of Anarchy by Method')
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"Plot saved to: {save_path}")
    
    plt.close()


def main():
    """Main entry point."""
    print("\n" + "=" * 60)
    print("MULTI-CAMERA GAME-THEORETIC COORDINATION EXPERIMENTS")
    print("=" * 60)
    
    # Run with 4 cameras
    results_4 = run_all_experiments(num_cameras=4, steps=200)
    print_summary_table(results_4, num_cameras=4)
    
    # Save plot
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.join(script_dir, '..', '..')
    plot_path = os.path.join(project_root, 'multi_camera_comparison.png')
    plot_multi_camera_comparison(results_4, num_cameras=4, save_path=plot_path)
    
    # Also run with 3 cameras for comparison
    print("\n\nRunning 3-camera comparison...")
    results_3 = run_all_experiments(num_cameras=3, steps=200)
    print_summary_table(results_3, num_cameras=3)
    
    return {"4_cameras": results_4, "3_cameras": results_3}


if __name__ == "__main__":
    main()
