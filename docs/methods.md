# Methods

Aike Muteshova (I33), track G3.

## Environment
Gazebo Classic 11, ROS 2 Humble, Nav2, TurtleBot3 Burger (lidar 0.12–3.5 m), Docker on a 2-core x86 cloud machine. Simulation only.

## Design
| Factor | Levels |
|---|---|
| Global planner | NavFn, Smac Planner 2D |
| Local controller | DWB, Regulated Pure Pursuit |
| Profile | default, tuned |
| Map | turtlebot3_world, turtlebot3_house |
| Routes | 2 per map |
| Obstacle | none, unmapped static cylinder |
| Repeats | 5 (the simulator is not seeded) |

320 drives, plus 80 drives on the small map with a one-core limit.

## Parameters
- Base: the nav2_params.yaml shipped with Nav2 Humble; robot radius 0.105 m.
- DWB: max_vel_x 0.22 m/s, max_vel_theta 1.0 rad/s, sim_time 1.7 s.
- RPP: desired_linear_vel 0.22 m/s, lookahead 0.6 m (0.3–0.9), velocity-scaled lookahead and regulated speed on.
- Tuned profile: controller_frequency 10 Hz, local costmap update 3 Hz and publish 1 Hz; DWB additionally vx_samples 10, vtheta_samples 15.
- Exact files: results/real/params/.

## Procedure
For every drive Gazebo and Nav2 are started afresh, the robot is placed at the route start, the initial pose is given to AMCL and one goal is sent. A drive is stopped after 120 s of simulation time.

## Measures and statistics
Success, time to goal, path length, closest lidar reading, CPU and memory of the Nav2 processes. Fisher's exact test for success; Wilcoxon signed-rank test on matched drives for the other measures; no multiple-comparison correction.

## Limitations
- Everything was measured in the Gazebo simulator. No physical robot was used.
- Raspberry Pi 4 deployment is not verified on device: no board was available. All timings, CPU and memory values come from a 2-core x86 cloud machine and cannot be transferred to a Pi.
- Two routes per map and five repeats per configuration; the simulator is not seeded.
- Contacts were not recorded. The lidar cannot measure closer than 0.12 m, so a closest distance of 0.12 m does not rule out touching.
- On route 2 of the small map Smac 2D takes another corridor and passes about 1.2 m from the obstacle, so there the obstacle does not test it.
- The house map was built from the collision shapes of the Gazebo model (4 mesh shapes were skipped).
- Only static obstacles; moving obstacles were not tested.
- One obstacle position per route. The result in the house depends strongly on it: route 1 and route 2 differ greatly, so other positions could give other numbers.
