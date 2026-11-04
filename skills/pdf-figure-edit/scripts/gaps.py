"""Measure the visible air between neighbouring strokes.

    python3 gaps.py figure.pdf x0 x1 y0 y1 [--dpi 600] [--axis v|h]
    python3 gaps.py figure.pdf x0 x1 y0 y1 --words other.pdf     # also compare the word multiset

Coordinates are TOP-ORIGIN pt (the convention used by every tool in these skills). Pick a window that
contains no text: a column between two frames for --axis v, a row between two frames for --axis h.
Dashed strokes need a window several pt wide, otherwise a dash gap reads as clearance.
"""
import argparse
import sys

import fitz
import numpy as np


def ink_mask(pdf, dpi):
    pm = fitz.open(pdf)[0].get_pixmap(dpi=dpi)
    a = np.frombuffer(pm.samples, np.uint8).reshape(pm.h, pm.w, pm.n)[..., :3]
    return a.min(axis=2) < 185


def runs_and_gaps(mask, x0, x1, y0, y1, dpi, axis):
    s = 72.0 / dpi
    sub = mask[int(y0 / s):int(y1 / s), int(x0 / s):int(x1 / s)]
    if axis == "h":
        sub = sub.T
        origin = x0
    else:
        origin = y0
    idx = np.nonzero(sub.any(axis=1))[0]
    if not len(idx):
        return [], []
    out, start, prev = [], idx[0], idx[0]
    for v in idx[1:]:
        if v != prev + 1:
            out.append((start, prev)); start = v
        prev = v
    out.append((start, prev))
    runs = [(round(float(origin + a * s), 2), round(float(origin + (b + 1) * s), 2)) for a, b in out]
    return runs, [round(runs[i + 1][0] - runs[i][1], 2) for i in range(len(runs) - 1)]


def words_equal(pdf_a, pdf_b):
    from collections import Counter
    get = lambda p: sorted(w[4] for w in fitz.open(p)[0].get_text("words"))
    a, b = get(pdf_a), get(pdf_b)
    return a == b, Counter(a) - Counter(b), Counter(b) - Counter(a)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf"); ap.add_argument("x0", type=float); ap.add_argument("x1", type=float)
    ap.add_argument("y0", type=float); ap.add_argument("y1", type=float)
    ap.add_argument("--dpi", type=int, default=600)
    ap.add_argument("--axis", choices=["v", "h"], default="v")
    ap.add_argument("--words", help="second PDF: also report whether the two have the same words")
    a = ap.parse_args()
    runs, gaps = runs_and_gaps(ink_mask(a.pdf, a.dpi), a.x0, a.x1, a.y0, a.y1, a.dpi, a.axis)
    print("runs:", runs)
    print("gaps:", gaps)
    if gaps:
        print("min gap %.2f pt -- under 1.5 pt reads as touching" % min(gaps))
    if a.words:
        same, only_a, only_b = words_equal(a.pdf, a.words)
        print("words identical:", same, "| only in first:", dict(only_a), "| only in second:", dict(only_b))
        sys.exit(0 if same else 1)
