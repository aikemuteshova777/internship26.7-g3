# Table 1: measured Nav2 results (Gazebo, 2-core x86 cloud machine, not a Raspberry Pi 4)

| Condition | Planner+Controller, profile | Reached | Time, s | Path, m | Min dist, m | CPU, % | RAM, MB |
|---|---|---|---|---|---|---|---|
| static | NavFn+DWB default | 10/10 | 25.8 ± 9.4 | 4.61 | 0.297 | 47.7 | 444 |
| static | NavFn+DWB tuned | 10/10 | 31.5 ± 18.3 | 4.49 | 0.286 | 41.9 | 444 |
| static | NavFn+RPP default | 10/10 | 28.8 ± 11.6 | 4.84 | 0.324 | 40.4 | 442 |
| static | NavFn+RPP tuned | 10/10 | 31.5 ± 16.0 | 5.44 | 0.325 | 40.3 | 441 |
| static | Smac2D+DWB default | 9/10 | 33.2 ± 12.7 | 4.62 | 0.255 | 46.7 | 437 |
| static | Smac2D+DWB tuned | 10/10 | 35.0 ± 19.0 | 5.20 | 0.243 | 41.5 | 436 |
| static | Smac2D+RPP default | 10/10 | 33.0 ± 11.5 | 4.81 | 0.294 | 40.5 | 434 |
| static | Smac2D+RPP tuned | 9/10 | 33.0 ± 12.8 | 4.99 | 0.271 | 40.0 | 434 |
| unmapped_obstacle | NavFn+DWB default | 9/10 | 39.0 ± 22.0 | 4.71 | 0.156 | 48.0 | 445 |
| unmapped_obstacle | NavFn+DWB tuned | 10/10 | 37.9 ± 21.1 | 4.37 | 0.171 | 40.8 | 444 |
| unmapped_obstacle | NavFn+RPP default | 8/10 | 30.2 ± 6.7 | 4.94 | 0.200 | 41.1 | 442 |
| unmapped_obstacle | NavFn+RPP tuned | 8/10 | 38.3 ± 18.9 | 5.44 | 0.195 | 40.1 | 442 |
| unmapped_obstacle | Smac2D+DWB default | 8/10 | 37.0 ± 12.6 | 5.13 | 0.141 | 46.3 | 438 |
| unmapped_obstacle | Smac2D+DWB tuned | 8/10 | 36.7 ± 12.8 | 4.43 | 0.143 | 41.2 | 437 |
| unmapped_obstacle | Smac2D+RPP default | 8/10 | 47.2 ± 6.9 | 5.38 | 0.174 | 39.6 | 435 |
| unmapped_obstacle | Smac2D+RPP tuned | 9/10 | 38.0 ± 10.3 | 5.11 | 0.170 | 39.6 | 435 |
