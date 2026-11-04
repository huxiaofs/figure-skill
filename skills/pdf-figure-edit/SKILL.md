---
name: pdf-figure-edit
description: Surgically edit text/formulas/boxes inside a VECTOR PDF figure (XeTeX/TikZ/matplotlib exports with embedded subset fonts) without rebuilding the figure, and create new figures in the same visual style. Use when the user asks to change a formula, label, or box in an existing paper figure PDF (e.g. bcopd_cartoon.pdf), resize a box to fit new text, recolor text, or draw a new figure matching an existing one. Not for forms, merging, or OCR - use the pdf skill for those.
---

# PDF figure surgery (content-stream editing)

Core idea: a vector figure PDF is a list of drawing ops. **Delete the ops of the old text, append new ops that reuse the glyphs already embedded in the file, and move/resize only the shapes you must.** Everything else stays byte-identical (verify with a pixel diff). Never rasterize, never overlay white boxes, never retype the figure.

Ideal font for rebuilt figures is Comic Sans MS (`python3 ../figure-design/scripts/fontcheck.py`); Comic Neue is the bundled fallback. Tools (all in `scripts/`, run from this skill dir). PyMuPDF replaces poppler on this Mac (no brew/poppler installed); `pikepdf`, `fonttools`, `numpy`, `scipy`, `Pillow`, `pdfplumber` are installed. XeLaTeX exists at /Library/TeX/texbin.

| Script | Purpose |
|---|---|
| `pdfstream.py in.pdf --fonts` | font resources, glyph coverage of each subset (which chars you may use) |
| `pdfstream.py in.pdf x0 y0 x1 y1` | dump text runs in a region: op index, font, size, x, baseline, colour, text. Coordinates = **top-origin pt** |
| `tools.py render in.pdf out.png [dpi] [x0 y0 x1 y1]` | render / crop for visual inspection (Read the PNG) |
| `tools.py shapes in.pdf minw minh` | bboxes of big paths (boxes, rounded rects) with op index ranges |
| `tools.py ops in.pdf a b` | raw content-stream ops, to see how a block/box is encoded |
| `tools.py diff a.pdf b.pdf` | clusters of changed pixels -> proves nothing else moved |
| `addfont.py` | `embed_ttf_subset()` adds glyphs from a system TTF as a new font resource (use when the embedded subset lacks letters, e.g. bold C/V/b/-); `verify_same_outlines()` proves the system font equals the embedded one first |
| `typeset.py` | `Typeset` mini math typesetter (library); `hline()` for underlines |
| `examples/build_bcopd_example.py` | edit #1: formulas, box regrow (template) |
| `examples/build_fig1_unify.py` | edit #4: Matplotlib/Poppins figure -> bcopd style (all text re-set in Comic Sans, jittery outlines replaced by clean rounded rects, dash styles unified) |
| `examples/build_bcopd_v3.py` | edit #3: move + widen existing rounded pills, re-anchor arrows (no text re-typeset) |
| `examples/build_bcopd_v2.py` | edit #2: delete a pill + re-anchor arrow, rename titles with new bold glyphs, rewrite a note box, fix caption |

## Workflow

1. **Inventory.** `tools.py render` the full page and Read it. `pdfstream.py --fonts`. Confirm it is vector with embedded fonts (creator "XeTeX"/"xdvipdfmx" is typical here). Text = `BT /F1 7.57 Tf x y Td [<hex CIDs> kern <hex>] TJ ET`; Type0/Identity-H fonts use 2-byte CIDs, Type1 CM fonts use 1-byte codes.
2. **Locate targets.** Crop-render the region at 500-600 dpi, then `pdfstream.py in.pdf x0 y0 x1 y1` to get each glyph run (font, size, x, baseline, colour). Note each run's `BT..ET` block indices: the figure generator wraps each text node in its own block, so deleting `range(begin, end+1)` removes one node cleanly. Sub/superscripts are separate runs at smaller size with a y-offset - **read the offsets off the original** (e.g. script size 4.11pt vs main 5.88pt; sub dy ~ +1.0, sup dy ~ -2.5, both ~ +2.24/-3.30), don't guess.
3. **Check glyph availability FIRST.** Subset fonts only contain used chars (here Comic Sans: `&()+,-.0129:?ABCDEFGHIKLMNOPRSTUVa-z;βεθλμσφ“”`; CMR6: `( ) + = [ ]`; CMSY6 minus/cdot; CMMI6 `, / >`). `Typeset.T()` raises with the available set if a char is missing. Missing glyphs (Sigma, hat accent, `|`, italic j, ...) are **drawn as vector paths** (`sigma/vbar/hat/j_script` in typeset.py) sized to the neighbouring glyphs. If a needed letter is missing from the subset but the same family is installed (Comic Sans MS is, in /System/Library/Fonts/Supplemental), first run `verify_same_outlines` (glyph outlines + widths identical => safe), then `embed_ttf_subset` into a new resource like /F20. Otherwise reuse embedded glyphs only.
4. **Validate the typesetter against the original before trusting it.** Rebuild an *existing* formula with `Typeset` and compare each glyph x to the original (`glyph_positions` vs `parse_blocks`); tune the TeX spaces (THIN/MED/THICK/SS) until max |dx| < ~0.06pt. Doing this is how MED was fixed to 1.700.
5. **Plan the layout in numbers before writing.** If new text is wider/taller: check the width against the container (the script asserts), prefer **stacking into rows** over shrinking font; compute baselines from glyph extents so rows don't collide (sub of row N vs sup of row N+1); centre blocks on the container centre; align `=` signs across rows by offsetting row origins.
6. **Edit the stream (template: build_bcopd_example.py).**
   - Assert the op indices/types you rely on (`ops[i][1] == 'BT'`, ...) so the script fails loudly on a different file.
   - Modify in place only for moves (e.g. first `Td` of a kept run) or partial TJ edits.
   - `delete` set of op indices -> rebuild op list -> `pikepdf.unparse_content_stream` -> append new text ops at the END (draws on top; each wrapped in `q rgb rg BT ... ET Q`, so no graphics-state leaks) -> `pg.Contents = pdf.make_stream(content)`.
   - Resizing a box: its rounded-rect path is `m/l/c` ops in local coords (y up). Shift only the bottom edge's y values by DELTA; leave top vertices alone so arrows attached to the box keep pointing at it. Prefer growing in the direction that doesn't move connected arrows/neighbours; check neighbours in `tools.py shapes` (gap to the next box).
   - Colours: reuse the figure's palette (orange 0.726 0.349 0.043, green 0.306 0.498 0.173, black); read them from the original runs' `fill`.
7. **Verify visually, always.** Render 500-600 dpi crops of every edited region, Read them, look for: clipped/overlapping glyphs, wrong sub/sup height, hat misaligned, text outside box. Iterate on 0.5pt tweaks (baselines B1/B2 were nudged this way). Then `tools.py diff orig new`: changed regions must be only the ones you meant to touch. Finally `tools.py check new.pdf` (opens in pikepdf + renders; `qpdf --check` if qpdf exists).
8. **Deliver** as `<name>_edited.pdf` next to the original; never overwrite the source. Report what changed, any glyph that is a vector imitation (not a real font glyph), and what you could not do.

## Pitfalls learned

- Coordinates: pdfplumber/this toolkit = top-origin; PDF ops = y-up, and the page has nested `cm` transforms (`1 0 0 1 72 186.44 cm`, `-71.848 71.848 cm`). Always go through `parse_blocks().abs` (applies CTM) and `H - y` when emitting. Page height H comes from MediaBox (258.44 here).
- `TJ` kerning numbers are in 1/1000 em and *subtract* from x. Word spaces in these figures are kerns, not space glyphs (word space measured 1.76pt).
- Don't assume `\frac`-style big operators exist: the subset has no Sigma, only the 5-glyph vector imitation; keep it at script-compatible size.
- Unicode sub/superscript characters are unavailable and wrong; build scripts with `scripts()` offsets.
- Deleting by region instead of by BT/ET block can leave orphan `Tf`/`Td` ops; delete whole blocks, or the exact op range (e.g. `range(5372, 5381)` kept the bold "Reward" title in the same block).
- Metadata of the example (sizes, offsets, op indices 5173/5368/6221...) belong to bcopd_cartoon.pdf only. Re-derive for any other file.
- Environment (this Mac): pip needs `--default-timeout=120 --retries 5` (PyPI reads time out); there is no brew. Python is 3.9 (no `X | Y` type syntax).

## Creating a NEW figure in the same style

Observed style of bcopd_cartoon (XeTeX/TikZ, 504.87 x 258.44pt): Comic Sans MS (bold for titles) with Computer Modern math; dashed rounded panel frames in blue `0.227 0.357 0.627` with dotted pattern `[0 2.29] 1.146 w`; pastel filled rounded boxes (yellow reward, blue advantage, green loss, orange/pink tags); FontAwesome icons; black arrows with filled heads. Editable sources besides the PDF: `figures/bcopd_cartoon.svg` is an *older, different-style* draft (Arial) - not the source of the PDF.
Options for new figures, in order of preference: (a) copy and modify an existing figure's ops (duplicate a box block, change its text via this workflow); (b) regenerate in XeLaTeX/TikZ with Comic Sans if the font is installed on the user's machine (Comic Sans MS and Comic Sans MS Bold ARE installed on this Mac under /System/Library/Fonts/Supplemental or /Library/Fonts; the web sandbox lacked them, which is why the original edit had to reuse embedded subset glyphs. For brand-new figures use xelatex + fontspec `\setmainfont{Comic Sans MS}` and you get the full glyph set. For edits to the existing PDF keep reusing the embedded subset so the look is identical), CM math via `\usepackage{unicode-math}`/default; (c) draw with reportlab/PyMuPDF using extracted colours and sizes. Whichever: extract palette/line widths/font sizes from the original with `tools.py shapes` and `pdfstream.py`, and run the same render-inspect loop.

## Learned in edit #2 (chained edits on an already-edited file)

- Chain edits on `*_edited.pdf` -> `*_edited_v2.pdf`; indices shift after each edit, so re-run `pdfstream.py`/`tools.py ops` on the NEW file. `appended_groups(ops)` lists the text groups appended by earlier edits.
- XeTeX ToUnicode maps ASCII `;` to U+037E (Greek question mark); `Typeset.T` now maps it automatically.
- Deleting a shape (e.g. a pill): the removed op range must be `q`/`Q` balanced - check nesting depth (the pill was `rg q rg path f Q` = 2461..2476 and was balanced only as a whole). Then fix connectors that started at its edge (arrow `m` x moved to the previous pill's right edge + original gap).
- Replacing a title with a longer one: measure with the real font metrics first (fontTools hmtx), shrink size (7->6.4pt) rather than overflow, assert the right end < box border - 4pt. Underlines under words are separate `m/l/S` paths; delete and redraw with `hline`.
- Grow a filled box by shifting y of its path points on both sides (top up / bottom down), then check ink-gaps to neighbours with a 600dpi pixel scan.
- When replacing a caption/label, keep its prefix such as "(b) " - read the old run's text fully before replacing (I dropped it once; caught in the full-page render). ALWAYS view the full page after local crops.
- Text-search check after editing: `fitz page.search_for()` for removed strings (must be 0) and added strings (must be 1).

## Learned in edit #3 (re-layout without touching text)

- Moving/widening an existing rounded-rect pill: rewrite x of its `m/l/c` points (points left of the pill's centre follow the new left edge, the others the new right edge); re-centre its label by adding the centre shift to the label's `cm` translation. `cm` operands are `a b c d e f` - the translation is operands [4],[5], NOT [0]. Glyph data stays untouched.
- Local path x = absolute x - OFF (here 0.152, from the page's nested `cm`s); compute OFF once by comparing `tools.py shapes` (absolute) with the raw `ops` numbers.
- Connector arrows are `m/l/S` line + a separate arrowhead `cm`-translated group: move the line end AND the head's `cm` together; the exit arrow's start `m` follows the last pill's right edge (+0.2pt).
- Spacing used for the 3-pill row: widen +6pt each, gap 5pt (orig 3.2), first pill left edge 195. Aim for visually equal "arrow gaps" on both sides of the pill group.

## From-scratch rebuild of bcopd_cartoon.pdf (VERIFIED path) -> rebuild/

`rebuild/gen_bcopd.py out.tex` writes a TikZ/XeLaTeX source that reproduces the original figure; `xelatex out.tex` -> PDF.
Result vs original (`rebuild/compare.py ref.pdf new.pdf 200`): mean abs diff 0.5%, 1.1% of pixels differ visibly, same page size (504.86 x 258.44); every remaining difference is sub-pixel glyph/edge offset, all text/boxes/icons/arrows present.
Deliverable saved as `bcopd_cartoon_rebuilt.pdf/.tex` next to the original. Use it for NEW figures: copy gen_bcopd.py, keep the primitives (rrect, frame_dashed, frame_dotted, text, fa, arrow, strip, matrix, path_from), replace the content section.

Method that made it work (reuse for any "reproduce / draw in the same style" job):
1. Extract everything as numbers first: `pdfstream.py` for text runs (font, size, x, baseline, colour), `rebuild/paints.py in.pdf out.json` for every painted path (bbox, fill/stroke, line width, dash, cap/join, raw segments; handles k/K CMYK). Render panels at 420 dpi and Read them.
2. Draw in TikZ with `x=1bp,y=-1bp` so measured top-origin numbers are used verbatim. ALL lengths must be bp (PDF units), not pt: `E()` rewrites `pt`->`bp`, and font sizes use `\fontsize{..bp}`. (First attempt used pt: page came out 502.98 wide instead of 504.87.)
3. Fonts: `\setmainfont{Comic Sans MS}` + `mathspec` `\setmathsfont(Digits,Latin,Greek){Comic Sans MS}` gives Comic letters/digits and upright Greek in math like the original; operators/brackets stay Computer Modern, as in the original. Use `\phi` not `\varphi`, `\text{}` not `\mathrm{}` for subscripts like BC/SFT/valid.
4. FontAwesome: not installed anywhere. The original embeds a 6-glyph subset (cart F07A, search F002, check F00C, cross F00D, tag F02B, snowflake F2DC); `rebuild/fonts/FAsub.ttf` is that subset with a cmap added (extracted from the PDF, glyph ids 15,25,26,53,128,688). Load with `\newfontface\FA[Path=.../fonts/]{FAsub.ttf}`. Needs only the 6 icons; for others, tell the user and draw a TikZ substitute.
5. Organic icons (people, flame, grad cap, hexagons) are NOT redrawn: their bezier outlines are captured from the original into `icons.json` and replayed with `path_from()`. Fine when the user's own figure is the style source.
6. Iterate with `compare.py` (per-region error + `/tmp/rebuild/overlay.png`: red = only in reference, blue = only in new). Fixes found this way: split one TeX run into several nodes at the original x positions (the original is glyph-by-glyph placed), thin-space the `\leq 90 d`, stroke on arrowheads (miter 1.494 on the grey arrow), thin dots via fixed-width makeboxes.
7. Bugs hit: zsh treats `=====` echo args as a command (don't echo them); Missing-character warnings for U+0020 in FAsub are harmless (spaces only occur inside the FA nodes).

## Learned in edit #4 (Matplotlib figure fig1_motivation_1col.pdf -> bcopd style)

- Matplotlib PDFs: one Type0 subset per font style, ToUnicode incomplete -> pdfstream.py text is garbled; use PyMuPDF `page.get_text("dict")` spans (origin, size, colour, font) as the text inventory. Each span = one BT..ET block (33 = 33).
- Text swap recipe: delete every BT..ET block, embed Comic Sans regular + bold subsets built from exactly the characters used, re-place each line by anchor ('l' = left x, 'c' = centre x) + baseline from the original spans, drop the old Poppins font resources. Comic Sans MS has NO italic on macOS -> italic runs become upright (tell the user).
- Hand-jittered outlines (ops 2802-2855 etc., ~50 `l` points, round joins) were redrawn as one clean rounded rect (`rrect_stroke`) 1.6pt outside the pill.
- ALWAYS add a completeness assertion: number of new runs == number of deleted BT blocks, and after the build compare the word multiset of orig vs new (`verify_unified.py` pattern). I once dropped a duplicate label ('generic runner prior' appears twice) and only the word diff caught it.
- Environment gotchas seen: image Read sometimes returns empty -> fall back to numeric checks (text bbox margins vs containers, pixel-diff clusters, colour coverage along an edge). Long multi-line Bash output sometimes hangs the channel: write scripts to files, redirect output to a file, Read it. `python3 -I` hides the user-site packages (fitz, pikepdf) - do not use it for our own scripts.

## Learned in edit #5 (spacing fixes on the unified Matplotlib figure)

- Locate paths by bounding box, not op index: `path_ranges()` + `find(x0,y0,x1,y1)` + `inside(region)` in build_fig1_unify.py; `stretch(p, mid, d_top, d_bot)` moves the upper-half / lower-half points of a rounded rect separately (corner radius preserved), `shift(p, dy)` moves a whole icon. Icons inside a moved box must be moved by the box's centre shift (`inside()` finds them).
- Verify spacing NUMERICALLY when images can't be viewed: `scripts/verify_gaps.py orig new` (600 dpi vertical ink runs in a column window that excludes text -> gaps between frames/boxes in pt) and `scripts/verify_inner.py new` (text-vs-stroke padding, icon centring). Dashed strokes: use a column window several pt wide so dash gaps are covered.
- Target gaps used: visible gap 1.6-2.2pt between neighbouring strokes (stroke widths already excluded), text padding inside a band >= ~1pt.
- Heights are zero-sum in a fixed panel: to separate boxes, shrink the box that has spare padding (text stayed put, only edges moved) and nudge a neighbouring edge by 1-2pt if needed.
