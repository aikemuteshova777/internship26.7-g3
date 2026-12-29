"""Build figures/*.svg and figures/table1.md from the measured drives in results/real/."""
import pandas as pd

d = pd.concat([pd.read_csv(f"results/real/main{i}_raw.csv") for i in (1, 2)])
assert len(d) == 160, "expected 160 drives"
ok = d[d.success == 1]
BLUE, ORANGE = "#2a78d6", "#eb6834"
KEYS = [(p, c, f) for p in ("NavFn", "Smac2D") for c in ("DWB", "RPP") for f in ("default", "tuned")]
NAMES = [f"{p}+{c} {f}" for p, c, f in KEYS]


def cell(frame, key, cond):
    p, c, f = key
    return frame[(frame.planner == p) & (frame.controller == c) & (frame.profile == f) & (frame.condition == cond)]


def bars(file, title, a, b, legend, fmt, vmax=None):
    vmax = vmax or max(a + b) * 1.02
    h = 58 + 36 * len(NAMES)
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" width="700" height="{h}" viewBox="0 0 700 {h}" '
         f'font-family="Segoe UI,Arial" font-size="11"><rect width="700" height="{h}" fill="#fff"/>'
         f'<text x="10" y="18" font-size="14" font-weight="bold">{title}</text>')
    for i, (n, col) in enumerate(zip(legend, (BLUE, ORANGE))):
        s += f'<rect x="{170+i*200}" y="30" width="11" height="11" fill="{col}"/><text x="{187+i*200}" y="40">{n}</text>'
    for i, name in enumerate(NAMES):
        y = 54 + i * 36
        s += f'<text x="162" y="{y+19}" text-anchor="end">{name}</text>'
        for j, (v, col) in enumerate(((a[i], BLUE), (b[i], ORANGE))):
            w = v / vmax * 475
            s += f'<rect x="170" y="{y+j*16}" width="{w:.1f}" height="14" rx="3" fill="{col}"/>'
            s += f'<text x="{176+w:.1f}" y="{y+j*16+11}">{fmt.format(v)}</text>'
    open(f"figures/{file}.svg", "w", encoding="utf-8").write(s + "</svg>")


def by_condition(metric):
    src = d if metric in ("success", "mean_cpu_percent", "peak_ram_mb") else ok
    agg = "sum" if metric == "success" else "mean"
    return [[float(cell(src, k, c)[metric].agg(agg)) for k in KEYS] for c in ("static", "unmapped_obstacle")]


COND = ("no obstacle", "unmapped obstacle")
bars("fig1_success", "Drives that reached the goal (of 10)", *by_condition("success"), COND, "{:.0f}", 10)
bars("fig2_ablation", "Profile default vs tuned: CPU, % of one core (no obstacle / obstacle)", *by_condition("mean_cpu_percent"), COND, "{:.0f}")
bars("fig3_time", "Mean time to goal, s (successful drives)", *by_condition("time_to_goal_sec"), COND, "{:.0f}")
bars("fig4_distance", "Closest lidar reading, m (successful drives)", *by_condition("min_obstacle_dist_m"), COND, "{:.2f}")
bars("fig5_path", "Path length, m (successful drives)", *by_condition("path_length_m"), COND, "{:.1f}")

lines = ["# Table 1: measured Nav2 results (Gazebo, 2-core x86 cloud machine, not a Raspberry Pi 4)", "",
         "| Condition | Planner+Controller, profile | Reached | Time, s | Path, m | Min dist, m | CPU, % | RAM, MB |",
         "|---|---|---|---|---|---|---|---|"]
for cond in ("static", "unmapped_obstacle"):
    for k, name in zip(KEYS, NAMES):
        a, g = cell(d, k, cond), cell(ok, k, cond)
        lines.append(f"| {cond} | {name} | {a.success.sum()}/10 | {g.time_to_goal_sec.mean():.1f} ± {g.time_to_goal_sec.std():.1f} | "
                     f"{g.path_length_m.mean():.2f} | {g.min_obstacle_dist_m.mean():.3f} | {a.mean_cpu_percent.mean():.1f} | {a.peak_ram_mb.mean():.0f} |")
open("figures/table1.md", "w", encoding="utf-8").write("\n".join(lines) + "\n")
