# 设计模式

让设计者从图上定位到源码，也能从任意实例端口反查接线。设计图以当前参数和宏展开的 RTL 为依据，不用于证明综合后网表等价。不要套用展示模式的英文概念命名、合并重复单元或隐藏代码标识符的规则。

## 单层互联图

先执行技能入口中的完整解析命令。省略 `--scope` 时画顶层。仅当用户指定子层时才加该选项，用完整实例路径，例如 `--scope 'top.lane[1].dst'`，保留父层给出的参数。不要用特化后的内部类型名代替实例名。

```sh
python3 "$SKILL_DIR/scripts/design_view.py" --ir "$RUN/hardware.json" -o "$RUN/view.json"
python3 "$SKILL_DIR/scripts/render_design.py" --view "$RUN/view.json" -o TOP.design.svg
python3 "$SKILL_DIR/scripts/design_check.py" --ir "$RUN/hardware.json" --view "$RUN/view.json" --svg TOP.design.svg --strict
```

临时视图（Design IR）保存作用域、图元、端口绑定、网络端点和未确认项。绘图脚本只读取视图，不改 RTL 事实。要调整布局，重新生成到新文件。比如 `--columns '[["pc_inst","if_id"],["id_ex"],["ex_mem"],["mem_wb"]]'` 按从左至右的顺序把所列实例安排到指定列，其他图元自动排布。使用当前作用域内的实际实例名，每个名字只列一次。

## 分页与逐层展开

用户需要整套图纸时，用以下命令代替单层渲染。默认每页最多 32 个图元，单个模块不拆开。只有选用 `--recursive` 才会展开指定作用域下的全部实例；大型工程先选定目标子树，避免生成无关图纸。只想把一层拆成多页时去掉 `--recursive`。

```sh
python3 "$SKILL_DIR/scripts/design_book.py" --ir "$RUN/hardware.json" --recursive --page-size 32 -o TOP.design
python3 "$SKILL_DIR/scripts/design_book.py" --ir "$RUN/hardware.json" --recursive --page-size 32 --check TOP.design --strict
```

目录须尚不存在。交付其中的 `index.md` 和各页 SVG；对应 PNG 按需导出。实例框中的 `p.` 指向内部详图首页，跨页网络的标号和目标页写在页脚，具体端口按索引查找。改动 SVG 后用相同作用域、深度和分页参数重新核对。图册只要有一页待核实，整册就不能称为全部通过。

## 读图与核对

- 蓝色框第一行是实例名，第二行是 RTL 模块类型，随后列出有效参数。灰色框是当前作用域的边界，从内部看父模块输入是信号源。绿色框代表局部赋值、运算或过程，不计作模块实例。行为块只表达整体读写依赖，需通过源码位置核实时序和条件。
- 端口保留原名、方向和已知位段。实参与端口不同就另列网名或表达式。`NC` 表示确认未接；`?` 表示尚未核实。不要将常量、切片、位宽转换、加法或选择运算画成裸线。实例化数组与生成块保留下标。
- 实心分支点表示连接，普通交叉不连接。长线、高扇出、切片、双向信号等可通过两端相同的 `W数字` 追踪。网络标号只在本作用域内有效；不同层同名线网不自动相连。总线按实际成员和位段核对。
- `mem [0:15] × [7:0]` 代表下标为 0 至 15、每项 8 位的非打包数组。`bits(x)` 按打包后的位号定位。不同过程写同一个数组时，只有确定写入区域互不重叠，才按分段驱动处理。
- 对照本层 RTL，至少追踪一条主要数据线和一条分支或反馈。抽查同类型实例、时钟复位、条件编译和未接端口。叶模块保留边界及可确认的局部逻辑；若解析未覆盖内部实现，明确说明。
- 查看原尺寸图及局部放大图。标题、端口、网络标签与线端应一一对应。几何检查可单独运行 `svg_check.py --svg TOP.design.svg --design --bbox-check --strict`，不要启用 `--warn-instance-names`。

## 验收及异常

`design_check.py` 从完整 IR 重新构建预期视图，同时独立读取图上的文字、端口锚点、网络标号和正交线段。它只支持本工具的 SVG 结构，额外变换或自定义图元可能无法复核。保持 `data-from`、`data-to` 指向真实 SVG 锚点 ID，并保留 `data-node-id`、`data-pin-id` 和 `data-net-id` 的对应关系。修改图面后重新核对。

| 状态 | 交付原则 |
|---|---|
| `verified` | 本次 IR、指定范围的视图和可检测的图面一致。仍要用源码核实关键连接 |
| `partial` | 有未确认项或跳过了边界检查。查阅诊断，能修的先修，其余标为参考图并列明原因 |
| `failed` | 出现结构或接线错误。修正并重新检查，不作完成图交付 |

默认仅失败返回非零；`--strict` 对部分核对也返回非零。`--skip-bbox` 只供快速调试。无法解析时按[配置排查表](arch_ir_schema.md#troubleshooting)修复输入；仍失败时仅提供能从源码逐项核实的局部图，说明核对边界，不可伪造完整接线或悄悄切换展示模式。
