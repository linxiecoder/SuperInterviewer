# Code Review：7-3-cli-entrypoint-and-answer-submit-mode

- Story Key：`7-3-cli-entrypoint-and-answer-submit-mode`
- 审计类型：单 Story 代码审计（`read-only`，除本报告外不修改任何文件）
- 审计时间：2026-07-07 16:09（Asia/Shanghai，+0800）
- 基线提交：`0191d7e4dd64aa34c093e1f0592c1dc9f6452da4`（与 Story 正文 `baseline_commit` 一致，`_bmad-output/implementation-artifacts/stories/7-3-cli-entrypoint-and-answer-submit-mode.md:2`）
- 状态源：Story 正文 + `_bmad-output/implementation-artifacts/sprint-status.yaml`；`story-index.md` 仅作投影索引。
- 审计方法：独立核对（源码通读、依赖协议追踪、测试实跑、真实终端 manual QA 复跑、契约校验）+ 并行对抗式审查层（Blind Hunter / Edge Case Hunter / Acceptance Auditor）交叉印证。交叉印证结论详见末尾 `Cross-Verification` 章节。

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

- **P2-1**：`story-index.md` 状态快照滞后——第 72 行仍将 `7-3-cli-entrypoint-and-answer-submit-mode` 列为 `ready-for-dev`，且总览第 16 行 `Status = review | 0（无）`。Story 正文（`_bmad-output/implementation-artifacts/stories/7-3-cli-entrypoint-and-answer-submit-mode.md:7` = `review`）与 `sprint-status.yaml:91`（`7-3-...: review`）已一致；`story-index.md` 在 `new-story-registration`（`_bmad-output/implementation-artifacts/audits/status/7-3-cli-entrypoint-and-answer-submit-mode-new-story-registration-20260707-1450.md:68`）时被同步为 `ready-for-dev`，dev 推进到 `review` 时未回写。
- **P2-2**：组合根 `_RuntimeMemoryAdapter.read_for_context` 返回硬编码占位 dict `{"session_id": plan.session_id, "memory_slice_id": "runtime_context_requested"}`（`superinterviewer/__main__.py:65-66`），并非真实 memory 内容；`_RuntimeContextBuilder.build` 以 `del memory`（`superinterviewer/__main__.py:106`）丢弃 Runtime 传入的该占位，再由自身 `self._reader.read_for_context(...)`（`superinterviewer/__main__.py:116-118`）尝试读取真实 memory。交叉印证（Edge Case Hunter 实测）确认：因 `_session_created_payload`/`_answer_submitted_payload`/`_session_ended_payload`（`superinterviewer/runtime/runtime_support.py:66-87`）不含 `source_refs`，真实 `MemoryReadAdapter.read_for_context` 在 fake 闭环中**每次**抛 `MemorySliceContractError`（`superinterviewer/context/memory_read_adapter.py:173-174`），`_memory_slice` 回退为空 `MemorySlice`，**context pack 在 fake 轨道恒为空**。状态读 `read_state` 真实（`superinterviewer/__main__.py:62-63`）。占位被创建后即丢弃、不进入任何决策或事件（回退为空、非伪造），**无 fake 数据流向 agent/事件**；但该占位形似 stub、与 Dev Notes “本 Story 不引入新的 fake/stub”（`_bmad-output/implementation-artifacts/stories/7-3-cli-entrypoint-and-answer-submit-mode.md:135`）字面不符，且 Dev Agent Record 未显式记录该占位（仅记录了 `_RuntimeContextBuilder` 的空 `MemorySlice` fallback，`:235`）。
- **P2-3**：`_task_type_for`（`superinterviewer/__main__.py:181-185`）对未在 `TASK_TYPE_BY_COMMAND_ROLE`（`:40-46`，仅 3 个角色）中的 `command_role` 抛 `CliBootstrapError`。追踪 `SuperInterviewerRuntime.build_context`（`superinterviewer/runtime/runtime.py:112-115`）仅在 `submit_answer_candidate`/`conflict_resolution_candidate`/`report_request_candidate` 三类角色被调用（`runtime.py:163-168,173-181`），故当前闭环不可达；但该异常非 `ParseError`，若未来新增请求 context 的角色而未更新映射，会绕过 `run_session_loop` 的 `except ParseError` 续跑契约（`superinterviewer/cli/session_loop.py:69-72`）导致循环崩溃。当前为不可达防御分支。
- **P2-4**：`_RuntimeContextBuilder._memory_slice`（`superinterviewer/__main__.py:116-121`）在 `MemorySliceContractError` 时回退为空 `MemorySlice`。`_session_created_payload`/`_answer_submitted_payload`/`_session_ended_payload`（`superinterviewer/runtime/runtime_support.py:66-87`）均不含 `source_refs`，故 fake harness 闭环中每次 `MemoryReadAdapter.read_for_context`（`superinterviewer/context/memory_read_adapter.py:133-146`，`_fact_from_event` 在 `:171-174` 对无 `source_refs` 事件抛 `MemorySliceContractError`）都会回退为空，context pack 恒为空（交叉印证 Edge Case Hunter 实测确认：`session_created`/`answer_submitted`/`session_ended` 顶层 `source_refs` len=0，`feedback_generated`/`report_generated` len=1）。Dev Agent Record 已记录此 fallback 并注明“后续真实模型接入应移除或收紧”（`_bmad-output/implementation-artifacts/stories/7-3-cli-entrypoint-and-answer-submit-mode.md:235`）；属 fake 内容轨道既成事实，但该静默回退在真实模型接入前可能掩盖 `feedback_generated`/`report_generated` 丢失 `source_refs` 的回归。
- **P2-5**：AC5（`/exit` 无副作用）在 7-3 新组合根 `build_runtime` 接线下无专门单测。证据由 7-2 `test_exit_does_not_persist_events`（`tests/test_session_interaction_loop_integration.py:297-314`，验证 Runtime 只读短路、与接线无关）+ 7-3 闭环测试断言精确事件列表（`tests/test_cli_entrypoint_and_answer_submit_mode.py:106-109`，事件列表不含任何 exit 事件）间接覆盖；行为正确，但缺少针对 `build_runtime` 接线的显式 `/exit` 前后 `events.jsonl`/`state.json` 不变断言。
- **P2-6**：边界用例测试覆盖不足——空 `/send`（无收集行，`session_loop.py:52-53` 已处理但未测）、收集态 EOF（循环退出、收集行被丢弃，未测）、大小写变体（`/SEND`/`/EXIT`，经 `raw_line.strip().lower()`（`session_loop.py:48`）归一化后正确匹配，未测）。行为均正确，仅缺测试。
- **P2-7**：`main()` 显式 `--workspace <path>` 路径未单测。`test_default_workspace_is_named_child_and_announced`（`tests/test_cli_entrypoint_and_answer_submit_mode.py:60-79`）仅测缺省分支；显式路径由 `build_runtime(workspace)` + manual QA 间接覆盖。
- **P2-8**：真实终端中文输出在非 UTF-8 Windows 控制台可能 mojibake。`main()` 写入 `sys.stdout`（`superinterviewer/__main__.py:160-168`）未强制 UTF-8 编码；中文文案来自 7-1 `renderer.py`（既有，非 7-3 引入）。本次独立 manual QA 在 cp936 子进程捕获中观察到 mojibake（events/state 仍为正确 UTF-8），属既有渲染/平台问题，非 7-3 回归。

### 交叉印证新增 P2（来自 Blind Hunter / Edge Case Hunter，均 `defer`）

- **P2-9**（Blind Hunter F1）：`/send` 提交路径 `run_cli_step(answer_text, runtime=runtime, submit_answer=True)`（`superinterviewer/cli/session_loop.py:55`）外层无 `try/except ParseError` 包裹（普通态有，`:69-72`）。**当前不构成缺陷**：`session_loop.py:52` 的 `answer_text.strip() == ""` 预过滤了空/空白文本，而 `parse_raw_command(text, submit_answer=True)` 在 `submit_answer=True` 下仅对空/空白文本抛 `ParseError`（`superinterviewer/cli/parser.py:56-57,81-82,83-84`），故 `/send` 路径上 `ParseError` 不可达；非 `ParseError` 的运行时异常（如 `SessionNotFoundError`）超出 AC4 范围且与 7-2 一致。建议作为防御性对称补 `try/except ParseError`。
- **P2-10**（Blind Hunter F6）：`_RuntimeContextBuilder._state_summary`（`superinterviewer/__main__.py:123-127`）在 `report_request_candidate` 时调 `self._reader.read_state(plan.session_id)` 未守卫；若 session 不存在或 state 损坏，异常非 `ParseError`，会穿透 `run_session_loop`。正常闭环（report 前已 `session_ended`，session 存在）不可达；属运行时配置错误，超出 AC4 范围。
- **P2-11**（Blind Hunter F7）：`main()` 无条件 `return 0`（`superinterviewer/__main__.py:169`），无结构化非零退出码；`build_runtime` 失败时 `Workspace:` 行已写出，用户看到部分输出 + 裸 traceback。
- **P2-12**（Blind Hunter F8）：测试名 `test_build_runtime_uses_production_entrypoint_for_real_closed_loop`（`tests/test_cli_entrypoint_and_answer_submit_mode.py:81`）具误导性——`build_runtime` 接的是 `FakeAgentHarness`/`ReviewerAgentFakeHarness`（`superinterviewer/__main__.py:139-140`），"real closed loop" 指 runtime/storage 闭环，agent 内容为 fake。命名易让审查者误以为生产 agent 被演练。
- **P2-13**（Blind Hunter F9）：`test_collecting_exit_token_continues_until_cancel_then_exit` 断言 `rendered.count("SuperInterviewer CLI") == 2`（`tests/test_cli_entrypoint_and_answer_submit_mode.py:143`），绑定 renderer banner 字符串出现次数（实现细节），非行为断言；renderer 改 banner 即误红。
- **P2-14**（Blind Hunter F10）：边界扫描 `test_cli_boundary_files_do_not_import_storage_or_memory`（`tests/test_cli_entrypoint_and_answer_submit_mode.py:146-152`）为朴素字符串扫描，无法捕获别名 import（`from superinterviewer.storage import workspace_store as ws`）或动态 import；与 7-2 一致且当前代码无别名，但可强化为 AST 级扫描。
- **P2-15**（Blind Hunter F12）：`resolve_workspace`（`superinterviewer/__main__.py:146-150`）在"resolve"函数中带 `mkdir` 副作用；`--workspace ""` 边界（空串非 None）→ `Path("")` → 解析为 cwd → 以 cwd 为 workspace。当前无人传空串，属边界清洁度。
- **P2-16**（Edge Case Hunter NEW-P2-A）：收集态控制 token 不对称——`/report` 在 `_COLLECTING_CONTROL_TOKENS`（`superinterviewer/cli/session_loop.py:15`）中被拦截提示"请先 /send 或 /cancel"，但 `generate report`/`report`（`superinterviewer/cli/parser.py:51` `_REPORT_REQUESTS`）在收集态会被当作回答文本累积（实测 `answer_text` 含 `generate report`）。设计自洽（仅 `/` 前缀为控制 token），但 UX 不一致。

## P2 Disposition

| P2 | 分类 | 理由 |
| --- | --- | --- |
| P2-1 `story-index.md` 快照滞后 | `fix-during-status-registration` | Story 正文（`review`）与 `sprint-status.yaml`（`review`）已一致，`story-index.md` 仅投影索引滞后（`AGENTS.md:28`、`_bmad-output/implementation-artifacts/AGENTS.md:22`）。按硬性规则：仅表现为当前 Story 状态快照滞后且正文与 sprint 一致 ⇒ `fix-during-status-registration`，不阻塞 `Done Eligibility：YES`。 |
| P2-2 `_RuntimeMemoryAdapter.read_for_context` 占位 + `del memory` | `fix-before-integration` | 影响真实 runtime/memory 接线（3-8 真实模型接入轨道）；不影响当前 Story 登记 done。在 3-8 落地、memory/context 接线复核时应清理：让 `_RuntimeMemoryAdapter.read_for_context` 真实委托（转换 `ContextPlan` 后调真实 `MemoryReadAdapter.read_for_context` 并返回 `MemorySlice.to_dict()`），并让 `_RuntimeContextBuilder.build` 使用 Runtime 传入的 `memory` 而非 `del memory` 重读，以消除占位与“不引入新 fake/stub”声明的字面冲突。 |
| P2-3 `_task_type_for` 不可达 `CliBootstrapError` 分支 | `defer` | 当前闭环不可达（`build_context` 仅对 3 个已映射角色调用）；非阻塞清洁度/鲁棒性项，无当前触发路径，不影响后续 Story 开工预检、前置产物路径、接口契约或测试证据。 |
| P2-4 空 `MemorySlice` fallback | `fix-before-integration` | Dev Agent Record 已显式注明“后续真实模型接入应移除或收紧”（Story:235）；影响真实 runtime/EventStore 集成（3-8 轨道）与 `source_refs` 完整性回归可见性；不影响当前 Story 登记 done。 |
| P2-5 缺 `build_runtime` 接线 AC5 显式测试 | `defer` | AC5 行为正确且由 7-2 测试 + 7-3 事件列表断言间接覆盖；仅属测试补强，非阻塞。 |
| P2-6 边界用例测试不足 | `defer` | 行为均正确（已核对 `session_loop.py:48,52-53`）；仅属测试补强，非阻塞。 |
| P2-7 `main()` 显式 `--workspace` 未单测 | `defer` | 由 `build_runtime` + manual QA 间接覆盖；非阻塞测试补强。 |
| P2-8 Windows 控制台中文编码 | `defer` | 既有渲染/平台问题（7-1 `renderer.py` 文案），非 7-3 引入、非 7-3 回归；不影响闭环正确性（events/state 为正确 UTF-8）。 |
| P2-9 `/send` 路径无 `try/except ParseError` 对称 | `defer` | 当前不可达（`session_loop.py:52` 预过滤空/空白文本，`submit_answer=True` 下 `ParseError` 仅对空/空白抛）；防御性对称补强，非阻塞。 |
| P2-10 `_state_summary` 未守卫 `read_state` | `defer` | 正常闭环不可达（report 前已 `session_ended`）；运行时配置错误超出 AC4 范围，非阻塞。 |
| P2-11 `main()` 无结构化非零退出码 | `defer` | 非阻塞清洁度/健壮性；`build_runtime` 失败走 Python 默认异常退出。 |
| P2-12 测试名 `..._for_real_closed_loop` 误导 | `defer` | 命名清晰度问题；测试本身验证 runtime/storage 真实闭环，agent 内容 fake 属既成事实。 |
| P2-13 测试断言 `count("SuperInterviewer CLI")==2` 脆性 | `defer` | 实现细节绑定；非阻塞测试质量。 |
| P2-14 边界扫描为朴素字符串扫描 | `defer` | 与 7-2 一致且当前无别名 import；可后续强化为 AST 级，非阻塞。 |
| P2-15 `resolve_workspace` 带 `mkdir` 副作用 + `--workspace ""` 边界 | `defer` | 边界清洁度；当前无人传空串，非阻塞。 |
| P2-16 收集态 `/report` vs `generate report` 不对称 | `defer` | 设计自洽（仅 `/` 前缀为控制 token）；UX 不一致，非阻塞。 |

> 全部 P2 已登记、已分类（五类之一），无未分类 P2。无 P0/P1，测试证据完整 ⇒ `Done Eligibility：YES`。

---

## AC Trace Matrix

| AC | 摘要 | 代码证据 | 测试证据 | Verdict |
| --- | --- | --- | --- | --- |
| AC1 | 可启动 CLI 入口 + `--workspace` 缺省行为明确 | `superinterviewer/__main__.py:37`（`DEFAULT_WORKSPACE_DIRNAME`）、`:146-150`（`resolve_workspace`：缺省 `cwd/.superinterviewer-workspace`，`mkdir(parents=True, exist_ok=True)`）、`:153-169`（`main`：argparse + 输出 `Workspace:` 与默认说明 + 调 `run_session_loop`）、`:188-189`（`python -m` 入口） | `tests/test_cli_entrypoint_and_answer_submit_mode.py:60-79`（`test_default_workspace_is_named_child_and_announced`：断言默认子目录、自动创建、输出含 `Workspace:` 与 `默认 workspace`、exit 0） | COVERED |
| AC2 | 入口使用真实 Runtime + 生产模块，不得用 `fake_runtime.py`/test factory | `superinterviewer/__main__.py:130-143`（`build_runtime`：`SuperInterviewerRuntime(RuntimeDependencies(store=WorkspaceStore, memory=_RuntimeMemoryAdapter(reader), context_builder=_RuntimeContextBuilder(reader, ContextPackBuilder()), skill_loader=SkillLoader, agent_harness=_RuntimeAgentHarness(FakeAgentHarness), reviewer_harness=ReviewerAgentFakeHarness, validation_gate=RuntimeValidationGate))`）、`:10-34`（import 生产模块，无 `cli.fake_runtime`、无 `tests/`）；真实 `MemoryReadAdapter` 实例化于 `:132` 并用于 `read_state`（`:62-63`）与 context 读取（`:116-118`） | `tests/test_cli_entrypoint_and_answer_submit_mode.py:81-112`（`test_build_runtime_uses_production_entrypoint_for_real_closed_loop`：`build_runtime(workspace)` 跑通真实闭环，事件序列 + `answer_text` + `state.json completed`） | COVERED（含 P2-2 占位说明；真实 `MemoryReadAdapter` 已用，context 读取在 fake 轨道恒回退为空——见 P2-2/P2-4） |
| AC3 | 真实终端多行回答提交模式；只生成 `RawCommand(intent="submit_answer")`；不扩展 `RawIntent` 7 类 | `superinterviewer/cli/session_loop.py:43-75`（收集态：`/answer` 进入并提示、逐行累积、`/send` 按 `\n` 连接调 `parse_raw_command(joined, submit_answer=True)`、`/cancel` 丢弃、收集态控制 token 续跑）、`superinterviewer/cli/parser.py:10-18`（`RawIntent` 7 类枚举未变）、`:54,83`（`submit_answer=True` 路径产出 `intent="submit_answer"`、`payload.answer_text=raw_text`）；CLI 不写事件、不清洗/摘要/评分 | `tests/test_cli_entrypoint_and_answer_submit_mode.py:81-112`（多行 → `answer_text="first line\nsecond line"`、事件含 `answer_submitted`）、`:114-127`（`/cancel` 丢弃后无回答事件） | COVERED |
| AC4 | 非法输入/收集态非法 token 续跑，仅 `/exit`/EOF 退出 | `superinterviewer/cli/session_loop.py:69-72`（普通态 `except ParseError` → `输入无法识别: {error}` 续跑）、`:60-64`（收集态控制 token → 提示续跑） | `tests/test_session_interaction_loop_integration.py:108-123`（`test_session_loop_continues_after_parse_error`：`???` → 续跑）、`tests/test_cli_entrypoint_and_answer_submit_mode.py:129-144`（`test_collecting_exit_token_continues_until_cancel_then_exit`：收集态 `/exit` 续跑） | COVERED |
| AC5 | `/exit` 不修改 `events.jsonl`/`state.json`；状态摘要来自 Runtime `CliViewModel` | `superinterviewer/cli/session_loop.py:69-70`（`/exit` 经 `run_cli_step` → `runtime.handle_raw_command`）、`superinterviewer/runtime/runtime.py:82-91`（`exit_or_resume_display` → READ_ONLY 短路，不 commit）；CLI 无状态缓存 | `tests/test_session_interaction_loop_integration.py:297-314`（`test_exit_does_not_persist_events`：`/exit` 前后 `events`/`state` 不变）、`tests/test_cli_entrypoint_and_answer_submit_mode.py:106-109`（7-3 闭环事件列表精确为 5 类、无 exit 事件） | COVERED（P2-5：缺 `build_runtime` 接线显式测试，证据间接充分） |
| AC6 | `parser.py`/`renderer.py`/`session_loop.py` 不得 import storage/memory；组合根唯一允许；可复跑静态扫描 | `superinterviewer/cli/session_loop.py:1-9`（仅 import `cli.parser`/`cli.renderer`/`runtime.command_router`/`runtime.runtime`，无 storage/memory）、`superinterviewer/__main__.py:10-34`（组合根 import storage/memory/agents/skills/context，DI 天然职责） | `tests/test_cli_entrypoint_and_answer_submit_mode.py:146-152`（`test_cli_boundary_files_do_not_import_storage_or_memory`：7 个禁用 token，含 `superinterviewer.context.memory_read_adapter`，为 7-2 6 token 的超集）、`tests/test_session_interaction_loop_integration.py:136-146`（7-2 `test_cli_files_keep_storage_and_memory_boundaries_out` 仍通过）、`:125-134`（`test_session_loop_calls_real_runtime_without_store_access` 仍通过） | COVERED |
| AC7 | 真实终端可复跑 manual QA 序列 + 可观察输出 + 事件序列 + `state.json completed` | `superinterviewer/__main__.py:153-169`（`main` 真实入口） | Dev Agent Record（`_bmad-output/implementation-artifacts/stories/7-3-cli-entrypoint-and-answer-submit-mode.md:239`）记录序列/输出/事件/`answer_text`/`completed`；本次独立真实子进程复跑（见 Test Evidence）复核一致 | COVERED |
| AC8 | 回归门禁：全量 unittest + `contracts.validate ok=true`，不破坏 7-1/7-2 | — | `python -B -m unittest discover -s tests -p "test_*.py" -q` → 230/230 OK；`python -B -m superinterviewer.contracts.validate` → `ok=True`；7-1/7-2 聚焦 29/29 OK（见 Test Evidence） | COVERED |
| AC9 | 停在 `review`，不得直接登记 `done` | `_bmad-output/implementation-artifacts/stories/7-3-cli-entrypoint-and-answer-submit-mode.md:7`（`Status: review`）、`:241`（“本 Story 已停在 review；不得直接登记 done”）、`_bmad-output/implementation-artifacts/sprint-status.yaml:91`（`7-3-...: review`） | 本审计产出 `Verdict: PASS` / `Done Eligibility: YES` / `Allowed Status Transition: review -> done`，满足 AC9 要求的 done 登记证据标准 | COVERED |

---

## Boundary Check（控制边界逐条核对）

来源：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:247-260`（FA-INV-01~10）、`:43`（cli/ ORCHESTRATION 输入边界）；`mvp_execution_design.md:604-621`（依赖方向 + §3.3 禁止依赖）；`execution_graph.md:150-159`（FORBIDDEN DEPENDENCIES）。

| 不变量 | 7-3 一致性 | 证据 |
| --- | --- | --- |
| FA-INV-01 Runtime 唯一 CONTROL_PLANE | ✅ CLI 只提交 `RawCommand`、渲染 `CliViewModel`，不决定流程 | `superinterviewer/cli/session_loop.py:18-21,69-70` |
| FA-INV-02 Runtime 唯一 STATE OWNER | ✅ CLI 不写状态；多行提交只生成 `RawCommand`，事件由 Runtime 提交 | `superinterviewer/cli/session_loop.py:50-55`（`/send` 仅 `parse_raw_command(..., submit_answer=True)`） |
| FA-INV-03 Runtime 唯一 FLOW OWNER | ✅ `/done`/`/exit`/`/answer`+`/send` 为输入/收集 token，能否推进由 Runtime `StateGuard` 决定 | `superinterviewer/cli/session_loop.py:65-75`；`superinterviewer/runtime/runtime.py:97-110` |
| FA-INV-04 Agent Layer 只拥有 EXECUTION | ✅ 组合根 import agents 作为执行 harness，不越权 | `superinterviewer/__main__.py:10-11,139-140` |
| FA-INV-05 Tool Router 只拥有 TOOL ACCESS | ✅ 本 Story 不涉及 tools/ | N/A |
| FA-INV-06 Memory Layer 只拥有 MEMORY | ✅ 组合根 import memory；CLI 三文件不 import | `superinterviewer/__main__.py:17-23,132`；边界测试 `tests/test_cli_entrypoint_and_answer_submit_mode.py:146-152` |
| FA-INV-07 Policy 由 Runtime 强制执行 | ✅ 本 Story 不改 Runtime/Reviewer | 未修改 `superinterviewer/runtime/runtime.py`、`runtime_support.py`、`validation_gate.py` |
| FA-INV-08 框架输出降级为 AgentDraft/ToolResult/ReviewResult | ✅ 组合根用 fake harness 产 `AgentDraft`/`ReviewResult`，不引入新框架输出 | `superinterviewer/__main__.py:139-140`；`superinterviewer/agents/fake_harness.py:22-37` |
| FA-INV-09 `events.jsonl` 事实源、`state.json` 可重建 | ✅ `/exit` 不修改 `events.jsonl`/`state.json` | AC5 证据 |
| FA-INV-10 `blocking_issue=fact_conflict` 正交阻塞 | ✅ 本 Story 不碰状态机 | 未修改 `state_guard.py` |

**FORBIDDEN DEPENDENCIES**：`parser.py`/`renderer.py`/`session_loop.py` 源码不含 `superinterviewer.storage` / `superinterviewer.context.memory_read_adapter` / `WorkspaceStore` / `append_event` / `rebuild_state` / `MemoryReadAdapter` / `StateGuard`（实测通读 + `tests/test_cli_entrypoint_and_answer_submit_mode.py:146-152` + `tests/test_session_interaction_loop_integration.py:136-146` 双重断言）。

**组合根位置**：runtime 装配唯一在 `superinterviewer/__main__.py:130-143`（`build_runtime`），import storage/memory/agents/skills/context；`parser.py`/`renderer.py`/`session_loop.py` 未成为组合根。依赖方向 `cli -> runtime -> agents`、`runtime -> context -> storage`、`runtime -> skills` 与 `mvp_execution_design.md:604-611` 一致。组合根 import storage/memory 是 DI 天然职责，`FORBIDDEN DEPENDENCIES` 强制对象为 `cli/` 三文件（Story:92），不违反。

**fake/stub/real runtime 策略**：
- 装配**真实 `SuperInterviewerRuntime`**（`superinterviewer/__main__.py:133`）、真实 `WorkspaceStore`（`:135`）、真实 `MemoryReadAdapter`（`:132`，用于 `read_state` 与 context 读取）、真实 `ContextPackBuilder`（`:137`）、真实 `SkillLoader`（`:138`，从 `contracts/fixtures/skill_contract/` 加载 7 份 skill contract）、真实 `RuntimeValidationGate`（`:141`）、真实 `ReviewerAgentFakeHarness`（`:140`，3-5 产出）。
- `agent_harness` 使用 `FakeAgentHarness`（`superinterviewer/agents/fake_harness.py:20`，3-1~3-5 产出的生产 fake harness），经 `_RuntimeAgentHarness`（`superinterviewer/__main__.py:81-97`）适配 `AgentTask` 协议——这是 `3-8` blocked 既成事实，本 Story 不切换真实模型，符合 Story 范围（Story:121,135-136）。
- **未**使用 `superinterviewer/cli/fake_runtime.py`（7-1 fake Runtime，保留供 7-1 单测隔离，`renderer.py:6` 仍 import 其类型别名，未删除）；**未**复用 `tests/` 下 `runtime_for`/`_runtime_with_harness` test factory（`superinterviewer/__main__.py:10-34` 无 `tests/` import）。
- 唯一“fake”成分为 `agent_harness`（既有 FakeAgentHarness）；P2-2 的 `_RuntimeMemoryAdapter.read_for_context` 占位为 vestigial 死路径（被 `del memory` 丢弃），真实 memory 读取被尝试但 fake 轨道恒因 `source_refs` 缺口回退为空（P2-4），**无 fake 数据流向 agent/事件**（回退为空、非伪造），不构成“用 fake 冒充 real”。

---

## Test Evidence

| 命令 | 结果 |
| --- | --- |
| `python -B -m unittest tests.test_cli_entrypoint_and_answer_submit_mode tests.test_cli_shell_fake_runtime tests.test_session_interaction_loop_integration -v` | 29/29 OK（7-3 5 + 7-1 14 + 7-2 10） |
| `python -B -m unittest discover -s tests -p "test_*.py" -q` | 230/230 OK（与 Dev Agent Record `:225` 一致） |
| `python -B -m superinterviewer.contracts.validate` | `ok=True` |
| 真实终端 manual QA（`python -m superinterviewer --workspace <tmp>`，AC7 序列 `resume_001 job_001 backend` / `/answer` / `第一行回答` / `第二行回答` / `/send` / `/menu` / `/done` / `generate report` / `/exit`，真实子进程非 StringIO） | exit 0；`events.jsonl` = `session_created, answer_submitted, feedback_generated, session_ended, report_generated`；`answer_submitted.payload.answer_text` = `第一行回答\n第二行回答`；`state.json.lifecycle_state` = `completed`，`blocking_issue` = `None` |

> 说明：manual QA 子进程 stdout 中文在 cp936 捕获下 mojibake，但 `events.jsonl`/`state.json` 为正确 UTF-8（见 P2-8）。闭环事件序列与终态与 Dev Agent Record（Story:239）及 7-3 闭环测试断言一致。

---

## Status Consistency

| 项 | 值 | 一致性 |
| --- | --- | --- |
| Story 正文 `Status` | `review`（`_bmad-output/implementation-artifacts/stories/7-3-cli-entrypoint-and-answer-submit-mode.md:7`） | ✅ |
| `sprint-status.yaml` `7-3-...` | `review`（`_bmad-output/implementation-artifacts/sprint-status.yaml:91`） | ✅ |
| Dev Agent Record | “本 Story 已停在 review；不得直接登记 done”（Story:241）；done 登记需 `PASS`/`Done Eligibility: YES`/`Allowed Status Transition: review -> done`（Story:240） | ✅ |
| File List（Story:243-249） | `superinterviewer/__main__.py`（新增）、`superinterviewer/cli/session_loop.py`（修改）、`tests/test_cli_entrypoint_and_answer_submit_mode.py`（新增）、Story 文件、`sprint-status.yaml` | ✅ 与 git 工作区一致（`M session_loop.py`、`?? __main__.py`、`?? test_*.py`、`M sprint-status.yaml`） |
| `story-index.md` `7-3-...` | `ready-for-dev`（`_bmad-output/implementation-artifacts/stories/story-index.md:72`），总览 `Status = review \| 0`（`:16`） | ⚠️ 滞后（P2-1，`fix-during-status-registration`）——`new-story-registration`（`:68`）时同步为 `ready-for-dev`，dev 推进 `review` 未回写；Story 正文与 sprint 已一致，属投影索引滞后，不影响真实执行门禁 |

> `story-index.md` 为投影索引（`AGENTS.md:28`、`_bmad-output/implementation-artifacts/AGENTS.md:22`），非 source of truth；其滞后在 status-registration 阶段同步即可，不阻塞 `Done Eligibility：YES`。

---

## Ledger Issue Review

来源：`_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md`。

| Issue ID | 归属 | 状态 | 命中 7-3 | 处理结论 | 证据 |
| --- | --- | --- | --- | --- | --- |
| `PHASE-ISSUE-001` | `PROCESS-GATE-ALL` | `OPEN` | 是（跨 Story 门禁） | `RESOLVED_PENDING_REVIEW`（针对 `review -> done` 门禁）：本审计产出 `Verdict: PASS` / `Done Eligibility: YES` / `Allowed Status Transition: review -> done`，满足该 Issue 要求的“登记前明确采用的 review/re-review 证据标准”；Issue 作为 `PROCESS-GATE-ALL` 保持 `OPEN`（跨 Story 属性，后续 Story 仍需逐次检查） | 本报告 `Verdict`/`Done Eligibility`/`Allowed Status Transition`；Story `_bmad-output/implementation-artifacts/stories/7-3-cli-entrypoint-and-answer-submit-mode.md:212`（`DEFERRED_NON_BLOCKING`）；台账 `phase-issue-ledger.md:26` |
| `PHASE-ISSUE-007`/`019` | `7-1` | `RESOLVED` | 否 | `OUT_OF_SCOPE`（7-1 已 done，7-3 不回滚） | `phase-issue-ledger.md:32,44` |
| `PHASE-ISSUE-009` | `4-1` | `OPEN` | 否 | `OUT_OF_SCOPE`（不归属 7-3） | `phase-issue-ledger.md:34` |
| `PHASE-ISSUE-010~013` | `6-3`~`6-6` | `OPEN` | 否 | `OUT_OF_SCOPE`（约束 `3-8` 保持 blocked，不约束 7-3） | `phase-issue-ledger.md:35-38` |
| `PHASE-ISSUE-014~016` | `6-7`~`6-9` | `OPEN` | 否 | `OUT_OF_SCOPE`（不归属 7-3） | `phase-issue-ledger.md:39-41` |

**台账建议更新**（由状态登记代理在 `review -> done` 登记时执行，本次只读不改）：
- `PHASE-ISSUE-001`：追加一条 `7-3-cli-entrypoint-and-answer-submit-mode` `done registration` 记录，`OPEN -> OPEN`（保持 `PROCESS-GATE-ALL` 跨 Story 属性），证据为本审计报告 `Verdict: PASS` / `Done Eligibility: YES` / `Allowed Status Transition: review -> done` + done-registration 报告路径。处理模式 `status-registration-only-with-code-commit`。
- 无其他台账 Issue 需 7-3 处理；`3-8`/`6-3`~`6-6` 维持现状（`blocked`/`ready-for-dev`），不在 7-3 范围。

---

## Required Fixes（给修复代理的最小修复清单）

无 P0/P1 阻塞修复。P2 清理项（按分类，均不阻塞当前 `Done Eligibility：YES`）：

1. **[fix-during-status-registration]** P2-1：在 `story-index.md` 将 `7-3-cli-entrypoint-and-answer-submit-mode` 由 `ready-for-dev` 同步为 `review`（或随 `review -> done` 登记同步为 `done`），并刷新总览计数。仅状态登记阶段操作。
2. **[fix-before-integration]** P2-2：清理 `_RuntimeMemoryAdapter.read_for_context` 占位与 `_RuntimeContextBuilder.build` 的 `del memory`——让 `memory.read_for_context` 真实委托（转换 `ContextPlan` 后调真实 `MemoryReadAdapter.read_for_context`，返回 `MemorySlice.to_dict()`），`_RuntimeContextBuilder.build` 使用 Runtime 传入的 `memory` 而非重读，消除占位与“不引入新 fake/stub”声明的字面冲突。在 3-8 真实模型接入轨道落地时一并处理。
3. **[fix-before-integration]** P2-4：在 3-8 真实模型接入、`source_refs` 完整后，移除或收紧 `_RuntimeContextBuilder._memory_slice` 的空 `MemorySlice` fallback，避免掩盖 `feedback_generated`/`report_generated` 丢失 `source_refs` 的回归。
4. **[defer]** P2-3/P2-5/P2-6/P2-7/P2-8：后续择机补 `_task_type_for` 不可达分支收口、`build_runtime` 接线 AC5 显式测试、收集态边界用例测试、`main()` 显式 `--workspace` 单测、Windows 控制台中文编码（既有问题）。均非阻塞。
5. **[defer]** P2-9~P2-16（交叉印证新增）：`/send` 路径 `try/except ParseError` 防御性对称、`_state_summary` 守卫、`main()` 结构化退出码、测试命名/脆性断言、AST 级边界扫描、`resolve_workspace` 副作用与 `--workspace ""` 边界、收集态 `/report` vs `generate report` 不对称。均为非阻塞清洁度/测试质量/健壮性项，后续择机处理。

---

## Status Registration Handoff

- Story Key：`7-3-cli-entrypoint-and-answer-submit-mode`
- Review Verdict：`PASS`
- Done Eligibility：`YES`
- P0 Count：`0`
- P1 Count：`0`
- P2 Count：`16`
- P2 Disposition Summary：
  - P2-1 `story-index.md` 快照滞后 → `fix-during-status-registration`
  - P2-2 `_RuntimeMemoryAdapter.read_for_context` 占位 + `del memory` → `fix-before-integration`
  - P2-3 `_task_type_for` 不可达 `CliBootstrapError` 分支 → `defer`
  - P2-4 空 `MemorySlice` fallback（fake 轨道既成事实） → `fix-before-integration`
  - P2-5 缺 `build_runtime` 接线 AC5 显式测试 → `defer`
  - P2-6 收集态边界用例测试不足 → `defer`
  - P2-7 `main()` 显式 `--workspace` 未单测 → `defer`
  - P2-8 Windows 控制台中文编码（既有） → `defer`
  - P2-9 `/send` 路径无 `try/except ParseError` 对称（当前不可达） → `defer`
  - P2-10 `_state_summary` 未守卫 `read_state`（正常闭环不可达） → `defer`
  - P2-11 `main()` 无结构化非零退出码 → `defer`
  - P2-12 测试名 `..._for_real_closed_loop` 误导 → `defer`
  - P2-13 测试断言 `count("SuperInterviewer CLI")==2` 脆性 → `defer`
  - P2-14 边界扫描为朴素字符串扫描 → `defer`
  - P2-15 `resolve_workspace` `mkdir` 副作用 + `--workspace ""` 边界 → `defer`
  - P2-16 收集态 `/report` vs `generate report` 不对称 → `defer`
- Blocking Codes：无
- Allowed Status Transition：`review -> done`

> 满足 `Verdict: PASS` 且 `Done Eligibility: YES` 且 `P0 Count: 0` 且 `P1 Count: 0`，故允许 `Allowed Status Transition: review -> done`。状态登记代理在执行 `review -> done` 登记时，须在 done-registration 报告中引用本审计的 `PASS` / `Done Eligibility: YES` / `Allowed Status Transition: review -> done` 作为 `PHASE-ISSUE-001`（`PROCESS-GATE-ALL`）要求的证据标准，并同步 `story-index.md`（P2-1）。`3-8`/`6-3`~`6-6` 维持现状，不在 7-3 范围。

---

## Cross-Verification（子代理层交叉印证）

本审计重跑三个并行对抗式子代理层做交叉印证：

- **Edge Case Hunter**（含 spec + 项目读权限）：`AGREE with PASS`（P0=0, P1=0）。实测确认 `read_for_context` 在 fake 闭环恒抛 `MemorySliceContractError`（`session_created`/`answer_submitted`/`session_ended` 顶层 `source_refs` len=0），context pack 恒为空；`_task_type_for` `CliBootstrapError` 经 `build_context` 调用链追踪确认**真正不可达**（仅 3 个已映射角色触发 `build_context`）；`RawIntent` 7 类未扩展、`run_cli_step` 签名保持、边界扫描/组合根隔离/`fake_runtime.py` 保留/无 test factory 复用 全部 PASS；230/230 + `ok=true` 复跑通过。明确认定 P2-2 不构成 P1：(a) 无 fake 数据流向 agent/事件（回退为空、非伪造），(b) 真实 `MemoryReadAdapter` 已构造并使用，(c) `read_for_context` 失败为 3-8 既有 `source_refs` 缺口、非 7-3 引入，(d) Story 显式排除真实模型内容。
- **Acceptance Auditor**（含 spec + 项目读权限）：`AGREE with PASS`。独立重建 AC Trace Matrix，9/9 AC `COVERED`，无分歧；独立复跑 230/230 + `ok=true`；确认 `fake_runtime.py` 保留、`RawIntent` 7 类未变、`/exit` 只读短路、`build_context` 仅达 3 角色（P2-3 不可达成立）；确认 P2-2 占位在 Dev Agent Record 未显式记录但净行为真实；`story-index.md` 滞后（P2-1）为唯一状态不一致且非阻塞。
- **Blind Hunter**（仅源码、无 spec）：`CHALLENGES PASS`，提出 3 个 P1——经对抗式复核**全部驳回**：
  - F1（`/send` 路径无 `try/except ParseError`）：驳回——`session_loop.py:52` 的 `answer_text.strip() == ""` 预过滤空/空白文本，而 `parse_raw_command(text, submit_answer=True)` 在 `submit_answer=True` 下仅对空/空白文本抛 `ParseError`（`parser.py:56-57,81-82,83-84`），故 `/send` 路径 `ParseError` 不可达；非 `ParseError` 运行时异常超出 AC4 范围且与 7-2 一致。降为 P2-9（`defer`，防御性对称补强）。
  - F2（`CliBootstrapError` 未捕获）：驳回为 P1——Edge Case Hunter 实测追踪确认 `build_context` 仅对 3 个已映射角色调用，`CliBootstrapError` 真正不可达。维持 P2-3（`defer`）。
  - F3（`_RuntimeMemoryAdapter` fake 占位）：驳回为 P1——Edge Case Hunter + Acceptance Auditor 双重确认无 fake 数据流向、真实 `MemoryReadAdapter` 已用、`source_refs` 缺口为 3-8 既有、Story 排除真实内容。维持 P2-2（`fix-before-integration`）。
  - Blind Hunter 另提 F4~F12（空 fallback/EOF 丢弃/`_state_summary` 未守卫/`main` 退出码/测试命名/脆性断言/朴素扫描/`resolve_workspace` 副作用/缺边界用例）——均归为 P2（P2-4/P2-6/P2-10~P2-16），分类见上。

**交叉印证结论**：3 个子代理中 2 个（Edge Case Hunter、Acceptance Auditor，均含 spec 上下文）`AGREE with PASS`；1 个（Blind Hunter，无 spec 上下文）的 3 个 P1 挑战经对抗式复核全部驳回（F1 经预过滤不可达，F2/F3 经实测追踪确认不可达/无 fake 数据流向）。`Verdict: PASS` / `Done Eligibility: YES` / `Allowed Status Transition: review -> done` 维持。交叉印证新增 8 个 `defer` P2（P2-9~P2-16）并精化 P2-2/P2-4 表述（`read_for_context` 恒失败、context pack 恒空），不影响 done 资格。
