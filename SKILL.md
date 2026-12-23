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

## 按任务选读

- 小模块可直接读源码，按[展开深度](references/abstraction_guide.md#scope)决定画哪些内部结构。
- 共享资源、可选分支或流水边界容易混淆时，查[取舍示例](references/abstraction_guide.md#choices)。多文件工程再查解析参数。
- 需要比较布局时查[构图选择](references/design_patterns.md#layout)。遇到复杂协议再查[通道粒度](references/bus_patterns.md#protocols)。无需顺序通读全部资料。

## 四步工作流

在用户工程目录执行命令，将 `SKILL_DIR` 设为本文件所在目录的绝对路径。示例中的输入和输出均相对于当前工程，已有文件请另取文件名。每次外部工具调用默认限时 180 秒，大型工程可调高环境变量 `RTL2DIAGRAM_TIMEOUT`（秒）。

### 1. 读懂架构

先确认参数覆盖与生效分支，再[追踪一次操作](references/abstraction_guide.md#trace)，从输入被接受直到结果被消费。找到保存状态的单元，核对共享范围、停顿条件与旁路。多文件工程可用[结构摘要](references/arch_ir_schema.md)定位源码。优先复用工程的文件列表和构建参数，以下示例需要支持 `--json-only` 的 Verilator。

```sh
python3 "$SKILL_DIR/scripts/parse_verilog.py" --brief --format md --top TOP -f files.f
```

解析失败时按[失败处理表](references/arch_ir_schema.md#troubleshooting)补 `-D` / `-I` / `--top`；仍失败就直接精读源码，并在交付说明里注明。检查摘要警告，回到 RTL 核实参数覆盖、接口方向和未知位宽。

### 2. 策划构图

起稿时先想清以下问题，无需另交规划文件。

1. 读者看完图应该能解释什么机制？把最多空间留给它。
2. 哪条主路径能说明它？标出分流、暂存、汇合与结果返回点。
3. 哪些细节改变读者对行为的判断？展开这些细节，合并功能相同且连接等价的重复项。
4. 哪种布局最能反映真实拓扑？先试单幅图，需要同时解释系统位置和局部执行时再[分层放大](references/design_patterns.md#zoom-plan)。
5. 哪些路径会逆向返回或跨越分区？先为它们[安排端口与通道](references/bus_patterns.md#ports)，再定框的位置。

若仍难取舍，可按具体问题选一张[视觉范例](references/visual_examples.md)，只借鉴布局与视觉表达。

### 3. 绘制 SVG

遵循用户的版式与风格要求；未指定时参考[视觉指南](references/visual_style.md)灵活选色——模块按属性语义着色，连线按信号类别全图统一着色，丰富而不花哨。沿主数据流对齐端口，为[返回与旁路](references/bus_patterns.md)预留独立通道。关键连线可用 [`data-from` 和 `data-to`](references/visual_style.md#proofing) 标明两端，便于自动校样。默认只写模块短名，仅对重要或复杂的模块补一行关键规格。

门电路、算子、存储及 PE/MAC 等常用图元，用脚本直接取几何骨架，不必通读[符号库](references/symbol_library.md)：

```sh
python3 "$SKILL_DIR/scripts/symbols.py" --list
python3 "$SKILL_DIR/scripts/symbols.py" "sync fifo" --x 120 --y 80 --scale 1.2 --id fifo_a --color "#2f5d8a" --info
```

### 4. 验证与打磨

按图模拟一次正常操作，再选一个会改变路径或状态的边界条件，如停顿或旁路。对照 RTL 检查是否多画了并行资源、漏掉了返回路径，或把未启用的功能画成常驻硬件。修正后检查 SVG 并导出预览。非英文图省略 `--english-only`。

```sh
python3 "$SKILL_DIR/scripts/svg_check.py" --svg arch.svg --english-only --warn-instance-names --bbox-check   # 定稿前加 --strict
python3 "$SKILL_DIR/scripts/export_png.py" --svg arch.svg -o arch.png --dpi 200 --quadrants crops/
```

边界检查需要 Inkscape。整图导出需要 Inkscape 或 rsvg-convert，裁剪需要 Pillow 或 Inkscape。工具缺失时完成可用检查，注明跳过项。

先按目标栏宽审视全图，再放大核查局部，逐项对照[校样清单](references/visual_style.md#proofing)，修正误读与排版问题后复核。无法目检时如实说明检查范围。

## 交付说明

列出实际交付的文件路径、主要源码和配置宏，说明检查结果、是否目检，以及影响理解的假设、遗漏和未确认项。
