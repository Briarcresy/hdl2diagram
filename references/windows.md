# Windows 安装与交付

以下 PowerShell 命令使用 Python 3.10 以上版本和 UTF-8。没有 `py` 启动器时，可将 `py -3` 换成所用环境的 `python`。无需 WSL。

## 安装与检查

在仓库根目录执行。若宿主支持通用技能目录，可用目录联接指向当前工作树。已有同名目录时先核实目标，不要覆盖。

```powershell
$env:PYTHONUTF8 = "1"
$Skill = (Get-Location).Path
$Skills = Join-Path $HOME ".agents\skills"
New-Item -ItemType Directory -Force -Path $Skills | Out-Null
New-Item -ItemType Junction -Path (Join-Path $Skills "hdl2diagram") -Target $Skill
py -3 "$Skill\scripts\doctor.py"
```

静态摘要仅需 Python 标准库。按实际需要选择以下依赖，不自动安装。若系统已有 Inkscape，通常无需浏览器。浏览器导出优先使用常见安装目录下的 Edge 或 Chrome，否则需要 Playwright 的 Chromium。

```powershell
py -3 -m pip install "pyslang>=11,<12"
py -3 -m pip install playwright Pillow
# 仅在没有可用的 Edge 或 Chrome 时下载 Chromium
py -3 -m playwright install chromium
```

## 解析与绘图

在工程目录执行，替换顶层名和路径。文件列表中的相对路径以列表位置为准，含空格的路径用引号括起。不要在文件列表中混入不同生成配置。

```powershell
$S = Join-Path $Skill "scripts"
$Run = Join-Path $env:TEMP ([guid]::NewGuid().ToString())
New-Item -ItemType Directory -Path $Run | Out-Null
py -3 "$S\parse_hdl.py" --backend pyslang --top Top -f ".\files.f" -o "$Run\hardware.json"
if ($LASTEXITCODE) { throw "请检查编译诊断" }
py -3 "$S\design_view.py" --ir "$Run\hardware.json" -o "$Run\view.json"
if ($LASTEXITCODE) { throw "无法组织设计视图" }
foreach ($lang in "zh","en") {
    py -3 "$S\render_design.py" --view "$Run\view.json" --lang $lang -o "Top.design.$lang.svg"
    if ($LASTEXITCODE) { throw "绘制失败" }
}
py -3 "$S\deliver.py" Top.design --ir "$Run\hardware.json" --view "$Run\view.json"
```

只画展示图时，可用 `py -3 "$S\parse_hdl.py" --brief --format md ".\src"` 辅助阅读。按[展示模式](presentation_mode.md)绘制两版 SVG，再运行 `py -3 "$S\deliver.py" Top.presentation`。

## 校验范围

`deliver.py` 接受去掉语言和扩展名的文件名。两版 SVG 都通过基础检查后，才从各自的 SVG 导出 PNG。已有 PNG 时停止，避免覆盖。工具能检查明显的重复文本和部分语言错误，翻译、字体、布局及语义一致性仍需目检。图册按[设计模式](design_mode.md)逐页核对。

默认允许带警告或部分核对的结果导出，务必披露限制。要求所有检查通过时加 `--strict`。缺少 Inkscape 时只能粗估简单矩形、文本的边界；CSS、嵌套变换和实际字体可能影响结果。此时精确边界检查仍记为跳过，严格模式不会通过。外部工具超时可用 `$env:HDL2DIAGRAM_TIMEOUT = "300"` 调整，单位为秒。
