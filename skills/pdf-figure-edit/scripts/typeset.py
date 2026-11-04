"""Mini math typesetter that reuses glyphs ALREADY EMBEDDED in a figure PDF.

Why: figure PDFs from XeTeX/TikZ embed *subset* fonts. You cannot just write new
text with a system font and expect it to match. Instead we emit new TJ ops that
reference the existing font resources (/F1 Comic Sans, /F4 CMR6, ...) using the
glyph codes already in the subset, and draw missing glyphs (Sigma, hat, |bar|,
italic j) as vector paths.

Coordinates: all layout is in "top-origin" points (y grows downward), like
pdfplumber. emit() converts to PDF user space (y up) with H - y.

Metrics below were measured on bcopd_cartoon.pdf (Comic Sans 5.88pt main,
4.11pt script; CMR6 5.98pt; CMR5 4.98pt). For a different figure, re-measure
with `pdfstream.py` (sizes) and the original spacing (see SKILL.md).
"""
from pdfstream import font_info

# --- sizes (pt) and TeX-like spaces ---------------------------------------
MAIN, SCR, CM6, CM5 = 5.878, 4.1145, 5.9776, 4.9813
THIN, MED, THICK, SS = 1.267, 1.700, 2.111, 0.5   # 3mu, 4mu, 5mu, scriptspace
ORANGE = (0.726, 0.349, 0.043)
GREEN = (0.306, 0.498, 0.173)
BLACK = (0, 0, 0)


class Cmd:
    def __init__(self, kind, dx=0.0, dy=0.0, color=None, **kw):
        self.kind, self.dx, self.dy, self.color = kind, dx, dy, color
        self.__dict__.update(kw)

    def moved(self, dx, dy):
        c = Cmd.__new__(Cmd); c.__dict__ = dict(self.__dict__)
        c.dx += dx; c.dy += dy
        return c


class Box:
    def __init__(self, w, cmds):
        self.w, self.cmds = w, cmds


class Typeset:
    def __init__(self, pdf, page=0, H=None):
        self.pg = pdf.pages[page]
        mb = [float(v) for v in self.pg.MediaBox]
        self.H = H or (mb[3] - mb[1])
        self.fi = font_info(pdf, self.pg)
        # unicode char -> code, per CID font
        self.inv = {k: {v: c for c, v in d['tu'].items()}
                    for k, d in self.fi.items() if d['cid']}

    def adv(self, res, code, size):
        d = self.fi[res]
        return d['W'].get(code, d['DW']) / 1000.0 * size

    # ---- atoms ---------------------------------------------------------
    def T(self, s, size=MAIN, res='/F1', color=None):
        """Text in a CID font (Comic Sans). Raises if a char isn't in the subset."""
        # XeTeX's ToUnicode maps some ASCII punctuation to look-alikes (';' -> U+037E Greek question mark)
        s = ''.join(c if c in self.inv[res] else {';': '\u037e'}.get(c, c) for c in s)
        missing = [c for c in s if c not in self.inv[res]]
        if missing:
            raise KeyError("glyph(s) %r not in subset %s; available: %s" % (
                missing, res, ''.join(sorted(self.inv[res]))))
        codes = [self.inv[res][c] for c in s]
        w = sum(self.adv(res, c, size) for c in codes)
        return Box(w, [Cmd('g', 0, 0, color, res=res, size=size, codes=codes)])

    def C(self, res, code, size, color=None):
        """One raw glyph code from any font (Type1 CM fonts use byte codes)."""
        if code not in self.fi[res]['W'] or not self.fi[res]['W'][code]:
            raise KeyError("code %d not in subset %s" % (code, res))
        return Box(self.adv(res, code, size), [Cmd('g', 0, 0, color, res=res, size=size, codes=[code])])

    # CM glyph shortcuts (codes verified against bcopd_cartoon.pdf's subsets)
    def lp(self, c=None): return self.C('/F4', 40, CM6, c)
    def rp(self, c=None): return self.C('/F4', 41, CM6, c)
    def eq(self, c=None): return self.C('/F4', 61, CM6, c)
    def plus(self, c=None): return self.C('/F4', 43, CM6, c)
    def lb(self, c=None): return self.C('/F4', 91, CM6, c)
    def rb(self, c=None): return self.C('/F4', 93, CM6, c)
    def minus(self, c=None): return self.C('/F7', 0, CM6, c)      # CMSY6
    def cdot(self, c=None): return self.C('/F7', 1, CM6, c)
    def comma(self, c=None): return self.C('/F14', 59, CM6, c)    # CMMI6
    def slash(self, c=None): return self.C('/F14', 61, CM6, c)
    def gt(self, c=None): return self.C('/F14', 62, CM6, c)
    def sp_lp(self, c=None): return self.C('/F8', 40, CM5, c)     # CMR5 script size
    def sp_rp(self, c=None): return self.C('/F8', 41, CM5, c)
    def sp_comma(self, c=None): return self.C('/F12', 59, CM5, c)
    def sp_in(self, c=None): return self.C('/F13', 50, CM5, c)    # CMSY5 \in
    def sp_plus(self, c=None): return self.C('/F8', 43, CM5, c)

    # ---- vector glyphs for what the subsets lack -----------------------
    def j_script(self, color=None):
        """Italic j (script size) drawn from paths; width = Comic 'i' advance."""
        w = self.adv('/F1', self.inv['/F1']['i'], SCR)
        return Box(w, [Cmd('j', 0, 0, color, size=SCR)])

    def sigma(self, color=None):
        return Box(5.5, [Cmd('sigma', 0, 0, color)])

    def vbar(self, color=None):
        return Box(1.7, [Cmd('vbar', 0, 0, color)])

    def hat(self, letter_box, center, color=None):
        """letter_box with a '^' accent; center = x offset of the letter's visual centre."""
        return Box(letter_box.w, list(letter_box.cmds) + [Cmd('hat', center, 0, color)])

    # ---- composition ---------------------------------------------------
    @staticmethod
    def cat(*parts):
        """Concatenate boxes; bare numbers are horizontal kerns (pt)."""
        x = 0.0; cmds = []
        for p in parts:
            if isinstance(p, (int, float)):
                x += p; continue
            cmds += [c.moved(x, 0) for c in p.cmds]; x += p.w
        return Box(x, cmds)

    @staticmethod
    def scripts(base, sup=None, sub=None, sub_dy=None):
        """TeX-ish sub/superscript attach. Offsets (pt, y down) measured from the original."""
        ws = max(sup.w if sup else 0, sub.w if sub else 0)
        if sup and sub: sdy, bdy = -3.30, 2.24
        else: sdy, bdy = -2.51, 1.00
        if sub_dy is not None: bdy = sub_dy
        cmds = list(base.cmds)
        if sup: cmds += [c.moved(base.w, sdy) for c in sup.cmds]
        if sub: cmds += [c.moved(base.w, bdy) for c in sub.cmds]
        return Box(base.w + ws + SS, cmds)

    @staticmethod
    def recolor(box, color):
        out = []
        for c in box.cmds:
            c2 = c.moved(0, 0); c2.color = color; out.append(c2)
        return Box(box.w, out)

    # ---- output --------------------------------------------------------
    def emit(self, box, x, yb, color=BLACK):
        """Content-stream text for `box` placed with origin x and baseline yb (top-origin pt)."""
        H = self.H
        out = []
        f = lambda v: ('%.4f' % v).rstrip('0').rstrip('.')
        for c in box.cmds:
            col = c.color or color
            rgb = ' '.join(f(v) for v in col)
            X = x + c.dx; Yp = H - (yb + c.dy)
            if c.kind == 'g':
                fmt = '%04x' if self.fi[c.res]['cid'] else '%02x'
                hx = ''.join(fmt % cd for cd in c.codes)
                out.append(f"q {rgb} rg BT {c.res} {f(c.size)} Tf {f(X)} {f(Yp)} Td [<{hx}>] TJ ET Q")
            elif c.kind == 'j':
                s = c.size / 2048.0; k = 0.5523
                cx, cy, rx, ry = 410, 1382, 118, 116
                dot = (f"{cx+rx} {cy} m {cx+rx} {cy+k*ry:.0f} {cx+k*rx:.0f} {cy+ry} {cx} {cy+ry} c "
                       f"{cx-k*rx:.0f} {cy+ry} {cx-rx} {cy+k*ry:.0f} {cx-rx} {cy} c "
                       f"{cx-rx} {cy-k*ry:.0f} {cx-k*rx:.0f} {cy-ry} {cx} {cy-ry} c "
                       f"{cx+k*rx:.0f} {cy-ry} {cx+rx} {cy-k*ry:.0f} {cx+rx} {cy} c f")
                stem = "377 926 m 360 -20 l 360 -300 290 -455 135 -455 c S"
                out.append(f"q {rgb} rg {rgb} RG {f(s)} 0 0 {f(s)} {f(X)} {f(Yp)} cm "
                           f"1 J 1 j 196 w {stem} {dot} Q")
            elif c.kind == 'sigma':
                sw = 0.55; r = sw / 2
                L, R_, T_, B_ = X + r, X + 5.2 - r, yb - 4.6 + r, yb + 1.4 - r
                Vx, Vy = X + 3.0, (yb - 4.6 + yb + 1.4) / 2
                P = [(R_, T_), (L, T_), (Vx, Vy), (L, B_), (R_, B_)]
                path = ' '.join(f"{f(px)} {f(H-py)} {'m' if i == 0 else 'l'}" for i, (px, py) in enumerate(P))
                out.append(f"q {rgb} RG 1 J 1 j {sw} w {path} S Q")
            elif c.kind == 'vbar':
                xx = X + 0.83
                out.append(f"q {rgb} RG 0 J 0.38 w {f(xx)} {f(H-(yb-4.48))} m {f(xx)} {f(H-(yb+1.49))} l S Q")
            elif c.kind == 'hat':
                xc = X; base = yb - 5.15; apex = yb - 6.1; hw = 0.95
                out.append(f"q {rgb} RG 1 J 1 j 0.42 w {f(xc-hw)} {f(H-base)} m {f(xc)} {f(H-apex)} "
                           f"l {f(xc+hw)} {f(H-base)} l S Q")
        return '\n'.join(out)

    def hline(self, x0, x1, y, w, color=BLACK):
        """Horizontal rule (e.g. underline) from x0 to x1 at top-origin y, stroke width w."""
        f = lambda v: ('%.4f' % v).rstrip('0').rstrip('.')
        rgb = ' '.join(f(v) for v in color)
        return f"q {rgb} RG {w} w {f(x0)} {f(self.H - y)} m {f(x1)} {f(self.H - y)} l S Q"

    def glyph_positions(self, box, x):
        """For validation against original glyph x positions: [(res, code, abs_x, dy)]."""
        res = []
        for c in box.cmds:
            if c.kind != 'g':
                continue
            xx = x + c.dx
            for cd in c.codes:
                res.append((c.res, cd, round(xx, 2), round(c.dy, 2)))
                xx += self.adv(c.res, cd, c.size)
        return res
