"""TRANSFER TEST #2 -- a claim whose natural skeleton is NOT paired rows.

CLAIM: "Self-training feeds on its own confident mistakes: wrong pseudo-labels the model is sure about are
        added to the training set, so the error share grows each round."

Why paired before/after rows would be WRONG here: nothing is being removed or intervened on; the point is
that the output re-enters as the input. The skeleton has to be a LOOP, and the evidence of growth has to sit
INSIDE the loop (error share per round), not in a separate strip underneath.

Skeleton:  4 nodes on a clockwise ring  +  stacked bars in the middle (blue ok / red wrong, per round)
           +  one callout that states the boundary of the claim.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "skills", "figure-design", "scripts"))
from figkit import *

W, H = 241, 240
f = Fig(W, H)
f.dotted_frame(1, 1, 239, 238)
f.rich(12, 229, [("Self-training loop", dict(size=7.4, color=BROWN, weight="bold"))])
f.rich(12, 220.6, [("each round trains on ", dict(size=6.9, color=ORANGE)), ("its own labels", dict(size=6.9, color=CRIM, weight="bold"))])

CX, CY = 120.5, 122
NW, NH = 70, 24                                   # all four nodes the same size
top = f.node(CX, 190, NW, NH, "Train model", "blue", "model")
right = f.node(197, CY, NW, NH, "Pseudo-label", "peach", "doc")
bot = f.node(CX, 54, NW, NH, "Keep confident", "yellow", "check")
left = f.node(44, CY, NW, NH, "Add to data", "green", "db")

# symmetric arcs: same bend, each leaves/arrives at the node's facing corner
f.curve_arrow((top["r"][0] + 1, top["r"][1] - 3), (right["t"][0], right["t"][1] + 1), bend=-.22)
f.curve_arrow((right["b"][0], right["b"][1] - 1), (bot["r"][0] + 1, bot["r"][1] + 3), bend=-.22)
f.curve_arrow((bot["l"][0] - 1, bot["l"][1] + 3), (left["b"][0], left["b"][1] - 1), bend=-.22)
f.curve_arrow((left["t"][0], left["t"][1] + 1), (top["l"][0] - 1, top["l"][1] - 3), bend=-.22, color=CRIM, lw=1.2, ls=(0, (3, 2)))
f.icon("bulb", 24, 176, 3.0)
f.text(31, 176, "errors re-enter", 6.0, CRIM, ha="left")

# evidence of amplification lives INSIDE the loop
f.text(CX, 158, "wrong labels", 6.2, CRIM, "bold")
f.text(CX, 150.4, "per round", 6.2, GRAYT)
f.stack_bars(CX - 28, 90, [("1", 14, 3), ("2", 14, 9), ("3", 14, 17)], bw=14, gap=28)

# callout: the boundary of the claim (what the figure does NOT say)
f.box(8, 8, 225, 26, fc=PASTEL["rose"], ec=CRIM, lw=.8, r=4.5, z=4)
f.icon("bulb", 17, 25, 3.2)
f.text(25, 26.5, "Confident is not correct", 6.8, CRIM, "bold", ha="left")
f.text(25, 16.0, "a mistake the model is sure about becomes a label", 6.1, INK, ha="left")

f.check(keepout={"ring interior L": (79, 70, 82, 170)})
f.save("fig_loop")
print("saved")
