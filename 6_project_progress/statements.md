# Required statements (DRAFT for the team to confirm)

The course requires a **CRediT contribution statement** and a **Use of Generative AI statement** in the repository, the midterm report and the final manuscript. These are drafts built from the commit history and this project record. **Each member must edit their own line before submission**; the statement is read together with the commit history and the peer evaluation.

## CRediT contribution statement (as in the final report)
Roles from the CRediT taxonomy, agreed for the final manuscript.

- **Kayla Arab:** Conceptualization, Investigation, Writing – original draft, Writing – review & editing.
- **Magalie Achim:** Conceptualization, Investigation, Writing – original draft, Writing – review & editing.
- **Siham Khaldoun:** Data curation, Methodology, Software, Validation, Writing – review & editing.
- **Larissa Chiu:** Conceptualization, Project administration, Resources, Validation, Visualization, Writing – review & editing.

## Use of Generative AI statement (draft)
Generative AI was used in this project as follows, and all of it was directed and reviewed by team members, who are responsible for everything submitted.

- **Tool:** Claude Code (Anthropic), an AI coding assistant, used in a cloud session on behalf of Siham Khaldoun.
- **Code:** drafting and debugging the data preprocessing, model training, evaluation, ablation, calibration, subgroup-audit and interface scripts (`scripts/`, `7_interface/`). Results were produced by running that code on the public dataset; no result was written by the assistant without being computed.
- **Analysis and documentation:** drafting the dataset analysis, decision log, benchmarking report, model card and progress notes from computed results and from papers that were retrieved and read by the assistant.
- **Literature:** the assistant searched PubMed and the web, retrieved open-access papers, and wrote abstract-based summaries. **These summaries are screening aids, not evidence that anyone read the papers.** Every reference cited in the report must be read and verified by a team member; the assistant's earlier notes contained attribution errors that were corrected after reading the primary sources (see `6_project_progress/progress_log.md`).
- **Checks by humans:** to be recorded here by each member: which outputs you reviewed, reran or corrected.
  - Larissa Chiu: reviewed the final report against this repository (numbers, references, CRediT, figures) and re-ran the payer/specialty feature comparison on the validation set only (`scripts/23_validation_feature_check.py`).
- **Not used for:** generating data, fabricating results or references, or any patient-level data beyond the public de-identified dataset.
- **Responsibility:** the team verifies every claim, number and citation before submission. Undisclosed use is an academic offence; update this statement if usage changes.
