"""Text-inside-container check.

    python3 verify_text_and_margins.py figure.pdf '{"pill": [158,71,229,83.5], "band": [22,90,220,100]}' [pad]

Containers are in TOP-ORIGIN pt (same convention as pdfstream.py). A span belongs to the smallest container
whose centre it falls into. Prints any span with less than `pad` pt on a side and exits 1 if found.

Companion helpers used during the figure work:
  * word-multiset comparison after a text swap: `words_equal(a.pdf, b.pdf)`
  * visible ink gaps between neighbouring strokes: `ink_gaps()` in figure-design/scripts/figkit.py
"""
import json
import sys
from collections import Counter

import fitz


def words_equal(pdf_a, pdf_b):
    """True if both PDFs contain the same words (catches dropped duplicate labels after re-typesetting)."""
    def words(p):
        return sorted(w[4] for w in fitz.open(p)[0].get_text("words"))
    a, b = words(pdf_a), words(pdf_b)
    return a == b, Counter(a) - Counter(b), Counter(b) - Counter(a)


def check(pdf, containers, pad=1.0):
    bad = []
    for block in fitz.open(pdf)[0].get_text("dict")["blocks"]:
        for line in block.get("lines", []):
            for s in line["spans"]:
                x0, y0, x1, y1 = s["bbox"]
                cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
                hits = [(k, v) for k, v in containers.items()
                        if v[0] <= cx <= v[2] and v[1] <= cy <= v[3]]
                if not hits:
                    continue
                k, (a, bb, c, d) = min(hits, key=lambda kv: (kv[1][2] - kv[1][0]) * (kv[1][3] - kv[1][1]))
                margins = dict(left=x0 - a, right=c - x1, top=y0 - bb, bottom=d - y1)
                if min(margins.values()) < pad:
                    bad.append((k, s["text"], {n: round(v, 2) for n, v in margins.items()}))
    return bad


if __name__ == "__main__":
    pdf = sys.argv[1]
    containers = json.loads(sys.argv[2])
    pad = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
    problems = check(pdf, containers, pad)
    for p in problems:
        print("TOO TIGHT", p)
    print("%d span(s) too tight (pad %.1f pt)" % (len(problems), pad))
    sys.exit(1 if problems else 0)
