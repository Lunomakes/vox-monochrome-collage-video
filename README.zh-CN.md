# vox-monochrome-collage-video

[English](README.md) | **简体中文**

一个 agent skill，用 HyperFrames + GSAP 制作竖屏（1080×1920，30fps）Vox 风格的黑白档案纸张拼贴纪录片。题材不限：人物传记、科技 / AI 史、科学、建筑、电影、商业。

![用这个 skill 制作的两部短片截帧](assets/preview.jpg)

*用这个 skill 制作的两部短片截帧：《贝多芬》人物传记，以及讲《2001 太空漫游》实拍特效的《零特效的太空》。*

适用于 Claude Code、Codex，以及其他能加载 `SKILL.md` 格式 skill 的 agent。

## 安装

```bash
git clone https://github.com/Lunomakes/vox-monochrome-collage-video ~/.claude/skills/vox-monochrome-collage-video
# Codex：改为克隆到 ~/.codex/skills/
```

然后对 agent 说：「用 vox-monochrome-collage-video 做一个关于 X 的竖屏视频」。

## 依赖

| 项目 | 说明 |
|---|---|
| HyperFrames CLI、ffmpeg、Python 3 + `uv` | 渲染、转码、字体子集化（`fonttools`、`brotli`）、音效混音（`numpy`） |
| 字体 | `SourceHanSerifSC-Bold/Heavy.otf`、`ChillDINGothicVF.ttf`、`AlimamaShuHeiTi-Bold.otf`，安装到 `~/Library/Fonts` 或 `$VOX_FONT_DIR`。仓库不附带字体，请自行确认各字体的授权 |
| 音效库 | 自备。设置 `$VOX_SFX_DIR`，并在 `scripts/add_sfx_template.py` 的 `SFX_FILES` 里填好文件名 |
| 纸纹贴图 | 自备一张条纹纸贴图，命名为 `tex_ribbed_paper.jpg` |

## 环境检查

第一次做项目前运行一次，之后每次装了新东西再运行一次：

```bash
bash ~/.claude/skills/vox-monochrome-collage-video/scripts/check_env.sh
```

脚本会逐项检查下表内容，缺什么就给出修复方法。退出码等于缺失的必需项数量，`0` 表示可以开工。

| 检查项 | 通过条件 |
|---|---|
| 工具 | `hyperframes`、`ffmpeg`、`ffprobe`、`uv`、`python3` 都在 `PATH` 里 |
| Python | 3.10 或更高 |
| ffmpeg 功能 | 编码器 `libx264`、`libmp3lame`；滤镜 `ebur128`、`silencedetect`、`subtitles`（烧录字幕用，需要带 libass 编译的 ffmpeg） |
| Python 包 | 能导入 `numpy`；`uv` 能提供 `fonttools` + `brotli` |
| 字体 | 四个字体文件在 `~/Library/Fonts` 或 `$VOX_FONT_DIR` 里 |
| 音效库 | `$VOX_SFX_DIR` 指向一个存在的文件夹（未设置只给警告） |

纸纹贴图和 `SFX_FILES` 里的文件名不在检查范围内，需要自己准备。

## 文件

- `SKILL.md`：完整制作手册，包括视觉系统、字体、节奏、B-roll 素材获取（Wikimedia Commons）、动效、混音和交付检查。
- `scripts/check_env.sh`：环境与依赖检查。
- `scripts/build_vox_fonts.py`：按实际用到的字生成字体子集，并把中文字形横向压缩到 70%。
- `scripts/audit_sfx_cues.py`：从 HyperFrames 项目里提取标题弹出和转场的全局时间点。
- `scripts/add_sfx_template.py`：在这些时间点把音效混入底轨，并检查响度。

从 Wikimedia Commons 获取的 B-roll 各有自己的授权（CC BY / CC0 等），发布视频时请按要求署名。

## 许可证

[CC BY 4.0](LICENSE) © Lunomakes
