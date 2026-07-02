# EPIC V2 AUDIT REPORT

审计对象：

- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2.md`
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md`
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md`

审计边界：只审计 EPIC v2 是否可进入 Story generation（故事生成）阶段；未修改 EPIC，未生成 Story。

## PASS / FAIL

FAIL

EPIC v2 已解决大部分 v1 dependency（依赖）和 contract bootstrap（契约引导）问题，但仍不满足进入 Story generation（故事生成）的门禁。阻塞点有两个：

1. execution_order（执行顺序）没有满足 runtime-first initialization（运行时优先初始化）。
2. 多个 Story 级接口仍依赖未正式 materialized（落地）的 schema（结构定义）。

## CRITICAL ISSUES（必须修）

### CRIT-01: execution_order 未满足 runtime-first initialization（运行时优先初始化）

证据：

- `epics_v2.md:343-346` 将 E-05、E-03 排在 E-01 Runtime Core Loop（运行时核心闭环）之前。
- `epics_v2.md:344` 明确 E-03 Agent Execution Layer（智能体执行层）在 execution_order 4。
- `epics_v2.md:345` 明确 E-01 Runtime Core Loop（运行时核心闭环）在 execution_order 5。
- `mvp_execution_design.md:655-670` 的实现就绪清单要求先落地 contracts（契约）和 `StateGuard`（状态守卫），再实现 store（存储）和 Runtime（运行时）主流程，然后才接 fake AgentHarness（假智能体执行壳）。
- `final-architecture-v1.md:75-88` 明确 Runtime（运行时）是唯一 CONTROL_PLANE（控制面），并规定 Runtime 提交顺序先于 Agent 输出提交。

影响：

- Story generator（故事生成器）若按当前拓扑生成，可能先实现 Agent 执行层，再补 Runtime 验证门和 StateGuard，违背控制面先行原则。
- E-03 可以依赖 E-00 的 `AgentDraft` / `ReviewResult` schema（结构定义）先写 fake contract test（假契约测试），但不应在 Runtime 骨架、StateGuard、RuntimeValidationGate（运行时校验门）之前成为完整实现 Story。

阻塞判定：必须修。Story generation（故事生成）应先有 Runtime skeleton（运行时骨架）、StateGuard（状态守卫）、validation gate（校验门）和 commit boundary（提交边界），再生成完整 Agent execution（智能体执行）故事。

### CRIT-02: 仍存在未定义或未落地的 Story 级 schema（结构定义）

证据：

- E-00 覆盖了 `DomainEvent`、`state.json` / `SessionState`、`AgentDraft`、`ReviewResult`、`ToolRequest` / `ToolResult`、`SkillContract`，见 `epics_v2.md:288-312`。
- E-01 仍直接暴露 `RawCommand`、`SessionCommand`、`StateDecision`、`CliViewModel`、`ContextPack`、`AgentTask`，见 `epics_v2.md:32-40`。
- E-03 仍直接暴露 `AgentTask`、`ReviewContext`，见 `epics_v2.md:92-97`。
- E-04 仍直接暴露 `ToolSpec`，见 `epics_v2.md:124-128`。
- E-05 仍直接暴露 `ContextPlan`、`ContextPack`、`MemorySlice`、`SourceRef`，见 `epics_v2.md:153-158`。
- E-07 仍直接暴露 `RawCommand`、`CliViewModel`，见 `epics_v2.md:211-212`。
- `mvp_execution_design.md:94` 只给出 `AgentTask` 最小字段描述，未把它作为 E-00 schema 文件或等价契约落地。
- `mvp_execution_design.md:435-439` 在主执行流中使用 `RawCommand`、`SessionCommand`、`ContextPlan`、`ContextPack`、`AgentTask`，但这些不是 E-00 bootstrap（引导）契约清单的一部分。

影响：

- 每个 EPIC 虽然声明了可 mock（模拟），但 Story 生成时会被迫自行发明上述结构，导致跨 Story contract drift（契约漂移）。
- E-01、E-03、E-05、E-07 不能稳定独立实现，因为 mock boundary（模拟边界）的输入/输出形状不完整。

阻塞判定：必须修。至少需要在 E-00 或 Bootstrap Contract References（引导契约引用）中补齐以下 schema（结构定义）或明确等价类型契约：`RawCommand`、`SessionCommand`、`StateDecision`、`CliViewModel`、`AgentTask`、`ContextPlan`、`ContextPack`、`MemorySlice`、`ReviewContext`、`ToolSpec`、`SourceRef`，以及 `DomainEvent.payload` 的 per-event payload schema（按事件类型划分的载荷结构定义）。

## HIGH ISSUES

### HIGH-01: E-07 没有显式依赖 E-00 contract（契约）

证据：

- `epics_v2.md:347` 中 E-07 的 Depends on（依赖）只有 E-01、E-02。
- dependency DAG（依赖图）中没有直接的 `E-00 -> E-07` 边，见 `epics_v2.md:349` 之后的 DAG。
- E-07 却直接使用 `RawCommand` 和 `CliViewModel`，见 `epics_v2.md:211-212`。

影响：E-07 通过 E-01/E-02 可以 transitive（传递）依赖 E-00，但 Story generation（故事生成）通常按单个 EPIC 的 dependency list（依赖列表）裁剪上下文；E-07 容易漏掉命令和视图模型契约。

### HIGH-02: E-00 标题仍带 “IF NEEDED”，削弱 contract-first bootstrapping（契约优先引导）

证据：

- `epics_v2.md:273` 标题为 `CONTRACT BOOTSTRAP (EPIC 0 IF NEEDED)`。
- 但 execution_order（执行顺序）将 E-00 放在 order 0，见 `epics_v2.md:336-340`。

影响：语义上 E-00 不是 optional（可选），而是 mandatory gate（强制门禁）。Story generation（故事生成）阶段不应把它当可跳过项。

### HIGH-03: canonical dependency source（规范依赖来源）不够单一

证据：

- 原始 E-01 文本仍保留对 E-02/E-03/E-05/E-06 的依赖，见 `epics_v2.md:18-23`。
- 增量修复区又声明通过 execution_order（执行顺序）修复 forward dependency（前向依赖），见 `epics_v2.md:320-326`。

影响：如果 Story generator（故事生成器）直接读取 ORIGINAL EPICS（原始史诗）中的 Dependencies（依赖），会看到编号层面的 forward dependency（前向依赖）；如果读取 execution_order（执行顺序），则可得到修正后的拓扑。v2 需要明确 Story generation 只能以 `execution_order` 和 `dependency DAG` 为 canonical source（规范来源）。

## DEPENDENCY DAG ANALYSIS

有效拓扑按 `epics_v2.md:336-347` 读取：

| Order | EPIC | 依赖 | 审计结果 |
| ---: | --- | --- | --- |
| 0 | E-00 Contract Bootstrap（契约引导） | 无 | PASS |
| 1 | E-02 Event Sourcing System（事件溯源系统） | E-00 | PASS |
| 2 | E-06 Skill System（技能系统） | E-00 | PASS |
| 3 | E-05 Memory & Context System（记忆与上下文系统） | E-00、E-02 | PASS |
| 4 | E-03 Agent Execution Layer（智能体执行层） | E-00、E-05、E-06 | DAG PASS，execution order FAIL |
| 5 | E-01 Runtime Core Loop（运行时核心闭环） | E-00、E-02、E-03、E-05、E-06 | DAG PASS，runtime-first FAIL |
| 6 | E-04 Tool & MCP Layer（工具与 MCP 层） | E-00、E-01、E-05、E-06 | PASS |
| 7 | E-07 CLI Interface Layer（命令行界面层） | E-01、E-02 | DAG PASS，direct E-00 dependency FAIL |

Forward dependency（前向依赖）：

- 按 `execution_order` 审计：没有 forward dependency（前向依赖）。
- 按 ORIGINAL EPICS（原始史诗）编号和原始 Dependencies（依赖）直接审计：仍可看到 E-01 依赖 E-02/E-03/E-05/E-06 的编号前向关系。v2 用 dependency fixes（依赖修复）解释了这个问题，但没有强制声明 Story generation（故事生成）必须以 execution_order 为准。

Circular dependency（循环依赖）：

- 未发现实现级 circular dependency（循环依赖）。
- `epics_v2.md:328-332` 的循环检查结论与拓扑表一致。

EPIC 0 contract（契约）覆盖：

- E-02/E-06/E-05/E-03/E-01/E-04 都显式依赖 E-00。
- E-07 只传递依赖 E-00，不是显式依赖。
- 因此“所有 EPIC 显式依赖 EPIC 0 contract”不成立。

## CONTRACT GAPS

已满足的必查契约：

- `DomainEvent` schema（领域事件结构定义）：PASS，见 `epics_v2.md:288`、`epics_v2.md:307`。
- `state.json` / `SessionState` schema（状态快照结构定义）：PASS，见 `epics_v2.md:289`、`epics_v2.md:308`。
- `AgentDraft` schema（智能体草稿结构定义）：PASS，见 `epics_v2.md:290`、`epics_v2.md:309`。
- `ToolRequest` / `ToolResult` schema（工具请求/工具结果结构定义）：PASS，见 `epics_v2.md:292`、`epics_v2.md:311`。
- `SkillContract` schema（技能契约结构定义）：PASS，见 `epics_v2.md:293`、`epics_v2.md:312`。

额外已补齐但不在用户必查清单中的契约：

- `ReviewResult` schema（审查结果结构定义）：PASS，见 `epics_v2.md:291`、`epics_v2.md:310`。

仍缺失或未正式落地的契约：

- Command/view model（命令/视图模型）契约：`RawCommand`、`SessionCommand`、`StateDecision`、`CliViewModel`。
- Runtime task/context（运行时任务/上下文）契约：`AgentTask`、`ContextPlan`、`ContextPack`、`MemorySlice`、`ReviewContext`。
- Tool registry（工具注册）契约：`ToolSpec`。
- Common source reference（通用来源引用）契约：`SourceRef` 虽在 MVP 文档中作为 common type（通用类型）出现，但未纳入 E-00 materialized schema（落地结构定义）。
- Event payload（事件载荷）契约：`DomainEvent.payload` 要求匹配 event_type（事件类型）专属 payload schema（载荷结构定义），但 v2 未明确每个 event_type 的 payload schema 文件或表格。

## EXECUTION ORDER VALIDATION

contract-first bootstrapping（契约优先引导）：PASS

- E-00 位于 execution_order 0。
- E-00 覆盖用户指定的五类核心 schema（结构定义），并额外覆盖 `ReviewResult`。

runtime-first initialization（运行时优先初始化）：FAIL

- 当前顺序为 E-00 -> E-02 -> E-06 -> E-05 -> E-03 -> E-01 -> E-04 -> E-07。
- E-03 Agent Execution Layer（智能体执行层）早于 E-01 Runtime Core Loop（运行时核心闭环），与 Runtime 唯一控制面和 `StateGuard` 先行要求冲突。
- 更安全的 Story generation（故事生成）顺序应至少保证 E-01 的 Runtime skeleton（运行时骨架）、StateGuard（状态守卫）、RuntimeValidationGate（运行时校验门）和 ports（端口）先于 E-03 完整实现。

event sourcing precedence（事件溯源优先级）：PARTIAL PASS

- E-02 位于 E-05/E-01/E-07 之前，满足 `events.jsonl` 作为唯一事实源、`state.json` 作为可重建快照的优先级。
- 但 E-02 依赖 `DomainEvent.payload` per-event schema（按事件类型划分的载荷结构定义），该部分仍未在 E-00 中完全 materialized（落地），所以只能判定为部分通过。

## FINAL VERDICT

- READY FOR STORY CREATION: NO

放行条件：

1. 将 E-00 从 optional wording（可选措辞）改为 mandatory bootstrap（强制引导），并声明 Story generation（故事生成）只以 `execution_order` / `dependency DAG` 为规范依赖来源。
2. 补齐缺失的 Story 级 schema（结构定义）：`RawCommand`、`SessionCommand`、`StateDecision`、`CliViewModel`、`AgentTask`、`ContextPlan`、`ContextPack`、`MemorySlice`、`ReviewContext`、`ToolSpec`、`SourceRef`、各 `DomainEvent.payload` schema。
3. 调整执行顺序，使 Runtime skeleton（运行时骨架）、StateGuard（状态守卫）、RuntimeValidationGate（运行时校验门）和 commit boundary（提交边界）先于完整 Agent Execution Layer（智能体执行层）实现。
4. 为 E-07 增加显式 E-00 dependency（契约依赖），避免 CLI Story（命令行界面故事）漏掉 `RawCommand` 和 `CliViewModel` 契约。
