# 按构图问题选图

先用 RTL 确定真实结构，再从下表选一张。用读图工具打开链接对应的本地图片（路径相对本文件）。只有第二张能解决另一个具体问题时才追加。无需下载论文或读取项目外的图库。无读图工具时，按表内描述构思并如实说明未目检。

| 想让读者看懂什么 | 打开范例 | 观察与迁移 |
|---|---|---|
| 整机、重复单元与内部机制怎样逐级放大？ | [HybridDNN](figures/hybriddnn_architecture.png) | 三栏并排放大：系统顶层 → 计算模块 → 核心阵列；用无箭头虚线从选中边界引向下一栏，阵列用省略号表示重复，空白角配三线参数表交代并行维度。迁移时只借层级与引导方式，配色仍优先按[视觉指南](visual_style.md)控制。 |
| 阵列与 Tile 内部机制怎样补充对照？ | [Neural-PIM](figures/neural_pim_architecture.png) | 左上阵列用省略号表示重复，左下展开一个 Tile，右侧再解释内部结构；作为多级放大的备选参考。每次放大只选一个对象，在两侧重复同一短名称或颜色。 |
| 并行单元怎样共享存储和带宽？ | [SCARF](figures/scarf_architecture.png) | 上沿放缓冲区，下方并排展开计算域。用一条示例 lane、少量阵列单元和真实倍数表达并行。只给需要追踪的流着色，不必沿用原图的密度。 |
| 数据经过哪些阶段，哪里暂存？ | [3DGS](figures/3dgs_realtime_architecture.png) | 主路径横向推进，共享访存沿上方展开，局部 SRAM 紧邻消费者。把共享总线和相邻阶段传递分开，避免误读为所有阶段均串行访存。 |
| 计算结果如何影响下一轮输入？ | [SpAtten](figures/spatten_architecture.png) | 上部表现算术主链，下部留给回传和筛选，编号辅助追踪非线性顺序。只在转折或回访点编号，简单直通路径无需编号。 |
| 怎样用克制的单色系完成多级阵列与算子展开？ | [DeltaFlow](figures/deltaflow_architecture.jpeg) | 灰白结构 + 浅蓝模块 + 饱和蓝焦点算子，四栏按 (a) 系统 → (b) 子阵列 → (c) PE → (d) 辅助单元递进；用 `(b)/(c)/(d)` 短标对应被放大子块，用叠片、省略号阵列、延时链格子与梯形 MUX 承载微架构细节。 |

**迁移检查**：借用空间关系与视觉编码，重新绘制自己的架构。放大引导线不用数据箭头。阵列中的省略号代表真实重复，单实例直接画一份。每条反馈都要能指出源、目的和影响；宁可省略不确定的次要路径，也不要照抄范例中的连接。禁止把参考图直接嵌入交付 SVG。

## 图片来源与授权

下列图片 沿用本地图库中从论文页面裁取的图像，保留原图内容。页码按 PDF 计。各图按各自标明的许可分发，署名仅对应各自的论文插图。

- **HybridDNN** · 沿用本地图库 [arXiv:2004.03804v1](https://arxiv.org/pdf/2004.03804v1#page=3)，第 3 页图 3。公开发布仓库前请核对原论文作者与许可协议。
- **Neural-PIM** · Weidong Cao, Yilong Zhao, Adith Boloor, Yinhe Han, Xuan Zhang, Li Jiang. [Neural-PIM: Efficient Processing-In-Memory with Neural Approximation of Peripherals](https://arxiv.org/pdf/2201.12861v1#page=8)，第 8 页。[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
- **SCARF** · Zirui Ma, Zhihua Fan, Haibin Wu, Wenxing Li, Fulin Zhang, Dongrui Fan, Xiaochun Ye, Wenming Li. [SCARF: A Scene-Adaptive Depth-Guided G-3DGS Encoder Accelerator with Semantic Reuse and Fused Dataflow](https://arxiv.org/pdf/2611.02365v1#page=7)，第 7 页。[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
- **3DGS** · Fang-Chi Chang, Tian-Sheuan Chang. [A 129FPS Full HD Real-Time Accelerator for 3D Gaussian Splatting](https://arxiv.org/pdf/2604.10223v1#page=5)，第 5 页。[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
- **SpAtten** · Hanrui Wang, Zhekai Zhang, Song Han. [SpAtten: Efficient Sparse Attention Architecture with Cascade Token and Head Pruning](https://arxiv.org/pdf/2012.09852v3#page=6)，第 6 页。[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
- **DeltaFlow** · 用户新增的本地参考图（图注为 `Fig. 2. DeltaFlow architecture.`）；暂未登记论文链接与许可协议，公开发布仓库前请核对来源授权。
