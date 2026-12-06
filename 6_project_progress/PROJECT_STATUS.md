# Where we stand: progress report

For the team, not for submission. Plain language, so everyone can follow the
state of the project without reading code.
**Last updated:** 2026-12-06 (see `progress_log.md` for the dated history). This replaces the earlier version of
17 Nov 2026, which had gone out of date; it stays in the git history.

## The problem in one sentence

Can we predict which diabetic patients will be readmitted within 30 days of discharge, using only what is known at
discharge? (Dataset: Diabetes 130-US Hospitals, 99,343 usable hospital stays, 11.4% readmitted.)

## Current status (6 Dec 2026)

| Item | Status |
|---|---|
| Manuscript | [`8_final_deliverables/Final_report_FINAL.docx`](../8_final_deliverables/Final_report_FINAL.docx), final; PDF and Word source both checked by hand at 8 pages (6 Dec); ready to upload |
| Final model | CatBoost with Platt calibration plus extra discharge-time features: test AUROC **0.685 (95% CI 0.670-0.701)**, see [`5_results/final_model/`](../5_results/final_model/README.md) (`scripts/31_final_model.py`) |
| Main model comparison (Table I) | [`5_results/main_models/model_comparison_patient_ci.csv`](../5_results/main_models/model_comparison_patient_ci.csv): logistic regression 0.667, XGBoost 0.673, MLP 0.674, CatBoost 0.677, ensemble 0.678 |
| Interface | v3 (English / French), 15 tests pass; **public** at <https://exsu-500-team-8-readmission.streamlit.app/>, no login, desktop, iPad and iPhone (checked on a real iPhone, 6 Dec). Deployed from larichiu's fork: sync the fork after each merge |
| Presentation | deck rebuilt with the 6 Dec numbers; slide 9 is the live interface demo; script with timings and demo steps in [`8_final_deliverables/presentation/`](../8_final_deliverables/presentation/); deck link in [`10_myCourses_submission/`](../10_myCourses_submission/README.md) |
| Repository | public, MIT licence ([`LICENSE`](../LICENSE)); model card, CRediT and Generative-AI statements final ([`statements.md`](statements.md)); course staff (`@AHooshiar`) has access |
| Commits | everyone commits under their own account: Siham (SIHAM KHALDOUN / Siham Khaldoun), Larissa (larichiu), Kayla (kaylaarab), Magalie (Mag000297); commits Claude made are authored "Claude" or carry a Co-Authored-By line |
| myCourses upload | checklist, report copies and the text to paste in [`10_myCourses_submission/`](../10_myCourses_submission/README.md) |
| Roles | data lead Siham; modelling leads Siham and Larissa; interface lead Larissa; writing leads Kayla and Magalie (`statements.md`) |

## Still to do (before Fri 11 Dec)

- [ ] **Make the slide deck public** (owner: Larissa). In the deck, Share › anyone with the link can view, so every
  member can open it to record and present.
- [ ] **Assign the four speaker slots** ([A] to [D] in `8_final_deliverables/presentation/presentation_script_draft.md`).
- [ ] **Record the presentation:** at most 7:00, all four members on camera and named in the first 30 seconds, live
  interface demo on slide 9 (open the app a minute early so it is awake). Rehearse once to time it.
- [ ] **Upload on myCourses:** report PDF and Word file, the recording (video file or private link, never committed to
  GitHub), the repository URL; put the recording link in the text to paste in `10_myCourses_submission/README.md`.
- [ ] **Peer evaluation:** each member submits their own form.

**After submitting:** keep the repository public and the app live until at least 1 May 2027 (both bonuses); keep
larichiu's fork and the Streamlit app; do not change the report unless the team agrees.

## Key dates

| Date | What | Weight |
|---|---|---|
| Mon 9 Nov | Midterm report | 20%, submitted |
| **Fri 11 Dec** | **Final deliverables:** manuscript (6-8 pages), 7-minute video, repository URL, peer evaluation | 45% |
| Fri 11 Dec | Optional bonuses: public repository (+3%), public interface (+2%) | both met |
| 1 May 2027 | Repository and interface must still be public and live | for the bonuses |

## Settled decisions (as used in the report)

- Predict **per stay**, split by **patient** (no patient in two sets).
- Binary label: readmitted within 30 days.
- Exclude death/hospice discharges.
- Class weights, **not** synthetic data.
- Tune on validation, score the test set once; report AUROC and AUPRC with patient-level confidence intervals, and
  always sensitivity alongside accuracy (the always-"no" baseline has 88.9% accuracy and 0% sensitivity).

## Where to find things

The main [`README.md`](../README.md) lists every folder (section "Repository structure") and the script run order.
What happened when: [`progress_log.md`](progress_log.md). Every model variation: [`5_results/model_variations_log.md`](../5_results/model_variations_log.md).
