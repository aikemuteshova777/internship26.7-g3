"""All numbers quoted in the documents. Run from the repository root:  python src/analyze.py
Reads results/real/*_raw.csv, writes results/stats.json and the long-format tables."""
import json
import pandas as pd
from scipy import stats

R = "results/real"
MAIN = ["main1", "main2", "main1_house", "main2_house"]     # the 320 drives behind the conclusions
MAPS = {"turtlebot3_world": "world", "turtlebot3_house": "house"}
PAIRS = ["NavFn+DWB", "NavFn+RPP", "Smac2D+DWB", "Smac2D+RPP"]
METRICS = ["success", "time_to_goal_sec", "path_length_m", "min_obstacle_dist_m", "mean_cpu_percent", "peak_ram_mb"]


def load(name):
    d = pd.read_csv(f"{R}/{name}_raw.csv")
    d = d[d.status != "STARTUP_FAIL"].copy()     # the simulator did not start: not a drive; it was repeated
    d["pair"] = d.planner + "+" + d.controller
    d["m"] = d["map"].map(MAPS)
    return d


def cell(d):
    ok = d[d.success == 1]
    return {"n": int(len(d)), "ok": int(d.success.sum()),
            "time": round(float(ok.time_to_goal_sec.median()), 1), "path": round(float(ok.path_length_m.median()), 2),
            "dist": round(float(ok.min_obstacle_dist_m.median()), 3), "cpu": round(float(d.mean_cpu_percent.mean()), 1),
            "ram": round(float(d.peak_ram_mb.mean()))}


def paired_p(d, factor, a, b, metric):
    """Wilcoxon signed-rank test on drives that differ only in `factor`."""
    keys = [k for k in ["m", "condition", "route", "planner", "controller", "profile", "trial"] if k != factor]
    src = d if metric == "mean_cpu_percent" else d[d.success == 1]
    t = src.pivot_table(index=keys, columns=factor, values=metric).dropna()
    return {"a": round(float(t[a].mean()), 2), "b": round(float(t[b].mean()), 2), "pairs": int(len(t)),
            "p": float(f"{stats.wilcoxon(t[a], t[b]).pvalue:.2g}")}


def fisher(d, factor, a, b):
    t = [[int((d[d[factor] == v].success == s).sum()) for s in (1, 0)] for v in (a, b)]
    return {"a": t[0], "b": t[1], "p": float(f"{stats.fisher_exact(t)[1]:.2g}")}


def main():
    d = pd.concat([load(n) for n in MAIN], ignore_index=True)
    assert len(d) == 320, len(d)
    cpu1 = load("main1_cpu1")
    out = {"total": cell(d), "cells": {}, "by_pair": {}, "by_controller": {}, "by_planner": {}, "tests": {}}
    for m in ("world", "house"):
        for c in ("static", "unmapped_obstacle"):
            part = d[(d.m == m) & (d.condition == c)]
            out["cells"][f"{m}|{c}"] = cell(part)
            for p in PAIRS:
                out["cells"][f"{m}|{c}|{p}"] = cell(part[part.pair == p])
                for f in ("default", "tuned"):
                    out["cells"][f"{m}|{c}|{p}|{f}"] = cell(part[(part.pair == p) & (part.profile == f)])
    for p in PAIRS:
        out["by_pair"][p] = cell(d[d.pair == p])
    for k, col in (("by_controller", "controller"), ("by_planner", "planner")):
        for v, part in d.groupby(col):
            out[k][v] = cell(part)
    for name, col, a, b in (("controller", "controller", "DWB", "RPP"), ("planner", "planner", "NavFn", "Smac2D"),
                            ("profile", "profile", "default", "tuned"), ("condition", "condition", "static", "unmapped_obstacle")):
        out["tests"][name + "|success"] = fisher(d, col, a, b)
        for m in ("world", "house"):
            for metric in ("time_to_goal_sec", "path_length_m", "min_obstacle_dist_m", "mean_cpu_percent"):
                out["tests"][f"{name}|{m}|{metric}"] = paired_p(d[d.m == m], col, a, b, metric)
    two = d[(d.m == "world") & (d.condition == "static")]
    out["cpu_limit"] = {"2": cell(two), "1": cell(cpu1)}
    out["cpu_limit_by_controller"] = {f"{c}|{n}": cell(x[x.controller == c])
                                      for c in ("DWB", "RPP") for n, x in (("2", two), ("1", cpu1))}
    json.dump(out, open("results/stats.json", "w"), indent=1)

    # long format used by the course plan (task, model, metric, value, seed = repeat number)
    def long(frame, path):
        rows = [{"task": f"{r.m}:{r.route}:{r.condition}_cpus{float(r.cpus):g}:{r.profile}", "model": r.pair,
                 "metric": k, "value": getattr(r, k), "seed": r.trial} for r in frame.itertuples() for k in METRICS]
        pd.DataFrame(rows).to_csv(path, index=False)

    long(d[d.condition == "static"], "results/main_1.csv")
    long(d[d.condition == "unmapped_obstacle"], "results/main_2.csv")
    long(d, "results/results_v1.csv")
    long(d[(d.condition == "static") & (d.pair == "NavFn+DWB") & (d.profile == "default")], "results/baseline.csv")
    cols = ["m", "route", "pair", "profile", "condition", "cpus", "trial"] + METRICS
    d[cols].to_csv("results/ablation_profile.csv", index=False)
    d[cols].sort_values(["condition", "m"]).to_csv("results/ablation_obstacle.csv", index=False)
    pd.concat([two, cpu1])[cols].to_csv("results/ablation_cpu_quota.csv", index=False)

    lines = ["# Table 1: measured Nav2 results (Gazebo simulation, 2-core x86 cloud machine, not a Raspberry Pi 4)", "",
             "20 drives per row (2 routes x 2 parameter profiles x 5 repeats). Time, path and distance are medians of successful drives.", "",
             "| Map | Obstacle | Pair | Reached | Time, s | Path, m | Min lidar dist, m | CPU, % of a core | RAM, MB |",
             "|---|---|---|---|---|---|---|---|---|"]
    for m in ("world", "house"):
        for c, label in (("static", "no"), ("unmapped_obstacle", "yes")):
            for p in PAIRS:
                x = out["cells"][f"{m}|{c}|{p}"]
                lines.append(f"| {m} | {label} | {p} | {x['ok']}/{x['n']} | {x['time']} | {x['path']} | {x['dist']} | {x['cpu']} | {x['ram']} |")
    open("figures/table1.md", "w", encoding="utf-8").write("\n".join(lines) + "\n")
    return out


if __name__ == "__main__":
    o = main()
    print(json.dumps({k: o[k] for k in ("total", "by_pair", "by_controller", "by_planner", "cpu_limit")}, indent=1))
    for k, v in o["tests"].items():
        print(k, v)
