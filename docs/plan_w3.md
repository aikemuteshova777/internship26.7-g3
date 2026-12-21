# Week 3 Plan: Ablation & Robustness Analysis (Track G3)

**Date:** 2026-12-21  
**Author:** Aike Muteshova  
**Goal:** Validate robustness and isolate the key factors behind the Week 2 gains (`rpi4_tuned` achieving 100% success rate and reduced CPU/RAM across all pairs).

---

## 1. Hypotheses

- **H1 (Controller / Recovery Ablation):** Under `rpi4_tuned`, the Regulated Pure Pursuit (`RPP`) controller is the primary driver of CPU reduction and obstacle clearance improvement compared to `DWB` (Week 2 showed `NavFn+RPP` at 24.0% CPU vs `NavFn+DWB` at 40.0% CPU, and `Smac2D+RPP` reaching 0.313 m clearance at 27.5% CPU).
- **H2 (CPU Quota Robustness):** Tightening the Raspberry Pi 4 CPU quota from 35% to 25% will disproportionately degrade `DWB`-based pairs (higher timeouts/lower clearance), while `RPP`-based pairs (`Smac2D+RPP`, `NavFn+RPP`) will maintain high success rates.
- **H3 (Multi-Seed Stability):** Across 5 independent random seeds, the performance ranking of `Smac2D+RPP` (tuned) remains statistically significant (Wilcoxon / paired t-test, p < 0.05) against the default baseline.

---

## 2. Ablation Matrix

| Experiment ID | Factor Varied | Values Tested | Fixed Settings |
| :--- | :--- | :--- | :--- |
| **A1_cpu_quota** | CPU Quota (%) | `35%`, `25%` | `rpi4_tuned`, 5 seeds, `turtlebot3_world` & `turtlebot3_house` |
| **A2_controller_param** | Lookahead / Control Freq | Baseline vs Tuned RPP params | `Smac2D+RPP`, `NavFn+RPP`, 5 seeds |
| **A3_multiseed** | Random Seeds | 5 seeds (`42, 123, 2024, 7, 99`) | All 4 planner-controller pairs, `rpi4_default` vs `rpi4_tuned` |

---

## 3. Schedule (Week 3: D7–D9)

- **Mon (21 Dec):** Finalize `docs/plan_w3.md` and align with mentor during stand-up.
- **Tue–Wed (22–23 Dec):** Run ablation experiments across 5 seeds and save `results/ablation_*.csv`.
- **Thu (24 Dec):** Write `scripts/make_figures.py`, generate `figures/fig2_ablation.pdf`, and draft `docs/methods.md` (D8).
- **Fri (25 Dec):** Complete statistical tests and peer-review checklist (D9).
