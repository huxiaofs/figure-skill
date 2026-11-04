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
| `docs/style-guide.md` | Palette, type scale, dash rhythm, spacing rules |
| `docs/lessons.md` | Every pitfall that cost a round trip, and the check that now catches it |
| `docs/workflow.md` | Working agreement: how to deliver, what to verify, what never to overwrite |

## Start here

1. `docs/style-guide.md` — if you are drawing anything that must sit next to these figures.
2. `skills/figure-design/SKILL.md` — Step 0 (choose the skeleton) is the part that decides whether the figure
   says anything.
3. `skills/pdf-figure-edit/SKILL.md` — when the source PDF exists and you only need to change text or spacing.

## Verified

`works/fig1-motivation-shoes/generate_fig1.py` regenerates the approved figure (241x252 bp, Comic Sans MS,
no text overflow). `skills/pdf-figure-edit/rebuild/gen_bcopd.py` regenerates the original system figure as
TikZ source; the rendered result differs from the reference by 0.5% mean absolute pixel error.
