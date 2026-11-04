#!/usr/bin/env bash
# Install the figure skills into ~/.claude/skills, make the bundled fonts available to matplotlib and
# (optionally) to the system font stack, then check the toolchain.
#
#   ./install.sh              # link skills + install bundled fonts into the user font dir + check
#   ./install.sh --no-fonts   # do not touch the user font directory
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DEST="${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}"
INSTALL_FONTS=1
for a in "$@"; do [ "$a" = "--no-fonts" ] && INSTALL_FONTS=0; done

mkdir -p "$DEST"
for s in figure-design pdf-figure-edit; do
  if [ -e "$DEST/$s" ] && [ ! -L "$DEST/$s" ]; then
    echo "! $DEST/$s exists and is not a symlink; backing it up to $DEST/$s.bak"
    mv "$DEST/$s" "$DEST/$s.bak.$(date +%Y%m%d%H%M%S)"
  fi
  ln -sfn "$HERE/skills/$s" "$DEST/$s"
  echo "linked $DEST/$s -> $HERE/skills/$s"
done

# Fonts. matplotlib always gets them (figkit registers assets/fonts itself). XeLaTeX/other tools need them
# in a font directory, so copy them there unless told not to.
echo
if [ "$INSTALL_FONTS" = "1" ]; then
  case "$(uname)" in
    Darwin) FONTDIR="${CLAUDE_FONTS_DIR:-$HOME/Library/Fonts}" ;;
    *)      FONTDIR="${CLAUDE_FONTS_DIR:-$HOME/.local/share/fonts}" ;;
  esac
  mkdir -p "$FONTDIR"
  for f in "$HERE"/assets/fonts/ComicNeue-*.ttf; do
    [ -e "$f" ] || continue
    if [ -f "$FONTDIR/$(basename "$f")" ] && cmp -s "$f" "$FONTDIR/$(basename "$f")"; then
      echo "font: $(basename "$f") already installed"
    else
      cp "$f" "$FONTDIR/" && echo "font: installed $(basename "$f") -> $FONTDIR"
    fi
  done
  command -v fc-cache >/dev/null 2>&1 && fc-cache -f "$FONTDIR" >/dev/null 2>&1 || true
  echo "font: Comic Sans MS is NOT redistributable and is not shipped; Comic Neue (OFL) is used instead."
  echo "      Install Comic Sans MS yourself for the exact approved look (macOS ships it)."
else
  echo "font: skipped system font install --no-fonts (matplotlib still loads assets/fonts directly)"
fi

echo
python3 - <<'PY'
import importlib, shutil, sys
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
echo "font: FontAwesome subset bundled (6 icons) in assets/fonts/FAsub.ttf"
