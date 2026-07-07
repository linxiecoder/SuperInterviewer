# Story 1-4 commit_domain_event 代码审计（Code Review）

> 范围：单 Story 代码审计，只读。本报告除自身外不修改任何文件（不修改实现、测试、Story 正文、sprint-status、story-index、台账）。
> 工作区：`D:\Code\SuperInterviewer`
> 目标 Story：`_bmad-output/implementation-artifacts/stories/1-4-commit-domain-event.md`
> 审计日期：2026-07-04 00:46（Asia/Shanghai）
> 审计基线文档：`epics_contract_binding.md`、`epics_v2-1.md`、`contraction.md`、本 Story File List 全部实现/测试文件、前置 Story（0-2/0-3/1-1）产物与审计/状态登记报告、`phase-issue-ledger.md`、`1-4-commit-domain-event-preflight-20260704-0023.md`。

---

## Verdict：PASS

## Done Eligibility：YES

## Done Blockers：无

---

## P0：必须阻塞 done 的问题

无。

## P1：必须修复后才能 done 的问题

无。

---

## P2：可后续处理但需记录的问题

| # | 问题 | 证据 | 分类 |
| --- | --- | --- | --- |
| P2-1 | READ_ONLY 拒绝路径未测：`commit_domain_event` 对 `StateDecision.BLOCKED \| READ_ONLY` 统一抛 `CommitRejectedError`（`commit.py:120-129`），但测试只覆盖 Allowed（`submit_answer_candidate`）与 Blocked（`fact_conflict`）两条路径，未用 `read_only_menu` / `exit_or_resume_display` 触发 READ_ONLY 拒绝路径。Story 自身测试计划（`1-4-commit-domain-event.md:99-106`）未列 READ_ONLY 场景，实现与计划一致；但审计维度要求覆盖边界路径，该分支为半验证。实现逻辑统一，行为正确，仅证据非穷尽。 | `superinterviewer/runtime/commit.py:120-129`；`tests/test_commit_domain_event.py:92-187`（无 READ_ONLY case）；StateGuard READ_ONLY 来源 `superinterviewer/runtime/state_guard.py:56-57` | `fix-before-wave-closeout` |
| P2-2 | `_StateCommitAdapter` 当前为透传壳，未做 (draft, review)→DomainEvent 结构转换：AC6/Task 1.1 明确"具体字段映射规则可留待 EPIC 3 落地后细化，本 Story 只需保证结构存在且不对外暴露"（`1-4-commit-domain-event.md:30`）。`to_domain_event` 仅校验 `accepted_review_id` 非空后原样返回事件（`commit.py:97-105`），不消费 `AgentDraft`/`ReviewResult` 做字段映射。结构存在、私有（`_` 前缀）、不在 `__all__`（`commit.py:167-176`）、测试断言不导出（`tests/test_commit_domain_event.py:217`），满足 AC6 当前层级；但 EPIC 3 必须补齐真实映射逻辑，否则适配器名不副实。 | `superinterviewer/runtime/commit.py:97-105,167-176`；`_bmad-output/implementation-artifacts/stories/1-4-commit-domain-event.md:30`（Task 1.1 允许延后） | `fix-before-integration` |
| P2-3 | `accepted_review_id` 仅做非空字符串校验，不验证 review 真实存在且 `decision=accepted`：AC3 要求"一个可选的断言/校验钩子（例如要求调用方传入 `accepted_review_id` 或等价证据字段），防止在没有 accepted review 的情况下被误调用"（`1-4-commit-domain-event.md:19`）。实现即 AC3 给出的示例钩子本身，符合最小实现；但当前不与 ReviewResult 实例交叉验证，调用方传任意非空字符串即可通过。EPIC 3/1-5 集成时需接入真实 ReviewResult 证据。 | `superinterviewer/runtime/commit.py:99-105`；`tests/test_commit_domain_event.py:137-153`（仅测空串拒绝） | `fix-before-integration` |
| P2-4 | AC8 重建一致性无法用 fake store 真实验证：`commit_domain_event` 返回 `request.store.rebuild_state(...)`（`commit.py:139`），结构上满足"返回值来自真实重建调用，非手工拼装"。但 `RecordingStore.rebuild_state` 返回预置 `State`（`tests/test_commit_domain_event.py:45-47`），其 `last_event_id`/`last_sequence` 与事件一致是测试人为配置，并非重放 `events.jsonl` 得出。这是 Story 允许的软依赖选项 (b) fake 壳层（`1-4-commit-domain-event.md:87`）的固有局限；真实重建一致性须待 2-2 `rebuild_state` 落地后在集成测试中验证。 | `superinterviewer/runtime/commit.py:138-139`；`tests/test_commit_domain_event.py:35-47,93-117`；`_bmad-output/implementation-artifacts/stories/1-4-commit-domain-event.md:87` | `fix-before-integration` |
| P2-5 | `DomainEvent`/`SessionState`/`SessionCommand`/`WorkspaceStore` 在 `commit.py` 本地重定义，未从 contracts import：Story Dev Notes 要求"import `superinterviewer/contracts/` 下的 `DomainEvent`/`SessionState` 定义（0-2/0-3 产出）"（`1-4-commit-domain-event.md:67`）。但 0-2/0-3 产物为 JSON Schema（`superinterviewer/contracts/events.schema.json`、`state.schema.json`），无 Python 类型可 import；contracts 下 Python 模块仅含 validator（`contracts/*.py` Glob 命中 5 个 validate 模块，无类型定义）。1-1 `state_guard.py:23-29` 同样本地定义 `SessionCommand`/`SessionState` Protocol，本 Story 沿用同一模式。模式一致，但 `commit.py` 的 `SessionState` 比 `state_guard.py` 多 `last_event_id`/`last_sequence` 属性，存在两套 Protocol 定义，EPIC 1 集成时需统一单一权威类型源。 | `superinterviewer/runtime/commit.py:28-50,64-79`；`superinterviewer/runtime/state_guard.py:23-29`；`superinterviewer/contracts/`（无 Python DomainEvent/SessionState 类型） | `fix-before-integration` |
| P2-6 | AC1 唯一提交入口的执行期强制力不足：`WorkspaceStore` 为 `commit.py` 内定义的 Protocol（`commit.py:47-50`），`append_event` 是 Protocol 方法，任何实现该 Protocol 的 store 都暴露 `append_event`。当前无 `storage/` 真实 store（Glob 无命中），"只有 `commit.py` 调用 `append_event`"仅靠模块 docstring（`commit.py:1-5`）+ 静态扫描测试（`tests/test_commit_domain_event.py:200-217`）保证。静态扫描的目录范围仅 `agents/tools/cli/context`（均不存在，测试空跑通过），未覆盖未来 `storage/` 与其他 `runtime/` 模块。Story AC1/Task 3 接受"模块级 import 边界检查/文档"为证据（`1-4-commit-domain-event.md:37,106`），符合最小实现；2-1 落地真实 store 后须扩展静态扫描范围并考虑结构化收口。 | `superinterviewer/runtime/commit.py:1-5,47-50`；`tests/test_commit_domain_event.py:200-217`；`_bmad-output/implementation-artifacts/stories/1-4-commit-domain-event.md:37,106` | `fix-before-integration` |
| P2-7 | `story-index.md` 状态快照滞后：表格将 `1-4-commit-domain-event` 标为 `ready-for-dev`、阻塞原因"需 1-1 StateGuard 完成才能实现二次守卫调用"（`story-index.md:40`），总览声称 `done=6`、`ready-for-dev=31`（`story-index.md:13-14`）。与 Story 正文（`review`，`1-4-commit-domain-event.md:7`）和 `sprint-status.yaml`（`review`，`sprint-status.yaml:42`）不一致。Story 正文与 sprint-status 已一致，属纯索引快照滞后（生成于 2026-07-02，先于 dev），不影响真实执行门禁（1-4 已进入 review，前置 1-1/0-2/0-3 均 done）。 | `_bmad-output/implementation-artifacts/stories/story-index.md:13-14,40`；`_bmad-output/implementation-artifacts/stories/1-4-commit-domain-event.md:7`；`_bmad-output/implementation-artifacts/sprint-status.yaml:42` | `fix-during-status-registration` |
| P2-8 | 台账回写未完成（PHASE-ISSUE-005）：归属 `1-4-commit-domain-event` 的 PHASE-ISSUE-005 触发时机含 `review`（`phase-issue-ledger.md:30`），Dev Agent Record 已声称 `RESOLVED_PENDING_REVIEW` 并给出证据（`1-4-commit-domain-event.md:184`），但 `phase-issue-ledger.md` 中该 Issue `状态` 仍为 `OPEN`、`完成证据` 仍为"待补：1-4 preflight 矩阵核对记录"（`phase-issue-ledger.md:30`）。台账 §1/§5 规定归属问题处理后必须把完成证据写回台账；Dev Agent Record 说明本次未回写是因为 Story 允许修改路径未含台账文件（`1-4-commit-domain-event.md:186`）。属状态登记阶段动作。 | `_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:30`；`_bmad-output/implementation-artifacts/stories/1-4-commit-domain-event.md:184,186` | `fix-during-status-registration` |

## P2 Disposition

- P2-1 → `fix-before-wave-closeout`：READ_ONLY 拒绝路径未测，Story 自身测试计划未要求，实现逻辑统一正确；Wave 收尾补一条 `read_only_menu` 触发 READ_ONLY 拒绝的 fixture/单测即可。不阻塞 done。
- P2-2 → `fix-before-integration`：`_StateCommitAdapter` 真实映射逻辑延后至 EPIC 3（Task 1.1 明确允许），当前结构存在且不对外暴露满足 AC6；EPIC 3/1-5 集成时必须补齐 (draft, review)→DomainEvent 映射。不阻塞当前 done。
- P2-3 → `fix-before-integration`：`accepted_review_id` 钩子符合 AC3 最小实现，真实 ReviewResult 交叉验证留待 EPIC 3/1-5。不阻塞 done。
- P2-4 → `fix-before-integration`：fake store 下无法验证真实重建一致性，属软依赖选项 (b) 固有局限；2-2 `rebuild_state` 落地后在集成测试中验证。不阻塞当前 done。
- P2-5 → `fix-before-integration`：本地重定义类型与 1-1 模式一致，contracts 无 Python 类型可 import；EPIC 1 集成时统一单一权威类型源。不阻塞 done。
- P2-6 → `fix-before-integration`：AC1 唯一入口当前靠 docstring + 静态扫描保证，符合 Story AC1/Task 3 最小要求；2-1 落地真实 store 后扩展扫描范围并考虑结构化收口。影响 1-5/2-1 边界，不影响当前 done。
- P2-7 → `fix-during-status-registration`：`story-index.md` 仅快照滞后，Story 正文（`review`）与 `sprint-status.yaml`（`review`）已一致，不影响真实执行门禁。不阻塞 done。
- P2-8 → `fix-during-status-registration`：PHASE-ISSUE-005 台账回写是状态登记阶段动作；本审计已确认实质处理完毕且证据充分（见 Ledger Issue Review），不阻塞 done。

未分类 P2：无。全部 P2 已归入五类之一。

---

## AC Trace Matrix

| AC | 代码证据 | 测试证据 | 结论 |
| --- | --- | --- | --- |
| AC1 唯一提交入口（仅 `commit.py` 调用 `WorkspaceStore.append_event`） | `superinterviewer/runtime/commit.py:1-5`（docstring 声明）、`:47-50`（WorkspaceStore Protocol）、`:138`（唯一调用点） | `tests/test_commit_domain_event.py:200-217`（静态扫描 agents/tools/cli/context 无 `append_event(` / `.append_event`；断言 `StateCommitAdapter` 不在 `__all__`） | 通过；扫描目录均不存在，执行期强制力待 2-1 落地后增强（见 P2-6） |
| AC2 提交前二次执行 StateGuard，Blocked/ReadOnly 拒绝且无副作用 | `commit.py:113-129`（`StateGuard.evaluate` 二次调用 → match ALLOWED 放行 / BLOCKED\|READ_ONLY 抛 `CommitRejectedError`） | `tests/test_commit_domain_event.py:92-135`（Allowed 成功；Blocked 拒绝且 `appended_events==[]`、`calls==[]`） | 通过；READ_ONLY 路径未测（见 P2-1） |
| AC3 只接受 accepted review 后的事件（断言钩子） | `commit.py:97-105`（`_StateCommitAdapter.to_domain_event` 校验 `accepted_review_id` 非空，否则抛 `CommitRejectedError`）；签名 `CommitRequest.accepted_review_id: str`（`commit.py:79`） | `tests/test_commit_domain_event.py:137-153`（空 `accepted_review_id` 拒绝且无副作用） | 通过；钩子符合 AC3 示例，真实 ReviewResult 交叉验证留待集成（见 P2-3） |
| AC4 追加与重建顺序不可颠倒，追加失败直接抛异常不重建 | `commit.py:138-139`（先 `append_event` 后 `rebuild_state`） | `tests/test_commit_domain_event.py:173-187`（`FailingAppendStore.append_event` 抛 `AppendFailedError`，`rebuild_called==False`）；`:92-117`（成功路径 `calls==["append","rebuild:session_001"]` 证明顺序） | 通过 |
| AC5 DomainEvent 禁止字段防线（纵深防御，递归） | `commit.py:19-25`（`_FORBIDDEN_PAYLOAD_FIELDS`=next_state/state_change/transition/commit_intent/event_type）、`:131-160`（`_find_forbidden_payload_key` 递归扫描 dict/list） | `tests/test_commit_domain_event.py:155-171`（`payload.evidence[0].next_state` 嵌套拒绝，断言路径 `payload.evidence[0].next_state`）；`:189-198`（与 `agent_draft.schema.json` `x-forbidden-fields` 防漂移） | 通过；禁止字段列表与 0-4 契约一致 |
| AC6 StateCommitAdapter 内部隔离、不对外暴露 | `commit.py:97-105`（`_StateCommitAdapter` 私有类）、`:167-176`（`__all__` 不含 `StateCommitAdapter`） | `tests/test_commit_domain_event.py:217`（`assertNotIn("StateCommitAdapter", commit_module.__all__)`） | 通过；结构存在且不导出，真实映射延后至 EPIC 3（见 P2-2） |
| AC7 拒绝提交不产生副作用（events.jsonl 无部分写入、state.json 无变更） | `commit.py:109-137`（所有拒绝分支均在 `append_event` 之前 raise；`append_event` 失败时 `rebuild_state` 不被调用） | `tests/test_commit_domain_event.py:119-171`（StateGuard 拒绝/缺 review evidence/禁止字段三路径均 `appended_events==[]`、`calls==[]`）；`:173-187`（append 失败 `rebuild_called==False`） | 通过 |
| AC8 返回值是重建后的 SessionState，last_event_id/last_sequence 与事件一致 | `commit.py:139`（`return request.store.rebuild_state(event.session_id)`） | `tests/test_commit_domain_event.py:93-117`（`result is rebuilt_state`、`last_event_id==event.event_id`、`last_sequence==event.sequence`、`calls==["append","rebuild:session_001"]`） | 通过；fake store 下一致性为人为配置，真实重建待 2-2（见 P2-4） |
| AC9 不生成事件内容（payload/audit_summary/source_refs 由上游准备） | `commit.py:108-139`（`commit_domain_event` 不构造 payload，仅编排守卫→防线→追加→重建） | `tests/test_commit_domain_event.py:75-89`（`answer_event` 由测试侧构造 payload，commit 仅消费）；无任何 commit 内生成内容的代码路径 | 通过 |

---

## Boundary Check（FA-INV-01 ~ FA-INV-10）

| 不变量 | 核对 | 证据 | 结论 |
| --- | --- | --- | --- |
| FA-INV-01 Runtime 唯一 CONTROL_PLANE | `commit_domain_event` 为 Runtime 控制面提交入口；不调用 Agent/Tool/CLI | `commit.py:108-139` | ✅ |
| FA-INV-02 Runtime 唯一 STATE OWNER | `append_event`/`rebuild_state` 唯一由 `commit.py:138-139` 调用；docstring 声明唯一性 | `commit.py:1-5,138-139` | ✅ |
| FA-INV-03 Runtime 唯一 FLOW OWNER | 提交前二次 `StateGuard.evaluate`，提交时刻流程判断由 Runtime 权威决定 | `commit.py:113-129` | ✅ |
| FA-INV-04 Agent 只拥有 EXECUTION | 本模块不生成 AgentDraft/业务内容，只消费已审查输出 | `commit.py:108-139`；Story `1-4-commit-domain-event.md:76` | ✅ |
| FA-INV-05 Tool Router 只拥有 TOOL ACCESS | 本模块不涉及工具；`tools/` 不得 import 本模块内部方法 | `commit.py:1-5`；Story `1-4-commit-domain-event.md:77` | ✅ |
| FA-INV-06 Memory 只拥有 MEMORY | `append_event`/`rebuild_state` 复用 2-1/2-2 能力，本模块不控流、不重写存储逻辑 | `commit.py:138-139` | ✅ |
| FA-INV-07 Policy 由 Runtime 强制执行 | 二次 StateGuard + 禁止字段防线在提交前由 Runtime 强制 | `commit.py:113-136` | ✅ |
| FA-INV-08 框架输出降级为 AgentDraft/ToolResult/ReviewResult | `_StateCommitAdapter` 把已审查输出转为 DomainEvent（结构存在），不对外暴露 | `commit.py:97-105,167-176` | ✅ |
| FA-INV-09 events.jsonl 事实源，state.json 快照 | 先 `append_event` 后 `rebuild_state`，返回值来自重建调用 | `commit.py:138-139` | ✅ |
| FA-INV-10 fact_conflict 正交阻塞 | 本模块不判定阻塞（属 1-1），二次 StateGuard 调用继承该语义 | `commit.py:113-129`；`state_guard.py:62-69` | ✅ |

控制边界全部通过，与 `final-architecture-v1.md#5` FA-INV-01~10 一致。本 Story 未重新实现 StateGuard 判定逻辑（`commit.py:13` import `state_guard.StateGuard`/`StateDecision`）、未重新实现事件追加/重建逻辑（通过 `WorkspaceStore` Protocol 委托）、未实现 1-5 完整闭环、未创建/修改 `state_guard.py`/`command_router.py`/`validation_gate.py`/`runtime.py`（Glob 确认 `runtime/` 仅 `commit.py` 为本 Story 新增）。

---

## Test Evidence

测试命令与结果（工作区 `D:\Code\SuperInterviewer`，Python 标准库 `unittest`，无第三方依赖）：

- 红灯（Dev Agent Record 记录）：`python -m unittest tests.test_commit_domain_event` 首次失败——缺 `superinterviewer.runtime.commit` 模块（实现前）。
- 绿灯：`python -B -m unittest tests.test_commit_domain_event -q` → `Ran 7 tests in 0.001s` `OK`。
- 本审计复跑：`python -B -m unittest tests.test_commit_domain_event -q` → `Ran 7 tests ... OK`（7 tests：成功路径 / StateGuard Blocked 拒绝 / 缺 accepted_review_id 拒绝 / 禁止字段拒绝 / append 失败不重建 / 禁止字段防漂移 / import 边界）。
- 相关回归（Dev Agent Record）：`python -B -m unittest tests.test_commit_domain_event tests.test_state_guard tests.test_domain_event_contract tests.test_session_state_contract tests.test_runtime_validation_gate -q` → 38 tests passed。
- 全量回归（本审计复跑）：`python -B -m unittest discover -q` → `Ran 94 tests in 1.627s` `OK`。
- 编译验证（Dev Agent Record）：`python -B -m compileall superinterviewer tests -q` → 通过。
- 代码质量扫描（Dev Agent Record）：`rg -n "Any\|type: ignore\|pyright: ignore\|except Exception\|except BaseException\|import asyncio\|pandas\|cast\(" superinterviewer/runtime/commit.py tests/test_commit_domain_event.py` → 无命中。

测试质量评估：
- 成功路径：`test_commit_returns_rebuilt_state_when_guard_allows` ✅
- 失败路径：StateGuard Blocked、缺 accepted_review_id、禁止字段、append 失败 ✅
- 边界路径：嵌套禁止字段（`payload.evidence[0].next_state`）、import 边界静态扫描 ✅；READ_ONLY 拒绝路径缺失（P2-1）。
- 行为 vs 实现细节：测试均针对 `commit_domain_event` 公开行为（返回值、副作用、异常类型），未耦合内部实现细节；`test_forbidden_payload_fields_match_runtime_validation_contract` 为契约防漂移白盒测试，合理。

---

## Status Consistency

| 项 | 值 | 证据 | 一致性 |
| --- | --- | --- | --- |
| Story 正文 Status | `review` | `1-4-commit-domain-event.md:7` | ✅ |
| sprint-status.yaml | `1-4-commit-domain-event: review` | `sprint-status.yaml:42` | ✅（与正文一致） |
| Dev Agent Record | 完整：Agent Model=GPT-5 Codex、Debug Log、Completion Notes、File List 齐全；7 tests passed、全量 94 tests passed | `1-4-commit-domain-event.md:152-194` | ✅ |
| File List | 列 4 文件：Story 本身、sprint-status.yaml、`commit.py`、`test_commit_domain_event.py` | `1-4-commit-domain-event.md:188-193` | ✅（4 文件均存在，Glob/Read 命中） |
| story-index.md | `1-4-commit-domain-event: ready-for-dev`（滞后快照） | `story-index.md:40` | ❌ 快照滞后（见 P2-7） |

Story 正文与 `sprint-status.yaml` 已一致（均 `review`）；`story-index.md` 仅为生成索引滞后（生成于 2026-07-02，先于 dev），不影响真实执行门禁——1-4 已进入 review，前置 1-1/0-2/0-3 均 done。属 `fix-during-status-registration`。

---

## Ledger Issue Review

| Issue ID | 归属 | 触发时机 | 命中判定 | 实质处理 | 证据 | 台账建议状态 |
| --- | --- | --- | --- | --- | --- | --- |
| `PHASE-ISSUE-005` | `1-4-commit-domain-event` | preflight、dev、review | 命中（当前 Story，review 触发） | 已处理：payload 矩阵核对完成，三源（contraction.md §5 / mvp_execution_design.md §2.2 / events.schema.json）交叉比对无缺口；1-4 职责边界与矩阵一致（只消费事件枚举与禁止字段，不实现 payload schema 引擎）；禁止字段防线（AC5）有契约依据且与 0-4 schema 防漂移 | preflight 矩阵核对：`_bmad-output/implementation-artifacts/audits/preflight/1-4-commit-domain-event-preflight-20260704-0023.md:62-79`；AC5 实现：`superinterviewer/runtime/commit.py:19-25,131-160`；AC5 测试：`tests/test_commit_domain_event.py:155-198`；Dev Agent Record：`1-4-commit-domain-event.md:184` | `RESOLVED_PENDING_REVIEW`（台账文件仍 `OPEN`，回写留待状态登记，见 P2-8） |
| `PHASE-ISSUE-001` | `PROCESS-GATE-ALL` | 每个 Story 的 done registration | 命中（done-registration 门禁） | 不作用于 review/dev；`DEFERRED_NON_BLOCKING`。done-registration 须引用本 review 报告并写明证据标准（与 1-2/1-3 一致：单 review 作为 Done Eligibility 证据标准） | 本 review 报告 `Verdict=PASS`/`Done Eligibility=YES`；前例 `1-3` 用单 review 作为证据标准：`phase-issue-ledger.md:26`（1-3 行） | 保持 `OPEN`（PROCESS-GATE-ALL，done-registration 时引用） |
| `PHASE-ISSUE-004` | `2-1-event-store-append` | 2-1 preflight、dev、review | 未命中（属 2-1） | 不在 1-4 范围 | 1-4 采用 fake 壳层吸收软依赖，不受其阻塞 | `OUT_OF_SCOPE`（不要求 1-4 修） |
| `PHASE-ISSUE-006` | `1-1-state-guard` | 1-1 preflight、dev、review | 未命中（已 RESOLVED） | 不作用于 1-4 | `phase-issue-ledger.md:31` | `OUT_OF_SCOPE` |
| `PHASE-ISSUE-008/017` | `1-3-runtime-validation-gate` | 1-3 preflight、dev、review | 未命中（已 CLOSED） | 不作用于 1-4 | `phase-issue-ledger.md:33,42` | `OUT_OF_SCOPE` |
| 其他 `PHASE-ISSUE-002~003,007,009~016,018~019` | 其他 Story | 各自 Story 阶段 | 未命中（归属明确） | 不在 1-4 范围 | `phase-issue-ledger.md:27-44` | `OUT_OF_SCOPE` |

台账命中规则应用：
- 命中当前 Story P0：无。
- 命中当前 Story P1：无。
- 命中当前 Story P2（PHASE-ISSUE-005）：实质已处理且证据充分（preflight 矩阵 + AC5 代码 + AC5 测试 + Dev Agent Record），建议 `RESOLVED_PENDING_REVIEW`；台账文件回写留待状态登记（P2-8，`fix-during-status-registration`）。
- PHASE-ISSUE-001（共享门禁）：done-registration 时引用本 review 并写明证据标准。

是否允许状态进入 done：**允许**（前提：状态登记阶段完成 PHASE-ISSUE-005 台账回写 + PHASE-ISSUE-001 证据标准引用 + story-index 快照刷新，均属 `fix-during-status-registration`，不阻塞当前 Done Eligibility）。

---

## Required Fixes

给修复代理的最小修复清单（全部为 P2，均不阻塞当前 done；按分类排序）：

### fix-during-status-registration（状态登记阶段处理，不阻塞 done）
1. **P2-8 台账回写**：把 `phase-issue-ledger.md` 中 `PHASE-ISSUE-005` 的 `状态` 由 `OPEN` 推进为 `RESOLVED`（或 `RESOLVED_PENDING_REVIEW`），`完成证据` 字段写明：preflight 矩阵核对报告 `_bmad-output/implementation-artifacts/audits/preflight/1-4-commit-domain-event-preflight-20260704-0023.md:62-79` + AC5 实现 `superinterviewer/runtime/commit.py:19-25,131-160` + AC5 测试 `tests/test_commit_domain_event.py:155-198` + 本 review 报告。
2. **P2-7 story-index 刷新**：把 `story-index.md:40` 的 `1-4-commit-domain-event` 状态由 `ready-for-dev` 改为 `done`（或 `review`，取决于登记时点），并同步总览 `done`/`ready-for-dev` 计数（`story-index.md:13-14`）。
3. **PHASE-ISSUE-001 证据标准**：done-registration 报告引用本 review 报告（`Verdict=PASS`/`Done Eligibility=YES`/`Allowed Status Transition=review -> done`）作为证据标准，写明"采用单 review 作为 Done Eligibility 证据标准，与 1-2/1-3 一致"。

### fix-before-wave-closeout（Wave 收尾补测试证据，不阻塞 done）
4. **P2-1 READ_ONLY 路径测试**：新增一条 fixture/单测，用 `command_role="read_only_menu"` 或 `"exit_or_resume_display"` 触发 `StateGuard.evaluate` 返回 `READ_ONLY`，断言 `commit_domain_event` 抛 `CommitRejectedError` 且 `appended_events==[]`、`calls==[]`。

### fix-before-integration（EPIC 3 / 1-5 / 2-1/2-2 落地时处理，不阻塞当前 done）
5. **P2-2 真实适配器映射**：EPIC 3 落地 `AgentDraft`/`ReviewResult` 结构转换时，把 `_StateCommitAdapter.to_domain_event` 由透传改为真实 (draft, review)→DomainEvent 字段映射。
6. **P2-3 accepted_review_id 真实验证**：EPIC 3/1-5 集成时，`accepted_review_id` 与真实 ReviewResult 实例交叉验证（确认 `decision=accepted`）。
7. **P2-4 真实重建一致性**：2-2 `rebuild_state` 落地后，补集成测试验证 `commit_domain_event` 返回的 `SessionState.last_event_id`/`last_sequence` 与刚提交事件一致（来自真实重放，非 fake 配置）。
8. **P2-5 类型统一**：EPIC 1 集成时，统一 `DomainEvent`/`SessionState`/`SessionCommand`/`WorkspaceStore` 的单一权威 Python 类型源（contracts 提供 Python 类型或 runtime 共享 Protocol），消除 `commit.py` 与 `state_guard.py` 两套 `SessionState` Protocol 定义。
9. **P2-6 AC1 唯一入口强化**：2-1 落地真实 `storage/` store 后，扩展 `test_commit_module_is_only_append_event_import_boundary` 的扫描范围至 `storage/` 与其他 `runtime/` 模块，并考虑结构化收口（如 `append_event` 仅通过受控入口可达）。

### defer（非阻塞清洁度，可后续处理）
无。

---

## Status Registration Handoff

- **Story Key**：`1-4-commit-domain-event`
- **Review Verdict**：`PASS`
- **Done Eligibility**：`YES`
- **P0 Count**：0
- **P1 Count**：0
- **P2 Count**：8
- **P2 Disposition Summary**：
  - P2-1 → `fix-before-wave-closeout`（READ_ONLY 拒绝路径未测，实现正确）
  - P2-2 → `fix-before-integration`（`_StateCommitAdapter` 真实映射延后至 EPIC 3，Task 1.1 允许）
  - P2-3 → `fix-before-integration`（`accepted_review_id` 真实交叉验证留待 EPIC 3/1-5）
  - P2-4 → `fix-before-integration`（fake store 下重建一致性无法验证，待 2-2）
  - P2-5 → `fix-before-integration`（本地类型重定义与 1-1 模式一致，待 EPIC 1 统一）
  - P2-6 → `fix-before-integration`（AC1 唯一入口强制力待 2-1 落地后增强）
  - P2-7 → `fix-during-status-registration`（story-index 快照滞后，正文与 sprint-status 已一致）
  - P2-8 → `fix-during-status-registration`（PHASE-ISSUE-005 台账回写，实质已处理）
- **Blocking Codes**：无
- **Allowed Status Transition**：`review -> done`

依据：`Verdict=PASS` 且 `Done Eligibility=YES` 且 `P0 Count=0` 且 `P1 Count=0`，全部 P2 已登记并归入五类之一；`fix-during-status-registration` 项（P2-7/P2-8 + PHASE-ISSUE-001 证据标准）不阻塞当前 Done Eligibility，前提是状态登记阶段完成台账回写、story-index 刷新与 PHASE-ISSUE-001 证据标准引用。`fix-before-integration` 项均不影响当前 Story 登记 done，仅约束 EPIC 3/1-5/2-1/2-2 集成时序。

状态登记前置动作（必须在 `review -> done` 登记时一并完成，属 `fix-during-status-registration`）：
1. 回写 `phase-issue-ledger.md` 中 `PHASE-ISSUE-005` 状态与完成证据。
2. 刷新 `story-index.md` 中 `1-4-commit-domain-event` 状态与总览计数。
3. 在 done-registration 报告中引用本 review 报告作为 PHASE-ISSUE-001 的证据标准。
