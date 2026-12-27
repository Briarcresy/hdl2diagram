# HDL 前端与编译配置

<a id="backends"></a>
## 多 HDL 解析后端

`cli.py hdl parse --backend auto` 按输入文件类型自动选择后端：
- Verilog/SV 优先用 Verilator，其次用 pyslang 11；两者均不可用时回退静态分析。
- 编译报错时**必须**保留诊断并核实配置，**禁止**改用静态结果掩盖编译错误。
- 可用 `--backend verilator`、`--backend pyslang` 或 `--backend static` 固定后端。

| 输入与分析级别 | 可核实内容 | 使用边界 |
|---|---|---|
| Verilog/SV，`elaborated` | 当前配置的实例、端口与绑定，输出 Hardware IR v2.1 | pyslang 按实例路径区分参数特化，支持直接连线与简单别名；复杂表达式、过程逻辑列为待核实项；接口解析优先用 Verilator |
| Verilog/SV，`structural` | 静态模块、端口与候选实例 | 不展开宏或 include 目录，不能据此确认实际 elaboration 结果 |
| VHDL、Scala HDL、Python HDL、BSV，`semantic` | entity/实例、Bundle 与流接口、子模块、rule 与 method 等源码线索 | VHDL binding、循环展开次数、Python 信号方向、BSV 调度均须读源码核实 |

- 后两类保留静态 v2.0 结构（`capabilities.elaborated=false`）。检查 `analysis_level`、`parser.backend`、`capabilities` 与 `parse_warnings`，**禁止**把静态结构、未解析绑定或未完成校验标为已核实。
- 静态分析报告的实例和连接都是候选项。条件生成的分支可能同时出现，顶层边数为 0 也不能证明没有连接。
- SpinalHDL 的 `modules[模块名].source_hints` 可包含 `stage_candidates` 和 `config_candidates`。后者按配置构造调用列出来源文件与 Plugin。先核实实际生成入口和条件，再判断哪些级与插件生效，不能把多个配置合并成一套硬件。
- 原始 HDL 与同一配置生成的 RTL 可同时传入，例如 `python3 scripts/cli.py hdl parse src/Top.scala generated/Top.sv --top Top -o hardware.json`：
  - `--top` 指定生成后的顶层模块；elaborated 结果决定实例与连线，`semantic_sources` 单独记录源码线索。
  - 结合生成配置、源码位置与编译器映射核对对应关系，不能仅凭同名认定等价。
  - 若目录混有 testbench、不同配置或无关语言，请显式列出文件。静态分析**禁止**执行用户的 Python、Scala 或构建脚本。

<a id="options"></a>
## 命令行参数

在用户工程目录调用，`SKILL_DIR` 指向技能根目录。

```sh
python3 "$SKILL_DIR/scripts/cli.py" hdl parse [--top TOP] [-I DIR]... [-D MACRO]... [-f FILELIST]... [--snapshot-root DIR] [--brief] [--format json|md] [-o OUT] [INPUT...]
```

源码按传入顺序读取，`-f` 在原位置展开。filelist 内支持带引号路径及嵌套 `-f` / `-F`（相对路径以所在 filelist 为准）。支持 `-I inc`、`-D WIDTH=4` 及其紧凑写法，宏与 include 目录对本次调用全局生效。遇到不支持的选项按行号核对构建脚本。仅扫描目录时会按 `package::member` 推断依赖顺序，无法可靠判断条件编译分支。

### 参数说明

| 参数 | 说明 |
|---|---|
| `INPUT...` | 源码文件或目录，支持 `.v .sv .vhd .vhdl .scala .py .bsv`（Python 仅识别硬件框架源码） |
| `-f, --filelist F` | 读取 `.f` filelist（支持 `+incdir+`、`+define+`、`-I`、`-D`，相对路径以 `.f` 所在目录为准），可重复并与 `INPUT` 混用 |
| `--top TOP` | 显式指定顶层模块名（如 `--top tinyriscv_soc_top`）；省略时自动推断未被例化的顶层模块 |
| `-I DIR` | 头文件（`` `include ``）额外搜索路径，可重复指定（如 `-I rtl/include -I common/`） |
| `-D MACRO` | 预处理宏定义，可重复指定（如 `-D WIDTH=32 -D SYNTHESIS`） |
| `--snapshot-root DIR` | [Multi-Agent 解析](../collaboration.md#start)时，为 Hardware IR 附加 `snapshot.id`、相对公共目录 `snapshot.base` 与编译配置校验值 `snapshot.build`。所有编译输入须在快照内、输出在快照外；不能与 `--brief` 或 `--from-ir` 同用 |
| `--brief` | 按模块类型生成 Hardware Summary（端口、子模块计数、连接概览与提示），不能代替完整 Hardware IR |
| `--from-ir FILE` | 搭配 `--brief` 从同次完整 Hardware IR 提取摘要，不再重读 RTL 或重配宏 |
| `--format json\|md` | `--brief` 输出格式：`md` 生成易读 Markdown，`json` 生成结构化摘要；省略时按输出文件名后缀（`.md` 为 Markdown，其余为 JSON）决定 |
| `-o OUT` | 省略时摘要输出到 stdout，完整 Hardware IR 写入 `ir_raw.json`；建议指定新的临时路径 |

### 常用调用示例

```sh
# 以 Markdown 查看 SoC 结构摘要
python3 "$SKILL_DIR/scripts/cli.py" hdl parse --top tinyriscv_soc_top -I path/to/tinyriscv/rtl/core --brief --format md path/to/tinyriscv/rtl

# 带 include 目录解析 SystemVerilog 子系统并输出 JSON 摘要
python3 "$SKILL_DIR/scripts/cli.py" hdl parse --top spi_host_core -I path/to/occamy --brief --format json path/to/occamy
```


<a id="single"></a>
## 单 Agent 解析示例

以下命令用于单 Agent 模式，在用户工程目录执行（Multi-Agent 模式由 `architecture` 按[快照流程](../collaboration.md#start)执行）。`SKILL_DIR` 为技能根目录绝对路径；替换 `TOP`、`files.f` 与输出路径，也可用源码文件或目录代替 `-f files.f`。已有输出请另取文件名。

### 生成完整 Hardware IR

用 Verilator 或 pyslang 生成 [Hardware IR](hardware_ir.md#full)。检查 `capabilities.elaborated`，静态结果不能用于实例级核对。工作文件放入临时目录，无需用户准备 JSON。

```sh
RUN=$(mktemp -d)
python3 "$SKILL_DIR/scripts/cli.py" hdl parse --top TOP -f files.f -o "$RUN/hardware.json"
```

### 按需提取 Hardware Summary

小模块可直接精读 RTL；多文件工程可先用 [Hardware Summary](hardware_ir.md#fields) 定位关键源码（以下二选一）：

```sh
# 直接从 RTL 生成摘要
python3 "$SKILL_DIR/scripts/cli.py" hdl parse --brief --format md --top TOP -f files.f
# 复用已有完整 Hardware IR
python3 "$SKILL_DIR/scripts/cli.py" hdl parse --from-ir "$RUN/hardware.json" --brief --format md
```

遇到诊断按[排查表](hardware_ir.md#troubleshooting)补全编译配置。
