# 006: The clinical-limits sentence is styled as faded small print

- **Rule:** DEC-6 "Muted text needs a role and contrast" (hard, judgement): the *role* part. Plan 001 fixes the contrast. Canon `public-2026.11.06-1`, checksum `2ff9cedd…b78f`.
- **Severity:** medium
- **Blocking status:** `REQUIRES-APPROVAL` (the owner decides how prominent the limits statement is). Not `TOUCHES-DS`.
- **Audited revision:** `origin/main` @ `10e5218`.

## Decision for the owner (before Step 1)
`limits_line` ("This tool ranks patients only moderately well (AUROC 0.68)… misses about 4 in 10 readmissions… Use it to prioritise, not to decide.") is the main safety caveat under the result. It is currently `st.caption(T("limits_line"))`, the same small grey style used for hints like "Examples fill the form with made-up values."

- **Route A: promote it.** Render it as body text, `st.markdown(T("limits_line"))`, the same style as the `band_observed` sentence above it. The caveat gets the same weight as the result. The result panel gets a little taller.
- **Route B: keep it as a caption.** Once plan 001 is done it passes contrast (6.8:1). It stays visually secondary, which suits a team that already knows the limits from training.

Recommendation: **A**, because the README presents this tool as one that prioritises patients and does not decide for them.

## Steps (route A only)
1. In `7_interface/app.py`, replace `            st.caption(T("limits_line"))` with `            st.markdown(T("limits_line"))`.

## Scope bounds
Do not change the wording in `strings.json` or any other caption.

## Verification
- Screenshot both example patients, EN and FR. The limits sentence is at body size and in ink colour, directly under the "About N of 100…" sentence.
- Pytest, 12 passed. (`_md()` now also includes this text, and no test asserts that it is absent.)
