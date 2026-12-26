# 多 Agent 协作绘图

<a id="team"></a>
## 角色与独立性

主 Agent 只负责协调和验收，确认范围、读者与验收条件，使用宿主工具派工，核对证据和产物后汇总交付。脚本负责生成派工包、核对交接件和推导进度，不能启动模型或分配权限。

```mermaid
flowchart TD
    C[协调者] --> H[① analysis 核实源码与配置]
    H -->|硬件事实| A[② architecture 提炼架构]
    A -->|一份 Architecture IR| I[③ illustration 绘图]
    I --> Q[逐版校验 SVG 和架构覆盖]
    Q --> S[semantic 语义审查]
    Q --> V[visual 视觉审查]
    S --> F[协调者验收]
    V --> F
```

三名制作者和两名审查者须为五个独立的子 Agent。每人只承担一种职责，可跨语言复用，资源不足时串行派工。返工交原负责人或未参与其他阶段的新人员。协调者跨任务核实身份，脚本只能检查当前任务内的宿主 ID 和历史回执。身份不足时报告缺少的角色。

<a id="isolation"></a>
## 选择宿主可用的最高隔离等级

协调者先检查本次会话能调用的委派工具和实际权限。只要能委派就启动真实的工作者与审查者。按下表从上到下选择首个可行等级，某一级不可用时继续尝试下一级，保留已验收的产物。用户明确指定最低隔离等级时遵守该限制。

| 等级 | 判定依据 | 派工方式 |
|---|---|---|
| `strict` | 宿主能对整个工作者及其工具强制执行文件访问边界 | 仅提供本角色输入、只读技能和必要运行依赖，仅允许写入 `out/` 和私有临时目录 |
| `worktree` | 宿主能给工作者创建独立工作树并交接本次派工包 | 每个工作者使用自己的工作树，按派工包读取本次快照。工作树仅隔离文件变更，不阻止跨目录读取 |
| `logical` | 宿主可委派，但只能共享工作区或无法确认更强隔离 | 给每个角色单独的派工包路径和任务指令，靠角色约定限制读写。不得宣称实现了系统级访问控制 |

仅凭已安装容器工具、能运行沙箱命令或能切换工作目录，不能认定隔离等级为 `strict`。尽量用全新上下文。无法避免继承历史时仍按角色委派，披露上下文共享及其对盲审的影响。若审查者已接触另一份报告或参与制作，另派合适人选，无法补齐时明确记录审查限制。

`init` 可重复传入 `--available-isolation` 声明宿主已确认的可用等级，脚本按上述顺序选出 `preferred_isolation`，未传时保守采用 `logical`。脚本不创建沙箱或工作树。每次派工均按实际能力选择，回收时用 `submit --isolation` 记录实际等级。交付时根据 `next` 的 `actual_isolation` 说明各角色的隔离情况及降级原因，旧回执的 `unknown` 表示未记录。验收参数 `next --strict` 只要求任务完成，与隔离等级无关。

<a id="start"></a>
## 1. 解析一次，确定任务边界

<a id="assign"></a>
### 协调者先委派解析子 Agent（`analysis`）

此时尚未初始化团队，不依赖 `task.json`。即使只画小图，也要由子 Agent 核实源码。协调者确定目标和隔离等级，提供用户已知的顶层与编译选项、只读快照 `RTL`、技能脚本目录 `S` 和独立输出位置。快照仅含本次 HDL 与必要编译输入，保留相对目录，排除符号链接、历史图纸、文档及其他工程。

派工示例：“你是解析子 Agent（`analysis`）。先运行 `python3 "$S/cli.py" common guide --role analysis`，核实指定快照，只向指定输出目录写入解析结果。不要绘图或再次委派。”随指令传入本次路径和已知配置。

<a id="analyst"></a>
### 解析子 Agent 执行

核实顶层、参数、宏、生效分支和嵌套文件列表，确认头文件均来自快照。按[解析指南](analysis/hdl_frontends.md)选择前端，不执行生成器。只回传产物路径、有效配置、诊断摘要和未确认项，不再派工。以下命令在子 Agent 的私有工作目录执行，`OUT` 位于快照之外。

```sh
python3 "$S/cli.py" analysis parse --snapshot-root "$RTL" --top TOP -f "$RTL/files.f" -o "$OUT/hardware.json"
```

<a id="init"></a>
### 协调者验收后初始化

核对回报与任务是否一致。需要完整 IR 时，将子 Agent 交回的原件放到独立工作目录 `RUN` 下的 `hardware.json`。只有静态分析结果时使用下文的源码结论。证据缺失或配置存疑时退回解析子 Agent。由宿主提供真实的 `COORDINATOR_ID` 和 `ANALYST_ID`，不可用别名代替同一身份。脚本拒绝两者同名，也拒绝协调者提交任何角色的成果。旧版任务须在新目录按 team/3 协议初始化。

```sh
S="$SKILL_DIR/scripts"
TEAM="$RUN/team"
LEVEL=logical  # 按宿主确认的最高隔离等级替换
python3 "$S/cli.py" collaboration init --rtl "$RTL" --team "$TEAM" --coordinator "$COORDINATOR_ID" --agent "$ANALYST_ID" \
  --available-isolation "$LEVEL" --ir "$RUN/hardware.json" --lang both --goal "突出仲裁和返回路径，适合双栏论文通栏" \
  --packets "$RUN/round1"
```

- 没有文件列表时可用 `"$RTL"` 替换 `-f "$RTL/files.f"`。指定 `-I`、`-D` 等选项见[解析指南](analysis/hdl_frontends.md)。独立快照允许 `.v .sv .vhd .vhdl .scala .py .bsv .vh .svh .inc .f .flist .vlt .mem .hex .mif` 文件。
- `--lang` 默认 `both`，中英文共用一份架构视图和一个团队目录。单语用 `zh` 或 `en`。默认画顶层，子层加 `--scope 'TOP.lane[0]'`。仅在用户明确要求时用 `--allow-rtl-names`。
- 只有静态分析结果或直接核实源码时，把 `--ir ...` 换成 `--top TOP --config "默认参数，无额外宏"`。顶层、有效配置和限制取自解析者的回报，仍须登记其 ID。快照中的 Python 文件只允许硬件描述源码，不执行生成器。
- `--goal` 记录必要的读者、范围、图幅、语言和交付要求，避免写入无关上下文。快照、配置、范围或目标改变后重新初始化。旧任务不能替新版本背书。

<a id="dispatch"></a>
## 2. 派工与回收

1. 查看返回的 `tasks`，为每项待办找到 `round1/<role>/`。通过宿主实际委派，不重复启动尚在执行的同一项任务。可并行处理不同的待办。
2. 按选定等级提供本角色的派工包、技能路径和私有临时目录。各级均仅允许使用本角色输入及技能资料，禁止查阅协调目录、其他派工包、历史成图、父对话和评测答案。只有 `strict` 要求宿主强制执行这些边界。
3. 在派工指令中提供准确路径。例如“在指定角色目录读取 task.json 和 in/request.json，按 read_first 查阅本角色指南，仅使用本包输入和技能资料。只将指定产物写入 out/，临时文件放在私有临时目录。不读其他角色或父对话，不再派工。”
4. 协调者保留原始 `task.json`，将各角色的 `out/` 带回对应派工包，逐份执行 `submit`。使用宿主返回的真实 Agent ID，不接受工作者自行声明的身份。每批回收后调用 `next`，为新一轮选择未使用过的目录。

```sh
ACTUAL="$LEVEL"  # 若本次委派降级，改为实际使用的等级
python3 "$S/cli.py" collaboration submit --isolation "$ACTUAL" --team "$TEAM" --rtl "$RTL" --agent "$WORKER_ID" --packet "$RUN/round1/architecture"
python3 "$S/cli.py" collaboration next --team "$TEAM" --rtl "$RTL" --packets "$RUN/round2"
```

`received` 只表示已收件，验收看 `next`。每次提交指定一个角色包，不能把整个轮次目录交给工作者。无需导出新包时省略 `--packets`。脚本按当前待办核对派工单、回执和内容版本，拒收过期任务或重复交件。身份真实性与权限隔离仍由宿主保证。

<a id="roles"></a>
## 3. 工作者按角色执行

<a id="work"></a>
### 交接约定

派工包的 `stage` 对应当前阶段。`read_first` 和 `read_on_demand` 分别列出首读章节和备查专题，路径相对于技能的 references 目录。运行 `python3 "$S/cli.py" common guide --role illustration` 读取绘图要点，替换角色名即可切换。指定 `--topic routing` 时仅输出对应专题。只回报状态、产物路径、关键结论、未确认项和需要协调的问题，不在对话中转发整份 IR、源码、日志或工作过程。

以本角色包为工作目录。先读 `task.json` 和 `in/request.json`，只做 `role` 指定的工作。只将 `output` 指定的一项写入 `out/`，不派生其他 Agent。中间图、日志和校样放在私有临时目录。遇到冲突或阻塞时报告位置和所缺证据，交协调者处理。

- `architecture` 精读 `project/`，按[架构交接规范](architecture/architecture_ir.md)生成 `out/architecture.json`。核实每个关键单元与连接的依据。
- `illustration` 从 `in/architecture.json` 自主构图，保留架构 ID。双语时只提交 `out/artwork/diagram.zh.svg` 与 `out/artwork/diagram.en.svg`，单语时只提交 `out/diagram.svg`。共用布局、图元和配色，按字长微调，两版分别校样，缺少依据时退回架构师。
- `semantic` 对照源码和成图，交回 `out/semantic.json`。`visual` 只按任务要求渲染并查看成图，交回 `out/visual.json`。两者独立审查同一版本。

<a id="depth"></a>
### 架构图的详略由谁决定

解析者指出影响展开的层级、重复实例、共享和例外连接。架构师根据用户主题和阅读尺寸选择[主层级与局部重点](architecture/abstraction.md#scope)，用[架构视图](architecture/architecture_ir.md)交接。绘图者按[实际尺寸](visualization/visual_style.md#density)试排。若必须改变视图才能画清，直接报告协调者，不要删减必画项后交件。

<a id="review"></a>
## 4. 两位审查者各自给出证据

- **语义**先从图上推演一次正常操作和一次边界情况，再回到源码查证。核实资源数量、共享关系、路径方向和两版译文的技术含义，并指出过度概括是否掩盖了决定结果的机制。写清源码位置和图上对应处，不能照抄架构师的预期。
- **视觉**按[目检步骤](visualization/visual_style.md#proofing)实际渲染，检查目标尺寸全图及高清局部。逐版核对主次、走线、图元、留白和缩印可读性，指出在哪个位置因细节过多而看不清主路径。不能渲染或没看完时明示范围。
- 两人不交换意见。将 `task.json` 的 `role` 与 `revision` 原样写入报告。语义报告填写 `normal`、`corner` 和可追溯的源码位置 `rtl`。无法定位证据时只能报 `partial` 并说明原因。视觉报告改用 `overview`、`detail`，不填 `rtl`。双语任务中，每位审查者都须核对两版，在报告中按请求原序填写 `"languages": ["zh", "en"]`。以下为单语返工报告示例。

```json
{
  "role": "semantic",
  "revision": "从 task.json 原样取值",
  "verdict": "revise",
  "rtl": ["stages.sv:2-5", "stages.sv:11-13"],
  "normal": "两条数据通路都在上升沿推进，图上三级寄存器的连接与源码一致。",
  "corner": "图中给首级标了复位清零。源码没有复位分支，流水线填满前不能保证输出为零。",
  "findings": [
    {"stage": "view", "at": "pair1", "issue": "架构视图多写了复位清零", "expected": "去掉无依据的复位属性和图上对应标注"}
  ]
}
```

通过填 `pass`，核查不全填 `partial` 并补 `reason`，两者的 `findings` 均填 `[]`。发现实际错误填 `revise`，每项写清阶段、位置、问题和验收条件。无法完成审查时不要编造观察或代签报告。

<a id="finish"></a>
## 5. 返工与交付

架构图若缺少关键机制或必须合并架构单元，协调者退回 `view`；仅需调整布局、走线或标注，退回 `drawing`。若视觉审查要求简化而语义审查确认该机制必要，保留机制，先压缩外围或局部放大。

 `blocked` 先核实输入、身份或派工单，`work` 表示仍有待办。`revise` 按最早出错的阶段处理。

| 阶段 | 协调者的处理 |
|---|---|
| `analysis` | 退回解析子 Agent 核实顶层、编译选项和源码并重新解析。验收后用新目录初始化任务 |
| `view` | 重新派给架构师 |
| `drawing` | 保留已核实的视图，只重派绘图 |
| `review` | 只重派报告不合格的审查任务，另一份有效报告仍保留 |

`next --packets` 在 `revise` 时也会导出可返工的待办，此时命令返回非零，仍应读取 JSON。按 `task.json` 的 `feedback` 修正问题，返工任务只写 `out/`。若由审查意见触发，输入中附有本角色上次通过自动检查的版本。先核对意见与源码是否一致，切勿为了通过审查而改写事实。用 `submit` 回收时，脚本将原件移入协调目录的 `history/`，不接收未修改的返工件。不要手动改回执或覆盖文件。

视图改变会换用新的绘图目录，成图改变需重新完成两项审查。任一语言的图发生变化，原有两份报告同时失效。相同问题反复出现时回查上游依据，无法消除的限制如实报告。

```sh
python3 "$S/cli.py" collaboration next --team "$TEAM" --rtl "$RTL" --strict
```

普通检查在 `blocked` 或 `revise` 时返回非零。严格检查要求任务达到 `ready`。由绘图子 Agent 从已审定的 `candidate` 导出对应 PNG，协调者核对版本和文件清单，按[交付约定](../SKILL.md#delivery)交付。`partial` 表示仍有未确认项、自动检查缺失或独立审查受限，列明 `limitations`，只作参考图。缺少独立报告时保留 `work`。若某位审查者报 `partial`，待缺少的条件补齐后，可按返回的待办仅补做该项审查。脚本只能检查交接件和身份记录，最终由协调者核实报告是否言之有据，再按[交付要求](../SKILL.md)答复。
