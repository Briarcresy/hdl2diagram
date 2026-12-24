# HDL 前端与编译配置

<a id="backends"></a>
## 多 HDL 分析

`cli.py analysis parse --backend auto` 先按文件类型选前端。Verilog/SV 优先用 Verilator，其次是 pyslang 11。两者都不存在时才做静态分析。编译出错时保留诊断，先核实配置，不能换用静态结果掩盖错误。可用 `--backend verilator`、`--backend pyslang` 或 `--backend static` 固定前端。如需沿用原有的 Verilator 专用参数，可用 `cli.py analysis verilog`。

| 输入和分析级别 | 能核实什么 | 使用边界 |
|---|---|---|
| Verilog/SV，`elaborated` | 当前配置的实例、端口和绑定，输出 2.1 版 IR | 两种模式均可用。pyslang 按实例路径区分参数特化，支持直接接线与简单别名。复杂表达式、过程逻辑等列为待核实项，接口优先用 Verilator |
| Verilog/SV，`structural` | 静态模块、端口和可能的实例 | 不处理宏或包含目录，不能据此确认实际展开结果 |
| VHDL、Scala HDL、Python HDL、BSV，`semantic` | 实体与例化、Bundle 和流接口、子模块、规则与方法等源码线索 | 仅供展示图。VHDL 绑定、循环次数、Python 信号方向、BSV 调度均需读源码核实 |

后两类保留 2.0 版静态结构，`capabilities.design=false`。查看 `analysis_level`、`parser.backend`、`capabilities` 和 `parse_warnings`。完整设计图只接受已展开 IR。不要把静态结构、未解析绑定或未完成的校验标为已核实。

原始 HDL 与同一配置生成的 RTL 可同时传入，例如 `python3 scripts/cli.py analysis parse src/Top.scala generated/Top.sv --top Top -o hardware.json`。顶层指生成后的模块。展开结果决定实例和接线，`semantic_sources` 单独记录源码线索。结合生成配置、源码位置和编译器映射确认对应关系，不能凭同名认定二者等价。若目录混有测试台、不同配置或无关语言，请明确列出文件。静态分析不执行用户的 Python、Scala 或构建脚本。

<a id="options"></a>
## 命令行参数

在用户工程目录调用，`SKILL_DIR` 指向技能根目录。

```sh
python3 "$SKILL_DIR/scripts/cli.py" analysis parse [--top TOP] [-I DIR]... [-D MACRO]... [-f FILELIST]... [--snapshot-root DIR] [--brief] [--format json|md] [-o OUT] [INPUT...]
```

源码按给定顺序读取，`-f` 在原位置展开。列表内可使用带引号的路径、嵌套的 `-f` 或 `-F`，路径均相对于所在列表。支持 `-I inc`、`-D WIDTH=4` 及其紧凑写法，宏和包含目录对本次调用全局生效。遇到不支持的选项，请按行号核对构建脚本。仅扫描目录时会根据 `包名::成员` 推测依赖顺序，无法准确判断条件编译分支。

### 参数说明

| 参数 | 说明 |
|---|---|
| `INPUT...` | 源码文件或目录，支持 `.v .sv .vhd .vhdl .scala .py .bsv`，Python 仅识别硬件框架源码 |
| `-f, --filelist F` | 读取 `.f` 文件列表（支持 `+incdir+`、`+define+`、`-I`、`-D`，相对路径以 `.f` 所在目录为准），可重复；可与 `INPUT` 混用 |
| `--top TOP` | 显式指定顶层模块名（例如 `--top tinyriscv_soc_top`）；省略时自动推断未被引用的顶层模块 |
| `-I DIR` | 头文件（`` `include ``）额外搜索路径，可重复指定多次（如 `-I rtl/include -I common/`） |
| `-D MACRO` | 预处理宏定义，可重复指定多次（如 `-D WIDTH=32 -D SYNTHESIS`） |
| `--snapshot-root DIR` | [多 Agent 解析](../collaboration.md#start)时，给完整 IR 附加快照标识 `snapshot.id`、公共源目录相对路径 `snapshot.base` 和编译配置等信息的校验值 `snapshot.build`。所有编译输入应在快照内，结果在外。不能与 `--brief` 或 `--from-ir` 同用 |
| `--brief` | 按模块类型汇总端口、子模块计数、连接概览与抽象提示，不能代替设计图所需的完整 IR |
| `--from-ir FILE` | 搭配 `--brief` 从同次完整 IR 取摘要，不再读取 RTL 或重新配置宏 |
| `--format json\|md` | `--brief` 概览输出格式：`md` 生成易读的 Markdown 摘要；`json` 生成结构化摘要。省略该选项时，输出文件名以 `.md` 结尾则生成 Markdown，其余情况生成 JSON |
| `-o OUT` | 省略时，摘要写到标准输出，完整 IR 写入 `ir_raw.json`。建议为工作文件指定新的临时路径 |

### 常用调用示例

```sh
# 以 Markdown 查看 SoC 结构
python3 "$SKILL_DIR/scripts/cli.py" analysis parse --top tinyriscv_soc_top -I path/to/tinyriscv/rtl/core --brief --format md path/to/tinyriscv/rtl

# 带头文件目录解析 SystemVerilog 子系统并输出 JSON 摘要
python3 "$SKILL_DIR/scripts/cli.py" analysis parse --top spi_host_core -I path/to/occamy --brief --format json path/to/occamy
```


<a id="single"></a>
## 单 Agent 解析示例

以下为单 Agent 命令，在用户工程目录执行。多 Agent 由解析者按[快照流程](../collaboration.md#start)执行一次。`SKILL_DIR` 指向本技能根目录的绝对路径。将 `TOP`、`files.f` 和输出名替换为实际值，也可用源码文件或目录代替 `-f files.f`。已有输出请另取文件名。

### 设计图：生成完整 IR

用 Verilator 或 pyslang 生成[完整中间表示（Hardware IR）](hardware_ir.md#full)。检查 `capabilities.design`，静态结果不能用于核线。工作文件放在临时目录，无需用户准备 JSON。

```sh
RUN=$(mktemp -d)
python3 "$SKILL_DIR/scripts/cli.py" analysis parse --top TOP -f files.f -o "$RUN/hardware.json"
```

### 展示图：按需提取摘要

小模块可直接精读 RTL。多文件工程可借助[结构摘要](hardware_ir.md#fields)定位关键源码。以下两条命令任选其一。

```sh
# 只画展示图，直接从 RTL 取摘要
python3 "$SKILL_DIR/scripts/cli.py" analysis parse --brief --format md --top TOP -f files.f
# 两种都画，复用本次完整 IR
python3 "$SKILL_DIR/scripts/cli.py" analysis parse --from-ir "$RUN/hardware.json" --brief --format md
```

遇到诊断按[解析指南](hardware_ir.md#troubleshooting)补全配置。
