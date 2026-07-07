# Story 2-1 EventStore append-only 事件追加 代码审计（Code Review）

> 范围：单 Story 代码审计，只读。本报告除自身外不修改任何文件（不修改实现、测试、Story 正文、sprint-status、story-index、台账）。
> 工作区：`D:\Code\SuperInterviewer`
> 目标 Story：`_bmad-output/implementation-artifacts/stories/2-1-event-store-append.md`
> 审计日期：2026-07-04 02:20（Asia/Shanghai）
> 审计基线文档：`epics_contract_binding.md`、`epics_v2-1.md`、`contraction.md`、本 Story File List 全部实现/测试文件、前置 Story（0-2/0-3/1-4）产物与审计/状态登记报告、`phase-issue-ledger.md`。
> 审计模式：`bmad-code-review` 只读审计，未启动 sub-agent（多代理规则要求用户明确授权；本次未授权并行代理）。

---

## Verdict：CHANGES_REQUESTED

## Done Eligibility：NO

## Done Blockers：`BLOCKED_P1_STORAGE_RUNTIME_DEPENDENCY`

---

## P0：必须阻塞 done 的问题

无。

## P1：必须修复后才能 done 的问题

### P1-1 `storage/` 违反依赖方向规则，导入 `runtime/commit.py` 并传递依赖 `runtime/state_guard.py`

- 问题：`superinterviewer/storage/workspace_store.py:6` 存在顶层导入 `from superinterviewer.runtime.commit import DomainEvent, SessionState`。该导入在运行期触发 `superinterviewer.runtime.commit` 加载，而 `commit.py:13` 又 `from superinterviewer.runtime.state_guard import StateDecision, StateGuard`，因此 `storage/workspace_store.py` 在运行期传递依赖 `runtime/state_guard.py`（即状态机/StateGuard 模块）。
- 违反的约束：
  - Story Dev Notes（Project Structure Notes）：`_bmad-output/implementation-artifacts/stories/2-1-event-store-append.md:106` 明确「依赖方向必须遵守 storage/ 不得 import agents/ 或 runtime/state_machine.py（mvp_execution_design.md 第 616-618 行）。storage/ 只能依赖 contracts/。」
  - 架构依赖图：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md:611` 给出 `storage -> contracts`（storage 只依赖 contracts）；`:618` 进一步「storage/ 不得 import agents/ 或 runtime/state_machine.py」。
  - `state_guard.py` 即 Story 1-1 的三态生命周期状态机（StateGuard），是 `runtime/state_machine.py` 的等价物；storage 传递导入它，违反规则本意。
- 影响回归与后续 Story：2-1 是首个 `storage/` Story，若以此奠基，`2-2-event-store-replay-rebuild`、`5-1-memory-read-adapter`（均位于 `storage/`，且 2-2/5-1 依赖 2-1）将沿袭 storage→runtime 依赖，使 Memory 层向上耦合 Control Plane，破坏 `final-architecture-v1.md:256` FA-INV-06 的层间隔离。
- 可避免性（关键）：同 Story 内 `SessionStore.append_event` 已使用 `EventInput = Mapping[str, JsonValue]`（`superinterviewer/storage/event_validation.py:15`、`superinterviewer/storage/session_store.py:21`）做签名，完全不导入 runtime；1-1/1-4 亦采用「本地重定义类型」模式（1-4 审计 P2-5 `fix-before-integration` 已确认该模式合规）。`workspace_store.py` 同样可：
  1. 把 `append_event` 签名改为 `EventInput`/`Mapping[str, JsonValue]`（与 `SessionStore` 一致），或
  2. 在 `storage/` 本地定义最小 `DomainEvent` Protocol/TypeAlias（与 1-1/1-4 模式一致），`rebuild_state` 返回值用本地 Protocol 或 `typing.Protocol`，或
  3. 在 `if TYPE_CHECKING:` 下挂导入（仅类型检查可见，运行期无依赖），且仍建议配合本地 Protocol 以避免静态层间耦合。
  任一方案均能把 `workspace_store.py` 的运行期依赖收回到 `storage/` 与 `contracts/` 内，无需跨 Story 修改 0-2/1-4 产物。
- 证据：
  - `superinterviewer/storage/workspace_store.py:6`（顶层 runtime 导入）
  - `superinterviewer/runtime/commit.py:13`（commit 传递导入 state_guard）
  - `superinterviewer/storage/session_store.py:21`（同 Story 内 SessionStore 已用 `EventInput`，证明可避免）
  - `superinterviewer/storage/event_validation.py:15`（`EventInput` 定义）
  - `_bmad-output/implementation-artifacts/stories/2-1-event-store-append.md:106`（Story 约束）
  - `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md:611`（依赖图 storage -> contracts）
  - `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md:618`（storage 不得 import runtime/state_machine.py）
- 结论：必须修复后才能 done。修复属本 Story 文件范围内的最小改动，不要求跨 Story 变更。

---

## P2：可后续处理但需记录的问题

| # | 问题 | 证据 | 分类 |
| --- | --- | --- | --- |
| P2-1 | `validate_event_shape` 未强制 `additionalProperties: false`：`events.schema.json:139` 顶层声明 `additionalProperties: false`，但 `event_validation.py:107-133` 只检查必需字段存在性与类型，不拒绝额外/未知顶层字段。events.jsonl 因此可能持久化 schema 非法的事件记录，削弱「events.jsonl 是唯一事实源」的完整性。无 2-1 AC 显式要求拒绝额外字段，故非 AC 违反，但属契约执行缺口。 | `superinterviewer/storage/event_validation.py:107-133`；`superinterviewer/contracts/events.schema.json:139` | `fix-before-integration` |
| P2-2 | `x-source-refs-policy` 非空策略未执行：`events.schema.json:15-38` 声明 `required_non_empty_for` 覆盖 13 种事件类型，但 `event_validation.py:124` 仅校验 `source_refs` 是 list，不校验对应事件类型下非空。无 2-1 AC 显式要求，非 AC 违反；但 5-1 `MemoryReadAdapter` 将消费 `source_refs`，该策略缺口会影响 Memory 读路径证据完整性。 | `superinterviewer/storage/event_validation.py:124`；`superinterviewer/contracts/events.schema.json:20-33` | `fix-before-integration` |
| P2-3 | `WorkspaceStore._runtime_event_record` 在 storage 层伪造领域字段：`occurred_at = datetime.now(UTC)`（运行期非确定）、`causation_id = event_id`（自因果）、`correlation_id = event_id`、`actor` 硬编码 `{"type":"runtime","id":"runtime_core"}`、`aggregate_type="session"`、`privacy_class="private"`、`audit_summary` 静态串。这些属领域事实，语义上应由 Runtime/EPIC 3 的 (draft, review)→DomainEvent 适配器产出（1-4 审计 P2-2 已把该映射延后至 EPIC 3）。不违反 2-1 AC10（无 next_action/transition/state_change），且伪造结果经 `SessionStore` 校验为 schema 合法（测试 `tests/test_event_store_append.py:245-263` 通过即证），但「storage 拥有 occurred_at/actor」是设计气味，且 `datetime.now()` 非确定性影响 2-2 replay 的可断言性。 | `superinterviewer/storage/workspace_store.py:22-39`；`_bmad-output/implementation-artifacts/audits/code-review/1-4-commit-domain-event-review-20260704-0046.md:34`（P2-2 延后映射） | `fix-before-integration` |
| P2-4 | AC7 必需字段缺失的测试证据非穷尽：实现 `event_validation.py:107-110` 通过 `REQUIRED_FIELDS`（schema 15 字段）统一缺失检查，行为正确；但测试 `tests/test_event_store_append.py:216-232` 仅显式覆盖 9 个 AC7 必需字段中的 2 个（`schema_version` 缺失、`event_id` 空串），未逐一覆盖 `event_type`/`aggregate_type`/`aggregate_id`/`session_id`/`sequence`/`occurred_at`/`actor` 缺失。实现为统一循环，2 个代表样例可证明行为，但 AC 测试证据非穷尽。 | `superinterviewer/storage/event_validation.py:107-110`；`tests/test_event_store_append.py:216-232` | `defer` |
| P2-5 | `event_validation.py` 245 纯代码行，处警戒区（Dev Notes 自记 `2-1-event-store-append.md:166`）。后续新增校验规则时应继续拆分。 | `superinterviewer/storage/event_validation.py:1-318`；`_bmad-output/implementation-artifacts/stories/2-1-event-store-append.md:166` | `defer` |
| P2-6 | `_read_events` 每次追加都全量读取并解析 `events.jsonl`（`session_store.py:35-64`），单会话长流时为 O(n) 每次、O(n²) 累计。MVP 本地文件系统可接受。 | `superinterviewer/storage/session_store.py:35-64` | `defer` |
| P2-7 | `PAYLOAD_FIELD_KINDS`（类型检查）仅覆盖 4 种事件类型（`session_created`/`answer_submitted`/`coverage_plan_generated`/`report_generated`），其余 12 种仅做字段存在性检查（`event_validation.py:80-104,195-213`）。AC5 只要求「至少 3 种」，4 种满足 AC5；非 AC 违反。 | `superinterviewer/storage/event_validation.py:80-104`；`tests/test_event_store_append.py:179-200` | `defer` |
| P2-8 | 写入非事务（write-to-temp-then-rename）：`session_store.py:29-30` 以 `"a"` 模式单次 `handle.write(line)`。AC9 由「校验全部通过后才 open、单次 write」结构性满足，且测试以 `before==after` 验证；但磁盘满/进程崩溃中途可能留下半行。MVP 本地 FS 可接受。 | `superinterviewer/storage/session_store.py:22-30`；`tests/test_event_store_append.py:136-232` | `defer` |
| P2-9 | `story-index.md` 状态快照滞后：表格将 `2-1-event-store-append` 标为 `ready-for-dev`（`story-index.md:42`），与 Story 正文（`review`，`2-1-event-store-append.md:7`）和 `sprint-status.yaml`（`review`，`sprint-status.yaml:47`）不一致。Story 正文与 sprint-status 已一致，属纯索引快照滞后（生成于 2026-07-02，先于 dev），不影响真实执行门禁。 | `_bmad-output/implementation-artifacts/stories/story-index.md:42`；`_bmad-output/implementation-artifacts/stories/2-1-event-store-append.md:7`；`_bmad-output/implementation-artifacts/sprint-status.yaml:47` | `fix-during-status-registration` |
| P2-10 | 台账回写未完成（PHASE-ISSUE-004）：归属 `2-1-event-store-append` 的 PHASE-ISSUE-004 触发时机含 `review`（`phase-issue-ledger.md:29`），Dev Agent Record 已声称 `RESOLVED_PENDING_REVIEW` 并给出测试证据（`2-1-event-store-append.md:144`），但 `phase-issue-ledger.md:29` 中该 Issue `状态` 仍为 `OPEN`、`完成证据` 仍为「待补」。台账 §1/§5 规定归属问题处理后必须把完成证据写回台账；属状态登记阶段动作。 | `_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:29`；`_bmad-output/implementation-artifacts/stories/2-1-event-store-append.md:144` | `fix-during-status-registration` |

## P2 Disposition

- P2-1 → `fix-before-integration`：`additionalProperties: false` 未执行，破坏 events.jsonl 事实源完整性；2-2 replay / 5-1 memory read 落地时补顶层额外字段拒绝。不阻塞当前 done（无 AC 要求）。
- P2-2 → `fix-before-integration`：`x-source-refs-policy` 非空策略未执行；5-1 落地 `MemoryReadAdapter` 时补对应事件类型 `source_refs` 非空校验。不阻塞当前 done。
- P2-3 → `fix-before-integration`：`_runtime_event_record` 伪造 occurred_at/actor/causation_id/correlation_id 属 EPIC 3 (draft, review)→DomainEvent 映射范围（1-4 P2-2 延后）；EPIC 3/1-5 集成时把富化逻辑上移至 Runtime，`WorkspaceStore` 收薄为透传。不阻塞当前 done。
- P2-4 → `defer`：AC7 必需字段缺失测试仅覆盖 2/9，实现为统一循环、行为正确，2 个代表样例已证明；后续可补其余 7 字段缺失样例。不阻塞 done。
- P2-5 → `defer`：`event_validation.py` 245 行处警戒区，Dev Notes 已记，后续规则拆分。不阻塞 done。
- P2-6 → `defer`：每次 append 全量读解析，MVP 可接受。不阻塞 done。
- P2-7 → `defer`：payload 类型检查覆盖 4 种满足 AC5「至少 3 种」；其余 12 种仅存在性检查，非 AC 违反。不阻塞 done。
- P2-8 → `defer`：非事务写入，AC9 由结构满足，MVP 本地 FS 可接受。不阻塞 done。
- P2-9 → `fix-during-status-registration`：`story-index.md` 仅快照滞后，Story 正文（`review`）与 `sprint-status.yaml`（`review`）已一致，不影响真实执行门禁。不阻塞当前 Done Eligibility。
- P2-10 → `fix-during-status-registration`：PHASE-ISSUE-004 台账回写是状态登记阶段动作；本审计已确认实质处理完毕且证据充分（见 Ledger Issue Review），不阻塞当前 Done Eligibility。

未分类 P2：无。全部 P2 已归入五类之一。

---

## AC Trace Matrix

| AC | 代码证据 | 测试证据 | 结论 |
| --- | --- | --- | --- |
| AC1 只追加不覆盖，字节级不变 | `superinterviewer/storage/session_store.py:29-30`（`"a"` 模式 + `newline=""`，校验全过后才 open） | `tests/test_event_store_append.py:100-116`（`after.startswith(before)` 字节级 + 行数 2） | 通过 |
| AC2 event_id 全局唯一 | `superinterviewer/storage/event_validation.py:137-140`（`DUPLICATE_EVENT_ID` 扫描） | `tests/test_event_store_append.py:136-148`（重复 `event_id` 拒绝 + `before==after`） | 通过 |
| AC3 sequence 严格递增不连续拒绝 | `superinterviewer/storage/event_validation.py:142-144`（`expected_sequence = last_sequence + 1`） | `tests/test_event_store_append.py:150-164`（gap=4/repeat=2/rewind=1 三态拒绝 + 文件不变） | 通过 |
| AC4 event_type 必须来自 16 种允许枚举 | `superinterviewer/storage/event_validation.py:127-129`（`event_type not in EVENT_TYPES`）；`EVENT_TYPES` 从 `events.schema.json:167-184` enum 加载（16 值） | `tests/test_event_store_append.py:166-177`（`question_deleted` 拒绝 + 文件不存在） | 通过（AC4/Task 1.1 文案「16 种」已与契约一致，P1-1 已修，见 Dev Agent Record `2-1-event-store-append.md:143`） |
| AC5 payload 匹配 ≥3 种 event_type | `superinterviewer/storage/event_validation.py:195-213`（`_validate_payload` + `PAYLOAD_FIELD_KINDS` 覆盖 4 种） | `tests/test_event_store_append.py:179-200`（4 种 event_type 缺字段/错类型拒绝） | 通过 |
| AC6 report_generated 幂等 | `superinterviewer/storage/event_validation.py:146-153`（扫描事件流 `report_generated`） | `tests/test_event_store_append.py:202-214`（第二条 `report_generated` 拒绝 + 文件不变） | 通过（基于扫描事件流，不依赖 state.json，符合 Dev Notes `2-1-event-store-append.md:83`） |
| AC7 必需字段完整性 | `superinterviewer/storage/event_validation.py:107-110`（`REQUIRED_FIELDS` 15 字段统一缺失检查，源自 `events.schema.json:140-156`） | `tests/test_event_store_append.py:216-232`（`schema_version` 缺失、`event_id` 空串拒绝 + 文件不变） | 通过（行为正确；测试仅覆盖 2/9 字段，见 P2-4） |
| AC8 写入成功路径 3 事件 | `superinterviewer/storage/session_store.py:21-30`（追加 + `mkdir` + `json.dumps` 紧凑单行） | `tests/test_event_store_append.py:118-134`（3 次追加 → 3 行可解析 JSON + 顺序一致） | 通过 |
| AC9 拒绝不产生副作用 | `superinterviewer/storage/session_store.py:22-30`（校验在 `path.open` 之前，失败不 open/不截断） | `tests/test_event_store_append.py:136-232`（各失败路径 `before==after` / 文件不存在） | 通过 |
| AC10 不做流程决策 | `superinterviewer/storage/session_store.py:21`（`append_event` 返回 `None`，无 next_action/transition/state_change） | `tests/test_event_store_append.py:234-243`（返回值 `is None`） | 通过 |

---

## Boundary Check（FA-INV-01 ~ FA-INV-10）

| 不变量 | 核对 | 证据 | 结论 |
| --- | --- | --- | --- |
| FA-INV-01 Runtime 唯一 CONTROL_PLANE | `SessionStore.append_event` 不做流程决策，仅校验+落盘；不调用 Agent/Tool/CLI | `superinterviewer/storage/session_store.py:21-30` | ✅（注：P1-1 storage→runtime 依赖不改变 storage 所有权，但层间耦合见 P1-1） |
| FA-INV-02 Runtime 唯一 STATE OWNER | storage 只写 `events.jsonl`，不写/不重建 `state.json`（`rebuild_state` 留给 2-2） | `superinterviewer/storage/workspace_store.py:18-19`；`session_store.py:32-33` | ✅ |
| FA-INV-03 Runtime 唯一 FLOW OWNER | `append_event` 不计算 next_action/transition/state_change | `superinterviewer/storage/session_store.py:21-30`；`event_validation.py:107-153` | ✅ |
| FA-INV-04 Agent 只拥有 EXECUTION | 本 Story 无 agents/ 涉及；File List 无 agents 文件 | `_bmad-output/implementation-artifacts/stories/2-1-event-store-append.md:170-176` | ✅ |
| FA-INV-05 Tool Router 只拥有 TOOL ACCESS | 本 Story 无 tools/ 涉及；`tools/` 不得直接调用 `append_event`（架构 `mvp_execution_design.md:617`） | File List 无 tools 文件 | ✅ |
| FA-INV-06 Memory 只拥有 MEMORY | 未实现 `MemoryReadAdapter`/read model；只实现 append 原语 | `superinterviewer/storage/session_store.py:17-64`；`workspace_store.py:11-19` | ✅（P2-3 WorkspaceStore 富化 occurred_at/actor 是设计气味，不改变所有权） |
| FA-INV-07 Policy 由 Runtime 强制 | storage 只做结构校验，不强制 Policy；Policy 由 Runtime `commit_domain_event` 入口把关 | `superinterviewer/storage/session_store.py:21-30` | ✅ |
| FA-INV-08 框架输出先降级再经 Runtime 决策 | 本 Story 不接入框架/AgentHarness | File List 无 runtime/agents harness | ✅ |
| FA-INV-09 events.jsonl 事实源，state.json 快照 | storage 只写 `events.jsonl` 一行；不写 `state.json` | `superinterviewer/storage/session_store.py:29-30,32-33` | ✅ |
| FA-INV-10 fact_conflict 正交阻塞 | storage 不判定阻塞（属 1-1） | `superinterviewer/storage/event_validation.py:107-153` 无 blocking 判定 | ✅ |

控制边界（FA-INV-01~10）全部通过。**但 Story 自身依赖方向约束（Dev Notes `2-1-event-store-append.md:106` 与 `mvp_execution_design.md:611,618`）被 P1-1 违反**，属 FA-INV 之外的层间规则违例，单列 P1-1 阻塞 done。

---

## Test Evidence

测试命令与结果（工作区 `D:\Code\SuperInterviewer`，Python 标准库 `unittest`，无第三方依赖）：

- 红灯（Dev Agent Record 记录）：`python -m unittest tests.test_event_store_append` 首次失败——`ModuleNotFoundError: No module named 'superinterviewer.storage'`（实现前）。
  - Evidence：`_bmad-output/implementation-artifacts/stories/2-1-event-store-append.md:153`
- 绿灯（Dev Agent Record）：`python -m unittest tests.test_event_store_append -q` → `Ran 10 tests ... OK`。
  - Evidence：`_bmad-output/implementation-artifacts/stories/2-1-event-store-append.md:154`
- 本审计复跑（聚焦）：`python -B -m unittest tests.test_event_store_append -q` → `Ran 10 tests in 0.044s` `OK`（10 tests：AC1 字节级追加 / AC8 三事件 / AC2 重复 ID / AC3 序号 gap/repeat/rewind / AC4 非法枚举 / AC5 payload 缺字段错类型 / AC6 report 幂等 / AC7 缺字段空 ID / AC10 返回 None / WorkspaceStore 接受 DomainEvent）。
- 全量回归（本审计复跑）：`python -B -m unittest discover -q` → `Ran 110 tests in 2.113s` `OK`。
  - Evidence：`_bmad-output/implementation-artifacts/stories/2-1-event-store-append.md:155`（Dev Agent Record 记 110 tests OK，本次复跑一致）
- 编译验证（Dev Agent Record）：`python -B -m py_compile` 通过 `superinterviewer/storage/*.py` 与 `tests/test_event_store_append.py`。
  - Evidence：`_bmad-output/implementation-artifacts/stories/2-1-event-store-append.md:157`
- LSP diagnostics（Dev Agent Record）：`storage/*.py` 与测试均 clean。
  - Evidence：`_bmad-output/implementation-artifacts/stories/2-1-event-store-append.md:156`

测试质量评估：
- 成功路径：AC1 字节级追加、AC8 三事件顺序追加、AC10 返回 None、WorkspaceStore 接受 Runtime DomainEvent ✅
- 失败路径：AC2 重复 ID、AC3 序号 gap/repeat/rewind、AC4 非法枚举、AC5 payload 缺字段/错类型、AC6 report 幂等、AC7 缺字段/空 ID ✅
- 边界路径：AC9 各失败路径文件不变（`before==after`）/ 文件不存在 ✅
- 行为 vs 实现细节：测试针对 `append_event` 公开行为（返回值、异常 category、文件字节/行数），未耦合内部实现细节；`InvalidDomainEventError.category` 字符串断言属契约级分类断言，合理。
- 证据缺口：AC7 必需字段缺失仅 2/9 显式覆盖（P2-4）；READ_ONLY/状态机路径不属本 Story 范围。

---

## Status Consistency

| 项 | 值 | 证据 | 一致性 |
| --- | --- | --- | --- |
| Story 正文 Status | `review` | `_bmad-output/implementation-artifacts/stories/2-1-event-store-append.md:7` | ✅ |
| sprint-status.yaml | `2-1-event-store-append: review` | `_bmad-output/implementation-artifacts/sprint-status.yaml:47` | ✅（与正文一致） |
| Dev Agent Record | 完整：Agent Model=GPT-5 Codex、Debug Log、Completion Notes、File List 齐全；10 tests OK、全量 110 tests OK、py_compile/LSP clean | `_bmad-output/implementation-artifacts/stories/2-1-event-store-append.md:147-180` | ✅ |
| File List | 列 6 项：Story 本身、sprint-status.yaml、`storage/__init__.py`、`event_validation.py`、`session_store.py`、`workspace_store.py`、`tests/test_event_store_append.py` | `_bmad-output/implementation-artifacts/stories/2-1-event-store-append.md:170-176` | ✅（6 文件均存在，Glob/Read 命中；实测 `event_validation.py=318` 行、`session_store.py=73` 行、`workspace_store.py=51` 行、`__init__.py=12` 行、`test=268` 行，与 Dev Agent Record 行数声明一致） |
| story-index.md | `2-1-event-store-append: ready-for-dev`（滞后快照） | `_bmad-output/implementation-artifacts/stories/story-index.md:42` | ❌ 快照滞后（见 P2-9） |

Story 正文与 `sprint-status.yaml` 已一致（均 `review`）；`story-index.md` 仅为生成索引滞后（生成于 2026-07-02，先于 dev），不影响真实执行门禁——2-1 已进入 review，前置 0-2/0-3 均 done。属 `fix-during-status-registration`。

---

## Ledger Issue Review

| Issue ID | 归属 | 触发时机 | 命中判定 | 实质处理 | 证据 | 台账建议状态 |
| --- | --- | --- | --- | --- | --- | --- |
| `PHASE-ISSUE-004` | `2-1-event-store-append` | 2-1 preflight、dev、review | 命中（当前 Story，review 触发） | 已处理且证据充分：无效 `event_id`（空串）拒绝由 `test_required_fields_and_empty_event_id_are_rejected_without_file_change` 覆盖（`field_integrity` 拒绝 + 文件不变）；重复 `event_id` 拒绝由 `test_duplicate_event_id_is_rejected_without_file_change` 覆盖（`duplicate_event_id` 拒绝 + 文件不变）；实现侧 `_required_text`（`event_validation.py:264-268`）对 `event_id` 非空字符串校验，`validate_event_stream_rules`（`event_validation.py:137-140`）对重复 `event_id` 校验。台账 §1 规定归属问题处理后必须写回完成证据；Dev Agent Record 已声明 `RESOLVED_PENDING_REVIEW`（`2-1-event-store-append.md:144`），台账文件回写留待状态登记（P2-10）。 | `superinterviewer/storage/event_validation.py:137-140,264-268`；`tests/test_event_store_append.py:136-148,216-232`；`_bmad-output/implementation-artifacts/stories/2-1-event-store-append.md:144` | `RESOLVED_PENDING_REVIEW`（台账文件仍 `OPEN`，回写留待状态登记，见 P2-10） |
| `PHASE-ISSUE-001` | `PROCESS-GATE-ALL` | 每个 Story 的 done registration | 命中（done-registration 门禁） | 不作用于 review/dev；`DEFERRED_NON_BLOCKING`。done-registration 须引用本 review 报告并写明证据标准（与 1-2/1-3/1-4 一致：单 review 作为 Done Eligibility 证据标准）。本 review 因 P1-1 给出 `Done Eligibility=NO`，done-registration 不得引用本报告作为通过证据。 | 本 review 报告 `Verdict=CHANGES_REQUESTED`/`Done Eligibility=NO`；前例 `1-4` 用单 review 作为证据标准：`phase-issue-ledger.md:26` | 保持 `OPEN`（PROCESS-GATE-ALL；本轮不得引用本报告登记 done） |
| `PHASE-ISSUE-005` | `1-4-commit-domain-event` | 1-4 preflight、dev、review | 未命中（属 1-4，已 CLOSED） | 不作用于 2-1 | `phase-issue-ledger.md:30` | `OUT_OF_SCOPE` |
| `PHASE-ISSUE-003` | `5-1-memory-read-adapter` | 5-1 preflight | 未命中（属 5-1） | 不作用于 2-1 | `phase-issue-ledger.md:28` | `OUT_OF_SCOPE` |
| 其他 `PHASE-ISSUE-002,006-019` | 其他 Story | 各自 Story 阶段 | 未命中（归属明确） | 不在 2-1 范围 | `phase-issue-ledger.md:27-44` | `OUT_OF_SCOPE` |

台账命中规则应用：
- 命中当前 Story P0：无。
- 命中当前 Story P1：P1-1（storage→runtime 依赖违例）——属实现层间规则违例，非台账登记的 Issue，但阻塞 done。
- 命中当前 Story 台账 Issue（PHASE-ISSUE-004）：实质已处理且证据充分（空 `event_id` + 重复 `event_id` 拒绝测试 + 实现代码），建议 `RESOLVED_PENDING_REVIEW`；台账文件回写留待状态登记（P2-10，`fix-during-status-registration`）。
- PHASE-ISSUE-001（共享门禁）：因 P1-1 导致 `Done Eligibility=NO`，本轮不得登记 done；done-registration 须等 P1-1 修复并复审通过后引用新 review 作为证据标准。

是否允许状态进入 done：**不允许**（P1-1 未修复，Done Eligibility=NO）。PHASE-ISSUE-004 实质已处理，但因 P1-1 阻塞，本轮不登记 done，台账回写亦随之推迟到修复后状态登记。

---

## Required Fixes

给修复代理的最小修复清单：

### P1 必修（阻塞 done）

1. **P1-1 移除 storage→runtime 依赖**：修改 `superinterviewer/storage/workspace_store.py:6`，删除 `from superinterviewer.runtime.commit import DomainEvent, SessionState`。任选其一：
   - 方案 A（与同 Story `SessionStore` 一致，推荐）：`append_event(self, event: EventInput) -> None`，`_runtime_event_record(event: EventInput) -> JsonObject`，复用 `event_validation.EventInput`；`rebuild_state` 返回值改为本地 Protocol 或 `typing.Protocol`（`rebuild_state` 当前仅 `raise NotImplementedError`，返回类型可由本地最小 Protocol 描述，或暂用字符串注解 + `TYPE_CHECKING`）。
   - 方案 B（与 1-1/1-4 模式一致）：在 `storage/` 本地定义最小 `DomainEvent`/`SessionState` Protocol（结构化匹配 `runtime.commit` 的 Protocol），不导入 runtime。
   - 验证：修复后 `python -B -c "import superinterviewer.storage.workspace_store"` 不应触发 `superinterviewer.runtime.commit`/`superinterviewer.runtime.state_guard` 加载；可用 `python -B -c "import sys; import superinterviewer.storage.workspace_store; print('runtime.state_guard' not in sys.modules)"` 断言；`python -B -m unittest tests.test_event_store_append -q` 与 `python -B -m unittest discover -q` 仍全绿。
   - 注意：`workspace_store.py` 当前还引用 `datetime`（`workspace_store.py:3`）与 `event.payload.get("source_refs")`（`workspace_store.py:36`）；若同时采纳 P2-3 的上移富化逻辑建议，可一并把 `_runtime_event_record` 收薄为透传，但 P2-3 不阻塞 done，最小修复只需解决 P1-1 依赖方向。

### P2（不阻塞 done，按分类处理）

2. **P2-9/P2-10**（`fix-during-status-registration`，状态登记阶段）：等 P1-1 修复并复审通过、进入 `review -> done` 登记时，一并：把 `story-index.md:42` 的 `2-1-event-store-append` 状态同步为 `done` 并刷新总览计数；把 `phase-issue-ledger.md:29` 的 PHASE-ISSUE-004 `状态` 推进为 `RESOLVED`/`RESOLVED_PENDING_REVIEW`，`完成证据` 写明空/重复 `event_id` 拒绝测试 + 实现代码 + 修复后复审报告；done-registration 报告引用修复后复审报告作为 PHASE-ISSUE-001 证据标准。
3. **P2-1/P2-2/P2-3**（`fix-before-integration`）：2-2/5-1/EPIC 3 落地时补 `additionalProperties: false` 拒绝、`x-source-refs-policy` 非空校验、`_runtime_event_record` 富化逻辑上移至 Runtime。
4. **P2-4~P2-8**（`defer`）：后续清洁度，可后续处理。

---

## Status Registration Handoff

- **Story Key**：`2-1-event-store-append`
- **Review Verdict**：`CHANGES_REQUESTED`
- **Done Eligibility**：`NO`
- **P0 Count**：0
- **P1 Count**：1
- **P2 Count**：10
- **P2 Disposition Summary**：
  - P2-1 → `fix-before-integration`（`additionalProperties: false` 未执行）
  - P2-2 → `fix-before-integration`（`x-source-refs-policy` 非空策略未执行）
  - P2-3 → `fix-before-integration`（`_runtime_event_record` 富化 occurred_at/actor 属 EPIC 3 映射范围）
  - P2-4 → `defer`（AC7 必需字段缺失测试 2/9 非穷尽，实现统一正确）
  - P2-5 → `defer`（`event_validation.py` 245 行警戒区）
  - P2-6 → `defer`（每次 append 全量读解析，MVP 可接受）
  - P2-7 → `defer`（payload 类型检查覆盖 4 种满足 AC5）
  - P2-8 → `defer`（非事务写入，AC9 由结构满足）
  - P2-9 → `fix-during-status-registration`（story-index 快照滞后，正文与 sprint-status 已一致）
  - P2-10 → `fix-during-status-registration`（PHASE-ISSUE-004 台账回写，实质已处理）
- **Blocking Codes**：`BLOCKED_P1_STORAGE_RUNTIME_DEPENDENCY`
- **Allowed Status Transition**：`none`

依据：存在 P1-1（storage→runtime 依赖违例），`Verdict=CHANGES_REQUESTED`、`Done Eligibility=NO`、`P0 Count=0`、`P1 Count=1`。按硬性判定规则，不得写 `Allowed Status Transition：review -> done`，必须写 `none`。状态登记代理不得将 2-1 推进为 `done`；需退回开发修复 P1-1 后重新申请 code-review。

状态登记前置动作（P1-1 修复并复审通过、进入 `review -> done` 登记时一并完成，属 `fix-during-status-registration`）：
1. 回写 `phase-issue-ledger.md` 中 `PHASE-ISSUE-004` 状态与完成证据。
2. 刷新 `story-index.md` 中 `2-1-event-store-append` 状态与总览计数。
3. 在 done-registration 报告中引用修复后复审报告作为 PHASE-ISSUE-001 的证据标准。

---

## bmad-code-review 执行备注

- 已读取并执行 `bmad-code-review` 的 workflow activation 与 step 文件（step-01 gather-context；step-02 起为只读审计，未修改任何文件）。
- 未启动 sub-agent（子代理）：多代理工具规则要求用户明确授权 sub-agent / parallel agent work；本次请求要求默认只读审计，未明确授权创建子代理，与 1-4 审计先例一致（`1-4-commit-domain-event-review-20260704-0046.md` 末注）。
- 未执行 skill 默认的「写回 Story / 同步 sprint-status」动作：用户明确要求只读并指定独立审计报告输出路径。
- 审计覆盖维度：AC 覆盖（10/10 通过，AC7 测试证据 P2-4）、任务完整性（Task 1-4 全部 `[x]` 真实对应实现）、前置依赖（0-2/0-3 done、1-4 done，产物 `events.schema.json`/`commit.py` 存在且接口匹配）、控制边界（FA-INV-01~10 全通过；P1-1 为依赖方向层间规则违例，单列）、fake/stub/real 策略（本 Story 为 real append 逻辑，无 fake 冒充 real）、测试质量（成功/失败/边界路径覆盖；AC7 证据缺口）、回归风险（P1-1 影响 2-2/5-1 层间；P2-3 影响 2-2 replay 可断言性）、状态一致性（正文/sprint-status 一致；story-index 滞后 P2-9）、done 登记资格（NO，P1-1 阻塞）。
