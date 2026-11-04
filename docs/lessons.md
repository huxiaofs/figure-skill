# Lessons

Each entry is a mistake that cost a round trip, and the check that now catches it.

## PDF surgery

1. **Units.** TeX `pt` is 1/72.27 in; PDF user units are `bp` (1/72 in). A figure drawn in `pt` came out 2 bp
   narrow (502.98 vs 504.87) and everything read as "slightly off". Emit `bp` everywhere.
2. **Subset fonts lack glyphs.** A bold face may have no `b`, `C`, `V` or `-`. Check coverage first:
   `pdfstream.py in.pdf --fonts`. Reuse embedded glyphs when possible; otherwise verify the system font's
   outlines match (`addfont.verify_same_outlines`), then embed a subset (`addfont.embed_ttf_subset`).
3. **XeTeX maps ASCII punctuation to look-alikes.** `;` becomes U+037E. `Typeset.T` maps it automatically.
4. **Deleted shapes must keep `q`/`Q` balance.** Removing a pill is `rg q rg path f Q` — all of it or none.
5. **Connectors anchor to shapes.** Deleting a node means moving the arrow that started at its edge.
6. **Replacing a label must keep its prefix.** A caption swap dropped `(b) `; only the full-page render caught it.
   Now: compare the word multiset before/after (`verify_text_and_margins.words_equal`).
7. **Duplicate strings.** The same label can appear twice (two rows). Assert `runs == BT blocks` before building.
8. **Matplotlib PDFs have incomplete ToUnicode.** `pdfstream.py` text comes out garbled; read spans with
   PyMuPDF `page.get_text("dict")` instead.

## Design

9. **Same skeleton everywhere is not design.** Paired before/after rows fit "remove X, Y persists" — not a
   feedback loop, a pipeline leak, or a taxonomy. Choose the skeleton from the claim (SKILL.md Step 0).
10. **Encoding beats decoration.** The first OPD draft drew the mechanism faithfully but buried the headline.
    The revision led with the surprising result and made the mechanism a second, smaller panel.
11. **Glance test.** Cover the text: if the claim is not visible from shapes and arrows alone, the skeleton is wrong.
12. **Wording boundaries belong in the figure.** "Direct evidence removed" is true; "all evidence removed" is not.
13. **Schematic numbers must say so.** Bars drawn without data get "bars are schematic"; never invent values.
14. **Don't put a side panel in a single-column figure.** It costs width; use a bottom strip.

## Spacing and rendering

15. **0.7 pt is touching.** Aim for 1.5-2.2 pt visible air between strokes (`figkit.ink_gaps`).
16. **Measure in a text-free column.** A window over text gives gaps between letters, not between frames.
17. **Dashed strokes need a wide window** (several pt) so a dash gap does not fake a clearance.
18. **Check at real print size**, not zoomed (`dpi = width/72 * 220`).
19. **Text can overlap invisibly in code.** `figkit.Fig.check()` catches text-text overlap and text inside
    keep-out lanes (arrows, model icons) before saving. It cannot catch an arrow crossing a box — that needs eyes.
20. **Image viewers can fail.** When a rendered image cannot be displayed, fall back to numeric checks
    (ink runs, bbox margins, pixel diff) and say explicitly that nothing was visually confirmed.

## Environment (macOS, this machine)

21. No Homebrew, no poppler, no ImageMagick. Use PyMuPDF for rendering, `pikepdf` for streams.
22. `pip` needs `--default-timeout=120 --retries 5` (PyPI reads time out).
23. `python3 -I` hides user-site packages — do not use it with these scripts.
24. zsh: `echo ===` with no quotes errors ("= not found"). Quote it.
25. Long multi-line Bash output can hang the tool channel: write scripts to files, redirect to a file, read it.

## Repository maintenance (learned while packaging this repo)

26. **A span bbox carries the font's leading.** A 6 pt run measures ~8.8 pt tall, so a text-in-box check fails
    on tight decorative bands even when the ink fits. Check ink gaps for those; reserve bbox margins for real
    containers.
27. **Scripts that read `sys.argv` at import time cannot be imported.** Test such tools by executing them on a
    real file (that also proves they work on the right kind of input), and keep import checks for libraries.
28. **Skills are installed as symlinks.** Resolve bundled assets with `os.path.realpath(__file__)`, never
    `abspath`, or `assets/fonts` is looked up inside `~/.claude/skills/`.
29. **Comic Sans MS is not redistributable; Comic Neue is (OFL).** Ship the open face, detect the system one,
    and make the fallback explicit rather than silent. matplotlib needs `fontManager.addfont()`; XeLaTeX needs
    `[Path=...]` file names or a system install.
30. **`%` in a TeX preamble inside a `%`-formatted Python string must be `%%`** — TeX comments and Python
    placeholders collide. Keep format placeholders (`%s`) unescaped.
31. **Verify claims, not memory.** The rebuild claim (0.5% mean pixel error) and the spacing numbers were
    re-measured by `verify/check_repo.py`; one of those checks caught a stale committed `.tex` that still
    pointed at an absolute path.

32. **A bypass needs an explicit lane.** `figkit.bypass()` originally connected start and end directly, so it ran
    straight through the node between them — and no automated check catches a stroke crossing a box. It now takes
    `lane_y`; choose a corridor in a gap between rows.
33. **The smoke test found more than the verifier did.** Building a *new* figure with only the documented API
    surfaced both the bypass problem and two miswritten container coordinates (y-up vs top-origin). Reproducing
    old figures cannot find interface mistakes; building a new one can.
34. **State the font in every delivery note.** `fontcheck.py` / `figkit.font_notice()` report whether Comic Sans MS
    (ideal) or the Comic Neue fallback was used.
