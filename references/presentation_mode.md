# 展示模式

适合论文、报告、答辩和 PPT。以硬件架构师和科学插画师的视角组织信息，让读者沿着主路径理解架构。

## 硬性要求

- **忠于 RTL**：功能、层级、配置、资源归属、互联与信号流向均须有源码依据。无法确认的细节应省略，必要的假设在图外说明。
- **只画架构**：图中只呈现硬件结构、层级归属、关键配置及数据与控制通路。将关键条件和规格就近标注，不附测试激励、示例波形、行为表、伪代码或说明段落，也不在图内重复图注。
- **零代码噪音**：用硬件架构术语命名，保留必要的标准协议名称和关键规格。除用户明确要求保留的标识外，图内不出现 RTL 实例名、内部线网名、编译宏、工具生成的标识符或文件路径。
- **图内全英文**：除非用户明确指定其他语言，标题、标签、参数和图例均使用简洁、准确的英文。
- **不限制 SVG 复杂度**：不人为限制文件体积、代码行数或图元数量。按架构复杂程度安排画布，不为缩短代码牺牲必要细节、视觉层次、留白或可编辑性。
- **跨渲染器兼容**：遵守[通用 SVG 规范](../SKILL.md#svg-rules)，使用显式 `viewBox`、纯白背景矩形和标准 SVG 图元，禁用 DOCTYPE、滤镜、HTML、脚本及外部依赖。

## 从 RTL 提炼架构

先确认参数覆盖与生效分支，再[追踪一次操作](abstraction_guide.md#trace)，从接收输入直到结果被消费。找到保存状态的单元，核实共享范围、停顿条件与旁路。解析失败时尝试[恢复配置](arch_ir_schema.md#troubleshooting)，仍失败可精读源码并明确说明限制。

在上下文中组织架构视图（Architecture IR）。无需另外交付规划文件。

- 写清本图要解释的机制。按[展开深度](abstraction_guide.md#scope)选择功能块，能从各功能块追溯到相应的 RTL 实例或局部逻辑。
- 沿主路径梳理分流、暂存、汇合与写回。区分数据、地址、控制、反馈与前递，复杂接口查[通道粒度](bus_patterns.md#protocols)。
- 合并功能相同且连接等价的重复项，保留数量、非对称边界和真实共享关系。涉及共享资源、可选分支或流水边界时查[取舍示例](abstraction_guide.md#choices)。
- 列出会改变读者理解的关键连接与机制。保持这些事实稳定，让绘图阶段自由选择坐标、符号、颜色和走线。

## 构图与绘制

1. 读者看完图应该能解释什么？把最多空间留给这个机制。
2. 哪条路径值得放在视觉中心？明确起点、终点和结果返回点。
3. 哪些模块适合局部放大？需要同时解释系统位置与执行细节时才[分层放大](design_patterns.md#zoom-plan)。
4. 哪种[布局](design_patterns.md#layout)最符合真实拓扑？如需灵感只选相关的[视觉范例](visual_examples.md)。
5. 哪些路径需要逆向返回或跨越分区？先为它们[安排端口与通道](bus_patterns.md#ports)，再定框的位置。

遵循用户的版式与风格要求；未指定时参考[视觉指南](visual_style.md)灵活选色。模块按功能着色，线色按信号类别全图统一。沿主数据流对齐端口，为返回与旁路预留通道。默认只写模块短名，仅对重要或复杂的模块补一行关键规格。关键连线可用 `data-from` 和 `data-to` 标明两端的 SVG 图元 ID。

门电路、算子、存储及 PE/MAC 等图元可从[符号库](symbol_library.md)提取几何骨架。

```sh
python3 "$SKILL_DIR/scripts/symbols.py" --list
python3 "$SKILL_DIR/scripts/symbols.py" "sync fifo" --x 120 --y 80 --scale 1.2 --id fifo_a --color "#2f5d8a" --info
```

## 验证与打磨

按图模拟一次正常操作和一次会改变路径或状态的情况，例如停顿或旁路。核对是否多画了并行资源、漏画返回路径，或把未启用功能画成常驻硬件。默认检查英文与实例名，若用户明确要求非英文或 RTL 标注，只去掉与该要求冲突的检查选项。

```sh
RUN=${RUN:-$(mktemp -d)}
python3 "$SKILL_DIR/scripts/svg_check.py" --svg TOP.presentation.svg --english-only --warn-instance-names --bbox-check --strict
python3 "$SKILL_DIR/scripts/export_png.py" --svg TOP.presentation.svg -o TOP.presentation.png --dpi 200 --quadrants "$RUN/crops"
```

先按目标栏宽审视全图，再放大核查局部，对照[校样清单](visual_style.md#proofing)修正误读与排版问题并复检。检查通过不能替代语义核对。
