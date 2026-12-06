# Progress log

Newest first. One entry per significant piece of work, added when it is finished. The current summary, to-dos and key dates are in [`PROJECT_STATUS.md`](PROJECT_STATUS.md).

## 2026-12-06 (final pre-submission check)

- **Full check against the specification** (Sections 5, 7, 8): report copies identical and 8 pages, every number
  traced to the result files, CRediT consistent with the commit history, links and tests checked. Fixes:
- **Report** (`Final_report_FINAL.docx` and `.pdf`, both folders): heading now "CRediT contribution statement",
  CRediT lines in author order, "the interface" added to the AI statement (same in `statements.md`). Still 8 pages;
  previous copies in `8_final_deliverables/archive/`.
- **Presentation:** timings rebalanced so the slide 9 live demo has 80 s (script and deck speaker notes); old script in
  `presentation/archive/`.
- **Tests:** interface 15 passed; the pipeline suite now skips its 6 data checks cleanly when the git-ignored dataset
  is absent (3 model checks pass). Counts and logs updated.
- **Consistency:** model card learning-curve and ceiling sentences, interface input count, CatBoost CI quoted as in
  Table I, shuffle range, the interface's "How this works" step 3 (EN/FR), model names kept only in the AI statement,
  author order in README and LICENSE.
- **`9_mimic_experimental/` removed:** the MIMIC-IV experiment was planned but never run (no results); it stays in the
  git history.

## 2026-12-06 (interface fixes live; presentation and status updated)

- **Interface fixes merged and live** (PRs #24 to #28): readable small text, the limits sentence as body text,
  Material icons instead of emoji, larger touch targets, French table headers and values, French charts; a cache fix
  so the live app picks up new files. All 16 screenshots in `7_interface/walkthrough/` and `examples/` retaken from
  the live app; checked on a real iPhone.
- **Presentation** (PRs #29, #30, #32): slide 9 shows the current app; the script has the four demo steps; the deck
  link is in `10_myCourses_submission/README.md`.
- **`PROJECT_STATUS.md` rewritten:** the 17 Nov sections had gone out of date (midterm tasks, "interface stays
  private", "licence proposed", "Larissa has no commits"); the file now holds only the current state and the open items.

## 2026-12-06 (slide 9 live demo; myCourses folder)

- **Slide 9 now presents the live interface demo** (spec 8.1: "demonstrate it on screen"): the app link, four demo
  steps (higher-risk example → 23.3% high risk → Patient and family, 23 of 100 → Français) and a result screenshot as
  fallback; speaker notes tell the presenter to switch to the app. Script, slide notes and previews updated; old
  previews in `8_final_deliverables/presentation/archive/slides_preview_before_live_demo/`.
- **New folder `10_myCourses_submission/`**: checklist of the four required uploads and the two bonuses, exact copies
  of the report PDF and Word file, and the text to paste in the submission box.

## 2026-12-06 (ready to submit)

- Larissa's fork synced; the live app shows the French drop-down fix (checked in a fresh browser).
- `Final_report_FINAL.pdf` and `Final_report_FINAL.docx` checked by hand: both 8 pages.
- Left before 11 Dec: record the 7-minute presentation (all four on camera, live interface demo), upload everything
  on myCourses, peer evaluations.

## 2026-12-06 (interface: French drop-downs)

- **French drop-downs fixed.** After switching to French, choices already selected (for example "Skilled nursing
  facility") kept their English text in the browser; the language switch now re-sends them, so they redraw in French
  (and back). The admitting-service list showed raw dataset codes ("InternalMedicine") in both languages; it now has
  English and French names. New test; 13 pass on Python 3.11 and 3.12. French walk-through screenshot retaken.

## 2026-12-06 (validation and data roles corrected)

- **CRediT:** Validation removed from Siham (data collection, curation and the original model runs are hers);
  Data curation and Investigation removed from Larissa (validation, final checks and visualizations are hers).
  Report still 8 pages; previous copy archived.
- **Siham: Conceptualization added** (team decision). Still 8 pages.

## 2026-12-06 (writing roles corrected; interface walk-through)

- **CRediT corrected:** Writing original draft removed from Siham and Larissa (the report was written by Kayla and
  Magalie; Siham and Larissa provided edits only). The dash after "Writing" dropped in all roles. Report still 8 pages;
  previous copy archived.
- **Interface README rebuilt** around the public link: device table (desktop, iPad, iPhone; one link that scales),
  what each tab shows, how it was built, and a 7-step screenshot walk-through (`7_interface/walkthrough/`). The main
  README now leads with the live link and the walk-through.

## 2026-12-06 (CRediT and roles settled; merged to main)

- **CRediT updated** in the report and `statements.md`, checked against the commit history: Siham + Formal analysis,
  Investigation, Visualization, Writing – original draft; Kayla + Project administration. Larissa's Conceptualization
  and Resources stay: done outside the repository (idea and verbal feedback passed to Siham so that one person ran the
  model testing). Report still 8 pages; previous copy archived.
- **Leads:** data Siham; modelling Siham and Larissa; interface Larissa; writing Kayla and Magalie.
- **Interface public** at https://exsu-500-team-8-readmission.streamlit.app/ (deployed by Larissa from her fork; checked
  at desktop, tablet and phone widths in a fresh browser, no login).

## 2026-12-06 (team decisions recorded)

- **Decisions confirmed by Larissa:** MIT licence; GenAI statement keeps the ChatGPT model name as written in `statements.md`; the midterm that
  was submitted is Siham's `EXSU500 Team8 Midterm paper (final version)` (uploaded 9 Nov). Kayla's
  `midterm paper (final version)` pair moved to `2_midterm_report/archive/` (unchanged).
- **Interface checked at three screen sizes** (desktop 1440 px, tablet 820 px, phone 390 px): no sideways scrolling,
  disclaimer visible at the top, tabs scroll on the phone. One public Streamlit URL will serve all three.

## 2026-12-06 (final check against the specification)

- **Report polished** (`8_final_deliverables/Final_report_FINAL.docx`, still 8 pages, abstract 248 words): citation
  spacing, IEEE subheading style, left-aligned references, Fig. 2 caption, shuffled-label range corrected to 0.51-0.52,
  AI model names (as in the Use of Generative AI statement, `statements.md`). Author order kept. List in `COMMENT_RESPONSES.md`.
- **Repository checked against Section 5.4:** README now has the HCUP CCS download step and a full run order
  (scripts 00-31); `MODEL_CARD.md` covers the best (final) model as well as the interface model; `requirements.txt`
  adds optuna and fairlearn; `6_project_progress/statements.md` now holds the final CRediT and GenAI statements (draft
  archived); interface runs on Python 3.11 and 3.12 (12 tests pass on both); interface comparison table and stale
  status pages updated; duplicate root `GAP_ANALYSIS_AND_UI_PLAN.md` moved to `6_project_progress/archive/`.

## 2026-12-06 (review comments answered)

- **All 13 review comments answered** in `8_final_deliverables/COMMENT_RESPONSES.md` (Siham's 2, Larissa's 11). Two
  need the team: author order and the ChatGPT model name. ADA Standards of Care Section 16 confirmed for the 14-20%
  readmission figure.
- `Final_report_FINAL.docx` updated: [9] removed from the 11% sentence (Larissa's comment 4); still 8 pages. The
  history file is now `8_final_deliverables/Final_report_FINAL (tracked changes and comments).docx`; the earlier FINAL
  is in `archive/` as `Final_report_FINAL (before comment answers).docx`.

## 2026-12-06 (final report combined)

- **One final report.** The final-model update (AUROC 0.685, shuffled-label test, model-tuning sentence, Table I row)
  was re-applied as tracked changes (author "Claude") on top of Larissa's review, in
  `8_final_deliverables/archive/Final_report_LCcomments.docx`. Accepting every change and removing the comments gives
  `8_final_deliverables/Final_report_FINAL.docx` (8 pages, abstract 250 words). A few repeated sentences were cut, as
  tracked deletions, to stay within 8 pages. Superseded drafts moved to `8_final_deliverables/archive/`.
- **Final model re-run** (`scripts/31_final_model.py`, after `scripts/01_preprocess.py` on a fresh download): every
  output table matched the committed one exactly.

## 2026-12-06 (3) (Larissa, with Claude Code)
- Final-model update added to Larissa's reviewed report as tracked changes: `8_final_deliverables/Final_report_LCcomments_final_model (tracked changes).docx` (13 changes, pictures in `manuscript_changes/LCcomments_version/`). Each change needs team approval in Word.
- `Final_report_LCcomments_accepted.docx` (its base) moved unchanged to `8_final_deliverables/archive/`.

## 2026-12-06 (2) (Larissa, with Claude Code)

- **Final model adopted** (`scripts/31_final_model.py`, `5_results/final_model/`): CatBoost plus features known at discharge, AUROC 0.685 (0.670–0.701), +0.008 (0.003–0.014) over the original features; shuffled-label test 0.51, so no leakage. Model tuning (Optuna, focal loss, bagging, stacking) gave no AUROC gain (`5_results/extended/`).
- **Manuscript (Siham's version) updated** with the final model, the shuffle test and a tuning sentence, all accepted into `8_final_deliverables/Final report - final model numbers (clean).docx`; pictures of each change in `8_final_deliverables/manuscript_changes/`. It still has to be combined with `Final_report_LCcomments.docx`.
- **Presentation rebuilt** with the 6 Dec numbers (new deck link and slide pictures in `8_final_deliverables/presentation/`).
- Summary of all 6 Dec work, terminal and cloud: [`session_summary_2026-12-06.md`](session_summary_2026-12-06.md).

## 2026-12-06 (Larissa)

- **Final report reviewed** (`8_final_deliverables/Final_report_LCcomments.docx`, with tracked changes and comments, plus `_accepted.docx` with every change accepted). The review covers wording, citations (seven missing references added as [23] to [29]), the CRediT statement, and a check of each number against the results files. Siham's version is kept unchanged in `8_final_deliverables/archive/`.
- **Payer and specialty choice re-checked on validation only** (`scripts/23_validation_feature_check.py`). Keeping the two columns adds 0.006 AUROC on validation (95% CI 0.003 to 0.009), so the choice stands without using the test set. The model is unchanged.
- **Table I re-run with the settings chosen on validation** (`scripts/21_patient_level_cis.py`). The script had kept the first XGBoost and CatBoost settings, not the selected ones. The CatBoost row now scores the deployed model (0.677, as in the interface and model card). The MLP moved from 0.668 to 0.674 with no code change, which is run-to-run variation between machines, so it is now tied with CatBoost; only logistic regression stays reliably lower. Details: `5_results/main_models/README.md`. The report now uses these numbers (see the next entry).
- **Repository tidied, nothing deleted.** Drafts and superseded files moved into `archive/` folders (midterm, manuscript, old interface, old sex-sensitivity result), each with a README saying what is there. Larissa's extended analyses added (first drafted on a separate branch, PR #13): clinical utility (`scripts/26_clinical_utility.py`, renumbered because 23 was taken), SHAP stability and a no-payer check (script 24), and repeated cross-validation grouped by patient (script 25). Results and a README are in `5_results/extended/`. The literature gap analysis is in `6_project_progress/gap_analysis_and_ui_plan.md`.
- **Interface v2** (`7_interface/app.py`): new layout with the form beside the result, a colour scale for the risk band, readable labels in the explanation chart, and separate tabs for performance and for fairness and limits. Same model and same scores as v1 (a test checks both examples). v1 is kept in `7_interface/archive/v1/`.
- **Commit history.** Larissa's earlier commits were rewritten so larichiu is the only author and committer; Claude is listed as co-author only on commits that add analysis (scripts 21 and 23). File contents did not change. **If you cloned before 6 Dec, run `git fetch origin && git reset --hard origin/main`** (save any local work first).
- **Still open for the team:** the SHAP figure file in `5_results/main_models/` still explains XGBoost (the text no longer relies on it); the ChatGPT model version in the Generative AI statement needs confirming; `statements.md` still says only Siham and Kayla have committed and that the licence is proposed. (Fig. 2 now has `scripts/27_figure2_leakage.py`; the E09 claim and the Data percentages are fixed in the report.)
- **Report revised to match the code** (tracked changes by larichiu in `8_final_deliverables/Final_report_LCcomments.docx`, accepted copy alongside; 8 pages). Table I, the abstract, Results and Conclusion use the 6 Dec re-run. The learning-curve sentence now says gains were slowing but had not stopped (CatBoost +0.005 and logistic regression +0.006 from 40% to 80% of the data; about +0.007 predicted for twice the data). The sex result now gives the paired gap (0.103, 95% CI 0.046 to 0.160), the share of readmissions missed in each group, and the cost of separate thresholds (0.005 accuracy, after which the gap is no longer significant). New clinical-utility sentences come from script 26: flagging the top 20% catches 38% of readmissions with 22% of those flagged readmitted, and the high band is readmitted 3.9 times as often as the low band. The decision-curve claim is limited to thresholds of 4% to 40%, where the model beats both reference strategies. SHAP is described from the CatBoost refits (script 24). The +0.004 claim with no script (E09) is removed. The Methods now describe the ensemble weights chosen on validation, the tuning grids, the pytest suite and the one-row-per-patient leakage experiment. The Data section percentages are recomputed on the 99,343-stay cohort. Grouped cross-validation (script 25) is reported. References are renumbered in order of first citation; Tan [4] is no longer cited as a study of this dataset; every DOI and link was opened and works; the NeurIPS papers and Gupta now have links. The CRediT entry for Larissa lists the analysis and software work.
- **Reference list rebuilt from a reference library** (`8_final_deliverables/references/`). Metadata came from each DOI record and was formatted with the official IEEE style. The list fixes author names (for example S. S. Chowdhury and the ADA committee entry), adds missing volumes, pages and article numbers, and gives every entry a working DOI or link. The EndNote field codes were removed from the report, so updating citations in Word no longer overwrites the list. The library imports into EndNote, Zotero or Mendeley.
- **MIMIC-IV experiment started** (`9_mimic_experimental/`), as an optional bonus the instructors approved. Larissa holds the PhysioNet credentials. The analysis plan (`PROTOCOL.md`) was committed before any script ran on the real data. Only aggregate results are committed; no MIMIC data go into the repository.

## 2026-11-17 (2)

- **Presentation materials moved into their own subfolder** (`8_final_deliverables/presentation/`): `presentation_script_draft.md` plus a new `slide_deck_notes.md` pointing to the built 10-slide deck (Claude Artifact link, slide-by-slide content table, figures list). Verified every number on the deck against the current repo (CatBoost 0.677, XGBoost 0.673, sex-gap 62%/52%) — no corrections needed, the deck was already built from the corrected figures. Updated `8_final_deliverables/README.md`'s presentation row to point at the new folder.

## 2026-11-17

- **Reference-reading confirmation: done for all references.** Closes the biggest open item flagged since the midterm stage (`4_benchmarking/team_literature_log.md`, `PROJECT_STATUS.md`). Removed the corresponding "needs human reading" flags from `manuscript_draft.md`, `manuscript_outline.md`, and `8_final_deliverables/README.md`.
- Built `Manuscript_Draft.docx` (IEEE two-column, all 3 figures embedded, 6 pages) and a slide deck with speaker notes for the recorded presentation.
- Remaining open items: Larissa's and Magalie's CRediT line confirmation, GenAI statement sign-off, speaker-slot assignment, the actual recording.

## 2026-11-10

- **Two-reviewer audit of the final deliverables** (one pass reviewing against the course rubric, one pass verifying every quantitative claim against its source file) found several real issues, now fixed:
  - **The "new best model" claim from 2026-11-09 (AUROC 0.679, stacking/wider-search) does not hold.** The 2026-11-09 run of `scripts/22_stacking_and_wider_search.py` used a local `data/*.csv` that had silently drifted from the documented cohort (15,219 test rows including death/hospice discharges, instead of the correct 14,913) — the same drift caught and fixed earlier in `8_final_deliverables/test_pipeline_integrity.py`, but that fix was never propagated to this script's already-logged results. Rerun on the corrected cohort: stacking +0.0016 AUROC (CI -0.0011 to +0.0042) and the wider search +0.0011 (CI -0.0024 to +0.0046) — **neither is statistically significant.** CatBoost alone (AUROC 0.677) remains the practical best model. Corrected everywhere this was cited: `manuscript_draft.md` (abstract, Table I, Section V-B, conclusion), `MODEL_CARD.md`, `PROJECT_STATUS.md`, `manuscript_outline.md`, `5_results/model_variations_log.md` (regenerated via `scripts/build_experiment_log.py`, now stating the correction explicitly).
  - **Manuscript abstract was 282 words**, over the course's 250-word cap; trimmed.
  - **XGBoost's accuracy/sensitivity/specificity disagreed** between `5_results/main_models/model_comparison.csv` and `model_comparison_patient_ci.csv` (two independent refits, both at threshold 0.5) by far more than any other model. Standardized on the newer `model_comparison_patient_ci.csv` numbers (used by the manuscript) in `README.md` too, with a note explaining the discrepancy as run-to-run refit variance, not a threshold bug.
  - **Table I lacked a threshold disclosure**: the five original models use a fixed 0.5 threshold, but the two post-midterm rows use the validation-ROC Youden threshold — added a footnote so accuracy/sensitivity/specificity aren't compared across that line.
  - **CRediT statement in the manuscript read as finished** (specific roles for all four members) while `6_project_progress/statements.md` shows Larissa Chiu's and Magalie Achim's roles as still "TBD" and the repo's commit history so far only has Siham and Kayla. Marked the manuscript's table as proposed/unconfirmed for those two members pending their own sign-off.
  - Minor fixes: a cited literature recall range excluded the worst value (0.017-0.143 -> 0.002-0.143, Emi-Johnson & Nkrumah); a stray unedited editorial bracket in Discussion VI-A; the presentation script's disclaimer slide had softened `MODEL_CARD.md`'s "not a medical device / not for clinical use" language; `8_final_deliverables/README.md`'s status table overstated how finished the manuscript, presentation script and repo items actually are (presentation numbers are still as of 2026-10-25, not "refreshed" as previously claimed); References section reformatted from a run-on sentence into numbered entries (full bibliographic detail still pending).
  - Not changed: the already-submitted midterm `.docx` (can't be revised); LICENSE confirmation and full reference formatting/reading (team action items, correctly already flagged as open).

## 2026-11-09

- **Sex-gap discrepancy reconciled — reverses the midterm report's claim.** The three conflicting analyses flagged 2026-10-30 (below) are resolved in favour of Script 18, the only one that follows the stated protocol (patient-level bootstrap, the deployed calibrated model, its real 11.6% operating threshold): female sensitivity 0.622 [0.580, 0.662] vs. male 0.519 [0.476, 0.555], **CIs do not overlap — the gap is statistically significant.** This directly contradicts the midterm report's "not significant" conclusion, which came from `scripts/07_sensitivity_by_sex.py` (row-level bootstrap, an arbitrary 0.5 threshold on uncalibrated scores, a freshly-retrained non-deployed model — none of which match the protocol). The midterm report was already submitted and can't be revised; the final manuscript must use the Script 18 finding instead. Script 07's docstring now flags it as superseded; `2_midterm_report/material_for_final_report.md` carries the full correction and a ready-to-use manuscript sentence; `8_final_deliverables/presentation_script_draft.md` and `manuscript_outline.md` updated to match. `MODEL_CARD.md` already had the correct number and needed no change.
- **Added a true stacked meta-learner and a wider CatBoost hyperparameter search** (`scripts/22_stacking_and_wider_search.py`, logged as E81-E83). Both give a small, statistically significant gain over the single-CatBoost baseline: AUROC 0.674 -> 0.679 (paired patient-level bootstrap CI excludes 0 for both). This is the new current best and confirms, rather than breaks, the ~0.68 ceiling documented across 80+ earlier experiments.
- **Repo rename:** `kaylaarab/EXSU-500-` is now `kaylaarab/EXSU-500-Team-8` (GitHub auto-redirects old links/pushes). Update local clones' `origin` URL when convenient.
- **Started final deliverables** (`8_final_deliverables/`): manuscript outline and presentation script already existed in draft from 2026-10-25; both updated for the sex-gap correction and the new best model.

## 2026-10-30

- **Midterm report built end-to-end** (`2_midterm_report/Midterm_Report_Claude_Draft.docx`, IEEE two-column, Times New Roman, single-column title/abstract + two-column body). Covers exactly the six required sections (problem statement/clinical motivation, literature synthesis, quantitative dataset description, evaluation protocol, candidate models, work plan with roles and risks) and all 17 references; results tables and findings were deliberately left out since the midterm rubric does not score a results section — that content is saved in `2_midterm_report/material_for_final_report.md` for the final manuscript instead. Every item needing human sign-off (unread references, unassigned roles, draft statements) is highlighted yellow in the file itself. Author order: Siham Khaldoun listed first. Roles recorded: data lead and modelling lead — Siham Khaldoun; interface lead and writing lead — still TBD, flagged for Kayla/Magalie/Larissa to decide.
- **Sensitivity-by-sex re-analysed independently** (`scripts/07_sensitivity_by_sex.py`, `5_results/fairness/sensitivity_by_sex.csv`): bootstrap 95% CIs on the test set at the default 0.5 threshold, across all four models. Gap is consistent in direction (female sensitivity higher than male by 0.04-0.05) but CIs overlap in every case, so not statistically significant at this threshold/sample size. **This does not yet match two earlier analyses in the repo** — Script 20's sex-specific-threshold experiment (gap 10 points narrowing to 4.5 with a sex-specific threshold) and the interface's own built-in subgroup audit (gap of about 10 points at the 11.6% operating threshold). All three use different thresholds and/or CI methods on the same underlying model. **Open item:** reconcile into one number before the final manuscript cites a sensitivity-by-sex finding.
- **Git history pollution recurring:** merges from the `skhaldoun/EXSU-500-` fork (via PRs from that fork) keep reintroducing the pre-rewrite commit history into `main` (happened 3 times since the authorship fix). No file content has ever been affected (`git diff` between the clean commit and the polluted tip is always empty), but commit counts balloon. Recommended fix: delete the `skhaldoun/EXSU-500-` fork; not yet done.
- **Patient-level confidence intervals for all headline models (Script 21, `5_results/main_models/`).** Resampling patients (1,000 times): AUROC LogReg 0.668 (0.652-0.683), XGBoost 0.673 (0.657-0.689), CatBoost 0.676 (0.660-0.692), ensemble 0.676 (0.660-0.692), MLP 0.668 (0.652-0.686); sensitivity 0.547 / 0.561 / 0.555 / 0.560 / 0.617 beside accuracy 0.670 / 0.673 / 0.672 / 0.674 / 0.616. Versus CatBoost: XGBoost -0.003 and ensemble 0.000 (tied), LogReg -0.008 and MLP -0.008 (reliably lower). **Bug found in Script 04:** the MLP's 'best epoch' weights are saved with a shallow copy, so the last epoch is used; the main-table MLP (0.660) was understated by about 0.008. **Fixed and rerun the same day:** MLP now 0.668 (AUPRC 0.222, accuracy 0.616, sensitivity 0.617, specificity 0.616); `model_comparison.csv`, README, benchmarking, dataset report and status updated.
- **Teammates' uploads merged, nothing overwritten:** Kayla's `intro + lit review IEEE.docx` (about 2,800 words) and Midterm report (4), Magalie's midterm report (3), in `2_midterm_report/`. We have not reviewed their content; the 15-reference reading requirement still stands.

## 2026-10-26

- **Repository audit (all folders, both repos).** Removed two stray empty-ish files at the repo root (`11`, `12`), refreshed README, PROJECT_STATUS and the folder READMEs for the work done since 23 Oct (scripts 12-20, interface, model card, statements), marked finished benchmarking items as done, and listed Magalie's and Kayla's midterm files.
- **Codespaces rehearsal.** We cannot create a real Codespace from the working environment, so we ran the same steps in a clean clone with a fresh Python 3.12 environment: `pip install -r 7_interface/requirements.txt` succeeded (streamlit 1.66, catboost 1.2.10, pandas 3.1, numpy 2.5.4), `streamlit run 7_interface/app.py --server.port 8501 --server.headless true` answered the health check within 2 seconds, and a headless browser got 5.1% (LOW) and 27.3% (HIGH) for the two examples with no page errors. One finding: right after a fresh page load, the high-risk example sometimes gives 27.1% instead of 27.3%. In those runs the Race box showed *AfricanAmerican* (the first option) instead of the default *Caucasian*, so the form sent a different race than the one displayed. It happens only when the example button is clicked very soon after the page opens, and is not fixed yet. Still to do: start a real Codespace on GitHub.
- **Interface examples:** `7_interface/examples/low_and_high_risk_examples.md` writes out one low-risk (5.1%, LOW) and one high-risk (27.3%, HIGH) example with inputs, outputs and main drivers.
- **Interface team access:** Added Codespaces setup (`.devcontainer/`) and `7_interface/TEAM_ACCESS.md` so teammates can run the private demo in the browser with nothing installed. Not yet tested on GitHub. Interface remains private and undeployed.

- **Learning curve (Script 19): corrects the 'ceiling' claim.** CatBoost AUROC 0.640 (5% of training data) to 0.677 (100%), still gaining about 0.005 per doubling; logistic regression plateaued at 0.668. Extrapolation: about 0.683 with 2x data, about 0.69 with 5x (indicative only). So the information limit is soft and low (about 0.68-0.70), not a hard wall; model card, midterm draft, presentation script and dataset report reworded.
- **Sex gap investigated (Script 20).** Cause: weaker separation for men (AUROC 0.658 vs 0.694; slope 0.90), not direct use of sex (SHAP rank 23/49). Sex-specific thresholds cut the sensitivity gap from 10 to 4.5 points at -0.004 accuracy (CI of the residual gap includes 0). Sex-specific models are worse. Ethical review needed before any sex-specific rule.
- **Interface:** prototype notice moved above the tabs (it was below the content), explanation chart made readable, local config hides the Deploy button, requirements loosened, run instructions added for Windows. Screenshots sent to the user. Magalie (`Mag000297`) made her first commit: a midterm report draft (`2_midterm_report/Midterm report (2).docx`).

## 2026-10-25

- **Stronger deep models finished (Script 16).** RealMLP 0.669 (reliably -0.008 vs CatBoost), TabM 0.674 (-0.003, not reliable; best AUPRC 0.235), FT-Transformer 0.675 (-0.002, not reliable); CatBoost 0.677. No deep model wins; the model family does not matter here. Training was shortened (TabM 8 ensemble members, FT-T 15 epochs). **Operational finding:** the cloud machine is suspended and rebooted when the session is idle, which kills background jobs; long jobs only progress while the session is active, so they are checkpointed and watched in active waits.

- **Reproducibility check passed.** A fresh clone of the GitHub repo, with only the UCI CSV added, rebuilds splits that are byte-identical to ours (same MD5 for train, validation and test). `requirements.txt` resolves. `8_final_deliverables/` added (7-minute presentation script draft, manuscript outline).

- **Required repo items drafted:** `MODEL_CARD.md`, `LICENSE` (MIT, proposed: team to confirm), `6_project_progress/statements.md` (CRediT and Generative-AI drafts; each member must complete their own lines). **Midterm draft text** for every required section in `2_midterm_report/midterm_draft_for_editing.md`, with a table showing which references have actually been read (none yet by a human) and a rubric checklist.
- **Interface upgraded:** example-patient buttons (lower-risk 5.1% / higher-risk 27.3%), calibration and decision-curve figure and subgroup audit table in the results tab; still private and undeployed by decision of the team.

- **Calibration, decision curves and subgroup audit (Script 18, `5_results/evaluation/`).** Brier 0.094 (raw class-weighted score 0.219), ECE 0.007, slope 0.96: well calibrated after Platt scaling. Model has higher net benefit than flag-everyone or flag-no-one at all thresholds 2-40%, modestly. Audit: sensitivity 0.62 for women vs 0.52 for men (non-overlapping CIs); no reliable race difference between the two large groups; AUROC lower in patients 70+ (0.64) than under 50 (0.72); small race groups cannot be assessed.

- **Demo interface built and tested (`7_interface/`, Script 17).** Streamlit app with the required prototype notice, a risk calculator (calibrated %, risk band, observed rate per band on test patients: 5.6% / 11.5% / 21.8%, SHAP explanation), a results tab, input checks, and refusal to score patients who died or went to hospice. Tested with Streamlit's test harness (default, high-risk and excluded cases, no exceptions). Not deployed: public deployment is the team's decision (steps in `7_interface/README.md`).

- **Tuning and embeddings finished (Script 12).** Tuned one-hot MLP 0.674 per seed (0.678 averaged, accuracy 0.630, sensitivity 0.619); entity embeddings 0.668 (no gain, -0.005); wider CatBoost search 0.676 (no gain). Tuning brings the neural net level with CatBoost; nothing beats it. The 5-hour machine-restart problem is handled by checkpointing.
- **Script 16 (RealMLP, TabM, FT-Transformer) started;** finished the same day, see the entry above. Demo interface built (`7_interface/`).

## 2026-10-24

- **Larissa's reading folder** (`4_benchmarking/LARISSA/`): 22 papers from PubMed and PhysioNet-based (MIMIC) studies, with abstract-based summaries, links, licence-compliant local copies (14 files stored; the rest link-only), the PhysioNet dataset access table (MIMIC-IV, eICU, MIMIC-IV-Note are credentialed and not allowed for the project; the MIMIC-IV demo is open) and rules for PhysioNet material. 74 PubMed candidates are in `pubmed_candidates.md`.

- **LACE benchmark and comorbidity features (Script 15).** LACE alone: AUROC 0.575 (our model 0.677), conventional cut-off catches 27% of readmissions. Adding LACE, Charlson score and flags, or 3-digit diagnoses to CatBoost: no gain (changes between -0.0001 and +0.0004). Negative result; the model already uses this information.
- **EmbPred30 test finished (Script 11, with sensitivity):** SMOTE before CV scores AUROC 0.964 / accuracy 94.2% / sensitivity 89%; on real patients only, 0.640 with sensitivity 3%.

- **Consolidated experiment log created** (`5_results/model_variations_log.md` and `.csv`, built by `scripts/build_experiment_log.py`): all 63 model variations in order, with AUROC, AUPRC, accuracy, sensitivity, specificity and the take-away for each, plus the hyperparameter searches. Rerun the script after each new experiment.
- **Results moved into `5_results/`** (`main_models/`, `ablations/`) and the data profile into `3_dataset/profile_tables/`; all scripts and docs updated.
- **Machine restarted overnight**, killing three background runs (first-encounter combined-target test, SMOTE-leakage rerun with sensitivity, embedding/tuning experiment); relaunched in sequence.

## 2026-10-23

- **Target definitions compared (Script 13).** Within-30-days vs rest: AUROC 0.675; any readmission vs none: 0.696; within 30 days vs never (dropping later readmissions): 0.728. Higher scores come from an easier question (T3 is not a usable task), so the 30-day target stays the headline. Also corrected an overstatement: CMS penalizes hospitals for 30-day readmissions of six conditions, not diabetes itself.
- **SMOTE-before-CV test (Script 11).** First run: AUROC 0.964 and accuracy 94.2% when SMOTE is applied before 6-fold CV and synthetic rows are scored, vs 0.640 on real rows only and 0.614 with SMOTE kept inside training folds. Reproduces EmbPred30's claim via the protocol alone. Rerun with sensitivity in progress.

- **Patient-history features re-tested on the current pipeline (Script 08):** 0.675 to 0.682 AUROC, paired gain +0.007 (CI +0.003 to +0.011), now reliably positive. Depends on `encounter_id` order being chronological (unverifiable).
- **Accuracy always reported next to sensitivity** (team rule): scripts 02-06, 09, 12 and every results table updated; benchmarking now shows accuracy and sensitivity for each published source. Key finding: the Cureus 2025 benchmark's 0.89 accuracy equals the always-"no" baseline and it catches only 1.7% of readmissions with XGBoost.

- **Repo reorganised into numbered topic folders** (`1_course_materials`, `2_midterm_report`, `3_dataset`, `4_benchmarking`, `5_results`, `6_project_progress`, plus `scripts/`). Both repos mirror the same branch.
- **Benchmarking folder rebuilt.** New `benchmarking_report.md` with a 21-source table (links, how much we read, local copies), `sources.csv`, abstracts, and four open-licence papers downloaded. Reading the papers corrected three errors in our earlier notes: EmbPred30 *does* keep one encounter per patient and *does* exclude death/hospice; the 99,343-encounter cohort belongs to the 2026 ceiling audit; the SMOTE benchmark is Gupta and Choudhary 2026.
- **EmbPred30 (0.974 AUROC) review added** (`4_benchmarking/embpred30_review.md`): Siham's assessment, our check against the PDF text, and our own experiment (Script 11).
- **Death/hospice ablation (Script 10).** Training with or without those rows gives the same score on a common test set (paired AUROC difference −0.0003, CI −0.003 to +0.002). Exclusion is justified for validity and comparability, not for score; the 0.005 "inflation" only appears when scoring the easy rows. Dataset report updated.
- **Specialty and payer adopted in the main pipeline.** All models retrained: CatBoost 0.677, ensemble 0.676, XGBoost 0.672, LogReg 0.668, MLP 0.660 AUROC. SHAP refreshed.
- **SMOTE ablation finished (Script 09).** SMOTE-NC is reliably worse than class weights (−0.02 to −0.10 AUROC). A control with plain random oversampling matched class weights, so the pipeline is sound.
- **Sensitivity analyses finished (Scripts 07, 08).** Keeping specialty+payer: +0.008 AUROC. First-encounter-only: 0.652. Patient-history features: about +0.006 (borderline).
- **Dataset analysis report written** (`3_dataset/dataset_analysis_report.md`): data quality, 10-decision log with trade-offs, encounter vs patient level, why no synthetic data, bias, open items.
- **Fixed three problems in our first-pass pipeline:** the A1C feature bug ("None" read as missing), admission/discharge IDs treated as numbers, and unexcluded death/hospice rows. Raw data and split CSVs removed from the repo (course rule) and git-ignored.
- **Entity-embedding / tuning experiment (Script 12) written and queued.**

## Earlier (2026-10-15 to 2026-10-20)

- Baseline, logistic regression and XGBoost pipeline with patient-level split and bootstrap CI (Siham).
- SHAP interpretability, MLP, ICD-9 grouping, CatBoost, ensemble (Siham).
- First midterm report draft (Kayla, Oct 17-18); course PDFs added (Oct 20).
