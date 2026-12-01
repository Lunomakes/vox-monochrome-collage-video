#!/usr/bin/env -S uv run --with json5 --with jieba --with pypinyin --with rapidfuzz
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from vox_alignment import align, captions, resolve_times, scene_cut, transcript_chars
from vox_transitions import OVERLAY, SFX, assign, is_paper
from vox_common import (
    HF, SKILL, active_scene_config, asset_paths, project_args, read_config, update_config, write_json, write_text,
)

LAYERS = {"captions": 4, "grain_overlay": 3, "transitions": 2}
SCENES = {
    "title_plate", "badge_stack", "footage_square", "footage_full", "cutout_behind",
    "photo_card", "prop_showcase", "question_card", "data_compare", "diagram", "outro",
}
VOICE_TRACK = "vox-audio"
VOICE_PATH = "assets/audio/vox-voice.wav"


def merge(defaults, overrides):
    return defaults | {
        key: merge(defaults[key], value)
        if isinstance(defaults.get(key), dict) and isinstance(value, dict)
        else value for key, value in overrides.items()
    }


def ffprobe_duration(path):
    output = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=nw=1:nk=1", str(path),
    ], text=True)
    return float(output)


def voice_pauses(voice):
    result = subprocess.run([
        "ffmpeg", "-nostdin", "-hide_banner", "-i", str(voice),
        "-af", "silencedetect=noise=-39dB:d=0.12", "-vn", "-f", "null", "-",
    ], check=True, capture_output=True, text=True)
    starts = map(float, re.findall(r"silence_start: ([\d.]+)", result.stderr))
    ends = map(float, re.findall(r"silence_end: ([\d.]+)", result.stderr))
    return list(zip(starts, ends))


def transcribe(project, voice, model):
    info = voice.stat()
    key = {"path": str(voice), "size": info.st_size, "mtime_ns": info.st_mtime_ns, "model": model}
    cache = project / ".vox/transcription.json"
    if cache.is_file():
        stored = json.loads(cache.read_text())
        if stored["input"] == key:
            return stored["words"]
    with tempfile.TemporaryDirectory(prefix="vox-transcribe-") as folder:
        subprocess.run([*HF, "transcribe", str(voice), "--engine", "whisper", "--language", "zh",
                        "--model", model, "--no-runtime-install", "--dir", folder], check=True)
        transcript = Path(folder) / "transcript.json"
        if not transcript.is_file():
            raise ValueError("HyperFrames 未生成 transcript.json")
        words = json.loads(transcript.read_text())
        if not words:
            raise ValueError("HyperFrames 未返回逐字时间戳")
    write_json(cache, {"input": key, "words": words})
    return words


def instance_html(html, template, scene_id, config):
    if template != scene_id:
        html = re.sub(rf'("{re.escape(template)})(?=["-])', '"' + scene_id, html)
    if template == "diagram":
        html = html.replace("document.getElementById(CONFIG.rotate.id)",
                            'svg.querySelector("#" + CSS.escape(CONFIG.rotate.id))')
    root_id = f"{scene_id}-root"
    html = html.replace('id="root"', f'id="{root_id}"').replace("#root", f"#{root_id}")
    return update_config(html, config)


def prepare_covers(project, cover_html, config):
    index = (project / ".vox/index.html").read_text()
    scripts = "\n".join(re.findall(r'<script src="[^"]+"></script>', index))
    for name, width, height in (("portrait", 1080, 1440), ("landscape", 1440, 1080)):
        folder = project / ".vox/covers" / name
        folder.mkdir(parents=True, exist_ok=True)
        link = folder / "assets"
        if not link.exists():
            link.symlink_to("../../../assets", target_is_directory=True)
        html = update_config(cover_html, config | {"size": f"{width}x{height}"})
        if not config.get("cutout"):
            html = re.sub(r'    const person = .*?\n    Object.assign\(person.style, .*?\n', "", html)
        code = re.search(r"<script>(.*?)</script>", html, re.S)
        content = (html[:code.start()] + html[code.end():]).replace("<template>", "").replace("</template>", "")
        content = re.sub(
            r'data-width="1080" data-height="1440" data-no-timeline',
            f'data-width="{width}" data-height="{height}" data-start="0" data-duration="1"',
            content,
        )
        document = (f'<!doctype html><html lang="zh-CN"><head><meta charset="UTF-8">{scripts}'
                    f'<style>html,body{{margin:0;width:{width}px;height:{height}px;overflow:hidden}}</style>'
                    f'</head><body>{content}<script>{code[1]}'
                    'window.__timelines = {cover: gsap.timeline({paused: true}).to({}, {duration: 1})};'
                    '</script></body></html>')
        write_text(folder / "index.html", document)


def beats_for(scene, config, start, duration, transition):
    template = scene["template"]
    scene_id = scene["id"]
    beats = []

    def add(kind, at, **extra):
        if 0 <= at < duration:
            beats.append({"type": kind, "time": round(start + at, 3), "scene": scene_id, **extra})

    if transition == "paper":
        beats.append({"type": "paper", "time": round(max(0, start - 0.28), 3), "scene": scene_id})
    elif transition:
        add(SFX.get(transition, "cut"), 0)
    if transition != "paper" and is_paper({"template": template, "config": config}):
        add("paper", 0)

    for key in ("lines", "rows", "tags", "items", "cards", "labels"):
        for index, item in enumerate(config.get(key, [])):
            if "at" not in item:
                continue
            at = item["at"] + (0.14 if template == "photo_card" and key == "tags" else 0)
            if key == "items":
                add("number", at, duration=item.get("dur", 1.4))
            if key == "cards":
                add("shutter", at)
            if key == "labels":
                add("label", at)
            if key in {"lines", "tags", "rows"}:
                badge = key in {"tags", "rows"} or config.get("titleStyle") == "badge"
                add("badge" if badge else "title", at, major=item.get("major", index == 0))
                if item.get("strike"):
                    add("marker", at + 0.5)
    if config.get("callout"):
        add("marker", config["callout"]["at"])
    if template == "diagram":
        add("title", 0.2, major=True)
        add("diagram", config["strokes"]["at"])
    if template == "outro":
        add("credit", config["nameAt"])
    for prop in config.get("props", []):
        add("prop", prop["at"])
    return beats


def host(scene_id, start, end, track=1):
    style = f' style="z-index: {track * 10}; pointer-events: none"' if track > 1 else ""
    kind = "captions" if scene_id == "captions" else "graphics"
    return (
        f'      <div id="host-{scene_id}" class="clip" data-composition-id="{scene_id}" '
        f'data-composition-src="compositions/{scene_id}.html" data-start="{start:.3f}" '
        f'data-duration="{end-start:.3f}" data-track-index="{track}" data-track-kind="{kind}" '
        f'data-width="1080" data-height="1920"{style}></div>'
    )


def make_index(base, hosts, duration):
    base = re.sub(r'(data-composition-id="main"[^>]+data-duration=")[^"]+', rf'\g<1>{duration:.3f}', base)
    audio = (f'      <audio id="{VOICE_TRACK}" class="clip" src="{VOICE_PATH}" data-start="0" '
             f'data-duration="{duration:.3f}" data-track-index="5" data-track-kind="audio"></audio>')
    return re.sub(r'(?m)^      <div .*data-composition-src=.*\n(?:^      <div .*data-composition-src=.*\n)*',
                  lambda _: "\n".join([*hosts, audio, ""]), base, count=1)


def srt_time(seconds):
    ms = round(seconds * 1000)
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def check_assets(project, config):
    for path in asset_paths(config):
        if not (project / path).is_file():
            raise ValueError(f"素材不存在：{path}")


def infer_cover(configs):
    for config in configs:
        image = config.get("bg") or config.get("portrait")
        if not image and config.get("cards"):
            image = config["cards"][0]["img"]
        if not image and config.get("photo"):
            image = config["photo"]["img"]
        if not image or Path(image).suffix.lower() not in {".jpg", ".jpeg", ".png", ".webp"}:
            continue
        lines = config.get("lines") or config.get("rows") or config.get("tags")
        if not lines and config.get("title"):
            lines = [{"text": config["title"]}]
        if lines and all(len(line["text"]) <= 6 for line in lines[:2]):
            return {"bg": image, "cutout": config.get("cutout"), "lines": lines[:2]}
    return None


def main(project):
    source = project / ".vox/templates"
    spec = json.loads((project / "script.json").read_text())
    scenes = spec["scenes"]
    if not scenes:
        raise ValueError("script.json 至少需要一场")
    ids = set()
    for scene in scenes:
        scene_id = scene["id"]
        if not re.fullmatch(r"[a-z][a-z0-9_-]*", scene_id) or scene_id in {*LAYERS, "main", "root", "cover", *ids}:
            raise ValueError(f"场景 id 无效或重复：{scene_id}")
        if scene["template"] not in SCENES:
            raise ValueError(f"未知模板：{scene['template']}")
        ids.add(scene_id)

    voice = (project / Path(spec["vo"]).expanduser()).resolve()
    duration = round(ffprobe_duration(voice), 3)
    alignment = align([scene["narration"] for scene in scenes],
                      transcript_chars(transcribe(project, voice, spec.get("whisper_model", "small")), duration))
    pauses = voice_pauses(voice)
    edges = [0.0] + [
        scene_cut(previous[-1], current[0], pauses)
        for previous, current in zip(alignment, alignment[1:])
    ] + [duration]

    htmls = {template: (source / f"{template}.html").read_text() for template in {s["template"] for s in scenes}}
    plan = [{"id": scene["id"], "template": scene["template"], "transition": scene.get("transition"),
             "config": merge(read_config(htmls[scene["template"]]), scene["config"]), "span": end - start}
            for scene, start, end in zip(scenes, edges, edges[1:])]
    kinds = assign(plan)
    enters, exits = [None, *kinds], [*kinds, None]

    cover_html = (source / "cover.html").read_text()
    generated = {}
    configs = []
    cue_list, beats, entries, hosts = [], [], [], []
    for i, (scene, chars, start, end) in enumerate(zip(scenes, alignment, edges, edges[1:])):
        scene_id, template = scene["id"], scene["template"]
        span = round(end - start, 3)
        if span <= 0:
            raise ValueError(f"{scene_id} 没有可用时长")
        html = htmls[template]
        config = merge(read_config(html), scene["config"]) | {"enter": enters[i], "exit": exits[i]}
        try:
            config = resolve_times(config | {"dur": span}, chars, start, span)
            check_assets(project, active_scene_config(config))
        except ValueError as error:
            raise ValueError(f"{scene_id}：{error}") from error
        generated[scene_id] = instance_html(html, template, scene_id, config)
        configs.append(active_scene_config(config))
        hosts.append(host(scene_id, start, end))
        cue_list.extend(captions(scene["narration"], chars, start, end))
        beats.extend(beats_for(scene, config, start, span, enters[i]))
        entries.append({"id": scene_id, "template": template, "start": start, "end": end,
                        "speech_start": round(chars[0].start, 3), "speech_end": round(chars[-1].end, 3),
                        "transition": enters[i] or "cut"})

    cover = spec.get("cover") or infer_cover(configs)
    if cover:
        cover = merge(read_config(cover_html) | {"cutout": None}, cover)
        check_assets(project, cover)
        generated["cover"] = update_config(cover_html, cover)

    for layer, track in LAYERS.items():
        html = (source / f"{layer}.html").read_text()
        config = {
            "captions": {"cues": cue_list},
            "transitions": {"total": duration, "cuts": [{"at": at, "kind": kind}
                                                        for at, kind in zip(edges[1:], kinds) if kind in OVERLAY]},
        }.get(layer, {"total": duration})
        generated[layer] = update_config(html, config)
        hosts.append(host(layer, 0, duration, track))

    audio_dir = project / "assets/audio"
    audio_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=audio_dir) as folder:
        staged_voice = Path(folder) / "voice.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-i", str(voice), "-map", "0:a:0",
                        "-ar", "48000", "-ac", "2", str(staged_voice)], check=True)
        staged_voice.replace(project / VOICE_PATH)
    for scene_id, html in generated.items():
        write_text(project / "compositions" / f"{scene_id}.html", html)
    previous = project / "timeline.json"
    if previous.is_file():
        for stale in json.loads(previous.read_text())["scenes"]:
            if stale["id"] not in ids and re.fullmatch(r"[a-z][a-z0-9_-]*", stale["id"]):
                (project / "compositions" / f"{stale['id']}.html").unlink(missing_ok=True)
    write_text(project / "index.html", make_index((project / ".vox/index.html").read_text(), hosts, duration))
    if cover:
        prepare_covers(project, cover_html, cover)
    else:
        (project / "compositions/cover.html").unlink(missing_ok=True)
    write_json(project / "captions.json", cue_list)
    write_text(project / "captions.srt", "\n".join(
        f"{i}\n{srt_time(cue['start'])} --> {srt_time(cue['end'])}\n{cue['text']}\n"
        for i, cue in enumerate(cue_list, 1)
    ))
    write_json(previous, {"duration": duration, "vo": VOICE_PATH, "scenes": entries,
                          "beats": sorted(beats, key=lambda beat: beat["time"])})
    subprocess.run([str(SKILL / "scripts/build_vox_fonts.py"), str(project)], check=True)
    subprocess.run([str(SKILL / "scripts/check_typography.py"), str(project)], check=True)
    print(f"时间线已生成：{len(scenes)} 场，{len(cue_list)} 条字幕，{duration:.3f}s")


if __name__ == "__main__":
    try:
        main(project_args("对齐中文配音并生成 HyperFrames 时间线"))
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        sys.exit(f"时间线生成失败：{error}")
