# 6-2 ReviewerRequirement 声明与各输出类型阻塞条件 fixture — 单 Story 开工预检

> 预检类型：只读审计（read-only preflight）。除本报告外不修改任何文件。
> 预检时间：2026-07-04 20:20。
> 目标 Story：`_bmad-output/implementation-artifacts/stories/6-2-reviewer-requirement-fixtures.md`。

## Verdict：GO

## Story

`6-2-reviewer-requirement-fixtures`（EPIC 6 Skill System，POLICY_LAYER）。
Story 正文状态：`ready-for-dev`（`_bmad-output/implementation-artifacts/stories/6-2-reviewer-requirement-fixtures.md:3`）。
sprint-status：`6-2-reviewer-requirement-fixtures: ready-for-dev`（`_bmad-output/implementation-artifacts/sprint-status.yaml:74`）。
story-index：`ready-for-dev`，阻塞原因"需 SkillContract 与 ReviewResult 结构"（`_bmad-output/implementation-artifacts/stories/story-index.md:57`）。

## Blocking Items

按 P0 / P1 / P2 分级。本次未发现 P0、P1。

### P0

无。

### P1

无。

### P2

| ID | 描述 | 证据 | 处理建议 |
| --- | --- | --- | --- |
| `PF-6-2-P2-1` | 0-6 的 `skill_contract.schema.json` 已在 `$defs/ReviewerRequirement` 定义了与 AC1 完全一致的三字段结构（`output_type` / `requires_reviewer` / `blocking_conditions`）。本 Story 新建 `superinterviewer/skills/reviewer_requirement.py` 时必须**复用/对齐** 0-6 的 `ReviewerRequirement` 定义，不得在 Python 侧另起一套字段名或语义。Story AC1（`6-2-reviewer-requirement-fixtures.md:15`）与 Task 1.1（`:34`）已明确"复用 0-6/0-7 类型，不重复定义 `ReviewResult`"，但未点名"复用 0-6 的 `ReviewerRequirement` 子结构"。若实现时另起字段，将造成 6-6（`review_contract_v1`）与 3-5（`ReviewerAgent` fake harness）消费侧字段漂移。 | 0-6 schema：`superinterviewer/contracts/skill_contract.schema.json:172-214`；6-2 AC1：`6-2-reviewer-requirement-fixtures.md:15`；6-2 Task 1.1：`6-2-reviewer-requirement-fixtures.md:34` | 写入本 Story 执行计划：实现 `ReviewerRequirement` dataclass/类型时，字段名、类型、枚举值必须与 `skill_contract.schema.json#/$defs/ReviewerRequirement` 逐字段对齐；`UnknownOutputTypeError` 的 `output_type` 枚举必须等于 0-6 schema 第 183-191 行的 7 项枚举。 |

> 说明：`PF-6-2-P2-1` 为预检自发现项，非台账登记问题。Story 正文已隐含该约束，本预检仅显式化，不阻塞开工。

## Preconditions Checked（前置 Story 状态与产物证据）

### 硬前置 1：`0-6-skill-contract-schema` — done ✅

- Story 状态：`Status: done`（`_bmad-output/implementation-artifacts/stories/0-6-skill-contract-schema.md:7`）。
- sprint-status：`0-6-skill-contract-schema: done`（`_bmad-output/implementation-artifacts/sprint-status.yaml:33`）。
- story-index：done（`_bmad-output/implementation-artifacts/stories/story-index.md:34`）。
- Dev Agent Record：完整（`0-6-skill-contract-schema.md:158-213`），含 Agent Model Used、Debug Log、Completion Notes、File List。
- File List 声明产物（`0-6-skill-contract-schema.md:196-212`）— 实测存在：
  - `superinterviewer/contracts/skill_contract.schema.json` ✅（Glob 命中）
  - `superinterviewer/contracts/skill_contract_validate.py`（未单独 Glob，但 0-6 File List 与 6-1 复用记录佐证；非本 Story 直接依赖）
  - `superinterviewer/contracts/fixtures/skill_contract/coverage_plan_v1.json`、`question_generation_v1.json`、`backend_feedback_v1.json`、`fact_conflict_v1.json`、`report_generation_v1.json`、`story_card_v1.json`、`review_contract_v1.json`、`_invalid_missing_reviewer_requirement.json`、`_invalid_unknown_skill_id.json` ✅（9 个 fixture 全部 Glob 命中）
- 0-6 schema 内 `ReviewerRequirement` 子结构已存在且字段齐全（`superinterviewer/contracts/skill_contract.schema.json:172-214`），为本 Story AC1 提供复用来源。
- Change Log 记录状态登记完成（`0-6-skill-contract-schema.md:156`）。

### 硬前置 2：`0-7-review-result-schema` — done ✅

- Story 状态：`Status: done`（`_bmad-output/implementation-artifacts/stories/0-7-review-result-schema.md:7`）。
- sprint-status：`0-7-review-result-schema: done`（`_bmad-output/implementation-artifacts/sprint-status.yaml:34`）。
- story-index：done（`_bmad-output/implementation-artifacts/stories/story-index.md:35`）。
- Dev Agent Record：完整（`0-7-review-result-schema.md:133-197`），含 Agent Model Used、Debug Log、Completion Notes、File List。
- File List 声明产物（`0-7-review-result-schema.md:184-197`）— 实测存在：
  - `superinterviewer/contracts/review_result.schema.json` ✅（Glob 命中）
  - `superinterviewer/contracts/fixtures/review_result/accepted.json`、`retryable_error.json`、`blocking_error.json`、`invalid_decision_rejected.json`、`missing_policy_no_hidden_chain_of_thought.json`、`accepted_null_hash.json` ✅（6 个 fixture 全部 Glob 命中）
- `decision` 三态枚举（`accepted`/`retryable_error`/`blocking_error`）与 `policy_checks` 六项子字段已在 0-7 schema 固化，为本 Story fixture 设计提供 policy_checks 对应来源（6-2 Dev Notes 第 60 行明确引用）。
- Change Log 记录状态登记完成（`0-7-review-result-schema.md:131`）。

### 建议顺序前置：`6-1-skill-loader-and-enforcement` — done ✅（非硬阻塞）

- Story 状态：`Status: done`（`_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md:7`）。
- sprint-status：`6-1-skill-loader-and-enforcement: done`（`_bmad-output/implementation-artifacts/sprint-status.yaml:73`）。
- story-index：done（`_bmad-output/implementation-artifacts/stories/story-index.md:56`）。
- 6-2 Dev Notes 明确"6-1 为建议顺序依赖，核心交付物本身不强制要求 6-1 代码已落地，两者可并行"（`6-2-reviewer-requirement-fixtures.md:81`）。
- Dev Agent Record：完整（`6-1-skill-loader-and-enforcement.md:111-166`）。
- File List 产物实测存在：`superinterviewer/skills/errors.py`、`loader.py`、`enforcement.py` ✅；`superinterviewer/skills/fixtures/registry/fixture_skill_v1.json`、`fixtures/skill_loader/{valid_contract,version_mismatch,missing_required_field,disallowed_agent,output_schema_mismatch}.json` ✅（Glob 全部命中）。
- 6-1 已落地 `SkillLoader`，可被本 Story 复用以读取 `SkillContract.reviewer_requirement` 字段（`6-2-reviewer-requirement-fixtures.md:81`）。
- 复审 PASS / Done Eligibility=YES 证据：台账 `_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:75`。

### 前置结论

- 无 `BLOCKED_PREDECESSOR_STATUS`：两个硬前置（0-6、0-7）与一个建议前置（6-1）均为 `done`。
- 无 `BLOCKED_PREDECESSOR_ARTIFACTS`：所有 File List 声明产物实测存在。

## Files Read（实际读取文件）

1. `_bmad-output/implementation-artifacts/stories/6-2-reviewer-requirement-fixtures.md`（目标 Story 全文）
2. `_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md`（台账全文）
3. `_bmad-output/implementation-artifacts/stories/story-index.md`（索引全文）
4. `_bmad-output/implementation-artifacts/sprint-status.yaml`（sprint 状态全文）
5. `_bmad-output/implementation-artifacts/stories/0-6-skill-contract-schema.md`（前置 Story 全文）
6. `_bmad-output/implementation-artifacts/stories/0-7-review-result-schema.md`（前置 Story 全文）
7. `_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md`（前置 Story 全文）
8. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md`（offset 245-269，FA-INV-01~10）
9. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md`（offset 135-169、410-424、515-559）
10. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/control-resolution-plan.md`（offset 115-133，§5.4 Reviewer Requirement）
11. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md`（offset 160-191，EPIC 6）
12. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md`（offset 42-53，L3.S3）
13. `superinterviewer/contracts/skill_contract.schema.json`（全文，核对 ReviewerRequirement 子结构）
14. Glob 核对：`superinterviewer/contracts/fixtures/skill_contract/*.json`、`superinterviewer/contracts/fixtures/review_result/*.json`、`superinterviewer/skills/**/*.py`、`superinterviewer/skills/fixtures/**/*`、`superinterviewer/skills/fixtures/reviewer_requirements/**/*`（最后者为空，符合预期——本 Story 尚未开工）

> 注：`mvp_execution_design.md`、`epics_contract_binding.md`、`execution_graph.md` 全文未逐行读取，仅按 Story 引用精确读取了相关行段；这些行段已足以支撑本 Story 实现判断。

## Evidence（证据，file_path:line_number）

### Story 正文要素提取

- Status：`6-2-reviewer-requirement-fixtures.md:3`（`ready-for-dev`）。
- Acceptance Criteria：`6-2-reviewer-requirement-fixtures.md:14-30`（8 条，AC1~AC8）。
- Tasks：`6-2-reviewer-requirement-fixtures.md:32-48`（5 个 Task，全部 `[ ]` 未完成）。
- Dev Notes：`6-2-reviewer-requirement-fixtures.md:50-104`。
- 依赖前置：`6-2-reviewer-requirement-fixtures.md:79-82`（硬依赖 0-6、0-7；建议 6-1；下游 3-5）。
- 可修改文件位置：`6-2-reviewer-requirement-fixtures.md:64-69`（`superinterviewer/skills/reviewer_requirement.py`、`fixtures/reviewer_requirements/*.json`、`fixtures/reviewer_requirements/cases/*.json`；不得改 0-6/0-7 的 schema）。
- 不得越过的控制边界：`6-2-reviewer-requirement-fixtures.md:71-76`（不保存用户事实、不执行工具、不替代 Agent、不替代 Reviewer）。
- fake/stub/real runtime 策略：`6-2-reviewer-requirement-fixtures.md:84-87`（全程本地 fixture，不依赖模型）。
- 测试方式：`6-2-reviewer-requirement-fixtures.md:89-92`（pytest 单元测试，无网络/模型）。

### AC2 阻塞条件与权威来源逐字段核对（一致 ✅）

- 7 类 output_type 阻塞条件在 `contraction.md:523-533`（§4.3 reviewer requirement）与 `control-resolution-plan.md:121-131`（§5.4 Reviewer Requirement）逐字一致，且与 Story AC2（`6-2-reviewer-requirement-fixtures.md:16-24`）逐字段吻合：
  - `question`：无考点归属、无出题理由、主动引用故事库。
  - `feedback`：无证据引用、岗位范围外评分、保存隐藏思维链。
  - `conflict`：无冲突证据、处理选项无影响说明、绕过 `blocking_issue`。
  - `next_actions`：与当前 `lifecycle_state` 不匹配。
  - `report`：存在未解决事实冲突、无来源追溯、样本不足未标记。
  - `story_card`：未标记 `unreviewed`、无来源会话和题号、事实冲突未处理。
  - `tool_result`：条件需要——影响 state、包含隐私正文、缺少 `source_refs`。
- Story Dev Notes 第 59 行（`6-2-reviewer-requirement-fixtures.md:59`）声明 `contraction.md` 第 523-533 行与 `control-resolution-plan.md` 第 121-131 行必须逐字段一致固化——已核对一致。

### 契约不变量与控制边界核对（与 FA-INV-01~10 一致 ✅）

- 6-2 控制边界声明：POLICY_LAYER（`6-2-reviewer-requirement-fixtures.md:54`、`story-index.md:57`）。
- FA-INV-07（Policy 由 Runtime 强制执行，ReviewerAgent 只返回审查结果）：`final-architecture-v1.md:257`。6-2 Dev Notes 第 62 行明确"本 Story 的声明数据是 Runtime/ReviewerAgent 共同依赖的策略输入，不是执行体"（`6-2-reviewer-requirement-fixtures.md:62`）——一致。
- FA-INV-08（任何框架输出必须先降级为 AgentDraft/ToolResult/ReviewResult）：`final-architecture-v1.md:258`。6-2 不产出框架输出（不产出 `ReviewResult.decision`，只产出声明数据与 fixture），AC6（`6-2-reviewer-requirement-fixtures.md:26`）明确"不得执行任何审查推理、不得调用模型、不得写 events.jsonl/state.json"——一致。
- FA-INV-04（Agent Layer 只拥有 EXECUTION）：`final-architecture-v1.md:254`。6-2 属 POLICY_LAYER 不属 Agent Layer，不执行——一致。
- AC8（`6-2-reviewer-requirement-fixtures.md:29`）："`superinterviewer/skills/` 下与本 Story 相关的代码不 import `storage/`、`tools/`、`runtime/` 实现模块"——与 6-1 AC8（`6-1-skill-loader-and-enforcement.md:27`）一致，符合 POLICY_LAYER 边界。

### Story 引用行号核对（足以支撑执行 ✅）

- `control-resolution-plan.md` 第 121-131 行（§5.4）→ 实测 `control-resolution-plan.md:121-131` 内容为 7 类 output_type 阻塞条件表 ✅。
- `contraction.md` 第 138-160 行（1.5 ReviewResult schema）→ 实测 `contraction.md:138-160` 为字段表 ✅（Dev Notes 第 60 行引用；decision 三态在 `:148`、policy_checks 六项在 `:151-156`）。
- `contraction.md` 第 415-422 行（2.6 ReviewContext definition）→ 实测 `contraction.md:413-424` 为 ReviewContext 表，415-422 覆盖 `validated_draft`/`context_pack`/`skill_contract`/`policy_checks` ✅。
- `contraction.md` 第 523-533 行（4.3 reviewer requirement）→ 实测 `contraction.md:523-533` ✅。
- `final-architecture-v1.md` 第 255-260 行（FA-INV-07、FA-INV-08）→ 实测 `final-architecture-v1.md:255-260` ✅（FA-INV-07 在 257 行、FA-INV-08 在 258 行）。
- `epics_v2-1.md` 第 162-191 行（EPIC 6 完整定义，第 179 行 `review_contract_v1` 声明阻塞条件）→ 实测 `epics_v2-1.md:162-191`，第 179 行原文"`review_contract_v1` 能声明 question、feedback、conflict、next_actions、report、story_card 的阻塞条件" ✅。
- `execution_graph.md` 第 44-52 行（L3.S3 `ReviewerRequirement` 节点）→ 实测 `execution_graph.md:44-52`，第 52 行 L3.S3 ✅。

> 所有引用行号实测命中，无模糊引用。

### 前置产物实测证据

- 0-6 schema：`superinterviewer/contracts/skill_contract.schema.json`（Glob 命中）；`ReviewerRequirement` 子结构在 `:172-214`，已含 `output_type`/`requires_reviewer`/`blocking_conditions` 三字段。
- 0-6 fixture：9 个 JSON 全部 Glob 命中（`superinterviewer/contracts/fixtures/skill_contract/*.json`）。
- 0-7 schema：`superinterviewer/contracts/review_result.schema.json`（Glob 命中）。
- 0-7 fixture：6 个 JSON 全部 Glob 命中（`superinterviewer/contracts/fixtures/review_result/*.json`）。
- 6-1 实现：`superinterviewer/skills/{errors,loader,enforcement}.py` 全部 Glob 命中；6 个 fixture 全部 Glob 命中。
- 本 Story 目标产出目录 `superinterviewer/skills/fixtures/reviewer_requirements/**/*` 当前为空（Glob 未命中）——符合"尚未开工"预期，不构成阻塞。

## Ledger Findings（台账命中分析）

### In Scope Issues（归属 6-2 或 PROCESS-GATE-ALL，触发时机覆盖 preflight）

| Issue ID | 归属 | 触发时机 | 状态 | 对本 preflight 的影响 |
| --- | --- | --- | --- | --- |
| `PHASE-ISSUE-001` | `PROCESS-GATE-ALL` | 每个 Story 的 `done registration` | `OPEN` | 非阻断。台账 §2 明确 `PROCESS-GATE-ALL` 在 `done registration` 阶段才检查证据标准；preflight 阶段不触发。台账 §1 第 12 行："PROCESS-GATE-ALL 表示跨 Story 流程门禁，不归属任何单一实现 Story；每次 done registration 都必须检查。"本预检无需登记证据标准。 |

> 无任何 Issue 归属 `6-2-reviewer-requirement-fixtures`。台账中 6-2 没有专属 P0/P1/P2/ProductDecision 项。

### Out of Scope Issues（不属于 6-2，但需确认不串扰）

| Issue ID | 归属 | 状态 | 与 6-2 的关系 |
| --- | --- | --- | --- |
| `PHASE-ISSUE-013` | `6-6-skill-content-review-contract-v1` | `OPEN` | 6-6 是 `review_contract_v1` 内容 Story，与本 Story（阻塞条件声明 + fixture）职责分离。6-2 Dev Notes 第 73 行明确 fixture 使用占位文本、不依赖 6-6 的真实 prompt。不串扰。 |
| `PHASE-ISSUE-018` | `3-5-reviewer-agent-fake-harness` | `OPEN` | 3-5 是 ReviewerAgent fake harness，消费本 Story 产出的 fixture。台账明确 3-5 review 前需三态可观察样例——这是 3-5 的 done 门禁，不是 6-2 的 preflight 门禁。6-2 的 fixture 正是为 3-5 准备原料（`6-2-reviewer-requirement-fixtures.md:82`）。不阻塞 6-2。 |
| `PHASE-ISSUE-010`~`012`、`014`~`016` | `6-3`~`6-9` 各 Skill 内容 Story | `OPEN` | 各内容 Story 尚未 done，仅阻塞 `3-8-real-model-harness-integration`，不阻塞 6-2。6-2 AC5（`:25`）明确 fixture 不得依赖 6-3~6-9 尚未定义的 prompt/payload 细节。 |
| `PHASE-ISSUE-020`~`025` | `0-1`/`1-3`/`1-4`/`2-1` 等 | `OPEN`/`TRANSFERRED` | 均不归属 6-2，触发时机为各自 Story 的集成/Wave 收尾，与 6-2 的 POLICY_LAYER fixture 工作无字段交集。 |
| `PHASE-ISSUE-026` | `5-2-context-pack-builder` | `RESOLVED` | 已关闭，无影响。 |

###台账命中判定

- P0 命中：无 → 不触发 NO_GO。
- 当前 Story P1 命中：无 → 不触发 NO_GO。
- 当前 Story P2 命中：无（`PF-6-2-P2-1` 为预检自发现项，非台账登记）。
- ProductDecision 命中：无。
- `PHASE-ISSUE-001`（PROCESS-GATE-ALL，OPEN）按台账规则不阻塞 preflight，仅在未来 `done registration` 阶段触发。

## Required During Dev（开发期间必须遵守）

1. **复用 0-6 的 `ReviewerRequirement` 子结构**（对应 `PF-6-2-P2-1`）：实现 `superinterviewer/skills/reviewer_requirement.py` 时，`ReviewerRequirement` 的字段名、类型、`output_type` 枚举必须与 `superinterviewer/contracts/skill_contract.schema.json:172-214` 的 `$defs/ReviewerRequirement` 逐字段对齐，不得在 Python 侧另起字段名。`UnknownOutputTypeError` 的合法 `output_type` 集合必须等于 0-6 schema `:183-191` 的 7 项枚举。
2. **阻塞条件文本逐字固化**：`fixtures/reviewer_requirements/*.json` 中每个 output_type 的 `blocking_conditions` 必须与 `contraction.md:523-533` 与 `control-resolution-plan.md:121-131` 逐字一致，禁止意译或合并（Story Task 2.2，`6-2-reviewer-requirement-fixtures.md:38`）。
3. **fixture 占位文本隔离**：所有成功/阻塞 fixture 使用占位业务文本，不得引用 6-3~6-9 尚未定义的真实 Skill prompt/payload，也不得复制真实简历/回答/故事库正文（AC5、Dev Notes `:73`、`:86-87`）。
4. **不越权 import**：`superinterviewer/skills/reviewer_requirement.py` 不得 import `storage/`、`tools/`、`runtime/` 实现模块（AC8，`:29`）。
5. **不产出 ReviewResult**：本 Story 只产出声明数据与 fixture，不产出 `ReviewResult.decision`、不调用模型、不写 `events.jsonl`/`state.json`（AC6、`:26`）。
6. **done registration 阶段**：完成时须按 `PHASE-ISSUE-001`（PROCESS-GATE-ALL）登记证据标准（复审 PASS / Done Eligibility=YES / Allowed Status Transition=review -> done），与本批次已 done 的 5-1/5-2/6-1 一致。
7. **6-6 接口预留**：6-2 完成后被 6-6（`review_contract_v1`）与 3-5（`ReviewerAgent` fake harness）消费，fixture 结构应贴近 `ReviewContext`（`contraction.md:413-424`）以便复用（Dev Notes `:61`）。

## Execution Advice（是否允许进入 bmad-dev-story）

**允许进入 `bmad-dev-story`。**

- Verdict 为 `GO`：两个硬前置（0-6、0-7）均已 `done` 且产物实测存在；建议前置 6-1 已 `done`；Story 正文 AC、Tasks、文件位置、控制边界、fake/stub 策略、引用行号均完整且与权威文档逐字段一致；台账无 P0/P1 命中当前 Story，PROCESS-GATE-ALL 在 preflight 阶段不触发。
- `PF-6-2-P2-1` 为预检自发现项，Story 正文 AC1/Task 1.1 已隐含约束，仅需在执行计划中显式化为"复用 0-6 `ReviewerRequirement` 子结构"约束，不阻塞开工。
- 开发者进入 `bmad-dev-story` 时须将本报告"Required During Dev"7 条纳入执行计划，并在实现完成后按 `PHASE-ISSUE-001` 登记证据标准。
