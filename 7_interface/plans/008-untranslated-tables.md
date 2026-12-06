# 008: "How this works" tables show raw English snake_case headers, also in French

- **Rules:** KR-20 "Machine formats translated for people" (hard, judgement) and requirement fidelity: the README says "English / French switch… All text is in `i18n/strings.json`". Canon `public-2026.11.06-1`, checksum `2ff9cedd…b78f`.
- **Severity:** medium
- **Blocking status:** neither flag. The new French text is an agent proposal and must go through the team's French review (step 4). That is a review, not a fork.
- **Audited revision:** `origin/main` @ `10e5218`.

## Problem
`step_extra()` in `7_interface/app.py` passes CSV columns straight to `st.dataframe`, so readers see `auroc_mean`, `auroc_sd`, `auprc_mean`, `flagged_per_1000`, `caught_per_1000`, `missed_per_1000`, `ppv`, `npv`, `auroc_lo`, `auroc_hi`, `sens`, `test_n`… in **both** languages. `parse_worklist()` also raises `ValueError(f"missing columns: {', '.join(missing)}")` in English only, and the app shows that text in French too.

## Target
Every displayed table header comes from `strings.json` with `en` and `fr`, under keys prefixed `tcol_`, so they do not clash with the existing `col_*` worklist keys.

## Steps
1. Add these keys to `i18n/strings.json` (en / fr). French typography follows the file: a non-breaking space before `%`, and `1 000` with a non-breaking space.

| key | en | fr |
|---|---|---|
| tcol_model | Model | Modèle |
| tcol_auroc | AUROC | ASC ROC |
| tcol_auprc | AUPRC | ASC PR |
| tcol_accuracy | Accuracy | Exactitude |
| tcol_sensitivity | Sensitivity | Sensibilité |
| tcol_specificity | Specificity | Spécificité |
| tcol_folds | Folds | Plis |
| tcol_auroc_mean | Mean AUROC | ASC ROC moyenne |
| tcol_auroc_sd | AUROC SD | Écart type de l’ASC ROC |
| tcol_auprc_mean | Mean AUPRC | ASC PR moyenne |
| tcol_threshold | Threshold | Seuil |
| tcol_flagged_per_1000 | Flagged per 1,000 | Signalés pour 1 000 |
| tcol_caught_per_1000 | Readmissions caught per 1,000 | Réadmissions repérées pour 1 000 |
| tcol_missed_per_1000 | Readmissions missed per 1,000 | Réadmissions manquées pour 1 000 |
| tcol_ppv | PPV | VPP |
| tcol_npv | NPV | VPN |
| tcol_attribute | Attribute | Attribut |
| tcol_group | Group | Groupe |
| tcol_n | Patients | Patients |
| tcol_positives | Readmitted | Réadmis |
| tcol_auroc_lo | AUROC 95% CI, low | ASC ROC, IC à 95 %, borne inférieure |
| tcol_auroc_hi | AUROC 95% CI, high | ASC ROC, IC à 95 %, borne supérieure |
| tcol_sens | Sensitivity | Sensibilité |
| tcol_note | Note | Remarque |
| tcol_analysis | Analysis | Analyse |
| tcol_test_n | Test patients | Patients de test |
| err_missing_cols | missing columns: {cols} | colonnes manquantes : {cols} |

   (The French uses "ASC" because the existing `limits_line` FR text already writes "ASC 0,68".)
2. In `app.py`, add above `def step_extra(i):`
```python
def nice(df):
    return df.rename(columns=lambda c: T("tcol_" + c))
```
   and wrap each table passed to `st.dataframe` inside `step_extra`: `st.dataframe(nice(<existing expression>), hide_index=True, width="stretch")`.
3. In `parse_worklist`, replace `raise ValueError(f"missing columns: {', '.join(missing)}")` with `raise ValueError(T("err_missing_cols", cols=", ".join(missing)))`.
4. In `i18n/FR_REVIEW.md`, add a section "Added <date>: table headers (not yet reviewed)" that lists the new `tcol_*` and `err_missing_cols` French strings.

## Scope bounds
- Do not translate cell **values** (model names, subgroup names, notes, analysis names). That needs a separate decision, listed in `README.md`.
- Do not change number formatting in the tables (they still use a decimal point in French; also listed as open).
- Do not change the column selection.

## Verification
- Switch to Français, then go through steps 3, 5, 6 and 8 of "How this works": no snake_case header is left (screenshot each).
- Upload a CSV with the `age` column removed while in French: the error reads "colonnes manquantes : age".
- Pytest, 12 passed, including `test_every_string_has_both_languages`.
