# 结构摘要与解析诊断

用摘要定位层级、接口和需要精读的源码。它不能证明模块之间的执行顺序，也不决定图中要画多少个框。

## 命令行参数

在用户工程目录调用，`SKILL_DIR` 指向技能根目录。

```sh
python3 "$SKILL_DIR/scripts/parse_verilog.py" [--top TOP] [-I DIR]... [-D MACRO]... [-f FILELIST]... [--brief] [--format json|md] [-o OUT] [INPUT...]
```

源码按给定顺序读取，`-f` 在原位置展开。列表内可使用带引号的路径、嵌套的 `-f` 或 `-F`，路径均相对于所在列表。支持 `-I inc`、`-D WIDTH=4` 及其紧凑写法，宏和包含目录对本次调用全局生效。遇到不支持的选项，请按行号核对构建脚本。仅扫描目录时会根据 `包名::成员` 推测依赖顺序，无法准确判断条件编译分支。

### 参数说明

| 参数 | 说明 |
|---|---|
| `INPUT...` | 一个或多个 Verilog / SystemVerilog 源文件（`.v` / `.sv`）或源码目录路径 |
| `-f, --filelist F` | 读取 `.f` 文件列表（支持 `+incdir+`、`+define+`、`-I`、`-D`，相对路径以 `.f` 所在目录为准），可重复；可与 `INPUT` 混用 |
| `--top TOP` | 显式指定顶层模块名（例如 `--top tinyriscv_soc_top`）；省略时自动推断未被引用的顶层模块 |
| `-I DIR` | 头文件（`` `include ``）额外搜索路径，可重复指定多次（如 `-I rtl/include -I common/`） |
| `-D MACRO` | 预处理宏定义，可重复指定多次（如 `-D WIDTH=32 -D SYNTHESIS`） |
| `--brief` | 仅展示模式可直接使用。按模块类型汇总端口、子模块计数、连接概览与抽象提示（默认输出至标准输出） |
| `--from-ir FILE` | 搭配 `--brief` 从同次完整 IR 取摘要，不再读取 RTL 或重新配置宏 |
| `--format json\|md` | `--brief` 概览输出格式：`md` 生成易读的 Markdown 摘要；`json`（默认）生成结构化 JSON 摘要 |
| `-o OUT` | 将输出写入指定路径 `OUT`；`--brief` 模式下省略 `-o` 时直接输出至标准输出（stdout） |

### 常用调用示例

```sh
# 以 Markdown 查看 SoC 结构
python3 "$SKILL_DIR/scripts/parse_verilog.py" --top tinyriscv_soc_top --brief --format md path/to/tinyriscv/rtl

# 带头文件目录解析 SystemVerilog 子系统并输出 JSON 摘要
python3 "$SKILL_DIR/scripts/parse_verilog.py" --top spi_host_core -I path/to/occamy/include --brief --format json path/to/occamy
```

---

<a id="full"></a>
## 设计模式使用完整 IR 2.1

省略 `--brief` 并用 `-o` 指定工作文件。顶层 `top_module` 及 `config` 记录入口、显式宏和包含目录。`source_files` 和 `source` 以源文件的公共目录为基准。若前端没有提供文件映射，位置可能为空。

- `modules` 按展开后的定义索引。实例的 `instance_name` 含生成块与下标，`module_type` 用于查特化定义，`orig_module_type` 用于显示原始类型。沿实例递归，不能把定义数量当实例数量。
- `ports` 和 `interface_ports` 给出声明。`instances[].pins` 保存端口与实际绑定。区分 `net`、`expr`、`const`、`unconnected` 和 `unknown`。`raw_expr` 按展开后的语义重建，常量格式、操作数顺序可能与源码不同；`bits(x)` 表示按扁平位偏移读取多维打包向量。
- `scopes` 包括叶模块。`nets` 记录位宽与范围。非打包数组的 `width_bits` 留空，按声明顺序读取 `unpacked_dims`，再用 `element_bits` 和 `element_range` 确认每个元素的宽度与位段。
- `assigns` 保留简单别名、表达式、常量或局部过程的读写集合。过程中的 `write_targets` 按网络列出写入位置。过程内各输入和输出不一定两两相关，详细条件和延迟须回源码确认。
- 时序过程的 `event_roles` 记录可识别的边沿用途。单一边沿按时钟处理。两个边沿对应不同信号时，若最外层 `if` 只检查其中一个，则将其视为异步复位，另一个视为时钟。普通使能条件不能单独证明复位用途。
- 单比特网络可带 `signal_role`（`clock`、`reset`，同等证据冲突时为 `single`）。`role_strength` 为 2 表示依据过程，1 表示依据命名。用途可沿直接赋值、简单反相赋值及子模块直连端口向上传递，不合并网络。缺少这些字段时，绘图只按名称辅助判断。
- `edges` 只汇总可确认的直连和简单别名。将某个表达式的 `refs` 当作直连会丢失运算和位段信息。未知绑定、三态、多驱动与接口方向不全时保留诊断，不能靠无警告推断完整。
- `raw_digest` 是结构摘要，不覆盖全部源码及配置，不能独立用作跨次缓存依据。两种模式同时绘制时，使用同次完整 IR 的 `--from-ir` 摘要。

<a id="fields"></a>
## 从摘要定位源码

- `top_module` 是本次解析入口。`module_count` 包括模块和接口类型，不能直接当作芯片上的实例数。`scope_count` 是提取连接的作用域数。
- `modules[*].children` 按原始类型统计直接子实例。同类型可能有不同参数或特殊连接。只有一个子实例时，还要检查外层是否改变数据、时序或协议。
- `ports.*.examples` 仅列部分端口。完整列表查原始 IR 或源码。`parameters` 只含参数名，`parameter_values` 列出前端已求值的常量。`?` 表示未知位宽，非打包数组需另查维度。
- `interfaces` 单列接口实例，`interface_ports` 记录接口形参和 modport。JSON 中的 `interface_bindings[作用域][接口实例名]` 按数组下标分别列出端点和成员方向。方向以端口所属模块为准，在模块边界按相反视角连线。接口成员的局部赋值按展开后的实例路径记录，例如 `link[1].valid`。无法定位的跨层引用记录在 `scopes[模块].unresolved_refs` 中。仅在同一作用域、同一接口实例、同一成员上匹配驱动与接收端。
- `complete` 只表示角色成员可解析。单端接口可能接入本地逻辑、宏展开的赋值或跨层通路，需查 RTL 确认另一端。未明确的方向不生成连线。Markdown 合并重复端口诊断，JSON 的 `parse_warnings` 保留明细。
- `connections_summary` 按作用域、模块类型和方向汇总。`boundary` 表示当前模块边界。`signal_count` 是去重线网数，不能用来推算带宽或并行度。连接很多的单元可能是控制器，需核实是否真的转发数据。
- `hints` 提示重复结构、单端接口和可能省略的时钟复位。`parse_warnings` 包含前端警告与结构提取诊断。优先核对重复定义、未解析的方向和多驱动。

若关键阶段只写在 `always` 或 `assign` 中，按[操作追踪方法](abstraction_guide.md#trace)补全。

<a id="troubleshooting"></a>

## 常见解析失败与处理

| 现象 | 处理 |
|---|---|
| `宏未定义` / `Define or directive not defined` | 工程依赖配置宏（如 Vortex 的 `-D VX_CFG_XLEN=32 -D VX_CFG_XLEN_32`）；从构建脚本或配置头文件中确认后用 `-D` 补充。 |
| `缺少头文件` | 用 `-I` 指向 `*.vh` / `*.svh` 所在目录。 |
| 找不到 package | 核对文件列表，确保配置宏先于包定义、包定义先于使用者。 |
| 多个候选顶层 | 根据绘图范围、构建入口和接口指定 `--top`，可选择内部模块。子实例数仅供参考。 |
| 仍无法解析 | 直接精读源码，在交付说明中注明未使用结构摘要。 |
