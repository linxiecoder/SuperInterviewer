# Phase 2 Wave 收口验收审计（Checkpoint Preview）

> 审计模式：只读交叉核对（fresh context）。本次除本报告外未修改任何代码、Story、`sprint-status.yaml`、`story-index.md`、测试、fixture 或其它文档。
> 审计日期：2026-07-05 20:09（Asia/Shanghai，+0800）。
> 审计基线：`sprint-status.yaml`、`story-index.md`、`phase-issue-ledger.md`、`phase2-audit.md`、5-1/5-2/6-1/6-2/3-1~3-5 的 Story 正文与 review/re-review/done-registration 证据、真实代码产物、真实 fixture/test、本审计实跑测试输出。
> 审计触发：用户指令——重点检查 `PHASE-ISSUE-021` / `PHASE-ISSUE-023` 是否已满足 wave closeout；若未满足，不得给 Phase 2 全量 GO；输出结论必须为 `GO` / `CONDITIONAL_GO` / `NO_GO`，并列出进入 1-5 真实依赖回归前必须处理的问题。

---

## Verdict

**`CONDITIONAL_GO`**

一句话原因：Phase 2 Wave 的 9 个 Story（`5-1`/`5-2`/`6-1`/`6-2`/`3-1`~`3-5`）实现真实可用、复审全 `PASS`、P0/P1=0、全量 167 tests OK；但两条 `fix-before-wave-closeout` 硬门禁（`PHASE-ISSUE-021`、`PHASE-ISSUE-023`）经实测均**未补齐**，且 3-5 与 1-5 另有 7 条 `fix-before-wave-closeout` P2 未进入台账——故不得声明 Phase 2 Wave 全量收尾，也不得给全量 GO。不降级为 `NO_GO`，因为已发布代码无正确性缺陷，门禁缺口纯属测试证据/台账完整性。

---

## 验收证据基线（本次实测，非仅引用台账）

| 检查项 | 结果 |
| --- | --- |
| `python -B -m unittest discover -q` | **Ran 167 tests ... OK** |
| `sprint-status.yaml` / `story-index.md` / 9 个 Story 正文状态一致性 | 24 done / 13 ready-for-dev / 1 blocked，三处一致 |
| 9 个 Story done-registration 证据链 | 均 `DONE_REGISTERED` + 复审 `PASS` / `Done Eligibility=YES` / `Allowed Status Transition=review -> done`，P0=0 / P1=0 |
| `PHASE-ISSUE-018`（3-5 三态可观察样例） | RESOLVED（3-5 re-review PASS，红绿测试有效） |
| `PHASE-ISSUE-026`（5-2 P1-A） | RESOLVED（修复+复审 PASS） |

抽查的 done-registration 证据：

- `5-2-context-pack-builder-done-registration-20260704-1805.md`：`DONE_REGISTERED`，复审 `5-2-context-pack-builder-re-review-20260704-1746.md` PASS，P0/P1=0；`PHASE-ISSUE-026` RESOLVED；Remaining P2 仅 `defer`（P2-2、P2-3），无 `fix-before-wave-closeout`。
- `6-2-reviewer-requirement-fixtures-done-registration-20260704-2240.md`：`DONE_REGISTERED`，复审 `6-2-reviewer-requirement-fixtures-review-20260704-2146.md` PASS，P0/P1=0；Remaining P2 全 `defer`（P2-2~P2-14），显式 `fix-before-wave-closeout: 无`。
- `3-5-reviewer-agent-fake-harness-done-registration-20260705-1857.md`：`DONE_REGISTERED`，复审 `3-5-reviewer-agent-fake-harness-re-review-20260705-1827.md` PASS，P0/P1=0；`PHASE-ISSUE-018` RESOLVED；但 6 条 `fix-before-wave-closeout` P2 未入台账（见下文）。

---

## 重点核查：PHASE-ISSUE-021 / PHASE-ISSUE-023 — 均未满足 wave closeout

### `PHASE-ISSUE-021`（1-3，`fix-before-wave-closeout`）— OPEN / 未补齐

台账要求三项，逐项实测：

1. **AC1 禁止字段补 3/5（`state_change`/`transition`/`commit_intent`）fixture + 单测** — ✗ 未补。`superinterviewer/contracts/fixtures/agent_draft_invalid.json` 仍只有 2 个 forbidden-field case（`content_contains_forbidden_next_state`、`top_level_contains_forbidden_event_type`）；`tests/test_runtime_validation_gate.py:79-93` 仍 `assertEqual(2, len(forbidden_cases))`，明确只覆盖 2/5。
2. **AC2/AC7 必需字段缺失穷尽测试** — ✗ 未补。`tests/test_runtime_validation_gate.py:95-105` 仍只测 `session_id` 单字段缺失。
3. **`_find_hidden_chain_marker` 增强全角冒号「：」与子串匹配** — ✗ 未补。`superinterviewer/runtime/validation_gate.py:262-267` 仍是 `lowered == marker or lowered.startswith(f"{marker}:")`——ASCII 冒号 + 精确/前缀匹配，无全角冒号、无子串包含。

### `PHASE-ISSUE-023`（1-4，`fix-before-wave-closeout`）— OPEN / 未补齐

台账要求：用 `command_role="read_only_menu"` 或 `"exit_or_resume_display"` 触发 `StateGuard.evaluate` 返回 `READ_ONLY`，断言 `commit_domain_event` 抛 `CommitRejectedError` 且 `appended_events==[]`、`calls==[]`。

- 实现正确：`superinterviewer/runtime/commit.py:120-129` 对 `BLOCKED | READ_ONLY` 统一抛 `CommitRejectedError`。
- 但测试证据缺失：`tests/test_commit_domain_event.py` 全文 7 个测试，唯一拒绝路径测试 `test_commit_rejects_without_side_effects_when_state_guard_blocks`（:119-135）用的是 `submit_answer_candidate` + `fact_conflict` → `BLOCKED`，**没有任何测试覆盖 `read_only_menu`/`exit_or_resume_display` → `READ_ONLY` 拒绝路径**。

**两条硬门禁均未满足 → 按台账 §2 阻断总则与用户指令，不得给 Phase 2 全量 GO。**

---

## Wave 收尾残留项完整盘点（台账 + 未入台账）

台账只登记了 021/023 两条 `fix-before-wave-closeout`，但 `phase2-audit.md`（2026-07-04）之后落地的 3-5（2026-07-05）与 1-5 引入了**未入台账**的同分类残留：

| 来源 | 项 | 台账状态 | 说明 |
| --- | --- | --- | --- |
| `PHASE-ISSUE-021` | 1-3 | OPEN（在台账） | 禁止字段 3/5 + 必需字段穷尽 + 隐藏思维链文本匹配 |
| `PHASE-ISSUE-023` | 1-4 | OPEN（在台账） | READ_ONLY 拒绝路径单测 |
| 3-5 done-reg P2-6/9/10/12/13/17 | 3-5 | **未入台账** | 6 条 `fix-before-wave-closeout`：blocking_issue 分支缺断言、bool 误判 count、空 resolution options、缺失 ID 静默默认、schema mismatch 未进 required_changes、非 feedback 隐藏思维链标签不具体 |
| 1-5 done-reg P2-22 | 1-5 | **未入台账** | `superinterviewer/agents/__init__.py` 补齐 |

`3-1`/`3-2`/`3-3`/`3-4`/`5-1`/`5-2`/`6-1`/`6-2` 经 grep 核对均**无** `fix-before-wave-closeout` 残留（3-3/3-4/6-2 显式 `无`）。

> **台账完整性缺口**：`phase2-audit.md` 的 P2 Residue Sweep 只覆盖到 Phase 1 六 Story，未覆盖 Phase 2 的 3-x/5-x/6-x。Wave 收尾前需补一次 Phase 2 P2 residue sweep，把上述 7 条提升为正式 Issue 或明确 accept/defer。

---

## 进入 1-5 真实依赖回归前必须处理的问题

"1-5 真实依赖回归" = 让 `handle_raw_command` 在真实 `WorkspaceStore`（非 fake store）上跑通。当前状态（`PHASE-ISSUE-024` 证据）：`commit_domain_event + WorkspaceStore` 对合法 `DomainEvent` PASS，但 `handle_raw_command + WorkspaceStore` **FAIL**——`question_generated` 非法事件类型、`feedback_generated` payload 缺 `feedback_id`。1-5 当前 `done` 仅基于 fake store 闭环。

### A. Wave 收尾硬门禁（清干净基线，必须先关）

1. **`PHASE-ISSUE-021`（1-3）**：补 forbidden field 3/5 fixture+单测、AC2/AC7 必需字段穷尽测试、`_find_hidden_chain_marker` 全角冒号+子串匹配。
2. **`PHASE-ISSUE-023`（1-4）**：补 `read_only_menu`/`exit_or_resume_display` → `READ_ONLY` 拒绝路径单测（断言 `CommitRejectedError` + `appended_events==[]` + `calls==[]`）。
3. **3-5 六条 + 1-5 P2-22**：提升入台账，逐条修复或正式 accept/defer；补 Phase 2 P2 residue sweep。

### B. 1-5 真实 EventStore 集成阻断项（TRANSFERRED → 1-5，直接卡真实回归）

4. **`PHASE-ISSUE-024`（1-4 → 1-5/EPIC3）— 核心阻断**：
   - **(f) 事件类型/payload 映射**：`question_generated` 不在 `events.schema.json` 枚举（`event_type_not_allowed`）、`feedback_generated` payload 缺 `feedback_id`（`payload_mismatch`）。必须修 Runtime 事件类型映射 + per-event payload 映射，使 `handle_raw_command + WorkspaceStore` 跑通。
   - **(a)** `_StateCommitAdapter.to_domain_event` 仍为透传壳（`commit.py:97-105`），需做真实 (draft, review)→DomainEvent 字段映射。
   - **(b)** `accepted_review_id` 仅非空校验，需与真实 `ReviewResult(decision=accepted)` 交叉验证。
   - **(c)** commit+rebuild 在真实 `WorkspaceStore` 上的重建一致性集成测试（当前仅 fake store 人为配置）。
   - **(d)** `commit.py:28-50` 与 `state_guard.py:23-29` 两套本地 Protocol（`DomainEvent`/`SessionState`/`SessionCommand`/`WorkspaceStore`），统一为单一权威类型源。
   - **(e)** AC1 唯一提交入口静态扫描范围扩展至 `storage/` 与其它 `runtime/` 模块。
5. **`PHASE-ISSUE-022`（1-3 → 1-5/4-1）**：`validate_tool_result` 的 `source_refs_required` 例外读取 ToolResult 不拥有的字段（死路径，`validation_gate.py:130-133`）——明确来源由调用方/ToolSpec 注入；`_load_schema` 改模块级一次性缓存（`validation_gate.py:67-68,152-158` 热路径每次读盘）。
6. **`PHASE-ISSUE-020`（0-1）**：`raw_command_valid.json:9` / `session_command_valid.json:10` 仍为 `persona`，与 `events.schema.json`/`state.schema.json`/`state_rebuilder.py:128` 要求的 `persona_id` 不一致。1-5 真实回归会触碰 `session_created` 事件，**届时 `event_validation` 会因缺 `persona_id` 拒绝**——必须先回写 fixture 并回归。
7. **`PHASE-ISSUE-025`（2-1 → EPIC3/1-5）**：子项 (a) `additionalProperties:false` 顶层未知字段拒绝未执行；子项 (c) `_runtime_event_record` 领域字段富化（`workspace_store.py:48-65`）应从 storage 上移至 runtime/commit——集成前处理，否则 storage 越界 MEMORY 边界。
8. **3-5 P2-1/P2-2/P2-3（`fix-before-integration`）**：1-5 集成仍用临时 reviewer 桩、`tool_result` 静默 accepted、`skill` 参数被忽略——真实 reviewer 接入 1-5 时必须先处理。

### C. 不阻塞 1-5 回归但影响 Phase 2 整体状态

9. **`PHASE-ISSUE-010~013`（6-3~6-9 四个核心 Skill 内容）**：仍 OPEN，`3-8-real-model-harness-integration` 保持 blocked。不在 1-5 回归路径上，但属 Phase 2 未闭合项。

---

## 备注

- 本次为只读验收，未修改任何代码/测试/Story/台账/`sprint-status.yaml`。
- 9 个 Story 的 `done` 状态本身成立（实现正确、复审 PASS、测试绿）——`CONDITIONAL_GO` 不回退任何 `done`；门禁缺口是 Wave 收尾声明与 1-5 真实回归的前置条件，不是已发布代码缺陷。
- 建议执行顺序：先做 Phase 2 P2 residue sweep 把 3-5/1-5 的 7 条 `fix-before-wave-closeout` 入台账，再按 A→B 顺序处理；A 走完可声明 Wave 全量收尾，B 走完可进入 1-5 真实依赖回归。

---

**最终判定：`CONDITIONAL_GO`——Phase 2 Wave 的 9 个 Story 实现真实可用、控制边界守住、测试全绿（167 tests OK），9 个 `done` 状态成立；但 `PHASE-ISSUE-021`/`023` 两条 `fix-before-wave-closeout` 硬门禁经实测未补齐，且 3-5（6 条）/1-5（P2-22）另有 7 条未入台账的同类残留，故不得声明 Phase 2 Wave 全量收尾，亦不得给全量 GO。进入 1-5 真实依赖回归前须先关闭 A 段 Wave 收尾门禁，再处理 B 段 `PHASE-ISSUE-020`/`022`/`024`/`025` 及 3-5 集成 P2。本次审计未修改任何代码、Story、`sprint-status.yaml`、`story-index.md`、测试或其它文档。**
