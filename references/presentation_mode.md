# 展示模式

适合论文、报告、答辩和 PPT。以硬件架构师和科学插画师的视角组织信息，让读者沿着主路径理解架构。

<a id="presentation-rules"></a>
## 硬性要求

- **绘图前看完全部参考图**。每次绘制展示图前，绘图者须按[参考图清单](visualization/examples.md)逐张查看至少一次。构图、配色和画法均可自行选择。
- **忠于 RTL**：功能、层级、配置、资源归属、互联与信号流向均须有源码依据。无法确认的细节应省略，必要的假设在图外说明。
- **只画架构**：图中只呈现硬件结构、层级归属、关键配置及数据与控制通路。模块默认只标功能名。仅当省略某个条件或规格会影响读者理解图中机制时，才在相应位置标出，不附测试激励、示例波形、行为表、伪代码或说明段落，也不在图内重复图注。
- **零代码噪音**：用硬件架构术语命名，保留必要的标准协议名称和关键规格。除用户明确要求保留的标识外，图内不出现 RTL 实例名、内部线网名、编译宏、工具生成的标识符或文件路径。
- **分语言出图**：中文版用自然的中文硬件术语，英文版全英文。遵循[双语交付约定](../SKILL.md#delivery)。
- **遵守图元规范**：布局和抽象层次可自行决定。使用库中已有的符号时，先查对应小节，自绘版本也须遵守形状、端口和留白要求。遵守[选择器标注规则](visualization/symbols.md#selector-check)。
- **控制展示深度**：优先尝试[分层放大](organization/patterns.md#zoom-plan)，局部没有新增信息时采用单幅图。遵守[展开和停止条件](organization/abstraction.md#scope)，既要揭示核心机制，也要让读者在目标尺寸下看清主路径。不按 SVG 体积、代码行数或图元数量设限。
- **跨渲染器兼容**：遵守[通用 SVG 规范](../SKILL.md#svg-rules)。

<a id="architecture"></a>
## 1. 从源码提炼架构

先用一句话明确读者看完图应能解释的机制。根据读者需要[确定展开深度](organization/abstraction.md#scope)，确认参数和生效分支，再[追踪一次操作](organization/abstraction.md#trace)。遇到 SpinalHDL 或 Chisel，先[核实生成配置与外部实现](organization/abstraction.md#generators)。解析有疑问时按[配置排查表](analysis/hardware_ir.md#troubleshooting)回查。

单 Agent 在上下文中整理架构视图（Architecture IR）。[多 Agent 协作](collaboration.md#roles)时，架构师将[带源码依据的架构视图](organization/architecture_ir.md)交给绘图者，供绘制和语义审查使用。两种方式均无需向用户交付规划文件。

构图前先回答三个问题。

- **画哪些单元？** 从实例或局部逻辑中找到计算、存储和控制单元。核对数量、共享范围、流水边界和独立停顿条件。
- **怎样连接？** 从输入端追到实际使用结果的单元，再从输出反查来源。标明谁能获得授权、数据在哪里等待、结果如何返回。
- **能省略什么？** 按[取舍依据](organization/abstraction.md#choices)合并等价项，保留特殊端口和例外路径。若删去某项会让读者误判资源数量、可达性或并行度，就保留它。

<a id="composition"></a>
## 2. 确定构图

1. **突出主路径。** 把最多空间留给核心机制，先放输入、关键决策点和输出。按[真实拓扑](organization/patterns.md#layout)选择布局。
2. **分配详略。** 先画完整主路径，外围只交代接口与归属。把局部空间留给解释主题所必需的机制，如前递接入哪个选择器，或多个请求怎样共享端口。先试排总览和局部面板，检查能否从总览定位到放大的单元。难以安排多条路径或多个层次时，可回看相关[参考图](visualization/examples.md)比较布局。
3. **预留回路。** 先按[接口语义](visualization/routing.md#protocols)决定哪些信号可以合并成通道，再[安排端口](visualization/routing.md#ports)，给响应、旁路、反压和线注留出空间。仅改变位连接的拼接、截取、扩展和固定移位，优先[在线上标注](visualization/routing.md#bit-operations)。

<a id="drawing"></a>
## 3. 绘制 SVG

遵循用户指定的版式与风格。未指定时按[视觉指南](visualization/visual_style.md)安排配色、字号和留白。用[简洁的架构术语](organization/abstraction.md#cases)标明功能，用图形表达结构。关键连线可在绘制时[标注端点和所属模块](visualization/visual_style.md#geometry)，便于校样。

绘制前用 `cli.py visualization symbols --list` 核对所需图元，只读[硬件符号库](visualization/symbols.md)中相关类别的使用说明。优先用 `cli.py visualization symbols` 提取图元和锚点，保留语义属性。可以按实际端口和布局调整尺寸，也可组合或自绘。自绘选择器须按[选择器标注规则](visualization/symbols.md#selector-check)标明类型和路数。

比较器按[实际输出与选择端](visualization/symbols.md#comparator)选用。

例如，若 RTL 确认 SRAM 分为多个 Bank，且分组影响并行访问或仲裁，可并排画出各 Bank，标清实际访问路径和共享端口。Bank 较多时可用代表单元和重复次数表示。若只需交代存储规模，可合并为一个 SRAM 框并标注 Bank 数。不要仅凭读写端口数量推断 Bank 数。

以下命令在用户工程目录执行，`SKILL_DIR` 指向技能根目录。

```sh
python3 "$SKILL_DIR/scripts/cli.py" visualization symbols --list
python3 "$SKILL_DIR/scripts/cli.py" visualization symbols mux --inputs 3 --id result_select --info
python3 "$SKILL_DIR/scripts/cli.py" visualization symbols "sync fifo" --x 120 --y 80 --scale 1.2 --id fifo_a --color "#2f5d8a" --info
```

<a id="review"></a>
## 4. 核对与校样

多 Agent 由语义审查者核实失真与遗漏，视觉审查者独立判断构图和可读性。两人审查同一版成图，各自给出依据。

**先查失真。** 先只看图，推演一次正常操作和一次能改变结果或路径的边界情况，再对照 RTL 核实每一步。互联可查竞争或反压，算术单元可查进位或饱和条件。检查位宽、容量、倍数和方向，特别核对例外路径。若图中两路可以同时前进，源码却要求仲裁，应补回选择关系。

**核对图元。** 沿多路端逐一核实来源或去向，检查选择端位置、输入极性和梯形留白。重点看自行绘制、变换或复用的符号。端点数一致也可能接错信号。

**复核详略。** 按[目标尺寸](visualization/visual_style.md#density)分别校样中英文版。若只能复述模块名称，补出决定行为的结构；若主路径被细节淹没，先压缩外围。改变架构内容时同步更新两版，再次推演和校样。多 Agent 按[审查分工](collaboration.md#review)退回对应阶段。

**再查冗余。** 逐一遮住副标和线注，若仍能看懂图中要解释的机制，就删去该标注。删掉无关探针、重复标题、空壳层级和代码标识符。若必须依靠图底长句才能解释一条线，先调整走线、端点或分支标签。

无 Inkscape 时可用 [双语交付命令](environment.md#delivery) 导出并逐项目检，须说明精确边界检查未完成。以下严格命令用于工具齐全的环境。

**最后检查成图。** 从同一架构视图绘制两版 SVG。只对英文版启用 `--english-only`。用户明确要求 RTL 标注时去掉 `--warn-instance-names`。

```sh
RUN=${RUN:-$(mktemp -d)}
for lang in zh en; do
  base="TOP.presentation.$lang"
  flag=""
  if [ "$lang" = en ]; then flag=--english-only; fi
  python3 "$SKILL_DIR/scripts/cli.py" validation svg --svg "$base.svg" $flag --warn-instance-names --bbox-check --strict || exit 1
  python3 "$SKILL_DIR/scripts/cli.py" visualization export --svg "$base.svg" -o "$base.png" --dpi 200 --quadrants "$RUN/crops-$lang" || exit 1
done
```

按[目检清单](visualization/visual_style.md#proofing)先看目标尺寸下的全图，再看高清局部。修正后重新检查。脚本通过只能说明已检查的项目符合要求，不能证明硬件语义正确。
