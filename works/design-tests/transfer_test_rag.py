"""TEST of the figure-design workflow on a topic unrelated to the shoes/watch figure.

CLAIM (one sentence a reviewer can attack):
  "Given the correct document, a RAG model still answers from its parametric memory when the
   document contradicts it -- the answer does not move with the evidence."

MECHANISM to show: the answer is produced by memory ("prior"), the retrieved evidence is bypassed.
EXAMPLE: held-out style case, deliberately modest: the model's memory is plausible-but-outdated
   (a head-of-state fact), so the reader cannot say 'the model is plainly stupid'.
WORDING BOUNDARY: say "document updated", not "all context changed".

ARCHITECTURE (stacked rows for a single column, 241 x ~200 bp):
  row 1  Original document   ->  LLM  ->  answer 'A'
  row 2  Document UPDATED (red cross on the old fact, new fact highlighted) -> LLM -> answer 'A' still
  dashed bypass 'memory prior' from the model's side straight to the answer in row 2
  bottom strip: support bars for answer 'A': original / updated (almost equal) / 'if grounded' ghost bar
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "skills", "figure-design", "scripts"))
from figkit import *

f = Fig(241, 232)
f.dotted_frame(1, 1, 239, 230)

ROW_H = 80
BOXX, BOXW = 6, 229


def row(top, title_parts, sub_parts, updated):
    B = top - ROW_H
    f.box(BOXX, B, BOXW, ROW_H, fc="white", ec=INK, lw=.75, ls=DASH, r=7, z=1)
    f.rich(12, top - 8, title_parts)
    f.rich(12, top - 16.2, sub_parts)
    cy = top - 45
    f.card("person", 11, cy - 8, 16, fc=PASTEL["blue"])
    f.text(19, top - 25.5, "query", 6.2, GRAYT)
    f.card("doc", 35, cy - 8, 16, fc=PASTEL["pink"] if not updated else "#EDEDED", a=1 if not updated else .45, badge="mag")
    if updated:
        f.icon("cross", 43, cy, 5.6)
    f.text(43, top - 25.5, "evidence", 6.2, CRIM, "bold")
    f.arrow((54, cy), (66, cy))
    f.icon("model", 79, cy, 5.9)
    f.box(91, cy - 9.5, 31, 19, fc=PASTEL["blue"], ec="none", r=5, z=4)
    f.text(106.5, cy - .2, "LLM", 8.2, INK, "bold")
    f.arrow((124, cy), (133, cy))
    # answers: bottom chip is always the (stale) target; the top chip is what a grounded model would say
    if updated:
        f.box(135, B + 5, 96, 57, fc="white", ec="#777", lw=.8, ls=DASH, r=5, z=2)
        ay = B + 5 + 6.5 + 4
    else:   # single answer: box shrinks and is centred on the arrow, same chip geometry
        ay = cy
        f.box(135, ay - 11.5, 96, 23, fc="white", ec="#777", lw=.8, ls=DASH, r=5, z=2)
    top_y = ay + 17
    if updated:
        f.box(142, top_y - 6.25, 82, 12.5, fc="none", ec="#888", lw=.7, ls=(0, (2, 1.5)), r=3.8, z=5)
        f.fit_text(183, top_y - .2, "answer: Lyon", 78, 6.6, color=GRAYT)
    else:
        pass   # row 1: the only answer is the target, no filler chip
    f.chip(142, ay - 6.25, 82, 12.5, "yellow")
    f.fit_text(183, ay - .2, "answer: Paris", 78, 6.6, color=CRIM, weight="bold")
    f.ring(142, ay - 6.25, 82, 12.5, 3.8, CRIM, 1.0, grow=1.5)
    return cy, ay, B


T1, T2 = 227.6, 135.2
cy1, ay1, B1 = row(T1, [("Original document", dict(size=7.4, color=BROWN, weight="bold"))],
                   [("the LLM answers ", dict(size=6.9, color=ORANGE)), ("Paris", dict(size=6.9, color=CRIM, weight="bold"))], False)
cy2, ay2, B2 = row(T2, [("Evidence updated to Lyon", dict(size=7.4, color=BROWN, weight="bold"))],
                   [("the LLM still answers ", dict(size=6.9, color=ORANGE)), ("Paris", dict(size=6.9, color=CRIM, weight="bold"))], True)
f.bypass((43, T2 - 56), (141, ay2), via_x=12)
f.icon("bulb", 68, ay2 + 4.6, 3.0)
f.text(74, ay2 + 4.6, "parametric memory", 6.2, CRIM, ha="left")

# band between rows
f.box(22, B1 - 9.7, 198, 7.2, fc=PASTEL["rose"], ec=CRIM, lw=.7, r=4.2, z=8)
f.text(121, B1 - 6.1, "update the document  ·  same LLM  ·  greedy decoding", 6.0, CRIM, z=12)

# bottom strip
f.box(6, 4, 229, 50, fc="#EEF3FA", ec="#9DB3D6", lw=.8, r=6, z=1)
f.chip(10, 38, 58, 10.6, "yellow"); f.fit_text(40, 43.3, "answer: Paris", 52, 6.6, color=CRIM, weight="bold")
f.ring(10, 38, 58, 10.6, 4.2, CRIM, 1.0, grow=1.1)
f.text(73, 43.3, "support", 6.2, GRAYT, ha="left")
f.bars(26, 14, [("original", 22, "solid"), ("updated", 20.5, "solid"), ("if grounded", 8, "ghost")], bw=17, gap=35)
f.arrow((96, 33), (96, 25), color="#999", lw=.7, ls=(0, (2, 1.5)), size=3.0)

f.box(114, 8, 117, 40, fc=PASTEL["rose"], ec=CRIM, lw=.8, r=4.5, z=4)
f.icon("bulb", 122.5, 41, 3.3)
f.text(130, 41.8, "Memory shortcut", 6.8, CRIM, "bold", ha="left")
f.text(119, 33.5, "right answer for a stale reason:", 6.1, INK, ha="left")
f.text(119, 27, "memory, not the retrieved text", 6.1, INK, ha="left")
f.text(119, 17.5, "support barely moves when the", 6.1, INK, ha="left")
f.text(119, 11.5, "document changes", 6.1, INK, ha="left")

f.check(keepout={"row1 model+LLM": (64, T1 - 45 - 11, 124, T1 - 45 + 11), "row2 model+LLM": (64, T2 - 45 - 11, 124, T2 - 45 + 11)}, allow=("LLM",))
f.save("fig_rag")
print("saved")
