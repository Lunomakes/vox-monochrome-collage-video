# vox-monochrome-collage-video

**English** | [简体中文](README.zh-CN.md)

An agent skill for making vertical (1080×1920, 30fps) Vox-style black-and-white archival paper-collage documentaries with HyperFrames, on any topic: biography, tech history, science, architecture, cinema, business. You bring the voiceover; the skill handles storyboard, assets, alignment, captions, mixing and render.

![The 12 scenes of the example film](examples/apollo11/preview/overview.jpg)

*Example film "The Last Twenty Seconds" (Apollo 11 landing, 46 s, Chinese narration). Full sources in [`examples/apollo11/`](examples/apollo11/README.md), reproducible from scratch; the voiceover is generated locally with a built-in macOS voice.*

![Frames from two films made with an earlier version](assets/preview.jpg)

*Two films made with an earlier version: a Beethoven biography and a piece on the practical effects of 2001: A Space Odyssey.*

Works with Claude Code, Codex, and other agents that load `SKILL.md` skills. **macOS only.** On-screen text and docs are written for Chinese-language videos.

## Install

```bash
git clone https://github.com/Lunomakes/vox-monochrome-collage-video ~/.claude/skills/vox-monochrome-collage-video
# Codex: clone into ~/.codex/skills/ instead
cd ~/.claude/skills/vox-monochrome-collage-video && scripts/setup.sh
```

`setup.sh` checks Node.js 22+, ffmpeg, Python 3.10+, `uv`, whisper.cpp, HyperFrames 0.9.72 and its browser, and downloads three free fonts (Source Han Serif, ChillDIN Gothic, Alimama ShuHeiTi) into `~/Library/Fonts`. It shows each install command and asks first, including before installing Homebrew. The first transcription downloads a Chinese Whisper model.

Then ask your agent: "用 vox-monochrome-collage-video 做一个关于 X 的竖屏视频".

## Workflow

1. **Lock the topic and script**, then supply the voiceover. You record or generate it with any tool; the skill does not do TTS.
2. **Storyboard approval**: the agent writes `STORYBOARD.md` (narration, template, keyword and asset source per scene) and stops for your approval.
3. **Assets**: real archives first (e.g. Wikimedia Commons), graded to one silver-gelatin look, matted, with credits recorded.
4. **Build**: `build_timeline.py` transcribes the voiceover to per-character timestamps, cuts scenes, adds transitions to about half the cuts (paper sweep, flash, push-in, film flicker) and generates captions (rendered in HTML, no libass needed); `mix_audio.py` adds SFX, ducks the BGM and checks loudness.
5. **Render**: `render.sh` first enforces the typography rules (Source Han Serif condensed to 70%, digits in ChillDIN, caption style and line breaks) and stops if any fails; then it outputs the film, a web version, and portrait and landscape covers.

## Contents

| Path | What |
| --- | --- |
| `SKILL.md` | Agent entry point: workflow and rules |
| `references/` | Commands (`pipeline.md`), specs for the 11 scene templates (`scenes.md`, previews in `previews/`), style, assets, storyboard sheet |
| `template/` | HyperFrames project template: 11 scenes plus captions, grain and cover |
| `scripts/` | `setup.sh`, `new_vox.sh` (new project), `build_timeline.py`, `mix_audio.py`, `render.sh`, `check_typography.py` (typography gate), `fetch_commons.py`, `grade_assets.py`, `build_vox_fonts.py`, … |
| `assets/sfx/` | 7 CC0 sound effects, leading silence trimmed |
| `assets/font-licenses/` | OFL notices shipped with font subsets (fonts themselves are downloaded by `setup.sh`, not bundled) |
| `examples/apollo11/` | Full sources of the example film |
| `tests/` | Alignment, caption-splitting, transition and typography tests |

Personal defaults (delivery folder, watermark, your own SFX library) live outside the repo in `~/.config/vox-collage/config.env`; see `references/pipeline.md`.

## Known issues

- Only run end to end on the author's Mac. **Installation on a fresh machine has not been tested.**
- The example's `hyperframes check` reports 3 `line_unread` warnings (text on screen slightly too short: 1.23 s, 0.80 s, 1.23 s) and no errors.
- Scene 6 of the example uses a photo of NASA flight director Donald R. Puddy; whether it was taken on landing day is unverified, and the cutout has a faint smudge near the ear.
- There is no standalone transcription command for the storyboard stage yet; timing there is estimated and aligned precisely at build time.

## License

Code and docs: [CC BY 4.0](LICENSE) © Lunomakes. The bundled media below carry their own licenses and are not covered by it:

| Media | License |
| --- | --- |
| `assets/sfx/*.wav` | CC0 1.0; authors and sources in [`assets/sfx/LICENSES.md`](assets/sfx/LICENSES.md) |
| `examples/apollo11/assets/img/` | NASA, public domain; per-file sources in `assets/raw/credits.json` |
| `examples/apollo11/assets/audio/bgm_deep_haze.mp3` | "Deep Haze" Kevin MacLeod (incompetech.com), Licensed under Creative Commons: By Attribution 4.0, <https://creativecommons.org/licenses/by/4.0/> |
| Fonts (not bundled) | Source Han Serif, ChillDIN Gothic: SIL OFL 1.1; Alimama ShuHeiTi: free for commercial use |

When you make videos with images from Wikimedia Commons or elsewhere, credit them as their licenses require.
