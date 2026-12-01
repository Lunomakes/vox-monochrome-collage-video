---
name: vox-monochrome-collage-video
description: Make a vertical 9:16 (1080x1920, 30fps) Vox-style monochrome archival paper-collage documentary video on any topic (biography, tech history, science, architecture, cinema, business) from the user's own voiceover audio (required: if the user gives only a script, ask for the voiceover file and stop; never fake timing or build scenes without it), using 11 ready-made HyperFrames scene templates, automatic transcription-based timing and captions, a bundled CC0 SFX pack, BGM ducking and one-command render with covers. macOS only. Storyboard-first: drafts a scene table for user approval before sourcing assets. Use when the user asks for a Vox 风格 / Vox 黑白拼贴 / 黑白档案拼贴 / 纸张拼贴纪录片 / 竖屏人物或历史解读视频, or picks the Vox monochrome collage style from a video style library.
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

## 硬性规则

0. **没有配音文件就停下**。用户只给了选题或文案时，可以先把文案定稿，然后必须停下来要配音，不要建场景、不要估时间出片、不要自己合成语音。回复用户时说清楚三件事：需要一段读完整篇定稿的音频（`wav`、`m4a` 或 `mp3`，单人朗读，不带背景音乐）；可以自己录，也可以用任何配音工具生成；收到后会先给分镜确认。整条流水线的时间、字幕和字体都从配音和脚本生成，绕过它做出来的片子一定不合规。

以下排版规则也不能改。字体或字形缺失时，浏览器会静默换成系统字体，肉眼不一定看得出来，所以由 `scripts/check_typography.py` 把关。`build_timeline.py` 和 `render.sh` 都会自动运行它，不通过就停止。

1. **标题用思源宋体，横向压到 70%**。`build_vox_fonts.py` 按工程里实际用到的字生成子集 `VoxSerif`，并改写字形本身的宽度，不能用 CSS 的 `transform` 或 `font-stretch` 代替。封面也一样。改了任何画面文字，都要重建字体：重跑 `build_timeline.py`。
2. **阿拉伯数字用寒蝉德黑体（ChillDIN）**。标题类文字一律写 `font-family: var(--head)`（即 `"ChillDIN", "VoxSerif", serif`），ChillDIN 必须排在第一位。它只覆盖数字和 `% + , - . / :`，年份、金额、百分比会自动用 DIN 字形。
3. **字幕用阿里妈妈数黑体**，样式取 `vox.css` 的 `.cap`：`64px`、白字、`10px` 黑描边配 `paint-order: stroke fill`（视觉上为 5px 外描边）、`0 2px 0` 黑色投影，`top: 1472px`（墨迹约在 `y 1485–1544`）。单行居中，每条 5–13 字，不带标点，由 `build_timeline.py` 从定稿原文切分。字幕在 HTML 里渲染，不用 ffmpeg 烧录。
4. **只用脚本出片**。工程只能由 `new_vox.sh` 创建，画面和字幕只能由 `build_timeline.py` 生成，成片只能由 `render.sh` 渲染。不要直接渲染 `template/`，不要手写 composition，也不要绕过脚本直接跑 `hyperframes render`。`template/` 里没有字体，直接渲染就会退回系统字体。

## 流程

1. **环境**。首次使用时运行 `scripts/setup.sh`。它会逐项询问后再安装依赖和免费字体。
2. **选题与文案**。和用户定下选题和完整旁白，然后要配音文件。没有配音就停下来等，不要自己合成。
3. **建工程**：`scripts/new_vox.sh <项目目录>`。把配音放进 `assets/audio/`。
4. **分镜，然后停下来等确认**。按 `storyboard_template.md` 写 `<项目>/STORYBOARD.md`：每场一行，写明旁白原文、模板、屏幕大字和一句话素材来源，并遵守 [style.md](references/style.md) 的节奏和配额。时间按约 4.5 字每秒粗估，精确切点由第 7 步自动对齐。给用户看，等明确同意后再继续；用户事先说过跳过确认的除外。

   分镜只是给用户确认的草稿，要省额度：
   - 只读 `storyboard_template.md`、`style.md`，以及 [scenes.md](references/scenes.md) 第 2 节的模板标题和简介。不看预览图，不读模板源码。
   - 不搜索、不下载素材，不转写配音。素材列只写检索词或一句话，确认后在第 5 步再找。
   - 不写构图、动效和素材清单，模板已经决定了构图。
   - `STORYBOARD.md` 只写一次。回复里只给文件路径和「需要你确认」几条，不要把表格再贴一遍。用户要改时，只改相关的行。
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
