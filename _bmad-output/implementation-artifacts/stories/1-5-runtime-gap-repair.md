---
baseline_commit: 8f507dfa7c3eb83ac564a6aa85c962942b0ba2ab
---

# Story 1-5: Runtime Gap Repair（补齐 7-2 发现的两个 Runtime 缺口）

Status: done

> **背景与来源**：本 Story 不是对 `1-5-runtime-full-closed-loop`（已 `done`）的回滚或重做，而是其**收尾 follow-up**。问题分析报告 `_bmad-output/implementation-artifacts/audits/plan/1-7-blocked-audit.md` 结论：7-2（`BLOCKED_UPSTREAM_RUNTIME_GAP`）被阻塞的真因是 1-5 Runtime 漏了两段编排——(1) `conflict_detected` 事件提交步（契约/状态机/设计文档三重规定但未实现）；(2) "无活跃模拟"（`lifecycle_state=None`）只读视图语义。7-2 禁止改 `runtime.py`、禁止 CLI workaround，故分类正确，需新 Story 在 Runtime 层修。7-2 的 Dev Agent Record（`7-2-session-interaction-loop-integration.md:191`）已明确建议本 follow-up。
>
> **硬边界（用户指令）**：
> 1. **不改 CLI 补偿**——`superinterviewer/cli/session_loop.py`、`renderer.py`、`fake_runtime.py` 的生产语义不动；`fake_runtime.py` 仍保留作 7-1 单元测试隔离夹具。
> 2. **不改 7-2 伪造通过**——`7-2-*.md` 正文与 `tests/test_session_interaction_loop_integration.py` 现有 5 个用例不动；本 Story 只证明两条路径可达，从而**解除** 7-2 的 AC3 阻塞，7-2 的 Task 2-6 由其自身后续恢复。
> 3. **不回滚 1-5 done 状态**——`1-5-runtime-full-closed-loop` 保持 `done`；本 Story 是独立 Story key `1-5-runtime-gap-repair`。
> 4. **最小范围**——只补两段编排 + 回归测试；不顺带重构、不扩 Story 范围、不修改已 `done` 的上游模块内部实现。

## Story

作为 SuperInterviewer 的 **Runtime 编排补全实现者**，
我想要在 `SuperInterviewerRuntime.handle_raw_command` 的 `submit_answer` 闭环中、于 `feedback_generated` 之后补上 ConflictAgent 冲突检测编排步（经 Reviewer 审查后提交 `conflict_detected`），并让 Runtime 对"会话不存在"的只读命令产出 `lifecycle_state=None` 的只读 `CliViewModel`，
以便 `blocking_issue=fact_conflict` 与"无活跃模拟"这两个状态能被**真实命令序列**驱动到达（而非 CLI 伪造或测试夹具伪装），从而解除 7-2 的 `BLOCKED_UPSTREAM_RUNTIME_GAP`，让 7-2 AC3 的五状态真实闭环可恢复验证。

## Acceptance Criteria（验收标准）

1. **AC1 — `conflict_detected` 编排可达（主缺口）**：给定真实 `WorkspaceStore` + 真实/_fake Agent harness 闭环，**以显式冲突信号驱动**（显式冲突夹具或冲突上下文触发 ConflictAgent 检出冲突；不得依赖默认 `FakeAgentHarness` 的无条件 `conflict_items` 作为 detect 信号——见 AC7），执行真实命令序列 `create_session → submit_answer` 后，`events.jsonl` 必须按顺序包含 `session_created`、`answer_submitted`、`feedback_generated`、`conflict_detected` 四个事件；`conflict_detected` 的 **payload 只含** `conflict_id`/`evidence`/`options`/`impact_summary`/`draft_id`/`review_id` [Source: events.schema.json#x-payload-required-fields.conflict_detected, 84-91行]；最终 **`DomainEvent.source_refs` 顶层非空**（`source_refs` 是 DomainEvent 顶层字段，不是 payload 字段；runtime 仅以 `payload["source_refs"]` 作内部过渡，由 `commit.py:173` 投影到事件顶层）[Source: events.schema.json#x-source-refs-policy.required_non_empty_for, 26行][Source: events.schema.json#required/properties.source_refs, 153,240-245行][Source: commit.py:173]；重建后的 `SessionState.blocking_issue` 必须为 `fact_conflict`（由 `state_rebuilder` 既有逻辑生效，本 Story 不改 state_rebuilder）[Source: state_rebuilder.py:144-145]。该 `conflict_detected` 必须由 Runtime 在 `feedback_generated` **之后**编排 ConflictAgent、经 Reviewer 审查 `accepted` 后提交——Skill 绝不自己设置 `blocking_issue` [Source: contraction.md#567 conflict_detected payload+state effect, 567行][Source: control_matrix.md#C-20, 45行][Source: final-architecture-v1.md#5 最终不变量, 247-260行]（`6-7-skill-content-fact-conflict-v1.md` 当前 `ready-for-dev`、未 done，仅作辅助参考，见 Dev Notes 契约不变量）。
2. **AC2 — "无活跃模拟"只读视图由 Runtime 产出（次缺口）**：给定会话不存在（`read_state` 抛 `SessionNotFoundError`），执行只读命令 `/menu`（`command_role=read_only_menu`）或 `/exit`（`command_role=exit_or_resume_display`）时，Runtime 必须捕获 `SessionNotFoundError` 并返回 `lifecycle_state=None`、`session_id=None`、`blocking_issue=None`、`state_decision=ReadOnly`、`message="当前没有活跃模拟。"` 的 `CliViewModel`（结构对齐 `fake_runtime._no_active`，使 `renderer` 的 `case None` 分支可渲染"开始新模拟"）[Source: fake_runtime.py:86-106][Source: renderer.py:50-53]。该视图必须由 **Runtime** 产出，CLI（`session_loop.py`）不构造、不伪造 `lifecycle_state=None`；`lifecycle_state=None` 是 schema 合法值 [Source: cli_view_model.schema.json:52-63]。**只捕获 `SessionNotFoundError`**；`StateReplayError` 不得泛化为"无活跃模拟"（见 Task 2.1：仅允许精确匹配空事件流变体，其余保持失败可见，避免掩盖 storage corruption）。
3. **AC3 — 回归测试用真实命令序列证明两条路径可达，并解除 7-2 AC3 阻塞**：新增回归测试（`tests/test_runtime_gap_repair.py` 或同等命名），用 `handle_raw_command` 真实命令序列（`tempfile.TemporaryDirectory()` 隔离工作区）证明：(a) AC1 的 `conflict_detected` 路径可达且 `blocking_issue=fact_conflict`；(b) `fact_conflict` 态下后续 `submit_answer`/`finish_intent`/`report_request_candidate` 被 StateGuard `Blocked`，而 `conflict_resolution_candidate` 被 `Allowed` 且提交 `conflict_resolved` 后 `blocking_issue=None`（对齐 `test_event_store_replay_rebuild.py:218-233` 的 toggle 语义）[Source: test_event_store_replay_rebuild.py:218-233][Source: test_state_guard.py:126-142]；(c) AC2 的"无活跃模拟"路径在 `create_session` 之前由 `/menu` 真实到达。测试通过即等价解除 7-2 AC3 中 Task 2.1（无活跃模拟）与 Task 2.3（fact_conflict）的不可达阻塞。
4. **AC4 — 不破坏 1-5 现有闭环与边界**：1-5 的全部既有 AC 继续成立——10 步提交顺序、Blocked/ReadOnly 短路、`accepted` 后二次 StateGuard、`retryable_error` 最多 1 次重试、`blocking_error` 不提交、含禁止字段 AgentDraft 被初检拒绝（初检先于 Reviewer）、CliViewModel 禁止字段（`event_type`/`state_change`/`DomainEvent`/`hidden_chain_of_thought` 等）不出现、Runtime 不生成自然语言正文 [Source: 1-5-runtime-full-closed-loop.md#Acceptance Criteria, 17-27行]。`conflict_resolution_candidate` 的既有 resolve 路径仍提交 `conflict_resolved`（不得误路由到 `conflict_detected`）。
5. **AC5 — 控制边界与契约不破坏**：不修改 `state_guard.py`（1-1）、`command_router.py`（1-2）、`validation_gate.py`（1-3）、`commit.py`（1-4）、`state_rebuilder.py`（2-2）、`events.schema.json`/`state.schema.json`/`cli_view_model.schema.json`（0-2/0-3/0-8）、`memory_read_adapter.py`（5-1）的内部实现——只 `import` 调用。GAP 2 必须在 Runtime 层捕获异常，**不得**通过修改 StateGuard 使其接受 `lifecycle_state=None`（StateGuard 在 read-only 短路前先解析 `lifecycle_state`，改它会触 1-1 回归）。`python -B -m superinterviewer.contracts.validate` 仍返回 `ok=true`。
6. **AC6 — 全量回归绿灯**：`python -B -m unittest discover -s tests -p "test_*.py" -q` 全量通过；`tests.test_runtime_full_closed_loop`、`tests.test_runtime_real_eventstore`、`tests.test_session_interaction_loop_integration`、`tests.test_event_store_replay_rebuild`、`tests.test_state_guard`、`tests.test_cli_shell_fake_runtime` 全部仍通过。
7. **AC7 — 默认无冲突路径保持可用（与 AC1 互补）**：在**默认无冲突信号**的 harness 配置下（即未注入显式冲突夹具/冲突上下文），真实命令序列 `create_session → submit_answer → /done → report_request_candidate` 仍产出事件序列 `answer_submitted → feedback_generated → session_ended → report_generated`，**不出现 `conflict_detected`**；`feedback_generated` 后 Runtime 即返回 feedback 视图（状态保持 `in_progress`），不提交冲突事件。`conflict_detected` 只能由**显式冲突夹具/冲突上下文**触发，**不得**依赖当前 `FakeAgentHarness` 对 `output_type="conflict"` 无条件返回 `conflict_items`（`fake_harness.py:96-104`）作为默认 detect 信号——detect 步的提交条件必须是默认 `FakeAgentHarness` 输出不满足的信号（或默认路径装配使用 no-conflict harness 配置），以确保 `tests/test_runtime_real_eventstore.py:175-178` 与 `tests/test_session_interaction_loop_integration.py:79-82` 的既有无冲突断言在不改动的前提下继续成立 [Source: tests/test_runtime_real_eventstore.py:175-178][Source: tests/test_session_interaction_loop_integration.py:79-82]。

## Tasks / Subtasks（任务/子任务）

- [x] Task 1：GAP 1 — `conflict_detected` 编排步（AC: 1, 4, 5, 7）
  - [x] 1.1 在 `runtime_support.py` 新增 `_conflict_detected_payload(content, draft_id, review_id) -> JsonObject`，产出 `{conflict_id, evidence, options, impact_summary, draft_id, review_id}`（字段顺序与 `events.schema.json:84-91` 一致；`evidence`/`options` 为 list，从 conflict draft 的 `conflict_items[].evidence_refs` 与 `resolution_options[]` 派生）
  - [x] 1.2 在 `runtime.py` 的 `_event`（209-227行）新增 `conflict_detected` 分支：`elif event_type == "conflict_detected": payload = _conflict_detected_payload(content, draft_id, review_id)`；并区分 detect/resolve——保留 `_event_type("conflict")->"conflict_resolved"`（resolve 路径不动），detect 路径通过显式 `event_type` 覆盖产出 `conflict_detected`（推荐给 `_event` 增加可选 `event_type_override: str | None = None`，或在 detect 步直接构造 `DomainEvent`；二者择一，不得破坏 resolve 路径）
  - [x] 1.3 在 `runtime.py` 的 `_handle_submit_answer`（145-150行）中，于 `_handle_reviewed_agent`（feedback）成功提交 `feedback_generated` 且 `state_decision=Allowed` 之后，新增 ConflictAgent **detect** 步：构造 `AgentTask(agent_id="ConflictAgent", skill_id="fact_conflict_v1", output_type="conflict")` → `run_agent_task` → `RuntimeValidationGate.validate_agent_draft` → `review_draft`；若 `accepted` 且 draft **显式检出冲突**（detect 信号必须是非默认信号——见 AC7：不得用 `content.conflict_items` 非空作为信号，因 `FakeAgentHarness` 无条件返回非空 `conflict_items`（`fake_harness.py:96-104`），会误触默认路径；推荐用 6-7 output schema 的 `content.conflicts` 非空、或显式冲突夹具提供的冲突标记作为信号），提交 `conflict_detected`；若 `accepted` 但无显式冲突信号，**不提交**、返回 feedback 视图（状态保持 `in_progress`）。默认 `FakeAgentHarness`（`runtime_for` 装配，被 `test_runtime_real_eventstore`/`test_session_interaction_loop_integration` 复用）不得触发 `conflict_detected`
  - [x] 1.4 确保 `commit_domain_event` 对 `conflict_detected` 的二次 StateGuard 通过：提交时 `current_state` 仍为 `in_progress`/`blocking_issue=None`（`submit_answer_candidate` → `Allowed`），提交后重建态为 `fact_conflict`；`accepted_review_id` 与 `review` 由 `review_draft` 已设置的 `self._accepted_review` 提供（见 `runtime.py:109-111,113-125`，`commit.py:107-117`）
  - [x] 1.5 detect 步的 `retryable_error`/`blocking_error`/校验失败处理与 `_handle_reviewed_agent` 一致（不提交、返回阻塞视图）；不得在 detect 步生成自然语言正文
- [x] Task 2：GAP 2 — "无活跃模拟"只读视图（AC: 2, 5）
  - [x] 2.1 在 `runtime.py` 的 `evaluate_state`（77-82行）中，对 `read_only_menu`/`exit_or_resume_display` 命令，用 `try/except` **只捕获 `SessionNotFoundError`**（`session_store.py:19,59-63`，会话不存在——这是"无活跃模拟"的合法触发）；捕获后设置 `_last_state` 为无活跃状态（`lifecycle_state=None`、`session_id=None`、`blocking_issue=None`、`last_sequence=0`）并**直接返回 `StateDecision.READ_ONLY`，不调用 `StateGuard.evaluate`**（避免 `_parse_lifecycle_state(None)` 抛 `StateGuardConfigError`，见 `state_guard.py:45,77-80`）。**不得泛化捕获 `StateReplayError`**——它还代表事件流损坏（多 session 混入 `state_rebuilder.py:59`）、字段错误（`state_rebuilder.py:222,233`）、不支持的事件类型（`state_rebuilder.py:173`）等数据问题，吞成"无活跃模拟"会掩盖 storage corruption；如确需防御性处理空事件流，**只允许精确匹配** `StateReplayError(field="events", reason="event stream must contain at least one DomainEvent")`（`state_rebuilder.py:52`），其余 `StateReplayError` 必须让异常穿透保持失败可见
  - [x] 2.2 新增 `_no_active_view() -> CliViewModel`（或在 `handle_raw_command`/`_view` 增加无活跃分支），产出对齐 `fake_runtime._no_active`（`fake_runtime.py:86-106`）的视图：`schema_version="cli_view_model.v1"`、`session_id=None`、`lifecycle_state=None`、`blocking_issue=None`、`state_decision="ReadOnly"`、`allowed_actions=[view_history, view_story_library, exit]`、`message="当前没有活跃模拟。"`、其余字段与 `_view` 保持一致（`current_question=None`、`feedback_summary=None`、`next_actions=[]`、`report_path=None`、`story_deposit_summary` 空结构、`source_refs=[]`、`privacy_summary` 只读摘要）；该视图必须通过 `validate_cli_view_model`
  - [x] 2.3 在 `handle_raw_command`（64-71行）路由：当 `evaluate_state` 命中无活跃短路（`_last_state.lifecycle_state is None` 或专用标志）时，返回 `_no_active_view()` 而非通用 `_view`；确保 CLI（`session_loop.py`）零改动——`session_loop.run_cli_step` 仍只 `parse_raw_command → runtime.handle_raw_command → render_menu`
- [x] Task 3：回归测试（AC: 3, 7）
  - [x] 3.1 新增 `tests/test_runtime_gap_repair.py`，GAP 1 用例（**冲突路径**）：`runtime_for` 风格（真实 `WorkspaceStore` + `MemoryReadAdapter`/`RealStoreMemoryAdapter` + `ReviewerAgentFakeHarness`）+ **显式冲突夹具**（自定义 conflict-signaling harness 或注入含显式冲突信号的 conflict draft——不得直接复用 `FakeAgentHarness` 的无条件 `conflict_items`）驱动 `create_session → submit_answer`；断言 `events.jsonl` 事件类型序列含 `[..., feedback_generated, conflict_detected]`，`conflict_detected` payload 字段齐全（`conflict_id`/`evidence`/`options`/`impact_summary`/`draft_id`/`review_id`）且**事件顶层** `source_refs` 非空，重建态 `blocking_issue=fact_conflict`
  - [x] 3.1b GAP 1 用例（**默认无冲突路径**，AC7）：用 `runtime_for`（默认 `FakeAgentHarness`，不注入冲突夹具）驱动 `create_session → submit_answer`；断言事件序列为 `[session_created, answer_submitted, feedback_generated]`（**无 `conflict_detected`**），重建态 `lifecycle_state=in_progress`、`blocking_issue=None`——证明默认 `FakeAgentHarness` 不误触 detect 步，`test_runtime_real_eventstore.py:175-178` 与 `test_session_interaction_loop_integration.py:79-82` 的无冲突语义在本 Story 落地后仍成立
  - [x] 3.2 GAP 1 用例续：在 `fact_conflict` 态下 `submit_answer`/`finish_intent`/`report_request_candidate` 返回 `state_decision=Blocked`；`conflict_resolution_candidate` 返回 `Allowed` 且事件流追加 `conflict_resolved`、重建态 `blocking_issue=None`（镜像 `test_conflict_events_toggle_blocking_issue`）
  - [x] 3.3 GAP 2 用例：用**真实 `MemoryReadAdapter`（5-1）**（非 `RealStoreMemoryAdapter` 伪装夹具）装配 Runtime，在 `create_session` 之前执行 `/menu`；断言返回 `lifecycle_state=None`、`session_id=None`、`state_decision=ReadOnly`、`message="当前没有活跃模拟。"`，且 `render_menu(view)` 含"开始新模拟"
  - [x] 3.4 若 Task 1.2 选择修改 `_event_type` 映射（不推荐），则同步更新 `tests/test_runtime_full_closed_loop.py:183-198` 的 `test_output_type_mapping_uses_event_schema_names`；若采用 `event_type_override` 方案（推荐），该测试无需改动——需在 Dev Agent Record 记录所选方案
- [x] Task 4：全量回归 + 契约校验 + 边界静态检查（AC: 4, 5, 6, 7）
  - [x] 4.1 `python -B -m unittest discover -s tests -p "test_*.py" -q` 全量通过；重点回归 `tests.test_runtime_full_closed_loop`、`tests.test_runtime_real_eventstore`、`tests.test_session_interaction_loop_integration`、`tests.test_event_store_replay_rebuild`、`tests.test_state_guard`、`tests.test_cli_shell_fake_runtime`
  - [x] 4.2 `python -B -m superinterviewer.contracts.validate` 返回 `ok=true`
  - [x] 4.3 静态扫描：`runtime.py`/`runtime_support.py` 不生成自然语言正文；不直接调用 `WorkspaceStore.append_event`（仍经 `commit_domain_event`）；未修改 `state_guard.py`/`command_router.py`/`validation_gate.py`/`commit.py`/`state_rebuilder.py`/`memory_read_adapter.py`/三份 schema/`cli/*`
  - [x] 4.4 `PHASE-ISSUE-001`（PROCESS-GATE-ALL）：本 Story `review -> done` 登记时引用复审 `PASS`/`Done Eligibility=YES` 证据标准（见台账 `phase-issue-ledger.md`）

## Dev Notes（开发说明）

### 实现边界

- 本 Story 属于 **CONTROL_PLANE（控制面）**，是 1-5 Runtime 闭环的**编排补全**，不是重做。Runtime 仍是唯一 STATE OWNER / FLOW OWNER / CONTROL_PLANE。
- 本 Story **绝不生成自然语言正文**（题目、点评、报告、冲突描述文本）——所有文本来自 `AgentDraft.content`（fake 或 real harness）。`conflict_detected` 的 `evidence`/`options`/`impact_summary` 从 conflict draft 的 `content` 字段搬运，不由 Runtime 生成。
- 本 Story **绝不修改**已 `done` 上游模块的内部实现：`state_guard.py`（1-1）、`command_router.py`（1-2）、`validation_gate.py`（1-3）、`commit.py`（1-4）、`state_rebuilder.py`（2-2）、`memory_read_adapter.py`（5-1）、三份 schema（0-2/0-3/0-8）、`cli/*`（7-1）。只 `import` 调用其公开接口。若发现签名差异，以已落地实现为准调整本 Story 调用代码，不反向改上游。

### 契约不变量

- **FA-INV-01/02/03**：Runtime 是唯一 CONTROL_PLANE/STATE OWNER/FLOW OWNER——GAP 1 的 `conflict_detected` 提交与 `blocking_issue` 设置都由 Runtime 完成，Skill/Agent 不参与；GAP 2 的无活跃视图由 Runtime 产出，CLI 不伪造 [Source: final-architecture-v1.md#5 最终不变量, 247-260行]。
- **强制约束**（权威来源：已稳定的 `contraction.md` / `mvp_execution_design.md` / `events.schema.json` / `state_rebuilder.py` / `control_matrix.md` / `final-architecture-v1.md`）：`contraction.md:567` 规定 `conflict_detected` payload = `conflict_id`/`evidence`/`options`/`impact_summary`/`draft_id`/`review_id`，state effect "设置 `blocking_issue=fact_conflict`" 是 Runtime 行为；`control_matrix.md` C-20（45行）规定 ConflictAgent 返回 `AgentDraft(conflict)`，经 Reviewer 审查后由 Runtime 提交 `conflict_detected` 并设置 `blocking_issue`；`mvp_execution_design.md` 566-599 规定提交回答/处理冲突子流程（Runtime 在 `feedback_generated` 之后再提交 `conflict_detected`）；`events.schema.json` 84-91 行规定 payload 字段、26行/153行/240-245行规定 `source_refs` 顶层非空策略；`state_rebuilder.py:144-145` 实现 `conflict_detected→fact_conflict` 状态效应；`final-architecture-v1.md` 247-260（FA-INV-01/02/03）规定 Runtime 是唯一 CONTROL_PLANE/STATE OWNER/FLOW OWNER。**`6-7-skill-content-fact-conflict-v1.md`（当前 `ready-for-dev`、未 done）仅作 supporting reference（辅助来源）**——其 :18-19/:64/:86 复述上述已稳定契约，不作为"最强设计背书"；本 Story 的 conflict_detected 编排以已稳定文档为强制约束基准，不因 6-7 未 done 而阻塞。
- **Runtime double-check**：`conflict_detected` 仍经 `commit_domain_event`（内含二次 StateGuard + forbidden payload 扫描 + append + rebuild），不绕过 [Source: commit.py:121-156][Source: contraction.md#6.3, 604-615行]。
- **CliViewModel 禁止字段**：`event_type`/`state_change`/`DomainEvent`/`hidden_chain_of_thought` 不得出现 [Source: cli_view_model.schema.json#x-forbidden-fields][Source: contraction.md#1.7, 329-331行]。

### GAP 1 精确编辑点（conflict_detected 编排）

当前 `submit_answer` 闭环只跑 EvaluatorAgent，产出 `feedback_generated` 后即返回，从不调用 ConflictAgent 检测：

- `runtime.py:145-150` `_handle_submit_answer`：`_commit_direct(answer_submitted)` → 若 Allowed → `_handle_reviewed_agent(command, answer_id)`（跑 EvaluatorAgent/feedback）。**缺**：feedback 之后无 ConflictAgent detect 步。
- `runtime.py:195-207` `_task`：`submit_answer_candidate`→`EvaluatorAgent`/`feedback`；`conflict_resolution_candidate`→`ConflictAgent`/`conflict`（**这是 resolve 路径，不是 detect**）。detect 步需显式构造 ConflictAgent task，不能复用 `_task(command)`（会返回 EvaluatorAgent）。
- `runtime.py:209-227` `_event`：`_event_type(output_type)` 决定 event_type；`conflict`→`conflict_resolved`（`runtime_support.py:47`）。**缺** `conflict_detected` 分支与 detect 路由。
- `runtime_support.py:43-56` `_event_type`：`"conflict": "conflict_resolved"`（resolve）。detect 不应走此映射。
- `runtime_support.py:106-112` `_conflict_payload`：产出 `conflict_resolved` payload（`conflict_id`/`resolution`/`impact_summary`/`review_id`）。**缺** `_conflict_detected_payload`。

**推荐实现（最小、不破坏 resolve 路径）**：
1. `runtime_support.py` 新增 `_conflict_detected_payload(content, draft_id, review_id)`：`conflict_id`取`content.conflict_id`或冲突项首个 `conflict_id`；`evidence`取冲突项的证据列表；`options`取处理选项列表；`impact_summary`取`content.impact_summary`；加`draft_id`/`review_id`。**字段派生源须与 detect 信号 / 显式冲突夹具的 content 形状对齐**——若 detect 信号用 6-7 output schema 的 `content.conflicts`（含 `evidence`/`options`/`impact_summary`），则从 `conflicts[]` 派生；若复用 `FakeAgentHarness` 的 `conflict_items`/`resolution_options` 形状（仅用于显式冲突夹具，不得作默认信号），则从 `conflict_items[].evidence_refs`/`resolution_options[]` 派生。最终 payload 字段集与顺序对齐 `events.schema.json:84-91`。
2. `runtime.py` `_event` 增加 `conflict_detected` 分支 + 可选 `event_type_override` 参数：detect 步传入 `event_type_override="conflict_detected"`，`_event` 用覆盖值走 `_conflict_detected_payload`；resolve 路径仍走 `_event_type("conflict")->"conflict_resolved"`。`_event_type` 映射表与 `test_output_type_mapping_uses_event_schema_names`（`test_runtime_full_closed_loop.py:183-198`）**不改**。
3. `runtime.py` `_handle_submit_answer`：feedback 视图 `state_decision=Allowed` 后，调用新 `_handle_conflict_detect(command, answer_id, feedback_view)`：构造 ConflictAgent task（`_task` 不适合，直接 `AgentTask(...agent_id="ConflictAgent", skill_id="fact_conflict_v1", output_type="conflict"...)`）→ `run_agent_task` → `validate_agent_draft` → `review_draft` → 若 `accepted` 且**显式检出冲突信号**（不得用 `content.conflict_items` 非空——`FakeAgentHarness` 无条件非空，会误触默认路径；推荐用 6-7 output schema 的 `content.conflicts` 非空或显式冲突夹具标记，见 AC7/Task 1.3），`commit_domain_event(self._event(draft, task, answer_id, event_type_override="conflict_detected"))`，返回反映 `fact_conflict` 的视图；否则返回 `feedback_view`。
4. detect 步复用 `_handle_reviewed_agent` 的重试/阻塞/校验失败语义（可把 `_handle_reviewed_agent` 参数化为可复用，或单独实现但行为一致）。

**关键校验点**：
- `commit_domain_event` 对 `conflict_detected`（非 `_DIRECT_COMMIT_EVENT_TYPES`）要求 `review` 非空且 `accepted_review_id` 匹配（`commit.py:100-117`）——`review_draft` 已在 `accepted` 时设 `self._accepted_review`（`runtime.py:109-111`），`commit_domain_event`（`runtime.py:113-125`）已为其装配 `accepted_review_id`/`review`，无需额外改动。
- 提交时 `current_state` 由 `memory.read_state` 取（`commit.py:115` 已对非 `session_created` 读真实态），此时态为 `in_progress`/`blocking_issue=None`，`StateGuard.evaluate(submit_answer_candidate, ...)`→`Allowed`，二次守卫通过。
- `conflict_detected` 的 `source_refs` 是 **DomainEvent 顶层字段**（`events.schema.json:153,240-245`），非 payload 字段；runtime 在 `_event` 以 `payload["source_refs"] = source_refs`（`runtime.py:226`）作**内部过渡**，由 `commit.py:173` 投影到事件顶层 `_runtime_event_record["source_refs"]`。最终事件顶层 `source_refs` 需非空——conflict draft（**显式冲突夹具**，非默认 `FakeAgentHarness`）必须带 `source_refs`。

### GAP 2 精确编辑点（无活跃模拟只读视图）

当前 Runtime 对不存在的会话执行只读命令会崩溃（无 try/except），且 `RealStoreMemoryAdapter` 测试夹具把 `SessionNotFoundError` 伪装成 `in_progress`：

- `runtime.py:77-82` `evaluate_state`：非 create_session 命令调 `memory.read_state(session_id)`，**无 try/except**；真实 `MemoryReadAdapter.read_state`（`memory_read_adapter.py:122-125`）→ `read_events_for_session`（`session_store.py:59-63`）对不存在会话抛 `SessionNotFoundError`（**这是"无活跃模拟"的合法触发**）；空事件流时 `rebuild_session_state`（`state_rebuilder.py:49-52`）抛 `StateReplayError(field="events", ...)`，多 session 混入/字段错误/不支持事件类型抛其他 `StateReplayError`（`state_rebuilder.py:59,173,222,233`）——后两者属 storage corruption，不得伪装成无会话（见 Task 2.1）。
- `state_guard.py:43-49` `StateGuard.evaluate`：先 `_parse_lifecycle_state(state.lifecycle_state)`（`:45`，对 `None` 抛 `StateGuardConfigError`，`:77-80`），**再** read-only 短路（`:48-49`）。故不能把 `lifecycle_state=None` 的状态喂给 `StateGuard.evaluate`——必须在 Runtime 层短路。
- `test_runtime_real_eventstore.py:37-54` `RealStoreMemoryAdapter.read_state`：`except SessionNotFoundError: return ... in_progress`——**这是审计指出的伪装**，使 7-2 探针看到 `menu_before_create.lifecycle_state=in_progress`。
- `fake_runtime.py:86-106` `_no_active`：`lifecycle_state=None`/`session_id=None`/`state_decision=ReadOnly`/`message="当前没有活跃模拟。"` + `[view_history, view_story_library, exit]`——**目标视图形状**。
- `renderer.py:50-53` `case None`：渲染"开始新模拟" + `[view_history, view_story_library, exit]`——Runtime 产出的无活跃视图须能命中此分支。
- `cli_view_model.schema.json:52-63`：`lifecycle_state` 允许 `null`；`:47-50` `session_id` 允许 `null`——无活跃视图 schema 合法。

**推荐实现（Runtime 层捕获，不触 1-1）**：
1. `runtime.py` `evaluate_state`：对 `read_only_menu`/`exit_or_resume_display`，`try: self._last_state = memory.read_state(...) except SessionNotFoundError: self._last_state = _NoActiveSessionState(); return StateDecision.READ_ONLY`（短路，不调 `StateGuard.evaluate`）。`_NoActiveSessionState` 为轻量 dataclass（`lifecycle_state=None`/`session_id=None`/`blocking_issue=None`/`last_event_id=None`/`last_sequence=0`），结构满足 `SessionState` Protocol 运行时访问。**只捕获 `SessionNotFoundError`**；如需防御性处理空事件流，在 `except` 后单独 `except StateReplayError as e: if e.field == "events" and e.reason == "event stream must contain at least one DomainEvent": <无活跃短路> else: raise`——其余 `StateReplayError`（多 session 混入、字段错误、不支持事件类型等）必须穿透，保持 storage corruption 可见。
2. `runtime.py` `handle_raw_command`：当命中无活跃短路（检测 `_last_state.lifecycle_state is None`）时返回 `_no_active_view()`；`_no_active_view()` 字段对齐 `fake_runtime._no_active`（`allowed_actions` 用 `[view_history, view_story_library, exit]`，**不**用通用 `_actions(READ_ONLY)`——后者只返回 `[exit]`，见 `runtime_support.py:136-137`）。
3. CLI 零改动：`session_loop.run_cli_step`（`session_loop.py:10-13`）仍 `parse_raw_command → runtime.handle_raw_command → render_menu`；`renderer.py` 不改；`fake_runtime.py` 不改（仍作 7-1 单元测试夹具）。

**关键校验点**：
- 无活跃视图必须通过 `validate_cli_view_model`（可复用 `fake_runtime._validate` 同款校验）。
- `SessionNotFoundError` 须在 `runtime.py` import（从 `storage.session_store`）；若实现空事件流防御，`StateReplayError` 从 `storage.state_rebuilder` import。`SessionNotFoundError` 不得穿透到 CLI；`StateReplayError`（除精确匹配的空事件流变体外）**必须**穿透保持失败可见，不得伪装成无会话。
- 只对**只读命令**短路无活跃；对 `submit_answer_candidate` 等写命令，会话不存在仍应让 `read_state` 异常按既有路径处理（本 Story 不引入"写命令自动建会话"等新语义）。

### 必须保留的行为（1-5 现有 AC，不得回归）

- 10 步提交顺序（`handle_raw_command` 编排不变，仅在 `submit_answer` 分支内追加 detect 子步）。
- Blocked/ReadOnly 短路（`handle_raw_command:67-71`）。
- `accepted` 后二次 StateGuard（经 `commit_domain_event`）。
- `retryable_error` 最多 1 次重试、`blocking_error` 不提交（`_handle_reviewed_agent:170-177`）。
- 含禁止字段 AgentDraft 被 `RuntimeValidationGate` 拒绝、初检先于 Reviewer（`_handle_reviewed_agent:157-163`）。
- `conflict_resolution_candidate` resolve 路径仍产 `conflict_resolved`（`_task:199-200`、`_event:218-219`）。
- CliViewModel 禁止字段不出现；Runtime 不生成自然语言正文。

### 可修改/新增的文件位置

- `superinterviewer/runtime/runtime.py`（修改）——补 conflict_detected 编排步 + 无活跃只读视图。
- `superinterviewer/runtime/runtime_support.py`（修改）——新增 `_conflict_detected_payload`；`_event_type`/`_conflict_payload`（resolve）保持不动。
- `tests/test_runtime_gap_repair.py`（新增）——AC3 回归测试。
- 可选：`tests/test_runtime_full_closed_loop.py:183-198`（仅当选择改 `_event_type` 映射时同步；推荐不改）。

### 不得越过的控制边界

本 Story **绝不能**：

- 修改 `state_guard.py`、`command_router.py`、`validation_gate.py`、`commit.py`、`state_rebuilder.py`、`memory_read_adapter.py`、`events.schema.json`、`state.schema.json`、`cli_view_model.schema.json`、`cli/session_loop.py`、`cli/renderer.py`、`cli/fake_runtime.py`、`cli/parser.py` 的内部实现。
- 让 CLI 构造或伪造 `lifecycle_state=None` 的 `CliViewModel`（必须 Runtime 产出）。
- 把 detect 路径误路由到 `conflict_resolved`，或把 resolve 路径误路由到 `conflict_detected`。
- 直接调用 `WorkspaceStore.append_event`（仍经 `commit_domain_event`）。
- 在 Runtime 里生成冲突/点评/报告等自然语言正文。
- 修改 `RealStoreMemoryAdapter`（`test_runtime_real_eventstore.py:37-54`）——它是 1-5 真实 EventStore 回归夹具；GAP 2 测试用真实 `MemoryReadAdapter`（5-1）验证，不动此夹具。
- 修改 `7-2-*.md` 正文或 `tests/test_session_interaction_loop_integration.py` 现有 5 用例（只证明路径可达、解除阻塞，不替 7-2 伪造通过）。
- 回滚 `1-5-runtime-full-closed-loop` 的 `done` 状态。

### 依赖前置

| 依赖 Story | 提供的能力 | 状态 |
| --- | --- | --- |
| 1-5-runtime-full-closed-loop | `SuperInterviewerRuntime` 10 步闭环骨架（本 Story 在其上补编排） | done（不回滚） |
| 1-1 state-guard | `StateGuard.evaluate`（fact_conflict BLOCKED 规则，`state_guard.py:52-59`） | done（不改） |
| 1-2 command-router | `command_role` token（`submit_answer_candidate`/`read_only_menu`/`exit_or_resume_display`/`conflict_resolution_candidate` 等） | done（不改） |
| 1-4 commit-domain-event | `commit_domain_event`/`CommitRequest`/`CommitRejectedError`（`commit.py:66-156`） | done（不改） |
| 2-2 event-store-replay-rebuild | `conflict_detected`→`fact_conflict` 状态效应（`state_rebuilder.py:144-147`） | done（不改） |
| 5-1 memory-read-adapter | `MemoryReadAdapter.read_state` 抛 `SessionNotFoundError`/`StateReplayError` | done（不改） |
| 3-1~3-5 Agent fake harness | `FakeAgentHarness`（`conflict` 输出含 `conflict_items`，`fake_harness.py:96-104`）/`ReviewerAgentFakeHarness` | done（不改） |
| 0-2/0-8 契约 | `conflict_detected` payload 字段；`CliViewModel.lifecycle_state=null` 合法 | done（不改） |

注：`6-7-skill-content-fact-conflict-v1`（fact_conflict Skill 内容）当前 `ready-for-dev`，**不是本 Story 前置**——本 Story 用 fake ConflictAgent harness 跑通编排：默认无冲突路径用 `FakeAgentHarness`（不得触 `conflict_detected`，见 AC7），冲突路径用**显式冲突夹具**（不复用 `FakeAgentHarness` 的无条件 `conflict_items`）；6-7 仅产 Skill 内容，不负责 Runtime 编排（`6-7-*.md:18-19,86`），仅作 supporting reference。

### fake/stub/real 策略

- **Runtime 编排必须 real**——`handle_raw_command` 的 conflict_detected 编排步与无活跃视图逻辑是本 Story 产出，不允许 fake。
- **Agent harness 用 fake**——`ReviewerAgentFakeHarness`（3-5）返回 `accepted`，与 `test_runtime_real_eventstore.py` 的 `runtime_for` 装配一致。**但 `FakeAgentHarness`（1-5 临时 fake，`fake_harness.py:20-37`）对 `output_type="conflict"` 无条件返回含 `conflict_items` 的 draft（`:96-104`），不得作为默认 detect 信号**（见 AC7/Task 1.3）：默认无冲突路径（`runtime_for` 装配，被 `test_runtime_real_eventstore`/`test_session_interaction_loop_integration` 复用）不得因此误触 `conflict_detected`；GAP 1 冲突路径测试须用**显式冲突夹具**（自定义 conflict-signaling harness 或注入含显式冲突信号的 conflict draft）驱动 `conflict_detected`。不得修改 `fake_harness.py`（其 `conflict_items` 输出保持不变，供冲突夹具派生参考）。
- **Store/Memory 用 real**——GAP 1 用 `WorkspaceStore` + 真实/`RealStoreMemoryAdapter`；GAP 2 用真实 `MemoryReadAdapter`（5-1）以验证 `SessionNotFoundError` 真实传播（不用伪装夹具）。
- **CLI 用 real**——`session_loop.py`/`renderer.py` 不改，证明无活跃视图能被真实渲染链消费。

### 测试方式

- 标准库 `unittest`；`-B`（不生成 `.pyc`）。
- 隔离：`tempfile.TemporaryDirectory()` 工作区，复用 `test_runtime_real_eventstore.py` 的 `runtime_for`/命令 fixture 模式（`create_session_command`/`submit_answer_command`，`:70-92`）与 `read_events_for_session`/`validate_event_shape` 断言模式（`:149-197`）。
- GAP 1 断言：事件类型序列 `["session_created","answer_submitted","feedback_generated","conflict_detected"]`；`conflict_detected` payload 字段（`conflict_id`/`evidence`/`options`/`impact_summary`/`draft_id`/`review_id`）且 `source_refs` 非空；重建态 `blocking_issue=fact_conflict`；后续 `submit_answer`/`finish_intent`/`report_request_candidate`→`Blocked`；`conflict_resolution_candidate`→`Allowed` 且 `conflict_resolved`→`blocking_issue=None`。
- GAP 2 断言：`create_session` 前 `/menu` 返回 `lifecycle_state=None`/`session_id=None`/`state_decision=ReadOnly`/`message="当前没有活跃模拟。"`；`render_menu(view)` 含"开始新模拟"。
- 命令：`python -B -m unittest tests.test_runtime_gap_repair -v`；全量 `python -B -m unittest discover -s tests -p "test_*.py" -q`；契约 `python -B -m superinterviewer.contracts.validate`。
- 禁用模式扫描：`rg -n "Any|type: ignore|except Exception|except BaseException" superinterviewer/runtime/runtime.py superinterviewer/runtime/runtime_support.py tests/test_runtime_gap_repair.py`（对齐 1-5 的 no-excuse 规则；`except SessionNotFoundError` 是具名异常，不触发 `except Exception` 禁用；若实现空事件流防御，`except StateReplayError` 同为具名异常，但其内必须精确匹配 `field`/`reason` 后才短路，其余 `raise`）。

## Project Structure Notes（项目结构说明）

```text
superinterviewer/
  runtime/
    runtime.py             <- 1-5 产出，本 Story 修改：补 conflict_detected 编排步 + 无活跃只读视图
    runtime_support.py     <- 1-5 产出，本 Story 修改：新增 _conflict_detected_payload
    state_guard.py         <- 1-1（依赖，import，不改）
    command_router.py      <- 1-2（依赖，import，不改）
    validation_gate.py     <- 1-3（依赖，import，不改）
    commit.py              <- 1-4（依赖，import，不改）
    types.py               <- SessionState Protocol（不改）
  storage/
    state_rebuilder.py     <- 2-2（不改，conflict_detected 状态效应已就位；StateReplayError 来源——仅精确匹配空事件流变体可短路，见 Task 2.1）
    session_store.py       <- SessionNotFoundError 来源（import，不改）
  context/
    memory_read_adapter.py <- 5-1（不改，read_state 抛 SessionNotFoundError）
  agents/
    fake_harness.py        <- 1-5 临时 fake（不改，conflict 输出已含 conflict_items）
  cli/
    session_loop.py        <- 7-1/7-2（不改，Runtime 产无活跃视图，CLI 只渲染）
    renderer.py            <- 7-1（不改，case None 分支已就位）
    fake_runtime.py        <- 7-1（不改，保留作单元测试夹具）
  contracts/
    events.schema.json     <- 0-2（不改，conflict_detected 已合法）
    cli_view_model.schema.json <- 0-8（不改，lifecycle_state=null 已合法）
tests/
  test_runtime_gap_repair.py <- 本 Story 新增（AC3 回归）
  test_runtime_full_closed_loop.py <- 1-5（仅当改 _event_type 时同步 :183-198，推荐不改）
  test_runtime_real_eventstore.py <- 1-5（不改，runtime_for/RealStoreMemoryAdapter 保留）
```

依赖方向遵循 `mvp_execution_design.md:604-611`：`cli -> runtime -> agents`、`runtime -> context -> storage`——本 Story 只在 `runtime/` 内补编排，不新增越层依赖。

### References（来源引用）

- [Source: _bmad-output/implementation-artifacts/audits/plan/1-7-blocked-audit.md#缺口一 blocking_issue=fact_conflict 不可达, 8-33行]
- [Source: _bmad-output/implementation-artifacts/audits/plan/1-7-blocked-audit.md#缺口二 无活跃模拟不可达, 36-59行]
- [Source: _bmad-output/implementation-artifacts/audits/plan/1-7-blocked-audit.md#Unblock 的真正路径, 82-89行]
- [Source: _bmad-output/implementation-artifacts/stories/7-2-session-interaction-loop-integration.md#Dev Agent Record BLOCKED_UPSTREAM_RUNTIME_GAP, 181-191行]
- [Source: _bmad-output/implementation-artifacts/stories/7-2-session-interaction-loop-integration.md#AC3 五状态, 23行][Source: 同#Task 2.1-2.5, 40-45行]
- [Source: _bmad-output/implementation-artifacts/stories/1-5-runtime-full-closed-loop.md#Acceptance Criteria, 17-27行]
- [Source: _bmad-output/implementation-artifacts/stories/6-7-skill-content-fact-conflict-v1.md#AC2 Runtime 提交 conflict_detected, 18-19行][Source: 同#Dev Notes 不得越过, 86行][Source: 同#契约不变量 contraction.md:567, 64-65行]
- [Source: superinterviewer/runtime/runtime.py#_handle_submit_answer, 145-150行][Source: 同#_handle_reviewed_agent, 152-177行][Source: 同#_task, 195-207行][Source: 同#_event, 209-227行][Source: 同#_view, 229-239行][Source: 同#evaluate_state, 77-82行][Source: 同#_InitialSessionState, 47-52行][Source: 同#commit_domain_event, 113-125行]
- [Source: superinterviewer/runtime/runtime_support.py#_event_type, 43-56行][Source: 同#_conflict_payload, 106-112行][Source: 同#_actions, 125-138行]
- [Source: superinterviewer/runtime/state_guard.py#evaluate, 42-60行][Source: 同#_parse_lifecycle_state, 77-80行]
- [Source: superinterviewer/runtime/commit.py#commit_domain_event, 121-156行][Source: 同#CommitRequest, 66-73行][Source: 同#_DIRECT_COMMIT_EVENT_TYPES, 29行]
- [Source: superinterviewer/runtime/types.py#SessionState Protocol, 11-22行]
- [Source: superinterviewer/storage/state_rebuilder.py#conflict_detected/conflict_resolved, 144-147行][Source: 同#rebuild_session_state StateReplayError, 49-52行]
- [Source: superinterviewer/storage/session_store.py#SessionNotFoundError, 19行][Source: 同#read_events_for_session, 59-63行]
- [Source: superinterviewer/context/memory_read_adapter.py#read_state, 122-125行]
- [Source: superinterviewer/cli/fake_runtime.py#_no_active, 86-106行]
- [Source: superinterviewer/cli/renderer.py#case None, 50-53行][Source: 同#_lifecycle_state, 147-153行]
- [Source: superinterviewer/cli/session_loop.py#run_cli_step, 10-13行]
- [Source: superinterviewer/agents/fake_harness.py#_content_for conflict, 96-104行][Source: 同#FakeAgentHarness, 20-37行]
- [Source: superinterviewer/agents/conflict_agent.py#_has_conflict_signal, 58-59行][Source: 同#ConflictAgentFakeHarness, 30-55行]
- [Source: superinterviewer/contracts/events.schema.json#conflict_detected payload, 84-91行][Source: 同#event_type enum, 175行][Source: 同#x-source-refs-policy, 26行]
- [Source: superinterviewer/contracts/cli_view_model.schema.json#lifecycle_state, 52-63行][Source: 同#session_id, 47-50行]
- [Source: tests/test_event_store_replay_rebuild.py#test_conflict_events_toggle_blocking_issue, 218-233行][Source: 同#conflict_detected payload fixture, 89-97行]
- [Source: tests/test_state_guard.py#test_fact_conflict_blocks_progress_and_report_when_fixture_loaded, 126-142行]
- [Source: tests/test_runtime_full_closed_loop.py#test_output_type_mapping_uses_event_schema_names, 183-198行][Source: 同#runtime factory + RuntimeDependencies, 164-181行][Source: 同#Blocked/ReadOnly short-circuit, 245-275行]
- [Source: tests/test_runtime_real_eventstore.py#RealStoreMemoryAdapter, 37-54行][Source: 同#runtime_for, 95-106行][Source: 同#closed-loop event-sequence, 149-197行][Source: 同#command fixtures, 70-92行]
- [Source: _bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md#PHASE-ISSUE-001, 26行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#3.2 关键流程状态规则, 566-599行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#1.5 决策行为表, 167行][Source: 同#1.7 CliViewModel 禁止字段, 329-331行][Source: 同#6.3 transition constraints, 604-615行][Source: 同#567 conflict_detected payload, 567行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md#5 最终不变量, 247-260行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/control_matrix.md#C-20, 45行]

说明：本 Story 复用 `1-5-runtime-full-closed-loop.md`、`7-2-session-interaction-loop-integration.md` 的章节结构与引用格式作为质量基准；故事 key `1-5-runtime-gap-repair` 为独立 follow-up，与 `1-5-runtime-full-closed-loop`（done）并存，不回滚其状态。

## Dev Agent Record（开发代理记录）

### Agent Model Used

GPT-5 Codex

### Conditional Preflight Triage（条件预检分流）

- Preflight Verdict：`GO`
- P0：无。
- P1：`P1-R1`（Dev Notes 文件名误注 `commit.py:115`，实际应为 `runtime.py:115`）→ `IN_SCOPE_FOR_DEV`（记录于本 Dev Agent Record；未修改 Dev Notes 正文）。
- P2：`P2-O1`（detect 信号形态选择）→ `IN_SCOPE_FOR_DEV`；选择 `content.conflicts` 非空作为显式 detect 信号，不依赖 6-7 done，不使用默认 `FakeAgentHarness.content.conflict_items` 作为 detect 信号。
- P2：`P2-O2`（默认无冲突路径回归）→ `IN_SCOPE_FOR_DEV`；由 `tests/test_runtime_gap_repair.py::test_submit_answer_keeps_default_fake_harness_on_no_conflict_path` 覆盖。
- Story Issue IDs：`PHASE-ISSUE-001`。
- Issue 分类：`PHASE-ISSUE-001` → `DEFERRED_NON_BLOCKING`（仅阻断 `review -> done` 登记，不阻断 dev/review；本 Story 未直接修改 ledger）。

### Debug Log References

- Red：`python -B -m unittest tests.test_runtime_gap_repair -v` 首次失败，显式冲突路径缺 `conflict_detected`，无活跃 `/menu` 穿透 `SessionNotFoundError`；默认无冲突路径已通过。
- Green：`python -B -m unittest tests.test_runtime_gap_repair -v` 3/3 OK。
- Focused regression：`python -B -m unittest tests.test_runtime_full_closed_loop tests.test_runtime_real_eventstore tests.test_session_interaction_loop_integration tests.test_event_store_replay_rebuild tests.test_state_guard tests.test_cli_shell_fake_runtime -q` 50/50 OK。
- Full regression：`python -B -m unittest discover -s tests -p "test_*.py" -q` 220/220 OK。
- Contract validation：`python -B -m superinterviewer.contracts.validate` 返回 `ok=true`。
- Static/no-excuse：`python C:\Users\Administrator\.codex\plugins\cache\sisyphuslabs\omo\4.12.1\skills\programming\scripts\python\check-no-excuse-rules.py superinterviewer\runtime\runtime.py superinterviewer\runtime\runtime_support.py tests\test_runtime_gap_repair.py` 返回 `no violations in 3 file(s)`。
- LSP：`mcp__lsp.diagnostics` 对 `runtime.py`、`runtime_support.py`、`tests/test_runtime_gap_repair.py` 均无 diagnostics。
- Boundary scan：`rg -n "WorkspaceStore\.append_event|append_event\(" superinterviewer\runtime\runtime.py superinterviewer\runtime\runtime_support.py` 无匹配。
- Forbidden scan：`rg -n "Any|type: ignore|except Exception|except BaseException" superinterviewer\runtime\runtime.py superinterviewer\runtime\runtime_support.py tests\test_runtime_gap_repair.py` 无匹配。

### Issue Handling Summary

- `PHASE-ISSUE-001`：`DEFERRED` 到本 Story 后续 `review -> done` 状态登记；届时必须引用 code-review/re-review 的 `PASS`、`Done Eligibility=YES`、`Allowed Status Transition=review -> done` 证据标准。
- `P1-R1`：记录误注处置；实现以 live `runtime.py:115` 为准，没有反向修改已审计的 `commit.py`。
- `P2-O1`：已闭环；detect 信号采用 `content.conflicts` 非空，显式冲突夹具才会触发 `conflict_detected`。
- `P2-O2`：已闭环；默认 `FakeAgentHarness` 不触发 `conflict_detected`，既有默认无冲突序列保持 `[session_created, answer_submitted, feedback_generated]`。

### Completion Notes List

- Runtime 在 `feedback_generated` 之后新增 ConflictAgent detect 子步；仅当 conflict draft 存在显式 `content.conflicts` 信号并经 Reviewer `accepted` 时提交 `conflict_detected`，否则返回原 feedback 视图。
- `conflict_detected` 使用直接构造 `DomainEvent` 方案，不修改 `_event_type("conflict") -> "conflict_resolved"` 映射，因此 resolve 路径保持不变；用 `_PayloadWithSourceRefs` 保持最终事件 payload 字段集只含 AC1 六字段，同时顶层 `source_refs` 非空。
- Runtime 对只读 `/menu`、`/exit` 精确捕获 `SessionNotFoundError` 并返回无活跃 `CliViewModel`；不捕获 `StateReplayError`，不改 StateGuard，CLI 零改动。
- `runtime.py` 当前为 317 pure LOC，保留 `# noqa: SIZE_OK`，理由是本 Story 授权不扩大到 runtime 拆分；若后续继续加 runtime 能力，应单独创建 runtime refactor Story。
- 状态登记（2026-07-06 20:17）：代码提交 `c66903983c451262483097a1f57fb12c22f3141a` 后，依据复审 `_bmad-output/implementation-artifacts/audits/code-review/1-5-runtime-gap-repair-review-20260706-2008.md` 的 `PASS` / `Done Eligibility=YES` / `Allowed Status Transition=review -> done`，登记为 `done`；`PHASE-ISSUE-001` 保持 `OPEN` 并追加本 Story 证据标准。

### Suggested Ledger Status Changes

- `PHASE-ISSUE-001`（PROCESS-GATE-ALL）：建议保持 ledger 当前 `OPEN`；本 Story dev/review 阶段建议状态为 `DEFERRED`，后续 `review -> done` 登记时引用复审 `PASS` / `Done Eligibility=YES` / `Allowed Status Transition=review -> done` 证据标准。

### File List

- `superinterviewer/runtime/runtime.py`
- `superinterviewer/runtime/runtime_support.py`
- `tests/test_runtime_gap_repair.py`
- `_bmad-output/implementation-artifacts/stories/1-5-runtime-gap-repair.md`
- `_bmad-output/implementation-artifacts/sprint-status.yaml`

### Change Log

- 2026-07-06：实现 Runtime gap repair，新增 `conflict_detected` 显式 detect 编排、无活跃只读视图和回归测试；Story/sprint 状态更新为 `review`。
- 2026-07-06：完成 `review -> done` 状态登记；代码提交 `c66903983c451262483097a1f57fb12c22f3141a`，同步 Story、sprint-status、story-index、ledger 和 status report。
