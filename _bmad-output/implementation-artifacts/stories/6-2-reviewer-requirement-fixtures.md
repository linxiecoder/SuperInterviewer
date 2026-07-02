# Story 6-2: ReviewerRequirement 声明与各输出类型阻塞条件 fixture

Status: ready-for-dev

## Story

作为 ReviewerAgent（审查智能体）和 Runtime 的开发者，
我希望 `SkillContract` 内嵌的 `ReviewerRequirement`（审查要求）结构能被明确声明并可编程读取，并为 `question`、`feedback`、`conflict`、`next_actions`、`report`、`story_card`、`tool_result` 七类 `output_type`（输出类型）各准备至少一组"应通过"和一组"应被阻塞"的 fixture，
以便 EPIC 3 的 `ReviewerHarness`（审查执行壳）在真实审查逻辑接入之前，先用这些 fixture 驱动 fake/stub 审查，验证 `accepted / retryable_error / blocking_error` 三态判定路径是否正确，而不必等待每个具体 Skill 内容 Story 全部完成。

本 Story 只搭建 `ReviewerRequirement` 的**结构声明与阻塞条件 fixture 框架**，不实现真正的审查推理逻辑（真正的审查推理属于 EPIC 3 `3-5-reviewer-agent-fake-harness` 及后续真实模型接入），也不定义任何具体内置 Skill 的业务 prompt 内容。

## Acceptance Criteria

1. 提供 `ReviewerRequirement` 数据结构（复用 0-6-skill-contract-schema 与 0-7-review-result-schema 已定义的字段，不重新定义 `ReviewResult` 本身），字段至少包含：`output_type`、`requires_reviewer: bool`、`blocking_conditions: list[str]`。
2. 对 `contraction.md` §4.3 与 `control-resolution-plan.md` §5.4 中列出的 7 类 `output_type` 的阻塞条件逐一固化为可加载的声明数据（非硬编码在业务逻辑里，而是数据/fixture 形式）：
   - `question`：无考点归属、无出题理由、主动引用故事库。
   - `feedback`：无证据引用、岗位范围外评分、保存隐藏思维链。
   - `conflict`：无冲突证据、处理选项无影响说明、绕过 `blocking_issue`。
   - `next_actions`：与当前 `lifecycle_state` 不匹配。
   - `report`：存在未解决事实冲突、无来源追溯、样本不足未标记。
   - `story_card`：未标记 `unreviewed`、无来源会话和题号、事实冲突未处理。
   - `tool_result`：条件需要——影响 state、包含隐私正文、缺少 `source_refs`。
3. 提供 `ReviewerRequirementRegistry.get(output_type: str) -> ReviewerRequirement`，未知 `output_type` 时抛出明确错误（不得返回空/None 静默通过）。
4. 为每个 `output_type` 至少提供 1 个"应判定为可通过（accepted 候选）"的 `ValidatedDraft`/`ReviewContext` fixture 和 1 个"应判定为阻塞（blocking_error 候选）"的 fixture，触发该 output_type 对应阻塞条件之一。
5. 所有 fixture 内容为结构占位性质：使用与 6-3/6-4/6-5/6-6/6-7/6-8/6-9 不冲突的占位业务文本（如占位简历片段、占位问题文本），不得依赖尚未定义的具体内置 Skill prompt 或 payload 结构细节。
6. 本 Story 产出的声明数据和 fixture 不得执行任何审查推理、不得调用模型、不得写 `events.jsonl`/`state.json`、不得保存真实用户事实。
7. 单元测试验证：给定 fixture，`ReviewerRequirementRegistry` 能正确返回对应 `output_type` 的 `blocking_conditions` 列表，且列表内容与 AC 2 逐字段核对一致。
8. `superinterviewer/skills/` 下与本 Story 相关的代码不 import `storage/`、`tools/`、`runtime/` 实现模块。

## Tasks / Subtasks

- [ ] Task 1：定义 `ReviewerRequirement` 数据结构与 `ReviewerRequirementRegistry`（对应 AC 1、3）
  - [ ] 1.1 在 `superinterviewer/skills/reviewer_requirement.py` 中定义结构（复用 0-6/0-7 类型，不重复定义 `ReviewResult`）。
  - [ ] 1.2 实现 `get(output_type)`，未知类型抛 `UnknownOutputTypeError`。
- [ ] Task 2：固化 7 类 `output_type` 的阻塞条件声明数据（对应 AC 2）
  - [ ] 2.1 在 `superinterviewer/skills/fixtures/reviewer_requirements/*.json` 中逐一落地（`question.json`、`feedback.json`、`conflict.json`、`next_actions.json`、`report.json`、`story_card.json`、`tool_result.json`）。
  - [ ] 2.2 每个文件字段与 `contraction.md` §4.3 原文逐字核对，禁止意译或合并阻塞条件。
- [ ] Task 3：为每类 output_type 准备成功/阻塞 fixture 对（对应 AC 4、5）
  - [ ] 3.1 `fixtures/reviewer_requirements/cases/question_pass.json` / `question_block_no_coverage.json`（示例：无 `coverage_id` 归属）。
  - [ ] 3.2 `feedback_pass.json` / `feedback_block_no_evidence.json`。
  - [ ] 3.3 `conflict_pass.json` / `conflict_block_no_evidence.json`。
  - [ ] 3.4 `next_actions_pass.json` / `next_actions_block_state_mismatch.json`。
  - [ ] 3.5 `report_pass.json` / `report_block_unresolved_conflict.json`。
  - [ ] 3.6 `story_card_pass.json` / `story_card_block_missing_unreviewed_flag.json`。
  - [ ] 3.7 `tool_result_pass.json` / `tool_result_block_missing_source_refs.json`。
- [ ] Task 4：单元测试覆盖 AC 3、4、7；确认无越权 import（AC 8）。
- [ ] Task 5：在 Dev Notes 中明确记录：本 Story 提供的是"阻塞条件的结构声明与 fixture"，实际审查决策逻辑（如何判断"无出题理由"）由 EPIC 3 ReviewerAgent 及后续真实模型 Story 实现，避免越权定义审查算法。

## Dev Notes

### 实现边界（POLICY_LAYER）

- 与 6-1 同属 EPIC 6 Skill System，Control Boundary 为 **POLICY_LAYER（策略层）**。本 Story 只声明"什么条件应该被阻塞"，不实现"如何判断是否触发该条件"的推理逻辑——判断逻辑属于 `ReviewerAgent`（EPIC 3，`3-5-reviewer-agent-fake-harness` 及后续真实模型接入）。
- 明确区分：`ReviewerRequirement` 是**契约声明**（数据），`ReviewResult`（含 `decision`、`policy_checks`）是**审查产出**（EPIC 3 的产物）。本 Story 不产出 `ReviewResult`，只产出可供 ReviewerAgent/测试消费的声明数据与 fixture。

### 契约不变量（必须遵守）

- `control-resolution-plan.md` 第 121-131 行（5.4 Reviewer Requirement 表）与 `contraction.md` 第 523-533 行（4.3 reviewer requirement）内容必须逐字段一致地固化，不得合并、增删或改写阻塞条件的语义。
- `contraction.md` 第 148-159 行（1.5 ReviewResult schema）：`decision` 只能是 `accepted`/`retryable_error`/`blocking_error`，`policy_checks` 必须覆盖 `schema_valid`、`source_refs_valid`、`privacy_valid`、`state_valid`、`domain_scope_valid`、`no_hidden_chain_of_thought` 六项；本 Story 的 fixture 设计必须能对应触发这六类 policy_checks 中的具体项（例如 `feedback` 的"保存隐藏思维链"阻塞条件对应 `no_hidden_chain_of_thought=false`）。
- `contraction.md` 第 415-422 行（2.6 ReviewContext definition）：`ReviewContext` 包含 `validated_draft`、`context_pack`、`skill_contract`、`policy_checks`；本 Story 的成功/阻塞 fixture 应以贴近 `ReviewContext` 结构的形式组织，便于 EPIC 3 直接复用。
- FA-INV-07（`final-architecture-v1.md` 第 257 行）：Policy 由 Runtime 强制执行，ReviewerAgent 只返回审查结果——本 Story 的声明数据是 Runtime/ReviewerAgent 共同依赖的策略输入，不是执行体。

### 可修改/新增文件位置

- `superinterviewer/skills/reviewer_requirement.py` —— `ReviewerRequirement` 结构与 `ReviewerRequirementRegistry`。
- `superinterviewer/skills/fixtures/reviewer_requirements/*.json` —— 7 类 output_type 的阻塞条件声明数据。
- `superinterviewer/skills/fixtures/reviewer_requirements/cases/*.json` —— 14 个（7 对）成功/阻塞 fixture。
- 不得修改 `contracts/review_result.schema.json`（属于 0-7 所有）或 `contracts/skill_contract.schema.json`（属于 0-6 所有）。

### 不得越过的控制边界

- 不保存用户事实：fixture 全部使用占位文本（如"占位简历片段：曾负责某分布式缓存模块"），不得放入任何真实简历/回答/故事库正文。
- 不执行工具：不引入 `ToolRequest`/`ToolRouter` 调用。
- 不替代 Agent：不实现问题生成、点评生成等推理逻辑。
- 不替代 Reviewer：本 Story 不产出 `ReviewResult.decision`，只产出被 Reviewer 消费的声明与测试数据。

### 依赖前置

- 硬依赖：`0-6-skill-contract-schema`（提供 `SkillContract.reviewer_requirement` 字段结构）与 `0-7-review-result-schema`（提供 `ReviewResult`、`ReviewContext`、`policy_checks` 结构）必须先完成。
- 建议顺序依赖：`6-1-skill-loader-and-enforcement` 提供的加载机制可被本 Story 复用（例如通过 `SkillLoader` 拿到 `SkillContract.reviewer_requirement` 字段），但本 Story 的核心交付物（阻塞条件 fixture）本身不强制要求 6-1 的代码已经落地，两者可并行开发，最终集成时对齐接口。
- 本 Story 完成后被依赖：EPIC 3 `3-5-reviewer-agent-fake-harness` 及后续 ReviewerAgent 真实模型接入均需要消费本 Story 产出的阻塞条件声明与 fixture 来驱动测试。

### fake/stub 策略

- 全程使用本地 fixture 驱动，不依赖模型调用。
- fixture 中的问题文本、回答文本、故事片段均为占位内容，且刻意与 6-3/6-4 等 Skill 内容 Story 中给出的示例区分（避免复制真实业务 fixture，造成误用）。

### 测试方式

- Python 单元测试（pytest）：加载每个 `output_type` 的声明数据，核对字段与阻塞条件文本；加载每对成功/阻塞 fixture，验证其结构能被正确解析且能标识出触发的阻塞条件字段。
- 不需要真实模型调用或网络请求。

### Project Structure Notes

- 本 Story 与 6-1 同属 `superinterviewer/skills/` 目录但职责分离：6-1 负责契约加载与结构强制校验（version/schema/allowed_agents/output_schema），6-2 负责审查要求的声明与阻塞条件 fixture。两者可并行开发，接口上通过 `SkillContract.reviewer_requirement` 字段对接。

### References

- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/control-resolution-plan.md` 第 121-131 行（5.4 Reviewer Requirement 表，含 question 阻塞条件："无考点归属、无出题理由、主动引用故事库"）。
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md` 第 138-160 行（1.5 ReviewResult schema）、第 412-422 行（2.6 ReviewContext definition）、第 523-533 行（4.3 reviewer requirement 表）。
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md` 第 255-260 行（FA-INV-07、FA-INV-08）。
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md` 第 162-191 行（EPIC 6 完整定义，第 179 行明确要求 `review_contract_v1` 能声明 question/feedback/conflict/next_actions/report/story_card 的阻塞条件）。
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md` 第 44-52 行（L3.S3 `ReviewerRequirement` 节点定义）。

## Dev Agent Record

### Context Reference

- 待开发阶段填写（本 Story 由 create-story 批量生成，尚未进入 dev-story 阶段）。

### Agent Model Used

- 待填写。

### Debug Log

- 待填写。

### Completion Notes

- 待填写。

### File List

- 待填写。
