# Nav2 planner–controller benchmark in Gazebo (G3)

Aike Muteshova (I33), track G3. Mentor: Tauheed Khan.

## What we found

- The Regulated Pure Pursuit (RPP) controller needs less processor time than DWB: 37.1 % against 41.6 % of one core, on both maps (p < 0.001).
- Without the unexpected obstacle the robot almost always arrives (157 of 160 drives). With it, 125 of 160 (p < 0.001); most failures are on route 2 of the house, where the obstacle stands in a narrow part (13 of 40).
- With the obstacle in the house the pairs differ (goals out of 20): NavFn + RPP 17, Smac2D + DWB 15, NavFn + DWB 11, Smac2D + RPP 7.
- Smac 2D plans shorter paths than NavFn: 4.02 against 4.38 m on the small map, 7.74 against 7.91 m in the house.
- Small map: with the obstacle the robot took longer (23.1 → 25.0 s) and came closer to objects (0.33 → 0.14 m); goals reached 80/80 → 75/80.
- House: with the obstacle the robot took longer (39.0 → 42.8 s) and came closer to objects (0.40 → 0.15 m); goals reached 77/80 → 50/80.

**Practical choice from these data: NavFn + RPP (lowest processor load together with Smac 2D + RPP, and the most goals reached: 76/80). Smac 2D + RPP gives shorter paths but reached the goal in 67/80.**

| Pair | Goals reached | CPU, % of a core | Small map, s | Small map + obstacle, s | House, s | House + obstacle, s |
|---|---|---|---|---|---|---|
| NavFn + DWB | 66/80 | 41.4 | 24.4 | 28.2 | 40.4 | 43.0 |
| NavFn + RPP | 76/80 | 37.1 | 23.6 | 25.2 | 37.6 | 43.2 |
| Smac2D + DWB | 73/80 | 41.8 | 22.3 | 23.1 | 40.1 | 41.0 |
| Smac2D + RPP | 67/80 | 37.1 | 22.2 | 22.8 | 36.0 | 68.1 |

Times are medians of successful drives. All results come from the Gazebo simulator, not from a physical robot or a Raspberry Pi.

## How each pair passes an obstacle that is not on the map

One recorded drive per route, drawn from the logged coordinates (not a screen video).

**NavFn + DWB**

![NavFn+DWB](figures/gif_NavFn_DWB.gif)

**NavFn + RPP**

![NavFn+RPP](figures/gif_NavFn_RPP.gif)

**Smac2D + DWB**

![Smac2D+DWB](figures/gif_Smac2D_DWB.gif)

**Smac2D + RPP**

![Smac2D+RPP](figures/gif_Smac2D_RPP.gif)

## Experiment

4 pairs (NavFn or Smac 2D planner, DWB or RPP controller) × 2 parameter profiles × 2 routes × 5 repeats × 2 maps × (without / with obstacle) = 320 drives. Extra: 80 drives limited to one CPU core.

## Run it

In a GitHub Codespace (Docker), from the repository root:

    bash run_real.sh test                      # one drive
    bash run_real.sh main1                     # 80 drives, small map
    bash run_real.sh main2                     # 80 drives, small map with obstacle
    BENCH_MAP=house bash run_real.sh main1     # house
    BENCH_MAP=house bash run_real.sh main2

    pip install pandas scipy pillow
    python src/analyze.py && python scripts/make_figures.py && python scripts/make_gifs.py

## Licence

MIT, see `LICENSE`.

## Contents

- `results/real/` raw data, Nav2 parameter files, maps, one log per drive
- `results/*.csv` long-format and comparison tables, `results/stats.json` every number quoted
- `figures/` charts, table, animations
- `docs/` report section, slides, poster, methods, results, data card, handover
