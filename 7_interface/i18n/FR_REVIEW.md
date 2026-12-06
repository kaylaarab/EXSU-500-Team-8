# French review of the interface (manual review of translation)

**What was reviewed:** `7_interface/i18n/strings.json` (136 strings) and the French option labels coded in the
app (then `app_v2.py` on branch `claude/vibrant-ramanujan-suegds`, now `7_interface/app.py`).

**Status (6 Dec 2026): all sections applied.** Sections 1–3 in `strings.json`; the banner's second sentence was
also given a subject (*Il a été entraîné… et n’a été validé…*). Section 4 in `app.py`: the option labels, plus
French versions of the worklist "Problem" messages the app writes itself. The page title stays bilingual. Error
text that comes from Python itself (for example a column missing from an uploaded CSV) is still in English.

**Who reviewed it:** Claude, reading the English and French side by side, aiming at Québec French and OQLF usage.
This is not a check by a francophone clinician. The file's own `_note` asks for one before any public use, and
it is still needed.

**Overall:** the French is good. It is complete and accurate, it uses Québec health-care terms (*congé*,
*urgence*, *bilan comparatif des médicaments*, *téléverser*), and it keeps a plain tone for patients.
No string is missing. Every `{placeholder}` and every `**bold**` marker matches the English. The apostrophes
are curly throughout. Below: 3 meaning errors, 1 typography issue that affects about 20 strings, and some
optional wording fixes.

---

## 1. Fix these: the meaning is wrong or missing

| Key | Current French | Suggested French | Why |
|---|---|---|---|
| `act_high_2` | Appel rapide pour revoir les glycémies… | **Appel téléphonique peu après le congé** pour revoir les glycémies et les changements de médicaments | *Early* means soon after discharge. *Rapide* means a short or quick call. |
| `how_7_t` | Comment 0,68 devient 0,97 : une mise en garde | Comment 0,68 devient 0,97 : une mise en garde **sur les résultats publiés** | The French drops "about published results", which is the point of the step. |
| `limits_line` | Au seuil actuel, il manque environ 4 réadmissions sur 10 | Au seuil actuel, **il ne repère pas** environ 4 réadmissions sur 10 | *Il manque* reads as "4 in 10 readmissions are missing". |

## 2. Typography: non-breaking spaces (about 20 strings)

French puts a space before `:` and `%` and between groups of thousands. In `strings.json` that space is
an ordinary space, so a line can break and leave `:` or `%` alone at the start of the next line. This shows up
on the iPhone layout. The app's `colon()` helper already uses a non-breaking space; the JSON should do the same.

- **Before `:`:** `check_intro`, `example_low`, `example_high`, `band_observed`, `next_steps_note`, `act_low_2`,
  `act_mod_4`, `print_hint`, `worklist_intro`, `capacity_result`, `how_1_b`, `how_2_t`, `how_2_b`, `how_5_b`,
  `how_7_t`, `how_8_b`, `band_scale`
- **Before `%`:** `capacity`, `how_4_t`, `how_6_b` (and the `>7 %` / `>8 %` labels in `app_v2.py`)
- **Thousands:** `how_1_b` (101 766, 99 343, 69 990), `how_5_b` (1 000)

Fix: replace these spaces with ` `. This can be scripted. In Québec usage (OQLF) there is no space
before `?`, `!` or `;`, and the file already follows that, so leave those alone.

## 3. Recommended: clearer or more standard wording

| Key | Current French | Suggested French | Why |
|---|---|---|---|
| `act_high_4` | Impliquer l’aidant | Faire participer **la personne proche aidante** | *Proche aidant* is the Québec term. *Impliquer* here is a calque of "involve". |
| `f_on_dm` | Prend un médicament contre le diabète? | **Le patient prend-il un antidiabétique?** | The question has no subject. The app already uses *antidiabétique* elsewhere (`FEAT`). |
| `f_nmed`, `f_nlab`, `f_nproc` | Médicaments différents administrés / Analyses… / Autres interventions | **Nombre de** médicaments différents administrés / **Nombre d’**analyses de laboratoire / **Nombre d’**autres interventions | These are number fields. Without *Nombre de*, the label reads like a list. |
| `hidden_note`, `how_6_b` | l’origine | **l’origine ethnique** | *L’origine* alone could mean place of origin. |
| `col_id` | ID patient | **Identifiant du patient** | *ID* is English. |
| `step` / `of` | Étape 2 de 8 | Étape 2 **sur** 8 | *Sur* is the usual French. Change `of` → `sur`. |
| `how_2_t` | Une évaluation juste | Une évaluation **rigoureuse** | *Juste* can mean "accurate" as well as "fair". |
| `how_3_b` | aucune variable ne divulgue la réponse | aucune variable ne **laisse fuir** la réponse (**fuite de données**) | *Fuite de données* is the standard term for leakage. |
| `how_4_b` | Brier 0,094 | **score de Brier** 0,094 | Name the measure. |
| `how_6_b` | dans la vue clinicien | dans la vue **destinée aux cliniciens** | Smoother. |
| `capacity` | les … % de congés les plus à risque | les … % **des** congés les plus à risque | Grammar. |
| `worklist_bad_rows` | {n} ligne(s) n’ont pas pu être évaluées; le problème est indiqué. | **Lignes non évaluées : {n}.** Le problème est indiqué pour chacune. | Avoids the *ligne(s) n’ont* agreement problem when n = 1. |
| `banner` | Prototype de cours… non validé sur une population actuelle | **Prototype réalisé dans le cadre d’un cours**… **n’a été validé sur aucune population de patients actuelle** | *Prototype de cours* sounds odd. The English says "not validated on **any** current patient population". |
| `tab_how` | Comment ça fonctionne | **Fonctionnement de l’outil** | *Ça* is informal next to the other tab names. |
| `pt_reason_number_inpatient`, `pt_reason_number_emergency` | Vous avez été hospitalisé(e)… / Vous êtes allé(e) à l’urgence… | **Vous avez eu plusieurs hospitalisations**… / **Vous avez consulté à l’urgence**… | Gender-neutral without the *(e)*, which is easier to read aloud with a patient. |
| `f_d1` | Raison principale du séjour | **Motif principal d’hospitalisation** | Standard clinical wording. Optional. |

## 4. Option labels coded in `app_v2.py` (not in the JSON)

| Code | Current French | Suggested French | Why |
|---|---|---|---|
| `ADM_SRC` 1, 2, 3 | Référence d’un médecin / d’une clinique / d’un HMO | **Orientation par** un médecin / une clinique / un HMO | OQLF lists *référence* in this sense as an anglicism. |
| `ADM_TYPE` 3 | Non urgent (électif) | **Non urgente (programmée)** | *Électif* is an anglicism. |
| `ADM_TYPE` 1 vs 2 | Urgence / Urgent | **Urgence immédiate** / Urgent | Side by side in the drop-down, *Urgence* and *Urgent* look like the same choice. |
| `DISCH` 8 | Domicile avec perfusion à domicile | **Domicile, avec service de perfusion intraveineuse** | Repeats *domicile*. |
| `DISCH`, `ADM_TYPE`, `ADM_SRC`, `DIAG` | Non inscrit | **Non documenté** | More natural for "not recorded". |

Also in the code: the worklist "Problem" column shows English error text (`app_v2.py` lines 510–527, e.g.
`died / hospice: not scored`) in both languages, and the page title is always the bilingual
`Readmission check / Vérification de réadmission`. The figures in "How this works" are PNG images, so check
whether their axis labels are in English only.

## 5. Checked and fine

`app_title`, `subtitle`, all `band_*`, `risk_label`, `patient_*`, `help_1`–`help_5`, `act_low_*`, `act_mod_*`,
`excluded_dispo`, `next_steps_note` (keeping the ADA title in English is right), `how_1_b`, `how_8_b`, `masthead`,
*ASC* for AUROC, decimal commas (`0,68`, `11,4 %`), *téléverser*, *coordonnateur*.

---

## Follow-up, 6 Dec 2026: English wording pass ("unslop") and second French read

The English text was checked with the *unslop* writing skill (word, sentence and structure level, for plain UI and
patient copy). It is mostly clean. Three changes, made in both languages:

| Key | Before (EN) | After (EN) | Why |
|---|---|---|---|
| `how_7_b` | One published model reports 0.97 AUROC… | EmbPred30 (Sarthak et al., 2020) reports 0.97 AUROC… | Name the source instead of a vague reference (from `4_benchmarking/embpred30_review.md`). FR: *Sarthak et coll., 2020*. |
| `how_intro` | …built and tested, for full transparency. | …built and tested. | "For full transparency" adds nothing checkable. FR: *en toute transparence* removed. |
| `how_links` | …are in the project repository. | …are in the project repository: [github.com/kaylaarab/EXSU-500-Team-8](https://github.com/kaylaarab/EXSU-500-Team-8). | The sentence pointed to the repository without linking it. |

Kept on purpose: the "X, not Y" sentences (`limits_line`, `shap_caption`, `how_8_b`, `patient_not_prediction`) are
clinical caveats, not style; the question titles in *How this works* suit a lay walk-through; the emoji in the
"what helps" list were deliberate visual cues for patients (replaced on 6 Dec 2026 by Material Symbols icons in the
app's teal, at the project owner's request; see `plans/007-emoji-as-icons.md`).

Second French read of all 136 strings: two consistency fixes. `f_changed` now says *antidiabétique*, like `f_on_dm`;
`f_ndx` says *documentés*, like the *Non documenté* option labels. No other issues found.

## Added 6 Dec 2026: table headers (approved by Larissa, 6 Dec 2026)

Column headers for the "How this works" tables and one worklist error, added by the interface fixes in
`plans/008-untranslated-tables.md`. Drafted by Claude, using the glossary above (*ASC* for AUROC); a French speaker on the team should check them.

| Key | English | French |
|---|---|---|
| `tcol_model` | Model | Modèle |
| `tcol_auroc` | AUROC | ASC |
| `tcol_auprc` | AUPRC | ASC PR |
| `tcol_accuracy` | Accuracy | Exactitude |
| `tcol_sensitivity` | Sensitivity | Sensibilité |
| `tcol_specificity` | Specificity | Spécificité |
| `tcol_folds` | Folds | Plis |
| `tcol_auroc_mean` | Mean AUROC | ASC moyenne |
| `tcol_auroc_sd` | AUROC SD | Écart type de l’ASC |
| `tcol_auprc_mean` | Mean AUPRC | ASC PR moyenne |
| `tcol_threshold` | Threshold | Seuil |
| `tcol_flagged_per_1000` | Flagged per 1,000 | Signalés pour 1 000 |
| `tcol_caught_per_1000` | Readmissions caught per 1,000 | Réadmissions repérées pour 1 000 |
| `tcol_missed_per_1000` | Readmissions missed per 1,000 | Réadmissions manquées pour 1 000 |
| `tcol_ppv` | PPV | VPP |
| `tcol_npv` | NPV | VPN |
| `tcol_attribute` | Attribute | Attribut |
| `tcol_group` | Group | Groupe |
| `tcol_n` | Patients | Patients |
| `tcol_positives` | Readmitted | Réadmis |
| `tcol_auroc_lo` | AUROC 95% CI, low | ASC, IC à 95 %, borne inférieure |
| `tcol_auroc_hi` | AUROC 95% CI, high | ASC, IC à 95 %, borne supérieure |
| `tcol_sens` | Sensitivity | Sensibilité |
| `tcol_note` | Note | Remarque |
| `tcol_analysis` | Analysis | Analyse |
| `tcol_test_n` | Test patients | Patients de test |
| `err_missing_cols` | missing columns: {cols} | colonnes manquantes : {cols} |

## Added 6 Dec 2026: table values and figures (approved by Larissa, 6 Dec 2026)

Text inside the "How this works" tables, shown in French from `tval:*` keys in `strings.json`. Drafted by Claude,
reusing the app's own terms (*Urgence*, *Orientation par un médecin*, *Transfert d’un hôpital*, *ensemble test*,
*ensemble d’ajustement*). Product names (CatBoost, XGBoost, LightGBM) stay as they are. Please check in particular
*Blanc* for the dataset's "Caucasian" and *Afro-Américain* for "AfricanAmerican".

| English (dataset value) | French |
|---|---|
| Baseline (majority-class) | Modèle de base (classe majoritaire) |
| Logistic Regression | Régression logistique |
| Logistic regression | Régression logistique |
| XGBoost (tuned on val) | XGBoost (réglé sur l’ensemble d’ajustement) |
| CatBoost (engineered features) | CatBoost (variables construites) |
| Ensemble (CatBoost+XGBoost+LogReg blend) | Ensemble (mélange CatBoost + XGBoost + régression logistique) |
| MLP (deep learning) | MLP (apprentissage profond) |
| race | origine ethnique |
| sex | sexe |
| age | âge |
| Caucasian | Blanc |
| AfricanAmerican | Afro-Américain |
| Unknown | Inconnu |
| Other | Autre |
| Asian | Asiatique |
| Hispanic | Hispanique |
| Female | Femme |
| Male | Homme |
| under 50 | moins de 50 ans |
| 50-69 | 50 à 69 ans |
| 70-79 | 70 à 79 ans |
| 80+ | 80 ans et plus |
| too few to conclude (under 30 readmissions) | trop peu pour conclure (moins de 30 réadmissions) |
| pseudo-temporal (latest 15% of patients as test) | pseudo-temporelle (les 15 % de patients les plus récents en test) |
| random patient split, same sizes (comparison) | partage aléatoire par patient, mêmes tailles (comparaison) |
| pseudo-external: admission source 'emergency room' held out | pseudo-externe : provenance « Urgence » mise de côté |
| pseudo-external: admission source 'physician referral' held out | pseudo-externe : provenance « Orientation par un médecin » mise de côté |
| pseudo-external: admission source 'transfer from another hospital' held out | pseudo-externe : provenance « Transfert d’un hôpital » mise de côté |

The two figures now have French copies, `7_interface/assets/calibration_and_decision_curve_fr.png` and
`clinical_impact_curve_fr.png`, drawn by `scripts/32_interface_figures_fr.py` from the same data. Their words:
*Fiabilité sur 14 913 séjours de l’ensemble test*, *parfaite*, *calibré (utilisé dans l’interface)*, *score brut
pondéré par classe*, *Risque prédit*, *Taux de réadmission observé*, *Courbe de décision (ensemble test)*, *modèle*,
*signaler tout le monde*, *ne signaler personne*, *Seuil de risque pour agir*, *Bénéfice net*, *Courbe d’impact
clinique (ensemble test, bandes bootstrap par patient à 95 %)*, *Nombre classé à risque élevé*, *Nombre à risque
élevé et réadmis*, *seuil retenu*, *Seuil de risque*, *Nombre pour 1 000 congés*.

## Change of 6 Dec 2026 (final check)

`how_3_b` (How this works, step 3) now says the models land between 0.67 and 0.68 and are statistically tied, with
only logistic regression reliably lower, to match Table I of the report. New French wording, to be checked by the
francophone reviewer with the rest: *Tous se situent entre 0,67 et 0,68 d’ASC : CatBoost, XGBoost, le réseau de
neurones et l’ensemble sont statistiquement à égalité, et seule la régression logistique est plus basse de façon
fiable.*
