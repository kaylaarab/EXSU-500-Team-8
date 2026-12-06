# Slide deck (7-minute recorded presentation)

**Status (6 Dec 2026):** rebuilt with the 6 Dec numbers: Table I re-run, final model (AUROC 0.685), tuning
results and the shuffled-label test. Slide 9 changed the same evening to a live interface demo (old preview in `archive/slides_preview_before_live_demo/`). Speaker-slot assignment and the recording are still open.

**Deck link:** https://claude.ai/artifact/8oiLC7KM88GiUa4XX7xhxA
("30-Day Readmission Prediction — Team 8 Final Presentation (6 Dec numbers)"). Public: anyone with the link can view it
(since 6 Dec 2026); it exports to PowerPoint or PDF. The first deck (17 Nov) could not be opened from the
session that rebuilt it, so it was rebuilt rather than edited; its notes are in `archive/`.

Pictures of every slide: [`slides_preview/`](slides_preview/) (`00_all_slides.png` shows all ten). They are
rendered from the deck's files, so they match its layout closely but are not the deck viewer itself.

## Slides and their numbers

| # | Slide | Numbers shown | Source |
|---|---|---|---|
| 1 | Title | Team names | |
| 2 | Problem | 1 in 9 stays (11.4%) | `3_dataset/` |
| 3 | Data | 101,766 → 99,343 stays, 69,990 patients, 11.4% | `3_dataset/` |
| 4 | Protocol | Split 69,519 / 14,911 / 14,913; always "no" = 88.9% accuracy, 0% sensitivity | `5_results/main_models/` |
| 5 | Results | LACE 0.575; LR 0.667, XGBoost 0.673, MLP 0.674, CatBoost 0.677, ensemble 0.678 (6 Dec re-run); **final model 0.685 (0.670–0.701)**, AUPRC 0.239, gain +0.008 (0.003–0.014) | `5_results/main_models/model_comparison_patient_ci.csv`, `5_results/final_model/` |
| 6 | What helped | Optuna +0.001, focal +0.001, stacking +0.002, bagging −0.001, LightGBM −0.015; features +0.008; shuffled labels 0.51 | `5_results/extended/models_and_tuning.csv`, `5_results/final_model/shuffle_test.csv` |
| 7 | Cautionary result | 0.974 published; 0.964 / 0.640 / 0.614 | `5_results/ablations/fig2_smote_leakage.png` |
| 8 | Trust and fairness | Brier 0.093, ECE 0.007; bands 5.4 / 11.5 / 22.5%; sensitivity women 66% (62–70) vs men 58% (54–62), gap 8 points (was 10); age AUROC 0.72 → 0.64 | `5_results/final_model/` |
| 9 | Limits and live demo | Live app link (exsu-500-team-8-readmission.streamlit.app), 4 demo steps (higher-risk example → 23.3% high risk → Patient and family 23 of 100 → Français), result screenshot as fallback; interface uses the 8-input model (0.677) | live app, retaken 6 Dec 2026 after the interface fixes (PRs #24–#27): same framing as `7_interface/walkthrough/02_desktop_result.png` |
| 10 | Take-aways | +0.008 from features, nothing from tuning | |

Each slide has speaker notes with the script below; time ranges are in the notes.

## Still needed before recording
- [ ] Assign who presents which slide(s) ([A]/[B]/[C]/[D] in `presentation_script_draft.md`).
- [ ] Rehearse to the 7-minute limit, including the live demo on slide 9 (80 s, 5:15-6:35; timings rebalanced on 6 Dec 2026, evening, in the script and in the deck's speaker notes).
- [ ] Open the live app a minute before recording so it is awake.
- [ ] Record and upload per the course submission instructions.
