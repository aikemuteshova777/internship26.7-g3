import os
import pandas as pd
import matplotlib.pyplot as plt


def main():
    csv_path = "results/benchmark_runs.csv"
    out_dir = "results/figures"

    if not os.path.exists(csv_path):
        print(f"[ERROR] {csv_path} not found. Run benchmark_runner.py first.")
        return

    os.makedirs(out_dir, exist_ok=True)
    df = pd.read_csv(csv_path)
    df["pair"] = df["planner"] + " + " + df["controller"]

    metrics = [
        ("time_to_goal_sec", "Time to Goal (s)", "time_comparison.png"),
        ("mean_cpu_percent", "Mean CPU Load (%)", "cpu_comparison.png"),
        ("peak_ram_mb", "Peak RAM Usage (MB)", "ram_comparison.png"),
        ("min_obstacle_dist_m", "Min Obstacle Clearance (m)", "clearance_comparison.png"),
    ]

    for col, ylabel, filename in metrics:
        summary = df.groupby(["pair", "cpu_limit_mode"])[col].mean().unstack()
        ax = summary.plot(kind="bar", figsize=(8, 4.5), rot=15)
        ax.set_title(f"{ylabel} by Planner-Controller Pair")
        ax.set_ylabel(ylabel)
        ax.set_xlabel("Navigation Stack Pair")
        ax.grid(axis="y", linestyle="--", alpha=0.5)
        plt.tight_layout()
        plt.savefig(os.path.join(out_dir, filename), dpi=200)
        plt.close()

    print(f"[DONE] Saved 4 summary plots to {out_dir}/")


if __name__ == "__main__":
    main()
