# 硬件符号库

<a id="usage"></a>
## 提取符号与连接锚点

- **必须**：动笔前先运行 `cli.py visualization symbols --list`。凡符号库已有匹配硬件语义和端口的图元，**必须直接提取并保留 `data-source="library"` 属性**，不得自行手绘同类图形替代。
- **允许调整**：可按布局缩放尺寸、调整配色与端口方向。
- **例外**：仅当符号库未收录或结构不适用时才组合或自绘，按实际功能决定形状，避免用相似图形暗示错误语义；自绘 MUX / DEMUX 必须遵守[选择器标注规则](#selector-check)。

```sh
python3 "$SKILL_DIR/scripts/cli.py" visualization symbols --list
python3 "$SKILL_DIR/scripts/cli.py" visualization symbols mux --inputs 3 --id result_select --info
python3 "$SKILL_DIR/scripts/cli.py" visualization symbols "sync fifo" --x 120 --y 80 --scale 1.2 --id fifo_a --info
```

用 Python 生成 SVG 时，将 `SKILL_DIR/scripts` 加入 `PYTHONPATH`，直接调用同一接口（每个实例分配唯一 `ident`）：

```python
from hdl2diagram.visualization.symbols import symbol

mux = symbol("mux", x=120, y=80, scale=1.2, ident="select", inputs=3)
fragment = mux.svg
x, y = mux.anchors["outputs"][0]
```

`width`、`height` 已计入缩放；`anchors` 中的 `inputs`、`outputs`、`control` 已是平移和缩放后的画布坐标，**不要**重复变换。脚本仅识别库名是否有效，图形、端口与信号语义仍须人工核实。

- **坐标系**：`--info` 输出局部 `width × height`，原点在左上角（向右、向下为正）；锚点位于短引线外端，箭头尖端落在锚点上；默认左进右出（例外见各符号说明）。
- **手动放置**：在 `<g>` 加 `transform="translate(120 80) scale(1.5)"`，局部点 `(x, y)` 映射至 `(120+1.5x, 80+1.5y)`；等比缩放并为描边留边距。
- **线宽与填色**：轮廓默认宽 `1.2`，分格线约 `2/3`，缩放后按主图线宽对齐；外层 `color` 统一控制线条与文字色；加底色时只给封闭轮廓设 `fill`，开放路径保持 `fill="none"`。

## 1. 基础逻辑门

[查看分类图元](../../assets/symbols/logic.svg)

`BUF`、`NOT` 为单输入，其余为双输入；输出端小圆表示取反；`XOR` / `XNOR` 在 `OR` / `NOR` 输入侧多一条弧线。

## 2. 算术、移位与比较

[查看分类图元](../../assets/symbols/arithmetic.svg)

双操作数上 A 下 B（减法 `A − B`、除法 `A ÷ B`）。`MAC` 底部接 C，仅在 RTL 确有累加反馈时才画回路。

### ALU · 算术逻辑单元

专用加法器可将 `ALU` 换成 `+`；突出运算选择时在底部加控制引线。

### Left Shift / Right Shift · 移位器

左接数据、底接移位量，双尖角指示移位方向。运行时变量移位用移位器；固定移位若只涉及连线优先用 [wire label](routing.md#bit-operations)。需区分逻辑/算术右移时在图元外注明高位填充方式。

<a id="comparator"></a>
### Comparator · 比较器

上输入 A、下输入 B；先核对 RTL 操作数顺序、有/无符号属性及实际输出再选型：

- **固定条件、单路输出**：圆内写关系符，`--compare` 支持 `eq/ne/lt/le/gt/ge`（`= ≠ < ≤ > ≥`），如 `cmp --compare lt` 表示 `A < B`；有/无符号影响理解时在旁注明。
- **同时输出多种结果**：矩形分列各条件，`--compare multi` 从上到下输出 `A > B`、`A = B`、`A < B`；只保留 RTL 实际输出并重对齐。
- **运行时选择条件**：圆形 `CMP` 加 `--compare selectable`，底部接选择信号，右侧只输出选中结果；只知比较功能时用无选择端的通用图元，不臆断具体条件。

## 3. 选择、分发与互联

[查看分类图元](../../assets/symbols/routing.svg)

<a id="selector-check"></a>

MUX 与 DEMUX 梯形互为镜像：长边接多路，短边接单路，选择端接下斜边中点；**梯形内部必须留白**，不放文字或箭头。分发到选中一路用 DEMUX，同时送达全部目的端用带分支点的广播线。

**选择器标注与自动校验**：
- 脚本自动在梯形轮廓写入 `data-symbol="mux" data-inputs="3"` 或 `data-symbol="demux" data-outputs="2"`（数字按实际路数）；自绘时把属性放在轮廓或仅含单个选择器的 `<g>` 上。
- 多路端每条引线均须在长边起止；比例、端口名与功能说明放轮廓外。
- `cli.py validation svg --bbox-check --strict` 按画布坐标校验左右边竖直、上下对称的梯形（`polygon` 或 `Z` 闭合线性 `path`，引线用直线/折线/线性 `path`），检查文字 bounding box、显式箭头锚点、独立三角形中心及长边不同端点数；未标注的疑似选择器会触发 warning，其他用途的相似梯形用真实 `data-symbol` 区分。
- 支持 `translate`、`scale` 与无 rotation/skew 的 transform matrix；旋转、曲线、`<use>` 与 CSS 定义的箭头须目检。自动校验不验证选择极性或 RTL 绑定。

### MUX · 多路选择器

多路输入接左侧；用 `cli.py visualization symbols mux --inputs N --info` 获取精确锚点。按真实选择极性连接，不在梯形内标输入编号；端口过密时加高梯形。

### DEMUX · 分路器

多路输出接右侧；用 `cli.py visualization symbols demux --outputs N --info` 获取精确锚点。

### Arbiter · 仲裁器

左接 request，右出 grant 向量或获选编号（锚点 `(64, 32)`）。仲裁器仅产出选择信号时，将该端接 MUX 选择端，数据另接 MUX 各输入。

### Crossbar · 交叉开关

4 个圆点表示路由端点，直线/斜线分别代表直通与交叉路径，中央交点不相连；扩展时按实际输入/输出路数排布两侧。

## 4. 时序与缓冲

[查看分类图元](../../assets/symbols/sequential.svg)

仅在强调时序边界时画时钟小三角；常规总线图省略全局时钟网，CDC 处就地标明时钟域。

### Register / D-FF

左侧上接 `D`、下接上升沿时钟，右出 `Q`。多路数据在同一流水边界一起寄存时改用 `Pipeline Register`。

### Latch

左下方接使能 `EN`（图示为高电平透明），不画时钟三角。

### Pipeline Register

各路输入与输出水平对齐，底部接上升沿时钟；按实际通路数增减引线，跨越该级但未寄存的 bypass 绕开竖条。

### Shift Register

槽内尖角指明移位方向；需要抽头时从对应槽底边中点引出。

### Counter

左接计数使能，右出计数值。

### Sync FIFO / Async FIFO

两者共用轮廓，以文字 `Sync FIFO` / `Async FIFO` 区分；左写右读。强调 CDC 时在读写两侧外标明各自时钟域。

## 5. 存储器与缓存

[查看分类图元](../../assets/symbols/memory.svg)

默认按端口合并地址、数据与控制信号；需分画读写通路时按 RTL 增减引线。

`SRAM`、`DRAM` 左接请求，`ROM` 接只读地址，右出数据；`Cache` 左接查询，右返响应；`RegFile` 左接写端口，顶接读地址，右出读数据。

`SRAM`、`DRAM`、`ROM` 共用阵列轮廓，中央图标仅用于区分存储类型（双反相器锁存 / 电容刷新 / 只读），不代表额外 RTL 实例或端口；横线数不代表容量。

### DRAM

按实际集成位置放置：仅确认属于片外存储时画在芯片边界之外，片数与通道数按实际配置标注。

### RegFile

小方框居中竖排，格数与尺寸仅作示意，不代表实际深度或位宽；图内不标端口编号，按 RTL 增减读写口，需要时在框外标地址、数据、写使能与位宽。

### Cache

每行左 Tag 右 Data，行数仅作示意，不代表相联度；展示 miss、refill 或 writeback 时按 RTL 另画对应路径。

展开组相联缓存时，同一 Set 的各 Way 按行排布，多 Bank 按列排布；需展开命中选择时结合 valid 与 Tag 比较画出真实数据选择逻辑。

## 6. 处理单元与归约

[查看分类图元](../../assets/symbols/processing.svg)

单次乘加用第 2 节 `MAC`；需解释 partial sum 存放位置时展开 1 个 `PE`；需解释相邻 PE 数据复用时画阵列。逐周期累加的点积须保留反馈回路，避免误画成并行加法树。

### PE · Processing Element

示例将 partial sum 存在本地寄存器：A 向右转发，B 向下转发，右下接累加输出；按真实数据流增删转发口或反馈线。

### PE Array · Systolic Array 局部

以 `2 × 2` 邻域展示逐级转发（A 沿行向右、B 沿列向下），结果读出另接；若数据经共享总线广播，改用分支线。

### Adder Tree · 四输入归约树

每级将相邻两项合并；最大值归约可将 `+` 换为 `Max`；仅在相邻级间确有寄存器时才插入寄存器符号。

## 7. 非线性算子

[查看分类图元](../../assets/symbols/nonlinear.svg)

`ReLU` 用折线表示负值置零、正值直通；其他激活函数按实际函数特征绘制。

## 8. 编解码与查表

[查看分类图元](../../assets/symbols/coding.svg)

Encoder / Decoder 端口数随编码位宽调整；拼接、截取与扩展见[位操作线注](routing.md#bit-operations)。

### Encoder / Decoder

图示为 one-hot 与二进制码转换；涉及多请求争用时按实际功能标优先编码或仲裁。

### LUT · 查找表

左接输入、右出查找结果；左列示意索引、右列示意结果，行数不代表容量。按 RTL 调输入数，地址总线可合到中间输入端。
