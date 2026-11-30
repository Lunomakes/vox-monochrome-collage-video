# 阿波罗 11 号登月《最后二十秒》分镜确认表（11 场 · 9:16 Vox 黑白拼贴）

> 配音实测 46.06s。切点取自 `ffmpeg silencedetect`（-30dB / 0.12s）的停顿中点，再对照旁白字数对位；最终以 `build_timeline.py` 的 Whisper 逐字时间戳为准。素材一律 NASA / Wikimedia Commons 公有领域。
> 注意：本机访问不到 commons.wikimedia.org（SSL EOF），下表素材尚未经 `fetch_commons.py search` 核实，`fetch:` 后是计划使用的检索词，括号内文件名为待核实候选。

## 一、分镜表

| 场次 | 幕次 | 估算时间 | 对应旁白 | 模板 | 画面构图（画布 · 背 / 中 / 前 · 动效） | 屏幕大字 | 素材 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **S01** | 一 · 钩子 | `0:00 – 0:04.4` | 1969年7月20日，距离地球三十八万公里， | `badge_stack` | **暗场**：背 阿波罗 11 号拍摄的地球照；前 左对齐两行徽章，黄底日期、黑底距离；动效 背景 drift，徽章逐行 sweepBadge | **1969.7.20** / 38万公里 | 真实 `fetch: Apollo 11 Earth from spacecraft` |
| **S02** | 一 · 钩子 | `0:04.4 – 0:07.7` | 两个人坐在一台薄得像锡纸的机器里， | `prop_showcase` | **暗场**：背 黑色深空；中 登月舱「鹰号」抠像居中；前 标题压在上方；动效 riseIn 后缓推，callout 圈出舱壁 | **薄如锡纸** | 真实 `fetch: Apollo 11 Lunar Module Eagle` → 抠像 `cut_eagle` |
| **S03** | 一 · 钩子 | `0:07.7 – 0:10.8` | 正朝月球落下去。 | `footage_full` | **暗场**：全屏月面下降影像，`seriousLook` 开；标题 plate 样式；动效 缓推 | **落向月球** | 真实 `fetch: Apollo 11 lunar descent 16mm`（video）；无视频则退为月面照片 `bg_moon_surface` |
| **S04** | 二 · 困境 | `0:10.8 – 0:17.2` | 船上的电脑，内存只有4KB，还不如今天手机里的一张照片。 | `data_compare` | **纸面**，`variant: cards`：左卡 阿波罗导航计算机 4 KB；右卡 一张手机照片 约 3 MB（黄）；场内三拍：先出左卡、再出右卡、最后 countUp | **4 KB** vs **3 MB** | 无照片层（图表豁免）；数值待核对来源 |
| **S05** | 二 · 困境 | `0:17.2 – 0:21.1` | 下降途中，警报一次次响起。 | `title_plate` | **暗场**：背 休斯敦任务控制中心照片；前 居中大标题；动效 drift + rackFocus | **警报** 1202 | 真实 `fetch: Apollo 11 Mission Control Center Houston` |
| **S06** | 二 · 困境 | `0:21.1 – 0:26.3` | 地面只有几秒钟决定：继续，还是放弃。 | `question_card` | **纸面**：上 两行设问，「继续」「放弃」黄色高亮；下 地面指挥员抠像；动效 抠像先 riseIn，逐行 rackFocus | **继续，还是放弃？** | 真实 `fetch: Gene Kranz Apollo 11 Mission Control` → 抠像 `cut_kranz` |
| **S07** | 三 · 抉择 | `0:26.3 – 0:29.9` | 他们选择了继续。 | `cutout_behind` | **暗场**：背 月面照片；中 大标题；前 阿姆斯特朗着航天服抠像压住标题下沿；动效 背景 drift，抠像反向慢移 | **继续** | 复用 `bg_moon_surface`；真实 `fetch: Neil Armstrong Apollo 11 suit portrait` → 抠像 `cut_armstrong` |
| **S08** | 三 · 抉择 | `0:29.9 – 0:35.6` | 阿姆斯特朗发现，自动导航正把飞船带向一片乱石坑。他接过手动控制，贴着月面又飞了一段。 | `photo_card` | **纸面**：卡 1 阿姆斯特朗官方肖像（名牌「尼尔·阿姆斯特朗」）；卡 2 着陆区乱石坑月面照；动效 两卡先后 riseIn，慢推 | **阿姆斯特朗** | 真实 `fetch: Neil Armstrong official portrait 1969`；`fetch: Apollo 11 landing site West crater` |
| **S09** | 四 · 落地 | `0:35.6 – 0:39.8` | 登月舱终于着陆时，剩下的燃料，只够再撑二十多秒。 | `footage_square` | **暗场**：方框内 月面窗外画面或着陆后影像，外圈模糊铺底；标签贴方框左下；动效 drift | 标签 **二十多秒** | 真实 `fetch: Apollo 11 Eagle landed Tranquility Base`（video 或照片） |
| **S10** | 四 · 落地 | `0:39.8 – 0:42.8` | 那天，全世界有六亿人守在电视机前。 | `title_plate` | **暗场**：背 1969 年电视直播画面或各地围观人群；前 居中大标题；动效 rackFocus | **六亿人** | 真实 `fetch: Apollo 11 television broadcast Armstrong first step` |
| **S11** | 五 · 收束 | `0:42.8 – 0:46.06` | 人类第一次，站在了另一个世界上。 | `outro` | **暗场**：收束句居中，署名小字在下；动效 逐行 rackFocus，署名淡入 | 人类第一次，站在了 **另一个世界** 上 | 真实 `fetch: Buzz Aldrin Apollo 11 visor reflection`（Aldrin on the Moon）作背景/肖像 |

## 二、素材清单

| 文件 | 类型 | 来源 | 用于场次 |
| --- | --- | --- | --- |
| `bg_earth.jpg` | 背景 | NASA / Commons（待核实） | S01 |
| `cut_eagle.png` | 抠像 | NASA 登月舱照（待核实） | S02 |
| `broll_descent.mp4` | B-roll | NASA 下降 16mm 影像（待核实，可能无） | S03 |
| `bg_mission_control.jpg` | 背景 | NASA 任务控制中心（待核实） | S05 |
| `cut_kranz.png` | 抠像 | NASA 指挥员照片（待核实） | S06 |
| `bg_moon_surface.jpg` | 背景 | NASA 月面照 | S07 |
| `cut_armstrong.png` | 抠像 | NASA 官方肖像（待核实） | S07 |
| `card_armstrong.jpg` / `card_crater.jpg` | 照片卡 | NASA（待核实） | S08 |
| `broll_landed.mp4` 或 `sq_landed.jpg` | 方框素材 | NASA（待核实） | S09 |
| `bg_tv.jpg` | 背景 | NASA 直播画面（待核实） | S10 |
| `bg_aldrin.jpg` | 背景 | NASA AS11-40-5903 一类（待核实） | S11 |

## 三、全片指标

- 场数 `11`，平均每拍 `4.2s`（目标 2.5–5.5s；S04 6.4s、S06 5.2s、S08 5.7s，S04 场内拆三拍）
- 有真实照片或影像的场次 `10/11`；纯图表豁免 `1`（9%，≤ 20%）
- 色块标签 `2` 处（S01、S09，目标 2–4）；道具特写 `1` 处（S02，目标 3–5，示范片短，已偏少）；B-roll `2` 段（S03、S09），无重复
- 素材：真实档案 `10` / AI 生成 `0` / 复用 `1`（`bg_moon_surface`）
- 模板分布：`badge_stack` 1、`prop_showcase` 1、`footage_full` 1、`data_compare` 1、`title_plate` 2、`question_card` 1、`cutout_behind` 1、`photo_card` 1、`footage_square` 1、`outro` 1，共 10 种

## 四、需要你确认

1. 事实核对：阿波罗制导计算机内存按 4 KB 表述、手机照片取 3 MB 是否可接受；「六亿人」「二十多秒」沿用定稿文案，不加注。
2. 无下降影像时 S03 / S09 退为静态照片，是否可以。
3. 道具特写只有 1 处（低于 3–5），46 秒短片是否接受。
4. 强调色：`#FDDE2C`（科学 / 太空题材默认，无需替换）。
