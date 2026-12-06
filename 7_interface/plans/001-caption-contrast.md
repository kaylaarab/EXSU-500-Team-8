# 001: Captions fail text contrast (muted grey on paper)

- **Rule:** DEC-6 "Muted text needs a role and contrast" (hard, judgement). Canon `public-2026.11.06-1`, index checksum `2ff9cedd…b78f`, source UNSLOP (CC BY 4.0).
- **Severity:** high
- **Blocking status:** `TOUCHES-DS` (the CSS block in `7_interface/app.py`, `st.markdown(f"""<style>…`, about lines 230–323; it is the app's only design-system source). Not `REQUIRES-APPROVAL`.
- **Audited revision:** `origin/main` @ `10e5218`. Find code by the quoted text, not by line number.

## Problem
`st.caption()` keeps Streamlit's default fade: the caption container has **`opacity: 0.6`** over ink text (checked live in Streamlit 1.66.1). In `examples/desktop_quick_check.png` (a saved screenshot, not a live run) the caption text measures about **#757e81**:
- on the white form card: about **4.15:1**
- on the page background `#f2f5f4` (`--paper`): about **3.8:1**

Regular-size text needs at least 4.5:1. The app shows 12 strings as captions: `check_intro`, `examples_caption`, `hidden_note`, `limits_line`, `shap_caption`, `next_steps_note`, `patient_intro`, `print_hint`, `worklist_intro`, `how_intro`, `how_links`, plus the footer `banner` and `masthead`. Several of them are not secondary information: the clinical limits sentence, the guideline source for the next steps, and the repeated not-a-medical-device notice.

The current code sets no caption colour. The `:root` line reads:
```css
:root {{ --ink:{INK}; --teal:{TEAL}; --paper:{PAPER}; --rule:{RULE}; }}
```
The muted grey `#47585b` is already used as literal hex in `.masthead .sub`, `.stTabs [role="tab"] p` and `.band .lbl`.

## Target
- Add a token: `--muted: #47585b`. It is the muted grey the app already uses, at **7.5:1 on white and 6.8:1 on `--paper`**.
- Captions use `opacity: 1` and `color: var(--muted)`.
- Replace the three literal `#47585b` uses with `var(--muted)`. The rendered colour does not change.

## Repo conventions
Tokens are Python constants on one line, exposed as CSS custom properties in `:root`. For example: `INK, TEAL, PAPER, RULE = "#1a2a2e", "#0f6b66", "#f2f5f4", "#d3dcda"`.

## Steps
1. In `7_interface/app.py`, change `INK, TEAL, PAPER, RULE = "#1a2a2e", "#0f6b66", "#f2f5f4", "#d3dcda"` to `INK, TEAL, PAPER, RULE, MUTED = "#1a2a2e", "#0f6b66", "#f2f5f4", "#d3dcda", "#47585b"`.
2. Change `:root {{ --ink:{INK}; --teal:{TEAL}; --paper:{PAPER}; --rule:{RULE}; }}` to `:root {{ --ink:{INK}; --teal:{TEAL}; --paper:{PAPER}; --rule:{RULE}; --muted:{MUTED}; }}`.
3. Directly after that `:root` line, add:
   `[data-testid="stCaptionContainer"] {{ opacity: 1; }}`
   `[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p {{ color: var(--muted); }}`
4. In `.masthead .sub {{ … color: #47585b; … }}`, `.stTabs [role="tab"] p {{ … color: #47585b; }}` and `.band .lbl {{ color:#47585b; … }}`, replace `#47585b` with `var(--muted)`.

## Scope bounds
- Do not change the font size, the wording, or whether a string is a caption. Plan 006 decides that for `limits_line`.
- Leave `#5d6a6c` (`.meter .avg`, `.scale`, `.reason .eff`) as it is. It measures 5.1:1, which passes.
- Leave the Altair chart, the dataframes and the alerts alone.

## Verification
- **Requirement → evidence:** each caption above measures ≥ 4.5:1 on its real background. Check `hidden_note` on the white form card and `check_intro` and the footer `banner` on the paper background, with the devtools colour picker or by sampling pixels in a fresh screenshot.
- **DS consumption:** in devtools, the computed `color` of a `stCaptionContainer p` comes from `var(--muted)`. If Streamlit 1.66 names the test id differently, find the caption element in the DOM and use its real `data-testid`.
- **Regression:** `python -m pytest 7_interface/test_app.py -v` → 12 passed. Masthead subtitle, tab labels and wristband label look the same as before.
- **Visual:** compare new screenshots of Quick risk check (desktop and iPhone, EN and FR) with `examples/desktop_quick_check.png` and `examples/iphone_fr_result.png`. Only the caption grey should be darker.
- **Not covered:** dark theme. The app forces a light background and has no dark theme.
