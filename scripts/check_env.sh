#!/usr/bin/env bash
# Checks tools, codecs, Python packages, fonts and the SFX folder this skill needs.
# Usage: bash scripts/check_env.sh        Exit code = number of missing required items.

FONT_DIR="${VOX_FONT_DIR:-$HOME/Library/Fonts}"
fail=0
ok()   { printf '  \033[32m✓\033[0m %s\n' "$1"; }
bad()  { printf '  \033[31m✗\033[0m %s\n      → %s\n' "$1" "$2"; fail=$((fail + 1)); }
warn() { printf '  \033[33m!\033[0m %s\n      → %s\n' "$1" "$2"; }

echo "Tools"
for t in hyperframes ffmpeg ffprobe uv python3; do
  if command -v "$t" >/dev/null 2>&1; then ok "$t"; else bad "$t not found" "install $t and make sure it is on PATH"; fi
done

if command -v python3 >/dev/null 2>&1; then
  if python3 -c 'import sys; sys.exit(sys.version_info < (3, 10))'; then ok "Python $(python3 -c 'import platform; print(platform.python_version())') (>= 3.10)"
  else bad "Python $(python3 -c 'import platform; print(platform.python_version())') is too old" "scripts need Python 3.10+"; fi
fi

echo "ffmpeg features"
if command -v ffmpeg >/dev/null 2>&1; then
  enc=$(ffmpeg -hide_banner -encoders 2>/dev/null)
  flt=$(ffmpeg -hide_banner -filters 2>/dev/null)
  for e in libx264 libmp3lame; do
    grep -q " $e " <<<"$enc" && ok "encoder $e" || bad "encoder $e missing" "use an ffmpeg build with $e (e.g. brew install ffmpeg)"
  done
  for f in ebur128 silencedetect subtitles; do
    grep -q " $f " <<<"$flt" && ok "filter $f" || bad "filter $f missing" "install an ffmpeg build compiled with libass (needed to burn subtitles); check: ffmpeg -buildconf | grep libass"
  done
fi

echo "Python packages"
if command -v python3 >/dev/null 2>&1; then
  python3 -c 'import numpy' 2>/dev/null && ok "numpy" || bad "numpy missing" "python3 -m pip install numpy"
fi
if command -v uv >/dev/null 2>&1; then
  uv run --quiet --with fonttools --with brotli --with pillow python -c 'import fontTools, brotli, PIL' 2>/dev/null \
    && ok "fonttools + brotli + pillow (via uv)" || bad "uv cannot provide fonttools/brotli/pillow" "run once online: uv run --with fonttools --with brotli --with pillow python -c 1"
fi

echo "Fonts in $FONT_DIR"
for f in SourceHanSerifSC-Bold.otf SourceHanSerifSC-Heavy.otf ChillDINGothicVF.ttf AlimamaShuHeiTi-Bold.otf; do
  [ -f "$FONT_DIR/$f" ] && ok "$f" || bad "$f missing" "install it into $FONT_DIR or set VOX_FONT_DIR"
done

echo "SFX library"
if [ -z "${VOX_SFX_DIR:-}" ]; then warn "VOX_SFX_DIR not set" "falls back to <project>/assets/sfx; fill SFX_FILES in add_sfx_template.py"
elif [ -d "$VOX_SFX_DIR" ]; then ok "VOX_SFX_DIR = $VOX_SFX_DIR"
else bad "VOX_SFX_DIR does not exist: $VOX_SFX_DIR" "point it at your SFX folder"; fi

echo
if [ "$fail" -eq 0 ]; then echo "All required checks passed."; else echo "$fail required item(s) missing."; fi
exit "$fail"
