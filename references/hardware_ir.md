# HDL 解析、结构摘要与完整 IR

展示图可用[结构摘要](#fields)定位关键源码。设计图需要[完整 IR](#full)还原每个实例的绑定。遇到报错先查[配置排查表](#troubleshooting)。

<a id="backends"></a>
## 多 HDL 分析

`parse_hdl.py --backend auto` 先按文件类型选前端。Verilog/SV 优先用 Verilator，其次是 pyslang 11。两者都不存在时才做静态分析。编译出错时保留诊断，先核实配置，不能换用静态结果掩盖错误。可用 `--backend verilator`、`--backend pyslang` 或 `--backend static` 固定前端。旧入口 `parse_verilog.py` 仍只调用 Verilator。

| 输入和分析级别 | 能核实什么 | 使用边界 |
|---|---|---|
| Verilog/SV，`elaborated` | 当前配置的实例、端口和绑定，输出 2.1 版 IR | 两种模式均可用。pyslang 按实例路径区分参数特化，支持直接接线与简单别名。复杂表达式、过程逻辑等列为待核实项，接口优先用 Verilator |
| Verilog/SV，`structural` | 静态模块、端口和可能的实例 | 不处理宏或包含目录，不能据此确认实际展开结果 |
| VHDL、Scala HDL、Python HDL、BSV，`semantic` | 实体与例化、Bundle 和流接口、子模块、规则与方法等源码线索 | 仅供展示图。VHDL 绑定、循环次数、Python 信号方向、BSV 调度均需读源码核实 |

后两类保留 2.0 版静态结构，`capabilities.design=false`。查看 `analysis_level`、`parser.backend`、`capabilities` 和 `parse_warnings`。完整设计图只接受已展开 IR。不要把静态结构、未解析绑定或未完成的校验标为已核实。

原始 HDL 与同一配置生成的 RTL 可同时传入，例如 `python3 scripts/parse_hdl.py src/Top.scala generated/Top.sv --top Top -o hardware.json`。顶层指生成后的模块。展开结果决定实例和接线，`semantic_sources` 单独记录源码线索。结合生成配置、源码位置和编译器映射确认对应关系，不能凭同名认定二者等价。若目录混有测试台、不同配置或无关语言，请明确列出文件。静态分析不执行用户的 Python、Scala 或构建脚本。

## 命令行参数

在用户工程目录调用，`SKILL_DIR` 指向技能根目录。

```sh
python3 "$SKILL_DIR/scripts/parse_hdl.py" [--top TOP] [-I DIR]... [-D MACRO]... [-f FILELIST]... [--snapshot-root DIR] [--brief] [--format json|md] [-o OUT] [INPUT...]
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
| `--snapshot-root DIR` | [多 Agent 解析](collaboration.md#start)时，给完整 IR 附加快照标识 `snapshot.id`、公共源目录相对路径 `snapshot.base` 和编译配置等信息的校验值 `snapshot.build`。所有编译输入应在快照内，结果在外。不能与 `--brief` 或 `--from-ir` 同用 |
| `--brief` | 按模块类型汇总端口、子模块计数、连接概览与抽象提示，不能代替设计图所需的完整 IR |
| `--from-ir FILE` | 搭配 `--brief` 从同次完整 IR 取摘要，不再读取 RTL 或重新配置宏 |
| `--format json\|md` | `--brief` 概览输出格式：`md` 生成易读的 Markdown 摘要；`json` 生成结构化摘要。省略该选项时，输出文件名以 `.md` 结尾则生成 Markdown，其余情况生成 JSON |
| `-o OUT` | 省略时，摘要写到标准输出，完整 IR 写入 `ir_raw.json`。建议为工作文件指定新的临时路径 |

### 常用调用示例

```sh
# 以 Markdown 查看 SoC 结构
python3 "$SKILL_DIR/scripts/parse_hdl.py" --top tinyriscv_soc_top -I path/to/tinyriscv/rtl/core --brief --format md path/to/tinyriscv/rtl

# 带头文件目录解析 SystemVerilog 子系统并输出 JSON 摘要
python3 "$SKILL_DIR/scripts/parse_hdl.py" --top spi_host_core -I path/to/occamy --brief --format json path/to/occamy
```

<a id="fields"></a>
## 从结构摘要定位源码

先读 Markdown 概览，需要详细字段时看 JSON。摘要按类型汇总，不能独立证明执行顺序和逐实例接线。

| 摘要中的线索 | 回到 RTL 核对什么 | 对展示图的影响 |
|---|---|---|
| `top_module`、`module_count`、`scope_count` | 顶层是否符合任务，层级内有哪些模块和接口定义 | 定义数和作用域数都不能当作硬件实例数。 |
| `modules[*].children` | 按原始类型统计的直接子实例是否采用相同参数、连接与使能条件 | 等价项可[合并并标出数量](architecture/patterns.md#repeat)。只有一个子实例时也要检查外层是否改变数据、时序或协议。 |
| `ports.*.examples`、`parameters`、`parameter_values` | 端口只列样本。区分参数名和求值结果，核对数组维度、通道切片和有效位段 | 分清总位宽和每路位宽。未知宽度标为 `?`，不可猜测。 |
| `connections_summary` | 在同一作用域内按类型和方向查数据来源。`boundary` 表示当前模块边界，`signal_count` 为去重线网数 | 连接多的单元可能只分发控制。确认它实际转发数据后，再考虑将其放在互联中心。信号数不能推算带宽。 |
| `hints`、`parse_warnings` | 检查重复结构、单端接口、时钟复位提示，优先查重复定义、未解析的方向和多驱动 | 提示用于查源码。若摘要漏掉了表达式或过程内部的连接，按[操作追踪方法](architecture/abstraction.md#trace)补全。 |

### 示例：实例数量与有效配置

以默认配置的 `axis_switch` 为例，摘要列出 8 个 `axis_register` 实例。查顶层参数传递和子模块的 `generate` 分支可见，4 路输入的 `REG_TYPE=0` 直接旁路，4 路输出的 `REG_TYPE=2` 使用滑移缓冲。图中只在输出侧画这 4 个缓冲。输入数据端口共 32 位，对应 **4 路各 8 位**。继续查选择和授权条件，才能确定[仲裁与反压路径](drawing/routing.md#topologies)。

### 接口成员与方向

- `interfaces` 单列接口实例，`interface_ports` 记录接口形参和 modport。摘要 JSON 的 `interface_bindings[作用域][接口实例名]` 按数组下标列出端点与成员方向。方向以端口所属模块为准。例如模块的输入端口在内部视图中是信号源。
- 仅匹配同一作用域、同一接口实例的同一成员。遇到单端接口，查本地赋值、条件编译和跨层映射。`complete` 只表示成员角色可解析。方向仍不明时，不推断连线。Markdown 会合并重复端口诊断，查看摘要 JSON 中的 `parse_warnings` 可读明细。

<a id="full"></a>
## 完整 IR 2.1

省略 `--brief` 并用 `-o` 指定工作文件。顶层 `top_module` 及 `config` 记录入口、显式宏和包含目录。`source_files` 和 `source` 以源文件的公共目录为基准。若前端没有提供文件映射，位置可能为空。

`raw_digest` 只对结构字段计算摘要，不覆盖全部源码和配置。不要据此复用其他解析批次的结果。

### 从实例定位到声明

- `modules` 按展开后的定义索引。实例的 `instance_name` 含生成块与下标，`module_type` 用于查特化定义，`orig_module_type` 用于显示原始类型。沿实例递归，不能把定义数量当实例数量。
- `ports` 和 `interface_ports` 给出声明。`instances[].pins` 保存端口与实际绑定。区分 `net`、`expr`、`const`、`unconnected` 和 `unknown`。`raw_expr` 按展开后的语义重建，常量格式、操作数顺序可能与源码不同；`bits(x)` 表示按扁平位偏移读取多维打包向量。

### 从局部逻辑核对线网

- `scopes` 包括叶模块。`nets` 记录位宽与范围。接口成员的局部赋值按展开后的实例路径记录，例如 `link[1].valid`。无法定位的跨层引用见 `scopes[模块].unresolved_refs`。非打包数组的 `width_bits` 留空，按声明顺序读取 `unpacked_dims`，再用 `element_bits` 和 `element_range` 确认每个元素的宽度与位段。
- `assigns` 保留简单别名、表达式、常量或局部过程的读写集合。过程中的 `write_targets` 按网络列出写入位置。过程内各输入和输出不一定两两相关，详细条件和延迟须回源码确认。
- `edges` 只汇总可确认的直连和简单别名。将某个表达式的 `refs` 当作直连会丢失运算和位段信息。未知绑定、三态、多驱动与接口方向不全时保留诊断，不能靠无警告推断完整。

### 时钟与复位的判断依据

- 时序过程的 `event_roles` 记录可识别的边沿用途。单一边沿按时钟处理。两个边沿对应不同信号时，若最外层 `if` 只检查其中一个，则将其视为异步复位，另一个视为时钟。普通使能条件不能单独证明复位用途。
- 单比特网络可带 `signal_role`（`clock`、`reset`，同等证据冲突时为 `single`）。`role_strength` 为 2 表示依据过程，1 表示依据命名。用途可沿直接赋值、简单反相赋值及子模块直连端口向上传递，不合并网络。缺少这些字段时，绘图只按名称辅助判断。

<a id="troubleshooting"></a>
## 常见解析失败与处理

| 现象 | 处理 |
|---|---|
| `宏未定义` / `Define or directive not defined` | 工程依赖配置宏（如 Vortex 的 `-D VX_CFG_XLEN=32 -D VX_CFG_XLEN_32`）；从构建脚本或配置头文件中确认后用 `-D` 补充。 |
| `缺少头文件` | 用 `-I` 指向 `*.vh` / `*.svh` 所在目录。 |
| 找不到 package | 核对文件列表，确保配置宏先于包定义、包定义先于使用者。 |
| 多个候选顶层 | 根据绘图范围、构建入口和接口指定 `--top`，可选择内部模块。子实例数仅供参考。 |
| 仍无法解析 | 展示图可直接精读源码，说明未使用摘要及未确认项。设计图按[异常处理](design_mode.md#verification)限定可核实范围。 |
