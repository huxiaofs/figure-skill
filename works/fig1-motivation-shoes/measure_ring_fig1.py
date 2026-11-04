"""Figure-specific measurement for works/fig1-motivation-shoes.

WHAT IT DOES: checks that the "Sports Watch" highlight ring is continuous on all four edges (a jittered or
broken outline shows up as coverage < 1.0), and that text keeps padding inside the band / pill.
WHY IT MATTERS: the first web version had a hand-wobbled ring; the reviewer called it a crooked line. This is
how "the ring is clean" was verified instead of eyeballed.

    python3 measure_ring.py generated_fig1.pdf
"""

import sys
import fitz
import numpy as np

N = sys.argv[1]
p = fitz.open(N)[0]
DPI = 600
S = 72.0 / DPI
pm = p.get_pixmap(dpi=DPI)
a = np.frombuffer(pm.samples, np.uint8).reshape(pm.h, pm.w, pm.n)[..., :3].astype(int)
red = (np.abs(a[..., 0] - 192) < 45) & (a[..., 1] < 110) & (a[..., 2] < 110)
dark = a.min(axis=2) < 180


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
    return [(round(float(yr[0] + s * S), 2), round(float(yr[0] + (e + 1) * S), 2)) for s, e in out]


print("band text column x60-200 (strokes + text), y90-103:", runs(red, (60, 200), (90, 103)))
print("band right of text x208-218 (strokes only):      ", runs(red, (208, 218), (90, 103)))
print("pill text+ring x25-65, y190-212 (red):           ", runs(red, (25, 65), (190, 212)))
print("pill ring only x68.7-72.5 (red):                  ", runs(red, (68.7, 72.5), (190, 212)))
print("watch icon x14-22 (dark), y192-212:              ", runs(dark, (14, 22), (192, 212)))
# horizontal extent of yellow pill fill
yel = (np.abs(a[..., 0] - 255) < 6) & (np.abs(a[..., 1] - 240) < 8) & (np.abs(a[..., 2] - 196) < 10)
ys, xs = np.nonzero(yel[int(190 / S):int(212 / S), int(5 / S):int(80 / S)])
print("pill fill y extent: %.2f..%.2f" % (190 + ys.min() * S, 190 + (ys.max() + 1) * S))
