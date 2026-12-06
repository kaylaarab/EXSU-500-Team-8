# 004: Extra lines: masthead rule, form-card shadow line, lines between "What helps" rows

- **Rule:** DEC-2 "Lines only where structure needs them" (hard, judgement). Canon `public-2026.11.06-1`, checksum `2ff9cedd…b78f`.
- **Severity:** low
- **Blocking status:** `TOUCHES-DS` (the CSS block in `7_interface/app.py`). Not `REQUIRES-APPROVAL`.
- **Audited revision:** `origin/main` @ `10e5218`.

## Problem (three spots, all in `7_interface/app.py`)
1. **Masthead rule.** `st.markdown('<div class="rule"></div>', unsafe_allow_html=True)`, styled by `.rule {{ border-top: 1px solid var(--rule); margin: .6rem 0 1rem; }}`. The bordered banner box comes straight after it, and the tab bar's `border-bottom` comes after that, so the top of the page has three horizontal edges within about 250 px (`examples/desktop_patient.png`). The banner box already separates the masthead from the content.
2. **Form card.** `[data-testid="stForm"] {{ … border: 1px solid var(--rule); … box-shadow: 0 1px 0 var(--rule); }}`. A shadow with 0 blur is a second line under the 1px border, so the bottom edge is marked twice.
3. **"What helps" rows.** `.helps {{ border-top: 1px solid var(--rule); … }}` and `.help {{ … padding: .8rem 0; border-bottom: 1px solid var(--rule); … }}`. These are single-column sentences, already separated by .8rem of padding. Nothing needs to be read across columns.

Checked and **kept**: the dashed lines between "Main reasons" rows (`.reason`). The eye has to cross a wide gap to reach the right-aligned "raises the estimate", which is the exception DEC-2 allows.

## Target
- No `.rule` element and no `.rule` CSS.
- The form card keeps its white background, 1px border and 10px radius, without the `box-shadow`.
- "What helps" rows are separated by padding only.

## Steps
1. Delete the line `st.markdown('<div class="rule"></div>', unsafe_allow_html=True)`.
2. Delete the CSS line `.rule {{ border-top: 1px solid var(--rule); margin: .6rem 0 1rem; }}`.
3. In the `[data-testid="stForm"]` rule, delete ` box-shadow: 0 1px 0 var(--rule);` and keep the rest.
4. Change `.helps {{ border-top: 1px solid var(--rule); max-width: 46rem; }}` to `.helps {{ max-width: 46rem; }}`.
5. In `.help {{ … }}`, delete ` border-bottom: 1px solid var(--rule);` and keep the rest.
   If plan 007 route B has already replaced the `.help` markup, apply steps 4–5 to the `.st-key-helps` rules instead, or skip them if they have no borders.

## Scope bounds
Leave the `.reason` rows, the tab bar border, the expander and the banner box alone (plan 002 handles the banner).

## Verification
- **Visual:** new screenshots of the masthead area, the form card bottom and the "What helps" list (desktop and iPhone), compared with `examples/desktop_patient.png` and `examples/desktop_quick_check.png`. Grouping should still read clearly. If the banner now sits too close to the masthead, add `margin-top: .6rem` to `.masthead`. Do not bring the line back.
- **Regression:** pytest, 12 passed.
