---
baseline_commit: 0bddce4e3f55f222ce14ecfebcf584bf188dd587
---

# Story 3-2: WriterAgent fake harness（问题/追问/参考回答草稿）

Status: done

## Story

作为 Agent Execution Layer（智能体执行层，EPIC 3）的开发者，
我想要实现 `WriterAgent` 的 fake harness（假执行壳）——即 `AgentHarness.run(task, context, skill)` 在无模型密钥（或强制 fake 模式）时，基于传入的 `AgentTask` 和 `ContextPack` 返回一个结构合法、字段齐备的 `AgentDraft`（`output_type=question`，覆盖首题 `initial` 和追问 `follow_up` 两种模式），
以便 Runtime、RuntimeValidationGate 和 EventStore 提交路径可以在不接入真实模型的前提下，先跑通"生成第一题 -> Reviewer 审查 -> 提交 `question_created` 事件"以及"提交追问"的完整闭环，验证 `WriterAgent` 输出边界（只返回问题/追问/参考回答草稿，不写会话历史，不主动引用故事库）。

本 Story **不实现**真实模型调用，也**不依赖**任何 Skill 内容定义 Story（6-4 `question_generation_v1` 的 prompt template）。fake harness 只需返回固定/半固定结构的 `AgentDraft`，字段值来自对 `ContextPack` 的浅层读取加上硬编码的问题模板骨架，不涉及任何自然语言生成推理。

## Acceptance Criteria（验收标准）

1. **接口签名**：实现 `WriterAgentFakeHarness`，符合 `AgentHarness.run(task: AgentTask, context: ContextPack, skill: SkillContract) -> AgentDraft` 签名（`mvp_execution_design.md` 第 87-88 行），与 3-1 共享同一 `AgentHarness` 抽象接口。
2. **output_type 固定为 question**：返回的 `AgentDraft.output_type` 必须固定为 `"question"`，`agent_id` 必须固定为 `"WriterAgent"`。
3. **两种模式支持**：fake harness 必须能根据输入区分 `initial`（首题/新题）与 `follow_up`（追问）两种模式——判定依据可以是 `task` 或 `context` 中携带的模式标记字段（若上游契约尚未定义该字段名，Dev Agent 可在本 Story 内自行约定一个最小字段名如 `context.question_mode` 或从 `context` 是否携带"当前问题/当前回答"片段来推断，并在 Dev Agent Record 中记录约定），两种模式下输出结构保持一致（同一 output payload 结构）。
4. **单题约束**：`content.question_text` 每次调用只描述一个问题（fake harness 天然满足，因为只硬编码单条问题骨架，不拼接多题），呼应 FR-6"一次只推进一个问题"。
5. **考点归属**：`content.coverage_id` 必须非空，且优先从 `ContextPack` 中读取一个真实存在的考点 ID（若 `ContextPack` 携带考点列表）；若不可得，使用占位考点 ID 并在 `warnings` 中声明。绝不允许 `coverage_id` 为空字符串（呼应 6-2 中 `question` 阻塞条件"无考点归属"）。
6. **出题理由非空**：`content.rationale` 必须非空字符串，且不得是纯粹的空话模板（至少包含"fake harness 占位理由"字样的说明性文本，供人工/测试区分这是 fake 输出而非真实模型推理）。
7. **禁止引用故事库**：`content.source_refs` 中任一元素的 `source_type` 绝不能是 `"story_card"`；fake harness 硬编码的 `source_type` 候选集合固定为 `{"resume", "job", "answer"}`（`follow_up` 模式可用 `"answer"`），从源头保证不会产出故事库引用（呼应 FR-5 验收标准"不得主动引用故事库"与 6-2 阻塞条件"主动引用故事库"）。
8. **追问模式的额外约束**：当模式为 `follow_up` 时，返回的 `content.coverage_id` 必须与传入的"当前问题"考点 ID 一致（不得切换考点），且 `content.source_refs` 中应包含至少一条 `source_type="answer"` 的引用（回填自当前回答片段 ID，若不可得则占位并警告）。
9. **参考回答草稿可选**：`content.reference_answer_draft` 字段可以存在也可以省略；若存在必须是简短字符串，不得等价于完整参考答案正文（fake harness 场景下可以是固定占位短句）。
10. **禁止字段检查**：返回的 `AgentDraft` 顶层与 `content` 内部递归扫描，均不得出现 `next_state`、`state_change`、`transition`、`commit_intent`、`event_type`。
11. **不写会话历史**：`WriterAgentFakeHarness` 不得有任何副作用（不写文件、不修改传入参数、不调用 `commit_domain_event` 等），呼应 `WriterAgent` 输出边界"不写会话写入"（`mvp_execution_design.md` 第 111 行）。
12. **无 storage/tools/runtime import**：本 Story 新增代码不得 `import` `superinterviewer/storage/`、`superinterviewer/tools/`、`superinterviewer/runtime/` 的实现模块。
13. **单元测试覆盖**：至少覆盖 AC 2-11 的断言，分别用 `initial` 和 `follow_up` 两组 fixture 驱动。

## Tasks / Subtasks（任务/子任务）

- [x] Task 1：确认/复用 `AgentHarness` 抽象接口（AC 1）
  - [x] 1.1 若 3-1 已落地 `superinterviewer/agents/harness.py`，直接复用；否则本 Story 负责定义最小接口，供 3-1/3-3/3-4 复用
- [x] Task 2：实现 `WriterAgentFakeHarness`（AC 2-9, 11）
  - [x] 2.1 新建 `superinterviewer/agents/writer_agent.py`
  - [x] 2.2 实现模式判定逻辑：读取 `context`（或 `task`）中的模式标记，区分 `initial`/`follow_up`；在 Dev Agent Record 中记录具体读取的字段路径约定
  - [x] 2.3 `initial` 分支：从 `context` 中读取一个考点 ID（若存在）组装 `coverage_id`；硬编码问题骨架文本（可用模板池，如"请描述你在{考点关键词}方面的一次实际处理经验"）
  - [x] 2.4 `follow_up` 分支：读取"当前问题"的 `coverage_id` 直接复用（不切换）；硬编码追问骨架文本（如"你刚才提到的做法，能否说明具体的边界情况处理？"）；回填 `source_refs` 中 `source_type="answer"` 的引用
  - [x] 2.5 组装 `source_refs`，强制排除 `source_type="story_card"`（在代码层面用枚举白名单 `{"resume","job","answer"}` 约束，不给"故事库"选项留任何入口）
  - [x] 2.6 回填 `task_id`/`session_id`/`draft_id`/`created_at`（同 3-1 模式）
- [x] Task 3：禁止字段防御性扫描（AC 10）
- [x] Task 4：静态 import 检查（AC 12）
- [x] Task 5：编写单元测试（AC 13）
  - [x] 5.1 `initial` 模式 fixture：断言单题、考点非空、无故事库引用
  - [x] 5.2 `follow_up` 模式 fixture：断言 `coverage_id` 与"当前问题"一致、`source_refs` 含 `answer` 类型引用
  - [x] 5.3 禁用字段扫描、`task_id`/`session_id` 一致性等通用断言（同 3-1 模式）

## Dev Notes（开发说明）

### 实现边界（Control Boundary: EXECUTION）

- 本 Story 属于 **EPIC 3 Agent Execution Layer**，Control Boundary 固定为 **EXECUTION（执行）**。`WriterAgentFakeHarness` 只返回 `AgentDraft`，不写会话历史，不调用工具，不决定流程。
- `WriterAgent` 允许输出：问题、追问、参考回答草稿、出题理由；禁止输出：会话写入、故事库主动引用（`mvp_execution_design.md` 第 111 行）。
- 本 Story 只搭建 **fake harness 骨架**，真实模型调用属于 `3-8-real-model-harness-integration`，不在本 Story 范围。

### 契约不变量（必须遵守）

- **FA-INV-04**：Agent Layer 只拥有 EXECUTION（执行）。
- **FA-INV-08**：任何框架输出必须先降级为 `AgentDraft`/`ToolResult`/`ReviewResult`，再经 Runtime 决策。
- `AgentDraft` 禁止字段清单（`contraction.md` 第 128-136 行）：`next_state`、`state_change`、`transition`、`commit_intent`、`event_type`。
- source_ref policy（`contraction.md` 第 549 行）："question 可引用简历/岗位片段"——追问额外可引用当前回答片段，均不得引用故事库。这是本 Story 与 3-1 相比**额外**需要重点防御的红线：`source_type` 枚举必须从代码层面就排除 `story_card`，而不是靠后续校验补救。

### 可修改/新增的文件位置

- `superinterviewer/agents/harness.py`（复用或新增，与 3-1 共享）
- `superinterviewer/agents/writer_agent.py`（新增）——`WriterAgentFakeHarness` 实现。
- `superinterviewer/agents/fake_provider.py`（复用或新增，与 3-1 共享的 fake 模式判定工具）
- 不得新增或修改 `superinterviewer/storage/`、`superinterviewer/tools/`、`superinterviewer/runtime/` 下的实现文件。

### 不得越过的控制边界

- **不得** `import` `storage/`、`tools/`、`runtime/` 实现模块。
- **不得**实现 `RuntimeValidationGate`（Story 1-3）或 `ReviewerAgent`（Story 3-5）的逻辑。
- **不得**依赖 6-4（`question_generation_v1` Skill 内容定义）的 prompt template——仅在 `skill.skill_id` 字段层面做接口兼容。
- **不得**让 fake harness 的 `source_type` 枚举出现 `"story_card"` 选项——这是本 Story 相对于 3-1 的额外硬约束，因为 `WriterAgent` 的输出边界明确禁止"故事库主动引用"。

### 依赖前置

- 硬依赖：`5-2-context-pack-builder`（`ContextPack` 结构，`task_type="question"` 场景）。
- 硬依赖：`6-1-skill-loader-and-enforcement`（`SkillContract.skill_id` 字段可读）。
- 软依赖：`0-4-agent-draft-schema`、`0-1-common-types-and-command-contracts`（字段名权威版本）。
- **不依赖**：`6-4-skill-content-question-generation-v1`（真实 Skill 内容）——只在切换真实模型时才需要。
- 与 `3-1`、`3-3`、`3-4` 同属 P4 Agent variants 并行簇，可并行实现。

### fake/stub/real runtime 策略（本 Story 的核心设计点）

- **本 Story 只做 fake provider**，不接入真实 OpenAI Agents SDK。
- **硬编码返回值字段**：
  - `agent_id = "WriterAgent"`
  - `output_type = "question"`
  - `schema_version = "agent_draft.v1"`
  - `source_type` 枚举白名单固定为 `{"resume", "job", "answer"}`（绝不含 `"story_card"`）
  - 问题骨架文本模板池（`initial`/`follow_up` 各准备 2-3 条固定模板字符串，含占位符待填充考点关键词）
  - `confidence = "medium"`（固定）
- **从 ContextPack 读取的动态值**：
  - `initial` 模式：一个考点 ID + 名称（用于填充问题模板占位符）。
  - `follow_up` 模式：当前问题的 `coverage_id`（原样复用，不切换）、当前回答片段 ID（回填 `source_refs`）。
- **从 AgentTask 回填的字段**：`task_id`、`session_id`。
- **调用时动态生成的字段**：`draft_id`（每次新值）、`created_at`（调用时刻时间戳）。
- 测试中使用固定 fixture `AgentTask` + fake/真实 `ContextPack`，两种模式各准备一组。

### 与 3-8-real-model-harness-integration 的关系（重要边界说明）

- 本 Story 完成的 `WriterAgentFakeHarness` 是"无模型密钥时的默认路径"。真实模型接入属于 `3-8-real-model-harness-integration`，那时才需要依赖 `6-4-skill-content-question-generation-v1` 提供的真实 `prompt_template` 和 `output_schema`（包括其中"`source_type` 枚举刻意排除 `story_card`"的设计，本 Story 的 fake harness 提前遵循同一红线，便于后续切换时行为一致）。
- **本 Story 不依赖、也不应该依赖 6-4**；6-4 是否已完成不影响本 Story 的开发和验收。

### 测试方式

- 使用标准库 `unittest`。
- 关键测试断言：
  1. `initial` 模式：`output_type == "question"`，`agent_id == "WriterAgent"`，`coverage_id` 非空，`source_refs` 中无 `story_card`。
  2. `follow_up` 模式：`coverage_id` 与传入"当前问题"一致，`source_refs` 含至少一条 `source_type="answer"`。
  3. 两种模式下 `content.question_text` 均为单条字符串（不含多题拼接迹象，如不包含"以及/并且请同时"等连接词——弱校验即可）。
  4. 禁用字段递归扫描，断言不含 `next_state`/`state_change`/`transition`/`commit_intent`/`event_type`。
  5. `task_id`/`session_id` 与传入 `task` 一致；`draft_id` 每次调用不同；`created_at` 合法 ISO 8601。
  6. `confidence` 属于 `{"high","medium","low"}`。
  7. `ContextPack` 未提供考点/回答片段 ID 时，`warnings` 非空并有明确提示文本。
- **禁止引入新依赖**：标准库 `uuid`、`datetime`、`unittest`。

### Project Structure Notes（项目结构说明）

```text
superinterviewer/
  agents/
    harness.py           <- AgentHarness 抽象接口（与 3-1 共享）
    fake_provider.py      <- 与 3-1 共享的 fake 模式判定工具
    writer_agent.py         <- 本 Story 产出：WriterAgentFakeHarness
```

依赖方向遵循 `agents -> contracts`，不得反向。

### References（来源引用）

- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md#3.2 Agent Architecture, 101-117行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md#5. 最终不变量, 251-258行 FA-INV-04、FA-INV-08]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#1.2 Agent Interface, 82-118行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#4.1 OpenAI Agents SDK 使用位置, 645-661行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#1.4 AgentDraft schema, 110-136行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#2.2 AgentTask definition, 355-365行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md#EPIC 3 Agent Execution Layer, 72-100行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#L4 Agent Execution Layer 节点表, 54-66行 L4.A2]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#FORBIDDEN DEPENDENCIES, 150-159行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#MOCK STRATEGY MAP, 194行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#Parallel Candidates, 217-224行 P4]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/prd-rewritten-v2.1.md#FR-5 生成第一道问题, 158-166行]
- [Source: _bmad-output/implementation-artifacts/stories/6-4-skill-content-question-generation-v1.md（与 3-8 关系的权威依据，本 Story 不依赖其内容，仅供后续对齐参考）]

## Dev Agent Record（开发代理记录）

### Agent Model Used

GPT-5 Codex

### Conditional Preflight Triage

- Preflight Verdict: `CONDITIONAL_GO`
- P0: 无。
- P1: 无。
- P2:
  - `PHASE-ISSUE-025`：`IN_SCOPE_FOR_DEV`。本 Story 不修改 `superinterviewer/storage/`；实现保证 `AgentDraft.source_refs` 非空，且新增 agents 文件不 import `storage` / `tools` / `runtime`。
  - `PHASE-ISSUE-024`：`IN_SCOPE_FOR_DEV`。本 Story 不触碰 `commit.py`、`StateCommitAdapter`、runtime 事件映射或真实 EventStore 集成，只产出 `AgentDraft`。
  - Story 内 `fake_provider.py` 未落地：`IN_SCOPE_FOR_DEV`。沿用 3-1 风格，不新增 `fake_provider.py`，直接在 `writer_agent.py` 内实现固定 fake 输出。
  - Story 内 follow_up `answer` source_ref 约定：`IN_SCOPE_FOR_DEV`。`follow_up` 模式允许并要求 `source_type="answer"`，代码白名单固定为 `{"resume","job","answer"}` 且排除 `story_card`。
- 阻塞类分类：无 `BLOCKED_PRODUCT_DECISION_REQUIRED`、无 `BLOCKED_SCOPE_EXPANSION_REQUIRED`、无 `BLOCKED_DEPENDENCY_APPROVAL_REQUIRED`。

### Story Issue IDs

- `PHASE-ISSUE-001`（`DEFERRED_NON_BLOCKING`，仅在后续 done registration 触发）
- `PHASE-ISSUE-024`
- `PHASE-ISSUE-025`

### Issue Handling Summary

- `PHASE-ISSUE-024`：本 Story 范围内处理为 `RESOLVED_PENDING_REVIEW`。证据是 `WriterAgentFakeHarness` 不 import runtime/storage/tools，不进入 commit 适配器，不写事件，不做 flow/state 决策；全量测试与静态 import 检查通过。台账全局状态建议仍保持 `TRANSFERRED`，其 commit/runtime 集成子项留给后续集成 Story。
- `PHASE-ISSUE-025`：本 Story 范围内处理为 `RESOLVED_PENDING_REVIEW`。证据是 initial/follow_up/placeholder 三条测试路径均断言 `AgentDraft.source_refs` 非空，且新增 agents 文件不 import storage/tools/runtime；未修改 storage。台账全局状态建议仍保持 `TRANSFERRED`，其顶层未知字段拒绝与 runtime 富化上移子项留给后续集成 Story。
- `PHASE-ISSUE-001`：本轮只推进到 `review`，不做 done registration，建议保持 `OPEN`。
- `fake_provider.py` 决策：不新增。3-2 只有一个调用面，新增共享工具没有实际复用收益；与 3-1 已落地风格一致。
- 模式判定字段路径约定：不解析 `scope_summary` 字符串；当 `ContextPack.facts[*].fact_type == "answer"` 或候选 `source_refs[*].source_type == "answer"` 时判定为 `follow_up`，否则为 `initial`。
- follow_up `answer` source_ref 约定：追问天然回指当前回答片段；若 ContextPack 未提供 answer 引用，使用 `answer_placeholder` 并写入 warning。

### Debug Log References

- 已读取 Story、`sprint-status.yaml`、preflight、phase issue ledger 全文，并再次核对前置 `5-2-context-pack-builder`、`6-1-skill-loader-and-enforcement`、`0-4-agent-draft-schema`、`0-1-common-types-and-command-contracts`、`3-1-planner-agent-fake-harness` 均为 `done` 且关键产物存在。
- CodeGraph 核对：`superinterviewer/agents/harness.py` 已提供共享 `AgentHarness` / `AgentTask`；`superinterviewer/agents/planner_agent.py` 是 3-1 的权威 fake harness 风格，本 Story 复用同一最小结构。
- 红灯测试：`python -B -m unittest tests.test_writer_agent_fake_harness -q` 初次失败于 `ModuleNotFoundError: No module named 'superinterviewer.agents.writer_agent'`。
- 聚焦测试：`python -B -m unittest tests.test_writer_agent_fake_harness -q`，`Ran 4 tests ... OK`。
- 同簇/前置回归：`python -B -m unittest tests.test_writer_agent_fake_harness tests.test_planner_agent_fake_harness tests.test_runtime_full_closed_loop tests.test_skill_loader tests.test_context_pack_builder -q`，`Ran 30 tests ... OK`。
- 全量回归：`python -B -m unittest discover -s tests -p "test_*.py" -q`，`Ran 153 tests ... OK`。
- 契约校验：`python -B -m superinterviewer.contracts.validate`，`ok: true`。
- 编译检查：`python -B -m compileall -q superinterviewer\agents tests\test_writer_agent_fake_harness.py`，通过。
- no-excuse：`python C:\Users\Administrator\.codex\plugins\cache\sisyphuslabs\omo\4.12.1\skills\programming\scripts\python\check-no-excuse-rules.py superinterviewer\agents\writer_agent.py tests\test_writer_agent_fake_harness.py`，`no violations in 2 file(s)`。
- LSP diagnostics：`superinterviewer/agents/writer_agent.py` 与 `tests/test_writer_agent_fake_harness.py` 均为 `No diagnostics found`。
- `git diff --check`：退出码 0；仅输出既有 LF/CRLF 工作树 warning，无 whitespace error。
- pure LOC：`superinterviewer\agents\writer_agent.py=188`、`tests\test_writer_agent_fake_harness.py=153`，均低于 250 上限。

### Completion Notes List

- 新增 `WriterAgentFakeHarness`，复用 3-1 已落地的 `AgentHarness.run(task, context, skill) -> AgentDraft` 接口。
- 固定输出 `agent_id="WriterAgent"`、`output_type="question"`、`schema_version="agent_draft.v1"`、`confidence="medium"`，动态回填 `task_id`、`session_id`、`skill_id`、`draft_id`、`created_at`。
- `initial` 模式从 `coverage` fact 或 `coverage_` source id 读取 `coverage_id`；缺失时使用 `coverage_placeholder` 并写 warning。
- `follow_up` 模式复用当前 ContextPack 中的 coverage id，不切换考点；`source_refs` 至少包含 `source_type="answer"`，缺失时使用 `answer_placeholder` 并写 warning。
- 代码层 source_ref 白名单固定为 `resume` / `job` / `answer`，不会输出 `story_card`。
- `AgentDraft` 顶层与 content 递归扫描禁止 `next_state`、`state_change`、`transition`、`commit_intent`、`event_type`。
- 未新增依赖，未触碰 `superinterviewer/storage/`、`superinterviewer/tools/`、`superinterviewer/runtime/`，未新增 `fake_provider.py`。
- 2026-07-05 状态登记：采用复审报告 `_bmad-output/implementation-artifacts/audits/code-review/3-2-writer-agent-fake-harness-review-20260705-1324.md` 的 `PASS` / `Done Eligibility=YES` / `Allowed Status Transition=review -> done` 作为完成证据标准；代码提交 `1b3ca23bb99efaed908955a5760a31a7d5aec922`；Story、sprint-status、story-index 已同步为 `done`。

### Suggested Ledger Status Changes

- `PHASE-ISSUE-001`: `DEFERRED`，后续 done registration 再按复审证据标准处理。
- `PHASE-ISSUE-024`: 本 Story 作用面建议记为 `RESOLVED_PENDING_REVIEW`；台账全局仍保持 `TRANSFERRED` 到后续集成 Story。
- `PHASE-ISSUE-025`: 本 Story 作用面建议记为 `RESOLVED_PENDING_REVIEW`；台账全局仍保持 `TRANSFERRED` 到后续集成 Story。

### File List

- `superinterviewer/agents/writer_agent.py`
- `tests/test_writer_agent_fake_harness.py`
- `_bmad-output/implementation-artifacts/stories/3-2-writer-agent-fake-harness.md`
- `_bmad-output/implementation-artifacts/sprint-status.yaml`

### Change Log

- 2026-07-05：实现 `WriterAgentFakeHarness` fake 输出、initial/follow_up 测试、禁用字段与 import 边界检查；Story 和 sprint 状态更新为 `review`。
- 2026-07-05：状态登记将 Story / sprint-status / story-index 从 `review` 或滞后投影同步为 `done`，并生成完成登记报告；未修改产品代码或测试。
