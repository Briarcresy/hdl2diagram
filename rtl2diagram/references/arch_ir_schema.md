# IR 数据结构规范（`ir_raw.json` + `ir_annotations.json`）

为从根本上杜绝 Agent 在语义标注阶段篡改模块或虚构连线，本 Skill 将中间表示拆分为两份职责隔离的 JSON 文件：

1. **`ir_raw.json`（确定性事实层）**：由 `scripts/parse_verilog.py` 调用 `verilator --json-only` 自动生成，附带规范化内容摘要 `raw_digest`（SHA-256）。**Agent 只读，严禁修改**。
2. **`ir_annotations.json`（语义标注叠加层）**：由 Agent 根据 `SKILL.md` 与 `references/` 生成，必须绑定 `raw_digest`，仅声明分组、功能配色、总线折叠、全局信号隐藏和并排放大钻取列表。
3. **`scripts/render_diagram.py`**：同时读取 `ir_raw.json` 与 `ir_annotations.json`，校验 `raw_digest` 一致后生成 SVG 与旁表映射 `diagram_map.json`。
4. **`scripts/verify_diagram.py`**：校验 `ir_raw.json`、`ir_annotations.json`、`diagram_map.json` 与最终 SVG 的边级守恒关系，确保零漏连、零多连、零幻觉。

---

## 一、`ir_raw.json` 结构

```json
{
  "schema_version": "2.0",
  "parser": {
    "frontend": "verilator --json-only",
    "version": "Verilator 5.050 ..."
  },
  "source_files": ["path/to/top.v"],
  "top_module": "top",
  "raw_digest": "sha256:...",
  "modules": {
    "top": {
      "name": "top",
      "orig_name": "top",
      "level": 1,
      "loc": "e,18:8,18:11",
      "parameters": [
        { "name": "W", "width_bits": 32, "range": "31:0" }
      ],
      "ports": [
        { "name": "clk", "direction": "input", "width_bits": 1, "range": null, "var_type": "WIRE" },
        { "name": "in_a", "direction": "input", "width_bits": 8, "range": "7:0", "var_type": "WIRE" }
      ],
      "instances": [
        {
          "instance_name": "u_alu",
          "module_type": "alu",
          "orig_module_type": "alu",
          "loc": "e,25:22,25:27",
          "pins": [
            {
              "port": "a",
              "direction": "input",
              "kind": "net",
              "refs": ["in_a"],
              "raw_expr": "in_a",
              "width_bits": 8
            }
          ]
        }
      ]
    }
  },
  "scopes": {
    "top": {
      "module": "top",
      "nodes": ["top", "u_alu", "u_reg"],
      "edges": [
        {
          "id": "top::e0",
          "net": "alu_y",
          "width_bits": 8,
          "from": { "instance": "u_alu", "port": "y", "module": "alu", "kind": "instance" },
          "to": { "instance": "u_reg", "port": "d", "module": "reg_buf", "kind": "instance" },
          "direction": "directed",
          "kind": "point_to_point"
        }
      ],
      "assigns": [
        { "lhs": "out_bus", "rhs_refs": ["alu_y"] }
      ]
    }
  },
  "parse_warnings": []
}
```

### 关键设计约束
- **空接端口**：`exprp` 为空的端口标记为 `kind: "unconnected"`，**不生成任何边**，彻底消除空名网络假边。
- **方向语义**：`input` 仅作宿（sink）、`output` 仅作源（source）；`inout` 标记为 `direction: "bidirectional"` 并单独建模，不伪造单向数据流。
- **多层级支持**：`scopes` 为每个包含子模块例化的模块独立生成一份单层 `nodes` 与 `edges`，天然支撑并排放大钻取（Side-by-Side Zoom-In）。
- **`raw_digest`** 只覆盖四个必需字段 `schema_version`、`top_module`、`modules`、`scopes` 及其完整内容，保留数组顺序和嵌套的 `loc` 字段。将这四项组成对象，用 `json.dumps(..., sort_keys=True, separators=(",", ":"), ensure_ascii=False)` 序列化，再对 UTF-8 字节计算 SHA-256，结果为 `sha256:` 加小写十六进制摘要。
- `parser`、`source_files`、`parse_warnings` 和 `raw_digest` 本身不计入摘要。渲染器与校验器均调用解析器的 `compute_canonical_digest` 重算结构摘要。校验器将结果分别与事实层、旁表及传入的标注比对。修改线网、端点或位宽仍会导致摘要不匹配。

---

## 二、`ir_annotations.json` 结构（Agent 生成）

```json
{
  "schema_version": "2.0",
  "raw_digest": "sha256:...",
  "title": "Top-Level Architecture",
  "expand_modules": ["u_comp"],
  "module_defaults": {
    "alu": { "category": "compute", "summary": "Arithmetic Unit" },
    "reg_buf": { "category": "storage", "summary": "Pipeline Register" }
  },
  "instance_overrides": {
    "u_alu": { "category": "compute", "role": "Adder", "group": "grp_datapath" }
  },
  "groups": [
    { "id": "grp_datapath", "label": "Datapath", "scope": "top", "members": ["u_alu", "u_reg"] }
  ],
  "global_signals": [
    { "net": "clk", "scope": "top", "kind": "clock", "edge_ids": ["top::e1", "top::e2"] }
  ],
  "bus_groups": [
    {
      "id": "bus_axi_r",
      "scope": "top",
      "label": "AXI-Lite Read",
      "protocol": "axi",
      "style": "bus",
      "edge_ids": ["top::e3", "top::e4"]
    }
  ]
}
```

### 边级守恒规则（`verify_diagram.py` 强制核验）
对于指定 `scope` 中的每一条原始边 `edge_id`：
- 必须**恰好归属以下三类之一**（不得重复、不得遗漏、不得虚构不存在的 `edge_id`）：
  1. **直画边**：未出现在 `global_signals` 与 `bus_groups` 中，在 SVG 中有唯一对应 `<g id="...">`；
  2. **折叠总线边**：归属某个 `bus_groups[].edge_ids`（要求组内边同向、同起止实例对），在 SVG 中由该总线边统一代表；
  3. **获准隐藏的全局信号边**：归属某个 `global_signals[].edge_ids`（如 `clk`、`rst_n`），在 SVG 图例中明确列出信号名与扇出负载数。
- **反向握手边保护**：`valid/ready` 握手中 `ready` 为反向边，不能与正向 `valid/data` 合并进同一个 `bus_group`。

### 真实工程扩展

- `source_files` 相对于所选源文件的公共父目录记录。迁移目录或更换 Verilator 版本后，只要四项结构字段一致，即可复用标注。仍须查看解析器版本、来源文件及警告，这些元信息不受结构摘要保护。
- `edge_labels` 是可选的直画边标注字典，以原始边 ID 为键，值如 `{"label":"Stall","style":"control"}`。已折叠或隐藏的边不能再写入该表。总线也可以用 `style` 指定 `control` 或 `return`，不改变方向、端点或归属。
- `layouts` 是可选的分域排版提示。每个作用域给出 `size: [宽, 高]` 和 `boxes: {实例名: [左, 上, 宽, 高]}`。单位为 10 像素，坐标为非负整数。提供布局的作用域须恰好列出所有实例，框体不得重叠。布线由脚本独立完成，标注不能指定连线坐标或新增节点。
- 完整示例见 [TinyRISCV 标注](../test_cases/open_source/tinyriscv/ir_annotations.json)。旁表中每个 `raw_edge_ids` 集合与标注逐组核对，并检查实例、展开列表、端点、全局扇出以及图例。
