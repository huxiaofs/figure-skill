"""Which font will the figures actually use, and is that the ideal one?

    python3 fontcheck.py          # human-readable report
    python3 fontcheck.py --quiet  # one line, exit code only (0 = ideal font in use, 2 = fallback)

The approved figures were made with **Comic Sans MS**. It is a macOS system font and cannot be redistributed,
so this repository ships **Comic Neue** (SIL OFL 1.1) as the closest open substitute and falls back to it.
If this prints anything other than Comic Sans MS, figures will still be drawn correctly but will NOT match the
approved ones glyph-for-glyph: say which font was used in the delivery note, and prefer running on a machine
with Comic Sans MS when a figure must match exactly.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
import figkit  # noqa: E402
import matplotlib.font_manager as fm  # noqa: E402

IDEAL = "Comic Sans MS"
ap = argparse.ArgumentParser()
ap.add_argument("--quiet", action="store_true")
args = ap.parse_args()

family, picked = figkit.resolve_font(figkit.FONT_STACK)
present = sorted({f.name for f in fm.fontManager.ttflist if f.name in ("Comic Sans MS", "Comic Neue", "DejaVu Sans")})

if args.quiet:
    print("%s (%s)" % (picked, "ideal" if picked == IDEAL else "fallback"))
    sys.exit(0 if picked == IDEAL else 2)

print("ideal font : %s  (what every approved figure used)" % IDEAL)
print("in use     : %s" % picked)
print("stack      : %s" % " -> ".join(family))
print("available  : %s" % ", ".join(present))
print("bundled    : %s" % figkit.ASSETS)
if picked == IDEAL:
    print("status     : IDEAL -- figures match the approved ones exactly")
else:
    print("status     : FALLBACK -- correct layout, slightly different glyph widths.")
    print("             Run on a machine with Comic Sans MS if a figure must match exactly,")
    print("             and name the font used in the delivery note.")
    if picked == "DejaVu Sans":
        print("             Comic Neue is not visible to matplotlib either: check assets/fonts/ is present.")
sys.exit(0 if picked == IDEAL else 2)
