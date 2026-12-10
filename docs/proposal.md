# Research Proposal: Benchmarking ROS 2 Nav2 Planner-Controller Combinations for Raspberry Pi 4

**Author:** Aike Muteshova (ID: I33)  
**Track / Task:** Track G - Robotics & Autonomous Navigation (Task G3)  
**Date:** December 10, 2026  

## 1. Problem Statement and Motivation
Many entry-level and educational mobile robots run on single-board computers such as the Raspberry Pi 4 Model B (quad-core ARM Cortex-A72 at 1.5 GHz, 4 GB RAM). While affordable and compact, this hardware has tight CPU, memory, and thermal limits. Meanwhile, the ROS 2 Nav2 stack offers numerous combinations of global planners and local controllers (24 combinations evaluated in ROSNavBench, 2026). Choosing an algorithm without testing often leads to poor trade-offs: complex kinematic planners can overload an embedded CPU, while simpler classical methods may struggle with path smoothness or narrow passages. This project evaluates how standard Nav2 planner-controller pairs perform when constrained to Raspberry Pi 4 compute budgets.

## 2. Research Questions
1. **Navigation Performance:** How do different combinations of global planners (`NavFn` vs. `Smac Planner 2D`) and local controllers (`DWB` vs. `Regulated Pure Pursuit`) affect success rate, path length, and total time-to-goal in cluttered indoor maps?
2. **Compute Overhead:** What CPU utilization, peak RAM usage, and planning latency do these four pairs generate under CPU limits matching a Raspberry Pi 4?
3. **Best Trade-off:** Which Nav2 configuration provides the most reliable navigation while leaving sufficient CPU headroom on an embedded board?

## 3. Experimental Setup and Methodology
All experiments will be conducted in Gazebo Classic 11 using a differential-drive TurtleBot3 Waffle robot equipped with a 360-degree 2D LiDAR and wheel odometry under ROS 2 Humble. A custom Python script (`rclpy` and the Nav2 Simple Commander API) will automate goal sending and metric logging so every run is repeatable.

We will test a 2x2 matrix of four planner-controller pairs:
* **NavFn + DWB:** The classic Nav2 baseline previously profiled on Raspberry Pi 4 by Hubner et al. (2023).
* **NavFn + Regulated Pure Pursuit (RPP):** Fast wave-front global planning paired with geometric path tracking and curvature-based speed regulation (Macenski et al., 2023).
* **Smac Planner 2D + DWB:** Cost-aware A* search (Macenski et al., 2025) combined with reactive local obstacle avoidance.
* **Smac Planner 2D + RPP:** Modern cost-aware global routing paired with smooth path following.

**Test Environments and Hardware Limits:**
* **Maps:** `turtlebot3_world` (a hexagonal arena with nine cylindrical obstacles) and `turtlebot3_house` (a multi-room indoor floor plan with doorways and furniture).
* **Runs:** 10 to 15 trials per configuration across fixed start-goal pairs.
* **Raspberry Pi 4 Emulation:** To mirror the compute ceiling of a Raspberry Pi 4 Model B on our simulation workstation, Nav2 server processes (`planner_server` and `controller_server`) will be pinned to 4 CPU cores with throttled CPU quota using Linux `taskset` and `cpulimit`/`systemd` resource controls.

## 4. Evaluation Metrics
* **Success Rate (%):** Percentage of trials where the robot reaches the target pose within the timeout without collisions or recovery failures.
* **Time-to-Goal (s):** Total elapsed time from sending the navigation goal to reaching the destination.
* **Path Length (m) and Cross-Track Error (m):** Actual distance traveled and average lateral deviation from the global path.
* **Planning Latency (ms):** Average and maximum time required by the global planner to compute a path.
* **CPU Utilization (%) and Peak RAM (MB):** Process-level CPU and resident memory usage of `planner_server` and `controller_server`, sampled at 5 Hz via Python `psutil`.

## 5. Timeline
* **By December 11:** Complete repository setup (`README.md`, `environment.yml`, `docs/literature.md`, `docs/data_card.md`, `docs/proposal.md`) and upload initial files to Google Drive.
* **Experiment Phase:** Implement the automated Python benchmark runner (`src/benchmark_runner.py`), run trials across both maps, and export raw metrics to CSV.
* **Analysis & Final Deliverable:** Generate comparison plots (latency, CPU/RAM distributions, trajectory overlays) and finalize the report, slides, and research poster.
