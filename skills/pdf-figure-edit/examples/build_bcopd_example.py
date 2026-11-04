"""Worked example: bcopd_cartoon.pdf  ->  bcopd_cartoon_edited.pdf

Edits made (all text-level, everything else in the figure is untouched):
  (b) Behavior-Path: one-line formula -> two rows, "mean_{z in S_valid}" -> (1/|S|) Sum_z m_{u,z} . B
  (c) Reward box: R_BC = V + lambda_BC[B]_+ ...  ->  5-line normalised-score version, box grown downward
  (c) Group-relative Advantage: A^(g)=(R_BC^(g)-mu)/(sigma+eps) -> A^(j)=(R_u^(j)-mu)/(sigma+eps)

THIS FILE IS A TEMPLATE. Op indices (5173, 5368, ...) are specific to that PDF; for a new
figure, locate yours with pdfstream.py / tools.py ops first (see SKILL.md workflow).

Usage: python3 build_bcopd_example.py in.pdf out.pdf
"""
import sys
import os
import pikepdf
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts'))
from typeset import *            # noqa: E402,F401
from pdfstream import open_pdf, parse_blocks   # noqa: E402

SRC, OUT = sys.argv[1], sys.argv[2]
pdf, pg, H = open_pdf(SRC)
ts = Typeset(pdf)
ops, blocks, finfo = parse_blocks(pdf)
blk = {b['begin']: b for b in blocks}
T, cat, sc = ts.T, ts.cat, ts.scripts

# ---- guard: refuse to run on a different file than the indices were found on ----
assert str(ops[5173][1]) == 'BT' and str(ops[5312][1]) == 'ET'
assert str(ops[5251][1]) == 'TJ' and len(ops[5251][0][0]) == 3
assert str(ops[5368][1]) == 'BT' and str(ops[5372][1]) == 'Tf' and str(ops[5381][1]) == 'ET'
for b in (5384, 5412, 5425, 5459, 6221):
    assert b in blk
delete = set()

# =====================================================================
# (b) aggregation formula -> two rows.  Row 1 = original glyphs (moved), row 2 = new.
# =====================================================================
def Barg(letter):                                  # B_phi(letter, H_u)
    return cat(sc(T('B'), sub=T('φ', SCR)), ts.lp(), T(letter), ts.comma(), THIN,
               sc(T('H'), sub=T('u', SCR)), ts.rp())

zInS = cat(T('z', SCR), ts.sp_in(), T('S', SCR))
mask = cat(T('u', SCR), ts.sp_comma(), T('z', SCR))
LHS2 = Barg('S')
row2 = cat(LHS2, THICK, ts.eq(), THICK,
           ts.lp(), T('1'), ts.slash(), ts.vbar(), T('S'), ts.vbar(), ts.rp(), THIN,
           sc(ts.sigma(), sub=zInS, sub_dy=1.9), THIN,
           sc(T('m'), sub=mask), MED, ts.cdot(), MED, Barg('z'))
w2 = row2.w - SS
X1_orig, W1, off1 = 128.40, 229.60 - 128.40, 156.86 - 128.40   # measured from original run
off2 = LHS2.w + THICK
left_rel, right_rel = min(0, off1 - off2), max(W1, (off1 - off2) + w2)
BOX_C = (117.79 + 339.75) / 2                       # centre of the dashed Behavior-Path box
X1 = BOX_C - (left_rel + right_rel) / 2
X2 = X1 + off1 - off2                               # align the two '=' signs
B1, B2 = 142.7, 151.7                               # baselines (top-origin)

tdx, tdy = ops[5175][0]
assert str(ops[5175][1]) == 'Td'
ops[5175] = ([float(tdx) + (X1 - X1_orig), float(tdy) + (147.16 - B1)], ops[5175][1])
ops[5251] = ([pikepdf.Array([ops[5251][0][0][0]])], ops[5251][1])   # keep only the comma
delete.update(range(5252, 5312))                                    # drop old 2nd formula

# =====================================================================
# (c) Reward box
# =====================================================================
BX_C = (343.38 + 400.74) / 2
sup_j = cat(ts.sp_lp(), ts.j_script(), ts.sp_rp())

def Xhat(letter, color):                            # V-hat_u^(j) / B-hat_u^(j)
    ctr = 2.111 if letter == 'V' else 2.008
    return ts.recolor(sc(ts.hat(T(letter), ctr), sup=sup_j, sub=T('u', SCR)), color)

def Rtilde():                                       # R_u^(j)
    return sc(T('R'), sup=sup_j, sub=T('u', SCR))

def Norm(letter, color):                            # Norm_j(V_phi)
    nm = sc(T('Norm'), sub=ts.j_script())
    body = cat(ts.lp(), sc(T(letter), sub=T('φ', SCR)), ts.rp())
    return ts.recolor(cat(nm, body), color)

L1 = cat(Xhat('V', ORANGE), THICK, ts.eq(), THICK, Norm('V', ORANGE))
L2 = cat(Xhat('B', GREEN), THICK, ts.eq(), THICK, Norm('B', GREEN))
L3 = cat(Rtilde(), THICK, ts.eq(), THICK, Xhat('V', ORANGE))
lam = sc(T('λ'), sub=T('BC', SCR))
rbr = ts.recolor(sc(ts.rb(), sub=ts.sp_plus(), sub_dy=1.26), GREEN)
L4 = cat(ts.plus(), 1.28, lam, ts.recolor(cat(ts.lb(), Xhat('B', GREEN)), GREEN), rbr)
SPACE = 1.76                                        # word space measured from original run
L5 = cat(T('bonus'), SPACE, T('only'), SPACE, T('if'))
L6 = cat(ts.hat(T('B'), 2.008), THICK, ts.gt(), THICK, T('0'))
lines = [(L1, 87.8, SS), (L2, 97.8, SS), (L3, 107.8, SS), (L4, 117.8, 0.0),
         (L5, 128.4, 0.0), (L6, 136.7, 0.0)]
for bx, yb, trim in lines:                          # fit check: must stay inside the box
    print("reward line width %.2f (inner ~%.1f)" % (bx.w - trim, 400.74 - 343.38))
    assert bx.w - trim <= 53.0

BOX_BOTTOM_OLD, BOX_BOTTOM_NEW = 119.72, 136.7 + 4.39
DELTA = BOX_BOTTOM_NEW - BOX_BOTTOM_OLD
delete.update(range(5372, 5381))                    # old R_BC = ... lines, keep 'Reward' title
for b in (5384, 5412, 5425, 5459):
    delete.update(range(blk[b]['begin'], blk[b]['end'] + 1))

def shift_y(i, which):                              # grow yellow rounded rect downward
    operands, op = ops[i]
    vals = [float(v) for v in operands]
    for k in which:
        vals[k] -= DELTA                            # local y is up; top-origin grows down
    ops[i] = (vals, op)
shift_y(5334, [1]); shift_y(5335, [1, 3, 5]); shift_y(5336, [1])
shift_y(5337, [1, 3, 5]); shift_y(5341, [1])

# =====================================================================
# (c) Group-relative advantage
# =====================================================================
adv = cat(sc(T('A'), sup=sup_j), THICK, ts.eq(), THICK, ts.lp(), Rtilde(), MED, ts.minus(), MED,
          T('μ'), ts.rp(), ts.slash(), ts.lp(), T('σ'), MED, ts.plus(), MED, T('ε'), ts.rp())
ADV_C = (415.43 + 497.64) / 2
delete.update(range(blk[6221]['begin'], blk[6221]['end'] + 1))

# =====================================================================
# assemble: drop deleted ops, append new text at the END of the stream
# =====================================================================
new_ops = [ins for i, ins in enumerate(ops) if i not in delete]
content = pikepdf.unparse_content_stream(new_ops)
extra = [ts.emit(row2, X2, B2, BLACK)]
for bx, yb, trim in lines:
    extra.append(ts.emit(bx, BX_C - (bx.w - trim) / 2, yb, BLACK))
extra.append(ts.emit(adv, ADV_C - (adv.w - SS) / 2, 104.55, BLACK))
content += b"\n" + "\n".join(extra).encode() + b"\n"
pg.Contents = pdf.make_stream(content)
pdf.save(OUT)
print("saved", OUT)
