# ATLAS R23 | Hydraulic observability benchmark

**A model can catch every target cycle and still produce an unusable alarm stream.** With all 14 measured channels, PCA caught 240 of 240 events under both split designs. False alarms rose from 74 to 1,959 out of 1,965 reference cycles when the test cooler regime was excluded from training.

[Figure 1](reports/ATLAS_R23_Figure1.pdf) · [Methods and sensor ROI](docs/observability_spec.md) · [Audit decisions](docs/what_we_refuted.md) · [Faculty handoff](docs/ATLAS_R23_Faculty.pdf) · [Portfolio copy](docs/portfolio.md)

## Problem statement

Can a monitor distinguish two hydraulic configurations with nearly equal electrical input? Can its alarms survive a change of operating schedule? These are separate questions. The first concerns a single reading. The benchmark tests the second using paired phase measurements. A power monitor with a clock can learn that a return to startup power is unusual at that phase.

The target is the frozen R23 pressure-flow state. An alarm indicates that a cycle is unusual relative to a reference library. The archive includes pump leakage in both classes. No output authorizes intervention or estimates equipment health.

## Key audit results

| Check | Finding |
|---|---|
| Frozen recurrence | 240/240 positives had absolute relative power change below 0.373% and delivery increase above 1.04 L/min. No other cycle met both criteria. |
| Power comparison | Median absolute change 0.944 W, maximum relative change 0.3720%, nearest gap between groups in absolute change 302.285 W |
| Positive-group phase medians | EPS1 2,833.84 → 2,834.03 W, PS2 0.00 → 165.05 bar, PS1 minus PS2 189.59 → 23.45 bar, FS1 0.0029 → 1.1123 L/min |
| Schedule concentration | 39/64 runs at cooler grade 3% contained events, versus 0/65 at 20% and 0/65 at 100% |
| Release timing | 227/240 exited at second 49. Pressure/flow edges occurred at 49.1–49.2 s and electrical edges at 49.3–49.5 s. The remaining 13 were right-censored. |
| Split integrity | 2,034/2,205 randomized test cycles shared a run with fit or calibration records. Held-out cooler folds shared zero. |

## Executed benchmark

![False-alarm rates by split for six detectors](reports/false_alarms.png)

Pooled out-of-fold counts and percentages. Each row tests all 2,205 cycles exactly once. FNR uses 240 positives, FAR uses 1,965 negatives. Precision uses all alarms. Recall equals one minus FNR.

| Split | Input | Model | FN | FP | FNR % | FAR % | Precision % | Recall % |
|---|---|---|---:|---:|---:|---:|---:|---:|
| random | power | threshold | 0 | 102 | 0.00 | 5.19 | 70.18 | 100.00 |
| random | power | IF | 79 | 80 | 32.92 | 4.07 | 66.80 | 67.08 |
| random | power | PCA | 0 | 104 | 0.00 | 5.29 | 69.77 | 100.00 |
| random | full | threshold | 0 | 88 | 0.00 | 4.48 | 73.17 | 100.00 |
| random | full | IF | 5 | 83 | 2.08 | 4.22 | 73.90 | 97.92 |
| random | full | PCA | 0 | 74 | 0.00 | 3.77 | 76.43 | 100.00 |
| cooler | power | threshold | 0 | 1208 | 0.00 | 61.48 | 16.57 | 100.00 |
| cooler | power | IF | 0 | 1873 | 0.00 | 95.32 | 11.36 | 100.00 |
| cooler | power | PCA | 0 | 511 | 0.00 | 26.01 | 31.96 | 100.00 |
| cooler | full | threshold | 0 | 1064 | 0.00 | 54.15 | 18.40 | 100.00 |
| cooler | full | IF | 0 | 1942 | 0.00 | 98.83 | 11.00 | 100.00 |
| cooler | full | PCA | 0 | 1959 | 0.00 | 99.69 | 10.91 | 100.00 |

**Read the individual blocks.** All held-out recall comes from the 3% fold. Full PCA flagged 486/492 negatives there and every negative in both remaining folds. Power PCA flagged 42/492, 97/732 and 372/741 respectively. Precision or recall with a zero denominator is recorded as NA. [Per-cooler counts](reports/by_cooler.csv) · [Per-fold counts](reports/by_fold.csv) · [Predictions](reports/predictions.csv)

### Protocol

1. Use UCI 447 in archive order. Define positives from one-second means with PS1 above 180 bar **or** FS1 below 3 L/min in any bin starting in [15,31). Independently check the frozen joint recurrence and archived cycle IDs. No recurrence cutoff is fitted.
2. Fix two means per measured channel in [1,9) and [30,39) seconds. Power uses EPS1 alone. Full uses EPS1, PS1–6, FS1–2, TS1–4 and VS1. Exclude virtual channels, identifiers, profile fields, flags and exit times. The full view shares PS1/FS1 with the target and the first second of phase B overlaps the gate. Treat this as an incorporation-biased state reconstruction benchmark at 39 s. No early-warning claim is supported.
3. Random uses three shuffled stratified folds. Cooler holds out each entire consecutive regime once. This is a domain holdout, not forward forecasting. In each training complement exclude target positives. Split the remaining runs with GroupShuffleSplit, reserving 25% of groups for calibration. Each run is a contiguous stretch with identical five profile fields. Random test records can share runs with the reference partition by design.
4. Fit scaling only on reference-fit rows. Score using maximum absolute standardized coordinate, negative Isolation Forest score (200 trees, automatic sample count), or mean squared PCA reconstruction residual retaining half the dimensions (1 or 14). Use strict exceedance of the calibration 95th percentile with the higher order statistic per fold and model. This nominal tail setting does not guarantee a 5% operational alarm rate.
5. Record all scores, cutoffs and roles. Seed 23091, one numerical thread. No parameter search. The comparison changes regime support, reference composition, sample counts and dependence together. It cannot isolate a causal leakage penalty.

## What We Refuted & Why We Froze Discovery

The archive contradicts a unique mapping from approximate motor watts to hydraulic configuration at the stated tolerance. It also contradicts the idea that paired motor readings cannot flag the event. The timer supplies useful context. Cooler grade and chronology coincide, while valve commands, RPM and bypass flow are missing. The evidence supports a rig-specific observability audit. We froze discovery before benchmarking to avoid adapting the target to model results.

## Reproduce

Use Python 3.12 and a fresh environment from the repository root. The included phase table supports a local run without downloading the original ZIP.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python src/audit_benchmark.py --csv data/phases.csv --seed 23091 --out reports
python src/test_atlas_hypothesis.py
python src/figure.py
```

On Windows PowerShell activate with `.venv\Scripts\Activate.ps1`. The tests expect the default seed and reports path. Use a separate output directory for any other seed. To rebuild from the native archive and reproduce the prior sequence tests, run the following before the benchmark.

```bash
curl -fLsS 'https://archive.ics.uci.edu/static/public/447/condition+monitoring+of+hydraulic+systems.zip' -o uci.zip
python src/prepare.py uci.zip
(cd evidence && python audit.py ../uci.zip > replay.txt)
```

The importer checks the archive SHA-256 and all source channel dimensions. The prior replay writes the sequence ledgers in evidence. Compare replay.txt with results.txt. The two historical p-values below summarize distinct analyses in the [sequence report](reports/ATLAS_R23_Sequence.pdf). The original adjusted R23 family is cited as prior evidence and is outside this benchmark's rerun.

## Repository map

- `src/` contains prepare.py, audit_benchmark.py, test_atlas_hypothesis.py and figure.py.
- `data/phases.csv` contains the derived measurements and audit metadata.
- `evidence/` contains the earlier sequence script, reference export, ledgers and original transcript.
- `reports/` contains metrics, per-fold and per-cooler results, predictions, partition roles, the figure, figure_spec.md and the sequence PDF.
- `docs/` contains observability_spec.md, what_we_refuted.md, portfolio.md and the one-page faculty request.
- `.github/workflows/audit.yml` runs the benchmark and regression checks. `requirements.txt` pins the tested dependencies.

## Limitations

All positives belong to one chronological cooler block on one rig, so there is no independent positive replication. Within-run dependence weakens exchangeability, and the earlier adjusted run-level p = 0.00030 and conservative four-block p = 0.125 use different units and tests. Shared target channels, retrospective phase selection and missing controller logs limit causal interpretation and field transfer.

## Provenance

Helwig, Pignanelli and Schütze, [Condition Monitoring of Hydraulic Systems](https://doi.org/10.24432/C5CW21), UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Tables are transformed through averaging, labeling and scoring. Prior evidence comes from ATLAS R23 and its sequence audit. Development and technical writing were AI-assisted. No hardware trials were performed. Code licensing is reserved for the repository owner to select.
