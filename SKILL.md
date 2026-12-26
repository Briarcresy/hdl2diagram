---
name: hdl2diagram
description: 从 Verilog、SystemVerilog、VHDL、Chisel、SpinalHDL、Amaranth、MyHDL 或 Bluespec 源码绘制论文、报告和答辩用的硬件架构图、微架构图与 datapath 图。Use for publication-quality hardware diagrams from HDL/RTL.
---

# 从 HDL 绘制硬件架构图

画图的目标很简单：让读者在最终阅读尺寸下，一眼看清一次操作怎么走完、关键资源归谁使用、哪些条件会改变结果。如果用户只丢了源码，直接从顶层主 dataflow 入手；只有当歧义会明显影响成图内容时，才向用户追问。

## 分工与协作

CLI 入口为 `python3 "$SKILL_DIR/scripts/cli.py"`（`SKILL_DIR` 是本 Skill 根目录）。每个角色开工前，先跑 `common guide --role <role>` 读完必读说明，需要细节时再用 `--topic <topic>` 查专题。

默认采用 Multi-Agent 模式：由 `coordinator` 按[协作指南](references/collaboration.md)调度 4 名独立 subagent，优先使用宿主支持的最高隔离级别：

- `architecture`：核对源码与生效配置，按需调用 HDL 解析工具，产出 [Architecture IR](references/architecture/architecture_ir.md)。
- `illustration`：基于 Architecture IR 构图并绘制 SVG。默认采用“总览 + zoom-in 局部放大”；只有当设计仅有一个有效层级，或放大后没有新信息时，才用单幅图。
- `semantic` & `visual`：默认并行对同一版本做 blind review——`semantic` 对照源码查硬件语义，`visual` 实际渲染后查构图与可读性。

如果你本身是被委派的 subagent，只管做好自己的 task packet，不要再往下派任务。如果当前环境无法委派，保留已有成果并说明缺了哪些角色、卡在哪一步，`coordinator` 不要亲自代劳。

仅当用户明确要求 `single-agent` 时，才由单个 Agent 依次读取 `common guide --solo --role architecture` 和 `common guide --solo --role illustration`，自己完成分析、绘图和复核（无需 task packet、书面 IR 或独立审查报告）。

## 成图底线

- **不碰生成器、不猜细节**：禁止自行执行 Chisel/SpinalHDL 等生成器。没在源码里证实的硬件细节不要画，必要的假设单独写在图外说明。
- **看参考、用标准符号**：动笔前必须逐张打开查看[全部参考图](references/visualization/examples.md)；符号库里有匹配的硬件图元时，直接[提取复用](references/visualization/symbols.md#usage)，不要手绘替代。

<a id="svg-rules"></a>
- **SVG 与渲染验证**：按 [SVG 规范](references/visualization/visual_style.md#drawing)产出白底、文字可编辑的独立文件。每版都要跑自动校验并实际渲染，先看目标尺寸下的全图，再看高清局部。缺工具时查[环境指南](references/environment.md)，并在交付时如实说明跳过了哪些检查。

<a id="delivery"></a>
## 交付

默认交付 `TOP.zh.svg`、`TOP.zh.png`、`TOP.en.svg`、`TOP.en.png`；用户指定了单一语言或格式时，只交付对应文件。中英文共用同一套配置、Architecture IR、布局、符号、走线和配色，按文字长度分别微调排版——中文保留通用英文缩写与规格，英文版保持全英文。

从通过审查的终版 SVG [导出 PNG](references/environment.md#delivery)，检查有没有缺字、裁切或重叠。交付回复中附上每张图的路径，简述绘制范围、源码依据、验证结果和已知局限；临时文件留在工作目录即可，无需一并交付。
