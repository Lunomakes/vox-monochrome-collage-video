# vox-monochrome-collage-video

**English** | [简体中文](README.zh-CN.md)

An agent skill for making vertical (1080×1920, 30fps) Vox-style black-and-white archival paper-collage documentary videos with HyperFrames + GSAP. It works for any topic: biography, tech/AI history, science, architecture, cinema, business.

![Frames from two films made with this skill](assets/preview.jpg)

*Frames from two films made with this skill: a Beethoven biography and a piece on the practical effects of 2001: A Space Odyssey.*

Works with Claude Code, Codex, and other agents that load `SKILL.md` skills.

## Install

```bash
git clone https://github.com/Lunomakes/vox-monochrome-collage-video ~/.claude/skills/vox-monochrome-collage-video
# Codex: clone into ~/.codex/skills/ instead
```

Then ask your agent: "用 vox-monochrome-collage-video 做一个关于 X 的竖屏视频".

## Workflow

1. **Lock the topic and script.**
2. **Storyboard approval**: the agent writes `STORYBOARD.md` from `templates/STORYBOARD_TEMPLATE.md` (narration, layer breakdown, on-screen keyword and asset source for every scene), then stops for your approval. No assets are sourced and no scenes are built before that.
3. **Assets**: sourced in the order real archival → AI-generated → supplied by you, then graded to one silver-gelatin look and matted. Every scene carries at least one real photo or footage layer — never just line art and text.
4. **Build, check, deliver**: align to the voiceover, compose scenes, mix SFX, run the asset-coverage and HyperFrames checks, render.

## Requirements

| Item | Notes |
|---|---|
| HyperFrames CLI, ffmpeg, Python 3 + `uv` | Render, transcode, font subsetting (`fonttools`, `brotli`), asset grading and matting (`pillow`), SFX mixing (`numpy`) |
| Fonts | `SourceHanSerifSC-Bold/Heavy.otf`, `ChillDINGothicVF.ttf`, `AlimamaShuHeiTi-Bold.otf`, installed in `~/Library/Fonts` or `$VOX_FONT_DIR`. Not bundled; check each font's license |
| SFX library | Your own. Set `$VOX_SFX_DIR` and fill `SFX_FILES` in `scripts/add_sfx_template.py` |
| Images | From public-domain archives such as Wikimedia Commons (`fetch_commons.py`), or any image-generation tool you have |

## Check your environment

Run this before the first project, and again after installing anything:

```bash
bash ~/.claude/skills/vox-monochrome-collage-video/scripts/check_env.sh
```

It checks every item below and prints a fix for anything missing. The exit code is the number of missing required items, so `0` means ready.

| Check | Passes when |
|---|---|
| Tools | `hyperframes`, `ffmpeg`, `ffprobe`, `uv`, `python3` are on `PATH` |
| Python | version 3.10 or newer |
| ffmpeg features | encoders `libx264`, `libmp3lame`; filters `ebur128`, `silencedetect`, `subtitles` (the last needs an ffmpeg built with libass) |
| Python packages | `numpy` importable; `uv` can provide `fonttools` + `brotli` + `pillow` |
| Fonts | the four font files exist in `~/Library/Fonts` or `$VOX_FONT_DIR` |
| SFX library | `$VOX_SFX_DIR` points to an existing folder (only a warning if unset) |

The file names in `SFX_FILES` are not checked; fill them in yourself.

## Contents

- `SKILL.md` — the full playbook: storyboard approval, asset pipeline, visual system, typography, pacing, B-roll sourcing (Wikimedia Commons), motion, audio mix and delivery checks.
- `scripts/check_env.sh` — environment and dependency check.
- `scripts/build_vox_fonts.py` — subsets fonts to the glyphs used and condenses CJK glyphs to 70% width.
- `scripts/audit_sfx_cues.py` — extracts global timestamps of title pops and scene cuts from a HyperFrames project.
- `scripts/add_sfx_template.py` — mixes SFX onto the base mix at those timestamps and checks loudness.
- `scripts/fetch_commons.py` — searches and downloads public-domain images from Wikimedia Commons, recording credits and licenses.
- `scripts/grade_assets.py` — grades photos into silver-gelatin background plates, or mattes chroma-green shots into transparent cutouts with a corner check.
- `scripts/check_asset_coverage.py` — pre-render gate that every scene carries a real photo or footage layer.
- `templates/` — storyboard approval sheet and film-grain overlay composition.
- `assets/` — ribbed paper texture, 6 film-grain frames and grid overlays, ready to copy into a project.

Images and B-roll pulled from Wikimedia Commons carry their own license (CC BY / CC0 etc.); credit it in your published video as required.

## License

[CC BY 4.0](LICENSE) © Lunomakes
