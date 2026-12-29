# Research proposal: Nav2 planner-controller benchmarking
**Author:** Aike Muteshova (I33). **Track:** G3. **Revised:** 2026-12-29.

## Motivation
Small mobile robots run on limited computers, so the choice of Nav2 planner and controller affects both reliability and load. Raspberry Pi 4 is the motivating target; it was not available for measurements.

## Questions
1. How do NavFn / Smac 2D and DWB / RPP affect success, time, path length and clearance?
2. How much CPU and RAM do the four pairs use?
3. What changes when an obstacle is missing from the map?

## Method
See `methods_v1.pdf`: 4 pairs x 2 profiles x 2 routes x 5 repeats x 2 conditions = 160 drives on turtlebot3_world.

## Not done (future work)
Real Raspberry Pi 4, CPU quotas, the turtlebot3_house map, moving obstacles, contact detection.
