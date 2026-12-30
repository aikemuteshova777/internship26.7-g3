# Benchmarking ROS 2 Nav2 planner–controller pairs in Gazebo: results and discussion

Aike Muteshova (I33), track G3. Mentor: Tauheed Khan.

## Background and question

A mobile robot that drives by itself needs two programs that work together. A global planner computes a route on a map known in advance. A local controller follows that route, turns it into wheel commands and reacts to what the laser scanner sees. ROS 2 Nav2 offers several of each, and the choice affects whether the robot arrives, how long it takes and how much computing it needs. This matters on small computers such as the Raspberry Pi 4. The question here is: how do the planners NavFn and Smac Planner 2D, combined with the controllers DWB and Regulated Pure Pursuit (RPP), compare in success, time, path length, distance to objects and load?

## Method

All drives were run in the Gazebo Classic 11 simulator with ROS 2 Humble and a TurtleBot3 Burger, inside a Docker container on a 2-core x86 cloud machine. Two maps were used: the small arena `turtlebot3_world` with nine pillars and the multi-room `turtlebot3_house`. Each map had two fixed start–goal routes. Every pair was tested with two parameter profiles: a default one and a tuned one with a lower controller frequency and fewer updates of the local map (and fewer sampled motions for DWB). Each configuration was repeated five times, without and with a cylinder of 0.1 m radius that is absent from the map. This gives 320 drives. A further 80 drives on the small map were limited to one CPU core. Before every drive the simulator and Nav2 were started again, so each drive began from the same state.

A drive counts as successful if Nav2 reports that the goal was reached within 120 s. Time to goal is simulation time. Path length comes from odometry. The closest distance is the smallest lidar reading during the drive. CPU load is the sum over the Nav2 processes, in percent of one core; memory is their peak resident size. Success rates were compared with Fisher's exact test. Other measures were compared with the Wilcoxon signed-rank test on drives that differ only in the factor under study. No correction for multiple comparisons was applied.

## Results

| Pair | Goals reached | CPU, % of a core | Small map, s | Small map + obstacle, s | House, s | House + obstacle, s |
|---|---|---|---|---|---|---|
| NavFn + DWB | 66/80 | 41.4 | 24.4 | 28.2 | 40.4 | 43.0 |
| NavFn + RPP | 76/80 | 37.1 | 23.6 | 25.2 | 37.6 | 43.2 |
| Smac2D + DWB | 73/80 | 41.8 | 22.3 | 23.1 | 40.1 | 41.0 |
| Smac2D + RPP | 67/80 | 37.1 | 22.2 | 22.8 | 36.0 | 68.1 |

The pairs reached the goal in 282 of 320 drives. By controller, DWB succeeded in 139 of 160 drives and RPP in 143 of 160 (p = 0.6); by planner, NavFn in 142 and Smac 2D in 140. Taken over all drives, neither difference is statistically significant.

The obstacle matters much more than the choice of algorithm. Without it the robot reached the goal in 157 of 160 drives, with it in 125 of 160 (p < 0.001). Most of these failures are on route 2 of the house (13 of 40 goals; route 1: 37 of 40), where the obstacle stands in a narrow part of the way. With the obstacle in the house the pairs reached the goal, out of 20 drives each: NavFn + RPP 17, Smac2D + DWB 15, NavFn + DWB 11, Smac2D + RPP 7. This comparison of single pairs was made after seeing the data and rests on one obstacle position per route.

CPU load separates the controllers clearly. Averaged over all drives, RPP used 37.1 % of one core and DWB 41.6 % (p < 0.001 on each map). The planner had no visible effect on CPU load (39.3 % and 39.4 %). The tuned profile lowered the load from 40.91 % to 37.48 % on the small map and from 41.03 % to 37.99 % in the house, without a change in success that could be distinguished from chance. Peak memory stayed near 437 MB for every pair.

Smac 2D produced shorter paths than NavFn: 4.02 against 4.38 m on the small map and 7.74 against 7.91 m in the house (paired means). On the small map travel time followed: 24.23 against 26.75 s. In the house the shorter paths did not save time (41.3 s for Smac 2D, 39.68 s for NavFn).

On the small map: with the obstacle the robot took longer (23.1 → 25.0 s) and came closer to objects (0.33 → 0.14 m); goals reached 80/80 → 75/80. In the house: with the obstacle the robot took longer (39.0 → 42.8 s) and came closer to objects (0.40 → 0.15 m); goals reached 77/80 → 50/80.

Limiting the container to one CPU core changed nothing that matters on the small map: 80 of 80 goals, median time 23.1 s against 23.1 s with two cores.

## Failed drives

| Map | Obstacle | Route | Pair | Failed drives | Most frequent finding in the logs |
|---|---|---|---|---|---|
| house | no | 2 | NavFn + DWB | 1 | the robot did not move forward enough (progress check) |
| house | no | 2 | Smac2D + DWB | 2 | DWB found no collision-free motion; the planner could not find a path |
| house | yes | 1 | Smac2D + RPP | 3 | RPP stopped because it predicted a collision |
| house | yes | 2 | NavFn + DWB | 9 | the robot did not move forward enough (progress check) |
| house | yes | 2 | NavFn + RPP | 3 | RPP stopped because it predicted a collision |
| house | yes | 2 | Smac2D + DWB | 5 | DWB found no collision-free motion; the planner could not find a path |
| house | yes | 2 | Smac2D + RPP | 10 | RPP stopped because it predicted a collision |
| small | yes | 1 | NavFn + DWB | 1 | DWB found no collision-free motion |
| small | yes | 1 | NavFn + RPP | 1 | cannot be determined: this log was overwritten by the animation drives |
| small | yes | 2 | NavFn + DWB | 3 | cannot be determined: this log was overwritten by the animation drives |

Route is the route number. The last column summarises messages in the drive logs; it describes what happened, not a proven root cause. Every failed drive is listed in `results/real/FAILED_DRIVES.md`.

## Discussion

The most dependable difference found is the processor load of the controller. DWB samples many candidate motions and scores each one, whereas RPP follows a point on the planned path, so a lower load for RPP is what one would expect. The gap of a few percent of one core is small on this machine but may matter more on a slower processor; this study did not test that. The one-core limit shows that Nav2 had spare capacity here, so it says nothing about a Raspberry Pi, whose cores are considerably weaker.

Without the obstacle success is high for all pairs. The differences appear where the robot has to get past something that is not on the map in a narrow place. There the combination mattered, not the planner or the controller alone: NavFn with RPP did well and Smac 2D with RPP did badly. The logs show RPP stopping because it predicted a collision, but the reason for the difference was not investigated. More obstacle positions would be needed to tell whether it is general.

Practical choice from these data: NavFn + RPP (lowest processor load together with Smac 2D + RPP, and the most goals reached: 76/80). Smac 2D + RPP gives shorter paths but reached the goal in 67/80. This is a starting point for tests on real hardware, not a proven result for it.

## Limitations

- Everything was measured in the Gazebo simulator. No physical robot was used.
- Raspberry Pi 4 deployment is not verified on device: no board was available. All timings, CPU and memory values come from a 2-core x86 cloud machine and cannot be transferred to a Pi.
- Two routes per map and five repeats per configuration; the simulator is not seeded.
- Contacts were not recorded. The lidar cannot measure closer than 0.12 m, so a closest distance of 0.12 m does not rule out touching.
- On route 2 of the small map Smac 2D takes another corridor and passes about 1.2 m from the obstacle, so there the obstacle does not test it.
- The house map was built from the collision shapes of the Gazebo model (4 mesh shapes were skipped).
- Only static obstacles; moving obstacles were not tested.
- One obstacle position per route. The result in the house depends strongly on it: route 1 and route 2 differ greatly, so other positions could give other numbers.

## Next steps

- Run the same scripts on a Raspberry Pi 4.
- Add contact detection and moving obstacles.
- More routes and repeats.

## References

1. Macenski et al., 2020. The Marathon 2: A Navigation System. IROS.
2. Macenski et al., 2022. Robot Operating System 2: Design, architecture, and uses in the wild. Science Robotics.
3. Macenski et al., 2023. Regulated pure pursuit for robot path tracking. Autonomous Robots 47.
4. Macenski et al., 2024. Open-source, cost-aware kinematically feasible planning for mobile and surface robotics. arXiv:2401.13078.
5. Fox, Burgard, Thrun, 1997. The dynamic window approach to collision avoidance. IEEE Robotics & Automation Magazine.
6. Coulter, 1992. Implementation of the pure pursuit path tracking algorithm. CMU technical report.
7. Hart, Nilsson, Raphael, 1968. A formal basis for the heuristic determination of minimum cost paths. IEEE Trans. SSC.
8. Koenig, Likhachev, 2002. D* Lite. AAAI.
9. Rosmann, Hoffmann, Bertram, 2017. Kinodynamic trajectory optimization and control for car-like robots. IROS.
10. Maruyama, Kato, Azumi, 2016. Exploring the performance of ROS2. EMSOFT.
11. Puck et al., 2021. Performance evaluation of real-time ROS2 robotic control in a time-synchronized distributed network. IEEE CASE.
12. Zheng, 2017. ROS navigation tuning guide. arXiv:1706.09068.
13. Lu, Hershberger, Smart, 2014. Layered costmaps for context-sensitive navigation. IROS.
14. Koenig, Howard, 2004. Design and use paradigms for Gazebo, an open-source multi-robot simulator. IROS.
15. Marder-Eppstein, Berger, Foote, Gerkey, Konolige, 2010. The Office Marathon: Robust navigation in an indoor office environment. ICRA.
16. Fox, 2003. Adapting the sample size in particle filters through KLD-sampling. International Journal of Robotics Research 22.
17. Perille, Truong, Xiao, Stone, 2020. Benchmarking metric ground navigation. SSRR.
18. Macenski, Moore, Lu, Merzlyakov, Ferguson, 2023. From the desks of ROS maintainers: A survey of modern and capable mobile robotics algorithms in the robot operating system 2. Robotics and Autonomous Systems.
