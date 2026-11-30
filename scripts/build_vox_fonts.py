"""Build the 3-family subset web-font bundle for a Vox monochrome collage project:
1. VoxSerif (Source Han Serif SC Bold 700 & Heavy 900) — CJK glyphs condensed to 70% horizontal width
2. ChillDIN (ChillDINGothicVF.ttf) — crisp condensed DIN-style Arabic numerals & symbols for headings/data
3. AlimamaSub (AlimamaShuHeiTi-Bold.otf) — bold geometric sans for lower-third spoken captions
"""
import os
import re
import sys
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools import subset
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.transformPen import TransformPen

SCALE_X = 0.70
FONT_DIR = Path(os.environ.get("VOX_FONT_DIR", Path.home() / "Library/Fonts"))


def collect_text(files):
    chunks = []
    for f in files:
        raw = Path(f).read_text(encoding="utf-8")
        if Path(f).name == "captions.html":
            # Include all quoted caption strings inside <script>
            chunks.append("".join(re.findall(r'"([^"]+)"', raw)))
        else:
            raw = re.sub(r"<(script|style)[\s\S]*?</\1>", "", raw)
            raw = re.sub(r"<[^>]+>", "", raw)
            chunks.append(raw)
    text = "".join(chunks)
    extra = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789()–—-·，。！？《》“”：、"
    return "".join(sorted(set(text) | set(extra)))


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


def main(out_dir, files):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    text = collect_text(files)
    print(f"Total unique glyphs across project: {len(text)}")

    # 1. Source Han Serif SC Bold & Heavy (70% horizontal condensation on CJK)
    for key, fname in [("bold", "SourceHanSerifSC-Bold.otf"), ("heavy", "SourceHanSerifSC-Heavy.otf")]:
        f = TTFont(FONT_DIR / fname)
        do_subset(f, text)
        n = condense_cjk(f, SCALE_X)
        f.flavor = "woff2"
        dst = out / f"vox-serif-{key}.woff2"
        f.save(dst)
        print(f"  {dst.name} ({dst.stat().st_size // 1024} KB, {n} CJK @ 70%)")

    # 2. ChillDINGothic (寒蝉德黑体) for Arabic numerals & data symbols
    din_chars = "0123456789%+,-./:"
    f_din = TTFont(FONT_DIR / "ChillDINGothicVF.ttf")
    do_subset(f_din, din_chars)
    f_din.flavor = "woff2"
    dst_din = out / "chill-din.woff2"
    f_din.save(dst_din)
    print(f"  {dst_din.name} ({dst_din.stat().st_size // 1024} KB, ChillDINGothic digits)")

    # 3. AlimamaShuHeiTi-Bold (阿里妈妈数黑体) for lower-third spoken captions
    f_ali = TTFont(FONT_DIR / "AlimamaShuHeiTi-Bold.otf")
    do_subset(f_ali, text)
    f_ali.flavor = "woff2"
    dst_ali = out / "alimama-sub.woff2"
    f_ali.save(dst_ali)
    print(f"  {dst_ali.name} ({dst_ali.stat().st_size // 1024} KB, AlimamaShuHeiTi captions)")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
