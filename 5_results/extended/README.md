# Extended clinical-utility results (script 24)

Made by `scripts/24_clinical_utility.py` for the final model (the calibrated CatBoost in `7_interface/`), scored on the 14,913 test stays. Cut-offs based on capacity were chosen on validation and applied to test once. Confidence intervals come from a patient-level bootstrap.

| File | What it holds |
|---|---|
| `threshold_table.csv` | sensitivity, specificity, PPV and NPV at 5-30% predicted risk, with patients flagged and readmissions caught per 1,000 discharges and the number needed to evaluate |
| `capacity_thresholds.csv` | the cut-offs that flag the top 10, 20 and 30% of patients (top 20%: PPV 0.22, sensitivity 0.38) |
| `risk_bands.csv` | observed readmission rate in the interface's bands and in tertiles (high vs low band: relative risk 3.9, 95% CI 3.4 to 4.5) |
| `clinical_impact_curve.csv`, `.png` | per 1,000 patients, how many are classed as high risk and how many of them are readmitted, across thresholds |

These results are not in the final report yet.
