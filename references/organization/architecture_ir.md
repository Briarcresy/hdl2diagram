# 展示图的架构交接

仅在多 Agent 绘制展示图时使用。架构师按[展示模式](../presentation_mode.md#architecture)读源码、做取舍，把要画的内容和依据写入 `out/architecture.json`。绘图者决定构图和造型，语义审查者回到 RTL 验证这些取舍。

## 最小示例

以下三级流水线每级并行寄存两路 8 位数据。实例在源码中按末级到首级声明，主路径按实际数据流排列。示例中的文件名、行号和内容需换成本次设计的实际证据。

```json
{
  "version": "architecture/1",
  "job": "从 in/request.json 原样取值",
  "scope": "stages",
  "focus": "两路数据在同一个上升沿同步推进，每级各有一对独立的寄存器。",
  "blocks": [
    {"id": "pair1", "label": "Input registers", "rtl": ["stages.sv:1-6", "stages.sv:13"]},
    {"id": "pair2", "label": "Middle registers", "rtl": ["stages.sv:1-6", "stages.sv:12"]},
    {"id": "pair3", "label": "Output registers", "rtl": ["stages.sv:1-6", "stages.sv:11"]}
  ],
  "links": [
    {"id": "firstHop", "from": "pair1", "to": "pair2", "label": "2 × 8 bits", "rtl": ["stages.sv:10-13"]},
    {"id": "lastHop", "from": "pair2", "to": "pair3", "label": "2 × 8 bits", "rtl": ["stages.sv:10-12"]}
  ],
  "main_path": ["firstHop", "lastHop"],
  "checks": {
    "normal": "首个上升沿采入的一对数值在第三个上升沿后到达输出。",
    "corner": "没有复位和使能，流水线填满前不能假定输出为零。"
  },
  "unknowns": []
}
```

## 填写与复核

- `job` 和 `scope` 原样取自 `in/request.json`。`focus` 概括读者要理解的机制。`label` 是图中建议使用的术语，其余说明供工作者阅读。
- `blocks` 与 `links` 只列必须画出的架构单元和有向连接。`id` 在两张表间唯一，以英文字母或下划线开头，后续可用字母、数字、下划线、点和连字符。连接的 `from` 和 `to` 引用单元 ID。
- 各项 `rtl` 至少指向一处源码，格式为相对 `project/` 的路径加行号或闭区间。可结合 `snapshot.base` 与 Hardware IR 中的相对文件名定位。脚本检查文件和行号，证据是否支持结论由语义审查者判断。
- 需要表达数量、共享或例外时，可给单元写正整数 `count`、使用它的其他单元 ID 数组 `shared_by`，用 `notes` 说明复用条件、层级、位宽或省略依据。共享资源只列一次。控制、反馈、旁路和反压按真实方向另列连接。
- `main_path` 是一条连续主路径的连接 ID 序列。其他通路仍保留在 `links`。单元间确无连线时使用两个空数组 `links` 和 `main_path`。按真实硬件组织图面，示例不限定布局。
- `checks` 写一次正常操作和一个改变结果或可达性的边界情况。`unknowns` 列出无法确认且影响读图的事项，无则填 `[]`。绘图者遇到缺失的事实应反馈协调者，不能自行补接。

### 交接展开范围

用现有字段传递[详略决策](abstraction.md#scope)。在 `focus` 中写明主层级和要解释的机制，在重点单元的 `notes` 中说明展开到哪一层、哪些外围细节已合并。层级编号仅供协作，不作为图中文字。例：“以 L2 展示访存路径，局部展开 L3 的共享端口仲裁。读者应能判断两路请求同时到达时谁等待。”

需要独立辨认的选择器、缓冲或反馈必须列入 `blocks` 或 `links` 并给出源码依据，不能只写在备注里。绘图者可调布局和标注。若必须增删单元、连接或改变共享关系，向协调者指出具体位置和影响，退回架构师修订后再画，不得以隐藏图元或保留空 ID 代替。

<a id="ids"></a>
## 从架构视图到 SVG

将单元 ID 放在对应图形或组上，连接 ID 放在对应路径或线组上。例如一组中可包含多段正交线和分叉。允许添加端口、说明性符号、局部放大等细节，遵循[展示图硬性要求](../presentation_mode.md#presentation-rules)。ID 仅用于核对，无需显示在画面上。

```svg
<path id="firstHop" d="M 180 80 H 260" data-from="pair1" data-to="pair2"
      stroke="#34506a" fill="none" marker-end="url(#arrow)"/>
```

`data-from` 和 `data-to` 可选，可指向单元或更精确的端口。脚本核对主要 ID 和可比的端点，无法保证箭头可见、方向正确或标注属实。按[审查分工](../collaboration.md#review)继续核实。
