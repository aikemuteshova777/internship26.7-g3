# G3: ROS 2 Nav2 Benchmarking in Gazebo with Raspberry Pi 4 Deployment
**Intern:** Aike Muteshova (I33)  
**Track:** G — Embedded IoT, Robotics & Federated Edge  
**Mentor:** Tauheed Khan  

## Question
Which combination of ROS 2 Nav2 global planners (`NavFn`, `SmacPlanner2D`) and local controllers (`DWB`, `Regulated Pure Pursuit`) achieves the highest navigation success rate and path efficiency under Raspberry Pi 4 (4-core ARM, 4 GB RAM) hardware resource constraints?

## Structure
- `docs/literature.md` — Literature review (5+ papers on Nav2 planners/controllers and RPi 4 constraints).
- `docs/proposal.md` — 1-page research proposal and RPi 4 `cgroups` emulation methodology.
- `configs/` — Nav2 YAML parameter files (default vs. RPi 4-tuned).
- `scripts/` — Automated Python (`rclpy`) benchmark runner and CPU/RAM telemetry logger.
- `results/` — Raw CSV benchmark metrics and generated performance plots.
