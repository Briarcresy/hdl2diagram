# Multi-Agent 协作绘图

<a id="team"></a>
## 角色与交接

`coordinator` 通过宿主委派四名独立 subagent，负责验收与交付。CLI 管理 task packet、版本和校验。实线表示任务依赖，各角色经 `coordinator` 交接；虚线表示 rework。

```mermaid
%%{init: {'theme':'base','themeVariables':{'edgeLabelBackground':'transparent','lineColor':'#64748B'},'themeCSS':'.edgeLabel, .edgeLabel * { background: transparent !important; } .edgeLabel rect { fill: transparent !important; } @media (prefers-color-scheme: dark) { .edgeLabel span, .edgeLabel p, .edgeLabel text { color: #E2E8F0 !important; fill: #E2E8F0 !important; } }','flowchart':{'nodeSpacing':56,'rankSpacing':48,'diagramPadding':12}}}%%
flowchart TD
    C(["coordinator<br/>明确需求与范围"]) --> T{{"CLI<br/>初始化协作任务"}}
    T -->|"HDL 与绘图要求"| A("architecture<br/>核实配置，提炼架构")
    A -->|"Architecture IR"| I("illustration<br/>绘制 SVG")
    I -->|"Candidate SVG"| Q{{"CLI<br/>校验 SVG 与架构覆盖"}}

    subgraph Review["独立盲审 · 默认并行"]
        direction LR
        S("semantic<br/>核对硬件语义")
        V("visual<br/>检查构图与排版")
    end

    Q --> S
    Q --> V
    S -->|"Semantic Report"| D{"coordinator<br/>综合验收"}
    V -->|"Visual Report"| D

    D -->|"ready"| F(["按需导出 PNG<br/>核对版本并交付"])
    D -.->|"revise: 排版/走线问题"| I
    D -.->|"revise: 架构问题"| A

    classDef agent fill:#FFEDD5,stroke:#EA8C35,stroke-width:1px,color:#7C2D12
    classDef main fill:#DBEAFE,stroke:#3B82F6,stroke-width:1px,color:#1E3A8A
    classDef cli fill:#F1F5F9,stroke:#94A3B8,stroke-width:1px,color:#334155
    classDef done fill:#D1FAE5,stroke:#10B981,stroke-width:1px,color:#065F46

    class A,I,S,V agent
    class C,D main
    class T,Q cli
    class F done

    style Review fill:transparent,stroke:#EA8C35,stroke-width:1px,color:#EA8C35
```

<a id="isolation"></a>
## 委派与隔离

`coordinator` 只负责调度与验收，不亲自画图或审图。4 名 subagent 各司一职，每人可同时处理中英文两版。需要 rework 时，交给原负责人，或换一名没参与过其他阶段的新 subagent。角色身份一律以宿主返回的真实 ID 为准，禁止角色之间私下转派。

尽量给每个角色开干净的独立会话；如果宿主无法隔离上下文，交付时要说明这对 blind review 的影响。凡是参与过制作、或看过另一份审查报告的 Agent，都不能再担任 reviewer。

隔离级别按宿主实际能力从高到低选，但不能低于用户指定的底线（CLI 只记录隔离级别，不负责建沙箱）：

- `strict`：宿主对 Agent 及工具强制执行文件访问边界；输入与技能目录只读，仅允许写 `out/` 和私有临时目录。
- `worktree`：每人独立 git worktree，只隔离文件改动，无法阻止跨目录读取。
- `logical`：共享工作区，靠约定限制访问；无法确认更强隔离时用这一级。

<a id="start"></a>
<a id="init"></a>
## 初始化

准备独立、只读的 `RTL` 快照，保留 HDL 和必要编译输入的相对路径，排除符号链接、旧图、文档和无关工程。工作目录 `RUN` 放在快照外。将下例目标替换为实际需求，传入宿主确认的隔离等级和协调者 ID。

```sh
S="$SKILL_DIR/scripts/cli.py"
TEAM="$RUN/team"
python3 "$S" team init --rtl "$RTL" --team "$TEAM" \
  --coordinator "$COORDINATOR_ID" --available-isolation "$LEVEL" \
  --goal "双栏论文通栏，突出读请求仲裁和响应返回" --packets "$RUN/round1"
```

- 已知顶层、配置或子层级时传 `--top`、`--config`、`--scope`。缺省由 `architecture` 核实。已有同一快照的完整 Hardware IR 可用 `--ir` 代替顶层与配置，无须预先解析。
- `--lang` 默认 `both`，单语选 `zh` 或 `en`。仅在用户要求时加 `--allow-rtl-names`。
- `team/4` 从 `architecture` 开始。旧任务或快照、配置、范围、目标发生变化时，在新目录重新初始化。

<a id="dispatch"></a>
## 派发与回收

按 `tasks` 将对应的 `roundN/<role>/`、技能路径和私有临时目录交给各角色，保留原始 `task.json`。将首个 task packet 交给 `architecture`，要求每人先读包内的 `task.json` 和 `in/request.json`，按 `read_first` 工作。不要重复派发仍在执行的任务。`semantic` 与 `visual` 必须针对同一版本独立 blind review，默认并行派发，仅在宿主并发受限时串行执行；无论哪种调度方式，两名 reviewer 均不得接触对方的审查意见。

逐份回收 `out/`，使用宿主确认的 ID 和实际隔离等级提交。`received` 仅表示已收件。每批提交后运行 `next`，为下一轮选择未使用的目录。

```sh
python3 "$S" team submit --team "$TEAM" --rtl "$RTL" \
  --agent "$WORKER_ID" --isolation "$ACTUAL" --packet "$RUN/round1/architecture"
python3 "$S" team next --team "$TEAM" --rtl "$RTL" --packets "$RUN/round2"
```

<a id="work"></a>
## Task Packet 约束

只读本包输入和技能资料，按需查阅 `read_on_demand`。禁止查阅父对话、其他 task packet、协调目录、历史成图和评测答案。

只将 `output` 指定的产物写入 `out/`，其他文件放私有临时目录。按 `feedback` 核实并修正问题。向 `coordinator` 回报状态、路径、关键结论与未确认项，不粘贴完整源码、IR 或日志。

<a id="draw-task"></a>
## 绘图交接

依据 `in/architecture.json` 构图。事实缺失或必须增删架构单元时，先请 `coordinator` 转交 `architecture` 核实。单语提交 `out/diagram.svg`，双语在 `out/artwork/` 中只提交 `diagram.zh.svg` 和 `diagram.en.svg`。两版共用拓扑与布局，分别排版和校验。

<a id="review"></a>
## 独立审查

- `semantic`：先只看图推演一次正常操作和一个 corner case，再回查 `project/` 源码与生效配置。核对资源数量、共享关系、方向、时序、遗漏与中英文译文。特别留意抽象造成的失真，例如把时分复用画成并行硬件，或省略决定路径的选择条件。结合 Architecture IR 定位偏差，独立写明图上位置和源码证据，提交 `out/semantic.json`。
- `visual`：实际渲染并检查目标尺寸下的全图和高清局部，判断主路径、资源归属和关键机制是否一目了然。检查外围信息是否淹没重点、面板是否重复，以及位置或连线是否暗示了错误的归属与流向。提交 `out/visual.json`（把下例中的 `normal`、`corner` 和 `rtl` 换成 `overview` 和 `detail`）。

从 `task.json` 原样复制 `role` 和 `revision`。双语任务必须逐版核查并写明 `"languages": ["zh", "en"]`。
- 通过填 `pass`；条件不足、没法完整核查时填 `partial` 并在 `reason` 里写明原因（两者的 `findings` 均填 `[]`）。找不到对应源码证据时，`semantic` 只能报 `partial`。
- 发现错误填 `revise`，每条 `finding` 按责任填 `stage`：输入快照或配置有误填 `inputs`，硬件理解或架构取舍有误填 `architecture`，成图表达有误填 `illustration`。

```json
{
  "role": "semantic",
  "revision": "从 task.json 原样取值",
  "verdict": "revise",
  "rtl": ["stages.sv:2-5", "stages.sv:11-13"],
  "normal": "两条数据通路都在上升沿推进，图上三级寄存器的连接与源码一致。",
  "corner": "图中给首级标了复位清零。源码没有复位分支，流水线填满前不能保证输出为零。",
  "findings": [
    {"stage": "architecture", "at": "pair1", "issue": "Architecture IR 多写了复位清零", "expected": "去掉无依据的复位属性和图上对应标注"}
  ]
}
```

<a id="finish"></a>
## Rework 与验收

根据 `next` 输出的 JSON 决定下一步。`blocked` 和 `revise` 退出码非零，但仍要读 JSON 输出；`next --strict` 只在达到 `ready` 时返回 0。

- `work`：继续派发待办；缺少独立审查报告时，不得代签。
- `blocked`：先排查快照、Agent ID 和 task packet。
- `revise`：如果是输入快照或配置有误（`inputs`），必须重新初始化；其余情况按 `tasks` 派发 rework。如果只是某份审查报告本身不合格，只重做那份报告即可。同时存在架构和绘图问题时，先修 `architecture`，再把仍然适用的意见转给 `illustration`（核心机制优先保留，画面挤时先砍外围细节）。
- `partial`：补齐缺失条件后，按待办补做对应审查；如果限制无法消除，交付时列明 `limitations`，仅作为参考图交付。
- `ready`：核对两份报告的证据、`actual_isolation` 以及是否有降级。确认无误后，让 `illustration` 从通过审查的 `candidate` 导出 PNG，`coordinator` 按[交付清单](../SKILL.md#delivery)核对版本后交付。

由审查触发的 rework 包里会附带上一版产物。`submit` 会自动把旧版本归档进 `history/`，并拒收原封未动或已过期的提交——不要手动去改状态记录。只要 Architecture IR 有变动就必须重画，只要中英文任意一版 SVG 有改动就必须重新走一遍双人审查。
