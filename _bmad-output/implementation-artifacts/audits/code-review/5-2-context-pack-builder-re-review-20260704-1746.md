# Story 5-2 Code Review 复审（Re-Review）

- Story：`5-2-context-pack-builder`
- 复审时间：2026-07-04 17:46
- 复审性质：只读复审，除本报告外未修改任何文件
- 复审代理模型：Claude Code（GLM-5.2）
- 原审计报告：`_bmad-output/implementation-artifacts/audits/code-review/5-2-context-pack-builder-review-20260704-1730.md`
- 修复报告：`_bmad-output/implementation-artifacts/audits/fixes/5-2-context-pack-builder-fix-20260704-1738.md`
- 复审范围：`superinterviewer/context/context_pack_builder.py`、`superinterviewer/context/__init__.py`、`tests/test_context_pack_builder.py`、Story 文件、File List、Dev Agent Record、sprint-status、5-1 上游接口、原审计 P1-A 与 P2-1/P2-4 修复点

---

## Verdict：PASS

## Done Eligibility：YES

---

## Resolved Findings

### P1-A：AC4 报告门禁从错误来源读取 `lifecycle_state` / `blocking_issue` — 已真实修复

**修复核对**

- `build` 签名新增显式 `*, state_summary: SessionStateSummary | None = None` 参数：`superinterviewer/context/context_pack_builder.py:71-77`。
- `_ensure_report_allowed(task_type, state_summary)` 只从 `state_summary` 读取状态，不再接触 `memory.replay_data`：`superinterviewer/context/context_pack_builder.py:79, 171-179`。
- 三道门禁齐全：`state_summary is None` → 拒绝（`context_pack_builder.py:174-175`）；`lifecycle_state != "pending_report"` → 拒绝（`context_pack_builder.py:176-177`）；`blocking_issue is not None` → 拒绝（`context_pack_builder.py:178-179`）。
- 实现侧已无 `_latest_value` / `_latest_text` / 从 `replay_data` 读取 `lifecycle_state` / `blocking_issue` 的任何残留路径（grep 仅命中 `SessionStateSummary` 字段定义与 `state_summary.*` 读取，`context_pack_builder.py:46-47, 176-179`）。
- 修复方案 = 原审计 Required Fixes 第 1 条的「方案 2」（`build` 增加可选 `state_summary` 参数，保持纯函数，不自行调用 `state_rebuilder`），落在原审计明确允许的范围内，未跨 Story 修改 5-1。

**新增测试是否会在问题复现时失败 — 会**

- 成功路径测试使用真实事件形态 `replay_data`（payload 仅 `{"question_id": "question_001"}`，不含 `lifecycle_state` / `blocking_issue`），仅通过显式 `SessionStateSummary(lifecycle_state="pending_report", blocking_issue=None)` 放行：`tests/test_context_pack_builder.py:167-176, 182`。
- 若 P1-A 复现（回退为从 `replay_data` 读取）：
  - 成功路径 `builder.build(plan("report"), ready, state_summary=pending_report)` 在旧逻辑下会从 `real_event_replay` 读到 `lifecycle_state=None` → 抛 `ContextPackBuildError` → 与 `self.assertEqual({"feedback_001", "conflict_status_001", "sample_warning_001"}, fact_ids(output))`（`tests/test_context_pack_builder.py:185`）矛盾，测试失败。
  - 或若 `state_summary` 形参被移除，则调用处直接 `TypeError`，测试失败。
  - 即测试在 bug 复现时必然红灯，真正守护了「真实数据下成功路径必须可用」这一行为。
- 失败路径三条独立断言齐全：缺 `state_summary`（`tests/test_context_pack_builder.py:186-187`）、`lifecycle_state="in_progress"`（`tests/test_context_pack_builder.py:188-189`）、`blocking_issue="fact_conflict"`（`tests/test_context_pack_builder.py:190-191`）均断言抛 `ContextPackBuildError`。

**结论**：P1-A 真实修复，fake 冒充 real 的数据形态已消除，AC4 成功路径在真实事件形态下可用。`Resolved`。

### P2-1：`context/__init__.py` 未导出 5-2 公共符号 — 已修复

- `superinterviewer/context/__init__.py:1-6, 19-33` 现导出 `ContextPack` / `ContextPackBuildError` / `ContextPackBuilder` / `SessionStateSummary`，与 5-1 包级导出模式对齐。
- 守护测试 `test_package_exports_context_pack_builder_public_symbols`：`tests/test_context_pack_builder.py:237-245`（四个符号均 `assertIs` 同一对象）。若后续遗漏导出，测试即红灯。
- `git diff --stat HEAD` 显示 `__init__.py` +10 行，仅 re-export，零行为变更。

**结论**：`Resolved`。

### P2-4：`blocking_issue` 字段缺失 vs `null` 语义 — 已随 P1-A 明确

- 显式 `SessionStateSummary` 输入后，「缺失 state 摘要」与「`blocking_issue` 显式为 `None`」语义被区分：缺 `state_summary` 直接拒绝（`context_pack_builder.py:174-175`），只有 `state_summary.blocking_issue is None` 才放行（`context_pack_builder.py:178-179`）。
- 不再存在「事件流无 `blocking_issue` 键 → `_latest_value` 返回 `None` → 等价为无阻塞」的宽松推断路径。
- 对应测试：`tests/test_context_pack_builder.py:186-191`。

**结论**：`Resolved`。

---

## New Findings

### 新增 P0 / P1 — 无

对修复引入的变更做对抗式扫描，未发现新的 P0 / P1：

- `SessionStateSummary` 是 5-2 局部最小 DTO（仅 `lifecycle_state` + `blocking_issue`），未耦合 `storage/state_rebuilder.SessionStateSnapshot`，保持 `context_pack_builder.py` 不 import `storage/`（AC11 守护测试 `tests/test_context_pack_builder.py:229-235` 仍绿）。该类型与 `ContextPack` 一样声明为「待后续正式契约 Story 回收对齐」（Story Dev Agent Record `5-2-context-pack-builder.md:170`），属本 Story 既定的自定义契约范围，非新 P1。
- `_ensure_report_allowed` 在 `_facts_for_task` 之前调用（`context_pack_builder.py:79-80`），fail-fast，无副作用。
- `build` 签名变更（新增 keyword-only `state_summary`）对非 report 任务无影响（`_ensure_report_allowed` 提前返回，`context_pack_builder.py:172-173`）；EPIC 3 消费方尚未开工（`sprint-status.yaml:52-57` 全 `ready-for-dev`），无下游破坏。
- `ContextTaskType` 仍为 5 值 `StrEnum`，`coverage_plan` / `next_actions` / 未知 `task_type` 仍走 `ValueError → ContextPackBuildError`（`context_pack_builder.py:94-98`），AC9 未退化。
- 禁用字段递归扫描、确定性、conflict 片段化拒绝策略均未变动，AC3/AC7/AC10 不变量保持。

### 新增 P2 — 无新增需阻塞本轮的 P2

- 原 P2-2（AC8 可追溯性测试偏弱）、P2-3（`question` 含 `coverage_plan_generated`）仍按原分类 `defer` 保留；P2-5（`story-index.md` 滞后）仍按 `fix-during-status-registration` 保留，本轮按规则不得修改 `story-index.md`。此三项均为已知登记项，非本轮修复新引入，不阻塞 `Done Eligibility`。
- 复审观察（非阻塞，仅记录）：`SessionStateSummary` 与 `state_rebuilder.SessionStateSnapshot` 并存两个 state 摘要类型，后续正式契约 Story 回收 ContextPack schema 时应统一核对（与 Story 既有的「待契约回收」声明一致，`5-2-context-pack-builder.md:170`）。

---

## AC Trace Matrix（复审增量核对）

| AC | 复审判定 | 证据 |
| --- | --- | --- |
| AC4 报告门禁（`pending_report` 且 `blocking_issue=null` 才允许，否则抛异常） | ✅ **满足**（由 ❌ 转为 ✅） | `context_pack_builder.py:79, 171-179`；`tests/test_context_pack_builder.py:165-192`（真实事件形态 + 显式 state_summary，成功/失败四场景） |
| AC8 来源可追溯 | ⚠️ 满足但测试仍偏弱（P2-2 `defer`） | `context_pack_builder.py:144-159`；`tests/test_context_pack_builder.py:142` |
| 其余 AC1/AC2/AC3/AC5/AC6/AC7/AC9/AC10/AC11 | ✅ 满足 | 与原审计判定一致，复审未发现退化 |

---

## Boundary Check（FA-INV-01 ~ FA-INV-10）复审

| 不变量 | 复审判定 | 证据 |
| --- | --- | --- |
| FA-INV-06 Memory 只拥有 MEMORY，不拥有 FLOW | ✅ 一致 | `ContextPack` 字段无 `next_action`/`transition`/`state_change`；`_ensure_no_forbidden_fields` 递归兜底（`context_pack_builder.py:201-215`） |
| FA-INV-09 `events.jsonl` 事实源 / `state.json` 可重建 | ✅ 接口缺口已闭合 | `lifecycle_state`/`blocking_issue` 改由显式 `SessionStateSummary`（state 派生摘要）传入，不再从 `replay_data` 事件 payload 推断（`context_pack_builder.py:171-179`）；5-1 `MemorySlice.replay_data` 仍为原始事件流（`memory_read_adapter.py:142`），未被误用 |
| FA-INV-10 无自由检索 / AC11 不做二次记忆读取旁路 | ✅ 一致 | `context_pack_builder.py` 未 import `superinterviewer.storage`、未 import/调用 `MemoryReadAdapter`；`build(plan, memory, *, state_summary=None)` 仅消费显式入参；守护测试 `tests/test_context_pack_builder.py:229-235` 绿 |
| 其余 FA-INV-01~05/07/08 | ✅ 不冲突 | 与原审计一致，本轮修复未触及 Runtime/Agent/Tool 边界 |

---

## Test Evidence（复审独立复跑）

| 测试命令 | 结果 | 证据 |
| --- | --- | --- |
| `python -B -m unittest tests.test_context_pack_builder -v` | `Ran 8 tests ... OK` | 复审独立复跑 8/8 通过（较原审计 7 增加 1：`test_package_exports_context_pack_builder_public_symbols`） |
| `python -B -m unittest discover -q` | `Ran 133 tests ... OK` | 复审独立全量回归 133/133 通过（较原审计 132 增加 1） |
| grep `_latest_value`/`_latest_text`/`replay_data` 读取 state 派生字段 | 0 命中 | `context_pack_builder.py` 仅在 `SessionStateSummary` 字段定义与 `state_summary.*` 读取处命中（`context_pack_builder.py:46-47, 176-179`），无残留 bug 路径 |

**测试质量评估**：`report` 成功路径测试现已反映 5-1 真实 `MemorySlice` 形态（`replay_data` 为原始事件，payload 不含 state 派生字段），并通过显式 `SessionStateSummary` 提供状态，消除了原审计指出的「fake 冒充 real」缺陷。成功/失败四场景（缺 summary / in_progress / blocking_issue / 正常）断言完备。

---

## Status Consistency（复审）

| 项 | 值 | 一致性 |
| --- | --- | --- |
| Story 正文 Status | `review`（`5-2-context-pack-builder.md:7`） | — |
| `sprint-status.yaml` | `5-2-context-pack-builder: review`（`sprint-status.yaml:69`） | ✅ 与正文一致，**未提前 done** |
| Dev Agent Record | 完整（含 P1-A 红灯测试 Debug Log `5-2-context-pack-builder.md:188-200`、修复 Change Log `5-2-context-pack-builder.md:231`） | ✅ 齐全 |
| File List | `context_pack_builder.py` + `__init__.py` + `test_context_pack_builder.py` + Story + sprint-status + fix report（`5-2-context-pack-builder.md:213-220`） | ✅ 与实测产物一致（三文件均在工作区在位） |
| `story-index.md` | `ready-for-dev`（`story-index.md:55`） | ⚠️ 滞后（P2-5，`fix-during-status-registration`，不阻塞） |
| 前置 5-1 状态/产物 | `done` / `memory_read_adapter.py` 在位 | ✅ 满足 |
| 台账 `PHASE-ISSUE-001` | `OPEN`（PROCESS-GATE-ALL，仅约束 done-registration） | ✅ 本轮复审不触发，保持 `OPEN` 正确 |
| 工作区文件状态 | `__init__.py` 已修改；`context_pack_builder.py` / `test_context_pack_builder.py` 为未跟踪新文件 | ✅ 与 `review` 阶段一致（待 done-registration 阶段提交） |

**一致性结论**：Story 正文 / sprint-status / Dev Agent Record / File List 一致；sprint-status 当前仍为 `review`，未提前 `done`。`story-index.md` 滞后为 P2-5，按分类留给 status-registration 阶段刷新，不阻塞。

---

## Ledger Issue Review（复审）

| Issue ID | 归属 Story | 当前状态 | 复审处理 | 台账建议 |
| --- | --- | --- | --- | --- |
| `PHASE-ISSUE-001` | `PROCESS-GATE-ALL` | `OPEN` | 不触发（复审只确认 `PASS`+`Done Eligibility=YES`，不登记 done） | 保持 `OPEN`；后续 `review -> done` 登记时引用本复审 `PASS` / `Done Eligibility=YES` / `Allowed Status Transition=review -> done` |
| 审计新增 P1-A（建议 `PHASE-ISSUE-026` 或由登记代理分配） | `5-2-context-pack-builder` | `RESOLVED_PENDING_REVIEW`（修复报告声明） | 复审确认已真实修复 + 真实形态测试在位 | 建议登记为 `RESOLVED`（证据：本复审 `PASS`、`tests.test_context_pack_builder` 真实事件形态测试、fix report） |

---

## Done Eligibility 判定

- P0：0
- P1：0（原 P1-A 已真实修复，真实形态测试在位且会在 bug 复现时失败）
- P2：3 项保留（P2-2 `defer`、P2-3 `defer`、P2-5 `fix-during-status-registration`），均按硬性规则不阻塞 `Done Eligibility`
- 控制边界 FA-INV-01~10 全部一致，AC4 接口缺口已闭合
- sprint-status 当前仍为 `review`，未提前 `done`
- Story File List / Dev Agent Record / 测试证据完整

**Done Eligibility：YES**

---

## Status Registration Handoff

- **Story Key**：`5-2-context-pack-builder`
- **Review Verdict**：`PASS`
- **Done Eligibility**：`YES`
- **P0 Count**：0
- **P1 Count**：0（P1-A 已 `Resolved`）
- **P2 Count**：3 保留（P2-2 `defer`；P2-3 `defer`；P2-5 `fix-during-status-registration`）
- **Blocking Codes**：无
- **Allowed Status Transition**：`review -> done`

> 依据硬性判定规则：P0=0、P1=0，`Verdict` 为 `PASS`，`Done Eligibility` 为 `YES`，`Allowed Status Transition` 为 `review -> done`。状态登记代理可将 5-2 由 `review` 推进为 `done`，登记时引用本复审的 `PASS` / `Done Eligibility=YES` / `Allowed Status Transition=review -> done`，并刷新 `story-index.md`（P2-5）。`PHASE-ISSUE-001` 保持 `OPEN`；审计新增 P1-A 建议登记为 `RESOLVED`。

---

## 结论

`Verdict：PASS`。`Done Eligibility：YES`。原 P1-A（AC4 报告门禁从 `memory.replay_data` 事件 payload 读取 state 派生字段、fake 测试掩盖真实数据缺陷）已真实修复：`_ensure_report_allowed` 改为只从显式 `SessionStateSummary` 读取 `lifecycle_state` / `blocking_issue`，缺 `state_summary` / 非 `pending_report` / `blocking_issue is not None` 均拒绝；新增测试使用真实事件形态 `replay_data`（payload 不含 state 字段）+ 显式 `state_summary`，成功路径在真实数据下可用，且在 bug 复现时必然红灯。P2-1 / P2-4 一并修复并加测试守护；P2-2 / P2-3 / P2-5 按原分类保留，不阻塞。sprint-status 当前仍为 `review`，未提前 `done`。允许进入状态登记推进 `review -> done`。
