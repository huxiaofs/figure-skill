# fig1-motivation-shoes

Single-column motivation figure (241 x 252 bp), designed on the web and then restyled:
Comic Sans MS, clean (non-jittered) highlight rings, bcopd dash rhythm, 1.5-2 pt air between frames.

| File | Role |
|---|---|
| `fig1_motivation_1col.pdf` | the first web version (Poppins) |
| `fig1_motivation_1col_unified.pdf` | first restyle: Comic Sans, clean red rings, unified dashes |
| `fig1_motivation_1col_unified_v2.pdf` | **approved final look**: spacing fixes, row title in brown |
| `generate_fig1.py` | regenerates the approved look (Comic Sans MS) |

## What the figure argues

Two stacked rows, identical model and user, one intervention: remove the direct smartwatch evidence.
The target interest survives, and support barely moves. A dashed "generic runner prior" path bypasses the
evidence; a bottom strip shows two problems (prior shortcut, evidence insensitivity) with a schematic
support comparison.

## Boundaries to keep if you reuse it

- Wording: "direct smartwatch evidence removed", never "all evidence removed" — the running-shoe history is
  still an indirect cue, and the figure says so.
- The bars are schematic; only the measured numbers may be quoted (ΔCE and the trend), and the caption must
  say "bars are schematic".
- The example is deliberately modest (a runner -> a watch is plausible); that is what forces the claim to be
  "plausible but not evidence-grounded" rather than "the model is wrong".

## Regenerate

```bash
python3 generate_fig1.py      # writes fig1_motivation_1col.pdf/.png in the current directory
```
Needs `Comic Sans MS`; on Linux the script falls back to DejaVu Serif and the look changes.
