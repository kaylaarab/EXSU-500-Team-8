# 8. Final deliverables (due Fri 11 Dec 2026, 45% of the course grade)

> **Folder layout (updated 6 Dec 2026):** the current manuscript is
> [`Final report - final model numbers (clean).docx`](Final%20report%20-%20final%20model%20numbers%20(clean).docx):
> Siham's reviewed report (her comments kept) with all tracked changes of 6 Dec accepted: the adopted final model
> (AUROC 0.685), the shuffled-label test, and a Discussion sentence on the model-tuning experiments (script 27).
> The marked-up version showing each change is
> [`archive/Final report - final model numbers (tracked changes).docx`](archive/Final%20report%20-%20final%20model%20numbers%20(tracked%20changes).docx);
> a picture of every change is in [`manuscript_changes/`](manuscript_changes/).
> Number sources: [`FINAL_MODEL_NUMBERS_TO_UPDATE.md`](FINAL_MODEL_NUMBERS_TO_UPDATE.md) and
> [`../5_results/final_model/`](../5_results/final_model/). Earlier versions were moved, unchanged, to
> [`archive/`](archive/): `Final report Siham Comments.docx` (before the final-model update), the per-section Word
> files, `Final report.docx` (before Siham's review), and the first full draft `Manuscript_Draft.docx` /
> `manuscript_draft.md` with its outline. New analyses added on 6 Dec are summarised in
> [`../5_results/extended/README.md`](../5_results/extended/README.md).

| Item | File | Status |
|---|---|---|
| Manuscript (6-8 pages, IEEE) | [`manuscript_draft.md`](archive/manuscript_draft.md) source; [`Manuscript_Draft.docx`](archive/Manuscript_Draft.docx) IEEE two-column build with the 3 figures embedded, 6 pages | **not yet final**: reference-reading confirmed done for all (2026-11-17, `4_benchmarking/team_literature_log.md`); still needs CRediT lines confirmed by Larissa and Magalie (currently proposed, not theirs) and GenAI statement signed off |
| — outline it was built from | [`manuscript_outline.md`](archive/manuscript_outline.md) | mapping to repo material, kept for reference |
| 7-minute recorded presentation | [`presentation/`](presentation/) — script, slide deck notes | script numbers refreshed 2026-11-16; 10-slide deck built (link in `presentation/slide_deck_notes.md`) with the 3 result figures embedded and matching speaker notes; **still needed**: speaker-slot assignment (who presents which slide), the actual recording |
| Repository (public release optional, +3%) | this repository | model card done; licence **proposed, not yet formally confirmed by the team**; statements drafted, pending member sign-off |
| Interface (optional, +2% if public) | `../7_interface/` | built, private, not deployed |
| Peer evaluation | submitted separately by each student on myCourses | each member |
| Automated tests (repo hygiene / robustness) | [`test_pipeline_integrity.py`](test_pipeline_integrity.py), results in [`test_results.md`](test_results.md) | **run 2026-11-10**, found a real local reproducibility drift — see results |

**Known correction (2026-11-09):** the sex-sensitivity-gap finding changed from "not significant" (midterm report) to "significant" (final analysis) after a methodology error was found. See `manuscript_draft.md` Section V-F and `../2_midterm_report/material_for_final_report.md` for the full story. The midterm report itself could not be revised after submission.
