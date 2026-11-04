"""Inspection / verification helpers for PDF figure editing.

CLI:
  python3 tools.py render  in.pdf out.png [dpi] [x0 y0 x1 y1]   # PyMuPDF render (no poppler needed)
  python3 tools.py shapes  in.pdf [minw] [minh]                 # list big filled/stroked paths (boxes, arrows) top-origin pt
  python3 tools.py diff    a.pdf b.pdf [dpi]                    # cluster changed regions between two PDFs
  python3 tools.py ops     in.pdf start end                     # print raw content-stream ops [start,end)
  python3 tools.py check   in.pdf                               # open + render sanity, list fonts
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))


def render(pdf, out, dpi=300, clip=None):
    import fitz
    d = fitz.open(pdf)
    d[0].get_pixmap(dpi=dpi, clip=fitz.Rect(*clip) if clip else None).save(out)
    print("wrote", out)


def shapes(path, minw=25, minh=25):
    """Path bboxes (top-origin pt) with fill colour; use to find box edges to resize/move."""
    import pikepdf
    from pdfstream import open_pdf, mat_mul
    pdf, pg, H = open_pdf(path)
    ops = list(pikepdf.parse_content_stream(pg))
    ctm = (1, 0, 0, 1, 0, 0); stack = []; fillc = (0, 0, 0)
    pts = []; segs = []; first = None; fresh = True
    P = lambda x, y: (x*ctm[0]+y*ctm[2]+ctm[4], x*ctm[1]+y*ctm[3]+ctm[5])
    for idx, (operands, op) in enumerate(ops):
        o = str(op)
        if o == 'q': stack.append((ctm, fillc))
        elif o == 'Q': ctm, fillc = stack.pop()
        elif o == 'cm': ctm = mat_mul(tuple(float(x) for x in operands), ctm)
        elif o == 'rg': fillc = tuple(round(float(x), 3) for x in operands)
        elif o in ('m', 'l', 'c', 're'):
            if fresh: pts = []; segs = []; first = idx; fresh = False
            v = list(map(float, operands))
            if o in ('m', 'l'): pts.append(P(v[0], v[1]))
            elif o == 'c': pts += [P(v[0], v[1]), P(v[2], v[3]), P(v[4], v[5])]
            else: pts += [P(v[0], v[1]), P(v[0]+v[2], v[1]+v[3])]
            segs.append(o)
        elif o in ('S', 's', 'f', 'F', 'f*', 'B', 'B*', 'b', 'n'):
            if pts:
                xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
                if max(xs)-min(xs) >= minw and max(ys)-min(ys) >= minh:
                    print("path ops %d..%d paint=%s x %.2f-%.2f y %.2f-%.2f fill=%s nseg=%d" % (
                        first, idx, o, min(xs), max(xs), H-max(ys), H-min(ys), fillc, len(segs)))
            fresh = True


def diff(a, b, dpi=300):
    import fitz
    import numpy as np
    from scipy import ndimage
    ims = []
    for p in (a, b):
        pm = fitz.open(p)[0].get_pixmap(dpi=dpi)
        ims.append(np.frombuffer(pm.samples, np.uint8).reshape(pm.h, pm.w, pm.n)[..., :3].astype(int))
    d = np.abs(ims[0] - ims[1]).sum(axis=2) > 40
    S = 72 / dpi
    lab, n = ndimage.label(ndimage.binary_dilation(d, iterations=12))
    print("changed px:", int(d.sum()), " regions:", n)
    for i in range(1, n + 1):
        yy, xx = np.nonzero(lab == i)
        print("region %d: x %.1f-%.1f  y %.1f-%.1f (pt)" % (i, xx.min()*S, xx.max()*S, yy.min()*S, yy.max()*S))


def ops_dump(path, s, e):
    from pdfstream import open_pdf, fmt_op
    import pikepdf
    pdf, pg, H = open_pdf(path)
    ops = list(pikepdf.parse_content_stream(pg))
    for i in range(int(s), min(int(e), len(ops))):
        print(i, fmt_op(*ops[i]))


def check(path):
    import pikepdf
    import fitz
    pdf = pikepdf.open(path)
    print("pikepdf opens OK; pages:", len(pdf.pages))
    d = fitz.open(path); d[0].get_pixmap(dpi=50)
    print("PyMuPDF renders OK; fonts:", sorted({f[3] for f in d[0].get_fonts()}))


if __name__ == '__main__':
    c = sys.argv[1]; a = sys.argv[2:]
    if c == 'render':
        render(a[0], a[1], int(a[2]) if len(a) > 2 else 300, tuple(map(float, a[3:7])) if len(a) >= 7 else None)
    elif c == 'shapes': shapes(a[0], *(float(v) for v in a[1:3]))
    elif c == 'diff': diff(a[0], a[1], int(a[2]) if len(a) > 2 else 300)
    elif c == 'ops': ops_dump(a[0], a[1], a[2])
    elif c == 'check': check(a[0])
