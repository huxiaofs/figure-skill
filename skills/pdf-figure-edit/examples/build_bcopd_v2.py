"""Edit #2 on bcopd_cartoon_edited.pdf  ->  bcopd_cartoon_edited_v2.pdf

  1. General Path: delete the 'Grounded' pill; extend the arrow so it starts at 'Distinct'.
  2. Caption: '(b) Behavior-Contrastive Dual-Path Reward' -> '(b) Behavior-Contrastive Reward Calibration'.
  3. Path names: 'General Path' -> 'Teacher Set Value'; 'Behavior Path (ours)' -> 'Behavior-Contrastive Calibration'
     (both headers set at 6.4pt so the longer Behavior header stays inside its dashed box).
  4. matching rule box: drop '<=90 d apart', new 3-line text, box regrown (top up 1.6pt, bottom down 2.4pt).

Template for: delete old text blocks + embed missing glyphs from the system font + append new text
+ edit a few path coordinates. Op indices are specific to bcopd_cartoon_edited.pdf (guarded by asserts).

Usage: python3 build_bcopd_v2.py in.pdf out.pdf
"""
import sys
import os
import pikepdf
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts'))
from typeset import *                       # noqa: E402,F401
from pdfstream import open_pdf   # noqa: E402
from addfont import embed_ttf_subset, verify_same_outlines   # noqa: E402

SRC, OUT = sys.argv[1], sys.argv[2]
SYS = "/System/Library/Fonts/Supplemental/"
RED = (0.753, 0.0, 0.0)

pdf, pg, H = open_pdf(SRC)
ops = list(pikepdf.parse_content_stream(pg))

# ---- guards -------------------------------------------------------------
def is_op(i, name): return str(ops[i][1]) == name
for i, n in [(2109, 'BT'), (2116, 'ET'), (2743, 'BT'), (2761, 'ET'), (2501, 'BT'), (2505, 'ET'),
             (168, 'BT'), (172, 'ET'), (3538, 'BT'), (3551, 'ET'), (2629, 'm'), (2630, 'l'),
             (3501, 'm'), (3511, 'm'), (3512, 'f'), (2461, 'rg'), (2462, 'q'), (2475, 'f'), (2476, 'Q'),
             (165, 'cm')]:
    assert is_op(i, n), (i, n, str(ops[i][1]))

# ---- 0. fonts: outlines of system Comic Sans must equal the embedded subsets ----------------
assert verify_same_outlines(pdf, pg, '/F1', SYS + "Comic Sans MS.ttf") == []
assert verify_same_outlines(pdf, pg, '/F6', SYS + "Comic Sans MS Bold.ttf") == []
BOLD_NEW = "Teacher Set Value Behavior-Contrastive Calibration"
embed_ttf_subset(pdf, pg, SYS + "Comic Sans MS Bold.ttf", BOLD_NEW, '/F20', 'ComicSansMS-Bold-X')
ts = Typeset(pdf)
T, cat = ts.T, ts.cat

def words(ws, size, res='/F1', color=None, space=0.299):
    parts = []
    for k, w in enumerate(ws.split(' ')):
        if k: parts.append(space * size)
        parts.append(T(w, size, res, color))
    return cat(*parts)

delete = set()

# ---- 1. delete 'Grounded' pill + text, re-anchor the arrow ----------------------------------
delete.update(range(2461, 2477))            # rg, q, rg, path, f, Q  (balanced)
delete.update(range(2501, 2506))            # BT..ET of 'Grounded'
DISTINCT_RIGHT_LOCAL = 292.08 - 0.152       # abs -> local (page cm offset)
x, y = ops[2629][0]
ops[2629] = ([DISTINCT_RIGHT_LOCAL + 0.2, float(y)], ops[2629][1])   # keep original 0.2pt pill gap

# ---- 2. caption (b) -------------------------------------------------------------------------
CS = 7.5716
cap = words("(b) Behavior-Contrastive Reward Calibration", CS)
delete.update(range(168, 173))
CAP_C, CAP_B = 182.27 + 151.67 / 2, 175.45   # centre of the old caption; keeps the '(b) ' label

# ---- 3. headers -----------------------------------------------------------------------------
HS = 6.4
AFTER_COLON = 0.398                          # TeX extra space after ':' (measured: kern -398)
def head(bold, rest_words, size, color):
    b = T(bold, size, '/F20', color)
    # rest = ': ' + words; colon then 0.398em, then normal spaces
    parts = [b, T(':', size, '/F1', color), AFTER_COLON * size]
    for k, w in enumerate(rest_words):
        if k: parts.append(0.299 * size)
        parts.append(T(w, size, '/F1', color))
    return cat(*parts), b.w

gen, _ = head("Teacher Set Value", "is the whole set S good?".split(), HS, ORANGE)
beh_words = "is z grounded in its own evidence?".split()
beh, beh_bw = head("Behavior-Contrastive Calibration", beh_words, HS, RED)
GEN_X, GEN_B = 122.67, 15.74
BEH_X, BEH_B = 128.34, 57.13
delete.update(range(2109, 2117))
delete.update(range(2743, 2762))             # incl. old underline + 'evidence?' run
# underline under 'its own'
def span(words_, upto, size):                # x offset of start of word index `upto`
    x = beh_bw + T(':', size).w + AFTER_COLON * size
    for k, w in enumerate(words_[:upto]):
        x += T(w, size).w + 0.299 * size
    return x
i_its = beh_words.index('its')
u0 = BEH_X + span(beh_words, i_its, HS)
u1 = u0 + T('its', HS).w + 0.299 * HS + T('own', HS).w
print("Behavior header: end x = %.2f (box border 339.75); underline %.2f..%.2f" % (BEH_X + beh.w, u0, u1))
assert BEH_X + beh.w <= 335.5

# ---- 4. matching rule box ------------------------------------------------------------------
RS = 5.5791
TOP_NEW, BOT_NEW = 107.6, 136.5              # top-origin
dtop = 109.20 - TOP_NEW                      # local y is up -> moving up = +
dbot = -(BOT_NEW - 134.09)
for i in range(3501, 3512):
    o, op = ops[i]
    if str(op) in ('m', 'l', 'c'):
        v = [float(t) for t in o]
        for k in range(1, len(v), 2):
            v[k] += dtop if v[k] > -121 else dbot
        ops[i] = (v, op)
delete.update(range(3538, 3552))
RX = 125.23
title = cat(T('matching', RS, '/F6'), 0.433 * RS, T('rule', RS, '/F6'))
rule_lines = ["matched count, type,", "source, and temporal", "position; unrelated to z"]
BASES = [114.57, 120.82, 127.07, 133.32]
rule_boxes = [title] + [words(s, RS) for s in rule_lines]
for b in rule_boxes:
    assert RX + b.w <= 200.65 - 2.5, b.w

# ---- assemble ------------------------------------------------------------------------------
new_ops = [ins for i, ins in enumerate(ops) if i not in delete]
content = pikepdf.unparse_content_stream(new_ops)
extra = [ts.emit(gen, GEN_X, GEN_B, ORANGE),
         ts.emit(beh, BEH_X, BEH_B, RED),
         ts.hline(u0, u1, BEH_B + 1.35, 0.329, RED),
         ts.emit(cap, CAP_C - cap.w / 2, CAP_B, BLACK)]
for b, yb in zip(rule_boxes, BASES):
    extra.append(ts.emit(b, RX, yb, BLACK))
content += b"\n" + "\n".join(extra).encode() + b"\n"
pg.Contents = pdf.make_stream(content)
pdf.save(OUT)
print("saved", OUT)
