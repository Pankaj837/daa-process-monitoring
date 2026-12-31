# Extra checks for NYS_corrected.ipynb

Each `jobX_*.py` script reruns one robustness check. Its saved output is in `results_X_*.txt`.
The scripts load the functions directly from `../NYS_corrected.ipynb` through `hdr.py` (and `hdr2.py`–`hdr4.py`),
so they always use the notebook's current code. Run them from any folder, for example:

```
python -X utf8 extra_checks/jobV_20seeds.py
```

Most take 5–30 minutes. `bash run_all.sh` reruns all of them, five at a time, into `rerun/` (about 2–3 hours); a full rerun on 20 Dec 2026 reproduced the saved results of jobs A–Z5 (51 files). jobZ6–jobZ9 were added that day; each was also run a second time with the same results. Each process needs about 0.3 GB of memory. "6 seeds" means noise seeds 42 and 1–5. "20 new seeds" means seeds 100–119. No setting was tuned on them, but their results were known when the vote graph was adopted, so the strict hold-out test is jobZ1 (seeds 200–249). jobZ1–Z3 were added on 14 Dec 2026 and also run from `run_all.sh` (jobZ1 in five blocks of ten seeds). "70 new seeds" means seeds 100–119 and 200–249; intervals in the report are from resampling whole seeds (jobZ10), because the 50 seeds are noise realisations of one simulation. jobZ4, Z4b, Z5 and Z6 (detection recalibration, 19–20 Dec 2026) are also in `run_all.sh`; seeds 300–319 were used only for the frozen design.

| Script | What it checks | Headline result |
|---|---|---|
| jobA_sens | PCs per unit, window and baseline lengths | Stable; only a 120-min baseline misses events |
| jobB_noise | Realistic sensor noise (0.1 K on temperatures) | Little change |
| jobC_granger | Granger causality alone | Finds every true edge, plus extra ones |
| jobD_lim | Alarm limit 99%–99.99% | 99.9% is fine |
| jobE_prop | First version of the propagation-order graph | Unreliable (fixed by the onset definition in X) |
| jobF_comb | Ways of combining Stable PC and Granger | Granger ∩ Stable PC ≥ 4/12: flowsheet 5/6 |
| jobG_scc | Cycle-tolerant root rule with the rRBC tie-break | No gain; loops need the onset tie-break |
| jobH_edges | One wrong edge in the true graph | Wrong-way edges hurt most; extra downstream edges are harmless |
| jobI_onset | Onset tie-break with loops | Recycle edge: 51 → 65/66 |
| jobJ_combreal | Combined graph under realistic noise | 64/66 |
| jobK_combnoise | Combined graph at 0.3% and 3% noise | Better than Stable PC alone |
| jobL_var | Variable-level isolation inside the root unit | Points to the variables next to the changed MV |
| jobM_onsetnoise | Onset rule vs noise level | 66/66 up to 1%; 44/52 at 3% |
| jobN_onsetsens | Onset rule settings | Wide plateau of 66/66 |
| jobO_onsetmodel | Onset rule with other model settings | Stable |
| jobP_final | Combined graph + onset vs noise | 64–65/66 up to 1% |
| jobS_speed | Diagnosis speed; one seed-4 miss explained | 66/66 with the onset search ending at detection, but the 10-minute index windows still need about 10 minutes of data after detection (see the main README) |
| jobT_excite | Graphs learned from part of the record | The Mixer edge needs a clean Mixer step |
| jobV_20seeds | All rules on 20 new seeds | Combined + onset 219/220 |
| jobW_gated | Requiring a fresh rise for "anomalous" | Neutral; not adopted |
| jobX_onsetgraph | Graph from onset order | Flowsheet 5/6 and 18/20 |
| jobY_vote | 2-of-3 vote (final Task 2 graph) | Flowsheet 6/6 and 19/20; Task 3 220/220 |
| jobZ1_50seeds | 50 more hold-out seeds (200–249; args lo hi) | The strict hold-out test: Task 3 final 543/548 = 99.1%, equal to the true-graph ceiling; vote graph exact 48/50. Pooled with 100–119: 99.3%, 67/70 |
| jobZ2_ablation | Remove one ingredient at a time | Local anomaly test matters most (Task 3 12/66 without it); the onset tie-break adds nothing once the vote graph is learned from all steps (but see jobZ7) |
| jobZ3_noisetype | AR(1) and Student-t noise | Root-cause rule holds except with AR 0.9 noise (51/57); detection assumes white noise (41–47 spurious events with AR 0.9 and t3) |
| jobZ4_calib_bench | Detection limits for correlated / heavy-tailed noise (arg: noise kind); scored on runs with no steps | Median-of-3 prefilter + computed (Δ-variance) limit: false events 124 → 5 (AR 0.9) and 53 → 1 (t3) on the ten no-step runs used to choose the design; see jobZ6 for fresh runs |
| jobZ4b_calib_shrink | Shrunk or diagonal correlation in that limit | No better; sample correlation kept |
| jobZ5_calib_full | Full pipeline with a chosen detection (args: kind, prefilter, limit, seeds) | Hold-out seeds 300–319: spurious 225 → 57 (AR 0.9), 74 → 16 (t3); t3 now 220/220 detected; AR 0.5 loses the weak 900 step (211 → 198). White, 70 seeds: 770/770, Task 3 99.5% |
| jobZ6_calib_claims | False events on 20 fresh no-step runs (seeds 2000–2019); where the remaining hold-out false events fall (args: flat or where, noise kind) | 263 → 6 (AR 0.9), 117 → 4 (t3). 41 of the 57 AR(0.9) events follow the 1800 step, but the process alone exceeds the limit at only 1 |
| jobZ7_graph_split | Is Task 3 circular? Graph learned without the step being diagnosed (args: seeds) | No: 173/176 with and without the diagnosed step. Without a Mixer step the graph is often wrong, and the onset tie-break then matters (159 → 173) |
| jobZ8_sensor_faults | One faulty sensor (bias or drift) added to the data, seeds 400–409 (args: flat or run, seeds) | When detected, right unit 189/190 and 62/62. Faults of 10 σ or more are always found when the alarm is quiet, but only 4/38 of all faults when it is already on |
| jobZ9_sensor_alarm | Optional extra alarm that watches each sensor; not part of the main method (args: design NB, design2 GATE, test seeds, or noise KIND seeds) | Hold-out seeds 410–419: 188 → 239 of 240 in normal operation, 47 → 74 of 110 during the simulation, 0.3 false alarms per run. Only for white noise: about 28 false alarms per run with t3 |
| jobZ10_per_step | The jobZ1 hold-out test (seeds 200–249) broken down by step and by graph edge (args lo hi; 21 Dec 2026) | Same totals as jobZ1. Task 1 is right 347/348 times for the seven column steps, but wrong in 50/50 seeds at 2200 and 49/50 at 101; Task 3 is right for every step in 45 of 50 seeds. Seed-resampled 95% interval for Task 3: 98.3–99.8% |
| jobZ11_noise_only | Needs no plant data: the notebook's functions on steady white noise (seeds 0–19 and 1000–1009, in blocks of five; 31 Dec 2026) | Ts² + Tf² equals T² of the PCA scores, so SFA changes no result. 401 training rows: 2 false events in 30 runs; 100 rows: 126 |

`yname.py` turns a measurement index (Y1–Y372) into a readable name, following the course file `Description_of_measurements.docx` (not included in this repository). All scripts except jobZ11 need `all_meas.xlsx`; see the main README.
