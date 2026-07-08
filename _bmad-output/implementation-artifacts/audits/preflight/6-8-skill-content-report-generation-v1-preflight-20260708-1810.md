# Story 6-8 开工预检报告（Implementation Readiness Preflight）

- 目标 Story：`6-8-skill-content-report-generation-v1`
- 预检类型：单 Story 只读开工预检（不修改任何文件，仅产出本报告）
- 预检时间：2026-07-08 18:10
- 工作区：`D:\Code\SuperInterviewer`
- 预检基线分支：`codex-1-5-real-eventstore-regression`
- **Verdict：CONDITIONAL_GO**

---

## 0. 结论速览

| 项 | 值 |
| --- | --- |
| Verdict | **CONDITIONAL_GO** |
| Story | `6-8-skill-content-report-generation-v1`（report_generation_v1 Skill 内容定义） |
| Story Status | `ready-for-dev`（`6-8-skill-content-report-generation-v1.md:3`；`sprint-status.yaml:84`；`story-index.md:68`） |
| 控制边界 | POLICY_LAYER（内容定义层），只声明 prompt template + output payload schema + fixture，不执行模型/Agent/状态/事件（`6-8-...md:51-53`） |
| P0 阻断 | 无 |
| P1 阻断 | 无 |
| P2 命中（当前 Story） | 1 条：`PHASE-ISSUE-015`（OPEN，归属 6-8）→ 触发 CONDITIONAL_GO |
| 前置 Story 核对 | 硬前置 `6-1` = done，产物实测存在；建议参考 `6-2` = done，产物实测存在；6-3~6-7 内容目录实测存在（约定可循） |
| 控制边界 vs FA-INV-01~10 | 一致，无越界 |
| 是否允许进入 `bmad-dev-story` | **是（有条件）**：须把"Required During Dev"写入本 Story 执行计划后再开工 |

> 非 GO 的唯一原因：台账 `PHASE-ISSUE-015`（P2，OPEN，归属 6-8）命中当前 Story。其阻断规则只约束"`3-6` 真实模型切换不得在 6-8 done 前标完成"，不阻塞 6-8 开工；但按预检规则"命中当前 Story 的 P2 → CONDITIONAL_GO，且必须写入本 Story 执行计划"，定级为 CONDITIONAL_GO。

---

## 1. Ledger Findings（台账命中）

台账来源：`_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md`。

| Issue ID | 归属 Story | 状态 | 等级 | 触发时机 | 是否影响 6-8 开工 | 说明 |
| --- | --- | --- | --- | --- | --- | --- |
| `PHASE-ISSUE-015` | `6-8-skill-content-report-generation-v1` | `OPEN` | **P2** | 6-8 preflight、dev、review、done registration | **影响（P2 → CONDITIONAL_GO）** | `phase-issue-ledger.md:40`。必须动作：补齐报告生成 Skill 内容并证明支撑 ReportAgent 报告草稿。阻断规则：6-8 未 done 时，不得把 `3-6` 的真实模型切换标为完成。**该阻断只锁 done-registration 侧（3-6 真实模型切换），不锁 6-8 dev 启动**；其"必须动作"本身就是 6-8 的交付物。 |
| `PHASE-ISSUE-001` | `PROCESS-GATE-ALL` | `OPEN` | 流程门禁（非 P0/P1） | 每个 Story 的 done registration | 不影响开工 | `phase-issue-ledger.md:26`。仅要求 done-registration 写明证据标准（复审 `PASS`/`Done Eligibility=YES`/`Allowed Status Transition=review -> done`）。6-1~6-7 均已按此标准登记，非阻断，延后到 6-8 done-registration。 |
| `PHASE-ISSUE-016` | `6-9-skill-content-story-card-v1` | `OPEN` | P2 | 6-9 preflight、dev、review、done registration | 不影响（Out of Scope） | `phase-issue-ledger.md:41`。归属 6-9，与 6-8 无依赖关系。 |
| `PHASE-ISSUE-029` | `runtime/fake-harness-ui-polish-follow-up` | `OPEN` | 体验修复 follow-up | follow-up preflight/dev/review | 不影响（Out of Scope） | `phase-issue-ledger.md:54`。明确"不阻塞 `3-6-report-agent-fake-harness`"，与 6-8 无依赖。 |
| 其余 `PHASE-ISSUE-002~014`、`017~028` | 各归属 Story | `RESOLVED`/`TRANSFERRED` | — | — | 不影响 | 均已用证据关闭或转入后续集成，无 OPEN 项落在 6-8。 |

**台账命中判定**：无 P0；无当前 Story 的 P1；命中当前 Story 的 P2 一条（`PHASE-ISSUE-015`）。按规则 → **CONDITIONAL_GO**，须把该 P2 写入执行计划（见 §5 Required During Dev）。

---

## 2. Preconditions Checked（前置 Story 状态与产物证据）

> 规则：不允许只看 sprint-status 状态；必须逐项核对前置 Story 是否 done，并核对 Dev Agent Record、File List 与实际产物是否存在。

### 2.1 硬前置：`6-1-skill-loader-and-enforcement`（SkillLoader 加载与强制校验）

| 检查项 | 结果 | 证据 |
| --- | --- | --- |
| Story Status | done | `6-1-skill-loader-and-enforcement.md:7`；`sprint-status.yaml:77`；`story-index.md:61` |
| Dev Agent Record | 存在且完整 | `6-1-...md:111-151`（Context Reference / Agent Model Used / Debug Log / Completion Notes / Status Registration） |
| File List | 存在 | `6-1-...md:153-166` |
| 产物：`superinterviewer/skills/loader.py` | 实测存在 | `superinterviewer/skills/loader.py:1-77`（`SkillLoader.load` 默认读 `fixtures/registry/*.json`，非递归 glob） |
| 产物：`superinterviewer/skills/enforcement.py` | 实测存在 | Glob 命中 `superinterviewer\skills\enforcement.py` |
| 产物：`superinterviewer/skills/errors.py` | 实测存在 | Glob 命中 `superinterviewer\skills\errors.py` |
| 产物：`fixtures/registry/fixture_skill_v1.json` | 实测存在 | Glob 命中 `superinterviewer\skills\fixtures\registry\fixture_skill_v1.json` |
| 产物：`fixtures/skill_loader/*.json`（5 类） | 实测存在 | Glob 命中 `valid_contract.json`/`version_mismatch.json`/`missing_required_field.json`/`disallowed_agent.json`/`output_schema_mismatch.json` |
| 完成证据（复审 + 登记） | PASS / Done Eligibility=YES / review->done | `phase-issue-ledger.md:78`（代码提交 `8af0e9c`，完成登记报告 `6-1-...-done-registration-20260704-2008.md`） |

**结论**：硬前置满足，无 `BLOCKED_PREDECESSOR_STATUS`，无 `BLOCKED_PREDECESSOR_ARTIFACTS`。

### 2.2 建议参考前置：`6-2-reviewer-requirement-fixtures`（report 阻塞条件 fixture）

| 检查项 | 结果 | 证据 |
| --- | --- | --- |
| Story Status | done | `6-2-reviewer-requirement-fixtures.md:7`；`sprint-status.yaml:78`；`story-index.md:62` |
| Dev Agent Record / File List | 存在 | `6-2-...md:115-184` |
| 产物：`superinterviewer/skills/reviewer_requirement.py` | 实测存在 | Glob 命中 |
| 产物：`fixtures/reviewer_requirements/report.json` | 实测存在，阻塞条件与 6-8 AC8 引用一致 | `superinterviewer/skills/fixtures/reviewer_requirements/report.json:4-8`：`["存在未解决事实冲突","无来源追溯","样本不足未标记"]`，与 `contraction.md:531`、`control-resolution-plan.md:129` 逐字一致 |

**结论**：6-8 失败 fixture 的阻塞条件口径有权威来源且已固化，可直接对齐。

### 2.3 约定参考前置：`6-3`~`6-7`（已 done 的 Skill 内容 Story）

| Story | Status | skill_content 目录产物（实测） |
| --- | --- | --- |
| `6-3-skill-content-coverage-plan-v1` | done（`sprint-status.yaml:79`） | `skill_content/coverage_plan_v1/`：`prompt_template.md`、`output_schema.json`、`contract.json`、`success_example.json`、2 个 failure fixture |
| `6-4-skill-content-question-generation-v1` | done（`sprint-status.yaml:80`） | `skill_content/question_generation_v1/`：`prompt_template.md`、`output_schema.json`、`contract.json`、2 个 success、2 个 failure |
| `6-5-skill-content-backend-feedback-v1` | done（`sprint-status.yaml:81`） | `skill_content/backend_feedback_v1/`：`prompt_template.md`、`output_schema.json`、`contract.json`、`success_example.json`、2 个 failure |
| `6-6-skill-content-review-contract-v1` | done（`sprint-status.yaml:82`） | `skill_content/review_contract_v1/`：`prompt_template.md`、`output_schema.json`、`contract.json`、success、2 个 failure |
| `6-7-skill-content-fact-conflict-v1` | done（`sprint-status.yaml:83`） | `skill_content/fact_conflict_v1/`：`prompt_template.md`、`output_schema.json`、`contract.json`、2 个 success、2 个 failure |

**最直接对标**：`6-7`（同为"剩余 3 个 Skill"之一，最近 done）。其 `contract.json` 实测：
- `skill_id="fact_conflict_v1"`、`version="skill_contract.v1"`、`task_type="conflict"`、`allowed_agents=["ConflictAgent"]`（`superinterviewer/skills/fixtures/skill_content/fact_conflict_v1/contract.json:2-4,255-257`）
- `output_schema.content_schema` 为完整 JSON Schema，含 `additionalProperties:false`、`$id`、`x-runtime_mapping`（`fact_conflict_v1/output_schema.json:1-17`）
- `reviewer_requirement` 为 7 元素数组，仅本 skill 对应 `output_type` 填 blocking_conditions（`fact_conflict_v1/contract.json:278-318`）

**6-8 目标目录**：`skill_content/report_generation_v1/` **尚未存在**（Glob 未命中），与 `ready-for-dev` 一致。

**0-6 占位契约**：`superinterviewer/contracts/fixtures/skill_contract/report_generation_v1.json` 已存在，为 0-6 所有的 PLACEHOLDER_ONLY 骨架（`contracts/fixtures/skill_contract/report_generation_v1.json:15,18`），`version="skill_contract.v1"`（`:3`）、`task_type="report"`（`:4`）、`allowed_agents=["ReportAgent"]`（`:19-21`）、`reviewer_requirement.report.blocking_conditions=[]`（`:47`，待 6-8 填）。该文件属 0-6，6-8 **不得修改**，但其结构是 6-8 `contract.json` 的模板骨架。

### 2.4 SkillLoader 加载路径核对（Task 4 可行性）

6-8 Task 4 要求"组装为完整 SkillContract 实例，确保能被 6-1 的 SkillLoader 正确加载"。核对 6-7 测试加载方式：

- `tests/test_skill_content_fact_conflict.py:13` 导入 `SkillLoader`；
- `tests/test_skill_content_fact_conflict.py:131-135`：将 `skill_content/fact_conflict_v1/contract.json` 拷入临时 `registry_dir`，再 `SkillLoader(registry_dir).load("fact_conflict_v1")`。

即：6-1 `SkillLoader` 默认读 `fixtures/registry/*.json`（仅占位 `fixture_skill_v1`），真实 Skill 通过测试侧把 `contract.json` 拷入临时 registry_dir 加载（`superinterviewer/skills/loader.py:15-16,45-51`）。**6-8 沿用同一模式即可，无需修改 `loader.py`/`enforcement.py`/默认 registry**，落在 6-8 声明的可修改文件范围内。

### 2.5 非 3-8 硬前置声明核对

6-8 不是 `3-8-real-model-harness-integration`，3-8 专项规则不适用。但核对非阻塞声明：
- `epics_v2-1.md:565-570`：真实模型接入前必须完成的 4 个核心 Skill = `coverage_plan_v1`/`question_generation_v1`/`backend_feedback_v1`/`review_contract_v1`，**不含 `report_generation_v1`**。
- `epics_v2-1.md:572`：剩余 3 个 Skill（`fact_conflict_v1`/`report_generation_v1`/`story_card_v1`）可在对应 Agent Story 之前补齐。
- `6-8-...md:11,89` 与 `story-index.md:68,119`：6-8 只阻塞 `3-6` 真实模型切换，不阻塞 `3-8`。

**结论**：非阻塞声明与权威文档一致，无 `NO_GO`。

---

## 3. In Scope Issues（当前 Story 范围内问题，均为 P2 非阻塞）

以下均为实现约定/口径类 P2 建议（IN_SCOPE_FOR_DEV），不影响开工判断，但须在 dev 阶段对齐。

| ID | 等级 | 问题 | 证据 | 处理建议 |
| --- | --- | --- | --- | --- |
| IS-1 | P2 | Task 4 写"`version=v1`"措辞歧义 | `6-8-...md:46` | 契约顶层 `version` 字段须为 `"skill_contract.v1"`（`superinterviewer/skills/loader.py:17,41` 期望版本；`contracts/fixtures/skill_contract/report_generation_v1.json:3`；`fact_conflict_v1/contract.json:3`）。"v1"是 skill 内容版本后缀（已编码进 `skill_id` `report_generation_v1`），不是契约 `version` 字段值。 |
| IS-2 | P2 | `output_schema` 草稿用 `"not":{"required":[...]}` 简化写法 | `6-8-...md:227` | 应对标前置约定：完整 JSON Schema + `additionalProperties:false` + `$id` + `x-runtime_mapping`（映射到 `report_generated` payload：`report_id`/`path`/`sample_limitations`），见 `fact_conflict_v1/output_schema.json:1-17`、`contraction.md:571`。 |
| IS-3 | P2 | Dev Notes 未穷举 `contract.json` 全部 SkillContract 字段 | `6-8-...md:65-73` | 须按 0-6 schema + 0-6 占位骨架补齐 `task_type`/`input_schema`/`tool_policy`/`privacy_policy`/`reviewer_requirement`(7 元素数组，`report` 项填 3 条 blocking_conditions)/`source_ref_policy`/`blocking_conditions`。直接以 `contracts/fixtures/skill_contract/report_generation_v1.json:1-68` 为骨架，`reviewer_requirement.report.blocking_conditions` 填 `["存在未解决事实冲突","无来源追溯","样本不足未标记"]`（对齐 `report.json:4-8`、`contraction.md:531`）。 |
| IS-4 | P2 | Task 3 计划 2 个 failure fixture，但内联示例把两类违规合并成 1 个 | `6-8-...md:44-45` vs `6-8-...md:342-406` | AC8 仅要求 ≥1 个失败 fixture（`6-8-...md:29`）。建议按 Task 3 拆为 2 个独立 fixture（各命中一条阻塞条件）；可视情补第 3 个覆盖"无来源追溯"，以穷尽 `contraction.md:531` 三条 report 阻塞条件。非阻塞。 |
| IS-5 | P2 | 0-6 占位契约 `contracts/fixtures/skill_contract/report_generation_v1.json` 已存在 | `contracts/fixtures/skill_contract/report_generation_v1.json:1-68` | 该文件属 0-6，6-8 **不得修改**（`6-8-...md:73` 已声明不得改 6-1 所有文件；同理不得改 0-6 所有文件）。真实内容落 `skill_content/report_generation_v1/`。边界提醒，非阻塞。 |

---

## 4. Out of Scope Issues（不在 6-8 范围内）

| Issue | 归属 | 状态 | 与 6-8 关系 |
| --- | --- | --- | --- |
| `PHASE-ISSUE-016`（story_card_v1 内容占位） | 6-9 | OPEN | 无依赖；6-9 独立 |
| `PHASE-ISSUE-029`（runtime/fake harness token 泄漏到 UI） | runtime/fake-harness-ui-polish-follow-up | OPEN | 明确不阻塞 3-6/6-8（`phase-issue-ledger.md:54`） |
| `3-8-real-model-harness-integration` 保持 blocked | 3-8 | blocked | 6-8 非 3-8 硬前置（`epics_v2-1.md:565-572`）；3-8 解锁属独立 Sprint Planning 决策，不由 6-8 推进 |

---

## 5. Required During Dev（必须写入本 Story 执行计划）

1. **`PHASE-ISSUE-015`（P2，OPEN，归属 6-8）**：dev 阶段交付 `report_generation_v1` 完整内容（prompt template + output payload schema + 成功/失败 fixture + 完整 `SkillContract` 实例）；done-registration 阶段登记复审 `PASS`/`Done Eligibility=YES`/`Allowed Status Transition=review -> done` + fixture/test 证据 + 代码提交，并把完成证据写回台账 `PHASE-ISSUE-015`（`phase-issue-ledger.md:40`）。**在 6-8 done 之前，不得把 `3-6-report-agent-fake-harness` 的真实模型切换标为完成**。
2. **`PHASE-ISSUE-001`（PROCESS-GATE-ALL，OPEN，非阻断）**：done-registration 阶段写明证据标准（复审 PASS / Done Eligibility=YES / Allowed Status Transition=review -> done），延后处理。
3. **对齐前置约定（IS-1~IS-5）**：
   - `contract.json` 顶层 `version="skill_contract.v1"`（非 "v1"）；`task_type="report"`；`allowed_agents=["ReportAgent"]`。
   - `output_schema.json` 用完整 JSON Schema + `additionalProperties:false` + `$id` + `x-runtime_mapping`（映射 `report_generated` payload `report_id`/`path`/`sample_limitations`，`contraction.md:571`）。
   - `contract.json` 以 `contracts/fixtures/skill_contract/report_generation_v1.json:1-68` 为骨架补齐全部字段；`reviewer_requirement.report.blocking_conditions` 与 `report.json:4-8`、`contraction.md:531` 逐字一致。
   - 按 Task 3 产 2 个独立 failure fixture（`failure_example_unresolved_conflict.json`、`failure_example_sample_insufficient_unmarked.json`），可视情补"无来源追溯"。
   - 不修改 0-6 占位契约、不修改 6-1 `loader.py`/`enforcement.py`/默认 registry。
4. **SkillLoader 加载验证**：沿用 `tests/test_skill_content_fact_conflict.py:131-135` 模式（拷 `contract.json` 入临时 registry_dir → `SkillLoader(registry_dir).load("report_generation_v1")`），证明可被 6-1 正确加载与校验。
5. **静态红线检查（AC9 / Dev Notes）**：schema 与全部 fixture 不得出现 `next_state`/`state_change`/`transition`/`commit_intent`/`event_type`，也不得出现 `lifecycle_state`/`completed`/`report.status` 等状态快照字段（`6-8-...md:77-78,98`）；`superinterviewer/skills/` 代码不得 import `storage/`/`tools/`/`runtime/` 实现模块（6-1 AC8 边界，`6-1-...md:26`）。
6. **集成测试延后**：报告生成的集成测试延后到 EPIC 3 Story（`3-6` 真实模型切换）执行；本 Story 只做内容定义与 SkillLoader 加载/校验级测试（`6-8-...md:100`）。

---

## 6. 控制边界核对（vs FA-INV-01~10）

权威不变量：`final-architecture-v1.md:251-260`（FA-INV-01~10）。

| 不变量 | 要求 | 6-8 Story 声明 | 一致性 |
| --- | --- | --- | --- |
| FA-INV-04 | Agent Layer 只拥有 EXECUTION（`final-architecture-v1.md:254`） | 6-8 只定义 Skill 内容（prompt+schema+fixture），不实现 Agent 执行；ReportAgent 执行属 3-6（`6-8-...md:53,57`） | 一致 |
| ReportAgent 输出边界 | 只输出 `report.md` 草稿；不把会话转为 `completed`（`final-architecture-v1.md:113`；`mvp_execution_design.md:114`） | AC4 显式声明（`6-8-...md:21`）；Dev Notes 红线（`6-8-...md:58-59`） | 一致 |
| FA-INV-07 | Policy 由 Runtime 强制执行，ReviewerAgent 只返回结果（`final-architecture-v1.md:257`） | 6-8 为策略声明层，不执行策略、不产 ReviewResult | 一致 |
| FA-INV-08 | 框架输出须先降级为 AgentDraft/ToolResult/ReviewResult（`final-architecture-v1.md:258`） | schema 映射 `AgentDraft.content`（`output_type=report`）（`6-8-...md:23-24`） | 一致 |
| FA-INV-09 | `events.jsonl` 事实源，`state.json` 可重建快照（`final-architecture-v1.md:259`） | 6-8 不写事件/状态；`report_generated` 由 Runtime 提交（`6-8-...md:60,82`） | 一致 |
| FA-INV-10 | `blocking_issue=fact_conflict` 正交阻塞（`final-architecture-v1.md:260`） | 失败 fixture 含未解决冲突场景（`6-8-...md:44,406`） | 一致 |
| 禁用字段 | 不得含 `next_state`/`state_change`/`transition`/`commit_intent`/`event_type`（`final-architecture-v1.md:117`；`mvp_execution_design.md:118`） | AC9 显式禁止（`6-8-...md:29,77`） | 一致 |
| 只允许一次 | `report_generated` 只允许一次，幂等由 Runtime 基于 `generated_event_id`（`contraction.md:571`） | AC5 声明由 Runtime 负责幂等，本 Skill 不判断（`6-8-...md:22,60,82`） | 一致 |
| 生成报告前置 | 只允许在 `pending_report` 且 `blocking_issue=null` 时执行（`mvp_execution_design.md:586`） | AC3 声明前置由 Runtime StateGuard 校验，prompt 只声明输入已满足（`6-8-...md:20,63,82`） | 一致 |

**结论**：6-8 控制边界与 FA-INV-01~10 完全一致，无越界。

---

## 7. Story 引用充分性核对

| 引用 | 行号 | 实测 | 是否足以支撑执行 |
| --- | --- | --- | --- |
| `final-architecture-v1.md` 第 113 行 ReportAgent 输出边界 | `6-8-...md:21,58` | `final-architecture-v1.md:113` ✓ | 是 |
| `final-architecture-v1.md` 第 254 行 FA-INV-04 | `6-8-...md:57` | `final-architecture-v1.md:254` ✓ | 是 |
| `mvp_execution_design.md` 第 114 行 ReportAgent 边界 | `6-8-...md:21,59` | `mvp_execution_design.md:114` ✓ | 是 |
| `mvp_execution_design.md` 第 584-590 行 生成报告子流程 | `6-8-...md:63` | `mvp_execution_design.md:584-590` ✓ | 是 |
| `contraction.md` 第 552 行 source_ref policy(report) | `6-8-...md:61` | `contraction.md:552` ✓ | 是 |
| `contraction.md` 第 571 行 report_generated payload/只允许一次 | `6-8-...md:25,60` | `contraction.md:571` ✓ | 是 |
| `control-resolution-plan.md` 第 129 行 report 阻塞条件 | `6-8-...md:29` | `control-resolution-plan.md:129` ✓ | 是 |
| `prd-rewritten-v2.1.md` 第 370-381 行 FR-25 | `6-8-...md:16,62` | `prd-rewritten-v2.1.md:370-381` ✓（378=先解决冲突，379=样本不足标准，381=报告结构九项） | 是 |
| `prd-rewritten-v2.1.md` 第 375-378 行 前置条件 | `6-8-...md:20` | `prd-rewritten-v2.1.md:375-378` ✓ | 是 |
| `prd-rewritten-v2.1.md` 第 379 行 样本不足判定 | `6-8-...md:19,406` | `prd-rewritten-v2.1.md:379` ✓ | 是 |
| `epics_v2-1.md` 第 572 行 剩余 3 Skill 非阻塞 3-8 | `6-8-...md:11` | `epics_v2-1.md:572` ✓ | 是 |

**结论**：全部行号引用实测命中，语义与 AC 一致；无模糊引用影响实现判断。唯一措辞歧义为 Task 4 "version=v1"（IS-1，P2，已有前置约定可消歧，不阻塞）。

---

## 8. Files Read（实际读取文件）

必读输入文件（全部已读）：
1. `_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md`（全文，含 §3 问题清单 + §4 更新记录）
2. `_bmad-output/implementation-artifacts/stories/story-index.md`
3. `_bmad-output/implementation-artifacts/stories/6-8-skill-content-report-generation-v1.md`
4. `_bmad-output/implementation-artifacts/sprint-status.yaml`
5. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md`
6. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md`（§100-129、§575-599）
7. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md`
8. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md`（§540-584）
9. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md`（§516-575）
10. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_contract_binding.md`

前置 Story 与产物（已读）：
11. `_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md`
12. `_bmad-output/implementation-artifacts/stories/6-2-reviewer-requirement-fixtures.md`
13. `superinterviewer/skills/loader.py`
14. `superinterviewer/skills/fixtures/reviewer_requirements/report.json`
15. `superinterviewer/skills/fixtures/skill_content/fact_conflict_v1/contract.json`
16. `superinterviewer/skills/fixtures/skill_content/fact_conflict_v1/output_schema.json`
17. `superinterviewer/contracts/fixtures/skill_contract/report_generation_v1.json`

交叉引用核对（已读，Story AC 依赖）：
18. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/prd-rewritten-v2.1.md`（§365-386 FR-25）
19. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/control-resolution-plan.md`（§118-135）

Glob/Grep 核对：
- `superinterviewer/skills/**` 全量结构（确认 6-1/6-2 产物、6-3~6-7 内容目录、6-8 目标目录尚未存在）
- `tests/test_skill_content_fact_conflict.py` SkillLoader 加载模式（§131-135）

---

## 9. Evidence 汇总（file_path:line_number）

- Story 状态：`6-8-skill-content-report-generation-v1.md:3`、`sprint-status.yaml:84`、`story-index.md:68`
- 硬前置 6-1 done：`6-1-skill-loader-and-enforcement.md:7`、`sprint-status.yaml:77`、`phase-issue-ledger.md:78`
- 6-1 产物：`superinterviewer/skills/loader.py:15-16,45-51`、`superinterviewer/skills/loader.py:17,41`（期望版本 `skill_contract.v1`）
- 建议前置 6-2 done：`6-2-reviewer-requirement-fixtures.md:7`、`sprint-status.yaml:78`
- 6-2 report 阻塞条件：`superinterviewer/skills/fixtures/reviewer_requirements/report.json:4-8`
- 前置约定（6-7）：`superinterviewer/skills/fixtures/skill_content/fact_conflict_v1/contract.json:2-4,255-257,278-318`、`superinterviewer/skills/fixtures/skill_content/fact_conflict_v1/output_schema.json:1-17`
- 0-6 占位骨架：`superinterviewer/contracts/fixtures/skill_contract/report_generation_v1.json:3,15,18,19-21,47`
- SkillLoader 加载模式：`tests/test_skill_content_fact_conflict.py:13,131-135`
- FA-INV-01~10：`final-architecture-v1.md:251-260`（FA-INV-04 `:254`、FA-INV-07 `:257`、FA-INV-08 `:258`、FA-INV-09 `:259`、FA-INV-10 `:260`）
- ReportAgent 输出边界：`final-architecture-v1.md:113`、`mvp_execution_design.md:114`
- 生成报告子流程：`mvp_execution_design.md:584-590`（前置 `:586`、只允许一次 `:590`）
- report_generated payload/只允许一次：`contraction.md:571`
- source_ref policy(report)：`contraction.md:552`
- report 阻塞条件：`contraction.md:531`、`control-resolution-plan.md:129`
- FR-25：`prd-rewritten-v2.1.md:370-381`（`:378` 先解决冲突、`:379` 样本不足标准、`:381` 报告结构九项）
- 非阻塞 3-8：`epics_v2-1.md:565-572`
- 台账命中：`phase-issue-ledger.md:40`（PHASE-ISSUE-015，6-8，OPEN，P2）、`phase-issue-ledger.md:26`（PHASE-ISSUE-001，PROCESS-GATE-ALL）、`phase-issue-ledger.md:41`（PHASE-ISSUE-016，6-9）、`phase-issue-ledger.md:54`（PHASE-ISSUE-029，follow-up）

---

## 10. Execution Advice（是否允许进入 bmad-dev-story）

**允许进入 `bmad-dev-story`，但有条件（CONDITIONAL_GO）。**

进入前须把 §5 "Required During Dev" 全部写入本 Story 执行计划，重点是：
1. 把 `PHASE-ISSUE-015`（P2，OPEN）登记为本 Story 的跟踪项，明确"6-8 done 前不得把 3-6 真实模型切换标完成"，并在 done-registration 写回证据。
2. 以 0-6 占位骨架 `contracts/fixtures/skill_contract/report_generation_v1.json` + 前置 6-7 `fact_conflict_v1/contract.json` 为模板，落地 `skill_content/report_generation_v1/` 下 6 个文件（prompt_template.md、output_schema.json、success_example.json、2 个 failure_example、contract.json）。
3. 顶层 `version="skill_contract.v1"`（非 "v1"）；`output_schema` 用完整 JSON Schema + `x-runtime_mapping`；`reviewer_requirement.report.blocking_conditions` 对齐 `report.json:4-8`。
4. 沿用 `tests/test_skill_content_fact_conflict.py:131-135` 模式验证 SkillLoader 可加载性；不修改 6-1/0-6 文件。
5. 静态红线：fixture/schema 不含禁用字段与状态快照字段。

**若 Verdict 非 GO，不得建议执行实现**——本报告为 CONDITIONAL_GO，故允许在满足上述条件后进入实现；不得在条件未写入执行计划前开工。
