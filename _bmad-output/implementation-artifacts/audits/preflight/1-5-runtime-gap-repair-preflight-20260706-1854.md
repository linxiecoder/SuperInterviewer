# Story 1-5-runtime-gap-repair 开工预检（Preflight）

> 本预检为只读审计，除本报告外未修改任何文件。
> 工作区：`D:\Code\SuperInterviewer`
> 目标 Story：`_bmad-output/implementation-artifacts/stories/1-5-runtime-gap-repair.md`
> 预检时间：2026-07-06 18:54
> 预检基线 commit：`8f507dfa7c3eb83ac564a6aa85c962942b0ba2ab`（Story frontmatter `baseline_commit`，`1-5-runtime-gap-repair.md:2`）

---

## Verdict：GO

**Execution Advice**：允许进入 `bmad-dev-story`。所有前置 Story 已 `done` 且产物齐备；控制边界与 `final-architecture-v1.md` FA-INV-01~10 完全一致；台账无 P0、无归属本 Story 的阻断 P1；Story 引用经逐行核对全部命中（仅 1 处 Dev Notes 说明性文字的文件名误注，不影响实现判断）。下方 2 条 P2 观察须写入本 Story 执行计划，但不阻塞开工。

**Story**：`1-5-runtime-gap-repair`（Runtime 缺口补齐：`conflict_detected` 编排 + 无活跃模拟只读视图，解除 7-2 `BLOCKED_UPSTREAM_RUNTIME_GAP`）

---

## Blocking Items

### P0
无。

### P1
- **P1-R1（非阻断，引用精度）**：Story Dev Notes 说明性文字 `1-5-runtime-gap-repair.md:90` 引用 `commit.py:115` 论证"非 `session_created` 读真实态"，但 `commit.py:115` 实际是 `CommitRejectedError` 的 `reason="accepted review id does not match review evidence"`；该读真实态逻辑实际位于 `runtime.py:115`（`current_state = self._state() if event.event_type == "session_created" else self._dependencies.memory.read_state(event.session_id)`）。**行号正确、文件名误注**。该引用位于 Dev Notes 解释段落，非 Task/AC 的编辑点引用——Task 1.4 与"关键校验点"正确引用 `runtime.py:113-125`（`commit_domain_event` 装配）与 `commit.py:100-117`（review 校验）。按预检规则"发现缺行号或模糊引用，按 P1 记录，但只有它会影响实现判断时才阻塞"——本条不影响实现判断（实现者按 Task 走向正确文件），故**不阻塞**，建议 dev 阶段在 Dev Agent Record 顺手订正。

### P2
- **P2-O1（detect 信号形态选择，须写入执行计划）**：AC1/Task 1.3（`1-5-runtime-gap-repair.md:38`）推荐 detect 信号采用 6-7 output schema 的 `content.conflicts` 非空，但 `6-7-skill-content-fact-conflict-v1` 当前 `ready-for-dev`、未 done（`sprint-status.yaml:80`、台账 `PHASE-ISSUE-014` OPEN）。Story 已显式提供不依赖 6-7 的退路（显式冲突夹具标记，或仅用于显式夹具的 `FakeAgentHarness` `conflict_items`/`resolution_options` 形态，`1-5-runtime-gap-repair.md:83,162`），并明确 6-7 仅作 supporting reference、非前置（`1-5-runtime-gap-repair.md:157,68`）。**不阻塞**，但实现者必须选择不依赖 6-7 done 的 detect 信号形态，并在 Dev Agent Record 记录所选方案，避免误等 6-7。
- **P2-O2（默认无冲突路径回归基线）**：AC7（`1-5-runtime-gap-repair.md:31`）要求默认 `FakeAgentHarness`（`fake_harness.py:96-104` 对 `output_type="conflict"` 无条件返回 `conflict_items`）不得误触 `conflict_detected`，以保 `tests/test_runtime_real_eventstore.py:175-178` 与 `tests/test_session_interaction_loop_integration.py:79-82` 既有无冲突断言不动。Task 3.1b 已覆盖该用例。**不阻塞**，列为执行计划重点回归项。

---

## Preconditions Checked（前置 Story 状态与产物证据）

> 状态来源：逐文件读取 `Status:` 行，非仅 `sprint-status.yaml`。每个前置 Story 均核对 Status + Dev Agent Record + File List + done-registration 报告 + 实际产物存在性。

| 前置 Story | Status 证据 | Dev Agent Record / File List | done-registration 报告 | 实际产物存在性 |
| --- | --- | --- | --- | --- |
| `1-5-runtime-full-closed-loop` | `1-5-runtime-full-closed-loop.md:7  Status: done` | Dev Agent Record 已填写（`1-5-runtime-full-closed-loop.md:263`，Agent Model=`GPT-5 Codex` `:267`，Preflight=GO，P1-1/P1-2 已闭环 `:274-275,283-284`）；File List 7 项（`:331-339`，含 `runtime.py`/`fake_harness.py`/`test_runtime_full_closed_loop.py`） | `audits/status/1-5-runtime-full-closed-loop-done-registration-20260704-0145.md` + `1-5-real-eventstore-regression-done-registration-20260706-0313.md` | `superinterviewer/runtime/runtime.py`、`superinterviewer/runtime/runtime_support.py`、`superinterviewer/agents/fake_harness.py`、`tests/test_runtime_full_closed_loop.py` 均存在 |
| `1-1-state-guard` | `1-1-state-guard.md:7  Status: done` | 已 done（ ledger `PHASE-ISSUE-001/006` RESOLVED 证据） | `audits/status/1-1-state-guard-done-registration-20260703-2020.md` | `superinterviewer/runtime/state_guard.py` 存在（`:42-60 evaluate`、`:77-80 _parse_lifecycle_state`、`:52-59 fact_conflict BLOCKED` 已核对） |
| `1-2-command-router` | `1-2-command-router.md:7  Status: done` | 已 done（`PHASE-ISSUE-002` RESOLVED） | `audits/status/1-2-command-router-done-registration-20260703-2209.md` | `superinterviewer/runtime/command_router.py` 存在 |
| `1-4-commit-domain-event` | `1-4-commit-domain-event.md:7  Status: done` | 已 done（`PHASE-ISSUE-005/023/024` RESOLVED） | `audits/status/1-4-commit-domain-event-done-registration-20260704-0052.md` | `superinterviewer/runtime/commit.py` 存在（`:121-156 commit_domain_event`、`:100-117 review 校验`、`:173 source_refs 投影`、`:29 _DIRECT_COMMIT_EVENT_TYPES` 已核对） |
| `2-2-event-store-replay-rebuild` | `2-2-event-store-replay-rebuild.md:7  Status: done` | 已 done | `audits/status/2-2-event-store-replay-rebuild-done-registration-20260704-1337.md` | `superinterviewer/storage/state_rebuilder.py` 存在（`:144-147 conflict_detected→fact_conflict`、`:49-52 空 events StateReplayError` 已核对） |
| `5-1-memory-read-adapter` | `5-1-memory-read-adapter.md:7  Status: done` | 已 done（`PHASE-ISSUE-003/025` RESOLVED） | `audits/status/5-1-memory-read-adapter-done-registration-20260704-1703.md` | `superinterviewer/context/memory_read_adapter.py` 存在（`:122-125 read_state` 已核对）；`superinterviewer/storage/session_store.py` 存在（`:19 SessionNotFoundError`、`:59-63 read_events_for_session` 已核对） |
| `3-1-planner-agent-fake-harness` | `3-1-planner-agent-fake-harness.md:7  Status: done` | 已 done | `audits/status/3-1-planner-agent-fake-harness-done-registration-20260705-0015.md` | `superinterviewer/agents/fake_harness.py` 存在 |
| `3-2-writer-agent-fake-harness` | `3-2-writer-agent-fake-harness.md:7  Status: done` | 已 done | `audits/status/3-2-writer-agent-fake-harness-done-registration-20260705-1345.md` | 同上 |
| `3-3-evaluator-agent-fake-harness` | `3-3-evaluator-agent-fake-harness.md:7  Status: done` | 已 done | `audits/status/3-3-evaluator-agent-fake-harness-done-registration-20260705-1457.md` | 同上 |
| `3-4-conflict-agent-fake-harness` | `3-4-conflict-agent-fake-harness.md:7  Status: done` | 已 done | `audits/status/3-4-conflict-agent-fake-harness-done-registration-20260705-1608.md` | `superinterviewer/agents/conflict_agent.py` 存在（`:58-59 _has_conflict_signal`、`:30-55 ConflictAgentFakeHarness` 已核对） |
| `3-5-reviewer-agent-fake-harness` | `3-5-reviewer-agent-fake-harness.md:7  Status: done` | 已 done（`PHASE-ISSUE-018/027` RESOLVED） | `audits/status/3-5-reviewer-agent-fake-harness-done-registration-20260705-1857.md` | `ReviewerAgentFakeHarness` 已随 1-5 real EventStore regression T8 落地（台账 `PHASE-ISSUE-024` 完成证据） |
| `0-2-domain-event-schema` | `0-2-domain-event-schema.md:7  Status: done` | 契约 Story | `audits/status/0-2-domain-event-schema-done-registration-20260702-1834.md` | `superinterviewer/contracts/events.schema.json` 存在（`:84-91 conflict_detected payload`、`:175 event_type enum`、`:26 x-source-refs-policy`、`:153,240-245 source_refs 顶层` 已核对） |
| `0-8-cli-view-model-schema` | `0-8-cli-view-model-schema.md:7  Status: done` | 契约 Story | `audits/status/0-8-cli-view-model-schema-done-registration-20260703-0321.md` | `superinterviewer/contracts/cli_view_model.schema.json` 存在（`:52-63 lifecycle_state 允许 null`、`:47-50 session_id 允许 null`、`:8-16 x-forbidden-fields` 已核对） |

**前置结论**：无 `BLOCKED_PREDECESSOR_STATUS`，无 `BLOCKED_PREDECESSOR_ARTIFACTS`。本 Story 非 `3-8-real-model-harness-integration`，6-3/6-4/6-5/6-6 强校验规则不适用。

**Story 起源证据**（非前置，确认 rationale 落地）：`audits/plan/1-7-blocked-audit.md` 存在；`7-2-session-interaction-loop-integration.md:186` 记录 `Blocking Code: BLOCKED_UPSTREAM_RUNTIME_GAP`；`:191` 建议的 follow-up（Runtime 层实现无活跃模拟只读 `CliViewModel` 语义 + `conflict_detected` 真实事件路径）与本 Story GAP 1/2 范围完全一致。

---

## 控制边界与 FA-INV-01~10 一致性核对

权威来源：`final-architecture-v1.md:247-260`（FA-INV-01~10）。Story 控制边界声明见 `1-5-runtime-gap-repair.md:131-143,61-70`。

| 不变量 | 要求 | Story 边界 | 一致性 |
| --- | --- | --- | --- |
| FA-INV-01 | Runtime 唯一 CONTROL_PLANE | GAP 1 `conflict_detected` 由 Runtime 编排提交（`1-5-runtime-gap-repair.md:67`）；GAP 2 无活跃视图由 Runtime 产出，CLI 不伪造（`:136`） | 一致 |
| FA-INV-02 | Runtime 唯一 STATE OWNER | `blocking_issue=fact_conflict` 由 Runtime 提交 `conflict_detected` 设置，Skill/Agent 不参与（`:67,25`）；不修改 StateGuard 使其接受 `lifecycle_state=None`（`:29 AC5`） | 一致 |
| FA-INV-03 | Runtime 唯一 FLOW OWNER | detect 步在 `feedback_generated` 后由 Runtime 编排（`:38 Task 1.3`）；不新增越层依赖（`:207` 依赖方向） | 一致 |
| FA-INV-04 | Agent 只拥有 EXECUTION | Agent harness 用 fake，只产 `AgentDraft`（`:162`） | 一致 |
| FA-INV-05 | Tool Router 只拥有 TOOL ACCESS | 本 Story 不涉及 Tool | N/A（不触碰） |
| FA-INV-06 | Memory 只拥有 MEMORY | 不修改 `state_rebuilder.py`/`session_store.py`/`memory_read_adapter.py` 内部实现，只 import（`:135,63`） | 一致 |
| FA-INV-07 | Policy 由 Runtime 强制，ReviewerAgent 只返回审查结果 | detect 步经 `review_draft` 得 `ReviewResult`，Runtime 据其 `accepted` 决定是否提交（`:38,85`） | 一致 |
| FA-INV-08 | 框架输出须先降级为 AgentDraft/ToolResult/ReviewResult 再经 Runtime 决策 | ConflictAgent draft → `validate_agent_draft` → `review_draft` → Runtime 提交（`:38,85`） | 一致 |
| FA-INV-09 | `events.jsonl` 是事实源，`state.json` 可重建快照 | `conflict_detected` 经 `commit_domain_event`（含二次 StateGuard + forbidden 扫描 + append + rebuild），不直接调 `append_event`（`:69,138`） | 一致 |
| FA-INV-10 | `blocking_issue=fact_conflict` 是正交阻塞标记，非第四种 lifecycle state | Story 经事件设置 `blocking_issue`，不新增 lifecycle state；GAP 2 的 `lifecycle_state=None` 是"无活跃会话"语义（schema 合法 null，`cli_view_model.schema.json:52-63`），非新状态 | 一致 |

**契约不变量交叉核对**（Story Dev Notes `1-5-runtime-gap-repair.md:65-70` 所列权威来源逐条命中）：
- `contraction.md:567` — `conflict_detected` payload = `conflict_id/evidence/options/impact_summary/draft_id/review_id`，state effect "设置 `blocking_issue=fact_conflict`" ✓
- `contraction.md:600` — `conflict_detected`：Runtime 提交事件并设置 `blocking_issue=fact_conflict` ✓
- `contraction.md:604-615` — transition constraints（StateGuard first / Agent cannot transition / Reviewer cannot commit / Runtime double-check / Tool cannot commit / Memory cannot flow / Report once / Story trust）✓
- `contraction.md:329-331` — CliViewModel 禁止字段（`event_type`/`state_change`/`DomainEvent`/`hidden_chain_of_thought`/完整正文）✓
- `contraction.md:167` — `blocking_error`：Runtime 返回阻塞原因，不写事件 ✓
- `mvp_execution_design.md:566-574` — "提交回答"子流程：`answer_submitted` → EvaluatorAgent feedback → ConflictAgent conflict 候选 → Reviewer 审查 → `feedback_generated` → 若事实冲突 Runtime 提交 `conflict_detected` 并设 `blocking_issue`（与 GAP 1 完全对齐）✓
- `mvp_execution_design.md:604-611` — 依赖方向 `cli -> runtime -> agents`、`runtime -> context -> storage`（Story 只在 `runtime/` 内补编排，`:207`）✓
- `control_matrix.md:45` C-20 — ConflictAgent 返回 `AgentDraft(conflict)`，经 Reviewer 审查后由 Runtime 提交 `conflict_detected` 并设 `blocking_issue` ✓
- `epics_contract_binding.md:10,39` — E-01 输出含 `CliViewModel`/`StateDecision(ReadOnly)`；"No control leakage: Runtime ONLY owns STATE/FLOW" ✓

**Story 引用逐行核对**：19 个被引文件（runtime/runtime_support/state_guard/commit/state_rebuilder/session_store/memory_read_adapter/fake_runtime/renderer/session_loop/fake_harness/conflict_agent/events.schema.json/cli_view_model.schema.json + 6 测试文件）的全部显式行号引用 **CONFIRMED**，无 NOT_FOUND、无漂移（详见 Evidence 节）。

---

## Ledger Findings（台账命中分析）

台账来源：`_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md`。筛选条件：`归属 Story = 1-5-runtime-gap-repair` 或 `PROCESS-GATE-ALL`，且状态影响开工。

| Issue ID | 归属 Story | 状态 | 触发时机 | 阻断规则 | 对本 Story 开工影响 |
| --- | --- | --- | --- | --- | --- |
| `PHASE-ISSUE-001` | PROCESS-GATE-ALL | OPEN | 每个 Story 的 `done registration` | done-registration 未写明证据标准 → 阻断为 `BLOCKED_LEDGER_OPEN` | **不阻塞 preflight/dev**；阻断规则明确只作用于 `done registration`。Story 已在 Task 4.4（`1-5-runtime-gap-repair.md:55`）登记引用标准。→ 归入 Required During Dev |
| `PHASE-ISSUE-014` | `6-7-skill-content-fact-conflict-v1` | OPEN | 6-7 preflight/dev/review/done | 6-7 未 done 时，不得把 `3-4` 真实模型切换标为完成 | **不阻塞本 Story**；阻断对象是 `3-4` 真实模型切换，非 `1-5-runtime-gap-repair`。Story 显式声明 6-7 非前置、仅 supporting reference（`:157,68`）。→ 归入 Out of Scope |
| `PHASE-ISSUE-020~028` | 1-5-runtime-full-closed-loop / 1-3 / 1-4 / 2-1 / 3-5 等 | RESOLVED | — | — | 已关闭，无 OPEN 残留 |
| `PHASE-ISSUE-009~013,015,016` | 4-1 / 6-3~6-6 / 6-8 / 6-9 | OPEN | 各自 Story preflight/dev/review/done | 仅阻塞各自 Story 或 `3-8`/`3-6`/`3-7` 真实模型 | 与本 Story 无归属/触发关系。→ 归入 Out of Scope |

**台账结论**：无 P0；无归属本 Story 的 P1；`PHASE-ISSUE-001` 为 PROCESS-GATE-ALL 且阻断规则只锁 `done registration`（非 preflight/dev）；`PHASE-ISSUE-014` 阻断对象非本 Story。无 ProductDecision 命中。

---

## In Scope Issues（归属本 Story / PROCESS-GATE-ALL 且触发时机已到）

- **`PHASE-ISSUE-001`（PROCESS-GATE-ALL，OPEN）**：触发时机"每个 Story 的 done registration"对本 Story 已到，但阻断规则明确只作用于 `review -> done` 登记阶段（要求写明采用的 review/re-review 证据标准与 `Done Eligibility=YES`）。对 preflight/dev 不阻断。Story 已在 Task 4.4 预登记处理方式。处理分类：`DEFERRED_NON_BLOCKING`（对齐 1-5-runtime-full-closed-loop 的同类处理，`1-5-runtime-full-closed-loop.md:278`）。
- **P1-R1 / P2-O1 / P2-O2**：见 Blocking Items 节，均不阻断开工。

---

## Out of Scope Issues（不归属本 Story，不触发）

- `PHASE-ISSUE-014`（6-7 fact_conflict_v1 未 done）：阻断 `3-4` 真实模型切换，非本 Story。本 Story 用 fake ConflictAgent harness + 显式冲突夹具跑通编排，不依赖 6-7 done。
- `PHASE-ISSUE-009`（4-1 tool policy）、`PHASE-ISSUE-010~013/015/016`（6-3~6-6/6-8/6-9 Skill 内容）：分别阻塞 4-1/3-8/3-6/3-7 真实模型轨道，与本 Story（E-01 CONTROL_PLANE，fake harness）无触发关系。
- `PHASE-ISSUE-020~028`：均 RESOLVED。

---

## Required During Dev（执行计划须携带）

1. **`PHASE-ISSUE-001` 证据标准**：`review -> done` 登记时引用复审 `PASS`/`Done Eligibility=YES`/`Allowed Status Transition=review -> done` 证据标准（Story Task 4.4，`1-5-runtime-gap-repair.md:55`）。
2. **P2-O1 detect 信号形态**：实现者选择不依赖 6-7 done 的 detect 信号（显式冲突夹具标记，或仅用于显式夹具的 `conflict_items`/`resolution_options` 形态），并在 Dev Agent Record 记录所选方案；不得以默认 `FakeAgentHarness` 的无条件 `conflict_items` 作 detect 信号（AC7，`1-5-runtime-gap-repair.md:31,38`）。
3. **P2-O2 默认无冲突回归**：Task 3.1b 必须证明默认 `FakeAgentHarness` 不误触 `conflict_detected`，保 `tests/test_runtime_real_eventstore.py:175-178` 与 `tests/test_session_interaction_loop_integration.py:79-82` 既有断言不动。
4. **P1-R1 文件名订正**：Dev Notes `1-5-runtime-gap-repair.md:90` 的 `commit.py:115` 应为 `runtime.py:115`；dev 阶段在 Dev Agent Record 顺手订正（不影响实现，Task 引用正确）。
5. **硬边界遵守**（用户指令，`1-5-runtime-gap-repair.md:11-15,131-143`）：不改 CLI 补偿（`session_loop.py`/`renderer.py`/`fake_runtime.py` 生产语义）、不改 7-2 伪造通过（`7-2-*.md` 正文与 `tests/test_session_interaction_loop_integration.py` 现有 5 用例）、不回滚 1-5 done、最小范围；不修改 `state_guard.py`/`command_router.py`/`validation_gate.py`/`commit.py`/`state_rebuilder.py`/`memory_read_adapter.py`/三份 schema/`cli/*` 内部实现，只 import。
6. **GAP 2 异常捕获精度**：只捕获 `SessionNotFoundError`（`session_store.py:19`）；如防御性处理空事件流，仅精确匹配 `StateReplayError(field="events", reason="event stream must contain at least one DomainEvent")`（`state_rebuilder.py:52`），其余 `StateReplayError` 必须穿透保持 storage corruption 可见（`1-5-runtime-gap-repair.md:42,105,111`）。
7. **回归与契约门禁**：`python -B -m unittest discover -s tests -p "test_*.py" -q` 全量通过；`python -B -m superinterviewer.contracts.validate` 返回 `ok=true`；禁用模式扫描（`1-5-runtime-gap-repair.md:173`）。

---

## Files Read（实际读取文件）

**目标 Story 与台账/索引/状态**：
- `_bmad-output/implementation-artifacts/stories/1-5-runtime-gap-repair.md`（全文）
- `_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md`（全文）
- `_bmad-output/implementation-artifacts/stories/story-index.md`（全文）
- `_bmad-output/implementation-artifacts/sprint-status.yaml`（全文）

**架构与规划权威文档**：
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md`（:220-276，含 FA-INV-01~10）
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md`（:560-614）
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/control_matrix.md`（:1-55，C-20）
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md`（:160-167, :323-331, :555-615）
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md`（:230-292）
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md`（:540-577，SKILL CONTENT READINESS）
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_contract_binding.md`（:1-40）

**前置 Story（Status 行 + Dev Agent Record + File List 抽样核对）**：
- `_bmad-output/implementation-artifacts/stories/1-5-runtime-full-closed-loop.md`（:7 Status, :263-339 Dev Agent Record/File List）
- 1-1/1-2/1-4/2-2/5-1/3-1~3-5/0-2/0-8 各 `.md` 的 `Status:` 行（Grep 命中，均 `:7  Status: done`）

**代码/契约/测试产物（行号引用核对，经子代理逐行验证）**：
- `superinterviewer/runtime/runtime.py`、`runtime_support.py`、`state_guard.py`、`commit.py`、`command_router.py`、`validation_gate.py`
- `superinterviewer/storage/state_rebuilder.py`、`session_store.py`
- `superinterviewer/context/memory_read_adapter.py`
- `superinterviewer/agents/fake_harness.py`、`conflict_agent.py`
- `superinterviewer/cli/fake_runtime.py`、`renderer.py`、`session_loop.py`
- `superinterviewer/contracts/events.schema.json`、`cli_view_model.schema.json`
- `tests/test_runtime_real_eventstore.py`、`test_runtime_full_closed_loop.py`、`test_event_store_replay_rebuild.py`、`test_state_guard.py`、`test_session_interaction_loop_integration.py`、`test_cli_shell_fake_runtime.py`

**起源证据**：
- `_bmad-output/implementation-artifacts/audits/plan/1-7-blocked-audit.md`（存在性确认）
- `_bmad-output/implementation-artifacts/stories/7-2-session-interaction-loop-integration.md`（:23, :41, :186, :191 BLOCKED note + follow-up 建议）

---

## Evidence（关键证据，file_path:line_number）

**目标 Story 状态与边界**：
- `1-5-runtime-gap-repair.md:7` — `Status: ready-for-dev`
- `1-5-runtime-gap-repair.md:25` — AC1 `conflict_detected` 编排可达（主缺口）
- `1-5-runtime-gap-repair.md:26` — AC2 无活跃模拟只读视图由 Runtime 产出（次缺口）
- `1-5-runtime-gap-repair.md:31` — AC7 默认无冲突路径保持可用
- `1-5-runtime-gap-repair.md:55` — Task 4.4 `PHASE-ISSUE-001` 证据标准登记
- `1-5-runtime-gap-repair.md:131-143` — 不得越过的控制边界
- `1-5-runtime-gap-repair.md:157` — 6-7 非前置，仅 supporting reference
- `1-5-runtime-gap-repair.md:162` — fake/stub/real 策略

**前置 done 证据（抽样）**：
- `1-5-runtime-full-closed-loop.md:7` — `Status: done`
- `1-5-runtime-full-closed-loop.md:267` — Agent Model `GPT-5 Codex`（非占位符）
- `1-5-runtime-full-closed-loop.md:331-339` — File List 7 项（含 `runtime.py`/`fake_harness.py`/`test_runtime_full_closed_loop.py`）
- `1-1-state-guard.md:7`、`1-2-command-router.md:7`、`1-4-commit-domain-event.md:7`、`2-2-event-store-replay-rebuild.md:7`、`5-1-memory-read-adapter.md:7`、`3-1..3-5-*.md:7`、`0-2-domain-event-schema.md:7`、`0-8-cli-view-model-schema.md:7` — 均 `Status: done`
- done-registration 报告：`audits/status/1-5-runtime-full-closed-loop-done-registration-20260704-0145.md`、`1-5-real-eventstore-regression-done-registration-20260706-0313.md`、`1-1-state-guard-done-registration-20260703-2020.md`、`1-2-command-router-done-registration-20260703-2209.md`、`1-4-commit-domain-event-done-registration-20260704-0052.md`、`2-2-event-store-replay-rebuild-done-registration-20260704-1337.md`、`5-1-memory-read-adapter-done-registration-20260704-1703.md`、`3-1..3-5-*-done-registration-*.md`、`0-2-domain-event-schema-done-registration-20260702-1834.md`、`0-8-cli-view-model-schema-done-registration-20260703-0321.md`（均存在）

**FA-INV 与契约不变量**：
- `final-architecture-v1.md:251-260` — FA-INV-01~10 全文
- `contraction.md:567` — `conflict_detected` payload + state effect
- `contraction.md:600` — Runtime 提交 `conflict_detected` 并设 `blocking_issue`
- `contraction.md:604-615` — transition constraints
- `contraction.md:329-331` — CliViewModel 禁止字段
- `mvp_execution_design.md:566-574` — 提交回答子流程（`conflict_detected` 在 `feedback_generated` 之后）
- `control_matrix.md:45` — C-20 ConflictAgent→Reviewer→Runtime 提交
- `epics_contract_binding.md:39` — No control leakage

**Story 引用逐行核对（全部 CONFIRMED，抽样）**：
- `runtime.py:145-150` `_handle_submit_answer` ✓；`:195-207` `_task`（resolve 路径）✓；`:209-227` `_event`（`conflict`→`conflict_resolved`）✓；`:77-82` `evaluate_state`（无 try/except）✓；`:109-111` `review_draft` 设 `self._accepted_review` ✓；`:113-125` `commit_domain_event` 装配 ✓；`:226` `payload["source_refs"]` 内部过渡 ✓；`:64-71` `handle_raw_command` 短路 ✓
- `runtime_support.py:43-56` `_event_type`（`:47` `"conflict": "conflict_resolved"`）✓；`:106-112` `_conflict_payload` ✓；`:125-138` `_actions`（READ_ONLY 只返 `[exit]`）✓
- `state_guard.py:42-60` `evaluate`（`:45` parse 先于 `:48-49` 短路）✓；`:77-80` `_parse_lifecycle_state`（None 抛错）✓；`:52-59` fact_conflict BLOCKED ✓
- `commit.py:121-156` `commit_domain_event` ✓；`:100-117` review 校验 ✓；`:173` `source_refs` 顶层投影 ✓；`:29` `_DIRECT_COMMIT_EVENT_TYPES` ✓
- `state_rebuilder.py:144-147` conflict_detected→fact_conflict ✓；`:49-52` 空 events StateReplayError ✓；`:59` 多 session ✓；`:173` 不支持事件类型 ✓
- `session_store.py:19` `SessionNotFoundError` ✓；`:59-63` `read_events_for_session` ✓
- `memory_read_adapter.py:122-125` `read_state` ✓
- `fake_runtime.py:86-106` `_no_active`（`lifecycle_state=None`/`message="当前没有活跃模拟。"`）✓
- `renderer.py:50-53` `case None`（"开始新模拟"）✓；`session_loop.py:10-13` `run_cli_step` ✓
- `fake_harness.py:96-104` 无条件 `conflict_items` ✓；`conflict_agent.py:58-59` `_has_conflict_signal` ✓
- `events.schema.json:84-91` conflict_detected payload ✓；`:175` event_type enum ✓；`:26` x-source-refs-policy ✓；`:153,240-245` source_refs 顶层 ✓
- `cli_view_model.schema.json:52-63` lifecycle_state 允许 null ✓；`:47-50` session_id 允许 null ✓；`:8-16` x-forbidden-fields ✓
- `tests/test_event_store_replay_rebuild.py:218-233` toggle blocking_issue ✓；`:89-97` payload fixture ✓
- `tests/test_state_guard.py:126-142` fact_conflict BLOCKED ✓
- `tests/test_runtime_full_closed_loop.py:183-198` output_type mapping ✓；`:164-181` runtime factory ✓；`:245-275` 短路 ✓
- `tests/test_runtime_real_eventstore.py:37-54` RealStoreMemoryAdapter 伪装 ✓；`:95-106` `runtime_for` ✓；`:149-197` closed-loop ✓；`:175-178` 无冲突断言 ✓
- `tests/test_session_interaction_loop_integration.py:79-82` 无冲突断言 ✓
- **唯一误注**：`1-5-runtime-gap-repair.md:90` 引 `commit.py:115` → 实际 `runtime.py:115`（行号正确、文件名误注，P1-R1 非阻断）

**台账命中**：
- `phase-issue-ledger.md:26` — `PHASE-ISSUE-001`（PROCESS-GATE-ALL，OPEN，阻断规则仅锁 done-registration）
- `phase-issue-ledger.md:39` — `PHASE-ISSUE-014`（6-7，OPEN，阻断 3-4 真实模型切换，非本 Story）
- `phase-issue-ledger.md:45-53` — `PHASE-ISSUE-020~028` 均 RESOLVED

**起源证据**：
- `7-2-session-interaction-loop-integration.md:186` — `Blocking Code: BLOCKED_UPSTREAM_RUNTIME_GAP`
- `7-2-session-interaction-loop-integration.md:191` — follow-up 建议与本 Story GAP 1/2 范围一致

---

## 结论

**Verdict: GO**。`1-5-runtime-gap-repair` 满足单 Story 开工预检全部条件：前置 Story 全 `done` 且产物齐备（无 `BLOCKED_PREDECESSOR_STATUS` / `BLOCKED_PREDECESSOR_ARTIFACTS`）；控制边界与 FA-INV-01~10 完全一致；契约不变量经权威文档逐条命中；Story 引用经逐行核对全部 CONFIRMED（1 处 Dev Notes 文件名误注不影响实现判断）；台账无 P0、无归属本 Story 的阻断 P1、无未确认 ProductDecision。`PHASE-ISSUE-001` 仅作用于 `done registration`（归入 Required During Dev），`PHASE-ISSUE-014` 阻断对象非本 Story（归入 Out of Scope）。P2-O1/O2 与 P1-R1 已写入 Required During Dev，不阻塞开工。

**允许进入 `bmad-dev-story`。**
