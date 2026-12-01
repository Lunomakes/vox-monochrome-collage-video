# macOS 流水线

在 skill 目录执行。第一次运行 `setup.sh` 时，脚本逐项显示安装命令并询问。首个中文转写任务会下载 Whisper 模型。

```bash
scripts/setup.sh
scripts/new_vox.sh "$PWD/我的视频"
```

把录好的配音和档案素材放进项目的 `assets/`。给档案素材做黑白处理，再把处理后的路径填进 CONFIG。

```bash
python3 scripts/fetch_commons.py get "File:<Commons 文件名>" "$PWD/我的视频/assets/raw/archive.jpg"
uv run --with pillow --with numpy python scripts/grade_assets.py bg \
  "$PWD/我的视频/assets/raw/archive.jpg" "$PWD/我的视频/assets/img/archive.jpg"
```

编辑 `script.json`，填入配音路径 `vo`，按播放顺序填入 `scenes`。把定稿逐段填入 `narration`，每个场景取不重复的小写英文 `id`。从 [场景说明](scenes.md) 选模板，以项目 `.vox/templates/<模板>.html` 内的 CONFIG 字段为准。

- 时间字段可以填相对场景起点的秒数，也可填 `"@配音里的词组"`。同一个词在一场里念了多次时，写上相邻的字以指定唯一位置。
- `title` 用于交付目录和文件名。封面优先用 `cover`，其中 `bg` 是背景照，`cutout` 是透明人物 PNG，`lines` 是一到两行短标题。省略 `cover` 时，流水线尝试从带短标题的静态照片场景生成。
- 可选 `transition`：切入这一场的转场，`cut`、`paper`、`flash`、`push`、`flicker` 之一，不写则自动分配，见 [场景说明](scenes.md)。
- `config` 中的对象字段合并，数组整体替换。用相对项目根目录的素材路径，例如 `assets/img/archive.jpg`。
- 默认将一场里的第一个标题或徽章列为重点。`major: true` 可指定其他重点，`major: false` 可取消。混音按视频时长控制 pop 数量，约 2.5–3 分钟最多 12 个。
- 字幕采用定稿原文，通常每行 5–13 字。句间切点优先落在实际停顿里。整场少于 5 字时保留短句。Whisper 若将多个字合在一个词项内，该词项内部按字均分时间。

```bash
scripts/build_timeline.py "$PWD/我的视频"
scripts/mix_audio.py "$PWD/我的视频"
scripts/render.sh "$PWD/我的视频"
```

`build_timeline.py` 写入 `timeline.json`、`captions.srt`、`captions.json`、`index.html` 和场景文件。修改文案或配音后，从这一步重跑。skill 更新后，对已有项目再运行一次 `scripts/new_vox.sh <项目>`，只会刷新模板，不会改动 `script.json` 和素材。替换背景音乐时，从混音重跑。字体在渲染前自动重做，随后 `check_typography.py` 检查排版硬性规则（思源宋体 70%、数字 ChillDIN、字幕样式与切分、改字后漏建的字形），不通过就停止，按提示修正后重跑。思源宋体与寒蝉德黑体的子集保留 OFL 声明，阿里妈妈数黑体使用发布者提供的原始 OTF。

## 背景音乐

使用自备文件，或将已经确认可用的免费曲库文件导入项目。

```bash
npx --yes hyperframes@0.9.72 media-use resolve --type bgm \
  --intent "克制的纪录片底乐" --from "<公共音频 URL 或本地文件>" \
  --project "$PWD/我的视频" --json
```

把返回的路径记入 `script.json` 的 `bgm.path`，并记录 `title`、`artist`、`source`、`license` 和 `license_url`。混音结果及出处会写入 `audio-report.json`。自带曲目同样记录许可。需要署名时，将作者、曲名、出处、许可证和编辑说明用于发布文案。

## 本机设置

可以在 `~/.config/vox-collage/config.env` 中填写下列配置。环境变量优先，支持 `~` 与 `$HOME`，带空格的值可用双引号。

| 配置 | 用途 |
| --- | --- |
| `VOX_FONT_DIR` | 优先查找原始字体的目录，之后查找 `~/Library/Fonts` |
| `VOX_SFX_DIR` | 优先查找自带音效。使用 `whoosh`、`title`、`paper`、`shutter`、`marker`、`digits`、`rise` 为文件名主体，支持常见音频格式 |
| `VOX_DELIVERY_DIR` | 指定时交付到该目录的主题子目录，默认使用项目的 `delivery/` |
| `VOX_WATERMARK` | 叠在左上角的透明 PNG 路径，按图像原尺寸输出 |

也可把自带音效放进项目的 `assets/sfx/`。混音缺少对应文件时依次尝试项目目录和随 skill 附带的 [CC0 音效](../assets/sfx/LICENSES.md)。
