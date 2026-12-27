# hdl2diagram

从 HDL 源码绘制适合论文、报告和答辩的硬件架构图。提供源码或工程目录，说明关注的机制、顶层和配置即可。例如：

> 用 hdl2diagram 画出 AXI 读通路，重点说明多个请求如何仲裁、响应如何返回。按双栏论文通栏排版。

默认交付 `Top.zh.svg`、`Top.zh.png`、`Top.en.svg`、`Top.en.png`。SVG 文字可编辑。只需要一种语言或格式时可直接指定。

## 安装与使用

按[环境指南](references/environment.md)安装并检查本机工具，或让 Agent 读取 [SKILL.md](SKILL.md)。支持 Verilog、SystemVerilog，以及 VHDL、Chisel、SpinalHDL、Amaranth、MyHDL 和 Bluespec SystemVerilog 的静态分析。原始 HDL 可与同一配置的生成 RTL 一起提供。详见[前端能力与限制](references/hdl/frontends.md#backends)。

## 绘图流程

```mermaid
flowchart LR
    H[HDL 与配置] --> A[① 核实硬件事实]
    A --> B[② 提炼架构与数据流]
    B -->|Architecture IR| C[③ 构图与绘制]
    C --> D[逐版校验和审查]
    D --> E[SVG 和 PNG]
```

1. [解析](references/hdl/hardware_ir.md)核实当前配置的实例、绑定和诊断；Hardware Summary 用于定位源码，关键行为回到源码核实。
2. [架构抽象](references/architecture/abstraction.md)提炼核心硬件机制，保留资源归属、主路径与例外条件；双语图共用一份 [Architecture IR](references/architecture/ir.md)。
3. 绘图前先查看[参考图](references/illustration/examples.md)，按硬件拓扑决定[构图](references/architecture/patterns.md)与[布线](references/illustration/routing.md)，从[符号库](references/illustration/symbols.md)提取图元和锚点，再分别排版与[复核](references/illustration/style.md#review)。

默认按 [Multi-Agent 协作流程](references/collaboration.md)执行：`coordinator` 负责调度与验收，4 名独立 subagent 分别承担制作与审查——`architecture` 核对源码与配置、按需调用解析工具并提炼架构，`illustration` 负责绘图，`semantic` 与 `visual` 默认并行对同一版成图做 blind review。只有在明确指定 `single-agent` 时，才由单个 Agent 依次完成并自检。

## 命令速查

在技能根目录运行 `python3 scripts/cli.py --help`。在其他目录调用时使用脚本绝对路径。每条子命令支持 `--help`。

| 命令 | 子命令 | 用途 |
|---|---|---|
| `hdl` | `parse`、`query` | 解析 HDL、查询 Hardware IR。指定 Verilator 时用 `hdl parse --backend verilator` |
| `svg` | `symbols`、`export` | 提取图元、导出 PNG |
| `check` | `svg` | 核对文档、几何与走线 |
| `team` | `init`、`next`、`submit`、`deliver` | 初始化、提交、验收与双语交付 |
| `doctor`、`guide` | — | 检查依赖、按角色和专题查阅指南 |

## 版本管理

运行 `python3 scripts/cli.py --version` 查看 Skill 版本。安装包和源码快照无需 Git 即可查询。`doctor` 也会报告该版本。协作协议、Hardware IR 与 Architecture IR 各自独立编号。

发布采用 [SemVer](https://semver.org/)。从 `1.0.0` 起，破坏现有 CLI、交付格式或公开 handoff 协议的兼容性时升 major，兼容的新功能升 minor，兼容的修复升 patch；release candidate 使用 `-rc.1`、`-rc.2` 等后缀。

发布时只需改 [`__version__`](scripts/hdl2diagram/common/__init__.py) 这一处版本号。回归通过后，给对应提交打上带 `v` 前缀的 annotated tag（如 `v1.0.0-rc.2`）。稳定版还需通过[实际成图评测](evals/README.md)。已发布的 tag 不会再改动；早期的 `v0.x` tag 用来标记历史里程碑，可用 `git tag -n --sort=version:refname` 查看说明。

## 开发与验证

- `references/` 按 HDL、架构抽象和绘图组织。
- `scripts/hdl2diagram/` 中，`hdl/` 解析源码，`svg/` 提供绘图工具，二者共用 `ir/` 和 `common/`。`validation/` 校验架构、成图和审查报告，`collaboration/` 管理协作和交付。内部模块直接调用 Python 接口，命令行入口供 Agent 和外部工具使用。
- `assets/figures/` 存放参考图，`assets/symbols/` 的分类 SVG 定义符号、尺寸和锚点。命令行和 Python 共用这些定义。
- 在仓库根目录运行 `python3 tests/run_tests.py`，外部工程可用 `HDL2DIAGRAM_CASES` 指定。实际成图另按[评测说明](evals/README.md)进行 blind review。
