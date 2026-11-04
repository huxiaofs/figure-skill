#!/usr/bin/env bash
# Install the figure skills into ~/.claude/skills and check the toolchain.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DEST="${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}"

mkdir -p "$DEST"
for s in figure-design pdf-figure-edit; do
  if [ -e "$DEST/$s" ] && [ ! -L "$DEST/$s" ]; then
    echo "! $DEST/$s exists and is not a symlink; backing it up to $DEST/$s.bak"
    mv "$DEST/$s" "$DEST/$s.bak.$(date +%Y%m%d%H%M%S)"
  fi
  ln -sfn "$HERE/skills/$s" "$DEST/$s"
  echo "linked $DEST/$s -> $HERE/skills/$s"
done

echo
python3 - <<'PY'
import importlib, shutil, subprocess, sys
need = ["pikepdf", "fontTools", "fitz", "pdfplumber", "numpy", "scipy", "PIL", "matplotlib"]
print("python", sys.version.split()[0])
missing = []
for m in need:
    try:
        mod = importlib.import_module(m)
        print("  ok   ", m, getattr(mod, "__version__", ""))
    except Exception:
        print("  MISS ", m); missing.append(m)
if missing:
    print("\npip install -r requirements.txt   # missing:", " ".join(missing))
for tool, why in [("xelatex", "rebuild XeTeX/TikZ figures"), ("qpdf", "optional PDF checks")]:
    print("  %-5s %-8s (%s)" % ("ok" if shutil.which(tool) else "MISS", tool, why))
PY

echo
for f in "/System/Library/Fonts/Supplemental/Comic Sans MS.ttf" "/Library/Fonts/Comic Sans MS.ttf"; do
  [ -f "$f" ] && echo "font: Comic Sans MS found at $f" && break
done
[ -f "$HERE/skills/pdf-figure-edit/rebuild/fonts/FAsub.ttf" ] && echo "font: FontAwesome subset bundled (6 icons)"
