"""Regenerate bcopd_cartoon.pdf from scratch as TikZ/XeLaTeX source.

All coordinates are in pt, TOP-ORIGIN (y down), measured from the original PDF with
pdfstream.py / paints.py. The TikZ picture uses x=1pt, y=-1pt so those numbers are used verbatim.

  python3 gen_bcopd.py out.tex          # then: xelatex out.tex

Reused from the original (not re-derived): the FontAwesome glyph subset (assets/fonts/FAsub.ttf, cmap added)
and the outlines of the organic icons (people, flame, cap, hexagon) from icons.json.
Everything else (frames, boxes, arrows, text, tables, cylinder) is generated from numbers below.
"""
import sys
import re
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ICONS = json.load(open(os.path.join(HERE, 'icons.json')))
# the FontAwesome subset lives in <repo>/assets/fonts; also accept an old local fonts/ dir
FA_DIR = os.path.normpath(os.path.join(HERE, '..', '..', '..', 'assets', 'fonts'))
if not os.path.isdir(FA_DIR):
    FA_DIR = os.path.join(HERE, 'fonts')
assert os.path.isfile(os.path.join(FA_DIR, 'FAsub.ttf')), 'FAsub.ttf not found in ' + FA_DIR
W, H = 504.87, 258.44

out = []
colors = {}


def col(rgb):
    name = 'c%02x%02x%02x' % tuple(int(round(v * 255)) for v in rgb)
    if name not in colors:
        colors[name] = rgb
    return name


def E(s):
    # PDF user units are bp (1/72in); TeX pt is 1/72.27in. Emit every length in bp.
    out.append(re.sub(r'(?<=[\d.])pt\b', 'bp', s))


def f(v):
    return ('%.3f' % v).rstrip('0').rstrip('.')


# ---------------------------------------------------------------- primitives
def rrect(x0, y0, x1, y1, r, fill, stroke=None, lw=0.4):
    st = 'fill=%s' % col(fill)
    if stroke:
        st += ',draw=%s,line width=%spt' % (col(stroke), f(lw))
    E(r'\path[%s,rounded corners=%spt] (%s,%s) rectangle (%s,%s);' % (st, f(r), f(x0), f(y0), f(x1), f(y1)))


def frame_dashed(x0, y0, x1, y1, r, lw):
    E(r'\draw[line width=%spt,dash pattern=on 3.387pt off 2.391pt,rounded corners=%spt] (%s,%s) rectangle (%s,%s);'
      % (f(lw), f(r), f(x0), f(y0), f(x1), f(y1)))


def frame_dotted(x0, y0, x1, y1, r):
    E(r'\draw[%s,line width=1.146pt,line cap=round,dash pattern=on 0pt off 2.291pt,rounded corners=%spt] (%s,%s) rectangle (%s,%s);'
      % (col((0.227, 0.357, 0.627)), f(r), f(x0), f(y0), f(x1), f(y1)))


def text(x, y, s, size=5.88, color=(0, 0, 0), bold=False):
    # math in the original is Comic Sans letters + upright Greek; subscripts like BC/SFT/valid are Comic text
    s = s.replace(r'\varphi', r'\phi').replace(r'\mathrm{', r'\text{')
    b = r'\bfseries ' if bold else ''
    E(r'\node[inner sep=0pt,outer sep=0pt,anchor=base west,text=%s] at (%s,%s) {\fontsize{%sbp}{%sbp}\selectfont %s%s};'
      % (col(color), f(x), f(y), f(size), f(size * 1.2), b, s))


def fa(x, y, code, size, color):
    E(r'\node[inner sep=0pt,outer sep=0pt,anchor=base west,text=%s] at (%s,%s) {\fontsize{%sbp}{%sbp}\FA\selectfont \char"%X};'
      % (col(color), f(x), f(y), f(size), f(size * 1.2), code))


HEAD_L, HEAD_B, HEAD_N, HEAD_W = 1.8834, 0.0, 1.2504, 0.7955


def head(tx, ty, dx, dy):
    nx, ny = -dy, dx
    P = [(tx, ty), (tx - HEAD_L * dx + HEAD_W * nx, ty - HEAD_L * dy + HEAD_W * ny),
         (tx - HEAD_N * dx, ty - HEAD_N * dy), (tx - HEAD_L * dx - HEAD_W * nx, ty - HEAD_L * dy - HEAD_W * ny)]
    E(r'\filldraw[black,line width=0.605pt,line join=miter] ' + ' -- '.join('(%s,%s)' % (f(a), f(b)) for a, b in P) + ' -- cycle;')


def arrow(pts, tip, d):
    """polyline through pts (line ends at pts[-1]) + arrowhead with tip at `tip`, direction d."""
    E(r'\draw[line width=0.697pt] ' + ' -- '.join('(%s,%s)' % (f(a), f(b)) for a, b in pts) + ';')
    head(tip[0], tip[1], d[0], d[1])


R, D, U = (1, 0), (0, 1), (0, -1)


def hline_arrow(x0, x1, tip, y):
    arrow([(x0, y), (x1, y)], (tip, y), R)


def path_from(name, dx=0.0, dy=0.0, color=None, stroke=None, lw=None):
    """draw an organic icon outline captured from the original (moved by dx,dy)."""
    ic = ICONS[name]
    cmds = []
    cur = None
    for op, pts in ic['recs']:
        pts = [(a + dx, b + dy) for a, b in pts]
        if op == 'm':
            cmds.append('(%s,%s)' % (f(pts[0][0]), f(pts[0][1])))
            cur = pts[0]
        elif op == 'l':
            cmds.append('-- (%s,%s)' % (f(pts[0][0]), f(pts[0][1])))
        elif op == 'c':
            cmds.append('.. controls (%s,%s) and (%s,%s) .. (%s,%s)' % tuple(f(v) for p in pts for v in p))
    fillc = col(color or ic['fill'])
    strokec = col(stroke or ic['stroke'])
    paint = ic['paint']
    path = ' '.join(cmds)
    if paint in ('f',):
        E(r'\fill[%s] %s -- cycle;' % (fillc, path))
    elif paint == 'S':
        E(r'\draw[%s,line width=%spt,line cap=%s,line join=%s] %s;' % (strokec, f(lw or ic['lw']), 'round' if ic['cap'] else 'butt', 'round' if ic['join'] else 'miter', path))
    else:
        E(r'\filldraw[fill=%s,draw=%s,line width=%spt,line join=%s] %s -- cycle;' % (fillc, strokec, f(lw or ic['lw']), 'round' if ic['join'] else 'miter', path))


def people(dx, dy):
    for n in ('p1b', 'p1h', 'p2b', 'p2h', 'p3b', 'p3h'):
        path_from(n, dx, dy)


def student_icon(dx, dy):
    """flame + hexagon + star + graduation cap (positions measured in panel (a); dx,dy shifts)."""
    for n in ('flame_o', 'flame_i', 'hex_blue', 'star_blue', 'cap_body', 'cap_top', 'tassel', 'bead'):
        path_from(n, dx, dy)


def purple_icon(x, y):
    """purple hexagon with white star; x,y = hexagon bbox top-left. Matches 9.8 x 11pt hexagons."""
    path_from('hex_purple2', x - 275.88, y - 85.33)
    path_from('star_white2', x - 275.88, y - 85.33)


# ---------------------------------------------------------------- colours
GRAY = (0.914, 0.914, 0.914)
YEL = (1.0, 0.941, 0.761)
PNK = (0.984, 0.863, 0.796)
BLU = (0.863, 0.91, 0.965)
GRN = (0.882, 0.937, 0.847)
LIL = (0.953, 0.882, 0.933)
ORG = (0.727, 0.349, 0.043)
RED = (0.753, 0.0, 0.0)
GRNT = (0.306, 0.498, 0.173)
ICOBLUE = (0.18, 0.392, 0.706)
SNOW = (0.302, 0.639, 0.91)
G4 = (0.4, 0.4, 0.4)
G45 = (0.45, 0.45, 0.45)
TILE_W, TILE_G, TILE_P = (1, 1, 1), (0.749, 0.765, 0.784), (0.949, 0.655, 0.714)

# ================================================================ panel frames
frame_dotted(1.57, 1.57, 106.45, 163.15, 8.97)
frame_dotted(112.12, 1.57, 404.09, 163.15, 8.97)
frame_dotted(409.76, 1.57, 503.31, 163.15, 8.97)
frame_dotted(1.57, 181.57, 503.31, 239.68, 8.97)

# ================================================================ (a) on-policy rollout
people(0, 0)
text(28.3, 14.5, r'User History $H_u$', 6.77)
frame_dashed(7.24, 22.83, 100.78, 72.44, 5.97, 0.747)
for i, (y0, c) in enumerate([(26.37, TILE_W), (34.03, TILE_G), (41.68, TILE_P), (49.33, TILE_W), (56.99, TILE_G), (64.64, TILE_P)]):
    if c != TILE_W:
        rrect(10.64, y0, 16.88, y0 + 5.96, 1.2, c)
    fa(11.26, 31.08 + i * 7.656 - (0 if i % 2 == 0 else 0.0), 0xF07A if i % 2 == 0 else 0xF002, 5.38, ICOBLUE)
for yb, s in [(30.8, 'running shoes'), (38.5, '“pasta recipe”'), (46.1, 'hiking socks'),
              (53.8, '“marathon plan”'), (61.4, 'phone case'), (69.1, '“trail map”')]:
    text(19.5, yb, s, 5.88)
fa(77.33, 31.29, 0xF07A, 5.88, ICOBLUE); text(84.5, 31.3, 'item', 5.88, (0.45, 0.45, 0.45))
fa(74.32, 38.48, 0xF002, 5.88, ICOBLUE); text(81.5, 38.5, 'query', 5.88, (0.45, 0.45, 0.45))
text(8.4, 81.5, 'expressed I', 5.88)
text(41.8, 81.5, r'$(H_u)$:', 5.88)
rrect(7.44, 82.90, 52.56, 94.29, 3.48, GRAY); text(10.4, 90.1, 'Running Shoes', 5.88)
rrect(55.63, 83.59, 87.97, 93.60, 3.48, GRAY); text(58.6, 90.8, 'Marathon', 5.88)
E(r'\draw[%s,line width=4.981pt] (54.01,95.96) -- (54.01,100.0);' % col((0.78, 0.78, 0.78)))
E(r'\filldraw[fill=%s,draw=%s,line width=1.494pt,line join=miter] (50.47,100.37) -- (57.55,100.37) -- (54.01,104.43) -- cycle;' % (col((0.78, 0.78, 0.78)), col((0.78, 0.78, 0.78))))
rrect(25.66, 107.16, 90.86, 122.75, 3.49, BLU)
text(40.8, 116.6, r'\textbf{Student} $p_\theta$', 6.77)
student_icon(0, 0)
text(12.1, 130.6, r'sample $G$ interest sets $S\subseteq C_u$', 5.88)
for bx, lab in [(9.51, '1'), (37.00, '2'), (74.70, 'G')]:
    frame_dashed(bx, 134.80, bx + 23.81, 157.48, 3.0, 0.598)
    x0 = bx + 3.11
    rrect(x0, 144.58, x0 + 17.58, 147.13, 1.0, PNK)
    rrect(x0, 148.55, x0 + 17.58, 151.10, 1.0, YEL)
    rrect(x0, 152.52, x0 + 17.58, 155.07, 1.0, BLU)
    text(bx + 6.0, 142.7, r'$S^{(%s)}$' % lab, 5.88)
text(62.0, 147.8, r'\makebox[3.27bp]{$\cdot$}\makebox[3.27bp]{$\cdot$}\makebox[3.27bp]{$\cdot$}', 6.97)

# ================================================================ (b) dual-path reward
# --- general path
frame_dashed(117.79, 7.24, 339.75, 44.09, 5.98, 0.747)
text(122.67, 15.74, r'\textbf{General Path}: is the whole set $S$ good?', 6.77, ORG)
fa(121.98, 26.63, 0xF2DC, 7.47, SNOW)
path_from('hex_purple', 0, 0)
path_from('star_white', 0, 0)
rrect(139.82, 24.00, 180.90, 36.40, 3.48, GRAY); text(142.8, 31.9, r'Teacher $q_\varphi$', 6.77)
arrow([(181.10, 30.20), (187.98, 30.20)], (189.38, 30.20), R)
for (x0, x1, c, tx, ty, s, y0, y1) in [(190.37, 219.91, YEL, 193.4, 32.4, 'Plausible', 25.19, 35.21),
                                      (223.14, 260.84, PNK, 226.1, 31.6, 'Prospective', 24.52, 35.88),
                                      (264.07, 292.08, BLU, 267.1, 32.3, 'Distinct', 25.23, 35.16),
                                      (295.31, 327.46, GRN, 298.3, 32.4, 'Grounded', 25.21, 35.19)]:
    rrect(x0, y0, x1, y1, 3.49, c); text(tx, ty, s, 5.88)
arrow([(327.66, 30.20), (351.37, 30.20)], (352.77, 30.20), R)
rrect(353.75, 24.03, 390.37, 36.37, 3.49, GRAY); text(356.7, 31.9, r'$V_\varphi(S,H_u)$', 6.77)
arrow([(372.06, 36.57), (372.06, 66.42)], (372.06, 67.82), D)

# --- behavior path
frame_dashed(117.79, 49.76, 339.75, 157.48, 5.98, 0.946)
fa(119.2, 58.32, 0xF02B, 7.97, (1.0, 0.425, 0.0))
text(128.34, 57.13, r'\textbf{Behavior Path (ours)}: is z grounded in its own evidence?', 6.77, RED)
E(r'\draw[%s,line width=0.329pt] (251.30,58.55) -- (273.46,58.55);' % col(RED))
text(123.2, 69.7, r'for each $z\in$', 5.88)
rrect(159.09, 62.48, 201.87, 73.89, 3.49, YEL); text(162.1, 69.7, 'Trail Running', 5.88, RED, bold=True)


def strip(x0, y0, size_fa, y_fa, pitch, tile=8.51, fa_x0=None, crosses=()):
    fills = [TILE_W, TILE_G, TILE_P, TILE_W, TILE_G, TILE_P]
    for k, c in enumerate(fills):
        xa = x0 + k * pitch
        E(r'\filldraw[fill=%s,draw=%s,line width=0.399pt,rounded corners=1.59pt] (%s,%s) rectangle (%s,%s);'
          % (col(c), col(G45), f(xa), f(y0), f(xa + tile), f(y0 + tile)))
    for k in range(6):
        fa((fa_x0 if fa_x0 is not None else x0 + 2.12) + k * pitch, y_fa, 0xF07A if k % 2 == 0 else 0xF002, 4.58, (0.3, 0.3, 0.3))
    for k in crosses:
        xa = x0 + k * pitch + 0.55
        s = 5.71
        E(r'\draw[%s,line width=0.847pt,line cap=round] (%s,%s) -- (%s,%s) (%s,%s) -- (%s,%s);'
          % (col(RED), f(xa), f(y0 + 0.54), f(xa + s), f(y0 + 0.54 + s), f(xa), f(y0 + 0.54 + s), f(xa + s), f(y0 + 0.54)))


strip(123.46, 79.52, 4.58, 85.25, 10.77, 8.51, 125.58, crosses=())
text(189.0, 85.4, r'$H_u$', 5.88, G4)
rrect(122.89, 91.43, 127.71, 96.25, 1.0, TILE_P); text(130.3, 95.2, r'target evidence $E_{u,z}$', 5.88)
rrect(122.89, 99.08, 127.71, 103.90, 1.0, TILE_G); text(130.3, 102.3, r'matched control $E^c_{u,z}$', 5.88)
rrect(122.24, 109.20, 200.80, 134.09, 3.49, GRAY)
text(125.2, 116.2, r'\textbf{matching rule}', 5.58)
text(125.2, 123.0, 'same count, type \\& source', 5.58)
text(125.2, 129.9, r'$\leq$', 5.98)
text(131.0, 129.9, r'90\hspace{0.926bp}d apart; unrelated to z', 5.58)
# branches
E(r'\draw[line width=0.697pt] (196.31,83.77) -- (204.25,83.77);')
arrow([(204.25, 83.77), (204.25, 74.42), (207.73, 74.42)], (209.13, 74.42), R)
arrow([(204.25, 83.77), (204.25, 122.04), (207.73, 122.04)], (209.13, 122.04), R)
strip(210.77, 71.02, 4.58, 75.89, 8.505, 6.80, 212.04, crosses=(1, 4))
strip(210.77, 118.64, 4.58, 123.52, 8.505, 6.80, 212.04, crosses=(2, 5))
text(208.3, 67.3, r'drop control $\Rightarrow$ $H^c$', 5.88)
text(208.3, 133.3, r'drop evidence $\Rightarrow$ $H^-$', 5.88)
arrow([(262.36, 74.42), (280.79, 74.42), (280.79, 80.17)], (280.79, 81.57), D)
arrow([(262.36, 122.04), (280.79, 122.04), (280.79, 116.29)], (280.79, 114.89), U)
rrect(263.78, 82.36, 297.79, 114.11, 3.49, GRAY)
fa(265.13, 88.43, 0xF2DC, 7.47, SNOW)
purple_icon(275.88, 85.33)
text(265.6, 104.2, r'Teacher $v_\varphi$', 5.88)
text(271.4, 111.2, 'shared', 5.88, G4)
hline_arrow(297.79, 300.14, 301.54, 98.23)
# balance
E(r'\draw[%s,line width=1.096pt,line cap=round] (303.75,101.07) -- (333.23,96.53);' % col((0.25, 0.25, 0.25)))
for (x0, y0) in [(303.46, 96.25), (327.84, 91.71)]:
    E(r'\filldraw[fill=white,draw=%s,line width=0.399pt,rounded corners=0.8pt] (%s,%s) rectangle (%s,%s);' % (col((0.3, 0.3, 0.3)), f(x0), f(y0 + 4.25), f(x0 + 5.67), f(y0)))
E(r'\fill[%s,rounded corners=0.26pt] (315.19,105.04) -- (321.78,105.04) -- (318.485,98.99) -- cycle;' % col((0.385, 0.544, 0.779)))
text(302.7, 87.2, r'$H^c$', 5.88)
text(299.6, 94.2, '0.82', 5.88, bold=True)
text(325.5, 82.4, r'$H^-$', 5.88)
text(324.0, 89.4, '0.31', 5.88, bold=True)
text(305.9, 110.9, r'$B_\varphi(z,H_u)$', 5.88)
text(303.7, 118.5, '= +0.51', 5.88, GRNT, bold=True)
fa(328.51, 118.46, 0xF00C, 5.88, GRNT)
hline_arrow(335.49, 340.99, 342.40, 98.23)
# formulas
text(128.4, 147.2, r'$B_\varphi(z,H_u)=v_\varphi(z,H^c)-v_\varphi(z,H^-)$,', 5.88)
text(235.47, 147.2, r'$B_\varphi(S,H_u)=\mathrm{mean}_{z\in S_{\mathrm{valid}}}\,B_\varphi(z,H_u)$', 5.88)
# reward
rrect(343.38, 68.81, 400.74, 119.72, 3.49, YEL)
text(360.2, 76.7, r'\textbf{Reward}', 6.77)
text(348.8, 87.83, r'$R_{\mathrm{BC}}$', 5.88)
text(360.21, 87.83, r'$=$', 5.98)
text(367.92, 87.83, r'\textcolor{%s}{$V_\varphi(S,H_u)$}' % col((0.727, 0.349, 0.043)), 5.88)
text(345.87, 97.0, r'$+$', 5.98)
text(352.74, 97.0, r'$\lambda_{\mathrm{BC}}$', 5.88)
text(361.17, 97.0, r'\textcolor{%s}{$[B_\varphi(S,H_u)]_+$}' % col(GRNT), 5.88)
text(354.8, 108.2, 'bonus only if', 5.88)
text(351.6, 115.3, r'$B_\varphi(S,H_u)>0$', 5.88)

# ================================================================ (c) policy optimisation
frame_dashed(415.43, 7.24, 497.64, 55.43, 5.97, 0.747)
text(420.3, 15.7, 'Training Schedule', 6.77)
text(420.3, 22.8, '1. SFT warm-up', 5.88)
rrect(420.25, 28.50, 447.18, 33.60, 2.5, (0.72, 0.72, 0.72))
rrect(455.12, 28.78, 459.37, 33.03, 1.0, (0.72, 0.72, 0.72)); text(461.1, 33.0, 'SFT', 5.88)
rrect(474.39, 28.78, 478.65, 33.03, 1.0, (0.631, 0.726, 0.868)); text(480.4, 33.0, 'OPD', 5.88)
text(420.3, 42.6, '2. OPD + SFT interleaved', 5.88)
for k in range(7):
    c = (0.72, 0.72, 0.72) if k in (2, 5) else (0.631, 0.726, 0.868)
    rrect(420.25 + 10.2 * k, 46.07, 428.76 + 10.2 * k, 51.18, 2.0, c)
arrow([(400.94, 87.46), (413.24, 87.46)], (414.65, 87.46), R)
rrect(415.43, 63.93, 497.64, 108.44, 3.49, BLU)
text(416.0, 72.7, 'Group-relative Advantage', 6.77)
for (x0, x1, y0) in [(436.13, 441.80, 83.21), (444.63, 450.30, 90.01), (453.13, 458.80, 86.61), (461.64, 467.31, 92.85), (470.14, 475.81, 84.91)]:
    rrect(x0, y0, x1, 95.11, 0.8, (1.0, 0.775, 0.55))
E(r'\draw[%s,line width=0.498pt,dash pattern=on 1.494pt off 0.996pt] (433.29,87.46) -- (477.23,87.46);' % col((0.3, 0.3, 0.3)))
text(478.7, 88.4, r'$\mu$', 5.88)
text(418.3, 104.6, r'$A^{(g)}=(R^{(g)}_{\mathrm{BC}}-\mu)/(\sigma+\epsilon)$', 5.88)
arrow([(456.54, 108.44), (456.54, 114.01)], (456.54, 115.41), D)
rrect(418.36, 116.40, 494.71, 128.82, 3.49, PNK)
text(421.3, 124.3, r'Clipped OPD loss $\mathcal{L}_{\mathrm{OPD}}$', 6.77)
arrow([(456.54, 129.02), (456.54, 133.98)], (456.54, 135.38), D)
rrect(415.43, 136.37, 497.64, 155.91, 3.49, GRN)
text(421.3, 143.7, r'$\mathcal{L}=\mathcal{L}_{\mathrm{SFT}}+\lambda_{\mathrm{OPD}}\mathcal{L}_{\mathrm{OPD}}$', 6.77)
text(430.5, 151.4, r'$+\,\beta\,\mathrm{KL}(p_\theta\,\|\,p_{\mathrm{ref}})$', 6.77)

# ================================================================ (d) online retrieval
people(9.07, 198.71)
text(21.2, 226.0, r'$H_u$', 5.88)
hline_arrow(34.17, 39.63, 41.04, 212.19)
student_icon(34.58, 96.95)
rrect(57.61, 201.91, 89.51, 222.46, 3.49, BLU)
text(60.6, 209.8, r'\textbf{Student}', 6.77)
text(70.1, 217.9, r'$p_\theta$', 6.77)
hline_arrow(89.71, 93.49, 94.89, 212.19)
rrect(97.30, 199.72, 138.86, 211.14, 3.48, PNK); text(100.3, 206.9, 'Trail Running', 5.88)
rrect(97.30, 213.24, 143.07, 224.59, 3.48, YEL); text(100.3, 220.3, 'Recovery Gear', 5.88)
text(96.5, 230.6, r'\makebox[3.1bp]{$\cdot$}\makebox[3.1bp]{$\cdot$}\makebox[3.1bp]{$\cdot$}', 5.98, G4)
text(108.9, 230.6, '(K interests)', 5.88, G4)
hline_arrow(144.72, 151.60, 153.00, 212.19)
rrect(153.99, 202.87, 189.22, 221.50, 3.49, GRAY)
text(157.0, 210.4, 'Semantic', 6.77); text(158.7, 218.6, 'Encoder', 6.77)
hline_arrow(189.42, 194.32, 195.72, 212.19)


def matrix(x0, cols):
    xs = [x0, x0 + 5.67, x0 + 11.34]
    ys = [215.87, 212.19, 208.50, 204.82]
    for ci, colr in enumerate(cols):
        for ri, c in enumerate(colr):
            E(r'\filldraw[fill=%s,draw=white,line width=0.299pt] (%s,%s) rectangle (%s,%s);'
              % (col(c), f(xs[ci]), f(ys[ri]), f(xs[ci] + 3.97), f(ys[ri] + 3.69)))


matrix(197.93, [[(0.984, 0.863, 0.796), (0.991, 0.918, 0.878), (1.0, 0.825, 0.65), (0.987, 0.89, 0.837)],
                [(1.0, 0.941, 0.761), (1.0, 0.965, 0.856), (1.0, 1.0, 0.5), (1.0, 0.953, 0.809)],
                [(0.863, 0.91, 0.965), (0.918, 0.946, 0.979), (0.713, 0.787, 0.897), (0.89, 0.928, 0.972)]])
text(201.5, 225.4, 'e', 5.88, bold=True)
text(204.8, 226.4, 'z', 4.11)
text(207.0, 227.4, 'k', 2.94)
hline_arrow(213.52, 218.42, 219.82, 212.19)
rrect(220.80, 201.83, 288.88, 222.54, 3.49, LIL)
text(223.8, 209.7, 'Shared User Tower', 6.77)
text(239.5, 217.9, r'$f(H_u,\mathbf{e}_{z_k})$', 6.77)
hline_arrow(289.08, 293.98, 295.38, 212.19)
matrix(297.58, [[(0.953, 0.882, 0.933), (0.914, 0.65, 0.65), (0.967, 0.918, 0.953), (0.951, 0.8, 0.8)],
                [(0.962, 0.906, 0.947), (0.829, 0.801, 0.944), (0.953, 0.882, 0.933), (0.886, 0.867, 0.962)],
                [(0.938, 0.75, 0.75), (0.953, 0.882, 0.933), (0.963, 0.85, 0.85), (0.972, 0.929, 0.96)]])
text(300.1, 225.4, 'u', 5.88, bold=True)
text(303.2, 226.6, 'u', 4.11)
text(305.3, 226.6, r'$,$', 4.98)
text(307.6, 226.6, 'k', 4.11)
hline_arrow(313.17, 318.07, 319.47, 212.19)
# cylinder
cx, rx, ry, ytop, ybot = 342.53, 21.97, 3.5, 200.71, 218.60
E(r'\filldraw[fill=%s,draw=%s,line width=0.598pt] (%s,%s) -- (%s,%s) arc[start angle=180,end angle=360,x radius=%spt,y radius=%spt] -- (%s,%s) arc[start angle=0,end angle=180,x radius=%spt,y radius=%spt] -- cycle;'
  % (col(GRAY), col((0.3, 0.3, 0.3)), f(cx - rx), f(ytop), f(cx - rx), f(ybot), f(rx), f(ry), f(cx + rx), f(ytop), f(rx), f(ry)))
E(r'\draw[%s,line width=0.598pt] (%s,%s) arc[start angle=180,end angle=360,x radius=%spt,y radius=%spt];' % (col((0.3, 0.3, 0.3)), f(cx - rx), f(ytop), f(rx), f(ry)))
text(326.6, 210.6, 'Item Index', 5.88)
text(330.1, 217.5, 'ANN', 5.88)
text(345.6, 217.5, r'$\times$', 5.98)
text(351.3, 217.5, 'K', 5.88)
hline_arrow(364.80, 371.12, 372.52, 212.19)
rrect(373.51, 202.02, 438.45, 222.36, 3.49, GRN)
text(376.5, 209.9, 'Equal-quota Merge', 6.77)
text(382.4, 218.1, 'N', 5.88)
text(387.1, 218.1, r'$/$', 5.98)
text(390.9, 218.1, 'K per interest', 5.88)
hline_arrow(438.65, 444.97, 446.37, 212.19)
rrect(447.35, 202.68, 486.22, 221.69, 3.49, GRAY)
text(454.8, 210.6, 'Ranking', 6.77); text(450.3, 218.7, 'downstream', 5.88)
fa(362.79, 190.64, 0xF2DC, 5.88, SNOW)
text(370.0, 190.6, 'teacher \\& behavior editing are training-only', 5.88, G4)
fa(491.82, 190.64, 0xF00D, 5.88, RED)

# ================================================================ captions
text(18.2, 175.4, '(a) On-policy Rollout', 7.57)
text(182.3, 175.4, '(b) Behavior-Contrastive Dual-Path Reward', 7.57)
text(416.9, 175.4, '(c) Policy Optimization', 7.57)
text(165.0, 252.0, '(d) Online Multi-Interest Retrieval (student only)', 7.57)

# ---------------------------------------------------------------- assemble
pre = r'''\documentclass[border=0bp]{standalone}
\usepackage{fontspec,mathspec}
\usepackage{xcolor,amsmath}
\IfFontExistsTF{Comic Sans MS}{%%
  \setmainfont{Comic Sans MS}\setmathsfont(Digits,Latin,Greek){Comic Sans MS}%%
}{\IfFontExistsTF{Comic Neue}{%%
  \setmainfont{Comic Neue}\setmathsfont(Digits,Latin,Greek){Comic Neue}%%
}{%%
  %% fall back to the Comic Neue shipped in assets/fonts (OFL): no system install needed
  \setmainfont{ComicNeue-Regular.ttf}[Path=%s/,BoldFont=ComicNeue-Bold.ttf]%%
  \setmathsfont(Digits,Latin,Greek)[Path=%s/,BoldFont=ComicNeue-Bold.ttf]{ComicNeue-Regular.ttf}%%
}}
\newfontface\FA[Path=%s/]{FAsub.ttf}
\usepackage{tikz}
''' % ((FA_DIR.replace('\\', '/'),) * 3)
for n, (r, g, b) in colors.items():
    pre += r'\definecolor{%s}{rgb}{%s,%s,%s}' % (n, f(r), f(g), f(b)) + '\n'
pre += r'''\begin{document}
\begin{tikzpicture}[x=1bp,y=-1bp]
\useasboundingbox (0,0) rectangle (%s,%s);
''' % (W, H)
open(sys.argv[1], 'w').write(pre + '\n'.join(out) + '\n' + r'\end{tikzpicture}' + '\n' + r'\end{document}' + '\n')
print("wrote", sys.argv[1], len(out), "drawing commands,", len(colors), "colours")
