# 场景模板库设计说明

来源：逐场拆解《贝多芬》（178.3s，约 60 个画面节拍）与《零特效的太空：2001》（145.6s，10 个 composition、约 45 个节拍）两期成片。所有坐标以 `1080×1920` 画布为准，数值取自成片实测或 2001 工程源码。

## 1. 全片共用规格

### 版面分区

| 区域 | y 范围 | 用途 |
| :--- | :--- | :--- |
| 水印 | 左上 `x 40, y 40`，约 22px | 用户自配，可关 |
| 标题区 | `260–780` | 关键词、徽章组、问句。居中标题中心约在 `y 680`；左对齐徽章组顶边约 `y 316` |
| 主画面区 | `260–1340` | Mode A 方框 `1080×1080` 固定在 `y 260`；纸面上的照片卡、道具、图解 |
| 字幕区 | 墨迹 `y 1485–1544`，中心约 `y 1512` | 只放字幕，任何场景元素不得进入 `y 1440–1600` |
| 底部安全区 | `y > 1600` | 平台 UI 遮挡，只放背景 |

左右边距：纸面卡片与文字落在 `x 56–1024`、`y 260–1440` 以内；徽章组为通过 `hyperframes check` 的平台安全区（约 `x 120–888`、`y 288–1248`），左边界取 `x 120`。居中元素左右至少留 `56px`。

### 两种字体排版

- **居中大标题（贝多芬式）**：`VoxSerif` 900，`180–200px`（4 字）/ `130–140px`（6 字），行高 `1.0`，白字 + 关键 1–3 字 `#FDDE2C`。暗场用 halation 光晕，纸面用投影 + 暖光（见 `style.md`）。
- **左对齐徽章（2001 式）**：`VoxSerif` 900，`86–96px`；年份、金额用 `ChillDIN` `136–158px`。黄底 `#FDDE2C` 配 `#0e0e0e` 字，或黑底 `#101010` 配白字，内边距 `10px 18px`，`box-shadow: 0 10px 24px rgba(0,0,0,.55)`，整组 `skewX(-5deg)`，行间距 `16px`。
- 默认用居中大标题（≥70% 的标题场景），徽章只用于强调。徽章全片 2–4 次重点，见 SKILL 预算。

### 动效词汇（共用 `vox.js`）

| 名称 | 参数 | 用途 |
| :--- | :--- | :--- |
| `rackFocus` | `blur 12→0`，`scale 1.10→1.0`，`opacity 0→1`，`0.42s power3.out` | 标题入场默认 |
| `sweepBadge` | 底块 `scaleX 0→1`（`transformOrigin: left`）`0.30s power3.out`，字晚 `0.12s` 以 `x -24→0` 淡入 `0.36s` | 徽章入场 |
| `riseIn` | `y 28→0`，`scale 0.96→1`，`opacity 0→1`，`0.42s power3.out` | 照片卡、道具 |
| `drift` | 背景 `scale 1.00→1.06–1.08`，可带 `x/y ±20px`，时长 = 场景时长，`ease: none` | 每个场景的背景层都要有，禁止 `steps()` |
| `drawStroke` | `stroke-dashoffset` 全长→0，`0.6s power2.out` | 手绘圈、箭头、删除线、图解线条 |
| `countUp` | 代理对象 `onUpdate`，`1.2–1.6s power2.out`，`ChillDIN` | 数字、金额、条形图 |

`vox.js` 在 `index.html` 里用 `<script src>` 加载，各模板通过全局 `VOX` 调用（latepost-style 的 `lp.js` 已验证此写法）。

切场以硬切为主，约一半的切点加转场。转场盖在切点前后 0.2–0.5s，不改变切点，由 `build_timeline.py` 自动分配，也可以在 `script.json` 的场景上写 `"transition"` 指定切入这一场的方式：

| 值 | 画面 | 音效 | 自动用在 |
| :--- | :--- | :--- | :--- |
| `cut` | 硬切 | `whoosh` | 默认 |
| `paper` | 撕边罗纹纸从右向左扫过，切点时盖满全屏 | `paper`，提前 `0.28s` | 暗场切到纸面 |
| `flash` | 2 帧白闪，`0.4s` 褪去 | `shutter` | 切入 `photo_card`、`cutout_behind` |
| `push` | 上一场末尾 `0.24s` 放大模糊，下一场 `0.32s` 从模糊收清 | `whoosh` | 切入 `title_plate`、`badge_stack`、`question_card`，或纸面切回暗场 |
| `flicker` | 4–8 帧胶片闪烁：漏光、划痕，切点一帧黑场 | `whoosh` | 切入 `footage_full`、`footage_square` |

自动分配时，除暗场切纸面的 `paper` 外，转场后面的切点一律硬切；同一种转场不连用；任一侧场景短于 `1.2s` 时硬切。同一场景内节拍之间用元素进出，不用黑场。

### 节拍时间

每个模板顶部有一个 `CONFIG` 对象，只放内容与时间。时间是相对场景起点的秒数，由流水线从配音逐字时间戳生成（关键词出现时刻 − `0.10s`），手写时也只改 `CONFIG`。一个节拍 2.5–5.5s，单个画面静止不超过 5–6s。

## 2. 模板清单（11 个场景 + 4 个全片层）

每个模板 = 一个 `compositions/<name>.html`，CONFIG 区在最上方，下方是不需要改的结构与动画。表面 `surface` 取 `dark`（暗场档案照）或 `paper`（罗纹纸 `tex_ribbed_paper.jpg`）。

### 01 `title_plate` 背景图 + 大标题
- 来源：贝多芬「1824 / 诡异的指令 / 毫无声息 / 职业死刑」、2001「半个多世纪过去」；两期出现最多（约 35%）。
- 构图：全屏照片或视频背景（`drift`），上下渐变暗角 `rgba(0,0,0,.62)→.18→.72`；标题按 `align: center|left` 放在标题区。`surface: paper` 时变成纸面大数字（贝多芬「1798」，`ChillDIN` 220px 深灰 `#1a1a1a`，居中 `y 640`）。
- CONFIG：`bg`（图或视频）、`surface`、`align`、`lines[]`（每行 `text` 与 `accent` 字）、`at[]`。
- 动效：每行 `rackFocus`；第二个关键词替换前一个时，旧词 `opacity→0 0.2s` 后新词入场。

### 02 `badge_stack` 徽章组
- 来源：2001「1968 / 3个零特效魔术」「零 CGI·无绿幕 / 连 Photoshop 都没发明」「360° 旋转钢铁房间 / 不是… / 是整个房间在翻转」。
- 构图：任意背景（图、视频、星空）上，左对齐竖排 1–3 行徽章，顶边约 `y 316`、左边 `x 120`（原点在左下，整组 `skewX(-5deg)` 时底行不外凸）；第一行黄底，后续行黑底，结论行可换回黄底。
- CONFIG：`bg`、`rows[]`（`text`、`style: yellow|black|plain`、`strike` 被划掉的词、`at`）。
- 动效：逐行 `sweepBadge`；`strike` 在该行入场后 `0.5s` 用 `drawStroke` 画一条 `6px` 黄线。

### 03 `footage_square` 方框素材（Mode A）
- 来源：2001「漂浮钢笔」「360° 旋转钢铁房间」。
- 构图：`1080×1080` 方框在 `y 260`，上下各一条 `2px rgba(255,255,255,.75)` 细线；方框外是同一素材的模糊暗化版（`blur 28px brightness .35`）铺满全屏；素材 `object-fit: cover`。标签徽章贴方框左下内侧，左边 `x 120`，底边约 `y 1216`（距方框底约 `124px`，留在平台安全区内）。
- CONFIG：`video`（也可以填静态照片，照样缓推）、`trim`（入点秒数）、`tags[]`（同 02 的 rows）。
- 动效：素材自身 `drift` 1.00→1.04；标签同 02。

### 04 `footage_full` 全屏素材（Mode C）
- 来源：2001「环形飞船跑步」「星门穿越」「1969 人类踏上月球」、贝多芬「刻在脑海」小提琴。
- 构图：视频铺满 `cover`；顶部暗角保证标题可读；标题用 01 或 02 的样式（CONFIG 二选一）。可选 `seriousLook`：径向色散 + 暗角 + 6px 细网格（`fx_grid_1080x1920.png` 14%）。
- CONFIG：`video`（也可以填静态照片）、`trim`、`titleStyle: plate|badge`、`lines[]`、`seriousLook`。

### 05 `cutout_behind` 字压在人物后
- 来源：贝多芬「彻底失聪」「背对人海」「轻轻转身」。
- 构图：三层：背景照片（`drift` + 景深模糊可选 `blur 0–6px`）→ 居中大标题（`z 2`，中心 `y 640–700`）→ 人物抠像（`z 3`，底边贴画面底或出画，头顶压住标题下沿 20–40%）。
- CONFIG：`bg`、`cutout`、`cutoutBox`（`x y w`）、`lines[]`。
- 动效：背景 `drift` 1.00→1.06；抠像反向慢移 `y 0→-16px` 制造视差；标题 `rackFocus`。

### 06 `photo_card` 照片卡 + 名牌
- 来源：2001「库布里克 / 纯物理实拍」+「《2001：太空漫游》」海报卡、「25岁·道格拉斯·特朗布尔 / 狭缝扫描摄影」。
- 构图：1–2 张照片卡。卡片 `2px #111` 描边（纸面）或 `2px rgba(255,255,255,.75)`（暗场），投影 `0 16px 32px rgba(0,0,0,.45)`；`box` 为含描边的外框尺寸。
- 默认版面（纸面，`cards[]` 不写 `box` 时按张数自动排）：
  - 1 张：`x 120 y 320 w 840 h 1000`，`rot -1.5`。
  - 2 张拼贴叠放：A `x 64 y 290 w 620 h 760 rot -3`，B `x 400 y 880 w 600 h 470 rot 2.5`，B 叠在 A 上。
  - 3 张及以上没有默认值，每张自写 `box`。
- 说明 `caption` 在卡片下方左对齐，`28px`，不再居中，避免被叠放的卡片或角标遮住。
- 名牌 `tags[]` 的 `place`：`right` 贴卡片右侧、顶边下移 `36px`，若右端会超出 `x 1024` 则自动改为压在卡片右上角内侧；其余（默认 `corner`）压在卡片左下角内侧。名牌字号 `64px`。
- CONFIG：`surface`、`bg`（暗场时）、`cards[]`（`img`、`caption`、`at`，可选覆盖 `box: {x,y,w,h,rot}`）、`tags[]`（`text`、`style`、`card`、`place`、`at`）。
- 动效：卡片 `riseIn`，名牌 `sweepBadge` 晚 `0.14s`；卡片在场时慢推 `scale 1→1.03`。

### 07 `prop_showcase` 道具 / 文档特写
- 来源：贝多芬「乐谱 / 绝对不要看他」「遗书 / 从未寄出」「对话簿 / 以笔代耳」「巨型助听喇叭」、2001「奥斯卡 + 胶片盘」。
- 构图：背景为纸面、木板或暗场；道具抠像居中，宽 `620–820px`，中心 `y 640–760`，带落地投影；标题在道具上方 `y 400–520`，或直接压在文档上（遗书那种）。可叠第二个元素（喇叭 + 弹琴人物）。
- CONFIG：`surface: paper|wood|dark`、`props[]`（`img`、`box`、`at`）、`lines[]`、`callout`（`ellipse|underline|arrow` 圈住哪一行、`at`）。
- 动效：道具 `riseIn` 后持续 `scale 1→1.05`；`callout` 用 `drawStroke` 画黄色手绘椭圆（线宽 `5px`，略微不闭合）；可选声波弧线（2–3 条同心弧 `drawStroke` 依次出现）。

### 08 `question_card` 纸面设问
- 来源：贝多芬「一个连自己弹的琴声都听不见的人 / 究竟是怎么写出 / 人类历史上最伟大的交响曲的？」。
- 构图：纸面；整句 2–3 行整块水平居中，顶边 `y 300`，行距 `0.25em`；关键短语黄色高亮底（`#FDDE2C` 底 + 深色字）。
- 默认字号（`lines[].size` 不写时）：带 `accent` 的那一行（没有则取最后一行）为 `min(128, floor(952 / 字数))`，其余行为 `min(76, floor(952 / 字数))`。
- 默认抠像（不写 `cutoutBox` 时）：水平居中、宽 `820`、底边固定在 `y 1400`，向上自然延伸；若会盖住问句块，则等比缩小，与问句块底边至少留 `40px`。
- CONFIG：`lines[]`（`text`、`accent`、`at`，可选覆盖 `size`）、`cutout`、可选 `cutoutBox: {x,y,w}`（左上角定位，覆盖默认）。
- 动效：每行跟着配音 `rackFocus`；抠像 `riseIn` 在第一行之前。

### 09 `data_compare` 数据对比
- 来源：2001「1968 年造价 $52万→$75万 / 折合今日 $600万+」、贝多芬「皇室莅临惯例 3 次 / 贝多芬《第九》首演 5 次」。
- 构图（`variant: cards`）：纸面。标题 `var(--head)`（数字走 ChillDIN，其余 VoxSerif）900 `64px` 墨色居中，顶边 `y 300`。两张卡并排，各 `460×300`，`x 64` 与 `x 556`，顶边 `y 420`；标签 `var(--head)` 700 `32px`，数字 `ChillDIN 128px`、单位 `48px`。`accent` 卡整张填 `#FDDE2C`、字 `#0e0e0e`；其余卡细黑框。数字过长时整体自动缩小，保证不溢出卡片。
- `photo`（可选）：不写 `box` 时水平居中、宽 `840`、顶边 `y 800`、底边不超过 `y 1380`，高度按图片比例，超出则 `cover` 裁切；写 `box: {x,y,w,h}` 则按所写位置。
- 构图（`variant: bars`）：暗场（背景压暗到 `brightness .35`），顶部标题 `36px`，两条横向条形图宽 `920`、高 `14`，标签 `32px` 在条上方左侧，数值在右侧 `ChillDIN 52px`，对比项为黄色。
- CONFIG：`variant`、`surface`、`title`、`photo`、`items[]`（`label`、`from`、`to`、`decimals`、`unit`、`accent`、`at`）。
- 动效：`countUp` 与条形 `scaleX 0→value` 同步；先出基准项，再出对比项。

### 10 `diagram` 线稿图解
- 来源：2001「双面胶粘在透明玻璃上」旋转玻璃盘、「30吨·4层楼 摩天轮离心机」。
- 构图：纸面；标题在 `y 380–440`；图解区 `y 520–1340` 居中，`2–3px #111` 线条，标注 `20px VoxSerif` 配引线，强调件（钢笔、人物）用黄色；比例尺用细线 + `ChillDIN` 数字。照片类元素（摄影机）可以是小抠像。
- CONFIG：`title`、`svg`（项目内 SVG 文件，模板负责摆放与动画）、`labels[]`、`rotate`（需要旋转的元素 id、角度、起止秒）、`at[]`。
- 动效：线条 `drawStroke` 先画出框架，再出标注；旋转用代理对象驱动以保证逐帧确定。
- 说明：这是唯一可以不带照片层的模板（`data-asset-exempt="chart"`），与 09 合计不超过 20% 的场景。波形、信号曲线这类一次性动画也用本模板，把曲线写进项目自己的 SVG。

### 11 `outro` 片尾
- 来源：贝多芬纸面相框肖像 + 「命运夺走了他听见的能力 / 却没夺走他让世界听见的声音」+「路德维希·范·贝多芬 / Ludwig van Beethoven (1770–1827)」；2001 暗场「你只能亲手造出 / 一座真实的宇宙」+「2001 · STANLEY KUBRICK · 1968」。
- 构图：`surface: paper` 时相框肖像 `420×520` 居中 `y 520`，下方 2 行收束句 `40–52px`，再下方姓名 `56px` + 一条 `120px` 细线 + 斜体外文与年份 `22px`；`surface: dark` 时收束句在 `y 330`，署名小字 `letter-spacing .28em` 在 `y 1360`，上方 `48px` 黄色短线。
- CONFIG：`surface`、`portrait`、`lines[]`、`name`、`subtitle`、`at[]`。
- 动效：相框由模糊到清晰 `blur 16→0 1.2s`，收束句逐行 `rackFocus`，署名最后 `opacity` 淡入 `0.8s`。

### 全片层

- **`captions`**：在 HTML 里渲染字幕，不依赖 libass。`AlimamaShuHeiTi-Bold 64px`，白字，`-webkit-text-stroke` 外描边效果用 `paint-order: stroke fill` + `stroke 10px #000`（视觉上等于 Outline 5），投影 `0 2px 0 #000`；单行居中，中心 `y 1512`；每条 5–13 字、无标点。数据来自流水线生成的 `captions.json`（`[{start,end,text}]`），同时导出 `.srt`。
- **`transitions`**：`compositions/transitions.html`，`z 20`，放 `paper`、`flash`、`flicker` 的画面；`push` 由各场景调用 `VOX.cutMotion` 缩放自己的 `.stage`。
- **`grain_overlay`**：`compositions/grain_overlay.html` 与 `grain_0..5.png`，`z 30`。
- **`cover`**：`1080×1440` 与 `1440×1080` 两张，用 05 的字压人物构图：照片背景 + `VoxSerif` 900 `220px` 两行标题 + 人物抠像压住标题下沿，关键字黄色。用 HyperFrames 截单帧导出 PNG。

## 3. 共用文件

- `template/assets/vox.css`：颜色 token、字体 `@font-face`、`.headline` `.badge-yellow` `.badge-black` `.card` 等类。
- `template/assets/vox.js`：上表的动效函数，签名统一为 `fn(tl, target, at, opts)`，只往传入的 GSAP 时间线里加补间。
- 每个模板只含：CONFIG、DOM 结构、调用 `vox.js` 的几行时间线代码。改风格改共用文件，不改模板。

## 4. 预览图

每个模板用公有领域素材填一份示例 CONFIG，渲染关键帧拼成 `references/previews/<name>.jpg`（`3` 帧横排：入场中、完全展开、节拍二），供挑选场景时查看。
