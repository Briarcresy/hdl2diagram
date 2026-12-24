# HDL 绘图架构

[技能入口](../SKILL.md)根据用户用途选择模式。两种模式共用同一份 RTL 配置，各自决定图中应保留的信息。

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

## 数据边界

1. [硬件事实](../references/hardware_ir.md)记录当前配置实际展开的实例、绑定和诊断。设计图使用完整解析结果。小型展示图也可直接核实源码，摘要只用于定位。
2. [设计模式](../references/design_mode.md)以实例路径定位图元，按作用域组织网络和分页。[展示模式](../references/presentation_mode.md)按[抽象原则](../references/architecture/abstraction.md)选择资源和连接。单 Agent 可在上下文中组织架构，多 Agent 用[架构视图](../references/architecture/architecture_ir.md)传递依据。
3. 设计图由脚本布局与绘制。展示图由 Agent 选择[构图](../references/architecture/patterns.md)、[布线](../references/drawing/routing.md)和[图元](../references/drawing/symbols.md)。两版图保留相同硬件事实，按各自文字长度调整排版。

## 维护边界

- `scripts/` 顶层保留命令入口，内部模块放在 `scripts/hdl2diagram/`。脚本既能从工程外按路径运行，也能通过 Python 包导入。
- [协作流程](../references/collaboration.md)由宿主派工，脚本负责快照、交接和进度检查。宿主决定隔离能力。
- [参考图导航](../references/drawing/examples.md)按构图问题链接到 `assets/figures/`。图元和比较器变体由 `assets/symbols/` 下的分类 SVG 定义。每个定义组保存名称、尺寸与锚点，唯一的直接子组是可提取的图形。预览通过 `use` 引用定义组。
- `tests/` 验证程序行为，[evals](../evals/README.md)组织成图评测。评测结论不能由程序测试通过率代替。
