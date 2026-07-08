# Story 6-3 开工预检（Preflight）— coverage_plan_v1 Skill 内容定义

- 预检对象：`6-3-skill-content-coverage-plan-v1`
- 预检模式：单 Story 只读开工预检（除本报告外不修改任何文件）
- 预检时间：2026-07-07 23:07（Asia/Shanghai）
- 预检依据：用户硬性预检规则 + `bmad-check-implementation-readiness` skill 角色（Product Manager，需求可追溯性与计划缺口识别）

## Verdict

**Verdict：CONDITIONAL_GO**

- Story：`6-3-skill-content-coverage-plan-v1`（非 `3-8`，3-8 专项四 Skill 硬确认规则不适用，见 §Preconditions Checked 末尾）
- 预检结论：可进入 `bmad-dev-story`，但必须先把下列 P1 澄清项与 P2 执行计划项写入本 Story 执行计划；不得在未处理 P1 澄清项前直接进入实现。

## Blocking Items（按 P0/P1/P2 分级）

### P0（阻断开工）
- 无。

### P1（需在开工前/开工中澄清，影响实现判断，但有权威 ground-truth 可裁定，故不升级为 NO_GO）
- **P1-1（台账外·Story 内部不一致）output payload schema 字段名与 `SessionState.coverage[]` 不一致**
  - 现象：AC4（`6-3-skill-content-coverage-plan-v1.md:25`）要求 schema 能映射到 `SessionState.coverage[]` 字段集合 `coverage_id`、`name`、`weight`、`status`、`evidence_refs`；但 Story 给出的示例 schema（`6-3-skill-content-coverage-plan-v1.md:183-189`）使用 `initial_status`（固定 `not_started`）与 `source_refs`，且 `initial_status="not_started"` 不在 `SessionState.coverage[].status` 枚举 `new|in_progress|covered|weak`（`mvp_execution_design.md:269`）内。
  - 影响：dev 若照搬示例 schema，会与 AC4 + `contraction.md:86` 的 `SessionState.coverage[]` 字段名出现 `initial_status↔status`、`source_refs↔evidence_refs` 的映射缺口，后续 EPIC 1/EPIC 2 需做字段转换。
  - 不阻塞理由：Story 已自感知——Task 2.2（`6-3-skill-content-coverage-plan-v1.md:39`）明确要求"交叉核对字段与 `SessionState.coverage[]`、`coverage_plan_generated` payload 一致，避免后续 EPIC 2/EPIC 1 需要做字段映射转换"；示例 schema 标注为"简化 draft"（`6-3-skill-content-coverage-plan-v1.md:171`）。权威 ground-truth 为 `contraction.md:86` 与 `mvp_execution_design.md:264-272`。
  - 必须动作：dev 在 Task 2 阶段显式裁定字段命名（建议直接对齐 `status`/`evidence_refs`，或显式声明 coverage_plan 输出字段→SessionState 字段的映射并在 Dev Notes 记录理由）。

- **P1-2（台账外·模糊引用）`SkillContract.version` 取值与 6-1 `SkillLoader` 期望不一致的风险**
  - 现象：Task 4（`6-3-skill-content-coverage-plan-v1.md:44`）描述"组装为完整 `SkillContract` 实例（`skill_id=coverage_plan_v1`, `version=v1`）"。但 6-1 `SkillLoader` 的 `expected_version` 默认为 `"skill_contract.v1"`（`superinterviewer/skills/loader.py:17`），版本不符会抛 `SkillVersionMismatchError`（`superinterviewer/skills/loader.py:40-42`）；6-1 注册表 fixture 的 `version` 字段实取 `"skill_contract.v1"`（`superinterviewer/skills/fixtures/registry/fixture_skill_v1.json:3`）。
  - 影响：dev 若按字面把 `version` 写成 `"v1"`，`contract.json` 将无法被 6-1 `SkillLoader.load()` 加载，直接违反 Task 4"确保能被 6-1 的 `SkillLoader` 正确加载和校验"。
  - 不阻塞理由：`SkillLoader` 与 fixture 是权威 ground-truth，且 Task 4 的成功标准（可加载）会强制 dev 发现正确取值。
  - 必须动作：dev 必须将 `SkillContract.version` 设为 `"skill_contract.v1"`（schema 版本），`"v1"` 仅作为 `skill_id` 后缀语义；不得混用。

### P2（写入执行计划，不阻断开工）
- **P2-1（台账命中）`PHASE-ISSUE-010` 归属本 Story，状态 `OPEN`**
  - 证据：`phase-issue-ledger.md:35`（归属 `6-3-skill-content-coverage-plan-v1`；触发时机含 `6-3` preflight/dev/review/done registration；阻断规则"`6-3` 未 done 时，`3-8-real-model-harness-integration` 继续保持 blocked"）。
  - 必须动作：本 Story 的交付物即为该 Issue 的关闭证据；done registration 阶段必须把 review/fixture/产品验收证据写回台账 `PHASE-ISSUE-010` 完成证据列，并把状态推进为 `RESOLVED`。该 Issue 阻断规则只阻塞 `3-8` 解除与 `6-3` done，不阻塞 `6-3` 开工。

- **P2-2（台账外）`contract.json` 被 6-1 `SkillLoader` 发现的机制未在 Story 中明确**
  - 现象：Story 把 `contract.json` 放在 `superinterviewer/skills/fixtures/skill_content/coverage_plan_v1/contract.json`（`6-3-skill-content-coverage-plan-v1.md:68`）；但 6-1 `SkillLoader.load()` 仅从 `registry_dir` 读取 `*.json`（默认 `superinterviewer/skills/fixtures/registry/`，`superinterviewer/skills/loader.py:15-16,45-51`）。
  - 不阻塞理由：6-1 `loader.py:15` 注释已预判"real skill content stories must pass registry_dir explicitly"。
  - 必须动作：dev 在 Task 4 显式决定注册/发现机制（三选一：将 `contract.json` 放入/链接入 `fixtures/registry/`；或测试与运行期以 `registry_dir` 显式指向 `skill_content/coverage_plan_v1/`；或在 `registry/` 增加指向真实内容的注册条目），并保证 `SkillLoader.load("coverage_plan_v1")` 能解析到唯一契约。

- **P2-3（台账外）`contract.json` 必须含 6-1 校验的全部 12 个 `SKILL_CONTRACT_FIELDS`**
  - 证据：6-1 `loader.py:75-76` 用 `SKILL_CONTRACT_FIELDS` 做缺字段校验；`contraction.md:487-500` 列出 12 字段；`fixture_skill_v1.json:1-64` 给出完整模板。
  - 必须动作：Task 4 的"完整 `SkillContract` 实例"必须含 `skill_id`、`version`、`task_type`、`input_schema`、`output_schema`、`prompt_template`、`allowed_agents`、`tool_policy`、`privacy_policy`、`reviewer_requirement`、`source_ref_policy`、`blocking_conditions` 全部字段（Story Task 4 仅枚举了 `skill_id`/`version`/`allowed_agents`，dev 须以 `fixture_skill_v1.json` 为模板补齐其余字段）。

- **P2-4（台账外·控制边界标签 nuance）`POLICY_LAYER` 与 §3.6 `EXECUTION协议` 的措辞张力**
  - 现象：Story 与 `story-index.md:63` 把 6-3 控制边界标为 `POLICY_LAYER（内容定义）`；`final-architecture-v1.md:192` 把 `coverage_plan_v1` 归为"EXECUTION（执行）协议"。
  - 不阻塞理由：二者可调和——EPIC 6/Skill System 整体属 `POLICY_LAYER`（`final-architecture-v1.md:37,49`、`epics_v2-1.md:175`），§3.6 的"EXECUTION协议"指该 Skill 协议化的是一个执行类 Agent（PlannerAgent），而非控制边界冲突；与 FA-INV-01~10 不冲突（见 §控制边界核对）。
  - 必须动作：dev/reviewer 知悉该措辞差异即可，无需改架构文档；Story 的"只声明 prompt+schema、不执行/不写状态/不提交事件"边界与 FA-INV-07/08 一致。

- **P2-5（台账外·参考未独立核验）`prd-rewritten-v2.1.md` 第 148-156 行 FR-4 未在本预检独立读取**
  - 现象：Story AC2（`6-3-skill-content-coverage-plan-v1.md:16-20`）与失败样例 2（`6-3-skill-content-coverage-plan-v1.md:383`）引用 `prd-rewritten-v2.1.md` 第 148-156 行 FR-4；该文件不在本次必读输入清单内，未独立核验。
  - 不阻塞理由：AC2 已显式转述 FR-4 四条约束（≥3 后端/服务端考点；每考点含名称/权重/出题依据/初始状态；不脱离后端语境；权重可解释）。
  - 必须动作：dev 在 Task 1 阶段对齐 FR-4 原文措辞（`prd-rewritten-v2.1.md:148-156`），确认 prompt template 措辞与 FR-4 完全一致。

## Preconditions Checked（前置 Story 状态与产物证据）

### 硬前置：`6-1-skill-loader-and-enforcement`（唯一硬依赖，`6-3-skill-content-coverage-plan-v1.md:80`、`story-index.md:63`）
- 状态：`done`
  - Story 正文：`6-1-skill-loader-and-enforcement.md:7`（`Status: done`）
  - sprint-status：`sprint-status.yaml:77`（`6-1-skill-loader-and-enforcement: done`）
  - story-index：`story-index.md:61`（`done`）
- Dev Agent Record：已填写（`6-1-skill-loader-and-enforcement.md:111-166`；Agent Model Used = GPT-5 Codex；Debug Log、Completion Notes、File List 齐全）。
- File List 与磁盘产物核对（Glob 实测一致）：
  - `superinterviewer/skills/errors.py` ✓
  - `superinterviewer/skills/loader.py` ✓（`SkillLoader.load` + 版本/缺字段校验，`loader.py:29-43,75-76`）
  - `superinterviewer/skills/enforcement.py` ✓
  - `superinterviewer/skills/fixtures/registry/fixture_skill_v1.json` ✓（完整 `SkillContract` 模板，`fixture_skill_v1.json:1-64`）
  - `superinterviewer/skills/fixtures/skill_loader/{valid_contract,version_mismatch,missing_required_field,disallowed_agent,output_schema_mismatch}.json` ✓（5 类 fixture）
  - `tests/test_skill_loader.py` ✓
- 复审与完成登记证据（Glob 实测存在）：
  - 复审：`_bmad-output/implementation-artifacts/audits/code-review/6-1-skill-loader-and-enforcement-re-review-20260704-1953.md`（`PASS` / `Done Eligibility=YES` / `Allowed Status Transition=review -> done`，见 `phase-issue-ledger.md:78`）
  - 完成登记：`_bmad-output/implementation-artifacts/audits/status/6-1-skill-loader-and-enforcement-done-registration-20260704-2008.md`
  - 代码提交：`8af0e9c3d32e7119a4a943a6e087c33f3fc78e73`（`6-1-skill-loader-and-enforcement.md:109`）
- 结论：**`BLOCKED_PREDECESSOR_STATUS` 不触发；`BLOCKED_PREDECESSOR_ARTIFACTS` 不触发。** 6-1 已 done 且产物齐备，6-3 的 `SkillLoader` 加载/校验机制可用。

### 传递前置：`0-6-skill-contract-schema`（6-1 的硬前置，6-3 间接依赖其 `SkillContract` 结构）
- 状态：`done`（`sprint-status.yaml:35`、`story-index.md:37`）。
- 产物实测存在：`superinterviewer/contracts/skill_contract.schema.json`、`superinterviewer/contracts/skill_contract_validate.py`（Glob 实测；6-1 `loader.py:7` 复用其 `SKILL_CONTRACT_FIELDS`）。

### 非前置但相关：`6-2-reviewer-requirement-fixtures`
- 6-3 不依赖 6-2（`story-index.md:63` 仅列 6-1 为前置）；6-2 已 `done`（`sprint-status.yaml:78`），其 `reviewer_requirement.py` 与 7 类 `reviewer_requirements` fixture 实测存在，可供 6-3 失败样例阻塞条件模式参考（`6-3-skill-content-coverage-plan-v1.md:28` 提及复用 6-2 模式）。

### 3-8 专项四 Skill 硬确认规则：不适用
- 目标 Story 是 `6-3`，**非** `3-8-real-model-harness-integration`，故"必须额外确认 6-3/6-4/6-5/6-6 全部 done 且 `prompt_template.md`/`output_schema.json`/fixture/`contract.json` 实际存在"的规则不触发。
- 旁注（不构成 6-3 开工条件）：`3-8` 仍 `blocked`（`sprint-status.yaml:63`、`story-index.md:56`），因 6-3/6-4/6-5/6-6 均未 done；`PHASE-ISSUE-010`~`013`（`phase-issue-ledger.md:35-38`）均 `OPEN`。本 Story 完成仅满足四前置之一。

## 控制边界核对（vs `final-architecture-v1.md` FA-INV-01~10）

6-3 控制边界 = **POLICY_LAYER（内容定义）**，只声明 prompt template + output payload schema + fixture + `SkillContract` 实例，不执行模型调用、不写状态、不提交事件（`6-3-skill-content-coverage-plan-v1.md:49-51,71-76`）。逐项核对：

| 不变量 | 6-3 一致性 | 证据 |
| --- | --- | --- |
| FA-INV-01 Runtime 唯一 CONTROL_PLANE | 一致（6-3 不触控制面） | `final-architecture-v1.md:251`；6-3 不含控制面行为 |
| FA-INV-02 Runtime 唯一 STATE OWNER | 一致（6-3 不写 state） | `final-architecture-v1.md:252`；`6-3-skill-content-coverage-plan-v1.md:76` |
| FA-INV-03 Runtime 唯一 FLOW OWNER | 一致（prompt 明令禁止 next_state/流程跳转） | `final-architecture-v1.md:253`；`6-3-skill-content-coverage-plan-v1.md:104` |
| FA-INV-04 Agent Layer 只 EXECUTION | 一致（6-3 是 Skill 内容，约束 PlannerAgent 只输出考点） | `final-architecture-v1.md:254`；`6-3-skill-content-coverage-plan-v1.md:104-108` |
| FA-INV-05 Tool Router 只 TOOL ACCESS | 一致（6-3 不涉及工具） | `final-architecture-v1.md:255`；`6-3-skill-content-coverage-plan-v1.md:74` |
| FA-INV-06 Memory Layer 只 MEMORY | 一致（6-3 不触记忆） | `final-architecture-v1.md:256` |
| FA-INV-07 Policy 由 Runtime 强制，ReviewerAgent 只返回结果 | 一致（6-3 只声明策略，不强制） | `final-architecture-v1.md:257`；`6-3-skill-content-coverage-plan-v1.md:51,76` |
| FA-INV-08 框架输出须先降级为 AgentDraft/ToolResult/ReviewResult | 一致（output_schema 映射 `AgentDraft.content`） | `final-architecture-v1.md:258`；`6-3-skill-content-coverage-plan-v1.md:55,156` |
| FA-INV-09 events.jsonl 为事实源 | 一致（6-3 不写事件） | `final-architecture-v1.md:259`；`6-3-skill-content-coverage-plan-v1.md:76` |
| FA-INV-10 blocking_issue=fact_conflict 正交标记 | 一致（6-3 不触 blocking_issue） | `final-architecture-v1.md:260` |

结论：6-3 控制边界与 FA-INV-01~10 一致；`skills/` 模块边界（`final-architecture-v1.md:49`：提供 task IO schema/prompt/权限/验收规则，不保存用户事实、不替代 Agent/Tool）与 Story"可修改文件位置"（`6-3-skill-content-coverage-plan-v1.md:62-69`，明确不得改 6-1 的 `loader.py`/`enforcement.py`）吻合。唯一措辞张力见 P2-4，不构成不变量违反。

## Ledger Findings（台账命中与影响开工判定）

| Issue ID | 归属 | 状态 | 触发时机 | 阻断规则 | 对 6-3 开工影响 |
| --- | --- | --- | --- | --- | --- |
| `PHASE-ISSUE-010` | `6-3-skill-content-coverage-plan-v1` | `OPEN` | 6-3 preflight/dev/review/done registration | `6-3` 未 done 时 `3-8` 继续保持 blocked | **P2，不阻断开工**；交付物即关闭证据，done registration 写回台账 |
| `PHASE-ISSUE-001` | `PROCESS-GATE-ALL` | `OPEN` | 每个 Story 的 done registration | done-registration 须写明证据标准 | **不阻断 preflight/dev**（触发时机为 done registration）；6-3 done 时按复审 `PASS`/`Done Eligibility=YES`/`review -> done` 标准登记 |
| `PHASE-ISSUE-011`/`012`/`013` | `6-4`/`6-5`/`6-6` | `OPEN` | 各自 preflight~done | 各未 done 时 `3-8` 继续 blocked | **不归属 6-3，不影响 6-3 开工**（sibling Skill） |
| `PHASE-ISSUE-029` | `runtime/fake-harness-ui-polish-follow-up` | `OPEN` | follow-up preflight~review | 不回滚 7-1/7-2/7-3 done | **不归属 6-3，不影响 6-3 开工**（UI 文案 follow-up） |

台账命中规则应用：
- 无 P0 命中 → 不触发 NO_GO(P0)。
- 当前 Story 台账命中仅 `PHASE-ISSUE-010`（P2），其阻断规则明确只阻塞 `3-8`/`6-3 done`，不阻塞开工 → 按规则为 CONDITIONAL_GO，写入执行计划（P2-1）。
- 无当前 Story 的台账 P1 命中；P1-1/P1-2 为预检发现的 Story 内部问题（台账外），有权威 ground-truth 可裁定，不升级 NO_GO。

## In Scope Issues（本 Story 范围内、须在本 Story 处理）

1. P1-1 output payload schema 字段名与 `SessionState.coverage[]` 对齐（`6-3-skill-content-coverage-plan-v1.md:25,39,183-189` vs `contraction.md:86`、`mvp_execution_design.md:264-272,269`）。
2. P1-2 `SkillContract.version` 取值须为 `"skill_contract.v1"`（`6-3-skill-content-coverage-plan-v1.md:44` vs `superinterviewer/skills/loader.py:17,40-42`、`fixture_skill_v1.json:3`）。
3. P2-2 `contract.json` 被 `SkillLoader` 发现的注册机制（`6-3-skill-content-coverage-plan-v1.md:68` vs `superinterviewer/skills/loader.py:15-16,45-51`）。
4. P2-3 `contract.json` 含全部 12 个 `SKILL_CONTRACT_FIELDS`（`6-3-skill-content-coverage-plan-v1.md:44` vs `contraction.md:487-500`、`fixture_skill_v1.json:1-64`）。
5. P2-4 控制边界标签 `POLICY_LAYER` ↔ `EXECUTION协议` 措辞张力（`story-index.md:63` vs `final-architecture-v1.md:192`），知悉即可。
6. P2-5 FR-4 原文措辞对齐（`6-3-skill-content-coverage-plan-v1.md:16-20,383` → `prd-rewritten-v2.1.md:148-156`）。
7. AC7 禁用字段核验：output schema 与两个 fixture 不得含 `next_state`/`state_change`/`transition`/`commit_intent`/`event_type`（`6-3-skill-content-coverage-plan-v1.md:29` vs `contraction.md:128-136`）。示例 fixture 当前未含禁用字段，dev 落盘时须保持。

## Out of Scope Issues（不在本 Story 范围、不得由 6-3 处理）

1. `3-8-real-model-harness-integration` 的真实模型接入与四 Skill 前置汇总确认（属 `3-8` preflight；6-3 仅满足四前置之一）。
2. `6-4`/`6-5`/`6-6`/`6-7`/`6-8`/`6-9` 各自 Skill 内容定义（sibling Story）。
3. `PHASE-ISSUE-029` runtime/fake harness UI token 文案（归属 follow-up，不回滚 7-x done）。
4. `SkillLoader`/`SkillContractEnforcer` 实现修改（6-1 所有，`6-3-skill-content-coverage-plan-v1.md:69` 明令不得改 `loader.py`/`enforcement.py`）。
5. `coverage_plan_generated` 事件提交、`SessionState` 写入、`lifecycle_state` 转移（属 Runtime/EPIC 1，`6-3-skill-content-coverage-plan-v1.md:76`）。

## Required During Dev（写入本 Story 执行计划）

1. **字段对齐裁定**：Task 2 阶段产出 output_schema.json 时，显式裁定 `coverage[]` 字段命名，使其与 `SessionState.coverage[]`（`contraction.md:86`：`coverage_id`/`name`/`weight`/`status`/`evidence_refs`）与 `coverage_plan_generated` payload（`contraction.md:563`）一致；若保留 `initial_status`/`source_refs`，须在 Dev Notes 写明到 `status`/`evidence_refs` 的映射，并确保 `status` 取值落在 `new|in_progress|covered|weak` 枚举内（`mvp_execution_design.md:269`）。→ 关闭 P1-1。
2. **version 取值**：`contract.json` 的 `version` 字段设为 `"skill_contract.v1"`；`"v1"` 仅作 `skill_id` 后缀。→ 关闭 P1-2。
3. **注册发现机制**：Task 4 显式选定 `contract.json` 的注册/发现方式，使 `SkillLoader.load("coverage_plan_v1")` 返回唯一契约（无 `SkillNotFoundError`/`duplicate`/版本不符）。→ 关闭 P2-2。
4. **完整字段**：`contract.json` 含 12 个 `SKILL_CONTRACT_FIELDS`，以 `fixture_skill_v1.json` 为模板；`allowed_agents=["PlannerAgent"]`、`task_type="coverage_plan"`、`output_schema.output_type="coverage_plan"`、`output_schema.content_schema` 与本 Story output_schema.json 一致。→ 关闭 P2-3。
5. **FR-4 措辞核对**：Task 1 prompt template 落盘前对照 `prd-rewritten-v2.1.md:148-156` 逐条核对（≥3 后端/服务端考点；名称/权重/出题依据/初始状态；不脱离后端语境；权重可解释）。→ 关闭 P2-5。
6. **禁用字段守恒**：output_schema.json 与 success/failure fixture 落盘后，回归 `python -B -m superinterviewer.contracts.validate` 与 6-1 `SkillLoader`/`SkillContractEnforcer.check_output_schema` 对 success/failure fixture 的校验（success 通过；failure 触发预期阻塞条件，不因禁用字段误判）。→ 关闭 In Scope #7。
7. **台账写回**：done registration 阶段把复审 `PASS`/`Done Eligibility=YES`/`review -> done`、fixture/test 证据、代码提交写入 `PHASE-ISSUE-010` 完成证据列并推进 `RESOLVED`；同时按 `PHASE-ISSUE-001`（PROCESS-GATE-ALL）写明证据标准。→ 关闭 P2-1。
8. **边界守住**：不得修改 `superinterviewer/skills/loader.py`/`enforcement.py`/`errors.py`（6-1 所有）、不得 import `storage/`/`tools/`/`runtime/` 实现模块；`resume_snippet`/`job_snippet` 示例须为虚构占位文本（`6-3-skill-content-coverage-plan-v1.md:69,73`）。

## Files Read（实际读取文件）

1. `_bmad-output/implementation-artifacts/stories/6-3-skill-content-coverage-plan-v1.md`（目标 Story）
2. `_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md`（台账）
3. `_bmad-output/implementation-artifacts/stories/story-index.md`
4. `_bmad-output/implementation-artifacts/sprint-status.yaml`
5. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md`
6. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md`
7. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md`
8. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md`
9. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md`
10. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_contract_binding.md`
11. `_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md`（前置 Story，核对 Dev Agent Record/File List）
12. `superinterviewer/skills/loader.py`（核对 SkillLoader 加载/版本/缺字段校验逻辑）
13. `superinterviewer/skills/fixtures/registry/fixture_skill_v1.json`（核对 SkillContract 结构模板）
14. Glob 核对：`superinterviewer/skills/**/*`、`superinterviewer/contracts/skill_contract*`、`_bmad-output/implementation-artifacts/audits/{status,code-review}/6-1-*`、`_bmad-output/implementation-artifacts/audits/preflight/*`

> 未读：`prd-rewritten-v2.1.md`（不在必读输入清单；其 FR-4 第 148-156 行由 AC2 转述，列为 P2-5 待 dev 核对）。

## Evidence（证据汇总，file_path:line_number）

- 目标 Story 状态与边界：`6-3-skill-content-coverage-plan-v1.md:3`（ready-for-dev）、`:49-51`（POLICY_LAYER）、`:62-69`（可修改文件）、`:71-76`（不得越过边界）、`:80`（硬依赖 6-1）、`:25`（AC4 SessionState 映射）、`:29`（AC7 禁用字段）、`:39`（Task 2.2 字段交叉核对）、`:44`（Task 4 contract.json）、`:68`（contract.json 路径）、`:104`（prompt 禁止 next_state/流程）、`:183-189`（示例 schema 字段）、`:383`（失败样例 2 引用）。
- 前置 6-1 状态与产物：`6-1-skill-loader-and-enforcement.md:7`（done）、`:109`（提交 8af0e9c）、`:111-166`（Dev Agent Record/File List）；`sprint-status.yaml:77`；`story-index.md:61`；`phase-issue-ledger.md:78`（复审 PASS/Done Eligibility=YES/review->done）。
- 6-1 磁盘产物（Glob 实测）：`superinterviewer/skills/loader.py`、`enforcement.py`、`errors.py`、`fixtures/registry/fixture_skill_v1.json`、`fixtures/skill_loader/*.json`（5 个）；`superinterviewer/contracts/skill_contract.schema.json`、`skill_contract_validate.py`。
- 6-1 审计报告（Glob 实测存在）：`_bmad-output/implementation-artifacts/audits/code-review/6-1-skill-loader-and-enforcement-re-review-20260704-1953.md`、`_bmad-output/implementation-artifacts/audits/status/6-1-skill-loader-and-enforcement-done-registration-20260704-2008.md`。
- SkillLoader 机制：`superinterviewer/skills/loader.py:15-16`（registry_dir 默认值 + 注释）、`:17`（expected_version="skill_contract.v1"）、`:29-43`（load 逻辑）、`:40-42`（版本不符抛错）、`:45-51`（读 registry_dir *.json）、`:75-76`（SKILL_CONTRACT_FIELDS 缺字段校验）。
- SkillContract 模板：`superinterviewer/skills/fixtures/registry/fixture_skill_v1.json:3`（version="skill_contract.v1"）、`:1-64`（12 字段完整模板）、`:25`（allowed_agents=["PlannerAgent"]）。
- 契约不变量：`contraction.md:86`（SessionState.coverage[] 字段）、`:128-136`（AgentDraft 禁用字段）、`:155`（domain_scope_valid）、`:487-500`（SkillContract 12 字段）、`:519-521`（schema 缺字段/mismatch）、`:548-549`（source_ref policy）、`:563`（coverage_plan_generated payload）。
- 架构与边界：`final-architecture-v1.md:37,49`（POLICY_LAYER/skills 边界）、`:176-198`（§3.6 Skill Placement，`:192` coverage_plan_v1→PlannerAgent EXECUTION协议）、`:251-260`（FA-INV-01~10）；`mvp_execution_design.md:110`（PlannerAgent 输出边界）、`:118`（AgentDraft 禁用字段）、`:264-272,269`（SessionState.coverage[] 与 status 枚举）、`:558-564`（创建会话子流程）；`epics_v2-1.md:175`（EPIC 6 POLICY_LAYER）、`:546-576`（SKILL CONTENT READINESS，`:567` coverage_plan_v1）；`execution_graph.md:50-51`（L3.S1/S2）。
- 台账：`phase-issue-ledger.md:26`（PHASE-ISSUE-001 PROCESS-GATE-ALL）、`:35`（PHASE-ISSUE-010 归属 6-3）、`:36-38`（PHASE-ISSUE-011/012/013）、`:54`（PHASE-ISSUE-029）。
- 状态投影：`sprint-status.yaml:63`（3-8 blocked）、`:79`（6-3 ready-for-dev）；`story-index.md:56`（3-8 blocked）、`:63`（6-3 控制边界 POLICY_LAYER、硬阻塞 3-8）。

## Execution Advice（是否允许进入 bmad-dev-story）

- **允许进入 `bmad-dev-story`，但为 CONDITIONAL_GO**：须在 dev-story 执行计划中先行落实 §Required During Dev 第 1~5 条（关闭 P1-1、P1-2、P2-2、P2-3、P2-5），再开始落盘产出物。
- 前置 6-1 已 done 且产物齐备，`SkillLoader`/`SkillContractEnforcer` 机制可用，无 `BLOCKED_PREDECESSOR_STATUS` / `BLOCKED_PREDECESSOR_ARTIFACTS`。
- 控制边界与 FA-INV-01~10 一致；无 P0；无当前 Story 台账 P1 命中；当前 Story 台账 P2（`PHASE-ISSUE-010`）阻断规则只阻塞 `3-8`/`6-3 done`，不阻塞开工。
- 禁止事项：本预检为只读审计，除本报告外未修改任何文件；dev 阶段不得改 6-1 的 `loader.py`/`enforcement.py`/`errors.py`，不得 import `storage/`/`tools/`/`runtime/` 实现，不得使用真实简历/岗位数据。
- 因 Verdict 非 GO，**不得在未处理 P1-1/P1-2 前直接推进实现**；处理完毕并在执行计划登记后，可进入 `bmad-dev-story`。
