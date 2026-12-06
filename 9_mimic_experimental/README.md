# 9. MIMIC-IV experiment (optional bonus, not in the report yet)

An experiment to see whether adding MIMIC-IV is worth it, before the team decides whether it goes into the report. The instructors approved MIMIC-IV as an optional bonus analysis (December 2026). Larissa Chiu holds the PhysioNet credentials and ran everything on her own computer.

**Start with [`PROTOCOL.md`](PROTOCOL.md).** It sets out the questions, the cohort, the variables, the analyses and how the results will be read. It was committed before the scripts were run on the real data.

## Rules for MIMIC data (PhysioNet credentialed data use agreement)
- **No MIMIC data in this repository**, not even a few rows. The data stay in `~/mimiciv-3.1/`; the derived cohort is written to `~/mimiciv-3.1/derived/`, outside the repository. `.gitignore` also blocks `*.parquet` and `derived/` here.
- **Only aggregate results are committed** (`results/`): counts, rates and model metrics. Counts from 1 to 10 are shown as `<11`.
- **No MIMIC rows or screenshots of them go into online AI tools** (ChatGPT, Claude and others). PhysioNet does not allow sharing credentialed data with online services. The scripts print only aggregates, and their error messages show only the error type and line, never data values, so their output can be shared.
- Anyone else on the team who wants to run the scripts needs their own PhysioNet credentials.

## How to run
```bash
# MIMIC-IV v3.1 hosp module in ~/mimiciv-3.1 (or set MIMIC_DIR); UCI data prepared by scripts/01_preprocess.py
cd 9_mimic_experimental
python m01_build_cohort.py         # cohort, outcome, variables -> results/cohort_flow.csv, missing_data.csv
python m02_external_validation.py  # UCI model on MIMIC -> results/external_*.csv, case_mix.csv
python m03_mimic_models.py         # models trained on MIMIC -> results/mimic_*.csv
```
The code was first tested on the open-access MIMIC-IV demo (100 patients) and on a synthetic cohort, to catch errors without touching credentialed data.

## Files
| File | What it is |
|---|---|
| `PROTOCOL.md` | the analysis plan, written before the results |
| `mimic_common.py` | paths, safe output, the code mappings from MIMIC to the UCI categories, metrics |
| `m01_build_cohort.py` | cohort and variables |
| `m02_external_validation.py` | does the UCI model transport? (analysis A, subgroups) |
| `m03_mimic_models.py` | is the UCI variable set the ceiling? (analysis B, subgroups) |
| `results/` | aggregate results only |
| `RESULTS.md` | what the results mean, and whether to put them in the report |
