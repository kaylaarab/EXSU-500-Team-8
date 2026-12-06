# 005: Result meter: "average" label overlaps the band scale line; tabular figures on the big number

- **Rules:** ST-3 "No near-touching edges" (hard, judgement) and TY-1 "Plain font numerals in regular text" (hard, judgement). Canon `public-2026.11.06-1`, checksum `2ff9cedd…b78f`.
- **Severity:** low
- **Blocking status:** `TOUCHES-DS` (the CSS block in `7_interface/app.py`). Not `REQUIRES-APPROVAL`.
- **Audited revision:** `origin/main` @ `10e5218`.

## Problem
```css
.meter {{ position:relative; height: 10px; border-radius: 999px; margin: 1.3rem .4rem 1.7rem; overflow: visible; … }}
.meter .avg {{ position:absolute; top: 16px; font-size:.75rem; … }}
.scale {{ font-size:.82rem; color:#5d6a6c; margin: -.4rem .4rem .8rem; }}
.band .num {{ … font-variant-numeric: tabular-nums; }}
```
- The `.avg` label ("average 11%") is positioned at 16 px and is about 19 px tall, so it ends about 35 px below the top of the meter. The `.scale` line starts at 10 + 27.2 − 6.4 ≈ **31 px**. The two text boxes overlap by about 4 px, and the letters sit only a few px apart (`examples/iphone_fr_result.png`, "moyenne 11 %" over "Faible : moins de 8 %…").
- `tabular-nums` on a single display number does nothing useful, and TY-1 rules it out for regular text. (The slashed zero in "2008" and "100" is Atkinson Hyperlegible's normal glyph, chosen on purpose for legibility. That is **not** a finding.)

## Target
- The bottom of `.avg` and the top of `.scale` are at least 8 px apart: meter bottom margin `2.2rem` and scale top margin `0`.
- `.band .num` has no `font-variant-numeric`.

## Steps
1. In `.meter {{ … }}` change `margin: 1.3rem .4rem 1.7rem;` to `margin: 1.3rem .4rem 2.2rem;`.
2. In `.scale {{ … }}` change `margin: -.4rem .4rem .8rem;` to `margin: 0 .4rem .8rem;`.
3. In `.band .num {{ … }}` delete ` font-variant-numeric: tabular-nums;`.

## Scope bounds
Leave the wristband shape, the clasp, the colours, the meter scale (`scale_max = 0.40`) and the wording alone.

## Verification
- **Requirement → evidence:** in devtools, `.scale`'s top minus `.avg`'s bottom is at least 8 px, on desktop and at a 390 px width, for both example patients, in EN and FR.
- **Visual:** compare with `examples/iphone_fr_result.png`. The labels are separated and nothing else moves.
- **Regression:** pytest, 12 passed.
