# 003: Language pills, capacity pills and next-step checkboxes are under 44 px on touch screens

- **Rule:** KR-3 "Touch targets on touch screens" (hard, judgement). Canon `public-2026.11.06-1`, checksum `2ff9cedd…b78f`.
- **Severity:** medium. The README says the app "works on desktop, iPad and iPhone", and the patient and family view is meant to be used on a phone or tablet.
- **Blocking status:** `TOUCHES-DS` (the CSS block in `7_interface/app.py`). Not `REQUIRES-APPROVAL`.
- **Audited revision:** `origin/main` @ `10e5218`.

## Problem
```css
[data-testid="stRadioOption"] {{ border: 1.5px solid var(--ink); border-radius: 999px; padding: .3rem .9rem; margin: 0; background: #fff; cursor: pointer; }}
```
Each pill is about 3 px of border + 9.6 px of padding + one 25.6 px line, so about **38 px tall**. That applies to the English/Français toggle and to the "top … %" capacity radio.

The "Suggested next steps" checkboxes (`st.checkbox(T(a), key=f"act_{a}")`) have a hit area about as tall as one line of text, roughly 26 px.

These sizes are worked out from the CSS. Measure the rendered sizes before and after the change.

## Target
On touch screens only (`@media (pointer: coarse)`):
- radio pills and checkbox labels are at least **44 px (2.75rem)** tall;
- neighbouring hit areas do not overlap. The pills keep their `.35rem` gap, and the checkboxes are already in a column with Streamlit's default gap.

Desktop (fine pointer) does not change.

## Repo conventions
Responsive rules go in the existing `@media (max-width: 640px) {{ … }}` block at the end of the CSS. Add a sibling block in the same style.

## Steps
1. In `7_interface/app.py`, just before the closing `</style>""", unsafe_allow_html=True)` of the main CSS block, after the `@media (max-width: 640px) {{ … }}` block, add:
```css
@media (pointer: coarse) {{
  [data-testid="stRadioOption"] {{ min-height: 2.75rem; display: flex; align-items: center; }}
  [data-testid="stCheckbox"] label {{ min-height: 2.75rem; align-items: center; }}
}}
```
2. In devtools with touch emulation on, check that `[data-testid="stCheckbox"] label` is a flex container. If it is not, add `display: flex;` to that rule.

## Scope bounds
- Do not change pill padding, colours, borders or the desktop layout.
- Do not change the number input steppers or the selectboxes (Streamlit's own controls). Selectboxes are already 2.8rem.

## Verification
- **Requirement → evidence:** in Chrome devtools with iPhone 14 emulation (touch), the bounding box of each language pill, each capacity pill and each next-step checkbox label is at least 44 px tall. Take a screenshot with the boxes highlighted.
- **Overlap:** neighbouring pill boxes do not intersect.
- **Regression:** on a desktop browser with a mouse, the pill height is unchanged (about 38 px). Pytest, 12 passed.
- **Visual:** compare with `examples/iphone_fr_patient.png` and `examples/iphone_fr_result.png`.
- **Not covered:** real devices. Emulation only shows sizes; it does not show how they feel in the hand.
