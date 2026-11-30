#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 1 ]]; then
  echo '用法：scripts/new_vox.sh <项目目录>（已有项目则只更新模板）' >&2
  exit 1
fi
template="$(cd "$(dirname "$0")/../template" && pwd)"

refresh_templates() {
  mkdir -p "$1/.vox" "$1/assets"
  cp -R "$template/compositions/." "$1/.vox/templates/"
  cp "$template/index.html" "$1/.vox/index.html"
  cp -R "$template/assets/." "$1/assets/"
}

if [[ -f "$1/script.json" ]]; then
  refresh_templates "$1"
  printf '模板已更新：%s\n重新运行 build_timeline.py 生效。\n' "$1"
  exit 0
fi
mkdir -- "$1"
project="$(cd "$1" && pwd)"
mkdir -p "$project/.vox/templates" "$project/compositions" "$project/assets/img" "$project/assets/video" "$project/assets/audio"
refresh_templates "$project"

cat > "$project/script.json" <<'JSON'
{
  "title": "视频主题",
  "vo": "assets/audio/vo.wav",
  "cover": {
    "bg": "assets/img/archive.jpg",
    "cutout": "assets/img/subject.png",
    "lines": [{"text": "登月", "accent": "登月"}, {"text": "八天"}]
  },
  "scenes": [
    {
      "id": "opening",
      "template": "title_plate",
      "narration": "第一次载人登月，只花了八天。",
      "config": {
        "bg": "assets/img/archive.jpg",
        "lines": [{"text": "载人登月", "accent": "登月", "at": "@载人登月"}]
      }
    }
  ]
}
JSON
printf '项目已创建：%s\n把配音和素材放入 assets，再填写 script.json。\n' "$project"
