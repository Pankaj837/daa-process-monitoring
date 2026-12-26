# DAA process monitoring: fault detection, causal graph and root cause

[![CI](https://github.com/Pankaj837/daa-process-monitoring/actions/workflows/ci.yml/badge.svg)](https://github.com/Pankaj837/daa-process-monitoring/actions/workflows/ci.yml)

Finding which unit of a chemical plant caused a disturbance, from sensor data alone. The plant is a simulated diacetone alcohol (DAA) process: Mixer → Reactor → Column C1 → Column C2, with the recycle removed. This was a course assignment (NYS 2026) with three tasks:

1. **Detect and isolate** step changes in the manipulated variables (MVs) with hierarchical PCA–SFA and relative reconstruction-based contributions (rRBC).
2. **Learn a causal graph** of the four units with the Stable PC algorithm.
3. **Find the root-cause unit** with that graph.

**Start with the [report (PDF)](NYS_report_revised.pdf)** or the [notebook](NYS_corrected.ipynb), which is saved with all its outputs.

The original course project was done in a team; this reworked version is by Pankaj Gurjar, with AI assistance.

## Results

Scored on 50 noise seeds that were not used for any choice (11 MV steps each):

| | Result |
|---|---|
| Detection | 548 of 550 steps |
| Task 1: root unit from rRBC alone | 405 of 548 (73.9%) |
| Task 2: exact flowsheet, Stable PC alone | 18 of 50 seeds |
| Task 2: exact flowsheet, 2-of-3 vote of Stable PC, Granger tests and onset order | **48 of 50 seeds** |
| Task 3: root unit from the voted graph and onset times | **543 of 548 (99.1%)**, the same as with the true flowsheet |

rRBC alone is almost always right for the column steps. It is often wrong for the Mixer and Reactor steps, because a downstream unit reacts more strongly than the root. The causal graph corrects this.

![Change statistic over the run, with the 11 MV steps and the detected events](images/detected_events.png)

![Unit graphs from Stable PC, Granger tests, onset order and the final vote](images/causal_graphs.png)

*Both figures are for noise seed 42.*

**Limits.** All seeds are noise realisations of one simulated run, so the scores show robustness to noise, not to other step sizes or operating points. Detection assumes white noise: strongly correlated or heavy-tailed noise causes false alarms. The report tests this and gives a recalibrated version.

**Known issues.** Detection delays (report, notebook and `extra_checks/`) are measured to the first of the three alarms in a row that declare an event. The alarm can only be confirmed 2 minutes later, so add 2 minutes for the real-time delay (for example, a median of 8 minutes is 10 minutes in real time). The diagnosis also needs about 10 minutes of data after detection, because the unit indices and rRBC use the 10-minute window that starts at the detection time. This supersedes the report's wording (check S, Table A5) that the onset rule needs no data after detection. The report's "0.25% false alarms" is the share of the normal window above the alarm limit; the 99.9% limit is read from that same window, so the figure is set by the limit itself and is not a separate test. On 20 fresh runs of normal operation with white noise, the same limit was exceeded 0.03% of the time, with 2 false events in all (notebook Section 6.4).

## Files

| File | What it is |
|---|---|
| [`NYS_report_revised.pdf`](NYS_report_revised.pdf) | Report: 12-page main body plus an appendix of further checks |
| [`NYS_corrected.ipynb`](NYS_corrected.ipynb) | Analysis notebook with outputs |
| [`extra_checks/`](extra_checks/) | Scripts for the hold-out and robustness checks, with their saved results |
| `results_robustness_seeds.csv`, `results_noise_levels.csv` | Tables written by the notebook |
| `requirements.txt` | Package versions used (Python 3.14.6) |

## Data

**The data is not included.** It was provided for the course and is not mine to share, so the code cannot be rerun from this repository alone. The saved outputs show every result.

The notebook expects `all_meas.xlsx` in the main folder: no header, 4401 rows (one per minute) × 372 columns (measurements Y1–Y372).

The notebook and report also mention `ReadmeFirst.docx`, `Description_of_measurements.docx`, `NYS_dataset.xlsx` and earlier notebooks (`NYS (1)`, `NYS_2 (2)`). These are not included either.

## Run it (with the data file)

```
pip install -r requirements.txt
jupyter nbconvert --to notebook --execute NYS_corrected.ipynb
```

This takes about 10 minutes. See [`extra_checks/README.md`](extra_checks/README.md) for the other checks.

Without the data, `pytest` (needs `pytest` and `nbformat`) checks that the results table above matches the saved hold-out results. It also runs on every push.

## Reference

S. Srivastava, S. Bhartiya, "Rate and grade transition control using PI controller based supervisory and regulatory layers: Diacetone alcohol process case study", *ISA Transactions* 128 (2022) 287–293.

## License

Code: [MIT](LICENSE). Report and figures: [CC BY 4.0](LICENSE-report.md).
