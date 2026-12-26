---
name: hdl2diagram
description: 从 Verilog、SystemVerilog、VHDL、Chisel、SpinalHDL、Amaranth、MyHDL 或 Bluespec 源码提炼硬件架构，绘制适合论文、报告和答辩的架构图、微架构图和数据通路图。默认交付中英文可编辑 SVG 和 PNG。Use for publication-quality hardware architecture, microarchitecture and datapath diagrams from HDL or RTL.
---

# 从 HDL 绘制硬件架构图

先明确读者应看懂的核心机制和最终阅读尺寸。用户只给出源码时，从顶层的主数据流入手。仅在顶层、配置或绘制范围有实质歧义时追问。

## 分工与阅读

技能根目录记为 `SKILL_DIR`，命令入口为 `python3 "$SKILL_DIR/scripts/cli.py"`，下文简称 `cli.py`。先运行 `cli.py common guide --role 角色名`，读完输出的必读章节。按需用 `--topic routing` 等查阅专题。

- 已被委派时，只完成本角色的任务，不再派工。解析者 `analysis` 直接核实指定快照。其他角色先读派工包中的 `task.json` 和 `in/request.json`，按 `read_first` 执行。
- 默认由协调者 `coordinator` 按[协作流程](references/collaboration.md)派工和验收。解析、架构抽象、绘图与导出、语义审查、视觉审查分别交给五名不同的子 Agent。采用宿主能提供的[最高隔离等级](references/collaboration.md#isolation)。仅能逻辑隔离时仍须派工，并发不足时串行执行。
- 仅在用户明确要求独立制作（`single-agent`）时，由当前 Agent 依次执行下列三个阶段。每阶段运行 `cli.py common guide --solo --role 角色名`，在上下文中整理架构并自检，无需派工包和书面报告。
- 无法委派时说明缺少的角色和未完成的工作，保留已有成果。协调者不接手制作，不把自检称为独立审查。

## 1. 核实硬件事实 · analysis

确认顶层、文件列表、参数、宏和生效分支。按[前端能力](references/analysis/hdl_frontends.md#backends)区分原始 HDL 和生成的 RTL。用源码理解意图，用同一配置的展开结果核对数量、位宽和连接。只有生成器源码时标明静态分析的局限，不自行执行生成器。

小模块可直接精读。大工程从[硬件摘要与局部查询](references/analysis/hardware_ir.md#query)定位源码，回查行为逻辑。源码或配置改变后重新解析。未经证实的细节不画，必要假设在图外说明。

## 2. 提炼架构 · architecture

[追踪一次操作](references/architecture/abstraction.md#trace)，从输入到结果，再反查来源。确认资源归属、共享条件、暂存位置、停顿和例外路径。按[阅读尺寸与复杂度](references/architecture/abstraction.md#scope)决定详略。小设计画清内部机制，大设计突出分区和主路径。

优先尝试[总览与局部放大](references/architecture/patterns.md#zoom-plan)，局部没有新增信息时用单幅图。两种语言共用一份[架构视图](references/architecture/architecture_ir.md)，保留重要单元、连接和源码依据，把位置和造型留给绘图者。

<a id="svg-rules"></a>
## 3. 绘制与校样 · illustration

- 动笔前逐张打开并查看[全部参考图](references/visualization/examples.md)至少一次，自主选择构图。运行 `cli.py visualization symbols --list`，有合适图元就[提取符号和锚点](references/visualization/symbols.md#usage)。按真实拓扑安排[端口与回路](references/visualization/routing.md#ports)。
- 只画硬件结构、关键规格和数据、控制通路。用功能名与标准术语，省去测试激励、波形、伪代码、说明段落和重复图注。除非用户要求，不显示实例名、内部线网名、宏和路径。
- SVG 根元素声明 `xmlns="http://www.w3.org/2000/svg"` 和 `viewBox`，宽高比一致。首个可见图元为铺满画布的纯白矩形。文字可编辑，多行用 `tspan`，ID 全局唯一。禁用 DOCTYPE、滤镜、`foreignObject`、HTML、脚本和外部依赖。
- 按[校样步骤](references/visualization/visual_style.md#review)推演正常操作和边界情况。逐版运行 `cli.py validation svg`，按目标尺寸查看全图并放大查线。内容变更同步两版，重新校验。缺工具时查[环境指南](references/environment.md)，列明未完成项。

<a id="delivery"></a>
## 交付

默认交付 `TOP.zh.svg`、`TOP.zh.png`、`TOP.en.svg`、`TOP.en.png`。用户指定语言或格式时按要求缩减。两版共用配置、架构、布局、图元、连接和配色。中文用自然的硬件术语，英文版全英文，保留标准缩写与规格，按字长分别排版。

从各自的终版 SVG [导出 PNG](references/environment.md#delivery)，检查缺字、裁切和重叠。协调者核对[审查结果](references/collaboration.md#finish)。逐项链接成图，简述范围、依据、校验结果和限制。无需交付临时 IR、派工包和校样切片。
