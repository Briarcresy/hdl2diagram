# 运行环境与出图工具

需要 Python 3.10+。在技能根目录运行 `python3 scripts/cli.py common doctor`（Windows 用 `py -3 scripts/cli.py common doctor`）。自检只探测本机工具，不自动安装软件；软链接与目录联接会跟随当前工作树。

| 任务 | 依赖与限制 |
|---|---|
| 静态分析 | 仅需 Python 标准库，能力范围见[多 HDL 解析后端](analysis/hdl_frontends.md#backends) |
| Elaborate Verilog/SV | 优先用支持 `--json-only` 的 Verilator，也可用 pyslang 11 |
| 精确 `bbox check` | 需要 Inkscape；缺少时仅粗估简单文字与矩形，`--strict` 不会通过 |
| 导出 PNG | 优先 Inkscape，其次 `rsvg-convert`；均不可用时回退 Playwright + Chromium（Windows 亦探测 Edge/Chrome） |
| 局部裁剪与字体 | 裁剪需要 Pillow 或 Inkscape；渲染环境须安装图中使用的中英文字体，放大检查缺字与字体替换错位 |

外部工具默认超时 180 秒；复杂工程可通过环境变量 `HDL2DIAGRAM_TIMEOUT`（单位：秒）调大。

## Linux 与 macOS

在仓库根目录执行（已有同名安装时先核对目标，避免嵌套链接）。将外部工具加入 `PATH`；macOS 应用包版 Inkscape 需把 `Contents/MacOS` 加入 `PATH`。

```sh
mkdir -p "$HOME/.agents/skills"
target="$HOME/.agents/skills/hdl2diagram"
if [ ! -e "$target" ] && [ ! -L "$target" ]; then ln -s "$PWD" "$target"; fi
python3 "$target/scripts/cli.py" common doctor
```

按需在虚拟环境中安装 `python3 -m pip install "pyslang>=11,<12"`；需浏览器导出时再装 `python3 -m pip install playwright Pillow` 与 `python3 -m playwright install chromium`。

<a id="windows"></a>
## Windows

以下 PowerShell 命令适用于 Python 3.10+ 与 UTF-8，无需 WSL；无 `py` 启动器时将 `py -3` 替换为对应 `python`。

### 安装与自检

在仓库根目录执行；已有同名目录时先核实目标，避免覆盖。

```powershell
$env:PYTHONUTF8 = "1"
$Skill = (Get-Location).Path
$Skills = Join-Path $HOME ".agents\skills"
New-Item -ItemType Directory -Force -Path $Skills | Out-Null
New-Item -ItemType Junction -Path (Join-Path $Skills "hdl2diagram") -Target $Skill
py -3 "$Skill\scripts\cli.py" common doctor
```

静态摘要仅需标准库。按需安装下列依赖（不自动安装）：已有 Inkscape 时通常无需浏览器；浏览器导出优先用常见路径下的 Edge/Chrome，否则安装 Playwright Chromium：

```powershell
py -3 -m pip install "pyslang>=11,<12"
py -3 -m pip install playwright Pillow
# 仅在没有可用的 Edge 或 Chrome 时下载 Chromium
py -3 -m playwright install chromium
```

### 解析与交付示例

在工程目录执行，替换顶层名与路径。filelist 内相对路径以列表位置为准，含空格路径加引号，勿混入不同生成配置：

```powershell
$S = Join-Path $Skill "scripts"
$Run = Join-Path $env:TEMP ([guid]::NewGuid().ToString())
New-Item -ItemType Directory -Path $Run | Out-Null
py -3 "$S\cli.py" analysis parse --backend pyslang --top Top -f ".\files.f" -o "$Run\hardware.json"
if ($LASTEXITCODE) { throw "请检查编译诊断" }
py -3 "$S\cli.py" analysis query "$Run\hardware.json" --summary
# 按 Architecture IR 绘制 Top.zh.svg 和 Top.en.svg 后执行
py -3 "$S\cli.py" collaboration deliver Top
```

<a id="delivery"></a>
## 双语校验与导出

按[交付约定](../SKILL.md#delivery)准备好 `Top.zh.svg` 与 `Top.en.svg` 后，传入不含语言后缀和扩展名的前缀；命令先校验两版，再分别导出 200 dpi PNG（已有同名 PNG 时停止，避免覆盖）：

```sh
python3 "$SKILL_DIR/scripts/cli.py" collaboration deliver Top
```

加 `--strict` 在出现 warning 或未完成 `bbox check` 时终止导出。脚本仅筛查常见字符，仍须按[目检清单](visualization/visual_style.md#proofing)复核两版译文与布局。单语场景按[复核步骤](visualization/visual_style.md#review)单独校验并导出。
