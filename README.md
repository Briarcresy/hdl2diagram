# hdl2diagram

从 HDL 源码绘制论文架构图，从展开的 Verilog/SystemVerilog 绘制工程接线图。每张图默认交付中英文两版，每版包含可编辑 SVG 和 PNG。

| 目标 | 选择 | 示例请求 |
|---|---|---|
| 编写或审查 RTL | [设计模式](references/design_mode.md) | 用 hdl2diagram 画顶层设计图，保留实例名和端口绑定。 |
| 论文、答辩、汇报 | [展示模式](references/presentation_mode.md) | 用 hdl2diagram 画展示图，突出仲裁逻辑和读数据返回路径。 |

展示模式还支持 VHDL、Chisel、SpinalHDL、Amaranth、MyHDL 和 Bluespec SystemVerilog（BSV）的静态分析。生成器源码和已有 RTL 可以一起读，详见[前端能力与限制](references/hardware_ir.md#backends)。

## 安装与使用

在仓库根目录执行以下命令，将本地仓库链接到支持通用技能目录的宿主。已有同名安装时先核对链接目标。

```sh
mkdir -p "$HOME/.agents/skills"
ln -sT "$PWD" "$HOME/.agents/skills/hdl2diagram"
python3 "$HOME/.agents/skills/hdl2diagram/scripts/symbols.py" --list
```

以上命令适用于 Linux。软链接跟随当前工作树。也可让 Agent 直接读取 [SKILL.md](SKILL.md)。提交绘图请求时提供 RTL 工程、顶层、有效配置和用途。

使用 Python 3.10 及以上版本。运行 `python3 scripts/doctor.py` 检查工具。设计图优先用支持 `--json-only` 的 Verilator，也可用 pyslang 11。精确边界检查依赖 Inkscape。PNG 可用 Inkscape、rsvg-convert 或 Playwright 配合 Edge/Chromium 导出。请确保本机有中文字体。

Windows 用户见 [PowerShell 安装和出图示例](references/windows.md)。原名为 `rtl2diagram`，更新已有安装时请将技能目录或软链接改为 `hdl2diagram`。旧入口 `scripts/parse_verilog.py` 仍可用。

## 开发与验证

- [架构说明](docs/architecture.md)介绍各阶段的输入、输出与代码位置。
- 在仓库根目录运行 `python3 tests/run_tests.py`，检查脚本和固定样例。外部工程可用 `HDL2DIAGRAM_CASES` 指定。
- [质量评测](evals/README.md)用于比较实际成图。评测素材和历史结果独立于日常绘图流程。
