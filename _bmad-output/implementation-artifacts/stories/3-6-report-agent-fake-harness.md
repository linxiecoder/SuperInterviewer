---
baseline_commit: 7f6744c577007ab89d491e20e97d8cc31403a90a
---
# Story 3-6: ReportAgent fake harness（report.md 草稿生成，不把会话变为 completed）

Status: done

## Story

作为 Agent Execution Layer（智能体执行层，EPIC 3）的开发者，
我想要实现 `ReportAgent` 的 fake harness（假执行壳）——即 `AgentHarness.run(task, context, skill)` 在无模型密钥（或强制 fake 模式）时，基于传入的 `AgentTask` 和 `ContextPack`（含当前会话已完成的题目、回答、点评、考点进展、冲突状态、样本不足标记）返回一个结构合法、字段齐备的 `AgentDraft`（`output_type=report`），
以便 Runtime、RuntimeValidationGate 和 EventStore 提交路径可以在不接入真实模型的前提下，先跑通"用户在 `pending_report` 且 `blocking_issue=null` 时请求生成报告 -> ReportAgent 生成 `report.md` 草稿 -> ReviewerAgent 审查来源追溯/样本不足标记/隐私/无隐藏思维链 -> Runtime 保存 `report.md` 并提交 `report_generated` -> 状态变为 `completed`"的完整闭环，验证 `ReportAgent` 输出边界（只允许输出 `report.md` 草稿，绝对不得把会话转为 `completed`，也不得自行提交 `report_generated` 事件）。

本 Story **排在 3-1~3-5（PlannerAgent/WriterAgent/EvaluatorAgent/ConflictAgent/ReviewerAgent fake harness 全部跑通）之后**，按 `epics_v2-1.md` 第 66 行原文"Source EPIC 还包含 `ReportAgent` 和 `StoryAgent`。它们复用 L4 的同一执行壳与审查路径，不改变本图的基础层级；对应 Story 应排在 L4 基线跑通之后"。本 Story **不实现**真实模型调用，也**不依赖**任何 Skill 内容定义 Story（6-8 `report_generation_v1` 的 prompt template）。fake harness 只需返回固定/半固定结构的 `AgentDraft`，字段值来自对 `ContextPack` 的浅层读取加上硬编码的报告骨架，不涉及任何自然语言生成推理。

## Acceptance Criteria（验收标准）

1. **接口签名**：实现 `ReportAgentFakeHarness`，符合 `AgentHarness.run(task: AgentTask, context: ContextPack, skill: SkillContract) -> AgentDraft` 签名（`mvp_execution_design.md` 第 87-88 行），与 3-1~3-5 共享同一 `AgentHarness` 抽象接口，不重新实现该基类。
2. **output_type 固定为 report**：返回的 `AgentDraft.output_type` 必须固定为 `"report"`，`agent_id` 必须固定为 `"ReportAgent"`。
3. **绝不将会话转为 completed**：`ReportAgentFakeHarness` 的返回值（顶层与 `content` 递归扫描）不得包含任何形式的"状态迁移"字段（`next_state`、`state_change`、`transition`、`commit_intent`、`event_type`），也不得包含任何自定义的"设置 `lifecycle_state=completed`"语义字段；`lifecycle_state` 转移只能由 Runtime 在 `ReviewerAgent` 判定 `accepted` 并二次 `StateGuard` 通过后、提交 `report_generated` 事件时发生（`mvp_execution_design.md` 第 113 行 Agent 输出边界表："`ReportAgent` 禁止输出：将会话变为 `completed`"；`contraction.md` 第 571 行 `report_generated` 事件契约："`lifecycle_state=completed`" 是事件生效后的状态效果，不是 Agent 产出）。
4. **绝不自行提交事件**：`ReportAgentFakeHarness` 不得调用任何 `commit_domain_event`/`WorkspaceStore.append_event` 等写入接口，不得有网络请求或磁盘写入副作用（纯函数：`task` + `context` + `skill` -> `AgentDraft`）。
5. **report.md 草稿结构齐备**：`content` 必须包含 FR-25 要求的报告结构骨架字段（`prd-rewritten-v2.1.md` 第 381 行："摘要 + 每题详情 + 附录式追溯"）：`summary`（总体评分摘要）、`coverage_summary`（考点覆盖）、`weak_points`（薄弱项）、`improvement_directions`（推荐复练方向）、`next_session_suggestions`（下一次模拟建议）、`story_candidates`（可沉淀故事候选）、`question_details[]`（每题详细记录）、`conflict_records[]`（冲突记录，可为空列表但字段必须存在）、`sample_limitations`（样本不足标记，布尔或结构化说明）。
6. **前置状态校验必须在调用前完成，fake harness 自身不重复判定**：本 Story 不在 `ReportAgentFakeHarness` 内部实现"只允许在 `pending_report` 且 `blocking_issue=null` 时执行"的强制拒绝逻辑——该判定属于 Runtime `StateGuard`（Story 1-1）与 `ContextPackBuilder`（Story 5-2 AC 4）职责；fake harness 假设收到的 `ContextPack` 已经是合法前置状态下构建的最小上下文，但仍应在 Dev Notes 中记录这一假设边界，不得静默忽略。
7. **样本不足标记必须真实反映输入**：若 `ContextPack` 中携带的已完成点评题目数 < 3 或考点覆盖数 < 2（FR-25 样本不足判定标准，`prd-rewritten-v2.1.md` 第 379 行），`content.sample_limitations` 必须标注为 `true`（或等价的"样本不足"说明字符串），不得因为是 fake harness 就固定输出 `false`；若 `ContextPack` 未提供足够信息判定，默认标注为"样本不足待确认"并在 `warnings` 中声明。
8. **来源追溯必须齐备**：`AgentDraft.source_refs`（顶层）与每条 `question_details[]` 都必须能引用到具体的题目/回答/点评事件 ID 或占位 ID；`report` 场景阻塞条件之一是"无来源追溯"（`contraction.md` 第 531 行、`control-resolution-plan.md` 第 129 行），fake harness 必须从源头规避这一阻塞条件。
9. **禁止隐藏思维链**：`audit_summary` 与 `content` 任何字段都不得包含"逐步推理过程"性质的文本（呼应 `control-resolution-plan.md` 第 129 行 report 阻塞条件之一"存在未解决事实冲突、无来源追溯、样本不足未标记"以及全局隐私策略"不保存 hidden chain-of-thought"，`contraction.md` 第 539 行）。
10. **冲突记录必须体现"无未解决冲突"前提**：`content.conflict_records[]` 若非空，其中每条冲突都必须标注为已解决状态（因为 report 只能在 `blocking_issue=null` 时生成）；fake harness 不得输出任何"未解决"标记的冲突记录，呼应 report 阻塞条件"存在未解决事实冲突"。
11. **confidence 与 audit_summary**：`confidence` 固定为 `"medium"`（fake harness 场景），`audit_summary` 声明"此为 fake harness 固定输出，未调用真实模型生成报告"。
12. **无 storage/tools/runtime import**：本 Story 新增代码不得 `import` `superinterviewer/storage/`、`superinterviewer/tools/`、`superinterviewer/runtime/` 的实现模块。
13. **单元测试覆盖**：至少覆盖 AC 2-12 的断言，使用固定 fixture `AgentTask` + fake `ContextPack`（分别构造"样本充足"与"样本不足"两组场景）驱动。

## Tasks / Subtasks（任务/子任务）

- [x] Task 1：确认/复用 `AgentHarness` 抽象接口（AC 1）
  - [x] 1.1 复用 3-1~3-5 已落地的 `superinterviewer/agents/harness.py`，不重新定义
- [x] Task 2：实现 `ReportAgentFakeHarness`（AC 2, 5-10）
  - [x] 2.1 新建 `superinterviewer/agents/report_agent.py`
  - [x] 2.2 从 `context` 读取已完成题目/回答/点评/考点覆盖/冲突状态，组装 `question_details[]`、`coverage_summary`、`conflict_records[]`
  - [x] 2.3 计算或读取样本不足判定（完成点评题目数 < 3 或考点覆盖数 < 2），回填 `sample_limitations`
  - [x] 2.4 硬编码报告文本骨架（`summary`/`weak_points`/`improvement_directions`/`next_session_suggestions`/`story_candidates` 使用固定模板池，标注"fake harness 占位内容"）
  - [x] 2.5 组装 `source_refs`，强制引用题目/回答/点评事件 ID 或占位 ID
  - [x] 2.6 回填 `task_id`/`session_id`/`draft_id`/`created_at`
- [x] Task 3：禁止字段与状态迁移防御性扫描（AC 3, 4）
  - [x] 3.1 递归键扫描确认无 `next_state`/`state_change`/`transition`/`commit_intent`/`event_type` 及任何自定义状态迁移字段
  - [x] 3.2 确认实现中不存在任何 `commit_domain_event`/文件写入调用
- [x] Task 4：静态 import 检查（AC 11）
- [x] Task 5：编写单元测试（AC 12）
  - [x] 5.1 构造"样本充足"fixture（>=3 题点评、>=2 考点），断言 `sample_limitations` 为假/未触发
  - [x] 5.2 构造"样本不足"fixture（<3 题点评或 <2 考点），断言 `sample_limitations` 被正确标注
  - [x] 5.3 断言无禁用字段、无自行提交事件的副作用（可通过 mock/spy 断言未调用任何写入接口）
  - [x] 5.4 断言 `conflict_records[]` 中若存在记录，均标注为已解决状态

## Dev Notes（开发说明）

### 实现边界（Control Boundary: EXECUTION）

- 本 Story 属于 **EPIC 3 Agent Execution Layer**，Control Boundary 固定为 **EXECUTION（执行）**。`ReportAgentFakeHarness` 只返回 `AgentDraft`，不写 `report.md` 文件本身（那是 Runtime 在审查通过后的职责，`mvp_execution_design.md` 第 589 行"Runtime 保存 `report.md`"），不提交 `report_generated` 事件，不决定 `lifecycle_state` 迁移。
- `ReportAgent` 允许输出：`report.md` 草稿；**禁止输出：将会话变为 `completed`**（`mvp_execution_design.md` 第 113/114 行 Agent 输出边界表）。这是本 Story 最核心的边界约束，必须在实现和测试中反复验证。
- **本 Story 排在 3-1~3-5 之后**：复用同一 fake harness 骨架（`AgentHarness` 抽象接口）与审查路径（后续 `3-5-reviewer-agent-fake-harness` 已经建立的 `accepted/retryable_error/blocking_error` 判定路径），不重新实现 `AgentHarness` 基类或 Reviewer 判定逻辑（`epics_v2-1.md` 第 66 行；`execution_graph.md` 第 66 行）。
- 本 Story只搭建 **fake harness 骨架**：无模型密钥（或测试环境强制 fake 模式）时的固定/半固定返回值路径。真实模型调用属于 `3-8-real-model-harness-integration`，不在本 Story 范围。

### 契约不变量（必须遵守）

- **FA-INV-04**（`final-architecture-v1.md` 第 254 行）：Agent Layer 只拥有 EXECUTION（执行）——`ReportAgentFakeHarness` 不得越权写状态或决定流程。
- **FA-INV-08**（`final-architecture-v1.md` 第 258 行）：任何框架输出必须先降级为 `AgentDraft`、`ToolResult` 或 `ReviewResult`，再经 Runtime 决策。
- `AgentDraft` 禁止字段清单（`contraction.md` 第 128-136 行）：`next_state`、`state_change`、`transition`、`commit_intent`、`event_type`。
- `report_generated` 事件契约（`contraction.md` 第 571 行）：`report_id`、`path`、`draft_id`、`review_id`、`sample_limitations`；状态效果为 `report.status=generated`，`lifecycle_state=completed`，记录 `generated_event_id`，**只允许一次**——这些全部是 Runtime 提交事件后的效果，`ReportAgent` 只产出 `draft` 部分内容，不产出事件本身，也不产出 `report_id`/`generated_event_id`（这些由 Runtime 在提交时生成）。
- Reviewer 阻塞条件（`control-resolution-plan.md` 第 129 行）：`report` 类型阻塞条件为"存在未解决事实冲突、无来源追溯、样本不足未标记"——fake harness 的固定输出设计必须从源头规避这三类阻塞条件。
- FR-25 验收标准（`prd-rewritten-v2.1.md` 第 370-381 行）：报告只能生成一次；生成前必须先解决所有事实冲突；样本不足判定标准为完成点评题目 < 3 或考点覆盖 < 2；报告结构为摘要 + 每题详情 + 附录式追溯。

### 可修改/新增文件位置

- `superinterviewer/agents/report_agent.py`（新增）——`ReportAgentFakeHarness` 实现。
- 复用 `superinterviewer/agents/harness.py`；沿用 3-1~3-5 各 Agent 文件内直接实现固定 fake 输出的范式，不依赖不存在的 `fake_provider.py`。
- 不得新增或修改 `superinterviewer/storage/`、`superinterviewer/tools/`、`superinterviewer/runtime/` 下的实现文件。

### 不得越过的控制边界

- **不得**实现"把 `lifecycle_state` 设为 `completed`"的任何形式的逻辑或字段——这是 Runtime 在事件提交后从事件重建 `state.json` 时才发生的结果，绝不是 Agent 职责（`mvp_execution_design.md` 第 114 行）。
- **不得**实现 `report_generated` 事件的生成或提交逻辑（那是 Runtime/EPIC 1、EPIC 2 职责）。
- **不得**实现"只允许在 `pending_report` 且 `blocking_issue=null` 时执行"的前置拒绝判定（那是 Runtime `StateGuard`/`ContextPackBuilder` 职责，Story 1-1 / 5-2）——本 Story 假设收到的 `ContextPack` 已经是合法前置条件下构建的。
- **不得**依赖 6-8（`report_generation_v1` Skill 内容定义）的 prompt template——仅在 `skill.skill_id` 字段层面做接口兼容。
- **不得** `import` `superinterviewer/storage/`、`superinterviewer/tools/`、`superinterviewer/runtime/` 的任何实现模块。

### 依赖前置

- 硬依赖：`5-2-context-pack-builder`（提供 `task_type="report"` 场景下的最小上下文，且 5-2 AC 4 已规定"只允许在 `pending_report` 且 `blocking_issue=null` 时成功构建"，本 Story 的 `ReportAgentFakeHarness` 信任这一前置校验已经发生）。
- 硬依赖：`6-1-skill-loader-and-enforcement`（提供 `SkillContract` 框架结构，`skill.skill_id` 字段可读）。
- 排序依赖：本 Story 排在 `3-1`、`3-2`、`3-3`、`3-4`、`3-5`（PlannerAgent/WriterAgent/EvaluatorAgent/ConflictAgent/ReviewerAgent fake harness）全部完成之后，复用其已经建立的 `AgentHarness` 抽象接口和审查路径骨架，不重新实现。
- **不依赖**：`6-8-skill-content-report-generation-v1`（真实 Skill 内容）——该依赖只在切换为真实模型调用时才需要（见 `3-8-real-model-harness-integration`）。

### fake/stub/real runtime 策略

- **本 Story 只做 fake provider**，不接入真实 OpenAI Agents SDK。`ReportAgentFakeHarness.run()` 是一个纯函数：给定 `task` + `context` + `skill`，返回确定或半确定的 `AgentDraft`，不发起任何网络请求，不产生任何文件系统副作用。
- **硬编码返回值字段**：`agent_id = "ReportAgent"`、`output_type = "report"`、`schema_version = "agent_draft.v1"`、报告文本骨架模板池（固定字符串，标注"fake harness 占位内容"）、`confidence = "medium"`。
- **从 ContextPack 读取的动态值**：已完成题目/回答/点评内容、考点覆盖数据、冲突状态（应为空或全部已解决）、样本不足判定所需的计数信息。
- **从 AgentTask 回填的字段**：`task_id`、`session_id`。
- **调用时动态生成的字段**：`draft_id`、`created_at`。

### 与 3-8-real-model-harness-integration 的关系（重要边界说明）

- 本 Story 完成的 `ReportAgentFakeHarness` 是"无模型密钥时的默认路径"。真实模型接入属于 `3-8-real-model-harness-integration`，那时才需要依赖 `6-8-skill-content-report-generation-v1` 提供的真实 `prompt_template` 和 `output_schema`（注意：`report_generation_v1` 不在 `3-8` 的四个硬性前置 Skill 之列，属于可在对应 Agent Story 之前补齐的 3 个 Skill 之一，`epics_v2-1.md` 第 572 行）。
- **本 Story 不依赖、也不应该依赖 6-8**；6-8 是否已完成不影响本 Story 的开发和验收。

### 测试方式

- 使用标准库 `unittest`。
- 关键测试断言：
  1. `output_type == "report"`，`agent_id == "ReportAgent"`。
  2. `content` 含 `summary`/`coverage_summary`/`weak_points`/`improvement_directions`/`next_session_suggestions`/`story_candidates`/`question_details[]`/`conflict_records[]`/`sample_limitations` 全部字段。
  3. 样本充足场景：`sample_limitations` 为假或明确标注"样本充足"；样本不足场景（<3 题点评或 <2 考点）：`sample_limitations` 必须被标注。
  4. 递归扫描确认无 `next_state`/`state_change`/`transition`/`commit_intent`/`event_type` 及任何"设为 completed"语义字段。
  5. 断言实现中未调用任何 `commit_domain_event`/文件写入接口（用 mock/spy 或代码静态检查）。
  6. `conflict_records[]` 非空时，每条冲突标注为已解决。
  7. `source_refs`（顶层与 `question_details[]` 内）非空。
  8. `task_id`/`session_id` 一致性、`draft_id` 唯一性、`created_at` 合法性。
- **禁止引入新依赖**：标准库 `uuid`、`datetime`、`unittest`。

### Project Structure Notes（项目结构说明）

```text
superinterviewer/
  agents/
    harness.py            <- 复用 3-1~3-5 已落地的 AgentHarness 抽象接口
    # 3-6 不依赖共享 fake_provider.py；固定 fake 输出在 report_agent.py 内实现
    report_agent.py         <- 本 Story 产出：ReportAgentFakeHarness
```

依赖方向遵循 `agents -> contracts`，不得反向。

### References（来源引用）

- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md#3.2 Agent Architecture, 101-117行（ReportAgent 输出边界：`report.md` 草稿；不得转为 completed）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md#5. 最终不变量, 247-260行 FA-INV-05、FA-INV-08]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#1.2 Agent Interface, 106-118行（ReportAgent 输出边界表 114行：禁止输出"将会话变为 completed"）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#3.2 生成报告子流程, 584-590行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#4.1 OpenAI Agents SDK 使用位置, 645-661行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#1.4 AgentDraft schema, 110-136行（禁用字段表）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#5. EVENT CONTRACT MATRIX, 571行（report_generated 事件契约）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md#EPIC 3 Agent Execution Layer, 72-100行；第 66 行（ReportAgent/StoryAgent 排在 L4 基线之后）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#L4 Agent Execution Layer 节点表, 54-66行（第 66 行 ReportAgent/StoryAgent 排序说明）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/control-resolution-plan.md#5.4 Reviewer Requirement 表, 121-131行（report 行 129 行：阻塞条件"存在未解决事实冲突、无来源追溯、样本不足未标记"）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/prd-rewritten-v2.1.md#FR-25 结束模拟并生成一次性报告, 370-381行]
- [Source: _bmad-output/implementation-artifacts/stories/5-2-context-pack-builder.md（report task_type 前置状态校验职责边界）]
- [Source: _bmad-output/implementation-artifacts/stories/6-3-skill-content-coverage-plan-v1.md（与 3-8 关系的权威依据参考模式）]

## Dev Agent Record（开发代理记录）

### Agent Model Used

GPT-5 Codex

### Debug Log References

- 2026-07-07 18:14：读取 Story、`sprint-status.yaml`、`story-index.md`、预检报告 `_bmad-output/implementation-artifacts/audits/preflight/3-6-report-agent-fake-harness-preflight-20260707-1758.md` 和 `phase-issue-ledger.md`；确认 `Verdict=CONDITIONAL_GO`，P0 无，`fake_provider.py` 陈旧引用为 `IN_SCOPE_FOR_DEV`，`PHASE-ISSUE-024`/`025` 残余集成子项不归 3-6 关闭。
- 2026-07-07 18:14：执行计划写入本 Dev Agent Record → Implementation Plan（执行计划）：纳入预检 §7 Required During Dev 10 条约束；本 Story 沿用 3-1~3-4 范式，不创建/不依赖 `fake_provider.py`。
- 2026-07-07 18:14：CodeGraph 定位 `AgentHarness`、`ContextPack`、`EvaluatorAgentFakeHarness`、`ReviewerAgentFakeHarness` 与现有测试范式；确认最小改动面为 `report_agent.py`、`agents/__init__.py`、新增 report 单测与导出测试。
- Red：`python -m unittest tests.test_report_agent_fake_harness tests.test_agents_package_exports -q` 预期失败，原因为 `ModuleNotFoundError: No module named 'superinterviewer.agents.report_agent'`。
- Green：新增 `ReportAgentFakeHarness` 与导出；`python -m unittest tests.test_report_agent_fake_harness tests.test_agents_package_exports -q` 4/4 通过。
- 兼容性验证：`python -m unittest tests.test_report_agent_fake_harness tests.test_agents_package_exports tests.test_reviewer_agent_fake_harness -q` 17/17 通过；`python -m superinterviewer.contracts.validate` 返回 `"ok": true`。
- 全量验证：`python -m unittest discover -s tests -p "test_*.py" -q` 233/233 通过；`git diff --check` exit 0（仅 CRLF warning）；LSP diagnostics 对 `superinterviewer/agents/report_agent.py` 与 `tests/test_report_agent_fake_harness.py` 均为 No diagnostics found。
- LOC（纯代码行）：`superinterviewer/agents/report_agent.py=244`，`tests/test_report_agent_fake_harness.py=214`，均未超过 250 上限；`report_agent.py` 处于 200-250 warning band（警戒带），后续若继续增加逻辑应先拆分。

### Implementation Plan（执行计划）

1. 不创建/不依赖 `fake_provider.py`：在 `superinterviewer/agents/report_agent.py` 内直接实现 `ReportAgentFakeHarness`，仅复用 `superinterviewer/agents/harness.py`。
2. 不复制 `fake_harness.py` 临时桩的 `report_summary` 内容形状：`content` 使用 FR-25 骨架字段 `summary`、`coverage_summary`、`weak_points`、`improvement_directions`、`next_session_suggestions`、`story_candidates`、`question_details`、`conflict_records`、`sample_limitations`。
3. `source_refs` 非空：顶层、`content.source_refs`、每条 `question_details[].source_refs` 均提供真实来源或占位来源。
4. 样本不足标记真实反映输入：完成点评题目 < 3 或考点覆盖 < 2 时，`sample_limitations.is_limited=true` 并记录原因；同时保留 `sample_size_marked=true` 以兼容现有 Reviewer 条件。
5. 冲突记录已解决前提：`conflict_records[]` 若存在，统一标注 `status="resolved"`，不输出未解决冲突。
6. 禁止字段与无副作用：递归键扫描禁止 `next_state`、`state_change`、`transition`、`commit_intent`、`event_type`，并禁止 `lifecycle_state` / `report_generated` 等流程语义键；实现不写文件、不提交事件。
7. 不关闭 `PHASE-ISSUE-024`/`025` 残余集成子项：3-6 只产出 `AgentDraft`，不触碰 commit/runtime/storage；剩余集成子项保留给后续集成链路。
8. done-registration 证据标准：后续 done 阶段须引用复审报告 `PASS` / `Done Eligibility=YES` / `Allowed Status Transition=review -> done`。
9. `6-8-skill-content-report-generation-v1` 不阻塞 3-6：本 Story 只在 `skill.skill_id` 层面兼容，不读取真实 prompt template（提示词模板）。
10. 测试覆盖：使用标准库 `unittest`，覆盖样本充足、样本不足、FR-25 字段、source_refs、禁用字段、Reviewer accepted（审查通过）路径和静态 import 边界。

### Completion Notes List

- 实现 `ReportAgentFakeHarness.run(task, context, skill) -> AgentDraft`，固定 `agent_id="ReportAgent"`、`output_type="report"`、`confidence="medium"`，回填 `task_id`、`session_id`、`draft_id`、`created_at`。
- `content` 按 FR-25 骨架输出 `summary`、`coverage_summary`、`weak_points`、`improvement_directions`、`next_session_suggestions`、`story_candidates`、`question_details`、`conflict_records`、`sample_limitations`，不使用旧桩 `report_summary`。
- 样本不足判定来自 `ContextPack` 中已完成反馈事实数量和覆盖考点数量；不足时写入 `sample_limitations.reasons`，充足时 `is_limited=false`。
- 来源追溯覆盖顶层 `AgentDraft.source_refs`、`content.source_refs`、`question_details[].source_refs`；缺少输入来源时使用 `feedback` 占位 `SourceRef`，避免无来源报告。
- `conflict_records[]` 只输出已解决状态；`ReportAgentFakeHarness` 不设置 `lifecycle_state`、不生成 `report_generated` 事件、不写 `report.md`。
- 新增静态 import 测试确认 `report_agent.py` 不 import `superinterviewer.runtime`、`superinterviewer.storage`、`superinterviewer.tools`。
- P2 disposition（P2 处置结论）：`fake_harness.py` 临时桩形状未复制；无独立 report content schema 时以 AC 5 + FR-25 作为事实 schema；`PHASE-ISSUE-024`/`025` 残余集成子项保留给后续集成；`PHASE-ISSUE-001` 延后到 done-registration。
- 状态登记：2026-07-07 19:21 依据复审 `PASS` / `Done Eligibility=YES` / `Allowed Status Transition=review -> done` 完成 `review -> done`，代码提交 `f01139f18d0ffc5f8355241e2bb39057c447cdd8`。

### File List

- `_bmad-output/implementation-artifacts/stories/3-6-report-agent-fake-harness.md`
- `_bmad-output/implementation-artifacts/sprint-status.yaml`
- `superinterviewer/agents/report_agent.py`
- `superinterviewer/agents/__init__.py`
- `tests/test_report_agent_fake_harness.py`
- `tests/test_agents_package_exports.py`

### Change Log

- 2026-07-07：实现 ReportAgent fake harness，补 FR-25 报告骨架、样本不足判定、来源追溯、已解决冲突记录、Reviewer accepted 路径与 import 边界测试；Story / sprint 状态推进到 `review`。
- 2026-07-07：完成状态登记，Story 状态由 `review` 更新为 `done`；同步清理复审 P2-1 的 `fake_provider.py` 陈旧引用。
