# Manuscript numbers to update after adopting the final model (6 Dec 2026)

The final model changed (see `5_results/final_model/README.md`). **Applied 6 Dec 2026** and accepted:
current manuscript `Final_report_FINAL.docx`; tracked changes in `archive/Final_report_LCcomments.docx`. All numbers were
reproduced exactly by re-running `scripts/31_final_model.py` on 6 Dec 2026. This list is kept as
the source of each number.

| Where | Old | New |
|---|---|---|
| Abstract and Results: best model | CatBoost, AUROC 0.677 | CatBoost with comorbidity, diagnosis-category and prior-stay features, **AUROC 0.685 (95% CI 0.670–0.701)** |
| AUPRC | 0.228 | 0.239 (0.214–0.266) |
| Improvement over original features | — | +0.008 AUROC (paired 95% CI +0.003 to +0.014) |
| Operating threshold (Youden, validation) | 11.6% | 11.2% |
| Sensitivity / specificity | 0.574 / 0.666 | 0.626 / 0.640 |
| PPV / NPV | 0.177 / 0.926 | 0.179 / 0.932 |
| Accuracy | 0.655 | 0.639 (always "no": 0.889) |
| Brier / ECE | 0.094 / 0.007 | 0.093 / 0.007 |
| Risk bands observed (low / moderate / high) | 5.6% / 11.5% / 21.8% | 5.4% / 11.5% / 22.5% |
| Sex sensitivity gap (women vs men) | 0.622 vs 0.519 (gap 0.103) | 0.663 vs 0.583 (gap 0.080) |
| AUROC, age 80+ | 0.635 | 0.637 |

**Methods, add:** feature groups (Elixhauser comorbidities, Quan 2005 mapping; AHRQ CCS categories; 3-digit ICD-9 codes;
prior-stay history using earlier encounters only; diabetes-drug counts), chosen by validation AUROC (script 26), and a
shuffled-label negative control (script 31).

**Results, add one sentence:** "In a shuffled-label negative control, test AUROC fell to 0.51 (range 0.51–0.52, five
seeds; 0.48–0.53 is the range for the original features), indicating no leakage of outcome information."

**Discussion, optional:** hyperparameter tuning and other model families gave no AUROC gain (`5_results/extended/README.md`,
script 27); pipelines reporting about 0.80 on this dataset can be reproduced by counting each patient's encounters over
the whole file, which uses future stays (script 30).

**Interface section:** the web app keeps the simpler 8-input model (AUROC 0.677) because the final model needs diagnosis
codes and previous stays that a bedside form cannot collect reliably.
