# Required statements (final, 6 Dec 2026; CRediT updated the same evening)

The same text appears at the end of the final report (`8_final_deliverables/Final_report_FINAL.docx`). The earlier
draft, with the role table built from the commit history, is in [`archive/statements_draft.md`](archive/statements_draft.md); the
versions before the CRediT updates are [`archive/statements_before_CRediT_update.md`](archive/statements_before_CRediT_update.md) and
[`archive/statements_before_writing_role_update.md`](archive/statements_before_writing_role_update.md) and
[`archive/statements_before_validation_and_data_role_update.md`](archive/statements_before_validation_and_data_role_update.md) and
[`archive/statements_before_Siham_conceptualization.md`](archive/statements_before_Siham_conceptualization.md) and
[`archive/statements_before_AI_interface_and_CRediT_order_update.md`](archive/statements_before_AI_interface_and_CRediT_order_update.md)
(before the CRediT lines were put in author order and "the interface" was added to the AI statement).

## CRediT contribution statement

- **Kayla Arab:** Conceptualization, Investigation, Project administration, Writing original draft, Writing review & editing.
- **Siham Khaldoun:** Conceptualization, Data curation, Formal analysis, Investigation, Methodology, Software, Visualization,
  Writing review & editing.
- **Magalie Achim:** Conceptualization, Investigation, Writing original draft, Writing review & editing.
- **Larissa Chiu:** Conceptualization, Formal analysis, Project administration, Resources, Software, Validation,
  Visualization, Writing review & editing.

The dash after "Writing" was dropped at the team's request. Writing original draft is credited to Kayla and Magalie,
who wrote the report; Siham and Larissa provided edits only (Writing review & editing). Siham did the data collection
and curation, the investigation and the original model runs, so Data curation and Investigation are hers. Larissa did
the validation and final checks across the whole project and made sure the visualizations were right, so Validation
is hers.

## Team roles (Section 3 of the specification)

| Role | Lead |
|---|---|
| Data lead | Siham Khaldoun |
| Modelling lead | Siham Khaldoun and Larissa Chiu |
| Interface lead | Larissa Chiu |
| Writing lead | Kayla Arab and Magalie Achim |

The midterm declared Siham as modelling lead; Larissa was added as co-lead because she built and ran the final model.

### How the CRediT lines were checked

Each line was compared with the commit history (`git log --all --no-merges --author=...`) on 6 Dec 2026:
- **Siham:** initial data collection and curation, scripts 00-22 (all original models, ablations, stacking, wider search), interface v1-v2, the test suites (software), the
  manuscript file with its figures, the presentation script, the two-reviewer audit (edits to the report, not its writing).
- **Kayla:** repository and problem statement (1 Oct), midterm drafts, abstract, introduction, methods and results
  sections, and assembly of the final report (2 Dec); project administration as repository owner.
- **Magalie:** midterm sections, related work, data, discussion, conclusion, and the first statements draft.
- **Larissa:** validation and final checks across the project (scripts 23-31, the Table I re-run, the final model, the
  shuffled-label check, the final test runs), visualizations (Fig. 2 and the figure checks), interface v3, the reference rebuild, comment
  answers (edits to the report) and the final integration (project administration of the final version). Conceptualization and Resources
  were contributed outside the repository: the project idea and verbal feedback were passed to Siham, so that one
  person ran the model testing instead of two people overwriting each other's experiments. These two roles therefore
  do not show up in the commits.

## Use of Generative AI statement

The authors used ChatGPT (OpenAI, GPT-6) to assist with scientific writing, language editing, and reference
identification for the manuscript text. Claude (Anthropic; Sonnet 5, Sonnet 5.5 and Opus 5.5) was used for data
preprocessing, model development and evaluation, statistical analyses (bootstrap CIs, calibration, SHAP,
decision-curve, subgroup fairness, leakage demonstration), the automated test suite, the interface, checking the
manuscript's numbers and references against the code, manuscript formatting, and the presentation deck. All generated content
and code were reviewed and verified by the authors, who take full responsibility for the accuracy and integrity of
the submitted work.

In the repository, commits made by Claude are authored "Claude" or carry a "Co-Authored-By: Claude" line, so the
commit history shows which work it did.
