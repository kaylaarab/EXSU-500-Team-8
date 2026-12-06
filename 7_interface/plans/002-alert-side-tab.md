# 002: One side-tab style on every alert; error loses its state colour

- **Rules:** DEC-1 "Structure before decoration" and DEC-2 "Lines only where structure needs them" (hard, judgement). Canon `public-2026.11.06-1`, checksum `2ff9cedd…b78f`.
- **Severity:** medium. The thick accent stripe down the left side is a well-known sign of generated UI. Error messages also lose their red error styling.
- **Blocking status:** `TOUCHES-DS` (the CSS block in `7_interface/app.py`). Not `REQUIRES-APPROVAL`.
- **Audited revision:** `origin/main` @ `10e5218`.

## Problem
`7_interface/app.py`, under the comment `/* disclaimer: calm printed notice, not a yellow box */`:
```css
[data-testid="stAlertContainer"] {{ background: #fff; border: 1px solid var(--rule); border-left: 5px solid var(--ink); border-radius: 6px; }}
[data-testid="stAlertContainer"] p, [data-testid="stAlertContainer"] [data-testid="stAlertDynamicIcon"] {{ color: var(--ink); }}
```
1. The 5px ink stripe on the left adds nothing. The white box, its 1px border and the bold first sentence already mark the notice.
2. The selector matches every alert, not only the disclaimer: `st.warning(banner)`, `st.info(patient_not_prediction)`, `st.info(patient_none / excluded_dispo)`, `st.warning(worklist_privacy)`, `st.warning(worklist_bad_rows)` and both `st.error(...)` calls. An error such as "Could not compute a score…" or "This file could not be read…" looks the same as the neutral notice. That is a lost state.

## Target
- Neutral notices (info and warning): white background, 1px `var(--rule)` border, 6px radius, ink text. No left stripe.
- `st.error`: Streamlit's default error styling (red tint and red text), with no override.

## Repo conventions
Streamlit widgets are styled through `data-testid` selectors in the one CSS block. This code already uses `:has(...)`: `[data-testid="stCheckbox"] label:has(input:checked) > span:first-child`.

## Steps
1. In a running app (`python -m streamlit run 7_interface/app.py`), open devtools. Trigger an error on the Worklist tab by uploading a non-CSV file renamed to `.csv`. Note the `data-testid` of the element inside `stAlertContainer` for an error. In recent Streamlit it is `stAlertContentError`; info and warning use `stAlertContentInfo` and `stAlertContentWarning`. Use whatever name the DOM shows.
2. Replace the two lines quoted above with:
```css
[data-testid="stAlertContainer"]:not(:has([data-testid="stAlertContentError"])) {{ background: #fff; border: 1px solid var(--rule); border-radius: 6px; }}
[data-testid="stAlertContainer"]:not(:has([data-testid="stAlertContentError"])) p, [data-testid="stAlertContainer"]:not(:has([data-testid="stAlertContentError"])) [data-testid="stAlertDynamicIcon"] {{ color: var(--ink); }}
```
   If step 1 showed a different test id, put that name in place of `stAlertContentError`.
3. Keep the comment line above them.

## Scope bounds
- Do not change any `st.warning`, `st.info` or `st.error` call, and do not change any alert wording.
- Do not change the banner's place at the top or in the footer.

## Verification
- **Requirement → evidence:** the top banner and "This is not a prediction…" have no left stripe (screenshot). The bad-file error on the Worklist tab shows red error styling (screenshot).
- **DS consumption:** in devtools, the error alert's computed `border-left-width` is no longer 5px, and its background comes from Streamlit's own error style.
- **Regression:** pytest, 12 passed. The banner still appears above the tabs and in the footer, in EN and FR.
- **Visual:** compare with `examples/desktop_patient.png` (banner and "not a prediction" box). The only change should be the missing stripe.
