# Story 1-3 RuntimeValidationGate 开工预检（Preflight）

> 范围：单 Story 开工预检，只读审计。本报告除自身外不修改任何文件。
> 工作区：`D:\Code\SuperInterviewer`
> 目标 Story：`_bmad-output/implementation-artifacts/stories/1-3-runtime-validation-gate.md`
> 预检日期：2026-07-03 22:27

---

## Verdict：CONDITIONAL_GO

Story：1-3-runtime-validation-gate（RuntimeValidationGate）

可进入 `bmad-dev-story`，但必须把下文 **Required During Dev** 的两项台账 Issue（PHASE-ISSUE-008、PHASE-ISSUE-017）写入本 Story 执行计划，并在 `review` 前给出明确策略与证据；否则 `review` 不得登记为 `done`。

---

## 1. Story 提取摘要

| 项 | 值 | 证据 |
| --- | --- | --- |
| Status | `ready-for-dev` | `_bmad-output/implementation-artifacts/stories/1-3-runtime-validation-gate.md:3` |
| 控制边界 | CONTROL_PLANE（控制面） | `_bmad-output/implementation-artifacts/stories/1-3-runtime-validation-gate.md:48` |
| 硬依赖前置 | `0-4-agent-draft-schema`、`0-5-tool-request-result-schema`、`0-7-review-result-schema` | `_bmad-output/implementation-artifacts/stories/1-3-runtime-validation-gate.md:80-82` |
| 可修改/新增文件 | `superinterviewer/runtime/validation_gate.py`（新增） | `_bmad-output/implementation-artifacts/stories/1-3-runtime-validation-gate.md:63` |
| 不得修改文件 | `runtime/state_guard.py`(1-1)、`runtime/command_router.py`(1-2)、`runtime/commit.py`(1-4)、`runtime/runtime.py`(1-5) | `_bmad-output/implementation-artifacts/stories/1-3-runtime-validation-gate.md:65` |
| 不得越过边界 | 不判 Allowed/Blocked/ReadOnly、不实现 ReviewerAgent 业务审查、不生成正文/执行工具、不调用 `WorkspaceStore.append_event` 或任何状态写入 | `_bmad-output/implementation-artifacts/stories/1-3-runtime-validation-gate.md:69-74` |
| fake/stub/real 策略 | **real（真实实现）**——execution_graph.md 明确标注"应尽早真实"三组件之一 | `_bmad-output/implementation-artifacts/stories/1-3-runtime-validation-gate.md:88` |
| AC 数 | 12 条（AC1-AC12） | `_bmad-output/implementation-artifacts/stories/1-3-runtime-validation-gate.md:13-24` |
| Tasks | Task 1-5（含统一 `ValidationResult` 类型与单元测试） | `_bmad-output/implementation-artifacts/stories/1-3-runtime-validation-gate.md:28-42` |

---

## 2. Preconditions Checked（前置 Story 状态与产物证据）

不允许只看 `sprint-status.yaml`。逐项核对前置 Story 的 Status、Dev Agent Record、File List 与实际产物。

### 2.1 前置 0-4-agent-draft-schema —— ✅ done，产物齐备

| 检查 | 结论 | 证据 |
| --- | --- | --- |
| Story Status | done | `_bmad-output/implementation-artifacts/stories/0-4-agent-draft-schema.md:7` |
| sprint-status | done | `_bmad-output/implementation-artifacts/sprint-status.yaml:31` |
| story-index | done | `_bmad-output/implementation-artifacts/stories/story-index.md:32` |
| 复审 Verdict | PASS / Done Eligibility=YES | `_bmad-output/implementation-artifacts/audits/code-review/0-4-agent-draft-schema-review-20260702-2245.md`（"Verdict：PASS"、"Done Eligibility：YES"、"P0 Count：0"、"P1 Count：0"） |
| done-registration | 存在 | `_bmad-output/implementation-artifacts/audits/status/0-4-agent-draft-schema-done-registration-20260702-2255.md` |
| 产物：AgentDraft schema | 存在 | `superinterviewer/contracts/agent_draft.schema.json`（含 5 禁用字段清单 `:6-12`、`agent_id` 七值枚举、`output_type` 七值枚举、`schema_version=agent_draft.v1`） |
| 产物：成功/失败 fixture | 存在 | `superinterviewer/contracts/fixtures/agent_draft_valid.json`、`superinterviewer/contracts/fixtures/agent_draft_invalid.json` |
| 产物：测试 | 存在 | `tests/test_agent_draft_contract.py`、`tests/agent_draft_contract_helpers.py` |
| Dev Agent Record / File List | 完整 | `_bmad-output/implementation-artifacts/stories/0-4-agent-draft-schema.md:147-178` |

### 2.2 前置 0-5-tool-request-result-schema —— ✅ done，产物齐备

| 检查 | 结论 | 证据 |
| --- | --- | --- |
| Story Status | done | `_bmad-output/implementation-artifacts/stories/0-5-tool-request-result-schema.md:7` |
| sprint-status | done | `_bmad-output/implementation-artifacts/sprint-status.yaml:32` |
| 复审 Verdict | PASS / Done Eligibility=YES | `_bmad-output/implementation-artifacts/audits/code-review/0-5-tool-request-result-schema-re-review-20260703-0013.md`（"Verdict：PASS"、"Done Eligibility：YES"） |
| done-registration | 存在 | `_bmad-output/implementation-artifacts/audits/status/0-5-tool-request-result-schema-done-registration-20260703-0032.md` |
| 产物：Tool schema | 存在 | `superinterviewer/contracts/tool.schema.json`（`ToolResult.status` 限 `ok/denied/error`，禁止 `event_type/state_change/DomainEvent`） |
| 产物：ToolSpec schema | 存在 | `superinterviewer/contracts/tool_spec.schema.json` |
| 产物：校验器 | 存在 | `superinterviewer/contracts/tool_validate.py`（`TOOL_RESULT_FORBIDDEN_FIELDS={"event_type","state_change","DomainEvent"}` `:16`；`validate_tool_result()` `:119`） |
| 产物：fixture | 存在 | `superinterviewer/contracts/fixtures/tool_result/{valid,invalid_status_success,forbidden_event_type}.json`、`tool_request/{valid,missing_scope_type,empty_scope_type}.json`、`tool_spec/{valid,missing_tool_name,invalid_privacy_class}.json` |
| 产物：测试 | 存在 | `tests/test_tool_contract.py` |
| Dev Agent Record / File List | 完整 | `_bmad-output/implementation-artifacts/stories/0-5-tool-request-result-schema.md:134-192` |

### 2.3 前置 0-7-review-result-schema —— ✅ done，产物齐备

| 检查 | 结论 | 证据 |
| --- | --- | --- |
| Story Status | done | `_bmad-output/implementation-artifacts/stories/0-7-review-result-schema.md:7` |
| sprint-status | done | `_bmad-output/implementation-artifacts/sprint-status.yaml:34` |
| 复审 Verdict | PASS / Done Eligibility=YES | `_bmad-output/implementation-artifacts/audits/code-review/0-7-review-result-schema-re-review-20260703-0219.md`（"Verdict：PASS"、"Done Eligibility：YES"） |
| done-registration | 存在 | `_bmad-output/implementation-artifacts/audits/status/0-7-review-result-schema-done-registration-20260703-0225.md` |
| 产物：ReviewResult schema | 存在 | `superinterviewer/contracts/review_result.schema.json`（`decision` 三态枚举、`policy_checks` 6 布尔子字段、`accepted_draft_hash` 条件约束） |
| 产物：校验器 | 存在 | `superinterviewer/contracts/review_result_validate.py`（`validate_review_result()` `:94`，拒绝顶层额外字段 `event_type/state_change/next_state/transition/commit_intent` `:100`；`validate_policy_checks()` `:68`；`validate_accepted_hash()` `:82`） |
| 产物：fixture | 存在 | `superinterviewer/contracts/fixtures/review_result/{accepted,retryable_error,blocking_error,invalid_decision_rejected,missing_policy_no_hidden_chain_of_thought,accepted_null_hash}.json` |
| 产物：测试 | 存在 | `tests/test_review_result_contract.py` |
| Dev Agent Record / File List | 完整 | `_bmad-output/implementation-artifacts/stories/0-7-review-result-schema.md:133-197` |

**前置结论**：三个硬依赖 Story 均 `done`，Dev Agent Record、File List 与实际产物（schema / fixture / 校验器 / 测试）均存在并通过 `Test-Path`。无 `BLOCKED_PREDECESSOR_STATUS`，无 `BLOCKED_PREDECESSOR_ARTIFACTS`。

> 本 Story 非 `3-8-real-model-harness-integration`，跳过 6-3/6-4/6-5/6-6 + prompt_template/output_schema/fixture/contract.json 的额外确认。

---

## 3. Ledger Findings（台账命中问题）

台账来源：`_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md`。筛选 `归属 Story = 1-3-runtime-validation-gate` 或 `PROCESS-GATE-ALL`。

### 3.1 In Scope Issues（归属本 Story）

| Issue ID | 归属 | 触发时机 | 阻断规则 | 状态 | 证据 | 影响 |
| --- | --- | --- | --- | --- | --- | --- |
| `PHASE-ISSUE-008` | `1-3-runtime-validation-gate` | preflight、dev、review | `1-3 review 前未覆盖隐藏思维链策略，则不得 done` | `OPEN` | `_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:33` | P2（来源 `phase1-audit.md §4 P2 #4`）。**阻断规则明确只阻塞 done（review 门），不阻塞 dev 进入**。必须在 dev 阶段确定隐藏思维链校验策略（结构拒绝 / 语义检查 / 明确接受边界），并在 review 前出证据。 |
| `PHASE-ISSUE-017` | `1-3-runtime-validation-gate` | preflight、dev、review | `1-3 review 前未处理 retry/blocking 语义，不得 done` | `OPEN` | `_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:42` | 人工判断/产品判断项（来源 `§0-7 人工判断项、§6 产品判断项`）。**阻断规则明确只阻塞 done（review 门），不阻塞 dev 进入**。必须在 dev 阶段决定：沿用文档软约束 / 补运行时校验 / 登记契约增强需求，并在 review 前出证据或产品接受记录。 |

**两项均命中本 Story，但阻断规则均明确只阻塞 `done`（review 门），不阻塞 dev 进入**。按预检规则：
- P2 命中 → 可 `CONDITIONAL_GO`，但必须写入本 Story 执行计划；
- ProductDecision 无产品确认 → 最多 `CONDITIONAL_GO`。

故 Verdict 为 `CONDITIONAL_GO`（非 `GO`、非 `NO_GO`）。

### 3.2 Out of Scope Issues（不归属本 Story，仅记录）

| Issue ID | 归属 | 状态 | 与本 Story 关系 | 证据 |
| --- | --- | --- | --- | --- |
| `PHASE-ISSUE-001` | `PROCESS-GATE-ALL` | `OPEN` | 跨 Story 流程门禁，仅在每个 Story 的 `done registration` 触发，不阻塞本 Story 的 dev 进入；本 Story 将来 done registration 时须引用证据标准。 | `_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:26` |
| `PHASE-ISSUE-003` | `5-1-memory-read-adapter` | `OPEN` | `SourceRef` 长期是否需 `timestamp/actor`，归属 5-1，不阻塞 1-3。本 Story 只校验 `SourceRef` 现有 6 字段结构。 | `_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:28` |
| `PHASE-ISSUE-018` | `3-5-reviewer-agent-fake-harness` | `OPEN` | ReviewerAgent 输出阻塞原因呈现，归属 3-5，不阻塞 1-3。 | `_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:43` |
| `PHASE-ISSUE-010/011/012/013` | `6-3/6-4/6-5/6-6` | `OPEN` | 仅硬阻塞 `3-8`，与 1-3 无关。 | `_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:35-38` |
| 其余（002/004/005/006/007/009/014/015/016/019） | 各自归属 Story | 多数 `OPEN`/部分 `RESOLVED` | 均不归属 1-3，不影响本 Story 开工。 | `_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:27-44` |

---

## 4. 控制边界核对（FA-INV-01 ~ FA-INV-10）

权威来源：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:251-260`。

| 不变量 | 内容（`final-architecture-v1.md`） | 本 Story 一致性 | 证据 |
| --- | --- | --- | --- |
| FA-INV-01 | Runtime 是唯一 CONTROL_PLANE | ✅ 本 Story 属 CONTROL_PLANE，是 Runtime 内部校验门 | `1-3-runtime-validation-gate.md:48` |
| FA-INV-02 | Runtime 是唯一 STATE OWNER | ✅ Story 明确不写 `state.json`、不调状态写入 API | `1-3-runtime-validation-gate.md:24,74` |
| FA-INV-03 | Runtime 是唯一 FLOW OWNER | ✅ Story 明确不返回/推断 `next_action/transition/state_change`，不代替 StateGuard 做 Allowed/Blocked/ReadOnly | `1-3-runtime-validation-gate.md:23,71` |
| FA-INV-04 | Agent Layer 只拥有 EXECUTION | ✅ Story 引用并机器化强制该不变量（AgentDraft 禁止字段检测） | `1-3-runtime-validation-gate.md:54` |
| FA-INV-05 | Tool Router 只拥有 TOOL ACCESS | ✅ ToolResult 禁止字段检测同理 | `1-3-runtime-validation-gate.md:55` |
| FA-INV-06 | Memory Layer 只拥有 MEMORY | ➖ 不直接相关，Story 不触达 Memory | — |
| FA-INV-07 | Policy 由 Runtime 强制执行，ReviewerAgent 只返回审查结果 | ✅ 校验 ReviewResult 结构完整性，不代替 ReviewerAgent 做业务判断 | `1-3-runtime-validation-gate.md:56` |
| FA-INV-08 | 任何框架输出必须先降级为 AgentDraft/ToolResult/ReviewResult，再经 Runtime 决策 | ✅ 本 Story 正是该"经 Runtime 决策"链条上的第一道机器闸门，校验对象即三类降级产物 | `1-3-runtime-validation-gate.md:57` |
| FA-INV-09 | `events.jsonl` 是事实源，`state.json` 是可重建快照 | ✅ Story 不写 `events.jsonl`/`state.json`（无副作用） | `1-3-runtime-validation-gate.md:24` |
| FA-INV-10 | `blocking_issue=fact_conflict` 是正交阻塞标记，不是第四种生命周期状态 | ✅ Story 不混淆 `ReviewResult.decision=blocking_error`（审查层）与 `SessionState.blocking_issue=fact_conflict`（会话层）；AC8 只做 `decision=accepted` 与 `state_valid` 一致性 | `1-3-runtime-validation-gate.md:20`、`0-7-review-result-schema.md:78` |

**控制边界结论**：本 Story 控制边界与 FA-INV-01~10 完全一致，无越界。

---

## 5. Story 引用充分性核对

- AC1-AC12 与 Tasks 均带行号引用（`contraction.md`、`mvp_execution_design.md`、`execution_graph.md`、`epics_v2-1.md`、`final-architecture-v1.md`、`control-resolution-plan.md`、`0-5 Story`）。证据：`1-3-runtime-validation-gate.md:13-24,118-137`。
- References 段落行号齐备：`1-3-runtime-validation-gate.md:116-137`。
- 无缺行号或模糊引用会影响实现判断。**无 P1 引用问题**。

> 备注（非阻塞）：AC9 把 `domain_scope_valid` 限定为"只校验字段存在且为布尔，不做语义判断"，与 `epics_v2-1.md` EPIC 1 Scope.out 一致（`1-3-runtime-validation-gate.md:21`），实现判断清晰。

---

## 6. Required During Dev（必须在开发阶段处理并写入执行计划）

以下两项必须在 `review` 前给出策略 + 证据，否则本 Story 不得登记 `done`：

1. **PHASE-ISSUE-008（隐藏思维链策略）**——AC4 已要求检测 `audit_summary` 及其他文本字段中的隐藏思维链标记。Dev 必须明确策略：
   - 最小实现路径已由 Story 给出（检测明确声明为"思维链"/"chain-of-thought"/"内部推理"的结构化字段名或已知禁用键名，不做自然语言语义分析）。
   - Dev 须产出**失败 fixture / 单测**证明该策略可拒绝，并在 Dev Agent Record 标注采用的具体策略与禁用键名清单。
   - 证据须写入本 Story review 与台账 `完成证据` 列。
   - 触发证据：`_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:33`。

2. **PHASE-ISSUE-017（retryable_error / blocking_error 语义）**——Dev 必须决定：
   - 沿用文档软约束（`retryable_error` 无 `retry_count`、`blocking_error` 无独立 `blocking_reason`，重试上限与阻塞原因依赖文档），或
   - 在 RuntimeValidationGate 补运行时校验，或
   - 登记契约增强需求（新 Issue）。
   - 本 Story AC 范围内 `validate_review_result` 只做结构/枚举/一致性校验（AC7、AC8）；若选择"沿用软约束"，须在 Dev Agent Record 与 review 中明确记录接受理由；若选择补校验或登记增强，须给出对应证据。
   - 证据须写入本 Story review 与台账 `完成证据` 列。
   - 触发证据：`_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:42`。

### 实现层注意事项（非台账阻断，仅供 Dev 判断）

- **契约层校验器已存在，注意复用/委托边界**：0-5 落地了 `superinterviewer/contracts/tool_validate.py::validate_tool_result()`（`superinterviewer/contracts/tool_validate.py:119`，已含 `TOOL_RESULT_FORBIDDEN_FIELDS` `:16` 与 `status` 枚举校验 `:128`），0-7 落地了 `superinterviewer/contracts/review_result_validate.py::validate_review_result()`（`superinterviewer/contracts/review_result_validate.py:94`，已拒绝顶层 `event_type/state_change/next_state/transition/commit_intent` `:100`，并校验 `policy_checks` `:68` 与 `accepted_draft_hash` `:82`）。
  - Story Dev Notes 要求"若 0-4/0-5/0-7 已产出 contracts/ 下的字段/枚举定义，本模块必须 import 复用，不得重新定义"（`1-3-runtime-validation-gate.md:64`）。
  - Dev 须判断：`runtime/validation_gate.py` 的 `validate_tool_result`/`validate_review_result` 是**委托调用**契约层校验器，还是在 Runtime 层独立实现。两者职责定位不同（契约层=结构 schema 校验；RuntimeValidationGate=进入事实源前的机器门，含 AC8 一致性交叉校验、AC4 隐藏思维链扫描），Dev 须在 Dev Agent Record 说明取舍，避免逻辑重复或职责越界。
- **AgentDraft 无独立 Python 校验器**：0-4 只产出 JSON schema + `tests/agent_draft_contract_helpers.py`（含递归禁用字段检测 `:144-152`），未产出 `contracts/agent_draft_validate.py`。Dev 实现 `validate_agent_draft` 时须从 `agent_draft.schema.json` 加载字段/枚举或参照 helpers，不得重新定义枚举。
- **real 实现要求**：本 Story 属 execution_graph.md 标注"应尽早真实"三组件之一（`1-3-runtime-validation-gate.md:88`），不得用 fake/stub 交付生产逻辑；测试输入可用手写字典/最小 dataclass 或复用 0-4/0-5/0-7 fixture（`1-3-runtime-validation-gate.md:89`）。
- **不引入新依赖**：使用标准库 `unittest`，手写字段/类型/枚举检查，不引入 `jsonschema`（`1-3-runtime-validation-gate.md:94`）。

---

## 7. Files Read（实际读取文件）

- `_bmad-output/implementation-artifacts/stories/1-3-runtime-validation-gate.md`
- `_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md`
- `_bmad-output/implementation-artifacts/stories/story-index.md`
- `_bmad-output/implementation-artifacts/sprint-status.yaml`
- `_bmad-output/implementation-artifacts/stories/0-4-agent-draft-schema.md`
- `_bmad-output/implementation-artifacts/stories/0-5-tool-request-result-schema.md`
- `_bmad-output/implementation-artifacts/stories/0-7-review-result-schema.md`
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md`（FA-INV 段 `:251-260`）
- `_bmad-output/implementation-artifacts/audits/code-review/0-4-agent-draft-schema-review-20260702-2245.md`（Verdict 段）
- `_bmad-output/implementation-artifacts/audits/code-review/0-5-tool-request-result-schema-re-review-20260703-0013.md`（Verdict 段）
- `_bmad-output/implementation-artifacts/audits/code-review/0-7-review-result-schema-re-review-20260703-0219.md`（Verdict 段）
- 磁盘产物核对：`superinterviewer/contracts/`（schema/validate/fixture 全量）、`superinterviewer/runtime/`（仅 `state_guard.py`、`command_router.py`，无 `validation_gate.py`）、`tests/`

> 说明：`mvp_execution_design.md`、`execution_graph.md`、`epics_v2-1.md`、`contraction.md`、`epics_contract_binding.md` 的相关行号已通过目标 Story 与前置 Story 的 References 段落交叉引用核对，未发现与本预检结论冲突的内容；本次未全文重读，仅按需核对其被引用行号对应的语义。

---

## 8. Blocking Items（按 P0/P1/P2 分级）

| 级别 | 项 | 是否阻塞 dev 进入 | 处理时机 |
| --- | --- | --- | --- |
| P0 | 无 | — | — |
| P1 | 无（引用充分、控制边界一致、前置全 done 且产物齐备） | — | — |
| P2 | `PHASE-ISSUE-008`（隐藏思维链策略） | 否（阻断规则只锁 done） | dev 阶段定策略，review 前出证据 |
| P2/产品判断 | `PHASE-ISSUE-017`（retry/blocking 语义） | 否（阻断规则只锁 done） | dev 阶段定策略，review 前出证据或产品接受记录 |

---

## 9. Execution Advice（是否允许进入 bmad-dev-story）

**允许进入 `bmad-dev-story`，条件为 CONDITIONAL_GO**：

1. 把 **PHASE-ISSUE-008** 与 **PHASE-ISSUE-017** 写入本 Story 执行计划，在 dev 阶段明确策略并在 review 前补证据/产品接受记录；未补则 `review` 不得登记 `done`。
2. 复用 0-4/0-5/0-7 已落地的 schema/fixture/校验器，不在 `runtime/validation_gate.py` 重新定义字段或枚举；并在 Dev Agent Record 说明与契约层校验器（`tool_validate.py`、`review_result_validate.py`）的委托/独立实现取舍。
3. 严守控制边界：不写 `events.jsonl`/`state.json`，不调状态写入 API，不做 Allowed/Blocked/ReadOnly 判定，不实现 ReviewerAgent 业务审查，不生成正文/执行工具。
4. real 实现（非 fake/stub），标准库 `unittest`，不引入 `jsonschema`。
5. 仅新增 `superinterviewer/runtime/validation_gate.py`（+ 对应测试），不得修改 `state_guard.py`/`command_router.py`/`commit.py`/`runtime.py`。

> 因 Verdict 非 `GO`，**不得在 unresolved 状态下直接推进到实现完成登记**；两项台账 Issue 须在 review 前闭环。
