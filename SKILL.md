---
name: hdl2diagram
description: 从 Verilog、SystemVerilog、VHDL、Chisel、SpinalHDL、Amaranth、MyHDL 或 Bluespec 源码提炼硬件架构，绘制适合论文、报告和答辩的架构图、微架构图与 datapath 图。默认交付中英文可编辑 SVG 与 PNG。Use for publication-quality hardware architecture, microarchitecture, and datapath diagrams from HDL/RTL.
---

# 从 HDL 绘制硬件架构图

先明确读者应看懂的核心机制与最终阅读尺寸。用户只给出源码时，从顶层主 dataflow 入手；仅在顶层模块、配置或绘制范围存在实质歧义时追问。

## 分工与指南加载

技能根目录记为 `SKILL_DIR`，命令入口为 `python3 "$SKILL_DIR/scripts/cli.py"`（下文简称 `cli.py`）。进入每个阶段前，**必须**先运行 `cli.py common guide --role <role>` 并读完必读章节；需要细节时再用 `--topic <topic>` 按需查阅。

- **默认模式（Multi-Agent）**：由 `coordinator` 按[协作流程](references/collaboration.md)派发和验收。`analysis`、`architecture`、`illustration`、`semantic`、`visual` 必须由 **5 名独立 subagent** 承担，使用宿主可用的[最高隔离等级](references/collaboration.md#isolation)；并发受限时串行执行。
- **已被委派时**：只完成当前 `role` 的任务，禁止再次委派。`analysis` 直接核实指定快照；其余角色先读 `task.json` 与 `in/request.json`，严格按 `read_first` 执行。
- **单 Agent 模式**：仅在用户明确要求（`single-agent`）时启用。依次执行下方三阶段，每阶段运行 `cli.py common guide --solo --role <role>`，在上下文中整理架构并自检，无需生成 task packet 和书面报告。
- **受限时**：无法委派须明确报告缺少的角色与未完成项，保留已有产物；`coordinator` 禁止接手制作，也禁止把自检冒充为独立审查。

## 1. 核实硬件事实 · `analysis`

- 确认顶层模块、文件列表、参数、宏和生效的 `generate` 分支。按[前端能力](references/analysis/hdl_frontends.md#backends)区分原始 HDL 与生成的 RTL：用源码理解设计意图，用同一配置的 elaborated 结果核对实例数、位宽和连接。
- 仅提供生成器源码（Chisel / SpinalHDL 等）时，标明静态分析边界，**禁止**自行执行生成器。
- 小模块可直接精读；大工程先通过 [Hardware IR 摘要与局部查询](references/analysis/hardware_ir.md#query) 定位源码，再回查行为逻辑。源码或配置变更后必须重新解析。未经证实的细节不画，必要假设写在图外。

## 2. 提炼架构 · `architecture`

- [沿一次操作追踪](references/architecture/abstraction.md#trace)数据从输入到结果的完整路径，再反查来源；核实资源归属、共享条件、暂存位置、stall 与例外路径。
- 按[阅读尺寸与复杂度](references/architecture/abstraction.md#scope)决定展开深度：小设计画清内部机制，大设计突出分区与主路径。
- **默认**采用[总览 + zoom-in 局部放大](references/architecture/patterns.md#zoom-plan)；仅当局部放大不增加新信息、或设计只有单一有效层级时改用单幅图。
- 中英文共用同一份 [Architecture IR](references/architecture/architecture_ir.md)，记录关键单元、连接与源码依据；布局和视觉造型留给 `illustration`。

<a id="svg-rules"></a>
## 3. 绘制与验证 · `illustration`

- **动笔前必须完成**：逐张打开并查看[全部参考图](references/visualization/examples.md)至少一次；运行 `cli.py visualization symbols --list`，凡符号库已有语义匹配的硬件图元，**必须**[提取符号与锚点](references/visualization/symbols.md#usage)复用，仅在无匹配图元时自绘。
- **内容边界**：只画硬件结构、关键规格以及 data/control 通路。使用功能名与标准硬件术语，省略 testbench 激励、波形、伪代码、说明段落和重复图注；除非用户明确要求，禁止出现 RTL 实例名、内部 wire 名、宏名和文件路径。按真实拓扑安排[端口与反馈路径](references/visualization/routing.md#ports)。
- **SVG 硬性规范**：根元素声明 `xmlns="http://www.w3.org/2000/svg"` 且 `width/height` 与 `viewBox` 同比例；首个可见元素必须是铺满画布的纯白 `<rect>`；文字保持可编辑，多行用 `<tspan>`，`id` 全局唯一；**禁止** `DOCTYPE`、`<filter>`、`<foreignObject>`、HTML、脚本及外部依赖。
- **验证与目检**：按[复核步骤](references/visualization/visual_style.md#review)推演正常路径与 corner case；逐版运行 `cli.py validation svg`，在目标阅读尺寸下看全图并放大查线。内容改动必须同步更新两版并重新校验。缺工具时查[环境指南](references/environment.md)并如实列明未完成项。

<a id="delivery"></a>
## 交付

- 默认交付 `TOP.zh.svg`、`TOP.zh.png`、`TOP.en.svg`、`TOP.en.png`；用户指定语言或格式时按需缩减。
- 两版共用配置、Architecture IR、布局、符号、连线与配色：中文版用自然的硬件术语（保留标准英文缩写与规格），英文版全英文；两版按字长分别微调排版。
- 从终版 SVG 分别[导出 PNG](references/environment.md#delivery)，检查缺字、裁切与重叠。`coordinator` 核对[审查报告](references/collaboration.md#finish)后，逐项链接成图，简述范围、源码依据、校验结果与局限；不交付临时 IR、task packet 和裁剪图。
