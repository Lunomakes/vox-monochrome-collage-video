# 示范片：《最后二十秒》

阿波罗 11 号登月最后阶段，46 秒，12 场，用到 10 个模板。成片截帧见 `preview/overview.jpg`。

工程只带源文件，配音、模板和字体在复现时生成。配音用 macOS 自带语音合成，系统语音的使用条款可能限制再分发，所以只附旁白原文 `narration.txt`。`say` 只用来复现这条示范片；做新视频时配音必须由用户提供，没有就停下来要（见 `SKILL.md` 硬性规则第 0 条）。如果系统里没有 Tingting，先在「系统设置 › 辅助功能 › 朗读内容 › 系统声音」里下载。先复制一份再跑，不要直接在 skill 目录里生成：

```bash
cp -R examples/apollo11 ~/vox-apollo11
say -v Tingting -r 192 -f ~/vox-apollo11/narration.txt -o /tmp/vo.aiff
ffmpeg -i /tmp/vo.aiff -ar 48000 -ac 1 ~/vox-apollo11/assets/audio/vo.wav   # 生成配音
scripts/new_vox.sh ~/vox-apollo11          # 补上 .vox 模板
scripts/build_timeline.py ~/vox-apollo11
scripts/mix_audio.py ~/vox-apollo11
VOX_DELIVERY_DIR= VOX_WATERMARK= scripts/render.sh ~/vox-apollo11
```

| 文件 | 内容 |
| --- | --- |
| `narration.txt` | 旁白定稿 |
| `STORYBOARD.md` | 确认过的分镜 |
| `script.json` | 由分镜翻译成的场景配置 |
| `assets/manifest.md` | 每场素材清单 |
| `小红书文案.md` | 发布文案示例，含署名 |

## 署名

- 图片：NASA，公有领域。逐张出处见 `assets/raw/credits.json`。
- BGM：“Deep Haze”，Kevin MacLeod（incompetech.com），CC BY 4.0。
- 配音：用 macOS 自带语音（Tingting）在本机生成，不随仓库分发。
