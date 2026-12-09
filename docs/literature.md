# Literature Review: ROS 2 Nav2 Benchmarking on Resource-Constrained Hardware

**Task:** G3 — Benchmarking ROS 2 Nav2 navigation algorithms in Gazebo for Raspberry Pi 4 deployment  
**Student:** Aike Muteshova (ID: I33)  
**Date:** 2026-12-09  

## Summary Table of Key Sources

| # | Full Citation & Link | Publication Type | Nav2 Planners & Controllers Evaluated | Quantitative Metrics & Findings | Main Conclusion for Task G3 (Raspberry Pi 4) |
|---|---|---|---|---|---|
| 1 | Macenski, S., Moore, T., Lu, D. V., Merzlyakov, A., & Ferguson, M. (2023). *From the desks of ROS maintainers: A survey of modern & capable mobile robotics algorithms in the Robot Operating System 2*. Robotics and Autonomous Systems, 168, 104493. https://doi.org/10.1016/j.robot.2023.104493 | Peer-reviewed journal article | **Controllers:** DWB, Regulated Pure Pursuit (RPP), MPPI, Rotation Shim.<br>**Planners:** NavFn, Smac Planner variants. | First official Nav2-side comparative benchmark of core local controllers across static and obstacle-dense scenes. | DWB serves as a solid reactive baseline, whereas RPP is preferable when low lateral deviation and lower compute overhead are priorities. |
| 2 | Macenski, S., Singh, S., Martín, F., & Ginés, J. (2023). *Regulated pure pursuit for robot path tracking*. Autonomous Robots, 47(6), 685–694. https://doi.org/10.1007/s10514-023-10097-6 | Peer-reviewed journal article | **Controller:** Regulated Pure Pursuit (RPP) for non-holonomic mobile robots. | Evaluates cross-track path-tracking error and curvature-based velocity regulation on differential-drive platforms. | RPP's geometric formulation avoids expensive trajectory rollouts, making it computationally lightweight for embedded ARM CPUs. |
| 3 | Macenski, S., Booker, M., Wallace, J., & Fischer, T. (2025). *Open-source, cost-aware kinematically feasible planning for mobile and surface robotics*. arXiv:2401.13078. https://arxiv.org/abs/2401.13078 | Technical paper / Official Nav2 benchmark | **Planners:** Smac 2D-A*, Hybrid-A*, State Lattice vs. NavFn and SBPL ARA*. | Across 10,000 m² maps (10–20% obstacle density), feasible Smac planners averaged **39–42 ms** (~38% faster than NavFn) within 2.5% of optimal path length. | Smac 2D provides an optimal latency/path-quality trade-off for circular differential-drive robots without overloading a 4-core ARM processor. |
| 4 | Hübner, P., et al. (2023). *Impact of ROS 2 node composition in robotic systems*. arXiv:2305.09933. https://arxiv.org/abs/2305.09933 | Preprint (arXiv) | **Planner:** NavFn.<br>**Controller:** DWB.<br>**Platform:** Gazebo + Raspberry Pi 4 Model B. | Direct measurement of **CPU utilization (%)** and **RAM usage** on a quad-core Cortex-A72 (1.5 GHz) Raspberry Pi 4 during steady-state Gazebo navigation. | Confirms that `NavFn + DWB` runs on Raspberry Pi 4, while highlighting how ROS 2 execution and node composition directly impact CPU/RAM budgets. |
| 5 | Cañadas, F., et al. (2026). *ROSNavBench: An automated benchmarking framework for systematic planner–controller selection in mobile robotics*. Robotics, 15(10), 186. https://www.mdpi.com/2218-6581/15/10/186 | Peer-reviewed journal article | **Planners:** NavFn, Smac 2D, Theta*, State Lattice.<br>**Controllers:** DWB, RPP, MPPI, Graceful. | Automated evaluation of 24 planner–controller pairs comparing workstation vs. ARM SBC (Raspberry Pi 5, 8 GB RAM) compute overhead and kinematic performance. | Validates a reproducible methodology for benchmarking planner–controller pairs under embedded resource constraints. |

## Experimental Benchmark Matrix (Week 2 Plan)

Drawing directly from the literature above, the following 4 planner–controller combinations will be benchmarked in Gazebo under CPU/RAM constraints modeling a Raspberry Pi 4 Model B (4 cores @ 1.5 GHz, 4 GB RAM):

1. **`NavFn` + `DWB`** — Standard Nav2 baseline (verified deployable on Raspberry Pi 4 in [4], higher CPU usage due to DWB trajectory sampling).
2. **`NavFn` + `Regulated Pure Pursuit (RPP)`** — Lowest expected CPU/RAM footprint due to fast grid planning and geometric path tracking ([2], [3]).
3. **`SmacPlanner2D` + `DWB`** — Cost-aware global planning paired with reactive local trajectory rollouts (highest expected compute load).
4. **`SmacPlanner2D` + `Regulated Pure Pursuit (RPP)`** — Expected optimal balance between path optimality and embedded CPU/RAM efficiency ([1], [3]).
