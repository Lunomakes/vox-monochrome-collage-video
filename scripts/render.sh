#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 1 ]]; then
  echo '用法：scripts/render.sh <项目目录>' >&2
  exit 1
fi
skill_dir="$(cd "$(dirname "$0")/.." && pwd)"
project="$(cd "$1" && pwd)"
hf=(npx --yes hyperframes@0.9.72)
theme="$(python3 - "$project" <<'PY'
import json
import sys
from pathlib import Path
project = Path(sys.argv[1])
theme = json.loads((project / "script.json").read_text()).get("title") or project.name
if theme in {".", ".."} or any(char in theme for char in "/:\n\r"):
    sys.exit("script.json 的 title 必须是有效的目录名")
print(theme)
PY
)"
delivery_root="$(python3 "$skill_dir/scripts/vox_common.py" setting VOX_DELIVERY_DIR)"
watermark="$(python3 "$skill_dir/scripts/vox_common.py" setting VOX_WATERMARK)"
delivery="$project/delivery"
if [[ -n "$delivery_root" ]]; then delivery="$delivery_root/$theme"; fi
if [[ -n "$watermark" && ! -f "$watermark" ]]; then
  printf '找不到水印：%s\n' "$watermark" >&2
  exit 1
fi
if [[ ! -f "$project/compositions/cover.html" ]]; then
  echo '请在 script.json 补充 cover.bg 和 cover.lines，再重建时间线。' >&2
  exit 1
fi
if ! grep -q 'src="assets/audio/vox-mix.wav"' "$project/index.html"; then
  echo '请先运行 scripts/mix_audio.py <项目目录>。' >&2
  exit 1
fi

"$skill_dir/scripts/check_asset_coverage.py" "$project"
"$skill_dir/scripts/build_vox_fonts.py" "$project"
"$skill_dir/scripts/check_typography.py" "$project"
"${hf[@]}" check "$project"
mkdir -p "$delivery"
stage="$(mktemp -d "$delivery/.vox-render.XXXXXXXX")"
trap 'rm -rf "$stage"' EXIT

version=0
for existing in "$delivery/$theme"-v*.mp4; do
  [[ "$existing" =~ -v([0-9]+)\.mp4$ ]] && (( BASH_REMATCH[1] > version )) && version=${BASH_REMATCH[1]}
done
version=$((version + 1))
output="$theme-v$version"
"${hf[@]}" render "$project" --fps 30 --quality delivery -o "$stage/hyperframes.mp4"
if [[ -n "$watermark" ]]; then
  ffmpeg -nostdin -v error -i "$stage/hyperframes.mp4" -i "$watermark" \
    -filter_complex '[0:v][1:v]overlay=0:0[out]' -map '[out]' -map '0:a:0' \
    -c:v libx264 -crf 17 -pix_fmt yuv420p -c:a copy -movflags +faststart "$stage/$output.mp4"
else
  mv "$stage/hyperframes.mp4" "$stage/$output.mp4"
fi
ffmpeg -nostdin -v error -i "$stage/$output.mp4" -c:v libx264 -crf 23 -c:a copy \
  -movflags +faststart "$stage/$output-web.mp4"

for orientation in portrait landscape; do
  "${hf[@]}" snapshot "$project/.vox/covers/$orientation" --at 0 --no-end --keep --output "$stage/$orientation"
done
mv "$stage/portrait/at-0s.png" "$stage/竖版封面.png"
mv "$stage/landscape/at-0s.png" "$stage/横版封面.png"
mv "$stage/$output.mp4" "$stage/$output-web.mp4" "$stage/竖版封面.png" "$stage/横版封面.png" "$delivery/"
printf '交付目录：%s\n' "$delivery"
