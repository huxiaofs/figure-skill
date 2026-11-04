"""Check that what this repository claims is actually true on this machine.

    python3 verify/check_repo.py            # full run (compiles the TikZ rebuild if xelatex exists)
    python3 verify/check_repo.py --no-tex   # skip the LaTeX step

Every documented number that the docs lean on is re-measured here rather than trusted:
  * the approved fig1 regenerates at 241 x 252 bp with no text outside its container;
  * the band-to-frame air is ~1.6 pt (the point of edit #5);
  * the from-scratch TikZ rebuild stays within 0.5-1% mean pixel error of the reference;
  * the figure kit's guards fire (font floor, fit_text, overlap check);
  * fonts resolve (Comic Sans MS, else bundled Comic Neue, else DejaVu);
  * no absolute paths leaked into tracked scripts.
Exit code is the number of failures.
"""
import argparse
import ast
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "skills", "figure-design", "scripts"))
sys.path.insert(0, os.path.join(ROOT, "skills", "pdf-figure-edit", "scripts"))
sys.path.insert(0, os.path.join(ROOT, "skills", "pdf-figure-edit", "rebuild"))

ap = argparse.ArgumentParser()
ap.add_argument("--no-tex", action="store_true", help="skip the xelatex step")
NO_TEX = ap.parse_args().no_tex

fails = []
notes = []


def ok(name, cond, detail=""):
    print(("  PASS  " if cond else "  FAIL  ") + name + (("  -- " + detail) if detail else ""))
    if not cond:
        fails.append(name)


def run_py(script, cwd, *args, timeout=300, env=None):
    e = dict(os.environ); e.update(env or {})
    p = subprocess.run([sys.executable, script, *args], cwd=cwd, capture_output=True, text=True,
                       timeout=timeout, env=e)
    return p.returncode, (p.stdout + p.stderr).strip()


# ---------------------------------------------------------------- 1. syntax and imports
print("[1] source parses and imports")
py_files = []
for base in ("skills", "works", "verify"):
    for d, _, fs in os.walk(os.path.join(ROOT, base)):
        py_files += [os.path.join(d, f) for f in fs if f.endswith(".py")]
bad_syntax = []
for f in py_files:
    try:
        ast.parse(open(f, encoding="utf-8").read())
    except SyntaxError as e:
        bad_syntax.append("%s: %s" % (os.path.relpath(f, ROOT), e))
ok("%d python files parse" % len(py_files), not bad_syntax, "; ".join(bad_syntax[:3]))

mods = {}
for m in ("figkit", "pdfstream", "tools", "typeset", "addfont", "verify_text_and_margins", "gaps"):
    try:
        __import__(m); mods[m] = True
    except Exception as e:
        mods[m] = "%s: %s" % (type(e).__name__, e)
ok("modules import: " + " ".join(k for k, v in mods.items() if v is True),
   all(v is True for v in mods.values()),
   "; ".join("%s -> %s" % (k, v) for k, v in mods.items() if v is not True))

# ---------------------------------------------------------------- 2. fonts
print("[2] fonts")
import figkit
import matplotlib.font_manager as fm
from matplotlib.figure import Figure  # noqa: F401
stack, picked = figkit.resolve_font(figkit.FONT_STACK)
ok("figure font resolves", picked in ("Comic Sans MS", "Comic Neue", "DejaVu Sans"), "picked %r from %s" % (picked, stack))
notes.append("figure font on this machine: %s" % picked)
ok("FontAwesome subset present", os.path.isfile(os.path.join(ROOT, "assets", "fonts", "FAsub.ttf")))
ok("Comic Neue bundled with its OFL licence",
   all(os.path.isfile(os.path.join(ROOT, "assets", "fonts", f))
       for f in ("ComicNeue-Regular.ttf", "ComicNeue-Bold.ttf", "OFL-ComicNeue.txt")))

# ---------------------------------------------------------------- 3. guards actually fire
print("[3] figure kit guards")
f = figkit.Fig(100, 100)
try:
    f.text(10, 10, "x", size=5.0); small_font_raised = False
except AssertionError:
    small_font_raised = True
ok("font floor rejects < 6 pt", small_font_raised)
try:
    f.fit_text(10, 10, "a very long label that cannot fit", max_w=5, size=6.8); fit_raised = False
except ValueError:
    fit_raised = True
ok("fit_text refuses instead of shrinking below 6 pt", fit_raised)
f2 = figkit.Fig(100, 100)
f2.text(50, 50, "overlap", size=7); f2.text(51, 50, "overlap", size=7)
try:
    f2.check(); overlap_raised = False
except RuntimeError:
    overlap_raised = True
ok("check() catches overlapping text", overlap_raised)

# ---------------------------------------------------------------- 4. regenerate the works
print("[4] regenerate figures")
tmp = tempfile.mkdtemp(prefix="figverify-")
gen = os.path.join(ROOT, "works", "fig1-motivation-shoes", "generate_fig1.py")
rc, out = run_py(gen, tmp)
ok("fig1 generator runs", rc == 0, out.splitlines()[-1] if out else "")
fig1 = os.path.join(tmp, "fig1_motivation_1col.pdf")
if os.path.isfile(fig1):
    import fitz
    r = fitz.open(fig1)[0].rect
    ok("fig1 is 241 x 252 bp", abs(r.width - 241) < .2 and abs(r.height - 252) < .2, "%s x %s" % (round(r.width, 2), round(r.height, 2)))
    import json
    # top-origin pt: row boxes are y-up 162..248 and 65.6..150 in generate_fig1.py.
    # The decorative band is NOT checked here: a PyMuPDF span bbox carries the font's leading, so a 6 pt run
    # measures ~8.8 pt tall inside a 7.4 pt band even when the ink fits. The band is covered by the ink-gap
    # check below, which is what actually read as "touching" in review.
    containers = {"row1": [6, 4, 235, 90], "row2": [6, 102, 235, 186.4], "strip": [6, 192, 235, 248]}
    probs = __import__("verify_text_and_margins").check(fig1, containers, pad=0.5)
    ok("fig1 text stays inside its containers", not probs, str(probs[:2]))
    issues = figkit.ink_gaps(fig1, 210, 216, 84, 104)[1]
    band = [g for g in issues if 1.0 < g < 4.0]
    ok("fig1 band keeps ~1.6 pt of air", bool(band), "gaps %s" % issues)

# figure-specific scripts are knowledge too: they must be present, documented, and runnable
for name in ("works/fig1-motivation-shoes/verify_gaps_fig1.py", "works/fig1-motivation-shoes/measure_ring_fig1.py"):
    body = open(os.path.join(ROOT, name), encoding="utf-8").read()
    ok("%s kept and labelled" % os.path.basename(name), "FIGURE:" in body or "WHAT IT DOES" in body)
rc, out = run_py(os.path.join(ROOT, "works/fig1-motivation-shoes/measure_ring_fig1.py"), tmp, fig1)
ok("ring measurement runs on the regenerated figure", rc == 0, out.splitlines()[-1] if out else "")

for name, script in (("loop", "works/design-tests/transfer_test_loop.py"), ("rag", "works/design-tests/transfer_test_rag.py")):
    rc, out = run_py(os.path.join(ROOT, script), tmp)
    ok("%s test runs" % name, rc == 0, out.splitlines()[-1] if out else "")

rc, out = run_py(os.path.join(ROOT, "skills", "pdf-figure-edit", "rebuild", "gen_bcopd.py"), tmp, "rebuilt.tex")
tex = os.path.join(tmp, "rebuilt.tex")
ok("TikZ rebuild generator runs", rc == 0 and os.path.isfile(tex))
if os.path.isfile(tex):
    m = re.search(r"Path=(.+?)\]\{FAsub\.ttf\}", open(tex).read())
    fa_dir = m.group(1).rstrip("/") if m else ""
    ok("rebuilt.tex points at a font that exists", bool(fa_dir) and os.path.isfile(os.path.join(fa_dir, "FAsub.ttf")),
       fa_dir or "no \\newfontface found")

# ---------------------------------------------------------------- 4b. pdf tools on real files
print("[4b] pdf tools on the reference files")
ref = os.path.join(ROOT, "works", "fig2-bcopd-system", "bcopd_cartoon.pdf")
rebuilt_pdf = os.path.join(ROOT, "works", "fig2-bcopd-system", "bcopd_cartoon_rebuilt.pdf")
rc, out = run_py(os.path.join(ROOT, "skills", "pdf-figure-edit", "rebuild", "paints.py"), tmp, ref, "ref.json")
ok("paints.py dumps the reference", rc == 0 and os.path.isfile(os.path.join(tmp, "ref.json")),
   out.splitlines()[-1][:80] if out else "")
if os.path.isfile(rebuilt_pdf):
    rc, out = run_py(os.path.join(ROOT, "skills", "pdf-figure-edit", "rebuild", "compare.py"), tmp, ref, rebuilt_pdf, "200")
    err = re.search(r"mean abs diff / 765: ([0-9.]+)", out)
    ok("compare.py reproduces the 0.5% rebuild claim", bool(err) and float(err.group(1)) < 0.01,
       err.group(1) if err else out.splitlines()[-1][:80])

# ---------------------------------------------------------------- 5. the 0.5% rebuild claim
print("[5] rebuild fidelity")
xelatex = shutil.which("xelatex")
if not xelatex or NO_TEX:
    notes.append("LaTeX step skipped (%s)" % ("--no-tex" if NO_TEX else "xelatex not installed"))
    print("  SKIP  xelatex not available")
else:
    p = subprocess.run([xelatex, "-interaction=nonstopmode", "-halt-on-error", "rebuilt.tex"], cwd=tmp,
                       capture_output=True, text=True, timeout=600)
    rebuilt = os.path.join(tmp, "rebuilt.pdf")
    ok("rebuilt.tex compiles", p.returncode == 0 and os.path.isfile(rebuilt),
       "" if p.returncode == 0 else p.stdout[-300:])
    if os.path.isfile(rebuilt):
        import fitz
        import numpy as np
        def arr(path):
            pm = fitz.open(path)[0].get_pixmap(dpi=200)
            return np.frombuffer(pm.samples, np.uint8).reshape(pm.h, pm.w, pm.n)[..., :3].astype(int)
        ref = os.path.join(ROOT, "works", "fig2-bcopd-system", "bcopd_cartoon.pdf")
        A, B = arr(ref), arr(rebuilt)
        h, w = min(A.shape[0], B.shape[0]), min(A.shape[1], B.shape[1])
        err = np.abs(A[:h, :w] - B[:h, :w]).sum(axis=2).mean() / 765
        ok("TikZ rebuild within 1% of the reference", err < 0.01, "mean abs error %.4f" % err)

# ---------------------------------------------------------------- 5b. the skill works end to end
print("[5b] end-to-end: build a NEW figure with the public API only")
rc, out = run_py(os.path.join(ROOT, "verify", "smoke_new_figure.py"), tmp, os.path.join(tmp, "smoke"))
ok("smoke test builds and verifies new figures", rc == 0, out.strip().splitlines()[-1] if out else "")
rc2, out2 = run_py(os.path.join(ROOT, "verify", "smoke_new_figure.py"), tmp, os.path.join(tmp, "smoke_fb"),
                   env={"FIGKIT_FONT": "Comic Neue,DejaVu Sans"})
ok("smoke test also passes without Comic Sans (Comic Neue fallback)", rc2 == 0,
   " ".join(l for l in out2.splitlines() if l.startswith("font:")))
for line in out.strip().splitlines():
    if line.startswith("font:") or line.startswith("documented checks"):
        notes.append(line)

# ---------------------------------------------------------------- 6. repository hygiene
print("[6] repository hygiene")
tracked = subprocess.run(["git", "-C", ROOT, "ls-files"], capture_output=True, text=True).stdout.split()
abs_hits = []
# built at run time so this file does not itself contain the pattern it looks for
NEEDLE = "/Users/" + "admin"
for f in tracked:
    if f.endswith((".py", ".sh", ".md", ".tex", ".txt")):
        try:
            s = open(os.path.join(ROOT, f), encoding="utf-8", errors="ignore").read()
        except OSError:
            continue
        if NEEDLE in s:
            abs_hits.append(f)
ok("no absolute home paths in tracked files", not abs_hits, ", ".join(abs_hits[:5]))
ref_files = ["README.md", "docs/style-guide.md", "docs/lessons.md", "docs/workflow.md",
             "skills/figure-design/SKILL.md", "skills/pdf-figure-edit/SKILL.md",
             "works/fig1-motivation-shoes/README.md", "works/fig2-bcopd-system/README.md",
             "works/fig1-opd-motivation/README.md", "works/design-tests/README.md"]
missing = [f for f in ref_files if not os.path.isfile(os.path.join(ROOT, f))]
ok("all documented files exist", not missing, ", ".join(missing))

shutil.rmtree(tmp, ignore_errors=True)
print()
for n in notes:
    print("note:", n)
print("\n%d failure(s)" % len(fails))
sys.exit(len(fails))
