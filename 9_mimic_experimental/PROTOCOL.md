# MIMIC-IV experiment: analysis plan

Written and committed on 6 Dec 2026, **before** any script was run on the full MIMIC-IV data, so the choices below were not tuned to the results. Anything changed after the first run is listed at the end, with the reason.

## Questions
1. **Transport.** Does our UCI-trained model keep its discrimination and calibration in a different hospital and period (Beth Israel Deaconess Medical Center, Boston, 2008 to 2022)?
2. **Ceiling.** Is the ~0.68 AUROC a limit of the UCI variables? With MIMIC's richer data (lab values, insurance, service, ICU stay), does a model trained on MIMIC do clearly better than one trained on the shared variables only?
3. **Fairness.** Do the subgroup gaps seen in UCI (lower sensitivity for men, lower AUROC with age) appear again?

## Data
MIMIC-IV v3.1, `hosp` module (Johnson et al., *Scientific Data* 2023; PhysioNet). Credentialed access by Larissa Chiu. Data stay on her computer; only aggregate results leave it (see README).

## Cohort (mirrors Strack et al. 2014, the UCI inclusion rules, and our own exclusions)
Each admission is one row. An admission is included if all of these hold:
- a diabetes diagnosis in any position: ICD-9 `250.x` or ICD-10 `E08` to `E13`;
- an inpatient admission type (`EW EMER.`, `DIRECT EMER.`, `URGENT`, `ELECTIVE`, `SURGICAL SAME DAY ADMISSION`); observation stays are left out because UCI holds inpatient encounters only;
- length of stay 1 to 14 days (calendar days, as in UCI);
- at least one lab test and at least one prescription during the stay;
- not discharged dead (`DIED`, or `hospital_expire_flag` = 1) and not discharged to hospice (our UCI exclusion).

## Outcome
**Primary:** any later admission of the same patient to this hospital that starts within 30 days of discharge.
Sensitivity analyses, decided now:
- (S1) unplanned readmissions only (the later admission is not `ELECTIVE` or `SURGICAL SAME DAY ADMISSION`);
- (S2) leaving out stays where the patient died within 30 days of discharge without being readmitted (they could not be readmitted);
- (S3) ICD-9-era admissions only, and ICD-10-era only (the coding change in Oct 2015 alters the diagnosis groups).

## Shared ("harmonized") variables
Only variables that mean the same thing in both datasets. The UCI model is retrained on these alone; the deployed 49-variable model cannot be applied to MIMIC directly.

| Variable | UCI | MIMIC-IV |
|---|---|---|
| race, sex, age (10-year bands) | as given | `race` grouped to the UCI categories; `gender`; age at admission from `anchor_age` and `anchor_year` |
| admission type, admission source, discharge destination | ID codes | mapped to the UCI codes (`mimic_common.py`, one table per variable) |
| length of stay | `time_in_hospital` | calendar days |
| number of lab tests | `num_lab_procedures` | distinct lab specimens |
| number of procedures | `num_procedures` | rows in `procedures_icd` |
| number of medications | `num_medications` | distinct drug names in `prescriptions` |
| inpatient stays in the past year | `number_inpatient` | earlier inpatient admissions within 365 days |
| number of diagnoses | `number_diagnoses` (max 16) | rows in `diagnoses_icd`, capped at 16 |
| first three diagnoses | grouped ICD-9 (9 groups) | same groups; ICD-10 mapped chapter by chapter |
| HbA1c result | `>8`, `>7`, `Norm`, `None` | % HbA1c during the stay, same cut-offs |
| each diabetes drug, any diabetes drug | Up/Down/Steady/No collapsed to Yes/No | drug name found in `prescriptions` |

**Left out, because they cannot be matched:** outpatient and emergency visits in the past year (MIMIC `hosp` has no outpatient visits; ED visits not ending in admission are in a separate module), dose changes (`Up`/`Down`, `change`, `num_med_changes`), `max_glu_serum` (rarely measured in UCI, almost always in MIMIC), `payer_code` and `medical_specialty` (no reliable one-to-one mapping). Script 24 showed that dropping payer and specialty costs 0.006 AUROC in UCI.

**Extra MIMIC variables (question 2 only):** last value during the stay of creatinine, urea, sodium, potassium, bicarbonate, glucose, albumin, haemoglobin, white cells and platelets; highest glucose; HbA1c value; insurance; first hospital service; any ICU stay; number of transfers; earlier admissions through the ED in the past year.

## Analyses
**A. External validation (question 1).** CatBoost with the deployed model's settings (depth 4, learning rate 0.1, early stopping on validation, class weights), trained on the UCI training set with the shared variables, Platt-calibrated on UCI validation. Scored once on the UCI test set (internal reference) and once on the whole MIMIC cohort. Reported: AUROC and AUPRC with 95% CIs from 1,000 patient-level bootstrap resamples; Brier score; calibration-in-the-large, calibration slope and observed/expected ratio; sensitivity and specificity at the threshold chosen on UCI validation; a decile calibration plot.
Recalibration: logistic recalibration fitted on MIMIC patients in the 2008 to 2013 groups and checked on patients in 2014 and later.

**B. Models trained on MIMIC (question 2).** Patients split by `anchor_year_group`, which gives a split that is both by patient and roughly by time: train 2008 to 2013, validation 2014 to 2016, test 2017 to 2022. Logistic regression and CatBoost, each on (i) the shared variables and (ii) shared plus extra variables. Settings fixed in advance (no search); early stopping and Platt calibration on validation only; the test set scored once. Paired patient-bootstrap differences: CatBoost (ii) vs (i), and CatBoost (i) trained on MIMIC vs the transported UCI model on the same test patients.

**C. Subgroups (question 3).** On the MIMIC cohort (A) and the MIMIC test set (B): AUROC and sensitivity by sex, age band (under 50, 50 to 69, 70 and over) and race group.

## How the results will be read (decided now)
- **The model transports** if the external AUROC's 95% CI includes values of 0.65 or more and, after recalibration, the calibration slope is between 0.8 and 1.2.
- **The UCI variables are the ceiling** if CatBoost with extra variables beats CatBoost with shared variables by 0.02 AUROC or more, with the paired 95% CI above 0.
- **A local model is needed** if CatBoost trained on MIMIC with shared variables beats the transported model by 0.02 or more on the same test patients.
- Differences smaller than these are reported as no meaningful difference.

## Reporting
TRIPOD+AI items for external validation (Collins et al., *BMJ* 2024): cohort flow with counts, missing data per variable, differences in case mix between the datasets, calibration and discrimination with CIs, subgroup results. Counts under 11 are shown as `<11`.

## Changes after the first run
None yet.
