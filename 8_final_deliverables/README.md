# 8. Final deliverables (due Fri 11 Dec 2026, 45% of the course grade)

> **Folder layout (updated 6 Dec 2026, evening):** the current manuscript is
> **[`Final_report_FINAL.docx`](Final_report_FINAL.docx)**, the clean copy to submit (8 pages, abstract 250 words, no
> comments or tracked changes; [LibreOffice preview PDF](Final_report_FINAL%20preview.pdf)).
> - **Review comments answered:** what each of Siham's 2 and Larissa's 11 comments asked and how it was settled is in
>   [`COMMENT_RESPONSES.md`](COMMENT_RESPONSES.md). **Two still need the team:** the author order, and which ChatGPT
>   model to name in the GenAI statement. Word may paginate slightly differently: export a PDF from Word and confirm 8 pages.
> - The same report with the whole review history visible (Larissa's tracked changes, author "larichiu"; the final-model
>   update and the [9] removal, author "Claude"; Larissa's comments):
>   [`Final_report_FINAL (tracked changes and comments).docx`](Final_report_FINAL%20(tracked%20changes%20and%20comments).docx).
>   Accepting every change gives `Final_report_FINAL.docx`.
> - Number sources: [`FINAL_MODEL_NUMBERS_TO_UPDATE.md`](FINAL_MODEL_NUMBERS_TO_UPDATE.md),
>   [`../5_results/main_models/`](../5_results/main_models/) and [`../5_results/final_model/`](../5_results/final_model/).
>
> Earlier versions are in [`archive/`](archive/README.md), next to `Final report Siham Comments.docx`: the per-section
> Word files, `Final report.docx`, the superseded final-model drafts, and the first full draft `Manuscript_Draft.docx` /
> `manuscript_draft.md` with its outline. New analyses added on 6 Dec are summarised in
> [`../5_results/extended/README.md`](../5_results/extended/README.md).

| Item | File | Status |
|---|---|---|
| Manuscript (6-8 pages, IEEE) | [`Final_report_FINAL.docx`](Final_report_FINAL.docx) (8 pages); review history in [`Final_report_FINAL (tracked changes and comments).docx`](Final_report_FINAL%20(tracked%20changes%20and%20comments).docx); comment answers in [`COMMENT_RESPONSES.md`](COMMENT_RESPONSES.md) | **ready for team sign-off**; earlier note on the first draft: reference-reading confirmed done for all (2026-11-17, `4_benchmarking/team_literature_log.md`); still needs CRediT lines confirmed by Larissa and Magalie (currently proposed, not theirs) and GenAI statement signed off |
| — outline it was built from | [`manuscript_outline.md`](archive/manuscript_outline.md) | mapping to repo material, kept for reference |
| 7-minute recorded presentation | [`presentation/`](presentation/): script, slide deck notes, [`slides_preview/`](presentation/slides_preview/) | **rebuilt 6 Dec 2026** with the 6 Dec numbers (Table I re-run, final model 0.685, tuning, shuffled-label test); new deck link in `presentation/slide_deck_notes.md`; old notes in `presentation/archive/`; **still needed**: speaker-slot assignment, the recording |
| Repository (public release optional, +3%) | this repository | model card done; licence **proposed, not yet formally confirmed by the team**; statements drafted, pending member sign-off |
| Interface (optional, +2% if public) | `../7_interface/` | v3 built (English/French), tests pass; **public deployment on Streamlit Community Cloud still to do** (steps in `7_interface/README.md`) |
| Peer evaluation | submitted separately by each student on myCourses | each member |
| Automated tests (repo hygiene / robustness) | [`test_pipeline_integrity.py`](test_pipeline_integrity.py), results in [`test_results.md`](test_results.md) | **run 2026-11-10**, found a real local reproducibility drift — see results |

**Known correction (2026-11-09):** the sex-sensitivity-gap finding changed from "not significant" (midterm report) to "significant" (final analysis) after a methodology error was found. See `manuscript_draft.md` Section V-F and `../2_midterm_report/material_for_final_report.md` for the full story. The midterm report itself could not be revised after submission.
