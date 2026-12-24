# rtl2diagram

从 Verilog 或 SystemVerilog 生成工程接线图和论文架构图。每张图默认交付中英文两版，每版包含可编辑 SVG 和 PNG。

| 目标 | 选择 | 示例请求 |
|---|---|---|
| 编写或审查 RTL | [设计模式](references/design_mode.md) | 用 rtl2diagram 画顶层设计图，保留实例名和端口绑定。 |
| 论文、答辩、汇报 | [展示模式](references/presentation_mode.md) | 用 rtl2diagram 画展示图，突出仲裁逻辑和读数据返回路径。 |

## 安装与使用

在仓库根目录执行以下命令，将本地仓库链接到支持通用技能目录的宿主。已有同名安装时先核对链接目标。

```sh
mkdir -p "$HOME/.agents/skills"
ln -sT "$PWD" "$HOME/.agents/skills/rtl2diagram"
python3 "$HOME/.agents/skills/rtl2diagram/scripts/symbols.py" --list
```

以上命令适用于 Linux。软链接跟随当前工作树。也可让 Agent 直接读取 [SKILL.md](SKILL.md)。提交绘图请求时提供 RTL 工程、顶层、有效配置和用途。

脚本使用 Python 3。完整解析需要 Verilator，边界检查需要 Inkscape。整图导出支持 Inkscape 或 rsvg-convert，局部裁剪需要 Pillow 或 Inkscape。生成中文图时请确保系统有可用的中文字体。

## 开发与验证

- [架构说明](docs/architecture.md)介绍各阶段的输入、输出与代码位置。
- 在仓库根目录运行 `python3 tests/run_tests.py`，检查脚本和固定样例。外部工程可用 `RTL2DIAGRAM_CASES` 指定。
- [质量评测](evals/README.md)用于比较实际成图。评测素材和历史结果独立于日常绘图流程。
