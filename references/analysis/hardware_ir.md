# Hardware IR、摘要与局部查询

绘制架构图可先用 [Hardware Summary](#fields) 定位关键源码，核对实例绑定时查阅 [Hardware IR v2.1](#full)，遇到编译报错先看[常见排查](#troubleshooting)。

前端选择与编译参数见[多 HDL 解析后端](hdl_frontends.md#backends)。

<a id="fields"></a>
## 从 Hardware Summary 定位源码

先看 Markdown 概览，需要明细字段再看 JSON。摘要按模块类型汇总，不能独立证明执行顺序或逐实例连线。

| 摘要线索 | 回到 RTL 核对什么 | 对架构图的影响 |
|---|---|---|
| `top_module`、`module_count`、`scope_count` | 顶层是否符合任务，层级内有哪些模块与 interface 定义 | 定义数与 scope 数都不等于硬件实例数 |
| `modules[*].children` | 同类型直接子实例是否采用相同参数、连线与使能条件 | 等价项可[合并并标出数量](../architecture/patterns.md#repeat)；单子实例 wrapper 也要确认外层是否改变数据、时序或协议 |
| `ports.*.examples`、`parameters`、`parameter_values` | 端口仅列样本；区分参数名与求值结果，核对数组维度、通道切片与有效位段 | 区分总位宽与单路位宽；未知位宽标 `?`，不得猜测 |
| `connections_summary` | 同 scope 内按类型和方向查数据来源；`boundary` 表示当前模块边界，`signal_count` 为去重 net 数 | 连接最多的模块可能只分发控制；确认它实际转发数据后再考虑放在互联中心；信号数不代表带宽 |
| `hints`、`parse_warnings` | 关注重复结构、单端 interface、clock/reset 提示；优先查重定义、未解析方向与 multi-driver | 仅作源码定位线索；若摘要漏掉表达式或过程内连接，按[操作追踪](../architecture/abstraction.md#trace)补全 |

### 示例：实例数量与有效配置

以默认配置的 `axis_switch` 为例：摘要列出 8 个 `axis_register` 实例，但回查顶层参数与子模块 `generate` 分支可知，4 路输入端 `REG_TYPE=0` 为直通 bypass，仅 4 路输出端 `REG_TYPE=2` 例化了 skid buffer。因此图中只在输出侧画这 4 个缓冲。输入数据端口共 32 bit，对应 **4 路各 8 bit**；再继续核对选择与 grant 条件，才能确定[仲裁与 backpressure 路径](../visualization/routing.md#topologies)。

### Interface 成员与方向

- `interfaces` 列出 interface 实例，`interface_ports` 记录形参与 modport；JSON 摘要的 `interface_bindings[scope][if_inst]` 按数组下标给出端点与成员方向。方向以端口所属模块为准（例如模块的 input 端口在模块内部视图中是信号源）。
- 只匹配同 scope、同 interface 实例的同一成员。遇到单端 interface 时，检查本地赋值、条件编译与跨层映射。`complete` 仅表示成员角色可解析，方向仍不明时不得推断连线。Markdown 会折叠重复端口诊断，查看明细请读 JSON 的 `parse_warnings`。

<a id="full"></a>
## Hardware IR v2.1

省略 `--brief` 并用 `-o` 指定输出路径。顶层 `top_module` 与 `config` 记录入口、显式宏和 include 目录；`source_files` 与 `source` 以公共源目录为基准（后端无映射时位置可能为空）。

`raw_digest` 只覆盖结构字段，不覆盖全部源码与配置，**禁止**据此复用其他批次的解析结果。

### 从实例定位声明

- `modules` 按 elaborated 定义索引。实例的 `instance_name` 含 `generate` 块与下标，`module_type` 指向特化定义，`orig_module_type` 为原始类型名。统计规模必须沿实例树递归，不能把定义数当作实例数。
- `ports` 与 `interface_ports` 给出声明；`instances[].pins` 记录端口实际绑定，区分 `net`、`expr`、`const`、`unconnected`、`unknown`。`raw_expr` 按展开语义重建，常量格式与操作数顺序可能与源码不同；`bits(x)` 表示按扁平位偏移访问多维 packed vector。

### 从局部逻辑核对 net

- `scopes` 包含叶模块，`nets` 记录位宽与范围。interface 成员的局部赋值按展开实例路径记录（如 `link[1].valid`），无法定位的跨层引用记在 `scopes[module].unresolved_refs`。
- unpacked array 的 `width_bits` 为空：按声明顺序读 `unpacked_dims`，再结合 `element_bits` 与 `element_range` 确认单元素位宽与位段。
- `assigns` 保留简单别名、表达式、常量及局部过程块的读写集合；过程块内的 `write_targets` 按 net 列出写入位置。过程内各输入输出未必两两相关，具体条件与周期延迟须回源码核实。
- `edges` 只汇总可确认的直连与简单别名；把表达式的 `refs` 当作直连会丢失运算与位段语义。未知绑定、tristate、multi-driver 与不完整 interface 方向均保留诊断，无警告不能直接推断完整。

### Clock 与 Reset 识别依据

- 时序过程的 `event_roles` 记录可识别的边沿用途：单边沿按 `clock` 处理；双边沿对应不同信号时，若最外层 `if` 只检查其一，则判为异步 `reset`，另一信号判为 `clock`。普通 enable 条件不能单独证明 reset 用途。
- 单比特 net 可带 `signal_role`（`clock`、`reset`，证据冲突时为 `single`）；`role_strength=2` 表示基于过程块，`1` 表示基于命名。用途沿直连赋值、简单反相及子模块直连端口向上传递，不合并 net。字段缺失时仅按名称辅助判断。

<a id="troubleshooting"></a>
## 常见解析失败与排查

| 现象 | 处理方式 |
|---|---|
| `宏未定义` / `Define or directive not defined` | 工程依赖配置宏（如 Vortex 的 `-D VX_CFG_XLEN=32 -D VX_CFG_XLEN_32`）；从构建脚本或配置头文件确认后用 `-D` 补全 |
| `缺少头文件` | 用 `-I` 指向 `*.vh` / `*.svh` 所在目录 |
| 找不到 `package` | 核对 filelist 顺序：配置宏先于 package 定义，package 定义先于使用方 |
| 多个候选顶层 | 按绘图范围、构建入口和接口显式指定 `--top`（可选内部模块）；子实例数仅供参考 |
| 仍无法解析 | 架构图可直接精读源码，交付时注明未使用 Hardware IR 及未确认项 |

<a id="query"></a>
## 按需查询 Hardware IR

针对完整 `hardware.json` 按实例路径缩小范围，命令只读文件并向 stdout 输出 JSON：

```sh
python3 "$S/cli.py" analysis query hardware.json --summary
python3 "$S/cli.py" analysis query hardware.json --scope 'top.lane[0]'
python3 "$S/cli.py" analysis query hardware.json --instances PE --scope top.core
python3 "$S/cli.py" analysis query hardware.json --connections top.core --limit 10
python3 "$S/cli.py" analysis query hardware.json --trace result --scope top.core
```

- `S` 指向 `SKILL_DIR/scripts`。
- 仅指定 `--scope` 只列直接子实例；配合 `--instances` 则遍历该子树，匹配原始或特化类型。默认返回 20 项（上限 200），用 `--offset` 接续 `next_offset` 直到 `null`。静态 v2.0 仅支持 `--summary`。
- `--trace` 仅精确匹配当前 scope 的 net 名，沿用解析器的端点与方向，不跨表达式、寄存器或子模块推导。空结果不代表无连接；multi-driver、未解析 interface 与未知绑定须回查诊断及源码。
