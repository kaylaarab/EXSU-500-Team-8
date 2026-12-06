# Extended results (scripts 24, 25 and 26)

Made by `scripts/26_clinical_utility.py` for the final model (the calibrated CatBoost in `7_interface/`), scored on the 14,913 test stays. Cut-offs based on capacity were chosen on validation and applied to test once. Confidence intervals come from a patient-level bootstrap.

| File | What it holds |
|---|---|
| `threshold_table.csv` | sensitivity, specificity, PPV and NPV at 5-30% predicted risk, with patients flagged and readmissions caught per 1,000 discharges and the number needed to evaluate |
| `capacity_thresholds.csv` | the cut-offs that flag the top 10, 20 and 30% of patients (top 20%: PPV 0.22, sensitivity 0.38) |
| `risk_bands.csv` | observed readmission rate in the interface's bands and in tertiles (high vs low band: relative risk 3.9, 95% CI 3.4 to 4.5) |
| `clinical_impact_curve.csv`, `.png` | per 1,000 patients, how many are classed as high risk and how many of them are readmitted, across thresholds |

| `shap_stability.csv`, `.png` | script 24: how often each feature is in the SHAP top 10 when CatBoost is refit on resampled training data |
| `no_payer_sensitivity.csv` | script 24: dropping `payer_code` costs 0.002 AUROC (95% CI -0.005 to +0.001); dropping it and `medical_specialty` costs 0.006 |
| `grouped_cv_folds.csv`, `grouped_cv_summary.csv` | script 25: 15 folds grouped by patient on train + validation (test not touched). CatBoost 0.675 (SD 0.006), XGBoost 0.674, LightGBM 0.672, logistic regression 0.663. Splitting by row instead of by patient inflates AUROC by only 0.001 |

Script 25 used XGBoost's first learning rate (0.03), not the 0.05 chosen on validation; at this size the difference is negligible (see `../main_models/README.md`).

These results are not in the final report yet.
