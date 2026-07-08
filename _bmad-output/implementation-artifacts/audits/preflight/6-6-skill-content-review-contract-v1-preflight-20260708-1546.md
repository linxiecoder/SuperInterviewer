# Preflight（开工预检）— 6-6-skill-content-review-contract-v1

> 本文件为单 Story 开工预检，**只读审计**：除本报告外未修改任何文件（未改 Story、台账、sprint-status、story-index、代码、schema、fixture）。
> 预检时间：2026-07-08 15:46（local，Asia/Shanghai）。
> 目标 Story：`_bmad-output/implementation-artifacts/stories/6-6-skill-content-review-contract-v1.md`。
> 工作区：`D:\Code\SuperInterviewer`，当前分支 `codex-1-5-real-eventstore-regression`。

---

## Verdict

**CONDITIONAL_GO**

理由：无 P0；无阻断类 P1；前置 Story `6-1`/`6-2` 均 `done` 且产物实测存在；控制边界与 FA-INV-01~10 一致。当前 Story 命中一条归属本 Story 的 P2（`PHASE-ISSUE-013`，`OPEN`），按台账规则可 `CONDITIONAL_GO`，但其解法与闭环条件必须写入本 Story 执行计划。另发现一条 P1 级引用缺陷（`mvp_execution_design.md` 引用归属错误，非台账项），不影响实现判断、不阻断开工，须在 dev 阶段修正。

> 注：Verdict 非 `GO`。按预检规则，**不得在条件落实前直接建议执行实现**。允许进入 `bmad-dev-story` 的前提见 §Execution Advice。

---

## Story

`6-6-skill-content-review-contract-v1` — `review_contract_v1` Skill 内容定义（ReviewerAgent 审查规则：prompt template + policy checks payload schema + fixture）。

- 正文 Status：`ready-for-dev`（`_bmad-output/implementation-artifacts/stories/6-6-skill-content-review-contract-v1.md:3`）。
- sprint-status：`6-6-skill-content-review-contract-v1: ready-for-dev`（`_bmad-output/implementation-artifacts/sprint-status.yaml:82`）。
- story-index：`ready-for-dev`，硬阻塞 `3-8`（`_bmad-output/implementation-artifacts/stories/story-index.md:66`）。
- 控制边界：**POLICY_LAYER（策略层）校验协议**（非 EXECUTION），七个内置 Skill 中唯一标注 POLICY_LAYER 校验协议者（`final-architecture-v1.md:198`、`contraction.md:512`）。
- 依赖前置：硬依赖 `6-1-skill-loader-and-enforcement`；强关联依赖 `6-2-reviewer-requirement-fixtures`（`6-6-skill-content-review-contract-v1.md:82-85`）。
- 被依赖：`3-5-reviewer-agent-fake-harness`（真实模型切换时使用本 Skill）、`3-8-real-model-harness-integration`（四核心 Skill 前置之一）；`3-8` 在本 Story 完成前不得开始真实模型接入（`6-6-skill-content-review-contract-v1.md:86-88`）。
- fake/stub/real runtime 策略：本 Story 不做任何模型调用；fixture 用于 (a) 6-1 `SkillLoader` 加载测试、(b) `3-5` fake harness 直接返回固定 `ReviewResult`、(c) `3-8` 真实模型渲染该 prompt 后的输出结构基准（`6-6-skill-content-review-contract-v1.md:90-92`）。

### 关键 AC / Tasks 摘要（已逐条核对）

- AC1 prompt template 覆盖六类 `output_type`（`6-6-skill-content-review-contract-v1.md:17`）；`tool_result` 条件需要，不在强制覆盖范围，留 Dev Notes 说明（同上）。
- AC2 六类阻塞条件措辞须与 `control-resolution-plan.md:121-131`、`contraction.md:524-533` 逐字段一致（`6-6-skill-content-review-contract-v1.md:18-24`）。
- AC3 输出边界：只输出 `ReviewResult`，不提交事件/写状态/调用写工具（`6-6-skill-content-review-contract-v1.md:25`）。
- AC4 禁用输入：不接收 hidden chain-of-thought（`6-6-skill-content-review-contract-v1.md:26`）。
- AC5 六项 `policy_checks` 逐一布尔判定 + 综合 `decision`（`6-6-skill-content-review-contract-v1.md:27`）。
- AC6 output payload schema 字段完整对应 `ReviewResult`（`contraction.md:138-159`）（`6-6-skill-content-review-contract-v1.md:28`）。
- AC7/AC8 成功 + `blocking_error` 失败 fixture（`6-6-skill-content-review-contract-v1.md:29-30`）。
- AC9 禁用字段 `next_state`/`state_change`/`transition`/`commit_intent`/`event_type` 不得出现（`6-6-skill-content-review-contract-v1.md:31`）。
- AC10/AC11 与 `3-5`/`3-8`/`6-2` 关系声明、与 6-2 逐字段对齐（`6-6-skill-content-review-contract-v1.md:32-33`）。
- Tasks 1-5（`6-6-skill-content-review-contract-v1.md:35-49`）：落地 `prompt_template.md`、`output_schema.json`、成功/失败 fixture、组装完整 `SkillContract`（`allowed_agents=[ReviewerAgent]`，能被 6-1 `SkillLoader` 加载）、Dev Notes 关系说明。
- 可修改/新增文件位置（`6-6-skill-content-review-contract-v1.md:65-72`）：`superinterviewer/skills/fixtures/skill_content/review_contract_v1/{prompt_template.md, output_schema.json, success_example_feedback_accepted.json, failure_example_story_card_unreviewed_missing.json, contract.json}`（建议补 `failure_example_report_unresolved_conflict.json`）。
- 不得修改：`skills/loader.py`、`enforcement.py`（6-1 所有）、`skills/reviewer_requirement.py`、`fixtures/reviewer_requirements/*.json`（6-2 所有）（`6-6-skill-content-review-contract-v1.md:72`）。

---

## Blocking Items

### P0
无。

### P1（非台账项，引用缺陷，**不阻断开工**）

- **PF-6-6-P1-1｜`mvp_execution_design.md` 引用归属错误（Runtime Commit Pipeline Step 6-7 / 二次 StateGuard）**
  - 现象：Dev Notes 称"`decision=accepted` 之后仍需 Runtime 二次 `StateGuard` 校验才能提交 `DomainEvent`（`mvp_execution_design.md` 第 141-146 行 Runtime Commit Pipeline Step 6-7）"（`6-6-skill-content-review-contract-v1.md:59`）；References 又称"`mvp_execution_design.md` #3.1 Runtime Commit Pipeline, 135-146行（Step 6-7：…Runtime 二次 StateGuard 校验才提交 DomainEvent）"（`6-6-skill-content-review-contract-v1.md:308`）。
  - 实测：`mvp_execution_design.md` **无** "Runtime Commit Pipeline" 一节；其提交流程为 `### 3.1 CLI -> Runtime -> Agent -> Reviewer -> Commit 主流程`（`mvp_execution_design.md:540-554`），其中 Step 8（`mvp_execution_design.md:551`）才是 "accepted review -> StateGuard 二次校验 -> DomainEvent"，而 Step 6-7（`mvp_execution_design.md:549-550`）是 "Runtime schema/source/privacy 初检 + ReviewerAgent 独立审查"，并非二次 StateGuard。`mvp_execution_design.md:141-146` 实为 §1.3 Tool Interface 工具规则与 §1.4 Memory Interface 开头，与提交管线无关。
  - 真实出处：该 "Runtime Commit Pipeline Step 6-7（ReviewerAgent 产出 ReviewResult -> Runtime 二次 StateGuard -> 提交 DomainEvent）" 对应 **`control-resolution-plan.md` §6 Runtime Commit Pipeline**（`control-resolution-plan.md:133-146`），其中 Step 6 = ReviewerAgent（`control-resolution-plan.md:142`）、Step 7 = Runtime accepted ReviewResult -> State Guard 二次校验 -> DomainEvent（`control-resolution-plan.md:143`）。
  - 阻断判定：本引用所支撑的不变量（`ReviewResult` 是信号不是动作；accepted 后仍需 Runtime 二次 StateGuard 才提交 `DomainEvent`）已被**正确引用的** FA-INV-07（`final-architecture-v1.md:257`，紧邻该句）、AC3（`6-6-skill-content-review-contract-v1.md:25`）、AC9（`6-6-skill-content-review-contract-v1.md:31`）、`contraction.md` 决策行为表（`contraction.md:161-167`）无歧义表达，且该处描述文字本身准确。开发者不会被误导，**不影响实现判断**。按规则记为 P1，不阻断开工，须在 dev 阶段修正引用归属与行号。

### P2（台账归属本 Story）

- **PHASE-ISSUE-013｜`review_contract_v1` 内容仍为空白占位（`OPEN`）**
  - 台账记录：`_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:38`；归属 Story = `6-6-skill-content-review-contract-v1`；触发时机 = `6-6` preflight、dev、review、done registration；状态 = `OPEN`；完成证据 = 待补。
  - 来源：`phase1-audit.md §0-6 人工判断项、§4 P2 #5、§6 建议 #5`（P2 类，见台账 §2 阻断总则：`phase-issue-ledger.md:18`——"本台账登记的问题均来自 Phase 0 人工验收的 P2 或产品确认项"）。
  - 阻断规则："6-6 未 done 时，`3-8-real-model-harness-integration` 继续保持 blocked"——**只阻塞 `3-8` 的 done，不阻塞 6-6 自身 dev 开工**。
  - 必须动作：补齐审查契约 Skill 内容，并证明 ReviewerAgent 阻塞条件可执行；在 done registration 阶段以证据关闭本 Issue。
  - 阻断判定：按规则"命中当前 Story 的 P2：可以 CONDITIONAL_GO，但必须写入本 Story 执行计划"——`CONDITIONAL_GO`，解法写入执行计划（见 §Required During Dev）。

---

## Preconditions Checked（前置核对）

> 规则：不允许只看 sprint-status。逐项核对前置 Story 状态 + Dev Agent Record + File List + 实际产物存在性。

### 前置 1：`6-1-skill-loader-and-enforcement`（硬依赖）

- 状态：`done`（`_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md:7`；`sprint-status.yaml:77`；`story-index.md:61`）。
- 复审与登记证据：复审 `_bmad-output/implementation-artifacts/audits/code-review/6-1-skill-loader-and-enforcement-re-review-20260704-1953.md` `PASS` / `Done Eligibility=YES` / `Allowed Status Transition=review -> done`；代码提交 `8af0e9c3d32e7119a4a943a6e087c33f3fc78e73`（`6-1-skill-loader-and-enforcement.md:2`、`:109`、`:151`）。
- Dev Agent Record：完整（Context Reference `6-1:113-119`、Agent Model Used = GPT-5 Codex `6-1:123`、Debug Log `6-1:125-139`、Completion Notes `6-1:141-151`、File List `6-1:155-166`）。
- File List 与产物实测存在（Glob 核对）：
  - `superinterviewer/skills/errors.py`、`loader.py`、`enforcement.py`（`SkillLoader`/`SkillContractEnforcer`）✓
  - `superinterviewer/skills/fixtures/registry/fixture_skill_v1.json` ✓
  - `superinterviewer/skills/fixtures/skill_loader/{valid_contract,version_mismatch,missing_required_field,disallowed_agent,output_schema_mismatch}.json` ✓
  - `tests/test_skill_loader.py` ✓
- 结论：**PASS**（状态 done + 产物齐全 + Dev Agent Record 完整）。本 Story Task 4 所需 `SkillLoader.load()` / `SkillContractEnforcer` 可用。

### 前置 2：`6-2-reviewer-requirement-fixtures`（强关联依赖，阻塞条件权威来源）

- 状态：`done`（`_bmad-output/implementation-artifacts/stories/6-2-reviewer-requirement-fixtures.md:7`；`sprint-status.yaml:78`；`story-index.md:62`）。
- 复审与登记证据：复审 `_bmad-output/implementation-artifacts/audits/code-review/6-2-reviewer-requirement-fixtures-review-20260704-2146.md` `PASS` / `Done Eligibility=YES` / `Allowed Status Transition=review -> done`；代码提交 `2619943`（`6-2-reviewer-requirement-fixtures.md:2`、`:113`、`:156`）。
- Dev Agent Record：完整（Context Reference `6-2:117-123`、Agent Model Used = GPT-5 Codex `6-2:127`、Debug Log `6-2:129-144`、Completion Notes `6-2:146-156`、File List `6-2:160-184`）。
- File List 与产物实测存在（Glob 核对）：
  - `superinterviewer/skills/reviewer_requirement.py`（`ReviewerRequirement` / `ReviewerRequirementRegistry`）✓
  - `superinterviewer/skills/fixtures/reviewer_requirements/{question,feedback,conflict,next_actions,report,story_card,tool_result}.json`（7 类声明）✓
  - `superinterviewer/skills/fixtures/reviewer_requirements/cases/*.json`（14 个成功/阻塞候选 fixture，7 对）✓
  - `tests/test_reviewer_requirement.py` ✓
- 与本 Story 对齐依据：6-2 已将 `contraction.md §4.3`（`contraction.md:523-533`）与 `control-resolution-plan.md §5.4`（`control-resolution-plan.md:121-131`）的七类阻塞条件固化为数据声明（`6-2-reviewer-requirement-fixtures.md:20-27`、`:63`）。本 Story AC2/AC11 要求六类阻塞条件措辞与 6-2 逐字段对齐，不得产生第二套表述（`6-6-skill-content-review-contract-v1.md:33`、`:85`、`:303`）。
- 结论：**PASS**（状态 done + 产物齐全 + Dev Agent Record 完整 + 阻塞条件权威来源可消费）。

### 目标 Story 自身产物目录核对

- 父目录 `superinterviewer/skills/fixtures/skill_content/` 存在，已含三个 done 同类 Skill：`coverage_plan_v1`、`question_generation_v1`、`backend_feedback_v1`（Glob 核对）。
- 目标子目录 `superinterviewer/skills/fixtures/skill_content/review_contract_v1/` **尚不存在**（预期，本 Story 未开工，由 dev 创建）。
- 同类 Skill 已建立的产物布局（与本 Story 计划一致）：`prompt_template.md` + `output_schema.json` + 1~2 个 `success_example*.json` + 1~2 个 `failure_example_*.json` + `contract.json`（Glob 核对 `coverage_plan_v1`/`question_generation_v1`/`backend_feedback_v1`）。
- 结论：**PASS**（目录可创建，布局有同类先例可循）。

### `3-8-real-model-harness-integration` 特例核对

- 本预检目标 Story 为 `6-6`，**非** `3-8`，不触发"3-8 须额外确认 6-3/6-4/6-5/6-6 全 done + 四类产物存在"的 NO_GO 规则。
- 附注：`3-8` 当前 `blocked`（`sprint-status.yaml:63`、`story-index.md:56`）；`6-3`/`6-4`/`6-5` 已 `done`（`sprint-status.yaml:79-81`），本 Story `6-6` 完成后 `3-8` 的四核心 Skill 前置才齐；但 `3-8` 解除阻塞须由后续 Sprint Planning / dev-story 重新确认，**本预检不解锁 `3-8`**。

---

## 控制边界核对（FA-INV-01 ~ FA-INV-10）

权威不变量出处：`final-architecture-v1.md:249-260`。本 Story 声明边界（`6-6-skill-content-review-contract-v1.md:53-80`）逐条比对：

| 不变量 | 出处 | 本 Story 一致性 |
| --- | --- | --- |
| FA-INV-01 Runtime 唯一 CONTROL_PLANE | `final-architecture-v1.md:251` | 一致：本 Skill 只声明 prompt/schema，不持控制面（`6-6:53-55`） |
| FA-INV-02 Runtime 唯一 STATE OWNER | `final-architecture-v1.md:252` | 一致：不写 `events.jsonl`/`state.json`（`6-6:76-80`） |
| FA-INV-03 Runtime 唯一 FLOW OWNER | `final-architecture-v1.md:253` | 一致：不决定生命周期迁移/`blocking_issue`（`6-6:77`） |
| FA-INV-04 Agent Layer 只拥有 EXECUTION | `final-architecture-v1.md:254` | 一致：本 Skill 属 POLICY_LAYER，不做审查推理执行（`6-6:55`） |
| FA-INV-05 Tool Router 只拥有 TOOL ACCESS | `final-architecture-v1.md:255` | 一致：本 Story 不涉及 `ToolRequest`（`6-6:79`） |
| FA-INV-06 Memory Layer 只拥有 MEMORY | `final-architecture-v1.md:256` | 一致：不保存用户事实，fixture 全为虚构占位（`6-6:78`） |
| **FA-INV-07 Policy 由 Runtime 强制执行，ReviewerAgent 只返回审查结果** | `final-architecture-v1.md:257` | **一致（本 Story 核心不变量）**：`ReviewResult` 是信号不是动作；`accepted` 后仍需 Runtime 二次 StateGuard（`6-6:59`、AC3 `6-6:25`） |
| FA-INV-08 框架输出须降级为 AgentDraft/ToolResult/ReviewResult | `final-architecture-v1.md:258` | 一致：本 Skill 输出仅 `ReviewResult`（`6-6:60`） |
| FA-INV-09 events.jsonl 事实源 / state.json 快照 | `final-architecture-v1.md:259` | 一致：不触碰事实源/快照 |
| FA-INV-10 blocking_issue=fact_conflict 正交阻塞 | `final-architecture-v1.md:260` | 一致：`ReviewResult` 不得自带 `blocking_issue` 设置（`6-6:77`） |

- ReviewerAgent 输出边界：`final-architecture-v1.md:115`（`accepted/retryable_error/blocking_error`，不提交事件、不写状态）、`mvp_execution_design.md:116`（允许 `ReviewResult`，禁止提交事件/写状态/调用写工具）——与 AC3 一致。
- `review_contract_v1` 归属：`final-architecture-v1.md:198`（POLICY_LAYER 校验协议）、`contraction.md:512`、`epics_v2-1.md:179`（E-06 AC：`review_contract_v1` 能声明六类阻塞条件）——与 Story 声明一致。
- 依赖方向：`skills/` 不得保存用户事实或执行工具（`final-architecture-v1.md:49`、`mvp_execution_design.md:620`）；本 Story 不得 import `storage/`/`tools/`/`runtime/` 实现模块（与 6-1 AC8 一致，`6-1-skill-loader-and-enforcement.md:26`）。
- **结论：控制边界与 FA-INV-01~10 一致，无越界。PASS。**

---

## Ledger Findings（台账命中）

筛选条件：归属 = `6-6-skill-content-review-contract-v1` 或 `PROCESS-GATE-ALL`，且状态非 `RESOLVED`/`ACCEPTED`。

| Issue ID | 归属 | 状态 | 触发时机 | 阻断规则 | 对 6-6 开工影响 |
| --- | --- | --- | --- | --- | --- |
| `PHASE-ISSUE-013` | `6-6` | `OPEN` | 6-6 preflight/dev/review/done | 6-6 未 done 时 `3-8` 保持 blocked | **P2，不阻断 dev 开工**；须 dev 交付内容并在 done 关闭。→ CONDITIONAL_GO |
| `PHASE-ISSUE-001` | `PROCESS-GATE-ALL` | `OPEN` | 每个 Story done registration | done-registration 未写明证据标准则 `BLOCKED_LEDGER_OPEN` | **不阻断 preflight/dev**；仅在 done registration 触发。非本 Story 阻塞项（同 6-3/6-4/6-5 登记模式，`phase-issue-ledger.md:127-132`） |
| `PHASE-ISSUE-029` | `runtime/fake-harness-ui-polish-follow-up` | `OPEN` | follow-up 开工后 | 不阻塞 `3-6`，不回滚 `7-1/7-2/7-3` | **不归属 6-6，不影响**（`phase-issue-ledger.md:54`） |

- 其余 `PHASE-ISSUE-002~028`：均 `RESOLVED` 或归属其他 Story，且均非 6-6 归属，不影响本 Story 开工。
- 台账 §2 阻断总则（`phase-issue-ledger.md:18-20`）：台账问题为 P2/产品确认项，不回溯阻断已完成的 `0-1`~`0-8`；触发时机到且仍 `OPEN`/`IN_PROGRESS` 时归属 Story 不得登记 `done`。对本 Story：`PHASE-ISSUE-013` 触发时机含 dev，但阻断规则只锁 `3-8` 的 done，不锁 6-6 dev。
- **台账命中结论：无 P0；本 Story P2 一条（`PHASE-ISSUE-013`）→ CONDITIONAL_GO；`PROCESS-GATE-ALL`（`PHASE-ISSUE-001`）仅 done 阶段触发，非开工阻断。**

---

## In Scope Issues（本 Story dev/review/done 须处理）

1. **`PHASE-ISSUE-013`（P2，OPEN，归属 6-6）**：dev 阶段交付真实 `review_contract_v1` 内容（非 `PLACEHOLDER_ONLY`）并证明 ReviewerAgent 阻塞条件可执行；review 通过后于 done registration 以复审 `PASS` / `Done Eligibility=YES` / `Allowed Status Transition=review -> done` + 代码提交 + 测试证据关闭本 Issue（对齐 6-3/6-4/6-5 登记模式，`phase-issue-ledger.md:128-132`）。
2. **`PHASE-ISSUE-001`（PROCESS-GATE-ALL，OPEN）**：done registration 阶段登记本 Story 证据标准（非 dev 阻断）。
3. **PF-6-6-P1-1（引用缺陷，P1，非台账）**：dev 阶段修正 `mvp_execution_design.md` 第 141-146/135-146 行 "Runtime Commit Pipeline Step 6-7" 的归属错误——改引 `control-resolution-plan.md §6`（`control-resolution-plan.md:133-146`，Step 7 二次 StateGuard 在 `:143`），或改引 `mvp_execution_design.md §3.1 Step 8`（`mvp_execution_design.md:551`）。涉及 Story 正文 `6-6:59` 与 `6-6:308`。

---

## Out of Scope Issues（本 Story 不得触碰）

- `3-8-real-model-harness-integration`：本 Story 仅满足 `3-8` 四核心 Skill 前置**之一**；**不得借本 Story 解除 `3-8` 的 blocked**（`3-8` 解除须后续 Sprint Planning 重新确认）。
- `6-7`/`6-8`/`6-9`（`fact_conflict_v1`/`report_generation_v1`/`story_card_v1`）：对应 `PHASE-ISSUE-014/015/016`，不属本 Story。
- `PHASE-ISSUE-029`（runtime/fake-harness-ui-polish-follow-up）：不属本 Story。
- 6-1 所有文件（`skills/loader.py`、`enforcement.py`、`errors.py`、`fixtures/registry/*`、`fixtures/skill_loader/*`）：只消费，不得修改（`6-6:72`）。
- 6-2 所有文件（`skills/reviewer_requirement.py`、`fixtures/reviewer_requirements/*.json`）：只对齐，不得重新定义阻塞条件（`6-6:72`、`:85`）。
- 契约 schema（`contracts/review_result.schema.json` 属 0-7、`contracts/skill_contract.schema.json` 属 0-6）：不得修改（对齐 6-2 边界 `6-2-reviewer-requirement-fixtures.md:73`）。

---

## Required During Dev（须写入本 Story 执行计划的条件）

1. **交付 `review_contract_v1` 三要素 + 完整 `SkillContract`**（解 `PHASE-ISSUE-013`）：
   - `prompt_template.md`：中文 prompt，含变量占位符 `{output_type}`/`{draft_content}`/`{skill_output_schema}`/`{source_refs}`/`{current_lifecycle_state}`/`{current_blocking_issue}`；覆盖六类 `output_type`（AC1）；六类阻塞条件逐字段对齐 `control-resolution-plan.md:121-131` 与 `contraction.md:524-533`（AC2，已与 6-2 声明交叉核对一致，见 `6-6:141-146` 草稿）；显式红线"不接收隐藏思维链""不得提交事件/写状态"（AC3/AC4，`6-6:108-111`）；要求六项 `policy_checks` 逐一布尔判定 + 综合 `decision`（AC5，`6-6:133-150`）。
   - `output_schema.json`：字段完整对应 `ReviewResult`（`contraction.md:138-159`），含 `schema_version=review_result.v1`、`decision` 三态、`policy_checks` 六项、`accepted_draft_hash`、`audit_summary`、`created_at`（AC6）；禁用字段 `next_state`/`state_change`/`transition`/`commit_intent`/`event_type` 不得出现（AC9）。
   - `success_example_feedback_accepted.json`（`decision=accepted`，六项 `policy_checks` 全 true，AC7）+ `failure_example_story_card_unreviewed_missing.json`（`decision=blocking_error`，触发 story_card "未标记 unreviewed"，标注触发条件与对应 `policy_checks`，AC8）；建议补 `failure_example_report_unresolved_conflict.json`（Task 3.3）。
   - `contract.json`：组装完整 `SkillContract`（`skill_id=review_contract_v1`、`version=v1`、`allowed_agents=[ReviewerAgent]`），字段对齐 `contraction.md §4.1`（`contraction.md:487-500`），**沿用同类 Skill 已建立实例化模式**（参见 `superinterviewer/skills/fixtures/skill_content/backend_feedback_v1/contract.json:1-289`：`task_type`/`input_schema`/`output_schema.content_schema`/`prompt_template`/`allowed_agents`/`tool_policy`/`privacy_policy`/`reviewer_requirement[]`/`source_ref_policy`/`blocking_conditions`）。
2. **SkillLoader 加载与校验**（Task 4）：确保 `SkillLoader.load("review_contract_v1")` 可正确加载、`SkillContractEnforcer.check_allowed_agent` 对非 ReviewerAgent 拒绝；沿用同类测试模式（`tests/test_skill_content_backend_feedback.py:10-13` 用 `validate_skill_contract`/`SKILL_CONTRACT_FIELDS` + `SkillLoader` + `SkillContractEnforcer` + `FORBIDDEN_FIELDS` 扫描）。新增 `tests/test_skill_content_review_contract.py`。
3. **与 6-2 逐字段对齐**（AC11）：`contract.json` 的 `reviewer_requirement`/`blocking_conditions` 措辞须与 `superinterviewer/skills/fixtures/reviewer_requirements/*.json`（6-2 产物）及 `control-resolution-plan.md §5.4`/`contraction.md §4.3` 原文一致，不得产生第二套表述（`6-6:85`、`:303`）。
4. **`tool_result` 范围声明**（AC1）：在 Dev Notes 说明 `tool_result` 为条件需要，不在本 Story 强制覆盖范围，留待后续扩展（`6-6:17`）。
5. **修正 PF-6-6-P1-1 引用归属**（P1，非阻断）：更新 `6-6:59` 与 `6-6:308` 的 `mvp_execution_design.md` 第 141-146/135-146 行 "Runtime Commit Pipeline Step 6-7" 引用为正确出处（`control-resolution-plan.md:133-146` Step 7，或 `mvp_execution_design.md:551` Step 8）。
6. **done registration 闭环**：复审 `PASS` / `Done Eligibility=YES` / `Allowed Status Transition=review -> done` + 代码提交 + 测试证据（聚焦 + 全量 unittest + `contracts.validate ok=true` + compileall，对齐 6-3/6-4/6-5 证据标准 `phase-issue-ledger.md:128-132`）；登记 `PHASE-ISSUE-013` `OPEN -> RESOLVED`、`PHASE-ISSUE-001` `OPEN -> OPEN`（PROCESS-GATE-ALL 证据标准登记，非阻断）；**不解锁 `3-8`**。

---

## Files Read（实际读取文件）

1. `_bmad-output/implementation-artifacts/stories/6-6-skill-content-review-contract-v1.md`（目标 Story 全文）
2. `_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md`（台账全文）
3. `_bmad-output/implementation-artifacts/stories/story-index.md`
4. `_bmad-output/implementation-artifacts/sprint-status.yaml`
5. `_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md`（前置 1，Dev Agent Record + File List）
6. `_bmad-output/implementation-artifacts/stories/6-2-reviewer-requirement-fixtures.md`（前置 2，Dev Agent Record + File List）
7. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md`（FA-INV-01~10、§3.2、§3.6）
8. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md`（§1.2、§3.1、§3.3）
9. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/control-resolution-plan.md`（§5.3、§5.4、§6）— Story 重度引用的阻塞条件权威来源
10. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md`（§1.5、§2.6、§4.1、§4.3）
11. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md`（E-06、SKILL CONTENT READINESS）
12. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md`（L3.S1~S3、L4.A5）
13. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_contract_binding.md`（E-06 绑定）
14. `superinterviewer/skills/fixtures/skill_content/backend_feedback_v1/contract.json`（同类 SkillContract 实例化模式）
15. `tests/test_skill_content_backend_feedback.py`（同类测试模式，前 60 行）
16. Glob：`superinterviewer/skills/**/*`（核对 6-1/6-2 产物 + 同类 Skill 目录布局 + 确认 `review_contract_v1/` 尚不存在）

> 未读：`prd-rewritten-v2.1.md`（Story References 引用 FR-28 `:406-416`、NFR-3 `:439-441`，非必读输入；相关不变量已由 FA-INV-07/`contraction.md §4.4` 覆盖，不影响开工判断）。

---

## Evidence（证据，file_path:line_number）

**目标 Story 状态与范围**
- `6-6-skill-content-review-contract-v1.md:3`（Status: ready-for-dev）
- `6-6-skill-content-review-contract-v1.md:17-33`（AC1-AC11）
- `6-6-skill-content-review-contract-v1.md:35-49`（Tasks 1-5）
- `6-6-skill-content-review-contract-v1.md:53-80`（控制边界/不得越过）
- `6-6-skill-content-review-contract-v1.md:82-92`（依赖前置 + fake/stub/real 策略）
- `6-6-skill-content-review-contract-v1.md:104-296`（已草拟 prompt template / output schema / fixture）
- `6-6-skill-content-review-contract-v1.md:314-334`（Dev Agent Record 待填写，符合未开工状态）

**前置状态**
- `sprint-status.yaml:77`（6-1 done）、`sprint-status.yaml:78`（6-2 done）、`sprint-status.yaml:82`（6-6 ready-for-dev）、`sprint-status.yaml:63`（3-8 blocked）
- `story-index.md:61`（6-1 done）、`story-index.md:62`（6-2 done）、`story-index.md:66`（6-6 ready-for-dev，硬阻塞 3-8）、`story-index.md:56`（3-8 blocked）
- `6-1-skill-loader-and-enforcement.md:7`（Status: done）、`:111-166`（Dev Agent Record + File List）、`:2`（baseline_commit 8af0e9c）
- `6-2-reviewer-requirement-fixtures.md:7`（Status: done）、`:115-184`（Dev Agent Record + File List）、`:2`（baseline_commit 2619943）

**前置产物（Glob 实测存在）**
- 6-1：`superinterviewer/skills/loader.py`、`enforcement.py`、`errors.py`、`fixtures/registry/fixture_skill_v1.json`、`fixtures/skill_loader/{valid_contract,version_mismatch,missing_required_field,disallowed_agent,output_schema_mismatch}.json`
- 6-2：`superinterviewer/skills/reviewer_requirement.py`、`fixtures/reviewer_requirements/{question,feedback,conflict,next_actions,report,story_card,tool_result}.json`、`fixtures/reviewer_requirements/cases/*.json`（14 个）
- 同类 Skill 已落地：`fixtures/skill_content/{coverage_plan_v1,question_generation_v1,backend_feedback_v1}/`（含 `contract.json`+`prompt_template.md`+`output_schema.json`+fixture）
- 目标目录 `fixtures/skill_content/review_contract_v1/` 尚不存在（预期）

**控制边界（FA-INV-01~10）**
- `final-architecture-v1.md:249-260`（FA-INV-01~10）、`:257`（FA-INV-07）、`:115`（ReviewerAgent 输出边界）、`:198`（review_contract_v1 -> POLICY_LAYER）、`:49`（skills/ 边界）
- `mvp_execution_design.md:116`（ReviewerAgent 允许/禁止输出）、`:118`（AgentDraft 禁用字段）、`:540-554`（§3.1 提交流程）、`:551`（Step 8 二次 StateGuard）、`:620`（skills/ 不保存用户事实）
- `control-resolution-plan.md:119`（ReviewerAgent 不接收 hidden CoT）、`:121-131`（§5.4 六类阻塞条件）、`:133-146`（§6 Runtime Commit Pipeline）、`:143`（Step 7 二次 StateGuard）
- `contraction.md:138-159`（§1.5 ReviewResult schema）、`:151-156`（policy_checks 六项）、`:161-167`（decision 行为）、`:424`（ReviewContext 禁用输入）、`:487-500`（§4.1 SkillContract 字段）、`:512`（review_contract_v1 POLICY_LAYER）、`:523-533`（§4.3 七类阻塞条件）
- `epics_v2-1.md:175`（E-06 POLICY_LAYER）、`:179`（review_contract_v1 声明六类阻塞条件）、`:546-576`（SKILL CONTENT READINESS）、`:570`（review_contract_v1 为四核心 Skill 之一）
- `execution_graph.md:50-52`（L3.S1/S2/S3）、`:64`（L4.A5 ReviewerAgent）
- `epics_contract_binding.md:15`（E-06 绑定 SkillContract/ReviewerRequirement/blocking conditions）

**台账**
- `phase-issue-ledger.md:13`（状态枚举）、`:18-20`（§2 阻断总则：P2/产品确认项，不回溯阻断 0-1~0-8）、`:26`（PHASE-ISSUE-001 PROCESS-GATE-ALL OPEN）、`:38`（PHASE-ISSUE-013 归属 6-6 OPEN）、`:54`（PHASE-ISSUE-029 follow-up OPEN）、`:127-132`（6-3/6-4/6-5 done 登记模式）

**引用缺陷（PF-6-6-P1-1）**
- `6-6-skill-content-review-contract-v1.md:59`（Dev Notes 误引 mvp_execution_design.md 第 141-146 行 Runtime Commit Pipeline Step 6-7）
- `6-6-skill-content-review-contract-v1.md:308`（References 误引 mvp_execution_design.md #3.1 Runtime Commit Pipeline 135-146 行 Step 6-7）
- 正确出处：`control-resolution-plan.md:133-146`（§6 Runtime Commit Pipeline）、`:142-143`（Step 6-7，Step 7 二次 StateGuard）；或 `mvp_execution_design.md:551`（§3.1 Step 8 二次 StateGuard）

**同类 SkillContract 实例化模式**
- `superinterviewer/skills/fixtures/skill_content/backend_feedback_v1/contract.json:1-289`（完整 SkillContract 字段实例）
- `superinterviewer/skills/fixtures/skill_content/backend_feedback_v1/contract.json:202-204`（allowed_agents 模式）
- `superinterviewer/skills/fixtures/skill_content/backend_feedback_v1/contract.json:225-265`（reviewer_requirement 数组模式）
- `tests/test_skill_content_backend_feedback.py:10-13`（validate_skill_contract + SkillLoader + SkillContractEnforcer 引用）、`:18-27`（FORBIDDEN_FIELDS 集合）

---

## Execution Advice（是否允许进入 bmad-dev-story）

**Verdict 为 `CONDITIONAL_GO`（非 `GO`）。按预检规则，不得在条件落实前直接建议执行实现。**

允许进入 `bmad-dev-story` 的**前提条件**（须先写入本 Story 执行计划 / Dev Notes）：

1. 将 `PHASE-ISSUE-013`（P2，OPEN）的解法与 done-registration 闭环标准写入执行计划（§Required During Dev 第 1、6 项）。
2. 将 PF-6-6-P1-1 引用缺陷修正项写入执行计划（§Required During Dev 第 5 项），dev 阶段一并修正。
3. dev 阶段沿用同类 Skill（6-3/6-4/6-5）已建立的 `contract.json` + `tests/test_skill_content_review_contract.py` 模式，确保 `SkillLoader` 可加载 `review_contract_v1`、`allowed_agents=[ReviewerAgent]` 强制校验通过。

以上条件均为 dev/done 阶段可落实项，**不构成开工阻断**。在执行计划写入上述条件后，**允许进入 `bmad-dev-story`**；实现期间须逐项闭环，done registration 须以复审 `PASS` / `Done Eligibility=YES` / `Allowed Status Transition=review -> done` 关闭 `PHASE-ISSUE-013`，且不得解锁 `3-8`。
