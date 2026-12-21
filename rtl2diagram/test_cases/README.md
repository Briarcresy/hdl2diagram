# 架构图回归用例

在技能根目录分别运行下列命令。各目录均有独立的 `top`，请勿合并解析。

```sh
python3 scripts/parse_verilog.py test_cases/normal -o /tmp/normal.json
python3 scripts/parse_verilog.py test_cases/edge -o /tmp/edge.json
python3 scripts/parse_verilog.py test_cases/failure -o /tmp/failure.json
```

下文的精确边数、标注和折叠统计供 v1 对照使用。旧版严格回归的复现步骤见 [legacy_v1](../../legacy_v1/README.md)。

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

新回归用独立小样检查 XML、viewBox、重复 ID、外部引用、脚本、中文及实例名提示。旧版图文件篡改测试保存在 `legacy_v1/regression.py`。

## TinyRISCV 真实 SoC

[liangkangnan/tinyriscv](https://github.com/liangkangnan/tinyriscv/tree/7cb8c8aa0676a27bacb574a80ac20a3c4508c939) 固定在提交 `7cb8c8aa0676a27bacb574a80ac20a3c4508c939`。保留原始 `rtl/` 的 28 个 Verilog 文件和 [Apache-2.0 许可证](open_source/tinyriscv/LICENSE)，不包含测试程序、工具链和仓库元数据。原始 RTL 与许可文本均未改动。

本机 Verilator 5.054 解析出 26 个参与设计的原始模块类型，按参数特化后有 29 个模块、42 处实例记录和 7 个含实例的作用域。按模块定义统计连接，共 323 条原始边。RIB 是 4 个主通道对 6 个从设备的片内互联。处理器的访存、取指以及 JTAG、串口下载各占一个主通道，读回方向与请求方向分开。ROM、RAM、Timer、UART、GPIO、SPI 为从设备。

| 作用域 | 实例 | 原始边 | 直画 | 折叠后总线 | 隐藏时钟 / 复位负载 |
| --- | ---: | ---: | ---: | ---: | ---: |
| tinyriscv_soc_top | 10 | 84 | 21 | 13 | 10 / 10 |
| tinyriscv（u_tinyriscv 展开） | 10 | 112 | 17 | 18 | 7 / 10 |

图中两域共 196 条原始边，38 条直画，121 条归入 31 束，37 条全局边计入图例。其余五域留在事实层，分别为 `jtag_top` 24 条、`id_ex` 65 条、`if_id` 15 条、`jtag_dm` 13 条、`jtag_driver` 10 条。

在 `rtl2diagram/` 下生成架构摘要。省略 `-o` 时概览写到标准输出，省略 `--brief` 时保留完整结构 JSON。

```sh
python3 scripts/parse_verilog.py --brief --top tinyriscv_soc_top test_cases/open_source/tinyriscv/rtl -o /tmp/tinyriscv.md
```

自行绘制 `arch.svg` 后检查并导出预览。`--strict` 可将警告升级为失败。可重复使用 `--crop x,y,w,h`，单位为整页 PNG 左上角起算的像素，局部图按 `arch_crop1.png` 等命名。

```sh
python3 scripts/svg_check.py --svg arch.svg --english-only --warn-instance-names --bbox-check
python3 scripts/export_png.py --svg arch.svg -o /tmp/arch.png --dpi 220 --quadrants /tmp/parts
```

旧版标注绑定 `schema_version`、`top_module`、`modules` 和 `scopes` 的结构摘要。已验证 Verilator 5.050 和 5.054 可以复用同一份标注。工具版本、源文件路径与解析警告不参与计算。若结构摘要变化，须核对模块、作用域、线网和端点，依据新事实层重新标注。

连续赋值按依赖关系建边。例如访存地址选择器的两个地址输入和选择信号均影响同一个输出端口，该端口在边界束中只计一次位宽。三态 GPIO 的发送依赖和读回分开表示。当前提取范围为实例端口及连续赋值依赖，不追踪过程块中的跨层级寄存器读取，故测试指示端口 `over`、`succ` 没有画线。

## 一键回归

```sh
python3 test_cases/regression.py
```

脚本在临时目录中检查五个有效设计的 JSON 和 Markdown 摘要、语法错误退出码、SVG 诊断、PNG 导出、重叠象限与临时文件清理。需要 Verilator 和 Inkscape，或用 rsvg-convert 加 Pillow 替代 Inkscape（跳过几何检查）。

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
    python3 scripts/parse_verilog.py --brief --format md --top "$top" -I "$src" "$src" -o "/tmp/$name.md"
done
```

[XiangShan](https://github.com/OpenXiangShan/XiangShan/tree/111107722fb71aede19ef2195212f5605a296b2f) 在该提交下没有 .v 或 .sv，未运行解析。

## Vortex GPU 和 MAGIA tile 处理器

在 `rtl2diagram/` 下运行以下独立检查。按顺序先传入包定义，再传入源码目录。脚本会去重并自动收集头文件目录，两组都无需额外 `-I`。以下用例有已知解析警告，未加入快速回归。

```sh
v=test_cases/open_source/vortex/hw
m=test_cases/open_source/magia
for fmt in md json; do
    python3 scripts/parse_verilog.py --brief --format "$fmt" --top Vortex -D VX_CFG_XLEN=32 -D VX_CFG_XLEN_32 "$v/rtl/VX_gpu_pkg.sv" "$v/rtl/fpu/VX_fpu_pkg.sv" "$v" -o "/tmp/vortex_brief.$fmt"
    python3 scripts/parse_verilog.py --brief --format "$fmt" --top magia_cv32e40px_wrap "$m/cv32e40px/rtl/include" "$m" -o "/tmp/magia_brief.$fmt"
done
```

Verilator 5.054 实测四次退出码均为 0。模块数按参数特化后统计，文件数包括许可文本。

| 顶层 | 文件数 | 模块 / 作用域 | Markdown 字节 / 行 | JSON 字节 / 行 | parse_warnings |
| --- | ---: | ---: | ---: | ---: | ---: |
| Vortex | 200 | 595 / 119 | 197097 / 1763 | 305648 / 1 | 245 |
| magia_cv32e40px_wrap | 35 | 26 / 10 | 15699 / 159 | 25636 / 1 | 1 |

### Vortex

[vortexgpgpu/vortex](https://github.com/vortexgpgpu/vortex/tree/41d086d6bf0b4588ef5efb9b5893a59e836b2b9a) 固定在 `41d086d6bf0b4588ef5efb9b5893a59e836b2b9a`，附 [Apache-2.0](open_source/vortex/LICENSE)。直接解析 `VX_core` 时 Verilator 拒绝顶层接口端口，因此使用上游 `Vortex` 连接这些接口。按 Verilator 实际加载的文件保留默认配置的集群、socket、核心、缓存和配套逻辑。245 条警告均为端口方向未知，涉及 `kmu_bus_if`、`core_bus_if` 等接口。解析器跳过这些端口，绘制互联时应回查 RTL。

本机运行上游 `configure` 提示系统不受支持，故按其默认 XLEN=32、无 profile 的生成逻辑，在上游仓库根目录直接执行以下命令。将生成的两个头文件放入样例的 `hw/`，解析宏参照 `hw/unittest/common.mk`。

```sh
XLEN=32 python3 ci/gen_config.py --config VX_config.toml --output /tmp/VX_config.vh --format verilog
XLEN=32 python3 ci/gen_config.py --config VX_types.toml --output /tmp/VX_types.vh --format verilog --resolved
```

### MAGIA

[pulp-platform/magia](https://github.com/pulp-platform/magia/tree/d6791c97c13ed61fbbfef6801a2ebc18cbfff1a8) 固定在 `d6791c97c13ed61fbbfef6801a2ebc18cbfff1a8`，附 [SHL-0.51](open_source/magia/LICENSE.SHL) 和 [Apache-2.0](open_source/magia/LICENSE.APACHE)。完整网格和 tile 需要 FlooNoC、Spatz、RedMulE、iDMA 等依赖，因此选取 `hw/tile/magia_cv32e40px_wrap.sv`，覆盖原子访存控制、处理器流水线和 OBI 接口。该用例不覆盖网格路由。

唯一引入的外部依赖为 Bender.lock 锁定的 [FondazioneChipsIT/cv32e40px](https://github.com/FondazioneChipsIT/cv32e40px/tree/5253012fbf9d09e5d18e7cf516f2bedc73382a13) 提交 `5253012fbf9d09e5d18e7cf516f2bedc73382a13`，附 [SHL-0.51](open_source/magia/cv32e40px/LICENSE)。采用默认参数，无额外 `-D`。按 Bender 的非 ASIC RTL 选项使用触发器寄存器堆和仅供仿真的时钟门控模型。默认 FPU 关闭，省略依赖 fpnew 的浮点包装模块及可选 tracer。唯一警告为 `cv32e40px_core.x_mem_result_o` 有三个驱动端。源码分别连接 `.err`、`.rdata` 和 `.id`，解析器按结构体名合并，不能据此判定同一位存在驱动冲突。
