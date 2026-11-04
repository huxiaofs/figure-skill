"""Parse a vector PDF figure's content stream into positioned text runs.

Works on PDFs produced by XeTeX/TikZ/matplotlib-style tools where text is
TJ/Tj with subset fonts (Type0 Identity-H CID fonts + Type1 CM fonts).

Usage as a module:
    from pdfstream import open_pdf, parse_blocks, dump_region
    pdf, pg, H = open_pdf(path)
    ops, blocks, finfo = parse_blocks(pdf)
    dump_region(blocks, finfo, H, x0, y0, x1, y1)   # top-origin pt coords

Usage as CLI:
    python3 pdfstream.py in.pdf x0 y0 x1 y1       # dump text runs in region
    python3 pdfstream.py in.pdf --fonts           # list fonts + glyph coverage
"""
import re
import sys
import pikepdf


def open_pdf(path, page=0):
    pdf = pikepdf.open(path)
    pg = pdf.pages[page]
    mb = [float(v) for v in pg.MediaBox]
    return pdf, pg, mb[3] - mb[1]


def tounicode(font):
    """CID/code -> unicode map from a font's ToUnicode CMap."""
    if '/ToUnicode' not in font:
        return {}
    tu = font.ToUnicode.read_bytes().decode('latin1')
    m = {}
    for blk in re.findall(r'beginbfchar(.*?)endbfchar', tu, re.S):
        for a, b in re.findall(r'<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>', blk):
            m[int(a, 16)] = bytes.fromhex(b).decode('utf-16-be')
    for blk in re.findall(r'beginbfrange(.*?)endbfrange', tu, re.S):
        for a, b, c in re.findall(
                r'<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>', blk):
            for i in range(int(a, 16), int(b, 16) + 1):
                m[i] = chr(int(c, 16) + i - int(a, 16))
    return m


def mat_mul(a, b):
    """a then b (row-vector convention, PDF style)."""
    return (a[0]*b[0]+a[1]*b[2], a[0]*b[1]+a[1]*b[3],
            a[2]*b[0]+a[3]*b[2], a[2]*b[1]+a[3]*b[3],
            a[4]*b[0]+a[5]*b[2]+b[4], a[4]*b[1]+a[5]*b[3]+b[5])


def font_info(pdf, pg):
    """Per resource-name: widths (1/1000 em), ToUnicode, cid flag."""
    info = {}
    for name, f in pg.Resources.Font.items():
        d = {'base': str(f.BaseFont), 'sub': str(f.Subtype)}
        if f.Subtype == '/Type0':
            df = f.DescendantFonts[0]
            W, arr, i = {}, list(df.get('/W', [])), 0
            while i < len(arr):
                c = int(arr[i]); nxt = arr[i+1]
                if isinstance(nxt, pikepdf.Array):
                    for k, w in enumerate(nxt):
                        W[c+k] = float(w)
                    i += 2
                else:
                    c2 = int(nxt); w = float(arr[i+2])
                    for k in range(c, c2+1):
                        W[k] = w
                    i += 3
            d.update(W=W, DW=float(df.get('/DW', 1000)), tu=tounicode(f), cid=True)
        else:
            fc = int(f.FirstChar)
            d.update(W={fc+i: float(w) for i, w in enumerate(f.Widths)},
                     DW=0, cid=False, tu={})
        info[name] = d
    return info


def parse_blocks(pdf, page=0):
    """Return (ops, blocks, finfo).

    ops    : list of (operands, operator) for the page content stream
    blocks : one per BT..ET: {'begin','end','items'}; each item is one TJ/Tj with
             op_idx, font, size, abs=(x,y) PDF user space, adv, fill, glyphs[]
    """
    pg = pdf.pages[page]
    ops = list(pikepdf.parse_content_stream(pg))
    finfo = font_info(pdf, pg)
    ctm = (1, 0, 0, 1, 0, 0); stack = []; blocks = []; cur = None
    fill = (0, 0, 0); tm = tlm = None; font = None; size = 0
    for idx, (operands, op) in enumerate(ops):
        o = str(op)
        if o == 'q': stack.append((ctm, fill))
        elif o == 'Q': ctm, fill = stack.pop()
        elif o == 'cm': ctm = mat_mul(tuple(float(x) for x in operands), ctm)
        elif o == 'rg': fill = tuple(float(x) for x in operands)
        elif o == 'g': fill = (float(operands[0]),) * 3
        elif o == 'BT':
            cur = {'begin': idx, 'items': [], 'ctm': ctm}
            tm = tlm = (1, 0, 0, 1, 0, 0)
        elif o == 'ET':
            cur['end'] = idx; blocks.append(cur); cur = None
        elif o == 'Tf': font = str(operands[0]); size = float(operands[1])
        elif o == 'Td':
            tlm = mat_mul((1, 0, 0, 1, float(operands[0]), float(operands[1])), tlm); tm = tlm
        elif o == 'Tm': tm = tlm = tuple(float(x) for x in operands)
        elif o in ('TJ', 'Tj'):
            fi = finfo[font]
            arr = operands[0] if o == 'TJ' else [operands[0]]
            x = 0.0; glyphs = []
            for el in arr:
                if isinstance(el, pikepdf.String):
                    bs = bytes(el)
                    codes = ([int.from_bytes(bs[i:i+2], 'big') for i in range(0, len(bs), 2)]
                             if fi['cid'] else list(bs))
                    for c in codes:
                        w = fi['W'].get(c, fi['DW']) / 1000.0 * size
                        glyphs.append({'code': c, 'ch': fi['tu'].get(c), 'dx': x, 'w': w})
                        x += w
                else:
                    x -= float(el) / 1000.0 * size
            full = mat_mul(tm, ctm)
            cur['items'].append({'op_idx': idx, 'font': font, 'size': size, 'tm': tm,
                                 'abs': (full[4], full[5]), 'fill': fill,
                                 'glyphs': glyphs, 'adv': x})
            tm = mat_mul((1, 0, 0, 1, x, 0), tm)
    return ops, blocks, finfo


def item_text(it, finfo):
    fi = finfo[it['font']]
    return ''.join((g['ch'] or '?') if fi['cid'] else '#%d' % g['code'] for g in it['glyphs'])


def dump_region(blocks, finfo, H, x0, y0, x1, y1):
    """Print every text run whose origin lies in the (top-origin, pt) box."""
    for b in blocks:
        for it in b['items']:
            ax, ay = it['abs']; top = H - ay
            if x0 <= ax <= x1 and y0 <= top <= y1:
                print("blk %d op %d %s %.2f x=%.2f ybase_top=%.2f adv=%.2f fill=%s %r" % (
                    b['begin'], it['op_idx'], it['font'], it['size'], ax, top, it['adv'],
                    tuple(round(c, 2) for c in it['fill']), item_text(it, finfo)))


def appended_groups(ops):
    """For files already edited with this toolkit (new text appended as top-level q..Q groups
    after the original page content). Returns (end_orig, groups) where groups is a list of
    (start, end) inclusive op-index pairs, in emission order. Lets you move/delete earlier
    appended text without re-deriving it."""
    d = 0; end_orig = None; groups = []; start = None
    for i, (_, op) in enumerate(ops):
        o = str(op)
        if o == 'q':
            if d == 0: start = i
            d += 1
        elif o == 'Q':
            d -= 1
            if d == 0:
                if end_orig is None: end_orig = i
                else: groups.append((start, i))
    return end_orig, groups


def fmt_op(operands, op):
    """Human-readable op (for inspecting raw stream around an index)."""
    out = []
    for x in operands:
        if isinstance(x, pikepdf.Array):
            out.append('[' + ' '.join(('<%s>' % bytes(e).hex()) if isinstance(e, pikepdf.String)
                                      else str(float(e)) for e in x) + ']')
        elif isinstance(x, pikepdf.String): out.append('<%s>' % bytes(x).hex())
        else: out.append(str(x))
    return str(op) + ' ' + ' '.join(out)


if __name__ == '__main__':
    pdf, pg, H = open_pdf(sys.argv[1])
    ops, blocks, finfo = parse_blocks(pdf)
    print("page height %.2f; %d ops; %d BT blocks" % (H, len(ops), len(blocks)))
    if len(sys.argv) > 2 and sys.argv[2] == '--fonts':
        for k, d in finfo.items():
            cov = ''.join(sorted(set(d['tu'].values()))) if d['cid'] else \
                  [c for c, w in d['W'].items() if w]
            print(k, d['base'], d['sub'], 'glyphs:', cov)
    else:
        x0, y0, x1, y1 = map(float, sys.argv[2:6])
        dump_region(blocks, finfo, H, x0, y0, x1, y1)
