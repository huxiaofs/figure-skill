---
name: figure-design
description: Design a paper figure FROM SCRATCH from the argument it has to make - decide what the figure claims, split it into panels, choose an example that survives reviewer pushback, lay it out for a given column width, and build it as a cartoon/hand-drawn vector figure (matplotlib). Use when the user says "draw me a figure for X", gives a paragraph/paper and asks for a motivation or overview figure, wants a new figure in the style of an existing one, or asks whether a figure's example/claim is strong enough. For editing an existing figure PDF use pdf-figure-edit instead.
---

# Designing a paper figure from the argument

## Font policy (read before drawing)

**The ideal font is Comic Sans MS.** Every approved figure used it; it is the target look. Run

```bash
python3 scripts/fontcheck.py      # exit 0 = ideal font in use, 2 = fallback
# force the fallback to check a machine without Comic Sans:
FIGKIT_FONT="Comic Neue,DejaVu Sans" python3 ../../verify/smoke_new_figure.py
```

Resolution is automatic and printed by `figkit.font_notice()`:

```
Comic Sans MS (macOS system font) -> Comic Neue (if installed) -> Comic Neue from assets/fonts -> DejaVu Sans
```

- Comic Sans MS **cannot be redistributed**, so the repository ships Comic Neue (SIL OFL 1.1) instead.
- If the report says FALLBACK, the layout is correct but glyph widths differ: **state the font actually used in
  the delivery note**, and run on a machine with Comic Sans MS when a figure must match an approved one exactly.
- For a restrained figure inside a LaTeX paper, use the paper's body face via `SERIF_STACK`
  (Times New Roman -> Libertine -> DejaVu Serif), not Comic Sans.

## Does the skill work?

```bash
python3 ../../verify/smoke_new_figure.py
```

builds two NEW figures (cartoon single-column, restrained full-width) with the public API only, runs the
documented checks, and prints the font used. If that passes, the toolkit is usable; `verify/check_repo.py`
additionally re-measures every historical claim.

> **STEP 0 - choose the skeleton from the claim. Do not default to "before/after rows".**
> The shoes/watch figure used paired rows because its claim was an intervention ("remove X, Y persists").
> Reusing that skeleton for every figure is the failure mode the user already called out. Ask first:
>
> | The claim says ... | Skeleton | Where the evidence goes |
> |---|---|---|
> | removing/changing X does not change Y | paired rows (same system, one thing changed) | strip or ghost bar under the rows |
> | the output feeds back into the input (self-training, RL, drift) | **loop** of nodes on a ring | inside the ring (per-round bars) |
> | one stage loses information the next needs | **pipeline with a narrowing/leak** | on the arrow that loses it |
> | method A beats B because of component C | **side-by-side with a highlighted difference** | one shared mini-chart |
> | quality varies along an axis (length, noise, size) | **one axis, 3-4 points on it** | the axis itself |
> | a taxonomy / design space | **grid or tree** | cell contents |
>
> Write the skeleton choice and one sentence of why before drawing. If two skeletons both fit, sketch both as
> 3-line text outlines and pick the one where the claim is visible without reading the labels.
> Test it: cover all text; can you still see the claim from shapes and arrows alone? If not, the skeleton is wrong.

Drawing is the last 20%. The work that decides whether the figure lands:

1. **State the claim as a sentence a reviewer can attack.**
   Bad: "show that LLM interest mining has problems."
   Good: "the target interest survives after its direct evidence is removed, and support barely moves."
   Every panel must advance that one sentence; anything else is decoration.
2. **Separate the claim from the mechanism.** Here the claim is *the failure exists*; the mechanism is *wide domain knowledge (prior) + insensitivity to the user's own evidence*. Two things to show, one example to carry both.
3. **Pick the example by how hard it is to dismiss.** The running-shoe -> sports-watch case is deliberately the *weakest-looking* one (a runner -> watch is plausible, so the model isn't "wrong"). That is the point: it forces the claim to be "plausible but not evidence-grounded" rather than "the model failed". If you swap in a cleaner example, you lose the "this is a real, modest failure" credibility and gain an invented-looking anecdote. Prefer real held-out cases over constructed ones; if you must construct, say so.
4. **Wording boundaries are part of the design.** "Direct smartwatch evidence removed" (true) vs "all evidence removed" (false - the shoes still cue running). Put the qualifier in the figure, not only in the caption.
5. **Panels = comparisons, not sections.** Before/after rows are the cheapest way to show persistence: identical model, identical user, one thing deleted. A separate diagnosis strip then names the two problems. Keep one highlighter colour for the thing that persists across both sides; never use "=" or full-set equality to imply nothing changed.

## Layout for a single column

- Budget: one column ~3.3-3.4 in (241 bp) wide. Height is negotiable, but a motivation figure above 3.6 in starts pushing the text down.
- Do not scale a wide figure down: re-stack it (two rows become stacked rows, a side panel becomes a bottom strip). Scaling a 504 bp figure into 241 bp halves the type size to ~3pt.
- Font sizes that survived 1:1 reading at 241 bp: row titles 7.4, labels/chips 6.6-6.8, smallest annotation 6.0-6.2. Nothing below 6 pt.
- Check legibility by rendering at the real printed width (`dpi = 241/72 * 220`), not by looking at a zoomed view.

## Cartoon ("hand-drawn sketch") style recipe

From the working figure (`examples/fig1_motivation_1col.py`). **That script generates the USER-APPROVED FINAL state** (== `figures/fig1_motivation_1col_unified_v2.pdf`), not the first web draft. Always start new figures from this state; the web draft's Poppins font, wobbly rings and red row title were all rejected in review:
- matplotlib, data units = bp, y-up; `FancyBboxPatch(round)` for every container, thin strokes 0.7-1.0.
- Icon cards: a rounded square + a small vector icon + a magnifier badge in the corner. Icons are drawn from primitives (polygon shoe, rounded-rect watch/band, hexagon+star, bulb, scissors, graduation cap). **No emoji, no icon fonts** - they break on other machines and look wrong at small sizes.
- Highlight the persistent item with a ring around the target chip. The first web draft used a hand-wobbled ring; the user called it a crooked line. Final rule: ONE smooth rounded rectangle (`ring()`), ~1.1-1.6 pt outside the chip, round caps. Hand-drawn feel comes from icon style and the dashed bypass, not from jittered outlines. Keep jitter only for the red cross-outs.
- Cross-out: `red_x()` draws two slightly-jittered strokes, not a glyph.
- Show a bypass as a dashed path that leaves the source, runs along a horizontal lane, and rises into the target.
  **Pass `lane_y` explicitly** and keep that lane clear of every node: `check()` validates text, not strokes
  crossing boxes, so a bypass drawn at the wrong height will silently run straight through your nodes.
- Colour roles (final): brown #A9560F = row titles incl. the 'removed' row; orange #D2761B = explanatory sub-line; crimson #C0262D = the failing target, 'direct' evidence labels, the prior path. Do not make a row title red just because it describes a failure.
- Line rhythm shared with Figure 2: dotted outer frame, row boxes dashed (3.4, 2.4) at ~0.75pt, inner boxes same dash at ~0.6-0.8pt.
- Spacing rule: neighbouring frames get 1.5-2.2 pt of visible air (measure ink gaps with `pdf-figure-edit/scripts/verify_gaps.py`-style column scans; 0.7pt reads as touching). Text must have >=1pt padding to its box edge, descenders included.
- Palette that reads as friendly rather than corporate: ink #222, note grey #6F6F6F, crimson #C0262D for the failing/attention colour, brown/orange for titles, pastel fills (#FFF0C4 yellow, #FADCCB peach, #DCE7F5 blue, #F6CFD8 pink, #DCEED6 green, #E8DDF3 lilac).
- Show magnitude schematically when you have no numbers: two near-equal bars + a hatched sliver + a dashed "if grounded" ghost bar. **Never invent numbers.** If a real measured value exists, put it in; otherwise state in the caption "bars are schematic".

## Process that produced a good result

1. Ask for (or extract) the claim, the real case, and the numbers you may use. Mark anything schematic.
2. Sketch the information architecture in words first: rows, what is in each, what the reader compares.
3. Build one row, render at real size, then duplicate the row and mutate it (`draw_row(Ttop, kind)`) so both sides stay geometrically identical.
4. Iterate on the render: overflow, crowding, label collisions. Then check at actual column width.
5. Re-read the figure as a hostile reviewer: "can I say the model was actually right here?" If yes, fix the wording or the example, not the styling.
6. Report honestly what is schematic, what is real, and what the figure does NOT prove.

## Pitfalls seen

- Font substitution: the web sandbox had only Poppins; on this Mac Comic Sans MS exists and is the paper's style. A wider font can overflow boxes - re-check widths after switching (`get_window_extent` is already used for inline runs).
- Model icon: the hexagon with a graduation cap reads as "student". When the label is "LLM", drop the cap.
- Don't put a side panel on a single-column figure; it costs width. Bottom strip costs height instead.

## Verified final state (Oct 2026)

`examples/fig1_motivation_1col.py` run on this Mac (Comic Sans MS) -> 241x252 pt, no text overflow, measured gaps: band<->rows 1.56 pt, issue boxes 1.56/1.32 pt to panel edges, ring<->panel edge 1.7-2.0 pt. Regenerated copy: `figures/fig1_motivation_1col_regen.pdf`.

## Toolkit: scripts/figkit.py (content-independent)

Start every NEW figure from the kit, not from fig1_motivation_1col.py (that file is a worked example tied to shoes/watches).

    import sys; sys.path.insert(0, "~/.claude/skills/figure-design/scripts")
    from figkit import *
    f = Fig(241, H)                    # single column; Comic Sans MS; 1 unit = 1 bp
    f.dotted_frame(...); f.box(...); f.ring(...); f.chip(...); f.card("doc", x, y, badge="mag")
    f.text(...) / f.fit_text(...) / f.rich(...) ; f.arrow(...) ; f.bypass(...) ; f.bars(...)
    f.check(keepout={...}, allow=("LLM",))   # BEFORE save: raises on text-text overlap or text in a keep-out zone
    f.save("name")                     # -> name.pdf + name.png (600 dpi)
    ink_gaps(pdf, x0, x1, y0, y1)      # measure visible gaps between strokes, top-origin pt

Built-in guard-rails (each one exists because a real mistake was made):
- `text()` asserts size >= 6.0 pt; `fit_text()` shrinks to a box but raises instead of going unreadable.
- `check()` found two real errors in the first transfer draft: a label sitting on top of the LLM box, and two labels over adjacent cards.
- `ring()` is one smooth rounded rect (no jitter); `bars()` takes heights only (no numbers).
- Icons available: doc, db, person, mag, check, cross, bulb, model (add new ones in `Fig.icon`, drawn from primitives only).

### Transfer test (proves the workflow is not fig1-specific)
`examples/transfer_test_rag.py`: topic unrelated to shoes ("RAG model keeps answering from memory after the document is updated"), 241x232 bp, built in four renders with the kit. What it demonstrates: claim sentence first, stacked before/after rows, bypass path, schematic support bars, wording boundary ("document updated", not "all context changed").

### Honest limits (read before promising a figure)
- I can design a figure end to end and keep it clean (no overlaps, readable at column width, consistent style), but visual taste is not verified: the user decides whether it is good. Expect 2-3 rounds.
- The icon set is small. A figure that needs many distinct domain icons will need new primitives drawn first; say so up front rather than substituting emoji.
- `check()` catches text collisions only; it does not catch an arrow crossing a box or a bypass running through a chip. Look at the 220-dpi render for those.
- The first layout is usually wrong in the same ways: label placement, vertical budget, gaps of ~0.8 pt between frames. Budget a re-render for each.

### Two transfer tests, two different skeletons
- `examples/transfer_test_rag.py` - intervention claim -> paired rows (same skeleton family as fig1, only the content changed; it proved the kit, NOT design ability).
- `examples/transfer_test_loop.py` - feedback claim (self-training amplifies its own errors) -> clockwise loop of 4 nodes, red dashed arc for "errors re-enter", stacked bars INSIDE the ring, one callout stating the claim's boundary. Uses `Fig.node`, `Fig.curve_arrow`, `Fig.stack_bars`. Outputs in `figures/_design_tests/`.
Look at both before starting a new figure: if the new figure resembles an existing example, stop and re-do Step 0.
