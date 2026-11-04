# Style guide

Distilled from the figures that were reviewed and approved. Numbers matter: they came from measuring
rendered output, not from taste.

## Type

| Role | Face | Size (single column, 241 bp) | Size (full width, 504 bp) |
|---|---|---|---|
| Panel title | Comic Sans MS Bold | 7.4 pt | 7.6-7.7 pt |
| Explanatory sub-line | Comic Sans MS regular | 6.9 pt | 6.6-6.9 pt |
| Node / chip label | Comic Sans MS | 6.6-6.8 pt | 6.8-7.0 pt |
| Small annotation | Comic Sans MS | 6.0-6.2 pt | 6.0-6.2 pt |
| Model name (LLM) | Comic Sans MS Bold | 8.2 pt | 8.2 pt |

- Nothing below **6.0 pt** at 241 bp wide. `figkit.Fig.text()` asserts this.
- Comic Sans MS has **no italic** on macOS; italic runs become upright. Say so when it matters.
- For a restrained, non-cartoon figure inside a LaTeX paper, use the paper's own body face (e.g. Times/Libertine)
  and the matplotlib default palette of that paper's plots; do not mix the two styles in one document.
- Math: `mathspec` / Comic Sans letters + upright Greek echo the XeTeX cartoons; in matplotlib use
  `mathtext.fontset: stix` and real subscripts, never Unicode sub/superscript characters.

### Font resolution

`Comic Sans MS -> Comic Neue -> Comic Neue from assets/fonts -> DejaVu Sans`, resolved automatically by
`figkit.Fig()` and printed by `Fig.font_used`. Comic Neue is close but not identical: verify widths after
switching (the `fit_text` guard raises instead of silently shrinking below 6 pt).

## Colour roles

| Token | Hex | Use |
|---|---|---|
| ink | `#222222` | body text, arrows |
| note grey | `#6F6F6F` | secondary labels |
| brown | `#A9560F` | row/panel titles (including the "removed" row) |
| orange | `#D2761B` | explanatory sub-line |
| crimson | `#C0262D` | the thing that fails / persists, the bypass path, "direct" labels |
| green | `#3F7F2A` | the fix |
| dot border | `#3D5A9E` | outer dotted frame |

Pastel fills: yellow `#FFF0C4`, peach `#FADCCB`, blue `#DCE7F5`, pink `#F6CFD8`, green `#DCEED6`,
lilac `#E8DDF3`, rose `#FBE3E6`, grey `#E6E6E6`.

Restrained scientific variant (used for the OPD drafts): blue `#3157D5`, orange `#F28E2B`, green `#228833`,
red `#CC6677`, blue fill `#8FB0DE`. Keep bar coding consistent with the paper's own figures.

## Line and shape

- Outer panel frame: dotted, 1.146 bp, `on 0 off 2.291`, round caps.
- Dashed boxes: 0.747 bp (panel) or 0.598 bp (inner), `on 3.387 off 2.391`.
- Card outline `.7`, arrows `.697` with a filled miter head (length 1.88, width 1.59).
- Highlight ring: **one smooth rounded rectangle**, 1.0 bp, 1.1-1.6 pt outside the chip. Do not hand-jitter it;
  jitter reads as a crooked line at print size. Hand-drawn feel comes from icons and dashed paths.
- Cross-out marks: two slightly jittered strokes.

## Spacing

- Neighbouring frames: **1.5-2.2 pt of visible air**. 0.7 pt reads as "touching" (measured at 600 dpi).
- Text to its container edge: >= 1 pt, descenders included.
- Row pitch inside a stacked figure: keep ascender/descender clearance ~2 pt after subtracting script extents.
- Single column budget: 241 bp wide; height 232-252 bp is comfortable, > 260 bp starts pushing body text.

## Verification habits

- Render at the real print width (`dpi = width_pt / 72 * 220`) before judging legibility.
- Compare against the reference with `skills/pdf-figure-edit/rebuild/compare.py` (mean abs error + overlay:
  red = reference only, blue = new only).
- Gaps: `figkit.ink_gaps(pdf, x0, x1, y0, y1)` — pick a column window with no text.
- Text in boxes: `skills/pdf-figure-edit/scripts/verify_text_and_margins.py`.
