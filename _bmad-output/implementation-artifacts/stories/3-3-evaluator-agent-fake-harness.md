---
baseline_commit: 1b3ca23bb99efaed908955a5760a31a7d5aec922
---

# Story 3-3: EvaluatorAgent fake harness（评分、证据化点评、改进建议草稿）

Status: done

## Story

作为 Agent Execution Layer（智能体执行层，EPIC 3）的开发者，
我想要实现 `EvaluatorAgent` 的 fake harness（假执行壳）——即 `AgentHarness.run(task, context, skill)` 在无模型密钥（或强制 fake 模式）时，基于传入的 `AgentTask` 和 `ContextPack`（含当前题目、当前回答、对应考点）返回一个结构合法、字段齐备的 `AgentDraft`（`output_type=feedback`），
以便 Runtime、RuntimeValidationGate 和 EventStore 提交路径可以在不接入真实模型的前提下，先跑通"用户提交回答 -> 生成评分点评 -> Reviewer 审查 -> 提交 `feedback_generated` 事件"的完整闭环，验证 `EvaluatorAgent` 输出边界（只返回后端工程评分、证据化点评、失分点、改进建议，不保存点评，不更新考点状态，不做岗位外评分）。

本 Story **不实现**真实模型调用，也**不依赖**任何 Skill 内容定义 Story（6-5 `backend_feedback_v1` 的 prompt template）。fake harness 只需返回固定/半固定结构的 `AgentDraft`，字段值来自对 `ContextPack` 的浅层读取加上硬编码的评分/点评骨架，不涉及任何自然语言生成推理或真实评分判断。

## Acceptance Criteria（验收标准）

1. **接口签名**：实现 `EvaluatorAgentFakeHarness`，符合 `AgentHarness.run(task: AgentTask, context: ContextPack, skill: SkillContract) -> AgentDraft` 签名，与 3-1/3-2 共享同一 `AgentHarness` 抽象接口。
2. **output_type 固定为 feedback**：返回的 `AgentDraft.output_type` 必须固定为 `"feedback"`，`agent_id` 必须固定为 `"EvaluatorAgent"`。
3. **评分字段齐备**：`content` 必须包含：`question_id`、`coverage_id`、`score`（后端工程评分，fake harness 场景下使用固定占位数值或占位等级，如 `"medium"` 或固定分数 `0.6`，并在 `audit_summary` 中声明"占位评分，非真实模型判断"）、`evidence_based_comments`（证据化点评，至少 1 条）、`weak_points`（失分点，可为空列表但字段必须存在）、`improvement_suggestions`（改进建议，至少 1 条）。
4. **证据化点评必须绑定 source_refs**：`content.evidence_based_comments` 数组中每一条点评都必须能关联到 `source_refs` 中至少一条引用（引用当前回答片段），不得出现"无证据支撑的空泛点评"（呼应 6-2 中 `feedback` 阻塞条件"无证据引用"）。fake harness 场景下硬编码的点评文本必须显式引用"当前回答"占位片段 ID。
5. **岗位范围限定**：`content` 中所有评分维度、点评内容硬编码时必须落在后端/服务端软件工程语境内（不得涉及前端、产品设计等无关维度），呼应 6-2 阻塞条件"岗位范围外评分"。
6. **禁止隐藏思维链**：`audit_summary` 与 `content` 中任何字段都不得包含"逐步推理过程"性质的文本（如"首先我分析...然后我认为..."），只允许最终结论性描述，呼应 6-2 阻塞条件"保存隐藏思维链"与 `mvp_execution_design.md` 对 `audit_summary` 的约束。
7. **不更新考点状态**：`EvaluatorAgentFakeHarness` 的返回值中不得包含任何"考点状态迁移"字段（如 `coverage_status_update`），也不得包含 `next_state`/`state_change`/`transition`/`commit_intent`/`event_type`，呼应 `EvaluatorAgent` 输出边界"不保存点评，不更新考点状态"（`mvp_execution_design.md` 第 111 行）。
8. **source_refs 非空**：顶层 `AgentDraft.source_refs` 与 `content` 内引用均非空，引用当前题目/当前回答/考点相关片段 ID；若 `ContextPack` 未提供则使用占位 ID 并在 `warnings` 中声明。
9. **confidence 与 audit_summary**：`confidence` 固定为 `"medium"`（fake harness 场景），`audit_summary` 声明"此为 fake harness 固定输出，未调用真实模型评分"。
10. **无 storage/tools/runtime import**：本 Story 新增代码不得 `import` `superinterviewer/storage/`、`superinterviewer/tools/`、`superinterviewer/runtime/` 的实现模块。
11. **单元测试覆盖**：至少覆盖 AC 2-10 的断言。

## Tasks / Subtasks（任务/子任务）

- [x] Task 1：确认/复用 `AgentHarness` 抽象接口（AC 1）
- [x] Task 2：实现 `EvaluatorAgentFakeHarness`（AC 2-9）
  - [x] 2.1 新建 `superinterviewer/agents/evaluator_agent.py`
  - [x] 2.2 从 `context` 中读取 `question_id`/`coverage_id`/当前回答片段 ID（若存在），回填评分骨架
  - [x] 2.3 硬编码固定评分值/等级、固定点评模板池（至少 2 条不同措辞的证据化点评模板，含占位符待填充回答片段引用）、固定失分点模板、固定改进建议模板
  - [x] 2.4 组装 `source_refs`，强制引用当前回答/题目/考点占位或真实 ID
  - [x] 2.5 回填 `task_id`/`session_id`/`draft_id`/`created_at`
- [x] Task 3：禁止字段与隐藏思维链防御性扫描（AC 6, 7）
  - [x] 3.1 递归键扫描确认无禁用字段
  - [x] 3.2 对硬编码文本模板做人工审查，确认不含"首先/然后/我认为/我的推理是"等思维链措辞
- [x] Task 4：静态 import 检查（AC 10）
- [x] Task 5：编写单元测试（AC 11）
  - [x] 5.1 断言评分字段齐备性
  - [x] 5.2 断言证据化点评关联 source_refs
  - [x] 5.3 断言无禁用字段、无考点状态迁移字段
  - [x] 5.4 断言 confidence/audit_summary 符合约束

## Dev Notes（开发说明）

### 实现边界（Control Boundary: EXECUTION）

- 本 Story 属于 **EPIC 3 Agent Execution Layer**，Control Boundary 固定为 **EXECUTION（执行）**。`EvaluatorAgentFakeHarness` 只返回 `AgentDraft`，不保存点评到任何存储、不更新考点状态、不决定流程。
- `EvaluatorAgent` 允许输出：后端工程评分、证据化点评、失分点、改进建议；禁止输出：岗位外评分、状态更新（`mvp_execution_design.md` 第 112 行 Agent 输出边界表）。
- 本 Story 只搭建 **fake harness 骨架**，真实模型调用属于 `3-8-real-model-harness-integration`，不在本 Story 范围。

### 契约不变量（必须遵守）

- **FA-INV-04**：Agent Layer 只拥有 EXECUTION（执行）。
- **FA-INV-08**：任何框架输出必须先降级为 `AgentDraft`/`ToolResult`/`ReviewResult`，再经 Runtime 决策。
- `AgentDraft` 禁止字段清单（`contraction.md` 第 128-136 行）：`next_state`、`state_change`、`transition`、`commit_intent`、`event_type`。
- 6-2 中 `feedback` 阻塞条件（`control-resolution-plan.md` 第 126 行）：无证据引用、岗位范围外评分、保存隐藏思维链——本 Story 的 fake harness 设计必须从源头规避这三类阻塞条件，即使是固定占位内容也要满足"有证据引用、岗位内评分、无隐藏思维链"的结构形态，以便驱动 `3-5-reviewer-agent-fake-harness` 的通过路径测试。

### 可修改/新增的文件位置

- `superinterviewer/agents/harness.py`（复用或新增，与 3-1/3-2 共享）
- `superinterviewer/agents/evaluator_agent.py`（新增）——`EvaluatorAgentFakeHarness` 实现。
- `superinterviewer/agents/fake_provider.py`（复用或新增，共享 fake 模式判定工具）
- 不得新增或修改 `superinterviewer/storage/`、`superinterviewer/tools/`、`superinterviewer/runtime/` 下的实现文件。

### 不得越过的控制边界

- **不得** `import` `storage/`、`tools/`、`runtime/` 实现模块。
- **不得**实现 `RuntimeValidationGate`（Story 1-3）或 `ReviewerAgent`（Story 3-5）的逻辑。
- **不得**依赖 6-5（`backend_feedback_v1` Skill 内容定义）的 prompt template——仅在 `skill.skill_id` 字段层面做接口兼容。
- **不得**在返回值中包含任何"更新考点状态"字段——考点状态迁移属于 Runtime（EPIC 1/EPIC 2）在事件提交后从事件重建 `state.json` 时才发生的结果，不是 Agent 的职责。

### 依赖前置

- 硬依赖：`5-2-context-pack-builder`（`ContextPack` 结构，`task_type="feedback"` 场景，提供题目/回答/考点/source_refs）。
- 硬依赖：`6-1-skill-loader-and-enforcement`（`SkillContract.skill_id` 字段可读）。
- 软依赖：`0-4-agent-draft-schema`、`0-1-common-types-and-command-contracts`（字段名权威版本）。
- **不依赖**：`6-5-skill-content-backend-feedback-v1`（真实 Skill 内容）——只在切换真实模型时才需要。
- 与 `3-1`、`3-2`、`3-4` 同属 P4 Agent variants 并行簇，可并行实现。

### fake/stub/real runtime 策略（本 Story 的核心设计点）

- **本 Story 只做 fake provider**，不接入真实 OpenAI Agents SDK。
- **硬编码返回值字段**：
  - `agent_id = "EvaluatorAgent"`
  - `output_type = "feedback"`
  - `schema_version = "agent_draft.v1"`
  - `score` 固定占位值（如等级 `"medium"` 或数值 `0.6`）
  - 证据化点评模板池（固定字符串，含占位符待填充回答片段引用，如 `f"候选人在回答中提到了{answer_snippet_ref}，该处理方式在{coverage_name}方面基本达到预期"`）
  - 失分点模板池（固定字符串）
  - 改进建议模板池（固定字符串）
  - `confidence = "medium"`（固定）
- **从 ContextPack 读取的动态值**：`question_id`、`coverage_id`、当前回答片段 ID（用于填充点评模板占位符与 `source_refs`）。
- **从 AgentTask 回填的字段**：`task_id`、`session_id`。
- **调用时动态生成的字段**：`draft_id`（每次新值）、`created_at`（调用时刻时间戳）。
- 测试中使用固定 fixture `AgentTask` + fake/真实 `ContextPack`。

### 与 3-8-real-model-harness-integration 的关系（重要边界说明）

- 本 Story 完成的 `EvaluatorAgentFakeHarness` 是"无模型密钥时的默认路径"。真实模型接入属于 `3-8-real-model-harness-integration`，那时才需要依赖 `6-5-skill-content-backend-feedback-v1` 提供的真实 `prompt_template` 和 `output_schema`。
- **本 Story 不依赖、也不应该依赖 6-5**；6-5 是否已完成不影响本 Story 的开发和验收。

### 测试方式

- 使用标准库 `unittest`。
- 关键测试断言：
  1. `output_type == "feedback"`，`agent_id == "EvaluatorAgent"`。
  2. `content` 含 `question_id`/`coverage_id`/`score`/`evidence_based_comments`/`weak_points`/`improvement_suggestions` 六个字段，`evidence_based_comments`、`improvement_suggestions` 长度 >= 1。
  3. `evidence_based_comments` 中每条文本包含对应 `source_refs` 引用标识（字符串包含检查即可）。
  4. `audit_summary` 与所有点评文本不包含"首先/然后/我认为/我的推理是"等疑似思维链措辞（简单黑名单字符串检查）。
  5. 禁用字段递归扫描：不含 `next_state`/`state_change`/`transition`/`commit_intent`/`event_type`，也不含自定义的"考点状态迁移"字段。
  6. `confidence` 属于 `{"high","medium","low"}`，值为 `"medium"`。
  7. `task_id`/`session_id` 一致性、`draft_id` 唯一性、`created_at` 合法性（同 3-1/3-2 模式）。
- **禁止引入新依赖**：标准库 `uuid`、`datetime`、`unittest`。

### Project Structure Notes（项目结构说明）

```text
superinterviewer/
  agents/
    harness.py             <- AgentHarness 抽象接口（与 3-1/3-2 共享）
    fake_provider.py        <- 与 3-1/3-2 共享的 fake 模式判定工具
    evaluator_agent.py        <- 本 Story 产出：EvaluatorAgentFakeHarness
```

依赖方向遵循 `agents -> contracts`，不得反向。

### References（来源引用）

- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md#3.2 Agent Architecture, 101-117行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md#5. 最终不变量, 251-258行 FA-INV-04、FA-INV-08]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#1.2 Agent Interface, 82-118行（EvaluatorAgent 输出边界表 112行）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#4.1 OpenAI Agents SDK 使用位置, 645-661行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/control-resolution-plan.md#5.4 Reviewer Requirement 表, 121-131行（feedback 阻塞条件 126行）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#1.4 AgentDraft schema, 110-136行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#2.2 AgentTask definition, 355-365行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md#EPIC 3 Agent Execution Layer, 72-100行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#L4 Agent Execution Layer 节点表, 54-66行 L4.A3]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#FORBIDDEN DEPENDENCIES, 150-159行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#MOCK STRATEGY MAP, 194行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#Parallel Candidates, 217-224行 P4]

## Dev Agent Record（开发代理记录）

### Agent Model Used

GPT-5 Codex

### Debug Log References

- 2026-07-05 14:16 预检 Verdict：`CONDITIONAL_GO`；P0：无；P1：无；P2：`PHASE-ISSUE-024`、`PHASE-ISSUE-025`、`fake_harness.py` 临时桩、`PHASE-ISSUE-001`。
- Conditional Preflight Triage：
  - `PHASE-ISSUE-024`：`IN_SCOPE_FOR_DEV`。本 Story 只产出 `AgentDraft(output_type=feedback)`，不进入 commit/runtime/storage 集成。
  - `PHASE-ISSUE-025`：`IN_SCOPE_FOR_DEV`。本 Story 负责保证顶层与 content 内 `source_refs` 非空，并禁止越权 import。
  - `fake_harness.py` 临时桩：`IN_SCOPE_FOR_DEV`。本 Story 不修改旧兼容桩，新增正式 `evaluator_agent.py`。
  - `PHASE-ISSUE-001`：`DEFERRED_NON_BLOCKING`。仅在后续 done registration 触发，本轮只推进到 review。
- 前置核对：`5-2-context-pack-builder`、`6-1-skill-loader-and-enforcement`、`0-4-agent-draft-schema`、`0-1-common-types-and-command-contracts`、`3-1-planner-agent-fake-harness`、`3-2-writer-agent-fake-harness` 在 Story / sprint / story-index 中均为 `done`，关键产物存在。
- Red phase：`python -B -m unittest tests.test_evaluator_agent_fake_harness -q` 初次失败，原因是 `superinterviewer.agents.evaluator_agent` 不存在。
- Green / regression：
  - `python -B -m unittest tests.test_evaluator_agent_fake_harness -q`，4/4 OK。
  - `python -B -m unittest tests.test_evaluator_agent_fake_harness tests.test_planner_agent_fake_harness tests.test_writer_agent_fake_harness tests.test_runtime_full_closed_loop tests.test_skill_loader tests.test_context_pack_builder -q`，34/34 OK。
  - `python -B -m unittest discover -s tests -p 'test_*.py' -q`，157/157 OK。
  - `python -B -m superinterviewer.contracts.validate`，`ok: true`。
  - `python C:\Users\Administrator\.codex\plugins\cache\sisyphuslabs\omo\4.12.1\skills\programming\scripts\python\check-no-excuse-rules.py superinterviewer\agents\evaluator_agent.py tests\test_evaluator_agent_fake_harness.py`，no violations。
  - LSP diagnostics：`superinterviewer/agents/evaluator_agent.py`、`tests/test_evaluator_agent_fake_harness.py` 均无 diagnostics。

### Completion Notes List

- 复用既有 `AgentHarness` 协议，新增 `EvaluatorAgentFakeHarness.run(task, context, skill)`，固定输出 `agent_id="EvaluatorAgent"`、`output_type="feedback"`、`confidence="medium"`。
- `content` 回填 `question_id`、`coverage_id`、后端/服务端软件工程占位评分、两条证据化点评、失分点、改进建议和 content 内 `source_refs`。
- 证据化点评每条都绑定当前回答 source ref ID；ContextPack 缺少题目/回答/考点引用时使用占位引用并写入 warnings。
- 补充边界：当只有 coverage 引用且其 `source_type=question` 时，不把 coverage 误当作当前题目引用。
- 实现递归禁用字段扫描和隐藏思维链标记扫描；测试覆盖无状态迁移字段、无 `next_state` / `commit_intent` / `event_type` 等流程字段。
- 静态 import 测试确认新增 agent 文件不 import `superinterviewer.storage`、`superinterviewer.tools`、`superinterviewer.runtime`。
- 本轮未修改台账；建议台账状态变更：`PHASE-ISSUE-024` 本 Story 作用面 `RESOLVED_PENDING_REVIEW`，台账全局保持 `TRANSFERRED`；`PHASE-ISSUE-025` 本 Story 作用面 `RESOLVED_PENDING_REVIEW`，台账全局保持 `TRANSFERRED`；`PHASE-ISSUE-001` 保持 `OPEN` 并等后续 done registration 处理。
- 2026-07-05 14:57 状态登记：采用复审报告 `_bmad-output/implementation-artifacts/audits/code-review/3-3-evaluator-agent-fake-harness-review-20260705-1446.md` 的 `PASS` / `Done Eligibility=YES` / `Allowed Status Transition=review -> done` 作为完成证据；代码提交 `fbde22870929dfb3b97b6ac1bed041349e7e6e52`；Story / sprint / story-index 已同步为 `done`；`PHASE-ISSUE-001` 保持 `OPEN`，`PHASE-ISSUE-024` / `PHASE-ISSUE-025` 保持 `TRANSFERRED`。

### File List

- `superinterviewer/agents/evaluator_agent.py`
- `tests/test_evaluator_agent_fake_harness.py`
- `_bmad-output/implementation-artifacts/stories/3-3-evaluator-agent-fake-harness.md`
- `_bmad-output/implementation-artifacts/sprint-status.yaml`

### Change Log

- 2026-07-05：实现 EvaluatorAgent fake harness，补 AC 2-10 单元测试与边界路径测试，完成 Conditional Preflight Triage 记录，并将 Story 状态推进到 `review`。
- 2026-07-05：完成 `review -> done` 状态登记，引用复审 PASS / Done Eligibility YES / Allowed Status Transition 证据，修复 `story-index.md` 中 3-3 状态投影滞后 P2。
