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

from build_vox_fonts import SCALE_X, collect_text, headline_sources
from vox_common import CONFIG, project_args, read_config

HEAD = '"ChillDIN", "VoxSerif", serif'
ALLOWED_FAMILIES = {"var(--head)", '"AlimamaSub", sans-serif', "inherit"}
SVG_FAMILY = "ChillDIN, VoxSerif, serif"
FACES = {
    ("VoxSerif", "700"): "fonts/vox-serif-bold.woff2",
    ("VoxSerif", "900"): "fonts/vox-serif-heavy.woff2",
    ("ChillDIN", "700"): "fonts/chill-din.woff2",
    ("AlimamaSub", "700"): "fonts/AlimamaShuHeiTi-Bold.otf",
}
DIN_CHARS = set("0123456789%+,-./:")
CAPTION_STYLE = {
    "top": "1472px",
    "font-family": '"AlimamaSub", sans-serif',
    "font-weight": "700",
    "font-size": "64px",
    "color": "#fff",
    "-webkit-text-stroke": "10px #000",
    "paint-order": "stroke fill",
    "text-shadow": "0 2px 0 #000",
    "white-space": "nowrap",
    "text-align": "center",
}
CAPTION_MAX = 13
WIDTH_RANGE = (SCALE_X - 0.05, SCALE_X + 0.05)

COMMENTS = re.compile(r"/\*.*?\*/|<!--.*?-->", re.S)
SCRIPTS = re.compile(r"<script\b[^>]*>(.*?)</script>", re.S | re.I)
FONT_FACE = re.compile(r"@font-face\s*\{([^}]*)\}", re.I)
FAMILY = re.compile(r"(?<![-\w])font-family\s*:\s*([^;}\n]+)", re.I)
SHORTHAND = re.compile(r"(?<![-\w])font\s*:", re.I)
SVG_ATTR = re.compile(r"\bfont-family\s*=\s*([\"'])(.*?)\1", re.I)
JS_FONT = re.compile(r"fontFamily|font-family|(?<![-\w])font\s*:")


def rule_blocks(css, selector):
    return re.findall(rf"(?:^|[}}\s,]){re.escape(selector)}\s*\{{([^}}]*)\}}", css)


def declarations(block):
    return {k.strip().lower(): v.strip() for k, _, v in (d.partition(":") for d in block.split(";")) if v.strip()}


def normalize_family(value):
    value = re.sub(r"[\"']\s*/?>.*$", "", value)
    value = re.sub(r"\s*!important\s*$", "", value.strip(), flags=re.I).replace("'", '"')
    if value.count('"') % 2:
        value = value.rstrip('"').strip()
    return re.sub(r"\s*,\s*", ", ", value)


def is_cjk(cp):
    return 0x3400 <= cp <= 0x9FFF or 0xF900 <= cp <= 0xFAFF or 0x20000 <= cp <= 0x2FFFF


def split_html(html):
    html = COMMENTS.sub("", html)
    return SCRIPTS.sub("", html), "\n".join(SCRIPTS.findall(html))


def family_problems(source, name, script=""):
    """`source` is CSS or markup (comments allowed); `script` is JavaScript."""
    problems = []
    markup = FONT_FACE.sub("", COMMENTS.sub("", source))
    for match in FAMILY.finditer(markup):
        value = normalize_family(match[1])
        if value not in ALLOWED_FAMILIES:
            problems.append(f"{name}：font-family: {value} 不合规；标题文字只能用 var(--head)，字幕只能用 \"AlimamaSub\", sans-serif")
    if SHORTHAND.search(markup):
        problems.append(f"{name}：不要用 font: 简写，会绕过字体规则；分别写 font-size、font-weight")
    for match in SVG_ATTR.finditer(markup):
        if match[2].strip() != SVG_FAMILY:
            problems.append(f"{name}：SVG 的 font-family=\"{match[2]}\" 不合规，只能写 \"{SVG_FAMILY}\"")
    if JS_FONT.search(COMMENTS.sub("", script)):
        problems.append(f"{name}：脚本里改了字体，只能用 vox.css 的类")
    return problems


def override_problems(source, name):
    markup = COMMENTS.sub("", source)
    problems = []
    if re.search(r"--head\s*:", markup):
        problems.append(f"{name}：不要重新定义 --head")
    if rule_blocks(markup, ".cap"):
        problems.append(f"{name}：不要重新定义字幕样式 .cap")
    return problems


def head_problems(css):
    css = COMMENTS.sub("", css)
    values = [normalize_family(v) for v in re.findall(r"--head\s*:\s*([^;}]+)", css)]
    if not values or any(v != HEAD for v in values):
        return [f"vox.css：--head 必须是 {HEAD}（ChillDIN 在前，数字才走 DIN；其后是 VoxSerif）"]
    stage = rule_blocks(css, ".stage")
    if len(stage) != 1 or normalize_family(declarations(stage[0]).get("font-family", "")) != "var(--head)":
        return ["vox.css：.stage 必须有且只有一处 font-family: var(--head)，标题类文字都从这里继承"]
    return []


def caption_problems(css):
    blocks = rule_blocks(COMMENTS.sub("", css), ".cap")
    if len(blocks) != 1:
        return [f"vox.css：字幕样式 .cap 应恰好定义一次，现在 {len(blocks)} 处"]
    declared = declarations(blocks[0])
    return [f"vox.css：字幕 .cap 的 {key} 应为 {want}，现在是 {declared.get(key, '未设置')}"
            for key, want in CAPTION_STYLE.items() if declared.get(key) != want]


def font_face_problems(css, assets):
    problems = []
    seen = set()
    for block in FONT_FACE.findall(COMMENTS.sub("", css)):
        props = declarations(block)
        family = props.get("font-family", "").strip("\"' ")
        weight = props.get("font-weight", "")
        urls = re.findall(r"url\(\s*[\"']?([^\"')]+)[\"']?\s*\)", props.get("src", ""))
        want = FACES.get((family, weight))
        if not want or urls != [want] or "local(" in props.get("src", ""):
            problems.append(f"vox.css：@font-face {family} {weight} 应只引用 {want or '规定的字体文件'}")
        elif not (assets / want).is_file():
            problems.append(f"vox.css 引用的 {want} 不存在，浏览器会静默换成系统字体；请重跑 scripts/build_timeline.py")
        if family == "ChillDIN" and "unicode-range" not in props:
            problems.append("vox.css：ChillDIN 的 @font-face 缺少 unicode-range，汉字会被它截走")
        seen.add((family, weight))
    problems += [f"vox.css：缺少 @font-face {family} {weight}" for family, weight in sorted(set(FACES) - seen)]
    return problems


def cue_problems(cues):
    if not cues:
        return ["字幕为空"]
    problems = []
    previous_end = 0.0
    for number, cue in enumerate(cues, 1):
        text = cue["text"]
        marks = sorted({ch for ch in text if unicodedata.category(ch).startswith("P")})
        if not text.strip():
            problems.append(f"第 {number} 条字幕是空的")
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
    index = project / "index.html"
    if not page.is_file() or not data.is_file() or not index.is_file():
        return ["缺少字幕轨或 index.html，请运行 scripts/build_timeline.py"], []
    problems = []
    if 'data-composition-src="compositions/captions.html"' not in index.read_text(encoding="utf-8"):
        problems.append("index.html 没有挂载字幕轨 compositions/captions.html")
    html = page.read_text(encoding="utf-8")
    if 'VOX.el("div", "cap"' not in html:
        problems.append("compositions/captions.html 没有用 .cap 渲染字幕")
    cues = read_config(html).get("cues") if CONFIG.search(html) else None
    if cues != json.loads(data.read_text(encoding="utf-8")):
        return problems + ["compositions/captions.html 与 captions.json 不一致，字幕被手改过；请改 script.json 后重跑 build_timeline.py"], []
    return problems + cue_problems(cues), cues


def font_file_problems(fonts, headline_text, caption_text):
    missing = [name for name in FACES.values() if not (fonts.parent / name).is_file()]
    if missing:
        return [f"缺少字体 assets/{name}，请运行 scripts/build_timeline.py" for name in missing]
    problems = []
    needed = {ch for ch in headline_text if not ch.isspace() and ch not in DIN_CHARS}
    for file in ("vox-serif-bold.woff2", "vox-serif-heavy.woff2"):
        font = TTFont(fonts / file)
        cmap, hmtx, em = font.getBestCmap(), font["hmtx"], font["head"].unitsPerEm
        lacking = sorted(ch for ch in needed if ord(ch) not in cmap)
        if lacking:
            problems.append(f"{file} 缺字 {''.join(lacking[:20])}，这些字会退回系统字体；改完文字后要重跑 build_timeline.py")
        off = [chr(cp) for cp, glyph in cmap.items()
               if is_cjk(cp) and not WIDTH_RANGE[0] * em <= hmtx[glyph][0] <= WIDTH_RANGE[1] * em]
        if off:
            problems.append(f"{file} 有 {len(off)} 个汉字宽度不是 {SCALE_X:.0%}（如 {''.join(off[:10])}）")
    if any(ord(d) not in TTFont(fonts / "chill-din.woff2").getBestCmap() for d in "0123456789"):
        problems.append("chill-din.woff2 缺少阿拉伯数字")
    alimama = TTFont(fonts / "AlimamaShuHeiTi-Bold.otf").getBestCmap()
    lacking = sorted({ch for ch in caption_text if not ch.isspace() and ord(ch) not in alimama})
    if lacking:
        problems.append(f"字幕字体阿里妈妈数黑体缺字 {''.join(lacking[:20])}，这些字会退回系统字体；请在文案里换字")
    return problems


def project_problems(project):
    assets = project / "assets"
    css_path = assets / "vox.css"
    js_path = assets / "vox.js"
    if not css_path.is_file() or not js_path.is_file():
        return ["缺少 assets/vox.css 或 assets/vox.js，请用 scripts/new_vox.sh 建工程"]
    css = css_path.read_text(encoding="utf-8")
    problems = head_problems(css) + caption_problems(css) + font_face_problems(css, assets)
    problems += family_problems(css, "vox.css")
    problems += family_problems("", "vox.js", js_path.read_text(encoding="utf-8"))
    pages = sorted((project / "compositions").glob("*.html"))
    if not pages:
        return problems + ["compositions/ 为空，请先运行 scripts/build_timeline.py"]
    sources = headline_sources(project)
    for path in sorted({*sources, *pages}):
        name = path.relative_to(project).as_posix()
        text = path.read_text(encoding="utf-8")
        markup, script = split_html(text)
        if path.parent.name == "compositions" and 'href="assets/vox.css"' not in markup:
            problems.append(f"{name} 没有引用 assets/vox.css")
        problems += family_problems(markup, name, script) + override_problems(text, name)
    caption_issues, cues = caption_track_problems(project)
    problems += caption_issues
    caption_text = "".join(cue["text"] for cue in cues)
    return problems + font_file_problems(assets / "fonts", collect_text(sources), caption_text)


def main(project):
    try:
        problems = project_problems(project)
    except (OSError, ValueError, KeyError, TypeError) as error:
        problems = [f"工程文件不完整或已损坏：{error}；请用 scripts/new_vox.sh 和 scripts/build_timeline.py 重建"]
    problems = list(dict.fromkeys(problems))
    for problem in problems:
        print(f"✗ {problem}")
    if problems:
        sys.exit(f"排版检查未通过：{len(problems)} 项")
    print("排版检查通过：思源宋体 70%、数字 ChillDIN、字幕 AlimamaSub 单行无标点")


if __name__ == "__main__":
    main(project_args("检查字体与字幕硬性规则"))
