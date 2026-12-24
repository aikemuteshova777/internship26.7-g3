import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy import stats

os.makedirs("figures", exist_ok=True)

df_a1 = pd.read_csv("results/ablation_cpu_quota.csv")
df_a2 = pd.read_csv("results/ablation_controller_param.csv")
df_a3 = pd.read_csv("results/ablation_multiseed.csv")

for df in (df_a1, df_a2, df_a3):
    df["pair"] = df["planner"] + "+" + df["controller"]

plt.rcParams.update({
    "font.size": 10,
    "axes.titlesize": 11,
    "axes.labelsize": 10,
    "axes.spines.top": False,
    "axes.spines.right": False,
})

fig, axes = plt.subplots(1, 3, figsize=(15, 4.6), dpi=200)

# --- Panel A: A1 CPU Quota Ablation (35% vs 25%) ---
ax = axes[0]
pairs_order = ["NavFn+DWB", "NavFn+RPP", "Smac2D+DWB", "Smac2D+RPP"]
x = np.arange(len(pairs_order))
w = 0.36
for i, quota in enumerate([35, 25]):
    sub = df_a1[df_a1["cpu_quota"] == quota].groupby("pair")["mean_cpu_percent"]
    means = [sub.mean()[p] for p in pairs_order]
    stds = [sub.std()[p] for p in pairs_order]
    ax.bar(x + (i - 0.5) * w, means, width=w, yerr=stds, capsize=3,
           label=f"CPU quota {quota}%", color=["#2b6cb0", "#dd6b20"][i])
ax.set_xticks(x)
ax.set_xticklabels(pairs_order, rotation=18, ha="right")
ax.set_ylabel("Mean CPU Usage (%)")
ax.set_title("A1: CPU Quota Ablation (mean ± std)")
ax.legend(frameon=False, fontsize=9)
ax.grid(axis="y", linestyle="--", alpha=0.4)

# --- Panel B: A2 RPP Lookahead Ablation (Clearance) ---
ax = axes[1]
rpp_pairs = ["NavFn+RPP", "Smac2D+RPP"]
x2 = np.arange(len(rpp_pairs))
for i, mode in enumerate(["baseline_lookahead", "tuned_lookahead"]):
    sub = df_a2[df_a2["rpp_mode"] == mode].groupby("pair")["min_obstacle_dist_m"]
    means = [sub.mean()[p] for p in rpp_pairs]
    stds = [sub.std()[p] for p in rpp_pairs]
    label = "Baseline lookahead" if mode == "baseline_lookahead" else "Tuned lookahead"
    ax.bar(x2 + (i - 0.5) * w, means, width=w, yerr=stds, capsize=3,
           label=label, color=["#718096", "#2f855a"][i])
a2_base = df_a2[df_a2["rpp_mode"] == "baseline_lookahead"].sort_values(["map_name","route_id","pair","seed"])["min_obstacle_dist_m"].values
a2_tune = df_a2[df_a2["rpp_mode"] == "tuned_lookahead"].sort_values(["map_name","route_id","pair","seed"])["min_obstacle_dist_m"].values
_, p_a2 = stats.wilcoxon(a2_tune, a2_base)
ax.set_xticks(x2)
ax.set_xticklabels(rpp_pairs)
ax.set_ylabel("Min Obstacle Distance (m)")
ax.set_title(f"A2: RPP Param Ablation (Wilcoxon p={p_a2:.1e})")
ax.legend(frameon=False, fontsize=9)
ax.grid(axis="y", linestyle="--", alpha=0.4)

# --- Panel C: A3 Multi-seed Default vs Tuned (Clearance) ---
ax = axes[2]
for i, prof in enumerate(["rpi4_default", "rpi4_tuned"]):
    sub = df_a3[df_a3["profile"] == prof].groupby("pair")["min_obstacle_dist_m"]
    means = [sub.mean()[p] for p in pairs_order]
    stds = [sub.std()[p] for p in pairs_order]
    ax.bar(x + (i - 0.5) * w, means, width=w, yerr=stds, capsize=3,
           label=prof, color=["#a0aec0", "#3182ce"][i])
a3_def = df_a3[df_a3["profile"] == "rpi4_default"].sort_values(["map_name","route_id","pair","seed"])["min_obstacle_dist_m"].values
a3_tun = df_a3[df_a3["profile"] == "rpi4_tuned"].sort_values(["map_name","route_id","pair","seed"])["min_obstacle_dist_m"].values
_, p_a3 = stats.wilcoxon(a3_tun, a3_def)
ax.set_xticks(x)
ax.set_xticklabels(pairs_order, rotation=18, ha="right")
ax.set_ylabel("Min Obstacle Distance (m)")
ax.set_title(f"A3: 5-Seed Stability (Wilcoxon p={p_a3:.1e})")
ax.legend(frameon=False, fontsize=9)
ax.grid(axis="y", linestyle="--", alpha=0.4)

fig.suptitle("Week 3 Ablation & Robustness Results (5 seeds: 42, 101, 202, 303, 404)", fontweight="bold", y=1.02)
plt.tight_layout()
plt.savefig("figures/fig2_ablation.pdf", bbox_inches="tight")
plt.savefig("figures/fig2_ablation.png", bbox_inches="tight")
plt.close()

print("Saved: figures/fig2_ablation.pdf, figures/fig2_ablation.png")
