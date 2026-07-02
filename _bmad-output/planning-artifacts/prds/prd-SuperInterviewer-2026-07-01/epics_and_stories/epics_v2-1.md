# EPICS V2 (FULL PRESERVE MODE)

> 编译模式：完全保留 + 增量修复 + contract projection（契约投影）补全。
> 保留规则：下一节机械嵌入 `epics.md` v1 原文，不删除、不压缩、不改写任何 EPIC v1 信息。

## ORIGINAL EPICS (VERBATIM PRESERVED)
# EPICS

本文按 `mvp_execution_design.md`、`final-architecture-v1.md` 和 `control-resolution-plan.md` 拆分。每个 EPIC（史诗级能力切片）都是 runtime capability slice（运行时能力切片），只归属一个 control domain（控制域），跨域交互只通过 API（应用程序接口）或 contract（契约）完成。

## EPIC 1: Runtime Core Loop（运行时核心闭环）

- EPIC ID: E-01
- Name: Runtime Core Loop（运行时核心闭环）
- Objective（能力目标）: 提供唯一 Runtime（运行时）控制闭环，把 `RawCommand` 标准化为 `SessionCommand`，经过 `StateGuard`、上下文构建、Agent（智能体）任务调度、Reviewer（审查器）结果校验，再提交可重放的 `DomainEvent`，并返回 `CliViewModel`。
- Scope（范围）
  - in: `SuperInterviewerRuntime.handle_raw_command` 主入口、`CommandRouter`、`StateGuard`、`RuntimeValidationGate`、`StateCommitAdapter`、`commit_domain_event` 调用编排、三态生命周期、`blocking_issue=fact_conflict` 阻塞规则、有限重试规则。
  - out: CLI（Command Line Interface，命令行界面）交互实现、Agent 内容生成、Tool（工具）执行细节、Memory（记忆）持久化实现、Skill（技能）契约内容定义。
- Dependencies（依赖）
  - 依赖 EPIC 2 的 append/replay/rebuild contract（追加、重放、重建契约）。
  - 依赖 EPIC 3 的 `AgentDraft` / `ReviewResult` contract。
  - 依赖 EPIC 5 的 `ContextPack` contract。
  - 依赖 EPIC 6 的 `SkillContract` contract。
  - 独立测试时可 mock（模拟）以上依赖。
- Control Boundary（控制边界）: CONTROL_PLANE（控制面）。Runtime 是唯一 STATE OWNER（状态所有者）和 FLOW OWNER（流程所有者）；本 EPIC 不实现 Agent、Tool、Memory 或 CLI 的内部能力。
- Acceptance Criteria（验收标准）
  - 给定 `RawCommand` 与当前 `SessionState`，Runtime 能输出 `Allowed / Blocked / ReadOnly` 状态决策，且 `blocking_issue=fact_conflict` 优先阻塞继续模拟和报告生成。
  - 给定 accepted（已接受）`ReviewResult`，Runtime 二次执行 `StateGuard` 后才生成并提交 `DomainEvent`。
  - 给定含 `next_state`、`transition`、`commit_intent` 或 `event_type` 的 `AgentDraft`，Runtime 返回 blocking error（阻塞错误），不写事件。
  - 给定 fake（假）Agent Harness、fake Memory Adapter、fake Store，能跑通 command -> guard -> draft -> review -> commit -> view model 的闭环。
  - Runtime 不生成自然语言正文，只产生状态决策、事件提交和视图模型。
- Interfaces touched（涉及接口/契约）
  - `SuperInterviewerRuntime.handle_raw_command(raw: RawCommand) -> CliViewModel`
  - `route_command(raw: RawCommand) -> SessionCommand`
  - `evaluate_state(command: SessionCommand) -> StateDecision`
  - `build_context(command: SessionCommand) -> ContextPack`
  - `run_agent_task(task: AgentTask) -> AgentDraft`
  - `review_draft(draft: AgentDraft) -> ReviewResult`
  - `commit_domain_event(event: DomainEvent) -> SessionState`
  - `rebuild_state(session_id: str) -> SessionState`
  - `RawCommand`、`SessionCommand`、`StateDecision`、`CliViewModel`、`DomainEvent`、`SessionState`

## EPIC 2: Event Sourcing System（事件溯源系统）

- EPIC ID: E-02
- Name: Event Sourcing System（事件溯源系统）
- Objective（能力目标）: 提供本地 append-only（只追加）会话事实源能力，使 `events.jsonl` 成为唯一事实源，并从事件重放确定性重建 `state.json` 快照。
- Scope（范围）
  - in: `WorkspaceStore.append_event`、`SessionStore` 事件追加、事件序号校验、事件 payload schema（载荷结构定义）校验、`state.json` 重建、快照一致性校验、重复报告生成拦截所需状态约束。
  - out: 流程决策、Agent 内容生成、Tool 执行、CLI 展示、远程同步、数据库服务。
- Dependencies（依赖）
  - 依赖 `DomainEvent`、`SessionState`、事件 payload schema。
  - 被 EPIC 1 调用，但自身不拥有 Runtime flow decision（运行时流程决策）。
  - 独立测试时可用临时目录和手写事件 fixture（样例数据）。
- Control Boundary（控制边界）: MEMORY_LAYER（记忆层）。本 EPIC 只持久化 Runtime 已提交事实，不提供新流程动作，不接受非 Runtime 写状态。
- Acceptance Criteria（验收标准）
  - 追加合法 `DomainEvent` 后，事件文件只新增一行，不覆盖已有事件。
  - 重放同一 `events.jsonl` 多次，得到相同 `state.json`。
  - 事件 `sequence` 不连续、`event_type` 非枚举值、payload 不匹配 schema 时写入失败。
  - `report.generated_event_id` 已存在时，第二次 `report_generated` 被拒绝。
  - 用 fake Runtime 提交一组 session_created -> answer_submitted -> feedback_generated 事件，可重建一致快照。
- Interfaces touched（涉及接口/契约）
  - `WorkspaceStore.append_event(event: DomainEvent) -> None`
  - `WorkspaceStore.rebuild_state(session_id: str) -> SessionState`
  - `MemoryReadAdapter.read_events(session_id: str, after_sequence: int | None = None) -> list[DomainEvent]`
  - `events.jsonl`
  - `state.json`
  - `DomainEvent`、`SessionState`
  - `contracts/events.schema.json`
  - `contracts/state.schema.json`

## EPIC 3: Agent Execution Layer（智能体执行层）

- EPIC ID: E-03
- Name: Agent Execution Layer（智能体执行层）
- Objective（能力目标）: 提供受控 Agent execution（智能体执行）闭环，把 Runtime 分配的 `AgentTask`、`ContextPack` 和 `SkillContract` 转为结构化 `AgentDraft` 或 `ReviewResult`，但不写状态、不决定流程、不调用工具写入。
- Scope（范围）
  - in: `AgentHarness`、`ReviewerHarness`、OpenAI Agents SDK（OpenAI 智能体软件开发工具包）适配、fake harness（假执行壳）、`PlannerAgent`、`WriterAgent`、`EvaluatorAgent`、`ConflictAgent`、`ReportAgent`、`StoryAgent`、`ReviewerAgent` 输出适配。
  - out: Runtime 提交、事件存储、Tool Router 执行、Memory 读写、CLI 呈现、SkillContract 定义。
- Dependencies（依赖）
  - 依赖 EPIC 5 的 `ContextPack`。
  - 依赖 EPIC 6 的 `SkillContract`。
  - 输出交给 EPIC 1 校验和提交。
  - 独立测试时可用 fake model provider（假模型供应商）返回固定结构。
- Control Boundary（控制边界）: EXECUTION（执行）。Agent 只拥有推理和结构化生成；ReviewerAgent 只输出校验结果，不拥有 state write（状态写入）或 flow decision（流程决策）。
- Acceptance Criteria（验收标准）
  - 每类 Agent task 都只返回声明的 `output_type`，并带 `source_refs` 或明确 warnings（警告）。
  - 任一 AgentDraft 不包含 `next_state`、`state_change`、`transition`、`commit_intent`、`event_type`。
  - ReviewerAgent 对 question、feedback、conflict、next_actions、report、story_card 返回 `accepted / retryable_error / blocking_error`。
  - fake harness 可在无模型密钥时生成覆盖计划、问题、点评、冲突候选、报告草稿和故事卡片草稿。
  - Agent 代码不 import `storage/`、`tools/` 或 `runtime/` 实现模块。
- Interfaces touched（涉及接口/契约）
  - `AgentHarness.run(task: AgentTask, context: ContextPack, skill: SkillContract) -> AgentDraft`
  - `ReviewerHarness.review(draft: AgentDraft, context: ReviewContext, skill: SkillContract) -> ReviewResult`
  - `AgentTask`
  - `AgentDraft`
  - `ReviewResult`
  - `ReviewContext`
  - `contracts/agent_draft.schema.json`
  - `contracts/review_result.schema.json`

## EPIC 4: Tool & MCP Layer（工具与 MCP 层）

- EPIC ID: E-04
- Name: Tool & MCP Layer（工具与 MCP 层）
- Objective（能力目标）: 提供受控 Tool access（工具访问）闭环，把 Runtime 生成的 `ToolRequest` 经 allowlist（允许列表）、scope（范围）、privacy（隐私）和 source_refs（来源引用）校验后执行，并只返回 `ToolResult`。
- Scope（范围）
  - in: `ToolRouter`、`ToolPolicyEngine`、`NativeToolAdapter`、`MCPAdapter`、`ToolResultAdapter`、`MCPRegistry`、本地可信工具注册、远程 MCP 默认禁用、工具错误脱敏。
  - out: Runtime 状态提交、Agent 直接工具调用、Memory 事实写入、远程 MCP 自动启用、外部分享、远程仓库写入。
- Dependencies（依赖）
  - 依赖 EPIC 1 生成 `ToolRequest` 并决定是否使用结果。
  - 依赖 EPIC 6 提供 tool policy（工具策略）约束。
  - 依赖 EPIC 5 或本地适配器提供可读资源。
  - 独立测试时可用 fake native tool（假本地工具）和 fake MCP server（假 MCP 服务端）。
- Control Boundary（控制边界）: TOOL_LAYER（工具层）。Tool Router 只拥有 TOOL ACCESS（工具访问），不得生成 `DomainEvent`、写 `events.jsonl` 或刷新 `state.json`。
- Acceptance Criteria（验收标准）
  - 未在 allowlist 中的工具请求返回 `denied`，不执行底层工具。
  - `ToolRequest.scope` 缺失或越界时返回 `denied`。
  - `ToolResult` 永不包含 `event_type`、`state_change` 或 `DomainEvent`。
  - 写入型工具只能在 Runtime 审查通过后的 store operation（存储操作）路径被调用，Tool Router 自身不提交事实。
  - 远程 MCP server 默认不可用；只有显式 allowlist 后才可发现和执行。
  - 错误日志只包含脱敏摘要、错误码、ID 和 source_refs。
- Interfaces touched（涉及接口/契约）
  - `ToolRouter.execute(request: ToolRequest) -> ToolResult`
  - `ToolRouter.register(spec: ToolSpec) -> None`
  - `ToolRouter.list_allowed(caller: str, scope: str) -> list[ToolSpec]`
  - `ToolRequest`
  - `ToolResult`
  - `ToolSpec`
  - `MCPRegistry`
  - `contracts/tool.schema.json`

## EPIC 5: Memory & Context System（记忆与上下文系统）

- EPIC ID: E-05
- Name: Memory & Context System（记忆与上下文系统）
- Objective（能力目标）: 提供 Memory read model（记忆读模型）和 ContextPack Builder（上下文包构建器）闭环，把 Runtime 的 `ContextPlan` 转为最小必要 `ContextPack`，并用 source_refs 保持可追溯上下文。
- Scope（范围）
  - in: `MemoryReadAdapter`、`ContextPackBuilder`、`MemorySlice`、当前会话事实读取、简历/岗位/历史会话/报告/故事库片段化读取、source_refs 生成、最小上下文策略。
  - out: 事件追加、状态变更、流程动作生成、Agent 自由检索完整工作区、复杂 RAG（Retrieval-Augmented Generation，检索增强生成）平台。
- Dependencies（依赖）
  - 依赖 EPIC 2 提供事件和快照读取。
  - 被 EPIC 1 调用以构建上下文。
  - 被 EPIC 3 消费为 Agent 输入。
  - 独立测试时可用固定工作区 fixture 和 fake ContextPlan。
- Control Boundary（控制边界）: MEMORY_LAYER（记忆层）。Memory 只提供 facts（事实）、read model、source_refs 和 replay data（重放数据），不得返回 `next_action`、`transition` 或 `state_change`。
- Acceptance Criteria（验收标准）
  - 给定出题任务，ContextPack 只包含当前简历、岗位和考点所需片段，不主动读取完整故事库。
  - 给定评分任务，ContextPack 包含题目、回答、考点和必要来源引用。
  - 给定冲突检测任务，ContextPack 可包含当前会话、简历、岗位和相关故事片段，但必须片段化并带 source_refs。
  - 任一 Memory API 输出不包含 `next_action`、`transition`、`state_change`。
  - ContextPack 可用 source_refs 回溯到来源文件、事件或故事卡片。
- Interfaces touched（涉及接口/契约）
  - `MemoryReadAdapter.read_for_context(plan: ContextPlan) -> MemorySlice`
  - `MemoryReadAdapter.read_state(session_id: str) -> SessionState`
  - `ContextPackBuilder.build(plan: ContextPlan, memory: MemorySlice) -> ContextPack`
  - `ContextPlan`
  - `ContextPack`
  - `MemorySlice`
  - `SourceRef`

## EPIC 6: Skill System（技能系统）

- EPIC ID: E-06
- Name: Skill System（技能系统）
- Objective（能力目标）: 提供 SkillContract（技能契约）闭环，使 Runtime 能按 task type（任务类型）加载输入/输出 schema、prompt template（提示模板）、allowed agents（允许智能体）、tool policy、privacy policy（隐私策略）和 reviewer requirement（审查要求），但 Skill 本身不执行、不存储、不控制流程。
- Scope（范围）
  - in: `SkillLoader`、`SkillContract`、内置技能契约 `coverage_plan_v1`、`question_generation_v1`、`backend_feedback_v1`、`fact_conflict_v1`、`report_generation_v1`、`story_card_v1`、`review_contract_v1`、契约版本校验。
  - out: Agent 执行、模型调用、状态提交、工具执行、用户事实保存。
- Dependencies（依赖）
  - 被 EPIC 1 加载并用于路由任务。
  - 被 EPIC 3 用作 Agent 输入输出约束。
  - 被 EPIC 4 用作工具权限约束。
  - 独立测试时可用本地技能 fixture。
- Control Boundary（控制边界）: POLICY_LAYER（策略层）。Skill System 是任务协议和策略声明层；Runtime 才拥有策略强制执行权。
- Acceptance Criteria（验收标准）
  - 每类 Agent task 都能解析到唯一 `SkillContract`，包含输入 schema、输出 schema、允许 Agent、Reviewer 要求和 source_refs 要求。
  - SkillContract 版本不匹配或缺字段时，Runtime 得到明确配置错误，不进入 Agent 执行。
  - `review_contract_v1` 能声明 question、feedback、conflict、next_actions、report、story_card 的阻塞条件。
  - Skill 不保存用户事实，不直接调用 Tool，不导入 `storage/` 实现。
  - fake SkillLoader 可独立驱动 EPIC 3 的 fake harness 测试。
- Interfaces touched（涉及接口/契约）
  - `SkillLoader.load(skill_id: str) -> SkillContract`
  - `SkillContract`
  - `SkillInputSchema`
  - `SkillOutputSchema`
  - `ReviewerRequirement`
  - `ToolPolicy`
  - `PrivacyPolicy`
  - `SourceRefPolicy`

## EPIC 7: CLI Interface Layer（命令行界面层）

- EPIC ID: E-07
- Name: CLI Interface Layer（命令行界面层）
- Objective（能力目标）: 提供本地 CLI 交互闭环，把用户命令、多行回答和状态感知菜单输入封装为 `RawCommand`，提交给 Runtime，并只渲染 Runtime 返回的 `CliViewModel`。
- Scope（范围）
  - in: `/menu`、`/done`、`/exit`、创建会话时选择简历/岗位/persona（角色设定）、多行回答输入、状态感知菜单渲染、错误与阻塞提示渲染、报告和故事卡片产物路径展示。
  - out: 直接读写 `events.jsonl`、直接调用 `WorkspaceStore.append_event`、直接调用 Agent、直接调用 Tool、Web（网页）或移动端 UI（用户界面）。
- Dependencies（依赖）
  - 依赖 EPIC 1 的 `handle_raw_command`。
  - 可只读 EPIC 2 的 `state.json` 快照用于启动恢复展示，但不得作为事实源写入。
  - 独立测试时可用 fake Runtime 返回固定 `CliViewModel`。
- Control Boundary（控制边界）: ORCHESTRATION（编排）输入边界。CLI 只收集输入和渲染输出，不拥有 state write、flow decision、Agent execution 或 Tool access。
- Acceptance Criteria（验收标准）
  - `/menu` 显示当前 lifecycle state（生命周期状态）允许的动作，不显示被 `blocking_issue=fact_conflict` 阻塞的继续模拟或报告生成动作。
  - `/done` 只提交结束意图，由 Runtime 决定能否进入 `pending_report` 或被阻塞。
  - 多行回答提交后，CLI 只生成 `RawCommand`，不直接写回答事件。
  - `/exit` 退出前不修改状态，只显示 Runtime 或只读快照提供的最新状态摘要。
  - 用 fake Runtime 可完成创建会话、回答一题、查看阻塞菜单、请求报告的 CLI smoke test（冒烟测试）。
- Interfaces touched（涉及接口/契约）
  - `RawCommand`
  - `CliViewModel`
  - `SuperInterviewerRuntime.handle_raw_command`
  - CLI command parser（命令解析器）
  - CLI renderer（命令行渲染器）
  - `SessionState` read-only snapshot（只读快照）

# CONTROL BOUNDARY CHECK

| EPIC | Control Domain（控制域） | 是否跨域 | 判定 |
| --- | --- | --- | --- |
| E-01 Runtime Core Loop（运行时核心闭环） | CONTROL_PLANE（控制面） | 否 | 只拥有 Runtime 决策、校验、提交编排；其他层通过 contract mock。 |
| E-02 Event Sourcing System（事件溯源系统） | MEMORY_LAYER（记忆层） | 否 | 只持久化和重放 Runtime 已提交事实，不生成流程动作。 |
| E-03 Agent Execution Layer（智能体执行层） | EXECUTION（执行） | 否 | 只返回 `AgentDraft` / `ReviewResult`，不写状态。 |
| E-04 Tool & MCP Layer（工具与 MCP 层） | TOOL_LAYER（工具层） | 否 | 只执行受控工具访问并返回 `ToolResult`。 |
| E-05 Memory & Context System（记忆与上下文系统） | MEMORY_LAYER（记忆层） | 否 | 只提供 read model、source_refs 和最小 ContextPack。 |
| E-06 Skill System（技能系统） | POLICY_LAYER（策略层） | 否 | 只声明任务契约和策略要求，强制执行仍由 Runtime 完成。 |
| E-07 CLI Interface Layer（命令行界面层） | ORCHESTRATION（编排）输入边界 | 否 | 只采集输入、提交 `RawCommand`、渲染 `CliViewModel`。 |

结论：未发现 control-plane（控制面）违规。所有跨 EPIC 关系都以 API/contract 形式表达，不把 STATE（状态）、FLOW（流程）、EXECUTION（执行）、TOOL ACCESS（工具访问）或 MEMORY（记忆）混入同一 EPIC。

# MVP COVERAGE CHECK

## Runtime Loop Coverage（运行时闭环覆盖）

| Runtime Loop Step（运行时闭环步骤） | 覆盖 EPIC |
| --- | --- |
| CLI Shell 收集用户命令或多行回答 | E-07 |
| Runtime 标准化 `RawCommand` 为 `SessionCommand` | E-01 |
| `StateGuard` 判定 allowed / blocked / readonly | E-01 |
| Runtime 构建 `ContextPlan` 和 `ContextPack` | E-01、E-05 |
| Agent Harness 执行并返回 `AgentDraft` | E-03、E-06 |
| Runtime 做 schema/source/privacy 初检 | E-01、E-06 |
| ReviewerAgent 返回 `ReviewResult` | E-03、E-06 |
| Runtime 二次 StateGuard 并生成 `DomainEvent` | E-01 |
| append-only 写入 `events.jsonl` | E-02 |
| replay events 重建 `state.json` | E-02 |
| CLI Renderer 渲染用户可见输出 | E-07 |

## MVP Must Have Coverage（最小可行产品必须能力覆盖）

| MVP ID | 能力 | 覆盖 EPIC |
| --- | --- | --- |
| M-01 | 本地 CLI（命令行界面） | E-07 |
| M-02 | 简历与岗位本地输入 | E-05、E-07 |
| M-03 | 会话三态状态机 | E-01、E-02 |
| M-04 | 正交冲突阻塞 | E-01、E-03、E-05 |
| M-05 | 本地事件源 | E-02 |
| M-06 | ContextPack Builder（上下文包构建器） | E-05 |
| M-07 | OpenAI Agents SDK Harness | E-03 |
| M-08 | 六类执行 Agent | E-03、E-06 |
| M-09 | ReviewerAgent 独立审查 | E-03、E-06 |
| M-10 | 初始考点与第一题 | E-01、E-03、E-05、E-06、E-07 |
| M-11 | 回答点评 | E-01、E-02、E-03、E-05、E-06、E-07 |
| M-12 | 事实冲突检测与处理 | E-01、E-02、E-03、E-05、E-06、E-07 |
| M-13 | 一次性报告 | E-01、E-02、E-03、E-06、E-07 |
| M-14 | 故事素材沉淀 | E-01、E-02、E-03、E-05、E-06、E-07 |
| M-15 | 本地 SkillContract（技能契约） | E-06 |
| M-16 | Tool Router（工具路由） | E-04 |

结论：七个 EPIC 覆盖 MVP runtime loop（最小可行产品运行时闭环）所需的输入、控制、执行、工具、记忆、技能、事件源和输出环节。没有新增第四种状态、默认远程 MCP、Web UI、复杂 RAG、Java 主 Runtime 或 LangGraph Runtime。
## EPIC 0 CONTRACT BOOTSTRAP

### EPIC 0: Contract Bootstrap（契约引导层）

- EPIC ID: E-00
- Name: Contract Bootstrap（契约引导层）
- Objective（能力目标）: 在所有 runtime capability slice（运行时能力切片）之前落地共享 contract（契约）与 schema（结构定义）基线，使后续 EPIC 只依赖稳定契约，不依赖尚未实现的跨域实现细节。
- Scope（范围）
  - in: `DomainEvent` schema、`state.json` schema、`AgentDraft` schema、`ToolRequest` / `ToolResult` schema、`SkillContract` schema、`ReviewResult` schema、共享枚举、最小 JSON fixtures（样例数据）、schema validation（结构校验）入口。
  - out: Runtime 流程决策、Agent 内容生成、Tool 执行、Memory 持久化、CLI 交互实现、任何产品范围新增。
- Dependencies（依赖）
  - 无前置 EPIC 依赖。
  - 读取 `mvp_execution_design.md` 的 Data Contracts（数据契约）定义。
  - 读取 `final-architecture-v1.md` 与 `control-resolution-plan.md` 的控制边界不变量。
- Control Boundary（控制边界）: CONTRACT_LAYER（契约层）。本 EPIC 只声明和校验共享契约，不拥有 STATE（状态）、FLOW（流程）、EXECUTION（执行）、TOOL ACCESS（工具访问）或 MEMORY（记忆）。
- Acceptance Criteria（验收标准）
  - `contracts/events.schema.json` 覆盖 `DomainEvent` 与事件 payload schema（载荷结构定义）。
  - `contracts/state.schema.json` 覆盖 `state.json` 可重建快照约束。
  - `contracts/agent_draft.schema.json` 覆盖 `AgentDraft`，并明确禁止 `next_state`、`state_change`、`transition`、`commit_intent`、`event_type`。
  - `contracts/tool.schema.json` 覆盖 `ToolRequest` 与 `ToolResult`，并明确 `ToolResult` 不得包含 `DomainEvent`、`event_type` 或 `state_change`。
  - `contracts/skill_contract.schema.json` 覆盖 `SkillContract`、`SkillInputSchema`、`SkillOutputSchema`、`ReviewerRequirement`、`ToolPolicy`、`PrivacyPolicy`、`SourceRefPolicy`。
  - `contracts/review_result.schema.json` 覆盖 `ReviewResult`，必须保留 `accepted / retryable_error / blocking_error` 三类 decision（决策）和 `policy_checks`。
  - `contracts/cli_view_model.schema.json` 覆盖 `CliViewModel`，必须包含状态感知 `allowed_actions` 枚举和禁止字段声明。
  - 所有 schema 都提供最小 fake fixture（假样例）与失败 fixture（错误样例），用于后续 EPIC 独立测试。
- Interfaces touched（涉及接口/契约）
  - `contracts/events.schema.json`
  - `contracts/state.schema.json`
  - `contracts/agent_draft.schema.json`
  - `contracts/tool.schema.json`
  - `contracts/skill_contract.schema.json`
  - `contracts/review_result.schema.json`
  - `DomainEvent`、`SessionState`、`AgentDraft`、`ToolRequest`、`ToolResult`、`SkillContract`、`ReviewResult`

## DEPENDENCY FIXES

本节是增量修复层，不修改 `ORIGINAL EPICS (VERBATIM PRESERVED)` 中任一 EPIC v1 文本。

### 修复原则

- EPIC v1 中的依赖语义全部保留。
- 只把缺失的共享 contract（契约）前置为 EPIC 0。
- 只把执行顺序从文档顺序修复为 DAG（Directed Acyclic Graph，有向无环图）拓扑顺序。
- 原文中的 `独立测试时可 mock` 语义保留；mock（模拟）不等于删除依赖。

### 修复后的依赖边

| From | To | 修复说明 |
| --- | --- | --- |
| E-00 | E-01 | Runtime Core Loop（运行时核心闭环）需要共享输入、输出、审查与事件契约。 |
| E-00 | E-02 | Event Sourcing System（事件溯源系统）需要 `DomainEvent` 与 `SessionState` schema。 |
| E-00 | E-03 | Agent Execution Layer（智能体执行层）需要 `AgentDraft`、`ReviewResult`、`AgentTask`、`SkillContract` schema。 |
| E-00 | E-04 | Tool & MCP Layer（工具与 MCP 层）需要 `ToolRequest` / `ToolResult` schema。 |
| E-00 | E-05 | Memory & Context System（记忆与上下文系统）需要 `ContextPack`、`SourceRef`、`SessionState` contract。 |
| E-00 | E-06 | Skill System（技能系统）需要 `SkillContract` schema。 |
| E-00 | E-07 | CLI Interface Layer（命令行界面层）需要 `RawCommand` 与 `CliViewModel` contract。 |
| E-02 | E-05 | ContextPack Builder（上下文包构建器）读取事件与快照。 |
| E-02 | E-01 | Runtime 依赖 append/replay/rebuild contract（追加、重放、重建契约）。 |
| E-02 | E-07 | CLI 可只读 `state.json` 快照用于启动恢复展示。 |
| E-05 | E-03 | Agent 消费 `ContextPack`。 |
| E-06 | E-03 | Agent 消费 `SkillContract`。 |
| E-03 | E-01 | Runtime 校验并提交 Agent / Reviewer 输出。 |
| E-05 | E-01 | Runtime 构建并消费 `ContextPack`。 |
| E-06 | E-01 | Runtime 加载并强制执行 `SkillContract`。 |
| E-01 | E-04 | ToolRequest（工具请求）由 Runtime 生成，ToolResult（工具结果）由 Runtime 决定是否使用。 |
| E-05 | E-04 | Tool 或本地适配器只读取限定范围资源并返回 `source_refs`。 |
| E-06 | E-04 | Tool policy（工具策略）来自 `SkillContract`。 |
| E-01 | E-07 | CLI 只调用 `SuperInterviewerRuntime.handle_raw_command` 并渲染 `CliViewModel`。 |

### 修复结论

- 修复了文档顺序中的 forward dependency（前向依赖）：E-01 在 v1 文档中先出现，但执行时必须等待 E-00、E-02、E-05、E-06、E-03 的契约可用。
- 未发现必须改变 EPIC objective（能力目标）、scope（范围）、acceptance criteria（验收标准）或 interfaces semantics（接口语义）的 circular dependency（循环依赖）。
- 缺失的 shared schema（共享结构定义）引用由 E-00 补齐，原 EPIC 依赖仍按 contract boundary（契约边界）解释。

## EXECUTION ORDER (TOPOLOGICAL SORT)

| Order | EPIC | 执行理由 |
| ---: | --- | --- |
| 0 | E-00 Contract Bootstrap（契约引导层） | 先提供所有共享 schema（结构定义）和 fixtures（样例数据）。 |
| 1 | E-02 Event Sourcing System（事件溯源系统） | 建立 append-only（只追加）事实源与可重建状态快照契约。 |
| 2 | E-06 Skill System（技能系统） | 建立 Agent task（智能体任务）的输入/输出、权限和 reviewer（审查器）要求。 |
| 3 | E-05 Memory & Context System（记忆与上下文系统） | 在事件源之上提供 read model（读模型）与 `ContextPack`。 |
| 4 | E-03 Agent Execution Layer（智能体执行层） | 消费 `ContextPack` 与 `SkillContract`，输出 `AgentDraft` / `ReviewResult`。 |
| 5 | E-01 Runtime Core Loop（运行时核心闭环） | 串联 command、guard、context、agent、review、commit、view model。 |
| 6 | E-04 Tool & MCP Layer（工具与 MCP 层） | 在 Runtime 生成 `ToolRequest` 后执行受控工具访问。 |
| 7 | E-07 CLI Interface Layer（命令行界面层） | 最后接入用户输入与 `CliViewModel` 渲染，不拥有状态或流程。 |

## CONTRACT PROJECTION LAYER

### EPIC 0: Contract Bootstrap（契约引导层）

#### Input Contract Projection

- RawCommand: 定义 schema（结构定义）与 fixture（样例数据），不消费业务命令。
- SessionCommand: 定义标准化命令结构，供 Runtime 与测试使用。
- AgentTask: 定义任务分配结构，供 Agent Layer（智能体执行层）使用。
- ContextPack: 定义上下文包结构，供 Memory 与 Agent 边界使用。
- ToolRequest: 定义工具请求结构，供 Runtime 与 Tool Router 边界使用。

#### Output Contract Projection

- AgentDraft: 定义输出 schema，并声明禁用状态字段。
- ReviewResult: 定义审查结果 schema，保留 `accepted / retryable_error / blocking_error`。
- DomainEvent: 定义事件事实源 schema 与事件枚举。
- CliViewModel: 定义 CLI 可渲染视图模型 contract。

#### Mock Strategy

- fake（假实现）: 最小成功 fixture 与失败 fixture。
- stub（桩实现）: schema validator（结构校验器）stub 用于早期 EPIC 测试。
- real runtime（真实运行时）: 不需要真实 Runtime；只提供 Runtime 后续必须遵守的契约。

### EPIC 1: Runtime Core Loop（运行时核心闭环）

#### Input Contract Projection

- RawCommand: 主入口 `handle_raw_command` 的外部输入。
- SessionCommand: `route_command` 标准化后的内部流程输入。
- AgentTask: Runtime 调度 Agent Harness 的任务输入。
- ContextPack: Runtime 构建后传给 Agent，并用于 review（审查）上下文。
- ToolRequest: Runtime 唯一生成工具请求，并决定是否消费 `ToolResult`。

#### Output Contract Projection

- AgentDraft: Runtime 不生成，但必须做 schema/source/privacy 初检并拒绝状态字段。
- ReviewResult: Runtime 消费 accepted（已接受）结果，并在二次 StateGuard 后提交。
- DomainEvent: Runtime 唯一生成并提交事件。
- CliViewModel: Runtime 返回给 CLI 的唯一用户可见输出模型。

#### Mock Strategy

- fake（假实现）: fake Agent Harness、fake Memory Adapter、fake Store。
- stub（桩实现）: `StateGuard`、`RuntimeValidationGate` 可用 stub 隔离单元测试。
- real runtime（真实运行时）: 本 EPIC 需要 real Runtime（真实运行时）闭环，外部依赖可 fake。

### EPIC 2: Event Sourcing System（事件溯源系统）

#### Input Contract Projection

- RawCommand: 不直接消费；只接收 Runtime 已转换并审查后的事件。
- SessionCommand: 不直接消费；流程决策留在 Runtime。
- AgentTask: 不直接消费。
- ContextPack: 不直接消费；为 Memory read model（读模型）提供事实来源。
- ToolRequest: 不直接消费；写入必须由 Runtime 的 store operation（存储操作）路径触发。

#### Output Contract Projection

- AgentDraft: 不输出。
- ReviewResult: 不输出。
- DomainEvent: 持久化并重放 Runtime 提交的 `DomainEvent`。
- CliViewModel: 不输出；只提供 `SessionState` 快照给 Runtime 或 CLI 只读展示。

#### Mock Strategy

- fake（假实现）: 临时目录、手写事件 fixture。
- stub（桩实现）: fake Runtime 提交固定事件序列。
- real runtime（真实运行时）: 不需要真实 Runtime；需要真实 append/replay/rebuild（追加/重放/重建）逻辑。

### EPIC 3: Agent Execution Layer（智能体执行层）

#### Input Contract Projection

- RawCommand: 不直接消费。
- SessionCommand: 不直接消费。
- AgentTask: 由 Runtime 分配，是 Agent Harness 主输入。
- ContextPack: Agent 只能读取该包内上下文。
- ToolRequest: Agent 不直接生成或执行工具请求。

#### Output Contract Projection

- AgentDraft: 执行类 Agent 的主输出。
- ReviewResult: ReviewerAgent 的主输出。
- DomainEvent: 不输出，且不得携带事件提交意图。
- CliViewModel: 不输出。

#### Mock Strategy

- fake（假实现）: fake model provider（假模型供应商）返回固定结构。
- stub（桩实现）: OpenAI Agents SDK Harness 可 stub 为同步函数。
- real runtime（真实运行时）: 不需要真实 Runtime；只需契约校验与 fake harness。

### EPIC 4: Tool & MCP Layer（工具与 MCP 层）

#### Input Contract Projection

- RawCommand: 不直接消费。
- SessionCommand: 不直接消费。
- AgentTask: 不直接消费。
- ContextPack: 可作为只读 source_refs（来源引用）范围依据，但不得自由扩展。
- ToolRequest: 由 Runtime 生成，是 Tool Router 的唯一执行输入。

#### Output Contract Projection

- AgentDraft: 不输出。
- ReviewResult: 不输出。
- DomainEvent: 不输出，且 `ToolResult` 不得包含 `DomainEvent`。
- CliViewModel: 不输出。

#### Mock Strategy

- fake（假实现）: fake native tool（假本地工具）和 fake MCP server（假 MCP 服务端）。
- stub（桩实现）: ToolPolicyEngine 可 stub allow/deny（允许/拒绝）结果。
- real runtime（真实运行时）: 不需要真实 Runtime；需要验证 ToolResult 不可提交事实。

### EPIC 5: Memory & Context System（记忆与上下文系统）

#### Input Contract Projection

- RawCommand: 不直接消费。
- SessionCommand: Runtime 可基于命令生成 `ContextPlan`，Memory 不直接决策。
- AgentTask: 不直接消费；可用 task type（任务类型）指导上下文最小化。
- ContextPack: 本 EPIC 生成 `ContextPack`，并保证 source_refs 可追溯。
- ToolRequest: 可为本地只读资源检索提供限定范围，但不执行工具。

#### Output Contract Projection

- AgentDraft: 不输出。
- ReviewResult: 不输出。
- DomainEvent: 不输出，只读取 Runtime 已提交事实。
- CliViewModel: 不输出；只提供 read model 给 Runtime。

#### Mock Strategy

- fake（假实现）: 固定工作区 fixture、fake ContextPlan。
- stub（桩实现）: MemoryReadAdapter 可 stub 固定 facts（事实）和 source_refs。
- real runtime（真实运行时）: 不需要真实 Runtime；需要真实最小上下文构建规则。

### EPIC 6: Skill System（技能系统）

#### Input Contract Projection

- RawCommand: 不直接消费。
- SessionCommand: Runtime 根据标准化命令选择 skill_id。
- AgentTask: `AgentTask.skill_id` 绑定唯一 `SkillContract`。
- ContextPack: Skill 声明上下文需求与 source_refs 要求。
- ToolRequest: Skill 声明 tool policy（工具策略），不执行工具。

#### Output Contract Projection

- AgentDraft: Skill 声明 AgentDraft output schema（输出结构）。
- ReviewResult: `review_contract_v1` 声明 ReviewResult 审查规则。
- DomainEvent: 不输出；只声明哪些输出可被 Runtime 转为事件。
- CliViewModel: 不输出。

#### Mock Strategy

- fake（假实现）: fake SkillLoader 返回本地技能 fixture。
- stub（桩实现）: SkillContract validation（契约校验）可 stub 缺字段、版本不匹配场景。
- real runtime（真实运行时）: 不需要真实 Runtime；需要唯一 skill 解析与策略声明校验。

### EPIC 7: CLI Interface Layer（命令行界面层）

#### Input Contract Projection

- RawCommand: CLI 从用户命令和多行输入生成。
- SessionCommand: CLI 不生成；由 Runtime 标准化。
- AgentTask: CLI 不生成。
- ContextPack: CLI 不读取。
- ToolRequest: CLI 不生成或执行。

#### Output Contract Projection

- AgentDraft: 不输出。
- ReviewResult: 不输出。
- DomainEvent: 不输出，不直接写事件。
- CliViewModel: CLI 只渲染 Runtime 返回的 `CliViewModel`。

#### Mock Strategy

- fake（假实现）: fake Runtime 返回固定 `CliViewModel`。
- stub（桩实现）: CLI command parser（命令解析器）可 stub 输入流。
- real runtime（真实运行时）: 集成 smoke test（冒烟测试）使用 real Runtime；CLI 单测使用 fake Runtime。

## SKILL CONTENT READINESS

### 状态

E-06 Skill System 的 SkillContract 结构框架已在 `contraction.md` Section 4 和 `mvp_execution_design.md` Section 4 定义。但 7 个内置 Skill 的具体 prompt template 和 payload schema **内容**尚未在任何文档中定义。

### 影响

| Story 范围 | 是否被阻塞 | 原因 |
|------------|------------|------|
| E-00 Contract Bootstrap | 否 | 只需 SkillContract 结构框架，不需具体 Skill 内容 |
| E-01 Runtime Core Loop | 否 | 使用 fake Agent harness |
| E-02 Event Sourcing | 否 | 不涉及 Skill 内容 |
| E-06 Skill System 框架 | 否 | 只需 SkillLoader 和 SkillContract 加载/校验能力 |
| E-03 Agent Execution（fake/stub） | 否 | fake harness 返回固定结构 |
| E-03 Agent Execution（real model） | **是** | 真实模型调用需要 prompt template 和 output payload schema |

### 补齐时机

在 E-03 的 Story 从 fake harness 切换到真实模型调用之前，必须完成以下 4 个 Skill 的内容定义：

1. `coverage_plan_v1`：PlannerAgent 考点覆盖计划的 prompt + output payload
2. `question_generation_v1`：WriterAgent 问题生成的 prompt + output payload
3. `backend_feedback_v1`：EvaluatorAgent 后端工程点评的 prompt + output payload
4. `review_contract_v1`：ReviewerAgent 审查规则的 prompt + policy checks payload

剩余 3 个 Skill（`fact_conflict_v1`、`report_generation_v1`、`story_card_v1`）可在对应 Agent Story 之前补齐。

### 建议

Skill 内容定义建议作为独立 Story 拆分，排在 E-06 SkillLoader 框架之后、E-03 真实 Agent 接入之前。每个 Skill 一个 Story，包含 prompt template 编写、output payload schema 定义和示例 fixture。

## VALIDATION NOTES

- FULL PRESERVATION（完整保留）: `ORIGINAL EPICS (VERBATIM PRESERVED)` 下机械嵌入 `epics.md` v1 原文；E-01 到 E-07 的 EPIC ID、Name、Objective、Scope、Dependencies、Control Boundary、Acceptance Criteria、Interfaces touched 均未在原文区删除、压缩或语义改写。
- INCREMENTAL REPAIR（增量修复）: 只新增 E-00、依赖修复说明、拓扑排序和 Contract Projection Map（契约投影映射）。
- NO SEMANTIC CHANGE（禁止语义变化）: v1 原始 EPIC 的 objective（能力目标）、scope meaning（范围含义）、acceptance criteria logic（验收逻辑）和 interface semantics（接口语义）不变。
- REVIEWRESULT PRESERVED（审查结果保留）: E-00 明确包含 `ReviewResult` schema，并保留 `accepted / retryable_error / blocking_error` 决策枚举与 `policy_checks`。
- CONTROL BOUNDARY（控制边界）: 新增 E-00 是 CONTRACT_LAYER（契约层），不拥有 STATE、FLOW、EXECUTION、TOOL ACCESS 或 MEMORY。
- MOCK STRATEGY（模拟策略）: 每个 EPIC 都有 fake / stub / real runtime 投影，用于独立测试与后续集成测试。
