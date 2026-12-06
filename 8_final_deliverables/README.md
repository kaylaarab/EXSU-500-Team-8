# 8. Final deliverables (due Fri 11 Dec 2026, 45% of the course grade)

> **Folder layout (updated 6 Dec 2026):** the current manuscript is
> **two versions of the report, both started from `Final report Siham Comments.docx` on 6 Dec. Since 6 Dec the
> LCcomments version also holds the final-model update, so it is the one to finish; Siham's version differs only
> by her 2 comments, which the team should check before submission:**
> - **Newest: [`Final_report_LCcomments_final_model (tracked changes).docx`](Final_report_LCcomments_final_model%20(tracked%20changes).docx)**
>   (6 Dec): Larissa's review with all her changes accepted (her 11 comments kept), plus the final-model update as
>   **tracked changes by "Claude" that each need to be accepted or rejected** (final model AUROC 0.685 in the Abstract,
>   Methods, Table I, Results, Discussion, Limitations and Conclusion; shuffled-label test). Pictures of the 13 changes:
>   [`manuscript_changes/LCcomments_version/`](manuscript_changes/LCcomments_version/README.md).
>   Larissa's original marked-up review is still [`Final_report_LCcomments.docx`](Final_report_LCcomments.docx); the
>   accepted copy it was built from is in [`archive/`](archive/README.md).
> - [`Final report - final model numbers (clean).docx`](Final%20report%20-%20final%20model%20numbers%20(clean).docx):
>   Siham's reviewed report (her comments kept) with the 6 Dec final-model changes accepted: the adopted final model
>   (AUROC 0.685), the shuffled-label test, and a Discussion sentence on the model-tuning experiments
>   (`scripts/27_models_and_tuning.py`). The marked-up version is
>   [`archive/Final report - final model numbers (tracked changes).docx`](archive/Final%20report%20-%20final%20model%20numbers%20(tracked%20changes).docx);
>   a picture of every change is in [`manuscript_changes/`](manuscript_changes/). Number sources:
>   [`FINAL_MODEL_NUMBERS_TO_UPDATE.md`](FINAL_MODEL_NUMBERS_TO_UPDATE.md) and
>   [`../5_results/final_model/`](../5_results/final_model/).
>
> Earlier versions were moved, unchanged, to [`archive/`](archive/README.md): the per-section Word files,
> `Final report.docx`, `Final report Siham Comments.docx`, and the first full draft `Manuscript_Draft.docx` /
> `manuscript_draft.md` with its outline. New analyses added on 6 Dec are summarised in
> [`../5_results/extended/README.md`](../5_results/extended/README.md).

| Item | File | Status |
|---|---|---|
| Manuscript (6-8 pages, IEEE) | [`manuscript_draft.md`](archive/manuscript_draft.md) source; [`Manuscript_Draft.docx`](archive/Manuscript_Draft.docx) IEEE two-column build with the 3 figures embedded, 6 pages | **not yet final**: reference-reading confirmed done for all (2026-11-17, `4_benchmarking/team_literature_log.md`); still needs CRediT lines confirmed by Larissa and Magalie (currently proposed, not theirs) and GenAI statement signed off |
| — outline it was built from | [`manuscript_outline.md`](archive/manuscript_outline.md) | mapping to repo material, kept for reference |
| 7-minute recorded presentation | [`presentation/`](presentation/): script, slide deck notes, [`slides_preview/`](presentation/slides_preview/) | **rebuilt 6 Dec 2026** with the 6 Dec numbers (Table I re-run, final model 0.685, tuning, shuffled-label test); new deck link in `presentation/slide_deck_notes.md`; old notes in `presentation/archive/`; **still needed**: speaker-slot assignment, the recording |
| Repository (public release optional, +3%) | this repository | model card done; licence **proposed, not yet formally confirmed by the team**; statements drafted, pending member sign-off |
| Interface (optional, +2% if public) | `../7_interface/` | v3 built (English/French), tests pass; **public deployment on Streamlit Community Cloud still to do** (steps in `7_interface/README.md`) |
| Peer evaluation | submitted separately by each student on myCourses | each member |
| Automated tests (repo hygiene / robustness) | [`test_pipeline_integrity.py`](test_pipeline_integrity.py), results in [`test_results.md`](test_results.md) | **run 2026-11-10**, found a real local reproducibility drift — see results |

**Known correction (2026-11-09):** the sex-sensitivity-gap finding changed from "not significant" (midterm report) to "significant" (final analysis) after a methodology error was found. See `manuscript_draft.md` Section V-F and `../2_midterm_report/material_for_final_report.md` for the full story. The midterm report itself could not be revised after submission.
