"""Charts in figures/*.svg from results/stats.json.  Run after src/analyze.py, from the repository root."""
import json

s = json.load(open("results/stats.json"))
C = s["cells"]
BLUE, ORANGE, INK = "#2a78d6", "#eb6834", "#1b1b1b"
PAIRS = ["NavFn+DWB", "NavFn+RPP", "Smac2D+DWB", "Smac2D+RPP"]
MAPS = [("world", "Map: turtlebot3_world"), ("house", "Map: turtlebot3_house")]


def chart(file, title, get, series, fmt, vmax=None):
    """Two panels (one per map), a pair of bars per planner-controller pair."""
    vals = [get(m, p, k) for m, _ in MAPS for p in PAIRS for k, _ in series]
    vmax = vmax or max(vals) * 1.05
    W, H = 920, 262
    o = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
         f'font-family="Segoe UI,Arial" font-size="12" fill="{INK}"><rect width="{W}" height="{H}" fill="#fff"/>'
         f'<text x="12" y="22" font-size="15" font-weight="600">{title}</text>')
    for i, ((_, name), col) in enumerate(zip(series, (BLUE, ORANGE))):
        o += f'<rect x="{12+i*190}" y="34" width="11" height="11" rx="2" fill="{col}"/><text x="{29+i*190}" y="44">{name}</text>'
    for mi, (m, mname) in enumerate(MAPS):
        x0 = 12 + mi * 454
        o += f'<text x="{x0}" y="70" font-weight="600">{mname}</text>'
        for i, p in enumerate(PAIRS):
            y = 82 + i * 43
            o += f'<text x="{x0+82}" y="{y+19}" text-anchor="end">{p}</text>'
            for j, ((k, _), col) in enumerate(zip(series, (BLUE, ORANGE))):
                v = get(m, p, k)
                w = v / vmax * 300
                o += (f'<rect x="{x0+90}" y="{y+j*16}" width="{w:.1f}" height="14" rx="3" fill="{col}"/>'
                      f'<text x="{x0+96+w:.1f}" y="{y+j*16+11}">{fmt.format(v)}</text>')
        o += f'<line x1="{x0+90}" y1="78" x2="{x0+90}" y2="254" stroke="#999"/>'
    open(f"figures/{file}.svg", "w", encoding="utf-8").write(o + "</svg>")


COND = [("static", "no obstacle"), ("unmapped_obstacle", "with unmapped obstacle")]
by = lambda key: (lambda m, p, c: C[f"{m}|{c}|{p}"][key])
chart("fig1_success", "Drives that reached the goal (of 20)", by("ok"), COND, "{}/20", 23)
chart("fig2_ablation", "CPU load of Nav2, % of one core: default vs tuned profile (no obstacle)",
      lambda m, p, f: C[f"{m}|static|{p}|{f}"]["cpu"], [("default", "default profile"), ("tuned", "tuned profile")], "{}", 55)
chart("fig3_time", "Median time to goal, s (successful drives)", by("time"), COND, "{:.1f}")
chart("fig4_distance", "Median closest lidar reading, m (lidar cannot see closer than 0.12)", by("dist"), COND, "{:.2f}", 0.48)
chart("fig5_path", "Median path length, m (successful drives)", by("path"), COND, "{:.1f}")
chart("fig6_cpu", "CPU load of Nav2, % of one core", by("cpu"), COND, "{}", 55)
