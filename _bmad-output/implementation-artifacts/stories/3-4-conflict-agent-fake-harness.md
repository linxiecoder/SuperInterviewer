---
baseline_commit: fbde22870929dfb3b97b6ac1bed041349e7e6e52
---

# Story 3-4: ConflictAgent fake harness（冲突项、证据、处理选项候选草稿）

Status: done

## Story

作为 Agent Execution Layer（智能体执行层，EPIC 3）的开发者，
我想要实现 `ConflictAgent` 的 fake harness（假执行壳）——即 `AgentHarness.run(task, context, skill)` 在无模型密钥（或强制 fake 模式）时，基于传入的 `AgentTask` 和 `ContextPack`（含当前会话事实、简历、岗位、相关故事片段）返回一个结构合法、字段齐备的 `AgentDraft`（`output_type=conflict`），
以便 Runtime、RuntimeValidationGate 和 EventStore 提交路径可以在不接入真实模型的前提下，先跑通"检测事实冲突 -> 生成冲突候选 -> Reviewer 审查 -> Runtime 决定是否设置 `blocking_issue=fact_conflict`"的完整闭环，验证 `ConflictAgent` 输出边界（只返回冲突项、证据、处理选项，绝不设置或清理 `blocking_issue`，那是 Runtime 的专属权力）。

本 Story **不实现**真实模型调用，也**不依赖**任何 Skill 内容定义 Story（6-7 `fact_conflict_v1` 的 prompt template）。fake harness 只需返回固定/半固定结构的 `AgentDraft`，字段值来自对 `ContextPack` 的浅层读取加上硬编码的冲突候选骨架，不涉及任何自然语言生成推理。

## Acceptance Criteria（验收标准）

1. **接口签名**：实现 `ConflictAgentFakeHarness`，符合 `AgentHarness.run(task: AgentTask, context: ContextPack, skill: SkillContract) -> AgentDraft` 签名，与 3-1/3-2/3-3 共享同一 `AgentHarness` 抽象接口。
2. **output_type 固定为 conflict**：返回的 `AgentDraft.output_type` 必须固定为 `"conflict"`，`agent_id` 必须固定为 `"ConflictAgent"`。
3. **冲突项字段齐备**：`content` 必须包含：`conflict_items`（冲突项列表，每条含 `conflict_id`、`description`、`evidence_refs`）、`resolution_options`（处理选项候选列表，每条含 `option_id`、`description`、`impact_summary`——处理选项必须说明影响，呼应 6-2 阻塞条件"处理选项无影响说明"）。fake harness 场景下 `conflict_items` 与 `resolution_options` 长度均 >= 1（即使是"未检测到冲突"的场景，也应返回结构合法但内容为空数组的形式，并在 `warnings` 中声明"fake harness 未执行真实冲突检测"，见 AC 9）。
4. **冲突证据非空**：每条 `conflict_items[].evidence_refs` 必须非空，引用简历/岗位/当前会话事实/故事片段的占位或真实 source_ref（呼应 6-2 阻塞条件"无冲突证据"）。
5. **处理选项含影响说明**：每条 `resolution_options[].impact_summary` 必须非空字符串，说明选择该处理选项会对会话产生什么影响（fake harness 场景下可用固定模板文本，如"选择该选项将标记冲突已处理，但不会自动恢复原有回答内容"）。
6. **绝不设置 blocking_issue**：返回值中不得出现任何 `blocking_issue` 字段或等价语义字段（如 `set_blocking`、`fact_conflict_flag`），呼应 `ConflictAgent` 输出边界"不设置或清理 blocking_issue，只返回冲突候选"（`mvp_execution_design.md` 第 113 行）。这是 `ConflictAgent` 相对于其他 Agent 的**额外**红线，必须在测试中专门覆盖。
7. **禁止字段检查**：返回的 `AgentDraft` 顶层与 `content` 内部递归扫描，均不得出现 `next_state`、`state_change`、`transition`、`commit_intent`、`event_type`。
8. **source_refs 片段化要求**：顶层 `AgentDraft.source_refs` 与 `content` 内引用必须都是片段化引用（带明确 source_id/summary，而非整份原文），呼应 `5-2-context-pack-builder` 对 `conflict` 任务上下文的"必须片段化"约束——本 Story 只需保证 Agent 输出侧同样遵循片段化引用形态，不重新实现片段化逻辑本身（片段化由 `ContextPackBuilder` 保证，Agent 只是原样引用传入的片段 ID）。
9. **无冲突场景的空结果处理**：当传入 `ContextPack` 未标记任何冲突信号时，fake harness 允许返回 `conflict_items=[]`、`resolution_options=[]`，但必须在 `warnings` 中声明"fake harness 未执行真实冲突检测，此为占位空结果"，不得静默返回看起来"真的没有冲突"的确定性结论。
10. **无 storage/tools/runtime import**：本 Story 新增代码不得 `import` `superinterviewer/storage/`、`superinterviewer/tools/`、`superinterviewer/runtime/` 的实现模块。
11. **单元测试覆盖**：至少覆盖 AC 2-10 的断言，包含"有冲突信号"与"无冲突信号"两组场景。

## Tasks / Subtasks（任务/子任务）

- [x] Task 1：确认/复用 `AgentHarness` 抽象接口（AC 1）
- [x] Task 2：实现 `ConflictAgentFakeHarness`（AC 2-6, 8, 9）
  - [x] 2.1 新建 `superinterviewer/agents/conflict_agent.py`
  - [x] 2.2 从 `context` 中读取是否携带冲突信号标记（若 `ContextPack` 提供了此类字段；若上游契约未定义，Dev Agent 可自行约定一个最小判定方式，如检测 `context` 中是否存在多个互斥事实片段，并在 Dev Agent Record 中记录约定）
  - [x] 2.3 "有冲突信号"分支：硬编码固定的冲突项模板（含占位符待填充具体事实片段引用）、固定的处理选项模板（至少 2 个选项，如"保留最新回答为准"与"标记为需要用户澄清"），每个选项都附带固定的 `impact_summary` 文本
  - [x] 2.4 "无冲突信号"分支：返回空数组结果 + `warnings` 声明
  - [x] 2.5 组装 `source_refs`，确保片段化引用形态（复用传入 `ContextPack` 中已片段化的 `source_refs`，不自行读取完整原文）
  - [x] 2.6 回填 `task_id`/`session_id`/`draft_id`/`created_at`
- [x] Task 3：禁止字段与 blocking_issue 防御性扫描（AC 6, 7）
  - [x] 3.1 递归键扫描确认无禁用字段
  - [x] 3.2 专门断言返回值中不存在 `blocking_issue` 或任何形似"设置阻塞"语义的字段名
- [x] Task 4：静态 import 检查（AC 10）
- [x] Task 5：编写单元测试（AC 11）
  - [x] 5.1 "有冲突信号" fixture：断言冲突项、处理选项、影响说明、证据引用齐备
  - [x] 5.2 "无冲突信号" fixture：断言空数组结果 + warnings 声明
  - [x] 5.3 断言任何场景下都不出现 `blocking_issue` 字段
  - [x] 5.4 断言无禁用字段

## Dev Notes（开发说明）

### 实现边界（Control Boundary: EXECUTION）

- 本 Story 属于 **EPIC 3 Agent Execution Layer**，Control Boundary 固定为 **EXECUTION（执行）**。`ConflictAgentFakeHarness` 只返回 `AgentDraft`，绝不设置或清理 `blocking_issue`（这是 Runtime `StateGuard` 的专属权力，`final-architecture-v1.md` 第 84 行："`StateGuard` 校验 `in_progress / pending_report / completed` 三态和 `blocking_issue=fact_conflict` 正交阻塞"）。
- `ConflictAgent` 允许输出：冲突项、证据、处理选项；禁止输出：设置或清理 `blocking_issue`（`mvp_execution_design.md` 第 113 行 Agent 输出边界表）。
- 本 Story 只搭建 **fake harness 骨架**，真实模型调用属于 `3-8-real-model-harness-integration`，不在本 Story 范围。

### 契约不变量（必须遵守）

- **FA-INV-04**：Agent Layer 只拥有 EXECUTION（执行）。
- **FA-INV-08**：任何框架输出必须先降级为 `AgentDraft`/`ToolResult`/`ReviewResult`，再经 Runtime 决策。
- **FA-INV-10**（`final-architecture-v1.md` 第 260 行）：`blocking_issue=fact_conflict` 是正交阻塞标记，不是第四种生命周期状态——这一不变量的执行层落地正是"`ConflictAgent` 绝不能自己设置 `blocking_issue`"，只有 Runtime 在收到 `accepted` 的 `ReviewResult` 后才能据此决定是否设置该标记。
- `AgentDraft` 禁止字段清单（`contraction.md` 第 128-136 行）：`next_state`、`state_change`、`transition`、`commit_intent`、`event_type`。
- 6-2 中 `conflict` 阻塞条件（`control-resolution-plan.md` 第 127 行）：无冲突证据、处理选项无影响说明、绕过 `blocking_issue`——"绕过 blocking_issue"直接对应 AC 6 的红线；本 Story 的 fake harness 从代码结构上就不提供任何写入 `blocking_issue` 的路径。

### 可修改/新增的文件位置

- `superinterviewer/agents/harness.py`（复用或新增，与 3-1/3-2/3-3 共享）
- `superinterviewer/agents/conflict_agent.py`（新增）——`ConflictAgentFakeHarness` 实现。
- `superinterviewer/agents/fake_provider.py`（复用或新增，共享 fake 模式判定工具）
- 不得新增或修改 `superinterviewer/storage/`、`superinterviewer/tools/`、`superinterviewer/runtime/` 下的实现文件。

### 不得越过的控制边界

- **不得** `import` `storage/`、`tools/`、`runtime/` 实现模块。
- **不得**实现 `RuntimeValidationGate`（Story 1-3）、`StateGuard`（Story 1-1）或 `ReviewerAgent`（Story 3-5）的逻辑。
- **不得**依赖 6-7（`fact_conflict_v1` Skill 内容定义）的 prompt template——仅在 `skill.skill_id` 字段层面做接口兼容。
- **不得**在返回值任何层级出现 `blocking_issue` 字段或试图影响该字段的语义等价字段——这是本 Story 相较于其他三个 Agent fake harness Story 的核心额外约束。

### 依赖前置

- 硬依赖：`5-2-context-pack-builder`（`ContextPack` 结构，`task_type="conflict"` 场景，提供已片段化的会话/简历/岗位/故事片段及 `source_refs`）。
- 硬依赖：`6-1-skill-loader-and-enforcement`（`SkillContract.skill_id` 字段可读）。
- 软依赖：`0-4-agent-draft-schema`、`0-1-common-types-and-command-contracts`（字段名权威版本）。
- **不依赖**：`6-7-skill-content-fact-conflict-v1`（真实 Skill 内容）——只在切换真实模型时才需要。
- 与 `3-1`、`3-2`、`3-3` 同属 P4 Agent variants 并行簇，可并行实现。

### fake/stub/real runtime 策略（本 Story 的核心设计点）

- **本 Story 只做 fake provider**，不接入真实 OpenAI Agents SDK。
- **硬编码返回值字段**：
  - `agent_id = "ConflictAgent"`
  - `output_type = "conflict"`
  - `schema_version = "agent_draft.v1"`
  - 冲突项文本模板池（固定字符串，含占位符待填充事实片段引用）
  - 处理选项模板池（固定 2 条：如"保留最新回答为准"/"标记为需要用户澄清"，各配固定 `impact_summary` 文本）
  - `confidence = "medium"`（固定）
- **从 ContextPack 读取的动态值**：会话事实片段 ID、简历/岗位片段 ID、（若有）相关故事片段 ID——全部原样引用为 `source_refs`，不做二次片段化处理（片段化由上游 `ContextPackBuilder` 保证）。
- **从 AgentTask 回填的字段**：`task_id`、`session_id`。
- **调用时动态生成的字段**：`draft_id`（每次新值）、`created_at`（调用时刻时间戳）。
- **绝不生成的字段**：`blocking_issue` 及任何等价语义字段——fake harness 的实现代码路径中不应该存在任何写这个字段名的分支，即使是"占位/示例"性质的写入也不允许，防止未来复制粘贴代码时误引入。
- 测试中使用固定 fixture `AgentTask` + fake/真实 `ContextPack`，覆盖"有冲突信号"与"无冲突信号"两种场景。

### 与 3-8-real-model-harness-integration 的关系（重要边界说明）

- 本 Story 完成的 `ConflictAgentFakeHarness` 是"无模型密钥时的默认路径"。真实模型接入属于 `3-8-real-model-harness-integration`，那时才需要依赖 `6-7-skill-content-fact-conflict-v1` 提供的真实 `prompt_template` 和 `output_schema`。
- **本 Story 不依赖、也不应该依赖 6-7**；6-7 是否已完成不影响本 Story 的开发和验收。
- 注意：`6-7` 不在本次用户要求的四个"3-8 硬性前置 Skill"（`coverage_plan_v1`/`question_generation_v1`/`backend_feedback_v1`/`review_contract_v1`）之内，但同样遵循"fake harness 阶段不依赖 Skill 内容"的通用原则。

### 测试方式

- 使用标准库 `unittest`。
- 关键测试断言：
  1. `output_type == "conflict"`，`agent_id == "ConflictAgent"`。
  2. "有冲突信号"场景：`conflict_items` 与 `resolution_options` 长度 >= 1；每条 `conflict_items[].evidence_refs` 非空；每条 `resolution_options[].impact_summary` 非空字符串。
  3. "无冲突信号"场景：`conflict_items == []`，`resolution_options == []`，`warnings` 非空且含明确声明文本。
  4. **专项断言**：对两种场景的完整返回结果做递归键扫描，断言不存在键名 `blocking_issue`（大小写与常见变体如 `blocking_flag`/`set_blocking_issue` 均需覆盖到黑名单检查中）。
  5. 禁用字段递归扫描：不含 `next_state`/`state_change`/`transition`/`commit_intent`/`event_type`。
  6. `confidence` 属于 `{"high","medium","low"}`。
  7. `task_id`/`session_id` 一致性、`draft_id` 唯一性、`created_at` 合法性（同其余三个 Story 模式）。
- **禁止引入新依赖**：标准库 `uuid`、`datetime`、`unittest`。

### Project Structure Notes（项目结构说明）

```text
superinterviewer/
  agents/
    harness.py             <- AgentHarness 抽象接口（与 3-1/3-2/3-3 共享）
    fake_provider.py        <- 与 3-1/3-2/3-3 共享的 fake 模式判定工具
    conflict_agent.py         <- 本 Story 产出：ConflictAgentFakeHarness
```

依赖方向遵循 `agents -> contracts`，不得反向。

### References（来源引用）

- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md#3.1 Runtime Architecture, 80-98行（StateGuard 对 blocking_issue 的专属校验权）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md#3.2 Agent Architecture, 101-117行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md#5. 最终不变量, 251-260行 FA-INV-04、FA-INV-08、FA-INV-10]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#1.2 Agent Interface, 82-118行（ConflictAgent 输出边界表 113行）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#4.1 OpenAI Agents SDK 使用位置, 645-661行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/control-resolution-plan.md#5.4 Reviewer Requirement 表, 121-131行（conflict 阻塞条件 127行）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#1.4 AgentDraft schema, 110-136行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#2.2 AgentTask definition, 355-365行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md#EPIC 3 Agent Execution Layer, 72-100行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#L4 Agent Execution Layer 节点表, 54-66行 L4.A4]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#FORBIDDEN DEPENDENCIES, 150-159行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#MOCK STRATEGY MAP, 194行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#Parallel Candidates, 217-224行 P4]
- [Source: _bmad-output/implementation-artifacts/stories/5-2-context-pack-builder.md（conflict 任务片段化上下文约束，本 Story 的 AC 8 直接依赖其保证）]

## Dev Agent Record（开发代理记录）

### Agent Model Used

GPT-5 Codex

### Debug Log References

- 2026-07-05 15:16：读取 Story、`sprint-status.yaml`、预检报告和 phase issue ledger 全文；从台账本体核对 `PHASE-ISSUE-001`、`PHASE-ISSUE-024`、`PHASE-ISSUE-025`，`PHASE-ISSUE-014` 仅阻塞真实模型切换，不命中本 fake harness 范围。
- 2026-07-05 15:16：Conditional Preflight Triage：`Verdict=CONDITIONAL_GO`；P0 无；P1 `P1-REF-1` 为陈旧 `fake_provider.py` 引用，分类 `IN_SCOPE_FOR_DEV`，沿用 3-3 范式；P2 `PHASE-ISSUE-024` / `PHASE-ISSUE-025` 分类 `IN_SCOPE_FOR_DEV`，`PHASE-ISSUE-001` 分类 `DEFERRED_NON_BLOCKING`，`P2-DOC-1` 分类 `IN_SCOPE_FOR_DEV`。
- 2026-07-05 15:16：再次核对前置 Story：`0-1`、`0-4`、`3-1`、`3-2`、`3-3`、`5-2`、`6-1` 在 `sprint-status.yaml` 与 Story 文件中均为 `done`；关键产物 `superinterviewer/context/context_pack_builder.py`、`superinterviewer/skills/loader.py`、`superinterviewer/contracts/agent_draft.schema.json`、`superinterviewer/agents/harness.py`、`planner_agent.py`、`writer_agent.py`、`evaluator_agent.py` 及对应测试文件均存在。
- 2026-07-05 15:16：CodeGraph 回读 `AgentHarness`、`EvaluatorAgentFakeHarness`、`ContextPack`、`SourceRef` 现状；确认本 Story 复用 `superinterviewer/agents/harness.py`，不新增 `fake_provider.py`。
- 2026-07-05 15:17：红阶段新增 `tests/test_conflict_agent_fake_harness.py`，运行 `python -B -m unittest tests.test_conflict_agent_fake_harness -q`，预期失败：`ModuleNotFoundError: No module named 'superinterviewer.agents.conflict_agent'`。
- 2026-07-05 15:18：绿阶段新增 `superinterviewer/agents/conflict_agent.py`；聚焦测试 `python -B -m unittest tests.test_conflict_agent_fake_harness -q` 通过，`Ran 3 tests ... OK`。
- 2026-07-05 15:19：Agent fake harness 簇测试 `python -B -m unittest tests.test_planner_agent_fake_harness tests.test_writer_agent_fake_harness tests.test_evaluator_agent_fake_harness tests.test_conflict_agent_fake_harness -q` 通过，`Ran 14 tests ... OK`。
- 2026-07-05 15:19：LSP diagnostics 对 `superinterviewer/agents/conflict_agent.py` 与 `tests/test_conflict_agent_fake_harness.py` 均为 `No diagnostics found`。
- 2026-07-05 15:19：no-excuse 规则检查通过：`no violations in 2 file(s)`；纯代码行数：`conflict_agent.py=119`、`tests/test_conflict_agent_fake_harness.py=154`。
- 2026-07-05 15:19：全量回归 `python -B -m unittest discover -s tests -p "test_*.py" -q` 通过，`Ran 160 tests ... OK`；契约 fixture 校验 `python -B -m superinterviewer.contracts.validate` 返回 `"ok": true`；`git diff --check` 退出 0，仅报告既有 CRLF 警告。

### Completion Notes List

- 实现 `ConflictAgentFakeHarness`，符合共享 `AgentHarness.run(task, context, skill) -> AgentDraft` 签名，固定输出 `agent_id="ConflictAgent"` 与 `output_type="conflict"`。
- 冲突信号判定约定：`ContextPack.facts` 中存在 `fact_type="conflict_status"` 即视为 fake harness 有冲突信号；无该事实类型时返回 `conflict_items=[]`、`resolution_options=[]`，并在 `warnings` 中声明 `fake harness 未执行真实冲突检测，此为占位空结果`。
- 有冲突信号时返回固定冲突候选和两个处理选项；每个 `conflict_items[].evidence_refs` 使用传入 `ContextPack` 已片段化 `SourceRef`，每个 `resolution_options[].impact_summary` 非空。
- 顶层 `AgentDraft.source_refs` 与 `content.source_refs` 均来自 `ContextPack.source_refs` 或 facts 内 `source_refs`；缺少传入引用时使用片段化占位 `SourceRef`，不读取完整原文。
- 递归扫描禁止 `next_state`、`state_change`、`transition`、`commit_intent`、`event_type`，并额外禁止 `blocking_issue`、`blocking_flag`、`set_blocking`、`set_blocking_issue`、`fact_conflict_flag` 等阻塞语义字段。
- 本 Story 未新增依赖，未触碰 `superinterviewer/storage/`、`superinterviewer/tools/`、`superinterviewer/runtime/`，未实现 RuntimeValidationGate、StateGuard 或 ReviewerAgent 逻辑。
- Story Issue IDs：`PHASE-ISSUE-024`、`PHASE-ISSUE-025`、`PHASE-ISSUE-001`。
- Issue 处理方式：`PHASE-ISSUE-024` 在 3-4 范围内以“不进入 commit/runtime/storage、只产出 AgentDraft”证据闭合到 `RESOLVED_PENDING_REVIEW`，全局剩余集成子项建议继续 `TRANSFERRED`；`PHASE-ISSUE-025` 在 3-4 范围内以顶层/content `source_refs` 非空、无越权 import 证据闭合到 `RESOLVED_PENDING_REVIEW`，全局子项 (a)/(c) 建议继续 `TRANSFERRED`；`PHASE-ISSUE-001` 本轮只推进到 `review`，建议 `DEFERRED` 到后续 done registration。
- 建议台账状态变更：不直接修改台账；建议后续 review/done registration 在 `PHASE-ISSUE-024`、`PHASE-ISSUE-025` 追加 3-4 证据记录，状态保持 `TRANSFERRED -> TRANSFERRED`；`PHASE-ISSUE-001` 保持 `OPEN -> OPEN`。
- 2026-07-05 16:08 状态登记：采用复审报告 `_bmad-output/implementation-artifacts/audits/code-review/3-4-conflict-agent-fake-harness-review-20260705-1552.md` 的 `PASS` / `Done Eligibility: YES` / `Allowed Status Transition: review -> done` 作为完成证据标准；代码提交 `cb6bbed9e6cf9230fa2ffd18f67d82003cf74087`；`PHASE-ISSUE-001` 保持 `OPEN -> OPEN`，`PHASE-ISSUE-024` / `PHASE-ISSUE-025` 保持 `TRANSFERRED -> TRANSFERRED`。

### File List

- `superinterviewer/agents/conflict_agent.py`
- `tests/test_conflict_agent_fake_harness.py`
- `_bmad-output/implementation-artifacts/stories/3-4-conflict-agent-fake-harness.md`
- `_bmad-output/implementation-artifacts/sprint-status.yaml`

### Change Log

- 2026-07-05 15:19：实现 Story 3-4 ConflictAgent fake harness，并将 Story/sprint 状态推进到 `review`。
- 2026-07-05 16:08：状态登记完成，Story/sprint/story-index 同步为 `done`；本次登记报告 `_bmad-output/implementation-artifacts/audits/status/3-4-conflict-agent-fake-harness-done-registration-20260705-1608.md`。
