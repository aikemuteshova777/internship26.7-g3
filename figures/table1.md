# Table 1: measured Nav2 results (Gazebo simulation, 2-core x86 cloud machine, not a Raspberry Pi 4)

20 drives per row (2 routes x 2 parameter profiles x 5 repeats). Time, path and distance are medians of successful drives.

| Map | Obstacle | Pair | Reached | Time, s | Path, m | Min lidar dist, m | CPU, % of a core | RAM, MB |
|---|---|---|---|---|---|---|---|---|
| world | no | NavFn+DWB | 20/20 | 24.4 | 4.34 | 0.331 | 41.2 | 443 |
| world | no | NavFn+RPP | 20/20 | 23.6 | 4.35 | 0.343 | 36.8 | 439 |
| world | no | Smac2D+DWB | 20/20 | 22.3 | 3.91 | 0.212 | 40.9 | 435 |
| world | no | Smac2D+RPP | 20/20 | 22.2 | 3.92 | 0.234 | 36.4 | 432 |
| world | yes | NavFn+DWB | 16/20 | 28.2 | 4.45 | 0.126 | 41.4 | 443 |
| world | yes | NavFn+RPP | 19/20 | 25.2 | 4.36 | 0.148 | 37.2 | 439 |
| world | yes | Smac2D+DWB | 20/20 | 23.1 | 4.08 | 0.181 | 42.6 | 434 |
| world | yes | Smac2D+RPP | 20/20 | 22.8 | 4.07 | 0.188 | 37.0 | 432 |
| house | no | NavFn+DWB | 19/20 | 40.4 | 8.11 | 0.412 | 40.9 | 436 |
| house | no | NavFn+RPP | 20/20 | 37.6 | 7.65 | 0.4 | 36.9 | 433 |
| house | no | Smac2D+DWB | 18/20 | 40.1 | 7.96 | 0.382 | 41.5 | 438 |
| house | no | Smac2D+RPP | 20/20 | 36.0 | 7.37 | 0.401 | 36.5 | 433 |
| house | yes | NavFn+DWB | 11/20 | 43.0 | 8.44 | 0.163 | 42.1 | 440 |
| house | yes | NavFn+RPP | 17/20 | 43.2 | 8.58 | 0.166 | 37.6 | 436 |
| house | yes | Smac2D+DWB | 15/20 | 41.0 | 8.06 | 0.133 | 42.4 | 440 |
| house | yes | Smac2D+RPP | 7/20 | 68.1 | 9.05 | 0.144 | 38.2 | 437 |
