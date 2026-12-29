"""Statistics on the measured drives: Fisher exact test and paired Wilcoxon tests."""
import pandas as pd
from scipy import stats

d = pd.concat([pd.read_csv(f"results/real/main{i}_raw.csv") for i in (1, 2)])
table = [[int((g.success == 1).sum()), int((g.success == 0).sum())]
         for _, g in d.groupby("condition", sort=True)]
print("success by condition", table, "Fisher p =", round(stats.fisher_exact(table)[1], 4))

KEYS = ["condition", "route", "planner", "controller", "profile", "trial"]
METRICS = ["time_to_goal_sec", "path_length_m", "min_obstacle_dist_m", "mean_cpu_percent"]


def compare(frame, factor, a, b, metric):
    src = frame if metric == "mean_cpu_percent" else frame[frame.success == 1]
    pairs = src.pivot_table(index=[k for k in KEYS if k != factor], columns=factor, values=metric).dropna()
    p = stats.wilcoxon(pairs[a], pairs[b]).pvalue
    print(f"  {factor} {metric}: {a}={pairs[a].mean():.3f} {b}={pairs[b].mean():.3f} n={len(pairs)} p={p:.2g}")


print("obstacle effect")
for m in METRICS:
    compare(d, "condition", "static", "unmapped_obstacle", m)
for cond, part in d.groupby("condition"):
    print(cond)
    for factor, a, b in [("planner", "NavFn", "Smac2D"), ("controller", "DWB", "RPP"), ("profile", "default", "tuned")]:
        for m in METRICS:
            compare(part, factor, a, b, m)
