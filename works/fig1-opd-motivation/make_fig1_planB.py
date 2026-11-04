"""Figure 1 plan B: the claim first (ranking flips), the reason second (two leaky gates).

GLANCE TEST: cover all text. Left: two bar groups, the orange bar is tallest in the first and shortest in the
second -> "ranking flips". Right: a pipe that narrows at two red gates, drops falling out -> "knowledge leaks twice".

Numbers are the paper's own: teacher +0.96, student -0.893 (macro L3 HR@50, 13k updates), reachability
100% -> 4.70% -> 0.36%, teacher-only mass 18.6% at L3, HR@50 7.770% -> 9.572% (+23.2%).
Bar heights and the distribution bars are schematic and labelled as such.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "skills", "figure-design", "scripts"))
from figkit import *

W, H = 504, 252
f = Fig(W, H); ax = f.ax
f.dotted_frame(1, 1, 502, 250)
BAR_B, BAR_O = "#8FB0DE", "#F3A867"          # blue = 0.13B, orange = 0.55B (same coding as the paper's Figure 1)

f.box(6, 8, 194, 238, fc="white", ec=INK, lw=.75, ls=DASH, r=7, z=1)
f.box(206, 8, 292, 238, fc="white", ec=INK, lw=.75, ls=DASH, r=7, z=1)

# ================================================================== LEFT: the surprise
f.rich(13, 236, [("Stronger teacher, weaker student", dict(size=7.6, color=BROWN, weight="bold"))])
f.rich(13, 227.4, [("same student, data and update budget", dict(size=6.6, color=ORANGE))])

base, bw = 92, 20
G1B, G1O, G2B, G2O = 42, 66, 128, 152
ax.plot([30, 164], [base, base], color="#888", lw=.7, zorder=4)


def bar(cx, h, col):
    f.box(cx - bw / 2, base, bw, h, fc=col, ec=INK, lw=.6, r=2, z=5)


bar(G1B, 64, BAR_B); bar(G1O, 82, BAR_O); bar(G2B, 64, BAR_B); bar(G2O, 46, BAR_O)
ax.plot([32, 76], [base + 82] * 2, color="#999", lw=.6, ls=(0, (2, 1.5)), zorder=4)
ax.plot([118, 162], [base + 64] * 2, color="#999", lw=.6, ls=(0, (2, 1.5)), zorder=4)
f.text(G1O, base + 89, "+0.96", 7.2, GREENT, "bold")
f.text(G2O, base + 53, "−0.89", 7.2, CRIM, "bold")
f.text(54, 203, "teacher alone", 6.8, GRAYT)
f.text(140, 203, "student after distillation", 6.8, GRAYT)
f.text(97, 167, "ranking", 6.6, CRIM, "bold"); f.text(97, 159, "flips", 6.6, CRIM, "bold")
f.arrow((84, 150), (110, 150), color=CRIM, lw=1.1)
for cx in (G1B, G2B):
    f.icon("model", cx, 82, 3.2); f.text(cx, 70, "0.13B", 6.4, GRAYT)
for cx in (G1O, G2O):
    f.icon("model", cx, 82, 5.2); f.text(cx, 70, "0.55B", 6.4, GRAYT)
f.text(103, 57, "bars schematic  ·  gaps are measured", 6.0, GRAYT)

f.box(12, 12, 182, 32, fc=PASTEL["green"], ec=GREENT, lw=.8, r=5, z=3)
f.text(103, 37.5, "Both fixes together", 6.8, GREENT, "bold")
f.text(40, 21.5, "7.770%", 7.0, INK)
f.arrow((58, 21.5), (80, 21.5), color=GREENT, lw=1.0)
f.text(104, 21.5, "9.572%", 7.4, GREENT, "bold")
f.text(152, 21.5, "+23.2% HR@50", 6.4, GRAYT)

f.arrow((172, 118), (206, 118), color=CRIM, lw=1.2, size=4.0, z=12)
f.box(173, 124, 30, 12, fc="white", ec=CRIM, lw=.8, r=5, z=12)
f.text(188, 130, "why?", 6.8, CRIM, "bold", z=13)

# ================================================================== RIGHT: the reason
f.rich(213, 236, [("Why: teacher knowledge leaks at two gates", dict(size=7.6, color=BROWN, weight="bold"))])
f.rich(213, 227.4, [("knowledge that never reaches an update is lost", dict(size=6.6, color=ORANGE))])

G1X, G2X, CY = 279, 425, 193
pipe_top = [(236, 210), (274, 210), (284, 205), (420, 205), (430, 200), (468, 200)]
pipe_bot = [(x, 2 * CY - y) for x, y in pipe_top][::-1]
ax.add_patch(Polygon(pipe_top + pipe_bot, closed=True, fc=PASTEL["blue"], ec=BLUEI, lw=.9, zorder=3))
for yy in (184, 193, 202):
    for xx in np.arange(243, 270, 6.4):
        ax.add_patch(Circle((xx, yy), 1.7, fc=BLUEI, ec="none", zorder=4))
for yy in (189.5, 196.5):
    for xx in np.arange(294, 416, 17):
        ax.add_patch(Circle((xx, yy), 1.7, fc=BLUEI, ec="none", zorder=4))
for xx in (440, 452, 462):
    ax.add_patch(Circle((xx, CY), 1.7, fc=BLUEI, ec="none", zorder=4))
for g, n in ((G1X, "1"), (G2X, "2")):
    f.box(g - 5, 168, 10, 50, fc=PASTEL["rose"], ec=CRIM, lw=.9, r=3, z=8)
    f.text(g, CY, n, 6.4, CRIM, "bold", z=9)
    for dx, dy in ((-4, 163), (3, 159), (-2, 155.5)):
        ax.add_patch(Circle((g + dx, dy), 1.9, fc="white", ec=BLUEI, lw=.7, ls=(0, (1.4, 1.1)), zorder=6))
f.icon("model", 222, CY, 5.6); f.text(222, 177.5, "teacher", 6.0, GRAYT)
f.icon("model", 484, CY, 3.6); f.text(484, 180, "student", 6.0, GRAYT)
f.arrow((468, CY), (477, CY), color=INK, lw=.9, size=3.2)


def card(x, num, title):
    f.box(x, 66, 134, 86, fc="#FFF7F7", ec=CRIM, lw=.8, r=5, z=2)
    ax.add_patch(Circle((x + 11, 144), 5, fc=CRIM, ec="none", zorder=5))
    f.text(x + 11, 143.8, num, 6.4, "white", "bold", z=6)
    f.text(x + 20, 144, title, 6.8, CRIM, "bold", ha="left")


card(212, "1", "State never visited")
card(358, "2", "Mass not absorbed")

# ---- card 1: the prefix tree (target path vs student rollout)
X0, XT, XS = 279, 252, 306
YL = {1: 122, 2: 104, 3: 86}
NR = 4.8


def link(p, q, color, ls="-", lw=1.3):
    p, q = np.array(p, float), np.array(q, float); u = (q - p) / np.linalg.norm(q - p)
    a, b = p + u * NR, q - u * NR
    ax.plot([a[0], b[0]], [a[1], b[1]], color=color, lw=lw, ls=ls, zorder=2, solid_capstyle="round")


ax.add_patch(Circle((X0, 134), 2.2, fc=GRAYT, ec="none", zorder=5))
ax.plot([X0, X0], [132, YL[1] + NR], color="#9AA1AA", lw=.9, zorder=2)
link((X0, YL[1]), (XT, YL[2]), GREENT, (0, (2.4, 1.9))); link((XT, YL[2]), (XT, YL[3]), GREENT, (0, (2.4, 1.9)))
link((X0, YL[1]), (XS, YL[2]), ORANGE, "-", 1.5); link((XS, YL[2]), (XS, YL[3]), ORANGE, "-", 1.5)
ax.add_patch(Circle((X0, YL[1]), NR, fc="white", ec=GRAYT, lw=1.1, zorder=5))
for lvl in (2, 3):
    ax.add_patch(Circle((XT, YL[lvl]), NR, fc="#FAFAFA", ec=GREENT, lw=1.1, ls=(0, (2.2, 1.7)), zorder=5))
    ax.add_patch(Circle((XS, YL[lvl]), NR, fc="white", ec=ORANGE, lw=1.5, zorder=5))
for lvl, s in ((1, "100%"), (2, "4.70%"), (3, "0.36%")):
    x = 272 if lvl == 1 else 244
    f.text(x, YL[lvl], s, 6.2, GREENT, "bold", ha="right")
    f.text(340, YL[lvl], "L%d" % lvl, 6.0, GRAYT, ha="right")
f.text(XT, 76.5, "target path", 6.0, GREENT, "bold")
f.text(XS, 76.5, "student rollout", 6.0, ORANGE, "bold")

# ---- card 2: teacher distribution at a visited state (solid = absorbed, hatched = tail left behind)
xs = 381.25 + 12.5 * np.arange(8)
heights = [30, 22, 15, 9, 12, 10, 8, 6]
for i, (x, h) in enumerate(zip(xs, heights)):
    if i < 4:
        ax.add_patch(Rectangle((x - 4.25, 98), 8.5, h, fc=BAR_B, ec=INK, lw=.5, zorder=4))
    else:
        ax.add_patch(Rectangle((x - 4.25, 98), 8.5, h, fc="white", ec=BLUEI, lw=.6, hatch="//////", zorder=4))
ax.plot([xs[3] + 6.25] * 2, [93, 134], color="#999", lw=.6, ls=(0, (2, 1.5)), zorder=3)
ax.plot([xs[4] - 4.5, xs[4] - 4.5, xs[7] + 4.5, xs[7] + 4.5], [114, 117, 117, 114], color=CRIM, lw=.9, zorder=4)
f.text((xs[4] + xs[7]) / 2, 124, "missed", 6.4, CRIM, "bold")
f.text((xs[0] + xs[3]) / 2, 88, "inside top-k", 6.0, GRAYT)
f.text((xs[4] + xs[7]) / 2 + 3, 88, "teacher-only tail", 6.0, GRAYT)
f.text(425, 75, "teacher-only mass: 18.6% at L3", 6.0, GRAYT)

# ---- the two repairs
for x, name, l1, l2 in ((212, "Target anchor", "queries the teacher on prefixes", "omitted after the divergence"),
                        (358, "Forward KL", "matches the full vocabulary,", "not just the student's top-k")):
    f.box(x, 12, 134, 44, fc=PASTEL["green"], ec=GREENT, lw=.9, r=5, z=3)
    f.icon("check", x + 12, 45.5, 3.4)
    f.text(x + 22, 45.5, name, 7.0, GREENT, "bold", ha="left")
    f.text(x + 8, 33, l1, 6.2, INK, ha="left"); f.text(x + 8, 24.5, l2, 6.2, INK, ha="left")
    f.arrow((x + 67, 65.5), (x + 67, 57.5), color=GREENT, lw=1.0, size=3.2)

f.check()
f.save("fig1_planB_v1")
print("saved")
