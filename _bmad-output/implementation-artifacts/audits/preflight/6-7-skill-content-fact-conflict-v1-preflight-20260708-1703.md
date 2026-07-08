# Story 6-7 开工预检（Preflight）

- 目标 Story：`6-7-skill-content-fact-conflict-v1`
- 预检类型：单 Story 开工预检（只读审计，除本报告外不修改任何文件）
- 预检时间：2026-07-08 17:03
- 工作区：`D:\Code\SuperInterviewer`

---

## Verdict：CONDITIONAL_GO

> 不是无条件 GO。允许进入 `bmad-dev-story` 的前置条件见 §Execution Advice；在 P1 项未落地、P2/PROCESS-GATE 项未写入执行计划前，不得直接开始实现。

## Story：6-7-skill-content-fact-conflict-v1

---

## 1. 目标 Story 提取

| 项 | 值 | 证据 |
| --- | --- | --- |
| Status | `ready-for-dev` | `_bmad-output/implementation-artifacts/stories/6-7-skill-content-fact-conflict-v1.md:3`；`sprint-status.yaml:83`；`story-index.md:67` |
| 控制边界 | POLICY_LAYER（内容定义，只声明协议不执行） | `6-7-...md:55-57` |
| 硬依赖前置 | `6-1-skill-loader-and-enforcement` | `6-7-...md:90`；`story-index.md:67` |
| 建议参考 | `6-2-reviewer-requirement-fixtures`（已固化 conflict 阻塞条件） | `6-7-...md:91` |
| 可修改/新增文件 | `superinterviewer/skills/fixtures/skill_content/fact_conflict_v1/` 下 `prompt_template.md`、`output_schema.json`、`success_example_detect.json`、`success_example_resolve.json`、`failure_example_bypass_blocking_issue.json`、`contract.json` | `6-7-...md:71-76` |
| 不得修改 | `superinterviewer/skills/loader.py`、`enforcement.py`（6-1 所有） | `6-7-...md:77` |
| 不得越过控制边界 | 输出不得携带 `next_state`/`state_change`/`transition`/`commit_intent`/`event_type`；不得携带 `blocking_issue`（无论 `fact_conflict` 还是 `null`）；不保存用户事实；不执行工具；不替代 Agent/Runtime | `6-7-...md:81-86` |
| fake/stub/real 策略 | 本 Story 不做模型调用；fixture 用于 6-1 SkillLoader 加载测试 + `3-4` fake harness 阶段固定输出 | `6-7-...md:96-97` |
| 非阻塞声明 | 不是 `3-8` 硬前置；只阻塞 `3-4` 真实模型切换 | `6-7-...md:11`、`:93`、`:370`；`epics_v2-1.md:565-572` |

Acceptance Criteria 见 `6-7-...md:13-35`；Tasks 见 `6-7-...md:37-51`；Dev Notes 见 `6-7-...md:53-104`。

---

## 2. Preconditions Checked（前置 Story 状态与产物证据）

### 2.1 硬依赖 `6-1-skill-loader-and-enforcement` —— DONE，产物齐全

- 状态：`done`（`sprint-status.yaml:77`；`story-index.md:61`；台账 done-registration 2026-07-04 20:08，`phase-issue-ledger.md:78`）。
- 完成证据：复审 `PASS` / `Done Eligibility=YES` / `Allowed Status Transition=review -> done`，报告 `_bmad-output/implementation-artifacts/audits/code-review/6-1-skill-loader-and-enforcement-re-review-20260704-1953.md`；完成登记 `_bmad-output/implementation-artifacts/audits/status/6-1-skill-loader-and-enforcement-done-registration-20260704-2008.md`（两文件实测存在）。
- Dev Agent Record / File List 已填写（非“待填写”）：`_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md:43-56` 列出 `errors.py`、`loader.py`、`enforcement.py`、`fixtures/registry/fixture_skill_v1.json`、`fixtures/skill_loader/*.json`、`tests/test_skill_loader.py`。
- 实际产物实测存在：
  - `superinterviewer/skills/loader.py`、`superinterviewer/skills/enforcement.py`、`superinterviewer/skills/errors.py`、`superinterviewer/skills/reviewer_requirement.py`。
  - `superinterviewer/skills/fixtures/skill_loader/{valid_contract,version_mismatch,missing_required_field,disallowed_agent,output_schema_mismatch}.json`、`superinterviewer/skills/fixtures/registry/fixture_skill_v1.json`。
- SkillLoader 加载契约的机制已确认（6-7 Task 4 依赖此机制，且不得修改 loader）：
  - `superinterviewer/skills/loader.py:15-16`：默认 registry 为 `fixtures/registry/`，真实 Skill 内容 Story 需显式传 `registry_dir`。
  - `superinterviewer/skills/loader.py:29-43`：按 `skill_id` 匹配唯一契约；`:47` 对 `registry_dir` glob `*.json`。
  - `superinterviewer/skills/loader.py:33-34`：同 `skill_id` 多份会抛 `duplicate skill_id`（决定 6-7 测试需把 `contract.json` 单独拷入临时 registry，见 §5）。
- 契约校验器已预置 `fact_conflict_v1`：`superinterviewer/contracts/skill_contract_validate.py:16`（`SKILL_CONTRACT_IDS` 含 `fact_conflict_v1`）；`:21-23`（12 个 `SKILL_CONTRACT_FIELDS`）；`:119`（`reviewer_requirement` 必须覆盖 7 类 output type）。
- 结论：硬依赖满足，**非 BLOCKED_PREDECESSOR_STATUS / 非 BLOCKED_PREDECESSOR_ARTIFACTS**。

### 2.2 建议参考 `6-2-reviewer-requirement-fixtures` —— DONE，conflict 阻塞条件已固化

- 状态：`done`（`sprint-status.yaml:78`；`story-index.md:62`；台账 done-registration 2026-07-04 22:40，`phase-issue-ledger.md:79`）。
- 完成证据：复审报告 `_bmad-output/implementation-artifacts/audits/code-review/6-2-reviewer-requirement-fixtures-review-20260704-2146.md`；完成登记 `_bmad-output/implementation-artifacts/audits/status/6-2-reviewer-requirement-fixtures-done-registration-20260704-2240.md`（两文件实测存在）。
- conflict 阻塞条件产物实测存在并与 Story AC7 一致：`superinterviewer/skills/fixtures/reviewer_requirements/conflict.json:4-8` 三条阻塞条件 = “无冲突证据 / 处理选项无影响说明 / 绕过 `blocking_issue`”；另有 `cases/conflict_block_no_evidence.json`、`cases/conflict_pass.json`。
- 结论：建议参考满足，6-7 失败 fixture 有可对齐口径。

### 2.3 同族 Skill 内容 Story（6-3/6-4/6-5/6-6）—— 全部 DONE，提供可复制模式（非硬依赖，仅证可行性）

- 6-3/6-4/6-5/6-6 状态均为 `done`（`sprint-status.yaml:79-82`；`story-index.md:63-66`；台账 `phase-issue-ledger.md:35-38`、`:127-134`）。
- 实测每个目录均含 `prompt_template.md` + `output_schema.json` + 成功/失败 fixture + `contract.json`（Glob 确认 `coverage_plan_v1`/`question_generation_v1`/`backend_feedback_v1`/`review_contract_v1` 四目录文件齐全）。
- `fact_conflict_v1/` 目录尚未创建（6-7 将新建，符合 ready-for-dev）。
- 模式证据：`superinterviewer/skills/fixtures/skill_content/review_contract_v1/contract.json:1-274` 为完整 `SkillContract` 实例（含 12 字段、7 行 `reviewer_requirement`、`source_ref_policy`、`blocking_conditions`），6-7 须同构。
- 结论：Task 4“组装为完整 SkillContract 实例并能被 SkillLoader 加载校验”有已验证同族先例，可行且无需改 `loader.py`/`enforcement.py`。

### 2.4 `3-8-real-model-harness-integration` 特例核对（本 Story 非 3-8）

- 本 Story 不是 `3-8-real-model-harness-integration`，不触发“必须额外确认 6-3/6-4/6-5/6-6 全 done 且 prompt_template.md/output_schema.json/fixture/contract.json 实际存在”的 NO_GO 规则。
- 旁证：`epics_v2-1.md:565-572` 明确 `fact_conflict_v1` 属“剩余 3 个 Skill”，只需在 `3-4` 切真实模型前补齐，不阻塞 `3-8`；`3-8` 硬前置仅 6-3/6-4/6-5/6-6（`story-index.md:56`）。6-3/6-4/6-5/6-6 全 done 且产物实测存在。

---

## 3. 控制边界与 FA-INV-01~10 一致性核对

| 核对点 | 结论 | 证据 |
| --- | --- | --- |
| FA-INV-01~10 全量 | 6-7 为 POLICY_LAYER 内容定义，只声明 prompt+schema，不执行、不写状态、不提交事件、不设/清 `blocking_issue`，与不变量一致 | `final-architecture-v1.md:251-260`；`6-7-...md:55-57` |
| FA-INV-04（Agent Layer 只拥有 EXECUTION） | 6-7 不是 Agent 执行 Story；交付的是配方（prompt+schema），非执行代码，不越界 | `final-architecture-v1.md:254`；`6-7-...md:85` |
| FA-INV-07（Policy 由 Runtime 强制执行，Reviewer 只返回审查结果） | 6-7 只声明；`blocking_issue` 的设置/清理由 Runtime（基于经审查的 `conflict_detected`/`conflict_resolved`） | `final-architecture-v1.md:257`；`6-7-...md:57,64-65` |
| FA-INV-10（`blocking_issue=fact_conflict` 是正交阻塞标记，非第四态） | 6-7 红线“输出不携带 `blocking_issue` 本身，只提供触发 Runtime 判断的证据”完全一致 | `final-architecture-v1.md:260`；`6-7-...md:61,82` |
| ConflictAgent 输出边界 | “不设置 `blocking_issue`，只返回冲突候选” | `final-architecture-v1.md:112`；`mvp_execution_design.md:113`；`6-7-...md:26,63` |
| 禁用字段（5 项） | `next_state`/`state_change`/`transition`/`commit_intent`/`event_type` | `mvp_execution_design.md:118`；`final-architecture-v1.md:117`；`6-7-...md:34,81` |
| 事件 payload 对齐 | `conflict_detected`（`conflict_id`/`evidence`/`options`/`impact_summary`/`draft_id`/`review_id`，state effect 设 `blocking_issue`）、`conflict_resolved`（`conflict_id`/`resolution`/`impact_summary`/`review_id`，按用户选择清理/保留）——均为 Runtime 行为，非本 Skill 输出 | `contraction.md:567-568`；`6-7-...md:29-30,64-65` |
| 冲突处理子流程定位 | 本 Skill 只负责“ConflictAgent 返回待确认变更草稿”第 3 步 | `mvp_execution_design.md:576-582`；`6-7-...md:67` |
| source_ref policy | conflict 必须引用冲突证据和影响说明来源 | `contraction.md:551`；`6-7-...md:66` |
| Skill 不得执行/保存用户事实 | 与 L3 Skill & Policy Layer、FORBIDDEN DEPENDENCIES 一致 | `execution_graph.md:44-52`、`:158`；`epics_contract_binding.md:15` |

结论：控制边界与 FA-INV-01~10 一致，无越界。

---

## 4. Ledger Findings（台账命中）

| Issue ID | 归属 | 等级 | 状态 | 触发时机 | 阻断规则 | 是否影响 6-7 开工 | 证据 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `PHASE-ISSUE-014` | `6-7-skill-content-fact-conflict-v1` | P2（`phase1-audit.md §4 P2 #5`、`§6 建议 #5`） | `OPEN` | `6-7` preflight、dev、review、done registration | `6-7` 未 done 时，不得把 `3-4` 的真实模型切换标为完成 | **不阻塞 6-7 开工**（只阻塞 `3-4` done；不阻塞 `3-8`）；属当前 Story 自身 P2 → CONDITIONAL_GO，须写入执行计划 | `phase-issue-ledger.md:39` |
| `PHASE-ISSUE-001` | `PROCESS-GATE-ALL` | 流程门禁 | `OPEN` | 每个 Story 的 done registration | done-registration 须写明证据标准 | 不阻塞开工；仅在 done registration 触发 | `phase-issue-ledger.md:26` |
| `PHASE-ISSUE-015` / `PHASE-ISSUE-016` | `6-8` / `6-9` | P2 | `OPEN` | 各自 Story preflight… | 分别只阻塞 `3-6`/`3-7` 真实模型切换 | 不归属 6-7，不影响 | `phase-issue-ledger.md:40-41` |
| `PHASE-ISSUE-029` | `runtime/fake-harness-ui-polish-follow-up` | — | `OPEN` | follow-up preflight/dev/review | 不阻塞 `3-6`，不回滚 7-x done | 不归属 6-7，不影响 | `phase-issue-ledger.md:54` |

- 命中 P0：无。
- 命中当前 Story P1（台账）：无。
- 命中当前 Story P2（台账）：`PHASE-ISSUE-014`（OPEN）——按规则“命中当前 Story 的 P2：可以 CONDITIONAL_GO，但必须写入本 Story 执行计划”。
- 命中 ProductDecision：无（`PHASE-ISSUE-014` 来源含 `§6 建议 #5`，但本质为内容补齐 P2，非需产品签字的开放决策）。

---

## 5. In Scope Issues（本 Story 范围内须处理）

### 5.1 [P2·台账] `PHASE-ISSUE-014` —— 本 Story 自身交付物

- 性质：`fact_conflict_v1` 内容仍为空白占位；本 Story 即其补齐动作。OPEN 是 preflight 阶段的预期状态（尚未开发）。
- 处理：完成 6-7 全部 AC（prompt template + output schema + 成功/失败 fixture + 完整 `SkillContract`）即关闭本 Issue；在 done registration 写回完成证据（review/fixture/test/产品验收记录）。
- 边界：不阻塞 `3-8`；`3-4` 真实模型切换 done 在 6-7 done 前不得标记完成。
- 证据：`phase-issue-ledger.md:39`。

### 5.2 [P1·Story 内部] AC8 与 Task 3.3 / 内联失败 fixture 示例对 `blocking_issue` 的措辞冲突（影响实现判断，须在 dev 落地前解决）

- 冲突点：
  - AC8：output payload schema 与**所有 fixture** 均不得包含 `blocking_issue` 字段（无论 `fact_conflict` 还是 `null`）——`6-7-...md:34`。
  - Task 3.3：`failure_example_bypass_blocking_issue.json`（绕过 `blocking_issue`：草稿中**直接携带 `blocking_issue` 字段**）——`6-7-...md:49`。
  - 内联失败示例：`content.blocking_issue = "fact_conflict"`——`6-7-...md:339-341`。
  - AC7：失败 fixture 命中 conflict 阻塞条件**之一**（无冲突证据 / 处理选项无影响说明 / 绕过 `blocking_issue`）——`6-7-...md:33`（“之一”与 Task 3.3 指定 bypass 存在张力）。
- 同族已审模式（决定性约束）：失败 fixture 同样必须通过 `assert_no_forbidden_fields`，即**不得**含禁用字段——`tests/test_skill_content_backend_feedback.py:197`、`:211`；`tests/test_skill_content_review_contract.py:206`、`:222`。
- Enforcer 能力边界（决定“绕过 blocking_issue”无法靠 SkillContractEnforcer 结构性拒绝）：`superinterviewer/skills/enforcement.py:27-33`（`check_output_schema` 仅按 content_schema 匹配）；`superinterviewer/skills/enforcement.py:66-91`（`_matches_schema` 只校验 `type`/`required`/嵌套 `properties`，**不**执行 `not`/`additionalProperties`/`minItems`/`maxItems`）。故含 `blocking_issue` 的草稿在该层会 `allowed=True`；`blocking_issue` 的结构性拒绝实际由 RuntimeValidationGate（1-3，done）/ ReviewerAgent 负责，非 6-7 Enforcer。
- 推荐默认解（同族模式兜底，无需外部输入）：按 AC8 + 同族模式——`failure_example_bypass_blocking_issue.json` **不**含 `blocking_issue` 字段，改以 `audit_summary` 标记（命中 `contract.blocking_conditions` 中“绕过 `blocking_issue`”）表达该 Reviewer 阻塞条件；或依 AC7“之一”改演示“无冲突证据”/“处理选项无影响说明”。据此反向订正 Task 3.3 括注与内联示例。该解须在 review 前与审查方确认。
- 备选解（贴合 Task 3.3 字面）：失败 fixture 含 `blocking_issue` 作为“违规样本”，测试断言其存在即违规、且对该 fixture 不跑 `assert_no_forbidden_fields`；但此解偏离同族已审模式且与 AC8 字面冲突，采用须显式记录例外。
- 结论：两种解均可成立、Story AC 不能唯一确定 → 影响实现判断，记 P1；因可在 dev 内以同族模式默认解消解、无需产品/架构外部输入，作为 CONDITIONAL_GO 条件而非硬 NO_GO。

### 5.3 [PROCESS-GATE-ALL] `PHASE-ISSUE-001` —— done registration 证据标准

- 处理：6-7 done registration 须写明采用复审 `PASS`/`Done Eligibility=YES`/`Allowed Status Transition=review -> done` 证据标准（同 6-1~6-6 登记口径）。
- 证据：`phase-issue-ledger.md:26`、`:78-79`、`:127-134`。

---

## 6. Out of Scope Issues（不归属本 Story，不影响开工）

- `PHASE-ISSUE-015`（`6-8`/`report_generation_v1`）、`PHASE-ISSUE-016`（`6-9`/`story_card_v1`）：OPEN，分别只阻塞 `3-6`/`3-7` 真实模型切换，不阻塞 6-7。`phase-issue-ledger.md:40-41`。
- `PHASE-ISSUE-029`（runtime/fake-harness UI token 泄漏 follow-up）：OPEN，不阻塞 `3-6`，不回滚 7-x done，不归属 6-7。`phase-issue-ledger.md:54`。
- 其余 `RESOLVED`/`TRANSFERRED` Issue（如 `PHASE-ISSUE-024`/`025` 集成子项）：已关闭或不归属 6-7，不阻断开工。

---

## 7. Blocking Items（按等级）

- **P0**：无。
- **P1**：
  - [Story 内部] AC8 与 Task 3.3/内联失败示例对失败 fixture 是否含 `blocking_issue` 的措辞冲突（§5.2）。须在 dev 落地前选定解法（推荐同族模式默认解）并写入执行计划，review 前确认。
- **P2**：
  - [台账] `PHASE-ISSUE-014`（OPEN，本 Story 自身 P2）——须写入执行计划，done registration 写回证据关闭；不阻塞开工，不阻塞 `3-8`；`3-4` 真实模型切换 done 在 6-7 done 前不得标记完成。
  - [PROCESS-GATE-ALL] `PHASE-ISSUE-001`——done registration 证据标准。

---

## 8. Required During Dev（须写入本 Story 执行计划）

1. **失败 fixture 形态决策（对应 P1）**：实现 `failure_example_bypass_blocking_issue.json` 前明确采用 §5.2 推荐默认解或备选解；据此订正 `6-7-...md:49` Task 3.3 括注与 `6-7-...md:339-341` 内联示例；在 `tests/test_skill_content_fact_conflict.py` 中对所有 fixture（含失败 fixture）断言 `assert_no_forbidden_fields`，且对 `blocking_issue` 键名做专项静态扫描（`6-7-...md:101-102`）。
2. **contract.json 同构**：`fact_conflict_v1/contract.json` 须含 12 个 `SKILL_CONTRACT_FIELDS`（`skill_contract_validate.py:21-23`）、`skill_id="fact_conflict_v1"`（已在 `SKILL_CONTRACT_IDS`，`:16`）、`version="skill_contract.v1"`、`allowed_agents=["ConflictAgent"]`、`task_type="conflict"`、7 行 `reviewer_requirement`（`:119`，且 conflict 行与 `reviewer_requirements/conflict.json:4-8` 逐字段一致）、`source_ref_policy`（conflict 规则对齐 `contraction.md:551`）、`blocking_conditions`（含“绕过 `blocking_issue`”等）。output_schema 的 `content_schema` 须显式排除 `blocking_issue`（`not`/字段清单），并与 `conflict_detected`/`conflict_resolved` payload 对齐（`contraction.md:567-568`）。
3. **SkillLoader 加载测试**：仿 `tests/test_skill_content_backend_feedback.py:142-147`，把 `contract.json` 单独拷入临时 registry 再 `SkillLoader(registry_dir).load("fact_conflict_v1")`，避免 `success_example_*` 顶层 `skill_id` 触发 `duplicate skill_id`（`loader.py:33-34`）。
4. **不动 6-1 产物**：不得修改 `loader.py`/`enforcement.py`（`6-7-...md:77`）；`blocking_issue` 结构性拒绝不在 6-7 Enforcer 实现（`enforcement.py:66-91` 不强制 `not`/`additionalProperties`）。
5. **台账闭环**：done registration 写回 `PHASE-ISSUE-014` 完成证据并按 `PHASE-ISSUE-001` 证据标准登记；明确不推进/不解锁 `3-8`、不把 `3-4` 真实模型切换标为完成。

---

## 9. Files Read（实际读取文件）

- `_bmad-output/implementation-artifacts/stories/6-7-skill-content-fact-conflict-v1.md`
- `_bmad-output/implementation-artifacts/stories/story-index.md`
- `_bmad-output/implementation-artifacts/sprint-status.yaml`
- `_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md`
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md`（§3.2 Agent Architecture、§5 最终不变量）
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md`（§1.2 Agent Interface、§3.2 关键流程状态规则）
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md`
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md`（§4.3/4.5/5/6.2）
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md`（SKILL CONTENT READINESS）
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_contract_binding.md`
- `_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md`（Dev Agent Record / File List 段）
- `superinterviewer/skills/loader.py`、`superinterviewer/skills/enforcement.py`、`superinterviewer/contracts/skill_contract_validate.py`
- `superinterviewer/skills/fixtures/reviewer_requirements/conflict.json`、`superinterviewer/skills/fixtures/skill_content/review_contract_v1/contract.json`
- `tests/test_skill_content_review_contract.py`、`tests/test_skill_content_backend_feedback.py`
- Glob 校验：`superinterviewer/skills/**`、`tests/test_skill_content_*.py`、`audits/status/6-1-*`、`audits/status/6-2-*`、`audits/code-review/6-1-*`、`audits/code-review/6-2-*`

> 引用核对：Story 所列参考行号（FR-20 `prd-rewritten-v2.1.md:315-324`、FR-21 `:326-335`、`control-resolution-plan.md:127`）均带精确行号且核心约束已在 AC2/AC3/AC7 内联；conflict 阻塞条件经 `contraction.md:529` 与 `reviewer_requirements/conflict.json:4-8` 三重互证，无缺行号/模糊引用阻塞。

---

## 10. Evidence 汇总（file_path:line_number）

- 目标 Story 状态/边界/依赖/非阻塞：`6-7-...md:3`、`:11`、`:34`、`:49`、`:55-57`、`:69-77`、`:81-86`、`:90-93`、`:339-341`、`:370`
- 状态源：`sprint-status.yaml:77-83`；`story-index.md:56`、`:61-62`、`:67`、`:119`
- 台账：`phase-issue-ledger.md:26`、`:39-41`、`:54`、`:78-79`、`:127-134`
- 硬依赖 6-1 产物与 File List：`6-1-skill-loader-and-enforcement.md:43-56`；`superinterviewer/skills/loader.py:15-16`、`:29-43`、`:47`；`superinterviewer/skills/enforcement.py:27-33`、`:66-91`；`superinterviewer/contracts/skill_contract_validate.py:16`、`:21-23`、`:119`
- 建议参考 6-2 产物：`superinterviewer/skills/fixtures/reviewer_requirements/conflict.json:4-8`
- 同族模式：`superinterviewer/skills/fixtures/skill_content/review_contract_v1/contract.json:1-274`、`:199-207`；`tests/test_skill_content_backend_feedback.py:142-147`、`:197`、`:211`；`tests/test_skill_content_review_contract.py:148-156`、`:206`、`:222`
- FA-INV 与边界：`final-architecture-v1.md:112`、`:117`、`:251-260`；`mvp_execution_design.md:113`、`:118`、`:566-582`、`:570`、`:573`、`:576-582`
- 事件契约/source_ref/blocking_issue 规则：`contraction.md:529`、`:551`、`:567-568`、`:589-602`
- Skill 内容就绪划分：`epics_v2-1.md:565-572`
- 执行图/契约绑定：`execution_graph.md:44-52`、`:158`；`epics_contract_binding.md:15`

---

## 11. Execution Advice（是否允许进入 bmad-dev-story）

- **Verdict 非 GO，不直接建议执行实现。**
- 允许进入 `bmad-dev-story` 的前置条件（须全部满足后再开始实现）：
  1. 将 §8 全部条目写入 6-7 执行计划；
  2. 落地 §5.2 的 P1 决策——选定失败 fixture 形态（推荐同族模式默认解：失败 fixture 不含 `blocking_issue`，以 `audit_summary` 标记命中“绕过 `blocking_issue`”或改演示“无冲突证据/处理选项无影响说明”之一），并据此订正 Task 3.3 括注与内联示例，review 前与审查方确认；
  3. 确认 `PHASE-ISSUE-014`（P2）与 `PHASE-ISSUE-001`（PROCESS-GATE-ALL）已在执行计划登记，done registration 时写回证据。
- 上述条件满足后可按 CONDITIONAL_GO 进入实现；实现期间不得修改 `loader.py`/`enforcement.py`，不得推进/解锁 `3-8`，不得把 `3-4` 真实模型切换标为完成。
