# 007: Emoji used as interface icons

- **Rule:** ST-11 "Emoji are content, not interface icons" (hard, judgement). Related: ST-1 "Icons come from one chosen set". Canon `public-2026.11.06-1`, checksum `2ff9cedd…b78f`.
- **Severity:** medium. This is the clearest sign of generated UI in the app, and it sits in the patient-facing view.
- **Blocking status:** `REQUIRES-APPROVAL` (remove the icons, or swap them for a real icon set). Not `TOUCHES-DS` in route A; route B adds one CSS rule.
- **Audited revision:** `origin/main` @ `10e5218`.

## Problem
The app already uses an icon set, Material Symbols (`st.warning(T("banner"), icon=":material/info:")`), but it also uses emoji as icons:
- `i18n/strings.json` `help_1`…`help_5`, in **both** `en` and `fr`, start with 📅 💊 🩸 📞 👪. `app.py` splits them off as list markers: `cards = "".join(f'<div class="help"><span class="ico">{h.split(" ", 1)[0]}</span>{h.split(" ", 1)[1]…`
- `st.caption("🔒 " + T("hidden_note"))`
- `st.caption("📝 " + T("next_steps_note"))`
- `st.warning("🔒 " + T("worklist_privacy"))`

The emoji come from the wireframe in `REDESIGN_PROPOSAL.md`, section 4B. That wireframe is a proposal: the decisions table in section 5 does not mention icons, so this is not a recorded owner decision.

## Decision for the owner (before Step 1)
- **Route A: remove the icons.** The sentences read fine without them. This is the smallest change and leaves no icons in the patient view.
- **Route B: use Material Symbols**, the set the app already uses, with Streamlit's `:material/name:` shortcodes. This keeps a visual cue for readers who scan, which may help patients with low literacy. It needs a small markup change, because shortcodes do not render inside raw HTML.

## Steps: both routes
1. In `i18n/strings.json`, remove the leading emoji and the space after it from `help_1`…`help_5`, in both `en` and `fr`. For example, `"📅 Go to your follow-up appointment — write down the date"` becomes `"Go to your follow-up appointment — write down the date"`.

## Steps: route A
2. In `app.py`, replace the `cards = "".join(...)` expression with:
   `cards = "".join(f'<div class="help">{T(f"help_{i}")}</div>' for i in range(1, 6))`
3. Delete the CSS line `.help .ico {{ … }}`.
4. Replace `st.caption("🔒 " + T("hidden_note"))` with `st.caption(T("hidden_note"))`, and `st.caption("📝 " + T("next_steps_note"))` with `st.caption(T("next_steps_note"))`.
5. Replace `st.warning("🔒 " + T("worklist_privacy"))` with `st.warning(T("worklist_privacy"))`.

## Steps: route B
2. Replace the two lines `cards = …` and `st.markdown(f'<div class="helps">{cards}</div>', unsafe_allow_html=True)` with:
```python
        with st.container(key="helps"):
            for i, ico in zip(range(1, 6), ["event", "medication", "bloodtype", "call", "family_restroom"]):
                st.markdown(f":material/{ico}: {T(f'help_{i}')}")
```
3. Replace the CSS lines `.helps {{…}}`, `.help {{…}}` and `.help .ico {{…}}` with:
   `.st-key-helps {{ max-width: 46rem; }} .st-key-helps p {{ font-size: 1.12rem; line-height: 1.45; }}`
4. `st.caption(":material/lock: " + T("hidden_note"))` and `st.caption(":material/edit_note: " + T("next_steps_note"))`.
5. `st.warning(T("worklist_privacy"), icon=":material/lock:")`.

## Scope bounds
- Leave the page favicon (`page_icon="🩺"`) as it is. It is browser chrome, not part of the interface.
- Do not reword any string.
- If plan 004 has not been run yet, leave the `.help` borders to it in route A.

## Verification
- `grep -nP '[\x{1F300}-\x{1FAFF}]' 7_interface/app.py 7_interface/i18n/strings.json` returns only the `page_icon` line.
- Screenshot the patient and family view (desktop and iPhone, EN and FR) and the Worklist privacy notice. Route B: every icon is a Material Symbol at text size, and none falls back to raw text such as ":material/event:".
- Pytest, 12 passed. `test_every_string_has_both_languages` still holds, because no keys change.
