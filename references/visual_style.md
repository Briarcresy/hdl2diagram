# 出版级架构图视觉风格指南（Visual Style Guide）

本指南确立 **Scheme A（极简学术论文美学：清爽浅色画布、低饱和度功能/阶段色盘、克制边框、清晰字体层级、强图底分离）** 作为 `rtl2diagram` 的**默认视觉起点（Default Starting Point）**，同时鼓励根据目标硬件的架构气质（CPU 流水线、SoC 互联、脉动阵列或流式算术核）灵活适配配色焦点、走线形态与领域微图元。

---

## 一、Scheme A 美学基调与双模式色彩策略

### 1. 明度阶梯与图底分离（Figure-Ground Hierarchy）
优秀的学术插图依靠明度对比建立空间秩序，而非靠粗黑边框堆砌：
- **底层画布（Canvas）**：纯净白底 `#FFFFFF`（必须在 SVG 顶层放置 `<rect width="100%" height="100%" fill="#FFFFFF"/>`，防止透明背景在深色阅读器中导致深色线条与文字隐身）。
- **一级系统容器 / 功能域色带（Zones / Panels）**：极清淡的高明度底色（如冷硅灰 `#F4F7FA`、暖米杏 `#FEF9EC`、淡薄荷 `#F0FDF4`、淡薰衣草 `#F6F3FC`），边框可采用柔和细线（`1px`，`#CBD5E1`）或圆角细虚线（`stroke-dasharray="5,3"`），亦可如 BOOM 一般直接采用无边框柔和圆角大色块。
- **二级核心模块（Functional Blocks）**：比外层容器更具辨识度的低饱和填充色或纯白高对比卡片，搭配 `1.2–1.5px` 沉稳深色边框（圆角 `rx="4"` 至 `rx="6"`）。
- **三级内部微图元（Inner Glyphs / Sub-units）**：纯白 `#FFFFFF` 或特定强调浅色（如 FMA 算子浅珊瑚粉 `#FADBD8`），使算子圆圈、SRAM 存储行与 FIFO 分格槽在模块内部清晰浮现。

### 2. 两种核心配色模式（按需择一，切忌混用打架）

同一张图中，**不要同时给模块涂满七八种鲜艳底色、又给连线涂满五六种彩色**。应根据叙事重心二选一：

#### 模式 1：功能角色着色模块 + 克制深色/双色连线（默认，适合 SoC、CPU 核、外设控制器）
通过低饱和度模块色相一眼区分“算、存、控、联、外设”，连线保持沉稳的深石板色与紫/青控制线：

| 架构角色 | 推荐填充色（纯色或柔和顶->底微渐变） | 边框色 | 适用模块示例 |
|---|---|---|---|
| **Compute（计算）** | `#EBF4FE`（或 `#F0F7FF -> #DCEBFA`）冰川浅蓝 | `#3B6E9C` | ALU, FPU, Core, Divider, Shifter, MAC |
| **Storage（存储）** | `#EEF8E9`（或 `#F2FAF0 -> #DCF0D5`）鼠尾草绿 | `#467A59` | SRAM, ROM, Cache, RegFile, Packer FIFO |
| **Control（控制）** | `#FEF1E8`（或 `#FFF6F0 -> #FBE0CE`）暖杏陶土 | `#A85D34` | FSM, Sequencer, Stall/Jump Ctrl, CLINT |
| **IO / Peripheral（接口/外设）** | `#F5F0FC`（或 `#F8F5FE -> #E7DFF8`）雾薰衣草 | `#65528F` | UART, SPI, GPIO, JTAG, Channel Adapter |
| **Interconnect（片上互联）** | `#F1F5F9`（或 `#F8FAFC -> #E2E8F0`）金属硅灰 | `#475569` | Bus Matrix (RIB), AXI/TL-UL Crossbar, Xbar |
| **Zoom-In / Highlight（焦点放大）** | `#FFFBEB`（底板） / `#FEF3C7`（高亮块）暖琥珀金 | `#B45309` | 被拉出局部放大的重点子系统或微架构改造点 |

#### 模式 2：清淡中性模块 + 高辨识度彩色数据流（适合多阶段加速器、脉动阵列、多协议共存系统）
当叙事核心是**追踪多阶段数据复用或多类张量流**（如 SCARF 的 `S1`–`S4` 四阶段、S² Engine 的特征/权重/结果三向流、Corundum 的存储/流/DMA/时钟四协议）时：
- 让绝大多数模块退居清爽的纯白 `#FFFFFF`、浅灰 `#F1F5F9` 或极淡单色；
- 用 3～5 种高对比、色盲友好的精选实线/虚线色彩赋予箭头生命：
  - 阶段/流 1（经典深蓝）：`#0284C7` 或 `#1D4ED8`
  - 阶段/流 2（活力琥珀橙）：`#EA580C` 或 `#D97706`
  - 阶段/流 3（翡翠森林绿）：`#15803D` 或 `#059669`
  - 阶段/流 4（洋红/玫红）：`#DB2777` 或 `#BE123C`
  - 控制/配置路径（紫罗兰虚线）：`#7C3AED`（`stroke-dasharray="5,3"`）

---

## 二、字体排版与全英文纯净规范（Typography）

1. **全英文标签与高兼容字符集**：
   - 图内所有文字必须为简洁规范的英文，**严禁包含任何中文字符**。
   - **规避罕见 Unicode 缺字陷阱**：在无界 Linux 服务器或 Inkscape 导出环境中，`①`–`⑭` 等带圈 Unicode 数字极易因字体缺失渲染成方块乱码 `□`。**一律使用 SVG `<circle>` + 居中纯 ASCII `<text>1</text>` 绘制带圈编号徽章**；若需通过最严格的 `--english-only` 检查，乘号与微操作也可安全写作 `48x48`、`x32`、`uOP`（或确认环境字体完备时使用常见拉丁扩展符号）。
2. **跨平台字体回退栈**：
   - **现代学术无衬线栈（首选，清晰利落）**：`font-family="'Inter', 'Helvetica Neue', Arial, 'Liberation Sans', sans-serif"`
   - **经典学术衬线栈（适合模块主标题强调）**：`font-family="Georgia, 'Times New Roman', 'Liberation Serif', serif"`
   - **紧凑参数/位宽等宽栈（可选）**：`font-family="'JetBrains Mono', 'Fira Code', Consolas, 'Liberation Mono', monospace"`
3. **三级字号与字重阶梯**：
   - **分区/面板标题**：`14px–16px`，`font-weight="700"`，深石板色 `#0F172A`，通常置于容器左上角或顶部色带中央。
   - **模块概念主名称**：`12px–14px`，`font-weight="600"` 或 `"700"`，颜色 `#0F172A`；下方可配一行 `10px–11px` 的灰色（`#475569`）架构规格副标（如 `32KB 8-way`、`8b -> 32b Packer`）。
   - **连线标注、端口名、表格与图例**：`10px–11.5px`，`font-weight="500"`；全图最小字号原则上**不小于 `9.5px`**，确保论文缩印后依然锐利易读。
4. **文本防溢出余量**：计算模块矩形宽度时，按英文字符平均宽度（约 `0.58 × font_size`）再加左右各 `14px–20px` 内边距留足呼吸空间；长概念名优先拆分为两行 `<tspan>` 居中排布，绝不让文字贴边或刺破外框。

---

## 三、连线、箭头与路由工艺（Routing & Arrows）

1. **因地制宜的路由形态**：
   - **圆角正交折线（主干首选）**：跨模块总线与系统互联优先沿水平/垂直通道走线，90° 拐角可使用 `Q` / `A` 指令做 `r = 4~6px` 微圆角过渡；平行的请求与返回线保持 `10px–16px` 均匀间距。
   - **自然对角斜线**：在圆形算子网络（如加法树汇合、点积树）、2D 脉动阵列的对角权重广播、梯形 MUX 扇入以及局部放大视锥虚线中，直接使用干净利落的斜向直线，比强行掰成锯齿状正交折线清晰得多。
   - **平滑曲线与宽扁通道箭头**：跨越多级的长距离反馈可采用平滑贝塞尔曲线优雅绕行；高带宽流水级间（如 `Fetch -> Decode -> Issue`）可使用浅色宽扁多边形块状箭头（Block Arrows），直接将带宽如 `16B/cycle` 印在箭头躯干内部或侧旁。
2. **线宽与线型语义**：
   - **主干总线 / 聚合数据流**：`2.0px–2.6px` 实线（深墨蓝灰 `#1E293B` 或阶段主题色），可附带紧凑的 `45°` 位宽斜杠 `/` 与位宽文字（如 `128b`、`32b`）。
   - **常规单路数据流**：`1.4px–1.8px` 实线；反向响应/读回通道可使用深青蓝 `#0E7490` 加以区分。
   - **控制 / 状态 / 中断流**：`1.2px–1.5px` 虚线（`stroke-dasharray="5,3"`，紫罗兰 `#6D28D9` 或深灰 `#475569`）。
3. **精准锚定与零压线标签**：
   - 箭头尖端必须**精准贴合目标模块或算子的外边框**（既不悬空留大缝，也不刺入模块内部遮挡文字）；统一使用小巧锐利的燕尾或三角 `<marker>`。
   - 连线文字标签若需跨越分组框虚线或其他背景分界线，务必在 `<text>` 下方垫一层贴合背景色的半透明圆角微底衬（`<rect rx="3" fill="#FFFFFF" fill-opacity="0.88"/>`），彻底杜绝线条横穿字母。

---

## 四、纯 SVG 领域微图元速绘锦囊（Micro-Visual Recipes）

无需任何外部图片素材，仅用几行基础 SVG 几何标签即可画出顶会级领域微图元：

- **`×N` 错位叠放立体层（Stacked Sheets）**：在主模块 `<rect x="X" y="Y" width="W" height="H"/>` **之前**（底层），先画两层偏移矩形 `<rect x="X+8" y="Y-8" ... fill="#E2E8F0"/>` 与 `<rect x="X+4" y="Y-4" ... fill="#F1F5F9"/>`，右上角标注醒目的 `x32` 或 `xN`。
- **带圈步骤徽章（Numbered Step Badge）**：`<circle cx="X" cy="Y" r="9" fill="#1E293B"/>`（或白底黑圈）配 `<text x="X" y="Y+3.5" text-anchor="middle" fill="#FFFFFF" font-size="10.5" font-weight="700">1</text>`，100% 跨平台无乱码。
- **圆形算子节点（Operator Node）**：`<circle cx="X" cy="Y" r="11" fill="#FFFFFF" stroke="#334155" stroke-width="1.4"/>` 内嵌居中的 `+`、`x`、`/`、`<<` 或 `exp` 文本。
- **FIFO 队列槽（Queue Glyph）**：一个宽约 `36–48px`、高约 `14–18px` 的白底小矩形，内部等距画 3～4 条垂直细分割线 `<line>`，一眼即知是缓冲队列。
- **SRAM 存储块（SRAM Bank Glyph）**：圆角矩形顶部切出一条深色表头带（写 `Key SRAM (196KB)`），下方画 3～4 条紧密排列的浅色水平存储行小条带。
- **交叉开关（Crossbar / Xbar Glyph）**：在横/纵长条形互联框内部，用极淡的细线（`stroke="#94A3B8" stroke-width="1"`）画出对角交叉 `X` 线或双漏斗蝴蝶结图标。
- **多路选择器（MUX / Arbiter Trapezoid）**：使用 `<polygon>` 绘制一侧宽、另一侧窄的等腰梯形（如左宽 `y1..y2` 接多路输入、右窄 `y1+8..y2-8` 接单路输出）。

---

## 五、构图平衡、留白与极简图例（Layout & Legend）

1. **画布比例与留白**：
   - 推荐画布宽度在 `800px–1400px` 之间，宽高比优先贴合学术排版习惯（横向大图常用 `16:9` 或 `16:10`，纵向多级流水线常用 `4:3` 或 `5:4`）。
   - 画布四周保留 `24px–32px` 的干净外边距；相邻模块之间至少留出 `24px–40px` 走线与标签通道，避免局部拥挤而另一侧空旷失衡。
2. **紧凑、克制的图例与标题**：
   - **默认省略顶部巨型标题**：学术论文与技术报告本身带有图题（Caption），画布顶部无需再占一大行写冗余标题（除非用户明确要求独立汇报海报图）。
   - **只画有信息增量的紧凑图例**：若图中所有模块与箭头本身已通过清晰命名自明（如 Headless NVDLA 或 BOOM），甚至无需强加图例；若使用了多色阶段流（`S1`–`S4`）、特殊线型（虚线 `Ctrl`、双色请求/响应）或特定算子色块（如粉色小格代表 `FMA`、红虚框代表 `Optional Feature`），则在画布边角空白处或底栏放置一个**紧凑圆角图例盒**，只列出实际用到的编码项，绝不堆砌冗长的“隐藏全局时钟扇出列表”。

---

## 六、跨渲染器 SVG 工程卫生（SVG Hygiene）

为确保生成的 SVG 在浏览器、Inkscape、LaTeX PDF 导出链（`rsvg-convert` / `inkscape --export-type=pdf`）及 `scripts/svg_check.py` 下 100% 稳定一致：

- **标准根元素声明**：根节点必须包含 `xmlns="http://www.w3.org/2000/svg"`、明确的 `viewBox="0 0 W H"` 以及成比例的 `width` 与 `height` 属性；不写 `<!DOCTYPE>` 或外部 `<?xml-stylesheet?>` 声明。
- **严禁脆弱特性**：
  - **禁用 `<filter>`**（如 `feDropShadow`、`feGaussianBlur` 在许多 PDF/矢量转换器中会触发整图低分辨率栅格化或黑块伪影；如需卡片立体感，直接在底层偏移 `(2, 3)` 画一个 `fill="#0F172A" fill-opacity="0.06"` 的纯矢量阴影 `<rect>`）。
  - **禁用 `<foreignObject>`**（HTML/CSS 折行在 Inkscape 与 `librsvg` 中常常完全丢失文本；多行文本一律使用标准 SVG `<text>` + `<tspan>`）。
  - **禁用 `<script>`、外部图片 `<image href="http..."/>` 与外部 `@import` 字体链接**。
- **唯一 ID 与零越界**：`<defs>` 中的所有 `<linearGradient>`、`<marker>`、`<clipPath>` 必须拥有全局唯一的 `id`；所有图元与文字包围盒均须完整落在 `viewBox` 边界之内，留足安全边距。

## 可复用的单向数据通路

下面的字节打包示例可单独保存为 SVG。仅复用间距、字体和箭头，按源码替换全部功能与方向。若设计是共享总线或闭环，沿用单个模块样式，另选互联布局。

```svg
<svg xmlns="http://www.w3.org/2000/svg" width="800" height="180" viewBox="0 0 800 180">
  <defs>
    <marker id="tip" markerUnits="userSpaceOnUse" markerWidth="10" markerHeight="10" refX="10" refY="5" orient="auto">
      <path d="M0 0 L10 5 L0 10 Z" fill="#253e58"/>
    </marker>
  </defs>
  <rect width="800" height="180" fill="white"/>
  <g stroke-width="1.5">
    <rect x="24" y="36" width="200" height="108" rx="8" fill="#eaf6ef" stroke="#428362"/>
    <rect x="300" y="36" width="200" height="108" rx="8" fill="#e9f2fc" stroke="#4274ac"/>
    <rect x="576" y="36" width="200" height="108" rx="8" fill="#eaf6ef" stroke="#428362"/>
  </g>
  <g fill="none" stroke="#253e58" stroke-width="2" marker-end="url(#tip)">
    <path d="M224 90 H300"/>
    <path d="M500 90 H576"/>
  </g>
  <g font-family="DejaVu Sans, sans-serif" text-anchor="middle" fill="#17324d">
    <g font-size="19" font-weight="bold">
      <text x="124" y="82">Input FIFO</text>
      <text x="400" y="82">Byte Packer</text>
      <text x="676" y="82">Output FIFO</text>
    </g>
    <g font-size="15">
      <text x="124" y="110">Buffer bytes</text>
      <text x="400" y="110">Assemble words</text>
      <text x="676" y="110">Queue words</text>
      <text x="262" y="78">8 bit</text>
      <text x="538" y="78">32 bit</text>
    </g>
  </g>
</svg>
```

每块宽 200，标题与左右边缘各留 16，文字可用宽度为 168。标题过长先简写或分行。扩宽时同步移动下游块、文字中心和箭头端点。位宽未经核实时删除对应标签。
