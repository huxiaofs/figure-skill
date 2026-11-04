# fig2-bcopd-system

The cartoon "system overview" figure that set the visual language for everything else: XeTeX/TikZ,
Comic Sans MS + Computer Modern math, pastel rounded cards, blue dotted outer frames, black mitered arrows.

Files, in the order they were produced:

| File | What it is |
|---|---|
| `bcopd_cartoon.pdf` | original, 504.87 x 258.44 bp |
| `bcopd_cartoon_edited.pdf` | edit 1 — formulas rewritten, reward box regrown |
| `bcopd_cartoon_edited_v2.pdf` | edit 2 — "Grounded" removed, path names renamed, 90-day rule removed |
| `bcopd_cartoon_edited_v3.pdf` | edit 3 — pills widened and spread, exit arrow shortened |
| `bcopd_cartoon_rebuilt.tex` | from-scratch TikZ rebuild of the original (0.5% mean pixel diff) |

The generator for the rebuild is `skills/pdf-figure-edit/rebuild/gen_bcopd.py`; the edit scripts are
`skills/pdf-figure-edit/examples/build_bcopd_*.py`. Each script asserts the op indices it depends on, so it
fails loudly if pointed at a different revision.

Why it matters as a reference: the icons (snowflake, tag, cart, check, cross) are the 6-glyph FontAwesome
subset in `skills/pdf-figure-edit/rebuild/fonts/FAsub.ttf`; the organic icons (people, flame, grad cap,
hexagons) are baked outlines in `icons.json`.
