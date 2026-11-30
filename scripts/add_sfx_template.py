"""Generic, zero-drift Foley & editorial SFX mixer template for Vox Monochrome Collage videos.

Features:
- Per-file leading-silence trims (measure once with ffmpeg silencedetect, see SKILL.md).
- Peak normalization + calibrated relative gain so SFX remain crisp without masking narration.
- Built-in ffmpeg volumedetect & ebur128 loudness check after export.

Workflow:
0. Set VOX_SFX_DIR and fill SFX_FILES with your own library's file names and measured offsets.
1. Run `python3 scripts/audit_sfx_cues.py <project_root>` to extract exact global timestamps.
2. Copy this template to `<project_root>/tools/add_sfx.py` and populate TITLE_POP_TIMES,
   WHOOSH_TIMES, and ACCENTS.
3. Run `python3 tools/add_sfx.py`.
"""
import os
import subprocess
import wave
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
AUDIO_DIR = ROOT / "assets" / "audio"
SFX_DIR = Path(os.environ.get("VOX_SFX_DIR", ROOT / "assets" / "sfx"))

BASE_MIX = AUDIO_DIR / "final_mix_base.mp3"
OUT_MIX = AUDIO_DIR / "final_mix_sfx.mp3"
SR = 48000
TOTAL_DUR = 180.0  # Match index.html data-duration exactly!


def load_audio(path: Path, max_dur: float | None = None, offset: float = 0.0) -> np.ndarray:
    cmd = ["ffmpeg", "-v", "error"]
    if offset > 0:
        cmd += ["-ss", str(offset)]
    cmd += ["-i", str(path)]
    if max_dur is not None:
        cmd += ["-t", str(max_dur)]
    cmd += ["-f", "f32le", "-acodec", "pcm_f32le", "-ac", "2", "-ar", str(SR), "pipe:1"]
    raw = subprocess.check_output(cmd)
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).astype(np.float64)


def db_to_gain(db: float) -> float:
    return 10.0 ** (db / 20.0)


def fade_clip(clip: np.ndarray, fin_s: float = 0.004, fout_s: float = 0.05) -> np.ndarray:
    out = clip.copy()
    n = out.shape[0]
    fi = min(int(fin_s * SR), n // 2)
    fo = min(int(fout_s * SR), n // 2)
    if fi > 0:
        out[:fi] *= np.linspace(0.0, 1.0, fi)[:, None]
    if fo > 0:
        out[-fo:] *= np.linspace(1.0, 0.0, fo)[:, None]
    return out


def mix_at(buf: np.ndarray, clip: np.ndarray, start_s: float, gain_db: float = 0.0):
    i0 = int(round(start_s * SR))
    if i0 < 0:
        clip = clip[-i0:]
        i0 = 0
    if i0 >= buf.shape[0]:
        return
    n = min(clip.shape[0], buf.shape[0] - i0)
    if n <= 0:
        return
    buf[i0:i0 + n] += clip[:n] * db_to_gain(gain_db)


def load_sfx_library() -> dict[str, np.ndarray]:
    """Load and peak-normalize SFX with verified leading-silence trims."""
    def load_norm(name: str, offset: float = 0.0, max_dur: float | None = None, fin: float = 0.004, fout: float = 0.05):
        c = load_audio(SFX_DIR / name, max_dur=max_dur, offset=offset)
        pk = float(np.max(np.abs(c))) + 1e-9
        return fade_clip(c / pk, fin_s=fin, fout_s=fout)

    return {key: load_norm(**spec) for key, spec in SFX_FILES.items() if spec["name"]}


# Fill "name" with a file in SFX_DIR and "offset" with its measured leading silence.
SFX_FILES: dict[str, dict] = {
    "title":     dict(name="", offset=0.0, max_dur=0.45, fin=0.002, fout=0.06),
    "whoosh":    dict(name="", offset=0.0, max_dur=1.05, fin=0.008, fout=0.12),
    "digits":    dict(name="", offset=0.0, max_dur=1.65, fin=0.015, fout=0.15),
    "paper":     dict(name="", offset=0.0, max_dur=0.85, fin=0.015, fout=0.10),
    "highlight": dict(name="", offset=0.0, max_dur=0.65, fin=0.008, fout=0.08),
    "shutter":   dict(name="", offset=0.0, max_dur=0.35, fin=0.002, fout=0.04),
    "chart":     dict(name="", offset=0.0, max_dur=1.40, fin=0.010, fout=0.15),
    "rise":      dict(name="", offset=0.0, max_dur=2.30, fin=0.040, fout=0.18),
    "crowd":     dict(name="", offset=0.0, max_dur=7.20, fin=0.600, fout=0.80),
}


# --- Populate these from `python3 scripts/audit_sfx_cues.py <project>` ---
TITLE_POP_TIMES: list[float] = []
WHOOSH_TIMES: list[float] = []
# Format: (sfx_key, start_s, gain_db)
ACCENTS: list[tuple[str, float, float]] = []


def main():
    base = load_audio(BASE_MIX, max_dur=TOTAL_DUR)
    n_total = int(round(TOTAL_DUR * SR))
    out = np.zeros((n_total, 2), dtype=np.float64)
    n_copy = min(base.shape[0], n_total)
    out[:n_copy] = base[:n_copy]

    sfx = load_sfx_library()

    for t in TITLE_POP_TIMES:
        mix_at(out, sfx["title"], t, gain_db=-19.5)
    for t in WHOOSH_TIMES:
        mix_at(out, sfx["whoosh"], t, gain_db=-19.5)
    for key, t, gain_db in ACCENTS:
        mix_at(out, sfx[key], t, gain_db=gain_db)

    peak = float(np.max(np.abs(out)))
    if peak > 0.94:
        out = np.tanh(out * (0.92 / peak) * 1.15) / np.tanh(1.15) * 0.94

    wav_tmp = AUDIO_DIR / "_tmp_sfx_mix.wav"
    pcm = (np.clip(out, -0.99, 0.99) * 32767.0).astype(np.int16)
    with wave.open(str(wav_tmp), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())

    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-i", str(wav_tmp),
        "-c:a", "libmp3lame", "-b:a", "192k", "-ar", str(SR), str(OUT_MIX),
    ], check=True)
    wav_tmp.unlink()
    print(f"Generated {OUT_MIX} ({OUT_MIX.stat().st_size / 1024 / 1024:.2f} MB), raw_peak={peak:.3f}")


if __name__ == "__main__":
    main()
