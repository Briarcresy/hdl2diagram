# 参考图清单

每次动笔前，必须由 `illustration` 本人逐张打开并查看下面全部参考图——只看索引表、找别人代看或沿用上次记忆都不算数。如果某张图打不开，先换工具重试；实在看不了就回报 `coordinator`，等看完再画。是否借鉴、借鉴哪部分布局或视觉编码，完全由你自主决定。

| 核心构图问题 | 参考范例 | 观察重点与迁移要点 |
|---|---|---|
| 整机、重复单元与内部机制如何逐级 zoom-in？ | [HybridDNN](../../assets/figures/hybriddnn_architecture.png) | 三栏依次展示系统顶层、计算模块与核心阵列，省略号表重复单元；用无箭头虚线衔接各栏，规格直接标在阵列旁，角落可留白。配色见[视觉指南](visual_style.md) |
| 阵列与 Tile 内部机制如何补充对照？ | [Neural-PIM](../../assets/figures/neural_pim_architecture.png) | 左上阵列用省略号表重复，左下展开单个 Tile，右侧进一步解剖内部结构；每次 zoom-in 只聚焦一个对象，两侧复用同一短名或色标 |
| 并行单元如何共享存储与带宽？ | [SCARF](../../assets/figures/scarf_architecture.png) | 上方置共享缓冲，下方并排展开计算域，以单条代表 lane、少量代表单元加真实倍数表达并行规模；只给需追踪的数据流着色，不必照搬原图密度 |
| 数据流经哪些阶段、在何处暂存？ | [3DGS](../../assets/figures/3dgs_realtime_architecture.png) | 主路径横排，共享访存沿顶部展开，局部 SRAM 紧邻消费单元；共享总线与级间直传清晰分离，避免误读为每级都串行访存 |
| 计算结果如何回流影响下一轮输入？ | [SpAtten](../../assets/figures/spatten_architecture.png) | 上部算术主链、下部回传与筛选回路，用序号辅助追踪非线性执行顺序；仅在转折点或回访节点编号，简单直通不编号 |
| 如何用克制单色系完成多级阵列与算子展开？ | [DeltaFlow](../../assets/figures/deltaflow_architecture.jpeg) | 灰白结构 + 浅蓝模块 + 饱和蓝焦点算子，四栏按 `(a)` 系统 → `(b)` 子阵列 → `(c)` PE → `(d)` 辅助单元递进；用短角标对应放大子块，以叠片、省略号阵列、延时链方格与梯形 MUX 承载微架构细节 |
| 如何突出已有架构中的改动？ | [GauRast](../../assets/figures/gaurast_architecture.png) | 左侧并排对比改动前后 GPU，右侧展开增强的光栅化模块与 PE；用同一强调色标改动位置，虚线框标放大范围 |
| 多条计算路径如何共用存储并呈现顺序？ | [STAR](../../assets/figures/star_architecture.png) | 顶部并列片上 SRAM，左侧片外 DRAM，右侧分区展开计算阵列；带编号箭头串联跨区 dataflow |

## 借鉴后必须核对

- **资源归属**：参考图若为阵列共享缓冲，而当前设计每个 Tile 有私有缓冲，必须把缓冲移入 Tile；单个实例不加省略号。
- **真实连接**：按当前 RTL 重新核实每条回路的源端、目的端与作用——只借鉴布局与视觉编码，不复制图像、参数或连线。zoom-in 标记统一按[分层放大指南](../architecture/patterns.md#zoom-plan)处理。
