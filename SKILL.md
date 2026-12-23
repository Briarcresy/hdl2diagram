---
name: rtl2diagram
description: 根据 Verilog 或 SystemVerilog RTL 绘制可编辑 SVG。设计模式用于编写和审查 RTL，逐实例核对模块类型、端口与信号接线。展示模式用于论文、报告和 PPT，提炼硬件架构与数据通路。Use for RTL schematics, module instance and port connectivity diagrams, or publication-quality hardware architecture figures.
---

# RTL 设计图与展示图

先确认用户需要哪种图，再从相同配置下的硬件事实构建相应视图。只读所选模式需要的参考资料。

## 选择模式

| 用户的要求 | 执行方式 |
|---|---|
| 设计模式、`design`、逐实例画接线图、对照端口查线 | [设计模式](references/design_mode.md) |
| 展示模式、`presentation`、论文插图、汇报用架构示意图 | [展示模式](references/presentation_mode.md) |
| 两种都要 | 解析一次，分别组织、绘制和校验两套图 |
| 只说“帮我画一下这个 RTL”，上下文也没有明确用途 | 先问“需要逐实例核对接线的设计图，还是用于论文或汇报的展示图？” |

明确指定的模式优先。例如“设计模式，放在 PPT 上”仍要保留实例与接线，可通过分页和字号适应投影。若用户同时要求设计模式和隐藏所有实例名，先说明无法逐实例定位，询问保留哪项要求。不要按工程规模猜模式。

## 1. 确定硬件事实

两种模式都须忠于 RTL。核对顶层、文件列表、参数、宏和生效分支。以下命令在用户工程目录执行，`SKILL_DIR` 为本技能所在目录的绝对路径。将 `TOP`、`files.f` 和输出名替换为实际值，也可以用源码文件或目录代替 `-f files.f`。已有文件另取名字。

设计模式或两种都要时，用支持 `--json-only` 的 Verilator 生成完整中间表示（Hardware IR）。工作文件存于临时目录，不要求用户准备 JSON。

```sh
RUN=$(mktemp -d)
python3 "$SKILL_DIR/scripts/parse_verilog.py" --top TOP -f files.f -o "$RUN/hardware.json"
```

只画展示图时，小模块可直接读源码，多文件工程可按需使用摘要定位源码。

```sh
python3 "$SKILL_DIR/scripts/parse_verilog.py" --brief --format md --top TOP -f files.f
# 已生成完整 IR 时改用下一条，不重复解析。
python3 "$SKILL_DIR/scripts/parse_verilog.py" --from-ir "$RUN/hardware.json" --brief --format md
```

遇到诊断按[解析指南](references/arch_ir_schema.md#troubleshooting)补全配置，回到 RTL 核实不确定项。外部工具默认限时 180 秒，复杂工程可调整环境变量 `RTL2DIAGRAM_TIMEOUT`（秒）。源码或配置变更后重新解析，结构摘要值不能证明行为未变。

## 2. 分别组织视图

- **设计图**按完整实例路径展开。保留父层端口、所有直接子实例、原始类型、参数、端口名、网络和局部逻辑。未接、常量、表达式和未知绑定分别处理。不可从摘要反推接线。
- **展示图**从源码追踪主路径，再决定展开、合并和省略哪些细节。以架构概念命名，保留资源共享、并行度、流水边界和反馈等影响读者判断的机制。绘图前先读[展示模式的六条硬性要求](references/presentation_mode.md#硬性要求)。

视图决定要表达的内容，构图决定呈现方式。若发现信息不足，先核实源码；若布局拥挤，调整分区和走线，不可为美观篡改连接。

## 3. 绘制与校验

按所选模式的指南完成绘制。设计图用 `design_check.py` 对照原始事实检查可见文字和端口落点；展示图用 `svg_check.py` 校样，并模拟正常路径与一个边界条件。两种模式都要看渲染结果，无法目检时说明原因。

<a id="svg-rules"></a>

两种模式的 SVG 都须保留可编辑文字，根元素含 `xmlns` 和 `viewBox`，首个可见图元为覆盖全画布的白色矩形。只使用标准 SVG 图元，禁用 DOCTYPE、滤镜、`foreignObject`、HTML、脚本和外部依赖。

按用户要求交付 SVG 或 PNG。默认用 `TOP.design.svg` 与 `TOP.presentation.svg` 区分两种图。按需导出 PNG，工程图建议按原尺寸放大检查，展示图按论文栏宽或投影尺寸检查。

```sh
python3 "$SKILL_DIR/scripts/export_png.py" --svg TOP.design.svg -o TOP.design.png --dpi 144
```

边界检查需要 Inkscape。整图导出需要 Inkscape 或 rsvg-convert，裁剪需要 Pillow 或 Inkscape。交付时说明图纸范围、主要源码、配置、校验与目检结果，并列出未确认项。只交付用户需要的文件。
