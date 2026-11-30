---
name: vox-monochrome-collage-video
description: End-to-end, topic-agnostic production workflow for vertical 9:16 (1080x1920, 30fps) Vox-style monochrome archival paper-collage documentary videos using HyperFrames + GSAP + Python font subsetting + real archival photos, matted cutouts and B&W B-roll + zero-drift Foley/SFX. Storyboard-first: drafts a scene-by-scene storyboard for user approval before sourcing assets. Works for any genre (biography, tech/AI history, science, architecture, cinema, business/design). Use when the user asks for a Vox 风格 / Vox 黑白拼贴 / 黑白档案拼贴 / 纸张拼贴纪录片 / 竖屏人物或历史解读视频, or picks the Vox monochrome collage style from the 视频风格库.
---

# Vox Monochrome Archival Collage Video Playbook (v2.5 · Topic-Agnostic)

A repeatable, cross-agent (Claude Code / Codex / Antigravity) production workflow for building full-screen vertical (`1080×1920`, `30fps`) monochrome paper-collage documentary videos with HyperFrames + GSAP — adaptable to **any subject matter**.

**Before the first step of a project**, run `bash scripts/check_env.sh` from this skill's folder. If it exits non-zero, show the user the missing items and their fixes, and do not start rendering until they are resolved.

## 0. Topic Adaptation Blueprint & Asset Priority Hierarchy

**Asset Priority Iron Rule (Applies to the Entire Film)**:
- **Real person / original film & archival footage > AI-generated realistic person/scene > abstract symbolic/graphic visuals**.
- Whenever narration mentions a specific person, film, or historical moment, prioritize real archival portraits or real original footage over AI reconstructions or symbolic props. Never bury strong original footage under heavy synthetic overlays or distracting fake canvas bars.

Before generating assets, map the topic to its **Archival Material Grammar** while keeping the core 2-surface monochrome discipline intact:

| Genre / Topic | Dark Archival Stage (`#0a0a0a`–`#100f0e`) | Light Paper Surface Ruling (`opacity: 0.22`) | Signature Real-Photo Props (3–5 max) |
| :--- | :--- | :--- | :--- |
| **Music / Biography** | Concert halls, studies, antique instruments | Curved musical staff lines | Baton, ear/instrument cutout, handwritten score/letter |
| **Tech / AI / Computing** | Server rooms, dark labs, vintage CRT/punchcards | Subtle isometric/drafting grid or monospace ticks | Vacuum tube, floppy disk, vintage mouse, circuit board |
| **Architecture / Design** | Brutalist concrete, drafting studios, silhouettes | Architectural blueprint dimension lines & crosshairs | Brass compass, T-square, scale model, vintage camera |
| **Science / Space** | Deep-sky monochrome, observatories, lab macro | Polar star-chart / coordinate reticle lines | Brass telescope lens, chalkboard formula, slide rule |
| **Business / Cinema** | Newsrooms, trading floors, 35mm darkrooms | Editorial newspaper column rules / film sprocket border | 35mm film strip, vintage telephone, ticker tape, clapperboard |

- **Accent Highlight Color**: Default to Vox signature archival yellow **`#FDDE2C`**. Only override when strongly genre-motivated (e.g., vermilion `#FF4B3E` for thriller/cinema tension), and never use more than 1 accent color per film.

## 1. Workflow Order & Storyboard Confirmation Gate

**Order**: topic + script locked → **storyboard → STOP for user confirmation** → assets (§2) → voiceover timing (§8) → compositions → verification & delivery (§9).

Once the topic and narration copy are final, do NOT source assets or write any HTML yet. First write `<project>/STORYBOARD.md` in Chinese from `templates/STORYBOARD_TEMPLATE.md`, show it to the user, and end the turn waiting for approval. Revise and re-show until they approve; only an explicit go-ahead (or a user who said up front to skip confirmation) opens §2.

The storyboard must already obey this playbook, so approval means it can be built as written:
- **One row per scene**: estimated timecode (from VO if recorded, else ~4.5 Chinese characters per second), the verbatim narration, the canvas (dark stage / ribbed paper), back / mid / front layers with the kinetic technique, the on-screen keyword (2–6 characters, full sentence only for quotes and rhetorical questions), and the asset with its intended source.
- **Every scene names a concrete photographic layer** (real archival → AI generated → user-supplied, per the Iron Rule); chart-only scenes are marked as such and stay ≤20%.
- **Budgets visible in the metrics block**: 2.5–5.5s per beat, 2–4 color-block badges, 3–5 prop moments, distinct B-roll per beat.
- **End with the open decisions** the user should weigh in on (real vs generated for a key person, accent color, anything cut for length).

After approval, the storyboard's asset column becomes the §2 asset manifest.

## 2. Mandatory Asset Pipeline (Before Writing Any Composition)

The style lives in real photographic layers. A scene built only from SVG line art and text is a **failed scene**, not a minimalist choice.

**Hard rules**
- **Every scene carries ≥1 photographic layer**: a graded background plate, a real archival photo, a matted cutout, or B-roll footage. Only a pure data-chart scene may opt out (`data-asset-exempt="chart"` on its root, **≤20% of scenes**), and it still sits on `tex_ribbed_paper.jpg`.
- **Default scene stack**: photo plate (`z-index: 1`) → headline (`2`) → subject cutout (`3`) → SVG overlays (`4`) → grain (`20`).
- **SVG is overlay-only**: callout arrows, waveforms, charts, ruling lines, masks. Never draw people, objects, buildings or places as SVG/CSS shapes in place of photos.
- **No images available → stop.** If you can neither download nor generate images, ask the user to supply photos or enable an image tool. Never fall back to line art.

**Step 1 — Asset manifest** (`assets/manifest.md`, carried over from the approved storyboard, before any HTML): one row per layer — `scene | VO line | layer (bg / archival photo / cutout / B-roll / prop) | file | source URL or "generated" | license`. A 2.5–3 min film typically needs **6–10 bg plates, 8–14 archival photos or cutouts, 6–12 B-roll clips, 3–5 props**.

**Step 2 — Source in Iron-Rule order**
1. **Real archival** (Wikimedia Commons, built-in script; credits auto-saved to `credits.json`):
   ```bash
   python3 scripts/fetch_commons.py search "<1-2 English keywords>" [--type video]
   python3 scripts/fetch_commons.py get "File:<title>" assets/raw/<name>.jpg
   ```
   Other public-domain sources worth checking: NASA Image Library, Library of Congress, Internet Archive, Europeana, The Met Open Access. Record URL + license in the manifest.
2. **AI generation** with whatever image tool is available (Codex / ChatGPT image gen, Gemini, Seedream / 即梦, Midjourney, the `media-use` skill…). Never invent the likeness of a real named person when a real portrait exists.
   - Background plate: `Black-and-white silver-gelatin archival photograph, <place, era>, vertical 9:16, deep shadows, visible film grain, shallow depth of field, no text, no logos, no modern objects.`
   - Cutout / prop: `Black-and-white archival photograph of <person or object>, complete silhouette, isolated on a flat pure #00FF00 chroma-green background, even lighting, no cast shadow on the background, nothing touching the frame edge.`
3. **User-supplied photos.**

   A real photo that needs a cutout and has no alpha: `uvx rembg i in.jpg out.png` if available, otherwise regenerate the subject on chroma green.

**Step 3 — Grade & matte everything to one look**
```bash
uv run --with pillow --with numpy python scripts/grade_assets.py bg  assets/raw/x.jpg assets/img/bg_x.jpg   # add --size 1080x1080 for Mode A
uv run --with pillow --with numpy python scripts/grade_assets.py cut assets/raw/y.png assets/img/cut_y.png  # must print corners=[0, 0, 0, 0] OK
```

**Step 4 — Starter kit shipped with this skill**: copy the starter files (`tex_ribbed_paper.jpg`, `grain_0..5.png`, `fx_grid_1080x1080.png`, `fx_grid_1080x1920.png`) into `<project>/assets/img/`; copy `templates/grain_overlay.html` into `compositions/` and replace `__TOTAL_DURATION__` with the root `data-duration`.

**Step 5 — Asset contact sheet**: tile every graded asset into one image and inspect it (anachronisms, mismatched grade, green fringes) before composing scenes.

**Gate**: `python3 scripts/check_asset_coverage.py <project>` must report **0 problems** — run it after composing and again before render.

## 3. Visual Identity & Color System

- **Format**: Full-screen `1080×1920` (9:16), `30fps`, `CRF 16` master MP4 + `CRF 23 -movflags +faststart` web preview MP4.
- **Two Alternating Visual Surfaces**:
  - **Dark Archival Stage (`#0a0a0a` – `#100f0e`)**: High-contrast silver-gelatin B&W photography (`contrast(1.08–1.16)`, `brightness(0.60–0.80)`), subtle radial dark scrims behind text, foreground subject cutouts with grounded drop shadows.
  - **Light Ribbed Archival Paper (`#d6d3cc`, `tex_ribbed_paper.jpg`)**: Used for timeline rewinds, central rhetorical questions, prop showcases, and outro credits. Overlay subtle genre-appropriate SVG ruling lines (`opacity: 0.22`).
- **Highlight Color & Cine-Halation Bloom**:
  - On **dark backgrounds**: soft multi-layer halation bloom (`text-shadow: 0 0 12px rgba(253,222,44,0.80), 0 0 34px rgba(253,222,44,0.46), 0 5px 18px rgba(0,0,0,0.92)`).
  - On **light ribbed paper**: **NO text stroke** — clean `#FDDE2C` with soft drop-shadow + warm glow (`text-shadow: 0 4px 14px rgba(0,0,0,0.48), 0 1px 4px rgba(0,0,0,0.34), 0 0 22px rgba(253,222,44,0.55)`).
- **Global Film Grain Overlay**: Persistent subtle monochrome grain texture (`templates/grain_overlay.html` + shipped `grain_0..5.png`, `z-index: 20`, `pointer-events: none`) over the full timeline.
- **Dual Footage Framing Grammar (Mode A + Mode C Hybrid)**:
  - **Mode A — Fixed `1:1` Square Box (`1080×1080`, `y ≈ 260`)**: Blurred darkened ambient `9:16` backdrop + crisp `1:1` central frame (`1px–2px` subtle hairline border). If the source footage aspect ratio does not match `1:1`, **scale to `cover` (fill the entire square)** — never leave skinny letterbox strips. Ideal for structured callout badges and spatial framing.
  - **Mode C — Full-Bleed `9:16` (`1080×1920` `cover` fill)**: Ideal for high-impact immersive shots, climaxes, and iconic match cuts.
  - **Serious-Tone Optical Look (Mood-Gated, for both Mode A & Mode C)**: On serious, investigative, or high-tension narration beats, apply **radial Quick Chromatic Aberration** (sharp center, R `+1.1%` / B `-1.1%` edge dispersion) + **optical lens vignette** + **fine `6px` micro-grid overlay (`~14%` opacity)**.

## 4. Typography System (3-Font Architecture)

Use `scripts/build_vox_fonts.py` to subset all project HTMLs into fast local `.woff2` files (re-run whenever ANY copy changes). Install the three source fonts yourself (they are free but not bundled; check each license): the script reads them from `~/Library/Fonts`, or from `$VOX_FONT_DIR` if set.

1. **Main Editorial Headlines (`VoxSerif`)**:
   - Source: `SourceHanSerifSC-Bold.otf` (700) & `SourceHanSerifSC-Heavy.otf` (900).
   - **Mandatory 70%–75% horizontal condensation** (`scale_x = 0.70`) applied directly to CJK glyph geometry via `fontTools` — and enforced in all PIL/cover/preview graphics as well (never fall back to uncondensed 100%-wide Source Han Serif).
2. **Arabic Numerals & Data (`ChillDIN`)**:
   - Source: `ChillDINGothicVF.ttf` (`unicode-range: U+0025, U+002B-002F, U+0030-003A` — digits plus `% + , - . / :`).
   - Always listed first in `font-family: "ChillDIN", "VoxSerif", serif;` so years, ages, percentages, and chart metrics automatically render in crisp DIN-style condensed numerals.
3. **Voiceover Subtitles (`AlimamaSub`)**:
   - Source: `AlimamaShuHeiTi-Bold.otf`, pure white fill + crisp black outline (`Fontsize: 64`, `Outline: 5`, `Shadow: 2`, `MarginV: 376` at `1080×1920`, ink `y ≈ 1485..1544`).
   - **Formatting rules**: Strictly **1 line**, **5–13 Chinese characters** per cue, **ZERO punctuation** (split natural pauses into separate cues).
   - **Delivery**: Keep clean `.srt`/`.ass` source files, AND burn subtitles (plus your optional `1080×1920` RGBA watermark PNG, `overlay=0:0`) into the final published MP4 in `<OUTPUT_ROOT>/<视频主题>/`. Ask the user for `OUTPUT_ROOT` and the watermark path on the first project if they are not already known.

## 5. Editorial Copy & Graphic Rules

- **No decorative top labels**: Do NOT add `01/02/03 METHOD`, `ACT I`, or English micro-headers at the top of frames.
- **Keyword vs. Connected Quote rule**:
  - For normal narrative beats, display **only 2–6 character core keywords** with the key phrase in `#FDDE2C`.
  - For tightly coupled famous quotes, core rhetorical questions, or poetic outros, display the **complete sentence** in a clean 2–3 line kinetic hierarchy synced to VO syllables (never leave an empty portrait/background hanging silently for >5s during narration!).
- **Depth, Layout & 6 Approved Kinetic Techniques**:
  - **1. Text Behind Subject**: Sandwich giant kinetic headlines (`z-index: 2`) behind foreground subject cutouts (`z-index: 3`) so hair/shoulders/props partially overlap the letters.
  - **2. DOF Rack-Focus Reveals**: Animate headlines in with `filter: blur(12px) -> blur(0px)` + `scale: 1.10 -> 1.0` (`power3.out`, `0.40–0.48s`).
  - **3. Edge-Hugging Asymmetric Layout + `skew`/`rotate`**: Headlines do NOT have to sit dead-center; align them along subject contours, architectural diagonals, or frame edges with subtle `skewX`/`rotate` energy when it fits the motion.
  - **4. Frame-Boundary Anchoring & Multi-Strip Stacks**: Anchor stacked callouts or big figures cleanly along the inner/side edge of Mode A's `1:1` square box or across multi-strip cinema frames. Keep `≥ 50–60px` bottom breathing margin inside the `1:1` box so badges are never clipped by the frame edge.
  - **5. Tight `10pt` Color-Block Sweep Badges (Strict Restraint Budget)**: Treat `#101010` (white text) or `#FDDE2C` (dark `#0e0e0e` text) matte rectangles (`scaleX(0 -> 1)`, tight **`10pt` / `~13px` padding** around exact glyph ink bounds) as **high-emphasis punctuation, NEVER the default style for every scene**. Cap color-block badges to **at most 2–4 key turning points or stacked callouts per 2.5–3 min film (~20–30% of scenes)**; keep the remaining **70–80%** in clean borderless typography (dark-stage halation text, light-paper ink + yellow highlight, or Text-Behind-Subject) so each color block actually lands with weight.
  - **6. Hand-Drawn SVG Callout Arrows**: Use minimal `stroke-dashoffset` curved pointer arrows to spotlight concrete visual details on diagrams or stills. *(Do NOT add decorative corner registration crosshairs `+`.)*
- **Restrained Real-Photo Prop Replacements**:
  - Limit to **3–5 moments per 3-minute film** — never spam flat SVGs.
  - Source/generate grainy monochrome real-photo cutouts on `#00FF00` chroma background and matte + grade them with `scripts/grade_assets.py cut` (§2, `corners=[0, 0, 0, 0]` verified).

## 6. Pacing, Shot Density & Real Archival B-Roll

- **Hard Static-Hold Ceiling (5–6s Max)**:
  - Target **2.5–5.5 seconds per visual beat** (30–45 distinct beats per 3-minute film).
  - **Never hold a single static shot or empty frame longer than ~5–6 seconds** without introducing a B-roll cutaway, punch-in reframing, kinetic quote progression, or animated data reveal.
- **Real Archival B-Roll Sourcing (Wikimedia Commons CC BY / CC0)**:
  - Query Wikimedia Commons API (`action=query&list=search&srsearch=<1-2 keywords> filetype:video&srnamespace=6`). Short 1–2 word queries yield far better hits than long phrases.
  - **Download sequentially** (never blast parallel `ffmpeg` requests to `upload.wikimedia.org` or you will hit HTTP `429 Too Many Requests`). Use `-ss` and `-t` before `-i` to stream only the needed 5–8s slice.
  - Transcode every clip uniformly to `1080×1920`, `30fps`, muted (`-an`), monochrome high-contrast archival grade:
    ```bash
    ffmpeg -y -v error -user_agent "VoxDoc/1.0" -ss <start> -i "<url>" -t <dur> -an \
      -vf "scale=-2:1920,crop=1080:1920,fps=30,format=gray,eq=contrast=1.22:brightness=-0.04,format=yuv420p" \
      -c:v libx264 -preset medium -crf 18 assets/video/broll_<name>.mp4
    ```
  - **Mandatory Visual Vet**: Extract 1 frame (`-ss 1.5 -frames:v 1`) from every downloaded clip and inspect it visually for anachronisms (modern logos, nametags, casual clothes, plastic chairs, studio mics) before using it.
  - **Zero Clip Repetition**: Every `<video>` beat in the film must use a **distinct** video file — never reuse the same B-roll file twice.
- **HyperFrames `<video>` & `<img>` Gotchas**:
  - Every `<video>` element with `data-start` **MUST** have a unique `id="..."` attribute (`media_missing_id` error otherwise).
  - Avoid duplicate `<img>` elements with identical `src` inside the same composition (`duplicate_media_discovery_risk`); share one background `<img>` and toggle its `opacity`/`filter` via GSAP.

## 7. Smooth Motion, Articulated Cutouts & Deterministic Waveforms

- **Continuous Motion Only**: Never use `steps()` on long background pans or cutout drifts. Use smooth `ease: "none"` continuous camera/parallax drift (`scale: 1.0 -> 1.08`, subtle `x`/`y` parallax).
- **Articulated Limb Splitting**:
  - Plot a coordinate grid over the source RGBA cutout, cut strictly at the anatomical joint with a soft circular overlap cap (`GaussianBlur(2px)`), and visually inspect a 2-up rotated check (`-12°` vs `+12°`) before use.
- **Deterministic Data & Waveform Visualizations**:
  - Never use static lines to represent dying sound, signals, or metrics.
  - Drive dynamic SVG `<path>` waveforms (multi-harmonic sine superposition with smooth amplitude decay to flatline + fade-out), counters, and `scaleX` bar charts via a **GSAP proxy object `onUpdate`** (`tl.fromTo(state, { p: 0 }, { p: 1, ease: "none", onUpdate: render })`) so HyperFrames' frame-by-frame deterministic seeking renders every frame cleanly without `requestAnimationFrame` jitter.

## 8. Zero-Drift Audio & Real Foley SFX Pipeline

- **Voiceover First**: Lock the master timeline and standalone `.srt`/`.ass` to exact VO timestamps before animating scenes.
- **Mandatory Leading-Silence Trimming**:
  - Never assume an SFX file starts at `t = 0.000s`! Always inspect waveform onset first.
  - Bring your own SFX library (set `$VOX_SFX_DIR`) and fill one file per role in `SFX_FILES` inside `scripts/add_sfx_template.py`. Measure each file's leading silence once and record it as `offset`:
    ```bash
    ffmpeg -i "<sfx>" -af silencedetect=noise=-45dB:d=0.02 -f null - 2>&1 | grep silence_end | head -1
    ```
  - Roles and typical clip lengths (`max_dur`): `title` polaroid/shutter pop for kinetic titles (`~0.45s`), `whoosh` scene transition (`~1.05s`), `highlight` marker stroke (`~0.65s`), `shutter` camera click (`~0.35s`), `paper` paper rustle (`~0.85s`), `digits` number roll (`~1.65s`), `chart` data/graphic unfold (`~1.40s`), `rise` building whoosh (`~2.30s`), `crowd` ambient room tone (`~7.2s`). Some downloaded packs carry 0.5–2.5s of leading silence — an unmeasured offset will make every cue land late.
- **Automated Zero-Drift Timestamp Extraction**:
  - Run `python3 scripts/audit_sfx_cues.py <project_root>` to automatically compute exact `scene_start + local_tl_time` for every kinetic title pop and scene cut across `index.html` + `compositions/*.html`, then feed those exact arrays into `scripts/add_sfx_template.py`.
- **Loudness & Restrained SFX Calibration Gate**:
  - **Restrained Title-Pop Frequency**: Do NOT fire a pop SFX on every subtitle or minor line. Limit kinetic title pops to **8–12 major chapter/punchline beats** per 2.5–3 min film (`-19.0` to `-19.5 dB`).
  - **Audible, Sidechain-Ducked BGM**: Keep cinematic/documentary BGM clearly audible (`-23.5` to `-25.0 dB` RMS against `-16.8 dB` RMS VO, with smooth `~4.5 dB` RMS sidechain ducking under active speech so music breathes naturally during pauses).
  - Peak-normalize each trimmed SFX before applying relative gain (`-19.5 dB` for major title pops & scene whooshes, `-17.5` to `-18.5 dB` for editorial Foley accents like shutter/paper/highlight/rise).
  - Verify final mix with `ffmpeg -i final_mix_sfx.mp3 -af "volumedetect,ebur128=peak=true" -f null -` to confirm target broadcast loudness (`-18` to `-20 LUFS`), zero clipping (`Peak < -1.5 dBFS`), and crisp VO intelligibility.

## 9. Verification, Render, Cover & Cleanup Gate

1. **Rebuild fonts** after any copy change (caption strings quoted inside `compositions/captions.html`'s `<script>` are collected too; all other HTML is scanned as visible text):
   ```bash
   uv run --offline --with fonttools --with brotli python scripts/build_vox_fonts.py <project>/assets/fonts <project>/index.html <project>/compositions/*.html
   ```
2. **Asset & Lint Gate**: `python3 scripts/check_asset_coverage.py <project>` reports 0 problems, and `hyperframes check <project>` (lint + runtime + layout) resolves to **0 errors**.
3. **Visual Snapshot Gate**: Capture key frames across every scene, B-roll cut, and animated SVG beat via `hyperframes snapshot`, stitch into contact sheets, and inspect visually before rendering full MP4.
4. **Non-Destructive Versioned Render**: Write to versioned filenames (`v1`, `v2`, ...) + transcode `-web.mp4` (`-crf 23 -movflags +faststart`) + verify with `ffprobe`.
5. **Standard Vox Delivery Package (`<OUTPUT_ROOT>/<视频主题>/`)**:
   Every completed project MUST create a dedicated subfolder named after the video's theme inside `<OUTPUT_ROOT>` containing:
   - **Final Published MP4** (with **burned-in `AlimamaSub` subtitles** matching `MarginV: 376, Fontsize: 64, Outline: 5` AND the optional watermark PNG overlay at `0:0`, plus optional `-web.mp4` preview).
   - **Both Covers**: `竖版封面.png` (`1080×1440`, 3:4) AND `横版封面.png` (`1440×1080`, 4:3) using `70%` condensed `SourceHanSerifSC-Heavy` Text-Behind-Subject over a real graded photo or cutout (never a text-only or SVG-only cover). No co-branding lockup.
   - **Publishing Copy**: `发布文案.md` (3 hook-aligned title options, scannable body copy, and curated hashtags).
6. **Post-Approval Cleanup**: Once the user approves the final cut, remove obsolete `v1..vN-1` MP4s, debug snapshot folders, rejected B-roll clips, and `assets/raw/` chroma intermediates so the project stays lean and re-renderable.
