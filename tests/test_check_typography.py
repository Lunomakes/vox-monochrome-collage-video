import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from check_typography import caption_problems, cue_problems, family_problems, head_problems

TEMPLATE_CSS = (ROOT / "template/assets/vox.css").read_text(encoding="utf-8")


def test_template_css_follows_font_rules():
    assert head_problems(TEMPLATE_CSS) == []
    assert caption_problems(TEMPLATE_CSS) == []
    assert family_problems(TEMPLATE_CSS, "vox.css") == []


def test_template_compositions_follow_font_rules():
    for page in (ROOT / "template/compositions").glob("*.html"):
        assert family_problems(page.read_text(encoding="utf-8"), page.name) == []


def test_serif_first_family_is_rejected():
    assert family_problems('.t { font-family: "VoxSerif", serif; }', "x")
    assert family_problems('<div style="font-family: Source Han Serif SC">', "x")
    assert family_problems("el.style.fontFamily = 'PingFang SC';", "x")


def test_font_face_blocks_are_not_flagged():
    assert family_problems('@font-face { font-family: "VoxSerif"; src: url("a.woff2"); }', "x") == []


def test_head_must_start_with_din():
    assert head_problems(':root { --head: "VoxSerif", "ChillDIN"; }')
    assert head_problems(':root { --head: "ChillDIN", "VoxSerif", serif; }') == []


def test_caption_style_drift_is_reported():
    css = TEMPLATE_CSS.replace("font-size: 64px; color: #fff; -webkit-text-stroke", "font-size: 48px; color: #fff; -webkit-text-stroke")
    assert any("font-size" in problem for problem in caption_problems(css))


def test_caption_cues_must_be_short_single_line_without_punctuation():
    good = [{"start": 0.0, "end": 1.0, "text": "人类第一次"}, {"start": 1.0, "end": 2.0, "text": "站在了另一个世界上"}]
    assert cue_problems(good) == []
    assert cue_problems([{"start": 0.0, "end": 1.0, "text": "继续，还是放弃"}])
    assert cue_problems([{"start": 0.0, "end": 1.0, "text": "船上的电脑内存只有四千字节还不够"}])
    assert cue_problems([{"start": 1.0, "end": 2.0, "text": "甲乙丙丁戊"}, {"start": 1.5, "end": 3.0, "text": "甲乙丙丁戊"}])
