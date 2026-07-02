# EXECUTION GRAPH

> 本文件是 Execution Graph（执行图）/ IR（Intermediate Representation，中间表示）层。
> 它只编译 execution order（执行顺序）、dependency scheduling（依赖调度）和 mock strategy mapping（模拟策略映射）。
> 它不修改 `epics_v2-1.md`、`contraction.md`、`epics_contract_binding.md`、`mvp_execution_design.md` 或 `final-architecture-v1.md` 的 EPIC（史诗）、Contract（契约）或 Architecture（架构）语义。

## EXECUTION LAYERS

### L0 — Contract Bootstrap Layer（契约引导层）

目标：先冻结所有后续层共享的机器契约。所有后续执行节点只能消费这些 Contract（契约），不得在 EPIC（史诗）或 Story（故事）中重新定义它们。

| Node（节点） | Output（输出） | Downstream Consumer（下游消费方） |
| --- | --- | --- |
| L0.C1 | `DomainEvent` schema（领域事件结构定义） | EventStore（事件存储）、Runtime（运行时）、Memory（记忆） |
| L0.C2 | `state.json` / `SessionState` schema（状态快照结构定义） | StateGuard（状态守卫）、MemoryReadAdapter（记忆读取适配器）、CLI（命令行界面） |
| L0.C3 | `AgentDraft` schema（智能体草稿结构定义） | Agent（智能体）、RuntimeValidationGate（运行时校验门） |
| L0.C4 | `ToolRequest` / `ToolResult` schema（工具请求/工具结果结构定义） | ToolRouter（工具路由器）、ToolPolicyEngine（工具策略引擎）、Runtime |
| L0.C5 | `SkillContract` schema（技能契约结构定义） | SkillLoader（技能加载器）、Agent、ToolPolicyEngine |

补充 Contract（契约）引用：`RawCommand`、`SessionCommand`、`CliViewModel`、`ReviewResult`、`ContextPlan`、`ContextPack`、`MemorySlice`、`SourceRef`。

### L1 — Runtime Bootstrap Layer（运行时引导层）

目标：先建立 Runtime（运行时）控制骨架。这里的 Runtime Bootstrap（运行时引导）不是完整闭环实现；完整 Runtime Core Loop（运行时核心闭环）必须等 L2-L4 依赖可用后才能进入集成。

| Node（节点） | Responsibility（职责） | Dependency（依赖） |
| --- | --- | --- |
| L1.R1 `StateGuard` | 输出 `Allowed / Blocked / ReadOnly`，强制三态生命周期与 `blocking_issue=fact_conflict` 阻塞 | L0.C2 |
| L1.R2 `CommandRouter` | 把 `RawCommand` 标准化为 `SessionCommand`，不做最终 flow decision（流程决策） | L0.C2 + `RawCommand` / `SessionCommand` |
| L1.R3 `RuntimeValidationGate` | 校验 `AgentDraft` / `ToolResult` / `ReviewResult` 的 schema、source_refs（来源引用）、privacy（隐私）和 state boundary（状态边界） | L0.C3 + L0.C4 + `ReviewResult` |
| L1.R4 `commit_domain_event` | 唯一 DomainEvent（领域事件）提交入口；只接受 Runtime 已审查提交 | L0.C1 + L0.C2 |

### L2 — Event & Memory Layer（事件与记忆层）

目标：建立 append-only（只追加）事实源、可重建状态快照和最小上下文读取能力。Memory（记忆）只提供事实、read model（读模型）、source_refs（来源引用）和 replay data（重放数据），不返回流程动作。

| Node（节点） | Responsibility（职责） | Dependency（依赖） |
| --- | --- | --- |
| L2.E1 `EventStore` append/replay（事件追加/重放） | 写入 `events.jsonl`，从事件重建 `state.json` | L0.C1 + L0.C2 + L1.R4 |
| L2.M1 `MemoryReadAdapter` | 读取 Runtime 已提交事实和只读快照 | L2.E1 |
| L2.M2 `ContextPackBuilder` | 根据 `ContextPlan` 生成最小 `ContextPack` | L2.M1 + `ContextPlan` / `ContextPack` |

### L3 — Skill & Policy Layer（技能与策略层）

目标：把任务输入输出、ReviewerRequirement（审查要求）、ToolPolicy（工具策略）、PrivacyPolicy（隐私策略）固化为可校验契约。策略由 Runtime 强制执行，Skill（技能）本身不执行、不存储、不控流。

| Node（节点） | Responsibility（职责） | Dependency（依赖） |
| --- | --- | --- |
| L3.S1 `SkillLoader` | 按 `skill_id` 加载唯一 `SkillContract` | L0.C5 |
| L3.S2 SkillContract enforcement（技能契约强制） | 版本、输入 schema、输出 schema、allowed_agents（允许智能体）和 source_ref_policy（来源引用策略）校验 | L3.S1 + L1.R3 |
| L3.S3 `ReviewerRequirement` | 声明每类输出的审查要求与 blocking conditions（阻塞条件） | L0.C5 + `ReviewResult` |

### L4 — Agent Execution Layer（智能体执行层）

目标：执行受控 Agent task（智能体任务），只返回 `AgentDraft` 或 `ReviewResult`。Agent 不能写状态、不能决定流程、不能直接调用工具写入。

| Node（节点） | Output（输出） | Dependency（依赖） |
| --- | --- | --- |
| L4.A1 `PlannerAgent` | coverage plan（考点覆盖计划）草稿 | L2.M2 + L3.S2 |
| L4.A2 `WriterAgent` | question（问题）草稿 | L2.M2 + L3.S2 |
| L4.A3 `EvaluatorAgent` | feedback（点评）草稿 | L2.M2 + L3.S2 |
| L4.A4 `ConflictAgent` | conflict（冲突）候选 | L2.M2 + L3.S2 |
| L4.A5 `ReviewerAgent` | `ReviewResult`（审查结果） | L3.S3 + L1.R3 |

Source（来源）EPIC 还包含 `ReportAgent` 和 `StoryAgent`。它们复用 L4 的同一执行壳与审查路径，不改变本图的基础层级；对应 Story（故事）应排在 L4 基线跑通之后。

### L5 — Tool / MCP Layer（工具 / MCP 层）

目标：执行受控 tool access（工具访问）。MCP（Model Context Protocol，模型上下文协议）只作为工具和上下文源适配协议，不是 Runtime，不是 EventStore（事件存储），也不是 Memory owner（记忆所有者）。

| Node（节点） | Responsibility（职责） | Dependency（依赖） |
| --- | --- | --- |
| L5.T1 `ToolRouter` | 接收 Runtime 生成的 `ToolRequest`，选择本地工具或 MCP 工具 | L0.C4 + L1.R1 |
| L5.T2 `ToolPolicyEngine` | 执行 allowlist（允许列表）、scope（范围）、privacy（隐私）、source_refs（来源引用）和读写权限检查 | L3.S2 + L0.C4 |
| L5.T3 `MCPAdapter` | 将 MCP 调用结果归一化为 `ToolResult` | L5.T1 + L5.T2 |

### L6 — CLI Layer（命令行界面层）

目标：只采集输入并渲染 Runtime 返回的 `CliViewModel`。CLI（命令行界面）不拥有 state write（状态写入）、flow decision（流程决策）、Agent execution（智能体执行）或 Tool access（工具访问）。

| Node（节点） | Responsibility（职责） | Dependency（依赖） |
| --- | --- | --- |
| L6.C1 RawCommand parser（原始命令解析器） | 将用户命令、多行回答、`/menu`、`/done`、`/exit` 封装为 `RawCommand` | L0 `RawCommand` |
| L6.C2 CliViewModel renderer（视图模型渲染器） | 渲染 Runtime 返回的 `CliViewModel` | L0 `CliViewModel` + L1.R1 |
| L6.C3 session interaction loop（会话交互循环） | 把 CLI 输入交给 `SuperInterviewerRuntime.handle_raw_command` | L1.R2 + L1.R3 + L2.E1 + L4.A5 |

## DEPENDENCY DAG

DAG（Directed Acyclic Graph，有向无环图）使用 node-level dependency（节点级依赖）和 cross-layer dependency（跨层依赖）表达可执行调度，不改 EPIC dependency（史诗依赖）。

### Node-Level Dependency（节点级依赖）

| From（前置） | To（后置） | Reason（原因） |
| --- | --- | --- |
| L0.C1 `DomainEvent` | L2.E1 `EventStore` | EventStore 只能持久化合法领域事件。 |
| L0.C2 `state.json` | L1.R1 `StateGuard` | StateGuard 必须基于合法状态快照决策。 |
| L0.C3 `AgentDraft` | L1.R3 `RuntimeValidationGate` | Agent 输出必须先被 Runtime 校验。 |
| L0.C4 `ToolRequest` / `ToolResult` | L5.T1 `ToolRouter` | Tool Router 只能处理契约化工具请求与结果。 |
| L0.C5 `SkillContract` | L3.S1 `SkillLoader` | SkillLoader 只加载契约化技能。 |
| L1.R4 `commit_domain_event` | L2.E1 `EventStore` | 事件写入必须从 Runtime 提交入口进入。 |
| L2.E1 `EventStore` | L2.M1 `MemoryReadAdapter` | Memory 只能读取 Runtime 已提交事实。 |
| L2.M1 `MemoryReadAdapter` | L2.M2 `ContextPackBuilder` | ContextPack 必须来自有界事实片段。 |
| L3.S1 `SkillLoader` | L3.S2 SkillContract enforcement | 技能加载后才能做版本和策略校验。 |
| L3.S3 `ReviewerRequirement` | L4.A5 `ReviewerAgent` | ReviewerAgent 按审查要求返回 `ReviewResult`。 |
| L2.M2 `ContextPackBuilder` | L4.A1-L4.A4 Agents | 生成型 Agent 必须消费最小 `ContextPack`。 |
| L3.S2 SkillContract enforcement | L4.A1-L4.A5 Agents | Agent 执行前必须绑定唯一 SkillContract。 |
| L4.A1-L4.A4 Agents | L1.R3 `RuntimeValidationGate` | AgentDraft 进入提交路径前必须校验。 |
| L4.A5 `ReviewerAgent` | L1.R1 `StateGuard` | accepted review（已接受审查）后 Runtime 必须二次状态守卫。 |
| L1.R1 `StateGuard` | L1.R4 `commit_domain_event` | 二次守卫通过后才允许提交事件。 |
| L1.R2 `CommandRouter` | L6.C3 session interaction loop | CLI 交互必须经 Runtime 命令标准化。 |
| L1.R1 `StateGuard` | L5.T1 `ToolRouter` | Runtime 状态允许后才可生成工具请求。 |
| L5.T2 `ToolPolicyEngine` | L5.T3 `MCPAdapter` | MCP 调用必须先通过工具策略。 |

### Cross-Layer Dependency（跨层依赖）

| Layer Edge（层级边） | Scheduling Rule（调度规则） |
| --- | --- |
| L0 -> all | Contract-first rule（契约优先规则）：所有执行依赖 `contraction.md` 抽取的共享契约。 |
| L1 -> L2 | Runtime 提交入口先定义，EventStore 只接受 Runtime 提交。 |
| L2 -> L4 | Agent 执行只能消费 Memory 构建出的最小上下文。 |
| L3 -> L4 | Agent 与 Reviewer 必须先绑定 SkillContract 与 ReviewerRequirement。 |
| L1 + L3 -> L5 | ToolRequest 来自 Runtime，ToolPolicy 来自 SkillContract。 |
| L1 + L2 + L4 -> L6 | CLI 集成循环必须等待 Runtime、事件源和基础 Agent 审查路径可用。 |

### DAG Adjacency List（有向边列表）

| Node（节点） | Depends On（依赖） |
| --- | --- |
| L0.C1-L0.C5 | 无前置。 |
| L1.R1 `StateGuard` | L0.C2 |
| L1.R2 `CommandRouter` | L0 `RawCommand`、`SessionCommand` |
| L1.R3 `RuntimeValidationGate` | L0.C3、L0.C4、`ReviewResult`、L0.C5 |
| L1.R4 `commit_domain_event` | L0.C1、L0.C2、L1.R1 |
| L2.E1 `EventStore` | L0.C1、L0.C2、L1.R4 |
| L2.M1 `MemoryReadAdapter` | L2.E1 |
| L2.M2 `ContextPackBuilder` | L2.M1、`ContextPlan`、`ContextPack` |
| L3.S1 `SkillLoader` | L0.C5 |
| L3.S2 SkillContract enforcement | L3.S1、L1.R3 |
| L3.S3 `ReviewerRequirement` | L0.C5、`ReviewResult` |
| L4.A1-L4.A4 Generation Agents（生成型智能体） | L2.M2、L3.S2 |
| L4.A5 `ReviewerAgent` | L3.S3、L1.R3 |
| L5.T1 `ToolRouter` | L0.C4、L1.R1 |
| L5.T2 `ToolPolicyEngine` | L0.C4、L3.S2 |
| L5.T3 `MCPAdapter` | L5.T1、L5.T2 |
| L6.C1 RawCommand parser | L0 `RawCommand` |
| L6.C2 CliViewModel renderer | L0 `CliViewModel`、L1.R1 |
| L6.C3 session interaction loop | L1.R2、L1.R3、L2.E1、L4.A5 |

## FORBIDDEN DEPENDENCIES

| Forbidden Rule（禁止依赖规则） | Enforcement（强制方式） |
| --- | --- |
| Agent cannot depend on Runtime implementation（Agent 不能依赖 Runtime 实现） | `agents/` 只能依赖 `contracts/`、`skills/` 契约和执行壳接口；不得 import `runtime/`、`storage/` 或 `tools/` 实现。 |
| Tool cannot write state directly（Tool 不能直接写状态） | Tool 只能返回 `ToolResult`；不得写 `events.jsonl`、`state.json` 或生成 `DomainEvent`。 |
| Memory cannot control flow（Memory 不能控流） | Memory API 不得返回 `next_action`、`transition`、`state_change` 或生命周期迁移建议。 |
| CLI cannot access EventStore directly（CLI 不能直接访问 EventStore） | CLI 只调用 `SuperInterviewerRuntime.handle_raw_command` 并渲染 `CliViewModel`；启动恢复只能读取 Runtime 暴露的只读快照摘要。 |
| Skill cannot execute or store user facts（Skill 不能执行或保存用户事实） | Skill 只声明 `SkillContract`、schema、policy 和 reviewer requirement。 |
| Reviewer cannot commit（Reviewer 不能提交） | `ReviewResult.accepted` 只是提交前置条件；Runtime 仍必须二次 StateGuard 后提交。 |

## EXECUTION SEQUENCING RULES

### runtime-first rule（运行时优先规则）

Runtime Bootstrap（运行时引导）必须先于以下行为初始化：

- Agent execution（智能体执行）。
- Tool execution（工具执行）。
- Memory read model（记忆读模型）消费。

调度解释：L1 先提供 `StateGuard`、`CommandRouter`、`RuntimeValidationGate` 和 `commit_domain_event` 的控制入口；完整 Runtime closed loop（运行时闭环）仍需等待 L2 EventStore、L3 SkillContract 和 L4 ReviewerAgent 完成。

### contract-first rule（契约优先规则）

所有执行都依赖 `contraction.md`。任何 Story（故事）不得绕过 Contract Layer（契约层）直接实现新的状态字段、事件字段、Agent 输出字段或工具结果字段。

### event-first rule（事件优先规则）

EventStore（事件存储）是 single source of truth（唯一事实源）：

- `events.jsonl` 是唯一会话事实源。
- `state.json` 是从事件重放得到的可重建快照。
- Runtime 只能通过 `commit_domain_event` 提交事实。
- Agent、Tool、Memory、CLI 都不能直接写事实源。

## MOCK STRATEGY MAP

| Layer（层） | Strategy（策略） | Purpose（用途） |
| --- | --- | --- |
| L0 Contract（契约） | schema fixtures（结构样例）+ validator stub（校验器桩） | 让后续层先对齐字段、枚举和失败样例。 |
| L1 Runtime（运行时） | real + partial mock（真实实现 + 部分模拟） | `StateGuard`、`CommandRouter`、`RuntimeValidationGate` 应尽早真实；Agent、Memory、Store 可局部 fake（假实现）。 |
| L2 Memory（记忆） | fake replay（假重放） | 用手写事件序列和临时目录验证 append/replay/state rebuild（追加/重放/状态重建）。 |
| L3 Skill / Policy（技能/策略） | fixture + stub（样例 + 桩） | 用本地 SkillContract fixture 验证缺字段、版本不匹配、ReviewerRequirement。 |
| L4 Agent（智能体） | fake/stub（假实现/桩） | 无模型密钥时返回固定 `AgentDraft` / `ReviewResult`，跑通 Runtime 提交路径。 |
| L5 Tool（工具） | stub/allowlist（桩/允许列表） | 工具默认 deny（拒绝），只允许显式 allowlist；MCP 默认禁用。 |
| L6 CLI（命令行界面） | full fake（全假实现） | 用 fake Runtime 返回固定 `CliViewModel`，先验证 parser（解析器）和 renderer（渲染器）。 |

## STORY EXECUTION ORDER

Story（故事）是后续 implementation unit（实现单元）。以下列表是候选执行顺序，不改变 EPIC（史诗）文本或 Contract（契约）定义。

### Story Execution Order Candidate List（故事执行顺序候选）

| Story Candidate（故事候选） | Graph Node（图节点） | Ready When（就绪条件） | Status（状态） |
| --- | --- | --- | --- |
| Story 1 | L0 Contract Bootstrap：`DomainEvent`、`state.json`、`AgentDraft`、`ToolRequest`、`SkillContract` schema 与最小 fixtures | 无前置 | first story（第一故事） |
| Story 2 | L1.R1 `StateGuard` + L1.R2 `CommandRouter` | Story 1 完成 | sequential（顺序） |
| Story 3 | L2.E1 `EventStore` append/replay + `state.json` rebuild | Story 1 + L1.R4 提交入口可用 | sequential on event path（事件路径顺序） |
| Story 4 | L3.S1-L3.S3 SkillLoader / SkillContract enforcement / ReviewerRequirement | Story 1 完成 | parallel with Story 3（可与 Story 3 并行） |
| Story 5 | L2.M1-L2.M2 MemoryReadAdapter + ContextPackBuilder | Story 3 完成 | blocked by EventStore（被事件存储阻塞） |
| Story 6 | L4 Agent fake/stub harness：PlannerAgent、WriterAgent、EvaluatorAgent、ConflictAgent、ReviewerAgent | Story 4 + Story 5 完成 | blocked by Memory + Skill（被记忆与技能阻塞） |
| Story 7 | L1.R3 RuntimeValidationGate + L1 full closed loop | Story 2 + Story 3 + Story 6 完成 | critical path（关键路径） |
| Story 8 | L5 ToolRouter + ToolPolicyEngine + MCPAdapter stub/allowlist | Story 2 + Story 4 完成 | parallel after Runtime bootstrap（运行时引导后可并行） |
| Story 9 | L6 RawCommand parser + CliViewModel renderer with fake Runtime | Story 1 + Story 2 完成 | parallel UI shell（可并行命令行外壳） |
| Story 10 | L6 session interaction loop integration | Story 7 + Story 9 完成 | final integration（最终集成） |

### Parallel Candidates（可并行节点）

| Parallel Cluster（并行簇） | Nodes（节点） | Boundary（边界） |
| --- | --- | --- |
| P1 Contract consumers（契约消费方） | L1.R1、L1.R2、L3.S1、L6.C1 | 只读 L0 契约，不写事实源。 |
| P2 Event and policy（事件与策略） | L2.E1、L3.S2、L3.S3 | 都依赖 L0；互不写对方状态。 |
| P3 Tool and CLI shell（工具与命令行外壳） | L5.T1-L5.T3、L6.C1-L6.C2 | 可用 stub/fake Runtime 验证边界。 |
| P4 Agent variants（智能体变体） | PlannerAgent、WriterAgent、EvaluatorAgent、ConflictAgent | 在同一 fake harness 与 SkillContract 下并行实现。 |

### Blocked Nodes（被阻塞节点）

| Blocked Node（被阻塞节点） | Blocking Dependency（阻塞依赖） |
| --- | --- |
| L2.M2 `ContextPackBuilder` | 需要 L2.E1 EventStore 和 L2.M1 MemoryReadAdapter。 |
| L4.A1-L4.A4 Generation Agents | 需要 `ContextPack` 和 `SkillContract`。 |
| L4.A5 `ReviewerAgent` | 需要 ReviewerRequirement 和 RuntimeValidationGate 初检输入。 |
| L1 full Runtime closed loop | 需要 EventStore、ContextPackBuilder、SkillContract enforcement、Agent fake/stub、ReviewerAgent。 |
| L5 real tool execution | 需要 Runtime 生成 `ToolRequest` 和 ToolPolicy allowlist。 |
| L6 session interaction loop | 需要 Runtime closed loop 和 CliViewModel renderer。 |

### Critical Path（关键路径）

Story 1 -> Story 2 -> Story 3 -> Story 5 -> Story 6 -> Story 7 -> Story 10

解释：Contract Bootstrap（契约引导）先行；Runtime 基础守卫与 EventStore 形成事实提交路径；Memory 构建最小上下文；Agent 和 Reviewer 产出可审查结果；Runtime 完整闭环最终驱动 CLI 会话循环。

## CRITICAL PATH ANALYSIS

### Bottleneck Nodes（瓶颈节点）

| Bottleneck（瓶颈） | Why（原因） | Mitigation（调度缓解） |
| --- | --- | --- |
| L0 Contract Bootstrap | 所有层依赖共享 schema；错误会向全图扩散。 | Story 1 只做最小 schema + 成功/失败 fixtures，不做实现扩展。 |
| L1.R1 `StateGuard` | 唯一生命周期和阻塞决策入口。 | 先真实实现三态与 `fact_conflict`，其余依赖用 fake。 |
| L2.E1 `EventStore` | `events.jsonl` 是唯一事实源，影响 Runtime、Memory、CLI 恢复。 | 先实现 append/replay/rebuild 的最小闭环。 |
| L3.S2 SkillContract enforcement | Agent 与 Tool 都受它约束。 | 用 fixture 覆盖版本不匹配、缺字段和 output schema mismatch。 |
| L4.A5 `ReviewerAgent` | accepted/retryable/blocking 决定 Runtime 是否能提交。 | 先用 stub Reviewer 固定返回三类结果，后续再接真实模型。 |
| L1.R3 `RuntimeValidationGate` | Agent、Tool、Reviewer 输出进入事实源前的最后机器门。 | 与 fake Agent/Reviewer 联测，优先防止状态字段泄漏。 |

### Sequential Constraints（顺序约束）

1. Contract（契约）必须先于所有执行节点。
2. Runtime Bootstrap（运行时引导）必须先于 Agent execution、Tool execution 和 Memory read model 消费。
3. EventStore（事件存储）必须先于 MemoryReadAdapter 和可重建状态展示。
4. SkillContract enforcement（技能契约强制）必须先于 Agent 执行和 ToolPolicyEngine 校验。
5. ReviewerAgent 必须先于 Runtime 的最终 `commit_domain_event`。
6. accepted `ReviewResult` 后仍必须二次执行 `StateGuard`。
7. CLI session interaction loop 必须最后集成，不直接绕过 Runtime。

### Parallel Execution Clusters（并行执行簇）

| Cluster（簇） | Can Run In Parallel（可并行内容） | Cannot Cross（不可越界） |
| --- | --- | --- |
| C1 Bootstrap consumers | `StateGuard`、`CommandRouter`、`SkillLoader`、RawCommand parser | 不能写 EventStore。 |
| C2 Persistence and policy | EventStore append/replay、SkillContract enforcement、ReviewerRequirement fixtures | Policy 不能提交事实，EventStore 不能控流。 |
| C3 Agent stubs | PlannerAgent、WriterAgent、EvaluatorAgent、ConflictAgent fake outputs | Agent 不能依赖 Runtime 实现或工具写入。 |
| C4 Edge adapters | ToolRouter stub、MCPAdapter stub、CliViewModel renderer | Tool/CLI 都不能直接访问 EventStore。 |

### Readiness Verdict（可执行性结论）

当前 Execution Graph（执行图）可作为后续 Story（故事）生成输入。推荐 Story 1 固定为 L0 Contract Bootstrap Layer（契约引导层），因为它解除全图最上游阻塞；之后按关键路径推进 Runtime/Event/Memory/Agent/CLI 集成，同时让 Skill/Tool/CLI shell 在允许边界内并行。

## STORY GRANULARITY NOTE

上述 Story 候选列表（Story 1-10）是 **层级维度候选**，不是最终实现粒度。

后续拆分 Story 时建议按以下原则细化：

- Story 1 (L0 Contract Bootstrap) 建议拆为每个核心 schema 一个 Story：DomainEvent schema、SessionState schema、AgentDraft schema、ToolRequest/ToolResult schema、SkillContract schema、ReviewResult schema、CliViewModel schema、共享枚举与 fixtures。
- Story 2 (L1 Runtime Bootstrap) 建议拆为 StateGuard、CommandRouter、RuntimeValidationGate、commit_domain_event 各一个 Story。
- Story 3 (L2 EventStore) 建议拆为 append、replay、rebuild 各一个 Story。
- Story 6 (L4 Agent) 建议按 Agent 类型拆分：PlannerAgent、WriterAgent、EvaluatorAgent、ConflictAgent、ReviewerAgent 各一个 Story，ReportAgent 和 StoryAgent 排在基线跑通之后。
- 总 Story 数量预估：25-35 个。

最终粒度由 Story 拆分阶段决定。本节只标注候选列表的粒度意图，不改变 EPIC 或 Contract 定义。
