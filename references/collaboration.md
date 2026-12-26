# Multi-Agent 协作绘图

<a id="team"></a>
## 角色与独立性

`coordinator`（主 Agent）只负责协调与验收：确认范围、目标读者与验收标准，调用宿主工具委派子任务，核对证据与 artifact 后汇总交付。CLI 脚本只负责生成 task packet、校验 artifact 和推导状态，不能启动模型或分配权限。

```mermaid
flowchart TD
    C[coordinator] --> H[① analysis · 核实源码与配置]
    H -->|Hardware IR| A[② architecture · 提炼 Architecture IR]
    A -->|Architecture IR| I[③ illustration · 绘制中英文 SVG]
    I --> Q[逐版校验 SVG 与架构覆盖]
    Q --> S[semantic · 语义审查]
    Q --> V[visual · 视觉审查]
    S --> F[coordinator 验收交付]
    V --> F
```

- **角色独立**：3 名制作者（`analysis`、`architecture`、`illustration`）与 2 名审查者（`semantic`、`visual`）必须是 **5 名独立 subagent**。每人只承担单一角色，可跨语言复用；并发受限时串行执行。
- **Rework（返工）归属**：返工交原负责人，或交给未参与其他阶段的新 subagent。
- **身份核实**：`coordinator` 跨任务核实真实身份；脚本仅检查当前任务内的宿主 ID 与历史 receipt。角色数量不足时须明确报告缺失项。
- **角色与阶段映射**：返工协议中的阶段名 `analysis` / `view` / `drawing` / `review` 分别对应角色 `analysis` / `architecture` / `illustration` / `semantic` & `visual`。

<a id="isolation"></a>
## 选择宿主可用的最高隔离等级

`coordinator` 先确认当前会话可用的委派工具与权限。只要支持委派，就必须启动真实的 worker 与 reviewer。按优先级从上到下选择首个可用等级；某级不可用时降级尝试下一级，保留已验收产物。用户指定最低隔离等级时必须遵守。

| 等级 | 判定依据 | 委派方式 |
|---|---|---|
| `strict` | 宿主可对整个 subagent 及其工具强制执行文件访问边界 | 仅开放本角色输入、只读技能目录与运行依赖，仅允许写入 `out/` 与私有临时目录 |
| `worktree` | 宿主可为 subagent 创建独立 git worktree 并交接本次 task packet | 每个 subagent 使用独立 worktree 读取本次快照；worktree 仅隔离文件变更，不阻止跨目录读取 |
| `logical` | 宿主可委派，但共享工作区或无法确认更强隔离 | 为每个角色指定独立的 task packet 路径与角色指令，靠约定限制读写；**禁止**宣称具备系统级访问控制 |

- 仅凭已安装容器工具、可跑沙箱命令或可切换工作目录，不能判定为 `strict`。
- 尽量使用全新上下文；无法避免继承历史时仍须按角色委派，并如实披露上下文共享对盲审的影响。若 reviewer 已接触另一份报告或参与过制作，须更换人选；无法补齐时记录审查局限。
- `init` 可重复传入 `--available-isolation` 声明已确认的可用等级，脚本按上述顺序选出 `preferred_isolation`（未传时默认 `logical`）。脚本不负责创建沙箱或 worktree。
- 回收时用 `submit --isolation` 记录实际隔离等级；交付时依据 `next` 的 `actual_isolation` 说明各角色隔离情况及降级原因（旧 receipt 中的 `unknown` 表示未记录）。`next --strict` 只检查任务完成状态，与隔离等级无关。

<a id="start"></a>
## 1. 解析一次，锁定任务边界

<a id="assign"></a>
### `coordinator` 先委派 `analysis`

此时尚未初始化团队目录，不依赖 `task.json`。即使是小模块，也必须由 `analysis` subagent 核实源码。`coordinator` 确认目标与隔离等级，提供已知的顶层模块与编译选项、只读源码快照 `RTL`、技能脚本目录 `S` 及独立输出路径。快照仅包含本次 HDL 与必要编译输入，保留相对目录结构，排除符号链接、历史图纸、文档及其他工程。

派工示例：“你是 `analysis` subagent。先运行 `python3 "$S/cli.py" common guide --role analysis`，核实指定快照，只向指定输出目录写入解析结果。不要绘图，不要再次委派。”随指令附上路径与已知配置。

<a id="analyst"></a>
### `analysis` 执行

核实顶层模块、参数、宏、生效分支和嵌套文件列表，确认头文件均来自快照。按[前端指南](analysis/hdl_frontends.md)选择解析后端，**禁止**执行生成器。只回报产物路径、有效配置、诊断摘要与未确认项，不再委派。以下命令在私有工作目录执行，`OUT` 必须位于快照之外。

```sh
python3 "$S/cli.py" analysis parse --snapshot-root "$RTL" --top TOP -f "$RTL/files.f" -o "$OUT/hardware.json"
```

<a id="init"></a>
### `coordinator` 验收后初始化

核对回报与任务要求是否一致。需要完整 Hardware IR 时，将 `analysis` 交回的原件放入独立工作目录 `RUN` 下的 `hardware.json`；只有静态分析结论时改用源码参数。证据缺失或配置存疑时退回 `analysis`。`COORDINATOR_ID` 与 `ANALYST_ID` 必须取自宿主返回的真实 ID，脚本会拒绝两者同名，也拒绝 `coordinator` 提交任何制作或审查产物。旧版任务须在新目录按 `team/3` 协议重新初始化。

```sh
S="$SKILL_DIR/scripts"
TEAM="$RUN/team"
LEVEL=logical  # 替换为宿主确认的最高隔离等级
python3 "$S/cli.py" collaboration init --rtl "$RTL" --team "$TEAM" --coordinator "$COORDINATOR_ID" --agent "$ANALYST_ID" \
  --available-isolation "$LEVEL" --ir "$RUN/hardware.json" --lang both --goal "突出仲裁和返回路径，适合双栏论文通栏" \
  --packets "$RUN/round1"
```

- 无 `.f` 文件列表时，可直接用 `"$RTL"` 替换 `-f "$RTL/files.f"`；`-I`、`-D` 等编译选项见[前端指南](analysis/hdl_frontends.md)。快照仅允许 `.v .sv .vhd .vhdl .scala .py .bsv .vh .svh .inc .f .flist .vlt .mem .hex .mif` 文件。
- `--lang` 默认 `both`（中英文共用一份 Architecture IR 与一个团队目录），单语用 `zh` 或 `en`。默认绘制顶层，子层级加 `--scope 'TOP.lane[0]'`；仅在用户明确要求时加 `--allow-rtl-names`。
- 只有静态分析或直接源码核实时，将 `--ir ...` 替换为 `--top TOP --config "默认参数，无额外宏"`，仍须登记 `ANALYST_ID`。快照中的 `.py` 只允许是硬件描述源码，禁止执行。
- `--goal` 仅记录必要的读者、范围、图幅、语言与交付要求，不塞入无关上下文。快照、配置、范围或目标变更后必须重新初始化，旧任务不能替新版本背书。

<a id="dispatch"></a>
## 2. 派发与回收

1. 读取返回的 `tasks`，为每项待办定位 `round1/<role>/`。通过宿主实际委派，不重复启动仍在运行的同一任务；不同待办可并行派发。
2. 按选定隔离等级提供本角色的 task packet、技能路径与私有临时目录。所有等级均只允许访问本包输入与技能资料，**禁止**查阅协调目录、其他 task packet、历史成图、父对话或评测答案（仅 `strict` 由宿主强制执行）。
3. 派工指令需给出准确路径，例如：“读取指定目录下的 `task.json` 与 `in/request.json`，按 `read_first` 查阅指南，仅使用本包输入与技能资料。只将指定产物写入 `out/`，临时文件放在私有临时目录。不要查阅其他角色或父对话，不要再次委派。”
4. `coordinator` 保留原始 `task.json`，将各角色的 `out/` 回收至对应 task packet 后逐份执行 `submit`（使用宿主返回的真实 Agent ID，不采信 worker 自报身份）。每批回收后运行 `next`，为下一轮指定未使用的目录。

```sh
ACTUAL="$LEVEL"  # 本次委派发生降级时改为实际等级
python3 "$S/cli.py" collaboration submit --isolation "$ACTUAL" --team "$TEAM" --rtl "$RTL" --agent "$WORKER_ID" --packet "$RUN/round1/architecture"
python3 "$S/cli.py" collaboration next --team "$TEAM" --rtl "$RTL" --packets "$RUN/round2"
```

- `received` 仅表示已收件，是否通过验收以 `next` 为准。
- 每次 `submit` 只能指定单个角色包，不能把整轮目录交给 worker；无需导出新包时省略 `--packets`。
- 脚本按当前待办核对 task packet、receipt 与内容版本，自动拒收过期任务或重复提交；身份真实性与权限隔离仍由宿主保证。

<a id="roles"></a>
## 3. 按角色执行

<a id="work"></a>
### 交接约定

- task packet 中的 `stage` 对应当前阶段，`read_first` 与 `read_on_demand` 分别列出必读章节与备查专题（路径相对于 `references/`）。运行 `python3 "$S/cli.py" common guide --role <role>` 读取必读内容，加 `--topic <topic>` 仅输出指定专题。
- 以本角色包为工作目录：先读 `task.json` 与 `in/request.json`，只做 `role` 指定的工作，只将 `output` 指定的目标写入 `out/`，不派生子任务。中间图、日志与裁剪预览放在私有临时目录。
- 回报时只提供状态、产物路径、关键结论、未确认项与阻塞点，**不要**在对话中粘贴整份 IR、源码或大段日志。遇到冲突或证据缺失直接回报 `coordinator`。

各角色职责：
- **`architecture`**：精读 `project/`，按 [Architecture IR 规范](architecture/architecture_ir.md) 生成 `out/architecture.json`，核实每个单元与连接的源码依据。
- **`illustration`**：基于 `in/architecture.json` 自主构图并保留架构 ID。双语任务只提交 `out/artwork/diagram.zh.svg` 与 `out/artwork/diagram.en.svg`，单语只提交 `out/diagram.svg`。两版共用布局、符号与配色，按字长微调并分别验证；缺少事实依据时退回 `architecture`。
- **`semantic`**：对照源码与成图，交回 `out/semantic.json`。
- **`visual`**：按要求渲染并目检成图，交回 `out/visual.json`。两项审查针对同一版本独立进行。

<a id="depth"></a>
### 展开深度的分工

- `analysis` 指出影响展开的层级、重复实例、共享资源与例外连接。
- `architecture` 按用户主题与阅读尺寸确定[主层级与 zoom-in 重点](architecture/abstraction.md#scope)，通过 [Architecture IR](architecture/architecture_ir.md) 交接。
- `illustration` 按[目标尺寸](visualization/visual_style.md#density)试排；若必须调整 Architecture IR 才能画清，直接向 `coordinator` 反馈，**禁止**擅自删减必画项后提交。

<a id="review"></a>
## 4. 独立审查与证据要求

- **`semantic`**：先只看图推演一次正常操作与一次 corner case，再回源码查证。核实资源数量、共享关系、通路方向及中英文译文的技术一致性，指出过度概括是否掩盖了关键机制。必须写明源码位置与图上对应处，不得照抄 `architecture` 的描述。
- **`visual`**：按[目检清单](visualization/visual_style.md#proofing)实际渲染，检查目标尺寸全图与高清局部。逐版核对主次层次、走线、符号、留白与缩印可读性，具体指出哪里因细节过多淹没了主路径。无法渲染或未完整查看时必须说明范围。
- **独立性与报告格式**：两名 reviewer 互不交换意见；将 `task.json` 的 `role` 与 `revision` 原样写入报告。
  - `semantic` 报告填 `normal`、`corner` 和可追溯的源码位置 `rtl`；证据无法定位时只能报 `partial` 并说明原因。
  - `visual` 报告填 `overview`、`detail`，不填 `rtl`。
  - 双语任务中，两名 reviewer 都须核对两版，并在报告中按请求顺序填写 `"languages": ["zh", "en"]`。

以下为单语返工报告示例：

```json
{
  "role": "semantic",
  "revision": "从 task.json 原样取值",
  "verdict": "revise",
  "rtl": ["stages.sv:2-5", "stages.sv:11-13"],
  "normal": "两条数据通路都在上升沿推进，图上三级寄存器的连接与源码一致。",
  "corner": "图中给首级标了复位清零。源码没有复位分支，流水线填满前不能保证输出为零。",
  "findings": [
    {"stage": "view", "at": "pair1", "issue": "Architecture IR 多写了复位清零", "expected": "去掉无依据的复位属性和图上对应标注"}
  ]
}
```

- `verdict` 取值：通过填 `pass`，核查不全填 `partial` 并补 `reason`（两者 `findings` 均填 `[]`）；发现实际错误填 `revise`，每条 `finding` 须写清 `stage`、`at`、`issue` 与 `expected`。无法完成审查时禁止编造观察或代签报告。

<a id="finish"></a>
## 5. Rework（返工）与交付

若成图缺失关键机制或必须合并架构单元，退回 `view`；仅需调整布局、走线或标注，退回 `drawing`。若 `visual` 建议简化而 `semantic` 确认该机制必要，**保留该机制**，优先压缩外围细节或改用 zoom-in 面板。

状态处理：`blocked` 先核实输入、身份或 task packet；`work` 表示仍有待办；`revise` 按最早出错的阶段处理：

| 阶段 | `coordinator` 处理方式 |
|---|---|
| `analysis` | 退回 `analysis` 重新核实顶层、编译选项与源码；验收后在新目录重新初始化 |
| `view` | 重新派发给 `architecture` |
| `drawing` | 保留已核实的 Architecture IR，仅重派 `illustration` |
| `review` | 仅重派报告不合格的 reviewer，保留另一份有效报告 |

**Rework 规则**：
- `next --packets` 在 `revise` 状态下也会导出待返工的 task packet（退出码非零，仍须解析 JSON）。
- 按 `task.json` 中的 `feedback` 修正，结果只写入 `out/`；由 review 触发的返工包会在 `in/` 附带上次通过自动检查的版本。
- **核对事实优先**：先核实 review 意见是否与源码一致，禁止为通过审查而篡改硬件事实。
- `submit` 回收时会自动将旧版移入协调目录的 `history/`，并拒绝未修改的重复提交；**禁止**手动修改 receipt 或覆盖文件。
- Architecture IR 变更会切换新的绘图目录；成图任意一版（中文或英文）改动，原有两份 review 报告同时失效，须重新审查。同类问题反复出现时回查上游依据，无法消除的限制如实披露。

```sh
python3 "$S/cli.py" collaboration next --team "$TEAM" --rtl "$RTL" --strict
```

- 普通检查在 `blocked` 或 `revise` 时返回非零；`--strict` 要求达到 `ready`。
- 达标后由 `illustration` 从已审定的 `candidate` 导出对应 PNG，`coordinator` 核对版本与文件清单后按[交付约定](../SKILL.md#delivery)交付。
- `partial` 表示存在未确认项、自动检查缺失或独立审查受限，须列明 `limitations` 并标为参考图；缺少独立报告时状态保持 `work`。若某位 reviewer 报 `partial`，待缺失条件补齐后仅补做该项审查即可。脚本只校验交接文件与身份记录，`coordinator` 须最终确认报告言之有据。
