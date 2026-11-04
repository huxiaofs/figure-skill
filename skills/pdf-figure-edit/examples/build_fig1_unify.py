"""fig1_motivation_1col.pdf (Matplotlib, Poppins) -> *_unified.pdf in the bcopd style.

In-place edit (icons and every other path are NOT touched):
  1. all 33 text blocks (BT..ET) deleted, re-set in system Comic Sans MS (regular + bold, embedded as new
     subsets). Italic does not exist for Comic Sans MS on this Mac -> italic runs become upright.
  2. the three hand-jittered red polylines around the 'Sports Watch' pills (~50 points each) are replaced
     by a clean rounded-rect stroke (same colour, 1.0pt, round joins).
  3. line styles harmonised with bcopd: dotted outer frame 1.146pt [0 2.291]; dashed panel frames
     0.747pt [3.387 2.391]; inner dashed boxes 0.598pt [3.387 2.391]. Colours unchanged.

Op indices belong to this exact file (guarded by asserts).
Usage: python3 build_fig1_unify.py in.pdf out.pdf
"""
import sys
import os
import pikepdf
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts'))
from typeset import Typeset            # noqa: E402
from pdfstream import open_pdf, parse_blocks   # noqa: E402
from addfont import embed_ttf_subset   # noqa: E402

SRC, OUT = sys.argv[1], sys.argv[2]
SYS = "/System/Library/Fonts/Supplemental/"
H = 252.0
RED, ORG, GRAY, DARK = 0xc0262d, 0xd2761b, 0x6f6f6f, 0x222222
TITLE = 0xa9560f


def rgb(c):
    return ((c >> 16) / 255.0, ((c >> 8) & 255) / 255.0, (c & 255) / 255.0)


pdf, pg, _ = open_pdf(SRC)
ops = list(pikepdf.parse_content_stream(pg))
_, blocks, _ = parse_blocks(pdf)
assert len(blocks) == 33

# ---- guards ---------------------------------------------------------------------------------
def is_op(i, n):
    return str(ops[i][1]) == n
for i, n in [(20, 'w'), (21, 'd'), (42, 'w'), (43, 'd'), (62, 'w'), (63, 'd'), (103, 'w'), (104, 'd'),
             (123, 'w'), (124, 'd'), (2802, 'm'), (2855, 'S'), (2866, 'm'), (2921, 'S'),
             (2932, 'm'), (2979, 'S')]:
    assert is_op(i, n), (i, n, str(ops[i][1]))
bases = {k: str(v.BaseFont) for k, v in pg.Resources.Font.items()}
assert all('Poppins' in v for v in bases.values()), bases

# ---- text content: (runs, anchor, y_baseline); run = (text, style, size, colour) --------------
R, B = 'reg', 'bold'
LINES = [
    ([("Original history", B, 7.4, TITLE)], ('l', 12.0), 13.95),
    ([("the LLM predicts ", R, 6.9, ORG), ("Sports Watch", B, 6.9, RED)], ('l', 12.0), 21.93),
    ([("running shoes", R, 6.2, GRAY)], ('c', 28.7), 30.72),
    ([("direct", B, 6.2, RED)], ('c', 63.0), 30.72),
    ([("LLM", B, 8.2, DARK)], ('c', 125.5), 51.65),
    ([("Recovery Gear", R, 6.6, DARK)], ('c', 193.5), 49.03),
    ([("Sports Nutrition", R, 6.6, DARK)], ('c', 193.5), 64.10),
    ([("Sports Watch", B, 6.8, RED)], ('c', 193.5), 79.06),
    ([("generic runner prior", R, 6.3, RED)], ('c', 117.9), 71.60),
    ([("Direct smartwatch evidence removed", B, 7.4, TITLE)], ('l', 12.0), 111.75),
    ([("Sports Watch", B, 6.9, RED), (" still appears", R, 6.9, ORG)], ('l', 12.0), 119.83),
    ([("running shoes", R, 6.2, GRAY)], ('c', 28.7), 128.72),
    ([("direct", B, 6.2, RED)], ('c', 63.0), 128.72),
    ([("LLM", B, 8.2, DARK)], ('c', 125.5), 149.65),
    ([("Sports Backpack", R, 6.6, DARK)], ('c', 193.5), 132.03),
    ([("Sports Apparel", R, 6.6, DARK)], ('c', 193.5), 147.03),
    ([("Sports Nutrition", R, 6.6, DARK)], ('c', 193.5), 162.10),
    ([("Sports Watch", B, 6.8, RED)], ('c', 193.5), 177.06),
    ([("generic runner prior", R, 6.3, RED)], ('c', 117.9), 169.60),
    ([("Sports Watch", B, 6.6, RED)], ('l', 22.07), 202.76),
    ([("support", R, 6.2, GRAY)], ('c', 90.05), 202.68),
    ([("original", R, 6.2, GRAY)], ('c', 23.0), 243.12),
    ([("removed", R, 6.2, GRAY)], ('c', 58.0), 243.08),
    ([("if grounded", R, 6.2, GRAY)], ('c', 93.0), 243.08),
    ([("Prior shortcut", B, 6.8, RED)], ('l', 130.0), 202.01),
    ([("plausible from a generic runner", R, 6.1, DARK)], ('l', 119.0), 209.91),
    ([("prior, not this user's evidence", R, 6.1, DARK)], ('l', 119.0), 216.53),
    ([("Evidence insensitivity", B, 6.8, RED)], ('l', 130.0), 229.20),
    ([("score barely moves once direct", R, 6.1, DARK)], ('l', 119.0), 236.93),
    ([("evidence is removed", R, 6.1, DARK)], ('l', 119.0), 243.37),
    ([("remove direct evidence  ·  same LLM  ·  greedy decoding", R, 6.0, RED)], ('c', 128.9), 98.26),
]
assert sum(len(r) for r, _, _ in LINES) == len(blocks), (sum(len(r) for r, _, _ in LINES), len(blocks))
# (min_left, max_right) the line must stay inside
LIMITS = {
    "pill": (158 + 2.5, 229 - 2.5), "llm": (110 + 2, 141 - 2), "label_pill": (10 + 2, 72 - 2.5),
    "box": (114 + 2, 231 - 2.5), "band": (38.5, 218.0), "panel": (6 + 3, 235 - 3),
}

# ---- fonts -----------------------------------------------------------------------------------
chars = {R: set(), B: set()}
for runs, _, _ in LINES:
    for t, st, _, _ in runs:
        chars[st] |= set(t)
embed_ttf_subset(pdf, pg, SYS + "Comic Sans MS.ttf", ''.join(sorted(chars[R])), '/F20', 'XFIGAA+ComicSansMS')
embed_ttf_subset(pdf, pg, SYS + "Comic Sans MS Bold.ttf", ''.join(sorted(chars[B])), '/F21', 'XFIGAB+ComicSansMS-Bold')
ts = Typeset(pdf)
RES = {R: '/F20', B: '/F21'}

placed = []
for runs, (mode, ax), yb in LINES:
    box = ts.cat(*[ts.T(t, sz, RES[st], rgb(c)) for t, st, sz, c in runs])
    w = box.w
    x0 = ax if mode == 'l' else ax - w / 2
    placed.append((runs, box, x0, yb, w))

def check(i, lo_hi):
    runs, box, x0, yb, w = placed[i]
    lo, hi = LIMITS[lo_hi]
    ok = (x0 >= lo - 1e-6) and (x0 + w <= hi + 1e-6)
    print("%-3s %-34s x %.1f..%.1f  limit %.1f..%.1f  %s" % (i, ascii(runs[0][0])[:34], x0, x0 + w, lo, hi, "ok" if ok else "OVERFLOW"))
    assert ok

for i, (runs, (mode, ax), yb) in enumerate(LINES):
    txt = runs[0][0]
    if txt in ("Recovery Gear", "Sports Nutrition", "Sports Apparel", "Sports Backpack") or (txt == "Sports Watch" and ax == 193.5):
        check(i, "pill")
    elif txt == "LLM":
        check(i, "llm")
    elif ax == 22.07:
        check(i, "label_pill")
    elif ax in (130.0, 119.0):
        check(i, "box")
    elif yb == 96.97:
        check(i, "band")
    elif yb < 125 and mode == 'l':
        check(i, "panel")

# ---- delete old text + outlines, restyle lines ----------------------------------------------
delete = set()
for b in blocks:
    delete.update(range(b['begin'], b['end'] + 1))
for a, z in [(2802, 2855), (2866, 2921), (2932, 2979)]:
    delete.update(range(a, z + 1))

def setop(i, operands):
    ops[i] = (operands, ops[i][1])

DASH_PANEL = [3.387, 2.391]
setop(20, [1.146]); setop(21, [pikepdf.Array([0.0, 2.291]), 0])
for w_i, d_i in [(42, 43), (62, 63)]:
    setop(w_i, [0.747]); setop(d_i, [pikepdf.Array(DASH_PANEL), 0])
for w_i, d_i in [(103, 104), (123, 124)]:
    setop(w_i, [0.598]); setop(d_i, [pikepdf.Array(DASH_PANEL), 0])

# ---- clean rounded outlines (top-origin pill boxes, expanded by GAP) ------------------------
GAP, PILL_R = 1.6, 3.8
PILLS = [(158.0, 71.0, 229.0, 83.5, GAP), (158.0, 169.0, 229.0, 181.5, GAP), (10.0, 195.9, 72.0, 206.5, 1.1)]
f = lambda v: ('%.4f' % v).rstrip('0').rstrip('.')

def rrect_stroke(x0, y0, x1, y1, r, color, lw):
    l, rt, t, b = x0, x1, H - y0, H - y1
    k = 0.5523 * r
    P = [f"{f(l + r)} {f(t)} m", f"{f(rt - r)} {f(t)} l",
         f"{f(rt - r + k)} {f(t)} {f(rt)} {f(t - r + k)} {f(rt)} {f(t - r)} c",
         f"{f(rt)} {f(b + r)} l",
         f"{f(rt)} {f(b + r - k)} {f(rt - r + k)} {f(b)} {f(rt - r)} {f(b)} c",
         f"{f(l + r)} {f(b)} l",
         f"{f(l + r - k)} {f(b)} {f(l)} {f(b + r - k)} {f(l)} {f(b + r)} c",
         f"{f(l)} {f(t - r)} l",
         f"{f(l)} {f(t - r + k)} {f(l + r - k)} {f(t)} {f(l + r)} {f(t)} c", "h"]
    col = ' '.join(f(v) for v in color)
    return f"q {col} RG {lw} w 1 J 1 j " + ' '.join(P) + " S Q"

extra = []
for (x0, y0, x1, y1, g) in PILLS:
    extra.append(rrect_stroke(x0 - g, y0 - g, x1 + g, y1 + g, PILL_R + g, rgb(RED), 1.0))
for runs, box, x0, yb, w in placed:
    extra.append(ts.emit(box, x0, yb))

# ---- spacing fixes: paths are located by bounding box (top-origin pt), not by op index ----------
def path_ranges():
    out, first, xs, ys = [], None, [], []
    for i, (o, op) in enumerate(ops):
        s = str(op)
        if s in ('m', 'l', 'c'):
            v = [float(t) for t in o]
            if first is None:
                first, xs, ys = i, [], []
            xs += v[0::2]; ys += v[1::2]
        elif s == 're':
            first = None
        elif s in ('S', 's', 'f', 'F', 'f*', 'B', 'B*', 'b', 'b*', 'n'):
            if first is not None and s != 'n':
                out.append((first, i, (min(xs), H - max(ys), max(xs), H - min(ys))))
            first = None
    return out


PATHS = path_ranges()


def find(x0, y0, x1, y1, tol=0.08):
    m = [p for p in PATHS if all(abs(a - b) <= tol for a, b in zip(p[2], (x0, y0, x1, y1)))]
    assert len(m) == 1, ((x0, y0, x1, y1), m)
    return m[0]


def inside(x0, y0, x1, y1, skip):
    r = [p for p in PATHS if p[2][0] >= x0 - .05 and p[2][1] >= y0 - .05 and p[2][2] <= x1 + .05
         and p[2][3] <= y1 + .05 and p[0] != skip[0] and p[0] not in delete]
    print("  inside(%s,%s,%s,%s): %d paths -> ops %s" % (x0, y0, x1, y1, len(r), [p[0] for p in r]))
    return r


def remap(p, fn):
    for i in range(p[0], p[1] + 1):
        o, op = ops[i]
        if str(op) in ('m', 'l', 'c'):
            v = [float(t) for t in o]
            for k in range(1, len(v), 2):
                v[k] = H - fn(H - v[k])
            ops[i] = (v, op)


def stretch(p, mid, d_top, d_bot):
    remap(p, lambda y: y + (d_top if y < mid else d_bot))


def shift(p, dy):
    remap(p, lambda y: y + dy)


# 1) red band: shorter + centred between the two dashed boxes; its icons follow
band = find(22, 90.6, 220, 100.4)
stretch(band, 95.5, +1.73, +0.87)
for p in inside(22, 90.6, 220, 100.4, band):
    shift(p, +1.3)
stretch(find(6, 102, 235, 188), 145, +1.6, 0.0)          # lower dashed box: top edge down 1.6pt
# 2) the two red boxes at bottom right: gap 0.8 -> 2.8pt, away from the panel edges
stretch(find(114, 193, 231, 219.2), 206.1, +2.0, +0.4)
stretch(find(114, 220, 231, 245.8), 232.9, +2.4, -0.3)
# 3) 'Sports Watch' pill: move down / slightly lower so its red ring clears the panel top edge
pill = find(10, 194.2, 72, 205.8)
stretch(pill, 200, +1.7, +0.7)
for p in inside(10, 194.2, 72, 205.8, pill):
    shift(p, +1.2)

# ---- drop Poppins, assemble -----------------------------------------------------------------
for k in list(pg.Resources.Font.keys()):
    if k in ('/F1', '/F2', '/F3'):
        del pg.Resources.Font[k]
new_ops = [ins for i, ins in enumerate(ops) if i not in delete]
content = pikepdf.unparse_content_stream(new_ops) + b"\n" + "\n".join(extra).encode() + b"\n"
pg.Contents = pdf.make_stream(content)
pdf.save(OUT)
print("saved", OUT)
