# Multi-Agent 协作绘图

<a id="team"></a>
## 角色与交接

`coordinator` 通过宿主委派四名独立 subagent，负责验收与交付。CLI 管理 task packet、版本和校验。实线表示任务依赖，各角色经 `coordinator` 交接；虚线表示 rework。

```mermaid
%%{init: {'theme':'base','themeVariables':{'edgeLabelBackground':'#FFFFFF','lineColor':'#64748B'},'flowchart':{'nodeSpacing':56,'rankSpacing':48,'diagramPadding':12}}}%%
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

`coordinator` 只调度和验收。四名 subagent 各司一职，可处理两种语言。返工交原负责人或未兼任其他角色的新人。以宿主提供的真实 ID 核实身份，禁止角色间互相转派。尽量使用独立上下文，披露共享上下文的影响。参与制作或看过另一份报告的人不得担任审查者。

按宿主能力选择最高可用等级，遵守用户指定的下限。CLI 只记录等级，不创建隔离环境。

- `strict`：宿主对 Agent 及工具强制执行文件访问边界。输入与技能目录只读，仅可写 `out/` 和私有临时目录。
- `worktree`：每人独立 git worktree，只隔离改动，无法阻止跨目录读取。
- `logical`：共享工作区，按约定限制访问。无法确认更强隔离时使用此级别。

<a id="start"></a>
<a id="init"></a>
## 初始化

准备独立、只读的 `RTL` 快照，保留 HDL 和必要编译输入的相对路径，排除符号链接、旧图、文档和无关工程。工作目录 `RUN` 放在快照外。将下例目标替换为实际需求，传入宿主确认的隔离等级和协调者 ID。

```sh
S="$SKILL_DIR/scripts/cli.py"
TEAM="$RUN/team"
python3 "$S" collaboration init --rtl "$RTL" --team "$TEAM" \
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
python3 "$S" collaboration submit --team "$TEAM" --rtl "$RTL" \
  --agent "$WORKER_ID" --isolation "$ACTUAL" --packet "$RUN/round1/architecture"
python3 "$S" collaboration next --team "$TEAM" --rtl "$RTL" --packets "$RUN/round2"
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

- `semantic`：先看图推演一次正常操作和一个边界情况，再回查 `project/` 源码与有效配置。核实资源数量、共享、方向、时序、遗漏与译文。用 Architecture IR 定位偏差，独立写明图上位置和源码证据。提交 `out/semantic.json`。
- `visual`：实际渲染并目检目标尺寸全图与高清局部，判断主路径、归属和关键机制能否辨认。提交 `out/visual.json`，将下例中的 `normal`、`corner` 和 `rtl` 换成 `overview` 和 `detail`。

从 `task.json` 复制 `role`、`revision`。双语须逐版核查并附 `"languages": ["zh", "en"]`。通过填 `pass`，证据不全填 `partial` 并附 `reason`，两者的 `findings` 均为 `[]`。无法定位源码时语义审查只能报 `partial`。

发现错误填 `revise`。每条问题按责任填写 `stage`：输入有误用 `inputs`，硬件理解或架构取舍有误用 `architecture`，成图表达错误用 `illustration`。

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
## 返工与验收

依据 `next` 的 JSON 处理结果。`blocked` 和 `revise` 返回非零，仍须读取输出。`next --strict` 仅在 `ready` 时返回零。

- `work`：继续待办。缺少独立报告时不得代签。
- `blocked`：检查快照、身份与任务包。
- `revise`：输入错误须重新初始化。其余按 `tasks` 派发返工，报告有误仅修对应报告。多类问题先修架构，再把仍适用的意见传给绘图者。保留必要机制，优先简化外围细节。
- `partial`：补齐缺失条件，按待办补审。仍有限制时列明 `limitations`，仅作为参考图交付。
- `ready`：核对两份报告的证据、`actual_isolation` 和降级原因。按需由绘图者从审定的 `candidate` 导出 PNG，协调者核对版本与[交付清单](../SKILL.md#delivery)。

审查触发的制作返工附带上一版。`submit` 自动归档旧件，拒收未改动或过期的提交。不得手改记录。Architecture IR 变化须重新绘图，任一版 SVG 变化须重新双审。
