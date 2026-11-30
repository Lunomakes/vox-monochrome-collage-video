#!/usr/bin/env -S uv run --with fonttools --with brotli --with json5
import shutil
from html.parser import HTMLParser
import sys
from fontTools.ttLib import TTFont
from fontTools import subset
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.transformPen import TransformPen

SCALE_X = 0.70
from vox_common import CONFIG, SKILL, find_font, project_args, read_config


class VisibleText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hidden = None
        self.chunks = []

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style"}:
            self.hidden = tag

    def handle_endtag(self, tag):
        if self.hidden == tag:
            self.hidden = None

    def handle_data(self, text):
        if self.hidden is None:
            self.chunks.append(text)


def config_strings(value):
    if isinstance(value, dict):
        value = value.values()
    elif isinstance(value, str):
        yield from visible_text(value)
        return
    elif not isinstance(value, list):
        return
    for item in value:
        yield from config_strings(item)


def visible_text(value):
    parser = VisibleText()
    parser.feed(value)
    return parser.chunks


def collect_text(files):
    chunks = []
    for path in files:
        html = path.read_text(encoding="utf-8")
        chunks.extend(visible_text(html))
        if CONFIG.search(html):
            chunks.extend(config_strings(read_config(html)))
    extra = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789()–—-·，。！？《》“”：、"
    return "".join(sorted(set("".join(chunks)) | set(extra)))


def headline_sources(project):
    """Files whose text renders in VoxSerif; captions use AlimamaSub and are excluded."""
    pages = [p for p in sorted((project / "compositions").glob("*.html")) if p.stem != "captions"]
    covers = sorted((project / ".vox/covers").glob("*/index.html"))
    svgs = []
    for page in pages:
        html = page.read_text(encoding="utf-8")
        if CONFIG.search(html):
            svg = read_config(html).get("svg")
            if isinstance(svg, str) and (project / svg).is_file():
                svgs.append(project / svg)
    return [project / "index.html", *pages, *covers, *sorted(set(svgs))]


def required_font(name):
    path = find_font(name)
    if not path:
        raise FileNotFoundError(f"缺少 {name}，请先运行 scripts/setup.sh")
    return path


def do_subset(font, text):
    opts = subset.Options()
    opts.desubroutinize = True
    opts.layout_features = []
    opts.name_IDs = ["*"]
    s = subset.Subsetter(opts)
    s.populate(text=text)
    s.subset(font)


def condense_cjk(font, sx):
    cmap = font.getBestCmap()
    cjk_glyphs = {gname for cp, gname in cmap.items() if cp >= 0x2000 or cp == 0x00B7}
    cs = font["CFF "].cff.topDictIndex[0].CharStrings
    gs = font.getGlyphSet()
    hmtx = font["hmtx"]
    count = 0
    for name in font.getGlyphOrder():
        if name not in cjk_glyphs:
            continue
        adv, lsb = hmtx[name]
        old = cs[name]
        old.decompile()
        pen = T2CharStringPen(round(adv * sx) - old.private.nominalWidthX, gs)
        gs[name].draw(TransformPen(pen, (sx, 0, 0, 1, 0, 0)))
        cs[name] = pen.getCharString(private=old.private, globalSubrs=old.globalSubrs)
        hmtx[name] = (round(adv * sx), round(lsb * sx))
        count += 1
    return count


def rename_family(font, family, weight=None):
    names = font["name"]
    full = f"{family} {weight}" if weight else family
    postscript = full.replace(" ", "-")
    replacements = {1: family, 3: postscript, 4: full, 6: postscript, 16: family, 18: full, 21: family}
    for record in names.names:
        if record.nameID in replacements:
            record.string = replacements[record.nameID]
    if "CFF " in font:
        cff = font["CFF "].cff
        cff.fontNames = [postscript]
        for top in cff.topDictIndex:
            top.FullName, top.FamilyName = full, family


def main(project):
    out = project / "assets/fonts"
    out.mkdir(parents=True, exist_ok=True)
    text = collect_text(headline_sources(project))
    print(f"Total unique glyphs across project: {len(text)}")

    for key, fname in [("bold", "SourceHanSerifSC-Bold.otf"), ("heavy", "SourceHanSerifSC-Heavy.otf")]:
        f = TTFont(required_font(fname))
        do_subset(f, text)
        n = condense_cjk(f, SCALE_X)
        rename_family(f, "Vox Serif", key.title())
        f.flavor = "woff2"
        dst = out / f"vox-serif-{key}.woff2"
        f.save(dst)
        print(f"  {dst.name} ({dst.stat().st_size // 1024} KB, {n} CJK @ 70%)")

    din_chars = "0123456789%+,-./:"
    f_din = TTFont(required_font("ChillDINGothicVF.ttf"))
    from fontTools.varLib.instancer import instantiateVariableFont
    if "fvar" in f_din:
        axes = {axis.axisTag: 700 if axis.axisTag == "wght" else axis.defaultValue
                for axis in f_din["fvar"].axes}
        instantiateVariableFont(f_din, axes, inplace=True)
    do_subset(f_din, din_chars)
    rename_family(f_din, "Vox Numerals")
    f_din.flavor = "woff2"
    dst_din = out / "chill-din.woff2"
    f_din.save(dst_din)
    print(f"  {dst_din.name} ({dst_din.stat().st_size // 1024} KB, ChillDINGothic digits)")

    # Alimama's license restricts conversion and subsetting.
    subtitle_font = "AlimamaShuHeiTi-Bold.otf"
    shutil.copyfile(required_font(subtitle_font), out / subtitle_font)
    css = project / "assets/vox.css"
    css.write_text(css.read_text().replace(
        'fonts/alimama-sub.woff2") format("woff2")',
        'fonts/AlimamaShuHeiTi-Bold.otf") format("opentype")',
    ))
    print(f"  {subtitle_font}（原始 OTF）")
    for license_file in (SKILL / "assets/font-licenses").glob("*.txt"):
        shutil.copyfile(license_file, out / license_file.name)


if __name__ == "__main__":
    try:
        main(project_args("从项目画面文字和 CONFIG 生成字体"))
    except (OSError, ValueError) as error:
        sys.exit(f"字体生成失败：{error}")
