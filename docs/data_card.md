# Simulation Environment & Dataset Card

- **Project:** Benchmarking ROS 2 Nav2 Planner-Controller Combinations for Raspberry Pi 4
- **Author:** Aike Muteshova (ID: I33)
- **Last Updated:** December 11, 2026

## 1. Overview
This project does not rely on a static pre-recorded dataset. Instead, trajectory, timing, obstacle clearance, and system resource logs are generated dynamically through closed-loop physics simulation in **Gazebo Classic 11** using **ROS 2 Humble** and the **Navigation2 (Nav2)** stack.

## 2. Software Stack & Execution Environment
- **Host / Container Runtime:** GitHub Codespaces (2 vCPU) running an isolated Docker container based on `ros:humble-ros-base` (**Ubuntu 22.04 LTS Jammy Jellyfish**).
- **Middleware:** ROS 2 Humble Hawksbill (`rmw_fastrtps_cpp`) with `use_sim_time:=True`.
- **Navigation Stack:** Nav2 (`ros-humble-navigation2`, `ros-humble-nav2-bringup`, `ros-humble-nav2-simple-commander`).
- **Simulator & Visualization:** Gazebo Classic 11 (`gzserver` headless physics + `ros-humble-turtlebot3-gazebo`) with virtual display streaming (`Xvfb` + `x11vnc` + `noVNC` on port `6080`) for live RViz2 inspection.
- **Automation & Telemetry:** Python 3.10, `rclpy`, `nav2_simple_commander`, `psutil`, `pandas`, `matplotlib`.

## 3. Robot Platform & Sensors
- **Robot Model:** TurtleBot3 Burger (differential drive, `TURTLEBOT3_MODEL=burger`).
- **Footprint / Radius:** ~0.105 m collision radius (0.138 m × 0.178 m base footprint).
- **Primary Sensor:** 360-degree 2D Laser Scanner (`/scan`, `sensor_msgs/LaserScan`, 360 samples per scan, range 0.12 m to 3.5 m, `SensorDataQoS`).
- **Localization & Odometry:** Wheel odometry (`/odom`) fused with AMCL (`nav2_amcl`) on pre-built 2D occupancy grid maps (`/map`, 0.05 m/pixel resolution).

## 4. Simulation Maps (Environments)
1. **`turtlebot3_world` (Baseline Obstacle Field):**
   - **Geometry:** Hexagonal walled arena containing 9 evenly spaced cylindrical pillars.
   - **Purpose:** Measures baseline path length, turning behavior, and planning efficiency in a symmetric, medium-density obstacle layout.
2. **`turtlebot3_house` (Complex Indoor Floor Plan):**
   - **Geometry:** Multi-room residential layout with narrow doorways, corridors, tables, and chairs.
   - **Purpose:** Stress-tests local controllers (`DWB` vs. `RPP`) in tight passages where costmap inflation and curvature speed regulation are critical.

## 5. Target Hardware Profile (Raspberry Pi 4 Model B)
To make simulation benchmarks transferable to embedded hardware, experiments model the resource envelope of a **Raspberry Pi 4 Model B**:
- **Processor:** Broadcom BCM2711, Quad-core Cortex-A72 (ARM v8) 64-bit SoC @ 1.5 GHz
- **Memory:** 4 GB LPDDR4-3200 SDRAM
- **Emulation Method:** Running inside a 2-vCPU cloud container naturally bounds available compute headroom compared to desktop workstations; additional CPU quota throttling (`unthrottled` vs. `throttled` modes) isolates planner/controller bottlenecks under embedded load.

## 6. Generated Output Schema (CSV Logs)
Each automated trial logs one summary row to CSV files in `results/` (`results/baseline.csv`, `results/final_benchmark.csv`, `results/benchmark_runs.csv`) with the exact schema below:
- `run_id`: Sequential trial identifier within the batch
- `timestamp`: ISO-8601 timestamp when the trial completed
- `map_name`: Simulation map identifier (`turtlebot3_world` or `turtlebot3_house`)
- `route_id`: Predefined start-goal waypoint pair identifier (e.g., `world_route_1`)
- `planner`: Global planner plugin label (`NavFn` or `Smac2D`)
- `controller`: Local controller plugin label (`DWB` or `RPP`)
- `cpu_limit_mode`: Compute regime label (`unthrottled` or `throttled`)
- `success`: Binary goal completion flag (`1` = `SUCCEEDED`, `0` = `FAILED` / `ABORTED` / `TIMEOUT`)
- `time_to_goal_sec`: Total navigation duration from goal dispatch to completion (seconds)
- `path_length_m`: Integrated Euclidean trajectory distance traveled via `/odom` (meters)
- `min_obstacle_dist_m`: Minimum valid obstacle distance recorded via `/scan` during the run (meters; `-1.0` if sensor QoS unavailable)
- `mean_cpu_percent`: Average process CPU utilization (%) sampled during navigation
- `peak_ram_mb`: Maximum resident set size (MB) recorded during the run
