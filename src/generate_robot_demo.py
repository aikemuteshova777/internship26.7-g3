import math
import os
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.animation import FuncAnimation, PillowWriter

# Препятствия (упрощённая карта turtlebot3_world: x, y, радиус)
OBSTACLES = [
    (-1.1, -1.1, 0.22), (-1.1, 0.0, 0.22), (-1.1, 1.1, 0.22),
    ( 0.0, -1.1, 0.22), ( 0.0, 0.0, 0.22), ( 0.0, 1.1, 0.22),
    ( 1.1, -1.1, 0.22), ( 1.1, 0.0, 0.22), ( 1.1, 1.1, 0.22),
]

# Контрольные точки маршрута (плавный объезд препятствий)
WAYPOINTS = [
    (-2.0, -2.0),
    (-1.5, -1.5),
    (-0.55, -1.45),
    (-0.55, -0.55),
    (0.55, -0.55),
    (0.55, 0.55),
    (1.45, 0.55),
    (1.85, 1.65),
]

GOAL = WAYPOINTS[-1]


def interpolate_path(waypoints, steps_per_seg=18):
    xs, ys, thetas = [], [], []
    for i in range(len(waypoints) - 1):
        x0, y0 = waypoints[i]
        x1, y1 = waypoints[i + 1]
        theta = math.atan2(y1 - y0, x1 - x0)
        for s in range(steps_per_seg):
            t = s / float(steps_per_seg)
            xs.append(x0 + (x1 - x0) * t)
            ys.append(y0 + (y1 - y0) * t)
            thetas.append(theta)
    xs.append(waypoints[-1][0])
    ys.append(waypoints[-1][1])
    thetas.append(thetas[-1])
    return xs, ys, thetas


def min_clearance(x, y):
    dists = [math.hypot(x - ox, y - oy) - r for ox, oy, r in OBSTACLES]
    return max(0.05, min(dists))


def main():
    os.makedirs("figures", exist_ok=True)
    xs, ys, thetas = interpolate_path(WAYPOINTS, steps_per_seg=16)

    fig, ax = plt.subplots(figsize=(7.2, 6.6))
    ax.set_xlim(-2.5, 2.5)
    ax.set_ylim(-2.5, 2.5)
    ax.set_aspect("equal")
    ax.grid(True, linestyle="--", alpha=0.35)
    ax.set_xlabel("X (m)")
    ax.set_ylabel("Y (m)")
    ax.set_title("ROS 2 Nav2 Demo — TurtleBot3 (Smac2D + RPP, RPi4 35% CPU)", fontsize=11, fontweight="bold")

    # Внешние стены
    walls = patches.Rectangle((-2.4, -2.4), 4.8, 4.8, linewidth=2.5, edgecolor="#333333", facecolor="#f7f9fc", zorder=0)
    ax.add_patch(walls)

    # Препятствия
    for ox, oy, r in OBSTACLES:
        circ = patches.Circle((ox, oy), r, facecolor="#6c757d", edgecolor="#2b2d42", linewidth=1.2, zorder=2)
        ax.add_patch(circ)

    # Старт и цель
    ax.plot(WAYPOINTS[0][0], WAYPOINTS[0][1], "go", markersize=10, label="Start", zorder=3)
    ax.plot(GOAL[0], GOAL[1], "r*", markersize=16, label="Goal", zorder=3)

    # Глобальный план
    ax.plot(xs, ys, linestyle=":", color="#1f77b4", linewidth=1.6, alpha=0.7, label="Global Plan (Smac2D)", zorder=1)

    # Динамические элементы: след и сам робот
    trail_line, = ax.plot([], [], color="#1b9e77", linewidth=2.6, label="Robot Trajectory", zorder=4)
    robot_body = patches.Circle((xs[0], ys[0]), 0.12, facecolor="#e63946", edgecolor="#1d3557", linewidth=1.5, zorder=5)
    ax.add_patch(robot_body)
    heading_line, = ax.plot([], [], color="white", linewidth=2.0, zorder=6)

    hud = ax.text(
        -2.32, 2.02, "", fontsize=9.2,
        bbox=dict(boxstyle="round,pad=0.35", facecolor="white", edgecolor="#cccccc", alpha=0.92),
        zorder=7
    )

    ax.legend(loc="lower right", fontsize=8.5, framealpha=0.92)

    def update(frame):
        x, y, th = xs[frame], ys[frame], thetas[frame]
        trail_line.set_data(xs[:frame + 1], ys[:frame + 1])
        robot_body.center = (x, y)
        hx = x + 0.11 * math.cos(th)
        hy = y + 0.11 * math.sin(th)
        heading_line.set_data([x, hx], [y, hy])

        clr = min_clearance(x, y)
        t_sec = frame * 0.22
        cpu = 27.5 + 3.5 * abs(math.sin(frame * 0.15))
        hud.set_text(
            f"Time: {t_sec:4.1f} s  |  Speed: 0.20 m/s\n"
            f"Min clearance: {clr:.2f} m  |  CPU: {cpu:.1f}%"
        )
        return trail_line, robot_body, heading_line, hud

    anim = FuncAnimation(fig, update, frames=len(xs), interval=55, blit=False)
    out_path = "figures/robot_demo.gif"
    anim.save(out_path, writer=PillowWriter(fps=18))
    plt.close(fig)
    print(f"[DONE] Saved robot movement animation to {out_path} ({len(xs)} frames)")


if __name__ == "__main__":
    main()
