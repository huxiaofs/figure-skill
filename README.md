# figure-skill

Materials for producing publication figures: two Claude Code skills, the reference implementations that
were actually used, and the figures themselves as examples.

**Chinese summary:** 这个仓库保存了绘图相关的全部沉淀 —— 两个 skill(从零设计 / 精确修改已有 PDF)、
可复用的积木库、做过的所有图(含生成脚本),以及踩过的坑。换机器后执行 `./install.sh` 即可继续使用。

## Install

```bash
git clone git@github.com:huxiaofs/figure-skill.git
cd figure-skill
./install.sh            # symlinks skills/ into ~/.claude/skills/ and checks dependencies
```

Requires Python 3.9+ and a TeX distribution only if you rebuild XeTeX figures.

```bash
pip install -r requirements.txt
```

Optional (macOS): `Comic Sans MS` lives in `/System/Library/Fonts/Supplemental/`; `XeLaTeX` from MacTeX.
Font Awesome is **not** installed anywhere; `skills/pdf-figure-edit/rebuild/fonts/FAsub.ttf` is the 6-glyph
subset extracted from the original figure.

## What is here

| Path | Contents |
|---|---|
| `skills/figure-design/` | Designing a figure **from the argument**: skeleton selection, single-column layout, cartoon style, `figkit.py` building blocks |
| `skills/pdf-figure-edit/` | Editing an **existing vector PDF** without rebuilding it: content-stream surgery, font subset reuse, box/spacing fixes |
| `works/fig2-bcopd-system/` | Reference cartoon system figure: original, three edit generations, and a from-scratch TikZ rebuild (0.5% mean pixel diff) |
| `works/fig1-motivation-shoes/` | Motivation figure (single column) + generator + the reviewed, final look |
| `works/fig1-opd-motivation/` | Two design drafts for a different paper, showing how the skeleton changes with the claim |
| `works/design-tests/` | Transfer tests: same kit, different claims (paired rows / loop) |
| `assets/fonts/` | Comic Neue Regular/Bold (OFL, redistributable) + the 6-glyph FontAwesome subset |
| `verify/check_repo.py` | Re-measures every claim in these docs on the current machine |
| `docs/style-guide.md` | Palette, type scale, dash rhythm, spacing rules |
| `docs/lessons.md` | Every pitfall that cost a round trip, and the check that now catches it |
| `docs/workflow.md` | Working agreement: how to deliver, what to verify, what never to overwrite |
| `docs/environment.md` | What else is installed (Lark, plugin skills), how to restore it, and what never to back up |

## Fonts

The approved look is **Comic Sans MS**, a macOS system font that cannot be redistributed, so it is not shipped.
The repository ships **Comic Neue** (SIL OFL 1.1, `assets/fonts/OFL-ComicNeue.txt`) as the closest open
equivalent, plus the 6-glyph FontAwesome subset extracted from the original figure (schematic icons are all
drawn from primitives, so no other icon font is needed).

Resolution order everywhere (`figkit`, `generate_fig1.py`, the TikZ preamble):

```
Comic Sans MS  ->  Comic Neue (installed)  ->  Comic Neue from assets/fonts (no install needed)  ->  DejaVu Sans
```

matplotlib figures pick this up automatically (`figkit.register_bundled_fonts()`); `install.sh` additionally
copies Comic Neue into the user font directory so XeLaTeX and other tools can find it by name.
`install.sh --no-fonts` skips that step.

## Font policy: Comic Sans MS is the target

Every approved figure used **Comic Sans MS**. It is the ideal font and the resolution order is
`Comic Sans MS -> Comic Neue (installed) -> Comic Neue from assets/fonts -> DejaVu Sans`.
Comic Sans MS is not redistributable, so the repository ships Comic Neue (OFL) instead; `fontcheck.py` reports
which one a run will use, and `figkit.font_notice()` prints it for the delivery note. If the report says
FALLBACK, name the font used and avoid claiming the figure matches an approved one exactly.

```bash
python3 skills/figure-design/scripts/fontcheck.py    # exit 0 ideal, 2 fallback
FIGKIT_FONT="Comic Neue,DejaVu Sans" python3 verify/smoke_new_figure.py   # prove the fallback works
```

## Verify the repository

```bash
python3 verify/check_repo.py          # compile + measure everything (~2 min)
python3 verify/check_repo.py --no-tex # skip the LaTeX step
```

It also builds **two brand-new figures** with only the public API (`verify/smoke_new_figure.py`, also runnable
alone) — that is the test of whether the skill is actually usable, as opposed to merely reproducing old work.
It regenerates the existing figures, measures them, and fails if a documented number stops being true: fig1 size and
text fit, the 1.6 pt band clearance, the kit's guards, font resolution, the 0.5% rebuild fidelity, and stray
absolute paths. Run it after changing anything in `skills/` or `works/`.

## Where figure-specific scripts live

Scripts whose coordinates only make sense for one figure are kept **next to that figure** under
`works/<figure>/`, with a header stating which figure they belong to and why the numbers are hard-coded.
Generic helpers live in `skills/*/scripts/`. When a new figure needs a bespoke measurement, add it to its
`works/` folder rather than deleting it — the hard-coded windows are the knowledge.

## Start here

1. `docs/style-guide.md` — if you are drawing anything that must sit next to these figures.
2. `skills/figure-design/SKILL.md` — Step 0 (choose the skeleton) is the part that decides whether the figure
   says anything.
3. `skills/pdf-figure-edit/SKILL.md` — when the source PDF exists and you only need to change text or spacing.

## Verified

`works/fig1-motivation-shoes/generate_fig1.py` regenerates the approved figure (241x252 bp, Comic Sans MS,
no text overflow). `skills/pdf-figure-edit/rebuild/gen_bcopd.py` regenerates the original system figure as
TikZ source; the rendered result differs from the reference by 0.5% mean absolute pixel error.
