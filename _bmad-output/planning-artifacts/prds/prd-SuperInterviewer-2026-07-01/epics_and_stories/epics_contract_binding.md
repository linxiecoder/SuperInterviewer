# EPIC-CONTRACT BINDING MAP

> 本文件从 `epics_v2-1.md` 的 EPIC（史诗）定义和契约投影中抽取 EPIC ↔ Contract（契约）绑定关系。
>
> 本文件只做 contract binding（契约绑定）归档，不修改 EPIC 内容、不改 dependency（依赖）、objective（目标）、scope（范围）或 acceptance criteria（验收标准）。

| EPIC | INPUT CONTRACTS | OUTPUT CONTRACTS |
| --- | --- | --- |
| E-00 Contract Bootstrap（契约引导层） | `mvp_execution_design.md` 的 Data Contracts（数据契约）；`final-architecture-v1.md` 与 `control-resolution-plan.md` 的控制边界不变量 | `DomainEvent` schema、`SessionState` schema、`AgentDraft` schema、`ToolRequest` / `ToolResult` schema、`SkillContract` schema、`ReviewResult` schema、共享枚举、最小 fake fixtures（假样例）、失败 fixtures（错误样例）、schema validation（结构校验）入口 |
| E-01 Runtime Core Loop（运行时核心闭环） | `RawCommand`、当前 `SessionState`、`SessionCommand`、`ContextPlan`、`ContextPack`、`AgentTask`、`AgentDraft`、`ReviewResult`、`ToolResult`、`SkillContract` | `StateDecision`（`Allowed / Blocked / ReadOnly`）、`ToolRequest`、`DomainEvent`、更新后的 `SessionState`、`CliViewModel`、blocking error（阻塞错误） |
| E-02 Event Sourcing System（事件溯源系统） | Runtime 已提交的 `DomainEvent`、事件 payload schema（载荷结构定义）、`events.jsonl` | append-only（只追加）`events.jsonl`、可重建 `state.json` / `SessionState`、append/replay/rebuild contract（追加/重放/重建契约） |
| E-03 Agent Execution Layer（智能体执行层） | `AgentTask`、`ContextPack`、`SkillContract`、`ReviewContext` | `AgentDraft`、`ReviewResult`、明确 warnings（警告）；不得输出 `DomainEvent`、`CliViewModel`、state mutation（状态变更）或 tool write（工具写入） |
| E-04 Tool & MCP Layer（工具与 MCP 层） | Runtime 生成的 `ToolRequest`、`ToolSpec`、`ToolPolicy`、allowlist（允许列表）、scope（范围）、privacy（隐私）、`source_refs` 要求、MCPRegistry（MCP 注册表） | `ToolResult`、脱敏错误摘要、`source_refs`；不得输出 `DomainEvent`、`event_type`、`state_change` |
| E-05 Memory & Context System（记忆与上下文系统） | `ContextPlan`、`SessionState`、`DomainEvent`、`events.jsonl`、`state.json`、本地事实片段、`SourceRef` | `MemorySlice`、最小 `ContextPack`、facts（事实）、read model（读模型）、`source_refs`、replay data（重放数据）；不得输出 `next_action`、`transition`、`state_change` |
| E-06 Skill System（技能系统） | `skill_id`、task type（任务类型）、内置技能契约定义、版本约束 | `SkillContract`、`SkillInputSchema`、`SkillOutputSchema`、`ReviewerRequirement`、`ToolPolicy`、`PrivacyPolicy`、`SourceRefPolicy`、blocking conditions（阻塞条件） |
| E-07 CLI Interface Layer（命令行界面层） | 用户命令、多行回答、`/menu`、`/done`、`/exit`、创建会话选择、Runtime 返回的 `CliViewModel`、只读 `SessionState` 快照 | `RawCommand`、CLI renderer（命令行渲染器）输出；不得输出 `SessionCommand`、`DomainEvent`、`AgentDraft`、`ReviewResult` 或 `ToolRequest` |

## Shared Binding Summary（共享绑定摘要）

| Contract（契约） | Bound EPIC（绑定 EPIC） | Shared（共享性） |
| --- | --- | --- |
| `DomainEvent` | E-00、E-01、E-02、E-05 | 多 EPIC 共享；事实源核心契约。 |
| `SessionState` | E-00、E-01、E-02、E-05、E-07 | 多 EPIC 共享；状态快照契约。 |
| `AgentDraft` | E-00、E-01、E-03、E-06 | 多 EPIC 共享；Agent 输出边界。 |
| `ReviewResult` | E-00、E-01、E-03、E-06 | 多 EPIC 共享；Reviewer 输出边界。 |
| `ToolRequest` / `ToolResult` | E-00、E-01、E-04、E-06 | 多 EPIC 共享；工具访问边界。 |
| `SkillContract` | E-00、E-01、E-03、E-04、E-06 | 多 EPIC 共享；任务协议与策略声明边界。 |
| `ContextPlan` / `ContextPack` / `MemorySlice` | E-01、E-03、E-05、E-06 | 多 EPIC 共享；最小上下文边界。 |
| `RawCommand` / `SessionCommand` / `CliViewModel` | E-00、E-01、E-07 | 多 EPIC 共享；CLI 与 Runtime 边界。 |

## Binding Constraints（绑定约束）

| Constraint（约束） | Rule（规则） |
| --- | --- |
| EPIC role（史诗职责） | EPIC = What（做什么），只声明能力切片和使用/输出的契约。 |
| Contract role（契约职责） | CONTRACT = How interface boundary（接口边界如何表达），独立保存于契约层。 |
| Story role（故事职责） | Story = Execution（怎么做），后续实现必须消费契约而不是重定义契约。 |
| No cycle（无循环） | E-00 前置共享 schema 后，依赖图为 DAG（Directed Acyclic Graph，有向无环图），未发现必须改变 EPIC 语义的循环依赖。 |
| No control leakage（无控制权泄漏） | Runtime ONLY owns STATE/FLOW；Agent、Tool、Memory、CLI 只能通过绑定契约交互。 |
