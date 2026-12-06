# Predicting 30-Day Hospital Readmission in Diabetic Patients

**EXSU 500 — Fundamentals of Artificial Intelligence in Medicine, Fall 2026**
**Team 8 — Predictive analytics & clinical decision support**

Team members: Siham Khaldoun, Larissa Chiu, Magalie Achim, Kayla Arab

## Interactive demo

### ▶ Live app: **[exsu-500-team-8-readmission.streamlit.app](https://exsu-500-team-8-readmission.streamlit.app/)**

Public, no login, nothing to install, fully usable. One link for **desktop, iPad / tablet and iPhone / phone**: the app
detects the screen size and scales to it. If it has been idle for a few days, press the wake-up button and wait
about 30 seconds.

What it shows: a 30-day readmission risk check for the discharge team, a plain-language patient and family view, a
ranked worklist, and a step-by-step explanation of how the model was built and tested, in English and French.

**[Walk-through demo with screenshots →](7_interface/README.md#walk-through-demo-screenshots)** ·
[how it was built](7_interface/README.md#how-it-was-built) · [run it on your own computer](7_interface/README.md#run-it-on-your-computer)

<a href="7_interface/README.md#walk-through-demo-screenshots"><img src="7_interface/walkthrough/02_desktop_result.png" alt="The interface showing a risk result" width="640"></a>

Course prototype for research and education. Not a medical device. Not for clinical use.

## Presentation

### ▶ Slide deck: **[claude.ai/artifact/8oiLC7KM88GiUa4XX7xhxA](https://claude.ai/artifact/8oiLC7KM88GiUa4XX7xhxA)**

Ten slides for the 7-minute recorded presentation, with speaker notes; slide 9 is the live demo of the app above.
The deck exports to PowerPoint or PDF.

[Script with timings and demo steps](8_final_deliverables/presentation/presentation_script_draft.md) ·
[where each number on the slides comes from](8_final_deliverables/presentation/slide_deck_notes.md) ·
[pictures of every slide](8_final_deliverables/presentation/slides_preview/)

<a href="8_final_deliverables/presentation/slides_preview/"><img src="8_final_deliverables/presentation/slides_preview/00_all_slides.png" alt="All ten slides of the presentation" width="640"></a>

## Problem statement

Diabetic patients are at elevated risk of early hospital readmission, which is
both a recognized indicator of care quality and a significant driver of
healthcare cost. We predict whether a diabetic inpatient encounter will result
in a readmission within 30 days of discharge, using information available at
discharge: demographics, admission/discharge details, diagnoses, procedures,
lab results, and medication changes. A reliable risk flag at discharge could
support triage of patients for closer follow-up or discharge planning.

This is **not** intended as a deployable clinical tool. It is a course
exercise in building and honestly evaluating a clinical risk-prediction
pipeline.

## Task type

**Binary classification.** The source label `readmitted` has three levels
(`<30`, `>30`, `NO`); we collapse it to a binary target: readmitted within 30
days (`1`) vs. not (`0`, covering both `>30` and `NO`). This choice is made
because `<30` is the clinically actionable readmission window, and because
collapsing to binary keeps the evaluation protocol (AUROC/AUPRC, thresholded
sensitivity/specificity) simple and defensible. The resulting positive rate is
~11.2%, so the task is meaningfully imbalanced.

## Dataset

**Diabetes 130-US Hospitals for Years 1999-2008**

- Source: UCI Machine Learning Repository, [archive.ics.uci.edu/dataset/296](https://archive.ics.uci.edu/dataset/296)
- Original reference: Strack et al. (2014), "Impact of HbA1c Measurement on
  Hospital Readmission Rates: Analysis of 70,000 Clinical Database Patient
  Records," *BioMed Research International*.
- Licence: CC BY 4.0 (UCI ML Repository)
- Access tier: Open — no registration, no agreement required.
- Size: 101,766 inpatient encounters, 50 columns, covering 130 US hospitals
  over 1999–2008.
- **Grouping structure:** encounters are not independent — 101,766 encounters
  belong to only 71,518 unique patients (`patient_nbr`), with up to 40
  encounters for a single patient. All train/validation/test splits are made
  at the **patient level**, not the encounter level, to avoid leakage.
- **Class balance:** `NO` = 54,864 / `>30` = 35,545 / `<30` = 11,357 (~11.2%
  positive after binarization).
- **Known missingness:** `weight` is 96.9% missing (excluded as a feature);
  `medical_specialty` 49.1% missing and `payer_code` 39.6% missing (kept as
  an explicit "Unknown" category and kept in the main pipeline since 23 Oct); `race`, `diag_1/2/3`
  under 2.5% missing.
- `IDS_mapping.csv` (included with the download) decodes the numeric
  `admission_type_id`, `discharge_disposition_id`, and `admission_source_id`
  columns into human-readable categories.

## How to obtain the data

Data is **not** committed to this repository. To reproduce:

```bash
# Download directly from UCI (no account required)
curl -L -o data/diabetic_data.zip \
  https://archive.ics.uci.edu/static/public/296/diabetes+130-us+hospitals+for+years+1999-2008.zip
unzip data/diabetic_data.zip -d data/
```

This produces `data/diabetic_data.csv` (~19 MB) and `data/IDS_mapping.csv`.

The final model (`scripts/31_final_model.py`) and the extended analyses (scripts 23-31) also need the
free AHRQ HCUP diagnosis grouping file (Clinical Classifications Software, single-level, ICD-9-CM, 2015):

```bash
mkdir -p data/ccs
curl -L -o data/ccs/ccs.zip https://hcup-us.ahrq.gov/toolssoftware/ccs/Single_Level_CCS_2015.zip
unzip data/ccs/ccs.zip -d data/ccs/    # gives data/ccs/$dxref 2015.csv, read by scripts/ext_common.py
```

## Evaluation protocol

- **Cohort:** 99,343 encounters from 69,990 patients after excluding 2,423
  death/hospice discharges (those patients cannot be readmitted).
- **Splits** (made before any modelling, seed 42): train 69,519 encounters /
  48,993 patients, validation 14,911 / 10,498, held-out test 14,913 / 10,499.
  Split at the **patient** level (`patient_nbr`): no patient's encounters appear
  in more than one split (asserted in `scripts/01_preprocess.py`). Positive rate
  is 11.4% / 11.7% / 11.1%.
- **Tune on validation, report on test.** The test set is scored once per model.
- **Metrics:** AUROC and AUPRC (primary, given class imbalance); sensitivity and
  specificity at a stated threshold of 0.5. Accuracy is always reported **together with** sensitivity and specificity, never alone: the always-"no" baseline scores 88.9% accuracy with 0% sensitivity.
- **Uncertainty:** 95% confidence intervals from resampling patients (1,000
  resamples) on the test set (`scripts/21_patient_level_cis.py`).
- **Interpretability:** SHAP feature importance (`5_results/main_models/shap_summary.png`).
  Top drivers: prior-year inpatient visits, then discharge destination.
- **Imbalance handling:** class weights. SMOTE-NC was tested as an ablation and was
  clearly worse on real test data (`scripts/09_smote_ablation.py`). No synthetic
  data is used for training or evaluation.
- Rationale for each decision and its trade-offs: `3_dataset/dataset_analysis_report.md`.

## Models and current results

1. **Baseline**: majority-class predictor.
2. **Classical ML**: regularised logistic regression (`class_weight=balanced`).
3. **Classical ML**: XGBoost, tuned on validation (depth, trees, learning rate).
4. **Classical ML**: CatBoost with native categorical handling and engineered features.
5. **Deep learning**: MLP on one-hot features.
6. **Ensemble**: blend of logistic regression, XGBoost and CatBoost, weights chosen on validation (0, 0.5, 0.5).

All metrics below are at a fixed 0.5 probability threshold, from the patient-level run
([`5_results/main_models/model_comparison_patient_ci.csv`](5_results/main_models/model_comparison_patient_ci.csv)),
re-run on 6 Dec 2026 with the settings chosen on validation; the CatBoost row is the deployed model.
What changed and why: [`5_results/main_models/README.md`](5_results/main_models/README.md).

| Model | AUROC | AUPRC | Accuracy | Sensitivity | Specificity |
|---|---|---|---|---|---|
| Baseline (majority-class) | 0.500 | 0.111 | 0.889 | 0.000 | 1.000 |
| Logistic Regression | 0.667 | 0.213 | 0.669 | 0.546 | 0.684 |
| XGBoost | 0.673 | 0.227 | 0.680 | 0.551 | 0.696 |
| MLP | 0.674 | 0.223 | 0.587 | 0.668 | 0.577 |
| CatBoost | 0.677 | 0.228 | 0.671 | 0.555 | 0.685 |
| Ensemble | 0.678 | 0.231 | 0.679 | 0.553 | 0.695 |

**Final model (adopted 6 Dec 2026):** CatBoost with Platt calibration plus extra features known at discharge (patient history, comorbidity and diagnosis-code groups), built by `scripts/31_final_model.py`, results in [`5_results/final_model/`](5_results/final_model/README.md). Test AUROC **0.685 (95% CI 0.670-0.701)**, AUPRC 0.239 (0.214-0.266), a reliable gain of +0.008 AUROC (+0.003 to +0.014) over the CatBoost row above. At its validation-chosen threshold (11.2%): accuracy 0.639, sensitivity 0.626, specificity 0.640; Brier score 0.093, expected calibration error 0.007. A shuffled-label check falls to chance (0.513), so no feature leaks the answer.

95% CI on the best models is roughly +/-0.016. CatBoost, XGBoost, the ensemble and the MLP are statistically tied; logistic regression is about 0.009 lower.
`medical_specialty` and `payer_code` are kept (they add about +0.008 AUROC, paired 95% CI
+0.005 to +0.011). Restricting to each patient's first
encounter gives about 0.652, and patient-history features add about +0.007 (paired 95% CI +0.003 to +0.011).

**Further experiments (all in [`5_results/model_variations_log.md`](5_results/model_variations_log.md), 84 variations; none beats CatBoost reliably; only the final model's extra features did, see above):**
tuned MLP 0.674, entity embeddings 0.668, RealMLP 0.669, TabM 0.674, FT-Transformer 0.675 (AUROC); different target definitions and combined targets;
LACE clinical score alone 0.575 and as an added feature (no gain); SMOTE worse than class weights; adding history features +0.007.
A learning curve shows boosted trees still gain about +0.005 AUROC per doubling of data (0.640 at 5% to 0.677 at 100%), so the ceiling is soft, not a wall.
The interface model (the CatBoost row above, with Platt calibration) is well calibrated (Brier 0.094, expected calibration error 0.007); at its validation-chosen threshold sensitivity is 0.574, specificity 0.666 and accuracy 0.655 on the test set, against 0.889 accuracy and 0 sensitivity for always answering "no". Sensitivity is lower for men (0.52) than women (0.62) and AUROC falls with age (0.72 under 50, 0.64 at 70+); see [`5_results/evaluation/`](5_results/evaluation/README.md).
For the final model, the sex gap in sensitivity narrows (men 0.58, women 0.66) and AUROC still falls with age (0.72 under 50, 0.64 at 80+); see [`5_results/final_model/`](5_results/final_model/README.md).

## Repository structure

Numbered folders, one per topic. Open the folder you need; each has its own README.

```
README.md                 this file (project description for grading)
requirements.txt          pinned packages
1_course_materials/       course specification, dataset list, group assignments (PDFs)
2_midterm_report/         midterm report (Word source and PDF, submitted 9 Nov) and earlier drafts
3_dataset/                dataset_analysis_report.md: data quality, decisions, trade-offs, bias
4_benchmarking/           what other work on this dataset reports, and how we compare
                          (benchmarking_report.md, EmbPred30 review, sources table, downloaded papers)
5_results/                all tables and figures; start with model_variations_log.md (every model variation we ran)
7_interface/              demo web app (Streamlit, English/French): risk check, patient view, worklist, how it works; run steps and public-deployment steps; not for clinical use
8_final_deliverables/     final report (Final_report_FINAL.docx), review history, presentation script and slides
9_mimic_experimental/     optional MIMIC-IV external validation (protocol, scripts, aggregate results; no data)
10_myCourses_submission/  what to upload on myCourses: checklist, the report PDF + Word copies, links to paste
6_project_progress/       PROJECT_STATUS.md (current status + to-dos), progress_log.md, statements.md, CONTRIBUTING.md
.devcontainer/           one-click GitHub Codespaces setup for the interface
scripts/                  all code, numbered in run order

archive/ subfolders       superseded drafts and old versions, kept unchanged (2_midterm_report/archive,
                          5_results/archive, 7_interface/archive, 8_final_deliverables/archive)
data/                     raw CSV + generated splits (git-ignored; never committed)
```

### Run order

Run every script from the repository root, after downloading the data (above) and `pip install -r requirements.txt`.
Each script writes its results to the folder named in its first lines. Where two scripts share a number, they are
independent and can run in either order.

| Step | Scripts | What they do |
|---|---|---|
| Data | `00_profile` (optional), `01_preprocess` | profile the raw data; clean, exclude death/hospice discharges, patient-level split |
| Main models | `02_train_evaluate`, `03_interpretability`, `04_deep_learning`, `05_catboost`, `06_ensemble` | baseline, logistic regression, XGBoost; SHAP; MLP; CatBoost; ensemble |
| Analyses | `07_sensitivity`, `07_sensitivity_by_sex`, `08_trajectory_features` to `16_tabular_dl` | feature and cohort sensitivity, patient history, SMOTE ablation, death/hospice ablation, SMOTE leakage demo, embeddings, target definitions, LACE and comorbidity, deep tabular models |
| Interface model | `17_build_demo_model`, then `18_calibration_subgroups`, `19_learning_curve`, `20_sex_gap` | builds the calibrated CatBoost used in `7_interface/`; calibration, subgroups, learning curve, sex gap |
| Table I | `21_patient_level_cis` | patient-level 95% confidence intervals for every model (Table I) |
| Refinements | `22_stacking_and_wider_search`, `23_validation_feature_check`, `24_shap_stability_and_no_payer`, `25_repeated_grouped_cv` | stacking and wider search; payer/specialty re-check on validation; SHAP stability; grouped cross-validation |
| Extended | `26_clinical_utility`, `26_feature_ablations`, `27_figure2_leakage`, `27_models_and_tuning`, `28_fairness_conformal_shift`, `28_interface_assets`, `30_what_reaches_0_8` | risk bands and utility; feature blocks chosen on validation; Fig. 2; other models and Optuna tuning; fairness checks; interface tables; ceiling analysis |
| Final model | `31_final_model` | the final model (AUROC 0.685) and the shuffled-label test, `5_results/final_model/` |

`ext_common.py` holds shared helpers for scripts 23-31; `build_experiment_log.py` rebuilds
`5_results/model_variations_log.md`. Tests: `pytest 8_final_deliverables/test_pipeline_integrity.py 7_interface/test_app.py`.

**Required repository items:** model card ([`MODEL_CARD.md`](MODEL_CARD.md)); licence ([`LICENSE`](LICENSE), MIT: it covers the code and documents in this repository; the dataset is not included and is distributed by the UCI Machine Learning Repository under CC BY 4.0, and third-party papers in `4_benchmarking/` keep their own licences); CRediT and Generative-AI statements ([`6_project_progress/statements.md`](6_project_progress/statements.md), the same text as in the final report); calibration and subgroup analysis ([`5_results/evaluation/`](5_results/evaluation/README.md), [`5_results/final_model/`](5_results/final_model/README.md)).

## Use of Generative AI

The authors used ChatGPT (OpenAI, GPT-6) to assist with scientific writing, language editing and reference
identification for the manuscript text. Claude (Anthropic; Sonnet 5, Sonnet 5.5 and Opus 5.5) was used for data
preprocessing, model development and evaluation, statistical analyses, the automated test suite, the interface,
checking the manuscript's numbers and references against the code, manuscript formatting and the presentation deck.
Commits it made are authored "Claude" or carry a "Co-Authored-By: Claude" line. All generated content and code were
reviewed and verified by the authors, who take full responsibility for the submitted work. Full statement:
[`6_project_progress/statements.md`](6_project_progress/statements.md).

