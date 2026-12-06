# Final-model changes in the LCcomments version (6 Dec 2026)

File: [`../../archive/Final_report_LCcomments_final_model (tracked changes).docx`](../../archive/Final_report_LCcomments_final_model%20(tracked%20changes).docx), a parallel draft now superseded by `../../Final_report_FINAL.docx` (same changes, shortened to fit 8 pages; tracked in `../../archive/Final_report_LCcomments.docx`).
Base: Larissa's review with all her changes accepted (`../../archive/Final_report_LCcomments_accepted.docx`); her 11 comments are kept.
The changes below are **tracked changes by "Claude"**: open the file in Word, Review > Track Changes, and accept or reject each one.
Rejecting all of them gives back the base file exactly (checked). Numbers come from `../../FINAL_MODEL_NUMBERS_TO_UPDATE.md` and `../../../5_results/final_model/`.

`00_all_changes_overview.png` shows all of them on one page.

| # | Picture | Where | What changes |
|---|---|---|---|
| 1 | `01_abstract.png` | Abstract | final model sentence; 0.685 (0.670-0.701), gain +0.008; Brier 0.093; sex sensitivity 0.663 vs 0.583; shuffled-label test 0.51 |
| 2 | `02_methods_features.png` | Methods B | which discharge-time feature groups the final model adds |
| 3 | `03_methods_shuffle.png` | Methods | shuffled-label negative control (method) |
| 4 | `04_table1_row.png` | Table I | new row "Final model†" |
| 5 | `05_table1_note.png` | Table I note | † uses its validation-selected threshold 11.2% |
| 6 | `06_results_final_model.png` | Results B | final-model AUROC/AUPRC, sensitivity, specificity, PPV, NPV, risk bands, shuffle test |
| 7 | `07_calibration.png` | Results C | final model calibration (Brier 0.093, ECE 0.007) |
| 8 | `08_subgroups_sex.png` | Results D | sensitivity by sex in the final model; gap 0.103 to 0.080 |
| 9 | `09_subgroups_age.png` | Results D | AUROC by age group in the final model |
| 10 | `10_discussion_tuning.png` | Discussion | tuning experiments (Optuna, focal loss, bagging, stacking) gave no gain; LightGBM -0.015 |
| 11 | `11_limitations_ceiling.png` | Limitations | all discharge-time features raised AUROC by only 0.008 |
| 12 | `12_limitations_fairness.png` | Limitations | sex gap 0.080 in the final model |
| 13 | `13_conclusion.png` | Conclusion | richer features gave the only significant gain; no leakage |
