# Code Review: Story 2-2 EventStore replay 重放与 state.json 重建

- Review Date: 2026-07-04 13:33
- Reviewer: bmad-code-review (read-only audit)
- Story File: `_bmad-output/implementation-artifacts/stories/2-2-event-store-replay-rebuild.md`
- Baseline Commit: `ff2c55043a22ccad9d5dafa7212243cb8c28e65c`
- Sprint Status: `2-2-event-store-replay-rebuild: review` (`_bmad-output/implementation-artifacts/sprint-status.yaml:48`)
- Predecessor: `2-1-event-store-append` = `done` (`_bmad-output/implementation-artifacts/sprint-status.yaml:47`)

---

## Verdict：PASS

## Done Eligibility：YES

## Done Blockers：无

---

## P0：必须阻塞 done 的问题

无。

## P1：必须修复后才能 done 的问题

无。

## P2：可后续处理但需记录的问题

| P2 ID | 描述 | 证据 | 分类 |
| --- | --- | --- | --- |
| P2-1 | `story-index.md` 仍把 `2-2` 标为 `ready-for-dev`，与 Story 正文 `Status: review` 和 `sprint-status.yaml:48` 的 `review` 不一致；属生成索引快照滞后，不影响真实执行门禁。 | `_bmad-output/implementation-artifacts/stories/story-index.md:43`（`ready-for-dev`）vs `_bmad-output/implementation-artifacts/stories/2-2-event-store-replay-rebuild.md:7`（`Status: review`）vs `_bmad-output/implementation-artifacts/sprint-status.yaml:48`（`review`） | `fix-during-status-registration` |
| P2-2 | AC5 要求"在测试中说明这个假设"——非法事件流（`report_generated` 出现在 `blocking_issue` 未清除时）由 2-1 append 拒绝、本 Story 不处理；但测试文件未以注释/断言形式显式记录该假设。当前实现与 AC5 语义一致（`state_rebuilder.py:153-159` 在 `report_generated` 折叠时无条件清 `blocking_issue=None`，仅反映历史事实，不做写入校验），不影响正确性。 | `tests/test_event_store_replay_rebuild.py:235-255`（无假设说明注释）；`_bmad-output/implementation-artifacts/stories/2-2-event-store-replay-rebuild.md:21`（AC5 假设要求） | `defer` |
| P2-3 | 空 `events.jsonl`（文件存在但 0 行）边界未测：该路径下 `read_events_for_session` 返回 `[]`，`rebuild_session_state([])` 抛 `StateReplayError`（非 `SessionNotFoundError`）。AC6 只要求"不存在的会话"抛异常，空文件不在 AC 范围内，但行为未被任何用例锁定。 | `superinterviewer/storage/session_store.py:59-91`（空文件返回 `[]`）；`superinterviewer/storage/state_rebuilder.py:51-52`（空流抛 `StateReplayError`） | `defer` |
| P2-4 | `state_rebuilder.py` 纯代码行数处于 250 行警戒区（2-1 Story 已把 250 行列为 storage 层拆分警戒线）；当前 246 行可读、可维护，但后续新增折叠规则时需继续拆分以避免超限。 | `superinterviewer/storage/state_rebuilder.py`（全文 246 行）；`_bmad-output/implementation-artifacts/stories/2-1-event-store-append.md:181`（250 行警戒说明） | `defer` |

## P2 Disposition

- **P2-1** → `fix-during-status-registration`：`story-index.md` 仅表现为当前 Story 状态快照滞后；Story 正文状态与 `sprint-status.yaml` 已一致（均为 `review`），按硬性规则不得分类为 `fix-before-next-story`。状态登记代理在登记 `done` 时同步刷新 `story-index.md` 的 `2-2` 行与总览计数即可，不阻塞当前 `Done Eligibility：YES`。
- **P2-2** → `defer`：仅测试注释/假设文档刷新，非阻塞清洁度问题，不影响后续 Story 开工预检、前置产物路径、接口契约或测试证据。可在后续测试文档整理批次补一行假设说明。
- **P2-3** → `defer`：空文件行为不在 AC 范围内，不影响后续 Story 开工或集成；当前行为（抛 `StateReplayError`）语义合理。可作为后续测试加固项。
- **P2-4** → `defer`：纯代码行数警戒非硬性门禁，不影响后续 Story 开工或集成；后续新增折叠规则时再拆分。

全部 P2 已登记、已分类，无未分类 P2。

---

## AC Trace Matrix

| AC | 代码证据 | 测试证据 | 结论 |
| --- | --- | --- | --- |
| AC1 确定性重放 | `superinterviewer/storage/state_rebuilder.py:49-66`（按 `sequence` 排序折叠，`updated_at` 取末条 `occurred_at`，无 `datetime.now`/随机/IO）；`superinterviewer/storage/workspace_store.py:38-45`（`rebuild_state` 纯计算+幂等覆盖写 `state.json`） | `tests/test_event_store_replay_rebuild.py:170-201`（三次重建 `assertEqual` 三次相等） | 满足 |
| AC2 `session_created` 初始化 | `state_rebuilder.py:124-129`（设 `lifecycle_state="in_progress"`、`resume_id`/`job_id`/`persona_id`）；`state_rebuilder.py:62-65`（`last_event_id`/`last_sequence` 取末条） | `tests/test_event_store_replay_rebuild.py:203-216`（断言 `in_progress`、`blocking_issue=None`、`last_sequence=1`、`last_event_id="evt_session_001"`） | 满足 |
| AC3 `answer_submitted`→`feedback_generated` 序列 | `state_rebuilder.py:136-143`（`answer_submitted` 设 `last_answer_id`+`pending_feedback_answer_id`；`feedback_generated` 清 `pending_feedback_answer_id`） | `tests/test_event_store_replay_rebuild.py:189-201`（断言 `last_answer_id="answer_001"`、`pending_feedback_answer_id=None`、`current_question_id="question_001"`、`last_sequence=5`、`last_event_id="evt_005"`） | 满足 |
| AC4 `conflict_detected`/`conflict_resolved` | `state_rebuilder.py:144-147`（`conflict_detected` 设 `blocking_issue="fact_conflict"`；`conflict_resolved` 清 `None`） | `tests/test_event_store_replay_rebuild.py:218-233`（blocked=`fact_conflict`，cleared=`None`） | 满足 |
| AC5 `report_generated` 幂等快照 | `state_rebuilder.py:153-159`（`lifecycle_state="completed"`、`blocking_issue=None`、`report.status="generated"`、`report.generated_event_id=event_id`） | `tests/test_event_store_replay_rebuild.py:235-255`（断言四项+`last_sequence=3`） | 满足（假设说明见 P2-2） |
| AC5b `last_sequence`=末条 sequence | `state_rebuilder.py:64`（`state["last_sequence"]=_sequence(last_event)`） | `tests/test_event_store_replay_rebuild.py:200,251,273`（分别断言 5/3/2） | 满足 |
| AC6 空/不存在会话抛异常 | `session_store.py:59-64`（`require_existing=True` 时不存在抛 `SessionNotFoundError`）；`workspace_store.py:39`（默认 `require_existing=True`） | `tests/test_event_store_replay_rebuild.py:276-283`（断言 `SessionNotFoundError`） | 满足 |
| AC7 重放不产生新事件/不修改 `events.jsonl` | `session_store.py:67`（`open("r")` 只读）；`workspace_store.py:40-44`（仅写 `state.json`，不触碰 `events.jsonl`） | `tests/test_event_store_replay_rebuild.py:186,194`（调用前后 `events.jsonl` 内容 `assertEqual`） | 满足 |
| AC8 重放不做流程决策 | `state_rebuilder.py:148-149`（`next_actions` 仅来自历史 `next_actions_generated` payload）；`state_rebuilder.py:94-113`（初始骨架无 `next_action`/`transition`/`state_change` 字段） | `tests/test_event_store_replay_rebuild.py:250-254`（`next_actions=["ask follow-up"]` 且 `assertNotIn` 三个流程字段） | 满足 |
| AC9 未知/格式错误事件行带行号 | `session_store.py:68-90`（逐行解析，非法 JSON/空行/非对象抛 `EVENT_STREAM_CORRUPT:events.jsonl:<line>`）；`state_rebuilder.py:69-91`（`_validated_events` 把 `validate_event_shape` 失败重包为 `events.jsonl:<line>:<field>`） | `tests/test_event_store_replay_rebuild.py:285-309`（非法 JSON 行号=2；缺 `event_id` 行号=1） | 满足 |

补充：AC9 的"缺少必需字段"不仅覆盖顶层字段，`validate_event_shape` 经 `PAYLOAD_REQUIRED_FIELDS` 对全部 16 种 `event_type` 校验 payload 必需字段（`superinterviewer/storage/event_validation.py:195-198`，schema `x-payload-required-fields` 覆盖 16/16 类型），replay 重新校验时同样以 `events.jsonl:<line>:<field>` 形式报错，满足"指出出错行号"。

---

## Boundary Check

| 不变量 | 核对 | 证据 | 结论 |
| --- | --- | --- | --- |
| FA-INV-01 Runtime 唯一 CONTROL_PLANE | `storage/` 不实现任何控制面逻辑；`rebuild_state` 只回放不决策 | `state_rebuilder.py` 全文无控制面逻辑；`workspace_store.py:38-45` 只读+计算+落盘 | 未违反 |
| FA-INV-02 Runtime 唯一 STATE OWNER | `rebuild_state` 重建快照但不"拥有"状态——`state.json` 是派生快照，事实源仍是 `events.jsonl` | `state_rebuilder.py:49-66`（纯派生）；Story Dev Notes `2-2-event-store-replay-rebuild.md:54-56` | 未违反 |
| FA-INV-03 Runtime 唯一 FLOW OWNER | 折叠函数不生成 `next_action`/`transition`/`state_change` | `state_rebuilder.py:94-113,148-149`；测试 `tests/test_event_store_replay_rebuild.py:252-254` | 未违反 |
| FA-INV-04 Agent Layer 只拥有 EXECUTION | 不涉及 Agent 层 | N/A | 未违反 |
| FA-INV-05 Tool Router 只拥有 TOOL ACCESS | 不涉及 Tool 层 | N/A | 未违反 |
| FA-INV-06 Memory Layer 只拥有 MEMORY | `storage/` 只做事件读取+状态折叠+快照落盘，不做流程决策 | `state_rebuilder.py`、`session_store.py:59-91`、`workspace_store.py:38-45` | 未违反 |
| FA-INV-07 Policy 由 Runtime 强制 | 不涉及 Policy/Reviewer | N/A | 未违反 |
| FA-INV-08 框架输出降级为 Draft/Result | 不涉及 | N/A | 未违反 |
| FA-INV-09 `events.jsonl` 事实源、`state.json` 可重建快照 | `rebuild_state` 全程对 `events.jsonl` 只读；`state.json` 可由事件流+折叠逻辑完全推导 | `session_store.py:67`（`"r"`）；`workspace_store.py:40-44`（仅写 `state.json`）；AC7 测试 `tests/test_event_store_replay_rebuild.py:186,194` | 未违反 |
| FA-INV-10 `fact_conflict` 是正交阻塞标记，非第四态 | `blocking_issue` 独立于 `lifecycle_state` 三态枚举；`conflict_detected`/`conflict_resolved` 只切换 `blocking_issue`，不改 `lifecycle_state` | `state_rebuilder.py:99,144-147`（`lifecycle_state` 与 `blocking_issue` 分离） | 未违反 |

**Import 边界**：导入 `superinterviewer.storage.workspace_store` 后 `sys.modules` 不含 `runtime`/`agents`/`cli` 模块（运行时验证 `[]`）。`storage/` 仅依赖 `storage/` 内部与 `contracts/`（`event_validation.py`）。与 2-1 P1-1 修复保持一致。

**写权限**：`rebuild_state` 仅覆盖写 `state.json`（允许，因 `state.json` 定义即"可重建快照"），绝不覆盖/追加 `events.jsonl`（`workspace_store.py:39-44`）。

---

## Test Evidence

| 命令 | 结果 | 来源 |
| --- | --- | --- |
| `python -B -m unittest tests.test_event_store_replay_rebuild -v` | `Ran 8 tests ... OK`（8/8） | 本审计实跑 |
| `python -B -m unittest tests.test_event_store_append tests.test_event_store_replay_rebuild -q` | `Ran 19 tests ... OK`（2-1/2-2 聚焦回归） | 本审计实跑 |
| `python -B -m unittest discover -q` | `Ran 119 tests ... OK`（全量回归，无回归破坏） | 本审计实跑 |
| Import 边界检查 | `runtime/agents/cli modules loaded: []` | 本审计实跑 |

测试质量评估：
- 成功路径：AC1-AC5b、AC7-AC8 均有正向用例。
- 失败路径：AC6（`SessionNotFoundError`）、AC9（非法 JSON + 缺字段，带行号）。
- 边界路径：乱序事件按 `sequence` 重排（`test_rebuild_sorts_events_by_sequence_before_folding`）。
- 行为而非实现细节：断言均针对 `SessionState` 快照字段语义与 `events.jsonl` 不变性，未耦合内部私有方法。

---

## Status Consistency

| 项 | 值 | 一致性 |
| --- | --- | --- |
| Story 正文 `Status` | `review` (`2-2-event-store-replay-rebuild.md:7`) | — |
| `sprint-status.yaml` | `2-2-event-store-replay-rebuild: review` (`:48`) | 一致 |
| Dev Agent Record | "Story 状态推进到 `review`" (`2-2-event-store-replay-rebuild.md:185`) | 一致 |
| File List | `session_store.py`/`state_rebuilder.py`/`workspace_store.py`/`tests/test_event_store_replay_rebuild.py`/Story md/`sprint-status.yaml` (`:176-181`) | 与磁盘实际产物一致（4 个代码/测试文件均存在） |
| `story-index.md` | `2-2 ... ready-for-dev` (`:43`) | **不一致**（快照滞后，见 P2-1） |
| 前置 `2-1` 状态 | `done` (`sprint-status.yaml:47`) | 前置已 done，产物存在，接口匹配（2-2 复用 `SessionStore`/`read_events_for_session`/`events_path_for_session`，补全 2-1 留空的 `rebuild_state`） |

`story-index.md` 判定：仅表现为生成索引快照滞后（生成日期 2026-07-02，未随 2-2 推进刷新），Story 正文与 `sprint-status.yaml` 已一致，不影响真实执行门禁。分类 `fix-during-status-registration`（P2-1），不阻塞 `Done Eligibility：YES`。

---

## Ledger Issue Review

当前 Story 绑定的台账问题：

| Issue ID | 归属 | 触发时机 | 处理结论 | 证据 |
| --- | --- | --- | --- | --- |
| `PHASE-ISSUE-001` | `PROCESS-GATE-ALL` | 每个 Story 的 `done registration` | **不阻塞当前 review→done**：本审计报告即为该 Issue 要求的"review/re-review 证据标准"，输出 `Verdict=PASS`/`Done Eligibility=YES`/`Allowed Status Transition=review -> done`。状态登记代理在登记 `done` 时引用本报告即可满足 Issue 门禁。 | Story Dev Agent Record 已识别并标记 `DEFERRED_NON_BLOCKING`（`2-2-event-store-replay-rebuild.md:134-135,143,147`）；本报告 `Status Registration Handoff` 提供证据标准 |

无其他台账 Issue 归属 `2-2`（`PHASE-ISSUE-004` 归属 `2-1`，已 `CLOSED`）。

台账建议更新：
- `PHASE-ISSUE-001`：保持 `OPEN`（`PROCESS-GATE-ALL` 性质，每次 done registration 逐次检查）；在状态登记代理完成 `2-2` 的 `done` 登记后，向其 `完成证据` 列追加一条引用本报告 `PASS`/`Done Eligibility=YES`/`Allowed Status Transition=review -> done` 与对应 done-registration 报告路径的记录。
- 无 Issue 需要从 `2-2` 范围内新增为 `OPEN`/`IN_SCOPE_FOR_DEV`。

---

## Required Fixes

无 P0/P1 必须修复项。

给修复/状态登记代理的最小后续动作清单（均为 P2 范围，不阻塞 done）：
1. **P2-1**：状态登记代理在登记 `2-2` 为 `done` 时，同步刷新 `_bmad-output/implementation-artifacts/stories/story-index.md` 第 43 行 `2-2` 状态为 `done`、总览计数（`done` 14→15、`ready-for-dev` 23→22），并在第 5 节追加 `2-2` 已完成登记说明。
2. **P2-2**（可选，`defer`）：在 `tests/test_event_store_replay_rebuild.py:235` 附近补一行注释，说明"非法 `report_generated`-while-blocked 由 2-1 append 拒绝，本 Story 折叠只反映历史"。
3. **P2-3**（可选，`defer`）：可补一个空 `events.jsonl` 用例锁定 `StateReplayError` 行为。
4. **P2-4**（可选，`defer`）：后续新增折叠规则时若 `state_rebuilder.py` 超 250 行则继续拆分。

---

## Status Registration Handoff

- Story Key：`2-2-event-store-replay-rebuild`
- Review Verdict：`PASS`
- Done Eligibility：`YES`
- P0 Count：0
- P1 Count：0
- P2 Count：4
- P2 Disposition Summary：
  - P2-1 → `fix-during-status-registration`（`story-index.md` 快照滞后，登记时刷新）
  - P2-2 → `defer`（AC5 假设测试注释）
  - P2-3 → `defer`（空文件边界用例）
  - P2-4 → `defer`（`state_rebuilder.py` 行数警戒）
- Blocking Codes：无
- Allowed Status Transition：`review -> done`

依据：`Verdict=PASS` 且 `Done Eligibility=YES` 且 `P0 Count=0` 且 `P1 Count=0`，满足 `review -> done` 准入条件。P2 均已登记且分类，无 `BLOCKED_P2_TRIAGE_OR_FIX_REQUIRED`。状态登记代理在登记 `done` 时须同步处理 P2-1（`fix-during-status-registration` 范围内）并按 `PHASE-ISSUE-001` 门禁引用本报告作为证据标准。
