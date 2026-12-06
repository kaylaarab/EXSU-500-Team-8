# Interface redesign proposal (6 Dec 2026)

> **Status:** built and adopted. The redesign is now the live app, `app.py` (v3); the app this proposal calls
> "the current app" is archived in `archive/v2/`. Decisions are recorded in section 5.

The current app (`app.py`) stays in place until a replacement passes the same tests (`test_app.py`).
Nothing here changes the model.

## 1. Who is this most clinically meaningful for?

**The best primary user is the transitions-of-care (discharge-planning) team.** That means the
discharge nurse or nurse case manager, the discharge coordinator and the clinical pharmacist, deciding *who
gets extra follow-up* in the last 24 hours before discharge.

| Why this user | Evidence from our own results |
|---|---|
| The model only uses information that exists at discharge (stay, history, diagnoses, medications) | Dataset design |
| It is good at **ranking** patients, not at deciding for one patient | AUROC 0.68; PPV 18% at the current threshold (`5_results/extended/threshold_table.csv`) |
| Ranking is exactly what a team with limited follow-up slots needs | Flagging the top 20% of discharges (cut-off chosen on validation) catches 38% of readmissions, and 1 in 4.6 flagged patients is readmitted (`capacity_thresholds.csv`) |
| The risk bands separate patients well | Observed readmission: low 5.6%, moderate 11.5%, high 21.8%; high vs low relative risk 3.9 (95% CI 3.4-4.5) (`risk_bands.csv`) |
| The action is cheap and low-harm (a phone call, medication reconciliation, an early clinic slot) | A false alarm costs little, which matches a modest PPV |

**Secondary users:**
- **The discharging physician** wants the same score as a quick check on a single patient.
- **Patients and caregivers** should get a **shared, plain-language explanation that the clinician walks
  through with them**, not a standalone patient app. A 0.68-AUROC score is not precise enough for an individual
  to act on alone, and an unexplained "high risk" label can cause anxiety. The patient view should be about
  **what they can do**: keep the follow-up appointment, bring the medication list, know the warning signs, and
  who to call.

**The reference app (readmissionprediction.streamlit.app) best serves analysts, instructors and graders.** It is a
data-science report with a calculator attached:
- six pages of exploratory analysis, statistics and fairness results before any prediction;
- raw numeric codes as inputs;
- uncalibrated "probability".

It is good transparency material. That material belongs in our "How this works" tab, not on the first
screen a clinician sees.

## 2. What to keep from the current app, and what to replace

**Keep** (the back end, all reused as-is):
- the trained model;
- the validation-fitted calibration, so the % is meaningful;
- the risk bands and their observed rates;
- the SHAP explanation;
- the "not a medical device" banner on every screen;
- the input validation, the regression tests, and the "About, results and limits" content.

**Replace** (the front end):
- 25 equally weighted fields on one screen → 8 key fields, with the rest behind "More details" and defaults shown;
- the raw-code label in the explanation ("Discharged to: discharge disposition 3") → plain names;
- "Payer: Unknown" shown as a risk driver → hide payer, race and sex from the explanation; keep them in the fairness tab;
- no next steps → a suggested-actions checklist per band;
- no uncertainty → a range, plus an "uncertain" flag from the conformal analysis (`5_results/extended/conformal.csv`);
- one view for everyone → clinician, patient/caregiver and worklist views.

**Recommendation:** archive `app.py` into `7_interface/archive/` only once the new app passes `test_app.py` and the
team has signed off. Until then the current app remains the working demo.

## 3. Platform: desktop website + iPad + iPhone, in French and English

- **One responsive web app** works on desktop, iPad and iPhone browsers and can be "added to home screen"
  like an app (a progressive web app). This is the realistic choice before 11 Dec.
- A native iOS app (App Store) is a separate multi-week project, with Apple review and a developer account. List it
  as future work.
- **Streamlit** (what we have) can do this:
  - one column on phones;
  - large touch targets;
  - a language toggle;
  - a free public deployment (Streamlit Community Cloud) for the +2% bonus, which must stay live until 1 May 2027.

  If the team wants a more polished mobile feel later, the same model can sit behind a small API with a React
  front end.
- **Bilingual (FR/EN):**
  - every label, explanation and action comes from one translation file (built as one file, `i18n/strings.json`, holding English and French);
  - a toggle at the top, with French available everywhere, consistent with Québec's language requirements for
    public-facing health information;
  - a francophone clinician should review the medical wording, especially the patient-facing text.

## 4. Wireframes

### A. Clinician: quick risk check (desktop or iPad)
```
┌──────────────────────────────────────────────────────────────────────────┐
│ ⚠ Course prototype – not a medical device – not for clinical use  [FR|EN]│
├──────────────────────────────────────────────────────────────────────────┤
│ Quick risk check │ Patient & family │ Worklist │ How this works          │
├───────────────────────────────┬──────────────────────────────────────────┤
│ KEY DETAILS (8)               │  RESULT                                  │
│ Hospital stays, past year [3] │  ┌────────────────────────────────────┐  │
│ ER visits, past year      [2] │  │  HIGH   27%  (range 24-31%)        │  │
│ Going home to   [Nursing fac.]│  │  Average patient: 11%              │  │
│ Days in hospital          [9] │  │  About 22 of 100 patients in this  │  │
│ Number of diagnoses       [9] │  │  band were readmitted              │  │
│ Main reason [Heart/circulation]│  └────────────────────────────────────┘  │
│ Age group             [70-79] │  TOP REASONS                             │
│ Insulin changed?       [Up ▲] │  ▲ 3 hospital stays in the past year     │
│ ▸ More details (defaults used)│  ▲ Discharged to a nursing facility      │
│                               │  ▲ 2 ER visits in the past year          │
│ [ Estimate risk ]             │  ▸ Full explanation (chart)              │
│                               │  SUGGESTED NEXT STEPS (team to approve)  │
│                               │  ☐ Follow-up call within 72 h            │
│                               │  ☐ Medication reconciliation             │
│                               │  ☐ Clinic appointment booked before d/c  │
│                               │  Misses about 4 in 10 readmissions.      │
└───────────────────────────────┴──────────────────────────────────────────┘
```

### B. Patient and family (iPhone, read together with a nurse)
```
┌──────────────────────────────┐
│ ⚠ Learning tool, not medical │
│   advice            [FR|EN]  │
│ Your chance of coming back   │
│ to hospital in the next month│
│                              │
│ 🟥🟥🟥🟥🟥🟥🟥🟥🟥🟥        │
│ 🟥🟥🟥🟥🟥🟥🟥🟥🟥🟥        │
│ 🟥🟥⬜⬜⬜⬜⬜⬜⬜⬜  (100   │
│ ⬜⬜⬜⬜⬜⬜⬜⬜⬜⬜  people) │
│ ... about 22 of 100 people   │
│ like you came back.          │
│ Most people (78) did not.    │
│                              │
│ WHAT HELPS                   │
│ 📅 Keep your follow-up visit │
│ 💊 Bring all your medicines  │
│ 📞 Call if: fever, very high │
│    or low sugar, short of    │
│    breath                    │
│ 👪 Who helps you at home?    │
│ [ Print / share with family ]│
└──────────────────────────────┘
```
Wording uses natural frequencies ("22 of 100 people"), not percentages alone. The view never says "you will be
readmitted". It shows no SHAP chart; it gives at most 3 plain sentences and focuses on actions.

### C. Worklist (care coordinator, desktop)
```
Upload today's discharges (CSV template) ▸   Capacity: flag top [20%] ▾
→ 38% of readmissions caught · 1 in 4.6 flagged patients readmitted (test-set estimate)
┌────┬──────────┬───────┬──────┬──────────────────────────────┬─────────┐
│ #  │ Patient  │ Risk  │ Band │ Top reason                   │ Action  │
├────┼──────────┼───────┼──────┼──────────────────────────────┼─────────┤
│ 1  │ ID-0042  │ 34%   │ HIGH │ 4 stays past year            │ ☐ Call  │
│ 2  │ ID-0017  │ 29%   │ HIGH │ Discharged to rehab          │ ☐ Call  │
│ …  │          │       │      │                              │         │
└────┴──────────┴───────┴──────┴──────────────────────────────┴─────────┘
[Download list]  — demo data only; never upload identifiable patient data
```

### D. How this works (graders and curious users)
A step-by-step walk-through with Next/Back buttons:
1. The question and the data (1999-2008, 130 US hospitals).
2. Why we split by patient.
3. Models compared, with the table and CIs.
4. Calibration: does 20% mean 20%?
5. Who it works less well for: the sex and age audit.
6. The leakage demonstration (how 0.68 becomes 0.97).
7. Limits and what would be needed before clinical use.
8. Links to the repository and the paper.

## 5. Decisions (recorded 6 Dec 2026)

| # | Question | Decision |
|---|---|---|
| 1 | Primary user | Transitions-of-care team, as recommended |
| 2 | Suggested actions | Agreed, provided they follow current guidance. Wording now follows the ADA Standards of Care in Diabetes 2026, section 16 (follow-up within 1 month, or 1–2 weeks if diabetes medications changed) and the AHRQ minimum discharge plan; still shown as a draft for the clinical lead |
| 3 | Worklist | Included, with the demo CSV upload ready for the demo |
| 4 | Public deployment | Yes (Streamlit Community Cloud), live at <https://exsu-500-team-8-readmission.streamlit.app/>; see `README.md` |
| 5 | French review | French text reviewed and corrected by hand (6 Dec 2026, `i18n/FR_REVIEW.md`; DeepL was not used); still to be approved by a francophone clinician |
| 6 | Sex, race, payer | Hidden in the clinician view (see `5_results/extended/hidden_vs_visible_attributes.csv`) |

## 6. Original list of decisions needed (kept for the record)
1. Is the primary user the transitions-of-care team, as recommended?
2. The suggested-actions wording: who approves it? A nurse or physician on or near the team, or a cited guideline (ADA Standards
   of Care, section 16: hospital discharge planning).
3. Include the worklist (CSV upload) for the demo, or only the single-patient views?
4. Deploy publicly for the +2% bonus? If yes, add an explicit "do not enter real patient information" notice and store
   no inputs.
5. Who reviews the French text?
6. Should race, sex and payer be hidden from inputs (defaults used) in the clinician view? Recommended: yes. They stay in the
   fairness tab.
