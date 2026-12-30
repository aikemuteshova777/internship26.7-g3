# Results (Gazebo simulation, 30 December 2026)

- The Regulated Pure Pursuit (RPP) controller needs less processor time than DWB: 37.1 % against 41.6 % of one core, on both maps (p < 0.001).
- Without the unexpected obstacle the robot almost always arrives (157 of 160 drives). With it, 125 of 160 (p < 0.001); most failures are on route 2 of the house, where the obstacle stands in a narrow part (13 of 40).
- With the obstacle in the house the pairs differ (goals out of 20): NavFn + RPP 17, Smac2D + DWB 15, NavFn + DWB 11, Smac2D + RPP 7.
- Smac 2D plans shorter paths than NavFn: 4.02 against 4.38 m on the small map, 7.74 against 7.91 m in the house.
- Small map: with the obstacle the robot took longer (23.1 → 25.0 s) and came closer to objects (0.33 → 0.14 m); goals reached 80/80 → 75/80.
- House: with the obstacle the robot took longer (39.0 → 42.8 s) and came closer to objects (0.40 → 0.15 m); goals reached 77/80 → 50/80.

| Pair | Goals reached | CPU, % of a core | Small map, s | Small map + obstacle, s | House, s | House + obstacle, s |
|---|---|---|---|---|---|---|
| NavFn + DWB | 66/80 | 41.4 | 24.4 | 28.2 | 40.4 | 43.0 |
| NavFn + RPP | 76/80 | 37.1 | 23.6 | 25.2 | 37.6 | 43.2 |
| Smac2D + DWB | 73/80 | 41.8 | 22.3 | 23.1 | 40.1 | 41.0 |
| Smac2D + RPP | 67/80 | 37.1 | 22.2 | 22.8 | 36.0 | 68.1 |

Full table: `../../figures/table1.md`. Columns and limitations: `../../docs/data_card.md`.
