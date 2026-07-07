# Story 2-1 EventStore append-only 事件追加 复审（Re-Review）

> 范围：单 Story 复审，只读。本报告除自身外不修改任何文件（不修改实现、测试、Story 正文、sprint-status、story-index、台账）。
> 工作区：`D:\Code\SuperInterviewer`
> 目标 Story：`_bmad-output/implementation-artifacts/stories/2-1-event-store-append.md`
> 原审计报告：`_bmad-output/implementation-artifacts/audits/code-review/2-1-event-store-append-review-20260704-0220.md`
> 修复报告：`_bmad-output/implementation-artifacts/audits/fixes/2-1-event-store-append-fix-20260704-0230.md`
> 复审日期：2026-07-04 02:34（Asia/Shanghai）
> 复审模式：`bmad-code-review` 只读复审，未启动 sub-agent（多代理规则要求用户明确授权；本次未授权并行代理）。

---

## Verdict：PASS

## Done Eligibility：YES

---

## Resolved Findings

### P1-1 `storage/` 违反依赖方向规则，导入 `runtime/commit.py` 并传递依赖 `runtime/state_guard.py` — 已真实修复

- 原问题：`superinterviewer/storage/workspace_store.py:6` 顶层 `from superinterviewer.runtime.commit import DomainEvent, SessionState`，运行期传递加载 `runtime.commit`（其 `commit.py:13` 又 `from superinterviewer.runtime.state_guard import ...`），违反 Story Dev Notes `2-1-event-store-append.md:106` 与 `mvp_execution_design.md:611,618` 的 `storage -> contracts` 依赖方向。
- 修复方式（与原审计「方案 B / 本地 Protocol」一致）：`superinterviewer/storage/workspace_store.py:1-8` 现仅导入 `datetime`、`pathlib.Path`、`typing`、`superinterviewer.storage.event_validation`、`superinterviewer.storage.session_store`；不再出现任何 `superinterviewer.runtime.*` 顶层导入。`workspace_store.py:11-39` 在 storage 层本地定义 `DomainEventInput` / `SessionStateSnapshot` 两个 `typing.Protocol` 描述结构契约，`append_event(self, event: DomainEventInput)`（`workspace_store.py:46`）与 `rebuild_state(...) -> SessionStateSnapshot`（`workspace_store.py:49`）均使用本地 Protocol。
- Protocol 与 Runtime `DomainEvent` 的结构兼容性已验证：Runtime `DomainEvent` 为 `@dataclass(frozen=True, slots=True)`，字段为 `event_id: str / event_type: str / session_id: str / sequence: int / payload: dict[str, JsonValue]`（`superinterviewer/runtime/commit.py` `DomainEvent` 源码），与 `DomainEventInput` Protocol 暴露的 `event_id / event_type / session_id / sequence / payload` 五个 property 一一对应；既有测试 `tests/test_event_store_append.py:282-300` 用真实 `DomainEvent` 实例调用 `WorkspaceStore.append_event` 仍通过，证明 Protocol 结构匹配、运行期接受 Runtime 实例而无须导入 Runtime。
- 复审复跑（独立进程 import 断言）：`python -B -c "import sys; import superinterviewer.storage.workspace_store; print('superinterviewer.runtime.commit' not in sys.modules); print('superinterviewer.runtime.state_guard' not in sys.modules)"` 输出两行 `True`（本复审实测，与修复报告 `fix-20260704-0230.md:77-78` 一致）。
- 复审复跑（聚焦测试）：`python -B -m unittest tests.test_event_store_append -q` → `Ran 11 tests in 0.141s` `OK`。
- 复审复跑（全量回归）：`python -B -m unittest discover -q` → `Ran 111 tests in 2.781s` `OK`。
- 结论：P1-1 真实修复。`storage/` 运行期依赖收回至 `storage/` 与 `contracts/`（及标准库），不再传递加载 `runtime.commit` / `runtime.state_guard`，FA-INV-06 层间隔离与 Story 自身依赖方向约束恢复一致。

### 新增测试是否在问题复现时失败 — 已核对

- 新增测试 `tests/test_event_store_append.py:254-280` `test_importing_workspace_store_does_not_load_runtime_modules`：在独立 Python 子进程中 import `superinterviewer.storage.workspace_store`，若 `sys.modules` 出现 `superinterviewer.runtime.commit` 或 `superinterviewer.runtime.state_guard` 则 `raise SystemExit('runtime modules loaded: ...')`，断言 `returncode == 0`。
- 红灯可复现性：修复报告 `fix-20260704-0230.md:71-72` 记录修复前该测试失败于 `runtime modules loaded: superinterviewer.runtime.commit,superinterviewer.runtime.state_guard`，与原审计 P1-1 指出的加载链一致；该测试逻辑对「storage 传递加载 runtime」这一违例具有失败-可复现性（若回退 `workspace_store.py:6` 的顶层 runtime 导入，子进程将再次加载 runtime.commit/state_guard，`returncode != 0`，测试失败）。
- 结论：新增测试在 P1-1 复现时会失败，满足「回归测试需在问题复现时失败」的要求。

### 原审计 P0 — 无

原审计无 P0，无需核对。

### 原审计 P2 — 按 disposition 保持，不阻塞本次 Done Eligibility

- P2-1/P2-2/P2-3（`fix-before-integration`）：未在本次修复范围内处置，符合原审计 disposition（交给 2-2/5-1/EPIC 3 落地）。本次复审确认未引入新代码使这些缺口恶化：`event_validation.py` 本轮未改（修复报告 `fix-20260704-0230.md:115`），`_runtime_event_record` 仍存在于 `workspace_store.py:53-70`（P2-3 设计气味保持原状，未上移亦未扩散）。
- P2-4~P2-8（`defer`）：保持，非 AC 违反，不阻塞 done。
- P2-9（`fix-during-status-registration`）：`story-index.md:42` 仍标 `ready-for-dev`（本复审实测，与原审计一致），属状态登记阶段动作，不阻塞 Done Eligibility。
- P2-10（`fix-during-status-registration`）：`phase-issue-ledger.md` 中 PHASE-ISSUE-004 台账回写仍待状态登记阶段完成，不阻塞 Done Eligibility。

---

## New Findings

无新增 P0/P1。

复审对修复范围内改动（`workspace_store.py`、`tests/test_event_store_append.py`）逐项核对，未发现新引入的 P0/P1：

- `workspace_store.py` 本地 Protocol 定义结构正确、与 Runtime `DomainEvent` 兼容（见上「Protocol 与 Runtime DomainEvent 结构兼容性」），未破坏 `WorkspaceStore` 对 Runtime 的契约（Runtime 侧 `commit.py` 的 `WorkspaceStore` Protocol 仍要求 `append_event(event: DomainEvent) -> None` + `rebuild_state(session_id) -> SessionState`，storage 侧 `WorkspaceStore` 实现满足该 Protocol 的结构签名）。
- `_source_refs` 使用 `match/case ... case unreachable: assert_never(unreachable)`（`workspace_store.py:73-80`）穷尽分支，无静默吞错。
- 测试文件 `tests/test_event_store_append.py:11` 仍 `from superinterviewer.runtime.commit import DomainEvent` —— 这是**测试文件**对 Runtime 的依赖（测试需构造真实 `DomainEvent` 验证 `WorkspaceStore` 接受 Runtime 实例），不属于 `storage/` 层的运行期依赖违例；import 边界测试在独立子进程仅 import `storage.workspace_store`，不受测试文件自身导入影响。非新问题，亦非 P0/P1。
- `rebuild_state` 仍 `raise NotImplementedError("rebuild_state is implemented by Story 2-2")`（`workspace_store.py:49-50`），与 Story 边界一致（`rebuild_state` 归 2-2），未越界实现。

---

## Story File List / Dev Agent Record / 测试证据完整性

| 项 | 核对 | 证据 | 结论 |
| --- | --- | --- | --- |
| File List 完整 | 列 8 项：`storage/__init__.py`、`storage/event_validation.py`、`storage/session_store.py`、`storage/workspace_store.py`、`tests/test_event_store_append.py`、Story 本身、`sprint-status.yaml`、`fix-20260704-0230.md` | `_bmad-output/implementation-artifacts/stories/2-1-event-store-append.md:187-194` | ✅ 全部文件实测存在 |
| 修复触及文件与 File List 一致 | 修复报告 `Files Changed` 列 4 项：`workspace_store.py`、`test_event_store_append.py`、Story 正文、fix 报告本身；均落在 Story File List 内 | `fix-20260704-0230.md:62-67`；`2-1-event-store-append.md:187-194` | ✅ 无越界改动 |
| Dev Agent Record 完整 | Conditional Preflight Triage、Story Issue IDs、Issue Handling Summary、Review Follow-up Fixes、Agent Model（GPT-5 Codex）、Debug Log References、Completion Notes、File List、Change Log 齐全 | `_bmad-output/implementation-artifacts/stories/2-1-event-store-append.md:129-199` | ✅ |
| Debug Log 含红灯→绿灯→回归 | 02:09 红灯 `ModuleNotFoundError: superinterviewer.storage`；02:09 绿灯 10 tests OK；02:09 回归 110 tests OK；02:30 P1-1 红灯 `runtime modules loaded:...`；02:30 绿灯 11 tests OK；02:30 回归 111 tests OK；02:30 import 断言两行 True；02:30 py_compile / LSP / OMO no-excuse 通过 | `_bmad-output/implementation-artifacts/stories/2-1-event-store-append.md:159-173` | ✅ 红灯→绿灯证据链完整 |
| 测试证据（聚焦） | `Ran 11 tests ... OK`（本复审复跑 0.141s） | `tests/test_event_store_append.py` 实测；`2-1-event-store-append.md:168` | ✅ |
| 测试证据（回归） | `Ran 111 tests ... OK`（本复审复跑 2.781s） | 全量 `unittest discover` 实测；`2-1-event-store-append.md:169` | ✅ |
| 测试证据（import 边界） | 独立进程断言两行 `True`（本复审复跑） | `2-1-event-store-append.md:170` | ✅ |
| Tasks 完成标记 | Task 1-4 全部 `[x]`，Review Follow-ups `P1-1` `[x]` | `_bmad-output/implementation-artifacts/stories/2-1-event-store-append.md:30-50` | ✅ |

---

## Status Consistency（复审时点）

| 项 | 值 | 证据 | 一致性 |
| --- | --- | --- | --- |
| Story 正文 Status | `review` | `_bmad-output/implementation-artifacts/stories/2-1-event-store-append.md:7` | ✅ 仍为 review，未提前 done |
| sprint-status.yaml | `2-1-event-store-append: review` | `_bmad-output/implementation-artifacts/sprint-status.yaml:47` | ✅ 仍为 review，未提前 done |
| story-index.md | `2-1-event-store-append: ready-for-dev`（滞后快照） | `_bmad-output/implementation-artifacts/stories/story-index.md:42` | ❌ 快照滞后（P2-9，`fix-during-status-registration`，不阻塞 Done Eligibility） |

复审确认：Story 正文与 `sprint-status.yaml` 当前均为 `review`，**未被提前登记为 `done`**，符合「复审前不得提前 done」的要求。`story-index.md` 快照滞后属 P2-9，留待状态登记阶段同步。

---

## AC Trace Matrix（复审复核）

复审对原审计 AC1-AC10 的代码/测试证据再次确认，修复未改变 `SessionStore.append_event` 行为（`session_store.py` 本轮未改），AC1-AC10 全部仍通过。新增的 `test_importing_workspace_store_does_not_load_runtime_modules` 不属任一 AC，是 P1-1 回归测试。

| AC | 代码证据（复审复核） | 测试证据（复审复核） | 结论 |
| --- | --- | --- | --- |
| AC1 只追加不覆盖，字节级不变 | `superinterviewer/storage/session_store.py:27-30` | `tests/test_event_store_append.py:109-125` | 通过 |
| AC2 event_id 全局唯一 | `superinterviewer/storage/event_validation.py`（`DUPLICATE_EVENT_ID`，本轮未改） | `tests/test_event_store_append.py:145-157` | 通过 |
| AC3 sequence 严格递增 | `superinterviewer/storage/event_validation.py`（本轮未改） | `tests/test_event_store_append.py:159-173` | 通过 |
| AC4 event_type 16 种枚举 | `superinterviewer/storage/event_validation.py`（本轮未改） | `tests/test_event_store_append.py:175-186` | 通过 |
| AC5 payload 匹配 ≥3 种 | `superinterviewer/storage/event_validation.py`（本轮未改） | `tests/test_event_store_append.py:188-209` | 通过 |
| AC6 report_generated 幂等 | `superinterviewer/storage/event_validation.py`（本轮未改） | `tests/test_event_store_append.py:211-223` | 通过 |
| AC7 必需字段完整性 | `superinterviewer/storage/event_validation.py`（本轮未改） | `tests/test_event_store_append.py:225-241` | 通过（AC7 测试 2/9 仍为 P2-4，不阻塞） |
| AC8 写入成功路径 3 事件 | `superinterviewer/storage/session_store.py:21-30` | `tests/test_event_store_append.py:127-143` | 通过 |
| AC9 拒绝不产生副作用 | `superinterviewer/storage/session_store.py:22-30` | `tests/test_event_store_append.py:145-241` | 通过 |
| AC10 不做流程决策 | `superinterviewer/storage/session_store.py:21`（返回 `None`） | `tests/test_event_store_append.py:243-252` | 通过 |
| P1-1 回归（非 AC） | `superinterviewer/storage/workspace_store.py:1-8,11-39`（无 runtime 导入 + 本地 Protocol） | `tests/test_event_store_append.py:254-280`（独立进程 import 断言） | 通过 |

---

## Ledger Issue Review（复审时点）

| Issue ID | 归属 | 复审判定 | 证据 | 台账建议状态 |
| --- | --- | --- | --- | --- |
| `PHASE-ISSUE-004` | `2-1-event-store-append` | 实质处理完毕且证据充分（空/重复 `event_id` 拒绝测试 + 实现代码，本轮未改）；P1-1 已修复，不再阻塞 | `superinterviewer/storage/event_validation.py`；`tests/test_event_store_append.py:145-157,225-241` | `RESOLVED_PENDING_REVIEW` → 状态登记阶段写回 `RESOLVED`（P2-10） |
| `PHASE-ISSUE-001` | `PROCESS-GATE-ALL` | 本次复审 `Verdict=PASS`/`Done Eligibility=YES`，可作为 done-registration 的证据标准 | 本复审报告 | 状态登记阶段引用本复审报告后关闭 |

---

## Done Eligibility 判定

- P0：0
- P1：0（原 P1-1 已真实修复并通过复审复跑）
- P2：10（全部按原 disposition 处置：`fix-before-integration` ×3、`defer` ×5、`fix-during-status-registration` ×2，均不阻塞 Done Eligibility）
- 控制边界 FA-INV-01~10：全部通过（原审计 `2-1-event-store-append-review-20260704-0220.md:100-115` 已确认；P1-1 修复后层间依赖违例消除）
- AC1-AC10：全部通过
- 测试：聚焦 11 tests OK、全量 111 tests OK、import 边界断言两行 True
- 状态：Story 正文与 `sprint-status.yaml` 均为 `review`，未提前 done

**Done Eligibility：YES**。允许进入 `review -> done` 状态登记。

---

## Status Registration Handoff

- **Story Key**：`2-1-event-store-append`
- **Re-Review Verdict**：`PASS`
- **Done Eligibility**：`YES`
- **P0 Count**：0
- **P1 Count**：0（P1-1 已修复）
- **P2 Count**：10（disposition 与原审计一致）
- **Blocking Codes**：无
- **Allowed Status Transition**：`review -> done`

依据：原审计唯一阻塞项 P1-1 已真实修复（`workspace_store.py` 移除 runtime 顶层导入、改用本地 Protocol、新增 import 边界回归测试），复审复跑聚焦 11 tests / 全量 111 tests / import 断言均通过，未引入新 P0/P1。按硬性判定规则，`Verdict=PASS` 且 `Done Eligibility=YES`，允许写 `Allowed Status Transition：review -> done`。

状态登记阶段前置动作（`fix-during-status-registration`，进入 `review -> done` 登记时一并完成）：
1. 回写 `phase-issue-ledger.md` 中 `PHASE-ISSUE-004` 状态为 `RESOLVED`，`完成证据` 写明空/重复 `event_id` 拒绝测试 + 实现代码 + 本复审报告。
2. 刷新 `story-index.md:42` 的 `2-1-event-store-append` 状态为 `done` 并刷新总览计数（消除 P2-9 滞后）。
3. 在 done-registration 报告中引用本复审报告（`2-1-event-store-append-re-review-20260704-0234.md`）作为 PHASE-ISSUE-001 的证据标准。
4. P2-1/P2-2/P2-3 仍保留至 `fix-before-integration`（2-2/5-1/EPIC 3 落地时关闭）；P2-4~P2-8 继续 `defer`。

---

## bmad-code-review 复审执行备注

- 已读取原审计报告、修复报告、Story 正文、`sprint-status.yaml`、`storage/workspace_store.py`、`storage/session_store.py`、`tests/test_event_store_append.py`、`runtime/commit.py`（核对 Protocol 兼容性）、`story-index.md`（核对 P2-9）。
- 复审复跑：聚焦测试 `python -B -m unittest tests.test_event_store_append -q` → 11 tests OK；全量回归 `python -B -m unittest discover -q` → 111 tests OK；import 边界断言两行 True。
- 未启动 sub-agent（多代理规则要求用户明确授权；本次未授权）。
- 未修改任何文件（只读复审，仅产出本报告）。
- 复审覆盖维度：原 P0/P1 真实修复核对（P1-1 ✅）、新增测试复现性核对（import 边界测试在回退时会失败 ✅）、新 P0/P1 引入核对（无）、Story File List / Dev Agent Record / 测试证据完整性（✅）、sprint-status 仍为 review 未提前 done（✅）。
