# Phase 2 Wave 收口验收审计（A 段门禁修复验证 · Checkpoint Preview）

> 审计模式：只读交叉核对（fresh context）。本次未修改任何代码、Story、`sprint-status.yaml`、`story-index.md`、台账或测试。
> 审计日期：2026-07-05 21:26（Asia/Shanghai，+0800）。
> 审计触发：用户指令——只读复审 Phase 2 Wave closeout；重点核对 `PHASE-ISSUE-021` / `PHASE-ISSUE-023` 是否已 RESOLVED，3-5 的 6 条与 1-5 的 P2-22 是否已入台账并完成修复或正式 disposition，确认当前无剩余 `fix-before-wave-closeout`；实跑必要测试；输出结论必须为 `GO` / `CONDITIONAL_GO` / `NO_GO`，并列出进入 1-5 真实依赖回归前仍需处理的问题。
> 审计基线：`sprint-status.yaml`、`story-index.md`、`phase-issue-ledger.md`、`phase2-wave-closeout-checkpoint-20260705-2009.md`（前序 `CONDITIONAL_GO`）、两份 A 段修复报告（`phase2-wave-closeout-a-gate-repair-20260705-2038.md` / `phase2-wave-closeout-a-gate-fix-20260705-2041.md`）、真实代码/fixture/test、本审计实跑测试输出。
> 范围声明：仅 A 段 Wave 收口门禁。未进入 1-5 真实依赖回归；未处理 `PHASE-ISSUE-020` / `022` / `024` / `025` 的集成修复；未修改 `sprint-status.yaml`、`story-index.md` 或任何 Story done 状态。

---

## Verdict

**`GO`**（Phase 2 Wave 收口门禁）

一句话原因：前序 20:09 checkpoint 给出 `CONDITIONAL_GO` 的四条阻断条件——`PHASE-ISSUE-021`、`PHASE-ISSUE-023`、3-5 的 6 条、1-5 的 P2-22——经本轮只读实测**全部已关闭**：台账已登记 021/023 `RESOLVED`，并新增 027/028 两条 `RESOLVED`；代码、fixture、单测实地核对一致；聚焦 36 tests OK、全量 175 tests OK、contracts validate `ok=true`。当前**无剩余 `fix-before-wave-closeout`**。不降级为 `CONDITIONAL_GO`，因为四条硬门禁均已有代码+测试+台账三重证据。

---

## 一、实测证据（非仅引用台账）

| 检查项 | 结果 |
| --- | --- |
| `python -B -m unittest tests.test_runtime_validation_gate tests.test_commit_domain_event tests.test_reviewer_agent_fake_harness tests.test_agents_package_exports -v` | **Ran 36 tests ... OK** |
| `python -B -m unittest discover -q` | **Ran 175 tests ... OK** |
| `python -B -m superinterviewer.contracts.validate` | **`ok=true`，error_count=0** |
| `sprint-status.yaml` / `story-index.md` / 9 个 Story 状态一致性 | 24 done / 13 ready-for-dev / 1 blocked，三处一致 |

---

## 二、重点核查（逐条实测）

### `PHASE-ISSUE-021`（1-3，`fix-before-wave-closeout`）— **RESOLVED** ✓

台账要求三项，逐项实测：

1. **AC1 禁止字段 5/5** — ✓ 已补。`superinterviewer/contracts/fixtures/agent_draft_invalid.json` 现含 5 个 forbidden-field case（`next_state` / `event_type` / `state_change` / `transition` / `commit_intent`，后三者为新增）。`tests/test_runtime_validation_gate.py:79-100` 断言 5 个 `expected_names` 全部命中且 `len(expected_names)==len(forbidden_cases)`。
2. **AC2/AC7 必需字段穷尽** — ✓ 已补。`tests/test_runtime_validation_gate.py:102-120` 直接遍历 `agent_draft.schema.json` 的 `required` 列表，逐字段 `del` 后断言拒绝——动态穷尽，非硬编码。
3. **`_find_hidden_chain_marker` 全角冒号 + 子串** — ✓ 已补。`superinterviewer/runtime/validation_gate.py:272-275` `_text_contains_hidden_chain_marker`：中文 marker（`思维链` / `内部推理`）同时匹配 ASCII `:` 与全角 `：`；英文 marker 用 `marker in text` 子串匹配。`tests/test_runtime_validation_gate.py:156-173` 覆盖 ASCII 冒号前缀、英文子串（`"审核摘要包含 chain-of-thought 私有过程"`）、全角冒号（`"思维链：不应保存"`）、结构化 key 四路径。

台账状态：`OPEN -> RESOLVED`（20:38），20:41 补充证据。修复报告 `phase2-wave-closeout-a-gate-repair-20260705-2038.md` + `phase2-wave-closeout-a-gate-fix-20260705-2041.md`。

### `PHASE-ISSUE-023`（1-4，`fix-before-wave-closeout`）— **RESOLVED** ✓

台账要求：用 `command_role="read_only_menu"` 或 `"exit_or_resume_display"` 触发 `StateGuard.evaluate` 返回 `READ_ONLY`，断言 `commit_domain_event` 抛 `CommitRejectedError` 且 `appended_events==[]`、`calls==[]`。

- ✓ `tests/test_commit_domain_event.py:137-153` `test_commit_rejects_without_side_effects_when_state_guard_returns_read_only`：`command_role="read_only_menu"` → 断言 `CommitRejectedError` + `"ReadOnly" in str(error)` + `appended_events==[]` + `calls==[]`。
- **端到端有效性已核**：`superinterviewer/runtime/state_guard.py:36` `StateDecision.READ_ONLY = "ReadOnly"`，`:56` `read_only_menu | exit_or_resume_display -> READ_ONLY`；`superinterviewer/runtime/commit.py:113-129` 调 `StateGuard.evaluate(...)` 后对 `READ_ONLY` 抛 `CommitRejectedError(reason=f"StateGuard returned {decision.value}")`。错误串含 `"ReadOnly"`，断言真实命中。生产代码 `commit.py` 无需改动（原统一拒绝分支正确）。

台账状态：`OPEN -> RESOLVED`（20:38），20:41 补充证据。

### 3-5 的 6 条（`PHASE-ISSUE-027`，`fix-before-wave-closeout`）— **RESOLVED** ✓

台账已新增 `PHASE-ISSUE-027`（来源 `phase2-wave-closeout-checkpoint-20260705-2009.md` Phase 2 P2 residue sweep），状态 `RESOLVED`。逐条核对测试与实现：

| 项 | 测试 | 结果 |
| --- | --- | --- |
| P2-6 blocking_issue 分支独立断言 | `tests/test_reviewer_agent_fake_harness.py:208` `test_report_when_blocking_issue_present_blocks_without_unresolved_conflict_content` | ✓ ok |
| P2-9 bool 不当作 question_answer_count | `:225` `test_report_when_question_answer_count_is_bool_does_not_treat_bool_as_sample_count` | ✓ ok |
| P2-10 空 resolution_options 触发 | `:245` `test_conflict_when_resolution_options_are_empty_blocks_as_missing_impact` | ✓ ok |
| P2-12 缺 ID 不静默默认 | `:264` `test_review_when_draft_identity_is_missing_blocks_without_silent_default` | ✓ ok |
| P2-13 schema mismatch + 语义阻塞并存 | `:280` `test_blocking_review_with_schema_mismatch_keeps_schema_required_change` | ✓ ok |
| P2-17 非 feedback hidden chain 标签具体 | `:298` `test_non_feedback_hidden_chain_marker_blocks_with_specific_issue` | ✓ ok |

实现侧：`superinterviewer/agents/reviewer.py` 做最小行为修复，JSON traversal helper 抽到 `superinterviewer/agents/reviewer_json.py`（两文件均存在）。

### 1-5 的 P2-22（`PHASE-ISSUE-028`，`fix-before-wave-closeout`）— **RESOLVED** ✓

台账已新增 `PHASE-ISSUE-028`，状态 `RESOLVED`。

- ✓ `superinterviewer/agents/__init__.py` 已新增，作为 agent harness package 边界，导出 `AgentDraft` / `AgentHarness` / `AgentTask` / `SkillContract` 及 6 个 fake harness + `ReviewerHarness` / `ReviewResult` / `FakeReviewerHarness` / `FakeAgentHarness`。
- ✓ `tests/test_agents_package_exports.py::test_agents_package_exports_current_fake_harnesses_and_protocols` 通过。

---

## 三、无剩余 `fix-before-wave-closeout` 确认

- 台账口径：`PHASE-ISSUE-021` / `023` / `027` / `028` 四条 `fix-before-wave-closeout` 均 `RESOLVED`；台账无其它 `OPEN` 的 `fix-before-wave-closeout` 条目。
- done-registration 口径（grep `audits/status/`）：3-1 / 3-2 / 3-4 / 5-1 / 5-2 / 6-1 / 6-2 显式 `无` 或仅 `defer` / `fix-before-integration`；3-3 `:141-142` 显式 `fix-before-wave-closeout: 无`；3-5 done-reg（18:57，A 段修复前快照）仍历史性列出 6 条，但台账（20:38/20:41）已 `RESOLVED`——done-registration 为时点快照，不回写，台账为权威。
- 0-4 / 0-5 done-reg 中的 `fix-before-wave-closeout` 项均为"`story-index.md` 状态快照陈旧"，已由后续 `story-index.md` 同步（当前 done=24 / ready-for-dev=13 一致）事实关闭；未单独入台账，但非 OPEN。

**结论：A 段无剩余 `fix-before-wave-closeout`。**

---

## 四、观察项（不降级 GO，但需知会）

1. **A 段修复未提交**：`git status` 显示 `superinterviewer/agents/reviewer.py` / `superinterviewer/runtime/validation_gate.py` / `superinterviewer/contracts/fixtures/agent_draft_invalid.json` 及 `tests/test_commit_domain_event.py` / `tests/test_reviewer_agent_fake_harness.py` / `tests/test_runtime_validation_gate.py` 为 `M`（未暂存），`superinterviewer/agents/__init__.py` / `superinterviewer/agents/reviewer_json.py` / `tests/test_agents_package_exports.py` 为未跟踪。修复真实有效且测试通过，但尚未 commit。**建议在声明 Wave 全量收尾前提交**，使 021/023/027/028 的关闭具备持久性（前序 3-5 复审引用的 commit `780ac997930be7f8e97da838c9db64d1d2fd5cf4` 不含本轮 A 段修复）。
2. **3-5 done-registration 与台账的时点差**：3-5 done-reg（18:57）仍把 6 条列为 Remaining P2，台账（20:38+）已 `RESOLVED`。属预期（done-reg 不回写），但若后续审计只读 done-reg 会误以为未关——建议在 3-5 done-reg 追加一行指针指向 `PHASE-ISSUE-027`（非本轮只读范围，未做）。
3. `sprint-status.yaml` `last_updated` 仍为 `2026-07-05 18:57`（3-5 done-reg 时点），A 段修复正确地未改它；如要反映 Wave 收口，可在提交 A 段修复时同步更新该字段。

---

## 五、进入 1-5 真实依赖回归前仍需处理的问题

"1-5 真实依赖回归" = 让 `handle_raw_command` 在真实 `WorkspaceStore`（非 fake store）上跑通。当前 1-5 `done` 仅基于 fake store 闭环。以下为 Wave 收口门禁**之外**的 1-5 回归阻断项（台账状态 `OPEN` / `TRANSFERRED`，A 段明确 out-of-scope）：

### A. 1-5 真实 EventStore 集成阻断（TRANSFERRED → 1-5，直接卡真实回归）

1. **`PHASE-ISSUE-024`（1-4 → 1-5/EPIC3）— 核心阻断**
   - **(f) 事件类型/payload 映射**：`handle_raw_command + WorkspaceStore` 实测 `FAIL`——`question_generated` 不在 `events.schema.json` 枚举（`event_type_not_allowed`）、`feedback_generated` payload 缺 `feedback_id`（`payload_mismatch`）。必须修 Runtime 事件类型映射 + per-event payload 映射。（台账保留的最小探针证据：`DIRECT_REAL_STORE_COMMIT=PASS` 但 `HANDLE_CREATE_SESSION_REAL_STORE=FAIL` / `HANDLE_SUBMIT_ANSWER_REAL_STORE=FAIL`。）
   - **(a)** `_StateCommitAdapter.to_domain_event` 仍为透传壳（`superinterviewer/runtime/commit.py:97-105`），需做真实 (draft, review)→DomainEvent 字段映射。
   - **(b)** `accepted_review_id` 仅非空校验，需与真实 `ReviewResult(decision=accepted)` 交叉验证。
   - **(c)** commit+rebuild 在真实 `WorkspaceStore` 上的重建一致性集成测试（当前仅 fake store 人为配置）。
   - **(d)** `commit.py:28-50` 与 `state_guard.py:23-29` 两套本地 Protocol（`DomainEvent` / `SessionState` / `SessionCommand` / `WorkspaceStore`），统一为单一权威类型源。
   - **(e)** AC1 唯一提交入口静态扫描范围扩展至 `storage/` 与其它 `runtime/` 模块。

2. **`PHASE-ISSUE-022`（1-3 → 1-5/4-1）**：`validate_tool_result` 的 `source_refs_required` 例外读取 ToolResult 不拥有的字段（死路径，`superinterviewer/runtime/validation_gate.py:130-133`），需明确来源由调用方/ToolSpec 注入；`_load_schema` 改模块级一次性缓存（`validation_gate.py:67-68,152-158` 热路径每次读盘）。

3. **`PHASE-ISSUE-020`（0-1）**：`raw_command_valid.json:9` / `session_command_valid.json:10` 仍为 `persona`，与 `events.schema.json` / `state.schema.json` / `state_rebuilder.py:128` 要求的 `persona_id` 不一致。1-5 真实回归会触碰 `session_created` 事件，届时 `event_validation` 会因缺 `persona_id` 拒绝——必须先回写 fixture 并回归。

4. **`PHASE-ISSUE-025`（2-1 → EPIC3/1-5）**：子项 (a) `additionalProperties:false` 顶层未知字段拒绝未执行；子项 (c) `_runtime_event_record` 领域字段富化（`superinterviewer/storage/workspace_store.py:48-65`）应从 storage 上移至 runtime/commit——集成前处理，否则 storage 越界 MEMORY 边界。

### B. 3-5 集成前 P2（`fix-before-integration`，非 wave-closeout）

5. **3-5 P2-1 / P2-2 / P2-3**：1-5 集成仍用临时 reviewer 桩、`tool_result` 静默 accepted、`skill` 参数被忽略——真实 reviewer 接入 1-5 时必须先处理。

### C. 不阻塞 1-5 回归但影响 Phase 2 整体状态

6. **`PHASE-ISSUE-010~013`（6-3~6-6 四个核心 Skill 内容）**：仍 `OPEN`，`3-8-real-model-harness-integration` 保持 `blocked`。不在 1-5 回归路径上，但属 Phase 2 未闭合项。

---

## 最终判定

**`GO`** — Phase 2 Wave 的 9 个 Story 实现真实可用、控制边界守住、测试全绿（聚焦 36 OK / 全量 175 OK / contracts `ok=true`）；前序 `CONDITIONAL_GO` 的四条硬门禁（`PHASE-ISSUE-021` / `023` 及 3-5 的 6 条 `PHASE-ISSUE-027`、1-5 的 P2-22 `PHASE-ISSUE-028`）经本轮只读实测**全部 `RESOLVED`** 且台账已登记；当前**无剩余 `fix-before-wave-closeout`**。Phase 2 Wave 可声明全量收尾。

进入 1-5 真实依赖回归前须先处理：A 段 `PHASE-ISSUE-020` / `022` / `024` / `025`（核心为 024 (f) 事件类型/payload 映射）+ B 段 3-5 集成 P2-1 / P2-2 / P2-3。

**唯一遗留卫生项**：A 段修复仍处工作区未提交，建议 commit 后再正式声明 Wave 收尾。本次审计未修改任何代码、Story、`sprint-status.yaml`、`story-index.md`、台账或测试。
