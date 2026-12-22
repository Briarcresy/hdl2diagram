# 架构图设计范式与视觉叙事（Design Patterns）

优秀的硬件架构图从不是“把所有子模块排成网格再连上线”，而是**围绕硬件的核心工作原理，选用最契合的视觉叙事结构**。本指南从经典体系结构顶会论文与知名开源芯片文档（SCARF、HybridDNN、SpAtten、BOOM、CVA6、Eyeriss v2、MemPool、Snitch、Ara2、NVDLA、Ibex、OpenTitan Earl Grey、Corundum、GauRast、S² Engine、STAR、3DGS、Neural-PIM）中，提炼出五大核心构图范式与领域微图元体系。

构思阶段既可选用其中一种作为主骨架，也可将多种手法自然融合（例如“左侧 SoC 总线脊柱 + 右侧核心流水线放大钻取”）。

---

### 从数据去向决定分组

只有前级输出真正流向后级时才作串联；由同一发射器分派的执行单元应并排布置，再将各自结果连至真实接收端。

**以拓扑取代清单**。若一个模块框内罗列了多个执行单元，先核对其输出去向是否一致：如果访存单元另接存储子系统，优先单列该支路，其余单元再归并为计算支路。连线须忠于真实的分发与汇合点，避免将资源并列误导为同时发射。

起稿时令并列单元的排列顺序贴合下一级端口顺序，先以短直线试接，再为汇合、回路与线注留白。若多条连线仍相互绕行，优先调换单元次序而非强加折点。双工或多子系统可参考[视觉指南](visual_style.md)的冷暖分域或语义分色思路，区分两条通路及共享单元。

<a id="zoom-plan"></a>
## 分层放大示例

设想一颗包含多层封装的并行处理器，读者需要顺着一次任务启动，一路看懂执行与访存。起稿前先为每个抽象尺度明确一个核心问题，再将版面分配给回答该问题的图形。下表给出一种常见起稿思路，实际可结合 RTL 结构与论文版心灵活调整。

| 视图 | 要回答的问题 | 空间安排 |
| --- | --- | --- |
| 系统 | 谁负责启动任务？数据从何而来？ | 窄栏。保留主机、调度器、代表性集群与片外存储，并对待展开的集群加描边高亮。 |
| 集群 | 哪些资源共享，哪些资源独占？ | 中栏。展开单个集群成员，以嵌套边界标明归属，清晰标出指令/数据端口、缓存及片上互联。 |
| 核心 | 工作如何分发、汇合与写回？ | 主栏（可先预留约半幅宽度）。按真实流水组织行序，在分发条下方对齐各执行单元，底部汇合结果，侧边预留写回通道。 |

**衔接不同尺度**：全图统一选用一种放大引导方式，切忌混搭，也不得使用数据箭头，更不要与当前图的控制虚线同色同重。
- **HybridDNN 式角对角细虚线（首选，源框靠下一栏一侧、中间无遮挡）**：尽量将源框布置在靠近目标视图的一侧，从源框的两个顶点引出两条**无箭头细虚线**（`1–1.2px`，`stroke-dasharray="4,3"`），直连目标放大面板对应的两个顶点；**不铺设半透明楔形底色**。两条虚线与源框描边共用一组独立强调色（如暗砖红 `#B44C3B` 或深靛蓝，须明显区别于控制虚线），置于容器边框之上、文字之下，让张角短而舒展、尽量少穿其他模块。
- **纯角标对应（备选，非相邻、源框夹在中间或跨框易穿模）**：参照 DeltaFlow，不强拉斜穿容器边框的长线；只在源框角上放醒目短标（如 `(b)`、`(c)`、`(d)`），与目标视图左上角或底部标题的同一角标及边框色呼应。

跨视图的同一接口可用成对短标记替代穿栏长线，在图例中说明一次即可；切勿把跨尺度跳转画成时序步骤。

**建立视觉层次**：先仅画出浅色分区、标题带与主干路径，缩小检视时应能凭面积与明暗一眼锁定主视图；再通过深色粗标题、常规单元名与较轻的参数字重建立阅读顺序。色彩按功能跨栏复用，强调色集中在焦点与选中边界上。容量、路数就近标在对应存储旁，全局配置放在栏头；删除无独立信息价值的外框与重复标题。

**将数字转化为可读结构**：例如 RTL 确认每个调度组含 4 个线程、共 4 组时，可绘成 4×4 小方格，以行表示组、列表示线程；队列按深度绘制槽位，多队列以错位叠片表达；存储分栏对应独立 bank，组相联度则另标 ways，切勿混用；并行通道以等距短条呈现，数量过多时改用少量代表项配真实倍数。高亮活动状态须有源码依据或明确标示为示意；简单算术流水只需绘制移位、加法与选择符号。

**走查验证**：遮住副标题，检验读者能否从系统视图定位到被放大单元，并顺着内部主路径读至结果输出。若跨栏引导线易与控制线混淆，及时调整间距、线型或端点；若中栏退化为单一重复外框，应与相邻视图合并；若缩至单栏后细节难以辨认，可改为“上方总览 + 下方局部展开”的上下布局。

---

## 一、五大核心构图范式

### 1. 流水线功能域色带流（Pipeline Zone Flow）

- **代表作参考**：`boom_architecture.png`、`cva6_architecture.png`、`3dgs_realtime_architecture.png`、`ibex_architecture.svg`
- **核心视觉手法**：
  - **大色块功能域分区**：用高明度、低饱和度的柔和色带（可无边框或仅配淡细虚线分界），按处理阶段将画布划分为清晰的功能区。既可**横向推进**（如 CVA6 从左至右划分 `Speculative Regime | Frontend | ID | Issue | OoO WB | Commit` 竖向色带；3DGS 从左至右展开 `Stage 0 -> Stage 1 -> Stage 2 -> Stage 3`），也可**纵向推进**（如 BOOM 自上而下排列 `FrontEnd -> Execute -> Load/Store Unit`）。
  - **共享存储侧置/顶置，消除穿模长线**：多个流水级共同访问的共享缓存或外部访存控制器，切忌塞在画布中央，而应抽离至与主流水线正交的一侧（如 BOOM 将青蓝色 `L2` 区纵贯画布右侧，前端 I-Cache 取指与底端 D-Cache 回填分别从上下两端水平直连 L2；CVA6 将 `Cache Subsystem` 横跨顶部，将异常与分支预测冲刷反馈集中收束在底部通道）。
  - **以宽扁吞吐箭头体现发射宽度与带宽尺度**：在超标量或高带宽流水级之间，用并排多束箭头或宽扁块状箭头直观呈现通路宽度变化（如 BOOM 用 8 束 `Inst` 箭头进入取指缓冲、4 束 `Inst` 进入 `4-Wide Decode`、7 个发射端口分发 `uOP` 至功能单元矩阵，并在宽箭头上直接标出 `16 Bytes/cycle`、`128bit/cycle`）。
- **最佳适用场景**：顺序/超标量/乱序 CPU 核、图形渲染管线、多级流式信号处理（DSP）及深流水算术通路。

---

### 2. 多层级并排放大钻取（Hierarchical Side-by-Side Zoom-In）

- **代表作参考**：`hybriddnn_architecture.png`、`eyeriss_v2_architecture.png`、`ara2_architecture.png`、`neural_pim_architecture.png`、`gaurast_architecture.png`
- **核心视觉手法**：
  - **多尺度分栏并列**：避免在顶层小框内硬塞三四层嵌套导致文字过小难以辨认，改为从左至右（或从上至下）并排展示 2～3 个抽象层级：
    - 例如 HybridDNN：左侧冷灰底 `FPGA Chip` 展示片上缓冲与 `LOAD / COMP / SAVE / CTRL` 四大模块协同 -> 中间暖黄底放大 `COMP Module` 内部的转换分流与 `GEMM Core` 二维阵列 -> 右上暖粉底再次放大单个 `GEMM Core` 内部的 `Broadcast -> MAC Grid -> Accumulation`。
    - 例如 Eyeriss v2：左侧完整画出 `GLB / Router / PE Cluster` 的全局网格连接拓扑，用醒目的红虚线框圈出一组单元，配粗箭头指向右侧放大的内部 SRAM Banks、分类路由器（Psum / Weight / Iact Router）与 PE 阵列。
    - 例如 Ara2：上方为标量核 `CVA6`，下方为向量协处理器 `Ara2`，右下角单独开辟暖粉底面板深入解剖单个 `LANE` 内部的 8-Bank VRF 与双层 Xbar。
  - **放大引导**：全图统一采用“HybridDNN 式角对角细虚线（首选，无楔形底色、独立强调色、源框靠边）”或“纯角标对应（备选，非相邻或易穿模）”。目标视图与源框沿用同一短名，虚线须明显区别于控制虚线，绝不使用数据箭头。
  - **并行维度标注**。HybridDNN 的 `Parallel Dimensions of PE` 三线表对照了 Winograd 与 Spatial 模式下的并行度。通常直接在阵列或组头旁标注。仅当多种工作模式下的并行维度用符号表示，且就近标注仍无法看清各维度的对应关系时，才考虑这种极简参数表。空处可留白或收紧画布，切勿用行为表、真值表或说明文字填空。
  - **架构演进对比变体**：若重在展示针对基准架构的局部微架构改进，可借鉴 GauRast 先并列呈现改造前后的顶层结构并高亮唯一改动模块，再向右逐级放大内部新增逻辑与复用逻辑。
- **最佳适用场景**：深层次 AI / 科学计算加速器（Chip -> Cluster/Tile -> PE -> MAC Core）、主核与协处理器紧耦合系统、参数化多层硬件设计。

---

### 3. 编号数据流故事线（Numbered Dataflow Story）

- **代表作参考**：`spatten_architecture.png`、`star_architecture.png`、`snitch_architecture.png`
- **核心视觉手法**：
  - **带圈序号引导阅读动线**：当电路包含多步协同调度、统计反馈环路、动态稀疏剪枝或多阶段片外访存交互时，静态框图容易让读者迷失起点。在关键硬件单元或通路上放置清晰的序号徽章（`(1)`–`(14)`，推荐在 SVG 中用 `<circle>` + `<text>` 绘制高对比度圆徽章），按先后顺序引导视线看懂整条处理流程。
  - **正向主计算流与反向反馈流空间解耦**：
    - 例如 SpAtten：上半部专用于从左向右推进的主注意力张量流水线（`(5)` 数据 Xbar -> `(6)` 位宽转换 -> `(7)` `Q x K^T` 虚线区 -> `(8)` `Softmax` 虚线区 -> `(10)` `Top-k` 值剪枝 -> `(11)` `Attention Prob x V`）；下半部专用于从右向左回流的累积重要性评分、级联 Token/Head 剪枝与地址生成反馈环（`(1)`–`(4)` 及 `(9)`、`(12)`–`(13)`），最左侧竖立蓝条 `HBM (16 Channels)` `(14)` 统领地址发出与数据读回。
    - 例如 STAR：左侧竖置 `External DRAM`，顶部横排三块片上 SRAM（`Token SRAM 192KB`、`Weight SRAM 96KB`、`Temp SRAM 28KB`），中部与底部用实心黑圆白字 `1`–`8` 串联起乱序分块控制器、Fetcher、跨阶段预测阵列与执行阵列的完整闭环。
- **最佳适用场景**：包含闭环反馈控制、稀疏预测/剪枝、多轮迭代状态流转，以及 DMA 描述符“取指-执行-写回”环路（如网卡 TX/RX 队列调度）的硬件架构。

---

### 4. 富含领域微图元的密集微架构（Dense Micro-Architecture with Domain Glyphs）

- **代表作参考**：`scarf_architecture.png`、`spatten_architecture.png`、`s2_engine_architecture.png`、`ara2_architecture.png`
- **核心视觉手法**：
  - **用硬件原生微图元代替枯燥矩形**：在算术单元与加速器微架构中，直接绘出运算拓扑与存储结构的几何象形符号，让读者无需阅读冗长文字即可一眼看懂电路实质（具体 SVG 画法见 [出版级视觉风格指南](visual_style.md)）：
    - **圆形算子网络**：用带 `+`、`×`、`÷`、`<<`、`exp` 符号的小圆圈配紧凑直线（含自然的**对角斜线箭头**）直接画出加法树（Adder Tree）、点积乘加（MAC/FMA）、归一化除法链（如 SCARF 的 `SoftMax`、`Add Tree`、`CovBuilder`）。
    - **二维脉动 / PE 阵列网格**：画出 `3×3` 或 `4×4` 着色小方格（或 S² Engine 式的切角多边形 PE），搭配水平/垂直/对角省略号 `...` 与阵列规格铭牌（如 `MMCU 48x48`），并在边缘紧贴输入激活条 `Mat A` 与权重条 `Kernel / Mat B`。
    - **`×N` 错位叠放层（Stacked Sheets）与条带省略（`Lane 1 … Lane N`）**：当复杂子系统重复多份时，切忌复制粘贴 32 个相同方框。既可仿照 SCARF 右侧 `GGU Array` 在主面板后衬两层错位立体叠片并标出醒目的 `×32`，也可仿照 `VectorALU` / `BilinearUnit` 完整展开 `Lane 1`（或 `Channel 1`）的内部算子，下方仅排两条窄色带 `Lane 2`、`.....`、`Lane 8`。
    - **具象存储与交换微结构**：带分格竖槽的 `FIFO` 图标、带深色表头与行条带的 `SRAM Bank (196KB)`、蝴蝶结交叉线 `Xbar 16x32`、梯形 `MUX / Arbiter`、彩色量化向量小格条。
  - **按流追踪**：可借鉴 SCARF 的阶段复用布局；仅在多条数据流容易混淆时启用[视觉指南](visual_style.md)中的路径追踪配色，模块以白底为主，并在流向不易辨别处标注所属阶段。
- **最佳适用场景**：浮点/定点算术单元（如 FP17 加法器、FFT、密码学核）、张量/向量执行流水线、脉动阵列、3DGS 与神经网络专用计算引擎。

---

### 5. SoC 总线脊柱与众核层次拓扑（SoC Fabric & Manycore Hierarchy）

- **代表作参考**：`opentitan_earlgrey_architecture.svg`、`nvdla_architecture.svg`、`corundum_architecture.svg`、`mempool_architecture.png`、`snitch_architecture.png`
- **核心视觉手法**：
  - **中心互联脊柱（Crossbar / Bus Matrix Spine）**：
    - 在多主多从 SoC 中，把片上总线或交叉开关画成贯穿画布的横条或竖条脊柱，所有主设备（CPU Core、DMA、Debug Loader）和从设备（ROM、SRAM、UART、SPI、GPIO、Timer）沿脊柱两侧整齐插接，以极短的正交箭头直连脊柱，彻底避免跨画布的杂乱交叉长线。
    - 例如 OpenTitan Earl Grey：用一条横向 `TL-UL Crossbar` 连接主处理器、ROM/SRAM 与高速安全外设，再桥接一条纵向 `TL-UL Crossbar` 挂载低速外设与右侧 `Always-On Power Domain`；模块底色编码时钟域（150 MHz / 96 MHz / 24 MHz），大外框编码电源域。
    - 例如 Headless NVDLA Core：顶部横贯 `Configuration interface block`（接外部 `CSB / interrupt`），左侧纵贯 `Memory interface block`（接外部 `DBB interface`），右侧自上而下依次排列 `Convolution buffer -> Convolution core -> Activation engine (SDP) -> Pooling engine (PDP) -> Local resp. norm (CDP) -> Reshape (RUBIK) -> Bridge DMA`——既清晰呈现各引擎统一挂载在左侧访存脊柱上，又通过引擎间的竖向短箭头表达直通流水次序。
  - **嵌套与多协议分流**：如 Corundum 网卡按 `Host -> FPGA -> Interface -> Port -> MAC / SFP` 逐层嵌套。仅当多协议共用通道、分轨后仍难追踪时再启用 Palette D，并在图例中以短线样本标注协议名。
  - **众核多尺度递进（Tile -> Group -> Cluster -> System）**：如 MemPool 将四个层级从左到右一字排开，用弯曲交叉束表现 Group 间全互联拓扑；Snitch 在左侧精细解剖单个 `Core Complex (Integer Core + FPU Subsystem)`，右侧展示 `CC 0 ... CC N-1` 如何经多体交叉开关访问共享 `TCDM` 并扩展至 `Cluster 1 ... Cluster K-1`。
- **最佳适用场景**：RISC-V / ARM MCU 与安全 SoC（如 TinyRISCV）、高吞吐网络/存储控制器、NoC 与多簇众核系统。

---

## 二、硬件类型到设计范式的选型速查表

在 **Step 2（策划构图）** 中，可参照下表快速选定主构图骨架与高价值组合技法：

| 目标 RTL 硬件形态 | 首选主构图范式 | 推荐叠加的视觉技法 | 典型反模式（务必规避） |
|---|---|---|---|
| **MCU / 外设总线型 SoC**<br>（如 `TinyRISCV` SoC、OpenTitan） | **范式 5：中心总线脊柱** + **范式 2：核心并排放大** | 顶层用横/纵 `Bus Matrix` 脊柱对齐主从设备；右侧或下方并排放大 CPU Core 内部流水线 | 把 RIB/AXI 互联画成普通小方框塞在角落，导致十余个模块拉出大量交叉长线 |
| **顺序 / 超标量 / 乱序处理器核**<br>（如 `BOOM`、`CVA6`、`Ibex`） | **范式 1：流水线功能域色带流** | 按 `Fetch -> Decode -> Issue/Execute -> Mem/WB` 分色带；`RegFile` / `Cache` 顶置或侧置；可选模块用虚线框区分 | 不按流水级顺序排布，把 `if_id`、`id_ex` 锁存器画成与 `ALU` 等大的杂乱孤立卡片 |
| **算术数据通路 / HLS 生成核心**<br>（如 NVDLA `HLS_fp17_add`、密码学算子） | **范式 4：领域微图元微架构** + **范式 1：阶段流** | 内联剥离 HLS 接口空壳；用圆圈算子（`+`/`<<`/MUX）画出指数差、尾数对齐、加减、前导零规格化流水线；顶部配紧凑 Stall/FSM 虚线控制 | 照搬 HLS 生成的 `*_rsci_unreg_inst`、`*_wait_ctrl` 命名绘制网表框图，完全掩盖算术原理 |
| **流式接口 / 协议外设控制器**<br>（如 Occamy `spi_host_core`、UART、DMA） | **范式 1：对称收发数据流** + **范式 4：FIFO/移位微图元** | 左侧对齐 Host 侧 `TX / RX / Cmd` 通道，中间对称排布 `TX Packer`、`FSM`、`RX Merger`，右侧汇总 `Shift Reg` 与片外物理总线 | 为仅包裹单一 `prim_packer_fifo` 的薄包装器单独开设空洞的 Zoom-In 放大面板 |
| **AI / 视觉 / 稀疏计算加速器**<br>（如 `SCARF`、`SpAtten`、`HybridDNN`） | **范式 3：编号数据流** 或 **范式 2：多级放大** + **范式 4** | 用二维 PE/MAC 网格表示阵列，就近标注并行维度和重复倍数，以阶段色（`S1`–`S4`）或编号引导读者追踪回路 | 把 `generate` 展开的 32 个通道全部平铺画出，或遗漏关键片上 SRAM 容量与位宽标注 |
| **多核计算簇 / 片上网络（NoC）**<br>（如 `MemPool`、`Snitch`、`Neural-PIM`） | **范式 5：众核多尺度递进** + **范式 2：局部解剖** | 精细解剖 1 个代表性 `Core / Tile`，其余用 `CC 0 ... CC N-1` + `Xbar` + 多体 `SRAM Banks` 表达扩展规律 | 只画顶层一排完全相同的 `Tile 0 ... Tile 15` 空框，未交代单个 Tile 内部结构 |
