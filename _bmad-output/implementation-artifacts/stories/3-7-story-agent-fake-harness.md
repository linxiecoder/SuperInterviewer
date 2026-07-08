---
baseline_commit: f01139f18d0ffc5f8355241e2bb39057c447cdd8
---

# Story 3-7: StoryAgent fake harness（故事卡片草稿与合并建议，默认 unreviewed）

Status: done

## Story

作为 Agent Execution Layer（智能体执行层，EPIC 3）的开发者，
我想要实现 `StoryAgent` 的 fake harness（假执行壳）——即 `AgentHarness.run(task, context, skill)` 在无模型密钥（或强制 fake 模式）时，基于传入的 `AgentTask` 和 `ContextPack`（含来源会话、题号、已完成会话或报告候选、冲突状态、可沉淀故事候选）返回一个结构合法、字段齐备的 `AgentDraft`（`output_type=story_card`），
以便 Runtime、RuntimeValidationGate 和 EventStore 提交路径可以在不接入真实模型的前提下，先跑通"从 `completed` 会话或报告候选中提取素材 -> StoryAgent 生成故事卡片草稿与合并建议 -> ReviewerAgent 审查来源会话/题号/冲突状态/`unreviewed` 标记 -> Runtime 提交 `story_card_upserted`（自动内容默认 `unreviewed`）-> 用户确认后才提交 `story_card_confirmed` 进入可信视图"的完整闭环，验证 `StoryAgent` 输出边界（只允许输出未核对故事卡片草稿、合并建议，绝对不得写可信故事视图，产出默认必须是 `unreviewed`）。

本 Story **排在 3-1~3-5（PlannerAgent/WriterAgent/EvaluatorAgent/ConflictAgent/ReviewerAgent fake harness 全部跑通）之后**，按 `execution_graph.md` 第 66 行原文"Source EPIC 还包含 `ReportAgent` 和 `StoryAgent`。它们复用 L4 的同一执行壳与审查路径，不改变本图的基础层级；对应 Story 应排在 L4 基线跑通之后"。本 Story **不实现**真实模型调用，也**不依赖**任何 Skill 内容定义 Story（6-9 `story_card_v1` 的 prompt template）。fake harness 只需返回固定/半固定结构的 `AgentDraft`，字段值来自对 `ContextPack` 的浅层读取加上硬编码的故事卡片骨架，不涉及任何自然语言生成推理。

## Acceptance Criteria（验收标准）

1. **接口签名**：实现 `StoryAgentFakeHarness`，符合 `AgentHarness.run(task: AgentTask, context: ContextPack, skill: SkillContract) -> AgentDraft` 签名（`mvp_execution_design.md` 第 87-88 行），与 3-1~3-6 共享同一 `AgentHarness` 抽象接口，不重新实现该基类。
2. **output_type 固定为 story_card**：返回的 `AgentDraft.output_type` 必须固定为 `"story_card"`，`agent_id` 必须固定为 `"StoryAgent"`。
3. **绝不写可信故事视图**：`StoryAgentFakeHarness` 不得有任何副作用（不写 `story_library/cards/*.md` 文件，不修改任何持久化存储，不调用 `commit_domain_event`）；`StoryAgent` 允许输出："未核对故事卡片草稿、合并建议"；**禁止输出："写可信故事视图"**（`mvp_execution_design.md` 第 115 行 Agent 输出边界表）。可信故事视图的写入只能在用户显式确认后由 Runtime 提交 `story_card_confirmed` 事件时发生（`contraction.md` 第 574 行）。
4. **产出默认必须是 unreviewed**：`content.unreviewed` 字段（或等价的 `review_status` 字段）必须固定为 `true`/`"unreviewed"`，且不得存在任何路径可以让 fake harness 输出 `unreviewed=false` 或"已确认"状态——这个标记的翻转只能由用户确认后 Runtime 提交 `story_card_confirmed` 完成，Agent 绝对无权自行标记为已核对（`mvp_execution_design.md` 第 597 行"自动内容默认 `unreviewed`"；FR-28 验收标准"自动生成的故事卡片必须标记为 `unreviewed`"，`prd-rewritten-v2.1.md` 第 411 行）。
5. **禁止字段检查**：返回的 `AgentDraft` 顶层与 `content` 内部递归扫描，均不得出现 `next_state`、`state_change`、`transition`、`commit_intent`、`event_type`。
6. **来源会话与题号必须齐备**：`content.source_session_id`、`content.source_question_ids[]` 必须非空（`story_card` 场景阻塞条件之一是"无来源会话和题号"，`contraction.md` 第 532 行、`control-resolution-plan.md` 第 130 行）；fake harness 必须从 `ContextPack` 中读取真实来源会话 ID 和题号，若不可得则使用占位值并在 `warnings` 中声明。
7. **冲突状态必须体现"已处理"前提**：`content.conflict_status` 字段必须标注为"无冲突"或"已处理"（因为 `story_card` 场景阻塞条件之一是"事实冲突未处理"，`contraction.md` 第 532 行；FR-27 验收标准"冲突解决前不允许生成故事卡片"，`prd-rewritten-v2.1.md` 第 404 行）；fake harness 不得输出任何"冲突未处理"状态的故事卡片草稿。
8. **合并建议字段**：`content.merge_suggestion` 字段必须存在（可以是 `null` 表示"新建卡片，无需合并"，或结构化建议对象，包含 `existing_card_id`（若建议合并到已有卡片）、`merge_reason`）；呼应 FR-28"如果新素材和已有故事卡片主题重合但内容更完整，系统合并更新已有卡片"（`prd-rewritten-v2.1.md` 第 413 行）。fake harness 场景下可固定输出 `merge_suggestion=null`（新建卡片路径）作为默认硬编码分支，但必须保留字段结构以便真实模型接入时可返回合并建议。
9. **故事卡片正文字段齐备**：`content` 必须包含 `project_context`（项目背景，可为占位文本）、`theme`（故事主题）、`primary_coverage_id`（主考点，可为占位 ID）、`secondary_coverage_ids[]`（次要考点，可为空列表但字段必须存在）；呼应 FR-29"故事卡片可以绑定一个主考点，并附带多个次要考点"（`prd-rewritten-v2.1.md` 第 423 行）。
10. **禁止主动出题或评分引用**：`content` 中不得包含任何"用于出题"或"用于评分"的意图字段，呼应"story card（故事卡片）不能用于主动出题或评分；故事库只用于复习、沉淀、来源追溯和事实冲突检测"（`prd-rewritten-v2.1.md` 第 111 行）。fake harness 场景下天然满足（因为只生成故事卡片草稿，不涉及出题/评分逻辑），但需在测试中显式断言不存在此类字段。
11. **confidence 与 audit_summary**：`confidence` 固定为 `"medium"`（fake harness 场景），`audit_summary` 声明"此为 fake harness 固定输出，未调用真实模型生成故事卡片"，且不得包含隐藏思维链。
12. **无 storage/tools/runtime import**：本 Story 新增代码不得 `import` `superinterviewer/storage/`、`superinterviewer/tools/`、`superinterviewer/runtime/` 的实现模块。
13. **单元测试覆盖**：至少覆盖 AC 2-12 的断言，使用固定 fixture `AgentTask` + fake `ContextPack` 驱动。

## Tasks / Subtasks（任务/子任务）

- [x] Task 1：确认/复用 `AgentHarness` 抽象接口（AC 1）
  - [x] 1.1 复用 3-1~3-6 已落地的 `superinterviewer/agents/harness.py`，不重新定义
- [x] Task 2：实现 `StoryAgentFakeHarness`（AC 2, 4, 6-11）
  - [x] 2.1 新建 `superinterviewer/agents/story_agent.py`
  - [x] 2.2 从 `context` 读取来源会话 ID、题号、项目相关回答片段，组装 `source_session_id`/`source_question_ids[]`/`project_context`
  - [x] 2.3 硬编码 `content.unreviewed = true`（或等价字段），在代码层面确保没有任何分支能翻转此值
  - [x] 2.4 硬编码故事主题模板池、`primary_coverage_id`/`secondary_coverage_ids[]` 从 `context` 读取或占位
  - [x] 2.5 固定 `merge_suggestion = null`（默认新建卡片分支）
  - [x] 2.6 固定 `conflict_status = "resolved_or_none"`（标注为无冲突/已处理）
  - [x] 2.7 组装 `source_refs`，强制引用来源会话/题号
  - [x] 2.8 回填 `task_id`/`session_id`/`draft_id`/`created_at`
- [x] Task 3：禁止字段与可信视图写入防御性扫描（AC 3, 5, 10）
  - [x] 3.1 递归键扫描确认无禁用字段
  - [x] 3.2 确认实现中不存在任何文件写入、`commit_domain_event` 调用或"出题/评分意图"字段
- [x] Task 4：静态 import 检查（AC 12）
- [x] Task 5：编写单元测试（AC 13）
  - [x] 5.1 断言 `content.unreviewed` 恒为 `true`，且遍历代码路径确认无分支可输出 `false`
  - [x] 5.2 断言来源会话/题号非空
  - [x] 5.3 断言冲突状态标注为已处理/无冲突
  - [x] 5.4 断言无禁用字段、无写入副作用（用 mock/spy 断言未调用任何写入接口）
  - [x] 5.5 断言不存在"用于出题"或"用于评分"意图字段

## Dev Notes（开发说明）

### 实现边界（Control Boundary: EXECUTION）

- 本 Story 属于 **EPIC 3 Agent Execution Layer**，Control Boundary 固定为 **EXECUTION（执行）**。`StoryAgentFakeHarness` 只返回 `AgentDraft`，不写 `story_library/cards/*.md`（那是 Runtime 在审查通过后的职责，`mvp_execution_design.md` 第 629 行"`story_library/cards/*.md` | Runtime | 自动生成默认 `unreviewed`"），不提交 `story_card_upserted`/`story_card_confirmed` 事件，不决定任何流程。
- `StoryAgent` 允许输出：未核对故事卡片草稿、合并建议；**禁止输出：写可信故事视图**（`mvp_execution_design.md` 第 115 行 Agent 输出边界表）。这是本 Story 最核心的边界约束，必须在实现和测试中反复验证——不仅"不写文件"，还要保证输出内容本身的 `unreviewed` 标记不可被翻转。
- **本 Story 排在 3-1~3-5 之后**：复用同一 fake harness 骨架（`AgentHarness` 抽象接口）与审查路径，不重新实现 `AgentHarness` 基类或 Reviewer 判定逻辑（`execution_graph.md` 第 66 行；`epics_v2-1.md` 第 72-100 行 EPIC 3 边界）。本 Story 与 `3-6-report-agent-fake-harness` 同属"排在 L4 基线之后"的一组，两者可并行开发（互不依赖彼此的实现）。
- 本 Story只搭建 **fake harness 骨架**：无模型密钥时的固定/半固定返回值路径。真实模型调用属于 `3-8-real-model-harness-integration`，不在本 Story 范围。

### 契约不变量（必须遵守）

- **FA-INV-04**（`final-architecture-v1.md` 第 254 行）：Agent Layer 只拥有 EXECUTION（执行）。
- **FA-INV-08**（`final-architecture-v1.md` 第 258 行）：任何框架输出必须先降级为 `AgentDraft`、`ToolResult` 或 `ReviewResult`，再经 Runtime 决策。
- `AgentDraft` 禁止字段清单（`contraction.md` 第 128-136 行）：`next_state`、`state_change`、`transition`、`commit_intent`、`event_type`。
- `story_card_upserted` 事件契约（`contraction.md` 第 573 行）：`card_id`、`candidate_id`、`unreviewed=true`、`draft_id`、`review_id`；状态效果为"写入或合并故事卡片，自动内容默认 `unreviewed`"——这是 Runtime 提交事件后的效果，`StoryAgent` 只产出草稿内容，不产出 `card_id`（由 Runtime 在提交时生成）。
- `story_card_confirmed` 事件契约（`contraction.md` 第 574 行）：只能由"用户确认" -> Runtime 触发，`StoryAgent` 绝无权限触碰这条路径。
- Reviewer 阻塞条件（`control-resolution-plan.md` 第 130 行）：`story_card` 类型阻塞条件为"未标记 `unreviewed`、无来源会话和题号、事实冲突未处理"——fake harness 的固定输出设计必须从源头规避这三类阻塞条件。
- FR-27/FR-28 验收标准（`prd-rewritten-v2.1.md` 第 396-416 行）：冲突解决前不允许生成故事卡片；自动生成的故事卡片必须标记为 `unreviewed`；用户编辑确认后才进入可信故事视图。
- "story card（故事卡片）不能用于主动出题或评分"（`prd-rewritten-v2.1.md` 第 111 行）。

### 可修改/新增文件位置

- `superinterviewer/agents/story_agent.py`（新增）——`StoryAgentFakeHarness` 实现。
- 复用 `superinterviewer/agents/harness.py`；沿用 3-1~3-6 各 Agent 文件内直接实现固定 fake 输出的范式，不依赖额外共享 fake provider 文件。
- 不得新增或修改 `superinterviewer/storage/`、`superinterviewer/tools/`、`superinterviewer/runtime/` 下的实现文件。

### 不得越过的控制边界

- **不得**实现"写可信故事视图"的任何形式的逻辑（不得写 `story_library/cards/*.md` 或任何持久化存储）——可信视图写入只能由 Runtime 在用户确认后完成。
- **不得**输出任何可以让 `unreviewed` 标记翻转为 `false`/已核对的分支或字段——这是本 Story 唯一没有任何例外的硬约束。
- **不得**实现 `story_card_upserted`/`story_card_confirmed` 事件的生成或提交逻辑（那是 Runtime/EPIC 1、EPIC 2 职责）。
- **不得**实现"只允许从 `completed` 会话或报告候选中提取"的前置拒绝判定（那是 Runtime/`ContextPackBuilder` 职责，Story 5-2）——本 Story 假设收到的 `ContextPack` 已经是合法前置条件下构建的。
- **不得**依赖 6-9（`story_card_v1` Skill 内容定义）的 prompt template——仅在 `skill.skill_id` 字段层面做接口兼容。
- **不得** `import` `superinterviewer/storage/`、`superinterviewer/tools/`、`superinterviewer/runtime/` 的任何实现模块。

### 依赖前置

- 硬依赖：`5-2-context-pack-builder`（提供 `task_type="story_card"` 场景下的最小上下文，5-2 AC 5 已规定"完成会话或报告候选、来源会话 ID、题号、冲突状态"以及"自动生成的故事卡片默认应为 `unreviewed`"标记信息的传递，本 Story 的 `StoryAgentFakeHarness` 消费这一上下文）。
- 硬依赖：`6-1-skill-loader-and-enforcement`（提供 `SkillContract` 框架结构，`skill.skill_id` 字段可读）。
- 排序依赖：本 Story 排在 `3-1`、`3-2`、`3-3`、`3-4`、`3-5`（PlannerAgent/WriterAgent/EvaluatorAgent/ConflictAgent/ReviewerAgent fake harness）全部完成之后，复用其已经建立的 `AgentHarness` 抽象接口和审查路径骨架，不重新实现。
- 与 `3-6-report-agent-fake-harness` 平行关系：两者都排在 L4 基线之后，互不阻塞，可并行开发。
- **不依赖**：`6-9-skill-content-story-card-v1`（真实 Skill 内容）——该依赖只在切换为真实模型调用时才需要（见 `3-8-real-model-harness-integration`）。

### fake/stub/real runtime 策略

- **本 Story 只做 fake provider**，不接入真实 OpenAI Agents SDK。`StoryAgentFakeHarness.run()` 是一个纯函数：给定 `task` + `context` + `skill`，返回确定或半确定的 `AgentDraft`，不发起任何网络请求，不产生任何文件系统副作用。
- **硬编码返回值字段**：`agent_id = "StoryAgent"`、`output_type = "story_card"`、`schema_version = "agent_draft.v1"`、`content.unreviewed = true`（恒定，不可翻转）、`content.merge_suggestion = null`（默认新建卡片分支）、`content.conflict_status = "resolved_or_none"`、`confidence = "medium"`。
- **从 ContextPack 读取的动态值**：来源会话 ID、题号、项目背景片段、主/次考点 ID（若 `ContextPack` 提供）。
- **从 AgentTask 回填的字段**：`task_id`、`session_id`。
- **调用时动态生成的字段**：`draft_id`、`created_at`。

### 与 3-8-real-model-harness-integration 的关系（重要边界说明）

- 本 Story 完成的 `StoryAgentFakeHarness` 是"无模型密钥时的默认路径"。真实模型接入属于 `3-8-real-model-harness-integration`，那时才需要依赖 `6-9-skill-content-story-card-v1` 提供的真实 `prompt_template` 和 `output_schema`（注意：`story_card_v1` 不在 `3-8` 的四个硬性前置 Skill 之列，属于可在对应 Agent Story 之前补齐的 3 个 Skill 之一，`epics_v2-1.md` 第 572 行）。
- **本 Story 不依赖、也不应该依赖 6-9**；6-9 是否已完成不影响本 Story 的开发和验收。

### 测试方式

- 使用标准库 `unittest`。
- 关键测试断言：
  1. `output_type == "story_card"`，`agent_id == "StoryAgent"`。
  2. `content.unreviewed == True`（或等价字段值），且代码审查/静态分析确认无任何路径能输出相反值。
  3. `source_session_id`/`source_question_ids[]` 非空。
  4. `conflict_status` 标注为已处理/无冲突。
  5. `merge_suggestion` 字段存在（值为 `null` 或结构化对象）。
  6. 递归扫描确认无 `next_state`/`state_change`/`transition`/`commit_intent`/`event_type`。
  7. 断言实现中未调用任何 `commit_domain_event`/文件写入接口（用 mock/spy 或代码静态检查）。
  8. 断言不存在"用于出题"或"用于评分"意图字段。
  9. `task_id`/`session_id` 一致性、`draft_id` 唯一性、`created_at` 合法性。
- **禁止引入新依赖**：标准库 `uuid`、`datetime`、`unittest`。

### Project Structure Notes（项目结构说明）

```text
superinterviewer/
  agents/
    harness.py            <- 复用 3-1~3-6 已落地的 AgentHarness 抽象接口
    story_agent.py           <- 本 Story 产出：StoryAgentFakeHarness
```

依赖方向遵循 `agents -> contracts`，不得反向。

### References（来源引用）

- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md#3.2 Agent Architecture, 101-117行（StoryAgent 输出边界：未核对故事卡片草稿、合并建议；不写可信故事视图）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md#5. 最终不变量, 247-260行 FA-INV-04、FA-INV-08]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#1.2 Agent Interface, 106-118行（StoryAgent 输出边界表 115行：禁止输出"写可信故事视图"）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#3.2 沉淀故事卡片子流程, 592-598行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#3.3 写权限表, 629行（story_library/cards/*.md 只能由 Runtime 写入）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#1.4 AgentDraft schema, 110-136行（禁用字段表）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#5. EVENT CONTRACT MATRIX, 573-574行（story_card_upserted / story_card_confirmed 事件契约）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md#EPIC 3 Agent Execution Layer, 72-100行（EPIC 3 Agent Execution Layer 边界）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#L4 Agent Execution Layer 节点表, 54-66行（第 66 行排序说明）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/control-resolution-plan.md#5.4 Reviewer Requirement 表, 121-131行（story_card 行 130 行：阻塞条件"未标记 unreviewed、无来源会话和题号、事实冲突未处理"）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/prd-rewritten-v2.1.md#FR-27~FR-29 故事库沉淀与查看, 396-427行]
- [Source: _bmad-output/implementation-artifacts/stories/5-2-context-pack-builder.md（story_card task_type 前置状态校验职责边界）]
- [Source: _bmad-output/implementation-artifacts/stories/6-3-skill-content-coverage-plan-v1.md（与 3-8 关系的权威依据参考模式）]

## Dev Agent Record（开发代理记录）

### Agent Model Used

GPT-5 Codex

### Debug Log References

- Skill 执行：已读取并执行 `bmad-dev-story`；Python 代码修改同时遵守 `omo:programming`，先读 Python reference，再按 red -> green -> verification 执行。
- Conditional Preflight Triage：`Verdict=CONDITIONAL_GO`；P0 无；P1 两项（`fake_provider.py` 陈旧引用、`epics_v2-1.md:66` 错引）均归类 `IN_SCOPE_FOR_DEV`；P2 中 `fake_harness.py` story_card 桩形状陷阱、无独立 story_card content schema 归类 `IN_SCOPE_FOR_DEV`，`PHASE-ISSUE-001`、`PHASE-ISSUE-016`、`PHASE-ISSUE-024`、`PHASE-ISSUE-025`、`PHASE-ISSUE-029` 归类 `DEFERRED_NON_BLOCKING` 或范围外非阻断。
- Story Issue IDs：直接归属 `3-7-story-agent-fake-harness` 的台账 Issue 无；相关/跨门禁 Issue 为 `PHASE-ISSUE-001`、`PHASE-ISSUE-016`、`PHASE-ISSUE-024`、`PHASE-ISSUE-025`、`PHASE-ISSUE-029`。
- Preflight Closure Task：未创建也未依赖 `fake_provider.py`；未复制 `fake_harness.py` 的 `{"story_card": "fake_story_card"}` 临时桩形状；实现输出固定 `unreviewed=true` / `review_status="unreviewed"`、`conflict_status="resolved_or_none"`、`merge_suggestion=null`、来源会话/题号与 `source_refs` 非空。
- Preflight Closure Task：开发阶段未改 `epics_v2-1.md:66` 错引；状态登记阶段已将 Story 正文/References 的排序来源切到 `execution_graph.md:66`，排序事实不变。
- Red test：`python -m unittest tests.test_story_agent_fake_harness -q` 首次失败，原因为 `ModuleNotFoundError: No module named 'superinterviewer.agents.story_agent'`，符合先测后实现预期。
- Green/verification：见 Completion Notes 与 File List。

### Completion Notes List

- 新增 `StoryAgentFakeHarness`，复用 `AgentHarness` 签名，输出 `AgentDraft(output_type="story_card")`，`agent_id="StoryAgent"`，`confidence="medium"`，并回填 `task_id`、`session_id`、`draft_id`、`created_at`。
- `content` 固定保持未核对状态：`unreviewed=true`、`review_status="unreviewed"`；无任何分支输出 `unreviewed=false` 或已确认状态。
- 从 `ContextPack` 聚合来源会话、题号、项目背景、考点 ID 与 `source_refs`；缺来源时使用 `session_placeholder` / `question_placeholder` 并写入 warnings。
- 保持 EXECUTION 边界：不写 `story_library/cards/*.md`，不调用 `commit_domain_event`，不 import `superinterviewer.runtime` / `superinterviewer.storage` / `superinterviewer.tools`。
- Issue Handling Summary：P1-1、P2-1、P2-2 已由实现与测试闭环，建议标记 `RESOLVED_PENDING_REVIEW`；P1-2 已在 Dev Agent Record 中记录正确来源，建议评审确认；`PHASE-ISSUE-001` 保持 `OPEN` 到 done registration；`PHASE-ISSUE-016` defer 到 `6-9` / `3-8` 真实模型切换；`PHASE-ISSUE-024` / `PHASE-ISSUE-025` 保持 `RESOLVED`；`PHASE-ISSUE-029` defer 到 runtime/fake-harness UI polish follow-up。
- Suggested Ledger Status Changes：本次未直接修改台账。建议后续 done registration 追加 3-7 证据到 `PHASE-ISSUE-001`（采用 review `PASS` / `Done Eligibility=YES` / `Allowed Status Transition=review -> done`）、`PHASE-ISSUE-024`（3-7 不碰 runtime/storage/tools）、`PHASE-ISSUE-025`（story_card 顶层与 content `source_refs` 非空），其余 Issue 状态不变。
- 状态登记：2026-07-07 20:29 依据复审 `PASS` / `Done Eligibility=YES` / `Allowed Status Transition=review -> done` 完成 `review -> done`；代码提交 `94d6e38bf77018deb7433985250f86fdae528d5a`。本次登记清理 P2-1 的主动引用文本与排序错引，并同步 P2-2 `story-index.md` 状态。
- 验证命令：`python -m unittest tests.test_story_agent_fake_harness -q` 3/3 OK；`python -m unittest tests.test_planner_agent_fake_harness tests.test_writer_agent_fake_harness tests.test_evaluator_agent_fake_harness tests.test_conflict_agent_fake_harness tests.test_reviewer_agent_fake_harness tests.test_report_agent_fake_harness tests.test_story_agent_fake_harness -q` 33/33 OK；`python -m superinterviewer.contracts.validate` `ok=true`；`python -m unittest discover -s tests -p "test_*.py"` 236/236 OK；LSP diagnostics 新增代码与测试均无诊断；`git diff --check` 退出码 0，仅 CRLF 提示。

### File List

- `superinterviewer/agents/story_agent.py`
- `tests/test_story_agent_fake_harness.py`
- `_bmad-output/implementation-artifacts/stories/3-7-story-agent-fake-harness.md`
- `_bmad-output/implementation-artifacts/sprint-status.yaml`

### Change Log

- 2026-07-07：实现 `StoryAgentFakeHarness` fake harness 与对应单元测试，完成 3-7 preflight `CONDITIONAL_GO` 范围内 closure，状态更新为 `review`。
- 2026-07-07：完成状态登记，Story 状态由 `review` 更新为 `done`；同步清理复审 P2-1 文本瑕疵。
