# Data card: Nav2 benchmark drives

**Author:** Aike Muteshova (I33). **Collected:** 29–30 December 2026. **Source:** simulation (Gazebo Classic 11, ROS 2 Humble, TurtleBot3 Burger). No personal data, no physical robot.

## Machine
Docker container (`ros:humble-ros-base`) in a GitHub Codespace, 2-core x86, container limit 2 CPUs (1 CPU for the `cpu1` set). Not a Raspberry Pi 4.

## Maps, routes, obstacle (metres, map frame)

| Map | Route | Start | Goal | Obstacle (x, y) |
|---|---|---|---|---|
| turtlebot3_world | 1 | (-2.0, -0.5) | (1.8, 0.8) | (0.55, 0.55) |
| turtlebot3_world | 2 | (1.8, 0.8) | (-1.5, 1.2) | (0.55, 0.55) |
| turtlebot3_house | 1 | (-6.3, -2.5) | (-3.0, 3.0) | (-6.3, 0.51) |
| turtlebot3_house | 2 | (3.5, 2.5) | (6.2, -3.0) | (6.25, 0.17) |

The robot always starts with heading 0. The obstacle is a static cylinder, radius 0.1 m, height 0.4 m, spawned in the simulator and absent from the map. In the house it was placed on the path recorded in drives without it, at a point where a check on the map grid still finds a way past. On route 2 that place is narrow.

## Files in `results/real/`

| File | Drives | Content |
|---|---|---|
| main1_raw.csv | 80 | small map, no obstacle |
| main2_raw.csv | 80 | small map, obstacle |
| main1_house_raw.csv | 80 | house, no obstacle |
| main2_house_raw.csv | 80 | house, obstacle (one extra row STARTUP_FAIL: the simulator did not start, the drive was repeated) |
| main1_cpu1_raw.csv | 80 | small map, 1 CPU |
| main2_gif_raw.csv | 16 | small map, obstacle, recorded for animations |
| main1_house_trk_raw.csv | 16 | house, no obstacle, recorded to place the obstacle |
| superseded/ | 80 | house obstacle runs with the obstacle beside the path; not used |
| old_wrong_heading/ | 160 | first small-map round with a wrong start heading; not used |
| logs*/ | | one log per drive |

## Columns
| Column | Meaning |
|---|---|
| map, route, planner, controller, profile, condition | configuration |
| cpus | CPU limit of the container |
| trial | repeat number 1–5 (not a random seed) |
| status | OK, FAILED or TIMEOUT |
| success | 1 if the goal was reached within 120 s |
| time_to_goal_sec | simulation seconds |
| path_length_m | from /odom |
| min_obstacle_dist_m | smallest /scan reading; floor 0.12 m |
| mean_cpu_percent | Nav2 processes together, percent of one core, sampled every 0.5 s |
| peak_ram_mb | Nav2 processes together |
| planner_plugin, controller_plugin | read back from the running nodes |

## Limitations
- Everything was measured in the Gazebo simulator. No physical robot was used.
- Raspberry Pi 4 deployment is not verified on device: no board was available. All timings, CPU and memory values come from a 2-core x86 cloud machine and cannot be transferred to a Pi.
- Two routes per map and five repeats per configuration; the simulator is not seeded.
- Contacts were not recorded. The lidar cannot measure closer than 0.12 m, so a closest distance of 0.12 m does not rule out touching.
- On route 2 of the small map Smac 2D takes another corridor and passes about 1.2 m from the obstacle, so there the obstacle does not test it.
- The house map was built from the collision shapes of the Gazebo model (4 mesh shapes were skipped).
- Only static obstacles; moving obstacles were not tested.
- One obstacle position per route. The result in the house depends strongly on it: route 1 and route 2 differ greatly, so other positions could give other numbers.

## Earlier files
Files committed before 28 December came from an early calculation model. They are not drives, are not used in any conclusion and remain only in the git history. Six first trial drives of 10 December are kept in `results/archive_first_trials/`.
