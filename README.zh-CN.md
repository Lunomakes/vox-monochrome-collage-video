# vox-monochrome-collage-video

[English](README.md) | **简体中文**

一个 agent skill，用 HyperFrames 制作竖屏（1080×1920，30fps）Vox 风格的黑白档案纸张拼贴纪录片。题材不限：人物传记、科技史、科学、建筑、电影、商业。你提供配音，skill 负责分镜、素材、对齐、字幕、混音和出片。

![示范片《最后二十秒》的 12 个场景](examples/apollo11/preview/overview.jpg)

*示范片《最后二十秒》（阿波罗 11 号登月，46 秒）。源文件在 [`examples/apollo11/`](examples/apollo11/README.md)，可从头复现（配音用 macOS 自带语音在本机生成）。*

![用早期版本制作的两部短片截帧](assets/preview.jpg)

*用早期版本制作的两部短片：《贝多芬》人物传记、《零特效的太空：2001》。*

适用于 Claude Code、Codex，以及其他能加载 `SKILL.md` 格式 skill 的 agent。**只支持 macOS。**

## 安装

```bash
git clone https://github.com/Lunomakes/vox-monochrome-collage-video ~/.claude/skills/vox-monochrome-collage-video
# Codex：改为克隆到 ~/.codex/skills/
cd ~/.claude/skills/vox-monochrome-collage-video && scripts/setup.sh
```

`setup.sh` 检查 Node.js 22+、ffmpeg、Python 3.10+、`uv`、whisper.cpp、HyperFrames 0.9.72 及其浏览器，并下载三款免费字体（思源宋体、寒蝉德黑体、阿里妈妈数黑体）到 `~/Library/Fonts`。每次安装前都会显示命令并询问；缺 Homebrew 时也会先问再装。首次转写会下载中文 Whisper 模型。

然后对 agent 说：「用 vox-monochrome-collage-video 做一个关于 X 的竖屏视频」。

## 流程

1. **选题和文案定稿**，然后提供配音。配音由你自带（自己录，或用任何工具生成），skill 不提供 TTS。
2. **分镜确认**：agent 写 `STORYBOARD.md`，每场写明旁白、模板、关键词和素材来源，然后停下等你确认。
3. **素材**：优先真实档案（Wikimedia Commons 等），统一调成银盐黑白并抠图，记录出处。
4. **生成**：`build_timeline.py` 转写配音拿到逐字时间，自动切场，约一半切点加转场（纸张划过、快门闪白、推近穿入、胶片闪烁），并生成字幕（在 HTML 里渲染，不需要 libass）；`mix_audio.py` 混入音效、BGM 闪避并检查响度。
5. **渲染**：`render.sh` 先检查排版硬性规则（思源宋体压到 70%、数字用寒蝉德黑体、字幕样式与切分），不通过就停止；通过后输出成片、网页版和竖横两张封面。

## 内容

| 路径 | 内容 |
| --- | --- |
| `SKILL.md` | agent 入口：流程和禁止事项 |
| `references/` | 命令（`pipeline.md`）、11 个场景模板规格（`scenes.md`，预览图在 `previews/`）、风格、素材、分镜表 |
| `template/` | HyperFrames 工程模板：11 个场景 + 字幕、颗粒层、封面 |
| `scripts/` | `setup.sh`、`new_vox.sh`（建工程）、`build_timeline.py`、`mix_audio.py`、`render.sh`、`check_typography.py`（排版硬性检查）、`fetch_commons.py`、`grade_assets.py`、`build_vox_fonts.py` 等 |
| `assets/sfx/` | 7 个 CC0 音效，开头静音已裁掉 |
| `assets/font-licenses/` | 字体子集附带的 OFL 声明（字体本身不在仓库里，由 `setup.sh` 下载） |
| `examples/apollo11/` | 示范片完整源文件 |
| `tests/` | 对齐、字幕切分、转场和排版检查测试 |

个人默认值（交付目录、水印、自带音效库）放在仓库外的 `~/.config/vox-collage/config.env`，见 `references/pipeline.md`。

## 已知问题

- 只在作者自己的 Mac 上跑通过，**还没在全新机器上测过安装**。
- 示范片 `hyperframes check` 有 3 条 `line_unread` 警告（文字停留时间偏短：「着陆区航拍」1.23s、「二十多秒」0.80s、「APOLLO 11 · 1969」1.23s），没有错误。
- 示范片第 6 场用的是 NASA 飞行指挥 Donald R. Puddy 的照片，没有核实是否摄于登月当天；抠像耳边有一处淡污点。
- 分镜阶段还没有单独的转写命令，时间先粗估，精确切点在生成阶段自动对齐。

## 许可证

代码和文档：[CC BY 4.0](LICENSE) © Lunomakes。以下随仓库分发的素材各有自己的许可，不受上述许可约束：

| 素材 | 许可 |
| --- | --- |
| `assets/sfx/*.wav` | CC0 1.0，作者和出处见 [`assets/sfx/LICENSES.md`](assets/sfx/LICENSES.md) |
| `examples/apollo11/assets/img/` | NASA，公有领域，逐张出处见 `assets/raw/credits.json` |
| `examples/apollo11/assets/audio/bgm_deep_haze.mp3` | "Deep Haze" Kevin MacLeod (incompetech.com)，Licensed under Creative Commons: By Attribution 4.0，<https://creativecommons.org/licenses/by/4.0/> |
| 字体（不随仓库分发） | 思源宋体、寒蝉德黑体：SIL OFL 1.1；阿里妈妈数黑体：免费商用 |

用 Wikimedia Commons 等来源的图片做视频时，按各自许可在发布时署名。
