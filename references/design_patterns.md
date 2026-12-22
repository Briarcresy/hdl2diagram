# 架构图设计范式与视觉叙事（Design Patterns）

优秀的硬件架构图从来不是“把所有子模块摆成网格再连上线”，而是**围绕硬件的核心工作原理选择最恰当的视觉叙事结构**。本指南从经典体系结构顶会论文与知名开源芯片文档（SCARF、HybridDNN、SpAtten、BOOM、CVA6、Eyeriss v2、MemPool、Snitch、Ara2、NVDLA、Ibex、OpenTitan Earl Grey、Corundum、GauRast、S² Engine、STAR、3DGS、Neural-PIM）中提炼出五大核心构图范式与领域微图元体系。

在构思阶段，可选择其中一种作为主骨架，或将多种手法自然融合（例如“左侧 SoC 总线脊柱 + 右侧核心流水线放大钻取”）。

---

### 从数据去向决定分组

只有前级输出进入后级时才串联。由同一发射器分派的执行单元可并排布置，结果连到实际接收点。

**用拓扑替换清单**。如果一个框内列出多个执行单元，先判断它们的去向是否相同。若访存单元另接存储系统，优先单列该支路，其他单元可合并成计算支路。沿真实的分发与汇合点画线，避免把资源并列误解成同时发射。

比较单幅与局部放大时，先为分支汇合、外侧回路和图例留空。观察范例中主视图如何突出、重复结构如何压缩。若换成文字也不损失信息，可省去装饰图元。

<a id="zoom-plan"></a>
## 分层放大示例

假设一颗并行处理器有多层封装，读者要从一次任务启动追到执行与访存。先为每个尺度写一个问题，再把版面分给回答这些问题的图形。以下是一种起稿办法，可按 RTL 和版心调整。

| 视图 | 要回答的问题 | 空间安排 |
| --- | --- | --- |
| 系统 | 谁启动任务，数据从哪里来？ | 窄栏。保留主机、调度、代表性集群和外存。给将要展开的集群描边。 |
| 集群 | 哪些资源共享，哪些独占？ | 中栏。展开一个成员，用嵌套边界表达归属，标出指令和数据端口、缓存和互联。 |
| 核心 | 工作如何分发、汇合和写回？ | 主栏，可先留约半幅。按真实流水组织行，分发条下对齐执行单元，底部汇合，侧边留写回通道。 |

**连接尺度。** 从被选区域的两个角向下一栏边缘引出无箭头细线，必要时填极浅的楔形背景。用相同名称和描边呼应。引导线止于视图边框，真实的数据箭头止于功能端口。跨视图的同一接口可用成对的短标记代替穿栏长线，图例说明一次。不要把跳转到另一尺度画成时序步骤。

**建立视觉层次。** 先只画浅色分区、标题带和主干。缩小后应能靠面积和明暗找到主视图。再用深色粗标题、常规单元名、较轻的参数形成阅读顺序。颜色按功能跨栏复用，强调色集中在焦点和选中边界。把容量、路数放在对应存储旁，将全局配置放到栏头。删掉没有独立作用的外框和重复标题。

**把数字变成可读结构。** 例如 RTL 确认每个调度组有四线程、共四组时，可用四行四列小格，行表示组、列表示线程。队列按深度画槽位，错位叠片表示多队列。存储分栏可以代表独立 bank，组相联度则另标 ways，勿混用。并行通道用等距短条表示，数量过多时用少量代表项加真实倍数。高亮活动状态须有依据或标明示意。简单算术流水可只画移位、加法和选择符号。

**试走一遍。** 遮住副标题，检查能否从系统找到被放大的单元，再沿内部主线走到结果。若跨栏引导线与控制线混淆，调整间隔、线型或端点。若中栏只剩一个重复的外框，合并到相邻视图。若缩到单栏后看不清，可改为上方总览、下方局部展开。

---

## 一、五大核心构图范式

### 1. 流水线功能域色带流（Pipeline Zone Flow）

- **代表作参考**：`boom_architecture.png`、`cva6_architecture.png`、`3dgs_realtime_architecture.png`、`ibex_architecture.svg`
- **核心视觉手法**：
  - **大色块功能域分区**：用高明度、低饱和度的柔和色带（可无边框或仅配淡细虚线分界）将画布按处理阶段划分为清晰的功能区。既可**横向推进**（如 CVA6 从左至右划分 `Speculative Regime | Frontend | ID | Issue | OoO WB | Commit` 竖向色带；3DGS 从左至右展开 `Stage 0 -> Stage 1 -> Stage 2 -> Stage 3`），也可**纵向推进**（如 BOOM 自上而下排列 `FrontEnd -> Execute -> Load/Store Unit`）。
  - **共享存储侧置/顶置以消灭穿模长线**：多个流水级都需要访问的共享缓存或外部访存控制器，绝不塞在画布中央，而是抽离到与主流水线正交的一侧（如 BOOM 将青蓝色 `L2` 区纵贯画布右侧，前端 I-Cache 取指与底端 D-Cache 回填分别从上下两端水平直连 L2；CVA6 将 `Cache Subsystem` 横跨顶部，将异常与分支预测冲刷反馈集中收束在底部通道）。
  - **宽扁吞吐箭头体现发射/带宽尺度**：在超标量或高带宽流水级之间，用并排多束箭头或宽扁块状箭头直观呈现通路宽度变化（如 BOOM 用 8 束 `Inst` 箭头进入取指缓冲、4 束 `Inst` 进入 `4-Wide Decode`、7 个发射端口分发 `uOP` 至功能单元矩阵，并在宽箭头上直接印出 `16 Bytes/cycle`、`128bit/cycle`）。
- **最佳适用场景**：顺序/超标量/乱序 CPU 核、图形渲染管线、多级流式信号处理（DSP）及深流水算术通路。

---

### 2. 多层级并排放大钻取（Hierarchical Side-by-Side Zoom-In）

- **代表作参考**：`hybriddnn_architecture.png`、`eyeriss_v2_architecture.png`、`ara2_architecture.png`、`neural_pim_architecture.png`、`gaurast_architecture.png`
- **核心视觉手法**：
  - **多尺度分栏并列**：拒绝在顶层小方块内强行套娃三四层子框导致文字细如蚊足。改为从左至右（或从上至下）并排展示 2～3 个抽象层级：
    - 例如 HybridDNN：左侧冷灰底 `FPGA Chip` 展示片上缓冲与 `LOAD / COMP / SAVE / CTRL` 四大模块协同 -> 中间暖黄底放大 `COMP Module` 内部的转换分流与 `GEMM Core` 二维阵列 -> 右上暖粉底再次放大单个 `GEMM Core` 内部的 `Broadcast -> MAC Grid -> Accumulation`。
    - 例如 Eyeriss v2：左侧完整画出 `GLB / Router / PE Cluster` 的全局网格连接拓扑，用醒目的红虚线框圈出一组单元，配粗箭头指向右侧放大的内部 SRAM Banks、分类路由器（Psum / Weight / Iact Router）与 PE 阵列。
    - 例如 Ara2：上方为标量核 `CVA6`，下方为向量协处理器 `Ara2`，右下角单独开辟暖粉底面板深入解剖单个 `LANE` 内部的 8-Bank VRF 与双层 Xbar。
  - **视锥引导与冷暖色阶跃迁**：用两根斜向红色/琥珀色虚线（可辅以极淡的半透明梯形视锥光束）将父级高亮模块四角连向放大面板四角；每深入一层切换一种温润底色，让读者瞬间区分“全局总览”与“微观解剖”。
  - **空白角配套参数表（Companion Parameter Table）**：当多级展开在右下角或左下角留下自然空白，且硬件具有多工作模式或符号化并行维度时，可像 HybridDNN 右下角的 `Parallel Dimensions of PE` 一样放一张极简三线参数表，把图面写不下的多维配置（如 Winograd 模式 vs. Spatial 模式下的并行度）交代得一清二楚。
  - **架构演进对比变体**：若旨在展示对基准架构的局部微架构改造，可借鉴 GauRast 先并列展示改造前后的顶层结构并高亮唯一改动模块，再向右逐级放大内部新增逻辑与复用逻辑。
- **最佳适用场景**：深层次 AI / 科学计算加速器（Chip -> Cluster/Tile -> PE -> MAC Core）、主核+协处理器紧耦合系统、参数化多层硬件设计。

---

### 3. 编号数据流故事线（Numbered Dataflow Story）

- **代表作参考**：`spatten_architecture.png`、`star_architecture.png`、`snitch_architecture.png`
- **核心视觉手法**：
  - **带圈序号牵引阅读动线**：当电路包含多步协同调度、统计反馈环路、动态稀疏剪枝或多阶段片外访存交互时，静态模块框图会让读者迷失起点。在关键硬件单元或通路上放置清晰的序号徽章（`(1)`–`(14)`，推荐在 SVG 中用 `<circle>` + `<text>` 绘制高对比度圆徽章），按因果时序引导视线一步步走完完整的数据生命周期。
  - **正向主计算流与反向反馈流空间解耦**：
    - 例如 SpAtten：上半部专用于从左向右推进的主注意力张量流水线（`(5)` 数据 Xbar -> `(6)` 位宽转换 -> `(7)` `Q x K^T` 虚线区 -> `(8)` `Softmax` 虚线区 -> `(10)` `Top-k` 值剪枝 -> `(11)` `Attention Prob x V`）；下半部专用于从右向左回流的累积重要性评分、级联 Token/Head 剪枝与地址生成反馈环（`(1)`–`(4)` 及 `(9)`、`(12)`–`(13)`），最左侧竖立蓝条 `HBM (16 Channels)` `(14)` 统领地址发出与数据读回。
    - 例如 STAR：左侧竖置 `External DRAM`，顶部横排三块片上 SRAM（`Token SRAM 192KB`、`Weight SRAM 96KB`、`Temp SRAM 28KB`），中部与底部用实心黑圆白字 `1`–`8` 串联起乱序分块控制器、Fetcher、跨阶段预测阵列与执行阵列的完整闭环。
- **最佳适用场景**：具有闭环反馈控制、稀疏预测/剪枝、多轮迭代状态流转、DMA 描述符取指-执行-写回环路（如网卡 TX/RX 队列调度）的硬件架构。

---

### 4. 富含领域微图元的密集微架构（Dense Micro-Architecture with Domain Glyphs）

- **代表作参考**：`scarf_architecture.png`、`spatten_architecture.png`、`s2_engine_architecture.png`、`ara2_architecture.png`
- **核心视觉手法**：
  - **用硬件原生微图元代替枯燥矩形**：在算术单元与加速器微架构中，直接画出运算拓扑与存储结构的几何象形符号，让读者无需阅读长串文字说明即可秒懂电路实质（具体 SVG 画法见 [出版级视觉风格指南](visual_style.md)）：
    - **圆形算子网络**：用带 `+`、`×`、`÷`、`<<`、`exp` 符号的小圆圈配紧凑直线（含自然的**对角斜线箭头**）直接画出加法树（Adder Tree）、点积乘加（MAC/FMA）、归一化除法链（如 SCARF 的 `SoftMax`、`Add Tree`、`CovBuilder`）。
    - **二维脉动 / PE 阵列网格**：画出 `3×3` 或 `4×4` 着色小方格（或 S² Engine 式的切角多边形 PE），搭配水平/垂直/对角省略号 `...` 与阵列规格铭牌（如 `MMCU 48x48`），并在边缘紧贴输入激活条 `Mat A` 与权重条 `Kernel / Mat B`。
    - **`×N` 错位叠放层（Stacked Sheets）与条带省略（`Lane 1 … Lane N`）**：当复杂子系统重复多份时，绝不复制粘贴 32 个相同方框。要么像 SCARF 右侧 `GGU Array` 一样在主面板背后垫两层错位立体叠片并标出醒目的 `×32`；要么像 `VectorALU` / `BilinearUnit` 一样完整展开 `Lane 1`（或 `Channel 1`）的内部算子，下方仅排两条窄色带 `Lane 2`、`.....`、`Lane 8`。
    - **具象存储与交换微结构**：带分格竖槽的 `FIFO` 图标、带深色表头与行条带的 `SRAM Bank (196KB)`、蝴蝶结交叉线 `Xbar 16x32`、梯形 `MUX / Arbiter`、彩色量化向量小格条。
  - **按计算阶段给数据流着色（Stage-Colored Flows）**：如 SCARF 让所有模块框保持极其克制的浅灰/浅绿/浅蓝底色，而用 4 种鲜明实线颜色追踪 4 个执行阶段（`S1` 蓝、`S2` 橙、`S3` 绿、`S4` 粉红），再用紫色虚线单独标出 `Ctrl` 控制分发路径，左上角配一个巴掌大的极简图例，全图多阶段复用关系一目了然。
- **最佳适用场景**：浮点/定点算术单元（如 FP17 加法器、FFT、密码学核）、张量/向量执行流水线、脉动阵列、3DGS/神经网络专用计算引擎。

---

### 5. SoC 总线脊柱与众核层次拓扑（SoC Fabric & Manycore Hierarchy）

- **代表作参考**：`opentitan_earlgrey_architecture.svg`、`nvdla_architecture.svg`、`corundum_architecture.svg`、`mempool_architecture.png`、`snitch_architecture.png`
- **核心视觉手法**：
  - **中心互联脊柱（Crossbar / Bus Matrix Spine）**：
    - 在多主多从 SoC 中，把片上总线或交叉开关画成贯穿画布的横条或竖条脊柱，所有主设备（CPU Core、DMA、Debug Loader）和从设备（ROM、SRAM、UART、SPI、GPIO、Timer）沿脊柱两侧整齐插接，用极短的正交箭头直连脊柱，彻底消除跨画布蜘蛛网连线。
    - 例如 OpenTitan Earl Grey：用一条横向 `TL-UL Crossbar` 连接主处理器、ROM/SRAM 与高速安全外设，再桥接一条纵向 `TL-UL Crossbar` 挂载低速外设与右侧 `Always-On Power Domain`；模块底色编码时钟域（150 MHz / 96 MHz / 24 MHz），大外框编码电源域。
    - 例如 Headless NVDLA Core：顶部横贯 `Configuration interface block`（接外部 `CSB / interrupt`），左侧纵贯 `Memory interface block`（接外部 `DBB interface`），右侧自上而下依次排列 `Convolution buffer -> Convolution core -> Activation engine (SDP) -> Pooling engine (PDP) -> Local resp. norm (CDP) -> Reshape (RUBIK) -> Bridge DMA`——既清晰展示了各引擎统一挂在左侧访存脊柱上，又用引擎间的竖向短箭头展示了直通流水次序！
  - **嵌套容器与多协议线色分流**：如 Corundum 网卡将 `Host -> FPGA -> Interface (叠放多实例) -> Port (叠放多实例) -> MAC / SFP` 逐层清爽嵌套，左下角用四色紧凑图例（`Memory` 绿、`Stream` 红、`DMA` 紫、`PTP` 蓝）清晰区分控制配置、高速报文流、DMA 描述符流与时钟同步流。
  - **众核多尺度递进（Tile -> Group -> Cluster -> System）**：如 MemPool 将四个层级从左到右一字排开，用弯曲交叉束表现 Group 间全互联拓扑；Snitch 在左侧精细解剖单个 `Core Complex (Integer Core + FPU Subsystem)`，右侧展示 `CC 0 ... CC N-1` 如何经多体交叉开关访问共享 `TCDM` 并扩展至 `Cluster 1 ... Cluster K-1`。
- **最佳适用场景**：RISC-V / ARM MCU 与安全 SoC（如 TinyRISCV）、高吞吐网络/存储控制器、NoC 与多簇众核系统。

---

## 二、硬件类型到设计范式的选型速查表

在 **Step 2（Design the Story & Visual Plan）** 中，可参照下表快速选定主构图骨架与高价值组合技法：

| 目标 RTL 硬件形态 | 首选主构图范式 | 推荐叠加的视觉技法 | 典型反模式（务必规避） |
|---|---|---|---|
| **MCU / 外设总线型 SoC**<br>（如 `TinyRISCV` SoC、OpenTitan） | **范式 5：中心总线脊柱** + **范式 2：核心并排放大** | 顶层用横/纵 `Bus Matrix` 脊柱对齐主从设备；右侧或下方并排放大 CPU Core 内部流水线 | 把 RIB/AXI 互联画成普通小方框塞在角落，导致 10 个模块拉出几十条交叉长线 |
| **顺序 / 超标量 / 乱序处理器核**<br>（如 `BOOM`、`CVA6`、`Ibex`） | **范式 1：流水线功能域色带流** | 按 `Fetch -> Decode -> Issue/Execute -> Mem/WB` 分色带；`RegFile` / `Cache` 顶置或侧置；可选模块用虚线框区分 | 不按流水级顺序排布，把 `if_id`、`id_ex` 锁存器画成与 `ALU` 一样大的杂乱孤立卡片 |
| **算术数据通路 / HLS 生成核心**<br>（如 NVDLA `HLS_fp17_add`、密码学算子） | **范式 4：领域微图元微架构** + **范式 1：阶段流** | 内联剥离 HLS 接口空壳；用圆圈算子（`+`/`<<`/MUX）画出指数差、尾数对齐、加减、前导零规格化流水线；顶部配紧凑 Stall/FSM 虚线控制 | 照搬 HLS 生成的 `*_rsci_unreg_inst`、`*_wait_ctrl` 名字画网表框图，完全看不出算术原理 |
| **流式接口 / 协议外设控制器**<br>（如 Occamy `spi_host_core`、UART、DMA） | **范式 1：对称收发数据流** + **范式 4：FIFO/移位微图元** | 左侧对齐 Host 侧 `TX / RX / Cmd` 通道，中间对称排布 `TX Packer`、`FSM`、`RX Merger`，右侧汇总 `Shift Reg` 与片外物理总线 | 为只包了一个 `prim_packer_fifo` 的薄包装器单独开两个空洞的 Zoom-In 放大面板 |
| **AI / 视觉 / 稀疏计算加速器**<br>（如 `SCARF`、`SpAtten`、`HybridDNN`） | **范式 3：编号数据流** 或 **范式 2：多级放大** + **范式 4** | 2D PE/MAC 网格、`×N` 叠放立体卡片、阶段彩色流（`S1`–`S4`）或 `(1)`–`(N)` 编号闭环、角落并行维度参数表 | 把 `generate` 展开的 32 个通道全部画出来，或省略了关键的片上 SRAM 容量与位宽标注 |
| **多核计算簇 / 片上网络（NoC）**<br>（如 `MemPool`、`Snitch`、`Neural-PIM`） | **范式 5：众核多尺度递进** + **范式 2：局部解剖** | 精细解剖 1 个代表性 `Core / Tile`，其余用 `CC 0 ... CC N-1` + `Xbar` + 多体 `SRAM Banks` 表达扩展规律 | 只画顶层一排一模一样的 `Tile 0 ... Tile 15` 空盒子，不展示单个 Tile 内部到底有什么 |
