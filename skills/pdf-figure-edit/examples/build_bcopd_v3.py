"""Edit #3 on bcopd_cartoon_edited_v2.pdf -> bcopd_cartoon_edited_v3.pdf

General Path row after 'Grounded' was removed: the three pills (Plausible / Prospective / Distinct)
are widened (+WIDEN pt total), spaced GAP apart, shifted right; the Teacher->Plausible arrow is
lengthened to meet the first pill and the long exit arrow to V(S,H_u) is shortened accordingly.

Pattern: reposition/resize existing rounded-rect pills by rewriting path x-coordinates
(points left of the pill centre move with the left edge, the rest with the right edge) and moving
the text via its `cm` translation. No text is re-typeset, so glyphs stay byte-identical.

Usage: python3 build_bcopd_v3.py in.pdf out.pdf
"""
import sys
import os
import pikepdf
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts'))
from pdfstream import open_pdf   # noqa: E402

SRC, OUT = sys.argv[1], sys.argv[2]
pdf, pg, H = open_pdf(SRC)
ops = list(pikepdf.parse_content_stream(pg))

OFF = 0.152                      # abs x = local x + OFF for this row
WIDEN, GAP = 6.0, 5.0            # total extra width per pill; gap between pills (was 3.23)
FIRST_LEFT = 195.0               # abs x of first pill's left edge (was 190.37)
TIP_GAP = 1.0                    # arrow tip -> pill gap (as in the original, 0.99)
OLD_TIP = 189.38                 # abs x of the old arrow-tip

# (first path op, last path op, text-cm op) for each pill; indices are specific to the v2 file
PILLS = [(2271, 2282, 2305), (2331, 2342, 2365), (2391, 2402, 2425)]
ARROW1_LINE_END, ARROW1_HEAD_CM = 2491, 2494
ARROW2_START = 2595

for a, b, c in PILLS:
    assert str(ops[a][1]) == 'm' and str(ops[b][1]) == 'f' and str(ops[c][1]) == 'cm', (a, b, c)
assert str(ops[ARROW1_LINE_END][1]) == 'l' and str(ops[ARROW1_HEAD_CM][1]) == 'cm'
assert str(ops[ARROW2_START][1]) == 'm'
assert abs(float(ops[ARROW1_HEAD_CM][0][4]) - 186.43289) < 1e-3   # cm = a b c d e f; e,f = translation


def path_xs(a, b):
    xs = []
    for i in range(a, b + 1):
        if str(ops[i][1]) in ('m', 'l', 'c'):
            v = [float(t) for t in ops[i][0]]
            xs += v[0::2]
    return xs


cursor = FIRST_LEFT
right_edges = []
for a, b, c in PILLS:
    xs = path_xs(a, b)
    ol, orr = min(xs) + OFF, max(xs) + OFF
    nl, nr = cursor, cursor + (orr - ol) + WIDEN
    mid = (min(xs) + max(xs)) / 2
    dl, dr = nl - ol, nr - orr
    for i in range(a, b + 1):
        if str(ops[i][1]) in ('m', 'l', 'c'):
            v = [float(t) for t in ops[i][0]]
            for k in range(0, len(v), 2):
                v[k] += dl if v[k] < mid else dr
            ops[i] = (v, ops[i][1])
    # text stays centred in the pill
    cm = [float(t) for t in ops[c][0]]
    cm[4] += (nl + nr) / 2 - (ol + orr) / 2
    ops[c] = (cm, ops[c][1])
    print("pill %.2f-%.2f (w %.2f)  ->  %.2f-%.2f (w %.2f)" % (ol, orr, orr - ol, nl, nr, nr - nl))
    right_edges.append(nr)
    cursor = nr + GAP

# arrow Teacher -> first pill: move the tip right with the pill
d = (FIRST_LEFT - TIP_GAP) - OLD_TIP
x, y = [float(t) for t in ops[ARROW1_LINE_END][0]]
ops[ARROW1_LINE_END] = ([x + d, y], ops[ARROW1_LINE_END][1])
cm = [float(t) for t in ops[ARROW1_HEAD_CM][0]]
cm[4] += d
ops[ARROW1_HEAD_CM] = (cm, ops[ARROW1_HEAD_CM][1])

# exit arrow: starts 0.2pt after the last pill
x, y = [float(t) for t in ops[ARROW2_START][0]]
ops[ARROW2_START] = ([right_edges[-1] + 0.2 - OFF, y], ops[ARROW2_START][1])
print("arrow1 tip %.2f -> %.2f ; exit arrow %.2f -> 351.37 (len %.1f, was 59.1)" % (
    OLD_TIP, OLD_TIP + d, right_edges[-1] + 0.2, 351.37 - right_edges[-1] - 0.2))

pg.Contents = pdf.make_stream(pikepdf.unparse_content_stream(ops))
pdf.save(OUT)
print("saved", OUT)
