---
name: rtl2diagram
description: 阅读并理解 Verilog / SystemVerilog / SpinalHDL / Chisel / VHDL / Amaranth / MyHDL / Bluespec 源码，以硬件架构师与科学插画师的视角自主构思并绘制出版级硬件架构 SVG 图；全流程原生适配 Windows / macOS / Linux。
---

# 出版级硬件架构图

以硬件架构师兼科学插画师的视角，将 RTL 提炼为论文级架构插图，让读者一眼看清设计要解决什么问题，并沿主路径读懂核心机制。

## 硬性要求

- **忠于 RTL**：功能、层级、配置、互联与流向均须有源码依据；无法确认的细节应省略或注明假设。
- **只画主结构**：只画核心硬件结构、层级归属与数据/控制通路；**极简标注（默认一框一名，大号清晰）**，禁止在图内堆砌解释性小字、公式横幅、大块参数配置表、示例波形或臃肿图例盒（原理与参数细节留给正文和图注）。
- **零代码噪音**：以架构概念命名，图内不出现例化名、内部线网名、编译宏或文件路径。
- **一图一色卡**：每张图仅选 1 组[清透单色卡](references/color_palettes.md)配合纯白与中性灰，用同色系 5 阶深浅与四级线宽拉开层次，严禁多色卡混搭。
- **图内全英文**：标题、标签、参数和图例均采用简洁英文。
- **SVG 大小不限**：文件体积、代码行数与图元数量均无上限，保留必要的细节、留白与可编辑性。
- **跨渲染器兼容**：使用显式 `viewBox`、纯白背景矩形和标准 SVG 图元，禁用 DOCTYPE、滤镜、HTML、脚本及外部依赖。

## 四步工作流

### 1. 读懂架构

从顶层精读关键 RTL（支持 Verilog/SV、SpinalHDL/Chisel、VHDL、Amaranth/MyHDL、Bluespec 及混合 BlackBox 源码），顺着一条典型的数据流一路查到结果返回，核实实际配置与资源归属。面对陌生工程时，可借助[结构摘要](references/arch_ir_schema.md)定位源码（跨平台自动路由 `pyslang` → `verilator` → 零依赖多语言解析器）。参照[抽象指南](references/abstraction_guide.md#scope)，按实际结构的复杂程度决定展开深度和画布大小。

### 2. 策划构图

明确读者看图十秒内应能回答的核心问题，把最大版面留给解释该问题的机制。单幅能讲清就用单幅；若系统位置与内部执行同样重要，优先采用[分层放大](references/design_patterns.md#zoom-plan)，且每一层都须提供新信息。可参考[视觉范例](references/visual_examples.md)中 HybridDNN 的多级放大与 DeltaFlow 的单色焦点。

### 3. 绘制 SVG

遵循用户的版式与风格要求；未指定时参考[视觉指南](references/visual_style.md)灵活选色——模块按属性语义着色，连线按信号类别全图统一着色，丰富而不花哨。沿主数据流对齐端口，为[返回与旁路](references/bus_patterns.md)预留独立通道；常用门电路、算子、存储及 PE/MAC 等可复用[硬件符号库](references/symbol_library.md)的几何骨架，默认只写模块短名，仅对重要或复杂的模块补一行关键规格。

### 4. 验证与打磨

对照 RTL 顺读主路径、回溯响应与反馈链路。按[检查与渲染步骤](references/visual_style.md#proofing)运行 `scripts/svg_check.py` 并导出 PNG，先按目标栏宽审视全图，再放大核查局部，修正误读与排版问题后复核。无法目检时如实说明检查范围。
