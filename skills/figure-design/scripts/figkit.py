"""figkit -- content-independent building blocks for cartoon-style paper figures (matplotlib, vector PDF).

Everything that was specific to the shoes/watch figure was removed; what remains are the parts that carried
the look and the guard-rails that caught real mistakes:

  Fig(W, H)                       canvas, 1 data unit = 1 bp, y-up, Comic Sans MS by default
  f.box / f.ring / f.dotted_frame rounded containers (the only shapes that carry the style)
  f.text / f.fit_text / f.rich    text; fit_text shrinks to a container but REFUSES to go below min_size
  f.arrow / f.bypass              straight and dashed-curved connectors
  f.card(kind, ...)               rounded square + vector icon (icon registry below)
  f.chip(...)                     pastel label pill
  f.bars(...)                     schematic bars (no invented numbers)
  ink_gaps(pdf, x0,x1,y0,y1)      measure the visible air between neighbouring strokes (top-origin pt)
  lint(pdf, containers)           text-inside-container check using PyMuPDF spans

Style constants are the ones the user approved (see figure-design/SKILL.md).

Fonts: the approved look is Comic Sans MS (macOS system font, not redistributable). This kit falls back to the
bundled Comic Neue (OFL, assets/fonts/) and then to DejaVu Sans, and reports which family it actually used.
"""
import os
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
from matplotlib.patches import FancyBboxPatch, Circle, Polygon, PathPatch, Rectangle, Ellipse
from matplotlib.path import Path

HERE = os.path.dirname(os.path.realpath(__file__))   # realpath: the skills are often installed as symlinks
ASSETS = os.path.abspath(os.path.join(HERE, "..", "..", "..", "assets", "fonts"))
# override for testing or for a machine that must use a specific face:
#   FIGKIT_FONT="Comic Neue,DejaVu Sans" python3 figure.py
FONT_STACK = [f.strip() for f in os.environ.get("FIGKIT_FONT", "").split(",") if f.strip()] or \
             ["Comic Sans MS", "Comic Neue", "DejaVu Sans"]
SERIF_STACK = ["Times New Roman", "Libertine", "DejaVu Serif"]


def register_bundled_fonts():
    """Make the TTFs shipped in assets/fonts visible to matplotlib (no system install needed)."""
    if not os.path.isdir(ASSETS):
        return []
    added = []
    for f in sorted(os.listdir(ASSETS)):
        if f.lower().endswith((".ttf", ".otf")):
            try:
                fm.fontManager.addfont(os.path.join(ASSETS, f))
                added.append(f)
            except Exception:
                pass
    return added


_IDEAL = "Comic Sans MS"
_warned = False


def font_notice():
    """One-line note for the delivery log. The approved figures used Comic Sans MS; anything else is a fallback."""
    _, picked = resolve_font(FONT_STACK)
    if picked == _IDEAL:
        return "font: Comic Sans MS (ideal, matches the approved figures)"
    return ("font: %s (FALLBACK -- Comic Sans MS is not installed; layout is correct but glyph widths differ, "
            "state this in the delivery note)" % picked)


def resolve_font(stack):
    """Return (family list filtered to fonts this machine has, the family matplotlib will actually pick).

    Filtering first keeps matplotlib from logging a warning for every missing name in the preference list.
    """
    available = {f.name for f in fm.fontManager.ttflist}
    usable = [f for f in stack if f in available]
    if not usable:
        usable = ["DejaVu Sans"]
    fam = fm.findfont(fm.FontProperties(family=usable), fallback_to_default=True)
    try:
        picked = fm.FontProperties(fname=fam).get_name()
    except Exception:
        picked = "unknown"
    return usable, picked


register_bundled_fonts()

_IDEAL = "Comic Sans MS"
_warned = False


def font_notice():
    """One-line note for the delivery log. The approved figures used Comic Sans MS; anything else is a fallback."""
    _, picked = resolve_font(FONT_STACK)
    if picked == _IDEAL:
        return "font: Comic Sans MS (ideal, matches the approved figures)"
    return ("font: %s (FALLBACK -- Comic Sans MS is not installed; layout is correct but glyph widths differ, "
            "state this in the delivery note)" % picked)

INK, GRAYT = "#222222", "#6F6F6F"
DOT, CRIM, BROWN, ORANGE, BLUEI, GREENT = "#3D5A9E", "#C0262D", "#A9560F", "#D2761B", "#2F5FA5", "#3F7F2A"
PASTEL = dict(yellow="#FFF0C4", peach="#FADCCB", blue="#DCE7F5", pink="#F6CFD8",
              green="#DCEED6", lilac="#E8DDF3", gray="#E6E6E6", rose="#FBE3E6")
DASH = (0, (3.4, 2.4))
MIN_FONT = 6.0


class Fig:
    def __init__(self, W, H, font=None):
        stack = FONT_STACK if font is None else ([font] if isinstance(font, str) else list(font))
        self.family, self.font_used = resolve_font(stack)
        global _warned
        if not _warned and self.font_used != _IDEAL and self.font_used not in ("Comic Neue", "DejaVu Sans"):
            _warned = True
        if not _warned and self.font_used != _IDEAL:
            _warned = True
            print(font_notice(), file=sys.stderr)
        plt.rcParams.update({"font.family": self.family, "pdf.fonttype": 42, "hatch.linewidth": 0.5})
        self.W, self.H = W, H
        self.fig = plt.figure(figsize=(W / 72, H / 72), dpi=300)
        self.ax = self.fig.add_axes([0, 0, 1, 1]); self.ax.set_xlim(0, W); self.ax.set_ylim(0, H); self.ax.axis("off")
        self.R = self.fig.canvas.get_renderer()
        self.PX = W / (self.fig.get_figwidth() * self.fig.dpi)
        self.texts = []          # (artist, label) for collision checks

    # ------------------------------------------------------------ containers
    def box(self, x, y, w, h, fc="none", ec=INK, lw=.8, ls="-", r=4, z=2, cap="butt", alpha=1):
        self.ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}", fc=fc, ec=ec,
                                         lw=lw, ls=ls, zorder=z, capstyle=cap, alpha=alpha))

    def ring(self, x, y, w, h, r, color=CRIM, lw=1.0, grow=1.6, z=11):
        """highlight ring: ONE smooth rounded rectangle, `grow` pt outside the target. No jitter."""
        self.box(x - grow, y - grow, w + 2 * grow, h + 2 * grow, ec=color, lw=lw, r=r + grow, z=z, cap="round")

    def dotted_frame(self, x, y, w, h, r=9):
        self.box(x, y, w, h, ec=DOT, lw=1.4, ls=(0, (.01, 1.7)), r=r, cap="round", z=0)

    def chip(self, x, y, w, h, fill, r=3.8, z=5):
        self.box(x, y, w, h, fc=PASTEL.get(fill, fill), ec="none", r=r, z=z)

    # ------------------------------------------------------------ text
    def width(self, s, size, weight="normal"):
        t = self.ax.text(0, 0, s, fontsize=size, fontweight=weight)
        w = t.get_window_extent(self.R).width * self.PX
        t.remove(); return w

    def text(self, x, y, s, size=6.5, color=INK, weight="normal", ha="center", z=10):
        assert size >= MIN_FONT - 1e-9, "font size %.1f < %.1f: too small for a single column" % (size, MIN_FONT)
        t = self.ax.text(x, y, s, fontsize=size, color=color, fontweight=weight, ha=ha, va="center", zorder=z)
        self.texts.append((t, s)); return t

    def fit_text(self, x, y, s, max_w, size=6.8, min_size=MIN_FONT, **kw):
        """shrink until it fits max_w; refuse (raise) instead of going unreadable."""
        sz = size
        while self.width(s, sz, kw.get("weight", "normal")) > max_w:
            sz -= .1
            if sz < min_size - 1e-9:
                raise ValueError("'%s' needs >%.1fpt at %.1f; shorten the text or widen the box" % (s, max_w, min_size))
        return self.text(x, y, s, sz, **kw)

    def rich(self, x, y, parts, z=10):
        """inline runs with different colour/weight: parts=[(text, dict(size=, color=, weight=)), ...]"""
        cur = x
        for s, kw in parts:
            t = self.ax.text(cur, y, s, ha="left", va="center", zorder=z, fontsize=kw.get("size", 6.9),
                             color=kw.get("color", INK), fontweight=kw.get("weight", "normal"))
            cur += t.get_window_extent(self.R).width * self.PX
        return cur - x

    # ------------------------------------------------------------ connectors
    def head(self, tip, d, color=INK, size=3.8, z=7):
        d = np.array(d, float); d /= np.linalg.norm(d); n = np.array([-d[1], d[0]]); b = np.array(tip) - d * size
        self.ax.add_patch(Polygon([tip, b + n * size * .5, b - n * size * .5], closed=True, fc=color, ec=color, lw=.3, zorder=z))

    def arrow(self, p0, p1, color=INK, lw=.9, ls="-", size=3.8, z=6):
        p0, p1 = np.array(p0, float), np.array(p1, float); u = (p1 - p0) / np.linalg.norm(p1 - p0)
        e = p1 - u * size * .8
        self.ax.plot([p0[0], e[0]], [p0[1], e[1]], color=color, lw=lw, ls=ls, solid_capstyle="round", zorder=z)
        self.head(p1, u, color, size, z)

    def bypass(self, start, end, lane_y=None, via_x=10, color=CRIM, lw=1.2, z=6):
        """Dashed "skips the main path" connector: leaves `start`, runs along a horizontal lane, rises into `end`.

        `lane_y` is the corridor height and MUST be clear of every node (pick a gap between rows). Without it the
        lane defaults to the end's height, which often crosses whatever sits between the two points -- the one
        thing no automated check catches (text collision checks cannot see a stroke crossing a box).
        """
        (x0, y0), (x1, y1) = start, end
        ly = y1 if lane_y is None else lane_y
        r = min(via_x, abs(x1 - x0) / 3.0)
        verts = [(x0, y0), (x0, ly), (x0 + r, ly), (x1 - r, ly), (x1, ly), (x1, y1)]
        codes = [Path.MOVETO, Path.CURVE3, Path.CURVE3, Path.LINETO, Path.CURVE3, Path.CURVE3]
        self.ax.add_patch(PathPatch(Path(verts, codes), fc="none", ec=color, lw=lw, ls=(0, (3, 2)),
                                    zorder=z, capstyle="round"))
        self.head((x1, y1), (0, 1) if y1 >= ly else (0, -1), color, 3.8, z + 1)

    # ------------------------------------------------------------ icons (all drawn from primitives)
    def icon(self, kind, cx, cy, s=5.9, a=1.0):
        ax = self.ax
        if kind == "doc":
            ax.add_patch(Polygon([(cx - .7 * s, cy - s), (cx + .7 * s, cy - s), (cx + .7 * s, cy + .55 * s), (cx + .25 * s, cy + s),
                                  (cx - .7 * s, cy + s)], closed=True, fc="white", ec=INK, lw=.55, zorder=8, alpha=a, joinstyle="round"))
            for k in range(3):
                ax.plot([cx - .42 * s, cx + .42 * s], [cy + .35 * s - k * .5 * s] * 2, color="#6F8FC4", lw=.55, zorder=9, alpha=a)
        elif kind == "db":
            for yy in (-.55, 0, .55):
                ax.add_patch(Rectangle((cx - .85 * s, cy + yy * s - .12 * s), 1.7 * s, .24 * s, fc="#8FB0DE", ec="none", zorder=8, alpha=a)) if False else None
            ax.add_patch(Rectangle((cx - .85 * s, cy - .7 * s), 1.7 * s, 1.4 * s, fc="#8FB0DE", ec=INK, lw=.55, zorder=8, alpha=a))
            for yy in (.7, .0, -.7):
                ax.add_patch(Ellipse((cx, cy + yy * s), 1.7 * s, .5 * s, fc="#8FB0DE" if yy > 0 else "#8FB0DE", ec=INK, lw=.55, zorder=9 if yy > 0 else 8, alpha=a))
        elif kind == "person":
            ax.add_patch(Circle((cx, cy + .45 * s), .42 * s, fc="#F5B82E", ec=INK, lw=.5, zorder=9, alpha=a))
            t = np.linspace(0, np.pi, 24)
            ax.add_patch(Polygon(np.c_[cx + .85 * s * np.cos(t), cy - .65 * s + .95 * s * np.sin(t)], closed=True, fc="#F5B82E", ec=INK, lw=.5, zorder=8, alpha=a))
        elif kind == "mag":
            ax.add_patch(Circle((cx - .15 * s, cy + .15 * s), .6 * s, fc="white", ec=BLUEI, lw=.9, zorder=9, alpha=a))
            ax.plot([cx + .3 * s, cx + .95 * s], [cy - .3 * s, cy - .95 * s], color=BLUEI, lw=1.2, solid_capstyle="round", zorder=9, alpha=a)
        elif kind == "check":
            ax.plot([cx - .8 * s, cx - .2 * s, cx + .85 * s], [cy, cy - .6 * s, cy + .7 * s], color=GREENT, lw=1.6,
                    solid_capstyle="round", solid_joinstyle="round", zorder=10, alpha=a)
        elif kind == "cross":
            for (p, q) in [((-.7, -.7), (.7, .7)), ((-.7, .7), (.7, -.7))]:
                ax.plot([cx + p[0] * s, cx + q[0] * s], [cy + p[1] * s, cy + q[1] * s], color="#D62020", lw=1.6, solid_capstyle="round", zorder=10, alpha=a)
        elif kind == "bulb":
            ax.add_patch(Circle((cx, cy + .2 * s), .6 * s, fc="#F6C945", ec="#8A6A00", lw=.6, zorder=9, alpha=a))
            ax.add_patch(Rectangle((cx - .27 * s, cy - .6 * s), .54 * s, .32 * s, fc="#BDBDBD", ec="#777", lw=.4, zorder=9, alpha=a))
            for ang in (60, 90, 120):
                r = np.deg2rad(ang)
                ax.plot([cx + .8 * s * np.cos(r), cx + 1.12 * s * np.cos(r)], [cy + .2 * s + .8 * s * np.sin(r), cy + .2 * s + 1.12 * s * np.sin(r)], color="#C79A00", lw=.5, zorder=9, alpha=a)
        elif kind == "model":   # hexagon + 4-point star
            r = 1.45 * s
            ang = np.deg2rad(np.arange(0, 360, 60) + 90)
            ax.add_patch(Polygon([(cx + r * np.cos(t), cy + r * np.sin(t)) for t in ang], closed=True, fc="white", ec=BLUEI, lw=1.3, joinstyle="round", zorder=8))
            pts = []
            for k in range(8):
                t = np.pi / 2 + k * np.pi / 4; rr = r * .58 if k % 2 == 0 else r * .18
                pts.append((cx + rr * np.cos(t), cy + rr * np.sin(t)))
            ax.add_patch(Polygon(pts, closed=True, fc=BLUEI, ec=BLUEI, lw=.3, zorder=9))
        else:
            raise KeyError(kind)

    def card(self, kind, x, y, s=16, fc="#DDE3EE", a=1.0, badge=None, ghost=False):
        if ghost:
            self.box(x, y, s, s, ec="#999", lw=.7, ls=(0, (2, 1.5)), r=3.2, z=5); return
        self.box(x, y, s, s, fc=fc, ec="#555", lw=.7, r=3.2, z=5, alpha=a)
        self.icon(kind, x + s / 2, y + s / 2, s * .37, a)
        if badge: self.icon(badge, x + s - 3.1, y + s - 3.0, 2.6, a)

    def bars(self, x0, base, items, bw=17, gap=35, label_size=6.2):
        """schematic bars: items=[(label, height, style)], style in {'solid','ghost'}. No numbers by design."""
        self.ax.plot([x0 - bw, x0 + gap * (len(items) - 1) + bw], [base, base], color="#888", lw=.7, zorder=4)
        for i, (lab, h, st) in enumerate(items):
            cx = x0 + i * gap
            if st == "ghost":
                self.box(cx - bw / 2, base, bw, h, ec="#888", lw=.7, ls=(0, (2, 1.5)), r=1.6, z=5)
            else:
                self.box(cx - bw / 2, base, bw, h, fc="#8FB0DE", ec=INK, lw=.5, r=1.6, z=5)
            self.text(cx, base - 6.1, lab, label_size, GRAYT)

    def check(self, keepout=(), pad=0.6, allow=()):
        """call BEFORE save(). Raises with a readable report if
           (a) two text items overlap (bbox, pad pt of tolerance), or
           (b) a text item intersects a keep-out rectangle (x0,y0,x1,y1 in y-up data units, e.g. an arrow lane or a model icon);
           `allow` lists labels that legitimately live inside a keep-out (e.g. the text inside the model box)."""
        inv = self.ax.transData.inverted()
        boxes = []
        for t, s in self.texts:
            bb = t.get_window_extent(self.R); (x0, y0), (x1, y1) = inv.transform((bb.x0, bb.y0)), inv.transform((bb.x1, bb.y1))
            boxes.append((s, x0, y0, x1, y1))
        errs = []
        for i in range(len(boxes)):
            for j in range(i + 1, len(boxes)):
                a, b = boxes[i], boxes[j]
                if a[1] < b[3] - pad and b[1] < a[3] - pad and a[2] < b[4] - pad and b[2] < a[4] - pad:
                    errs.append("TEXT OVERLAP: %r x %r" % (a[0], b[0]))
        for name, (kx0, ky0, kx1, ky1) in dict(keepout).items():
            for s, x0, y0, x1, y1 in boxes:
                if x0 < kx1 and kx0 < x1 and y0 < ky1 and ky0 < y1 and s not in allow:
                    errs.append("TEXT IN KEEP-OUT %s: %r" % (name, s))
        if errs: raise RuntimeError("\n".join(errs))
        return True

    # ------------------------------------------------------------ nodes and curved connectors (loops, cycles, flows)
    def node(self, cx, cy, w, h, label, fill="blue", icon=None, size=6.6, weight="bold", color=INK):
        """labelled rounded node; optional icon on the left. Returns its edge anchors."""
        self.box(cx - w / 2, cy - h / 2, w, h, fc=PASTEL.get(fill, fill), ec="#555", lw=.7, r=5, z=4)
        tx, avail = cx, w - 8
        if icon:
            self.icon(icon, cx - w / 2 + 9, cy, 4.6); tx, avail = cx + 6, w - 22
        self.fit_text(tx, cy - .2, label, avail, size, color=color, weight=weight)
        return dict(l=(cx - w / 2, cy), r=(cx + w / 2, cy), t=(cx, cy + h / 2), b=(cx, cy - h / 2))

    def curve_arrow(self, p0, p1, bend=.3, color=INK, lw=.9, size=3.8, ls="-", z=6):
        """quadratic curve from p0 to p1; bend>0 bulges to the LEFT of the direction of travel
        (for a clockwise loop in y-up coordinates that is OUTWARD)."""
        p0, p1 = np.array(p0, float), np.array(p1, float); d = p1 - p0; L = np.linalg.norm(d)
        c = (p0 + p1) / 2 + bend * L * np.array([-d[1], d[0]]) / L
        u = (p1 - c) / np.linalg.norm(p1 - c); e = p1 - u * size * .8
        self.ax.add_patch(PathPatch(Path([tuple(p0), tuple(c), tuple(e)], [Path.MOVETO, Path.CURVE3, Path.CURVE3]),
                                    fc="none", ec=color, lw=lw, ls=ls, zorder=z, capstyle="round"))
        self.head(tuple(p1), u, color, size, z)

    def stack_bars(self, x0, base, items, bw=12, gap=28, label_size=6.0):
        """schematic stacked bars: items=[(label, ok_h, bad_h)]  (blue = correct, red = wrong). Heights only, no numbers."""
        self.ax.plot([x0 - bw, x0 + gap * (len(items) - 1) + bw], [base, base], color="#888", lw=.7, zorder=4)
        for i, (lab, ok, bad) in enumerate(items):
            cx = x0 + i * gap
            self.box(cx - bw / 2, base, bw, ok, fc="#8FB0DE", ec=INK, lw=.5, r=1.4, z=5)
            self.box(cx - bw / 2, base + ok, bw, bad, fc="#F2A2A6", ec=CRIM, lw=.6, r=1.4, z=5)
            self.text(cx, base - 5.6, lab, label_size, GRAYT)

    def save(self, stem):
        self.fig.savefig(stem + ".pdf"); self.fig.savefig(stem + ".png", dpi=600)


# ---------------------------------------------------------------- measurement / lint
def ink_gaps(pdf, x0, x1, y0, y1, dpi=600):
    """visible gaps (pt) between consecutive ink runs in a column window; use a window with no text."""
    import fitz
    S = 72.0 / dpi
    pm = fitz.open(pdf)[0].get_pixmap(dpi=dpi)
    a = np.frombuffer(pm.samples, np.uint8).reshape(pm.h, pm.w, pm.n)[..., :3]
    sub = (a.min(axis=2) < 185)[int(y0 / S):int(y1 / S), int(x0 / S):int(x1 / S)]
    rows = np.nonzero(sub.any(axis=1))[0]
    if not len(rows): return [], []
    out, st, pr = [], rows[0], rows[0]
    for v in rows[1:]:
        if v != pr + 1: out.append((st, pr)); st = v
        pr = v
    out.append((st, pr))
    runs = [(round(float(y0 + s * S), 2), round(float(y0 + (e + 1) * S), 2)) for s, e in out]
    return runs, [round(runs[i + 1][0] - runs[i][1], 2) for i in range(len(runs) - 1)]


def lint(pdf, containers, pad=1.0):
    """containers: {name: (x0,y0,x1,y1)} in top-origin pt. Every text span whose centre is inside a container must
    keep `pad` pt to its edges. Returns list of problems (empty = ok)."""
    import fitz
    bad = []
    for b in fitz.open(pdf)[0].get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            for s in l["spans"]:
                x0, y0, x1, y1 = s["bbox"]; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
                for n, (a, bb, c, d) in containers.items():
                    if a <= cx <= c and bb <= cy <= d:
                        m = (x0 - a, c - x1)
                        if min(m) < pad: bad.append((n, s["text"], "side margin %.1f" % min(m)))
    return bad
