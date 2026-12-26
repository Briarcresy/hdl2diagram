# 架构图质量回归

这套回归测试只在维护 Skill 时跑，日常画图不需要建评分表。命令都在 Skill 根目录执行；测试用的 RTL 和历史成图属于外部材料，不包含在 Skill 仓库里。

## 脚本回归

在 Skill 根目录运行 `python3 tests/run_tests.py`。命令检查和专项测试都用 `unittest`，单独验证 SVG 规则可以跑 `python3 -m unittest discover -s tests -p test_svg_rules.py -v`。完整回归需要 Verilator 和 Inkscape；外部工程默认放在 `../tests/`，也可以用 `HDL2DIAGRAM_CASES` 指定样例根目录。缺少工具或外部工程时，看测试输出里的 skip 列表即可。

固定同一份 RTL，分别请求默认交付、仅英文、仅 SVG。核对默认四个文件、语言和格式，确认双语图的资源数量、路径和控制条件一致。另用静态 HDL 验证是否如实标注未核实项。

## Multi-Agent 交接与实测

单独运行 `python3 -m unittest discover -s tests -p test_collaboration.py -v` 可复核[协作流程](../references/collaboration.md)。测试使用真实的解析与检查脚本以及固定 SVG，审查报告使用固定样本。它验证初始化、提交、隔离输入与 rework 逻辑，无法证明模型的判断正确，也无法验证宿主提供的权限边界。

实际比较 `single-agent` 与 Multi-Agent 时，固定 RTL、模型、推理设置和出图要求，每次只改变协作方式。subagent 可访问的项目目录只能含本次 RTL 及编译输入；技能目录和本角色的 task packet 单独只读提供，隔离其他工程、历史图片、父对话、评分说明与其他角色的结果。无法隔离时不要运行 subagent 对照测试。

- 用 UART 请求中英文图，核实初始化后直接派发给 `architecture`，两版共享解析结果；交接一份 Architecture IR，确认两名 reviewer 独立检查同一版本。
- 用 AXI Crossbar 的读通路测试 zoom-in 分层放大，核实仲裁和返回路径。用 JYD 分别测试默认配置与 `ENABLE_DEBUG_TRACE`，确认旧报告不能复用。
- 单独修改一处图面，确认只重派 `illustration` 及审查；再换一版 RTL，确认旧任务停止。记录实际参与的 subagent、耗时、rework 次数与未核验项。双人审查完整性与成图质量分开记录，盲评仍按下文执行。

## 成图对照方法

固定模型、推理设置、工具、源码版本、顶层、参数、宏和提示词。分别用两个版本的技能在独立目录绘制，记录版本号和失败情况。不要向绘图者提供评分点或对方的成图。可用同一条提示词替换其中的工程和配置。

> 请根据给定 RTL 和指定配置，绘制一张用于论文的硬件架构图，交付可编辑 SVG 和 PNG。

准备一对图时，输出目录必须尚不存在。仅将 `review/` 和相同的 RTL 交给评审者，评分后再打开 `key.json` 查看来源、文件摘要与检查结果。

```sh
python3 evals/quality.py pair old/arch.svg new/arch.svg trial
python3 evals/quality.py score trial/review/scores.csv
```

同一批图统一按 1000 px 宽审视：先说出主路径，再追踪一个 corner case，必要时回看原图局部。建议每个案例独立跑三组对比，记录各维度差异、胜平负和失败次数。单组对比只用来发现具体问题，不能拿来推算整体提升幅度。

## 案例和核对点

下列路径相对于外部 RTL 样例根目录。除特别注明外采用默认配置。例子只限定评测对象，不规定布局。

| 工程 | 顶层 | 核对问题 |
|---|---|---|
| `uart/` | `uart` | 收发能否独立工作？串口与并行握手各在何处？ |
| `sfifo/` | `sfifo` | 16×8 位存储，5 位指针取低 4 位寻址。同步写、异步读。满时同时读写只接受读，空时只接受写。 |
| `axi_crossbar/` | `axi_crossbar` | 读写通路、仲裁和响应如何对应？是否误把地址与写数据合为一次握手？ |
| `cv32e40p/` | `cv32e40p_top` | 取指、执行、访存和写回怎样衔接？forwarding 实际落在哪个 MUX 上？ |
| `picorv32/` | `picorv32` | 是否误选 AXI wrapper？可选运算单元是否真的启用？ |
| `vortex/hw/` | `Vortex`，宏 `VX_CFG_XLEN=32` 和 `VX_CFG_XLEN_32` | 集群、核心与缓存归属是否清楚？单端 interface 有无被臆测为直连？ |
| `nvdla/` | `HLS_fp17_add` | 对阶、运算、规格化、舍入和特殊值路径有无被 HLS wrapper 掩盖？ |
| `occamy/` | `spi_host_core` | 发送选字节、接收合并、移位与 CS 如何协作？本例只含外设核心，不能据此评价多核 interconnect。 |

## 评分

每项填 0–4 的整数。0 表示缺失或根本错误，1 表示多处关键问题，2 表示基本可辨但需解释，3 表示有局部瑕疵，4 表示无需补充即可核实。每份评分写出具体依据，例如某条错误返回线的两端。加权分等于各项得分乘权重后求和再除以 4。

| 维度 | 试用权重 | 主要观察点 |
|---|---:|---|
| 语义 | 30 | 当前配置、资源数量、状态与时序边界 |
| 抽象 | 20 | 共享关系、重复项例外、wrapper 取舍 |
| 连接 | 15 | 主路径、握手方向、bypass 与反馈终点 |
| 构图 | 15 | 视觉中心、阅读顺序、层级归属 |
| 可读性 | 10 | 栏宽下的字号、对比度、wire label 归属 |
| 出版质量 | 10 | 对齐、留白、符号一致性及渲染完整性 |

若虚构关键资源、颠倒主数据流或画错生效配置，在“重大错误”填“是”，保留原始分数并单独计失败，修正后复评。其余填“否”。权重是试用方案，尚未校准。

## 历史成图 Baseline

```sh
python3 evals/quality.py audit path/to/figures/*.svg > audit.json
```

静态错误或 `bbox check` 跳过时返回非零，warning 单独保留。检查器版本、字体和 Inkscape 也要固定；warning 数不能代替人工评分。

本地历史集 `comparison/visual/full/1` 中，三个档位各含有无技能两组，每组七张图。用本轮检查器复查 42 张，全部完成 `bbox check`，16 张出现 warning。历史组别和当前版本不同，仅用于观察检查器覆盖范围。复查命令适用于当前项目目录结构。

```sh
python3 evals/quality.py audit ../comparison/visual/full/1/{low,high,ultra}_{base,skill}/*.svg
```
