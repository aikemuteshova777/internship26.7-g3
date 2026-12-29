# Data card
**Author:** Aike Muteshova (I33). **Updated:** 2026-12-29.

Data are produced by closed-loop simulation: ROS 2 Humble, Nav2, Gazebo Classic 11, TurtleBot3 Burger (radius 0.105 m, lidar range 0.12-3.5 m), map turtlebot3_world, AMCL localisation. Host: 2-core x86 GitHub Codespace with Docker. No physical robot, no Raspberry Pi 4.

## Files
- `results/real/main1_raw.csv` - 80 drives, mapped world
- `results/real/main2_raw.csv` - 80 drives, extra unmapped static cylinder

## Columns
map, route, planner, controller, profile, condition, cpus, trial, status, success, time_to_goal_sec, path_length_m, min_obstacle_dist_m, mean_cpu_percent, peak_ram_mb, planner_plugin, controller_plugin

## Known limits
`min_obstacle_dist_m` cannot go below about 0.12 m (sensor minimum). Contacts are not detected. `success` is the result reported by Nav2.
