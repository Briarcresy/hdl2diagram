# 硬件符号库

> 优先用 `python3 "$SKILL_DIR/scripts/symbols.py" 名称 --info` 提取单个图元及局部坐标。需要修改内部结构时，再按标题查找对应片段。

按需复制一个完整的 `<g>`，放入主图的 SVG 根元素中。按 RTL 选择图元和端口，槽数、行数和端口数均为示例。配色与字体沿用[主图样式](visual_style.md)，跨模块连线参考[总线画法](bus_patterns.md)。

- **坐标**　各节标明局部宽 × 高，原点在左上角，向右、向下为正。锚点取短引线的外端，箭头尖端落在锚点上。默认左进右出，其他方向以各符号标注为准。
- **放置**　在组上加 `transform="translate(120 80) scale(1.5)"`，局部点 `(x,y)` 即落在 `(120+1.5x,80+1.5y)`。例如逻辑门输出 `(72,24)` 变为 `(228,116)`。等比缩放并为描边留出边距。
- **线条**　轮廓默认宽 1.2，分格线约为轮廓的 2/3。缩放后按主图线宽调整。由外层 `color` 统一指定线条和文字颜色。需要底色时，只给封闭的主体轮廓设置 `fill`，保留开放路径的 `fill="none"`。

## 1. 基础逻辑门

逻辑门沿用 IEEE 符号中按轮廓区分功能的画法。全部为 **72 × 48**，输出均为 `(72,24)`。单输入接 `(0,24)`，双输入从上到下接 `(0,14)`、`(0,34)`。三态缓冲器的高有效使能接 `(34,48)`。

取反小圆的圆心为 `(58,24)`，半径 4。左端紧贴门体，输出从右端 `(62,24)` 引出。OR 的输入线止于凹弧，XOR 在其左侧再加一道平行弧，输入线穿过附加弧接到门体。

### BUF · 缓冲器

```svg
<g fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round">
  <polygon points="14,4 54,24 14,44"/>
  <path d="M0 24 H14 M54 24 H72"/>
</g>
```

### Tri-state BUF · 三态缓冲器

```svg
<g fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round">
  <polygon points="14,4 54,24 14,44"/>
  <path d="M0 24 H14 M54 24 H72 M34 34 V48"/>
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

### ALU / Adder · 斜边运算单元

```svg
<g fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round">
  <polygon points="20,2 52,12 52,48 20,58 20,39 27,30 20,21"/>
  <path d="M0 14 H20 M0 46 H20 M52 30 H72"/>
  <text x="39.5" y="33.5" text-anchor="middle" font-size="10" fill="currentColor" stroke="none">ALU</text>
</g>
```

**72 × 60**。两个操作数分别接 `(0,14)`、`(0,46)`，结果接 `(72,30)`。专用加法器可将 `ALU` 替换为 `+`。若要突出运算选择，在组内补入 `<path d="M36 60 V53"/>`，选择端接 `(36,60)`。

### Shifter · 移位器

```svg
<g fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round">
  <circle cx="36" cy="24" r="20"/>
  <path d="M0 24 H16 M36 44 V48 M56 24 H72"/>
  <path d="M34 17 L26 24 34 31 M45 17 L37 24 45 31" stroke-width="2"/>
</g>
```

数据接 `(0,24)`，移位量接 `(36,48)`。图示左移 `<<`，右移 `>>` 时只给最后一条路径加 `transform="rotate(180 36 24)"`。固定移位可删去 `M36 44 V48`。

### Comparator · 比较器

```svg
<g fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round">
  <circle cx="36" cy="24" r="20"/>
  <path d="M0 12 H20 M0 36 H20 M56 24 H72"/>
  <text x="36" y="28" text-anchor="middle" font-size="12" fill="currentColor" stroke="none">CMP</text>
</g>
```

单一判定可将 `CMP` 换为 `&lt;`、`=` 或 `&gt;`。多种判定同时输出时，分别标明各路条件。

## 3. 选择、分发与互联

MUX 为 **64 × 80**，DEMUX 和 Arbiter 为 **64 × 64**。梯形的长边接多路，短边接单路，选择端接下斜边中点。MUX 和 DEMUX 中央分别写 `MUX` 和 `DEMUX`，不标路数比。若需区分用途，可将 `PC MUX` 等功能名称分两行居中排布。分发到选定的一路用 DEMUX，同时送往所有目的端用带分支点的广播线。

### MUX 2:1 · 二选一

```svg
<g fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round">
  <polygon points="17,2 47,18 47,62 17,78"/>
  <path d="M0 20 H17 M0 60 H17 M47 40 H64 M32 70 V80"/>
  <text x="21" y="23" font-size="9" font-style="italic" fill="currentColor" stroke="none">D0</text>
  <text x="32" y="43.5" text-anchor="middle" font-size="10" fill="currentColor" stroke="none">MUX</text>
  <text x="21" y="63" font-size="9" font-style="italic" fill="currentColor" stroke="none">D1</text>
</g>
```

D0、D1 分别接 `(0,20)`、`(0,60)`，输出接 `(64,40)`，选择端接 `(32,80)`。按 RTL 的实际选择极性标注输入。

### MUX N:1 · 多选一

```svg
<g fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round">
  <polygon points="17,2 47,18 47,62 17,78"/>
  <path d="M0 10 H17 M0 30 H17 M0 50 H17 M0 70 H17 M47 40 H64 M32 70 V80"/>
  <text x="32" y="43.5" text-anchor="middle" font-size="10" fill="currentColor" stroke="none">MUX</text>
</g>
```

四路示例从 `x=0` 输入，纵坐标为 10、30、50、70。输出接 `(64,40)`，选择端接 `(32,80)`。改为 N 路时，令第 i 路的 `y=10+60i/(N−1)`（i 从 0 起，N ≥ 2）。端口过密时加高梯形。

### DEMUX 1:N · 一分多

```svg
<g fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round">
  <polygon points="12,16 52,4 52,60 12,48"/>
  <path d="M0 32 H12 M52 8 H64 M52 24 H64 M52 40 H64 M52 56 H64 M32 54 V64"/>
  <text x="32" y="35" text-anchor="middle" font-size="9" fill="currentColor" stroke="none">DEMUX</text>
</g>
```

四路示例从 `(0,32)` 输入，在 `x=64` 输出，纵坐标为 8、24、40、56，选择端接 `(32,64)`。改为 N 路时，令第 i 路的 `y=8+48i/(N−1)`（i 从 0 起，N ≥ 2）。端口过密时加高梯形。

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
  <path d="M20 16 V48 L56 16 V48 Z" stroke-width="0.8" stroke-opacity="0.65"/>
  <text x="86" y="36" text-anchor="middle" font-size="13" fill="currentColor" stroke="none">Xbar</text>
</g>
```

**128 × 64**。左侧输入接 `(0,16)`、`(0,48)`，右侧输出接 `(128,16)`、`(128,48)`。内部交叉线表示可选路由，交点不加实心圆。扩展时两侧按实际输入、输出路数分别排布。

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

**72 × 56**。D 接 `(0,20)`，Q 接 `(72,20)`，上升沿时钟接 `(0,40)`。简画流水寄存器时可删去时钟引线和三角，只留数据通路。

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
  <path d="M12 22 H132 M32 22 V52 M52 22 V52 M92 22 V52 M112 22 V52" stroke-width="0.8"/>
  <path d="M72 4 V52" stroke-dasharray="4 3"/>
  <text x="42" y="17" text-anchor="middle" font-size="12" fill="currentColor" stroke="none">Wr Clk</text>
  <text x="102" y="17" text-anchor="middle" font-size="12" fill="currentColor" stroke="none">Rd Clk</text>
</g>
```

两种 FIFO 均为 **144 × 56**，写入端接 `(0,37)`，读出端接 `(144,37)`。异步队列的竖虚线区分读写时钟域，不表示存储容量对半分配。无需展开同步逻辑时，保留这条分界线和两侧域名即可。

## 5. 存储器与检索

均为 **144 × 80**。默认按端口合并地址、数据与控制信号。需要分开画读写通路时，按 RTL 增减引线。

| 图元 | 输入锚点 | 输出锚点 |
|---|---|---|
| SRAM / DRAM | 请求 `(0,50)` | 读出数据 `(144,50)` |
| 双 Bank SRAM | 两路请求 `(42,0)`、`(102,0)` | 两路读出数据 `(42,80)`、`(102,80)` |
| ROM | 只读地址 `(0,50)` | 读出数据 `(144,50)` |
| RegFile | 写端口 `(0,22)`、`(0,58)`，读地址 `(52,0)`、`(92,0)` | 读数据 `(144,22)`、`(144,58)` |
| Cache | 查询 `(0,50)` | 响应 `(144,50)` |
| CAM | 检索键 `(0,50)` | 各行匹配位 `(144,32)`、`(144,50)`、`(144,68)` |
| Tag Array | 组索引 `(0,50)` | 两路标签 `(144,37)`、`(144,63)` |

### SRAM · 单存储体

```svg
<g fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round">
  <rect x="12" y="4" width="120" height="72"/>
  <path d="M0 50 H12 M132 50 H144"/>
  <path d="M12 24 H132 M12 34 H132 M12 44 H132 M12 56 H132 M12 66 H132" stroke-width="0.8"/>
  <text x="72" y="18" text-anchor="middle" font-size="12" fill="currentColor" stroke="none">SRAM</text>
</g>
```

### Banked SRAM · 多存储体

```svg
<g fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round">
  <rect x="12" y="8" width="120" height="64"/>
  <path d="M42 0 V8 M102 0 V8 M42 72 V80 M102 72 V80 M72 8 V72"/>
  <path d="M12 28 H132 M12 39 H132 M12 50 H132 M12 61 H132" stroke-width="0.8"/>
  <text x="42" y="22" text-anchor="middle" font-size="12" fill="currentColor" stroke="none">Bank 0</text>
  <text x="102" y="22" text-anchor="middle" font-size="12" fill="currentColor" stroke="none">Bank 1</text>
</g>
```

每个 Bank 占一列，独立端口沿列中心上下对齐。若多个 Bank 共用接口，应在外侧画出实际的选路或仲裁逻辑。

### ROM · 只读存储器

```svg
<g fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round">
  <rect x="12" y="4" width="120" height="72"/>
  <path d="M0 50 H12 M132 50 H144"/>
  <path d="M12 24 H132 M44 24 V76 M100 24 V76 M44 37 H100 M44 50 H100 M44 63 H100" stroke-width="0.8"/>
  <text x="72" y="18" text-anchor="middle" font-size="12" fill="currentColor" stroke="none">ROM</text>
  <text x="28" y="54" text-anchor="middle" font-size="11" fill="currentColor" stroke="none">Addr</text>
  <text x="116" y="54" text-anchor="middle" font-size="11" fill="currentColor" stroke="none">Data</text>
</g>
```

### DRAM · 外部存储器

```svg
<g fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round">
  <path d="M20 10 V4 H132 V38 M16 16 V10 H128 V42"/>
  <rect x="12" y="16" width="112" height="60"/>
  <path d="M0 50 H12 M124 50 H144"/>
  <text x="68" y="50" text-anchor="middle" font-size="14" fill="currentColor" stroke="none">DRAM</text>
</g>
```

将外部存储器放在芯片边界之外。叠片轮廓仅作识别，片数与通道数另按实际配置标注。

### RegFile · 多端口寄存器堆

```svg
<g fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round">
  <rect x="12" y="8" width="120" height="64"/>
  <path d="M0 22 H12 M0 58 H12 M52 0 V8 M92 0 V8 M132 22 H144 M132 58 H144"/>
  <rect x="44" y="32" width="56" height="32" stroke-width="0.8"/>
  <path d="M44 40 H100 M44 48 H100 M44 56 H100" stroke-width="0.8"/>
  <text x="72" y="24" text-anchor="middle" font-size="12" fill="currentColor" stroke="none">RegFile</text>
  <text x="28" y="26" text-anchor="middle" font-size="11" fill="currentColor" stroke="none">W0</text>
  <text x="28" y="62" text-anchor="middle" font-size="11" fill="currentColor" stroke="none">W1</text>
  <text x="116" y="26" text-anchor="middle" font-size="11" fill="currentColor" stroke="none">R0</text>
  <text x="116" y="62" text-anchor="middle" font-size="11" fill="currentColor" stroke="none">R1</text>
</g>
```

### Cache · 组相联缓存

```svg
<g fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round">
  <rect x="12" y="4" width="120" height="72"/>
  <path d="M0 50 H12 M132 50 H144"/>
  <path d="M12 24 H132 M18 50 H126 M66 24 V76 M88 24 V76" stroke-width="0.8"/>
  <text x="72" y="18" text-anchor="middle" font-size="12" fill="currentColor" stroke="none">Cache</text>
  <text x="39" y="41" text-anchor="middle" font-size="12" fill="currentColor" stroke="none">Way 0</text>
  <text x="39" y="67" text-anchor="middle" font-size="12" fill="currentColor" stroke="none">Way 1</text>
  <text x="77" y="41" text-anchor="middle" font-size="11" fill="currentColor" stroke="none">T</text>
  <text x="77" y="67" text-anchor="middle" font-size="11" fill="currentColor" stroke="none">T</text>
  <text x="110" y="41" text-anchor="middle" font-size="11" fill="currentColor" stroke="none">Data</text>
  <text x="110" y="67" text-anchor="middle" font-size="11" fill="currentColor" stroke="none">Data</text>
</g>
```

**Bank 按列分，Way 按行排。** 此处只展开一个组，横向每行是一条候选缓存行，`T` 表示标签。两种结构并存时，在每个 Bank 列内重复 Way 行。若展开命中选择，将各路标签比较结果送入选择逻辑，再由 MUX 输出命中行的数据。

### CAM · 内容寻址存储器

```svg
<g fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round">
  <rect x="12" y="4" width="120" height="72"/>
  <path d="M0 50 H24 M24 32 V68 M24 32 H42 M24 50 H42 M24 68 H42 M82 32 H95.5 M82 50 H95.5 M82 68 H95.5 M108.5 32 H144 M108.5 50 H144 M108.5 68 H144"/>
  <path d="M12 23 H132 M42 23 V76 M82 23 V76 M42 41 H82 M42 59 H82" stroke-width="0.8"/>
  <text x="72" y="18" text-anchor="middle" font-size="12" fill="currentColor" stroke="none">CAM</text>
  <circle cx="102" cy="32" r="6.5"/>
  <circle cx="102" cy="50" r="6.5"/>
  <circle cx="102" cy="68" r="6.5"/>
  <path d="M99 30 H105 M99 34 H105 M99 48 H105 M99 52 H105 M99 66 H105 M99 70 H105"/>
  <circle cx="24" cy="50" r="2" fill="currentColor"/>
</g>
```

### Tag Array · 标签阵列

```svg
<g fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round">
  <rect x="12" y="4" width="120" height="72"/>
  <path d="M0 50 H12 M132 37 H144 M132 63 H144"/>
  <path d="M12 24 H132 M18 50 H132 M64 24 V76" stroke-width="0.8"/>
  <text x="72" y="18" text-anchor="middle" font-size="12" fill="currentColor" stroke="none">Tag Array</text>
  <text x="38" y="41" text-anchor="middle" font-size="12" fill="currentColor" stroke="none">Way 0</text>
  <text x="38" y="67" text-anchor="middle" font-size="12" fill="currentColor" stroke="none">Way 1</text>
  <text x="98" y="41" text-anchor="middle" font-size="12" fill="currentColor" stroke="none">Tag</text>
  <text x="98" y="67" text-anchor="middle" font-size="12" fill="currentColor" stroke="none">Tag</text>
</g>
```

CAM 用同一检索键并行比较各行。标签阵列先按组索引读出各路标签，再按实际结构外接比较器，与请求标签比较。只有在模块内部完成比较时，才将端口标成命中信号。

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

### Dot Product · 双路点积

```svg
<g fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round">
  <circle cx="32" cy="24" r="15"/>
  <circle cx="32" cy="72" r="15"/>
  <circle cx="88" cy="48" r="15"/>
  <path d="M0 15 H20 M0 33 H20 M0 63 H20 M0 81 H20 M47 24 H60 L76 39 M47 72 H60 L76 57 M103 48 H120"/>
  <path d="M26 18 L38 30 M26 30 L38 18 M26 66 L38 78 M26 78 L38 66 M80 48 H96 M88 40 V56" stroke-width="1.8"/>
</g>
```

**120 × 96**。四个输入均在 `x=0`，沿 `y=15,33,63,81` 依次接 A₀、B₀、A₁、B₁。`(120,48)` 输出 A₀ × B₀ + A₁ × B₁。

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

**120 × 96**，锚点同点积。每一级将相邻两项合并。最大值归约可将各圆中的加号换成 `Max`。只有相邻级之间确有寄存器时才插入寄存器符号。

## 7. 非线性算子

均为 **96 × 48**，输入接 `(0,24)`，输出接 `(96,24)`。ReLU 和 exp 可逐元素计算。Softmax 在指定维度上归一化，输入与输出均表示一组数据。

### ReLU · 修正线性单元

```svg
<g fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round">
  <rect x="10" y="4" width="76" height="40"/>
  <path d="M0 24 H10 M86 24 H96"/>
  <path d="M17 32 H28 L42 16" stroke-width="2"/>
  <text x="63" y="28" text-anchor="middle" font-size="12" fill="currentColor" stroke="none">ReLU</text>
</g>
```

### exp · 指数函数

```svg
<g fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round">
  <rect x="10" y="4" width="76" height="40"/>
  <path d="M0 24 H10 M86 24 H96"/>
  <path d="M17 34 C34 34 38 28 42 12" stroke-width="2"/>
  <text x="63" y="28" text-anchor="middle" font-size="14" fill="currentColor" stroke="none">exp</text>
</g>
```

### Softmax · 归一化指数函数

```svg
<g fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round">
  <rect x="10" y="4" width="76" height="40"/>
  <path d="M0 24 H10 M86 24 H96"/>
  <text x="48" y="28" text-anchor="middle" font-size="13" fill="currentColor" stroke="none">Softmax</text>
</g>
```

## 8. 位操作、编解码与比较选择

均为 **96 × 48**。位段按标签拼接或截取。高低位顺序、符号位位置和位宽须与 RTL 一致。

### Concat · 位拼接

```svg
<g fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round">
  <rect x="12" y="4" width="72" height="40"/>
  <path d="M0 14 H12 M0 34 H12 M84 24 H96 M12 24 H38 M38 4 V44"/>
  <text x="25" y="18" text-anchor="middle" font-size="11" fill="currentColor" stroke="none">H</text>
  <text x="25" y="38" text-anchor="middle" font-size="11" fill="currentColor" stroke="none">L</text>
  <text x="61" y="28" text-anchor="middle" font-size="11" fill="currentColor" stroke="none">Concat</text>
</g>
```

高位段接 `(0,14)`，低位段接 `(0,34)`，拼接结果从 `(96,24)` 输出。

### Slice · 位段截取

```svg
<g fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round">
  <rect x="10" y="4" width="76" height="40"/>
  <path d="M0 24 H10 M86 24 H96"/>
  <path d="M20 13 H76 M31 9 V17 M65 9 V17"/>
  <text x="48" y="34" text-anchor="middle" font-size="13" fill="currentColor" stroke="none">[15:8]</text>
</g>
```

### Sign-Ext · 符号扩展

```svg
<g fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round">
  <rect x="10" y="4" width="76" height="40"/>
  <path d="M0 24 H10 M86 24 H96"/>
  <path d="M18 10 H78 V19 H18 Z M48 10 V19 M40 10 V19 M32 10 V19 M24 10 V19" stroke-width="0.8"/>
  <text x="48" y="36" text-anchor="middle" font-size="12" fill="currentColor" stroke="none">Sign-Ext</text>
</g>
```

两者均从 `(0,24)` 接入原始字，从 `(96,24)` 输出。Slice 标注保留的位段。Sign-Ext 左侧的小格表示复制到高位的符号位。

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

### Compare & Select · 比较选择

```svg
<g fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round">
  <path d="M0 12 H12 M0 36 H12 M84 24 H96"/>
  <rect x="12" y="4" width="72" height="40"/>
  <text x="48" y="29" text-anchor="middle" font-size="14" fill="currentColor" stroke="none">Max</text>
</g>
```

A、B 接 `(0,12)`、`(0,36)`，`(96,24)` 输出所选数据。取较小值时改标 `Min`。若输出只是判定结果，使用第 2 节的比较器。
