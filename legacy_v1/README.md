# v1 课程对照组

保留原始确定性渲染、布线、逐边校验及旧回归脚本。以下命令在仓库根目录临时还原旧目录结构，复用现有完整解析模式与测试数据。

```sh
work=$(mktemp -d)
mkdir "$work/scripts"
cp legacy_v1/{render_diagram,routing,verify_diagram}.py rtl2diagram/scripts/parse_verilog.py "$work/scripts/"
cp -r rtl2diagram/test_cases "$work/"
cp legacy_v1/regression.py "$work/test_cases/"
python3 "$work/test_cases/regression.py"
```
