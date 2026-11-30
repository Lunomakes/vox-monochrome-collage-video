# 素材

分镜确认后，把分镜表的素材列写成 `assets/manifest.md`：`场次 | 旁白 | 层（背景 / 档案照 / 抠图 / B-roll / 道具）| 文件 | 来源 URL 或"生成" | 许可证`。3 分钟片通常需要 6–10 张背景、8–14 张档案照或抠图、6–12 段 B-roll、3–5 个道具。

**拿不到图片时停下来**，请用户提供照片或开启图像工具，不要退回线稿。

## 1. 获取（按此顺序）

1. **真实档案**。Wikimedia Commons 用自带脚本，出处自动记入 `credits.json`：
   ```bash
   python3 scripts/fetch_commons.py search "<1–2 个英文关键词>" [--type video]
   python3 scripts/fetch_commons.py get "File:<标题>" <项目>/assets/raw/<名字>.jpg
   ```
   短关键词命中率远高于长句。其他公有领域来源：NASA Image Library、Library of Congress、Internet Archive、Europeana、The Met Open Access。
2. **AI 生成**，用当前可用的任意图像工具。真实人物有肖像时不要生成其面孔。
   - 背景：`Black-and-white silver-gelatin archival photograph, <place, era>, vertical 9:16, deep shadows, visible film grain, shallow depth of field, no text, no logos, no modern objects.`
   - 抠图 / 道具：`Black-and-white archival photograph of <person or object>, complete silhouette, isolated on a flat pure #00FF00 chroma-green background, even lighting, no cast shadow on the background, nothing touching the frame edge.`
3. **用户提供的照片**。

真实照片要抠图时：`npx --yes hyperframes@0.9.72 remove-background in.jpg -o out.png`，或者在绿幕上重新生成主体。

## 2. 调色与抠图

```bash
uv run --with pillow --with numpy python scripts/grade_assets.py bg  <项目>/assets/raw/x.jpg <项目>/assets/img/bg_x.jpg   # 方框素材加 --size 1080x1080
uv run --with pillow --with numpy python scripts/grade_assets.py cut <项目>/assets/raw/y.png <项目>/assets/img/cut_y.png  # 必须打印 corners=[0, 0, 0, 0] OK
```

- `bg` 默认输出 1080×1920。给 `photo_card` 卡片、`data_compare` 照片、方框素材用时，按目标比例传 `--size`，例如 `--size 1080x1080`。
- 主体本来就该贴着画面底边时（如半身像、伏案），`cut` 报告底部两角不为 0 是正常的，可以忽略；其他情况下角上残留，说明背景没抠干净。
- `remove-background` 对白底、强反光的金属物体，以及与背景同色的主体效果很差。先把主体裁到占画面大半再抠；如果还是不行，就换一张背景更干净的照片，或者在绿幕上重新生成。主体和背景明暗接近时（例如白衬衫配白墙），抠图一定会缺块，直接换照片。

## 3. B-roll

逐个下载，不要并发请求 `upload.wikimedia.org`，否则会被返回 429。把 `-ss` 和 `-t` 放在 `-i` 前面，只拉需要的 5–8 秒：

```bash
ffmpeg -y -v error -user_agent "VoxDoc/1.0" -ss <起点> -i "<url>" -t <时长> -an \
  -vf "scale=-2:1920,crop=1080:1920,fps=30,format=gray,eq=contrast=1.22:brightness=-0.04,format=yuv420p" \
  -c:v libx264 -preset medium -crf 18 <项目>/assets/video/broll_<名字>.mp4
```

每段截一帧（`-ss 1.5 -frames:v 1`）看一眼，排除穿帮：现代标志、胸牌、便装、塑料椅、录音棚话筒。

## 4. 检查

把所有调好色的素材拼成一张总览图看一遍，检查年代穿帮、色调不一、绿边。`build_timeline.py` 会检查 CONFIG 里的素材是否存在，`render.sh` 会先跑 `check_asset_coverage.py`。

公开发布时，`credits.json` 和 BGM 的署名要写进发布文案。
