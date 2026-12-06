# 8. Final deliverables (due Fri 11 Dec 2026, 45% of the course grade)

> **Folder layout (updated 6 Dec 2026, evening):** the current manuscript is
> **[`Final_report_FINAL.pdf`](Final_report_FINAL.pdf)** and its Word source **[`Final_report_FINAL.docx`](Final_report_FINAL.docx)**,
> the clean copies to submit (8 pages, abstract 248 words, no comments or tracked changes). The specification
> (Section 7) asks for **both**: the PDF and the editable source. The PDF was made with LibreOffice; if a member
> exports a new PDF from Word, check it is still 8 pages and replace this one.
> - **Review comments answered:** what each of Siham's 2 and Larissa's 11 comments asked and how it was settled is in
>   [`COMMENT_RESPONSES.md`](COMMENT_RESPONSES.md). All are settled. Word may paginate slightly differently: export a PDF from Word and confirm 8 pages.
> - The same report with the whole review history visible (Larissa's tracked changes, author "larichiu"; the final-model
>   update and the [9] removal, author "Claude"; Larissa's comments):
>   [`Final_report_FINAL (tracked changes and comments).docx`](Final_report_FINAL%20(tracked%20changes%20and%20comments).docx).
>   Accepting every change gives `Final_report_FINAL.docx` before its final polish (citation spacing, layout, AI model
>   names) and the CRediT update; both are listed in `COMMENT_RESPONSES.md`.
> - Number sources: [`FINAL_MODEL_NUMBERS_TO_UPDATE.md`](FINAL_MODEL_NUMBERS_TO_UPDATE.md),
>   [`../5_results/main_models/`](../5_results/main_models/) and [`../5_results/final_model/`](../5_results/final_model/).
>
> **Uploading:** the checklist of what goes on myCourses, with copies of the two report files, is in
> [`../10_myCourses_submission/`](../10_myCourses_submission/README.md).
>
> Earlier versions are in [`archive/`](archive/README.md), next to `Final report Siham Comments.docx`: the per-section
> Word files, `Final report.docx`, the superseded final-model drafts, and the first full draft `Manuscript_Draft.docx` /
> `manuscript_draft.md` with its outline. New analyses added on 6 Dec are summarised in
> [`../5_results/extended/README.md`](../5_results/extended/README.md).

| Item | File | Status |
|---|---|---|
| Manuscript (6-8 pages, IEEE; PDF + source) | [`Final_report_FINAL.pdf`](Final_report_FINAL.pdf) and [`Final_report_FINAL.docx`](Final_report_FINAL.docx) (8 pages); review history in [`Final_report_FINAL (tracked changes and comments).docx`](Final_report_FINAL%20(tracked%20changes%20and%20comments).docx); comment answers in [`COMMENT_RESPONSES.md`](COMMENT_RESPONSES.md) | **final, publication-ready**; submit both files on myCourses; every reference read by a team member (2026-11-17, `4_benchmarking/team_literature_log.md`); CRediT updated 6 Dec from the commit history and Larissa's account of offline work (`../6_project_progress/statements.md`) |
| — outline it was built from | [`manuscript_outline.md`](archive/manuscript_outline.md) | mapping to repo material, kept for reference |
| 7-minute recorded presentation | [`presentation/`](presentation/): script, slide deck notes, [`slides_preview/`](presentation/slides_preview/) | **rebuilt 6 Dec 2026** with the 6 Dec numbers (Table I re-run, final model 0.685, tuning, shuffled-label test); new deck link in `presentation/slide_deck_notes.md`; old notes in `presentation/archive/`; **still needed**: speaker-slot assignment, the recording |
| Repository (public release optional, +3%) | this repository | model card (best model and interface model), MIT licence, final CRediT and GenAI statements (`../6_project_progress/statements.md`, same text as the report) |
| Interface (optional, +2% if public) | `../7_interface/` | **public** at <https://exsu-500-team-8-readmission.streamlit.app/> (Streamlit Community Cloud, deployed 6 Dec 2026 from larichiu's fork; sync the fork after each merge, see `7_interface/README.md`); English/French; tests pass |
| Peer evaluation | submitted separately by each student on myCourses | each member |
| Automated tests (repo hygiene / robustness) | [`test_pipeline_integrity.py`](test_pipeline_integrity.py), results in [`test_results.md`](test_results.md) | pipeline suite: 9/9 with the data on 2026-11-10 (found a real local reproducibility drift, see results); on 6 Dec 2026 without the git-ignored data, 3 passed and the 6 data checks skip cleanly. Interface suite (`../7_interface/test_app.py`): 15/15 on 6 Dec 2026 |

**Known correction (2026-11-09):** the sex-sensitivity-gap finding changed from "not significant" (midterm report) to "significant" (final analysis) after a methodology error was found. See `archive/manuscript_draft.md` Section V-F and `../2_midterm_report/material_for_final_report.md` for the full story. The midterm report itself could not be revised after submission.
