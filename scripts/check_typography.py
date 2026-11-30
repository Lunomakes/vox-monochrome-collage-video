#!/usr/bin/env -S uv run --with fonttools --with brotli --with json5
"""出片前的排版硬性检查：字体、数字、字幕。浏览器缺字体或缺字时会静默换成系统字体，这里提前拦下。

用法：scripts/check_typography.py <项目目录>
"""
import json
import re
import sys
import unicodedata
from pathlib import Path

from fontTools.ttLib import TTFont

from build_vox_fonts import SCALE_X, collect_text
from vox_common import CONFIG, project_args, read_config

FONTS = {
    "vox-serif-bold.woff2": "VoxSerif 700",
    "vox-serif-heavy.woff2": "VoxSerif 900",
    "chill-din.woff2": "ChillDIN",
    "AlimamaShuHeiTi-Bold.otf": "AlimamaSub",
}
DIGITS = "0123456789"
ALLOWED_FAMILY_HEADS = {"var(--head)", "ChillDIN", "AlimamaSub", "inherit"}
CAPTION_STYLE = {
    "top": "1472px",
    "font-family": '"AlimamaSub", sans-serif',
    "font-weight": "700",
    "font-size": "64px",
    "color": "#fff",
    "-webkit-text-stroke": "10px #000",
    "paint-order": "stroke fill",
    "text-shadow": "0 2px 0 #000",
}
FAMILY = re.compile(r"font-family\s*:\s*([^;}\n]+)", re.I)
FONT_FACE = re.compile(r"@font-face\s*\{[^}]*\}")
CAPTION_MAX = 13
JS_FAMILY = re.compile(r"fontFamily\s*[:=]\s*([\"'`])(.*?)\1")


def is_cjk(cp):
    return 0x3400 <= cp <= 0x9FFF or 0xF900 <= cp <= 0xFAFF or 0x20000 <= cp <= 0x2FFFF


def family_problems(source, name):
    problems = []
    for match in FAMILY.finditer(FONT_FACE.sub("", source)):
        head = match[1].split(",")[0].strip().strip("\"'")
        if head not in ALLOWED_FAMILY_HEADS:
            problems.append(f"{name}：font-family 以 {head} 开头，标题文字须用 var(--head)（ChillDIN 在前，数字才走 DIN），字幕须用 AlimamaSub")
    for match in JS_FAMILY.finditer(source):
        problems.append(f"{name}：脚本里改写了 fontFamily（{match[2]}），只能用 vox.css 的类")
    return problems


def font_face_families(css):
    return {m[1] for m in re.finditer(r'@font-face\s*\{[^}]*font-family:\s*"([^"]+)"', css)}


def head_problems(css):
    match = re.search(r"--head\s*:\s*([^;]+);", css)
    if not match or match[1].split(",")[0].strip().strip("\"'") != "ChillDIN":
        return ["vox.css：--head 必须以 \"ChillDIN\" 开头，数字才会用寒蝉德黑体"]
    return []


def caption_problems(css):
    match = re.search(r"\.cap\s*\{([^}]*)\}", css)
    if not match:
        return ["vox.css：缺少字幕样式 .cap"]
    declared = {k.strip(): v.strip() for k, _, v in (d.partition(":") for d in match[1].split(";")) if v}
    return [f"vox.css：字幕 .cap 的 {key} 应为 {want}，现在是 {declared.get(key, '未设置')}"
            for key, want in CAPTION_STYLE.items() if declared.get(key) != want]


def cue_problems(cues):
    problems = []
    previous_end = 0.0
    for number, cue in enumerate(cues, 1):
        text = cue["text"]
        marks = sorted({ch for ch in text if unicodedata.category(ch).startswith("P")})
        if marks:
            problems.append(f"第 {number} 条字幕「{text}」带标点 {''.join(marks)}")
        if len(text) > CAPTION_MAX:
            problems.append(f"第 {number} 条字幕「{text}」{len(text)} 字，超过 {CAPTION_MAX} 字")
        if "\n" in text or "<" in text:
            problems.append(f"第 {number} 条字幕「{text}」不是单行纯文本")
        if not previous_end - 1e-6 <= cue["start"] < cue["end"]:
            problems.append(f"第 {number} 条字幕时间 {cue['start']}–{cue['end']} 与上一条重叠或无效")
        previous_end = cue["end"]
    return problems


def caption_track_problems(project):
    page = project / "compositions/captions.html"
    data = project / "captions.json"
    if not page.is_file() or not data.is_file():
        return ["缺少字幕轨，请运行 scripts/build_timeline.py"]
    html = page.read_text(encoding="utf-8")
    cues = read_config(html)["cues"] if CONFIG.search(html) else None
    if cues != json.loads(data.read_text(encoding="utf-8")):
        return ["compositions/captions.html 与 captions.json 不一致，字幕被手改过；请改 script.json 后重跑 build_timeline.py"]
    return cue_problems(cues)


def font_file_problems(fonts_dir, text):
    problems = []
    for file, label in FONTS.items():
        if not (fonts_dir / file).is_file():
            problems.append(f"缺少字体 assets/fonts/{file}（{label}），请运行 scripts/build_timeline.py 或 scripts/build_vox_fonts.py")
    if problems:
        return problems
    needed_cjk = {ch for ch in text if is_cjk(ord(ch))}
    for file in ("vox-serif-bold.woff2", "vox-serif-heavy.woff2"):
        font = TTFont(fonts_dir / file)
        cmap, hmtx, em = font.getBestCmap(), font["hmtx"], font["head"].unitsPerEm
        missing = sorted(ch for ch in needed_cjk if ord(ch) not in cmap)
        if missing:
            problems.append(f"{file} 缺字 {''.join(missing[:20])}，这些字会退回系统字体；改完文字后要重建字体")
        wide = [chr(cp) for cp, glyph in cmap.items() if is_cjk(cp) and hmtx[glyph][0] > em * (SCALE_X + 0.05)]
        if wide:
            problems.append(f"{file} 有 {len(wide)} 个汉字没有压到 {SCALE_X:.0%} 宽（如 {''.join(wide[:10])}）")
    din = TTFont(fonts_dir / "chill-din.woff2").getBestCmap()
    if any(ord(d) not in din for d in DIGITS):
        problems.append("chill-din.woff2 缺少阿拉伯数字")
    return problems


def project_problems(project):
    css_path = project / "assets/vox.css"
    if not css_path.is_file():
        return ["缺少 assets/vox.css，请用 scripts/new_vox.sh 建工程"]
    css = css_path.read_text(encoding="utf-8")
    problems = head_problems(css) + caption_problems(css)
    for src in re.findall(r'@font-face[^}]*url\("([^"]+)"\)', css):
        if not (css_path.parent / src).is_file():
            problems.append(f"vox.css 引用的 {src} 不存在，浏览器会静默换成系统字体")
    missing_faces = {"VoxSerif", "ChillDIN", "AlimamaSub"} - font_face_families(css)
    problems += [f"vox.css 缺少 @font-face {family}" for family in sorted(missing_faces)]
    problems += family_problems(css, "vox.css")
    pages = sorted((project / "compositions").glob("*.html"))
    if not pages:
        problems.append("compositions/ 为空，请先运行 scripts/build_timeline.py")
    for page in pages:
        html = page.read_text(encoding="utf-8")
        if 'href="assets/vox.css"' not in html:
            problems.append(f"{page.name} 没有引用 assets/vox.css")
        problems += family_problems(html, page.name)
    problems += caption_track_problems(project)
    problems += family_problems((project / "assets/vox.js").read_text(encoding="utf-8"), "vox.js")
    text = collect_text([project / "index.html", *pages])
    return problems + font_file_problems(project / "assets/fonts", text)


def main(project):
    problems = project_problems(project)
    for problem in problems:
        print(f"✗ {problem}")
    if problems:
        sys.exit(f"排版检查未通过：{len(problems)} 项")
    print("排版检查通过：思源宋体 70%、数字 ChillDIN、字幕 AlimamaSub 单行无标点")


if __name__ == "__main__":
    main(project_args("检查字体与字幕硬性规则"))
