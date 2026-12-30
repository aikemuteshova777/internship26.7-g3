# Week 3 plan: ablation and robustness, with outcomes

**Author:** Aike Muteshova. Plan written 21 December 2026; outcomes added 30 December 2026 from the measured drives.

| Hypothesis (as planned) | Outcome |
|---|---|
| H1: RPP is the main source of lower CPU load and larger clearance | CPU: supported (37.1 % against 41.6 % of a core). Clearance: at most a few centimetres of difference, not consistent across maps |
| H2: tightening the CPU quota hurts DWB pairs more than RPP pairs | Not supported for the tested limit: with 1 core instead of 2 all 80 drives succeeded for both controllers. The planned 35 % / 25 % quotas were not run |
| H3: the ranking is stable over repeats | Over all drives no ranking by planner or controller alone. Pair differences appear only with the obstacle in the house. The simulator is not seeded, so repeats are used instead of seeds |

| Ablation | Factor | Data |
|---|---|---|
| Profile | default / tuned | results/ablation_profile.csv |
| CPU limit | 2 / 1 cores | results/ablation_cpu_quota.csv |
| Obstacle | without / with | results/ablation_obstacle.csv |
