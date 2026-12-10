# Simulation Environment & Dataset Card

**Project:** Benchmarking ROS 2 Nav2 Planner-Controller Combinations for Raspberry Pi 4  
**Author:** Aike Muteshova (ID: I33)  
**Last Updated:** December 10, 2026  

## 1. Overview
This project does not rely on a static pre-recorded dataset. Instead, trajectory, timing, and resource-usage logs are generated dynamically through closed-loop physics simulation in Gazebo Classic 11 using ROS 2 Humble and the Navigation2 (Nav2) stack.

## 2. Software Stack
* **OS:** Ubuntu 22.04 LTS (Jammy Jellyfish)
* **Middleware:** ROS 2 Humble Hawksbill (`rmw_fastrtps_cpp`)
* **Navigation Stack:** Nav2 (`ros-humble-navigation2`, `ros-humble-nav2-bringup`)
* **Simulator:** Gazebo Classic 11 (`ros-humble-turtlebot3-gazebo`, headless mode `gui:=false` during batch runs)
* **Automation & Telemetry:** Python 3.10, `rclpy`, `nav2_simple_commander`, `psutil`

## 3. Robot Platform & Sensors
* **Robot Model:** TurtleBot3 Waffle (differential drive)
* **Footprint / Radius:** ~0.22 m collision radius
* **Primary Sensor:** 360-degree 2D Laser Scanner (`/scan`, `sensor_msgs/LaserScan`, 360 samples per scan, range 0.12 m to 3.5 m)
* **Localization & Odometry:** Wheel odometry (`/odom`) fused with AMCL (`nav2_amcl`) on pre-built 2D occupancy grid maps (`/map`, 0.05 m/pixel resolution)

## 4. Simulation Maps (Environments)
1. **`turtlebot3_world` (Baseline Obstacle Field):**
   * **Geometry:** Hexagonal walled arena containing 9 evenly spaced cylindrical pillars.
   * **Purpose:** Measures baseline path length, turning behavior, and planning latency in a symmetric, medium-density obstacle layout.
2. **`turtlebot3_house` (Complex Indoor Floor Plan):**
   * **Geometry:** Multi-room residential layout with narrow doorways, corridors, tables, and chairs.
   * **Purpose:** Stress-tests local controllers (`DWB` vs. `RPP`) in tight passages where costmap inflation and speed regulation are critical.

## 5. Target Hardware Profile (Raspberry Pi 4 Model B)
To make simulation benchmarks transferable to embedded hardware, experiments model the resource envelope of a **Raspberry Pi 4 Model B**:
* **Processor:** Broadcom BCM2711, Quad-core Cortex-A72 (ARM v8) 64-bit SoC @ 1.5 GHz
* **Memory:** 4 GB LPDDR4-3200 SDRAM
* **Emulation Method:** During benchmark runs, Nav2 nodes are restricted to 4 cores (`taskset -c 0-3`) and throttled via CPU quota limits so planner latency and CPU saturation reflect real embedded bottlenecks.

## 6. Generated Output Schema (CSV Logs)
Each automated trial logs one summary row to `results/benchmark_runs.csv` with the following fields:
* `run_id`: Unique trial identifier
* `map_name`: `turtlebot3_world` or `turtlebot3_house`
* `planner`: `NavFn` or `Smac2D`
* `controller`: `DWB` or `RPP`
* `status`: `SUCCEEDED`, `ABORTED`, or `TIMEOUT`
* `time_to_goal_sec`: Total navigation duration in seconds
* `path_length_m`: Integrated Euclidean distance traveled in meters
* `mean_plan_latency_ms`: Average global planner computation time in milliseconds
* `mean_cpu_pct`: Average CPU utilization (%) of Nav2 servers
* `peak_ram_mb`: Maximum resident set size (MB) during the run
