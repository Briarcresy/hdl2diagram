# 轻量级结构摘要参考（`parse_verilog.py --brief`）

在架构绘图工作流中，`scripts/parse_verilog.py` 是一个**可选的快速结构摸底工具**。面对多文件或陌生 Verilog / SystemVerilog 工程时，它能快速提取模块层级、按类型归并的子模块计数、粗粒度连接概览与位宽线索，帮助你建立全局视角，并锁定需要重点精读的源文件。

> **轻量导航定位**：`--brief` 摘要仅作为前期架构摸底的导航图，不限定后续绘图图元，也不要求图面连线与静态解析结果逐条对应。最终架构图的抽象粒度、版面布局与视觉表达，完全由你在精读 RTL 源码后自主决定。

---

## 一、命令行接口（CLI Contract）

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
| `--brief` | **推荐开启**：按模块类型汇总端口、子模块计数、连接概览与抽象提示（默认输出至标准输出） |
| `--format json\|md` | `--brief` 概览输出格式：`md` 生成易读的 Markdown 摘要；`json`（默认）生成结构化 JSON 摘要 |
| `-o OUT` | 将输出写入指定路径 `OUT`；`--brief` 模式下省略 `-o` 时直接输出至标准输出（stdout） |

### 常用调用示例

```sh
# 快速浏览 SoC 工程的 Markdown 架构摸底摘要
python3 "$SKILL_DIR/scripts/parse_verilog.py" --top tinyriscv_soc_top --brief --format md path/to/tinyriscv/rtl

# 带头文件目录解析 SystemVerilog 子系统并输出 JSON 摘要
python3 "$SKILL_DIR/scripts/parse_verilog.py" --top spi_host_core -I path/to/occamy/include --brief --format json path/to/occamy
```

---

## 二、`--brief` 结构化摘要组成与解读方法

开启 `--brief` 后，解析器会自动按模块类型归并重复实例与同组线网。在 `--format json` 模式下，摘要包含如下顶层结构（`--format md` 为对应的可读排版）：

```json
{
  "top_module": "spi_host_core",
  "module_count": 7,
  "scope_count": 3,
  "parse_warnings": [],
  "modules": {
    "spi_host_core": {
      "type": "spi_host_core",
      "ports": {
        "input": { "count": 11, "examples": { "tx_data_i": 32, "tx_be_i": 4, "sd_i": 4, "clk_i": 1 } },
        "output": { "count": 11, "examples": { "rx_data_o": 32, "sd_o": 4, "sd_en_o": 4, "command_ready_o": 1 } }
      },
      "parameters": ["NumCS"],
      "children": {
        "spi_host_byte_merge": 1,
        "spi_host_byte_select": 1,
        "spi_host_shift_register": 1,
        "spi_host_fsm": 1
      }
    }
  },
  "connections_summary": {
    "spi_host_core": [
      {
        "from": "boundary",
        "to": "spi_host_byte_select",
        "direction": "directed",
        "signal_count": 6,
        "examples": { "tx_data_i": 32, "tx_be_i": 4, "tx_valid_i": 1 }
      }
    ]
  },
  "hints": [
    "可能省略的时钟/复位信号：clk_i, rst_ni, sw_rst_i"
  ]
}
```

### 如何将摘要字段转化为架构图设计决策

1. **`top_module`、`module_count`、`scope_count` 与 `modules[*].children`（层级与实例归并计数）**
   - 观察每个模块下的 `children` 字典（`{子模块类型: 实例数量}`）：
     - 例化数为 `1` 的核心子模块通常是主控制器、片上互联或关键计算阶段；
     - 例化数较大的同构子模块（如 `×8`、`×32`）提示可采用 `×N` 错位叠放层、`Lane 1 … N` 省略条带或二维阵列网格；
     - 若某个中间模块（如 `spi_host_byte_merge`）的 `children` 仅包含单一底层原语（`"prim_packer_fifo": 1`），它大概率是**单职责薄包装器**，按 [RTL 抽象与去噪指南](abstraction_guide.md) 直接内联吸收即可，无需单独开设放大面板。

2. **`modules[*].ports` 与 `parameters`（边界规格与可配置参数）**
   - `parameters` 只列名称，`parameter_values` 仅列前端已求值的常量。结合实例覆盖和 `ports.*.examples` 确认位宽。`?` 表示未知，非打包数组需另查维度。
   - `interfaces` 单列接口实例，不计入 `children`。`interface_ports` 记录接口形参和 modport。JSON 中的 `interface_bindings[作用域][接口实例名]` 按数组下标分别列出端点和成员方向。方向以端口所属模块为准，在模块边界按相反视角连线。仅在同一作用域、同一接口实例、同一成员上匹配驱动与接收端。
   - `complete` 只表示角色成员可解析。单端接口可能接入本地逻辑、宏展开的赋值或跨层通路，需查 RTL 确认另一端。未明确的方向不生成连线。Markdown 合并重复端口诊断，JSON 的 `parse_warnings` 保留明细。

3. **`connections_summary`（作用域内粗粒度连接概览）**
   - 按作用域汇总子模块类型之间及与外部边界（`boundary`）之间的有向/双向连接信号数（`signal_count`）与代表性线网位宽（`examples`）。
   - 连接度最高、同时与多个模块双向交互的节点（如连接 4 个主通道与 6 个从设备的 `rib`）即是系统的**中心互联脊柱**，应置于画布核心轴线位置。

4. **`hints` 与 `parse_warnings`（自动化抽象线索与编译诊断）**
   - `hints` 会主动提示高重复度可折叠子模块阵列，以及候选可省略的全局时钟/复位信号（如 `clk_i`、`rst_ni`、`sw_rst_i`）。
   - `parse_warnings` 包含 Verilator 输出的警告和结构提取警告。重点核对重复定义和跳过的连接。缺宏、缺头文件等致命错误会直接终止解析。

---

## 三、结合 RTL 源码精读补齐微架构全貌

静态结构摘要仅统计**跨模块例化边界（Module Instantiation Boundaries）**，因此拿到 `--brief` 概览后，仍须继续精读关键源码文件以补齐以下三类核心信息：

- **单文件模块内部的算术与控制子阶段**：例如浮点加法器内部的解包、指数比较、有符号尾数加减与舍入打包，或处理器执行级内部的 ALU、分支判断与前推多路选择器，往往全部写在单个 `module` 的 `always` / `assign` 逻辑中而未拆分子模块。唯有精读源码，才能将这些真实计算阶段准确画成内部功能块或算子微图元。
- **执行因果与阶段顺序**：通过阅读 FSM 状态转移条件与控制信号语义，排准流水级从左到右（或带圈编号 `(1)`–`(N)` 故事线）的先后次序。
- **从代码变量名到领域概念名的语义提炼**：结合源码注释、结构体/包定义（如 `spi_host_cmd_pkg`）与参数赋值，将晦涩的代码标识符转化为地道、简洁的英文架构术语。

---

<a id="troubleshooting"></a>

## 四、常见解析失败与处理

| 现象 | 处理 |
|---|---|
| `宏未定义` / `Define or directive not defined` | 工程依赖配置宏（如 Vortex 的 `-D VX_CFG_XLEN=32 -D VX_CFG_XLEN_32`）；从构建脚本或配置头文件中确认后用 `-D` 补充。 |
| `缺少头文件` | 用 `-I` 指向 `*.vh` / `*.svh` 所在目录。 |
| 找不到 package | 核对文件列表，确保配置宏先于包定义、包定义先于使用者。 |
| 多个候选顶层 | 根据绘图范围、构建入口和接口指定 `--top`，可选择内部模块。子实例数仅供参考。 |
| 仍无法解析 | 不必强求：改为直接精读源码，在交付说明中注明未使用结构摘要。 |
