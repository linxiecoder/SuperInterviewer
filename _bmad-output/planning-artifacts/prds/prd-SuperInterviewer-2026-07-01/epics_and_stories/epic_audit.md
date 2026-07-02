# EPIC AUDIT REPORT

## PASS / FAIL

FAIL

审计范围：

- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics.md`
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md`
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md`

结论：`epics.md` 当前不应直接进入 Story（故事）设计与开发。Control safety（控制安全）总体成立，没有发现 Runtime ownership（运行时所有权）、Tool（工具）、Agent（智能体）或 Memory（记忆）越权的直接违规；但可实现性和执行完整性还不满足 Story creation（故事创建）入口要求。

阻塞原因集中在三点：

- EPIC（史诗）依赖顺序不是可执行拓扑顺序。
- API（应用程序接口）/contract（契约）没有在 EPIC 层形成先行落地门禁。
- event payload schema（事件载荷结构定义）和 state transition matrix（状态迁移矩阵）不足以直接派生开发 Story。

## CRITICAL ISSUES

1. EPIC 顺序不是可独立开发的拓扑顺序

证据：

- E-01 `Runtime Core Loop` 声明依赖 E-02、E-03、E-05、E-06 的 contract（契约），但它被排在第一位。见 `epics.md:13` 至 `epics.md:18`。
- E-03 依赖 E-05 `ContextPack` 和 E-06 `SkillContract`，但 E-03 排在 E-05/E-06 之前。见 `epics.md:74` 至 `epics.md:78`。
- E-04 依赖 E-01、E-06、E-05，但也排在 E-05/E-06 之前。见 `epics.md:104` 至 `epics.md:108`。
- `mvp_execution_design.md` 给出的首批编码顺序是先 contracts（契约）和 `StateGuard`（状态守卫），再 `WorkspaceStore` append/replay/rebuild（追加/重放/重建），再 Runtime 主流程，再 fake AgentHarness，最后 OpenAI Agents SDK Harness。见 `mvp_execution_design.md:655` 至 `mvp_execution_design.md:676`。

影响：

- 如果按 E-01 到 E-07 直接生成开发 Story，早期 Story 会引用尚未落地的 `DomainEvent`、`SessionState`、`AgentDraft`、`ReviewResult`、`ContextPack`、`SkillContract` 等契约。
- Story 设计者必须临时从架构文档补契约，容易造成重复定义、字段漂移和跨域越权。

必须修复：

- 在 EPIC Story 分解前先建立一个最小 contract gate（契约门禁），至少覆盖 `mvp_execution_design.md:657` 至 `mvp_execution_design.md:668` 列出的契约文件和核心 Runtime 门禁。
- 或者重排实施顺序为：contracts（契约）和 `StateGuard` → event store（事件存储）→ SkillContract（技能契约）→ ContextPack（上下文包）→ fake Agent/Reviewer（假智能体/审查器）→ Runtime integration（运行时集成）→ Tool Router（工具路由）→ CLI（命令行界面）。

2. EPIC 层缺少可直接开发的 API / contract 定义

证据：

- E-01 只列出 `RawCommand`、`SessionCommand`、`StateDecision`、`CliViewModel`、`DomainEvent`、`SessionState` 等接口名。见 `epics.md:26` 至 `epics.md:35`。
- E-03、E-04、E-05、E-06 分别列出 Agent、Tool、Memory、Skill 的接口名。见 `epics.md:86` 至 `epics.md:94`、`epics.md:117` 至 `epics.md:125`、`epics.md:147` 至 `epics.md:154`、`epics.md:176` 至 `epics.md:184`。
- `mvp_execution_design.md` 定义了部分 Runtime API（运行时应用程序接口）和数据契约，但没有完整定义 `RawCommand`、`SessionCommand`、`StateDecision`、`CliViewModel`、`ContextPlan`、`ContextPack`、`SkillContract` 的字段、枚举和错误语义。见 `mvp_execution_design.md:50` 至 `mvp_execution_design.md:80`、`mvp_execution_design.md:170` 至 `mvp_execution_design.md:427`。

影响：

- Story 无法明确验收输入/输出字段、错误码、枚举、边界条件和序列化格式。
- Runtime、CLI、Agent、Memory、Tool 的 Story 可能各自发明字段，破坏架构里的“所有层只能依赖契约”规则。该规则见 `mvp_execution_design.md:42`。

必须修复：

- 在 Story 创建前补齐最小 contract pack（契约包）：`RawCommand`、`SessionCommand`、`StateDecision`、`CliViewModel`、`ContextPlan`、`ContextPack`、`SkillContract`、`MemorySlice`、`ToolRequest`、`ToolResult`、`AgentDraft`、`ReviewResult`、`DomainEvent`、`SessionState`。
- 每个 EPIC 的首批 Story 只能引用已存在契约，不应在实现 Story 中临时定义跨层共享类型。

3. 事件 payload schema 和状态迁移矩阵不足，不能直接进入开发

证据：

- `DomainEvent` 要求 `payload` 必须匹配对应 `event_type` 的专属 payload schema（载荷结构定义）。见 `mvp_execution_design.md:218` 至 `mvp_execution_design.md:227`。
- 文档列出了允许事件枚举。见 `mvp_execution_design.md:229` 至 `mvp_execution_design.md:247`。
- 文档列出了状态约束。见 `mvp_execution_design.md:294` 至 `mvp_execution_design.md:301`。
- 关键流程覆盖了创建会话、提交回答、处理冲突、生成报告、沉淀故事卡片。见 `mvp_execution_design.md:449` 至 `mvp_execution_design.md:489`。
- 但提供的三份输入没有列出每个 `event_type` 对应的 payload 字段，也没有把事件序列映射成明确的 state transition matrix（状态迁移矩阵）。

影响：

- `events.jsonl`、`state.json`、`StateGuard`、`RuntimeValidationGate`、`WorkspaceStore` 的 Story 无法共享同一事实模型。
- `session_created`、`answer_submitted`、`feedback_generated`、`conflict_detected`、`session_ended`、`report_generated`、`story_card_upserted` 等事件的写入条件和状态副作用不够精确。

必须修复：

- 增加事件 payload matrix（事件载荷矩阵）：每个 `event_type` 的必填字段、可选字段、source_refs 要求、privacy_class（隐私分类）、状态副作用。
- 增加状态迁移矩阵：当前 `lifecycle_state`、`blocking_issue`、输入 command（命令）、允许/阻塞结果、可提交事件、下一状态。

## HIGH ISSUES

1. Tool Runtime integration（工具运行时集成）路径在 runtime loop（运行时闭环）中缺席

证据：

- E-04 要求 Tool Router 只返回 `ToolResult`，且写入型工具只能在 Runtime 审查通过后经 store operation（存储操作）调用。见 `epics.md:100` 至 `epics.md:116`。
- `mvp_execution_design.md` 定义了 Tool API（工具应用程序接口）和规则。见 `mvp_execution_design.md:120` 至 `mvp_execution_design.md:140`、`mvp_execution_design.md:345` 至 `mvp_execution_design.md:392`。
- 但主执行流程只列出 CLI → Runtime → Agent → Reviewer → Commit，没有 ToolRequest → ToolResult → Runtime validation（运行时校验）的闭环步骤。见 `mvp_execution_design.md:431` 至 `mvp_execution_design.md:445`。
- MVP Must Have（必须能力）又把 Tool Router 列为 M-16。见 `mvp_execution_design.md:621` 至 `mvp_execution_design.md:622`。

风险：

- E-04 可以独立开发 Tool Router，但无法明确它在 Runtime 主流程何时被调用、哪些 task type（任务类型）可触发、失败如何进入 `CliViewModel`。

建议：

- 在 Runtime loop 中增加最小工具分支：Runtime 生成 `ToolRequest` → ToolPolicyEngine 校验 → ToolRouter 执行 → `ToolResult` 返回 Runtime → Runtime 决定是否继续 Agent/Reviewer/Commit。
- 如果 MVP 不需要工具参与主流程，则把 E-04 从 Must Have 降级，避免 Story 设计误判为关键路径。

2. E-01 的验收标准没有覆盖完整生命周期关键路径

证据：

- E-01 覆盖 command -> guard -> draft -> review -> commit -> view model。见 `epics.md:20` 至 `epics.md:25`。
- `mvp_execution_design.md` 还要求 `/done` 后进入 `pending_report`、报告只在 `pending_report` 且无阻塞时生成、完成后只允许一次报告、故事卡片只能从 completed 会话或报告候选提取。见 `mvp_execution_design.md:475` 至 `mvp_execution_design.md:489`。
- E-07 只声明 `/done` 提交结束意图，由 Runtime 决定是否进入 `pending_report`。见 `epics.md:199` 至 `epics.md:204`。

风险：

- Story 分解时容易把 `session_ended`、`pending_report`、`completed`、`report_generated` 的迁移逻辑分散到 CLI、ReportAgent 或 storage（存储）Story。

建议：

- 在 E-01 增加显式验收：`/done` intent（结束意图）只能由 Runtime 转换为 `session_ended` 或 blocking result（阻塞结果）；`report_generated` 只能由 Runtime 在 `pending_report` 且无 `fact_conflict` 时提交；`completed` 后 Runtime 拒绝二次报告。

3. `MemoryReadAdapter` ownership（所有权）跨 E-02 和 E-05 分裂

证据：

- E-02 的 interfaces touched 包含 `MemoryReadAdapter.read_events`。见 `epics.md:56` 至 `epics.md:64`。
- E-05 的 interfaces touched 包含 `MemoryReadAdapter.read_for_context`、`MemoryReadAdapter.read_state` 和 `ContextPackBuilder.build`。见 `epics.md:147` 至 `epics.md:154`。
- final architecture（最终架构）把 `MemoryReadAdapter` 和 `ContextPackBuilder` 都放在 Workspace Memory Layer（本地工作区记忆层）。见 `final-architecture-v1.md:36`、`final-architecture-v1.md:46` 至 `final-architecture-v1.md:47`、`final-architecture-v1.md:153` 至 `final-architecture-v1.md:159`。

风险：

- E-02 和 E-05 的 Story 可能同时修改同一 adapter（适配器），造成接口归属不清。

建议：

- 把 `MemoryReadAdapter` 的接口定义放入 contract gate（契约门禁）。
- E-02 只实现 event replay/read_events（事件重放/事件读取）后端，E-05 只实现 context read model（上下文读模型）和 `ContextPackBuilder`。

4. 测试门禁已在架构文档出现，但未映射回 EPIC

证据：

- `mvp_execution_design.md` 明确列出最小测试门禁：事件重放、AgentDraft 禁用字段、ToolResult 不生成 DomainEvent、fact_conflict 阻塞、completed 不能重复报告、故事卡片默认 unreviewed。见 `mvp_execution_design.md:523` 至 `mvp_execution_design.md:532`。
- `epics.md` 各 EPIC 有验收标准，但没有把这些测试门禁映射到对应 EPIC 或 Story。

风险：

- Story 设计可能遗漏跨层回归测试，尤其是 ownership boundary（所有权边界）和控制安全类测试。

建议：

- 在每个 EPIC 增加 `Required tests（必需测试）` 小节，直接引用最小测试门禁。

## STRUCTURAL GAPS

- 缺少 implementation order（实施顺序）章节。当前 EPIC 编号不是开发顺序，不能直接作为 Story 拆分顺序。
- 缺少 contract gate（契约门禁）。架构文档要求先落地 contract files（契约文件），但 EPIC 文档没有把它变成可验收的前置 Story。
- 缺少 event payload matrix（事件载荷矩阵）。事件枚举存在，但每个事件的 payload 字段和状态副作用未定义。
- 缺少 state transition matrix（状态迁移矩阵）。三态与 `blocking_issue=fact_conflict` 约束存在，但命令、状态、事件和下一状态之间没有完整表。
- 缺少 command grammar（命令语法）和 `RawCommand`/`SessionCommand` 枚举。CLI 的 `/menu`、`/done`、`/exit` 与多行回答输入需要明确解析契约。
- 缺少 `CliViewModel` 契约。CLI 只渲染 Runtime 输出，但输出字段、阻塞提示、菜单动作、报告/故事路径展示没有结构定义。
- 缺少 `ContextPlan`、`ContextPack`、`MemorySlice` 的字段级定义。E-05 说明最小上下文策略，但 Story 还不能直接实现。
- 缺少 `SkillContract` 字段级定义。E-06 定义了能力目标，但输入/输出 schema、tool policy、privacy policy、reviewer requirement 的结构未落到可开发契约。
- Tool Router 是 Must Have，但 runtime loop 中没有明确工具分支，导致 E-04 与 E-01 的集成点不足。
- `epics.md` 引用 `control-resolution-plan.md` 作为来源之一，但本次审计输入未包含该文件；本报告没有把该文件作为证据源。

## FINAL VERDICT

- READY FOR STORY CREATION: NO

最小修复路径：

1. 先补一个 contract gate（契约门禁）：定义共享 contract files（契约文件）、事件 payload matrix、状态迁移矩阵、命令枚举和 `CliViewModel`。
2. 再给 `epics.md` 增加 implementation order（实施顺序），不要让 E-01 先依赖尚未落地的 E-02/E-03/E-05/E-06 契约。
3. 最后把 `mvp_execution_design.md:523` 至 `mvp_execution_design.md:532` 的测试门禁映射到对应 EPIC，作为 Story 验收硬条件。

修完以上三项后，可以重新审计并进入 Story creation（故事创建）。
