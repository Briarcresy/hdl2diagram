# 可选硬件图元库

从 Skill 根目录用 `PYTHONPATH="$PWD/scripts" python3 draw.py` 运行自己的脚本。只依赖 Python 标准库。下面的虚构数据通路演示接线，不代表任何待画设计。

```python
from svg_components import Drawing

d = Drawing(760, 220)
a = d.fifo(32, 90, "Input FIFO", slots=4)
b = d.module(298, 89, "Scale")
c = d.sram(564, 77, "Output SRAM", banks=2)
d.arrow(a.port("right"), b.port("left"))
d.arrow(b.port("right"), c.port("left"), bus=True)
d.text(513, 107, "32 bit", 14)
d.save("arch.svg")
```

- 坐标取外包框左上角。模块可指定 `w, h, role`，角色为 `compute`、`memory` 或 `control`。空标签允许自绘内部结构。`text` 使用中心坐标。
- `grid(x,y,label,cols,rows)` 可画寄存器组或分格条，`pe_array(x,y,cols,rows)` 画计算阵列。FIFO 槽数、银行数和 PE 数需有 RTL 依据。数量未知时用普通模块。大阵列用代表性局部配真实总数，避免把示意格数误作实际容量。
- `mux(x,y)` 是 60×88 梯形，输入取左边的 0.25、0.75 两处。`operator(x,y,"+")` 是直径 48 的圆。圆和梯形斜边只用中点端口。
- `port("top",0.3)` 表示上边从左起 30%。侧边自上向下计。默认中点。`arrow(source,target,via=[(x1,y1),(x2,y2)],control=True)` 用指定拐点画控制虚线。数据线默认实线，`both=True` 为双向。不会自动避障，先给走线留出通道。画自定义图元可直接向 `d.root` 加 ElementTree 元素。

## 走线检查范围

`svg_check.py --svg arch.svg --bbox-check` 借助 Inkscape 测量文字和形状边界。警告默认不阻止输出，`--strict` 将警告视为失败。查看 JSON 的 info 确认是否跳过检查。

检查直线、折线和单段路径序列 M/L/H/V（含相对命令），支持直接 marker、内联样式和简单类选择器。无箭头的 path 可标 `data-wire="true"`。曲线、变换、复杂 CSS 和多子路径请目检。距离使用 viewBox 单位。

- 悬空箭头：箭头端点离形状包围框边缘超过 6 时，检查是否缺少连接。画布边缘 6% 与底部同行图例有豁免。确实通向外部或仅作图例的线可设 `data-role="external"` 或 `data-role="legend"`。
- 重叠：同轨至少 6 个单位时，独立通道分轨，共用总线只画一次并标明分支。
- 穿字：移开线段或文字。文字有不透明底衬时仍可能提示，请看渲染结果。检查不判断硬件语义，也不能保证所有端点都连到正确对象。
