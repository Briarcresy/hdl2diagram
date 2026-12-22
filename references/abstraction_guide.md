# RTL 抽象、去噪与概念重命名指南（Abstraction Guide）

从 Verilog / SystemVerilog 源码走向出版级架构图，最核心的能力不是“画得全”，而是**有根据地做减法与概念提炼**。直接将 AST 网表 1:1 映射为图形必然产生大量工程噪音；反之，脱离源码随意涂抹又会导致架构失真。

本指南提供清晰的 **Keep / Collapse / Omit / Rename** 四步裁剪准则、源自真实开源 RTL（`TinyRISCV`、`NVDLA`、`Occamy`）的前后蜕变对照表，以及交付前的双向防偏自检清单。

---

## 一、四步裁剪法则（Keep / Collapse / Omit / Rename）

### 1. Keep（保留核心架构骨架）
- **核心计算与处理单元**：ALU、FPU、乘除法器、脉动/MAC 阵列、移位器、编解码器、地址生成与剪枝/排序引擎。
- **关键存储层次**：指令/数据 Cache、ROM / SRAM Banks、寄存器堆（RegFile / CSR File）、承载跨阶段解耦或速率匹配的核心数据 FIFO / Buffer。
- **主控与互联枢纽**：流水线暂停/冲刷控制器、协议主状态机（FSM / Sequencer）、片上总线矩阵（Bus Matrix / Crossbar / Arbiter）。
- **主干数据通路与架构级控制流**：决定系统工作原理的主操作数流、访存读写流、关键配置下发流，以及改变执行流的架构级控制反馈（如分支跳转重定向、流水线 Stall/Hold、中断请求 IRQ、稀疏剪枝索引回传）。

### 2. Collapse & Inline（折叠重复阵列与内联薄包装器）
- **同构重复实例群 -> `×N` 或省略网格**：
  - 由 `generate` 循环或手动重复例化的 `N` 个相同/同构单元（如 8 条向量通道、32 个计算簇、16 个 SRAM Bank），**只画 1 个代表性详图 + `×N` 错位叠放层**，或画成 `Lane 1`、`Lane 2`、`...`、`Lane N` 条带，或画成带省略号的 `R×C` 二维阵列网格。
- **单职责薄包装器（Trivial / Single-Child Wrappers） -> 直接内联吸收**：
  - 仅用于协议信号改名、单级握手打拍、位宽拼拆或内部只包裹了唯一一个实际子模块（如单个 Packer FIFO 或标准原语）的薄壳模块，**直接将其职责合并进该功能块的概念名与副标参数中**，绝不单独画一层空壳套娃框，更不要浪费宝贵的 Zoom-In 放大面板去展开一个里面只有一个盒子的包装器。
- **细碎流水级间寄存器 -> 轻量级分隔带或流箭头**：
  - 单纯在相邻流水级间锁存传递信号的模块（如 `if_id`、`id_ex`），无需画成与 `Decode`、`Execute` 等大的笨重卡片；可画成横跨流水级分界线的细长锁存竖条，或直接隐含在级间宽箭头中。

### 3. Omit（果断省略工程基础设施与胶水线）
- **全局时钟与复位网**：`clk`、`clk_i`、`nvdla_core_clk`、`rst`、`rst_n`、`rst_ni`、`sw_rst_i` 等全局扇出线**一律不在架构图上绘制连线**（除非被测设计本身就是时钟/复位发生器 `Clk/Rst Manager`；若需体现多时钟域/电源域，仿照 OpenTitan 用分区底色与边框编码，而非拉满屏时钟线）。
- **测试台探针与 DFT 胶水信号**：仅服务于仿真结束判定（如跨层级读取寄存器的 `over`、`succ` 指示脚）、断言宏、扫描链（`scan_en`）或 BIST 的引脚一律省略。
- **已由箭头方向隐含的底层握手细线**：当一条数据流通道已经画为带方向的箭头（如 `Operand A (17b)` 或 `TX Stream (32b)`）时，省略底层的 `valid`、`ready`、`*_vz`、`*_lz`、`*_oswt`、`*_biwt`、`*_wen_comp` 等逐拍握手控制细线（除非背压/暂停机制本身是当前图要重点剖析的对象）。

### 4. Rename（概念化重命名——零 RTL 标识符铁律）
图面上的每一个标签都必须经过“从代码标识符到人类架构术语”的翻译：
- **彻底剥离实例前缀/后缀**：删去 `u_*`、`i_*`、`*_inst`、`*_0`、`*_rg` 等例化痕迹；
- **彻底剥离工具/库前缀与端口方向尾缀**：删去 `HLS_*`、`FP17_ADD_mgc_*`、`prim_*`、`_rsci_unreg` 以及 `_i`、`_o`、`_ni`、`_rsc_z`；
- **升级为“直觉功能名 + 关键架构参数”**：例如 `Key SRAM (196KB)`、`RV32IM Core`、`RIB Bus Matrix (4M×6S)`、`TX Byte Select (32b→8b)`。

---

## 二、三大真实开源 RTL 前后蜕变对照表

### 1. TinyRISCV（RISC-V MCU SoC 与三级流水处理器核）

| 源码原始标识符（实例 / 模块 / 线网） | 处置动作 | 渲染在架构图上的规范呈现 | 设计理由 |
|---|---|---|---|
| `u_tinyriscv` (`tinyriscv`) | **Keep + Rename (+ Zoom-In)** | **`RV32IM Core`** | 顶层保留核心地位；右侧/下方放大展示核内三级流水结构，绝不印 `u_tinyriscv` |
| `u_rib` (`rib`) | **Keep + Rename** | **`RIB Bus Matrix`**（副标 `4 Masters × 6 Slaves, 32b`） | 作为 SoC 中心互联脊柱居中排布，让主从模块在两侧短线直连 |
| `u_rom` (`rom`), `u_ram` (`ram`) | **Keep + Rename** | **`Code ROM`**, **`Data RAM`** | 归入 `Memory` 功能区，直连 RIB 从端口 |
| `timer_0`, `uart_0`, `gpio_0`, `spi_0` | **Keep + Rename** | **`Timer`**, **`UART`**, **`GPIO (2-pin)`**, **`SPI`** | 剥离 `_0` 实例后缀，整齐归入 `Peripherals` 分区 |
| `u_jtag_top`, `u_uart_debug` | **Keep + Rename** | **`JTAG Debug (DMI)`**, **`UART Boot Loader`** | 清晰传达两个额外总线主设备（调试器与串口烧录器）的架构职责 |
| `rib_pc_addr_o`, `rib_pc_data_i` (`m1_*`) | **Collapse + Rename** | **`Instr Fetch (32b)`** | 将取指地址发出与指令读回归纳为清晰的取指通道，不暴露 `rib_pc_addr_o` |
| `rib_ex_addr_o`, `rib_ex_data_o/i`, `rib_ex_req_o`, `rib_ex_we_o` (`m0_*`) | **Collapse + Rename** | **`Data Access (32b)`** | 合并 5 根访存读写信号为一条核心访存总线通道 |
| `u_pc_reg`, `u_id`, `u_ex`, `u_regs`, `u_csr_reg`, `u_div`, `u_ctrl`, `u_clint` | **Keep + Rename** | **`PC`**, **`Decode`**, **`Execute (ALU & Branch)`**, **`General RegFile (32×32b)`**, **`CSR File`**, **`Multi-Cycle Divider`**, **`Pipeline Stall/Jump Ctrl`**, **`CLINT`** | 在核内放大视图中按从左到右流水线顺序排布，直观展示取指-译码-执行-写回与控制闭环 |
| `u_if_id`, `u_id_ex` | **Collapse** | 细长级间流水锁存带 **`IF/ID`**、**`ID/EX`**（或隐含于级间通道） | 避免级间寄存器喧宾夺主抢占计算单元视觉比重 |
| `clk`, `rst`, `over`, `succ` | **Omit** | *（图面完全不绘制）* | 全局时钟复位与跨层仿真测试结束探针不属于微架构展示范畴 |

---

### 2. NVDLA `HLS_fp17_add`（Catapult HLS 生成的 17-bit 浮点加法器）

HLS 生成的 Verilog 往往充满机器拼接的超长模块名与细碎握手等待器。阅读源码还原算术本质后，应做如下深度提炼：

| 源码原始标识符（实例 / 模块 / 内部逻辑） | 处置动作 | 渲染在架构图上的规范呈现 | 设计理由 |
|---|---|---|---|
| `HLS_fp17_add` + `HLS_fp17_add_core_inst` | **Inline + Rename** | 画布主体直接聚焦 **`FP17 Add Pipeline (1s + 6e + 10m)`** | 顶层 `HLS_fp17_add` 仅做三路 `oswt` 线网透传，无需画双层套壳或拆左右两个重复面板 |
| `chn_a_rsci_unreg_inst` + `HLS_fp17_add_core_chn_a_rsci` + `chn_a_rsc_z/vz/lz` | **Collapse + Inline** | 左侧输入端口 **`Operand A (FP17, 17b)`**（同理合并 **`Operand B`** 与右侧输出 **`Result (FP17, 17b)`**） | 把 Catapult 生成的 `_rsci`、`_wait_ctrl`、`_wait_dp` 适配器还原为干净的流式输入/输出接口 |
| `HLS_fp17_add_core` 内的解包、指数比较与交换组合逻辑 | **Keep (Extract from RTL) + Rename** | **`Unpack, Operand Swap & Exp Diff`** | 虽未单独例化为子模块，但源码组合逻辑明确执行了大小数交换与指数差计算，是浮点加法第一关键阶段 |
| `FpAdd_6U_10U_a_int_mant_p1_lshift_rg`, `FpAdd_6U_10U_b_int_mant_p1_lshift_rg` (`FP17_ADD_mgc_shift_bl_v4__*`) | **Keep + Collapse + Rename** | **`Mantissa Alignment Shifters`** | 彻底抹去哈希后缀 `__pif1734418`，直指尾数对齐移位本质 |
| `HLS_fp17_add_core` 内的尾数加减组合通路 | **Keep (Extract from RTL)** | 圆圈算子 / 阶段块 **`Signed Mantissa Add / Sub (24b)`** | 补齐对齐移位器与前导符号检测器之间的真实算术核心，使数据流不断链 |
| `leading_sign_23_0_rg` (`FP17_ADD_leading_sign_23_0`) + `FpNormalize_6U_23U_else_lshift_rg` | **Keep + Rename** | **`Leading-Sign Detect (23b)`** + **`Normalization Left Shifter`** | 清晰呈现加减后规格化移位与指数修正双支路 |
| 源码尾部的舍入、溢出与 NaN/Inf 特殊值多路选择逻辑 | **Keep (Extract from RTL)** | **`Rounding, Exception (NaN/Inf) & Pack`** | 完整交代浮点结果收敛与 17-bit 打包输出 |
| `HLS_fp17_add_core_core_fsm_inst` + `HLS_fp17_add_core_staller_inst` | **Collapse + Rename** | **`Pipeline FSM & Stall Control`**（以精简虚线统御流水级） | 将分散的等待控制收敛为一个清爽的顶置/底置控制条 |
| `nvdla_core_clk`, `nvdla_core_rstn`, `chn_*_oswt_unreg_iff`, `core_wten` | **Omit** | *（图面完全不绘制）* | 剔除全局时钟复位及 HLS 机器级内部门控碎线 |

---

### 3. Occamy / OpenTitan `spi_host_core`（Quad-SPI 主机控制器核心）

| 源码原始标识符（实例 / 模块 / 线网） | 处置动作 | 渲染在架构图上的规范呈现 | 设计理由 |
|---|---|---|---|
| `u_select` (`spi_host_byte_select` -> 内含唯一子实例 `u_packer: prim_packer_fifo #(36,9)`) | **Inline + Rename** | **`TX Byte Select`**（副标 `32b+4b BE → 8b Packer FIFO` + FIFO 微图元） | 典型的单子模块薄包装器！直接内联展示其位宽拆包与无效字节丢弃职责，绝不单独拉出空洞的 Zoom-In 框 |
| `u_merge` (`spi_host_byte_merge` -> 内含唯一子实例 `u_packer: prim_packer_fifo #(8,32)`) | **Inline + Rename** | **`RX Byte Merge`**（副标 `8b → 32b Packer FIFO` + FIFO 微图元） | 与发送路径上下对称排布，一眼看懂“发端拆字为字节、收端拼字节为字”的精妙对称设计 |
| `u_shift_reg` (`spi_host_shift_register`) | **Keep + Rename** | **`Serial Shift Register`**（副标 `8b ↔ Single/Dual/Quad SD[3:0]`） | 连接字节流与物理 SPI 引脚的核心串并转换枢纽 |
| `u_fsm` (`spi_host_fsm #(NumCS)`) | **Keep + Rename** | **`SPI Command & Timing FSM`** | 解析主机命令字，统筹采样/移位节拍并直接驱动 `SCK`、`CSB` 与三态输出使能 |
| `tx_data_i[31:0]`, `tx_be_i[3:0]`, `tx_valid_i`, `tx_ready_o` | **Collapse + Rename** | **`TX Word Stream (32b + 4b BE)`** | 折叠四根信号为一条左侧进入的发送数据流 |
| `rx_data_o[31:0]`, `rx_valid_o`, `rx_ready_i` | **Collapse + Rename** | **`RX Word Stream (32b)`** | 折叠三根信号为一条向左返回的接收数据流 |
| `command_i`, `command_valid_i`, `command_ready_o` | **Collapse + Rename** | **`Command Channel`** | 指向 FSM 的主机事务配置通道 |
| `sck_o`, `csb_o[NumCS-1:0]`, `sd_o[3:0]`, `sd_i[3:0]`, `sd_en_o[3:0]` | **Collapse + Rename** | 右侧片外接口 **`Quad-SPI Bus`**（分标 `SCK`, `CSB[NumCS]`, 双向 `SD[3:0]`） | 将拆散的输入、输出与使能还原为工程师熟悉的物理四线/多线 SPI 接口 |
| `clk_i`, `rst_ni`, `sw_rst_i` | **Omit** | *（图面完全不绘制）* | 隐藏全局硬件时钟复位与软件清零广播线 |

---

## 三、突破“唯子模块例化论”：组合逻辑提炼与边界守恒

在真实硬件工程中，模块划分粒度往往取决于编码习惯或综合工具，而非架构概念边界：
- **单大模块内部藏着完整流水线**：例如手写 Verilog 常在单个 `ex.v` 或单个滤波器 `.sv` 文件中用多个 `always` / `assign` 块实现 `Operand MUX -> ALU / Multiplier -> Rounding -> Output Buffer`，没有任何子模块例化。此时**应当根据源码真实逻辑提炼出内部关键计算阶段与算子图元**，而不是只画一个空荡荡的孤立大方框。
- **工具生成网表把一个概念拆成十几个碎模块**：例如 HLS 代码把一个输入握手端口拆成 `_unreg`、`_rsci`、`_wait_ctrl`、`_wait_dp` 四个子模块。此时**应当果断将它们重新聚合成一个概念接口**。

> **架构诚实红线**：提炼内部子阶段的前提是**源码中确实存在对应的寄存器、状态机分支或算术/多路选择表达式**。绝不允许套用教科书通用模板去脑补源码根本没有实现的硬件（例如：给没有分支预测器的单周期/三级流水小核画上 `BTB / Gshare`，或给纯直通总线画上不存在的 `Write Buffer`）。

---

### 从实际配置追踪一次事务

从顶层参数覆盖、宏和 `generate` 分支确认实例数、位宽、容量与旁路。模块定义数不能代表物理单元数。配置未明时注明假设或省略数值，避免把被旁路的单元画成活动级。

沿端口、赋值和选择条件追到真实消费端，再追踪写回、反压与重定向。确认共享资源归属及本地访问是否绕开外部通路。摘要漏边或方向冲突时回查接口、`modport` 和两端源码。仍有疑问时保留已确认的上层边界并说明局限。

**折叠前检查例外**。对重复端口或阵列，比较首项、末项和普通项的连接，特别留意按索引分支的 `generate`。例如只有首端口参与仲裁时，单独画出共享端口，其余直连端口可合并。若细节与主题无关，保留整体接口即可，避免暗示全部端口共用一个仲裁器。

**区分受理和完成**。遇到可挂起多笔事务的接口，分别追踪请求、授权、读响应。若门控只阻止新请求，已受理事务的返回线应绕过它。把默认关闭的功能标记放在对应控制支路旁，别让读者误以为整条数据通路停用。

**精简配置标注**。把编译宏和参数组合翻译成生效的硬件属性。例如两项共同选择 32 位实现的宏，在图上只需标一次 `RV32`。将复现命令留在图外。

## 四、交付前双向防偏自检清单

### A. 防过载自检（Anti-Clutter Checklist）
- [ ] 图面上是否已 **100% 清零** `u_*`、`*_inst`、`*_0`、`*_rg` 等 Verilog 例化名与文件路径？
- [ ] 图面上是否已 **100% 清零** `rib_pc_addr_i`、`chn_a_rsci_oswt` 等带下划线前后缀的裸线网变量名？
- [ ] 全局时钟（`clk*`）、复位（`rst*`）和纯仿真探针是否已彻底省略，没有占据画布连线或冗余统计栏？
- [ ] 仅包裹单一子模块的薄包装器是否已内联吸收，没有制造空洞的“大框套单小框”或无信息量的 Zoom-In？
- [ ] 超过 3 个的同构重复单元是否已折叠为 `×N` 叠放层、`1 … N` 省略序列或二维网格？

### B. 防失真自检（Anti-Misrepresentation Checklist）
- [ ] 图中每一个功能块和算子微图元，是否都能在 RTL 源码中找到对应的模块、状态机或数据通路逻辑支撑（零无中生有）？
- [ ] 主数据流方向（从输入到输出、从取指到执行、从主机到外设）以及请求/返回箭头方向是否与 RTL 端口实际流向严格一致？
- [ ] 标注在图上的所有位宽、容量、通道数与矩阵规模（如 `17b`、`32b`、`4M×6S`、`8b→32b`）是否与源码参数/端口声明精确吻合（未确认的参数宁可不标，绝不乱猜）？
- [ ] 影响架构行为的关键控制或特殊通路（如多周期除法器旁路、SPI 命令控制流、流水线暂停反馈）是否得到了恰当体现而未被误删？
