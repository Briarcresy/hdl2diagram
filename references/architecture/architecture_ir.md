# Architecture IR 交接规范

Multi-Agent 协作时，`architecture` 按[抽象原则](abstraction.md#scope)精读源码、做取舍，将必画内容与源码依据写入 `out/architecture.json`。`illustration` 负责布局与视觉造型，`semantic` 回到 RTL 验证这些取舍。

<a id="example"></a>
## 最小示例

以下三级流水线每级并行寄存两路 8-bit 数据。源码中按末级到首级声明实例，主路径则按真实数据流向排列。本例已在请求中指定配置。文件名、行号与内容须替换为实际证据。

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

<a id="fields"></a>
## 从源码到 Architecture IR

核实顶层、编译输入、宏、参数与生效的分支。可精读 `project/` 或在私有目录按需[解析 HDL](../analysis/hdl_frontends.md#options) 或[查询 Hardware IR](../analysis/hardware_ir.md#query)。已有 `in/hardware.json` 时优先复用。结构摘要仅用于定位，关键行为回源码查证。

需要生成完整 IR 时，在 `project/` 中运行 `python3 "$SKILL_DIR/scripts/cli.py" analysis parse --snapshot-root . --top TOP -f files.f -o "$TMP/hardware.json"`。替换实际顶层和文件列表，`TMP` 为快照外的私有临时目录。

按目标阅读尺寸提炼主路径、资源归属、共享条件、暂存与反馈。默认总览配局部放大，单一层级或放大无新增信息时用单幅图。布局交给绘图者。提交一份[示例格式](#example)的 `out/architecture.json`，版本为 `architecture/1`，供两种语言共用。

- 从 `in/request.json` 复制 `job` 和已指定的 `scope`。`scope` 为 null 时填核实的顶层名。`config` 为 null 时必须在 IR 中用 `config` 写明有效配置（如“默认参数，无额外宏”）。配置与需求冲突或有实质歧义时交协调者确认。
- `focus` 概括读者应看懂的机制；`label` 为建议图面术语，其余说明供下游角色阅读。
- `blocks` 与 `links` 只列必画的架构单元与有向连接。`id` 在两表间全局唯一，以英文字母或下划线开头，后续允许字母、数字、`_`、`.`、`-`；连接的 `from`/`to` 引用单元 `id`。
- 每项 `rtl` 至少指向一处源码（相对 `project/` 的路径加行号或闭区间，可结合 `snapshot.base` 与 Hardware IR 定位）。脚本校验文件与行号存在性，证据是否支撑结论由 `semantic` 核实。
- 表达数量、共享或例外时，可附加正整数 `count`、共享方 ID 数组 `shared_by` 及 `notes`（说明复用条件、层级、位宽或省略依据）。共享资源只列一次；控制、反馈、bypass 与反压按真实方向另列连接。
- `main_path` 为一条连续主路径的连接 ID 序列，其他通路保留在 `links`；单元间确无连线时 `links` 与 `main_path` 均为空数组。示例不限定几何布局。
- `checks` 记录一次正常操作与一个改变结果或可达性的 corner case；`unknowns` 列出无法核实且影响读图的事项（无则填 `[]`）。`illustration` 发现缺失事实时回报 `coordinator`，禁止自行脑补连线。

### 传递展开范围

用现有字段交接[展开深度决策](abstraction.md#scope)：
- 在 `focus` 写清主层级与核心问题，在重点单元的 `notes` 中写明展开到哪一层、哪些外围细节已合并（层级编号仅用于协作，不画进图里）。示例：“以 L2 展示访存路径，局部展开 L3 的共享端口仲裁，让读者看清两路请求同时到达时谁等待。”
- 需要独立辨认的 MUX、缓冲或反馈**必须**写入 `blocks` / `links` 并附源码依据，不能只写在 `notes` 里。
- `illustration` 可微调布局与标注；若必须增删单元、连接或修改共享关系，须回报 `coordinator` 退回 `architecture` 修订，**禁止**用隐藏图元或空 ID 绕过校验。

<a id="ids"></a>
## 从 Architecture IR 到 SVG

将单元 `id` 放在对应图形或 `<g>` 上，连接 `id` 放在对应 `<path>` 或线组上（单组可包含多段正交线与分叉）。可按需补充端口、符号与 zoom-in 细节，遵循 [SVG 硬性规范](../../SKILL.md#svg-rules)。`id` 仅用于自动核对，无需渲染到画面。

```svg
<path id="firstHop" d="M 180 80 H 260" data-from="pair1" data-to="pair2"
      stroke="#34506a" fill="none" marker-end="url(#arrow)"/>
```

`data-from` / `data-to` 可选，可指向单元或具体端口。脚本只核对主要 ID 与端点匹配，不保证箭头方向、可见性或语义属实，仍须按[审查流程](../collaboration.md#review)人工复核。
