---
name: hdl2diagram
description: 阅读 HDL/RTL 源码，提炼硬件架构与核心机制，绘制适合论文、报告和答辩的出版级 SVG 架构图、微架构图与 datapath 图。适用于处理器核、SoC、AI 加速器、算术数据通路与外设控制器等设计。支持 Verilog、SystemVerilog、VHDL、Chisel、SpinalHDL、Amaranth、MyHDL 和 Bluespec。
---

# 出版级硬件架构图

以硬件架构师与科学插画师的视角，将源码提炼为架构插图。让读者在最终阅读尺寸下，一眼看清设计要解决的问题，并沿主路径读懂核心机制。

## 绘图原则

- **忠于源码**。核实生效配置、层级、资源归属与互联。省略未经证实的细节，必要假设在图外说明。不得自行执行 HDL 生成器。
- **以拓扑取代清单**。按数据来源、共享关系与结果去向组织模块。并列的执行单元若有不同的结果去向，就在图上分出相应支路。
- **以图形呈现机制**。用阵列体现并行，用仲裁与选择体现资源竞争，用回路体现反馈。文字以功能短名和关键规格为主，不附示例波形、行为表或说明段落。
- **使用架构术语**。默认不在图中显示 RTL 实例名、内部信号名、编译宏或文件路径。

## 工作流

默认由 `coordinator` 按[协作指南](references/collaboration.md)调度四名独立 subagent，负责验收与交付，采用宿主支持的最高隔离等级。已受委派时仅执行当前 task packet，不再委派。无法委派时保留已有成果，说明缺少的角色与未完成项，`coordinator` 不得代做。

各角色先执行 `python3 "$SKILL_DIR/scripts/cli.py" guide --role <role>` 阅读本职要求，按需用 `--topic <topic>` 查阅专题。`SKILL_DIR` 为本 Skill 根目录。仅当用户明确要求 `single-agent` 时，依次读取 `guide --solo --role architecture` 和 `guide --solo --role illustration`，自行分析、绘图与复核，无需 task packet、书面 IR 或独立报告。

### 1. 理解与抽象 · architecture

用户仅提供源码时，从顶层主数据流入手。只有歧义会实质影响成图时才追问。沿一次典型操作追踪到结果返回，找出数据在哪里等待、哪些资源由多路请求共享、什么条件会改变路径。按需借助 [HDL 解析工具](references/hdl/frontends.md)定位源码，依据[抽象原则](references/architecture/abstraction.md#scope)确定展开深度，将核心机制、关键通路与源码依据写入 [Architecture IR](references/architecture/ir.md)。

### 2. 构思与绘制 · illustration

#### 策划构图

根据架构分析结果，明确读者看图十秒内应能回答的问题，把主要版面留给核心机制。绘图前逐张打开并查看[全部参考图](references/illustration/examples.md)，根据[实际拓扑](references/architecture/patterns.md#layout)试排输入、关键决策点与输出。

根据表达重点选择或组合构图方式。可沿主路径连续展开、按共享关系分区，或为多次回访的路径编号。需要同时展示系统位置与内部机制时，可用[局部放大](references/architecture/patterns.md#zoom-plan)。每个面板都应提供新的架构信息。

<a id="svg-rules"></a>
#### 绘制 SVG

遵循用户的版式与风格要求。未指定时，用低饱和配色区分功能域，突出主路径。沿数据流对齐端口，为[返回、旁路与反馈](references/illustration/routing.md)预留独立通道。有匹配的[标准图元](references/illustration/symbols.md#usage)时直接提取复用。

按 [SVG 规范](references/illustration/style.md#drawing)绘制白底、文字可编辑、无外部依赖的独立文件。保留必要的细节与留白，无需限制文件大小或图元数量。

### 3. 验证与打磨 · semantic / visual

逐版执行 SVG 自动校验。多 Agent 协作时，校验通过后两名 reviewer 对同一版本独立盲审，默认并行，各自提交审查报告。

- **semantic** 对照源码顺读主路径，回溯响应与反馈，核实配置、资源归属与互联，检查抽象时是否遗漏或歪曲了关键机制。
- **visual** [实际渲染 SVG](references/illustration/style.md#proofing)，先按目标栏宽或投影尺寸检查视觉层级与信息密度，再放大核查端口、走线、箭头与文字。

发现问题时，由 `coordinator` 按[协作指南](references/collaboration.md#finish)安排返工与复核。缺少工具时查阅[环境指南](references/environment.md)，如实说明未完成的检查。

<a id="delivery"></a>
## 交付

默认交付 `TOP.zh.svg`、`TOP.zh.png`、`TOP.en.svg`、`TOP.en.png`。用户指定语言或格式时只交付对应文件。两版共用配置、架构、布局、图元、走线与配色，按字长分别排版。中文版保留通用英文缩写与规格，英文版全英文。

从审定的 SVG [导出 PNG](references/environment.md#delivery)，检查缺字、裁切与重叠。逐项链接成图，简述绘制范围、源码依据、验证结果和已知局限。临时文件留在工作目录。
