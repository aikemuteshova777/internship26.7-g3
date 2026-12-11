# Research Proposal: Benchmarking ROS 2 Nav2 Planner-Controller Combinations for Raspberry Pi 4

- **Author:** Aike Muteshova (ID: I33)
- **Track / Task:** Track G — Robotics & Autonomous Navigation (Task G3)
- **Date:** December 11, 2026

## 1. Problem Statement and Motivation
Many entry-level and educational mobile robots run on single-board computers such as the Raspberry Pi 4 Model B (quad-core ARM Cortex-A72 at 1.5 GHz, 4 GB RAM). While affordable and compact, this hardware has tight CPU, memory, and thermal limits. Meanwhile, the ROS 2 Nav2 stack offers numerous combinations of global planners and local controllers. Choosing an algorithm without empirical profiling often leads to poor trade-offs: complex kinematic planners can overload an embedded CPU, while simpler classical methods may struggle with path smoothness or narrow passages. This project evaluates how standard Nav2 planner-controller pairs perform under constrained embedded compute budgets.

## 2. Research Questions
1. **Navigation Performance:** How do different combinations of global planners (`NavFn` vs. `Smac Planner 2D`) and local controllers (`DWB` vs. `Regulated Pure Pursuit`) affect success rate, path length, obstacle clearance, and total time-to-goal in cluttered indoor maps?
2. **Compute Overhead:** What CPU utilization and peak RAM usage do these four pairs generate under constrained CPU budgets comparable to a Raspberry Pi 4?
3. **Best Trade-off:** Which Nav2 configuration provides the most reliable navigation while leaving sufficient CPU headroom on an embedded board?

## 3. Experimental Setup and Methodology
All experiments are conducted in closed-loop physics simulation using **Gazebo Classic 11** and a differential-drive **TurtleBot3 Burger** robot equipped with a 360-degree 2D LiDAR (`/scan`) and wheel odometry (`/odom`) under **ROS 2 Humble**. A custom Python benchmark runner (`src/benchmark_runner.py`, built on `rclpy` and the Nav2 Simple Commander API) automates goal dispatching and telemetry logging so every run is repeatable.

We evaluate a 2×2 matrix of four planner-controller pairs (`config/nav2_matrix.yaml`):
- **NavFn + DWB:** The classic Nav2 baseline previously profiled on Raspberry Pi 4 by Hubner et al. (2023).
- **NavFn + Regulated Pure Pursuit (RPP):** Fast wave-front global planning paired with geometric path tracking and curvature-based speed regulation (Macenski et al., 2023).
- **Smac Planner 2D + DWB:** Cost-aware A* grid search (Macenski et al., 2025) combined with reactive local obstacle avoidance.
- **Smac Planner 2D + RPP:** Modern cost-aware global routing paired with smooth path following.

**Test Environments and Hardware Constraints:**
- **Maps:** `turtlebot3_world` (a hexagonal arena with nine cylindrical obstacles) and `turtlebot3_house` (a multi-room indoor floor plan with doorways and furniture).
- **Runs:** 3 to 5 trials per configuration across fixed start-goal routes (`config/waypoints.yaml`).
- **Execution Environment & Compute Limits:** Experiments execute inside an isolated **Ubuntu 22.04 Docker container (`ros:humble-ros-base`)** hosted on a **2-vCPU GitHub Codespaces cloud runner** (with `Xvfb` + `noVNC` visual monitoring on port `6080`), providing a naturally constrained compute envelope comparable to embedded SBCs, alongside optional Docker CPU throttling (`--cpus`).

## 4. Evaluation Metrics & Risks
- **Success Rate (%):** Percentage of trials where the robot reaches the target pose within timeout without collisions or recovery aborts.
- **Time-to-Goal (s):** Total elapsed time from sending the navigation goal to reaching the destination.
- **Path Length (m) & Minimum Obstacle Clearance (m):** Integrated Euclidean distance traveled from `/odom` and closest LiDAR range recorded from `/scan`.
- **CPU Utilization (%) & Peak RAM (MB):** Process-level CPU and resident set size (RSS) memory usage of ROS 2 / Nav2 nodes sampled via Python `psutil`.
- **Risks & Mitigations:**
  - *Controller plugin mismatches in default Nav2 configs:* Mitigated by generating explicit per-pair YAML parameter overrides from `config/nav2_matrix.yaml`.
  - *Simulation clock / localization startup lag on cloud CPUs:* Mitigated by synchronizing `use_sim_time:=True` across all nodes and verifying AMCL pose convergence before dispatching goals.

## 5. Timeline
- **Week 1 (By December 11, 2026):** Complete repository setup (`README.md`, `environment.yml`, `docs/literature.md`, `docs/data_card.md`, `docs/proposal.md`), run initial `turtlebot3_world` baseline trials (`results/baseline.csv`), tag `g3-w1`, and upload initial deliverables to Google Drive.
- **Week 2 (December 14–18, 2026):** Execute full 4-pair matrix benchmarks across `turtlebot3_world` and `turtlebot3_house`, export `results/results_v1.csv`, and prepare Week 2 lightning talk slides.
- **Week 3 (December 21–25, 2026):** Run CPU-throttled vs. unthrottled robustness sweeps, generate automated figures (`src/plot_results.py`), and complete peer review.
- **Week 4 (December 28, 2026 – January 1, 2027):** Finalize report section, research poster, final slides, handover documentation, and tagged release `v1.0`.
