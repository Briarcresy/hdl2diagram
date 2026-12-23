# RTL 抽象、去噪与概念重命名指南（Abstraction Guide）

<a id="scope"></a>
## 按设计规模决定展开深度

先看硬件有多少层、哪些资源共享、主通路在哪里分流和汇合。根据实际结构决定展开层数和画布大小，别只看源码行数或例化数量。同一个 FIFO 在系统总览里可能只需标出深度和位宽，单独成图时则要画清数据如何入队和出队。

- **小型模块展开到内部微结构**。画基础算子、FIFO、仲裁器或简单的 UART、SPI、I²C 接口时，按需画出 RTL 中实际存在的寄存器槽位、移位链、MUX 和关键算子。在控制单元内标出关键状态转移，沿通路画清握手与反压。结构交代清楚后即可收紧画布。
- **中型核或子系统展开到功能单元和核心数据通路**。画加密核、DMA、控制器或轻量处理器核时，沿主数据通路标出关键状态和缓冲区，画清各支路在哪里分流、汇合。将零散的胶水逻辑和薄包装器并入所属单元。
- **大型或多层系统先画总览**。画完整的多级处理器核、SoC、GPU 或大型加速器时，先标明系统边界、主要子系统和共享互联，重复阵列用代表单元和实际倍数（`×N`）表示。若总览不足以解释核心机制，再选最关键的 1–2 个子系统[局部放大](design_patterns.md#zoom-plan)，避免在一张图里铺开所有底层细节。

## 架构图的内容边界

只画硬件结构、层级归属、关键配置以及数据与控制通路。位宽、容量、并行度等参数就近标在模块、端口或组头旁。仅当多种工作模式的并行维度用符号表示，且无法就近标清时，才考虑用极简参数表对照各模式的并行度。

顺着一条数据流核查源码，只是为了把连线画准。图中不放示例数据、测试激励或时序波形图；控制条件用分支箭头旁的短标签表达，不附行为真值表、决策表、伪代码、成段规则说明或教学讲解，也不在图底重复图注。留白处直接空着或收紧画布即可，无需硬凑内容。

---

## 一、四步裁剪法则（Keep / Collapse / Omit / Rename）

### 1. Keep（保留核心架构骨架）
- **核心计算与处理单元**：ALU、FPU、乘除法器、脉动/MAC 阵列、移位器、编解码器、地址生成及剪枝/排序引擎。
- **关键存储层次**：指令/数据 Cache、ROM / SRAM Banks、寄存器堆（RegFile / CSR File），以及承担跨阶段解耦或速率匹配的核心数据 FIFO / Buffer。
- **主控与互联枢纽**：流水线暂停/冲刷控制器、协议主状态机（FSM / Sequencer）、片上总线矩阵（Bus Matrix / Crossbar / Arbiter）。
- **主干数据通路与架构级控制流**：决定系统工作原理的主操作数流、访存读写流、关键配置下发流，以及改变执行流的架构级控制反馈（如分支跳转重定向、流水线 Stall/Hold、中断请求 IRQ、稀疏剪枝索引回传）。

### 2. Collapse & Inline（折叠重复阵列与内联薄包装器）
- **同构重复实例群 -> `×N` 或省略网格**：
  - 对由 `generate` 循环或手动重复例化的 `N` 个相同/同构单元（如 8 条向量通道、32 个计算簇、16 个 SRAM Bank），**仅绘制 1 个代表性详图并配 `×N` 错位叠放层**，或画成 `Lane 1`、`Lane 2`、`...`、`Lane N` 条带，或以带省略号的 `R×C` 二维阵列网格表示。
- **单职责薄包装器（Trivial / Single-Child Wrappers） -> 直接内联吸收**：
  - 仅做协议信号改名、单级握手打拍、位宽拼拆，或内部只包裹了唯一实际子模块（如单个 Packer FIFO 或标准原语）的薄壳模块，**直接将其职责融入该功能块的概念名与副标参数中**，绝不单独绘制空壳套娃框，更不要占用宝贵的 Zoom-In 放大面板去展开仅含单一子块的包装器。
- **细碎流水级间寄存器 -> 轻量级分隔带或流箭头**：
  - 仅用于在相邻流水级间锁存传递信号的模块（如 `if_id`、`id_ex`），无需画成与 `Decode`、`Execute` 等大的笨重卡片；可绘为横跨流水级分界线的细长锁存竖条，或直接隐含在级间宽箭头中。

### 3. Omit（果断省略工程基础设施与胶水线）
- **全局时钟与复位网**：`clk`、`clk_i`、`nvdla_core_clk`、`rst`、`rst_n`、`rst_ni`、`sw_rst_i` 等全局扇出线**一律不在架构图上绘制连线**（除非被测设计本身就是时钟/复位发生器 `Clk/Rst Manager`；若需体现多时钟域或电源域，可参考 OpenTitan 以分区底色与边框编码，而非在画布中遍布时钟连线）。
- **测试台探针与 DFT 胶水信号**：仅用于仿真结束判定（如跨层级读取寄存器的 `over`、`succ` 指示脚）、断言宏、扫描链（`scan_en`）或 BIST 的引脚一律省略。
- **重复的握手连线**：总览中将逐拍握手信号并入所属数据通道。展开微结构时，保留决定数据能否接收、推进或暂停的握手与反压路径。

### 4. Rename（概念化重命名——零 RTL 标识符铁律）
图面上的每一个标签都须完成“从代码标识符到硬件架构术语”的转换：
- **彻底剥离实例前缀/后缀**：删去 `u_*`、`i_*`、`*_inst`、`*_0`、`*_rg` 等例化痕迹；
- **彻底剥离工具/库前缀与端口方向尾缀**：删去 `HLS_*`、`FP17_ADD_mgc_*`、`prim_*`、`_rsci_unreg` 以及 `_i`、`_o`、`_ni`、`_rsc_z`；
- **升级为“直觉功能名 + 关键架构参数”**：例如 `Key SRAM (196KB)`、`RV32IM Core`、`RIB Bus Matrix (4M×6S)`、`TX Byte Select (32b→8b)`。

### 5. SpinalHDL / Chisel 源码专项抽象要点
面对 `.scala` 生成器型硬件工程（含混合 Verilog `BlackBox`）时，额外遵循四条准则：
- **流式 Bundle 折叠**：将 SpinalHDL 的 `Stream` / `Flow` 与 Chisel 的 `Decoupled` / `Valid` 统一抽象为单向实线流箭头，不展开内部 `valid/ready/payload` 细线。
- **生成器阵列压缩**：将 `List.tabulate(R, C)`、`(0 until N).map`、`Seq.fill(N)`、`Vec.fill(N)` 等同构阵列折叠为 `R×C` 网格或 `×N` 叠片，并核对顶层 `Gen extends App` 中的真实默认参数（如 `TileNum=16, PENum=4`）。
- **剥离生成器与仿真脚手架**：忽略 `object *Gen extends App`、`noIoPrefix()`、`simPublic()`、测试台目录（`Testing/`、`Test*.scala`、`*Sim.scala`）与黄金参考模型，仅绘制真实硬件结构。
- **穿透 BlackBox**：遇到 `extends BlackBox` 且调用 `addRTLPath(...)` / `addResource(...)` 时，结合对应 `.v` 源码还原其内部算术或存储机制，不把关键计算单元画成空壳黑盒。

---

## 二、三大真实开源 RTL 抽象对照表

### 1. TinyRISCV（RISC-V MCU SoC 与三级流水处理器核）

| 源码原始标识符（实例 / 模块 / 线网） | 处置动作 | 架构图规范呈现 | 设计理由 |
|---|---|---|---|
| `u_tinyriscv` (`tinyriscv`) | **Keep + Rename (+ Zoom-In)** | **`RV32IM Core`** | 顶层保留核心地位；右侧/下方放大展示核内三级流水结构，绝不保留 `u_tinyriscv` |
| `u_rib` (`rib`) | **Keep + Rename** | **`RIB Bus Matrix`**（副标 `4 Masters × 6 Slaves, 32b`） | 作为 SoC 中心互联脊柱居中排布，令主从模块在两侧短线直连 |
| `u_rom` (`rom`), `u_ram` (`ram`) | **Keep + Rename** | **`Code ROM`**, **`Data RAM`** | 归入 `Memory` 功能区，直连 RIB 从端口 |
| `timer_0`, `uart_0`, `gpio_0`, `spi_0` | **Keep + Rename** | **`Timer`**, **`UART`**, **`GPIO (2-pin)`**, **`SPI`** | 剥离 `_0` 实例后缀，整齐归入 `Peripherals` 分区 |
| `u_jtag_top`, `u_uart_debug` | **Keep + Rename** | **`JTAG Debug (DMI)`**, **`UART Boot Loader`** | 明确传达调试器与串口烧录器这两个额外总线主设备的架构职责 |
| `rib_pc_addr_o`, `rib_pc_data_i` (`m1_*`) | **Collapse + Rename** | **`Instr Fetch (32b)`** | 将取指地址发出与指令读回归纳为清晰的取指通道，不暴露 `rib_pc_addr_o` |
| `rib_ex_addr_o`, `rib_ex_data_o/i`, `rib_ex_req_o`, `rib_ex_we_o` (`m0_*`) | **Collapse + Rename** | **`Data Access (32b)`** | 合并 5 根访存读写信号为一条核心访存总线通道 |
| `u_pc_reg`, `u_id`, `u_ex`, `u_regs`, `u_csr_reg`, `u_div`, `u_ctrl`, `u_clint` | **Keep + Rename** | **`PC`**, **`Decode`**, **`Execute (ALU & Branch)`**, **`General RegFile (32×32b)`**, **`CSR File`**, **`Multi-Cycle Divider`**, **`Pipeline Stall/Jump Ctrl`**, **`CLINT`** | 在核内放大视图中按从左到右流水线顺序排布，直观展示取指-译码-执行-写回与控制闭环 |
| `u_if_id`, `u_id_ex` | **Collapse** | 细长级间流水锁存带 **`IF/ID`**、**`ID/EX`**（或隐含于级间通道） | 避免级间寄存器喧宾夺主，抢占计算单元的视觉比重 |
| `clk`, `rst`, `over`, `succ` | **Omit** | *（图面完全不绘制）* | 全局时钟复位与跨层仿真结束探针不属于微架构展示范畴 |

---

### 2. NVDLA `HLS_fp17_add`（Catapult HLS 生成的 17-bit 浮点加法器）

HLS 生成的 Verilog 往往充斥着机器拼接的长模块名与细碎握手等待器。读懂源码还原算术本质后，应作如下深度提炼：

| 源码原始标识符（实例 / 模块 / 内部逻辑） | 处置动作 | 架构图规范呈现 | 设计理由 |
|---|---|---|---|
| `HLS_fp17_add` + `HLS_fp17_add_core_inst` | **Inline + Rename** | 画布主体直接聚焦 **`FP17 Add Pipeline (1s + 6e + 10m)`** | 顶层 `HLS_fp17_add` 仅做三路 `oswt` 线网透传，无需画双层套壳或拆成左右两个重复面板 |
| `chn_a_rsci_unreg_inst` + `HLS_fp17_add_core_chn_a_rsci` + `chn_a_rsc_z/vz/lz` | **Collapse + Inline** | 左侧输入端口 **`Operand A (FP17, 17b)`**（同理合并 **`Operand B`** 与右侧输出 **`Result (FP17, 17b)`**） | 将 Catapult 生成的 `_rsci`、`_wait_ctrl`、`_wait_dp` 适配器还原为简洁的流式输入/输出接口 |
| `HLS_fp17_add_core` 内的解包、指数比较与交换组合逻辑 | **Keep (Extract from RTL) + Rename** | **`Unpack, Operand Swap & Exp Diff`** | 虽未单独例化为子模块，但源码组合逻辑明确执行了大小数交换与指数差计算，是浮点加法首个关键阶段 |
| `FpAdd_6U_10U_a_int_mant_p1_lshift_rg`, `FpAdd_6U_10U_b_int_mant_p1_lshift_rg` (`FP17_ADD_mgc_shift_bl_v4__*`) | **Keep + Collapse + Rename** | **`Mantissa Alignment Shifters`** | 彻底抹去哈希后缀 `__pif1734418`，直指尾数对齐移位本质 |
| `HLS_fp17_add_core` 内的尾数加减组合通路 | **Keep (Extract from RTL)** | 圆圈算子 / 阶段块 **`Signed Mantissa Add / Sub (24b)`** | 补齐对齐移位器与前导符号检测器之间的真实算术核心，使数据流不断链 |
| `leading_sign_23_0_rg` (`FP17_ADD_leading_sign_23_0`) + `FpNormalize_6U_23U_else_lshift_rg` | **Keep + Rename** | **`Leading-Sign Detect (23b)`** + **`Normalization Left Shifter`** | 清晰呈现加减后的规格化移位与指数修正双支路 |
| 源码尾部的舍入、溢出与 NaN/Inf 特殊值多路选择逻辑 | **Keep (Extract from RTL)** | **`Rounding, Exception (NaN/Inf) & Pack`** | 完整交代浮点结果收敛与 17-bit 打包输出 |
| `HLS_fp17_add_core_core_fsm_inst` + `HLS_fp17_add_core_staller_inst` | **Collapse + Rename** | **`Pipeline FSM & Stall Control`**（以精简虚线统御流水级） | 将分散的等待控制收敛为清爽的顶置或底置控制条 |
| `nvdla_core_clk`, `nvdla_core_rstn`, `chn_*_oswt_unreg_iff`, `core_wten` | **Omit** | *（图面完全不绘制）* | 剔除全局时钟复位及 HLS 机器级内部门控碎线 |

---

### 3. Occamy / OpenTitan `spi_host_core`（Quad-SPI 主机控制器核心）

| 源码原始标识符（实例 / 模块 / 线网） | 处置动作 | 架构图规范呈现 | 设计理由 |
|---|---|---|---|
| `u_select` (`spi_host_byte_select` -> 内含唯一子实例 `u_packer: prim_packer_fifo #(36,9)`) | **Inline + Rename** | **`TX Byte Select`**（副标 `32b+4b BE → 8b Packer FIFO` + FIFO 微图元） | 典型的单子模块薄包装器；直接内联展示其位宽拆包与无效字节丢弃职责，绝不单独拉出空洞的 Zoom-In 框 |
| `u_merge` (`spi_host_byte_merge` -> 内含唯一子实例 `u_packer: prim_packer_fifo #(8,32)`) | **Inline + Rename** | **`RX Byte Merge`**（副标 `8b → 32b Packer FIFO` + FIFO 微图元） | 与发送路径上下对称排布，一眼看清“发端拆字为字节、收端拼字节为字”的对称设计 |
| `u_shift_reg` (`spi_host_shift_register`) | **Keep + Rename** | **`Serial Shift Register`**（副标 `8b ↔ Single/Dual/Quad SD[3:0]`） | 连接字节流与物理 SPI 引脚的核心串并转换枢纽 |
| `u_fsm` (`spi_host_fsm #(NumCS)`) | **Keep + Rename** | **`SPI Command & Timing FSM`** | 解析主机命令字，统筹采样/移位节拍，并直接驱动 `SCK`、`CSB` 与三态输出使能 |
| `tx_data_i[31:0]`, `tx_be_i[3:0]`, `tx_valid_i`, `tx_ready_o` | **Collapse + Rename** | **`TX Word Stream (32b + 4b BE)`** | 折叠四根信号为一条左侧进入的发送数据流 |
| `rx_data_o[31:0]`, `rx_valid_o`, `rx_ready_i` | **Collapse + Rename** | **`RX Word Stream (32b)`** | 折叠三根信号为一条向左返回的接收数据流 |
| `command_i`, `command_valid_i`, `command_ready_o` | **Collapse + Rename** | **`Command Channel`** | 指向 FSM 的主机命令通道 |
| `sck_o`, `csb_o[NumCS-1:0]`, `sd_o[3:0]`, `sd_i[3:0]`, `sd_en_o[3:0]` | **Collapse + Rename** | 右侧片外接口 **`Quad-SPI Bus`**（分标 `SCK`, `CSB[NumCS]`, 双向 `SD[3:0]`） | 将拆散的输入、输出与使能还原为工程师熟悉的物理四线/多线 SPI 接口 |
| `clk_i`, `rst_ni`, `sw_rst_i` | **Omit** | *（图面完全不绘制）* | 隐藏全局硬件时钟复位与软件清零广播线 |

---

## 三、突破“唯子模块例化论”：组合逻辑提炼与边界守恒

在真实硬件工程中，模块划分粒度往往受编码习惯或综合工具影响，而非严格对应架构概念边界：
- **单一大型模块内含完整流水线**：例如手写 Verilog 常在单个 `ex.v` 或单个滤波器 `.sv` 文件中，通过多个 `always` / `assign` 块实现 `Operand MUX -> ALU / Multiplier -> Rounding -> Output Buffer`，却没有任何子模块例化。此时**应依据源码真实逻辑提炼出内部关键计算阶段与算子图元**，而非只画一个空洞的孤立大方框。
- **工具生成网表把一个概念拆成十余个碎模块**：例如 HLS 代码会把一个输入握手端口拆成 `_unreg`、`_rsci`、`_wait_ctrl`、`_wait_dp` 四个子模块。此时**应果断将其重新聚合为一个概念接口**。

> **架构诚实红线**：提炼内部子阶段的前提是**源码中确实存在对应的寄存器、状态机分支或算术/多路选择表达式**。严禁套用教科书通用模板，凭空补画源码中并未实现的硬件（例如：给没有分支预测器的单周期/三级流水小核画上 `BTB / Gshare`，或给纯直通总线画上不存在的 `Write Buffer`）。

### 结合实际配置顺读数据通路

从顶层参数覆盖、编译宏与 `generate` 分支确认实际实例数、位宽、容量及旁路状态——模块定义数量并不等同于物理单元数量。配置不明时应注明假设或省略数值，切忌将已被旁路的单元画成活动流水级。

沿端口、赋值与选择条件追踪至真实消费端，再回溯写回、反压与重定向路径；确认共享资源的归属，以及本地访问是否绕开外部通路。当结构摘要出现漏边或方向冲突时，回查接口定义、`modport` 及收发两端源码；若仍有存疑，则保留已核实的顶层边界并说明局限。

- **折叠前排查例外情况**：面对重复端口或阵列，先对比首项、末项与普通项的连接差异，重点留意按索引分支的 `generate` 语句。例如仅首端口参与仲裁时，应单独画出该共享端口，其余直连端口再作合并；若该细节与主题无关，保留整体接口即可，切勿暗示所有端口共用同一仲裁器。
- **区分请求接收与结果返回**：遇到支持多笔未完成请求的接口，应分别梳理请求、授权与读响应通路。若门控只拦截新请求，已接收请求的返回线应绕过该门控；默认关闭的功能标记紧邻对应控制支路，避免读者误以为整条数据通路都已停用。
- **精简配置标注**：将编译宏与参数组合转译为实际生效的硬件属性。例如两个共同选择 32 位实现的宏，在图面上只需标注一次 `RV32`，将复现命令留在图外。

---

## 四、交付前双向防偏自检清单

### A. 防过载自检（Anti-Clutter Checklist）
- [ ] 是否已移除与硬件结构和通路无关的附图、表格和说明？关键配置能否直接标在对应单元旁？
- [ ] 图面上是否已 **100% 清零** `u_*`、`*_inst`、`*_0`、`*_rg` 等 Verilog 例化名与文件路径？
- [ ] 图面上是否已 **100% 清零** `rib_pc_addr_i`、`chn_a_rsci_oswt` 等带下划线前后缀的裸线网变量名？
- [ ] 全局时钟（`clk*`）、复位（`rst*`）和纯仿真探针是否已彻底省略，未占据画布连线或冗余统计栏？
- [ ] 仅包裹单一子模块的薄包装器是否已内联吸收，未制造空洞的“大框套单小框”或无信息量的 Zoom-In？
- [ ] 超过 3 个的同构重复单元是否已折叠为 `×N` 叠放层、`1 … N` 省略序列或二维网格？

### B. 防失真自检（Anti-Misrepresentation Checklist）
- [ ] 图中每一个功能块与算子微图元，是否都能在 RTL 源码中找到对应的模块、状态机或数据通路逻辑支撑（零无中生有）？
- [ ] 主数据流方向（从输入到输出、从取指到执行、从主机到外设）以及请求/返回箭头方向是否与 RTL 端口实际流向严格一致？
- [ ] 标注在图上的所有位宽、容量、通道数与矩阵规模（如 `17b`、`32b`、`4M×6S`、`8b→32b`）是否与源码参数/端口声明精确吻合（未确认的参数宁可不标，绝不猜测）？
- [ ] 影响架构行为的关键控制或特殊通路（如多周期除法器旁路、SPI 命令控制流、流水线暂停反馈）是否得到了恰当体现而未被误删？
