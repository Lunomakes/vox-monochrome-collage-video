import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from vox_alignment import TimedChar, align, captions, clean, resolve_times, scene_cut, transcript_chars


def characters(text):
    return [TimedChar(c, 0.2 * i, 0.2 * (i + 1)) for i, c in enumerate(text)]


def test_align_handles_homophones_typos_and_scene_boundary():
    texts = ["火箭已经升空。", "控制中心继续通话。"]
    words = characters("火劍已經聲空控制中心繼續同畫")
    first, second = align(texts, words)
    assert "".join(ch.char for ch in first) == "火箭已经升空"
    assert second[0].start == pytest.approx(1.2)
    assert second[-1].end == words[-1].end


def test_align_interpolates_missing_chars_and_rejects_wrong_audio():
    text = "地球控制中心仍然在线"
    groups = align([text], characters("地球中心仍然在線"))
    assert "".join(ch.char for ch in groups[0]) == text
    assert groups[0][3].end == pytest.approx(groups[0][4].start)
    with pytest.raises(ValueError, match="低于"):
        align([text], characters("风筝带着小鸟飞上天空"))


def test_anchor_uses_script_text_and_leads_audio_by_a_tenth():
    chars = characters("人类第一次离开地球")
    config = {"lines": [{"at": "@离开地球", "text": "@离开地球"}],
              "rotate": {"start": "@人类", "end": 1.3}}
    assert resolve_times(config, chars, 0.2, 2) == {
        "lines": [{"at": 0.7, "text": "@离开地球"}],
        "rotate": {"start": 0.0, "end": 1.3},
    }
    with pytest.raises(ValueError, match="出现多次"):
        resolve_times({"at": "@地球"}, characters("地球离开地球"), 0, 2)
    with pytest.raises(ValueError, match="未找到"):
        resolve_times({"at": "@太阳"}, chars, 0, 2)


def test_captions_use_punctuation_and_unpunctuated_pauses():
    narration = "我们终于到了，月面的阴影比想象更深另一边就是阳光"
    chars = characters(clean(narration))
    pause_at = len("我们终于到了月面的阴影比想象更深")
    chars[pause_at:] = [TimedChar(c.char, c.start + 0.8, c.end + 0.8) for c in chars[pause_at:]]
    result = captions(narration, chars, 0, 10)
    assert [cue["text"] for cue in result] == ["我们终于到了", "月面的阴影比想象更深", "另一边就是阳光"]
    assert result[1]["end"] == pytest.approx(3.2)
    assert result[2]["start"] == pytest.approx(4.0)


@pytest.mark.parametrize("length", [5, 13, 14, 19, 26, 27, 55])
def test_long_caption_never_overflows_or_leaves_a_short_tail(length):
    narration = "星" * length + "。"
    result = captions(narration, characters(clean(narration)), 0, 20)
    assert all(5 <= len(cue["text"]) <= 13 for cue in result)
    assert "".join(cue["text"] for cue in result) == "星" * length


def test_multi_character_whisper_token_gets_bounded_times():
    words = transcript_chars([{"text": "地球，", "start": 0.9, "end": 1.5}], 1.4)
    assert [(item.char, item.start, item.end) for item in words] == [
        ("地", 0.9, 1.15), ("球", 1.15, 1.4),
    ]



def test_caption_keeps_punctuation_boundary_before_long_clause():
    narration = "发射台已经准备就绪，地面控制室还在等待最后的指令。"
    result = captions(narration, characters(clean(narration)), 0, 20)
    assert result[0]["text"] == "发射台已经准备就绪"
    assert result[1]["text"].startswith("地面控制室")
    assert all(5 <= len(cue["text"]) <= 13 for cue in result)



def test_scene_cut_snaps_to_nearby_measured_pause():
    previous = TimedChar("式", 23.75, 24.19)
    following = TimedChar("也", 24.20, 24.34)
    assert scene_cut(previous, following, [(23, 23.3), (24.217, 24.506)]) == 24.406
    assert scene_cut(previous, following, [(25, 25.4)]) == 24.19


def test_captions_cut_long_clause_at_word_boundary():
    narration = "阿姆斯特朗发现，自动导航正把飞船带向一片乱石坑。"
    result = captions(narration, characters(clean(narration)), 0, 20)
    assert [cue["text"] for cue in result] == ["阿姆斯特朗发现", "自动导航正把飞船", "带向一片乱石坑"]
    narration = "那天，全世界有六亿人守在电视机前。"
    result = captions(narration, characters(clean(narration)), 0, 20)
    assert [cue["text"] for cue in result] == ["那天全世界", "有六亿人守在电视机前"]
    narration = "两个人坐在一台薄得像锡纸的机器里，正朝月球落下去。"
    result = captions(narration, characters(clean(narration)), 0, 20)
    assert [cue["text"] for cue in result][:2] == ["两个人坐在", "一台薄得像锡纸的机器里"]
