#!/usr/bin/env bash
set -euo pipefail

if [[ "$(uname -s)" != Darwin ]]; then
  echo '此流水线仅支持 macOS。' >&2
  exit 1
fi

skill_dir="$(cd "$(dirname "$0")/.." && pwd)"
hf=(npx --yes hyperframes@0.9.72)

approve() {
  printf '将执行：'
  printf ' %q' "$@"
  printf '\n继续？[y/N] '
  local reply
  read -r reply && [[ "$reply" =~ ^[yY]([eE][sS])?$ ]]
}

install() {
  approve "$@" || { echo '已跳过，安装所需依赖后请重新运行。' >&2; exit 1; }
  "$@"
}

brew_available() {
  if command -v brew >/dev/null; then return; fi
  local brew_path
  for brew_path in /opt/homebrew/bin/brew /usr/local/bin/brew; do
    if [[ -x "$brew_path" ]]; then
      eval "$("$brew_path" shellenv)"
      return
    fi
  done
  local url=https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh
  printf '将从 %s 下载 Homebrew 安装器。\n' "$url"
  approve /bin/bash '<Homebrew install.sh>' || exit 1
  local installer
  installer="$(mktemp)"
  curl -fLsS "$url" -o "$installer"
  /bin/bash "$installer"
  rm -f "$installer"
  brew_available
}

packages=()
if ! command -v npx >/dev/null || ! command -v node >/dev/null ||
   ! node -e 'process.exit(Number(process.versions.node.split(".")[0]) < 22 ? 1 : 0)'; then
  packages+=(node)
fi
if ! command -v ffmpeg >/dev/null || ! command -v ffprobe >/dev/null; then
  packages+=(ffmpeg)
fi
if ! command -v python3 >/dev/null || ! python3 -c 'import sys; sys.exit(sys.version_info < (3,10))'; then
  packages+=(python)
fi
if ! command -v uv >/dev/null; then packages+=(uv); fi
if ! command -v whisper-cli >/dev/null && ! command -v whisper-cpp >/dev/null; then
  packages+=(whisper.cpp)
fi
if [[ "${#packages[@]}" -gt 0 ]]; then
  brew_available
  install brew install "${packages[@]}"
  export PATH="$(brew --prefix)/bin:$PATH"
fi

echo '检查 FFmpeg 编码器和混音滤镜'
encoders="$(ffmpeg -hide_banner -encoders 2>/dev/null)"
filters="$(ffmpeg -hide_banner -filters 2>/dev/null)"
for name in libx264 aac; do
  grep -q " $name " <<< "$encoders" || { echo "FFmpeg 缺少编码器：$name" >&2; exit 1; }
done
for name in ebur128 loudnorm sidechaincompress overlay silencedetect; do
  grep -q " $name " <<< "$filters" || { echo "FFmpeg 缺少滤镜：$name" >&2; exit 1; }
done

setup_tmp="$(mktemp -d)"
trap 'rm -rf "$setup_tmp"' EXIT
if ! npx --offline --yes hyperframes@0.9.72 --version >/dev/null 2>&1; then
  install "${hf[@]}" --version
fi

doctor() {
  "${hf[@]}" doctor --json > "$setup_tmp/doctor.json"
}
doctor
python3 - "$setup_tmp/doctor.json" <<'PY'
import json
import sys
for check in json.load(open(sys.argv[1]))["checks"]:
    if check["name"] in {"Version", "Node.js", "FFmpeg", "FFprobe", "Chrome", "whisper-cpp"}:
        print(f'{check["name"]}: {check["detail"]}')
PY
if python3 -c 'import json,sys; sys.exit(not any(c["name"]=="Chrome" and not c["ok"] for c in json.load(open(sys.argv[1]))["checks"]))' "$setup_tmp/doctor.json"; then
  install "${hf[@]}" browser ensure
  doctor
fi
python3 - "$setup_tmp/doctor.json" <<'PY'
import json
import sys
required = {"CLI binary", "Node.js", "FFmpeg", "FFprobe", "Chrome", "whisper-cpp"}
missing = [c["name"] for c in json.load(open(sys.argv[1]))["checks"] if c["name"] in required and not c["ok"]]
if missing:
    sys.exit("HyperFrames 缺少依赖：" + ", ".join(missing))
PY

deps=(uv run --with json5 --with jieba --with pypinyin --with rapidfuzz --with fonttools --with brotli --with numpy python -c 'import jieba,json5,pypinyin,rapidfuzz,fontTools,brotli,numpy')
if ! UV_OFFLINE=1 "${deps[@]}" >/dev/null 2>&1; then install "${deps[@]}"; fi

missing_fonts="$(python3 "$skill_dir/scripts/vox_common.py" fonts)"
font_dir="$HOME/Library/Fonts"
while IFS= read -r name; do
  [[ -n "$name" ]] || continue
  case "$name" in
    SourceHanSerifSC-*.otf)
      url="https://raw.githubusercontent.com/adobe-fonts/source-han-serif/2.003R/OTF/SimplifiedChinese/$name"
      printf '思源宋体许可（SIL OFL 1.1）：https://github.com/adobe-fonts/source-han-serif/blob/2.003R/LICENSE.txt\n'
      install curl -fLsS "$url" -o "$setup_tmp/$name"
      ;;
    ChillDINGothicVF.ttf)
      url=https://github.com/Warren2060/ChillDIN-ChillDINGothic/releases/download/ChillDINGothic_v1.300/ChillDINGothic.v1.300.zip
      printf '寒蝉德黑体许可（SIL OFL 1.1）：https://github.com/Warren2060/ChillDIN-ChillDINGothic/blob/main/license\n'
      install curl -fLsS "$url" -o "$setup_tmp/chill.zip"
      member="$(unzip -Z1 "$setup_tmp/chill.zip" | awk -F/ '$NF == "ChillDINGothicVF.ttf" { print; exit }')"
      [[ -n "$member" ]] || { echo '发布包中找不到 ChillDINGothicVF.ttf' >&2; exit 1; }
      unzip -p "$setup_tmp/chill.zip" "$member" > "$setup_tmp/$name"
      ;;
    AlimamaShuHeiTi-Bold.otf)
      site=https://fonts.alibabagroup.com/
      url="https://fonts.alibabadesign.com/AlimamaShuHeiTi/AlimamaShuHeiTi-Bold/$name"
      printf '阿里妈妈数黑体许可（免费商用，保留原版）：https://www.yuque.com/alimama_ai-font/vfse9w/msvuh9i9895org09?singleDoc\n'
      install curl -fLsS -e "$site" -A Mozilla/5.0 "$url" -o "$setup_tmp/$name"
      ;;
  esac
  file "$setup_tmp/$name" | grep -Eiq 'OpenType|TrueType' || { echo "字体文件无效：$name" >&2; exit 1; }
  mkdir -p "$font_dir"
  cp -n "$setup_tmp/$name" "$font_dir/$name"
done <<< "$missing_fonts"

echo '环境检查通过。首次转写会下载中文 Whisper 模型。'
