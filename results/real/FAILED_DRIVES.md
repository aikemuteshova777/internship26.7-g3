# Failed drives (Gazebo simulation)

| Map | Obstacle | Route | Pair | Profile | Result | What the log shows |
|---|---|---|---|---|---|---|
| small | yes | 1 | NavFn + RPP | tuned | FAILED | cannot be determined: this log was overwritten by the animation drives |
| small | yes | 2 | NavFn + DWB | tuned | TIMEOUT | cannot be determined: this log was overwritten by the animation drives |
| small | yes | 1 | NavFn + DWB | default | FAILED | DWB found no collision-free motion |
| small | yes | 2 | NavFn + DWB | default | TIMEOUT | the robot did not move forward enough (progress check) |
| small | yes | 2 | NavFn + DWB | tuned | FAILED | DWB found no collision-free motion |
| house | no | 2 | NavFn + DWB | default | TIMEOUT | the robot did not move forward enough (progress check) |
| house | no | 2 | Smac2D + DWB | tuned | FAILED | DWB found no collision-free motion; the planner could not find a path |
| house | no | 2 | Smac2D + DWB | tuned | FAILED | DWB found no collision-free motion; the robot stood so close to an obstacle that no path could be planned |
| house | yes | 1 | Smac2D + RPP | default | FAILED | RPP stopped because it predicted a collision |
| house | yes | 1 | Smac2D + RPP | tuned | FAILED | RPP stopped because it predicted a collision; the robot stood so close to an obstacle that no path could be planned |
| house | yes | 2 | NavFn + DWB | default | TIMEOUT | the robot did not move forward enough (progress check) |
| house | yes | 2 | NavFn + DWB | tuned | TIMEOUT | the robot did not move forward enough (progress check) |
| house | yes | 2 | Smac2D + DWB | tuned | FAILED | DWB found no collision-free motion; the robot stood so close to an obstacle that no path could be planned |
| house | yes | 2 | Smac2D + RPP | tuned | FAILED | RPP stopped because it predicted a collision |
| house | yes | 2 | NavFn + DWB | default | TIMEOUT | the robot did not move forward enough (progress check) |
| house | yes | 2 | Smac2D + RPP | default | FAILED | RPP stopped because it predicted a collision |
| house | yes | 2 | Smac2D + DWB | default | FAILED | DWB found no collision-free motion; the planner could not find a path |
| house | yes | 2 | Smac2D + DWB | tuned | FAILED | DWB found no collision-free motion; the planner could not find a path |
| house | yes | 2 | Smac2D + RPP | default | FAILED | RPP stopped because it predicted a collision; the robot stood so close to an obstacle that no path could be planned |
| house | yes | 2 | Smac2D + RPP | tuned | FAILED | RPP stopped because it predicted a collision |
| house | yes | 2 | NavFn + DWB | default | FAILED | DWB found no collision-free motion |
| house | yes | 2 | NavFn + DWB | tuned | TIMEOUT | the robot did not move forward enough (progress check) |
| house | yes | 2 | Smac2D + RPP | default | FAILED | RPP stopped because it predicted a collision |
| house | yes | 2 | Smac2D + RPP | tuned | FAILED | RPP stopped because it predicted a collision |
| house | yes | 2 | NavFn + DWB | default | TIMEOUT | the robot did not move forward enough (progress check) |
| house | yes | 2 | NavFn + DWB | tuned | TIMEOUT | the planner could not find a path; the robot did not move forward enough (progress check) |
| house | yes | 2 | NavFn + RPP | default | FAILED | RPP stopped because it predicted a collision |
| house | yes | 2 | NavFn + RPP | tuned | FAILED | RPP stopped because it predicted a collision |
| house | yes | 2 | Smac2D + DWB | default | FAILED | DWB found no collision-free motion; the planner could not find a path |
| house | yes | 2 | Smac2D + RPP | default | FAILED | RPP stopped because it predicted a collision |
| house | yes | 2 | Smac2D + RPP | tuned | FAILED | RPP stopped because it predicted a collision |
| house | yes | 1 | Smac2D + RPP | tuned | FAILED | RPP stopped because it predicted a collision |
| house | yes | 2 | NavFn + DWB | default | FAILED | DWB found no collision-free motion; the robot did not move forward enough (progress check) |
| house | yes | 2 | NavFn + DWB | tuned | TIMEOUT | the robot did not move forward enough (progress check) |
| house | yes | 2 | NavFn + RPP | default | FAILED | RPP stopped because it predicted a collision |
| house | yes | 2 | Smac2D + DWB | tuned | FAILED | the robot stood so close to an obstacle that no path could be planned |
| house | yes | 2 | Smac2D + RPP | default | FAILED | RPP stopped because it predicted a collision |
| house | yes | 2 | Smac2D + RPP | tuned | FAILED | RPP stopped because it predicted a collision |
