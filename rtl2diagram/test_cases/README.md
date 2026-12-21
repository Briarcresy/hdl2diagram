# 架构图回归用例

在技能根目录分别运行下列命令。各目录均有独立的 `top`，请勿合并解析。

```sh
python3 scripts/parse_verilog.py test_cases/normal -o /tmp/normal.json
python3 scripts/parse_verilog.py test_cases/edge -o /tmp/edge.json
python3 scripts/parse_verilog.py test_cases/failure -o /tmp/failure.json
```

## normal 多层计算流水线

预期退出码 0。源码定义 6 个模块，共例化 6 次。节点统计包含作用域边界。

| 作用域 | 节点 | 时钟及复位边 | 使能边 | 数据及握手边 | 总边数 |
| --- | ---: | ---: | ---: | ---: | ---: |
| top | 5 | 8 | 1 | 12 | 21 |
| comp_unit | 3 | 2 | 1 | 9 | 12 |

将 `u_comp` 放入标注的 `expand_modules` 可并排查看两个作用域，共 33 条原始边。顶层每段接口有正向数据、正向有效、反向就绪各一条。`d1` 和 `v1` 可折叠，加入反向的 `r1` 应校验失败。

## edge 端口和表达式

预期退出码 0。源码定义 3 个模块，顶层有 3 个实例及 1 个边界节点。按引用线网手工计数共 9 条边，其中 8 条单向、1 条双向。

- 切片 `bus[7:0]` 贡献 1 条，拼接 `{a, b}` 贡献 2 条。
- `fanout` 直连两个实例，经 `alias_net` 再连接 `u_pad.en`，共 3 条。
- 输出 `y`、`z` 各 1 条，双向 `pad` 计 1 条。两处空接均为 0 条。

连续赋值已通过 `ALWAYS(cont_assign)` 提取，实测得到全部 9 条边（8 单向 + 1 双向），包含通往 `u_pad.en` 的别名边。校验器只核对原始 IR 已记录的边，无法发现解析阶段的遗漏。

## failure 语法错误及图文件篡改

第 2 行赋值缺少右值，预期 1 个语法错误，解析退出码 1，无有效作用域或边。

另用正常用例生成基准图和旁表，预期校验返回 0。

```sh
python3 scripts/render_diagram.py --raw /tmp/normal.json -o /tmp/normal.svg --map /tmp/normal.map.json
python3 scripts/verify_diagram.py --raw /tmp/normal.json --svg /tmp/normal.svg --map /tmp/normal.map.json
```

对副本每次只做一项修改，再用相应路径运行校验，均应返回 1。

- 修改原始文件中的任一线网名，保留原摘要。
- 删除旁表的一条边、重复一个原始边编号或将其换成 `top::fake`。
- 在 SVG 根元素内加入 `<g id="node__fake"><rect width="5" height="5"/></g>`。
- 用带隐藏时钟的标注重新渲染，移除图例中的时钟名，再带上 `--annotations` 校验。

## TinyRISCV 真实 SoC

[liangkangnan/tinyriscv](https://github.com/liangkangnan/tinyriscv/tree/7cb8c8aa0676a27bacb574a80ac20a3c4508c939) 固定在提交 `7cb8c8aa0676a27bacb574a80ac20a3c4508c939`。保留原始 `rtl/` 的 28 个 Verilog 文件和 [Apache-2.0 许可证](open_source/tinyriscv/LICENSE)，不包含测试程序、工具链和仓库元数据。原始 RTL 与许可文本均未改动。

本机 Verilator 5.054 解析出 26 个参与设计的原始模块类型，按参数特化后有 29 个模块、42 处实例记录和 7 个含实例的作用域。按模块定义统计连接，共 323 条原始边。RIB 是 4 个主通道对 6 个从设备的片内互联。处理器的访存、取指以及 JTAG、串口下载各占一个主通道，读回方向与请求方向分开。ROM、RAM、Timer、UART、GPIO、SPI 为从设备。

| 作用域 | 实例 | 原始边 | 直画 | 折叠后总线 | 隐藏时钟 / 复位负载 |
| --- | ---: | ---: | ---: | ---: | ---: |
| tinyriscv_soc_top | 10 | 84 | 21 | 13 | 10 / 10 |
| tinyriscv（u_tinyriscv 展开） | 10 | 112 | 17 | 18 | 7 / 10 |

图中两域共 196 条原始边，38 条直画，121 条归入 31 束，37 条全局边计入图例。其余五域留在事实层，分别为 `jtag_top` 24 条、`id_ex` 65 条、`if_id` 15 条、`jtag_dm` 13 条、`jtag_driver` 10 条。

在 `rtl2diagram/` 下复现并导出 220 DPI 预览。

```sh
case_dir=test_cases/open_source/tinyriscv
out=/tmp/rtl2diagram-tinyriscv
mkdir -p "$out"
python3 scripts/parse_verilog.py --top tinyriscv_soc_top "$case_dir/rtl" -o "$out/ir_raw.json"
python3 scripts/render_diagram.py --raw "$out/ir_raw.json" --annotations "$case_dir/ir_annotations.json" -o "$out/open_source_arch.svg" --map "$out/diagram_map.json"
python3 scripts/verify_diagram.py --raw "$out/ir_raw.json" --annotations "$case_dir/ir_annotations.json" --map "$out/diagram_map.json" --svg "$out/open_source_arch.svg"
inkscape --export-type=png --export-dpi=220 "$out/open_source_arch.svg"
```

标注绑定 `schema_version`、`top_module`、`modules` 和 `scopes` 的结构摘要。已验证 Verilator 5.050 和 5.054 可以复用同一份标注。工具版本、源文件路径与解析警告不参与计算。若结构摘要变化，须核对模块、作用域、线网和端点，依据新事实层重新标注。

连续赋值按依赖关系建边。例如访存地址选择器的两个地址输入和选择信号均影响同一个输出端口，该端口在边界束中只计一次位宽。三态 GPIO 的发送依赖和读回分开表示。当前提取范围为实例端口及连续赋值依赖，不追踪过程块中的跨层级寄存器读取，故测试指示端口 `over`、`succ` 没有画线。

## 一键回归

```sh
python3 test_cases/regression.py
```

脚本在临时目录中检查基础用例、展开视图、宏与包含目录、TinyRISCV 和篡改拒绝。它还逐段检查 SVG 业务连线是否正交、是否穿过实例框或共用轨道，并检查英文字符和临时目录清理情况。返回 0 表示所有正例和预期失败都符合要求。

## NVDLA 和 Occamy 子系统

以下统计来自 Verilator 5.054，按特化后的模块和各作用域原始边计数。两个目录分别附带原始许可和英文 `ir_annotations.json`。

- [NVDLA hw](https://github.com/nvdla/hw/tree/8e06b1b9d85aab65b40d43d08eec5ea4681ff715/vmod/vlibs) 固定在 `8e06b1b9d85aab65b40d43d08eec5ea4681ff715`，采用 [NVIDIA Open NVDLA License and Agreement v1.0](open_source/nvdla/LICENSE)。保留 `HLS_fp17_add.v`，共 22 个模块、5 个作用域、117 条边。顶层 `HLS_fp17_add` 有 17 条边，展开 `HLS_fp17_add_core_inst` 查看加法核心的 38 条边。
- [Occamy](https://github.com/pulp-platform/occamy/tree/d5d0d8320bb633c36319e5477006d4c17cf0e448/hw/vendor/pulp_platform_opentitan_peripherals/src) 固定在 `d5d0d8320bb633c36319e5477006d4c17cf0e448`，选用其收录的 OpenTitan SPI Host 核心和 FIFO，采用 [Apache-2.0](open_source/occamy/LICENSE)。按 Bender.lock 引入 [common_cells 的 assertions.svh](https://github.com/pulp-platform/common_cells/blob/c27bce39ebb2e6bae52f60960814a2afca7bd4cb/include/common_cells/assertions.svh)，文件标注 Apache-2.0，另附该仓库的 [Solderpad 0.51 许可](open_source/occamy/common_cells/LICENSE)。共 7 个模块、3 个作用域、72 条边。顶层 `spi_host_core` 有 48 条边，展开 `u_merge` 和 `u_select` 查看接收合并和发送选择，各 12 条边。

在技能根目录单独验证这两组用例。

```sh
for name in nvdla occamy; do
    src=test_cases/open_source/$name
    top=HLS_fp17_add
    if [ "$name" = occamy ]; then top=spi_host_core; fi
    out=$(mktemp -d)
    python3 scripts/parse_verilog.py --top "$top" -I "$src" "$src" -o "$out/ir_raw.json"
    python3 scripts/render_diagram.py --raw "$out/ir_raw.json" --annotations "$src/ir_annotations.json" --map "$out/map.json" -o "$out/design.svg"
    python3 scripts/verify_diagram.py --raw "$out/ir_raw.json" --annotations "$src/ir_annotations.json" --map "$out/map.json" --svg "$out/design.svg"
done
```

本次也检查了 [XiangShan](https://github.com/OpenXiangShan/XiangShan/tree/111107722fb71aede19ef2195212f5605a296b2f)（无 .v 或 .sv）、[Vortex](https://github.com/vortexgpgpu/vortex/tree/41d086d6bf0b4588ef5efb9b5893a59e836b2b9a)（VX_define.vh 引用未随源码提交的 VX_config.vh）和 [MAGIA](https://github.com/pulp-platform/magia/tree/d6791c97c13ed61fbbfef6801a2ebc18cbfff1a8)（网格顶层依赖多个系统包和 NoC）。本次未对这三项运行解析。
