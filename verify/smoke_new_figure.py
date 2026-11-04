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

GREY_MID = "#9AA1AA"
import verify_text_and_margins as vtm  # noqa: E402


def cartoon(outdir):
    """Single column. Claim: the answer is produced by a prior path, not by the evidence that was consulted."""
    f = Fig(241, 196)
    f.dotted_frame(1, 1, 239, 194)
    f.rich(12, 184, [("A shortcut path skips the evidence", dict(size=7.4, color=BROWN, weight="bold"))])
    f.rich(12, 175.4, [("the answer can be right for the wrong reason", dict(size=6.6, color=ORANGE))])

    a = f.node(56, 146, 60, 20, "History", "blue", "person")
    b = f.node(130, 146, 60, 20, "Model", "peach", "model")
    c = f.node(204, 146, 58, 20, "Answer", "yellow", "check")
    f.arrow((a["r"][0] + 2, 146), (b["l"][0] - 2, 146))
    f.arrow((b["r"][0] + 2, 146), (c["l"][0] - 2, 146))

    # the model does consult the evidence ...
    ev = f.node(120, 100, 64, 20, "Evidence", "gray", "doc")
    f.curve_arrow((120, b["b"][1]), (120, ev["t"][1]), color=INK, ls=(0, (2.4, 2)))
    f.text(134, 124, "consults", 6.0, GRAYT, ha="left")

    # ... but the answer does not follow from it
    f.curve_arrow((ev["r"][0] + 2, 104), (196, c["b"][1] - 1), bend=-.18, ls=(0, (2, 1.6)), color=GREY_MID)
    f.icon("cross", 172, 114, 3.4)

    # the shortcut, on its own lane between the node row and the panel
    f.bypass((56, a["b"][1] - 1), (204, c["b"][1] - 1), lane_y=72, via_x=10, color=CRIM)
    f.icon("bulb", 100, 78, 3.0)
    f.text(106, 78, "prior", 6.0, CRIM, ha="left")

    # magnitude (schematic) + the takeaway
    f.box(8, 6, 132, 50, fc=PASTEL["rose"], ec=CRIM, lw=.8, r=5, z=3)
    f.text(13, 47, "answer support", 6.2, CRIM, "bold", ha="left")
    f.bars(30, 22, [("evidence", 20, "solid"), ("shortcut", 18, "solid"), ("if used", 7, "ghost")], bw=13, gap=38)
    f.text(150, 44, "the shortcut keeps", 6.4, INK, ha="left")
    f.text(150, 36, "the answer as high", 6.4, INK, ha="left")
    f.text(150, 24, "bars are schematic", 6.0, GRAYT, ha="left")

    f.check(keepout={"node row": (24, 134, 236, 158), "lane": (44, 66, 214, 80)},
            allow=("History", "Model", "Answer", "prior"))
    f.save(os.path.join(outdir, "smoke_cartoon"))
    return f, os.path.join(outdir, "smoke_cartoon.pdf"), (241, 196)


SERIF = ["Times New Roman", "Libertine", "DejaVu Serif"]
PAPER_BLUE, PAPER_ORANGE, PAPER_GREEN = "#3157D5", "#F28E2B", "#228833"


def restrained(outdir):
    """Full width, paper-like. Claim: closing the coverage gap closes most of the retrieval gap."""
    W, H = 400, 148
    f = Fig(W, H, font=SERIF)
    f.text(12, 136, "Closing the coverage gap closes most of the retrieval gap", 9.2, INK, "bold", ha="left")

    base, x0, step, bw, oracle = 34, 68, 84, 34, 88
    f.ax.plot([28, 290], [base, base], color="#888", lw=.8)
    f.ax.plot([28, 290], [base + oracle] * 2, color="#999", lw=.8, ls=(0, (2, 1.6)))
    f.text(294, base + oracle, "oracle", 7.2, GRAYT, ha="left")
    for i, (lab, h, col) in enumerate([("standard", 34, PAPER_BLUE), ("+ coverage", 74, PAPER_GREEN)]):
        cx = x0 + i * step
        f.box(cx - bw / 2, base, bw, h, fc=col, ec="#333", lw=.6, r=1.5, z=5)
        f.text(cx, base - 8, lab, 7.2, INK)
    # the part coverage does NOT close, shown against the oracle line
    gx = x0 + step + bw / 2 + 9
    f.ax.annotate("", xy=(gx, base + oracle), xytext=(gx, base + 74),
                  arrowprops=dict(arrowstyle="<->", color=CRIM, lw=.9))
    f.text(gx + 4, base + (oracle + 74) / 2, "gap left", 7.0, CRIM, ha="left")

    f.text(300, 96, "Coverage closes most of", 7.4, INK, ha="left")
    f.text(300, 87, "the distance to the", 7.4, INK, ha="left")
    f.text(300, 78, "oracle; the residual", 7.4, INK, ha="left")
    f.text(300, 69, "is small.", 7.4, INK, ha="left")
    f.text(300, 50, "bars are schematic; the", 6.6, GRAYT, ha="left")
    f.text(300, 42, "claim is the ordering,", 6.6, GRAYT, ha="left")
    f.text(300, 34, "not the height", 6.6, GRAYT, ha="left")

    f.check()
    f.save(os.path.join(outdir, "smoke_restrained"))
    return f, os.path.join(outdir, "smoke_restrained.pdf"), (W, H)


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
        page = fitz.open(pdf)[0].rect
        out_of_page = [sp["text"] for b in fitz.open(pdf)[0].get_text("dict")["blocks"]
                       for l in b.get("lines", []) for sp in l["spans"]
                       if sp["bbox"][0] < -0.5 or sp["bbox"][1] < -0.5
                       or sp["bbox"][2] > page.width + 0.5 or sp["bbox"][3] > page.height + 0.5]
        if out_of_page:
            problems.append("%s: text outside the page: %s" % (name, out_of_page[:3]))
    # documented checks must pass on the freshly built figure
    pdf = os.path.join(outdir, "smoke_cartoon.pdf")
    # TOP-ORIGIN pt: the bars box is y-up 8..52 in a 196-tall canvas
    # TOP-ORIGIN pt (y down): the bars box is y-up 6..50 in a 196-tall canvas
    containers = {"panel": [1, 1, 239, 194], "bars": [8, 140, 140, 190]}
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
