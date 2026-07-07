# Code Review：1-5-runtime-gap-repair（Runtime 缺口补齐）

- Story Key：`1-5-runtime-gap-repair`
- Story 文件：`_bmad-output/implementation-artifacts/stories/1-5-runtime-gap-repair.md`
- 审计类型：单 Story 严格只读审计（`bmad-code-review`）
- 审计日期：2026-07-06 20:08（Asia/Shanghai）
- 审计基线：HEAD `8f507df`（= Story frontmatter `baseline_commit`）
- 被审产物：`superinterviewer/runtime/runtime.py`、`superinterviewer/runtime/runtime_support.py`、`tests/test_runtime_gap_repair.py`
- 并行对抗复审：Acceptance Auditor（AC1-AC7 逐条核验）+ Edge Case Hunter（边界/回归/伪造/边界路径对抗 hunt），两者独立完成、结论一致。
- 复审模型：与主会话同能力等级。

---

## Verdict：PASS

无 P0、无 P1；7 条 AC 全部有代码 + 测试证据；控制边界（FA-INV-01~10 与 Story 硬边界）全部守住；全量回归 220/220 绿、契约校验 `ok=true`、no-excuse/boundary/forbidden 静态扫描全清；所有 P2 已登记并分类。

## Done Eligibility：YES

Story 正文状态、`sprint-status.yaml`、File List、Dev Agent Record、测试证据、P0/P1 均满足 done 条件；所有 P2 已登记且已分类（无未分类 P2）。

## Done Blockers：无

---

## P0：必须阻塞 done 的问题

无。

## P1：必须修复后才能 done 的问题

无。

> 说明：Acceptance Auditor 曾把工作区中 `superinterviewer/cli/session_loop.py` 与 `tests/test_cli_shell_fake_runtime.py` 的修改标记为候选 P1（涉嫌违反 Story 硬边界"不改 CLI 补偿"）。经主审 + Edge Case Hunter 交叉核验，**该修改属于 7-2 进行中工作，不属于本 Story**：7-2 的 File List（`7-2-session-interaction-loop-integration.md:195-199`）明确声明这三个文件（`session_loop.py`、`test_cli_shell_fake_runtime.py`、`test_session_interaction_loop_integration.py`）归 7-2 所有；本 Story 的 File List（`1-5-runtime-gap-repair.md:293-297`）只含 `runtime.py`、`runtime_support.py`、`tests/test_runtime_gap_repair.py` 及自身 .md / `sprint-status.yaml`。`git diff HEAD --stat` 对全部禁止文件（`state_guard.py`/`command_router.py`/`validation_gate.py`/`commit.py`/`state_rebuilder.py`/`event_validation.py`/`workspace_store.py`/`session_store.py`/`memory_read_adapter.py`/`renderer.py`/`fake_runtime.py`/`parser.py`/`fake_harness.py`/三份 schema/`test_runtime_real_eventstore.py`/`test_session_interaction_loop_integration.py`）均为空。故本 Story 自身代码足迹干净，不构成 P1；工作区混入 7-2 改动属工作区归属/可追溯性问题，降级为 P2（见 P2-2）。

---

## P2：可后续处理但需记录的问题

| P2 ID | 问题 | 分类 |
| --- | --- | --- |
| P2-1 | `story-index.md` 状态快照滞后：本 Story 在索引中仍为 `ready-for-dev`，而 Story 正文与 `sprint-status.yaml` 已为 `review`。 | `fix-during-status-registration` |
| P2-2 | 工作区归属混合：7-2 进行中改动（`session_loop.py`/`test_cli_shell_fake_runtime.py`/`test_session_interaction_loop_integration.py`）与多份历史 done-registration 的 .md 批量状态编辑均未提交，与本 Story 改动并存于同一工作区；AC6 的 220/220 证据是在该混合工作区上测得。 | `fix-during-status-registration` |
| P2-3 | `_view`（`runtime.py:310-329`）被附带重构为局部变量 + `dict(action)`/`dict(_feedback(...))` 防御性拷贝；Dev Notes 声明"不顺带重构"。 | `defer` |
| P2-4 | `_PayloadWithSourceRefs`（`runtime.py:47-55`）dict 子类仅覆写 `.get()`、依赖 JSON 序列化走 `items()` 的机制不太直观，缺 docstring。 | `defer` |
| P2-5 | `event_validation.py:128-129` 仅校验 `source_refs` 是 list，不强制非空；`events.schema.json` `x-source-refs-policy.required_non_empty_for`（含 `conflict_detected`）未在 validator 落地。pre-existing，非本 Story 引入。 | `fix-before-integration` |
| P2-6 | Runtime 仅捕获 `SessionNotFoundError`（只读命令）；写命令在会话不存在时与既有 `StateReplayError`（损坏事件流）均穿透到 CLI。按 AC2 设计如此，但 CLI 侧错误展示需由 7-2 接管。 | `fix-before-next-story` |
| P2-7 | detect 信号为 `content.conflicts` 非空（`runtime.py:225`）；真实 ConflictAgent（6-7 未 done）必须产出该形状，否则 detect 静默不触发。Dev Notes `P2-O1` 已记录。 | `fix-before-integration` |

## P2 Disposition：逐条处理结论

- **P2-1 → `fix-during-status-registration`**：`story-index.md` 仅为生成索引快照（其文件头声明"只做索引与状态展示，不修改任何 EPIC/Contract/Story 正文"），不是执行门禁；Story 正文（`review`）与 `sprint-status.yaml`（`review`）已一致。按硬性规则，此类快照滞后必须分类为 `fix-during-status-registration`，不阻塞 `Done Eligibility：YES`。状态登记代理在登记时同步索引即可。
- **P2-2 → `fix-during-status-registration`**：本 Story 自身代码足迹（`runtime.py`/`runtime_support.py`/`tests/test_runtime_gap_repair.py`）与 File List 完全吻合；7-2 的 CLI/test 改动归 7-2（其 File List 已声明），历史 done-registration .md 批量编辑归此前登记。状态登记代理须仅将上述 3 个代码文件 + 本 Story .md + `sprint-status.yaml` 归属本 Story，不得把 7-2 的 CLI 改动误记到本 Story 的提交/登记。AC6 的 220/220 虽在混合工作区测得，但本 Story 改动自洽（隔离后仍可通过既有测试，7-2 改动是新增 test/接线，不掩盖本 Story 回归——见 Status Consistency 论证）。不阻塞 done。
- **P2-3 → `defer`**：`_view` 的 `dict(action)`/`dict(_feedback(...))` 是冗余拷贝（`_actions`/`_next`/`_feedback` 每次返回新 dict），行为完全等价，220/220 通过证实无消费者依赖对象身份。仅与 Dev Notes"不顺带重构"措辞冲突，非正确性问题。后续可回退或保留，不影响后续 Story 或集成。
- **P2-4 → `defer`**：`_PayloadWithSourceRefs` 机制正确且被测试锁定（payload 恰好 6 字段、顶层 `source_refs` 非空），但 dict 子类覆写 `.get()` 的意图不在代码中自解释。建议补一行 docstring 说明"为何 source_refs 不进 payload 字段集（AC1 要求 payload 只含 6 字段）而由 commit.py:173 投影到顶层"。非阻塞。
- **P2-5 → `fix-before-integration`**：validator 不强制 `source_refs` 非空是 pre-existing 缺口（`event_validation.py` 属 2-1，本 Story 按 AC5 不得改）。本 Story 的 AC1 范围限定为"显式冲突信号驱动"，显式夹具提供非空 `source_refs`，测试 `test_runtime_gap_repair.py:215` 断言 `assertGreater(len(source_refs), 0)` 成立，故 AC1 满足。该缺口在真实 ConflictAgent（6-7 done → 3-8 真实模型）接入前必须补齐，否则空 `source_refs` 的 conflict 草稿会被静默提交。可能与 `PHASE-ISSUE-025`（标记 RESOLVED）的"source_refs 非空策略校验"子项范围有关，建议状态登记或后续审计评估是否需重开/新增 issue。不影响本 Story 登记 done。
- **P2-6 → `fix-before-next-story`**：写命令会话不存在时 `SessionNotFoundError` 穿透、损坏事件流 `StateReplayError` 穿透，均按 AC2/Task 2.1 设计（保持 storage corruption 可见、不伪装无会话）。这些穿透异常的 CLI 侧展示与容错属 7-2 范围（7-2 已 in-progress，恢复 Task 2-6 时须处理）。7-2 是下一个恢复的 Story，故分类 `fix-before-next-story`。不影响本 Story 登记 done。
- **P2-7 → `fix-before-integration`**：detect 信号 `content.conflicts` 是本 Story 显式选择（Dev Notes `P2-O1`），默认 `FakeAgentHarness` 不产该字段故不误触（AC7 满足）。真实 ConflictAgent（6-7）必须产出 `content.conflicts`（非空 dict 列表）才能触发 detect；若 6-7 产出异形信号，detect 会静默不触发。这是 6-7/真实模型接入前须满足的契约，分类 `fix-before-integration`。不影响本 Story 登记 done。

---

## AC Trace Matrix：每条 AC 对应代码、测试、证据

| AC | Verdict | 代码证据 | 测试证据 |
| --- | --- | --- | --- |
| **AC1** conflict_detected 编排可达（显式冲突信号） | SATISFIED | `runtime.py:172-180`（`_handle_submit_answer` 在 feedback 成功后调 `_handle_conflict_detect`）；`runtime.py:209-241`（detect 步：ConflictAgent task→`run_agent_task`→`validate_agent_draft`→`review_draft`→accepted 才提交）；`runtime.py:225`（detect 信号=`_items(_obj(draft,"content"),"conflicts")`，非默认 `conflict_items`）；`runtime.py:243-258`（`_commit_conflict_detected` 构造 `DomainEvent(event_type="conflict_detected")` + `_PayloadWithSourceRefs`）；`runtime_support.py:115-124`（`_conflict_detected_payload` 恰好 6 字段，对齐 `events.schema.json:84-91`）；`commit.py:29`（`conflict_detected` 不在 `_DIRECT_COMMIT_EVENT_TYPES`，须 review 证据）、`commit.py:107-117`（accepted review 交叉校验）、`commit.py:173`（`source_refs` 投影到事件顶层）；`state_rebuilder.py:144-145`（`conflict_detected→fact_conflict` 状态效应，既有逻辑未改） | `tests/test_runtime_gap_repair.py:189-217`：事件序列 `[session_created, answer_submitted, feedback_generated, conflict_detected]`（:203-205）、payload 恰好 `[conflict_id, evidence, options, impact_summary, draft_id, review_id]`（:208-211）、顶层 `source_refs` 非空（:212-215）、重建态 `blocking_issue=fact_conflict`（:217）；用 `ExplicitConflictHarness`（非默认 `FakeAgentHarness`） |
| **AC2** "无活跃模拟"只读视图由 Runtime 产出 | SATISFIED | `runtime.py:101-108`（`evaluate_state` 仅 `except SessionNotFoundError`，仅对 `read_only_menu`/`exit_or_resume_display` 短路为 `READ_ONLY`，不调 `StateGuard.evaluate` 以避 `_parse_lifecycle_state(None)` 抛错 `state_guard.py:77-80`；写命令 `raise` 穿透）；`runtime.py:40`（仅 import `SessionNotFoundError`，未 import `StateReplayError`）；`runtime.py:86-87`（`_no_active_session` 命中→`_no_active_view()`）；`runtime.py:331-349`（`_no_active_view` 产 `lifecycle_state=None`/`session_id=None`/`blocking_issue=None`/`state_decision=ReadOnly`/`message="当前没有活跃模拟。"`/`allowed_actions=[view_history, view_story_library, exit]`）；`cli_view_model.schema.json:52-63`（`lifecycle_state` 允许 null） | `tests/test_runtime_gap_repair.py:256-286`：用真实 `MemoryReadAdapter`（`RealNoActiveMemory:52-60`），`create_session` 前 `/menu`，断言 `validate_cli_view_model(view)==[]`、`lifecycle_state=None`、`session_id=None`、`blocking_issue=None`、`state_decision=ReadOnly`、`message="当前没有活跃模拟。"`、`allowed_actions=[view_history, view_story_library, exit]`、`render_menu(view)` 含"开始新模拟" |
| **AC3** 回归测试用真实命令序列证明两路径可达，解除 7-2 AC3 阻塞 | SATISFIED | 见 AC1/AC2 路径 | `tests/test_runtime_gap_repair.py:189-233`（冲突路径 + `fact_conflict` 态阻塞 `submit_answer`/`finish_intent`/`report_request_candidate` :228-230，`conflict_resolution_candidate`→Allowed + `conflict_resolved` + `blocking_issue=None` :231-233，对齐 `test_event_store_replay_rebuild.py:218-233` toggle 语义）；`:256-286`（无活跃 `/menu` 真实到达）；全部 `handle_raw_command` 真实命令序列 + `tempfile.TemporaryDirectory()` 隔离 |
| **AC4** 不破坏 1-5 现有闭环与边界 | SATISFIED | 10 步编排不变（`runtime.py:81-90`，detect 是 `_handle_submit_answer` 内子步 :180）；Blocked/ReadOnly 短路（:84-89）；accepted→二次 StateGuard（经 `commit_domain_event` `commit.py:121-135`）；retryable 最多 1 次（`runtime.py:184-207`、`211-241` 均 `range(2)`）；blocking_error 不提交（:204-205）；禁止字段 draft 初检先于 Reviewer（:187-189、:222-224）；resolve 仍产 `conflict_resolved`（`runtime.py:280-281` + `runtime_support.py:47`，detect 走独立 `_commit_conflict_detected` :243-251，无误路由）；CliViewModel 无禁止字段（:320-329、:340-348）；Runtime 不生成自然语言正文（`_no_active_view` 的"当前没有活跃模拟。"是 UI 状态文案，对齐 `fake_runtime.py:86-106` 目标形状，非 Agent 正文） | `tests.test_runtime_full_closed_loop`、`tests.test_runtime_real_eventstore`（含 :175-178 无冲突序列）持续通过；`tests/test_runtime_gap_repair.py:232`（resolve→`conflict_resolved` 非 `conflict_detected`）；全量 220/220 |
| **AC5** 控制边界与契约不破坏 | SATISFIED | `git diff HEAD --stat` 对 `state_guard.py`/`command_router.py`/`validation_gate.py`/`commit.py`/`state_rebuilder.py`/`memory_read_adapter.py`/`events.schema.json`/`state.schema.json`/`cli_view_model.schema.json`/`cli/*` 均为空（本 Story 未改）；GAP 2 在 Runtime 层捕获（`runtime.py:101-108`），未改 StateGuard 接受 `lifecycle_state=None`（`state_guard.py:77-80` 仍抛 `StateGuardConfigError`）；未直接调 `WorkspaceStore.append_event`（boundary scan 无匹配） | `python -B -m superinterviewer.contracts.validate` → `"ok": true`；no-excuse/boundary/forbidden 扫描清 |
| **AC6** 全量回归绿灯 | SATISFIED | — | `python -B -m unittest discover -s tests -p "test_*.py" -q` → 220/220 OK；聚焦 6 模块 → 50/50 OK；`tests.test_runtime_gap_repair` → 3/3 OK |
| **AC7** 默认无冲突路径保持可用（与 AC1 互补） | SATISFIED | `runtime.py:225`（`if not _items(_obj(draft,"content"),"conflicts"): return feedback_view`）；默认 `FakeAgentHarness` 的 conflict content（`fake_harness.py:96-104`）有 `conflict_items` 但**无** `conflicts` 字段 → `_items(content,"conflicts")==[]` → 不提交、返回 feedback 视图；`runtime_support.py:47`（`_event_type("conflict")→"conflict_resolved"` 映射不改，detect 走独立路径） | `tests/test_runtime_gap_repair.py:235-254`（默认 `runtime_for` 装配，断言序列 `[session_created, answer_submitted, feedback_generated]` 无 `conflict_detected`，`lifecycle_state=in_progress`、`blocking_issue=None`）；既有 `tests/test_runtime_real_eventstore.py:175-178`、`tests/test_session_interaction_loop_integration.py:79-82` 无冲突断言持续成立 |

---

## Boundary Check：逐条核对控制边界

### FA-INV 不变量（`final-architecture-v1.md:251-260`）

| 不变量 | 核对 | 结论 |
| --- | --- | --- |
| FA-INV-01 Runtime 唯一 CONTROL_PLANE | `conflict_detected` 提交与 `blocking_issue` 设置均由 Runtime 完成（`runtime.py:243-258` commit；`state_rebuilder.py:144-145` 事件效应设置 blocking_issue，非 Skill）；无活跃视图由 Runtime 产出（`runtime.py:331-349`），CLI 不伪造 | PASS |
| FA-INV-02 Runtime 唯一 STATE OWNER | 状态仅由事件重放产生（`commit_domain_event`→append→rebuild）；Runtime 是唯一提交入口 | PASS |
| FA-INV-03 Runtime 唯一 FLOW OWNER | detect 编排步在 Runtime（`_handle_conflict_detect`），ConflictAgent/Reviewer 仅返回 draft/review | PASS |
| FA-INV-04 Agent 只拥有 EXECUTION | ConflictAgent 返回 `AgentDraft(conflict)`，经 `validate_agent_draft`+`review_draft` 后由 Runtime 决策提交 | PASS |
| FA-INV-05 Tool Router 只拥有 TOOL ACCESS | 本 Story 不涉工具 | N/A（无违反） |
| FA-INV-06 Memory 只拥有 MEMORY | Runtime 捕获 `MemoryReadAdapter` 抛出的 `SessionNotFoundError`；无活跃短路在 Runtime 层，不让 Memory 做控制决策 | PASS |
| FA-INV-07 Policy 由 Runtime 强制，Reviewer 只返回结果 | Reviewer 返回 `ReviewResult`；Runtime 仅在 `accepted` + 显式 `conflicts` 信号时提交 | PASS |
| FA-INV-08 框架输出须降级为 AgentDraft/ToolResult/ReviewResult 再经 Runtime 决策 | ConflictAgent→AgentDraft、Reviewer→ReviewResult，Runtime 决策 | PASS |
| FA-INV-09 events.jsonl 是事实源，state.json 可重建 | `conflict_detected` 经 `commit_domain_event` append 到 events.jsonl；state 由重放生成 | PASS |
| FA-INV-10 fact_conflict 是正交阻塞标记，非第四态 | `state_rebuilder.py:144-145` 仅设 `blocking_issue`，不动 `lifecycle_state`（保持 `in_progress`） | PASS |

### Story 硬边界（`1-5-runtime-gap-repair.md:11-16, 131-143`）

| 边界 | 核对 | 结论 |
| --- | --- | --- |
| 不改 `state_guard.py`/`command_router.py`/`validation_gate.py`/`commit.py`/`state_rebuilder.py`/`memory_read_adapter.py`/三份 schema/`cli/*` 内部实现 | `git diff HEAD --stat` 对这些文件均为空；仅 `import` 调用 | PASS |
| 不让 CLI 构造/伪造 `lifecycle_state=None` | `_no_active_view` 在 Runtime 产出；`session_loop.py`/`renderer.py`/`fake_runtime.py` 本 Story 未改 | PASS |
| detect↔resolve 不互错路由 | detect→`conflict_detected`（`runtime.py:251` 直接构造）；resolve→`conflict_resolved`（`runtime_support.py:47` 映射不改）；测试 `:232` 验证 | PASS |
| 不直接调 `WorkspaceStore.append_event` | boundary scan `rg "WorkspaceStore\.append_event\|append_event\("` 无匹配；均经 `commit_domain_event` | PASS |
| Runtime 不生成自然语言正文 | 冲突 `evidence`/`options`/`impact_summary` 来自 `AgentDraft.content`（`runtime_support.py:115-124`）；`_no_active_view` 的 message 是 UI 状态文案（对齐 fake_runtime 目标形状） | PASS |
| 不改 `RealStoreMemoryAdapter`（`test_runtime_real_eventstore.py:37-54`） | 该文件 `git diff` 为空；GAP 2 测试用真实 `MemoryReadAdapter`（`RealNoActiveMemory` 包装） | PASS |
| 不改 7-2 正文与 `tests/test_session_interaction_loop_integration.py` 现有 5 用例 | 本 Story 未改这两处（7-2 的改动归 7-2） | PASS |
| 不回滚 `1-5-runtime-full-closed-loop` done | `sprint-status.yaml:43` 仍 `done`；本 Story 独立 key `1-5-runtime-gap-repair` | PASS |
| GAP 2 不得改 StateGuard 接受 `lifecycle_state=None` | `state_guard.py:77-80` 未改；Runtime 层短路（`runtime.py:101-108`） | PASS |
| 只捕获 `SessionNotFoundError`；`StateReplayError` 不泛化为无活跃 | `runtime.py:40` 仅 import `SessionNotFoundError`；`evaluate_state` 仅 `except SessionNotFoundError`；`StateReplayError` 穿透 | PASS |

---

## Test Evidence：测试命令和结果

| 命令 | 结果 |
| --- | --- |
| `python -B -m unittest tests.test_runtime_gap_repair -v` | 3/3 OK（`test_submit_answer_commits_conflict_detected_when_explicit_conflict_signal_exists`、`test_submit_answer_keeps_default_fake_harness_on_no_conflict_path`、`test_menu_before_create_returns_no_active_view_from_runtime`） |
| `python -B -m unittest tests.test_runtime_full_closed_loop tests.test_runtime_real_eventstore tests.test_session_interaction_loop_integration tests.test_event_store_replay_rebuild tests.test_state_guard tests.test_cli_shell_fake_runtime -q` | 50/50 OK |
| `python -B -m unittest discover -s tests -p "test_*.py" -q` | 220/220 OK |
| `python -B -m superinterviewer.contracts.validate` | `"ok": true` |
| `check-no-excuse-rules.py runtime.py runtime_support.py tests/test_runtime_gap_repair.py` | no violations in 3 file(s) |
| `rg "WorkspaceStore\.append_event\|append_event\(" runtime.py runtime_support.py` | 无匹配 |
| `rg "Any\|type: ignore\|except Exception\|except BaseException" runtime.py runtime_support.py tests/test_runtime_gap_repair.py` | 无匹配 |

> 测试在当前工作区（含 7-2 进行中改动）上执行。本 Story 改动自洽：隔离看，`runtime.py`/`runtime_support.py` 的修改不依赖 7-2 的 CLI 改动；7-2 的改动是新增 `test_session_interaction_loop_integration`（5 用例）与 `session_loop.py` 接线，不掩盖本 Story 回归（7-2 对 `test_cli_shell_fake_runtime.py` 的放宽仅涉及 `session_loop.py` 的 import 边界，不涉 CliViewModel 禁止字段断言，1-5 AC4 禁止字段仍由该测试与 `test_runtime_full_closed_loop` 共同守护）。Dev Agent Record 称 220/220，与本次实测一致（7-2 dev 时 217 → 本 Story +3 = 220）。

---

## Status Consistency：Story 状态、sprint-status、Dev Agent Record、File List、story-index 一致性

| 维度 | 状态 | 一致性 |
| --- | --- | --- |
| Story 正文 `Status` | `review`（`1-5-runtime-gap-repair.md:7`） | — |
| `sprint-status.yaml` | `1-5-runtime-gap-repair: review`（`:44`） | 与正文一致 ✓ |
| Dev Agent Record | 完整：Agent Model（GPT-5 Codex）、Conditional Preflight Triage（GO，P1-R1 误注、P2-O1/O2）、Debug Log（红/绿/聚焦/全量/契约/no-excuse/LSP/boundary/forbidden）、Issue Handling、Completion Notes、Suggested Ledger、File List、Change Log | 完整 ✓ |
| File List | `runtime.py`、`runtime_support.py`、`tests/test_runtime_gap_repair.py`、本 Story .md、`sprint-status.yaml`（`:293-297`） | 与 `git diff` 实际代码足迹吻合（本 Story 仅这 3 个代码文件 + 文档）✓ |
| `story-index.md` | 本 Story 显示 `ready-for-dev`（`:43`） | **滞后**（正文/sprint 已 `review`）→ P2-1 `fix-during-status-registration`（非门禁，不阻塞 done） |
| 台账 `phase-issue-ledger.md` | `PHASE-ISSUE-001` 仍 `OPEN`（PROCESS-GATE-ALL）；本 Story Dev Agent Record 称未直接改台账 | 工作区中台账的 diff 全部来自 7-1 done-registration（PHASE-ISSUE-007/019 RESOLVED + 3 行追加，均 `8f507df`），**非本 Story 改动**，与 Dev Agent Record 声明一致 ✓ |
| 工作区归属 | 混合：本 Story 改动 + 7-2 进行中改动 + 多份历史 done-registration .md 批量编辑，均未提交 | P2-2 `fix-during-status-registration`（状态登记须仅把 3 个代码文件归属本 Story） |
| Tasks 勾选 | Task 1（1.1-1.5）、Task 2（2.1-2.3）、Task 3（3.1/3.1b/3.2/3.3/3.4）、Task 4（4.1-4.4）全部 `[x]` | 与实现一致 ✓（Task 3.4 选 `event_type_override`/直接构造方案，`test_output_type_mapping_uses_event_schema_names` 未改，`_event_type` 映射不动，与 Dev Notes 推荐一致） |
| 前置依赖 | `1-5-runtime-full-closed-loop`/`1-1`/`1-2`/`1-4`/`2-2`/`5-1`/`3-1~3-5`/`0-2`/`0-8` 均 `done`（`sprint-status.yaml`）；产物存在；接口匹配（测试通过证实） | ✓ |

**story-index 门禁判定**：`story-index.md` 文件头自声明"只做索引与状态展示，不修改任何 EPIC/Contract 或 Story 正文内容"，非执行门禁；`sprint-status.yaml` 为权威状态源。故 story-index 滞后仅为快照问题，分类 `fix-during-status-registration`，不影响真实执行门禁。

---

## Ledger Issue Review：台账问题处理核验

### PHASE-ISSUE-001（PROCESS-GATE-ALL）

- **绑定关系**：`PROCESS-GATE-ALL`，每个 Story 的 `done registration` 都必须检查（台账 §1）。
- **Story 处理**：Dev Agent Record（`:258-259`、`:275`、`:289`）正确识别并分类为 `DEFERRED_NON_BLOCKING`（仅阻断 `review -> done` 登记，不阻断 dev/review），明确要求登记时引用复审 `PASS`/`Done Eligibility=YES`/`Allowed Status Transition=review -> done` 证据标准。
- **证据**：本次复审（本报告）即提供该证据标准——`Verdict：PASS`、`Done Eligibility：YES`、`Allowed Status Transition：review -> done`、`P0 Count：0`、`P1 Count：0`。Story 未声称在 dev/review 阶段关闭该 Issue，仅声明登记阶段引用证据标准，处理合规。
- **是否允许状态进入 done**：**允许**。该 Issue 作为 PROCESS-GATE-ALL 保持 `OPEN`（台账 §2/§5 规则：跨 Story 门禁，后续 Story 仍需逐次检查），不阻断本 Story 登记 done，前提是登记时引用本复审证据标准。
- **台账建议更新**：状态登记代理在 `1-5-runtime-gap-repair` 的 done-registration 报告中追加一行，引用本复审路径与本报告的 `PASS`/`Done Eligibility=YES`/`Allowed Status Transition=review -> done`；`PHASE-ISSUE-001` 状态保持 `OPEN`（PROCESS-GATE-ALL 属性不变）。

### 其他 Issue

- 本 Story 正文 `归属 Story` 列无其他 Issue 绑定；台账中 `PHASE-ISSUE-002~028` 均绑定到其他 Story（1-1/1-2/1-3/1-4/2-1/5-1/5-2/7-1/3-5 等）或为 6-x/4-1 待办，与本 Story 无关 → 标记 `OUT_OF_SCOPE`，不要求本 Story 修。
- P2-5（`source_refs` 非空 validator 缺口）可能与 `PHASE-ISSUE-025`（标记 RESOLVED）的"source_refs 非空策略校验"子项范围相关，建议后续审计/状态登记评估是否需重开或新增 Issue——但这不影响本 Story 登记 done。

---

## Required Fixes：给修复代理的最小修复清单

**无 P0/P1，无必须修复项。** 本 Story 可直接进入状态登记。

可选（非阻塞，按 P2 Disposition 分类处理）：
1. （P2-1/P2-2，`fix-during-status-registration`）状态登记时：同步 `story-index.md` 本 Story 为 `done`；提交/登记时仅把 `runtime.py`/`runtime_support.py`/`tests/test_runtime_gap_repair.py` + 本 Story .md + `sprint-status.yaml` 归属本 Story，7-2 的 CLI/test 改动归 7-2。
2. （P2-4，`defer`）后续可为 `_PayloadWithSourceRefs` 补一行 docstring 说明"source_refs 不进 payload 字段集（AC1）、由 commit.py:173 投影到顶层"。
3. （P2-5，`fix-before-integration`）真实 ConflictAgent/6-7 接入前，在 `event_validation.py` 落地 `x-source-refs-policy.required_non_empty_for`。
4. （P2-6，`fix-before-next-story`）7-2 恢复 Task 2-6 时，在 CLI 层处理穿透的 `SessionNotFoundError`（写命令）/`StateReplayError`（损坏事件流）的展示与容错。
5. （P2-7，`fix-before-integration`）6-7 须保证真实 ConflictAgent 产出 `content.conflicts` 形状。

---

## Status Registration Handoff：给状态登记代理的结论

- **Story Key**：`1-5-runtime-gap-repair`
- **Review Verdict**：`PASS`
- **Done Eligibility**：`YES`
- **P0 Count**：0
- **P1 Count**：0
- **P2 Count**：7
- **P2 Disposition Summary**：
  - P2-1 story-index 快照滞后 → `fix-during-status-registration`
  - P2-2 工作区归属混合（7-2 + 历史 done-registration 未提交） → `fix-during-status-registration`
  - P2-3 `_view` 附带重构（行为等价） → `defer`
  - P2-4 `_PayloadWithSourceRefs` 缺 docstring → `defer`
  - P2-5 `source_refs` 非空 validator 未落地（pre-existing） → `fix-before-integration`
  - P2-6 写命令/`StateReplayError` 穿透到 CLI（按 AC2 设计） → `fix-before-next-story`
  - P2-7 detect 信号 `content.conflicts` 对 6-7 的前向契约 → `fix-before-integration`
- **Blocking Codes**：无
- **Allowed Status Transition**：`review -> done`

> 依据：`Verdict：PASS` 且 `Done Eligibility：YES` 且 `P0 Count：0` 且 `P1 Count：0`，故允许 `Allowed Status Transition：review -> done`。登记时须引用本复审证据标准满足 `PHASE-ISSUE-001`（PROCESS-GATE-ALL）要求；该 Issue 保持 `OPEN`。

---

## 附：并行对抗复审结论摘要

- **Acceptance Auditor**：AC1-AC7 全部 SATISFIED；无 P0；对 `session_loop.py` 工作区修改提候选 P1，但同时确认"appears to be from concurrent 7-2 work, not from this story's declared changes"且"AC5's explicit file list does not include cli/session_loop.py, so AC5 is technically satisfied"。主审裁定：属 7-2 工作，非本 Story P1，降级 P2-2。
- **Edge Case Hunter**：No P0, No P1，PASS 结论成立。逐项验证 `_PayloadWithSourceRefs` 序列化（payload 恰好 6 字段、顶层 source_refs 非空）、`accepted_review` 状态（无 stale 覆盖）、`conflict_detected` 在 `submit_answer_candidate` 下的二次 StateGuard（通过）、`StateReplayError` 穿透（按 AC2 设计）、写命令穿透（按设计）、禁止文件 `git diff` 为空、detect↔resolve 无误路由、无 `except Exception/Any/type:ignore`。登记 5 条 P2（与本报告 P2-3~P2-7 对应），均不阻塞 done。
