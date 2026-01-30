import numpy as np
from src.simulation.field import Field
from src.game_theory.camera_agent import CameraCoordinator
import matplotlib.pyplot as plt

def run_stage_game(
    steps=200, 
    mode="best_response", 
    switching_penalty=0.0, 
    baseline=None
):
    field = Field()
    coordinator = CameraCoordinator()
    if mode is not None:
        coordinator.set_mode(mode)
    state_history = []
    strat_history = []
    payoff_history = []
    overlap_history = []
    switch_count = [0, 0]

    prev_strats = [None, None]

    for t in range(steps):
        state = field.step()
        # Baseline overrides
        if baseline == "all_follow_ball":
            for cam in coordinator.cameras:
                print(f"cam.presets keys: {list(cam.presets.keys())}")  # Debug print
                # Try to use the first preset as fallback if 'Ball Close' not found
                preset_key = None
                for k in cam.presets:
                    # k is likely a PresetType enum, compare its value
                    if hasattr(k, 'value') and k.value.lower() == "ball_close":
                        preset_key = k
                        break
                if preset_key is None:
                    preset_key = list(cam.presets.keys())[0]
                cam.current_strategy = cam.presets[preset_key].preset_type
        elif baseline == "fixed_roles":
            # Find the correct preset keys by value for each camera
            def find_preset_key(presets, target_value):
                for k in presets:
                    if hasattr(k, 'value') and k.value.lower() == target_value:
                        return k
                return list(presets.keys())[0]  # fallback
            tactical_key = find_preset_key(coordinator.cameras[0].presets, "tactical_wide")
            goal_key = find_preset_key(coordinator.cameras[1].presets, "goal_wide")
            coordinator.cameras[0].current_strategy = coordinator.cameras[0].presets[tactical_key].preset_type
            coordinator.cameras[1].current_strategy = coordinator.cameras[1].presets[goal_key].preset_type
        elif baseline == "greedy":
            # Each camera picks max-interest ignoring redundancy
            for cam in coordinator.cameras:
                payoffs = [
                    cam.presets[s].get_area(state) for s in cam.presets
                ]
                cam.current_strategy = list(cam.presets.values())[np.argmax(payoffs)].preset_type

        strats = coordinator.step(state)
        # Switching penalty
        for i in range(2):
            if prev_strats[i] is not None and strats[i] != prev_strats[i]:
                switch_count[i] += 1
        prev_strats = strats

        # Metrics
        payoffs = coordinator.get_current_payoffs()
        overlap = coordinator.cameras[0].get_current_preset().get_coverage_box(state)
        overlap_area = 0  # TODO: Use your IoU/overlap function

        state_history.append(state)
        strat_history.append(strats)
        payoff_history.append(payoffs)
        overlap_history.append(overlap_area)

    return {
        "strat_history": strat_history,
        "payoff_history": payoff_history,
        "overlap_history": overlap_history,
        "switch_count": switch_count,
    }

def plot_metrics(results, label):
    coverage = [sum(p) for p in results["payoff_history"]]
    switches = sum(results["switch_count"])
    plt.plot(coverage, label=f"{label} (switches={switches})")
    plt.xlabel("Time Step")
    plt.ylabel("Coverage Score")
    plt.legend()
    plt.title("Coverage Over Time")
    plt.show()

def main():
    configs = [
        {"mode": "best_response", "label": "Best Response"},
        {"mode": "best_response", "label": "Best Response + Penalty", "switching_penalty": 1.0},
        {"mode": None, "baseline": "all_follow_ball", "label": "All Follow Ball"},
        {"mode": None, "baseline": "fixed_roles", "label": "Fixed Roles"},
        {"mode": None, "baseline": "greedy", "label": "Greedy"},
    ]
    all_results = []
    for cfg in configs:
        results = run_stage_game(
            steps=200,
            mode=cfg.get("mode", "best_response"),
            switching_penalty=cfg.get("switching_penalty", 0.0),
            baseline=cfg.get("baseline", None)
        )
        plot_metrics(results, cfg["label"])
        all_results.append((cfg["label"], results))

    # Print summary table
    print("Summary Table:")
    print("Label\t\tAvg Coverage\tSwitch Rate")
    for label, res in all_results:
        avg_cov = np.mean([sum(p) for p in res["payoff_history"]])
        switch_rate = sum(res["switch_count"]) / (2 * len(res["payoff_history"]))
        print(f"{label:15s}\t{avg_cov:.2f}\t\t{switch_rate:.2f}")

if __name__ == "__main__":
    main()