"""Figure 1 candidate, plan A v2.  Same claim, same palette; the picture itself now carries the argument.

What the eye should see with all text covered:
  * a SID tree; the TARGET path (green) and the STUDENT's rollout (orange) split at L1
  * on the student's own nodes the teacher's distribution is drawn as a small bar chart; the part the student
    already covers is solid, the tail it does not cover is hatched  -> leak 2 (absorption)
  * on the target's deep nodes (L2, L3) the node is dashed/empty and the teacher bars have nowhere to land
    -> leak 1 (reachability)
Numbers used are the paper's own: 100% -> 4.70% -> 0.36%.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle, Polygon, Rectangle

SERIF = ["Times New Roman", "Libertine", "Nimbus Roman No9 L", "DejaVu Serif"]
plt.rcParams.update({"font.family": SERIF, "pdf.fonttype": 42,
                     "mathtext.fontset": "stix", "hatch.linewidth": .5})

INK, GREY, LGREY = "#1F2937", "#6B7280", "#D9D9D9"
BLUE, ORANGE, GREEN, RED = "#3157D5", "#F28E2B", "#228833", "#CC6677"
TINT = dict(blue="#EAF0FB", orange="#FDF1E3", green="#E8F3EA", red="#F8E7EA")

W, H = 504, 236
fig = plt.figure(figsize=(W / 72, H / 72), dpi=300)
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")
R = fig.canvas.get_renderer()


def T(x, y, s, size=8, color=INK, weight="normal", ha="center", style="normal", z=10, **kw):
    return ax.text(x, y, s, fontsize=size, color=color, fontweight=weight, ha=ha, va="center", fontstyle=style, zorder=z, **kw)


def rbox(x, y, w, h, fc="none", ec=LGREY, lw=.8, ls="-", r=4, z=1):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}", fc=fc, ec=ec, lw=lw, ls=ls, zorder=z))


def head(tip, d, color=INK, size=4.2, z=7):
    d = np.array(d, float); d /= np.linalg.norm(d); n = np.array([-d[1], d[0]]); b = np.array(tip) - d * size
    ax.add_patch(Polygon([tip, b + n * size * .45, b - n * size * .45], closed=True, fc=color, ec=color, lw=.3, zorder=z))


def arrow(p0, p1, color=INK, lw=.9, ls="-", size=4.2, z=6):
    p0, p1 = np.array(p0, float), np.array(p1, float); u = (p1 - p0) / np.linalg.norm(p1 - p0)
    e = p1 - u * size * .8
    ax.plot([p0[0], e[0]], [p0[1], e[1]], color=color, lw=lw, ls=ls, solid_capstyle="round", zorder=z)
    head(p1, u, color, size, z)


def tw(s, size, weight="normal"):
    t = ax.text(0, 0, s, fontsize=size, fontweight=weight); w = t.get_window_extent(R).width / (fig.dpi / 72); t.remove(); return w


def fit(x, y, s, maxw, size, **kw):
    while tw(s, size, kw.get("weight", "normal")) > maxw and size > 6.4: size -= .1
    assert tw(s, size, kw.get("weight", "normal")) <= maxw + .5, (s, size)
    return T(x, y, s, size, **kw)


def node(x, y, label, kind, r=8):
    if kind == "target":
        ax.add_patch(Circle((x, y), r, fc="white", ec=GREEN, lw=1.4, zorder=5))
    elif kind == "missed":
        ax.add_patch(Circle((x, y), r, fc="#FAFAFA", ec=GREEN, lw=1.1, ls=(0, (2.2, 1.8)), zorder=5))
    elif kind == "student":
        ax.add_patch(Circle((x, y), r, fc="white", ec=ORANGE, lw=1.4, zorder=5))
    else:
        ax.add_patch(Circle((x, y), r, fc="white", ec="#B8BEC6", lw=.8, zorder=5))
    T(x, y - .3, label, 8, INK if kind != "missed" else GREY, z=6)


def teacher_bars(cx, cy, covered, tail, solid_color=BLUE, k=1.25):
    """teacher distribution at a node: 5 bars; `covered` = heights the student already matches, `tail` = the rest"""
    xs = cx + np.array([-10, -5, 0, 5, 10]); base = cy
    for x, c, t in zip(xs, covered, tail):
        c, t = c * k, t * k
        if c > 0: ax.add_patch(Rectangle((x - 2.1, base), 4.2, c, fc=solid_color, ec="none", zorder=4))
        if t > 0: ax.add_patch(Rectangle((x - 2.1, base + c), 4.2, t, fc="white", ec=solid_color, lw=.6, hatch="//////", zorder=4))


# ================================================================== frame + title
rbox(2, 2, 500, 232, ec=LGREY, lw=.9, r=6)
T(14, 221, "Why a stronger teacher can yield a weaker student", 10, INK, "bold", ha="left")
T(14, 210, "Teacher knowledge must pass two gates on its way into the student; both leak.", 7.8, GREY, ha="left")

# ================================================================== left: teacher / right: student
rbox(10, 112, 64, 76, fc=TINT["blue"], ec=BLUE, lw=.9, r=5)
T(42, 177, "Teacher", 9.4, BLUE, "bold"); T(42, 166, "0.55B", 8, GREY)
fit(42, 152, "knows more at", 56, 7.6); fit(42, 142, "deep decisions", 56, 7.6)
fit(42, 128, "+0.96 pp HR@50", 56, 7.6, color=BLUE, weight="bold"); fit(42, 119, "vs 0.13B teacher", 56, 6.6, color=GREY)
rbox(430, 112, 64, 76, fc=TINT["orange"], ec=ORANGE, lw=.9, r=5)
T(462, 177, "Student", 9.4, ORANGE, "bold"); T(462, 166, "0.13B", 8, GREY)
fit(462, 152, "learns only what", 56, 7.6); fit(462, 142, "enters its updates", 56, 7.6)
fit(462, 128, "\u22120.89 pp HR@50", 56, 7.6, color=ORANGE, weight="bold"); fit(462, 119, "vs 0.13B-teacher peer", 56, 6.6, color=GREY)

# ================================================================== centre: the tree
rbox(100, 66, 304, 134, fc="white", ec=LGREY, lw=.9, r=5)
for yy, lab in [(160, "L1"), (124, "L2"), (88, "L3")]:
    T(112, yy, lab, 7.8, GREY)
    ax.plot([122, 394], [yy - 18, yy - 18], color="#F1F2F4", lw=.6, zorder=0)
X_T, X_S, X_M = 188, 322, 255        # target column, student column, shared L1 node
Y = {1: 160, 2: 124, 3: 88}
# user -> y1 is shared by the target path and the student rollout (the paper's own Figure 3)
ROOT = (X_M, 190)
ax.add_patch(Circle(ROOT, 3, fc=GREY, ec="none", zorder=5)); T(ROOT[0] + 7, ROOT[1], "user", 7.2, GREY, ha="left", style="italic")
ax.plot([ROOT[0], X_M], [ROOT[1] - 3, Y[1] + 8], color="#9AA1AA", lw=1.0, zorder=2)
node(X_M, Y[1], "y\u2081", "other")
# target path after y1: missed (dashed green)
ax.plot([X_M - 4, X_T + 3], [Y[1] - 7.4, Y[2] + 7.4], color=GREEN, lw=1.2, ls=(0, (2.4, 2.0)), zorder=2)
ax.plot([X_T, X_T], [Y[2] - 8, Y[3] + 8], color=GREEN, lw=1.2, ls=(0, (2.4, 2.0)), zorder=2)
node(X_T, Y[2], "y\u2082", "missed"); node(X_T, Y[3], "y\u2083", "missed")
# student rollout after y1: visited (solid orange)
ax.plot([X_M + 4, X_S - 3], [Y[1] - 7.4, Y[2] + 7.4], color=ORANGE, lw=1.4, zorder=2)
ax.plot([X_S, X_S], [Y[2] - 8, Y[3] + 8], color=ORANGE, lw=1.4, zorder=2)
node(X_S, Y[2], "\u0177\u2082", "student"); node(X_S, Y[3], "\u0177\u2083", "student")
T(X_M, Y[2] - 6, "first divergence", 7.4, RED, style="italic")
T(X_M, Y[2] - 16, "(at the 2nd token)", 6.8, RED, style="italic")
# teacher distribution beside every state the student visits (covered solid, uncovered tail hatched) -- SCHEMATIC
for (cx, y, cov, tail) in [(X_M + 40, Y[1], [6, 10, 4, 2, 1], [0, 0, 0, 1, 1]),
                           (X_S + 40, Y[2], [4, 7, 3, 1, 0], [1, 2, 4, 5, 3]),
                           (X_S + 40, Y[3], [3, 5, 2, 0, 0], [1, 3, 6, 6, 4])]:
    teacher_bars(cx, y - 8, cov, tail)
# on the target's deep nodes the teacher has the knowledge but nothing queries it
for y in (Y[2], Y[3]):
    teacher_bars(X_T - 42, y - 8, [0, 0, 0, 0, 0], [3, 8, 11, 4, 2], solid_color=BLUE)
    T(X_T - 42, y - 14.5, "unqueried", 6.6, GREY, style="italic")
# queries from teacher
arrow((76, 150), (99, 150), color=BLUE, lw=1.0)
arrow((405, 150), (428, 150), color=ORANGE, lw=1.0)
T(87.5, 158, "queries", 6.6, GREY, style="italic")
T(416.5, 158, "updates", 6.6, GREY, style="italic")
# legend inside the tree frame
ax.add_patch(Rectangle((110, 186), 6, 6, fc=BLUE, ec="none", zorder=5)); T(120, 189, "teacher mass absorbed", 6.8, GREY, ha="left")
ax.add_patch(Rectangle((110, 176), 6, 6, fc="white", ec=BLUE, lw=.6, hatch="//////", zorder=5)); T(120, 179, "teacher mass left behind", 6.8, GREY, ha="left")
T(110, 169, "bars are schematic", 6.6, GREY, ha="left", style="italic")

# gate markers: tie the numbered boxes to the picture
def tag(x, y, n):
    ax.add_patch(Circle((x, y), 5.4, fc=RED, ec="white", lw=.8, zorder=9)); T(x, y - .2, n, 7.6, "white", "bold", z=10)
tag(X_T + 19, Y[2] + 11, "1")        # next to the missed deep node
tag(X_S + 40, Y[2] + 17, "2")        # above the partially absorbed bars

# ================================================================== bottom: gates and repairs
def gate(x0, num, title, line1, line2, fix, fixsub):
    rbox(x0, 8, 244, 52, fc="white", ec=RED, lw=.9, r=5)
    ax.add_patch(Circle((x0 + 12, 49), 5.4, fc=RED, ec="none", zorder=5)); T(x0 + 12, 48.8, num, 7.6, "white", "bold")
    fit(x0 + 22, 49, title, 214, 8.6, color=RED, weight="bold", ha="left")
    fit(x0 + 10, 38, line1, 226, 7.4, ha="left")
    fit(x0 + 10, 29.5, line2, 226, 7.4, color=GREY, ha="left", style="italic")
    ax.add_patch(FancyBboxPatch((x0 + 8, 11), 228, 12, boxstyle="round,pad=0,rounding_size=3", fc=TINT["green"], ec=GREEN, lw=.9, zorder=4))
    w1 = tw(fix, 7.8, "bold")
    T(x0 + 14, 17, fix, 7.8, GREEN, "bold", ha="left")
    fit(x0 + 14 + w1 + 6, 17, fixsub, 228 - 12 - w1 - 6, 7.2, ha="left")


gate(6, "1", "State reachability", "deep target prefixes are rarely on the student's rollout",
     "target-prefix reachability  100% → 4.70% → 0.36%", "Target anchor", "queries the teacher there")
gate(254, "2", "Distribution absorption", "at visited states, reverse KL leaves the tail unabsorbed",
     "teacher-only mass grows with depth", "Forward KL", "over the full vocabulary")

def overlaps(pad=.5):
    inv = ax.transData.inverted(); bx = []
    for t in ax.texts:
        bb = t.get_window_extent(R); (x0, y0), (x1, y1) = inv.transform((bb.x0, bb.y0)), inv.transform((bb.x1, bb.y1)); bx.append((t.get_text(), x0, y0, x1, y1))
    out = []
    for i in range(len(bx)):
        for j in range(i + 1, len(bx)):
            a, b = bx[i], bx[j]
            if a[1] < b[3] - pad and b[1] < a[3] - pad and a[2] < b[4] - pad and b[2] < a[4] - pad: out.append((a[0], b[0]))
    return out
bad = overlaps(); print("text overlaps:", bad)
fig.savefig("fig1_planA_v1.pdf")
fig.savefig("fig1_planA_v1.png", dpi=300)
print("saved")
