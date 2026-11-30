---
name: vox-monochrome-collage-video
description: Make a vertical 9:16 (1080x1920, 30fps) Vox-style monochrome archival paper-collage documentary video on any topic (biography, tech history, science, architecture, cinema, business) from the user's own voiceover, using 11 ready-made HyperFrames scene templates, automatic transcription-based timing and captions, a bundled CC0 SFX pack, BGM ducking and one-command render with covers. macOS only. Storyboard-first: drafts a scene table for user approval before sourcing assets. Use when the user asks for a Vox 风格 / Vox 黑白拼贴 / 黑白档案拼贴 / 纸张拼贴纪录片 / 竖屏人物或历史解读视频, or picks the Vox monochrome collage style from a video style library.
---

# Vox 黑白档案拼贴视频

竖屏 `1080×1920`、`30fps` 的黑白档案拼贴纪录片：暗场档案照和罗纹纸两种画面交替，用真实照片、抠图和 B-roll 叠出层次，关键词在念到时入场。底层是 HyperFrames，渲染遵守它的契约（`check`、`snapshot`、`render`）。

配音由用户自带，可以自己录，也可以用任何工具生成。本 skill 不提供 TTS，只负责对齐和后期。

| 文件 | 内容 |
| --- | --- |
| [references/pipeline.md](references/pipeline.md) | 命令、`script.json` 写法、BGM、本机设置 |
| [references/scenes.md](references/scenes.md) | 11 个场景模板与全片层的规格和 CONFIG 字段。预览图在 `references/previews/`，`_all.jpg` 是总览 |
| [references/style.md](references/style.md) | 素材优先级、题材对照、屏幕文字、节奏 |
| [references/assets.md](references/assets.md) | 找图、生成、调色、抠图、B-roll |
| [references/storyboard_template.md](references/storyboard_template.md) | 分镜确认表 |
| `template/` | 工程模板，由 `scripts/new_vox.sh` 复制，不要直接改 |
| [examples/apollo11/](examples/apollo11/README.md) | 46 秒示范片的完整源文件，可从头复现 |

## 流程

1. **环境**。首次使用时运行 `scripts/setup.sh`。它会逐项询问后再安装依赖和免费字体。
2. **选题与文案**。和用户定下选题和完整旁白，然后要配音文件。没有配音就停下来等，不要自己合成。
3. **建工程**：`scripts/new_vox.sh <项目目录>`。把配音放进 `assets/audio/`。
4. **分镜，然后停下来等确认**。按 `storyboard_template.md` 写 `<项目>/STORYBOARD.md`：每场一行，写明旁白原文、[scenes.md](references/scenes.md) 里的模板、关键词和素材来源，并遵守 [style.md](references/style.md) 的节奏和配额。时间只需粗估（约 4.5 字每秒，或用 `ffmpeg -af silencedetect` 看停顿），精确切点由第 7 步自动对齐。给用户看，等明确同意后再继续；用户事先说过跳过确认的除外。
5. **素材**。按 [assets.md](references/assets.md) 获取、调色、抠图，并记录出处。
6. **`script.json`**。把分镜表翻译成 `scenes[]`：`narration` 逐字照抄定稿，`config` 只写要覆盖的字段，关键词时间写 `"@词组"`。各模板的字段以项目里 `.vox/templates/<模板>.html` 的 CONFIG 为准。
7. **生成和检查**：
   ```bash
   scripts/build_timeline.py <项目>   # 转写、对齐、切场、字幕、index.html
   scripts/mix_audio.py <项目>        # 音效、BGM 闪避、响度自检
   ```
   渲染前用 `npx --yes hyperframes@0.9.72 snapshot <项目> --at <各场中点，取自 timeline.json> --no-end -o <项目>/review` 截帧，拼成总览图，亲自检查：字幕与配音同步、关键词念到时出现、文字没有被裁切、画面没有穿帮。
8. **渲染**：`scripts/render.sh <项目>`。它依次跑检查和渲染，输出成片、`-web.mp4`、`竖版封面.png`（1080×1440）、`横版封面.png`（1440×1080）。再写 `小红书文案.md`：3 个标题备选、正文、话题标签，以及素材和 BGM 的署名。
9. **用户确认后清理**：删掉旧版本的 MP4、`review/` 截帧和 `assets/raw/` 里的中间文件，`assets/raw/credits.json` 要保留。

改文案或换配音后，从第 7 步重跑。

## 不要做

- 不要退回 SVG 线稿画人或物，也不要手写模板以外的场景。如果现有模板确实不够用，先告诉用户。
- 不要在片中放联名标识。没有设置 `VOX_WATERMARK` 时不加水印，也不要借用别人的水印。
- 不要把来源不明或许可不允许再分发的素材放进要公开的工程。
