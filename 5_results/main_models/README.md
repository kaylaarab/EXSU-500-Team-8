# Main models: comparison with patient-level confidence intervals

Script `scripts/21_patient_level_cis.py`, re-run on 6 Dec 2026 with the settings chosen on validation (first run 26-30 Oct). Test set: 14,913 stays from 10,499 patients, scored once. Intervals come from resampling **patients** (1,000 resamples), not stays, so they allow for several stays per patient. Threshold 0.5 for accuracy, sensitivity and specificity. Accuracy is shown beside sensitivity because always answering "no" gives 0.889 accuracy with 0 sensitivity.

| Model | AUROC (95% CI) | AUPRC | Accuracy | Sensitivity (95% CI) | Specificity |
|---|---|---|---|---|---|
| Baseline (majority-class) | 0.500 (0.500-0.500) | 0.111 | 0.889 | 0.000 (0.000-0.000) | 1.000 |
| Logistic Regression | 0.667 (0.652-0.683) | 0.213 | 0.669 | 0.546 (0.518-0.575) | 0.684 |
| XGBoost (tuned on val) | 0.673 (0.657-0.688) | 0.227 | 0.680 | 0.551 (0.522-0.580) | 0.696 |
| CatBoost (deployed model) | 0.677 (0.661-0.693) | 0.228 | 0.671 | 0.555 (0.525-0.583) | 0.685 |
| Ensemble (CatBoost+XGBoost+LogReg blend) | 0.678 (0.662-0.693) | 0.231 | 0.679 | 0.553 (0.524-0.582) | 0.695 |
| MLP (deep learning) | 0.674 (0.659-0.689) | 0.223 | 0.587 | 0.668 (0.644-0.692) | 0.577 |

Paired differences (same resampled patients for both models):

| Model versus CatBoost | AUROC difference (95% CI) | Reliable? |
|---|---|---|
| Baseline (majority-class) | -0.177 (-0.193 to -0.161) | yes |
| Logistic Regression | -0.009 (-0.015 to -0.003) | yes |
| XGBoost (tuned on val) | -0.004 (-0.009 to +0.001) | no (tied) |
| Ensemble (CatBoost+XGBoost+LogReg blend) | +0.001 (-0.002 to +0.003) | no (tied) |
| MLP (deep learning) | -0.003 (-0.011 to +0.005) | no (tied) |

## What changed on 6 Dec 2026
- **Settings.** Until now the script hard-coded the first settings (XGBoost learning rate 0.03; CatBoost depth 6, learning rate 0.03, 791 trees), not the ones chosen on validation, so the table did not show the selected models. XGBoost now uses learning rate 0.05 (script 02's search), and the CatBoost row scores the saved deployed model (`7_interface/model/catboost.cbm`, script 17), so it matches the interface and `MODEL_CARD.md` exactly (0.677).
- **Why the saved model and not a retrain.** Retraining the same CatBoost settings on macOS arm64 stopped at 308 trees instead of 423 and gave 0.675, so early stopping is not identical across machines. Loading the saved model removes that difference.
- **MLP and logistic regression moved without any change to their code** (MLP 0.668 to 0.674, logistic regression 0.668 to 0.667). This run used the pinned package versions on a Mac; the October run used another machine. The MLP shift is the size of normal run-to-run variation for a neural network, so the MLP is now tied with CatBoost rather than reliably lower. Only logistic regression stays reliably below CatBoost.
- **Conclusion:** the boosted models, the ensemble and the MLP are statistically tied (all within 0.004 AUROC of CatBoost); logistic regression is about 0.009 lower. The ensemble weights chosen on validation are now 0.5 XGBoost, 0.5 CatBoost, 0 logistic regression.
- Table I in `8_final_deliverables/Final_report_FINAL.docx` uses these 6 Dec numbers; Siham's earlier version (`8_final_deliverables/archive/Final report - final model numbers (clean).docx`) still shows the October ones.
- Test-set probabilities are saved in `data/preds_21_v3.npz` (git-ignored), so the intervals can be recomputed without retraining.

## Earlier notes (October run)
- **Conclusion unchanged:** CatBoost, XGBoost and the ensemble are tied; logistic regression and the MLP are slightly but reliably lower (about 0.008 AUROC).
- **The numbers differ slightly from `model_comparison.csv`** (CatBoost 0.676 vs 0.677, XGBoost 0.673 vs 0.672) because script 21 refits each model once with fixed settings (CatBoost 791 trees, as in script 06), whereas scripts 02 and 05 pick settings by validation search. Both are valid. (Since 6 Dec 2026 the headline table is `model_comparison_patient_ci.csv`, the table at the top of this page and Table I of the manuscript; `model_comparison.csv` is the older output of scripts 02-06.)
- **MLP: fixed on 30 Oct.** Script 04 used to store the "best epoch" weights with `state_dict().copy()`, which is a shallow copy, so it ended up using the weights from the last epoch, not the best one, and reported 0.660. Script 04 now keeps true copies and was rerun: MLP 0.668 (AUPRC 0.222, accuracy 0.616, sensitivity 0.617), the same as Script 21 finds, and `model_comparison.csv` is updated. The conclusion does not change (still 0.008 below CatBoost), and the tuned MLP in script 12 (0.674) is unaffected.
- Ensemble weights chosen on validation: 0.5 XGBoost, 0.5 CatBoost, 0 logistic regression.
- Test-set probabilities are saved in `data/preds_21.npz` (git-ignored) so the intervals can be recomputed without retraining.
