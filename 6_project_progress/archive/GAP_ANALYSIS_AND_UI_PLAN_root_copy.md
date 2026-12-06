# Gap analysis, ideas to improve the model, and interface planning

Prepared 6 Dec 2026. The sources are:
- the 4 uploaded papers (the two `healthcare-14-01185` files were byte-identical);
- the 4 public examples you linked;
- about 15 further papers found by search.

Every number below was checked against the paper or the code behind it, with page numbers where available.

---

## Part 1. How the papers compare with ours

### 1a. Comparison table

| | Zhao 2019 (HIMS) | Salim & Ibrahim 2026 (*Healthcare*) | Mishra 2025 (*Comput Biol Med*) | Emi-Johnson 2025 (*Cureus*) | **Ours** |
|---|---|---|---|---|---|
| Data | Florida inpatient DB, 124,678 stays | UCI, 101,766 | One Indian clinic, **n = 352** | UCI, 101,766 | UCI, 99,343 |
| Death/hospice excluded | ✗ | ✗ ("Expired" kept) | n/a | claimed, but test set size says not applied | ✓ |
| Split by **patient** | ✗ | ✗ (admits it, p23) | ✗ | ✗ | ✓ |
| Test set used once / tuning kept off the test set | partial | ✓ nested CV (but headline is in-sample) | ✗ (scaled before split, n_test = 70) | partial | ✓ |
| Headline AUROC | 0.80 (different data) | 0.664 nested-CV (the abstract's 0.688 is in-sample) | 0.94 (unreliable) | 0.667 | **0.676** |
| AUPRC | ✗ | ✓ 0.215 | ✗ | ✗ | ✓ 0.227 |
| Confidence intervals | ✗ | claimed, not printed | ✗ | ✗ | ✓ patient-level |
| Calibration | ✗ | Platt + Brier | ✗ | ✗ | ✓ Brier, ECE, slope |
| Decision curve | ✗ | ✓ + clinical impact curve | ✗ | ✗ | ✓ |
| **PPV / NPV, threshold table** | threshold sweep | ✓ 5–30% table | partial | partial | ✗ **(gap)** |
| SHAP | per-model ranks | ✓ + **stability over 100 bootstraps** | ✗ | ✓ | ✓ (no stability check, **gap**) |
| Fairness / subgroups | ✗ | ✗ | ✗ | ✗ | ✓ |
| Clinical-score baseline (LACE) | ✗ | ✗ | ✗ | ✗ | ✓ |
| Interface | ✗ | ✗ | ✗ | ✗ | ✓ |

**The public examples:**
- **cynthiapedrasa (GitHub):** used first encounters only and threw away the drug and diagnosis detail. AUROC about 0.62–0.64, with "91.5% accuracy" as the headline. CV ran on SMOTE'd data, and the final model was picked on the test set.
- **Kaggle:** an unchanged re-upload of UCI. It wrongly lists `encounter_id` and `patient_nbr` as predictors.
- **Medium post:** claims "LightGBM 0.72". The linked repo actually uses Spark GBT, and its saved result is **0.648** with a row-level split.
- **readmissionprediction.streamlit.app:**
  - AUROC 0.628–0.646;
  - a bug sends all `250.xx` diabetes codes to "Other";
  - race-specific thresholds were fitted on the test set;
  - the probabilities are uncalibrated;
  - inputs are raw numeric IDs.

**Bottom line:** no trustworthy source beats about 0.68 AUROC on this target with a patient-safe split. Epic's commercial readmission model scored **0.676–0.695** on general-medicine patients at Duke (J Pers Med 2020, https://www.mdpi.com/2075-4426/10/3/103). We are at commercial level, and the paper should say so.

### 1b. Changes our manuscript needs because of these papers
1. **Narrow the Conclusion's "inconsistently addressed in comparable studies".** Salim 2026 used the same data and did nested CV, Platt scaling, Brier (0.094, identical to ours), DCA and SHAP. **Cite it** (it is already ref [11]). Then name what is actually unique to ours:
   - patient-level split;
   - death/hospice exclusion;
   - patient-level CIs;
   - ECE and calibration slope on a held-out test set;
   - the sex/age/race audit;
   - the LACE baseline;
   - the leakage demonstration.
2. **Don't imply that row-level splits inflated published UCI numbers.** The two row-level UCI papers scored *lower* than us (0.664, 0.667). Either measure the effect (rerun our pipeline with a row split; this is cheap) or soften the wording.
3. **Make the "0.68–0.70 ceiling" explicitly specific to this dataset.** Zhao reached 0.80 on a different, richer Florida database.
4. **Never quote Salim's 0.688 or Emi-Johnson's accuracy/F1** as comparable numbers. Emi-Johnson's positive-class recall was 0.017.
5. **Consider adding Zhao 2019 as a reference.** Both Zhao and Salim found that resampling/SMOTE did not help, which supports our SMOTE result. Add the DERRI score as an external-validation reality check: internal C-statistic 0.69–0.70 fell to 0.634 externally (doi 10.4158/EP-2018-0035). Use it in Limitations.

### 1c. Analyses other work did that we can add (cheap, high value for the grade)
- [ ] **Threshold table at 5/10/15/20/30% risk.** Show sensitivity, specificity, **PPV, NPV**, and patients flagged per 1,000 discharges (Salim p17). We report no PPV/NPV today.
- [ ] **Risk tertiles or bands** with the observed readmission rate in each and the high-vs-low relative risk. Clinicians read this easily, and our app already computes the bands.
- [ ] **Clinical impact curve** next to the decision curve.
- [ ] **SHAP stability:** retrain on about 100 bootstrap samples and report how often each feature lands in the top 10.
- [ ] **Row-split vs patient-split experiment** on the same pipeline. This *measures* the leakage effect instead of asserting it.
- [ ] **Sensitivity analysis without `payer_code`.** Salim dropped it as non-clinical; we keep it and call it a proxy, so show what it costs.

---

## Part 2. Can we get a "higher accuracy"? Everything worth trying

**First, a correction to the goal.** Accuracy is the wrong target here:
- Answering "no" for everyone already gives **88.9% accuracy** and catches nobody.
- The course rubric penalises accuracy-only reporting.
- Raising accuracy is easy and meaningless: just raise the threshold.

The metrics that matter are **AUROC / AUPRC**, **sensitivity at a useful PPV**, and **calibration**. Realistically, with this dataset's information, gains will be **+0.00 to +0.02 AUROC**. Several items below add rigour rather than points, and rigour scores higher in the rubric (35%) than raw AUROC.

### A. Features (most likely to give real gains)

| # | Idea | Expected | Notes |
|---|---|---|---|
| A1 | **Patient-history features in the headline model** (prior readmissions, days since last stay proxy, count of prior encounters) | +0.007 (already measured) | The biggest proven gain. Decide whether `encounter_id` is chronological enough; Limitations already discusses it. |
| A2 | **Finer diagnosis coding:** AHRQ **CCS** categories or **Elixhauser** comorbidity flags from ICD-9 (`comorbidipy`, HCUP tools), plus a chronic-condition count | +0.003 to +0.01 | Zhao's top predictors were Elixhauser-type flags (anaemia, number of chronic conditions). Our Charlson test failed; Elixhauser is the natural next step. |
| A3 | **"Any-position" diagnosis flags** (has_heart_failure, has_renal, …) across diag_1–3 instead of three separate groups | small | Salim did this. |
| A4 | **Keep raw 3-digit ICD-9 codes** as CatBoost categoricals (high cardinality is fine for CatBoost), or learn code embeddings | small–moderate | Try at least once. |
| A5 | **Medication features:** number of drugs up/down/steady, insulin × A1C result, "intensified therapy" flag | small | No published UCI evidence either way, so this is an open gap. |
| A6 | **Age as band midpoint** vs ordinal vs categorical | +0.01 in Salim (row-level) | Quick ablation. |
| A7 | **Interaction features:** discharge disposition × prior inpatient; length of stay × number of diagnoses | small | Trees find some of these already. |
| A8 | **log1p of the visit counts**; cap the outliers | ~0 for trees, helps LR/MLP | |

### B. Models and tuning

| # | Idea | Expected | Notes |
|---|---|---|---|
| B1 | **LightGBM** baseline | ≈ CatBoost | Completeness; reviewers expect it. |
| B2 | **TabPFN v2 / 2.5** (a tabular foundation model) | ≈0 to +0.01 | In benchmarks it ties CatBoost on most tasks (wins about 17%). Kaisar 2026 (PLOS ONE) used TabPFN on this data but with an easier target (<30 vs NO), so its 0.718 is not comparable. |
| B3 | **Optuna (Bayesian) tuning** of CatBoost/XGBoost, about 100 trials, on validation or grouped CV | +0.000–0.003 | Our 30-draw random search gave +0.001 (n.s.). Do it for completeness, not for gains. |
| B4 | **Repeated patient-grouped CV** (GroupKFold, 5 folds × 3 seeds) instead of one split | 0 | Gives mean ± SD and **removes the 0.676 vs 0.677 confusion**. Strongly recommended. |
| B5 | **Undersampling-bagging ensemble** (Zhao) as another imbalance arm | likely ≤0 | Completes the imbalance story. |
| B6 | Focal loss / cost-sensitive loss | ≈0 for AUROC | Changes the operating point, not ranking. |
| B7 | Stacking with more diverse bases (LR + CatBoost + TabPFN + MLP) | ≤+0.003 | Our stacking was already n.s. |

### C. Operating point and reporting (changes sensitivity/PPV, the numbers clinicians feel)

- [ ] **C1.** Pick the threshold by **cost or capacity** (for example "we can call 200 of 1,000 discharges") rather than Youden. Report PPV and NPV.
- [ ] **C2.** **Conformal prediction** (Mondrian, by class or by sex) to give each patient a calibrated uncertainty set or an "abstain" (Singh 2026, arXiv 2607.27143).
- [ ] **C3.** **Fairness mitigation** with Fairlearn `ThresholdOptimizer`, **fitted on validation, not test** (the Streamlit example got this wrong). Then report the sensitivity gap after mitigation. Fairlearn even ships this dataset.
- [ ] **C4.** **Per-subgroup recalibration** check for men vs women and for age bands.

### D. Validation (biggest gain in credibility, not in score)

- [ ] **D1.** **Pseudo-temporal validation:** train on earlier `encounter_id`s, test on later ones.
- [ ] **D2.** **Pseudo-external validation:** hold out one admission source or one payer group, as the TableShift benchmark does (arXiv 2312.07577).
- [ ] **D3.** Report the drop as an estimate of real-world performance loss. DERRI lost about 0.06 externally.

### E. Things NOT to do
- SMOTE (already shown to hurt).
- Row-level splits.
- Choosing thresholds or models on the test set.
- Race-dependent thresholds.
- Generating "clinical notes" with an LLM from the structured fields (Patro 2026 tried it: circular, no gain).
- Changing the target to "<30 vs NO" just to report a bigger number. If you test it, report it as a separate target.

**Suggested order with 5 days left:** B4 (repeated grouped CV), then the 1c threshold/PPV table, then A2 (Elixhauser/CCS), then B1 (LightGBM), then C3 (fairness mitigation on validation). Everything else is future work for the Discussion section.

---

## Part 3. Interface: questions to answer before we build

### What the reference app teaches (readmissionprediction.streamlit.app)
**Keep:**
- a separate "how this works" area with the model details;
- a batch CSV upload with a template;
- an honest disclaimer that states the miss rate.

**Avoid:**
- six sidebar pages before you reach a prediction;
- raw numeric codes as inputs;
- uncalibrated "probability %";
- hard-coded "drivers" that are not model explanations;
- race changing the threshold;
- no baseline and no next steps.

### What our current app does, and what's wrong with it
- **Good:** a single page and a calibrated %, with "vs average 11.1%", a risk band, the band's observed rate, SHAP bars and a disclaimer.
- **Problems:**
  - **25 fields on one screen**, all equally weighted.
  - The SHAP chart shows a raw code ("discharge disposition 3").
  - "Payer: Unknown" appears as a risk driver, which clinicians would find odd.
  - No next-step guidance.
  - No uncertainty range.
  - One view for every kind of user.

### Questions for you (your answers decide the layout)

**1. Users and setting**
1. Who is the *primary* user for the demo?
   - (a) discharge nurse or physician;
   - (b) care coordinator or transition team managing many patients;
   - (c) patient or caregiver;
   - (d) all three, with separate views.
2. Is this a **one-patient calculator** (MDCalc style) or a **worklist** of many patients ranked by risk (Epic style), or both?
3. Is the goal of the demo mainly to **show the grader the science** (transparency) or to **look like a usable clinical product**?
4. Is the "platform connecting patients ↔ caregivers ↔ treating team" a real goal for this course, or a "future vision" slide? A real platform needs logins, data sharing, privacy law (PHIPA/HIPAA) and messaging. That is far beyond 5 days, so I recommend **mock-ups only**.

**2. Inputs**
5. Should users type values (as now), **upload a CSV** of discharges, or pick from **sample patients**?
6. Which inputs can be **hidden behind "More details"**, using sensible defaults? Suggestion: show the top ~8 drivers (prior inpatient/ER visits, discharge destination, length of stay, number of diagnoses, primary diagnosis, age, insulin change, A1C) and collapse the rest.
7. Should **race, sex and payer** be shown as inputs at all? They are model inputs, but displaying them invites misuse. Options: hide them and use defaults, or show them in a fairness explainer only.

**3. Outputs**
8. Show risk as a **percentage**, a **band** (low/moderate/high), **"X out of 100 similar patients"**, an **icon array**, or several of these?
9. Should each band come with **suggested actions**? For example, high → a follow-up call within 72 h, medication reconciliation, an appointment booked before discharge. If yes, who signs off on the clinical content?
10. Show an **uncertainty range** (bootstrap or conformal interval)?
11. Explanations: keep the **SHAP bar chart** for clinicians, and give patients **plain sentences** ("having 3 hospital stays last year raises the estimate")?
12. Do you want a **what-if** feature (change one input, see the risk move)? Clinicians requested it in studies, but it can be mistaken for causal advice, so it would need a warning.

**4. Transparency tab ("How this works")**
13. What goes there?
    - Suggested: a plain-language walk-through (data → split by patient → models compared → calibration → fairness audit → limits).
    - The model comparison table with CIs.
    - The calibration and decision curves.
    - The subgroup audit.
    - The leakage demo.
    - The experiment log.
    - Links to the repo and the paper.
14. One tab with expanders, or a step-by-step "walk-through" with Next buttons?

**5. Practical**
15. **Deploy publicly** for the +2% bonus? It must stay live until 1 May 2027, with the prototype notice always visible (Streamlit Community Cloud is free).
16. Desktop only, or must it work on a **phone/tablet** (bedside or patients)?
17. Language and accessibility: English only, or **French too** (McGill/Québec)? Large text, colour-blind-safe colours?
18. Any **branding**, such as McGill colours or the team name?
19. How should the **disclaimer** read? It is already required: "course prototype, not a medical device, not for clinical use".

### Things to consider that you may not have thought of yet
- **Safety and ethics:**
  - A risk score can **label patients** and shift resources.
  - Show the **miss rate** (about 43% of readmissions are not flagged) right next to the result.
  - Never present SHAP as *causes*.
  - Don't let sex or race change the decision.
- **Alert fatigue:** if one in three patients is "high", nobody acts. Tie the threshold to **team capacity**.
- **Actionability:** a score with no attached action is ignored. The literature (Duke/Epic) shows value comes from band → workflow.
- **Data the user won't have:** at discharge, a nurse won't know the "number of lab procedures". Default these clearly and show "estimated from typical values".
- **Old data:** remind users the model was trained on 1999–2008 US data. Maybe show this as a badge.
- **Privacy:** a public demo must **not accept real patient data**. Add "do not enter identifiable information", and don't store any inputs.
- **Patient-facing wording:** use natural frequencies and avoid frightening language. Focus on what the patient can do (keep the follow-up appointment, bring the medication list, know warning signs).
- **Testing with users:** even 3 people (a nurse, a classmate, a family member) running a 5-minute "think-aloud" would be a strong point for the presentation.
- **The grader's view:** the course requires the interface to show **prediction + confidence + interpretability**, and to handle bad input without crashing. We already meet this; keep it.

### My recommended layout (to react to)
- **Tab 1, Quick risk check (clinician)**
  - 8 key inputs plus a "More details" expander.
  - Result card: % and band, the baseline 11%, a range, and "about X of 100 similar patients are readmitted".
  - Top 3 reasons in plain words, with the SHAP chart one click away.
  - A suggested-actions checklist.
- **Tab 2, Patient & caregiver view**
  - The same result as an icon array.
  - Plain sentences and a "what you can do" list.
  - Printable.
- **Tab 3, Worklist (optional)**
  - Upload a CSV and get a table sorted by risk.
  - Choose a capacity ("flag top 20%") and see the PPV and sensitivity at that cut.
  - Download.
- **Tab 4, How this works**
  - A step-by-step walk-through of the methods with every result, figure and limit (the current "About" content, reorganised).
