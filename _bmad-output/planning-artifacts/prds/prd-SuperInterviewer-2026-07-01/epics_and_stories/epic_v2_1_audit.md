# EPIC V2 AUDIT REPORT

审计对象：

- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md`
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md`
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md`
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/control-resolution-plan.md`

审计边界：只审计是否可以进入 Story generation（故事生成）阶段；未修改 EPIC，未生成 Story。

## PASS / FAIL

FAIL

完整保留检查：PASS。`epics_v2-1.md` 逐字包含 `epics.md` v1 原文，工具核对结果为 `contains_v1_verbatim=True`，v1 长度 13332，v2-1 长度 24282；v1 中 E-01 到 E-07 共 7 个 EPIC，在 v2-1 的 `ORIGINAL EPICS (VERBATIM PRESERVED)` 区域仍为 7 个。未发现 v1 acceptance criteria（验收标准）被删除、压缩或语义改写。

Story 门禁结论：FAIL。v2-1 已补入 mandatory（强制）E-00 Contract Bootstrap（契约引导层）、dependency fixes（依赖修复）、topological sort（拓扑排序）和每个 EPIC 的 contract projection（契约投影），但仍有两个阻塞项：runtime-first（运行时优先）顺序未满足；Story 级共享 schema（结构定义）仍未完整落地。

## CRITICAL ISSUES（阻塞Story）

### CRIT-01: execution order（执行顺序）仍不满足 runtime-first（运行时优先）

证据：

- `epics_v2-1.md:346-356` 的执行顺序是 E-00 -> E-02 -> E-06 -> E-05 -> E-03 -> E-01 -> E-04 -> E-07。
- `epics_v2-1.md:354-355` 将 E-03 Agent Execution Layer（智能体执行层）排在 E-01 Runtime Core Loop（运行时核心闭环）之前。
- `mvp_execution_design.md:655-670` 的实现就绪清单要求先落地 contracts（契约）和 `StateGuard`（状态守卫），再实现 store（存储）和 Runtime（运行时）主流程，然后才接 fake AgentHarness（假智能体执行壳）。
- `final-architecture-v1.md:75-88` 和 `control-resolution-plan.md:24-43` 均锁定 Runtime 是唯一 CONTROL_PLANE（控制面）、STATE OWNER（状态所有者）和 FLOW OWNER（流程所有者）。

影响：如果 Story generator（故事生成器）按 v2-1 当前顺序生成完整 E-03 Story，会先实现 Agent 执行层，再补 Runtime validation gate（运行时校验门）、StateGuard 和 commit boundary（提交边界），违反控制面先行原则。

阻塞判定：必须修。允许 E-03 先写 contract-only（仅契约）或 fake harness（假执行壳）契约测试，但完整 Agent execution Story 不应早于 E-01 的 Runtime skeleton（运行时骨架）、StateGuard、RuntimeValidationGate 和 commit boundary。

### CRIT-02: 仍存在未完整定义的 Story 级共享 schema（结构定义）

证据：

- E-00 覆盖用户指定的核心 schema：`DomainEvent`、`state.json`、`AgentDraft`、`ToolRequest` / `ToolResult`、`SkillContract`、`ReviewResult`，见 `epics_v2-1.md:281-303`。
- 但 E-01/E-03/E-05/E-07 仍直接使用 `RawCommand`、`SessionCommand`、`StateDecision`、`CliViewModel`、`AgentTask`、`ContextPlan`、`ContextPack`、`MemorySlice`、`ReviewContext`、`ToolSpec`、`SourceRef`，其中多数只在 projection（投影）中被命名，没有字段级 schema、枚举或错误语义。
- `mvp_execution_design.md:191-427` 定义了 `DomainEvent`、`state.json`、`AgentDraft`、`ToolRequest` / `ToolResult`、`ReviewResult`，但没有把所有命令、视图模型、上下文、ReviewContext（审查上下文）、ToolSpec（工具规格）列为可直接生成 Story 的 schema 文件或等价契约。
- `DomainEvent.payload` 要求匹配各 `event_type` 的专属 payload schema（事件载荷结构定义），但 v2-1 没有列出每个事件类型的 payload 字段、必填项、source_refs（来源引用）要求和状态副作用。

影响：每个 EPIC 虽然声明可 mock（模拟），但 Story 生成时仍会被迫临时发明输入输出结构，导致跨 Story contract drift（契约漂移）。

阻塞判定：必须修。至少需要在 E-00 或等价 Contract Pack（契约包）中补齐：`RawCommand`、`SessionCommand`、`StateDecision`、`CliViewModel`、`AgentTask`、`ContextPlan`、`ContextPack`、`MemorySlice`、`ReviewContext`、`ToolSpec`、`SourceRef`，以及每个 `DomainEvent.event_type` 的 payload schema。

## HIGH ISSUES

### HIGH-01: `mvp_execution_design.md` 的实现清单遗漏 `contracts/skill_contract.schema.json`

证据：`mvp_execution_design.md:655-663` 的 readiness checklist（就绪清单）列出 `events.schema.json`、`state.schema.json`、`agent_draft.schema.json`、`tool.schema.json`、`review_result.schema.json`，但没有列出 `contracts/skill_contract.schema.json`。

影响：v2-1 的 E-00 已补上 SkillContract（技能契约）schema 要求，但架构执行清单没有同步；Story 生成器若以 `mvp_execution_design.md` 的清单为硬入口，可能漏掉 E-06 的最小前置契约。

### HIGH-02: Tool（工具）集成路径仍未在 Runtime 主流程中显式闭环

证据：`control-resolution-plan.md:70` 要求 Runtime 生成 `ToolRequest`，Tool Router 返回 `ToolResult`，Runtime 决定是否提交；但 `mvp_execution_design.md:431-445` 的主流程仍是 CLI -> Runtime -> Agent -> Reviewer -> Commit，没有显式 ToolRequest -> ToolResult -> Runtime validation 分支。

影响：E-04 可以独立 mock，但 Story 生成时不容易确定哪些 Runtime task（运行时任务）触发工具、工具失败如何进入 `CliViewModel`、以及 ToolResult 如何参与后续 Agent/Reviewer 流程。

### HIGH-03: canonical dependency source（规范依赖来源）需要继续强调

证据：v1 preserved（保留）区域仍保留 E-01 依赖 E-02/E-03/E-05/E-06 的编号前向关系；v2-1 通过 `DEPENDENCY FIXES` 和 `EXECUTION ORDER (TOPOLOGICAL SORT)` 修复。

影响：如果 Story generator 读取原始 `Dependencies` 而不是 v2-1 的 execution order（执行顺序）和 dependency DAG（依赖图），仍会看到编号层面的 forward dependency（前向依赖）。这不是当前 DAG 的循环错误，但需要作为 Story generation 的输入规则写死。

## CONTRACT GAPS

必查契约结论：

| 契约 | 判定 | 证据与缺口 |
| --- | --- | --- |
| `DomainEvent` schema（领域事件结构定义） | PARTIAL PASS | 基础字段和事件枚举在 `mvp_execution_design.md:191-247`，E-00 要求 `contracts/events.schema.json`；缺口是 per-event payload schema（按事件类型划分的载荷结构定义）未列明。 |
| `state.json` schema（状态快照结构定义） | PASS | `mvp_execution_design.md:250-301` 定义状态快照和状态约束，E-00 要求 `contracts/state.schema.json`。 |
| `AgentDraft` schema（智能体草稿结构定义） | PASS | `mvp_execution_design.md:303-343` 定义字段和禁用状态字段，E-00 要求 `contracts/agent_draft.schema.json`。 |
| `ToolRequest` / `ToolResult` schema（工具请求/工具结果结构定义） | PASS | `mvp_execution_design.md:345-392` 定义字段与 `ToolResult` 禁止包含状态事实，E-00 要求 `contracts/tool.schema.json`。 |
| `SkillContract` schema（技能契约结构定义） | PARTIAL PASS | E-00 要求 `contracts/skill_contract.schema.json` 覆盖 `SkillContract`、`SkillInputSchema`、`SkillOutputSchema`、`ReviewerRequirement`、`ToolPolicy`、`PrivacyPolicy`、`SourceRefPolicy`；缺口是 `mvp_execution_design.md` 没有字段级 schema 章节，也未列入 readiness checklist。 |
| `ReviewResult` schema（审查结果结构定义） | PASS | `mvp_execution_design.md:394-427` 定义字段、decision（决策）枚举和 `policy_checks`，E-00 要求 `contracts/review_result.schema.json`。 |

额外阻塞缺口：

- Command/view model（命令/视图模型）：`RawCommand`、`SessionCommand`、`StateDecision`、`CliViewModel` 未形成字段级契约。
- Runtime task/context（运行时任务/上下文）：`AgentTask`、`ContextPlan`、`ContextPack`、`MemorySlice`、`ReviewContext` 未形成完整 schema。
- Tool registry（工具注册）：`ToolSpec` 未形成字段级契约。
- Source reference（来源引用）：`SourceRef` 在 `mvp_execution_design.md` 的 Common Types（通用类型）中出现，但未作为 E-00 的独立落地 schema 或共享类型文件明确验收。

## DEPENDENCY DAG ANALYSIS

声明 DAG（有向无环图）结论：PASS。

v2-1 的 `DEPENDENCY FIXES` 明确给出以下关键边：

- E-00 -> E-01/E-02/E-03/E-04/E-05/E-06/E-07
- E-02 -> E-05/E-01/E-07
- E-05 -> E-03/E-01/E-04
- E-06 -> E-03/E-01/E-04
- E-03 -> E-01
- E-01 -> E-04/E-07

循环依赖检查：PASS。未发现需要改变 EPIC objective（能力目标）、scope（范围）、acceptance criteria（验收标准）或 interface semantics（接口语义）的 circular dependency（循环依赖）。

Forward dependency（前向依赖）检查：

- 按原始 v1 文档编号：仍存在 E-01 依赖后续 E-02/E-03/E-05/E-06 的编号前向关系。
- 按 v2-1 声明的 execution order 与 dependency DAG：前向依赖已被拓扑顺序消解。
- 门禁要求：Story generation 必须以 v2-1 的 `EXECUTION ORDER (TOPOLOGICAL SORT)` 和 `DEPENDENCY FIXES` 为规范依赖来源，不能直接按 v1 EPIC 编号生成 Story。

EPIC 依赖未定义 schema：FAIL。E-00 解决了六类核心契约，但未完整覆盖全部 Story 级输入输出类型和 per-event payload schema。

## EXECUTION ORDER VALIDATION

contract-first（契约优先）：PASS。E-00 位于执行顺序第 0 位，且是 mandatory Contract Bootstrap（强制契约引导），不是 optional（可选）层。

runtime-first（运行时优先）：FAIL。当前顺序把 E-03 Agent Execution Layer 放在 E-01 Runtime Core Loop 之前。Runtime 是唯一控制面，E-01 至少需要拆出并提前完成 Runtime skeleton、StateGuard、RuntimeValidationGate、commit boundary 和 ports（端口）后，E-03 才能进入完整实现 Story。

topological sort（拓扑排序）：PASS。按 v2-1 声明的依赖边，当前顺序满足拓扑关系。

event sourcing precedence（事件溯源优先级）：PARTIAL PASS。E-02 位于 E-05/E-01/E-07 之前，符合 `events.jsonl` 为唯一事实源、`state.json` 为可重建快照的优先级；但 `DomainEvent.payload` 的 per-event schema 仍未完整落地。

## CONTRACT PROJECTION VALIDATION

投影完整性：PARTIAL PASS。工具核对显示 v2-1 对 E-00 到 E-07 共 8 个 EPIC 均提供了 Input Contract Projection（输入契约投影）、Output Contract Projection（输出契约投影）和 Mock Strategy（模拟策略）。

可用于 Story generation：FAIL。原因不是缺少投影标题，而是投影仍停留在类型名和职责描述层，未给出所有 Story 共享类型的字段、枚举、错误语义和 payload matrix（载荷矩阵）。

EPIC 逐项判定：

| EPIC | Input Projection | Output Projection | Mock Strategy | Story readiness（故事就绪） |
| --- | --- | --- | --- | --- |
| E-00 | PASS | PASS | PASS | PARTIAL。核心六类 schema 覆盖，但命令、上下文、工具规格和事件 payload 未完全落地。 |
| E-01 | PASS | PASS | PASS | FAIL。需要提前为 Runtime skeleton 拆出优先 Story，并依赖未完整定义的 command/view/context 契约。 |
| E-02 | PASS | PASS | PASS | PARTIAL。append/replay/rebuild 可独立实现，但 per-event payload schema 未完整。 |
| E-03 | PASS | PASS | PASS | FAIL。当前顺序早于 Runtime-first 门禁；且 `AgentTask`、`ReviewContext` 未字段级落地。 |
| E-04 | PASS | PASS | PASS | PARTIAL。工具层可 mock，但 `ToolSpec` 和 Runtime 工具分支集成点不足。 |
| E-05 | PASS | PASS | PASS | PARTIAL。可 mock，但 `ContextPlan`、`ContextPack`、`MemorySlice`、`SourceRef` 字段级契约不足。 |
| E-06 | PASS | PASS | PASS | PARTIAL。E-00 声明 SkillContract schema，但执行设计清单未同步字段级契约和文件入口。 |
| E-07 | PASS | PASS | PASS | PARTIAL。已显式依赖 E-00/E-01/E-02，但 `RawCommand` 与 `CliViewModel` 缺字段级契约。 |

control boundary violation（控制边界违规）：未发现直接违规。v2-1 继续保持 Runtime only owns STATE/FLOW（仅 Runtime 拥有状态/流程）、Agent only returns `AgentDraft` / `ReviewResult`（智能体只返回草稿/审查结果）、Tool only returns `ToolResult`（工具只返回工具结果）、Memory read-only for flow（记忆层不控制流程）的边界。

## FINAL VERDICT

- READY FOR STORY CREATION: NO

放行条件：

1. 调整或拆分执行顺序：E-01 的 Runtime skeleton、StateGuard、RuntimeValidationGate、commit boundary 和 ports 必须早于完整 E-03 Agent Execution Layer Story。
2. 在 E-00 或等价 Contract Pack 中补齐 Story 级共享 schema：`RawCommand`、`SessionCommand`、`StateDecision`、`CliViewModel`、`AgentTask`、`ContextPlan`、`ContextPack`、`MemorySlice`、`ReviewContext`、`ToolSpec`、`SourceRef`。
3. 补齐 `DomainEvent.payload` 的 per-event payload matrix：每个 `event_type` 的字段、必填项、source_refs 要求、privacy_class（隐私分类）和状态副作用。
4. 将 `contracts/skill_contract.schema.json` 同步加入 `mvp_execution_design.md` 的 Implementation Readiness Checklist（实现就绪清单）或在 v2-1 中明确该清单由 E-00 覆盖。
5. 明确 Story generation 的规范依赖来源只允许使用 v2-1 的 `EXECUTION ORDER (TOPOLOGICAL SORT)` 与 `DEPENDENCY FIXES`，不能按 v1 EPIC 编号直接生成。
