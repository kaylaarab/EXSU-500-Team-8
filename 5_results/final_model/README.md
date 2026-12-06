# Final model (adopted 6 Dec 2026)

Built and evaluated by `scripts/31_final_model.py` (run: `PYTHONPATH=scripts python scripts/31_final_model.py`).
Same patient-level split as all other results (train 69,519 / validation 14,911 / test 14,913 stays). Settings, calibration,
threshold and risk bands were chosen on validation; the test set was used once.

**What changed:** the CatBoost reference model plus the feature groups that improved validation AUROC in script 26.
Every one of them is known at the moment of discharge:

| Feature group | What it adds |
|---|---|
| history | the patient's earlier stays only: stay number, previous outcome, previous discharge destination, previous length of stay |
| elix | Elixhauser comorbidity flags and count (Quan 2005 ICD-9 mapping) |
| ccs | AHRQ Clinical Classifications Software category of each diagnosis |
| anypos | each diagnosis group in any of the three diagnosis positions; number of distinct groups |
| rawicd | 3-digit ICD-9 code of each diagnosis |
| meds | number of diabetes drugs given, raised, lowered |
| agemid | age band as a number |

## Test-set results (95% patient-level bootstrap CIs)

| Metric | Original model | **Final model** |
|---|---|---|
| AUROC | 0.677 (0.661–0.693)* | **0.685 (0.670–0.701)** |
| AUPRC | 0.228 | **0.239 (0.214–0.266)** |
| Paired gain, AUROC | — | **+0.008 (+0.003 to +0.014)** |
| Paired gain, AUPRC | — | +0.010 (+0.000 to +0.021) |
| Brier score | 0.094 | 0.093 (0.089–0.097) |
| Expected calibration error | 0.007 | 0.007 (0.006–0.013) |
| Threshold (Youden on validation) | 11.6% | 11.2% |
| Sensitivity | 0.574 | **0.626 (0.598–0.650)** |
| Specificity | 0.666 | 0.640 (0.631–0.650) |
| PPV | 0.177 | 0.179 (0.167–0.191) |
| NPV | 0.926 | 0.932 (0.927–0.937) |
| Accuracy (always "no" = 0.889) | 0.655 | 0.639 (0.630–0.648) |
| Risk bands, observed readmission (low / moderate / high) | 5.6% / 11.5% / 21.8% | 5.4% / 11.5% / 22.5% |

\* Interval as in Table I of the report (`5_results/main_models/model_comparison_patient_ci.csv`, 1,000 patient
resamples); this script's own bootstrap of the same model gave 0.660–0.692, a difference of resampling only.

The earlier figure of 0.687 (script 26) and the 0.685 here differ only by run-to-run randomness in CatBoost
(different thread count); the paired comparison above refits both models in the same run.

## Subgroups (at the 11.2% threshold)

| Group | AUROC (95% CI) | Sensitivity | Original sensitivity |
|---|---|---|---|
| Women | 0.704 (0.681–0.725) | 0.663 | 0.622 |
| Men | 0.664 (0.640–0.689) | 0.583 | 0.519 |
| **Sex gap in sensitivity** | | **0.080** | 0.103 |
| Under 50 / 50–69 / 70–79 / 80+ | 0.722 / 0.708 / 0.658 / 0.637 | 0.57 / 0.62 / 0.64 / 0.66 | |
| White / Black | 0.680 / 0.696 | 0.62 / 0.67 | 0.57 / 0.62 |

Other race groups have fewer than 35 readmissions each: too few to conclude. The sex gap is smaller but still present,
and the model still ranks patients aged 70+ less well. Full table: `subgroups.csv`.

## Shuffled-label test (negative control)

Training and validation labels were randomly permuted (5 seeds) and the full pipeline rerun; the model was then
scored against the real test labels. An honest pipeline must fall to chance (0.50); a leak would keep it high.

| Feature set | Test AUROC with shuffled training labels |
|---|---|
| Final model | 0.513 (range 0.507–0.523) |
| Original features | 0.508 (range 0.482–0.530) |

**Passed:** both fall to chance, so no feature carries the answer from outside the training labels. For contrast, the
leaked encounter-count feature in script 30 gives 0.79–0.80.

## Files

`final_metrics.csv`, `final_vs_original.csv`, `risk_bands.csv`, `subgroups.csv`, `calibration_bins.csv`,
`shuffle_test.csv`, `catboost_final.cbm` (5.8 MB), `final_config.json` (features, calibration, threshold, band cut-offs).

## Why the interface keeps its own model

The final model needs the ICD-9 diagnosis codes and the patient's previous stays, which a quick bedside form cannot
collect reliably. The interface keeps the simpler interface model (AUROC 0.677; 8 inputs on the form, 49 features in all, the rest set to typical values unless changed under *More details*) and says so in "How this works".
A hospital deployment fed from the health record could use the final model directly.
