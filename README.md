# hdl2diagram

从 HDL 源码绘制论文架构图，从展开的 Verilog/SystemVerilog 绘制工程接线图。每张图默认交付中英文两版，每版包含可编辑 SVG 和 PNG。

| 目标 | 选择 | 示例请求 |
|---|---|---|
| 编写或审查 RTL | [设计模式](references/design_mode.md) | 用 hdl2diagram 画顶层设计图，保留实例名和端口绑定。 |
| 论文、答辩、汇报 | [展示模式](references/presentation_mode.md) | 用 hdl2diagram 画展示图，突出仲裁逻辑和读数据返回路径。 |

展示模式还支持 VHDL、Chisel、SpinalHDL、Amaranth、MyHDL 和 Bluespec SystemVerilog（BSV）的静态分析。生成器源码和已有 RTL 可以一起读，详见[前端能力与限制](references/analysis/hdl_frontends.md#backends)。

## 安装与使用

按[环境指南](references/environment.md)安装并检查本机工具。也可以让 Agent 直接读取 [SKILL.md](SKILL.md)。提交请求时请提供源码、顶层、配置和用途。

从 `rtl2diagram` 升级时，将技能目录或软链接改为 `hdl2diagram`。原有的独立脚本已移除，外部自动化请改用 `python3 scripts/cli.py 阶段 子命令 [选项]`。在技能目录外调用时，使用入口的绝对路径。

### 命令速查

运行 `python3 scripts/cli.py --help` 查看阶段，运行 `python3 scripts/cli.py analysis --help` 查看解析命令。每条子命令均支持 `--help`。

| 阶段 | 子命令 | 用途 |
|---|---|---|
| `analysis` | `parse`、`verilog`、`query` | 多 HDL 解析、仅用 Verilator 解析、查询 Hardware IR |
| `organization` | `design`、`book` | 组织单层视图或分页视图 |
| `visualization` | `schematic`、`book`、`symbols`、`export` | 绘制工程图与图册、提取图元、导出 PNG |
| `validation` | `design`、`book`、`svg` | 核对工程图、图册与 SVG |
| `collaboration` | `init`、`next`、`submit`、`book`、`deliver` | 团队调度、单 Agent 生成整本图册、双语交付 |
| `common` | `doctor`、`guide` | 检查依赖、按角色和专题查阅指南 |

## 绘图架构

[技能入口](SKILL.md)根据用户用途选择模式。两种模式共用同一份 RTL 配置，各自决定图中应保留的信息。

```mermaid
flowchart TD
    R[Verilog/SV 与生效配置] --> A[① 展开 RTL]
    G[原始 HDL] --> B[① 静态分析与源码阅读]
    B -->|语义线索| P
    A --> H[Hardware IR]
    H -->|已展开| D[② 组织实例和连接]
    H --> P[② 提炼架构和主路径]
    D --> V[Design IR]
    P --> W[Architecture IR]
    V --> S[③ 工程绘图]
    W --> I[③ 出版绘图]
    S --> C[核对实例、端口和接线]
    I --> Q[复核架构语义和视觉质量]
    C --> O[按语言校验 SVG 并导出 PNG]
    Q --> O
```

### 数据边界

1. [硬件事实](references/analysis/hardware_ir.md)记录当前配置实际展开的实例、绑定和诊断。设计图使用完整解析结果。小型展示图也可直接核实源码，摘要只用于定位。
2. [设计模式](references/design_mode.md)以实例路径定位图元，按作用域组织网络和分页。[展示模式](references/presentation_mode.md)按[抽象原则](references/organization/abstraction.md)选择资源和连接。单 Agent 可在上下文中组织架构，多 Agent 用[架构视图](references/organization/architecture_ir.md)传递依据。
3. 设计图由脚本布局与绘制。展示图由 Agent 选择[构图](references/organization/patterns.md)、[布线](references/visualization/routing.md)和[图元](references/visualization/symbols.md)。两版图保留相同硬件事实，按各自文字长度调整排版。

### 维护边界

- `scripts/cli.py` 是唯一命令入口，内部模块放在 `scripts/hdl2diagram/`。脚本既能从工程外按路径运行，也能通过 Python 包导入。
- [协作流程](references/collaboration.md)中，主 Agent 只协调和验收，解析、视图组织、绘图、语义审查和视觉审查分别由五名不同的子 Agent 完成。脚本负责快照、交接和进度检查。宿主决定隔离能力。
- 每次绘制展示图前，绘图者须逐张查看 `assets/figures/` 中的[全部参考图](references/visualization/examples.md)至少一次，是否借鉴由绘图者自行决定。图元和比较器变体由 `assets/symbols/` 下的分类 SVG 定义。每个定义组保存名称、尺寸与锚点，唯一的直接子组是可提取的图形。预览通过 `use` 引用定义组。
- `tests/` 验证程序行为，[evals](evals/README.md)组织成图评测。评测结论不能由程序测试通过率代替。
- `scripts/hdl2diagram/analysis/` 管理输入、命令行和后端选择。Verilator 与 pyslang 共享 `ir/hardware.py`，静态分析按语言分放在 `analysis/static/`。
- `organization/` 组织设计视图与分页，核对展示视图的共享关系和主路径。展示图的抽象和构图仍由 Agent 决定。
- `visualization/` 负责布局、图例、工程绘图、符号和导出。三个制作阶段各自使用 `ir/` 与 `common/`，互不导入。跨阶段流程由 `collaboration/` 串联，成图核验归入 `validation/`。
- `references/` 中的 `analysis/`、`organization/`、`visualization/` 与制作阶段同名。角色清单由 `collaboration/guides.py` 统一提供。用 `python3 scripts/cli.py common guide --role architecture` 查阅架构师指南，用 `python3 scripts/cli.py analysis query hardware.json --summary` 查看[硬件摘要与局部查询](references/analysis/hardware_ir.md#query)。
- `validation/svg_rules.py` 检查文档和样式，`svg_geometry.py` 核对图元边界与布局，`svg_routing.py` 检查走线与选择器。外部仍统一调用 `scripts/cli.py validation svg`。

## 开发与验证

- 在仓库根目录运行 `python3 tests/run_tests.py`，检查脚本和固定样例。外部工程可用 `HDL2DIAGRAM_CASES` 指定。
- [质量评测](evals/README.md)用于比较实际成图。评测素材和历史结果独立于日常绘图流程。
