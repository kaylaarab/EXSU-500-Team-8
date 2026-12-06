# Extended analyses (scripts 23–31)

**The adopted final model (AUROC 0.685, shuffled-label test passed) is in `5_results/final_model/` (`scripts/31_final_model.py`).**

All analyses use the same patient-level split as the main results (train 69,519 / validation 14,911 / test 14,913 stays),
choose settings on validation only, and report test-set numbers with patient-level bootstrap 95% CIs.
Run from the repo root, e.g. `python scripts/27_models_and_tuning.py` (data download: see the main README).

**Script numbers 23, 26, 27 and 28 are each used by two scripts** (two branches were numbered in parallel on 6 Dec 2026).
Refer to them by file name. When this README or `final_model/README.md` says "script 26", "script 27" or "script 28"
without a file name, it means `26_feature_ablations.py`, `27_models_and_tuning.py` and `28_fairness_conformal_shift.py`.

| Script | Question | Main result | Files |
|---|---|---|---|
| `26_clinical_utility.py` | How many patients would be flagged, and how many of them readmitted? | At the 11.6% threshold: PPV 0.177, NPV 0.926. Flagging the top 20% (cut-off chosen on validation) catches 38% of readmissions (PPV 0.218). Risk bands: 5.6% / 11.5% / 21.8% observed, high vs low RR 3.9 (3.4–4.5) | `threshold_table.csv`, `capacity_thresholds.csv`, `risk_bands.csv`, `clinical_impact_curve.*` |
| `24_shap_stability_and_no_payer.py` | Are the SHAP explanations stable? Does payer matter? | Top 4 features stable across 30 bootstraps. Dropping payer: −0.002 AUROC (−0.005 to +0.001); dropping it and `medical_specialty`: −0.006 | `shap_stability.*`, `no_payer_sensitivity.csv` |
| `25_repeated_grouped_cv.py` | Repeated patient-grouped cross-validation (15 folds on train + validation; test not touched) | CatBoost 0.675 ± 0.006, XGBoost 0.674, LightGBM 0.672, LR 0.663; row-level CV optimism only +0.001 | `grouped_cv_folds.csv`, `grouped_cv_summary.csv` |
| `26_feature_ablations.py` | Better features (comorbidity grouping, history, codes) | Combined new features: test AUROC 0.687 vs 0.675, +0.0125 (+0.0065 to +0.0185); AUPRC 0.238 vs 0.223 | `feature_ablations_val.csv`, `feature_combination_test.csv` |
| `27_models_and_tuning.py` | Other models and hyperparameter tuning | No significant AUROC gain (see below) | `models_and_tuning.csv`, `optuna_trials_*.csv` |
| `28_fairness_conformal_shift.py` | Sex gap fix, subgroup calibration, conformal, temporal / external checks | Sex sensitivity gap 0.103 → 0.035 with sex-aware thresholds (ethics caveat). Pseudo-temporal AUROC 0.644 vs 0.689 random | `sex_gap_mitigation.csv`, `subgroup_calibration.csv`, `conformal.csv`, `temporal_external.csv` |
| `28_interface_assets.py` | Lookup tables for the interface (`7_interface/app.py`) | Hidden-attribute mix (73 combinations, 98% of stays), capacity table | `7_interface/model/interface_assets.json` |
| `30_what_reaches_0_8.py` | What would push AUROC to ~0.80? What does hiding sex / race / payer cost? | One leaked feature (patient's encounter count across the whole dataset, future stays included) gives 0.79–0.80; with the easier target, 0.91. Hiding sex / race / payer costs −0.003 AUROC (−0.005 to −0.001) | `what_reaches_0_8.csv`, `hidden_vs_visible_attributes.csv` |
| `31_final_model.py` | The adopted final model and the shuffled-label negative control | See `../final_model/README.md` | `../final_model/` |

`23_validation_feature_check.py` and `27_figure2_leakage.py` write to `../ablations/` (validation feature check and Fig. 2).

`25_repeated_grouped_cv.py` used XGBoost's first learning rate (0.03), not the 0.05 chosen on validation; at this size the
difference is negligible (see `../main_models/README.md`).

## Model and hyperparameter tuning (`27_models_and_tuning.py`)

Workstream: model tuning, completed and checked 6 Dec 2026 (GitHub: larichiu), with AI assistance (Claude Code),
to be declared in the report's AI-use statement. Each model was tuned on the validation set only and compared with the
CatBoost reference on the same test patients (paired patient-level bootstrap, 1,000 resamples).

| Model | Test AUROC | Δ AUROC (95% CI) | Test AUPRC | Δ AUPRC (95% CI) |
|---|---|---|---|---|
| CatBoost reference (depth 4, lr 0.1, class weights) | 0.6745 | — | 0.2234 | — |
| LightGBM, Optuna TPE (30 trials) | 0.6597 | **−0.0148 (−0.0204 to −0.0092)** | 0.2098 | −0.0136 (−0.0229 to −0.0046) |
| CatBoost, Optuna TPE (25 trials) | 0.6751 | +0.0006 (−0.0041 to +0.0051) | 0.2268 | +0.0034 (−0.0029 to +0.0097) |
| CatBoost, focal loss | 0.6759 | +0.0014 (−0.0011 to +0.0039) | 0.2324 | **+0.0090 (+0.0041 to +0.0173)** |
| Undersampling-bagging CatBoost (10 bags) | 0.6734 | −0.0011 (−0.0039 to +0.0014) | 0.2232 | −0.0002 (−0.0040 to +0.0037) |
| Diverse stack (5 base models) | 0.6761 | +0.0016 (−0.0019 to +0.0051) | 0.2311 | **+0.0077 (+0.0029 to +0.0136)** |
| TabPFN | not run | needs a licence token | | |

**Conclusion:** tuning and model choice do not change discrimination; the reference CatBoost is kept. Focal loss and
stacking give small AUPRC gains that do not justify a more complex model for a 0.68-AUROC tool. Together with script 25
(all model families within 0.012 AUROC) and script 26 (the only significant gain came from new features), this supports
the Discussion point that the information in the data, not the algorithm, limits performance.
Optional sentence for the Discussion: *"Bayesian hyperparameter search (Optuna), focal loss, undersampling-bagging and
stacking did not improve test AUROC (all differences ≤ 0.002, 95% CIs including 0; LightGBM was worse by 0.015)."*

## How a 0.80 AUROC arises on this dataset (`30_what_reaches_0_8.py`)

Same patient-level split and CatBoost settings; only one thing changed per row.

| Version | Test AUROC (95% CI) | Valid? |
|---|---|---|
| Our pipeline | 0.677 (0.661–0.693)* | yes |
| + past-only history features (legitimate) | 0.680 (0.664–0.694); 0.687 with all new features (script 26) | yes |
| + number of encounters the patient has in the whole dataset | **0.788 (0.778–0.799)** | no: counts stays after discharge |
| + number of later encounters | **0.801 (0.791–0.811)** | no: counts stays after discharge |
| + encounter count and target "<30 d vs never" (>30 d dropped) | 0.907 (0.898–0.916) | no: leakage and an easier question |
| Easier targets alone (script 13) | 0.70 (any readmission), 0.73 (<30 d vs never) | different question |
| SMOTE before splitting (script 11) | 0.96 | no: synthetic copies of test patients in training |

\* Interval as in Table I of the report (`5_results/main_models/model_comparison_patient_ci.csv`); script 30's own bootstrap
of the same model (`what_reaches_0_8.csv`) gave 0.660–0.689, a difference of resampling only.

A patient who appears again in the dataset was, by definition, readmitted at some point, so any per-patient count or
"total visits" computed over the full file tells the model the answer. At discharge this number is not knowable.
Questions for any pipeline that reports ~0.80: is the split by patient? Are any per-patient aggregates computed on the
whole file? Is SMOTE or scaling applied before the split? Is the target <30 d vs everything else, with died / hospice
removed? Is the reported number on an untouched test set?
