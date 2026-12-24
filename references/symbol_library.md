# 硬件符号库

> 优先用 `python3 "$SKILL_DIR/scripts/symbols.py" 名称 --info` 提取单个图元及局部坐标。需要修改内部结构时，再按标题查找对应片段。

按需复制一个完整的 `<g>`，放入主图的 SVG 根元素中。按 RTL 选择图元和端口，槽数、行数和端口数均为示例。配色与字体沿用[主图样式](visual_style.md)，跨模块连线参考[总线画法](bus_patterns.md)。

- **坐标**　各节标明局部宽 × 高，原点在左上角，向右、向下为正。锚点取短引线的外端，箭头尖端落在锚点上。默认左进右出，其他方向以各符号标注为准。
- **放置**　在组上加 `transform="translate(120 80) scale(1.5)"`，局部点 `(x,y)` 即落在 `(120+1.5x,80+1.5y)`。例如逻辑门输出 `(72,24)` 变为 `(228,116)`。等比缩放并为描边留出边距。
- **线条**　轮廓默认宽 1.2，分格线约为轮廓的 2/3。缩放后按主图线宽调整。由外层 `color` 统一指定线条和文字颜色。需要底色时，只给封闭的主体轮廓设置 `fill`，保留开放路径的 `fill="none"`。

## 1. 基础逻辑门

逻辑门沿用 IEEE 符号中按轮廓区分功能的画法。全部为 **72 × 48**，输出均为 `(72,24)`。单输入接 `(0,24)`，双输入从上到下接 `(0,14)`、`(0,34)`。

取反小圆的圆心为 `(58,24)`，半径 4。左端紧贴门体，输出从右端 `(62,24)` 引出。OR 的输入线止于凹弧，XOR 在其左侧再加一道平行弧，输入线穿过附加弧接到门体。

### BUF · 缓冲器

```svg
<g fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round">
  <polygon points="14,4 54,24 14,44"/>
  <path d="M0 24 H14 M54 24 H72"/>
</g>
```

### NOT · 反相器

```svg
<g fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round">
  <polygon points="14,4 54,24 14,44"/>
  <circle cx="58" cy="24" r="4"/>
  <path d="M0 24 H14 M62 24 H72"/>
</g>
```

### AND · 与门

```svg
<g fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round">
  <path d="M14 4 H34 A20 20 0 0 1 34 44 H14 Z"/>
  <path d="M0 14 H14 M0 34 H14 M54 24 H72"/>
</g>
```

### NAND · 与非门

```svg
<g fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round">
  <path d="M14 4 H34 A20 20 0 0 1 34 44 H14 Z"/>
  <circle cx="58" cy="24" r="4"/>
  <path d="M0 14 H14 M0 34 H14 M62 24 H72"/>
</g>
```

### OR · 或门

```svg
<g fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round">
  <path d="M12 4 Q40 4 54 24 Q40 44 12 44 Q28 24 12 4 Z"/>
  <path d="M0 14 H18 M0 34 H18 M54 24 H72"/>
</g>
```

### NOR · 或非门

```svg
<g fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round">
  <path d="M12 4 Q40 4 54 24 Q40 44 12 44 Q28 24 12 4 Z"/>
  <circle cx="58" cy="24" r="4"/>
  <path d="M0 14 H18 M0 34 H18 M62 24 H72"/>
</g>
```

### XOR · 异或门

```svg
<g fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round">
  <path d="M6 4 Q22 24 6 44"/>
  <path d="M12 4 Q40 4 54 24 Q40 44 12 44 Q28 24 12 4 Z"/>
  <path d="M0 14 H18 M0 34 H18 M54 24 H72"/>
</g>
```

### XNOR · 同或门

```svg
<g fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round">
  <path d="M6 4 Q22 24 6 44"/>
  <path d="M12 4 Q40 4 54 24 Q40 44 12 44 Q28 24 12 4 Z"/>
  <circle cx="58" cy="24" r="4"/>
  <path d="M0 14 H18 M0 34 H18 M62 24 H72"/>
</g>
```

## 2. 算术、移位与比较

除下文的 ALU 外，本节图元均为 **72 × 48**，结果接 `(72,24)`。双操作数 A、B 分别接 `(0,12)`、`(0,36)`，减法和除法按 A − B、A ÷ B 排列。乘加器的第三个操作数 C 从 `(36,48)` 输入。仅在 RTL 确有累加反馈时才画回路。

### Adder · 加法器

```svg
<g fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round">
  <circle cx="36" cy="24" r="20"/>
  <path d="M0 12 H20 M0 36 H20 M56 24 H72"/>
  <path d="M27 24 H45 M36 15 V33" stroke-width="2"/>
</g>
```

### Subtractor · 减法器

```svg
<g fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round">
  <circle cx="36" cy="24" r="20"/>
  <path d="M0 12 H20 M0 36 H20 M56 24 H72"/>
  <path d="M27 24 H45" stroke-width="2"/>
</g>
```

### Multiplier · 乘法器

```svg
<g fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round">
  <circle cx="36" cy="24" r="20"/>
  <path d="M0 12 H20 M0 36 H20 M56 24 H72"/>
  <path d="M29 17 L43 31 M29 31 L43 17" stroke-width="2"/>
</g>
```

### Divider · 除法器

```svg
<g fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round">
  <circle cx="36" cy="24" r="20"/>
  <path d="M0 12 H20 M0 36 H20 M56 24 H72"/>
  <path d="M27 24 H45" stroke-width="2"/>
  <g fill="currentColor" stroke="none">
    <circle cx="36" cy="16" r="2"/>
    <circle cx="36" cy="32" r="2"/>
  </g>
</g>
```

### MAC · 乘加器（A × B + C）

```svg
<g fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round">
  <circle cx="36" cy="24" r="20"/>
  <path d="M0 12 H20 M0 36 H20 M56 24 H72 M36 44 V48"/>
  <text x="36" y="28" text-anchor="middle" font-size="12" fill="currentColor" stroke="none">MAC</text>
</g>
```

### ALU · 算术逻辑单元

```svg
<g fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round">
  <polygon points="20,2 52,20 52,40 20,58 20,39 27,30 20,21"/>
  <path d="M0 14 H20 M0 46 H20 M52 30 H72"/>
  <text x="39.5" y="33.5" text-anchor="middle" font-size="10" fill="currentColor" stroke="none">ALU</text>
</g>
```

**72 × 60**。两个操作数分别接 `(0,14)`、`(0,46)`，结果接 `(72,30)`。专用加法器可将 `ALU` 替换为 `+`。若要突出运算选择，在组内补入 `<path d="M36 60 V49"/>`，选择端接 `(36,60)`。

### Left Shift · 左移器

```svg
<g fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round">
  <circle cx="36" cy="24" r="20"/>
  <path d="M0 24 H16 M36 44 V48 M56 24 H72"/>
  <path d="M34 17 L26 24 34 31 M45 17 L37 24 45 31" stroke-width="2"/>
</g>
```

### Right Shift · 右移器

```svg
<g fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round">
  <circle cx="36" cy="24" r="20"/>
  <path d="M0 24 H16 M36 44 V48 M56 24 H72"/>
  <path d="M38 17 L46 24 38 31 M27 17 L35 24 27 31" stroke-width="2"/>
</g>
```

两个移位器均从 `(0,24)` 输入数据，移位量接 `(36,48)`，结果从 `(72,24)` 输出。双尖角表示位移方向。移位量由信号决定时使用移位器。固定移位若只涉及布线，优先用[线注](bus_patterns.md#bit-operations)。需要区分逻辑右移与算术右移时，在图元外注明高位填充方式。

### Comparator · 比较器

```svg
<g fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round">
  <circle cx="36" cy="24" r="20"/>
  <path d="M0 12 H20 M0 36 H20 M56 24 H72"/>
  <text x="36" y="28" text-anchor="middle" font-size="12" fill="currentColor" stroke="none">CMP</text>
</g>
```

上方输入为 A，下方为 B。先核对 RTL 中的操作数顺序、符号属性和实际输出，再选择画法。以下变体均为 **72 × 48**。

- **固定条件，单路输出**：优先在圆内写关系符号。`--compare` 的 `eq/ne/lt/le/gt/ge` 分别对应 `= ≠ < ≤ > ≥`。例如 `cmp --compare lt` 表示 A < B。若有符号与无符号比较会影响理解，在图旁注明。
- **同时输出多种结果**：用矩形分列各项条件。`--compare multi` 从上到下输出 A > B、A = B、A < B，锚点为 `(72,10)`、`(72,24)`、`(72,38)`。只画 RTL 实际提供的结果，按需删减并重新对齐。
- **运行时选择条件**：用圆形 `CMP`，以 `--compare selectable` 从底部 `(36,48)` 接入选择信号，右侧只输出选中的结果。若只知道比较功能，沿用无选择端的通用图元，不推断具体条件。

## 3. 选择、分发与互联

<a id="selector-check"></a>

MUX 和 DEMUX 均为 **64 × 80**，Arbiter 为 **64 × 64**。两种梯形互为镜像，长边接多路，短边接单路，选择端接下斜边中点。梯形内部留白，不加文字或箭头。分发到选定的一路用 DEMUX，同时送往所有目的端用带分支点的广播线。

**选择器标注规则**。脚本自动在梯形轮廓上写入 `data-symbol="mux" data-inputs="3"` 或 `data-symbol="demux" data-outputs="2"`，数字按实际路数填写。自绘时把属性放在轮廓或仅含一个选择器的组上。多路端的每条引线都要在长边处起止。比例、端口名和功能说明放在轮廓外。

`svg_check.py --bbox-check --strict` 按画布坐标检查左右边竖直、上下对称的梯形。使用 `polygon` 或以 Z 闭合的直线 `path`，引线用直线、折线或线性路径。检查包括文字包围盒、显式起止箭头的锚点、独立三角形的中心及长边不同端点的数量。未标注的疑似选择器会触发警告。其他用途的相似梯形可用真实的 `data-symbol` 名称区分。

支持平移、缩放和无旋转错切的矩阵。旋转、曲线、`use` 引用和样式表定义的箭头等情况需目检。自动检查不验证选择极性或 RTL 绑定。

### MUX · 多路选择器

```svg
<g fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round">
  <polygon points="17,2 47,18 47,62 17,78"/>
  <path d="M0 20 H17 M0 60 H17"/>
  <path d="M47 40 H64 M32 70 V80"/>
</g>
```

默认两路输入接 `(0,20)`、`(0,60)`，输出接 `(64,40)`，选择端接 `(32,80)`。用 `symbols.py mux --inputs N` 调整输入数。第 i 路纵坐标为 `y=80(i+0.5)/N`（i 从 0 起，N ≥ 2），四路时为 10、30、50、70。N ≥ 20 时改在长边内均匀分布，纵坐标为 `2+76(i+0.5)/N`。按实际选择极性连接，不在图元内标输入编号。端口过密时加高梯形。

### DEMUX · 分路器

```svg
<g fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round">
  <polygon points="17,18 47,2 47,78 17,62"/>
  <path d="M0 40 H17"/>
  <path d="M47 20 H64 M47 60 H64 M32 70 V80"/>
</g>
```

输入接 `(0,40)`，默认两路输出接 `(64,20)`、`(64,60)`，选择端接 `(32,80)`。用 `symbols.py demux --outputs N` 调整输出数。输出端纵坐标按 MUX 输入端的公式计算。

### Arbiter · 仲裁器

```svg
<g fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round">
  <rect x="8" y="4" width="48" height="56"/>
  <path d="M0 8 H8 M0 24 H8 M0 40 H8 M0 56 H8 M56 32 H64"/>
  <text x="32" y="36" text-anchor="middle" font-size="12" fill="currentColor" stroke="none">Arbiter</text>
</g>
```

四路请求接 `x=0`，纵坐标为 8、24、40、56。授权向量或获选编号从 `(64,32)` 输出。若仲裁器只产生选择信号，将此端接到 MUX 选择端，数据另接 MUX 各输入。

### Crossbar · 交叉开关

```svg
<g fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round">
  <rect x="12" y="4" width="104" height="56"/>
  <path d="M0 16 H12 M0 48 H12 M116 16 H128 M116 48 H128"/>
  <path d="M23 20 H58 M23 44 H58 M23 20 L58 44 M23 44 L58 20" stroke-width="1.1"/>
  <circle cx="23" cy="20" r="2.3" fill="currentColor"/>
  <circle cx="58" cy="20" r="2.3" fill="currentColor"/>
  <circle cx="23" cy="44" r="2.3" fill="currentColor"/>
  <circle cx="58" cy="44" r="2.3" fill="currentColor"/>
  <text x="87" y="36" text-anchor="middle" font-size="13" fill="currentColor" stroke="none">Xbar</text>
</g>
```

**128 × 64**。左侧输入接 `(0,16)`、`(0,48)`，右侧输出接 `(128,16)`、`(128,48)`。四个圆点表示路由端点，直线和斜线分别表示直通与交叉两种可选路径。中央交点不相连。扩展时两侧按实际输入、输出路数分别排布。

## 4. 时序与缓冲

仅在需要强调时序边界时画时钟小三角。常规总线图省略全局时钟网，跨域处就地标明时钟域。

### Register / D-FF · 寄存器与 D 触发器

```svg
<g fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round">
  <rect x="18" y="4" width="36" height="48"/>
  <path d="M0 20 H18 M54 20 H72 M0 40 H18 M18 34 L27 40 18 46"/>
  <text x="27" y="24" text-anchor="middle" font-size="12" fill="currentColor" stroke="none">D</text>
  <text x="45" y="24" text-anchor="middle" font-size="12" fill="currentColor" stroke="none">Q</text>
</g>
```

**72 × 56**。D 接 `(0,20)`，Q 接 `(72,20)`，上升沿时钟接 `(0,40)`。多路数据在同一流水级边界一起寄存时，可用下方的 Pipeline Register。

### Latch · 锁存器

```svg
<g fill="none" stroke="currentColor" stroke-width="1.2">
  <rect x="20" y="4" width="40" height="48"/>
  <path d="M0 19 H20 M60 19 H80 M0 40 H20"/>
  <g fill="currentColor" stroke="none" text-anchor="middle" font-size="10">
    <text x="29" y="22.5">D</text>
    <text x="51" y="22.5">Q</text>
    <text x="29" y="43" font-size="8">EN</text>
  </g>
</g>
```

**80 × 56**。D 接 `(0,19)`，Q 接 `(80,19)`，使能 EN 接左下方 `(0,40)`。图示为高电平透明的锁存器，使能端不画时钟三角。

### Pipeline Register · 流水线寄存器

```svg
<g fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round">
  <rect x="40" y="2" width="20" height="79"/>
  <path d="M0 16 H40 M60 16 H100 M0 33 H40 M60 33 H100 M0 50 H40 M60 50 H100"/>
  <path d="M50 81 V90 M44.5 81 L50 74 55.5 81"/>
</g>
```

**100 × 90**。输入接左侧 `x=0`，输出接右侧 `x=100`，逐路对齐 `y=16,33,50`。底部上升沿时钟接 `(50,90)`。按实际通路数增减引线，跨越该级但未寄存的旁路应绕开竖条。

### Shift Register · 移位寄存器

```svg
<g fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round">
  <rect x="12" y="8" width="96" height="32"/>
  <path d="M0 24 H12 M108 24 H120"/>
  <path d="M36 8 V40 M60 8 V40 M84 8 V40" stroke-width="0.8"/>
  <path d="M20 19 L26 24 20 29 M44 19 L50 24 44 29 M68 19 L74 24 68 29 M92 19 L98 24 92 29"/>
</g>
```

**120 × 48**。串行输入接 `(0,24)`，末级输出接 `(120,24)`。槽内尖角表示移位方向。需要抽头时，从对应槽位底边中点引出，如第二级接 `(48,40)`。

### Counter · 计数器

```svg
<g fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round">
  <rect x="12" y="4" width="64" height="40"/>
  <path d="M0 24 H12 M76 24 H88"/>
  <text x="44" y="28" text-anchor="middle" font-size="12" fill="currentColor" stroke="none">Counter</text>
</g>
```

**88 × 48**。计数使能接 `(0,24)`，计数值接 `(88,24)`。

### Sync FIFO · 同步队列

```svg
<g fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round">
  <rect x="12" y="4" width="120" height="48"/>
  <path d="M0 37 H12 M132 37 H144"/>
  <path d="M12 22 H132 M32 22 V52 M52 22 V52 M72 22 V52 M92 22 V52 M112 22 V52" stroke-width="0.8"/>
  <text x="72" y="17" text-anchor="middle" font-size="12" fill="currentColor" stroke="none">Sync FIFO</text>
</g>
```

### Async FIFO · 异步队列

```svg
<g fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round">
  <rect x="12" y="4" width="120" height="48"/>
  <path d="M0 37 H12 M132 37 H144"/>
  <path d="M12 22 H132 M32 22 V52 M52 22 V52 M72 22 V52 M92 22 V52 M112 22 V52" stroke-width="0.8"/>
  <text x="72" y="17" text-anchor="middle" font-size="12" fill="currentColor" stroke="none">Async FIFO</text>
</g>
```

两种 FIFO 共用 **144 × 56** 的队列样式，只用 `Sync FIFO` 和 `Async FIFO` 区分。写入端接 `(0,37)`，读出端接 `(144,37)`。需要强调跨时钟域时，在写入端和读出端外侧标明实际时钟域。

## 5. 存储器与缓存

均为 **144 × 80**。默认按端口合并地址、数据与控制信号。需要分开画读写通路时，按 RTL 增减引线。

| 图元 | 输入锚点 | 输出锚点 |
|---|---|---|
| SRAM / DRAM | 请求 `(0,50)` | 读出数据 `(144,50)` |
| ROM | 只读地址 `(0,50)` | 读出数据 `(144,50)` |
| RegFile | 写端口 `(0,22)`、`(0,58)`，读地址 `(52,0)`、`(92,0)` | 读数据 `(144,22)`、`(144,58)` |
| Cache | 查询 `(0,50)` | 响应 `(144,50)` |

SRAM、DRAM 和 ROM 共用阵列轮廓，中央图标分别表示双反相器锁存、电容储存与周期刷新、正常工作时只读。图标只用于辨认存储类型，不代表额外的 RTL 实例或端口，横线数量也不表示容量。

### SRAM · 单存储体

```svg
<g fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round">
  <rect x="12" y="4" width="120" height="72"/>
  <path d="M0 50 H12 M132 50 H144 M12 24 H132"/>
  <path d="M12 37 H50 M94 37 H132 M12 50 H50 M94 50 H132 M12 63 H50 M94 63 H132" stroke-width="0.8"/>
  <text x="72" y="19" text-anchor="middle" font-size="13" fill="currentColor" stroke="none">SRAM</text>
  <path d="M58 42 H66 M78 42 H86 V58 H78 M66 58 H58 V42"/>
  <path d="M66 37 L75 42 66 47 Z M78 53 L69 58 78 63 Z"/>
  <circle cx="76.5" cy="42" r="1.5"/>
  <circle cx="67.5" cy="58" r="1.5"/>
</g>
```

### ROM · 只读存储器

```svg
<g fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round">
  <rect x="12" y="4" width="120" height="72"/>
  <path d="M0 50 H12 M132 50 H144 M12 24 H132"/>
  <path d="M12 37 H50 M94 37 H132 M12 50 H50 M94 50 H132 M12 63 H50 M94 63 H132" stroke-width="0.8"/>
  <text x="72" y="19" text-anchor="middle" font-size="13" fill="currentColor" stroke="none">ROM</text>
  <path d="M65 47 V43 A7 7 0 0 1 79 43 V47" stroke-width="1.8"/>
  <rect x="61" y="47" width="22" height="16" rx="2" stroke-width="1.5"/>
  <circle cx="72" cy="54" r="1.8" fill="currentColor" stroke="none"/>
  <path d="M72 54 V58" stroke-width="1.8"/>
</g>
```

### DRAM · 动态随机存储器

```svg
<g fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round">
  <rect x="12" y="4" width="120" height="72"/>
  <path d="M0 50 H12 M132 50 H144 M12 24 H132"/>
  <path d="M12 37 H50 M94 37 H132 M12 50 H50 M94 50 H132 M12 63 H50 M94 63 H132" stroke-width="0.8"/>
  <text x="72" y="19" text-anchor="middle" font-size="13" fill="currentColor" stroke="none">DRAM</text>
  <path d="M72 40 V48 M65 48 H79 M65 52 H79 M72 52 V60" stroke-width="1.6"/>
  <path d="M86 52 A14 14 0 1 1 83 41.34 M83 35 V41.34 H76.66" stroke-width="1.5"/>
</g>
```

按实际集成位置放置 DRAM。仅在确认是片外存储器时将其画在芯片边界之外，片数与通道数按实际配置标注。

### RegFile · 寄存器堆

```svg
<g fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round">
  <rect x="40" y="8" width="64" height="64"/>
  <path d="M0 22 H40 M0 58 H40 M52 0 V8 M92 0 V8 M104 22 H144 M104 58 H144"/>
  <text x="72" y="23" text-anchor="middle" font-size="13" fill="currentColor" stroke="none">Reg File</text>
  <g stroke-width="0.85">
    <rect x="56" y="28" width="32" height="11"/>
    <rect x="56" y="42" width="32" height="11"/>
    <rect x="56" y="56" width="32" height="11"/>
  </g>
</g>
```

小方框居中排成一列，每格表示一个寄存器。格数和尺寸仅作示意，不代表实际寄存器数量和位宽。图内不标端口编号。按 RTL 调整读写端口数量，需要时在框外标明地址、数据、写使能及位宽。

### Cache · 高速缓存

```svg
<g fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round">
  <rect x="12" y="4" width="120" height="72"/>
  <path d="M0 50 H12 M132 50 H144 M12 24 H132"/>
  <text x="72" y="19" text-anchor="middle" font-size="13" fill="currentColor" stroke="none">Cache</text>
  <g stroke-width="0.85">
    <rect x="25" y="30" width="94" height="10"/>
    <rect x="25" y="45" width="94" height="10"/>
    <rect x="25" y="60" width="94" height="10"/>
    <path d="M48 30 V40 M48 45 V55 M48 60 V70"/>
  </g>
</g>
```

每行左侧是标签，右侧是数据。行数仅作示意，不代表相联度。需要展示未命中、回填或写回时，按 RTL 另画相应路径。

展开组相联缓存时，可将一个组的各路（Way）按行排列。若同时分为多个存储体（Bank），可将各 Bank 按列排布。需要展开命中选择时，结合有效位和标签比较结果，画出实际的数据选择逻辑。

## 6. 处理单元与归约

单次乘加用第 2 节的 MAC。要说明部分和存在哪里，展开一个 PE。要说明相邻 PE 如何复用数据，画阵列。若点积采用逐周期累加，保留反馈路径，避免误画成并行加法树。

### PE · 处理单元（Processing Element）

```svg
<g fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round">
  <rect x="8" y="8" width="64" height="64"/>
  <path d="M0 32 H8 M40 0 V8 M72 32 H80 M40 72 V80 M72 58 H80"/>
  <text x="40" y="24" text-anchor="middle" font-size="12" fill="currentColor" stroke="none">PE</text>
  <circle cx="40" cy="40" r="11"/>
  <path d="M32 37 L38 43 M32 43 L38 37 M42 40 H49 M45.5 36.5 V43.5 M40 51 V55"/>
  <rect x="28" y="55" width="24" height="10"/>
  <path d="M52 60 H62 V40 H51 M62 58 H72 M58 37 L54 40 58 43"/>
  <circle cx="62" cy="58" r="1.6" fill="currentColor"/>
</g>
```

**80 × 80**。示例把部分和保存在本地寄存器中。A 从 `(0,32)` 送入，向右转发至 `(80,32)`。B 从 `(40,0)` 送入，向下转发至 `(40,80)`。累加结果另从 `(80,58)` 读出。按实际数据流删改转发口或反馈线。

### PE Array · 脉动阵列局部（Systolic Array）

```svg
<g fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round">
  <rect x="16" y="16" width="40" height="40"/>
  <text x="36" y="40" text-anchor="middle" font-size="12" fill="currentColor" stroke="none">PE</text>
  <rect x="88" y="16" width="40" height="40"/>
  <text x="108" y="40" text-anchor="middle" font-size="12" fill="currentColor" stroke="none">PE</text>
  <rect x="16" y="88" width="40" height="40"/>
  <text x="36" y="112" text-anchor="middle" font-size="12" fill="currentColor" stroke="none">PE</text>
  <rect x="88" y="88" width="40" height="40"/>
  <text x="108" y="112" text-anchor="middle" font-size="12" fill="currentColor" stroke="none">PE</text>
  <path d="M0 36 H16 M56 36 H88 M128 36 H144 M0 108 H16 M56 108 H88 M128 108 H144"/>
  <path d="M36 0 V16 M36 56 V88 M36 128 V144 M108 0 V16 M108 56 V88 M108 128 V144"/>
  <path d="M68 32 L74 36 68 40 M68 104 L74 108 68 112 M32 68 L36 74 40 68 M104 68 L108 74 112 68"/>
</g>
```

**144 × 144**。以 2 × 2 邻域展示逐级转发。A 沿行从 `x=0` 到 `144`，行中心为 `y=36,108`。B 沿列从 `y=0` 到 `144`，列中心为 `x=36,108`。这里只画操作数的传递，结果读出另接。若数据由共享总线广播，改用分支线。

### Adder Tree · 四输入归约树

```svg
<g fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round">
  <circle cx="32" cy="24" r="15"/>
  <circle cx="32" cy="72" r="15"/>
  <circle cx="88" cy="48" r="15"/>
  <path d="M0 15 H20 M0 33 H20 M0 63 H20 M0 81 H20 M47 24 H60 L76 39 M47 72 H60 L76 57 M103 48 H120"/>
  <path d="M24 24 H40 M32 16 V32 M24 72 H40 M32 64 V80 M80 48 H96 M88 40 V56" stroke-width="1.8"/>
</g>
```

**120 × 96**。四路输入接 `x=0`，纵坐标依次为 15、33、63、81，结果从 `(120,48)` 输出。每一级将相邻两项合并。最大值归约可将各圆中的加号换成 `Max`。只有相邻级之间确有寄存器时才插入寄存器符号。

## 7. 非线性算子

**96 × 48**，输入接 `(0,24)`，输出接 `(96,24)`。

### ReLU · 修正线性单元

```svg
<g fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round">
  <rect x="10" y="4" width="76" height="40"/>
  <path d="M0 24 H10 M86 24 H96"/>
  <path d="M17 32 H28 L42 16" stroke-width="2"/>
  <text x="63" y="28" text-anchor="middle" font-size="12" fill="currentColor" stroke="none">ReLU</text>
</g>
```

## 8. 编解码与查表

编码器和译码器均为 **96 × 48**。拼接、截取和扩展见[位操作与连线标注](bus_patterns.md#bit-operations)。

### Encoder · 编码器

```svg
<g fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round">
  <rect x="12" y="4" width="72" height="40"/>
  <path d="M0 9 H12 M0 19 H12 M0 29 H12 M0 39 H12 M84 16 H96 M84 32 H96"/>
  <text x="48" y="28" text-anchor="middle" font-size="12" fill="currentColor" stroke="none">Encoder</text>
</g>
```

### Decoder · 译码器

```svg
<g fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round">
  <rect x="12" y="4" width="72" height="40"/>
  <path d="M0 16 H12 M0 32 H12 M84 9 H96 M84 19 H96 M84 29 H96 M84 39 H96"/>
  <text x="48" y="28" text-anchor="middle" font-size="12" fill="currentColor" stroke="none">Decoder</text>
</g>
```

左侧 `x=0` 输入，右侧 `x=96` 输出。四线侧接 `y=9,19,29,39`，两线侧接 `y=16,32`。图示为独热码与二进制码的转换。涉及多请求竞争时，按实际功能标明优先编码或仲裁。

### LUT · 查找表

```svg
<g fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round">
  <rect x="23" y="4" width="70" height="64"/>
  <path d="M0 28 H23 M0 39 H23 M0 50 H23 M93 39 H116"/>
  <path d="M34 24 H82 V60 H34 Z M50 24 V60 M34 33 H82 M34 42 H82 M34 51 H82" stroke-width="0.75"/>
  <text x="58" y="19" text-anchor="middle" font-size="12" fill="currentColor" stroke="none">LUT</text>
</g>
```

**116 × 72**。输入接 `(0,28)`、`(0,39)`、`(0,50)`，结果接 `(116,39)`。表格左列示意索引，右列示意查找结果，行数不代表容量。按 RTL 调整输入数量，地址总线可合并到中间输入端。
