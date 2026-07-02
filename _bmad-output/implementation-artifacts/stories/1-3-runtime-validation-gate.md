# Story 1-3: RuntimeValidationGate（AgentDraft/ToolResult/ReviewResult 结构/来源/隐私/状态初检）

Status: ready-for-dev

## Story

作为 Runtime（运行时）内部的**校验门（RuntimeValidationGate）实现者**，
我想要实现对 `AgentDraft`、`ToolResult`、`ReviewResult` 的结构（schema）、来源引用（source_refs）、隐私（privacy）和状态边界（state boundary）初检，
以便任何 Agent 输出、Tool 输出或 Reviewer 输出在进入 Runtime 的下一步处理（交给 ReviewerAgent 审查，或用于决定是否提交 `DomainEvent`）之前，都先被 Runtime 自身的机器化校验拦截住明显违规的输出，不需要依赖 ReviewerAgent 的主观判断来发现结构性问题。

## Acceptance Criteria（验收标准）

1. **AgentDraft 禁止字段检测**：给定一个 `AgentDraft`，若其 `content` 或顶层字段中出现 `next_state`、`state_change`、`transition`、`commit_intent`、`event_type` 任一禁止字段，`RuntimeValidationGate` 必须判定该 `AgentDraft` 无效，并返回明确拒绝原因（标注具体是哪个禁止字段），不得放行进入 Reviewer 审查环节。[Source: contraction.md#1.4 AgentDraft schema 禁止字段表, 128-136行][Source: mvp_execution_design.md#1.2 Agent Interface, 117-118行]
2. **AgentDraft schema 结构初检**：给定一个 `AgentDraft`，校验其必须包含 `schema_version`（固定 `agent_draft.v1`）、`draft_id`、`task_id`、`session_id`、`agent_id`（7 类枚举）、`skill_id`、`output_type`（7 类枚举：`coverage_plan`、`question`、`feedback`、`conflict`、`next_actions`、`report`、`story_card`）、`content`、`confidence`（`high|medium|low`）字段；缺失任一必需字段判定无效。[Source: contraction.md#1.4 AgentDraft schema, 110-126行][Source: mvp_execution_design.md#2.4 AgentDraft schema, 303-321行]
3. **AgentDraft source_refs 初检**：除 Skill 明确允许用 `warnings` 替代的情况外，`AgentDraft.source_refs` 必须是非空列表，且列表内每个元素必须符合 `SourceRef` 结构（`source_type` 在 9 类枚举内、含 `summary` 字段）；不满足时判定无效。[Source: contraction.md#1.4 AgentDraft schema, 122行][Source: contraction.md#4.5 source_ref policy, 544-554行]
4. **AgentDraft 隐藏思维链初检**：`RuntimeValidationGate` 必须检测 `AgentDraft.audit_summary` 及其他文本字段中是否包含明显的隐藏思维链标记（本 Story 的最小实现：检测是否存在明确声明为"思维链"/"chain-of-thought"/"内部推理"等结构化字段名或已知禁用键名；不要求做自然语言语义分析），发现则判定无效。[Source: contraction.md#4.4 privacy policy, 535-542行][Source: mvp_execution_design.md#2.4 AgentDraft 验收规则, 341行]
5. **ToolResult 禁止字段检测**：给定一个 `ToolResult`，若其中出现 `event_type`、`state_change`、`DomainEvent` 任一字段，`RuntimeValidationGate` 必须判定该 `ToolResult` 无效。[Source: contraction.md#1.6 ToolResult, 205行][Source: mvp_execution_design.md#2.5 工具结果约束, 390行]
6. **ToolResult status 枚举初检**：`ToolResult.status` 必须是 `ok`、`denied`、`error` 三值之一；`status=ok` 时必须有非空 `source_refs`（除非 `source_refs_required=false`）。[Source: contraction.md#1.6 ToolResult, 197行][Source: mvp_execution_design.md#1.3 工具规则表, 138行 来源绑定]
7. **ReviewResult schema 结构初检**：给定一个 `ReviewResult`，校验其必须包含 `schema_version`（固定 `review_result.v1`）、`review_id`、`draft_id`、`task_id`、`session_id`、`reviewer_agent_id`、`decision`（`accepted|retryable_error|blocking_error` 三值枚举）、`policy_checks`（含 6 个布尔子字段：`schema_valid`、`source_refs_valid`、`privacy_valid`、`state_valid`、`domain_scope_valid`、`no_hidden_chain_of_thought`）字段；缺失或 `decision` 非三值枚举判定无效。[Source: contraction.md#1.5 ReviewResult schema, 138-159行][Source: mvp_execution_design.md#2.6 ReviewResult schema, 394-419行]
8. **state_valid 一致性初检**：当 `ReviewResult.decision=accepted` 但其 `policy_checks.state_valid=false` 时，`RuntimeValidationGate` 必须判定该 `ReviewResult` 自相矛盾并拒绝，不得让 Runtime 把它当作可提交的 accepted 结果处理。[Source: contraction.md#1.5 决策行为表, 163-167行][Source: contraction.md#4.3 reviewer requirement next_actions 行, 530行 "与当前 lifecycle_state 不匹配"]
9. **domain_scope_valid 初检**：本 Story 只需校验 `policy_checks.domain_scope_valid` 字段**存在且为布尔类型**，不需要实现真正的"中文后端/服务端岗位范围"语义判断逻辑（该语义判断留给 ReviewerAgent 的真实实现，EPIC 3 范围）；`RuntimeValidationGate` 的初检只保证这个字段结构完整，不做内容语义分析。[Source: mvp_execution_design.md#2.6 ReviewResult, 412行 domain_scope_valid][Source: epics_v2-1.md#EPIC 1 Scope.out, 18行 "Agent 内容生成...不在本 EPIC"]
10. **三类初检互不干扰**：`RuntimeValidationGate` 对 `AgentDraft`、`ToolResult`、`ReviewResult` 的校验逻辑必须是三个独立的校验入口（例如 `validate_agent_draft`、`validate_tool_result`、`validate_review_result`），互不共享可变状态，任一类型的校验失败不得影响另一类型的校验行为。[Source: execution_graph.md#L1 Runtime Bootstrap Layer L1.R3, 31行]
11. **不做流程决策**：`RuntimeValidationGate` 的校验结果只能是"结构有效/无效 + 原因"，不得返回或推断 `next_action`、`transition`、`state_change`，也不得代替 `StateGuard` 做 `Allowed/Blocked/ReadOnly` 判定。[Source: contraction.md#6.3 transition constraints, 609-613行][Source: final-architecture-v1.md#5 最终不变量 FA-INV-08, 258行]
12. **无副作用**：`RuntimeValidationGate` 不写 `events.jsonl`、`state.json`，不调用 Agent/Tool/Memory，是纯函数式校验。[Source: mvp_execution_design.md#3.3 写权限表, 622-630行]

## Tasks / Subtasks（任务/子任务）

- [ ] Task 1：实现 `validate_agent_draft(draft: AgentDraft) -> ValidationResult`（AC: 1, 2, 3, 4）
  - [ ] 1.1 禁止字段检测（5 个禁用键名的存在性扫描，覆盖顶层与 `content` 内）
  - [ ] 1.2 必需字段完整性 + 枚举校验（`agent_id` 7 类、`output_type` 7 类、`confidence` 3 类）
  - [ ] 1.3 `source_refs` 非空 + `SourceRef` 结构初检
  - [ ] 1.4 隐藏思维链关键字段扫描
- [ ] Task 2：实现 `validate_tool_result(result: ToolResult) -> ValidationResult`（AC: 5, 6）
  - [ ] 2.1 禁止字段检测（`event_type`、`state_change`、`DomainEvent`）
  - [ ] 2.2 `status` 枚举校验 + `source_refs` 条件校验
- [ ] Task 3：实现 `validate_review_result(result: ReviewResult) -> ValidationResult`（AC: 7, 8, 9）
  - [ ] 3.1 必需字段完整性 + `decision` 枚举校验
  - [ ] 3.2 `policy_checks` 6 子字段结构校验
  - [ ] 3.3 `decision=accepted` 与 `policy_checks.state_valid` 一致性交叉校验
- [ ] Task 4：定义统一的 `ValidationResult` 返回类型（AC: 10, 11）
  - [ ] 4.1 至少包含 `valid: bool`、`reason: str | None`、`violated_field: str | None`
- [ ] Task 5：编写单元测试覆盖全部 AC（AC: 全部）

## Dev Notes（开发说明）

### 实现边界

- 本 Story 属于 **CONTROL_PLANE（控制面）**，是 mvp_execution_design.md 主流程第 6 步"Runtime 做 schema/source/privacy 初检"和 control-resolution-plan.md ARC-06（VALIDATE：所有 LLM 输出经过 schema validation、ReviewerAgent、Runtime State Guard）的机器化落地。[Source: mvp_execution_design.md#3.1 主流程, 549行][Source: control-resolution-plan.md#4 Required Architecture Changes ARC-06, 83行]
- `RuntimeValidationGate` 是 execution_graph.md 标注的**瓶颈节点（Bottleneck Node）**：Agent、Tool、Reviewer 输出进入事实源前的最后机器门，必须优先防止状态字段泄漏。[Source: execution_graph.md#CRITICAL PATH ANALYSIS Bottleneck Nodes, 254行]
- 本 Story **不生成自然语言正文**，**不直接执行外部工具**，**不实现 Agent/Tool/Memory/CLI 的真实内容**，也**不代替 ReviewerAgent 做业务语义审查**（例如不判断某道题是否真的有出题理由、某段点评是否真的有证据——这些属于 ReviewerAgent 的审查职责，EPIC 3 范围；本 Story 只做结构、字段存在性和已知禁用键名的机器校验）。

### 契约不变量

- **FA-INV-04**：Agent Layer 只拥有 EXECUTION（执行）——`RuntimeValidationGate` 的禁止字段检测是强制这一不变量的机器手段。
- **FA-INV-05**：Tool Router 只拥有 TOOL ACCESS（工具访问）——`ToolResult` 禁止字段检测同理。
- **FA-INV-07**：Policy（策略）由 Runtime 强制执行，ReviewerAgent 只返回审查结果——本 Story 校验 `ReviewResult` 的结构完整性，但不代替 ReviewerAgent 做业务判断。
- **FA-INV-08**：任何框架输出必须先降级为 `AgentDraft`、`ToolResult` 或 `ReviewResult`，再经 Runtime 决策——本 Story 是这个"经 Runtime 决策"链条上的第一道机器闸门。
[Source: final-architecture-v1.md#5 最终不变量, 254-258行]
- **ARC-06**：所有 LLM 输出经过 schema validation、ReviewerAgent、Runtime State Guard；未通过 reviewer 的输出不得生成 DomainEvent。[Source: control-resolution-plan.md#4, 83行]

### 可修改/新增的文件位置

- `superinterviewer/runtime/validation_gate.py`（新增）——`RuntimeValidationGate` 类及 `validate_agent_draft`/`validate_tool_result`/`validate_review_result` 三个校验入口 + `ValidationResult` 类型。
- 若 0-4（AgentDraft schema）、0-5（ToolRequest/ToolResult schema）、0-7（ReviewResult schema）已产出 `superinterviewer/contracts/` 下的字段/枚举定义，本模块必须 `import` 复用，不得重新定义。若尚未落地，参照 0-5 Story 的先例，先内联最小字段定义并在 Dev Agent Record 标注"临时内联，待 0-4/0-7 落地后对齐"。
- 不得创建或修改 `runtime/state_guard.py`（1-1）、`runtime/command_router.py`（1-2）、`runtime/commit.py`（1-4）、`runtime/runtime.py`（1-5）。

### 不得越过的控制边界

本 Story **绝不能**：

- 判定命令是否 `Allowed`/`Blocked`/`ReadOnly`——那是 `StateGuard`（1-1）职责。
- 实现真正的 ReviewerAgent 业务审查逻辑（判断出题理由是否合理、点评证据是否充分等）——那是 EPIC 3 职责。
- 生成自然语言正文、执行外部工具、实现 Agent/Tool/Memory/CLI 真实内容。
- 调用 `WorkspaceStore.append_event` 或任何状态写入 API；本 Story 的校验结果只是 Runtime 决定是否继续处理的输入，不直接触发提交。

[Source: epics_v2-1.md#EPIC 1 Scope.out, 18行][Source: execution_graph.md#FORBIDDEN DEPENDENCIES, 150-159行]

### 依赖前置

- **硬依赖 0-4-agent-draft-schema**：需要 `AgentDraft` 字段定义、`agent_id`/`output_type` 枚举、5 类禁止字段列表。
- **硬依赖 0-5-tool-request-result-schema**：需要 `ToolResult` 字段定义、`status` 枚举、3 类禁止字段列表（已由该 Story 落地：`event_type`、`state_change`、`DomainEvent`）。
- **硬依赖 0-7-review-result-schema**：需要 `ReviewResult` 字段定义、`decision` 三值枚举、`policy_checks` 6 子字段定义。
- 本 Story 是 execution_graph.md **L1.R3 `RuntimeValidationGate`** 节点，依赖 **L0.C3**（`AgentDraft` schema）、**L0.C4**（`ToolRequest`/`ToolResult` schema）、**`ReviewResult`**、**L0.C5**（`SkillContract`，用于理解"Skill 明确允许 warnings 替代 source_refs"的例外场景，但本 Story 不需要真正加载 SkillContract，只需在校验逻辑中留出可配置的例外开关）。[Source: execution_graph.md#L1 Runtime Bootstrap Layer, 31行]
- 与 Story 1-1（`StateGuard`）、Story 1-2（`CommandRouter`）互不依赖，可并行开发；三者仅在 Story 1-5 中被统一编排调用。

### fake/stub/real runtime 策略

- **real（真实实现）**：`RuntimeValidationGate` 应尽早做成真实实现，属于 execution_graph.md 明确标注"应尽早真实"的三个组件之一。[Source: execution_graph.md#MOCK STRATEGY MAP, 191行]
- 测试输入的 `AgentDraft`/`ToolResult`/`ReviewResult` 可用手写字典/最小 dataclass，参照 0-4/0-5/0-7 Story 产出的 fixture（若已落地则直接复用 fixture 文件，不重写）。
- 不需要 fake Agent、fake Reviewer、fake Tool——本 Story 只校验数据结构，不调用任何执行体。

### 测试方式

- 使用标准库 `unittest`，不引入新的第三方依赖（不使用 `jsonschema`，用手写字段/类型/枚举检查函数）。
- 对每个校验入口（`validate_agent_draft`/`validate_tool_result`/`validate_review_result`），至少覆盖：
  1. 一个完全合法的成功样例 → 通过。
  2. 每个禁止字段单独出现 → 拒绝，且能定位到具体违规字段（AC1, AC5）。
  3. 每个必需字段缺失 → 拒绝（AC2, AC7）。
  4. 枚举值非法 → 拒绝（AC2, AC6, AC7）。
  5. `decision=accepted` + `state_valid=false` 的矛盾组合 → 拒绝（AC8）。
- 若 0-4/0-5/0-7 已产出 fixture 文件，优先复用其"成功 fixture"和"失败 fixture"驱动本 Story 的测试，减少重复编写。

## Project Structure Notes（项目结构说明）

```text
superinterviewer/
  runtime/
    state_guard.py       <- Story 1-1（不在本 Story 范围）
    command_router.py    <- Story 1-2（不在本 Story 范围）
    validation_gate.py   <- 本 Story 的产出落在这里
    commit.py             <- Story 1-4（不在本 Story 范围）
    runtime.py             <- Story 1-5（不在本 Story 范围）
  contracts/              <- 0-4/0-5/0-7 Story 产出（若已存在则复用）
```

### References（来源引用）

- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md#3.1 Runtime Architecture, 73-99行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md#5 最终不变量, 247-260行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#1.2 Agent Interface, 82-118行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#2.4 AgentDraft schema, 303-343行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#2.5 ToolRequest/ToolResult schema, 345-393行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#2.6 ReviewResult schema, 394-428行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#3.1 主流程, 538-554行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/control-resolution-plan.md#4 Required Architecture Changes ARC-06, 83行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#1.4 AgentDraft schema, 110-136行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#1.5 ReviewResult schema, 138-167行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#1.6 ToolRequest/ToolResult schema, 169-205行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#4.4 privacy policy, 535-542行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#4.5 source_ref policy, 544-554行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#6.3 transition constraints, 604-615行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md#EPIC 1 Runtime Core Loop, 11-41行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#L1 Runtime Bootstrap Layer, 23-33行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#DEPENDENCY DAG, 88-148行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#FORBIDDEN DEPENDENCIES, 150-159行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#CRITICAL PATH ANALYSIS Bottleneck Nodes, 245-254行]
- [Source: _bmad-output/implementation-artifacts/stories/0-5-tool-request-result-schema.md#AC4 (ToolResult 禁止字段), 18行]

说明：参考质量基准文件 `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/stories/E-01/E-01_story.md` 在当前工作区中不存在，改为严格对齐同批已存在的 `0-5-tool-request-result-schema.md`、`1-1-state-guard.md`、`1-2-command-router.md` 三份 Story 的章节结构与引用格式作为质量基准。

## Dev Agent Record（开发代理记录）

### Agent Model Used

待实现时填写

### Debug Log References

待实现时填写

### Completion Notes List

待实现时填写

### File List

待实现时填写
