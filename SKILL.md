---
name: hdl2diagram
description: 根据 Verilog、SystemVerilog、VHDL、Chisel、SpinalHDL、Amaranth、MyHDL 或 Bluespec 源码绘制中英文架构图，每种语言交付可编辑 SVG 和 PNG。设计模式基于实际展开的 Verilog/SV，逐实例核对模块类型、端口与信号接线。展示模式用于论文、报告和 PPT，提炼硬件架构与数据通路。支持单 Agent 绘图和多 Agent 分工、独立审图。Use for RTL schematics, module instance and port connectivity diagrams, or publication-quality hardware architecture figures.
---

# HDL 设计图与展示图

## 选择模式

**被指定为解析子 Agent 时**，直接按[解析流程](references/collaboration.md#start)核实源码与配置，交回结果。不等待派工包，不再委派。

**已收到角色派工单时**，直接按[角色职责](references/collaboration.md#roles)处理 `task.json` 指定的任务。只交回本角色的产物，不另行派工。

用户指定的模式优先。只读对应指南，按任务需要查阅其中的专题。

| 用户的目标 | 使用的指南 | 图中保留什么 |
|---|---|---|
| 编写或审查 RTL，逐实例查线 | [设计模式](references/design_mode.md)（`design`） | 实例名、模块类型、端口与实际绑定 |
| 论文插图、答辩或汇报 | [展示模式](references/presentation_mode.md)（`presentation`） | 架构概念、资源归属、关键配置与数据流 |
| 两种都要 | 分别使用两份指南 | 按同一配置解析一次，分别组织、绘制和校验 |

- 用途不明时先问“需要逐实例核对接线的设计图，还是用于论文或汇报的展示图？”不要根据工程规模猜测。
- 明确指定设计模式，即使放进 PPT，也要保留实例与接线，可通过分页和字号适应投影。若还要求隐藏所有实例名，说明这会妨碍逐实例定位，询问哪项优先。

## 选择协作方式

出图模式决定画什么，协作方式决定由谁完成。两者独立，优先遵守用户的选择和宿主的权限限制。

- `multi-agent`（多 Agent）主 Agent 只负责协调和验收。按[协作流程](references/collaboration.md)派工，从第 1 步起将 HDL 解析、视图组织、绘图、导出和审查交给子 Agent。解析、视图组织和绘图必须分别交给三个不同的子 Agent，另由两名不同的子 Agent 独立审查语义和视觉。两种图复用同一次解析，串行或返工也不得跨阶段兼任。
- `single-agent`（单 Agent）由当前 Agent 按下文完成全流程和自检，无需派工包或书面审查报告。
- `auto`（默认）只要宿主允许且能实际委派，就执行上述多 Agent 流程，单张小图也一样。按[隔离等级](references/collaboration.md#isolation)选用宿主可用的最高等级，依次为 `strict`、`worktree`、`logical`。仅支持逻辑隔离也须派工。并发受限时串行委派。

仅在用户明确指定 `single-agent` 时由当前 Agent 独立制作。若宿主无法委派，说明受限环节和缺少的角色，保留已有成果，不自行接手解析、制作或审查。不得把自检称为独立审查。

技能根目录记为 `SKILL_DIR`。协调者和解析者先运行 `python3 "$SKILL_DIR/scripts/cli.py" common guide --role coordinator` 或 `--role analysis`。后续角色先读派工包的 `read_first`，遇到具体问题再按 `read_on_demand` 查阅。使用 `--topic routing` 等可单独取出专题。

## 1. 核实 HDL 源码和配置

先区分原始 HDL 和生成的 RTL。展示图从源码理解设计意图，再用同一配置的生成结果核对数量、位宽与连接。设计图以展开后的 Verilog/SV 为准。只有生成器、VHDL 或 BSV 时，可画展示图；若用户要设计图，请索取对应的生成结果。不要自行执行生成器。见[多 HDL 分析](references/analysis/hdl_frontends.md#backends)和[运行环境](references/environment.md)。

确认顶层、文件列表、参数覆盖、编译宏和实际生效的分支。两种模式都须忠于 RTL。源码或配置变化后重新解析，不能仅凭结构摘要值判断行为是否变化。

单 Agent 见[解析命令](references/analysis/hdl_frontends.md#single)。设计图使用[完整 IR](references/analysis/hardware_ir.md#full)，展示图可从源码直接核实或借助[结构摘要](references/analysis/hardware_ir.md#fields)定位。大工程用 [cli.py analysis query](references/analysis/hardware_ir.md#query) 按作用域取证。

## 2. 组织视图

- **设计图**按完整实例路径展开，保留父层端口和所有直接子实例。区分直连、常量、表达式、未接和未知绑定，不从摘要反推接线。按[单层互联图或图册流程](references/design_mode.md)生成图纸。
- **展示图**每次动笔前，绘图者必须逐张打开并查看[全部参考图](references/visualization/examples.md)至少一次，是否借鉴由绘图者自行决定。先读[展示图硬性要求](references/presentation_mode.md#presentation-rules)。按所绘范围的复杂度、主题和最终阅读尺寸[选择展示层级](references/organization/abstraction.md#scope)。小设计画清内部机制，大设计突出分区、共享关系和主路径。优先尝试[分层放大](references/organization/patterns.md#zoom-plan)，局部没有新增信息时采用单幅图。采用中英文对应的架构术语，隐藏内部标识符。按[展示图流程](references/presentation_mode.md#architecture)自主构图。

先确定要表达的内容，再安排位置。信息不足时回查源码，布局拥挤时调整分区和走线，不可为美观改变连接。

<a id="svg-rules"></a>
## 3. 绘制与校验

两种模式的 SVG 都保留可编辑文字。根元素声明 `xmlns="http://www.w3.org/2000/svg"` 和 `viewBox`，宽高比与 `viewBox` 一致，首个可见图元为覆盖画布的纯白矩形。使用标准 SVG 图元，ID 全局唯一，多行文字用 `tspan`。禁用 DOCTYPE、滤镜、`foreignObject`、HTML、脚本及外部依赖。

- 设计图用 `cli.py validation design` 对照完整 IR 核对图纸，按原尺寸放大检查端口和网名。
- 展示图按[校样步骤](references/presentation_mode.md#review)推演正常操作与边界情况，运行 `cli.py validation svg`，按论文栏宽或投影尺寸检查渲染结果。

缺少工具时，按[环境指南](references/environment.md)检查依赖，注明未完成的校验。

<a id="delivery"></a>
## 4. 交付

每张图默认交付四个文件，中文、英文各一份可编辑 SVG 和一份 PNG。按 `TOP.MODE.zh.svg`、`TOP.MODE.zh.png`、`TOP.MODE.en.svg`、`TOP.MODE.en.png` 命名，MODE 取 `design` 或 `presentation`。两种模式都要时各四份，图册按页执行。用户明确限定语言或格式时按其要求缩减。

两版共用 RTL 配置、架构、连线和配色。分别翻译标题、功能说明、图例与线注，保留标准缩写、数值、位宽和设计图中的原始 RTL 标识符。按字长微调排版，分别校验 SVG，从对应终版导出 PNG，检查中文缺字、裁切和重叠。不得用改名副本充当翻译。逐项链接四份成图，缺项说明原因。

单页双语图可用 [cli.py collaboration deliver](references/environment.md#delivery) 统一检查并导出。说明图纸范围、主要源码、配置、校验与目检结果，列出未确认项。多 Agent 交付前核对[每个分支的审查结论](references/collaboration.md#finish)，如实列明未完成的核验。临时 IR、派工包和校样切片等无需随图交付。
