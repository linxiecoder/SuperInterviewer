---
baseline_commit: ff2c55043a22ccad9d5dafa7212243cb8c28e65c
---

# Story 2-1: EventStore append-only 事件追加

Status: done

## Story

作为 Runtime（运行时）的存储实现方（SessionStore/WorkspaceStore 内部机制），
我想要提供一个只追加（append-only）的 `events.jsonl` 事件写入能力，并对每条待写入的 `DomainEvent` 做严格的结构与顺序校验，
以便 `events.jsonl` 能够安全地充当整个会话的唯一事实源（single source of truth），任何非法或重复的事件都会在写入前被拒绝，绝不破坏已有事件历史。

## Acceptance Criteria（验收标准）

1. **只追加不覆盖**：对已存在 `events.jsonl` 的会话追加一条合法 `DomainEvent` 后，文件只新增一行，此前所有行的内容与顺序保持字节级不变。
2. **event_id 全局唯一**：尝试追加一个 `event_id` 与文件中已存在事件相同的事件时，写入被拒绝并抛出明确异常，文件内容不变。
3. **sequence 严格递增且不连续时拒绝**：尝试追加 `sequence` 不等于「当前会话最后一条事件 `sequence` + 1」的事件时（包括跳号、重复号、回退号），写入被拒绝，文件内容不变。
4. **event_type 必须来自允许枚举**：尝试追加 `event_type` 不在 16 种允许枚举（`resume_registered`、`job_registered`、`session_created`、`coverage_plan_generated`、`question_created`、`answer_submitted`、`feedback_generated`、`conflict_detected`、`conflict_resolved`、`next_actions_generated`、`session_ended`、`report_generated`、`story_candidate_added`、`story_card_upserted`、`story_card_confirmed`、`runtime_error_recorded`）之内的事件时，写入被拒绝。
5. **payload 必须匹配对应 event_type 的 payload 结构**：至少针对 3 种不同 event_type（例如 `session_created`、`answer_submitted`、`report_generated`）验证：当 payload 缺少必需字段或字段类型错误时，写入被拒绝。
6. **`report_generated` 幂等拒绝重复**：对同一 `session_id`，若历史事件中已存在一条 `report_generated`（即 `state.json` 逻辑上 `report.generated_event_id` 非空，或等价地历史事件流中已出现过 `report_generated`），再次追加 `report_generated` 事件时必须被拒绝，不产生第二条 `report_generated` 记录。
7. **必需字段完整性**：缺少 `schema_version`、`event_id`、`event_type`、`aggregate_type`、`aggregate_id`、`session_id`、`sequence`、`occurred_at`、`actor` 任一必需字段的事件写入被拒绝。
8. **写入成功路径**：给定一组合法且顺序正确的事件（`session_created` sequence=1 -> `answer_submitted` sequence=2 -> `feedback_generated` sequence=3），三次追加全部成功，且 `events.jsonl` 恰好包含 3 行，每行是一个独立可解析的 JSON 对象。
9. **拒绝写入不产生副作用**：任何一次校验失败的追加尝试，都不能在磁盘上留下部分写入（no partial write）、不能改变文件行数、不能改变已有内容。
10. **不做流程决策**：`append_event` 本身不返回、不计算、不推断任何 `next_action`、`transition`、`state_change`；它只做结构校验和落盘，校验失败即抛异常，由上层（Runtime，本 Story 范围外）决定后续处理。

## Tasks / Subtasks

- [x] Task 1：定义事件校验器（AC: 2,3,4,5,6,7）
  - [x] 1.1 实现 `event_type` 枚举校验（16 种允许值，来源见 References）
  - [x] 1.2 实现必需字段完整性校验（`schema_version`、`event_id`、`event_type`、`aggregate_type`、`aggregate_id`、`session_id`、`sequence`、`occurred_at`、`actor`、`payload`）
  - [x] 1.3 实现针对至少 `session_created`、`answer_submitted`、`report_generated`、`coverage_plan_generated` 的 payload 最小字段校验（可用简化的字段存在性 + 类型检查，不需要完整 JSON Schema 引擎）
  - [x] 1.4 实现 `event_id` 唯一性校验（读取当前会话已有事件的 `event_id` 集合做比对）
  - [x] 1.5 实现 `sequence` 严格递增校验（当前会话最后一条事件 `sequence` + 1）
  - [x] 1.6 实现 `report_generated` 幂等校验（扫描当前会话事件流，若已存在 `report_generated` 则拒绝）
- [x] Task 2：实现 append-only 写入机制（AC: 1,8,9）
  - [x] 2.1 实现按 `session_id` 定位 `events.jsonl` 路径（建议 `<workspace_root>/sessions/<session_id>/events.jsonl`，若上游契约 Story 0-2/0-3 已定义具体路径约定，以其为准；若尚未定义，自行选择一个清晰、可测试的路径结构并在 Dev Notes 中记录选择）
  - [x] 2.2 校验全部通过后，以追加模式（`"a"`，非 `"w"`）写入一行 JSON（`json.dumps(event, ensure_ascii=False)` + `\n`）
  - [x] 2.3 确保任一校验失败时不打开写文件、不截断、不清空
  - [x] 2.4 提供读取当前会话已有事件列表的内部辅助函数（供唯一性/顺序/幂等校验复用，同时也是 `read_events` 未来实现的基础，但本 Story 不需要对外暴露 `MemoryReadAdapter` 接口）
- [x] Task 3：暴露 `append_event` 接口（AC: 全部）
  - [x] 3.1 实现 `SessionStore.append_event(event: dict) -> None`（或等价函数），签名对齐 `WorkspaceStore.append_event(event: DomainEvent) -> None`
  - [x] 3.2 校验失败时抛出明确的自定义异常（例如 `InvalidDomainEventError`），异常信息包含失败原因分类（枚举非法/顺序错误/重复 ID/payload 不匹配/幂等冲突），不包含用户隐私内容
- [x] Task 4：编写单元测试（AC: 全部）
  - [x] 4.1 使用 `tempfile.TemporaryDirectory()` 创建隔离工作区
  - [x] 4.2 覆盖 AC1-AC10 的每一条为至少一个测试用例
  - [x] 4.3 验证失败路径下文件内容/行数不变（可通过写入前后对文件做哈希或行数比对）
- [x] Review Follow-ups（审计修复）
  - [x] P1-1：移除 `storage/` 对 `runtime.commit` / `runtime.state_guard` 的运行期依赖，新增 import 边界回归测试，确认 `WorkspaceStore` 导入不加载 Runtime 层模块。

## Dev Notes（开发说明）

### 实现边界（Control Boundary）

- 本 Story 属于 **MEMORY_LAYER（记忆层）**。只负责把 Runtime 已经决定要提交的事实（`DomainEvent`）持久化为 `events.jsonl` 的一行，不做、不推断、不返回任何流程决策。
- 不得实现、不得暴露任何返回 `next_action`、`transition`、`state_change` 的方法或字段。校验失败只能通过抛异常表达，不能返回"建议下一步"之类的结构。
- 本 Story 不实现 Runtime、CommandRouter、StateGuard、`commit_domain_event` 提交入口本身——那些属于 EPIC 1（E-01 Runtime Core Loop），本 Story 只提供底层存储原语，被 EPIC 1 调用。
- 不实现 `rebuild_state`（属于 Story 2-2）、不实现 `MemoryReadAdapter.read_for_context`（属于 Story 5-1）。

### 契约不变量（必须遵守）

- **FA-INV-06**：Memory Layer 只拥有 MEMORY（记忆），不拥有 FLOW（流程）。
- **FA-INV-09**：`events.jsonl` 是事实源，`state.json` 是可重建快照（本 Story 只涉及事实源写入，不涉及快照重建）。
- **"Memory cannot control flow"**（execution_graph.md FORBIDDEN DEPENDENCIES）：Memory API 不得返回 `next_action`、`transition`、`state_change` 或生命周期迁移建议。
- 写权限表（mvp_execution_design.md 第 3.3 节 622-630 行）：`events.jsonl` 唯一写入方是 Runtime（通过 `commit_domain_event`）。本 Story 实现的是 Runtime 调用的底层存储原语，不是允许任意调用方写入的公开入口；不要设计成可被 `agents/`、`tools/`、`cli/` 直接调用的 API。

### 可修改/新增的文件位置

- 建议新增：`superinterviewer/storage/session_store.py`（核心 append-only 写入与校验逻辑）
- 建议新增：`superinterviewer/storage/workspace_store.py`（对外暴露 `WorkspaceStore.append_event`，内部委托给 `session_store`；本 Story 只需实现 `append_event`，`rebuild_state` 留给 2-2 实现，可先放一个 `NotImplementedError` 占位或直接留空由 2-2 补全）
- 建议新增：事件枚举与最小 payload 校验规则可放在 `superinterviewer/contracts/domain_event.py`（若 0-2 Story 已产出该文件则复用，不要重复定义枚举）
- 项目当前仅有根目录 `main.py`（1 行）和 `requirements.txt`（仅 `openai-agents>=0.17.7`），尚无 `superinterviewer/` 包结构，本 Story 可能是第一个创建该目录树的 Story——注意与 0-2/0-3 Story（如已落地）对齐文件位置，避免重复定义 schema。

### 不得越过的控制边界

- 不得实现任何 flow decision（流程决策）逻辑。
- 不得返回或计算 `next_action`、`transition`、`state_change`。
- 不得让 `agents/`、`tools/`、`cli/` 直接 import 本模块并调用写入方法（架构要求这些写入只能经 Runtime 的 `commit_domain_event`，本 Story 之外）。
- 不得引入数据库、远程存储或消息队列；MVP 阶段只用本地文件系统。

### 依赖前置（严格顺序链）

- 依赖 **0-2-domain-event-schema**：需要该 Story 产出的 `DomainEvent` 字段定义、15 种事件枚举、以及各 `event_type` 对应的 payload 最小 schema。若该 Story 尚未落地实现代码，本 Story 的开发者需要自行从 `mvp_execution_design.md` 第 2.2 节（191-248 行）和 `contraction.md` 第 1.2 节（28-70 行）重新提取这些定义，并在实现时预留好后续与 0-2 契约模块对齐、去重的空间（不要把 schema 定义散落成两份不一致的版本）。
- 依赖 **0-3-session-state-schema**：本 Story 不直接重建 `state.json`（那是 2-2 的范围），但 `report_generated` 幂等校验需要理解 `state.json` 中 `report.generated_event_id` 语义（见 mvp_execution_design.md 第 2.3 节 250-302 行），因此校验逻辑应基于**扫描事件流**（而非读取 state.json）来判断是否已存在 `report_generated`，这样不产生对尚未实现的 `rebuild_state` 的依赖。

### fake/stub/real 策略

- 本 Story **不需要 real Runtime**，也不需要 mock 掉任何上游——`append_event` 本身就是要实现的真实（real）逻辑，不是 fake。
- 测试中使用 `tempfile.TemporaryDirectory()` 模拟工作区根目录，绝不写入项目仓库内的真实路径。
- 测试中手写 `DomainEvent` fixture（Python dict 字面量），覆盖合法事件和 9 类非法事件（缺字段/重复 ID/顺序错误/非法枚举/payload 不匹配/重复 report_generated 等）。
- 不需要 fake ReviewerAgent、fake PlannerAgent 等——这些与本 Story 无关。

### 测试方式

- 使用标准库 `unittest`。
- 每个测试方法用独立的 `tempfile.TemporaryDirectory()`，测试结束自动清理。
- 关键测试模式：
  1. 追加 1 条合法事件 -> 断言文件恰好 1 行且内容匹配。
  2. 连续追加 3 条合法事件（sequence 1,2,3）-> 断言文件恰好 3 行，行顺序与追加顺序一致。
  3. 对上一步基础上尝试追加非法事件（各类失败场景）-> 断言抛出预期异常类型/消息分类，且断言文件仍然是 3 行、内容与追加前完全一致（可用 `Path.read_text()` 前后比较）。
  4. `report_generated` 幂等：先追加 1 条 `report_generated`，再尝试追加第二条 -> 断言拒绝。
- **禁止引入新的第三方依赖**：一律使用标准库 `json`、`pathlib`、`tempfile`、`unittest`。不要引入 `pydantic`、`jsonschema` 等库做校验；用手写的字段/类型检查即可满足 AC。

### Project Structure Notes（项目结构说明）

- 当前仓库尚无 `superinterviewer/` 源码目录，只有根 `main.py` 和 `requirements.txt`（`openai-agents>=0.17.7`）。本 Story 很可能需要首次创建 `superinterviewer/storage/` 包（含 `__init__.py`）。
- 依赖方向必须遵守 `storage/` 不得 import `agents/` 或 `runtime/state_machine.py`（mvp_execution_design.md 第 616-618 行）。`storage/` 只能依赖 `contracts/`。
- 若发现 0-2/0-3 Story 已经创建了 `superinterviewer/contracts/` 下的 schema 定义文件，必须复用而不是重新定义一份事件枚举或 state 字段列表；若尚未创建，在 Dev Agent Record 中记录"临时内联定义，待 0-2/0-3 落地后需回收对齐"。

### References（来源引用）

- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md#3.4 Memory Architecture, 140-159行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md#5 最终不变量, 256行 FA-INV-06, 259行 FA-INV-09]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#1.4 Memory Interface, 142-168行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#2.2 DomainEvent schema, 191-248行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#2.3 state.json schema, 250-302行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#3.3 写权限, 622-630行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#1.2 DomainEvent schema, 28-70行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#1.3 SessionState schema, 72-108行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md#EPIC 2 Event Sourcing System, 43-70行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#L2 Event & Memory Layer, 34-42行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#FORBIDDEN DEPENDENCIES, 150-159行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/control-resolution-plan.md#5.3 Read Authority, 111-119行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/prd-rewritten-v2.1.md#FR-22 持久化完整会话内容, 339-349行]

## Dev Agent Record（开发代理记录）

### Conditional Preflight Triage

- Preflight Verdict：`CONDITIONAL_GO`
- P0：无
- P1：`P1-1` AC4/Task 1.1 枚举计数文案为“15 种”，实际契约为 16 种；分类 `IN_SCOPE_FOR_DEV`
- P2：`PHASE-ISSUE-004` 无效 `event_id` 拒绝证据缺口；分类 `IN_SCOPE_FOR_DEV`
- P2：`PHASE-ISSUE-001` `PROCESS-GATE-ALL` done-registration 证据标准门禁；分类 `DEFERRED_NON_BLOCKING`（当前 Story 只推进到 `review`，不登记 `done`）
- Blocking Classifications：无 `BLOCKED_PRODUCT_DECISION_REQUIRED`、无 `BLOCKED_SCOPE_EXPANSION_REQUIRED`、无 `BLOCKED_DEPENDENCY_APPROVAL_REQUIRED`

### Story Issue IDs

- `PHASE-ISSUE-004`
- `PHASE-ISSUE-001`

### Issue Handling Summary

- `P1-1`：已把 AC4 与 Task 1.1 的“15 种”修正为“16 种”；实现从 `superinterviewer/contracts/events.schema.json` 读取 16 值 `event_type.enum`，不重复定义枚举。
- `PHASE-ISSUE-004`：已由 `tests/test_event_store_append.py` 覆盖重复 `event_id`、空 `event_id`、失败路径文件不变；建议台账状态推进为 `RESOLVED_PENDING_REVIEW`，待 code-review 确认后写回台账。
- `PHASE-ISSUE-001`：本轮未执行 done registration；建议保持 `OPEN`，在后续 `review -> done` 登记报告中写明采用的 review/re-review 证据标准。

### Review Follow-up Fixes

- `P1-1`：已删除 `superinterviewer/storage/workspace_store.py` 对 `superinterviewer.runtime.commit` 的顶层导入，改用 storage 层本地 `DomainEventInput` / `SessionStateSnapshot` `Protocol` 描述所需结构，保持运行期依赖只落在 `storage/` 与 `contracts/` 方向。
- `P1-1`：已新增 `tests/test_event_store_append.py::EventStoreAppendTests.test_importing_workspace_store_does_not_load_runtime_modules`，用独立 Python 进程验证导入 `superinterviewer.storage.workspace_store` 不加载 `superinterviewer.runtime.commit` 或 `superinterviewer.runtime.state_guard`。
- P2：本次修复阶段仅登记审计报告列出的 10 个 P2 disposition；未处理 P2-1 至 P2-10，避免扩大到 integration、status-registration 或后续 Story 范围。

### Agent Model Used

GPT-5 Codex

### Debug Log References

- 2026-07-04 02:09：红灯测试 `python -m unittest tests.test_event_store_append -q` 失败于 `ModuleNotFoundError: No module named 'superinterviewer.storage'`，证明测试先于实现落地。
- 2026-07-04 02:09：实现 `SessionStore` / `WorkspaceStore` 后，聚焦测试通过：`Ran 10 tests ... OK`。
- 2026-07-04 02:09：全量回归通过：`python -m unittest discover -q`，`Ran 110 tests ... OK`。
- 2026-07-04 02:09：LSP diagnostics 对 `superinterviewer/storage/event_validation.py`、`session_store.py`、`workspace_store.py`、`__init__.py`、`tests/test_event_store_append.py` 均为 clean。
- 2026-07-04 02:09：`py_compile` 通过：`superinterviewer/storage/*.py` 与 `tests/test_event_store_append.py`。
- 2026-07-04 02:09：纯代码行数检查：`event_validation.py=245`、`session_store.py=61`、`workspace_store.py=38`、`__init__.py=9`、`tests/test_event_store_append.py=202`。
- 2026-07-04 02:30：红灯测试 `python -B -m unittest tests.test_event_store_append.EventStoreAppendTests.test_importing_workspace_store_does_not_load_runtime_modules -q` 失败于 `runtime modules loaded: superinterviewer.runtime.commit,superinterviewer.runtime.state_guard`，证明 P1-1 复现。
- 2026-07-04 02:30：移除 `workspace_store.py` 的 runtime 顶层导入后，聚焦测试通过：`python -B -m unittest tests.test_event_store_append -q`，`Ran 11 tests ... OK`。
- 2026-07-04 02:30：全量回归通过：`python -B -m unittest discover -q`，`Ran 111 tests ... OK`。
- 2026-07-04 02:30：审计要求 import 断言通过：`python -B -c "import sys; import superinterviewer.storage.workspace_store; print('runtime.commit' not in sys.modules); print('runtime.state_guard' not in sys.modules)"` 输出两行 `True`。
- 2026-07-04 02:30：`py_compile` 通过：`superinterviewer/storage/workspace_store.py` 与 `tests/test_event_store_append.py`。
- 2026-07-04 02:30：LSP diagnostics 对 `superinterviewer/storage/workspace_store.py`、`tests/test_event_store_append.py` 均为 clean。
- 2026-07-04 02:30：`check-no-excuse-rules.py` 对 `superinterviewer/storage/workspace_store.py` 与 `tests/test_event_store_append.py` 输出 `no violations in 2 file(s)`；纯代码行数检查：`workspace_store.py=60`、`tests/test_event_store_append.py=233`。

### Completion Notes List

- 新增 append-only EventStore 写入路径：`<workspace_root>/sessions/<session_id>/events.jsonl`。
- `SessionStore.append_event` 在写文件前完成结构、16 值枚举、payload 最小字段/类型、重复 `event_id`、连续 `sequence`、重复 `report_generated` 校验；失败时抛 `InvalidDomainEventError` 且不写文件。
- `WorkspaceStore.append_event` 对齐 `superinterviewer.runtime.commit.WorkspaceStore` Protocol，接受 Runtime `DomainEvent` 并委托 `SessionStore`；`rebuild_state` 明确留给 Story 2-2。
- 实现未返回、计算或推断 `next_action`、`transition`、`state_change`，保持 MEMORY_LAYER 不控流。
- 为避免 `session_store.py` 超过 250 纯代码行，已把校验逻辑拆到 `event_validation.py`；`event_validation.py` 当前 245 行，处于警戒区，后续新增规则时应继续拆分。
- 审计修复只处理 P1-1：`WorkspaceStore` 运行期不再导入 Runtime 层，`SessionStore` append-only 行为保持不变。
- 本轮未修 P2-1 至 P2-10；其中 P2-9/P2-10 留给 `status-registration-only`，P2-1/P2-2/P2-3 留给 integration 前，P2-4 至 P2-8 继续 defer。
- 状态登记：2026-07-04 02:41 已依据复审报告 `2-1-event-store-append-re-review-20260704-0234.md` 的 `PASS`、`Done Eligibility=YES`、`Allowed Status Transition=review -> done` 完成 `done` 注册；P2-9/P2-10 已在状态登记范围内处理，其余 P2 按 disposition 保留。

### File List

- `superinterviewer/storage/__init__.py`
- `superinterviewer/storage/event_validation.py`
- `superinterviewer/storage/session_store.py`
- `superinterviewer/storage/workspace_store.py`
- `tests/test_event_store_append.py`
- `_bmad-output/implementation-artifacts/stories/2-1-event-store-append.md`
- `_bmad-output/implementation-artifacts/sprint-status.yaml`
- `_bmad-output/implementation-artifacts/audits/fixes/2-1-event-store-append-fix-20260704-0230.md`

### Change Log

- 2026-07-04 02:09：实现 Story 2-1 EventStore append-only 写入、校验器、WorkspaceStore 适配层与 AC1-AC10 测试覆盖；Story 状态推进到 `review`。
- 2026-07-04 02:30：修复审计 P1-1，移除 `storage/` 对 Runtime 层的运行期依赖，新增 import 边界回归测试；Story 状态保持 `review`。
- 2026-07-04 02:41：执行 `status-registration-only`，将 Story 从 `review` 登记为 `done`，同步 sprint-status、story-index 与 PHASE-ISSUE-004 台账回写。
