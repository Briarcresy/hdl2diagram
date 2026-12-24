# HDL 解析、结构摘要与完整 IR

展示图可用[结构摘要](#fields)定位关键源码。设计图需要[完整 IR](#full)还原每个实例的绑定。遇到报错先查[配置排查表](#troubleshooting)。

前端选择和编译选项见[多 HDL 分析](hdl_frontends.md#backends)。

<a id="fields"></a>
## 从结构摘要定位源码

先读 Markdown 概览，需要详细字段时看 JSON。摘要按类型汇总，不能独立证明执行顺序和逐实例接线。

| 摘要中的线索 | 回到 RTL 核对什么 | 对展示图的影响 |
|---|---|---|
| `top_module`、`module_count`、`scope_count` | 顶层是否符合任务，层级内有哪些模块和接口定义 | 定义数和作用域数都不能当作硬件实例数。 |
| `modules[*].children` | 按原始类型统计的直接子实例是否采用相同参数、连接与使能条件 | 等价项可[合并并标出数量](../organization/patterns.md#repeat)。只有一个子实例时也要检查外层是否改变数据、时序或协议。 |
| `ports.*.examples`、`parameters`、`parameter_values` | 端口只列样本。区分参数名和求值结果，核对数组维度、通道切片和有效位段 | 分清总位宽和每路位宽。未知宽度标为 `?`，不可猜测。 |
| `connections_summary` | 在同一作用域内按类型和方向查数据来源。`boundary` 表示当前模块边界，`signal_count` 为去重线网数 | 连接多的单元可能只分发控制。确认它实际转发数据后，再考虑将其放在互联中心。信号数不能推算带宽。 |
| `hints`、`parse_warnings` | 检查重复结构、单端接口、时钟复位提示，优先查重复定义、未解析的方向和多驱动 | 提示用于查源码。若摘要漏掉了表达式或过程内部的连接，按[操作追踪方法](../organization/abstraction.md#trace)补全。 |

### 示例：实例数量与有效配置

以默认配置的 `axis_switch` 为例，摘要列出 8 个 `axis_register` 实例。查顶层参数传递和子模块的 `generate` 分支可见，4 路输入的 `REG_TYPE=0` 直接旁路，4 路输出的 `REG_TYPE=2` 使用滑移缓冲。图中只在输出侧画这 4 个缓冲。输入数据端口共 32 位，对应 **4 路各 8 位**。继续查选择和授权条件，才能确定[仲裁与反压路径](../visualization/routing.md#topologies)。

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
| 仍无法解析 | 展示图可直接精读源码，说明未使用摘要及未确认项。设计图按[异常处理](../design_mode.md#verification)限定可核实范围。 |

<a id="query"></a>
## 按需查询 Hardware IR

使用解析阶段的完整 JSON。先看摘要，再按实例路径缩小范围。命令只读文件，向标准输出写 JSON。

```sh
python3 "$S/cli.py" analysis query hardware.json --summary
python3 "$S/cli.py" analysis query hardware.json --scope 'top.lane[0]'
python3 "$S/cli.py" analysis query hardware.json --instances PE --scope top.core
python3 "$S/cli.py" analysis query hardware.json --connections top.core --limit 10
python3 "$S/cli.py" analysis query hardware.json --trace result --scope top.core
```

`S` 指向技能的 scripts 目录。单独指定作用域只列直接子实例，按类型检索则遍历该子树，匹配原始或特化类型。默认返回 20 项，上限 200，用 `--offset` 接续 `next_offset`，为 null 时结束。静态 2.0 仅提供顶层概要。

追线只精确匹配当前作用域的线网名，沿用解析器给出的端点与方向，不跨表达式、寄存器或子模块推导。空列表不能证明没有连接。多驱动、未解析的接口和未知绑定须回查诊断及源码。
