# What was done on 6 Dec 2026 (Larissa, with Claude Code)

All work is on branch `claude/vibrant-ramanujan-suegds` (pull request #15) unless it says main.
Commits by `larichiu` were made from Larissa's own computer (terminal); commits by `Claude` were made from cloud
sessions started by Larissa. Each commit that Claude wrote or helped with names it as author or co-author.

## 1. Terminal work (commits by larichiu, now on main through PR #16)

| What | Commits |
|---|---|
| Final report reviewed: tracked changes and comments in `8_final_deliverables/Final_report_LCcomments.docx`, accepted copy alongside; CRediT statement and roles updated | 11e72a7, 68ff65b, b0d6629, ae5b1fc, c06bdf5, bf4936a |
| Payer/specialty choice re-checked on validation only (script 23): +0.006 AUROC (0.003–0.009) | 488dc5a*, 346c3db |
| Table I re-run with the settings chosen on validation (script 21); CatBoost row now scores the deployed model (0.677) | 4c57560*, 51f1c18 |
| Repository tidied into `archive/` folders; clinical-utility analysis (script 26); SHAP stability, no-payer check, grouped cross-validation (scripts 24, 25); interface v2 | f3a7596*, 501503a, cc1a168, fa2e3ed, b71a365, 8b92bb0* |
| Report revised to match the code; reference list rebuilt from a reference library (`8_final_deliverables/references/`) | 12de7ef, c31191c |
| Packages pinned; script 27 for Fig. 2; MIMIC-IV analysis plan (no results yet); review of the French interface text | f7a336b, 32e3634*, 3fcda10 |

\* Claude listed as co-author.

## 2. This cloud session (session …HVzNg8ve)

| What | Where |
|---|---|
| Extended analyses: clinical utility, SHAP stability, grouped CV, feature ablations, model tuning (Optuna, focal loss, bagging, stacking: no AUROC gain), sex-gap mitigation, conformal, pseudo-temporal checks | `5_results/extended/` |
| Final model adopted: AUROC 0.685 (0.670–0.701), +0.008 over the original features; shuffled-label test 0.51 (no leakage) | `5_results/final_model/`, `scripts/31_final_model.py` |
| Interface redesign (bilingual, risk band, worklist demo, ADA 2026-aligned next steps) | became the live app in session 3 |
| Manuscript (Siham's version) updated with the final model, the shuffle test and a tuning sentence; all changes accepted into a clean copy; a picture of each change | `8_final_deliverables/Final report - final model numbers (clean).docx`, `8_final_deliverables/manuscript_changes/` |
| Presentation rebuilt with the 6 Dec numbers; script refreshed | `8_final_deliverables/presentation/` |

## 3. Other cloud sessions

| Session | What |
|---|---|
| …HVzNgBow | French interface text reviewed and fixed; interface v3 made the live `7_interface/app.py`; README link to the interface |
| …HVzNgAEJ | Merged main into this branch and resolved conflicts (duplicate files removed, both report versions listed) |

## Open for the team

- **Report: sign off `8_final_deliverables/Final_report_FINAL.docx`** (8 pages, clean). Every change behind it is a
  tracked change in `8_final_deliverables/archive/Final_report_LCcomments.docx` (Larissa's review, then the final-model
  update by "Claude"), with Larissa's 11 comments. Siham's 2 comments (in `archive/Final report Siham Comments.docx`)
  appear already handled: the section reference is now "Section V-D", and Table I's model names now wrap between words;
  check the table in Word.
- Speaker slots and the recording; the GenAI statement's model versions; the SHAP figure file still explains XGBoost.
