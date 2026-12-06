# Answers to the review comments (6 Dec 2026)

The report to submit, [`Final_report_FINAL.docx`](Final_report_FINAL.docx), has every tracked change accepted and
every comment removed. This file records what each comment asked and how it was settled, so nothing is lost. The same
report with all tracked changes and Larissa's comments still visible is
[`Final_report_FINAL (tracked changes and comments).docx`](Final_report_FINAL%20(tracked%20changes%20and%20comments).docx).

**All 13 comments are settled.** Author order kept as is, and the ChatGPT model name added to the GenAI statement (6 Dec, Larissa).

## Siham's comments (in `archive/Final report Siham Comments.docx`)

| # | Comment | Answer |
|---|---|---|
| S1 | Table I: "the Model column is too narrow, so names wrap mid-word" | **Settled.** Larissa rebuilt Table I on 6 Dec; names now break only between words or at the hyphen ("Stacked meta-learner"). No change needed. |
| S2 | "Is it F or D???" on "(Section V-F)" in the fairness limitation | **D.** Sex subgroups are in Results, subsection D ("Subgroup performance"). Larissa had already corrected it to "Section V-D". |

## Larissa's comments

| # | Comment | Answer |
|---|---|---|
| 2 | Author order: Kayla first here, Siham first on the midterm | **Settled:** order kept as is (Kayla, Siham, Magalie, Larissa), confirmed by Larissa on 6 Dec. |
| 3 | Check that ADA Standards of Care Section 16 [1] gives 14-20% and "roughly twice" | **Confirmed.** Section 16 (2024, 2025 and 2026 editions): "For people with diabetes, the hospital readmission rate is between 14% and 20%, which is nearly twice that for people without diabetes." No change needed. |
| 4 | Remove [9] (Strack, first encounters only) from the 11% sentence | **Done** (tracked deletion by "Claude"). [9] stays in the reference list because it is still cited for HbA1c in Related work, so the numbering does not change. |
| 5 | Removed the +0.004 from an unsaved scratch run; CI sources listed | Note on an edit already made. **No action.** |
| 6 | SHAP ranks now come from CatBoost (script 24) | Note. **No action.** The XGBoost SHAP figure in `5_results/main_models` is still not used. |
| 7 | EmbPred30 article checked (80/20 row split, best AUROC 0.6079) | Note. **No action.** |
| 8 | Which ChatGPT model was used? | **Done:** the ChatGPT model is named in the Use of Generative AI statement (named by Larissa on 6 Dec); the Claude models were added there from the commit history. See `6_project_progress/statements.md`. |
| 9 | Reference list rebuilt from DOI records (IEEE CSL) | Note. **No action.** Library in `references/`. |
| 10 | Length: 8 pages is the maximum; check the PDF page count | **Checked.** `Final_report_FINAL.docx` is **8 pages** in LibreOffice ([PDF](Final_report_FINAL.pdf)), with a few lines to spare on page 8 (repeated text was cut to make room for the final model). Word can lay pages out slightly differently: export to PDF from Word and confirm 8 pages before submitting. |
| 11 | Table I updated to the 6 Dec re-run | Note. **No action.** The final-model row was added below it. |
| 12 | Data percentages recomputed on the 99,343-stay cohort | Note. **No action.** |

## Final polish after the review (6 Dec 2026, evening)

Applied to `Final_report_FINAL.docx` only (not marked in the tracked-changes file); the version before it is
`archive/Final_report_FINAL (before final polish).docx`. Still 8 pages; abstract 248 words.
- Citation spacing in 12 places (e.g. "measure. [1, 2]" to "measure [1, 2].", "[3]to" to "[3] to").
- Abstract: "The calibrated CatBoost model was well calibrated" to "After Platt scaling, CatBoost was well calibrated".
- Results: the shuffled-label range is now 0.51 to 0.52 (final features, `5_results/final_model/shuffle_test.csv`);
  the earlier 0.48 to 0.53 mixed in the runs on the original features.
- Fig. 2: the loose paragraph under the caption was merged into the caption.
- Subheadings numbered "A." instead of "A-" (IEEE style) and kept with the text that follows; references left-aligned.
- GenAI statement: model names added (above).

## CRediT update (6 Dec 2026, later the same evening)

Applied to `Final_report_FINAL.docx` only; the version before it is `archive/Final_report_FINAL (before CRediT update).docx`.
- Siham Khaldoun: added Formal analysis, Investigation, Visualization and Writing – original draft (backed by her commits).
- Kayla Arab: added Project administration (repository owner; assembled the report on 2 Dec).
- Larissa Chiu: unchanged. Conceptualization and Resources were contributed outside the repository (see `../6_project_progress/statements.md`).
- "Use of generative AI statement" heading now set in the same small capitals as the CRediT heading; an empty spacer
  line above it was removed so the report stays at 8 pages.

## Writing-role update (6 Dec 2026, last change)

Previous copy: `archive/Final_report_FINAL (before writing-role update).docx`.
- Writing original draft removed from Siham and Larissa: the report was written by Kayla and Magalie; Siham and Larissa
  provided edits (Writing review & editing).
- The dash after "Writing" dropped in every CRediT role ("Writing original draft", "Writing review & editing").
- The empty line above the AI-statement heading restored; still 8 pages.

## Validation and data-role update (6 Dec 2026, last change)

Previous copy: `archive/Final_report_FINAL (before validation and data-role update).docx`. Still 8 pages.
- Siham: Validation removed. She did the data collection and curation, investigation and original model runs.
- Larissa: Data curation and Investigation removed. She did the validation and final checks across the project and the
  visualization checks.
- Siham: Conceptualization added (team decision, 6 Dec). Previous copy: `archive/Final_report_FINAL (before Siham conceptualization).docx`.
