# Manuscript changes of 6 Dec 2026, in pictures

Each image is a crop of the marked-up version
(`../archive/Final report - final model numbers (tracked changes).docx`), rendered to PDF: inserted text is
underlined and coloured, deleted text struck through. All changes are accepted in the current manuscript
`../archive/Final report - final model numbers (clean).docx` (a first draft of the update, superseded by `../Final_report_FINAL.docx`). Page numbers refer to the 9-page marked-up rendering.
Yellow highlights are from the team's earlier review, not new.

`00_all_changes_overview.png` shows all of them on one sheet.

| # | Section (page) | Change |
|---|---|---|
| 01 | Abstract (1) | final model and its features; AUROC 0.685 (0.670–0.701), gain +0.008; Brier 0.093; sex sensitivity 0.663 vs 0.583; shuffled-label test 0.51 |
| 02 | Methods (3) | which features the final model adds, all known at discharge; calibration, threshold and bands set on validation |
| 03 | Methods (4) | shuffled-label negative control (5 seeds) |
| 04 | Results A (4) | "AUROC of 0.228" corrected to "AUPRC of 0.228" |
| 05 | Table I (4) | new row: Final model† 0.685 (0.670–0.701), AUPRC 0.239, accuracy 0.639, sensitivity 0.626, specificity 0.640 |
| 06 | Table I note (4) | † final model, threshold 11.2% |
| 07 | Results B (5) | final model AUROC/AUPRC with paired gains, PPV 0.179, NPV 0.932, risk bands 5.4/11.5/22.5%, shuffle test 0.51 |
| 08 | Results C (5) | final model calibration: Brier 0.093, ECE 0.007 |
| 09 | Results D (5) | sex sensitivity 0.663 vs 0.583 (gap 0.103 → 0.080), AUROC 0.704 vs 0.664 |
| 10 | Results D (5) | AUROC by age 0.722 / 0.708 / 0.658 / 0.637 |
| 11 | Discussion (6) | model-tuning sentence (Optuna, focal loss, bagging, stacking: no AUROC gain; LightGBM −0.015) |
| 12 | Limitations (6) | richer features added only 0.008 AUROC |
| 13 | Limitations (7) | sex gap 0.080 in the final model, down from 0.103 |
| 14 | Conclusion (7) | only richer features gave a significant, modest gain (0.685); shuffle test confirms no leakage |
