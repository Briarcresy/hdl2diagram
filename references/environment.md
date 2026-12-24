# 运行环境与出图工具

使用 Python 3.10 及以上版本。进入技能根目录运行 `python3 scripts/cli.py common doctor`，Windows 使用 `py -3 scripts/cli.py common doctor`。自检只报告本机工具，不安装软件。软链接和目录联接会跟随当前工作树。

| 任务 | 依赖与限制 |
|---|---|
| 静态分析 | 只需 Python 标准库，见[各前端的分析范围](analysis/hdl_frontends.md#backends) |
| 展开 Verilog/SV | 优先用支持 `--json-only` 的 Verilator，也可安装 pyslang 11 |
| 精确边界校验 | 需要 Inkscape。缺少时只粗估简单文字和矩形，严格检查不会通过 |
| 导出 PNG | 优先用 Inkscape，其次用 rsvg-convert。两者均未安装时可用 Playwright 和 Chromium，Windows 也会探测 Edge 和 Chrome |
| 裁剪与字体 | 局部裁剪需要 Pillow 或 Inkscape。确保渲染环境安装了图中使用的中英文字体，放大检查缺字和替换字体造成的错位 |

外部工具默认限时 180 秒。复杂工程可以设置 `HDL2DIAGRAM_TIMEOUT`，单位为秒。

## Linux 与 macOS

在仓库根目录执行。已有同名安装时先核对目标，避免嵌套链接。将外部工具加入 PATH，macOS 若用应用包安装 Inkscape，可将其 `Contents/MacOS` 目录加入 PATH。

```sh
mkdir -p "$HOME/.agents/skills"
target="$HOME/.agents/skills/hdl2diagram"
if [ ! -e "$target" ] && [ ! -L "$target" ]; then ln -s "$PWD" "$target"; fi
python3 "$target/scripts/cli.py" common doctor
```

按需在虚拟环境中安装 `python3 -m pip install "pyslang>=11,<12"`。若需浏览器导出，再运行 `python3 -m pip install playwright Pillow` 和 `python3 -m playwright install chromium`。

<a id="windows"></a>
## Windows

以下 PowerShell 命令使用 Python 3.10 以上版本和 UTF-8。没有 `py` 启动器时，可将 `py -3` 换成所用环境的 `python`。无需 WSL。

### 安装与检查

在仓库根目录执行。若宿主支持通用技能目录，可用目录联接指向当前工作树。已有同名目录时先核实目标，不要覆盖。

```powershell
$env:PYTHONUTF8 = "1"
$Skill = (Get-Location).Path
$Skills = Join-Path $HOME ".agents\skills"
New-Item -ItemType Directory -Force -Path $Skills | Out-Null
New-Item -ItemType Junction -Path (Join-Path $Skills "hdl2diagram") -Target $Skill
py -3 "$Skill\scripts\cli.py" common doctor
```

静态摘要仅需 Python 标准库。按实际需要选择以下依赖，不自动安装。若系统已有 Inkscape，通常无需浏览器。浏览器导出优先使用常见安装目录下的 Edge 或 Chrome，否则需要 Playwright 的 Chromium。

```powershell
py -3 -m pip install "pyslang>=11,<12"
py -3 -m pip install playwright Pillow
# 仅在没有可用的 Edge 或 Chrome 时下载 Chromium
py -3 -m playwright install chromium
```

### 解析与绘图

在工程目录执行，替换顶层名和路径。文件列表中的相对路径以列表位置为准，含空格的路径用引号括起。不要在文件列表中混入不同生成配置。

```powershell
$S = Join-Path $Skill "scripts"
$Run = Join-Path $env:TEMP ([guid]::NewGuid().ToString())
New-Item -ItemType Directory -Path $Run | Out-Null
py -3 "$S\cli.py" analysis parse --backend pyslang --top Top -f ".\files.f" -o "$Run\hardware.json"
if ($LASTEXITCODE) { throw "请检查编译诊断" }
py -3 "$S\cli.py" organization design --ir "$Run\hardware.json" -o "$Run\view.json"
if ($LASTEXITCODE) { throw "无法组织设计视图" }
foreach ($lang in "zh","en") {
    py -3 "$S\cli.py" visualization schematic --view "$Run\view.json" --lang $lang -o "Top.design.$lang.svg"
    if ($LASTEXITCODE) { throw "绘制失败" }
}
py -3 "$S\cli.py" collaboration deliver Top.design --ir "$Run\hardware.json" --view "$Run\view.json"
```

只画展示图时，可用 `py -3 "$S\cli.py" analysis parse --brief --format md ".\src"` 辅助阅读。按[展示模式](presentation_mode.md)绘制两版 SVG，再运行 `py -3 "$S\cli.py" collaboration deliver Top.presentation`。

<a id="delivery"></a>
## 单页双语校验与导出

按[交付约定](../SKILL.md#delivery)准备两份 SVG。在成图目录运行对应命令，文件名前缀不含语言和扩展名。Windows 将 `python3` 换成 `py -3`。

```sh
python3 "$SKILL_DIR/scripts/cli.py" collaboration deliver Top.presentation
python3 "$SKILL_DIR/scripts/cli.py" collaboration deliver Top.design --ir "$RUN/hardware.json" --view "$RUN/view.json"
```

两版均通过基础检查后才导出 PNG。已有 PNG 时停止，避免覆盖。默认允许带警告或部分核对的结果导出，须说明未完成的检查。加 `--strict` 可阻止这类导出。脚本只能发现明显重复的文本和部分语言问题，仍需[目检](visualization/visual_style.md#proofing)。图册按[设计模式](design_mode.md)逐页核对。
