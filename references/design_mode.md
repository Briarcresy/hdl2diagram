# 设计模式

让设计者从图上定位到源码，也能从任意实例端口反查接线。设计图以当前参数和宏展开的 RTL 为依据，不用于证明综合后网表等价。不要套用展示模式的英文概念命名、合并重复单元或隐藏代码标识符的规则。

当前作用域内显式实例化的位操作模块（如 `sign_extend`）也要保留实例名、模块类型和端口连接。直接写在端口绑定中的拼接或截取按原表达式核对，不另造实例。

[多 Agent 协作](collaboration.md#roles)时，结构整理者从同一份 Hardware IR 生成 Design IR，绘图者只读取 Design IR。图册由结构整理者用 `cli.py organization book --save-view` 交出分页视图，绘图者用 `cli.py visualization book --view` 读取，无需接触完整 IR。下文命令供单 Agent 连续执行，协作时按派工单替换输入和输出路径。

<a id="single"></a>
## 单层互联图

以下示例要求严格校验通过。缺少 Inkscape 或存在待核实项时，先核对诊断。可用[双语交付命令](environment.md#delivery)保留部分核对结论，明确告知用户范围。

单 Agent 先执行[完整解析命令](analysis/hdl_frontends.md#single)。省略 `--scope` 时画顶层。仅当用户指定子层时才加该选项，用完整实例路径，例如 `--scope 'top.lane[1].dst'`，保留父层给出的参数。不要用特化后的内部类型名代替实例名。

```sh
python3 "$SKILL_DIR/scripts/cli.py" organization design --ir "$RUN/hardware.json" -o "$RUN/view.json"
for lang in zh en; do
  base="TOP.design.$lang"
  python3 "$SKILL_DIR/scripts/cli.py" visualization schematic --view "$RUN/view.json" --lang "$lang" -o "$base.svg" || exit 1
  python3 "$SKILL_DIR/scripts/cli.py" validation design --ir "$RUN/hardware.json" --view "$RUN/view.json" --svg "$base.svg" --strict || exit 1
  python3 "$SKILL_DIR/scripts/cli.py" visualization export --svg "$base.svg" -o "$base.png" --dpi 144 || exit 1
done
```

临时视图（Design IR）保存作用域、图元、端口绑定、网络端点和未确认项。绘图脚本只读取视图，不改 RTL 事实。自动布局会优先排列时序实例间的数据通路，列次不代表时钟周期。需要调整时，重新生成到新文件。比如 `--columns '[["pc_inst","if_id"],["id_ex"],["ex_mem"],["mem_wb"]]'` 按从左至右的顺序把所列实例安排到指定列，其他图元自动排布。使用当前作用域内的实际实例名，每个名字只列一次。

<a id="book"></a>
## 分页与逐层展开

用户需要整套图纸时，用以下命令代替单层渲染。默认每页最多 32 个图元，单个模块不拆开。只有选用 `--recursive` 才会展开指定作用域下的全部实例；大型工程先选定目标子树，避免生成无关图纸。只想把一层拆成多页时去掉 `--recursive`。

```sh
for lang in zh en; do
  python3 "$SKILL_DIR/scripts/cli.py" collaboration book --ir "$RUN/hardware.json" --recursive --page-size 32 --lang "$lang" -o "TOP.design.$lang" || exit 1
  python3 "$SKILL_DIR/scripts/cli.py" validation book --ir "$RUN/hardware.json" --recursive --page-size 32 --check "TOP.design.$lang" --strict || exit 1
  for page in TOP.design."$lang"/*.svg; do
    python3 "$SKILL_DIR/scripts/cli.py" visualization export --svg "$page" -o "${page%.svg}.png" --dpi 144 || exit 1
  done
done
```

目录须尚不存在。分别交付两套图册的 `index.md` 和各页 SVG、PNG。实例框中的 `p.` 指向内部详图首页，跨页网络的标号和目标页写在页脚，具体端口按索引查找。目录中的“待核实的 RTL”列出未确认的硬件信息和所在页，几何校样结果另见命令输出。改动 SVG 后用相同作用域、深度和分页参数重新核对。图册只要有一页待核实，整册就不能称为全部通过。

<a id="inspect"></a>
## 读图与核对

每张设计图底部都列出四组图例。图例是通用说明，某些符号可能没有在本页出现。

| 图例 | 读法 |
|---|---|
| Blocks · 模块框 | 蓝色为模块实例，灰色为当前作用域的边界，绿色为局部赋值、运算或过程，紫色为单独绘出的接口实例。只有蓝框计入实例数。 |
| Signals · 信号 | 蓝色粗线为总线或数组，灰蓝细线为普通单比特信号，青绿色为时钟，橙红色为复位。颜色不表示有效电平或触发边沿。 |
| Ports · 端口 | 紫色数值为常量，灰色 `NC` 表示确认未接，橙色 `?` 表示方向、位宽、绑定或驱动待核实，`↔` 表示双向端口。 |
| Wiring · 接线 | 三角指向信号流向。交叉处有实心圆点才相连。同一作用域内，相同的 `W数字` 标识同一网络。图册中 `p.数字` 指向子实例所在页，`W数字 → p.数字` 列出同一网络的其他页。 |

时钟和复位优先按 RTL 的边沿事件及首层条件识别，再参考端口和信号名。非标准命名的同步复位、复杂门控和多个异步控制信号仍需查源码。不要仅凭颜色推断时钟域、复位方式或跨域安全性。

- 蓝框依次列出实例名、RTL 模块类型、有效参数和实例化位置。可按字节无损表达的长 ASCII 参数以字符串显示，原始位向量仍保留在完整 IR 中。行为块只表达整体读写依赖，需通过源码位置核实时序和条件。
- 从模块内部看，输入边界是信号源。端口保留原名、方向和已知位段。实参与端口不同就另列网名或表达式。不要将常量、切片、位宽转换、加法或选择运算画成裸线。实例化数组与生成块保留下标。
- 长线、高扇出、切片、双向信号等可按网络标号追踪。不同层的同名线网不自动相连。总线按实际成员和位段核对。
- `mem [0:15] × [7:0]` 代表下标为 0 至 15、每项 8 位的非打包数组。`bits(x)` 按打包后的位号定位。不同过程写同一个数组时，只有确定写入区域互不重叠，才按分段驱动处理。
- 对照本层 RTL，至少追踪一条主要数据线和一条分支或反馈。抽查同类型实例、时钟复位、条件编译和未接端口。叶模块保留边界及可确认的局部逻辑；若解析未覆盖内部实现，明确说明。
- 查看原尺寸图及局部放大图。标题、端口、网络标签与线端应一一对应。几何检查可单独运行 `cli.py validation svg --svg TOP.design.zh.svg --design --bbox-check --strict`，不要启用 `--warn-instance-names`。

<a id="verification"></a>
## 验收及异常

`cli.py validation design` 先按声明清点边界端口和实例端口，逐项比较实参与绑定，再核对图例、配色、文字、端口锚点、网络标号和正交线段。旧版图纸缺少完整图例，需从 RTL 重新解析并出图，才能使用新版识别结果和校验规则。接口按形参计数，成员分开核对。脚本能识别部分遮挡和重叠走线，仍需目检。它只支持本工具的 SVG 结构，额外变换或自定义图元可能无法复核。保持 `data-from`、`data-to` 指向真实 SVG 锚点 ID，并保留 `data-node-id`、`data-pin-id` 和 `data-net-id` 的对应关系。修改图面后重新核对。

| 状态 | 交付原则 |
|---|---|
| `verified` | 本次 IR、指定范围的视图和可检测的图面一致。仍要用源码核实关键连接 |
| `partial` | 有未确认项或跳过了边界检查。查阅诊断，能修的先修，其余标为参考图并列明原因 |
| `failed` | 出现结构或接线错误。修正并重新检查，不作完成图交付 |

默认仅失败返回非零；`--strict` 对部分核对也返回非零。`--skip-bbox` 只供快速调试。无法解析时按[配置排查表](analysis/hardware_ir.md#troubleshooting)修复输入；仍失败时仅提供能从源码逐项核实的局部图，说明核对边界，不可伪造完整接线或悄悄切换展示模式。
