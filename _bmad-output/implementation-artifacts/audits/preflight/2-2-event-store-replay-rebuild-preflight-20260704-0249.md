# Preflight 单 Story 开工预检 — 2-2-event-store-replay-rebuild

> 模式：只读审计。本次预检除本报告文件外未修改任何代码、schema、fixture、Story 正文、`sprint-status.yaml`、`story-index.md` 或台账。
> 工作区：`D:\Code\SuperInterviewer`
> 目标 Story：`_bmad-output/implementation-artifacts/stories/2-2-event-store-replay-rebuild.md`
> 预检时间：2026-07-04 02:49（Asia/Shanghai）

---

## Verdict

**GO**

目标 Story 前置唯一依赖 `2-1-event-store-append` 已 `done` 且产物全部落地；控制边界与 `final-architecture-v1.md` FA-INV-01~10 一致；引用行号核对充分；台账无 P0 命中、无归属本 Story 的 P1 命中。命中的 P2 均已写入下方「Required During Dev」，可在 dev 阶段吸收。

---

## Story

- Story Key：`2-2-event-store-replay-rebuild`
- 标题：EventStore replay 重放与 state.json 重建
- 所属 EPIC：E-02 Event Sourcing System
- 控制边界：MEMORY_LAYER（记忆层）
- Status（Story 文件）：`ready-for-dev`（`_bmad-output/implementation-artifacts/stories/2-2-event-store-replay-rebuild.md:3`）
- sprint-status.yaml：`2-2-event-store-replay-rebuild: ready-for-dev`（`_bmad-output/implementation-artifacts/sprint-status.yaml:48`）
- 依赖前置：`2-1-event-store-append`（`story-index.md:43`）
- fake/stub/real 策略：本 Story 实现 real 折叠逻辑；不需要 real Runtime、不需要 fake Agent/Reviewer；测试用 `tempfile.TemporaryDirectory()` + 手写事件 fixture（`2-2-event-store-replay-rebuild.md:82-96`）

---

## Blocking Items

按 P0 / P1 / P2 分级。本次预检**无 P0、无 P1 阻断项**。

### P0
无。

### P1
无。

### P2（不阻断开工，须写入本 Story 执行计划）

- **P2-1｜SessionState 无独立 Python 数据类**：契约层仅产出 `superinterviewer/contracts/state.schema.json` 与 fixture `session_state_valid.json`，未产出 `SessionState` dataclass。Story Dev Notes 已显式预判该回退路径（"若 0-2/0-3 契约 Story 已产出独立的 SessionState 数据类定义，复用之；否则在 state_rebuilder.py 中用普通 dict 或 dataclass 实现，并在 Dev Agent Record 中记录待回收对齐"，`2-2-event-store-replay-rebuild.md:103`）。处置：dev 阶段在 `state_rebuilder.py` 用 dict 或 dataclass 实现快照，Dev Agent Record 登记对齐债务；不阻塞。

- **P2-2｜2-1 事件读取辅助为私有方法，需重构为共享函数**：`SessionStore._read_events` 为下划线前缀私有方法（`superinterviewer/storage/session_store.py:35`），且其当前异常分支针对 append 校验语境（空行/非法 JSON 直接抛 `InvalidDomainEventError`，`:43-62`）。Story Task 1.1 期望"复用或重构为共享函数 `read_events_for_session`"（`2-2-event-store-replay-rebuild.md:27,64,78`）。处置：dev 阶段把读取逻辑提取为共享函数，供 `rebuild_state` 与未来 5-1 `MemoryReadAdapter.read_events` 共同复用；并确保 AC9 的"带行号异常"从 `rebuild_state` 调用路径也能透传。不阻塞。

- **P2-3｜Task 2.2 折叠规则枚举未覆盖全部 16 种 event_type**：Task 2.2 列举了 `session_created`、`coverage_plan_generated`、`question_created`、`answer_submitted`、`feedback_generated`、`conflict_detected`、`conflict_resolved`、`next_actions_generated`、`session_ended`/`report_generated`、`story_candidate_added`/`story_card_upserted`/`story_card_confirmed`（`2-2-event-store-replay-rebuild.md:33`），未显式列举 `resume_registered`、`job_registered`、`runtime_error_recorded`。经核对 `session_created` payload 已携带 `resume_id`/`job_id`/`persona_id`（`superinterviewer/contracts/events.schema.json:50-55`），故 AC2 的 `resume_id`/`job_id`/`persona_id` 初始化可由 `session_created` 派生，不构成冲突。处置：dev 阶段对未列举的三种事件明确折叠行为（no-op 或字段回填）并在 Dev Agent Record 记录决策；不阻塞。

---

## Preconditions Checked

### 前置 1：`2-1-event-store-append`（唯一硬前置）

| 检查项 | 结论 | 证据 |
| --- | --- | --- |
| sprint-status 状态 | `done` | `_bmad-output/implementation-artifacts/sprint-status.yaml:47` |
| Story 正文 Status | `done` | `_bmad-output/implementation-artifacts/stories/2-1-event-store-append.md:7` |
| Dev Agent Record 完整 | 是（Agent Model、Debug Log、Completion Notes、File List、Change Log 齐全） | `2-1-event-store-append.md:122-201` |
| 复审报告 | 存在，`PASS`、`Done Eligibility=YES`、`Allowed Status Transition=review -> done` | `_bmad-output/implementation-artifacts/audits/code-review/2-1-event-store-append-re-review-20260704-0234.md` |
| 完成登记报告 | 存在 | `_bmad-output/implementation-artifacts/audits/status/2-1-event-store-append-done-registration-20260704-0241.md` |
| 产物：`storage/__init__.py` | 存在 | `superinterviewer/storage/__init__.py` |
| 产物：`storage/event_validation.py` | 存在（245 行，含 16 值枚举、payload、重复 ID、sequence、report 幂等校验） | `superinterviewer/storage/event_validation.py` |
| 产物：`storage/session_store.py` | 存在；`events.jsonl` 路径约定 `<root>/sessions/<session_id>/events.jsonl` 可被 2-2 复用；含 `_read_events` 读取辅助 | `superinterviewer/storage/session_store.py:32-64` |
| 产物：`storage/workspace_store.py` | 存在；`rebuild_state` 为 `NotImplementedError` 占位，明确留给 2-2 | `superinterviewer/storage/workspace_store.py:49-50` |
| 产物：`tests/test_event_store_append.py` | 存在（11 用例，含 import 边界回归） | `tests/test_event_store_append.py` |

结论：**前置 2-1 状态与产物均满足**，无 `BLOCKED_PREDECESSOR_STATUS`、无 `BLOCKED_PREDECESSOR_ARTIFACTS`。

### 前置 2：`0-2-domain-event-schema`（间接前置，2-1 的依赖，2-2 折叠逻辑依赖事件枚举与 payload 矩阵）

- 状态：`done`（`sprint-status.yaml:29`）。
- 产物：`superinterviewer/contracts/events.schema.json` 存在，含 16 值 `event_type` 枚举（`events.schema.json:51-70` 等价列举）与 `x-payload-required-fields` 矩阵（`events.schema.json:39-80+`）。2-2 折叠规则可据此派生。

### 前置 3：`0-3-session-state-schema`（间接前置，2-2 重建目标 schema）

- 状态：`done`（`sprint-status.yaml:30`）。
- 产物：`superinterviewer/contracts/state.schema.json` 与 `superinterviewer/contracts/fixtures/session_state_valid.json` 存在。状态约束（三态生命周期、`blocking_issue` 二态、`completed` 时 `blocking_issue=null`、`report.status=generated` 时 `lifecycle_state=completed`、`last_sequence` 等于末条 sequence）与 Story AC/Dev Notes 一致（`mvp_execution_design.md:294-301`、`contraction.md:100-108`）。

### 特别核对：3-8 real-model-harness-integration 附加前置

本 Story 非 `3-8-real-model-harness-integration`，附加前置（6-3/6-4/6-5/6-6 + prompt_template/output_schema/fixture/contract.json）不适用。

---

## Control Boundary 与 FA-INV-01~10 一致性

| 不变量 | 本 Story 处置 | 一致性 | 证据 |
| --- | --- | --- | --- |
| FA-INV-01 Runtime 唯一 CONTROL_PLANE | Story 不做流程决策、不决定生命周期迁移 | 一致 | `2-2-event-store-replay-rebuild.md:50,69-72` |
| FA-INV-02 Runtime 唯一 STATE OWNER | `state.json` 仅作为可重建快照覆盖写，不作为独立事实源 | 一致 | `2-2-event-store-replay-rebuild.md:57,71` |
| FA-INV-03 Runtime 唯一 FLOW OWNER | 折叠函数不生成 `next_action`/`transition`/`state_change`；`next_actions[]` 仅回放历史事件 payload | 一致 | `2-2-event-store-replay-rebuild.md:21,52,58,70` |
| FA-INV-04 Agent 只拥有 EXECUTION | 本 Story 不涉及 Agent | 一致 | — |
| FA-INV-05 Tool Router 只拥有 TOOL ACCESS | 本 Story 不涉及 Tool | 一致 | — |
| FA-INV-06 Memory 只拥有 MEMORY | Story 显式声明属 MEMORY_LAYER，"只负责从已提交事实重放快照，不产生新事实、不做流程决策" | 一致 | `2-2-event-store-replay-rebuild.md:50,56` |
| FA-INV-07 Policy 由 Runtime 强制 | 本 Story 不做策略 | 一致 | — |
| FA-INV-08 框架输出降级为 AgentDraft/ToolResult/ReviewResult | 不涉及框架 | 一致 | — |
| FA-INV-09 events.jsonl 事实源、state.json 可重建快照 | Story 是该不变量核心实现者；重放全程对 `events.jsonl` 只读；`state.json` 可由事件流 + 折叠逻辑完全推导 | 一致 | `2-2-event-store-replay-rebuild.md:57,71,91-94` |
| FA-INV-10 blocking_issue=fact_conflict 是正交阻塞标记 | AC4 折叠逻辑据此 set/clear `blocking_issue`，不引入第四态 | 一致 | `2-2-event-store-replay-rebuild.md:16,59` |

控制边界结论：**与 FA-INV-01~10 完全一致**，无控制权泄漏。

写权限核对（`mvp_execution_design.md:622-630` 等 3.3 节）：`events.jsonl` 唯一写入方为 Runtime 经 `commit_domain_event`；本 Story 重放只读 `events.jsonl`，仅覆盖写 `state.json`（快照可重建，允许覆盖）。一致。

---

## Story 引用充分性核对

| 引用 | 行号核对 | 结论 |
| --- | --- | --- |
| `final-architecture-v1.md#3.4 Memory Architecture, 140-159行` | §3.4 确位于 140-159 行 | 准确 |
| `final-architecture-v1.md#5 最终不变量, 256行 FA-INV-06, 259行 FA-INV-09` | FA-INV-06 在 256 行、FA-INV-09 在 259 行 | 准确 |
| `mvp_execution_design.md#1.4 Memory Interface, 142-168行` | §1.4 确位于 142-168 行，含 `rebuild_state` 签名 | 准确 |
| `mvp_execution_design.md#2.3 state.json schema, 250-302行` | §2.3 确位于 250-302 行，含状态约束 | 准确 |
| `contraction.md#1.3 SessionState schema, 72-108行` | §1.3 确位于 72-108 行 | 准确 |
| `epics_v2-1.md#EPIC 2, 43-70行`（58,60,61 AC） | EPIC 2 确位于 43-70 行；58/60/61 行 AC 与 Story AC 对齐 | 准确 |
| `execution_graph.md#L2, 34-42行` | L2 确位于 34-42 行 | 准确 |
| `control-resolution-plan.md#5.2/5.3` | 未逐字核对行号，但与 2-1 引用一致且不改变实现判断 | 不阻塞 |

引用结论：**行号引用充分**，无模糊到影响实现判断的缺漏。

---

## Ledger Findings（台账命中）

筛选 `归属 Story = 2-2` 或 `PROCESS-GATE-ALL` 或本 Story 触发时机的台账条目：

| Issue ID | 归属 | 状态 | 触发时机 | 对 2-2 开工的影响 | 处置 |
| --- | --- | --- | --- | --- | --- |
| `PHASE-ISSUE-001` | PROCESS-GATE-ALL | OPEN | 每个 Story 的 `done registration` | 不阻断 dev；只在 `done registration` 阶段阻断 | dev 阶段无需动作；review/done-registration 时必须写明采用的 review/re-review 证据标准，否则登记降级为 `BLOCKED_LEDGER_OPEN` |
| `PHASE-ISSUE-003` | 5-1-memory-read-adapter | OPEN | 5-1 preflight、dev | 不属 2-2 范围 | Out of Scope |
| `PHASE-ISSUE-004` | 2-1-event-store-append | CLOSED | 2-1 preflight、dev、review | 已由 2-1 复审关闭；2-2 可信赖 2-1 的写入侧校验作为前提假设 | 无动作（前提已满足，见 `2-2-event-store-replay-rebuild.md:79`） |

台账命中结论：**无 P0、无归属 2-2 的 P1**。`PHASE-ISSUE-001` 为 PROCESS-GATE-ALL，阻断规则明确只阻塞 `done registration`，不阻塞 dev；按预检规则不构成 NO_GO。

---

## In Scope Issues（当前 Story 范围内）

即上方「P2」三 条，此处不重复正文，仅列索引：

- P2-1：SessionState 无独立数据类 → 回退 dict/dataclass，登记对齐债务。
- P2-2：`SessionStore._read_events` 私有，需重构为共享 `read_events_for_session`，并保证 AC9 行号异常透传。
- P2-3：Task 2.2 折叠枚举未覆盖 `resume_registered`/`job_registered`/`runtime_error_recorded`，需明确行为并记录。

---

## Out of Scope Issues

| Issue ID | 归属 | 原因 |
| --- | --- | --- |
| `PHASE-ISSUE-003` | 5-1 | SourceRef 六字段充分性属 5-1 范围 |
| `PHASE-ISSUE-007` | 7-1 | `fact_conflict` CLI 文案 |
| `PHASE-ISSUE-009` | 4-1 | 工具白名单/隐私边界 |
| `PHASE-ISSUE-010~016` | 6-x Skills | Skill 内容 Story |
| `PHASE-ISSUE-018` | 3-5 | ReviewerAgent 三态样例 |
| `PHASE-ISSUE-019` | 7-1 | CLI 样张 |

---

## Required During Dev

1. **复用而非重写读取逻辑**：把 `SessionStore._read_events`（`session_store.py:35`）重构为共享函数（如 `read_events_for_session`），供 `rebuild_state` 与未来 5-1 `MemoryReadAdapter.read_events` 共用；不得新造第二套不一致的 `events.jsonl` 解析路径（`2-2-event-store-replay-rebuild.md:77-78`）。
2. **AC9 行号异常透传**：`rebuild_state` 调用路径下，对非法 JSON / 缺字段行必须抛出**带行号**的明确异常，复用 2-1 已有的 `EVENT_STREAM_CORRUPT` 分类，不得静默跳过（`2-2-event-store-replay-rebuild.md:22,30,96`）。
3. **确定性**：`updated_at` 取自末条事件 `occurred_at`，禁止 `datetime.now()`/随机数/外部 IO 顺序依赖/字典遍历顺序依赖（`2-2-event-store-replay-rebuild.md:36,51`）。
4. **只读 events.jsonl**：重放全程 `open(path, "r")`；仅允许幂等覆盖写 `state.json`；AC7 用 `mtime`/内容前后比较验证（`2-2-event-store-replay-rebuild.md:20,40,94`）。
5. **纯函数折叠**：折叠函数无副作用、无 IO；不生成 `next_action`/`transition`/`state_change`；`next_actions[]` 仅回放历史 `next_actions_generated` payload（`2-2-event-store-replay-rebuild.md:21,52,58,69-70`）。
6. **SessionState 数据类回退**：若复用不到 0-2/0-3 的 Python 数据类，在 `state_rebuilder.py` 用 dict/dataclass 实现并在 Dev Agent Record 登记对齐债务（`2-2-event-store-replay-rebuild.md:103`）。
7. **折叠枚举补全**：对 `resume_registered`/`job_registered`/`runtime_error_recorded` 明确折叠行为并记录（见 P2-3）。
8. **测试集成复用 2-1 写入路径**：fixture 经 2-1 `append_event` 落盘，一举验证 2-1/2-2 集成（`2-2-event-store-replay-rebuild.md:91`）。
9. **依赖方向**：`storage/` 不得 import `agents/` 或 `runtime/state_machine.py`（`2-2-event-store-replay-rebuild.md:102`，对齐 2-1 P1-1 修复的 import 边界）。
10. **禁止新依赖**：仅用标准库 `json`/`pathlib`/`tempfile`/`unittest`/`datetime`（解析用）（`2-2-event-store-replay-rebuild.md:97`）。
11. **review/done-registration 阶段**：处理 `PHASE-ISSUE-001` 证据标准门禁；本 Story 推进到 `done` 前必须有复审 `PASS` + `Done Eligibility=YES` 证据。

---

## Files Read（实际读取文件）

1. `_bmad-output/implementation-artifacts/stories/2-2-event-store-replay-rebuild.md`
2. `_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md`
3. `_bmad-output/implementation-artifacts/stories/story-index.md`
4. `_bmad-output/implementation-artifacts/sprint-status.yaml`
5. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md`
6. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md`（140-302 行）
7. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md`（30-69 行）
8. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md`（40-79 行）
9. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md`（28-114 行）
10. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_contract_binding.md`
11. `_bmad-output/implementation-artifacts/stories/2-1-event-store-append.md`
12. `superinterviewer/storage/workspace_store.py`
13. `superinterviewer/storage/session_store.py`
14. `superinterviewer/contracts/events.schema.json`（1-80 行）

并经 Glob 核实：`superinterviewer/storage/*.py`、`tests/test_event_store*.py`、`2-1` done-registration / code-review 报告、`superinterviewer/contracts/**` schema 与 fixture 均存在。

---

## Evidence（file_path:line_number 汇总）

- Story 状态与边界：`_bmad-output/implementation-artifacts/stories/2-2-event-store-replay-rebuild.md:3,50,57,71,79,103`
- sprint-status：`_bmad-output/implementation-artifacts/sprint-status.yaml:47-48`
- 前置 2-1 状态：`_bmad-output/implementation-artifacts/stories/2-1-event-store-append.md:7`
- 前置 2-1 产物：`superinterviewer/storage/session_store.py:32-64`、`superinterviewer/storage/workspace_store.py:49-50`、`superinterviewer/storage/event_validation.py`（存在）、`tests/test_event_store_append.py`（存在）
- 2-1 复审/登记：`_bmad-output/implementation-artifacts/audits/code-review/2-1-event-store-append-re-review-20260704-0234.md`、`_bmad-output/implementation-artifacts/audits/status/2-1-event-store-append-done-registration-20260704-0241.md`
- 间接前置 0-2：`superinterviewer/contracts/events.schema.json:39-80`、`sprint-status.yaml:29`
- 间接前置 0-3：`superinterviewer/contracts/state.schema.json`、`sprint-status.yaml:30`
- 不变量：`final-architecture-v1.md:251-260`（FA-INV-01~10）、`mvp_execution_design.md:294-301`（状态约束）
- 折叠依据：`mvp_execution_design.md:250-302`、`contraction.md:72-108`、`events.schema.json:50-55`
- 台账：`_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:26`（PHASE-ISSUE-001）、`:29`（PHASE-ISSUE-004 CLOSED）、`:28`（PHASE-ISSUE-003 归属 5-1）

---

## Execution Advice

**允许进入 `bmad-dev-story`。**

Verdict 为 **GO**：前置唯一依赖 `2-1` 已 `done` 且产物齐备；控制边界与 FA-INV-01~10 一致；引用行号充分；台账无 P0、无归属本 Story 的 P1。三条 P2 已写入「Required During Dev」，dev 阶段须照此执行并在 Dev Agent Record 留痕；review/done-registration 阶段补处理 `PHASE-ISSUE-001` 证据标准门禁。
