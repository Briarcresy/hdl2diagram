---
name: hdl2diagram
description: 从 Verilog、SystemVerilog、VHDL、Chisel、SpinalHDL、Amaranth、MyHDL 或 Bluespec 源码绘制论文、报告和答辩用的硬件架构图、微架构图与 datapath 图。Use for publication-quality hardware diagrams from HDL/RTL.
---

# 从 HDL 绘制硬件架构图

让读者在目标尺寸下看清一次操作如何完成、关键资源由谁使用、哪些条件会改变结果。用户只提供源码时从顶层主 dataflow 入手，仅在歧义会实质改变成图时追问。

## 分工

命令入口为 `python3 "$SKILL_DIR/scripts/cli.py"`，其中 `SKILL_DIR` 为技能根目录。用 `common guide --role <role>` 读取本职要求，用 `--topic <topic>` 查阅专题。

默认由 `coordinator` 按[协作指南](references/collaboration.md)委派四名独立 subagent，使用宿主支持的最高隔离等级。

- `architecture` 核实源码与生效配置，按需调用 HDL 解析工具，提炼 [Architecture IR](references/architecture/architecture_ir.md)。
- `illustration` 根据 Architecture IR 设计并绘制 SVG。默认采用总览 + zoom-in 局部放大，只有一个有效层级或放大不增加信息时用单幅图。
- `semantic` 对照源码核查成图，`visual` 独立渲染并检查可读性。两人默认并行 blind review 同一版本。

已受委派时只处理自己的 task packet，不再委派。无法委派时保留已有产物，说明缺少的角色和未完成项，`coordinator` 不得代做。仅当用户明确要求 `single-agent` 时，依次读取 `common guide --solo --role architecture` 和 `common guide --solo --role illustration`，自行分析、绘图与复核，无需 task packet、书面 IR 或独立报告。

## 成图要求

不得自行执行 HDL 生成器。未经证实的硬件细节不画，必要假设写在图外。绘图前逐张查看[全部参考图](references/visualization/examples.md)，复用[匹配的标准图元](references/visualization/symbols.md#usage)。

<a id="svg-rules"></a>
按 [SVG 规范](references/visualization/visual_style.md#drawing)制作白底、文字可编辑的独立文件。逐版校验并实际渲染，检查目标尺寸全图和高清局部。缺少工具时查[环境指南](references/environment.md)，如实说明未完成的检查。

<a id="delivery"></a>
## 交付

默认交付 `TOP.zh.svg`、`TOP.zh.png`、`TOP.en.svg`、`TOP.en.png`，用户指定语言或格式时按需缩减。中英文共用配置、架构、布局、图元、走线和配色，按字长分别排版。中文保留通用缩写与规格，英文版全英文。

从审定的 SVG [导出 PNG](references/environment.md#delivery)，检查缺字、裁切和重叠。逐项链接成图，简述范围、源码依据、验证结果和局限。临时文件留在工作目录。
