---
name: rtl2diagram
description: 从 Verilog 或 SystemVerilog 源码生成可追溯的 SVG 模块架构图，适用于查看层级连接、折叠总线、展开关键子模块和校验图中连线。
---

# 生成并校验架构图

确定性脚本负责解析、渲染和校验。Agent 只编写语义标注，确保每条连线都能追溯到解析结果。以下命令在技能目录执行。

## 1. 解析源码

将示例中的顶层名和源码目录换成实际输入。解析器通过 Verilator 提取层级、端口和连接。

```sh
python3 scripts/parse_verilog.py --top top -o ir_raw.json rtl/
```

源码目录与输入树中的头文件目录自动参与搜索。可重复使用 `-I 目录` 和 `-D 宏名=值`，例如 `-I rtl/include -D WIDTH=32`。

核对 `top_module` 和 `parse_warnings`。若顶层或文件集有误，修正输入后重新解析。始终只读 `ir_raw.json`，不得手工补边或修改摘要。

## 2. 编写标注

按 [IR 规范](references/arch_ir_schema.md) 创建 `ir_annotations.json`。使用相同的 `schema_version`，原样复制完整的 `raw_digest`，以便拒绝过期标注。

- 根据模块名、端口和连接判断职责。按[视觉规范](references/visual_style.md)填写 `module_defaults`，仅在实例用途不同时用 `instance_overrides` 覆盖。用 `groups` 组织同一作用域内的实例。**所有展示在图面上的字段（`role`、`summary`、`label`、`groups[].label`）必须使用简洁英文，不含中文字符，且渲染结果不输出顶部主标题。**
- 按[总线规则](references/bus_patterns.md)填写 `bus_groups` 和 `global_signals`。只引用已有边 ID，反向 `ready` 与正向数据分开。未归组的边默认直画。
- 在 `expand_modules` 中列出需要放大的实例名，确认对应模块有独立作用域。无需展开时用空数组。

复杂设计可参考 [TinyRISCV 完整示例](test_cases/README.md)，使用 `layouts` 排列互联和外设，用 `edge_labels` 标明直画信号。所有路径仍由脚本根据事实层端点计算。

## 3. 渲染

传入两份 JSON，生成 `arch.svg` 和旁表 `diagram_map.json`。保留旁表，供校验器将图元与原始连接逐项对应。

```sh
python3 scripts/render_diagram.py --raw ir_raw.json --annotations ir_annotations.json -o arch.svg --map diagram_map.json
```

## 4. 校验与修复

传入原始文件、标注、旁表和 SVG。核对每条边恰好直画、折叠或隐藏一次，并检查 SVG XML、唯一 ID、端点和可见图元。

```sh
python3 scripts/verify_diagram.py --raw ir_raw.json --svg arch.svg --map diagram_map.json --annotations ir_annotations.json
```

校验失败时按报错定位作用域和边 ID，修正 `ir_annotations.json` 后重新渲染并校验。摘要不符时依据当前原始文件重新标注，避免沿用失效的 ID。若错误来自脚本或环境，报告具体报错，不手改 SVG 或旁表。仅在校验通过后交付 SVG 与旁表，并说明仍存在的解析警告。
