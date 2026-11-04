"""Figure-specific measurement, kept next to the figure it was written for.

FIGURE: works/fig1-motivation-shoes (241 x 252 bp).
WHAT IT DOES: word-multiset equality between two revisions, plus vertical ink-run gaps at the four places
that were argued over (band vs rows, red boxes vs panel edge, pill ring vs panel edge).
WHY THE COORDINATES ARE HARD-CODED: that is the knowledge — these windows are where the text-free gaps are.
Reuse pattern: copy this file next to a new figure, replace the windows, keep the method. Generic helpers live
in skills/pdf-figure-edit/scripts/gaps.py and figure-design/scripts/figkit.py (ink_gaps).

    python3 verify_gaps.py orig.pdf new.pdf
"""

import sys
import fitz
import numpy as np

O, N = sys.argv[1], sys.argv[2]
po, pn = fitz.open(O)[0], fitz.open(N)[0]
wo = sorted(w[4] for w in po.get_text("words"))
wn = sorted(w[4] for w in pn.get_text("words"))
print("words identical:", wo == wn, len(wo), len(wn))

DPI = 600
S = 72.0 / DPI


def ink(p):
    pm = p.get_pixmap(dpi=DPI)
    a = np.frombuffer(pm.samples, np.uint8).reshape(pm.h, pm.w, pm.n)[..., :3]
    return a.min(axis=2) < 180


def runs(m, xr, yr):
    sub = m[int(yr[0] / S):int(yr[1] / S), int(xr[0] / S):int(xr[1] / S)]
    rows = np.nonzero(sub.any(axis=1))[0]
    out = []
    if len(rows) == 0:
        return out
    st = pr = rows[0]
    for v in rows[1:]:
        if v != pr + 1:
            out.append((st, pr)); st = v
        pr = v
    out.append((st, pr))
    return [(round(yr[0] + a * S, 2), round(yr[0] + (b + 1) * S, 2)) for a, b in out]


def show(tag, m, xr, yr):
    r = runs(m, xr, yr)
    gaps = [round(r[i + 1][0] - r[i][1], 2) for i in range(len(r) - 1)]
    print("  %-22s runs %s" % (tag, r))
    print("  %-22s gaps %s" % ("", gaps))


for tag, p in (("ORIGINAL", po), ("NEW", pn)):
    m = ink(p)
    print("==", tag)
    show("band (x208-218)", m, (208, 218), (84, 106))
    show("red boxes (x219-229)", m, (219, 229), (188, 252))
    show("SW ring (x68.7-72.9)", m, (68.7, 72.9), (188, 214))
