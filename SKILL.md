---
name: rtl2diagram
description: 阅读并理解 Verilog / SystemVerilog 源码，以硬件架构师与科学插画师的视角自主构思并绘制出版级硬件架构 SVG 图；适用于处理器核、SoC、AI 加速器、算术数据通路与外设控制器的架构概念图绘制。Read Verilog/SystemVerilog RTL and draw a publication-quality hardware architecture / block diagram as SVG (paper figure), with SVG linting and PNG export scripts.
---

# 出版级硬件架构图

以硬件架构师兼科学插画师的视角，将 RTL 提炼为论文级架构插图，让读者一眼看清设计要解决什么问题，并沿主路径读懂核心机制。

## 绘图要求

用户明确指定的语言、标注、版式和交付格式优先。以下为默认约定。

- **忠于 RTL**：功能、层级、配置、互联与流向均须有源码依据；无法确认的细节应省略或注明假设。
- **只画架构**：只画硬件结构、层级归属、关键配置及数据/控制通路，不附带示例波形、行为表或说明段落。
- **零代码噪音**：以架构概念命名，图内不出现例化名、内部线网名、编译宏或文件路径。
- **图内全英文**：标题、标签、参数和图例均采用简洁英文。
- **SVG 大小不限**：文件体积、代码行数与图元数量均无上限，保留必要的细节、留白与可编辑性。
- **跨渲染器兼容**：根元素带 `xmlns` 与显式 `viewBox`，首个可见图元为铺满画布的纯白矩形，只用标准 SVG 图元，禁用 DOCTYPE、滤镜、`foreignObject`、HTML、脚本及外部依赖。建议直接写 `fill="#fff"`，背景及其祖先不使用变换、裁剪或透明度。

## 四步工作流

在用户工程目录执行命令，将 `SKILL_DIR` 设为本文件所在目录的绝对路径。示例中的输入和输出均相对于当前工程，已有文件请另取文件名。每次外部工具调用默认限时 180 秒，大型工程可调高环境变量 `RTL2DIAGRAM_TIMEOUT`（秒）。

### 1. 读懂架构

从顶层精读关键 RTL，顺着一条典型的数据流一路查到结果返回，核实实际配置与资源归属。多文件工程可用[结构摘要](references/arch_ir_schema.md)定位源码。优先复用工程的文件列表和构建参数，以下示例需要支持 `--json-only` 的 Verilator。

```sh
python3 "$SKILL_DIR/scripts/parse_verilog.py" --brief --format md --top TOP -f files.f
```

解析失败时按[失败处理表](references/arch_ir_schema.md#troubleshooting)补 `-D` / `-I` / `--top`；仍失败就直接精读源码，并在交付说明里注明。参照[抽象指南](references/abstraction_guide.md#scope)，按实际结构的复杂程度决定展开深度和画布大小。检查摘要警告，回到 RTL 核实参数覆盖、接口方向和未知位宽。

### 2. 策划构图

明确读者看图十秒内应能回答的核心问题，把最大版面留给解释该问题的机制。单幅能讲清就用单幅；若系统位置与内部执行同样重要，优先采用[分层放大](references/design_patterns.md#zoom-plan)，且每一层都须提供新信息。可参考[视觉范例](references/visual_examples.md)中 HybridDNN 的多级放大与 DeltaFlow 的单色焦点。

### 3. 绘制 SVG

遵循用户的版式与风格要求；未指定时参考[视觉指南](references/visual_style.md)灵活选色——模块按属性语义着色，连线按信号类别全图统一着色，丰富而不花哨。沿主数据流对齐端口，为[返回与旁路](references/bus_patterns.md)预留独立通道。关键连线可用 [`data-from` 和 `data-to`](references/visual_style.md#proofing) 标明两端，便于自动校样。默认只写模块短名，仅对重要或复杂的模块补一行关键规格。

门电路、算子、存储及 PE/MAC 等常用图元，用脚本直接取几何骨架，不必通读[符号库](references/symbol_library.md)：

```sh
python3 "$SKILL_DIR/scripts/symbols.py" --list
python3 "$SKILL_DIR/scripts/symbols.py" "sync fifo" --x 120 --y 80 --scale 1.2 --id fifo_a --color "#2f5d8a" --info
```

### 4. 验证与打磨

对照 RTL 顺读主路径、回溯响应与反馈链路，再检查 SVG 并导出预览。非英文图省略 `--english-only`。

```sh
python3 "$SKILL_DIR/scripts/svg_check.py" --svg arch.svg --english-only --warn-instance-names --bbox-check   # 定稿前加 --strict
python3 "$SKILL_DIR/scripts/export_png.py" --svg arch.svg -o arch.png --dpi 200 --quadrants crops/
```

边界检查需要 Inkscape。整图导出需要 Inkscape 或 rsvg-convert，裁剪需要 Pillow 或 Inkscape。工具缺失时完成可用检查，注明跳过项。

先按目标栏宽审视全图，再放大核查局部，逐项对照[校样清单](references/visual_style.md#proofing)，修正误读与排版问题后复核。无法目检时如实说明检查范围。

## 交付说明

列出实际交付的文件路径、主要源码和配置宏，说明检查结果、是否目检，以及影响理解的假设、遗漏和未确认项。
