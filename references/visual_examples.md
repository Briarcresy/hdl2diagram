# 按构图问题选图

先通读 RTL 明确真实架构，再按构图需求从下表挑选一张范例，并用读图工具打开对应的本地图片（路径相对于本文件）。仅当需要解决另一个独立构图问题时，才追加第二张参考图；无需下载原论文或检索项目外图库。若缺少读图工具，则依据表内说明构思，并在交付时如实注明未做视觉目检。

| 核心构图问题 | 参考范例 | 观察重点与迁移要点 |
|---|---|---|
| 整机、重复单元与内部机制如何逐级放大？ | [HybridDNN](figures/hybriddnn_architecture.png) | 三栏依次展示系统顶层、计算模块和核心阵列，省略号表示重复单元。借鉴时用无箭头虚线衔接各栏，参数直接标在阵列旁。只有多种模式的并行维度用符号表示且无法就近标清时，才考虑原图的极简三线参数表。角落可留白，不另加行为表或说明。配色参见[视觉指南](visual_style.md)。 |
| 阵列与 Tile 内部机制如何补充对照？ | [Neural-PIM](figures/neural_pim_architecture.png) | 左上阵列以省略号表示重复，左下展开单个 Tile，右侧进一步解剖其内部结构，可作为多级放大的备选范式。每次放大仅聚焦一个对象，并在两侧复用同一短名或色标。 |
| 并行单元如何共享存储与带宽？ | [SCARF](figures/scarf_architecture.png) | 上方布置共享缓冲区，下方并排展开计算域，以单条示例 lane、少量代表单元与真实倍数表达并行规模。仅对需要追踪的数据流着色，不必照搬原图的信息密度。 |
| 数据流经哪些阶段、在何处暂存？ | [3DGS](figures/3dgs_realtime_architecture.png) | 主路径横向推进，共享访存沿顶部展开，局部 SRAM 紧邻消费单元。将共享总线与级间直传清晰分离，避免误导读者以为所有阶段均串行访存。 |
| 计算结果如何影响下一轮输入？ | [SpAtten](figures/spatten_architecture.png) | 上部呈现算术主链，下部布置回传与筛选回路，借助序号辅助追踪非线性执行顺序。仅在转折点或回访节点编号，简单直通路径无需编号。 |
| 如何用克制的单色系完成多级阵列与算子展开？ | [DeltaFlow](figures/deltaflow_architecture.jpeg) | 以灰白结构、浅蓝模块与饱和蓝焦点算子拉开层次，四栏按 (a) 系统 → (b) 子阵列 → (c) PE → (d) 辅助单元逐级递进；用 `(b)/(c)/(d)` 短标对应被放大子块，并以叠片、省略号阵列、延时链方格和梯形 MUX 承载微架构细节。 |

**迁移核查**：只借鉴范例的空间布局与视觉编码，结合当前 RTL 重新绘制架构。放大引导全图统一选用 HybridDNN 式角对角细虚线（无楔形底色、独立强调色）或纯角标对应（见[设计范式](design_patterns.md#zoom-plan)），绝不使用数据箭头，也不与控制虚线混淆；阵列省略号须对应真实重复结构，单实例直接绘制一份。每条反馈路径都须明确源端、目的端与作用机制；对无法确认的次要路径宁可省略，也绝不照抄范例连线。严禁将参考图直接嵌入交付的 SVG 中。

## 图片来源与授权

以下图片均取自本地图库中从原论文页面裁切的插图，内容保持原貌，页码按 PDF 页序计。各图依据各自标明的许可协议分发，署名仅归属于对应论文插图。

- **HybridDNN** · 取自本地图库，源自 [arXiv:2004.03804v1](https://arxiv.org/pdf/2004.03804v1#page=3) 第 3 页图 3。公开发布仓库前请核对原论文作者与许可协议。
- **Neural-PIM** · Weidong Cao, Yilong Zhao, Adith Boloor, Yinhe Han, Xuan Zhang, Li Jiang. [Neural-PIM: Efficient Processing-In-Memory with Neural Approximation of Peripherals](https://arxiv.org/pdf/2201.12861v1#page=8)，第 8 页。[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
- **SCARF** · Zirui Ma, Zhihua Fan, Haibin Wu, Wenxing Li, Fulin Zhang, Dongrui Fan, Xiaochun Ye, Wenming Li. [SCARF: A Scene-Adaptive Depth-Guided G-3DGS Encoder Accelerator with Semantic Reuse and Fused Dataflow](https://arxiv.org/pdf/2611.02365v1#page=7)，第 7 页。[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
- **3DGS** · Fang-Chi Chang, Tian-Sheuan Chang. [A 129FPS Full HD Real-Time Accelerator for 3D Gaussian Splatting](https://arxiv.org/pdf/2604.10223v1#page=5)，第 5 页。[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
- **SpAtten** · Hanrui Wang, Zhekai Zhang, Song Han. [SpAtten: Efficient Sparse Attention Architecture with Cascade Token and Head Pruning](https://arxiv.org/pdf/2012.09852v3#page=6)，第 6 页。[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
- **DeltaFlow** · 本地新增参考图（原图注为 `Fig. 2. DeltaFlow architecture.`）；暂未登记论文链接与许可协议，公开发布仓库前请核对来源与授权。
