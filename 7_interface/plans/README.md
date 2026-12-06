# unslop fix plans for `7_interface` (audit of 6 Dec 2026)

**Audited:** `kaylaarab/EXSU-500-Team-8` `origin/main` @ `10e5218`, folder `7_interface/` (app v3). The local clone was 6 commits behind; the audit read the GitHub version.
**Canon:** UNSLOP `public-2026.11.06-1`, index checksum `2ff9cedd3abd8868acb8ea7c4fffa3b32cd6ed6971788ad3aca4a1a8d19ab78f`. Topics read over MCP: `process` (`157b3276…`), `copy` (`eec7da27…`), `interface` (`602ce866…`). The routed helper was **not** run (its dependencies are not installed), so this is **not a verified routed canon and not a pass**. The `interface` topic's globs do not match `.py`; it was applied by judgement because `app.py` writes its UI as HTML and CSS.
**Detector:** ran, 0 findings. No CSS, HTML or JS files were in scope, so every finding below is **judgement**.
**Evidence:** source code, plus the team's saved screenshots in `examples/`. These are recorded examples, not a live run; the app could not be run here because Streamlit is not installed.

## Execution order
Design-system (CSS block) plans first. Locate code by the quoted text, because line numbers shift as plans land.

| # | Plan | Severity | Flags | Status | Commit |
|---|---|---|---|---|---|
| 001 | [Caption contrast + `--muted` token](001-caption-contrast.md) | high | TOUCHES-DS | done, live 6 Dec 2026 | c203fbc (PR #24) |
| 002 | [Alert side-tab border; errors lose their state](002-alert-side-tab.md) | medium | TOUCHES-DS | done, live 6 Dec 2026 | c203fbc (PR #24) |
| 003 | [Touch targets on phones and tablets](003-touch-targets.md) | medium | TOUCHES-DS | done, live 6 Dec 2026 | c203fbc (PR #24) |
| 004 | [Redundant lines](004-redundant-lines.md) | low | TOUCHES-DS | done, live 6 Dec 2026 | c203fbc (PR #24) |
| 005 | [Meter label overlap; tabular figures](005-wristband-details.md) | low | TOUCHES-DS | done, live 6 Dec 2026 | c203fbc (PR #24) |
| 006 | [Limits sentence styled as small print](006-limits-line-hierarchy.md) | medium | REQUIRES-APPROVAL: owner chose route A (body text), 6 Dec 2026 | done, live 6 Dec 2026 | c203fbc (PR #24) |
| 007 | [Emoji as interface icons](007-emoji-as-icons.md) | medium | REQUIRES-APPROVAL: owner chose route B (Material Symbols), 6 Dec 2026 | done, live 6 Dec 2026 | c203fbc (PR #24) |
| 008 | [Untranslated machine table headers](008-untranslated-tables.md) | medium | none (FR review after) | done, live 6 Dec 2026; FR headers await review | c203fbc, 28301b2 (PR #24) |

## After the plans
- 28301b2: in French, table numbers use decimal commas and a narrow space for thousands; the header spacing sits on the header row so the language buttons stay level with the title.
- PR #25 (8119ab3): the cached loader now reloads `strings.json` and the model files when they change, so the live app shows new text after a fork sync without a reboot.

## Open questions (no plan yet)
- Cell values in the "How this works" tables (model names, subgroup names such as "Caucasian" and "Female", notes) and the text in the chart images (PNG files from the analysis scripts) stay English in French mode. Decimal points are fixed: French mode shows decimal commas (28301b2).
- The wristband "clasp" circle is decoration. It was kept because the code comment presents it as a deliberate visual concept; the owner can drop it if it is not wanted.

## Checked and found fine
Typeface (Atkinson Hyperlegible, self-hosted; its slashed zero is the font's own design), sentence case throughout, a single accent colour (teal), no gradients or glow, no invented logo, no fake metrics (every number traces to `model/` or `assets/`), the "Step N of 8" label (a real sequence), button heights (48 px), the lines between "Main reasons" rows (needed to read across to the right-aligned effect), and no service text or build labels on screen.
