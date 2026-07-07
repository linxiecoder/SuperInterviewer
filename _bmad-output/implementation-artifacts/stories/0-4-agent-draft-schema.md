---
baseline_commit: ff2c55043a22ccad9d5dafa7212243cb8c28e65c
---

# Story 0-4: AgentDraft 结构定义与禁用字段规则

Status: done

## Story

作为 SuperInterviewer 的**契约层（Contract Layer）维护者**，
我想要落地 `AgentDraft`（智能体草稿）的完整 schema（结构定义）、`output_type` 枚举，以及明确的禁用字段（`next_state`、`state_change`、`transition`、`commit_intent`、`event_type`）拒绝规则的最小 fixture（样例数据），
以便 Agent Execution Layer（智能体执行层，EPIC 3）、Runtime Core Loop（运行时核心闭环，EPIC 1）和 Skill System（技能系统，EPIC 6）都能在"Agent 只拥有 EXECUTION，绝不能触发状态变更"这一架构不变量的机器可校验版本之上独立开发。

## Acceptance Criteria（验收标准）

1. **字段完整性**：`AgentDraft` 必须包含以下字段：`schema_version`、`draft_id`、`task_id`、`session_id`、`agent_id`、`skill_id`、`output_type`、`content`、`source_refs`、`confidence`、`warnings`、`audit_summary`、`created_at`。[Source: mvp_execution_design.md#2.4 AgentDraft schema, 303-321行][Source: contraction.md#1.4 AgentDraft schema, 110-126行]
2. **schema_version 固定值**：`schema_version` 必须固定为字符串 `"agent_draft.v1"`。[Source: mvp_execution_design.md#2.4 AgentDraft schema, 307行][Source: contraction.md#1.4 AgentDraft schema, 114行]
3. **agent_id 枚举约束**：`agent_id` 只能取 `PlannerAgent`、`WriterAgent`、`EvaluatorAgent`、`ConflictAgent`、`ReportAgent`、`StoryAgent`、`ReviewerAgent` 七个值之一。[Source: mvp_execution_design.md#2.4 AgentDraft schema, 118行 Agent Interface 表][Source: contraction.md#1.4 AgentDraft schema, 118行]
4. **output_type 枚举约束**：`output_type` 只能取 `coverage_plan`、`question`、`feedback`、`conflict`、`next_actions`、`report`、`story_card` 七个值之一。[Source: mvp_execution_design.md#2.4 AgentDraft schema, 323-333行][Source: contraction.md#1.4 AgentDraft schema, 120行]
5. **confidence 复用 Story 0-1 定义**：`confidence` 字段类型必须显式引用 Story 0-1 产出的 `Confidence` 枚举（`high`/`medium`/`low`），不得在本 schema 中重新声明该枚举。[Source: mvp_execution_design.md#2.1 Common Types, 187行][Source: contraction.md#1.4 AgentDraft schema, 123行]
6. **source_refs 复用 Story 0-1 定义**：`source_refs` 字段类型必须显式引用 Story 0-1 产出的 `SourceRef` 定义，不得重新声明。[Source: mvp_execution_design.md#2.4 AgentDraft schema, 315行][Source: contraction.md#1.4 AgentDraft schema, 122行]
7. **禁用字段清单与拒绝行为**：schema 校验规则必须明确列出 5 个禁用字段——`next_state`、`state_change`、`transition`、`commit_intent`、`event_type`——并声明：`AgentDraft` 一旦出现其中任意一个字段，Runtime 行为必须是直接判定为 `blocking_error`，不写事件（本 Story 只声明该规则并提供可校验的 fixture，不实现 Runtime 的 `blocking_error` 分支逻辑，那是 EPIC 1 RuntimeValidationGate 职责）。[Source: mvp_execution_design.md#1.2 Agent Interface, 118行][Source: contraction.md#1.4 AgentDraft schema 禁止字段表, 128-136行][Source: final-architecture-v1.md#3.2 Agent Architecture, 117行]
8. **source_refs 非空要求声明**：schema 文档必须声明——`AgentDraft.source_refs` 必须提供，除非对应 `SkillContract` 明确允许用 `warnings` 替代（本条声明规则本身，真正的按 Skill 差异化校验属于 EPIC 6/EPIC 1 集成阶段）。[Source: contraction.md#1.4 AgentDraft schema, 122行]
9. **audit_summary 不含隐藏思维链**：schema 文档必须声明 `audit_summary` 可保存依据摘要，但不得包含隐藏思维链（hidden chain-of-thought）。[Source: mvp_execution_design.md#2.4 AgentDraft schema, 318行][Source: contraction.md#1.4 AgentDraft schema, 125行]
10. **content 必须匹配 Skill output schema 声明**：schema 文档必须声明 `content` 字段的具体结构由对应 `SkillContract.output_schema` 决定（本 Story 不定义每个 Skill 的 `content` 内部结构，那是 EPIC 6 各 Skill 内容定义 Story 的职责），本 Story 只把 `content` 声明为通用 `object` 类型的占位契约。[Source: mvp_execution_design.md#2.4 AgentDraft schema 验收规则表, 335-343行][Source: contraction.md#4.2 input/output schema, 514-521行]
11. **失败 fixture — 含禁用字段 next_state**：提供一个失败样例：`AgentDraft.content` 或顶层携带 `next_state` 字段，必须被判定为不合法（对应 AC7）。
12. **失败 fixture — 含禁用字段 event_type**：提供一个失败样例：`AgentDraft` 顶层携带 `event_type` 字段，必须被判定为不合法（对应 AC7）。
13. **失败 fixture — agent_id 非枚举值**：提供一个失败样例：`agent_id` 取值为 `"AdminAgent"`（不在 7 个允许值中），必须被判定为不合法。
14. **失败 fixture — output_type 与 agent_id 不匹配**：提供一个失败样例：`agent_id="PlannerAgent"` 但 `output_type="report"`（`PlannerAgent` 应产出 `coverage_plan`，不应产出 `report`），schema 文档需声明这属于语义层建议校验（而非纯 schema 结构校验），并在 fixture 说明中标注该失败样例用于提示后续 EPIC 3/EPIC 6 需要做 agent_id ↔ output_type 映射校验。
15. **成功 fixture 齐备**：至少提供 2 个成功 fixture，分别覆盖 (a) `EvaluatorAgent` 产出 `feedback`（`mvp_execution_design.md` 第 305-321 行给出的示例结构）；(b) `PlannerAgent` 产出 `coverage_plan`。

## Tasks / Subtasks（任务/子任务）

- [x] 设计并撰写 `contracts/agent_draft.schema.json`：定义 `AgentDraft` 顶层字段结构（对应 AC1、AC2）
- [x] 声明 `agent_id` 七值枚举与 `output_type` 七值枚举（对应 AC3、AC4）
- [x] 显式引用 Story 0-1 的 `Confidence`、`SourceRef` 定义，不重复声明（对应 AC5、AC6）
- [x] 声明 5 个禁用字段清单及其拒绝行为规则（对应 AC7）
- [x] 声明 `source_refs` 非空要求与 `audit_summary` 隐私规则（对应 AC8、AC9）
- [x] 声明 `content` 字段为占位 object，实际结构委托给 `SkillContract.output_schema`（对应 AC10）
- [x] 撰写 `contracts/fixtures/agent_draft_valid.json`（至少 2 条，对应 AC15）
- [x] 撰写 `contracts/fixtures/agent_draft_invalid.json`（至少 4 条，覆盖 AC11-AC14）
- [x] 撰写最小 schema validator 说明，覆盖枚举校验与禁用字段检测

## Dev Notes（开发说明）

### 实现边界

本 Story 属于 **CONTRACT_LAYER（契约层）** 控制域，对应 EPIC 0 Contract Bootstrap。

- 本 Story **只声明** `AgentDraft` 的 schema、枚举和禁用字段规则。
- 本 Story **不拥有** STATE（状态）、FLOW（流程）、EXECUTION（执行）、TOOL ACCESS（工具访问）或 MEMORY（记忆）。
- 本 Story 定义的禁用字段拒绝规则是**架构级红线**——`AgentDraft` 不得包含 `next_state`、`state_change`、`transition`、`commit_intent`、`event_type`，这是防止 Agent Layer 越权触发状态变更的核心机器契约。[Source: contraction.md#0. Contract Layer Invariants, 7-16行 CL-INV-01][Source: control-resolution-plan.md#5.1 State Write Authority, 92-99行 Agent Layer 否]

### 契约不变量

- **FA-INV-04**：Agent Layer 只拥有 EXECUTION（执行）——本 Story 的禁用字段规则是这一不变量最直接的机器化体现。
- **FA-INV-08**：任何框架输出必须先降级为 `AgentDraft`、`ToolResult` 或 `ReviewResult`，再经 Runtime 决策——`AgentDraft` 正是这一降级产物之一。
[Source: final-architecture-v1.md#5. 最终不变量, 247-260行]

- **CL-INV-01**：Contract Layer 只声明 schema、枚举、边界规则和校验入口，不拥有 STATE/FLOW/EXECUTION/TOOL ACCESS/MEMORY。
- **CL-INV-06**：Agent 输出必须降级为 `AgentDraft` 或 `ReviewResult`；任一输出不得绕过 Runtime 影响 state。
[Source: contraction.md#0. Contract Layer Invariants, 7-16行]

- **ARC-03**：Agent 输出统一为 `AgentDraft`，不得携带 commit intent（提交意图）或 next-state（下一状态）指令；判定标准为 Agent 输出字段中无 state mutation（状态变更）字段。[Source: control-resolution-plan.md#4. Control Reassignment Decisions, 80行]

### 可修改/新增的文件位置

- `superinterviewer/contracts/agent_draft.schema.json`（新增）
- `superinterviewer/contracts/fixtures/agent_draft_valid.json`（新增）
- `superinterviewer/contracts/fixtures/agent_draft_invalid.json`（新增）

不得修改 `common_types.schema.json`（Story 0-1）、`events.schema.json`（Story 0-2）、`state.schema.json`（Story 0-3）。

### 不得越过的控制边界

本 Story **绝不能**：

- 实现真正的 Agent 内容生成逻辑（例如真正调用模型生成 `coverage_plan`/`question`/`feedback`）——EPIC 3 职责。
- 实现 `RuntimeValidationGate` 对禁用字段的真正拒绝分支逻辑（写 `blocking_error` 并阻止事件提交）——EPIC 1（Story 1-3 RuntimeValidationGate）职责。
- 定义具体 Skill 的 `content` 内部结构（例如 `feedback` 的评分维度细节结构）——EPIC 6 各 Skill 内容定义 Story 职责，本 Story 只声明 `content` 是占位 `object`。
- 实现 `ReviewerAgent` 的真正审查逻辑（返回 `ReviewResult`）——这是另一契约（`ReviewResult`），且不在本 4 个 Story 范围内（属于 Story 0-7，未在本批次生成）。

[Source: epics_v2-1.md#EPIC 0 CONTRACT BOOTSTRAP, 273-305行 Scope.out][Source: execution_graph.md#L0 — Contract Bootstrap Layer, 9-21行 L0.C3][Source: execution_graph.md#FORBIDDEN DEPENDENCIES, 150-159行]

### 依赖前置

- 本 Story **复用** Story 0-1 定义的 `SourceRef` 和 `Confidence`，**不得重新定义**这两个类型的字段结构或枚举值。若 Story 0-1 尚未完成，本 Story 的开发代理应以 Story 0-1 文件 `0-1-common-types-and-command-contracts.md` 中给出的字段名和枚举 token 为权威版本。
- 本 Story 不依赖 Story 0-2（DomainEvent）或 Story 0-3（SessionState）的完成，三者可完全并行开发。
- 本组 4 个 Story（0-1、0-2、0-3、0-4）均属于 L0 Contract Bootstrap，**无前置依赖**。[Source: execution_graph.md#L0 — Contract Bootstrap Layer, 9-21行][Source: execution_graph.md#STORY GRANULARITY NOTE, 279-291行]
- 下游明确消费方：`Agent`、`RuntimeValidationGate`（Story 1-3）。[Source: execution_graph.md#L0 — Contract Bootstrap Layer, 17行 L0.C3]

### fake/stub/real runtime 策略

- **fake（假实现）**：提供最小成功 fixture（AC15）与失败 fixture（AC11-AC14）。
- **stub（桩实现）**：提供 schema validator stub，供 EPIC 3（Agent fake harness 系列 Story）、EPIC 1（RuntimeValidationGate）在其真实实现完成前先对齐字段与禁用字段规则。
- **real runtime（真实运行时）**：**不需要**。本 Story 不涉及任何真实模型调用或 Runtime 校验分支。
[Source: epics_v2-1.md#CONTRACT PROJECTION LAYER EPIC 0, 362-384行 Mock Strategy][Source: execution_graph.md#MOCK STRATEGY MAP, 190行]

### 测试方式

- 不得新增 `requirements.txt` 之外的第三方依赖（当前只有 `openai-agents>=0.17.7`）。使用 Python 标准库手写校验函数：
  - 顶层字段存在性检查。
  - `agent_id` 七值枚举检查、`output_type` 七值枚举检查。
  - 禁用字段检测函数：遍历 `AgentDraft` 顶层（以及必要时递归 `content`）键名，若出现 `next_state`/`state_change`/`transition`/`commit_intent`/`event_type` 中任意一个，返回校验失败并指明具体违规字段名。
  - 引用完整性检查（可选）：若引入了 `$ref` 风格的 schema 组织方式，验证 `source_refs`/`confidence` 是否正确指向 `common_types.schema.json` 而非本地重复定义。
  - 每个失败 fixture 应能定位到具体违规原因（禁用字段命中 / 枚举越界 / 语义不匹配）。

## Project Structure Notes（项目结构说明）

```text
superinterviewer/
  contracts/
    common_types.schema.json   <- Story 0-1 拥有，本 Story 引用 SourceRef/Confidence
    events.schema.json         <- Story 0-2 拥有
    state.schema.json          <- Story 0-3 拥有
    agent_draft.schema.json    <- 本 Story 产出
    fixtures/
      agent_draft_valid.json     <- 本 Story 产出
      agent_draft_invalid.json   <- 本 Story 产出
```

[Source: mvp_execution_design.md#0. 编码入口结论, 15-42行]

### References（来源引用）

- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md#3.2 Agent Architecture, 101-117行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md#5. 最终不变量, 247-260行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#1.2 Agent Interface, 82-118行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#2.4 AgentDraft schema, 303-343行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#3.3 Strict Ownership Rules, 632-641行（测试门禁：AgentDraft 含 next_state 等禁用字段时被拒绝）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/control-resolution-plan.md#4. Control Reassignment Decisions, 80行 ARC-03]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/control-resolution-plan.md#5.1 State Write Authority, 88-99行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#0. Contract Layer Invariants, 7-16行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#1.4 AgentDraft schema, 110-136行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#4.2 input/output schema, 514-521行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md#EPIC 0 CONTRACT BOOTSTRAP, 273-305行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#L0 — Contract Bootstrap Layer, 9-21行]

说明：参考质量基准文件 `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/stories/E-01/E-01_story.md` 在当前工作区中不存在，故本 Story 未能对照该文件校验格式，改为严格遵循任务指令中给出的章节结构模板。

## Change Log

- 2026-07-02 21:39：实现 AgentDraft schema、成功/失败 fixture 和标准库契约测试；完成回归验证后提交 review。
- 2026-07-02 22:55：状态登记为 done；最新复审报告确认 Verdict（审计结论）为 PASS、Done Eligibility（完成资格）为 YES，唯一 P2 已分类为 fix-before-wave-closeout（批次收尾前修复），不阻塞当前 Story。

## Dev Agent Record（开发代理记录）

### Agent Model Used

Codex GPT-5

### Debug Log References

- `python -m unittest tests.test_agent_draft_contract -q`：9 tests passed。
- `python -m unittest tests.test_contract_schemas tests.test_domain_event_contract tests.test_session_state_contract tests.test_session_state_fixtures -q`：22 tests passed。
- `python -m unittest discover -q`：31 tests passed。
- `python -m compileall tests superinterviewer -q`：passed。
- `git diff --check`：passed；仅输出 LF/CRLF 工作树提示。
- `mcp__lsp.diagnostics`：未完成，工具返回 `Transport closed`。

### Completion Notes List

- 新增 `AgentDraft` schema，覆盖必填字段、固定 `schema_version`、`agent_id` / `output_type` 枚举、0-1 `SourceRef` / `Confidence` `$ref` 复用。
- 声明 5 个禁用字段、`blocking_error` 且不写事件的 Runtime 行为边界、`source_refs` 非空规则、`audit_summary` 隐私规则和 `content` 委托给 `SkillContract.output_schema` 的占位契约。
- 新增 2 条成功 fixture 和 4 条失败 fixture，覆盖 `next_state`、`event_type`、非法 `agent_id`、`PlannerAgent` / `report` 语义不匹配。
- 新增标准库 unittest 契约测试；未新增第三方依赖，未修改 `common_types.schema.json`、`events.schema.json` 或 `state.schema.json`。
- 状态登记：最新复审报告 `0-4-agent-draft-schema-review-20260702-2245.md` 确认可登记 `done`；P2 `story-index.md` 快照滞后已登记为批次收尾前处理项，不阻塞当前 Story。

### File List

- `_bmad-output/implementation-artifacts/sprint-status.yaml`
- `_bmad-output/implementation-artifacts/stories/0-4-agent-draft-schema.md`
- `superinterviewer/contracts/agent_draft.schema.json`
- `superinterviewer/contracts/fixtures/agent_draft_valid.json`
- `superinterviewer/contracts/fixtures/agent_draft_invalid.json`
- `tests/agent_draft_contract_helpers.py`
- `tests/test_agent_draft_contract.py`
