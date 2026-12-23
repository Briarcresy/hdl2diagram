---
name: rtl2diagram
description: 根据 Verilog 或 SystemVerilog RTL 绘制可编辑 SVG。设计模式用于编写和审查 RTL，逐实例核对模块类型、端口与信号接线。展示模式用于论文、报告和 PPT，提炼硬件架构与数据通路。Use for RTL schematics, module instance and port connectivity diagrams, or publication-quality hardware architecture figures.
---

# RTL 设计图与展示图

## 选择模式

优先采用用户指定的模式。只读对应指南，按任务需要查阅其中的专题。

| 用户的目标 | 使用的指南 | 图中保留什么 |
|---|---|---|
| 编写或审查 RTL，逐实例查线 | [设计模式](references/design_mode.md)（`design`） | 实例名、模块类型、端口与实际绑定 |
| 论文插图、答辩或汇报 | [展示模式](references/presentation_mode.md)（`presentation`） | 架构概念、资源归属、关键配置与数据流 |
| 两种都要 | 分别使用两份指南 | 按同一配置解析一次，分别组织、绘制和校验 |

- 用途不明时先问“需要逐实例核对接线的设计图，还是用于论文或汇报的展示图？”不要根据工程规模猜测。
- 明确指定设计模式，即使放进 PPT，也要保留实例与接线，可通过分页和字号适应投影。若还要求隐藏所有实例名，说明这会妨碍逐实例定位，询问哪项优先。

## 1. 核实 RTL 和配置

确认顶层、文件列表、参数覆盖、编译宏和实际生效的分支。两种模式都须忠于 RTL。源码或配置变化后重新解析，不能仅凭结构摘要值判断行为是否变化。

在用户工程目录执行以下命令。`SKILL_DIR` 指向本技能根目录的绝对路径。将 `TOP`、`files.f` 和输出名替换为实际值，也可用源码文件或目录代替 `-f files.f`。已有输出请另取文件名。

### 设计图：生成完整 IR

用支持 `--json-only` 的 Verilator 生成[完整中间表示（Hardware IR）](references/arch_ir_schema.md#full)。工作文件放在临时目录，无需用户准备 JSON。

```sh
RUN=$(mktemp -d)
python3 "$SKILL_DIR/scripts/parse_verilog.py" --top TOP -f files.f -o "$RUN/hardware.json"
```

### 展示图：按需提取摘要

小模块可直接精读 RTL。多文件工程可借助[结构摘要](references/arch_ir_schema.md#fields)定位关键源码。以下两条命令任选其一。

```sh
# 只画展示图，直接从 RTL 取摘要
python3 "$SKILL_DIR/scripts/parse_verilog.py" --brief --format md --top TOP -f files.f
# 两种都画，复用本次完整 IR
python3 "$SKILL_DIR/scripts/parse_verilog.py" --from-ir "$RUN/hardware.json" --brief --format md
```

遇到诊断按[解析指南](references/arch_ir_schema.md#troubleshooting)补全配置。外部工具默认限时 180 秒，复杂工程可调整环境变量 `RTL2DIAGRAM_TIMEOUT`（秒）。

## 2. 组织视图

- **设计图**按完整实例路径展开，保留父层端口和所有直接子实例。区分直连、常量、表达式、未接和未知绑定，不从摘要反推接线。按[单层互联图或图册流程](references/design_mode.md)生成图纸。
- **展示图**先读[六条硬性要求](references/presentation_mode.md#presentation-rules)。从源码追踪主路径，决定展开、合并和省略哪些细节。采用架构术语，默认英文，隐藏内部标识符。按[展示图流程](references/presentation_mode.md#architecture)自主构图。

先确定要表达的内容，再安排位置。信息不足时回查源码，布局拥挤时调整分区和走线，不可为美观改变连接。

<a id="svg-rules"></a>
## 3. 绘制与校验

两种模式的 SVG 都保留可编辑文字。根元素声明 `xmlns="http://www.w3.org/2000/svg"` 和 `viewBox`，宽高比与 `viewBox` 一致，首个可见图元为覆盖画布的纯白矩形。使用标准 SVG 图元，ID 全局唯一，多行文字用 `tspan`。禁用 DOCTYPE、滤镜、`foreignObject`、HTML、脚本及外部依赖。

- 设计图用 `design_check.py` 对照完整 IR 核对图纸，按原尺寸放大检查端口和网名。
- 展示图按[校样步骤](references/presentation_mode.md#review)推演正常操作与边界情况，运行 `svg_check.py`，按论文栏宽或投影尺寸检查渲染结果。

边界检查需要 Inkscape。整图导出需要 Inkscape 或 rsvg-convert，裁剪需要 Pillow 或 Inkscape。无法执行的检查须如实说明。

## 4. 交付

默认用 `TOP.design.svg` 与 `TOP.presentation.svg` 区分两种图。按用户要求交付 SVG 或 PNG。说明图纸范围、主要源码、配置、校验与目检结果，列出未确认项。临时 IR、校样切片等无需随图交付。
