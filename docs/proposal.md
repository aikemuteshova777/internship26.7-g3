# Research proposal: Nav2 planner–controller pairs for small mobile robots

**Author:** Aike Muteshova (I33), track G3. First version 11 December 2026, updated 30 December 2026.

## Problem
Small robots run navigation on modest computers such as the Raspberry Pi 4. Nav2 offers several planners and controllers, and a poor choice costs reliability or computing time.

## Questions
1. How do NavFn and Smac Planner 2D with DWB and Regulated Pure Pursuit differ in success, path length, time and distance to objects?
2. What CPU and memory load does each pair cause?
3. Which pair is the best candidate for a small computer?

## Method
Gazebo simulation of a TurtleBot3 Burger on `turtlebot3_world` and `turtlebot3_house`, four pairs, two parameter profiles, two routes per map, five repeats, without and with an unmapped obstacle. Details: `data_card.md`, `methods_v1.pdf`.

## Scope change
Deployment on a Raspberry Pi 4 was planned but not done: no board was available, so it is not verified on device. A one-core limit on the x86 machine was measured instead; it is not an emulation of a Pi.
