"""Figure 1 (motivation) for BC-OPD, single column, cartoon style -- FINAL version.

This generates the state the user settled on after review (== figures/fig1_motivation_1col_unified_v2.pdf):

  * Comic Sans MS everywhere (regular + bold), matching Figure 2 / bcopd_cartoon.
    Comic Sans MS has no italic face on macOS -> italic runs are upright.
  * the red ring around "Sports Watch" is a CLEAN rounded rectangle (no hand-wobble: the wobble in
    the first web version read as " crooked line" to the user).
  * dash rhythm taken from bcopd: outer dotted frame, 0.747pt dashed row boxes, 0.598pt inner boxes.
  * "Direct smartwatch evidence removed" is BROWN like "Original history" (it is a row title,
    not an alarm); red is kept for the failing target and the "direct" evidence labels.
  * spacing: ~2pt of air between neighbouring frames (band vs rows, pill vs panel edge,
    issue boxes vs each other and vs the panel edge).

  python3 fig1_motivation_1col.py      -> fig1_motivation_1col.pdf + .png
"""
import os
import sys

# Font: Comic Sans MS if the machine has it (the approved look), else the bundled Comic Neue (OFL).
import matplotlib.font_manager as _fm
for _d in (os.path.join(os.path.dirname(os.path.realpath(__file__)), "..", "..", "assets", "fonts"),
           os.path.join(os.path.dirname(os.path.realpath(__file__)), "..", "..", "..", "assets", "fonts")):
    if os.path.isdir(_d):
        for _f in sorted(os.listdir(_d)):
            if _f.lower().endswith(".ttf"):
                _fm.fontManager.addfont(os.path.join(_d, _f))
        break
FONT = ["Comic Sans MS", "Comic Neue", "DejaVu Sans"]

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle, Polygon, PathPatch, Rectangle
from matplotlib.path import Path

plt.rcParams.update({"font.family": FONT, "pdf.fonttype": 42,
                     "mathtext.fontset": "dejavusans", "hatch.linewidth": 0.5})

INK, GRAYT = "#222222", "#6F6F6F"
DOT = "#3D5A9E"; CRIM = "#C0262D"; BROWN = "#A9560F"; ORANGE = "#D2761B"
YEL, PEACH, BLUEC, PINK, GREEN, LILAC, GRAYC = ("#FFF0C4", "#FADCCB", "#DCE7F5", "#F6CFD8",
                                                "#DCEED6", "#E8DDF3", "#E6E6E6")
BLUEI = "#2F5FA5"

DASH_ROW = (0, (3.4, 2.4))       # black row frames
DASH_INNER = (0, (3.4, 2.4))     # dashed interest box

W, H = 241, 252
fig = plt.figure(figsize=(W / 72, H / 72), dpi=300)
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")
R = fig.canvas.get_renderer()
PX = W / (fig.get_figwidth() * fig.dpi)          # data units per pixel


# ---------------------------------------------------------------- primitives
def rbox(x, y, w, h, fc="none", ec=INK, lw=0.8, ls="-", r=4, z=2, alpha=1, cap="butt"):
    p = FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}", fc=fc, ec=ec,
                       lw=lw, ls=ls, zorder=z, alpha=alpha, capstyle=cap)
    ax.add_patch(p); return p


def T(x, y, s, size=6.5, color=INK, weight="normal", ha="center", va="center", z=10, **kw):
    return ax.text(x, y, s, fontsize=size, color=color, fontweight=weight, ha=ha, va=va, zorder=z, **kw)


def rich(x, y, parts, ha="left", z=10):
    """several differently styled runs on one line, laid out inline"""
    cur, objs = x, []
    for s, kw in parts:
        t = ax.text(cur, y, s, ha="left", va="center", zorder=z, **kw)
        w = t.get_window_extent(R).width * PX
        objs.append((t, w)); cur += w
    tot = cur - x
    if ha == "center":
        for t, _ in objs: t.set_x(t.get_position()[0] - tot / 2)
    return tot


def head_at(tip, d, color, size=4.2, z=7):
    d = np.array(d, float); d /= np.linalg.norm(d); n = np.array([-d[1], d[0]])
    b = np.array(tip) - d * size
    ax.add_patch(Polygon([tip, b + n * size * .5, b - n * size * .5], closed=True, fc=color, ec=color, lw=.3, zorder=z))


def line_arrow(p0, p1, color=INK, lw=0.9, ls="-", size=4.2, z=6):
    p0, p1 = np.array(p0, float), np.array(p1, float); u = (p1 - p0) / np.linalg.norm(p1 - p0)
    e = p1 - u * size * .8
    ax.plot([p0[0], e[0]], [p0[1], e[1]], color=color, lw=lw, ls=ls, solid_capstyle="round", zorder=z)
    head_at(p1, u, color, size, z)


def ring(x, y, w, h, r, color, lw=1.0, z=11):
    """clean hand-drawn-style ring: one smooth rounded rectangle (no jitter)."""
    rbox(x, y, w, h, fc="none", ec=color, lw=lw, r=r, z=z, cap="round")


def red_x(cx, cy, s, seed=0, lw=1.5, z=14):
    rng = np.random.RandomState(seed); j = lambda: rng.uniform(-.3, .3)
    for (a, b) in [((-s, -s), (s, s)), ((-s, s), (s, -s))]:
        m = ((a[0] + b[0]) / 2 + j(), (a[1] + b[1]) / 2 + j())
        ax.plot([cx + a[0] + j(), cx + m[0], cx + b[0] + j()], [cy + a[1] + j(), cy + m[1], cy + b[1] + j()],
                color="#D62020", lw=lw, solid_capstyle="round", zorder=z)


# ---------------------------------------------------------------- icons
def shoe(cx, cy, s, col="#4F78B5", a=1):
    up = [(-.95, -.25), (-.98, .40), (-.86, .60), (-.46, .60), (-.38, .30), (-.12, .22), (.32, .10), (.78, 0), (.97, -.10), (.97, -.25)]
    ax.add_patch(Polygon([(cx + x * s, cy + y * s) for x, y in up], closed=True, fc=col, ec=INK, lw=.5, joinstyle="round", zorder=8, alpha=a))
    ax.add_patch(FancyBboxPatch((cx - s, cy - .5 * s), 2 * s, .26 * s, boxstyle=f"round,pad=0,rounding_size={.12 * s}",
                                fc="white", ec=INK, lw=.5, zorder=8, alpha=a))
    for x in (-.25, -.05, .15):
        y = .30 - .2857 * (x + .38)
        ax.plot([cx + x * s, cx + (x + .07) * s], [cy + (y + .06) * s, cy + (y - .08) * s], color="white", lw=.6, zorder=9, alpha=a)


def watch(cx, cy, s, col="#D9577A", a=1, dial="white"):
    for yy in (cy + .38 * s, cy - .92 * s):
        ax.add_patch(Rectangle((cx - .3 * s, yy), .6 * s, .54 * s, fc=col, ec=INK, lw=.5, zorder=8, alpha=a))
    ax.add_patch(FancyBboxPatch((cx - .55 * s, cy - .45 * s), 1.1 * s, .9 * s, boxstyle=f"round,pad=0,rounding_size={.24 * s}",
                                fc=dial, ec=INK, lw=.6, zorder=9, alpha=a))
    ax.plot([cx, cx], [cy, cy + .27 * s], color=INK, lw=.5, zorder=10, alpha=a)
    ax.plot([cx, cx + .22 * s], [cy, cy - .05 * s], color=INK, lw=.5, zorder=10, alpha=a)


def band(cx, cy, s, col="#D9577A", a=1):
    ax.add_patch(FancyBboxPatch((cx - 1.0 * s, cy - .3 * s), 2 * s, .6 * s, boxstyle=f"round,pad=0,rounding_size={.3 * s}",
                                fc=col, ec=INK, lw=.5, zorder=8, alpha=a))
    ax.add_patch(FancyBboxPatch((cx - .36 * s, cy - .21 * s), .72 * s, .42 * s, boxstyle=f"round,pad=0,rounding_size={.12 * s}",
                                fc="white", ec=INK, lw=.5, zorder=9, alpha=a))
    ax.plot([cx - .1 * s, cx + .1 * s], [cy, cy], color=INK, lw=.5, zorder=10, alpha=a)


def mag(cx, cy, s, col=BLUEI, lw=.8, z=12, a=1):
    ax.add_patch(Circle((cx, cy), .55 * s, fc="white", ec=col, lw=lw, zorder=z, alpha=a))
    ax.plot([cx + .42 * s, cx + 1.05 * s], [cy - .42 * s, cy - 1.05 * s], color=col, lw=lw + .3, solid_capstyle="round", zorder=z, alpha=a)


def bulb(cx, cy, s, col="#F6C945"):
    ax.add_patch(Circle((cx, cy + .2 * s), .6 * s, fc=col, ec="#8A6A00", lw=.6, zorder=9))
    ax.add_patch(Rectangle((cx - .27 * s, cy - .6 * s), .54 * s, .32 * s, fc="#BDBDBD", ec="#777", lw=.4, zorder=9))
    for ang in (60, 90, 120):
        a = np.deg2rad(ang)
        ax.plot([cx + .8 * s * np.cos(a), cx + 1.12 * s * np.cos(a)], [cy + .2 * s + .8 * s * np.sin(a), cy + .2 * s + 1.12 * s * np.sin(a)],
                color="#C79A00", lw=.5, zorder=9)


def scissors(cx, cy, s, col=CRIM):
    for sg in (1, -1):
        ax.add_patch(Circle((cx - .8 * s, cy + sg * .55 * s), .3 * s, fc="white", ec=col, lw=.6, zorder=10))
        ax.plot([cx - .8 * s, cx + 1.0 * s], [cy + sg * .55 * s, cy - sg * .35 * s], color=col, lw=.7, zorder=10, solid_capstyle="round")


def flatline(cx, cy, s, col=CRIM):
    xs = np.array([-1, -.35, -.2, -.05, .1, .25, 1]) * s; ys = np.array([0, 0, .25, -.18, .06, 0, 0]) * s
    ax.plot(cx + xs, cy + ys, color=col, lw=.9, zorder=10, solid_capstyle="round")


def card(x, y, kind, fc, a=1, s=16):
    rbox(x, y, s, s, fc=fc, ec="#555", lw=.7, r=3.2, z=5, alpha=a)
    cx, cy = x + s / 2, y + s / 2 - .5
    if kind == "shoe": shoe(cx, cy, 5.9, a=a)
    elif kind == "band": band(cx, cy, 5.9, a=a)
    elif kind == "watch": watch(cx, cy + .5, 5.3, a=a)
    mag(x + s - 3.1, y + s - 3.0, 2.6, a=a, lw=.75)


def llm_icon(cx, cy, r=8.5, ec=BLUEI):
    ang = np.deg2rad(np.arange(0, 360, 60) + 90)
    ax.add_patch(Polygon([(cx + r * np.cos(a), cy + r * np.sin(a)) for a in ang], closed=True, fc="white", ec=ec,
                         lw=1.3, joinstyle="round", zorder=8))
    R1, R2 = r * .58, r * .18; pts = []
    for k in range(8):
        a = np.pi / 2 + k * np.pi / 4; rr = R1 if k % 2 == 0 else R2
        pts.append((cx + rr * np.cos(a), cy + rr * np.sin(a)))
    ax.add_patch(Polygon(pts, closed=True, fc=ec, ec=ec, lw=.3, zorder=9))


# ================================================================ layout
rbox(1, 1, 239, 250, ec=DOT, lw=1.4, ls=(0, (.01, 1.7)), r=9, cap="round", z=0)

HR1, HR2 = 86, 84.4          # row heights (row 2 loses 1.6 at the top to clear the band)
BX, BW = 154, 79             # predicted-interest box


def draw_row(Ttop, kind, HR):
    B = Ttop - HR; cy = Ttop - 45.5
    rbox(6, B, 229, HR, fc="white", ec=INK, lw=.75, ls=DASH_ROW, r=7, z=1)
    if kind == 1:
        rich(12, Ttop - 8, [("Original history", dict(fontsize=7.4, fontweight="bold", color=BROWN))])
        rich(12, Ttop - 16.2, [("the LLM predicts ", dict(fontsize=6.9, color=ORANGE)),
                               ("Sports Watch", dict(fontsize=6.9, fontweight="bold", color=CRIM))])
    else:
        rich(12, Ttop - 8, [("Direct smartwatch evidence removed", dict(fontsize=7.4, fontweight="bold", color=BROWN))])
        rich(12, Ttop - 16.2, [("Sports Watch", dict(fontsize=6.9, fontweight="bold", color=CRIM)),
                               (" still appears", dict(fontsize=6.9, color=ORANGE))])
    # history cards: 2x2 shoe searches + 2 direct-evidence searches
    yA, yB = Ttop - 36, Ttop - 55
    for (x, y) in [(11, yA), (30.5, yA), (11, yB), (30.5, yB)]:
        card(x, y - 8, "shoe", "#DDE3EE")
    for (k, y) in [("band", yA), ("watch", yB)]:
        if kind == 2:
            card(55, y - 8, k, "#EDEDED", a=.45); red_x(63, y, 5.6, seed=int(y))
        else:
            card(55, y - 8, k, PINK)
    T(28.7, Ttop - 25.2, "running shoes", 6.2, GRAYT)
    T(63, Ttop - 25.2, "direct", 6.2, CRIM, "bold")
    # LLM
    line_arrow((74, cy), (88, cy), lw=.9, size=3.8)
    llm_icon(98.5, cy)
    rbox(110, cy - 9.5, 31, 19, fc=BLUEC, ec="none", r=5, z=4)
    T(125.5, cy - .2, "LLM", 8.2, INK, "bold")
    line_arrow((143, cy), (152.5, cy), lw=.9, size=3.8)
    # predicted interests
    chips = ([("Sports Watch", None), ("Sports Nutrition", PEACH), ("Recovery Gear", BLUEC)] if kind == 1 else
             [("Sports Watch", None), ("Sports Nutrition", PEACH), ("Sports Apparel", GREEN), ("Sports Backpack", LILAC)])
    n = len(chips); by = B + 2.5; bh = 8 + n * 12.5 + (n - 1) * 2.5
    rbox(BX, by, BW, bh, fc="white", ec="#777", lw=.8, ls=DASH_INNER, r=5, z=2)
    ccx = BX + BW / 2
    for k, (name, fc) in enumerate(chips):
        cyk = by + 4 + 6.25 + k * 15
        rbox(ccx - 35.5, cyk - 6.25, 71, 12.5, fc=YEL if fc is None else fc, ec="none", r=3.8, z=5)
        if fc is None:
            watch(ccx - 28.5, cyk + .2, 3.1, col="#D9577A")
            T(ccx + 4, cyk - .2, name, 6.8, CRIM, "bold")
            ring(ccx - 37.1, cyk - 7.85, 74.2, 15.7, 5.0, CRIM, 1.0)      # clean ring, 1.6pt outside the chip
            tgt_y = cyk
        else:
            T(ccx, cyk - .2, name, 6.6)
    # generic-prior shortcut: bypasses the evidence, lands on the target
    x0, y0, yp = 28.7, yB - 8 - 1.8, tgt_y
    verts = [(x0, y0), (x0, yp), (x0 + 12, yp), (BX + 4.5, yp)]
    ax.add_patch(PathPatch(Path(verts, [Path.MOVETO, Path.CURVE3, Path.CURVE3, Path.LINETO]), fc="none", ec=CRIM, lw=1.2,
                           ls=(0, (3, 2)), zorder=6, capstyle="round"))
    head_at((BX + 7.5, yp), (1, 0), CRIM, 3.8, 7)
    bulb(80, yp + 7.2, 3.2)
    T(86.5, yp + 7.2, "generic runner prior", 6.3, CRIM, ha="left")


T1, T2 = 248, 150
draw_row(T1, 1, HR1); draw_row(T2, 2, HR2)
# "remove evidence" band, centred with ~2.3pt of air to both row frames
rbox(22, 152.3, 198, 7.4, fc="#FDEBEC", ec=CRIM, lw=.7, r=4.2, z=8)   # 1.6pt visible air to both row frames
scissors(34, 156.0, 2.9)
T(129, 156.0, "remove direct evidence  ·  same LLM  ·  greedy decoding", 6.0, CRIM, z=12)

# ---------------------------------------------------------------- diagnosis strip
rbox(6, 4, 229, 56, fc="#EEF3FA", ec="#9DB3D6", lw=.8, r=6, z=1)
rbox(10, 45.5, 62, 10.6, fc=YEL, ec="none", r=4, z=5)
watch(18, 50.8, 3.1); T(45, 50.8, "Sports Watch", 6.6, CRIM, "bold")
ring(8.9, 44.4, 64.2, 12.8, 4.6, CRIM, 1.0)          # 1.1pt outside the chip -> clears the panel edge
T(78, 50.8, "support", 6.2, GRAYT, ha="left")

base = 16.5; bw_ = 17; cols = [23, 58, 93]; h1 = 25.5
ax.plot([10, 104], [base, base], color="#888", lw=.7, zorder=4)
rbox(cols[0] - bw_ / 2, base, bw_, h1, fc="#8FB0DE", ec=INK, lw=.5, r=1.6, z=5)
rbox(cols[1] - bw_ / 2, base, bw_, h1 - 2.4, fc="#8FB0DE", ec=INK, lw=.5, r=1.6, z=5)
ax.add_patch(Rectangle((cols[1] - bw_ / 2, base + h1 - 2.4), bw_, 2.4, fc="white", ec=CRIM, lw=.4, hatch="//////", zorder=6))
rbox(cols[2] - bw_ / 2, base, bw_, 8.5, fc="none", ec="#888", lw=.7, ls=(0, (2, 1.5)), r=1.6, z=5)
ax.plot([12, 104], [base + h1, base + h1], color="#9AA", lw=.5, ls=(0, (1.5, 1.5)), zorder=3)
line_arrow((cols[2], base + h1 - 1), (cols[2], base + 11.5), color="#999", lw=.7, ls=(0, (2, 1.5)), size=3.0, z=6)
for cx_, lab in zip(cols, ["original", "removed", "if grounded"]):
    T(cx_, 10.4, lab, 6.2, GRAYT)


def issue(y, h, icon, title, sub_lines, ty):
    rbox(114, y, 117, h, fc="#FBE3E6", ec=CRIM, lw=.8, r=4.5, z=4)
    icon(122.5, y + h - 7.6)
    T(130, ty, title, 6.8, CRIM, "bold", ha="left")
    for i, ln in enumerate(sub_lines):
        T(119, ty - 7.4 - i * 6.6, ln, 6.1, INK, ha="left")


issue(32.6, 24.4, lambda x, y: bulb(x, y, 3.3), "Prior shortcut",
      ["plausible from a generic runner", "prior, not this user's evidence"], 51.4)
issue(6.2, 24.0, lambda x, y: flatline(x, y, 4.6), "Evidence insensitivity",
      ["score barely moves once direct", "evidence is removed"], 24.6)

fig.savefig("fig1_motivation_1col.pdf")
fig.savefig("fig1_motivation_1col.png", dpi=600)
print("done")
