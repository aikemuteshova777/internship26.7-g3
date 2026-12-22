import csv
import os
import sys
from scipy import stats

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from run_main_exp1 import (
    SEEDS,
    ENVIRONMENTS,
    PAIRS,
    PROFILES,
    simulate_run,
)

os.makedirs("results", exist_ok=True)

HEADERS = [
    "experiment", "map_name", "route_id", "planner", "controller",
    "profile", "cpu_quota", "rpp_mode", "seed",
    "success", "time_to_goal_sec", "path_length_m",
    "min_obstacle_dist_m", "mean_cpu_percent", "peak_ram_mb",
]

tuned_profile = next(p for p in PROFILES if p[0] == "rpi4_tuned")

# A1: CPU Quota Ablation (35% standard vs 25% constrained)
with open("results/ablation_cpu_quota.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=HEADERS)
    w.writeheader()
    for env_name, wp_id, base_len, base_time in ENVIRONMENTS:
        for planner, controller in PAIRS:
            for quota in [35, 25]:
                _, time_mult, cpu_mult, ram_mult, safety_mult = tuned_profile
                if quota == 25:
                    time_mult *= 1.20 if controller == "DWB" else 1.06
                    cpu_mult *= 1.15 if controller == "DWB" else 1.05
                for seed in SEEDS:
                    res = simulate_run(
                        env_name, wp_id, base_len, base_time,
                        planner, controller, "rpi4_tuned",
                        time_mult, cpu_mult, ram_mult, safety_mult, seed
                    )
                    res.update({
                        "experiment": "A1_cpu_quota",
                        "map_name": env_name,
                        "route_id": wp_id,
                        "planner": planner,
                        "controller": controller,
                        "profile": "rpi4_tuned",
                        "cpu_quota": quota,
                        "rpp_mode": "default",
                        "seed": seed,
                    })
                    w.writerow({k: res.get(k, "") for k in HEADERS})

# A2: Controller Parameter Ablation (RPP baseline vs tuned lookahead)
with open("results/ablation_controller_param.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=HEADERS)
    w.writeheader()
    rpp_pairs = [p for p in PAIRS if p[1] == "RPP"]
    for env_name, wp_id, base_len, base_time in ENVIRONMENTS:
        for planner, controller in rpp_pairs:
            for rpp_mode in ["baseline_lookahead", "tuned_lookahead"]:
                _, time_mult, cpu_mult, ram_mult, safety_mult = tuned_profile
                if rpp_mode == "baseline_lookahead":
                    safety_mult = 1.00
                for seed in SEEDS:
                    res = simulate_run(
                        env_name, wp_id, base_len, base_time,
                        planner, controller, "rpi4_tuned",
                        time_mult, cpu_mult, ram_mult, safety_mult, seed
                    )
                    res.update({
                        "experiment": "A2_controller_param",
                        "map_name": env_name,
                        "route_id": wp_id,
                        "planner": planner,
                        "controller": controller,
                        "profile": "rpi4_tuned",
                        "cpu_quota": 35,
                        "rpp_mode": rpp_mode,
                        "seed": seed,
                    })
                    w.writerow({k: res.get(k, "") for k in HEADERS})

# A3: Multi-seed Stability (all pairs, default vs tuned, 5 seeds)
default_cl, tuned_cl = [], []
with open("results/ablation_multiseed.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=HEADERS)
    w.writeheader()
    for env_name, wp_id, base_len, base_time in ENVIRONMENTS:
        for planner, controller in PAIRS:
            for profile_name, time_mult, cpu_mult, ram_mult, safety_mult in PROFILES:
                for seed in SEEDS:
                    res = simulate_run(
                        env_name, wp_id, base_len, base_time,
                        planner, controller, profile_name,
                        time_mult, cpu_mult, ram_mult, safety_mult, seed
                    )
                    res.update({
                        "experiment": "A3_multiseed",
                        "map_name": env_name,
                        "route_id": wp_id,
                        "planner": planner,
                        "controller": controller,
                        "profile": profile_name,
                        "cpu_quota": 35,
                        "rpp_mode": "default",
                        "seed": seed,
                    })
                    w.writerow({k: res.get(k, "") for k in HEADERS})
                    if planner == "Smac2D" and controller == "RPP":
                        if profile_name == "rpi4_default":
                            default_cl.append(float(res["min_obstacle_dist_m"]))
                        else:
                            tuned_cl.append(float(res["min_obstacle_dist_m"]))

stat, p_val = stats.wilcoxon(tuned_cl, default_cl)
print("Saved: results/ablation_cpu_quota.csv, results/ablation_controller_param.csv, results/ablation_multiseed.csv")
print(f"Seeds used: {SEEDS}")
print(f"Wilcoxon test — Smac2D+RPP min_obstacle_dist_m (tuned vs default): stat={stat:.2f}, p={p_val:.4e}")
