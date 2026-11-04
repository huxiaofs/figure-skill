"""Does the skill actually work? Build two NEW figures from scratch, using only the public API.

This is not a reproduction of any figure in works/ — it is what a new agent with only SKILL.md + figkit would do:
pick a skeleton for the claim, draw it, run the documented checks, ship a PDF.

    python3 verify/smoke_new_figure.py [outdir]

Variant 1 (cartoon, single column): claim = "the pipeline hides a shortcut", skeleton = 3 nodes + bypass + bars.
Variant 2 (restrained, full width): claim = "more evidence coverage closes the gap", skeleton = bar comparison.
Prints the font actually used, so the delivery note can state it.
"""
import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "skills", "figure-design", "scripts"))
sys.path.insert(0, os.path.join(ROOT, "skills", "pdf-figure-edit", "scripts"))

from figkit import (Fig, FONT_STACK, SERIF_STACK, PASTEL, INK, GRAYT, BROWN, ORANGE, CRIM, GREENT,
                    BLUEI, font_notice, ink_gaps)  # noqa: E402
import verify_text_and_margins as vtm  # noqa: E402


def cartoon(outdir):
    """Single column. Claim: a shortcut path produces the answer without touching the evidence."""
    f = Fig(241, 196)
    f.dotted_frame(1, 1, 239, 194)
    f.rich(12, 184, [("A shortcut path skips the evidence", dict(size=7.4, color=BROWN, weight="bold"))])
    f.rich(12, 175.4, [("the answer can be right for the wrong reason", dict(size=6.6, color=ORANGE))])

    # main row: history -> model -> answer
    a = f.node(56, 148, 60, 20, "History", "blue", "person")
    b = f.node(130, 148, 60, 20, "Model", "peach", "model")
    c = f.node(204, 148, 58, 20, "Answer", "yellow", "check")
    f.arrow((a["r"][0] + 2, 148), (b["l"][0] - 2, 148))
    f.arrow((b["r"][0] + 2, 148), (c["l"][0] - 2, 148))

    # evidence is consulted (dashed link from the model) but its result does not decide the answer
    ev = f.node(130, 96, 62, 20, "Evidence", "gray", "doc")
    f.curve_arrow((a["b"][0] + 8, a["b"][1] - 2), (ev["l"][0] - 2, 96), bend=.12, ls=(0, (2.4, 2)))
    f.text(104, 116, "checked but ignored", 6.0, GRAYT, ha="left")

    # the shortcut: history straight to the answer along a lane clear of every node
    f.bypass((56, a["b"][1] - 1), (204, c["b"][1] - 1), lane_y=66, via_x=10, color=CRIM)
    f.icon("bulb", 98, 72, 3.0)
    f.text(104, 72, "prior", 6.0, CRIM, ha="left")

    # magnitude, schematic
    f.box(8, 6, 62, 44, fc=PASTEL["rose"], ec=CRIM, lw=.8, r=5, z=3)
    f.text(14, 44, "answer support", 6.2, CRIM, "bold", ha="left")
    f.bars(24, 18, [("with", 16, "solid"), ("no", 14, "solid")], bw=12, gap=26, label_size=6.0)
    f.text(120, 40, "the shortcut keeps", 6.2, INK, ha="left")
    f.text(120, 33, "the answer high", 6.2, INK, ha="left")
    f.text(120, 24, "bars are schematic", 6.0, GRAYT, ha="left")

    f.check(keepout={"node row": (24, 136, 236, 160), "lane": (44, 60, 214, 72)}, allow=("History", "Model", "Answer", "prior"))
    f.save(os.path.join(outdir, "smoke_cartoon"))
    return f, os.path.join(outdir, "smoke_cartoon.pdf"), (241, 196)


SERIF = ["Times New Roman", "Libertine", "DejaVu Serif"]
PAPER_BLUE, PAPER_ORANGE, PAPER_GREEN = "#3157D5", "#F28E2B", "#228833"


def restrained(outdir):
    """Full width. Claim: closing the coverage gap closes most of the retrieval gap."""
    f = Fig(400, 128, font=SERIF)
    f.text(12, 116, "Closing the coverage gap closes most of the retrieval gap",
           9.0, INK, "bold", ha="left")
    base, x0, bw = 34, 60, 26
    f.ax.plot([24, 300], [base, base], color="#888", lw=.7)
    for i, (lab, h, col) in enumerate([("standard", 30, PAPER_BLUE), ("+ coverage", 66, PAPER_GREEN), ("gap", 8, "#CC6677")]):
        cx = x0 + i * 78
        f.box(cx - bw / 2, base, bw, h, fc=col, ec="#333", lw=.6, r=1.5, z=5)
        f.text(cx, base - 7, lab, 7.0, GRAYT)
    f.text(312, base + 40, "retrieval", 7.4, INK, ha="left")
    f.text(312, base + 31, "gap", 7.4, INK, ha="left")
    f.text(12, 14, "bars are schematic; the claim is the ordering, not the height", 6.2, GRAYT, ha="left")
    f.check()
    f.save(os.path.join(outdir, "smoke_restrained"))
    return f, os.path.join(outdir, "smoke_restrained.pdf"), (400, 128)


def main():
    outdir = sys.argv[1] if len(sys.argv) > 1 else tempfile.mkdtemp(prefix="figsmoke-")
    os.makedirs(outdir, exist_ok=True)
    import fitz

    problems = []
    for name, fn in (("cartoon", cartoon), ("restrained", restrained)):
        f, pdf, (w, h) = fn(outdir)
        r = fitz.open(pdf)[0].rect
        size_ok = abs(r.width - w) < .3 and abs(r.height - h) < .3
        fonts = sorted({x[3] for x in fitz.open(pdf)[0].get_fonts()})
        print("%-10s %s  %sx%s bp  fonts=%s" % (name, pdf, round(r.width, 1), round(r.height, 1),
                                                [x.split("+")[-1] for x in fonts]))
        if not size_ok:
            problems.append("%s: wrong page size %sx%s" % (name, r.width, r.height))
        if not fonts:
            problems.append("%s: no embedded fonts" % name)
    # documented checks must pass on the freshly built figure
    pdf = os.path.join(outdir, "smoke_cartoon.pdf")
    # TOP-ORIGIN pt: the bars box is y-up 8..52 in a 196-tall canvas
    # TOP-ORIGIN pt (y down): the bars box is y-up 6..50 in a 196-tall canvas
    containers = {"panel": [1, 1, 239, 194], "bars": [8, 146, 72, 190]}
    tight = vtm.check(pdf, containers, pad=0.5)
    if tight:
        problems.append("text too tight: %s" % tight[:2])
    print("documented checks: text-in-container %s, Fig.check() raised nothing while building"
          % ("ok" if not tight else "FAIL"))
    print(font_notice())
    if problems:
        print("\n".join("FAIL " + p for p in problems))
        sys.exit(1)
    print("SMOKE OK -- a new figure can be designed and verified with this skill alone")


if __name__ == "__main__":
    main()
