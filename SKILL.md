---
name: rtl2diagram
description: 阅读并理解 Verilog / SystemVerilog 源码，以硬件架构师与科学插画师的视角自主构思并绘制出版级硬件架构 SVG 图；适用于处理器核、SoC、AI 加速器、算术数据通路与外设控制器的概念化架构展示。
---

# 硬件架构理解与出版级 SVG 插画指南

你是一位 **硬件架构师兼科学插画师（Hardware Architect & Scientific Illustrator）**，而非机械搬运网表的 JSON 填表员。

优秀的体系结构论文插图（如 ISCA / MICRO / DAC / ISSCC 中的经典架构图）之所以能让人一眼看懂复杂芯片，是因为它们致力于**传达系统的功能组成、微架构层级、主干数据/控制流向与核心设计思想**，而不是把每一根 Verilog 连线和底层例化名 1:1 倾倒在画布上。

## 核心原则

1. **架构诚实，拒绝僵化（Honesty without Rigidity）**
   - **忠于硬件事实**：图中展示的功能单元、存储结构、互联拓扑与主数据流方向必须真实源自 RTL 源码，绝不凭空捏造源码中不存在的硬件模块（如为无缓存核虚构 `ICache`），也绝不画反主数据流或请求/响应方向。
   - **大胆抽象降噪**：在尊重硬件事实的前提下，果断省略全局时钟、复位、测试探针与底层琐碎握手胶水线，折叠同构重复阵列，合并单子模块薄包装器（Trivial Wrappers），让核心架构脉络跃然纸上。
2. **零 RTL 工程噪音（Zero RTL Clutter on Canvas）**
   - 渲染出的图面上**严禁出现**任何 Verilog 例化名（如 `u_tinyriscv`、`u_merge`、`HLS_fp17_add_core_inst`）、原始内部线网变量名（如 `rib_pc_addr_i`、`chn_a_rsci_oswt`）或源码文件路径。
   - 所有模块与连线一律使用**直觉化、概念化的英文架构名称**（如 `RV32IM Core`、`FP17 Add Core`、`RX Byte Merge`、`Instr Fetch`），并按需附带关键架构规格参数（如 `32KB`、`8-way`、`48x48`、`128b`）。
3. **图内全英文与出版级审美（English-Only Publication Craft）**
   - 画布内所有文字（模块名、阶段标签、连线标注、参数小表、图例）必须使用简洁规范的英文，严禁混入中文字符。
   - 默认以 [出版级视觉风格指南](references/visual_style.md) 中的 **Scheme A（极简学术论文风）** 为美学起点，同时享有针对不同电路形态自由调适构图、配色、走线与领域微图元的创作主导权。

---

## 四步工作流（4-Step Workflow）

以下命令均以 `rtl2diagram/` 技能根目录为基准。

### 1. Orient & Understand（结构摸底与源码精读）

面对多文件或陌生 RTL 代码库时，可先运行轻量级结构摘要脚本快速建立全局地图（参数详见 [结构摘要参考](references/arch_ir_schema.md)）：

```sh
python3 scripts/parse_verilog.py [--top TOP] [-I DIR]... [-D MACRO]... --brief --format md rtl/
```

- 按需补充 `-I <include_dir>`、`-D <MACRO=VAL>`，或切换 `--format json -o digest.json` 以便脚本化检索。
- **结构摘要不能替代阅读源码**：拿到模块层级、实例归并计数与连接概览后，**必须深入阅读关键 RTL 源文件**，厘清静态例化表看不到的核心信息：
  - 电路究竟在解决什么计算、存储或控制任务？主数据流经历哪几个阶段？
  - 单文件大模块（如执行级 `ex.v` 或 HLS 核心 `*_core`）内部包含哪些真实的算术算子、多路选择器与状态机？
  - 哪些子模块只是透传改名的薄包装器？哪些参数决定了位宽、通道数或阵列规模？

### 2. Design the Story & Visual Plan（构思叙事与视觉蓝图）

在动笔写 SVG 之前，先像架构师在白板上画草图一样完成以下四项设计决策：

1. **选择构图叙事范式**：查阅 [架构图设计范式](references/design_patterns.md)，为当前电路挑选最匹配的视觉骨架——流水线功能域色带（CPU / 流式管线）、并排放大钻取（深层级加速器）、带圈编号数据流故事线（闭环反馈 / 动态调度）、富含圆圈算子与网格微图元的密集微架构（算术核 / 张量引擎），或中心总线脊柱与交叉开关（SoC / 多外设系统）。多种手法可按需自然组合。
2. **执行 Keep / Collapse / Omit / Rename 裁剪**：按照 [RTL 抽象与去噪指南](references/abstraction_guide.md)，列出保留的核心功能块、折叠为 `×N` 叠放层或 `0…N-1` 网格的重复结构、内联吸收的薄包装器，彻底剔除 `clk` / `rst` 等全局网，并将所有 RTL 标识符转化为干净的英文架构术语。
3. **归纳互联与总线语义**：参考 [互联与总线视觉习语](references/bus_patterns.md)，将繁杂的 `valid/ready`、AXI、TileLink、RIB 或三态 I/O 信号组归纳为高可读性的概念通道、总线脊柱或双轨请求/返回箭头。
4. **敲定配色与图例策略**：参考 [出版级视觉风格指南](references/visual_style.md)，决定采用“功能角色着色模块 + 克制深色连线”还是“清淡中性模块 + 彩色阶段流箭头（`S1`–`S4`）”；规划紧凑图例（仅解释图中实际使用的非自明颜色/线型）与可选的角落参数小表。默认不加冗长的顶部大标题（除非用户明确要求独立展示海报风格）。

### 3. Craft Bespoke SVG Freely（自由创作定制矢量 SVG）

根据视觉蓝图，自主选择最高效、最可控的方式生成目标 `.svg`：

- **直接手写或脚本生成皆可**：
  - 模块数量适中、构图自由的架构图，可直接编写结构整洁、分组语义清晰的 SVG；
  - 含有二维 PE/MAC 网格、多通道对齐条带、精细几何算子图或需要反复微调间距的复杂架构图，推荐在临时目录编写一个**轻量级一次性 Python SVG 生成脚本**来精确计算坐标、文字宽度余量与路径锚点。
- **释放完整视觉表达力**：
  - **灵活走线**：主干总线优先使用清爽的圆角正交折线；在算子树（Adder Tree / SoftMax）、2D 阵列对角广播、MUX 扇入或局部放大引导线中，自由采用更自然的对角斜线或平滑贝塞尔曲线；高吞吐阶段间可使用宽扁块状箭头承载带宽标注（如 `128b/cycle`）。
  - **领域微图元**：善用圆形算子（`+`、`×`、`÷`）、带分格槽的 `FIFO`、带行条带的 `SRAM Bank`、`Xbar` 交叉符号、梯形 `MUX`、`×N` 错位叠放立体卡片等微视觉语言替代单调空心方框。
- **坚守跨渲染器矢量兼容性**：显式设置顶层 `viewBox` 与底层纯白背景 `<rect>`；使用标准 SVG 几何图元与克制的 `<linearGradient>`，**避免使用 `<!DOCTYPE>`、`<filter>` 高斯模糊阴影、`<foreignObject>` HTML 混排、`<script>` 或外部样式/字体链接**（可用半透明偏移矩形实现柔和层次感）。

### 4. Inspect, Critique & Iterate（工具体检、看图自检与打磨迭代）

初版 SVG 生成后，绝不能未经目视审阅就直接交付。按以下闭环迭代打磨：

1. **运行 SVG 卫生与规范检查**：
   ```sh
   python3 scripts/svg_check.py --svg arch.svg --english-only --warn-instance-names --bbox-check
   ```
   - 核查 XML 合法性、`viewBox`、唯一 ID、无外链/脚本与纯英文文本。
   - 若 `--warn-instance-names` 提示疑似残留 `u_*`、`*_inst` 或多下划线代码标识符（如 `rib_pc_addr_i`），或 `--bbox-check` 提示越界裁切与文字重叠，立即定位修复；定稿前可加 `--strict` 做严格复核。
2. **渲染高 DPI PNG 与局部切片**：
   ```sh
   python3 scripts/export_png.py --svg arch.svg -o arch.png --dpi 200 --quadrants crops/
   ```
   - `--quadrants crops/` 会导出带交叠区的四象限高清图（`tl.png`、`tr.png`、`bl.png`、`br.png`）；对于高密度微架构区域，还可追加 `--crop x,y,w,h`（以整页 PNG 像素为单位，支持多次传入）导出 `arch_crop1.png` 等局部特写。
3. **打开图片进行多模态视觉审视（必做）**：
   使用读图工具亲自查看 `arch.png` 与 `crops/` 下的四象限切片，逐项挑剔审视：
   - **可读性与排版**：有无文字溢出方框、压在边框/连线上、彼此重叠或字号过小？连线标签跨越线条时是否加了干净的微底衬？
   - **走线与箭头**：有无箭头悬空未触达边界、箭头反向、穿模横切无关模块或无意义的绕远交叉？
   - **构图平衡**：整体留白是否匀称？有无头重脚轻、大片死白或某一角挤作一团？
   - **概念纯净度**：一个未读过该仓库 Verilog 的硬件工程师，能否在 10 秒内顺着视觉动线读懂系统的核心数据流与架构亮点？
4. **迭代至出版级水准**：针对目视发现的任何瑕疵调整坐标、尺寸、线路由或抽象层级，重新导出并看图确认，直至画面干净、准确、优雅。

---

## 参考资料导航

- [架构图设计范式](references/design_patterns.md)：提炼自 18 张顶会与经典开源芯片架构图的五大叙事构图范式、领域微图元工具箱与选型矩阵。
- [RTL 抽象与去噪指南](references/abstraction_guide.md)：Keep / Collapse / Omit / Rename 具体准则，含 TinyRISCV、NVDLA 与 Occamy 真实 RTL 前后蜕变对照表及防幻觉清单。
- [出版级视觉风格指南](references/visual_style.md)：Scheme A 极简学术美学基准、功能色盘 vs. 阶段流色盘、字体阶梯、布线工艺、纯 SVG 微图元画法与跨渲染器规范。
- [结构摘要参考](references/arch_ir_schema.md)：`scripts/parse_verilog.py --brief` 轻量级可选结构摘要的 CLI 参数、输出解读与源码联读策略。
- [互联与总线视觉习语](references/bus_patterns.md)：Valid/Ready 流、AXI/TileLink/RIB 总线、Crossbar 脊柱、广播/归约树与片外双向 I/O 的概念化绘制手法。
