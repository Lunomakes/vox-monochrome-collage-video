import re
import unicodedata
from dataclasses import dataclass
from functools import lru_cache

import jieba.posseg
from pypinyin import Style, lazy_pinyin
from rapidfuzz.distance import Levenshtein

PUNCTUATION = "，。！？；：、,.!?;:…—"


@dataclass(frozen=True)
class TimedChar:
    char: str
    start: float
    end: float


def clean(text):
    return "".join(char for char in text if char.isalnum())


@lru_cache(maxsize=8192)
def phonetic(char):
    char = unicodedata.normalize("NFKC", char).casefold()
    return lazy_pinyin(char, style=Style.NORMAL)[0]


def transcript_chars(words, duration):
    result = []
    previous_end = 0.0
    for word in words:
        chars = clean(word["text"])
        if not chars:
            continue
        start = min(duration, max(previous_end, float(word["start"])))
        end = min(duration, max(start, float(word["end"])))
        step = (end - start) / len(chars)
        result.extend(TimedChar(ch, start + i * step, start + (i + 1) * step)
                      for i, ch in enumerate(chars))
        previous_end = end
    if not result:
        raise ValueError("转写未返回带时间戳的文字")
    return result


def align(narrations, words):
    source = "".join(clean(text) for text in narrations)
    left = [phonetic(ch) for ch in source]
    right = [phonetic(word.char) for word in words]
    operations = Levenshtein.opcodes(left, right)
    aligned = [None] * len(source)
    matches = [False] * len(source)
    for op, i1, i2, j1, j2 in operations:
        if op in ("equal", "replace"):
            for i, j in zip(range(i1, i2), range(j1, j2)):
                aligned[i] = TimedChar(source[i], words[j].start, words[j].end)
                matches[i] = op == "equal"

    previous_end = words[0].start
    cursor = 0
    while cursor < len(aligned):
        if aligned[cursor] is not None:
            previous_end = aligned[cursor].end
            cursor += 1
            continue
        stop = cursor + 1
        while stop < len(aligned) and aligned[stop] is None:
            stop += 1
        next_start = aligned[stop].start if stop < len(aligned) else words[-1].end
        step = (next_start - previous_end) / (stop - cursor)
        for i in range(cursor, stop):
            start = previous_end + (i - cursor) * step
            aligned[i] = TimedChar(source[i], start, start + step)
        cursor = stop

    groups = []
    offset = 0
    for number, narration in enumerate(narrations, 1):
        length = len(clean(narration))
        end = offset + length
        if not length or sum(matches[offset:end]) / length < 0.6:
            raise ValueError(f"第 {number} 场文案与转写的对齐率低于 60%，请核对配音和 narration")
        groups.append(aligned[offset:end])
        offset = end
    return groups


def scene_cut(previous, following, pauses):
    estimate = max(previous.end, following.start - 0.1)
    nearby = [(start, end) for start, end in pauses
              if start - 0.15 <= estimate <= end + 0.15
              and start <= following.start + 0.15 and end >= previous.end - 0.15]
    if nearby:
        start, end = min(nearby, key=lambda pause: abs(sum(pause) / 2 - estimate))
        estimate = max(start + 0.02, end - 0.10)
    return round(estimate, 3)


def resolve_times(value, chars, start, duration, time_field=False):
    if isinstance(value, dict):
        return {key: resolve_times(item, chars, start, duration,
                                   key in ("at", "nameAt", "start", "end"))
                for key, item in value.items()}
    if isinstance(value, list):
        return [resolve_times(item, chars, start, duration, time_field) for item in value]
    if not time_field:
        return value
    if isinstance(value, str) and value.startswith("@"):
        keyword = clean(value[1:])
        text = "".join(word.char for word in chars)
        hits = list(re.finditer(f"(?={re.escape(keyword)})", text)) if keyword else []
        if len(hits) != 1:
            reason = "未找到" if not hits else "出现多次，请写包含上下文的长词组"
            raise ValueError(f"{value} {reason}")
        value = max(0.0, chars[hits[0].start()].start - start - 0.1)
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 <= value < duration:
        raise ValueError(f"节拍时间 {value!r} 必须在场景时长 {duration:.3f}s 内")
    return round(value, 3)


def captions(narration, chars, scene_start, scene_end):
    punctuation = set()
    length = 0
    for char in narration:
        if char.isalnum():
            length += 1
        elif char in PUNCTUATION:
            punctuation.add(length)

    breaks = punctuation | {
        i for i in range(1, length) if chars[i].start - chars[i - 1].end >= 0.30
    }
    breaks.intersection_update(range(5, length - 4))
    words, position = set(), 0
    tokens = jieba.posseg.lcut(clean(narration))
    for token, following in zip(tokens, tokens[1:] + [None]):
        position += len(token.word)
        # 介词、副词、数量词、连词、单字动词要接下文，助词要贴着前文，在这些位置换行会读断
        dangling = token.flag[0] in "pdmqcu" or (token.flag[0] == "v" and len(token.word) == 1)
        if not dangling and not (following and following.flag[0] == "u"):
            words.add(position)
    costs = [float("inf")] * (length + 1)
    cuts = [0] * (length + 1)
    costs[length] = 0
    for i in reversed(range(length)):
        for size in range(5 if length >= 5 else length, min(13, length - i) + 1):
            end = i + size
            score = 1 + abs(size - 9) * 0.16 + costs[end]
            if end < length and end not in breaks:
                score += 2 if end in words else 5
            score += 8 * sum(j in breaks for j in range(i + 1, end))
            if score < costs[i]:
                costs[i], cuts[i] = score, end

    result = []
    i = 0
    while i < length:
        end = cuts[i]
        start_time = max(scene_start, chars[i].start)
        end_time = min(scene_end, chars[end - 1].end)
        if end_time <= start_time:
            raise ValueError(f"字幕「{''.join(word.char for word in chars[i:end])}」没有可用时长")
        result.append({"start": round(start_time, 3), "end": round(end_time, 3),
                       "text": "".join(word.char for word in chars[i:end])})
        i = end
    return result
