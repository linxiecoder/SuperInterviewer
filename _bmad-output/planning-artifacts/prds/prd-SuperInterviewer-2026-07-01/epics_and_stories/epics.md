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
