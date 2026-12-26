#!/usr/bin/env -S uv run --with numpy
import json
import re
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import numpy as np

from vox_common import SKILL, project_args, setting_path, setting_values, write_json, write_text

RATE = 48000
STEMS = {
    "title": ("title", -19.5, 0.45), "badge": ("title", -19.5, 0.45),
    "cut": ("whoosh", -19.5, 0.75), "paper": ("paper", -18.5, 0.85),
    "shutter": ("shutter", -18.5, 0.45), "marker": ("marker", -18.5, 0.65),
    "number": ("digits", -18.0, 1.4), "credit": ("rise", -20.0, 1.2),
}
CODECS = (".wav", ".aiff", ".mp3", ".m4a", ".aac", ".flac", ".ogg")


def amplitude(db):
    return 10 ** (db / 20)


def command(args):
    return subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-y", *map(str, args)],
                          check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)


def read_pcm(path, duration=None, loop=False):
    opts = ["-stream_loop", "-1"] if loop else []
    opts += ["-i", path]
    if duration is not None:
        opts += ["-t", duration]
    result = command(["-v", "error", *opts, "-f", "f32le", "-ac", 2, "-ar", RATE, "pipe:1"])
    return np.frombuffer(result.stdout, dtype="<f4").reshape(-1, 2)


def write_pcm(path, signal):
    with wave.open(str(path), "wb") as file:
        file.setparams((2, 2, RATE, len(signal), "NONE", "not compressed"))
        for offset in range(0, len(signal), RATE):
            block = signal[offset:offset + RATE]
            file.writeframesraw((block.clip(-1, 1) * 32767).astype("<i2").tobytes())


def scale_rms(signal, target):
    rms = np.sqrt(np.mean(np.square(signal), dtype=np.float64))
    if not np.isfinite(rms) or rms <= 0:
        raise ValueError("音轨是静音或无效音频")
    return signal * (amplitude(target) / rms)


def trim_sfx(signal, seconds):
    if not len(signal):
        raise ValueError("音效文件没有采样")
    threshold = max(np.max(np.abs(signal)) * amplitude(-40), amplitude(-68))
    audible = np.flatnonzero(np.max(np.abs(signal), axis=1) > threshold)
    if not len(audible):
        raise ValueError("音效是静音")
    signal = signal[audible[0]:audible[0] + round(seconds * RATE)].copy()
    fade_in = min(96, len(signal) // 2)
    fade_out = min(2400, len(signal) // 2)
    if fade_in:
        signal[:fade_in] *= np.linspace(0.01, 1, fade_in)[:, None]
    if fade_out:
        signal[-fade_out:] *= np.linspace(1, 0, fade_out)[:, None]
    return signal / np.max(np.abs(signal))


def pick_beats(beats, duration):
    titles = [i for i, beat in enumerate(beats) if beat["type"] in {"title", "badge"} and beat["major"]]
    budget = min(12, max(1, round(duration / 15)), len(titles))
    keep = {titles[i * len(titles) // budget] for i in range(budget)}
    return [beat for i, beat in enumerate(beats)
            if beat["type"] in STEMS and (beat["type"] not in {"title", "badge"} or i in keep)]


def sfx_path(name, folders):
    for folder in folders:
        for suffix in CODECS:
            path = folder / f"{name}{suffix}"
            if path.is_file():
                return path
    raise FileNotFoundError(f"找不到 {name} 音效")


def verify_loudness(path):
    report = command(["-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"]).stderr.decode()
    summary = report.rsplit("Summary:", 1)[-1]
    integrated = re.search(r"\bI:\s*(-?[\d.]+) LUFS", summary)
    peak = re.search(r"Peak:\s*(-?[\d.]+) dBFS", summary)
    if not integrated or not peak:
        raise ValueError("ebur128 没有返回有效响度，检查配音是否为静音或太短")
    lufs, dbfs = float(integrated[1]), float(peak[1])
    print(f"ebur128：{lufs:.1f} LUFS，True Peak {dbfs:.1f} dBFS")
    if not -20 <= lufs <= -18 or dbfs >= -1.5:
        raise ValueError("响度超出 −20 至 −18 LUFS 或 True Peak ≥ −1.5 dBFS")
    return {"integrated_lufs": lufs, "true_peak_dbfs": dbfs}


def main(project):
    timeline = json.loads((project / "timeline.json").read_text())
    spec = json.loads((project / "script.json").read_text())
    duration = timeline["duration"]
    audio_dir = project / "assets/audio"
    voice = scale_rms(read_pcm(project / timeline["vo"], duration), -16.8)
    size = round(duration * RATE)
    out = np.zeros((size, 2), dtype=np.float32)
    out[:len(voice)] = voice[:size]
    del voice

    folders = [project / "assets/sfx", SKILL / "assets/sfx"]
    custom = setting_values().get("VOX_SFX_DIR")
    if custom:
        folders.insert(0, setting_path(custom))

    bgm = spec.get("bgm")
    cues = []
    with tempfile.TemporaryDirectory(dir=audio_dir) as temp:
        temp = Path(temp)
        if bgm:
            music = scale_rms(read_pcm(project / Path(bgm["path"]).expanduser(), duration, loop=True), -24)
            fade = min(RATE, len(music) // 2)
            music[-fade:] *= np.linspace(1, 0, fade)[:, None]
            write_pcm(temp / "bgm.wav", music)
            del music
            write_pcm(temp / "voice.wav", out)
            ducked = command([
                "-v", "error", "-i", temp / "bgm.wav", "-i", temp / "voice.wav", "-filter_complex",
                "sidechaincompress=threshold=0.05:ratio=2.2:attack=25:release=350:detection=rms:"
                "mix=0.8", "-f", "f32le", "-ac", 2, "-ar", RATE, "pipe:1",
            ]).stdout
            bass = np.frombuffer(ducked, dtype="<f4").reshape(-1, 2)
            out[:len(bass)] += bass
            del ducked, bass
        else:
            print("未指定 BGM，使用配音和音效")

        cache = {}
        for beat in pick_beats(timeline["beats"], duration):
            name, gain, limit = STEMS[beat["type"]]
            path = sfx_path(name, folders)
            if name not in cache:
                cache[name] = trim_sfx(read_pcm(path, 20), limit)
            start = max(0, round((beat["time"] - (0.10 if name == "whoosh" else 0)) * RATE))
            clip = cache[name][:max(0, size - start)]
            out[start:start + len(clip)] += clip * amplitude(gain)
            cues.append({"type": beat["type"], "start": start / RATE, "source": str(path)})

        peak = np.max(np.abs(out))
        if peak > 0.99:
            out *= 0.99 / peak
        write_pcm(temp / "premix.wav", out)
        loudnorm = "loudnorm=I=-19:TP=-2:LRA=7"
        analysis = command(["-i", temp / "premix.wav", "-af", loudnorm + ":print_format=json",
                            "-f", "null", "-"]).stderr.decode()
        measured = json.loads(re.findall(r'\{\s*"input_i".*?\}', analysis, re.S)[-1])
        measured_options = ":".join(f"measured_{field}={measured['input_' + field]}"
                                    for field in ("i", "tp", "lra", "thresh"))
        mix = temp / "mix.wav"
        command(["-i", temp / "premix.wav", "-af",
                 f"{loudnorm}:{measured_options}:offset={measured['target_offset']}:linear=true",
                 "-ar", RATE, mix])
        report = verify_loudness(mix)
        mix.replace(audio_dir / "vox-mix.wav")

    index = project / "index.html"
    html = index.read_text()
    html, count = re.subn(r'(id="vox-audio"[^>]+src=")[^"]+',
                          r'\g<1>assets/audio/vox-mix.wav', html)
    if count != 1:
        raise ValueError("找不到混音轨占位，请先运行 build_timeline.py")
    write_text(index, html)
    write_json(project / "audio-report.json", {"bgm": bgm, "sfx": cues, **report})


if __name__ == "__main__":
    try:
        main(project_args("按时间线混合配音、背景音乐及音效"))
    except subprocess.CalledProcessError as error:
        sys.exit(error.stderr.decode() if error.stderr else str(error))
    except (OSError, ValueError, KeyError) as error:
        sys.exit(f"混音失败：{error}")
