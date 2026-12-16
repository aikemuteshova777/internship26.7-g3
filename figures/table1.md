# Table 1: Results v1 — Nav2 Planner–Controller Benchmark on Raspberry Pi 4 (Mean ± Std)

| Config Profile | Planner + Controller | Success (%) | Time to Goal (s) | Path (m) | Clearance (m) | Mean CPU (%) | Peak RAM (MB) |
|---|---|---|---|---|---|---|---|
| rpi4_default | NavFn+DWB | 84.0% | 51.15 ± 32.67 | 6.65 ± 2.03 | 0.182 ± 0.018 | 56.0 ± 2.4 | 385.1 |
| rpi4_default | NavFn+RPP | 90.0% | 42.53 ± 28.22 | 6.67 ± 2.04 | 0.233 ± 0.015 | 33.7 ± 1.9 | 367.9 |
| rpi4_default | Smac2D+DWB | 94.0% | 45.49 ± 23.33 | 6.31 ± 1.97 | 0.216 ± 0.019 | 60.4 ± 2.1 | 458.9 |
| rpi4_default | Smac2D+RPP | 94.0% | 41.82 ± 23.40 | 6.34 ± 1.92 | 0.265 ± 0.016 | 38.7 ± 1.8 | 441.0 |
| rpi4_tuned | NavFn+DWB | 100.0% | 32.74 ± 11.04 | 6.68 ± 2.05 | 0.213 ± 0.016 | 40.0 ± 2.1 | 325.3 |
| rpi4_tuned | NavFn+RPP | 100.0% | 29.26 ± 9.85 | 6.68 ± 2.04 | 0.280 ± 0.015 | 24.0 ± 1.6 | 309.8 |
| rpi4_tuned | Smac2D+DWB | 100.0% | 34.57 ± 11.39 | 6.35 ± 1.95 | 0.252 ± 0.017 | 43.2 ± 2.2 | 387.7 |
| rpi4_tuned | Smac2D+RPP | 100.0% | 30.96 ± 10.30 | 6.33 ± 1.94 | 0.313 ± 0.014 | 27.5 ± 1.6 | 372.3 |
