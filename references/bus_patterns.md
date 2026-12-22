# 互联与总线概念化视觉习语（Bus & Interconnect Idioms）

在 RTL 代码中，一个简单的片上读写接口或流式握手通道往往由五到二十余根独立的 `wire` / `logic` 端口组成。如果在架构图上逐根绘制这些底层协议信号，画布很快就会被平行细线淹没。

先分清哪些请求与响应需要拆开画：总览视图可合并往返路径，展开视图则按[走线与端点](visual_style.md#routing)原则分轨排布。相邻请求与响应的短标签应分置双轨外侧，分支条件紧贴分流点，防止读者将条件误归至邻线。

**模块按功能或所属域配色，连线按信号或通路配色。** 同类信号在全图及各子图中保持同色，不随两端模块的颜色变化。多路并行流可先用短标签和固定的走线位置区分，仍易混淆时再按协议或流向分色，并在图例中注明。具体配色见[视觉指南](visual_style.md)。

---

## 一、六大互联与总线视觉习语

### 1. 流式握手通道（Valid/Ready & Decoupled Streaming Channels）
- **典型 RTL 形态**：AXI-Stream（`tdata` / `tvalid` / `tready` / `tlast`）、OpenTitan 解耦流（`data` / `be` / `valid` / `ready`）、Catapult HLS 资源通道（`*_rsc_z` / `*_rsc_vz` / `*_rsc_lz`）。
- **视觉习语**：
  - **单箭头顺流表达**：将载荷与握手合并为一条沿数据方向的实线箭头。两端已明确载荷语义时仅标注关键位宽，需区分多路输入时再注明 `Operand A (17b)` 等短名。
  - **默认隐藏 `valid/ready` 细线**：硬件工程师默认流式箭头自带反压握手，无需为每条通道另画反向 `ready` 细线。**唯一例外**：当本图专门用于剖析“全局流水线暂停控制器（Stall Controller）”或“信用流控环（Credit Return）”时，才单独用细虚线绘出反向 `Stall` / `Credit` 控制路径。
  - **内嵌解耦 FIFO 微图元**：若两模块通过弹性握手队列解耦（如 HybridDNN 中的 `Hndshk FIFOs`），可直接在连接通道中部串入小巧的分格 `FIFO` 图标。

---

### 2. 主从内存映射总线（AXI / AXI-Lite / TileLink / APB / Wishbone / RIB）
- **典型 RTL 形态**：AXI4 五通道（`AW` / `W` / `B` / `AR` / `R`，数十根信号）、TileLink（`A` 请求通道 + `D` 响应通道）、APB / Wishbone、TinyRISCV RIB（`addr` + `wdata` + `rdata` + `req` + `we`）。
- **视觉习语（依视图层级二选一）**：
  - **画法 A：紧凑双向总线（适合 SoC 总览与子系统框图）**
    - 用一条加粗双端实线箭头（`2.0px–2.6px`），或仿照 OpenTitan 的清爽空心宽双向块箭头连接主设备（Master / Host）与互联矩阵/从设备（Slave / Device），配位宽斜杠或协议短签，如 `AXI4 (128b)`、`TL-UL`、`DBB (64b)`。
    - 合并往返路径时，整条总线可用深墨灰或深蓝灰。互联密集时也可借鉴 MemPool 的画法，用**单向粗箭头仅指示请求发起方向**。所有箭头沿用全图请求通道的颜色，图例中注明 *"Arrows indicate request direction; responses return on the reverse path"*。
  - **画法 B：请求与读回双轨分离（适合微架构数据流解剖）**
    - 当需要强调取指/访存的请求与数据返回路径不对称，或读回数据直接送入下游计算单元时（如 CPU 取指 `PC Addr -> I-Cache -> Instruction -> Decode`，或 Ara2 的 `req / resp` 交互），绘制**一对平行的正反向实线箭头**，分别简明标注 `Instr Req` / `Instruction (32b)` 或 `Mem Req` / `Read Data`。
    - 例如，取指请求和访存请求都用钢蓝 `#395F80`，返回的指令和读回数据都用深青 `#215E63`。经过仲裁器或交叉开关时，同一通道两侧的线色保持一致。

---

### 3. 片上总线脊柱与交叉开关（Bus Spines & Crossbars / Xbars）
- **典型 RTL 形态**：多主多从总线仲裁路由模块（如 `rib`、`axi_xbar`、`tlul_xbar`）、多通道对多存储体的并行交换网络（如 TCDM Interconnect、16×32 Banked Crossbar）。
- **视觉习语**：
  - **横贯或纵贯中心脊柱（Central Bus Spine）**：
    - 切忌将总线模块画成与普通外设等大的小方块，否则所有主从连线会在其周围纠缠成团。
    - 将其拉长为一根**横跨或纵贯画布核心轴线的修长矩形条带**（如 `RIB Bus Matrix (4M x 6S)`、`TL-UL Crossbar`、`Memory Interface Block`），内部可点缀两条极淡的对角交叉细线暗示交换矩阵。主设备整齐排在一侧，从设备与片上存储对齐排在另一侧，所有连接均化作**极短的垂直/水平直插箭头**。
  - **多存储体交换阵列（Banked Xbar）**：
    - 连接 `N` 个计算通道与 `M` 个并行 SRAM Bank 时（如 SpAtten `Xbar 16x32`、Snitch `TCDM Interconnect`、Ara2 `xBar (PEs-banks)`），可绘出标有 `Xbar N x M`（带蝴蝶结交叉微图标）的横向宽条带，上方或下方均匀对齐一排 `SRAM Bank 0 ... Bank M-1`（可用省略号折叠中间存储体），直观呈现高并发无冲突访存架构。

---

### 4. 顶置/侧置共享主干（Shared Memory & Configuration Backbones）
- **典型 RTL 形态**：片外 DRAM / HBM 多通道控制器向全芯片多个阶段供数，或全局配置寄存器总线（CSR / AXI-Lite / CSB）向各子引擎分发控制参数。
- **视觉习语**：
  - **边缘主干 + 正交支线（Backbone & Taps）**：借鉴 SCARF、STAR、3DGS 与 Headless NVDLA 的布局，将 `Off-Chip DRAM / HBM` 或 `Configuration Interface (CSB / AXI-Lite)` 置于画布**最顶部横梁或最左侧竖柱**位置；各流水级模块沿主干下方的垂直支线就近“挂接”读写数据或提取配置，彻底避免外存线与配置线横穿核心计算阵列。

---

### 5. 流水级联、广播扇出与多路汇聚（Cascades, Broadcast & Arbitration）
- **典型 RTL 形态**：前级输出直连后级输入的多引擎流水线、单输入扇出至多路 PE 的权重/指令广播、多路请求经 MUX / Arbiter 汇聚至单一出口。
- **视觉习语**：
  - **短直箭头首尾级联**：将具有先后流水关系的模块按自然阅读方向（左→右或上→下）紧邻对齐，用短促有力的直箭头串联（如 NVDLA 右侧自上而下的 `Conv Core -> SDP -> PDP -> CDP`）。
  - **分叉干线（T-Junction Bus）与梯形 MUX/Arbiter**：一对多广播时，从源端引出一根主干线，抵达目标阵列边缘后再正交分叉出等距短支线（或经过扁平的 `Broadcast` 横条框）；多对一选择或仲裁时，汇入清晰的**等腰梯形 `MUX` / `Arbiter` 图元**再输出单线，切忌从单点放射出凌乱交错的扇形折线。
  - **广播支线沿用主干颜色**。即使各支线接入不同类型的模块，也只需用线宽区分主干与支线。MUX 的选择信号则沿用全图的控制线样式。

---

### 6. 片外物理接口与三态双向总线（External Pads & Tri-State / Serial Buses）
- **典型 RTL 形态**：为适配综合规则，RTL 常把双向物理引脚拆成三组独立信号（如 GPIO 的 `io_in` + `reg_data` + `reg_ctrl`，Quad-SPI 的 `sd_i[3:0]` + `sd_o[3:0]` + `sd_en_o[3:0]`），或包含固定组合的芯片外设信号（`sck` / `csb` / `mosi` / `miso`、`TCK` / `TMS` / `TDI` / `TDO`、`tx` / `rx`）。
- **视觉习语**：
  - 在架构图外边缘，将这些拆散的底层输入、输出与使能信号**重新聚合成符合硬件标准的概念物理接口**，贴齐芯片/模块边界向外引出：
    - 三态双向口画为一条干净的**双端实线箭头**（如 `GPIO[1:0]`、`SD[3:0]`）；
    - 多线标准串行外设可聚合成单束接口（如 `Quad-SPI (SCK, CSB, SD[3:0])`、`JTAG`、`UART TX/RX`），或在重点解剖该外设控制器（如 `spi_host_core`）时画为整齐并排的 `SCK`（单向出）、`CSB`（单向出）与 `SD[3:0]`（双向）三条平行引脚。

---

## 二、常见硬件协议到视觉表达的速查表

| 源码接口 / 信号群特征 | 推荐图面视觉表达 | 规范英文标注范例 | 应省略的底层细节 |
|---|---|---|---|
| `data` + `valid` + `ready`（+ `be` / `last`） | 单条顺数据流向实线箭头（可选串入 `FIFO` 微图标） | `Operand A (17b)`<br>`TX Stream (32b)` | 独立的 `valid`、`ready` 握手细线 |
| AXI4 / AXI-Lite（`aw*`, `w*`, `b*`, `ar*`, `r*`） | 加粗双端总线箭头，或 `Req` / `Resp` 双平行箭头 | `AXI4 (128b)`<br>`AXI-Lite Config` | 五个子通道各自的 `valid/ready/id/prot/strb` |
| TileLink（`tl_i` / `tl_o`，`a_*` / `d_*`） | 双端块状箭头或加粗双向实线，接入 `TL-UL Crossbar` 脊柱 | `TL-UL (32b)` | `a_opcode`, `a_mask`, `d_sink` 等字段明细 |
| 自研主从总线（如 RIB `m*_addr/data/req/we`, `s*_*`） | 中心长条 `Bus Matrix` 脊柱 + 两侧短正交箭头（总览用双向，微架构可拆请求/读回） | `Instr Fetch (32b)`<br>`Data Access (32b)` | `m0_we_i`, `s3_addr_o` 等编号端口变量名 |
| 配置与状态寄存器分发（CSR / RegBus / `cfg_*`） | 配置总线置于顶部或侧边，单独引出的控制信号沿用全图的控制线样式 | `Config / CSR` | 逐个控制位寄存器的零散连线 |
| 流水线暂停 / 冲刷 / 中断（`stall`, `hold`, `flush`, `irq`） | 细虚线箭头沿用控制线的颜色，集中走底部或顶部控制轨。需单独追踪中断时可为 `IRQ` 指定专色 | `Stall / Flush`<br>`IRQ` | 与全局复位混杂的门控使能碎线 |
| 三态与串行物理引脚（`sd_i/o/en`, `gpio`, `spi_*`, `jtag_*`） | 贴齐外框边缘的标准双向/单向引脚束 | `Quad-SPI (SCK, CSB, SD[3:0])`<br>`GPIO[1:0]` | 三态输出使能 `*_en_o` / `*_oe` 独立连线 |
