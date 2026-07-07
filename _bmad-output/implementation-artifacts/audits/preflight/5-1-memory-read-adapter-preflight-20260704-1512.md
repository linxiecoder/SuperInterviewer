---
preflight_for: 5-1-memory-read-adapter
preflight_date: 2026-07-04 15:12
verdict: CONDITIONAL_GO
audit_mode: read-only
---

# Preflight 检查报告：5-1-memory-read-adapter

> 本预检为只读审计，除本报告外未修改任何文件。所有证据使用 `file_path:line_number`。

## Verdict

**CONDITIONAL_GO**

- Story：`5-1-memory-read-adapter`
- Story 状态（Story 正文）：`ready-for-dev`（`_bmad-output/implementation-artifacts/stories/5-1-memory-read-adapter.md:3`）
- sprint-status.yaml：`5-1-memory-read-adapter: ready-for-dev`（`_bmad-output/implementation-artifacts/sprint-status.yaml:68`）
- story-index.md：`ready-for-dev`，依赖前置 `2-1`、`2-2`（`_bmad-output/implementation-artifacts/stories/story-index.md:54`）

## Blocking Items

### P0

无。

### P1（当前 Story 自发现，需在执行计划中解决，不强制 NO_GO）

- **P1-A：`read_state` 委托目标与 AC1「多次调用不改变磁盘上任何文件」存在冲突**
  - AC1（`5-1-memory-read-adapter.md:13`）要求 `read_state(session_id)` 多次调用不改变磁盘上任何文件。
  - Task 1.1（`5-1-memory-read-adapter.md:29`）要求 `read_state` 直接委托 2-2 的 `WorkspaceStore.rebuild_state(session_id)`。
  - 但 `WorkspaceStore.rebuild_state` 在 `superinterviewer/storage/workspace_store.py:38-45` 中**会幂等覆盖写 `state.json`**（`path.write_text(...)` at `workspace_store.py:41-44`）。
  - 直接委托会让 `read_state` 触发 `state.json` 写入，与 AC1 字面「不改变磁盘上任何文件」冲突，也与 `mvp_execution_design.md:164`「`read_state` 只读快照，不作为事实源」的只读语义存在张力。
  - 解决路径明确（dev 期可决）：(a) `read_state` 委托 `state_rebuilder.rebuild_session_state + read_events_for_session`（`workspace_store.py:39` 已展示该组合），绕开 `state.json` 写入；或 (b) 在 Story 中明确把 AC1「不改变磁盘」收窄为「不改变 `events.jsonl`，`state.json` 幂等覆盖不计为变更」并取得 review 确认。
  - 影响：会影响实现判断，故登记为 P1；但因存在清晰可走的实现路径，不构成 NO_GO。

### P2（台账命中，需写入本 Story 执行计划）

- **P2-B：`PHASE-ISSUE-025` 子项 (b) —— `source_refs` 非空策略校验**
  - 台账：`_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:50`（`TRANSFERRED` 至 `5-1`/EPIC 3）。
  - 必须动作：5-1 `MemoryReadAdapter` 落地前补 `source_refs` 非空策略校验。
  - 阻断规则：不阻断 Phase 2 入口；5-1 集成前未处理会违反 storage 只拥有 MEMORY 的边界意图（设计气味）。
  - 处理建议：本 Story AC5（`5-1-memory-read-adapter.md:17`）已要求每条事实关联至少一个 `SourceRef`；dev 期补「`source_refs` 为空时拒绝产出该事实」的校验，并在测试中覆盖。
- **P2-C：`PHASE-ISSUE-025` 子项 (a) —— 顶层未知字段拒绝（`additionalProperties:false` 未执行）**
  - 台账：`phase-issue-ledger.md:50`，触发时机含 `5-1 preflight、dev`。
  - 必须动作：集成前补顶层额外字段拒绝。
  - 处理建议：属 storage 层 `event_validation.py` 缺口，本 Story 不直接改 `event_validation.py`（超出 5-1 控制边界），但本 Story 应在 `MemorySlice`/`SourceRef` 构建侧保持 `additionalProperties:false` 契约（`common_types.schema.json:33` 已示范），并在 Dev Agent Record 标注「`event_validation` 顶层字段拒绝缺口仍由 `PHASE-ISSUE-025` 跟踪，不在本 Story 修复」。

### ProductDecision（台账命中，无产品确认 → 上限 CONDITIONAL_GO）

- **PD-D：`PHASE-ISSUE-003` —— `SourceRef` 字段集合是否足够（`timestamp`/`actor` 长期是否需要）**
  - 台账：`phase-issue-ledger.md:28`，归属 `5-1-memory-read-adapter`，状态 `OPEN`，触发时机 `5-1 preflight、dev`。
  - 阻断规则：「`5-1` preflight 未处理时，后续 Memory 链路不得进入 dev」。
  - 预检处置（本预检完成该 Issue 的「preflight 处理」义务，写明结论与理由）：
    - 实测 `SourceRef` 契约定义于 `superinterviewer/contracts/common_types.schema.json:31-40`，**为 5 个 required 字段**（`source_type`、`source_id`、`path`、`span`、`summary`），`additionalProperties: false`（`common_types.schema.json:33`）；台账所述「六字段」与现契约不符（实测为 5 字段），台账描述需后续修正。
    - `5-1` AC5（`5-1-memory-read-adapter.md:17`）与 Task 3.1（`5-1-memory-read-adapter.md:36`）使用的字段集合与契约一致。
    - `timestamp`/`actor` 不在 `SourceRef` 内，但其语义可从来源 `DomainEvent.occurred_at`/`actor`（`workspace_store.py:59-60`）经由 `replay_data` 回看获得，不丢失。
    - 结论：本 Story 范围内 **不扩展** `SourceRef` 字段，沿用 5 字段契约；理由如上。
  - 但台账证据字段仍为「待补：5-1 preflight 或产品/架构确认记录」，**无产品负责人明确签字**。按预检规则「命中 ProductDecision：如果没有产品确认，最多 CONDITIONAL_GO」，故本预检不得给出 GO。
  - 处理建议：dev 期在 Dev Agent Record 引用本预检作为 `PHASE-ISSUE-003` 的 preflight 处理证据；若 review 阶段产品/架构明确接受「5 字段足够」，再把台账推进为 `RESOLVED`。

## Preconditions Checked（前置 Story 状态与产物证据）

| 前置 Story | 状态（sprint-status.yaml） | 状态（Story 正文） | Dev Agent Record | File List | 实际产物 | 结论 |
| --- | --- | --- | --- | --- | --- | --- |
| `2-1-event-store-append` | `done`（`sprint-status.yaml:47`） | `done`（`2-1-event-store-append.md:7`） | 完整（`2-1-event-store-append.md:127-201`） | 完整（`2-1-event-store-append.md:186-195`） | `superinterviewer/storage/__init__.py`、`event_validation.py`、`session_store.py`、`workspace_store.py` 均存在（Glob 实测）；`SessionStore.append_event`@`session_store.py:31`；`read_events_for_session`@`session_store.py:59`；`SessionNotFoundError`@`session_store.py:19` | PASS |
| `2-2-event-store-replay-rebuild` | `done`（`sprint-status.yaml:48`） | `done`（`2-2-event-store-replay-rebuild.md:7`） | 完整（`2-2-event-store-replay-rebuild.md:124-188`） | 完整（`2-2-event-store-replay-rebuild.md:175-182`） | `superinterviewer/storage/state_rebuilder.py` 存在（Glob 实测）；`WorkspaceStore.rebuild_state(session_id)`@`workspace_store.py:38`，签名与 `5-1` AC1 委托目标一致 | PASS |

done-registration 证据：
- `2-1`：`_bmad-output/implementation-artifacts/audits/status/2-1-event-store-append-done-registration-20260704-0241.md`（Glob 实测存在）。
- `2-2`：`_bmad-output/implementation-artifacts/audits/status/2-2-event-store-replay-rebuild-done-registration-20260704-1337.md`（Glob 实测存在）。

未命中 `BLOCKED_PREDECESSOR_STATUS`（前置均 done）也未命中 `BLOCKED_PREDECESSOR_ARTIFACTS`（产物与签名实测存在）。

`5-1` 非 `3-8-real-model-harness-integration`，无需额外核对 `6-3`/`6-4`/`6-5`/`6-6`。

## 控制边界核对（FA-INV-01~10 一致性）

`5-1` 控制边界声明（`5-1-memory-read-adapter.md:51-76`）与 `final-architecture-v1.md` 不变量逐项一致：

| 不变量 | 架构证据 | Story 对应声明 | 一致性 |
| --- | --- | --- | --- |
| FA-INV-06 Memory Layer 只拥有 MEMORY | `final-architecture-v1.md:256` | `5-1-memory-read-adapter.md:59`「Memory Layer 只拥有 MEMORY，不拥有 FLOW」 | 一致 |
| FA-INV-09 events.jsonl 事实源 / state.json 可重建快照 | `final-architecture-v1.md:259` | `5-1-memory-read-adapter.md:60`「read_state 必须文档化为只读快照，不是事实源」 | 一致 |
| Memory cannot control flow（禁返 next_action/transition/state_change） | `execution_graph.md:156`、`contraction.md:411`、`mvp_execution_design.md:144` | `5-1-memory-read-adapter.md:61-62`、AC6 `5-1-memory-read-adapter.md:18` | 一致 |
| 依赖方向 runtime -> context -> storage | `mvp_execution_design.md:606`、`616`（agents 不得 import storage/tools/runtime） | `5-1-memory-read-adapter.md:75`、`107` | 一致 |
| EPIC 5 排除复杂 RAG 平台 | `epics_v2-1.md:140`（out: 复杂 RAG 平台） | `5-1-memory-read-adapter.md:76`「不得实现复杂 RAG 平台」 | 一致 |
| Memory 接口签名（read_for_context/read_state/read_events） | `mvp_execution_design.md:148-150` | `5-1-memory-read-adapter.md:41-43` Task 4.1-4.3 | 一致 |
| read_state 可调用方 = Runtime、CLI renderer，只读快照 | `mvp_execution_design.md:164` | `5-1-memory-read-adapter.md:75`「只被 Runtime/ContextPackBuilder 调用」 | 一致（注：见 P1-A 关于只读语义张力） |
| state.json 唯一写入方 = Runtime（从事件重建） | `mvp_execution_design.md:627` | `5-1-memory-read-adapter.md:74`「不得写入任何文件」 | 一致（但见 P1-A：委托 rebuild_state 会触发 state.json 写） |

未发现控制边界与 FA-INV-01~10 的冲突。唯一需 dev 期消解的是 P1-A 的「read_state 委托 vs 只读」实现张力（属实现路径选择，非边界违反）。

## Ledger Findings（台账命中）

| Issue ID | 归属 | 状态 | 触发时机 | 阻断规则 | 对 5-1 开工影响 | 本预检处置 |
| --- | --- | --- | --- | --- | --- | --- |
| `PHASE-ISSUE-003` | `5-1-memory-read-adapter` | `OPEN` | `5-1 preflight、dev` | preflight 未处理不得进入 dev | ProductDecision，无产品确认 → 上限 CONDITIONAL_GO | 已处理（见 PD-D）：实测 SourceRef 为 5 字段，本 Story 不扩展，理由记录；台账状态待产品/架构签字后推进 RESOLVED |
| `PHASE-ISSUE-025` | `2-1`→TRANSFERRED 至 `5-1`/EPIC 3 | `TRANSFERRED` | `5-1 preflight、dev` | 不阻断 Phase 2 入口；集成前未处理为设计气味 | P2，可 CONDITIONAL_GO，须写入执行计划 | 已处理（见 P2-B/P2-C）：写入 Required During Dev |
| `PHASE-ISSUE-001` | `PROCESS-GATE-ALL` | `OPEN` | 每个 Story done registration | done registration 证据标准门禁 | 不阻断 dev（只阻断 done 登记标准） | DEFERRED_NON_BLOCKING；本 Story 推进到 review/done 时再引用证据标准 |

其余 `PHASE-ISSUE-002`/`004`/`005`/`006`/`007`/`008`/`009`/`010-016`/`017`/`018`/`019`/`020`/`021`/`022`/`023`/`024` 归属非 `5-1`，见 Out of Scope。

## In Scope Issues（本 Story 范围内需 dev 处理）

1. **P1-A**：`read_state` 委托 `rebuild_state` 会写 `state.json`，与 AC1「不改变磁盘上任何文件」字面冲突（`workspace_store.py:38-45` vs `5-1-memory-read-adapter.md:13`）。dev 期必须二选一并记录决策。
2. **P2-B**：`source_refs` 非空策略校验（`PHASE-ISSUE-025` 子项 b）须在本 Story 落地。
3. **P2-C**：顶层未知字段拒绝（`PHASE-ISSUE-025` 子项 a）——本 Story 不改 `event_validation.py`，但在 `MemorySlice`/`SourceRef` 构建侧保持契约并标注缺口归属。
4. **ContextPlan/MemorySlice 无契约 schema**：实测 `superinterviewer/contracts/` 下无 `context_plan.schema.json`/`memory_slice.schema.json`（Grep 实测 `common_types.schema.json` 无 `ContextPlan`/`MemorySlice` 命中）。Story Task 2.1（`5-1-memory-read-adapter.md:32`）已显式给出回退路径（按 `contraction.md:367-377` 自定义最小字段集并在 Dev Agent Record 标注待回收对齐）。不阻塞，但 dev 须严格执行该回退并记录。
5. **PD-D**：`PHASE-ISSUE-003` 产品确认缺失，本预检已给架构理由但无产品签字。

## Out of Scope Issues（非本 Story 归属，不阻断 5-1 开工）

- `PHASE-ISSUE-001`（PROCESS-GATE-ALL，done 登记证据标准）——只在未来 `5-1` done registration 时检查。
- `PHASE-ISSUE-002`（1-2，RESOLVED）、`004`（2-1，RESOLVED）、`005`（1-4，RESOLVED）、`006`（1-1，RESOLVED）、`008`（1-3，RESOLVED）、`017`（1-3，RESOLVED）。
- `PHASE-ISSUE-007`/`019`（7-1）、`009`（4-1）、`010-016`（6-3~6-9）、`018`（3-5）、`020`（0-1 fixture）、`021`/`022`/`023`/`024`（1-3/1-4/2-1/2-2 Wave 收尾与集成）——均非 5-1 归属，且台账明确「不阻断 Phase 2 入口」。
- `PHASE-ISSUE-024` 子项 (c)/(e)（commit+rebuild 真实重建一致性集成测试、唯一入口静态扫描扩展）——归属 EPIC 3/1-5/2-1/2-2 集成时序，不在 5-1 控制边界内。

## Required During Dev（必须写入本 Story 执行计划）

1. **P1-A 决策**：dev 开工首日在执行计划中二选一——(a) `read_state` 委托 `state_rebuilder.rebuild_session_state` + `read_events_for_session`，绕开 `state.json` 写入（推荐，严格满足 AC1）；或 (b) 在 Story 正文/AC1 显式收窄「不改变磁盘」语义并取得 review 确认。无论哪种，须在 Dev Agent Record 记录决策与理由。
2. **P2-B**：`MemorySlice.facts` 构建时，对每条事实校验 `source_refs` 非空（对齐 AC5 `5-1-memory-read-adapter.md:17` 与 `contraction.md:396`「可追溯」规则），并补单测。
3. **P2-C**：`MemorySlice`/`SourceRef` 输出结构保持 `additionalProperties:false` 契约；`event_validation.py` 顶层字段拒绝缺口不在本 Story 修复，在 Dev Agent Record 标注仍由 `PHASE-ISSUE-025` 跟踪。
4. **ContextPlan/MemorySlice 自定义**：严格按 `contraction.md:367-377`（ContextPlan）与 `contraction.md:400-411`（MemorySlice）定义最小字段集；`SourceRef` 必须复用 `common_types.schema.json:31-40` 既有 5 字段定义，**不得**自行定义第二套不一致结构（`5-1-memory-read-adapter.md:69`）。
5. **PD-D**：Dev Agent Record 引用本预检作为 `PHASE-ISSUE-003` preflight 处理证据；review 阶段争取产品/架构签字以推进台账 RESOLVED。
6. **fake/stub/real 策略**：本 Story 为 real 实现，构建在 2-1/2-2 real 存储之上；测试用 `tempfile.TemporaryDirectory()` + 真实 `append_event` 写入 fixture + fake `ContextPlan`（`5-1-memory-read-adapter.md:86-89`）。不得引入 `pydantic`/`jsonschema` 等新依赖（`5-1-memory-read-adapter.md:102`）。
7. **禁止字段扫描测试**：必须实现 AC6 的递归键扫描单测，断言输出不含 `next_action`/`transition`/`state_change`（`5-1-memory-read-adapter.md:100`）。

## Files Read（实际读取文件）

- `_bmad-output/implementation-artifacts/stories/5-1-memory-read-adapter.md`
- `_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md`
- `_bmad-output/implementation-artifacts/stories/story-index.md`
- `_bmad-output/implementation-artifacts/sprint-status.yaml`
- `_bmad-output/implementation-artifacts/stories/2-1-event-store-append.md`
- `_bmad-output/implementation-artifacts/stories/2-2-event-store-replay-rebuild.md`
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md`（240-276 行）
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md`（140-168、602-631 行）
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md`（360-419 行）
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md`（148-162 行）
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md`（132-163 行）
- `superinterviewer/storage/workspace_store.py`
- `superinterviewer/storage/session_store.py`
- `superinterviewer/contracts/common_types.schema.json`（31-75 行）

Glob/Grep 实测（未整文件读入）：
- `superinterviewer/storage/*.py`（5 文件存在）
- `superinterviewer/contracts/**/*`（schema/fixture 列表）
- `_bmad-output/implementation-artifacts/audits/status/2-*-done-registration-*.md`（2 份存在）
- `superinterviewer/contracts/common_types.schema.json` 中 `ContextPlan`/`MemorySlice` 命中：无（确认无契约 schema）

## Evidence（关键证据汇总，file_path:line_number）

- 目标 Story 状态：`_bmad-output/implementation-artifacts/stories/5-1-memory-read-adapter.md:3`
- sprint-status：`_bmad-output/implementation-artifacts/sprint-status.yaml:68`
- 依赖前置声明：`_bmad-output/implementation-artifacts/stories/5-1-memory-read-adapter.md:80-82`（依赖 2-1/2-2）
- 2-1 done：`_bmad-output/implementation-artifacts/stories/2-1-event-store-append.md:7`；产物 `superinterviewer/storage/session_store.py:31`（`append_event`）、`:59`（`read_events_for_session`）、`:19`（`SessionNotFoundError`）
- 2-2 done：`_bmad-output/implementation-artifacts/stories/2-2-event-store-replay-rebuild.md:7`；产物 `superinterviewer/storage/workspace_store.py:38`（`rebuild_state`）、`:39`（`rebuild_session_state`+`read_events_for_session` 组合）、`:41-44`（`state.json` 写入，P1-A 证据）
- FA-INV-06：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:256`
- FA-INV-09：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:259`
- Memory 接口签名：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md:148-150`
- read_state 只读语义：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md:164`
- 依赖方向：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md:606`、`:616`
- Memory cannot control flow：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md:156`
- ContextPlan 定义：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md:367-377`
- MemorySlice 定义：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md:400-411`
- EPIC 5 排除复杂 RAG：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md:140`
- SourceRef 契约（5 字段）：`superinterviewer/contracts/common_types.schema.json:31-40`
- 台账 `PHASE-ISSUE-003`：`_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:28`
- 台账 `PHASE-ISSUE-025`：`_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:50`
- 台账 `PHASE-ISSUE-001`：`_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:26`
- 2-1 done-registration：`_bmad-output/implementation-artifacts/audits/status/2-1-event-store-append-done-registration-20260704-0241.md`
- 2-2 done-registration：`_bmad-output/implementation-artifacts/audits/status/2-2-event-store-replay-rebuild-done-registration-20260704-1337.md`

## Execution Advice

**允许进入 `bmad-dev-story`，但为 CONDITIONAL_GO，必须先满足以下前置（写入执行计划）：**

1. dev 开工首日解决 P1-A（`read_state` 委托 vs AC1 只读冲突），在执行计划记录决策。
2. 执行计划纳入 P2-B（`source_refs` 非空校验）、P2-C（`MemorySlice`/`SourceRef` 契约 `additionalProperties:false`，`event_validation` 缺口归属标注）。
3. 执行计划纳入 ContextPlan/MemorySlice 自定义回退路径与「待回收对齐」标注。
4. Dev Agent Record 引用本预检作为 `PHASE-ISSUE-003`、`PHASE-ISSUE-025` 的 preflight 处理证据。

**因 Verdict 为 CONDITIONAL_GO（非 GO），不得在上述条件未纳入执行计划前开始实现编码；`PHASE-ISSUE-003` 的产品确认缺失是上限锁定 CONDITIONAL_GO 的根因，review/done 阶段须推动产品/架构签字以解锁 GO。**
