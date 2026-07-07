---
baseline_commit: 0191d7e4dd64aa34c093e1f0592c1dc9f6452da4
---

# Story 7-3: CLI 启动入口与终端回答提交模式（`python -m superinterviewer` 可启动入口 + 真实终端多行回答提交模式，承接 EPIC 7 用户可见 CLI 闭环缺口）

Status: done

> **EPIC 7 follow-up 声明（必须在开发前确认）**：本 Story 是 EPIC 7 的 follow-up Story，**不回滚 `7-1-cli-shell-fake-runtime`（done）与 `7-2-session-interaction-loop-integration`（done）**。本 Story 只补齐 7-1/7-2 之后仍存在的“用户可见 CLI 入口/交互提交”缺口：当前仓库**不存在 `superinterviewer/__main__.py` 或任何等价的 `python -m superinterviewer` 启动入口**（已实测：`Glob superinterviewer/**/__main__.py` 无任何匹配），也没有把真实 `SuperInterviewerRuntime` 装配好并交给 `run_session_loop` 的组合根（composition root）；同时 `run_session_loop` 目前按行读取，**没有真实终端多行回答收集模式**（`/answer` 进入收集、`/send` 提交、`/cancel` 取消）。
>
> **范围边界（必须严守）**：本 Story **只解决“用户可见 CLI 入口 / 交互提交”缺口**，**不解决真实模型内容缺口**。fake harness 内容（`3-1`~`3-7` 交付的固定/半固定输出）仍由 `6-3-skill-content-coverage-plan-v1` ~ `6-6-skill-content-review-contract-v1` + `3-8-real-model-harness-integration` 轨道闭环。`3-8-real-model-harness-integration` 当前状态为 `blocked`（硬前置 `6-3`/`6-4`/`6-5`/`6-6` 未全部 done），**这些是真实模型接入的硬前置，不是本 Story 的 blocker**。本 Story 完成后，用户可在本地终端跑通“创建会话 -> 提交多行回答 -> 查看菜单 -> 结束会话 -> 生成报告 -> completed -> 退出”的最小可见闭环，但闭环中的问题/点评/报告内容仍来自 fake harness，直到 6-3~6-6 + 3-8 轨道完成。
>
> **状态登记纪律**：本 Story 由 `bmad-create-story` 生成，初始状态 `ready-for-dev`。本次只生成 Story 文档与状态登记，**不实现产品代码、不新增测试、不提交代码实现**。后续实现完成后必须停在 `review`，不得直接登记 `done`（见 AC9）。

## Story

作为 SuperInterviewer 的**CLI 启动入口与终端交互实现者**，
我想要新增一个可被真实用户在本地终端启动的 CLI 入口（`python -m superinterviewer --workspace <path>`），并在其中接入一个真实终端多行回答提交模式（`/answer` 进入收集 -> 逐行输入 -> `/send` 提交 / `/cancel` 取消），让 7-1/7-2 已经跑通的“parser -> 真实 `SuperInterviewerRuntime.handle_raw_command` -> renderer”链路真正对终端用户可达，
以便真实用户不需要读测试代码、不需要手写 Python 调用 `run_session_loop`，就能在本地终端完成“创建会话、提交多行回答、查看菜单、结束会话、生成报告、退出”的最小可见闭环，同时严守 CLI 控制边界：CLI 只采集输入、调用 `SuperInterviewerRuntime.handle_raw_command`、渲染 `CliViewModel`，绝不在 CLI 交互层直接访问 `EventStore` / `WorkspaceStore.append_event` / `MemoryReadAdapter`。

## Acceptance Criteria（验收标准）

1. **可启动 CLI 入口**：存在 `superinterviewer/__main__.py`（或等价的 `python -m superinterviewer` 入口），真实用户可通过 `python -m superinterviewer --workspace <path>` 启动 CLI 并进入交互循环；`--workspace` 缺省时的默认 workspace 行为必须明确（例如默认指向 `cwd` 下一个具名子目录并自动创建，或显式要求用户传入），且该默认行为在启动时的终端输出与 Story Dev Agent Record 中均需写明，不得出现“默认行为未定义”或“静默写入用户任意 cwd 根目录”。[Source: AGENTS.md#构建、测试与本地开发命令, 9-14行][Source: 7-2-session-interaction-loop-integration.md#Project Structure Notes, 124-136行]
2. **入口使用真实 Runtime**：入口必须装配并使用真实的 `SuperInterviewerRuntime.handle_raw_command`（Story 1-5 产出），**不得**使用 `superinterviewer/cli/fake_runtime.py`（7-1 的 fake Runtime，仅供单元测试隔离），也**不得**使用任何 test factory（例如 `tests/test_runtime_real_eventstore.py::runtime_for` 或 `tests/test_session_interaction_loop_integration.py::_runtime_with_harness`）。装配所需的真实依赖必须使用生产模块：`WorkspaceStore`（`superinterviewer/storage/workspace_store.py`）、`MemoryReadAdapter`（`superinterviewer/context/memory_read_adapter.py`，5-1 产出）、`ContextPackBuilder`（`superinterviewer/context/context_pack_builder.py`，5-2 产出）、`SkillLoader`（`superinterviewer/skills/loader.py`，6-1 产出）、`RuntimeValidationGate`（`superinterviewer/runtime/validation_gate.py`，1-3 产出）、`ReviewerAgentFakeHarness`（`superinterviewer/agents/reviewer.py`，3-5 产出）；`agent_harness` 因 `3-8` 仍 `blocked` 而使用 `3-1`~`3-5` 交付的 fake harness（例如 `superinterviewer/agents/fake_harness.py` 中的 `FakeAgentHarness` 或等价聚合 fake），**本 Story 不切换真实模型**。[Source: 1-5-runtime-full-closed-loop.md#Acceptance Criteria][Source: 3-8-real-model-harness-integration.md#阻塞条件, 5-9行][Source: tests/test_runtime_real_eventstore.py:11-26, 37-68行 参考 wiring]
3. **真实终端多行回答提交模式**：真实终端交互循环支持多行回答收集模式——`/answer` 进入收集态（终端给出可读提示，例如“进入回答收集，输入 `/send` 提交、`/cancel` 取消”），随后逐行收集用户输入，`/send` 把收集到的多行文本（按 `\n` 连接）提交为**一个** `RawCommand(intent="submit_answer")`（`payload.answer_text` 携带完整原文），`/cancel` 丢弃已收集内容并回到普通命令态；提交后**只生成 `RawCommand`**，CLI **不写任何事件**、不对回答内容做清洗/摘要/评分。`/answer`、`/send`、`/cancel` 是 CLI 交互层的收集控制 token，由 `session_loop.py` 的交互循环拦截处理，**不**作为新的 `RawCommand.intent` 注入 `parser.py` 的 7 类意图枚举（`parser.py` 的 `RawIntent` 7 类枚举不得扩展）。[Source: 7-1-cli-shell-fake-runtime.md#AC3 多行回答提交只生成 RawCommand, 23行][Source: prd-rewritten-v2.1.md#FR-7 接收用户回答, 179-189行]
4. **非法输入后继续运行**：`run_session_loop`（或等价交互循环）在遇到非法/未知输入（parser 抛出 `ParseError`）或收集态下的非法控制 token 时，必须**继续运行**并给出可读错误（例如沿用 7-2 的 `输入无法识别: ...` 文案），不得因单条非法输入退出循环或崩溃；只有在 `/exit`（或 `EOF`）时才结束循环。[Source: 7-2-session-interaction-loop-integration.md#P2-2 CLOSED_FIXED_IN_7-2, 42-43行][Source: superinterviewer/cli/session_loop.py:16-27 现有 ParseError 续跑实现]
5. **`/exit` 不修改状态**：真实执行 `/exit` 前后，`events.jsonl` 与重建后 `state.json` 不发生任何变化；`/exit` 渲染的状态摘要必须来自 Runtime 返回的 `CliViewModel`，不得来自 CLI 自行缓存的旧数据。[Source: 7-2-session-interaction-loop-integration.md#AC6 /exit 真实不修改状态, 26行][Source: tests/test_session_interaction_loop_integration.py:297-314 test_exit_does_not_persist_events]
6. **CLI 边界扫描**：`parser.py`、`renderer.py`、`session_loop.py` 三个文件**不得**直接 `import` `superinterviewer.storage` / `superinterviewer.context.memory_read_adapter`，不得出现对 `WorkspaceStore`、`append_event`、`rebuild_state`、`MemoryReadAdapter`、`StateGuard` 的直接引用；runtime 装配（即真正 `import` storage/memory/agents/skills 并构造 `RuntimeDependencies` 的代码）必须放在安全的 composition root——`superinterviewer/__main__.py`（入口本身即组合根）或 `superinterviewer/runtime/` 下的辅助模块（例如 `bootstrap.py`），**不得**塞进 `parser.py`、`renderer.py`、`session_loop.py`。边界扫描需以可复跑的静态检查形式落地（测试或脚本断言上述三个文件源码不含禁用 import/符号）。[Source: execution_graph.md#FORBIDDEN DEPENDENCIES, 157行][Source: mvp_execution_design.md#3.3 禁止依赖, 614-621行][Source: tests/test_session_interaction_loop_integration.py:136-146 test_cli_files_keep_storage_and_memory_boundaries_out]
7. **真实终端可复跑 manual QA 序列**：Story Dev Agent Record 提供至少一条真实终端可复跑的 manual QA 命令序列，覆盖 `create -> answer -> menu -> done -> report -> completed -> exit`，例如：
   ```text
   python -m superinterviewer --workspace ./tmp-qa-ws
   resume_001 job_001 backend
   /answer
   第一行回答
   第二行回答
   /send
   /menu
   /done
   generate report
   /exit
   ```
   该序列必须能在真实终端（非 `StringIO` 喂入）复跑，且 Dev Agent Record 记录每一步的可观察终端输出与对应 `events.jsonl` 事件类型序列（期望含 `session_created`、`answer_submitted`、`feedback_generated`、`session_ended`、`report_generated`，最终 `state.json` 为 `completed`）。[Source: tests/test_session_interaction_loop_integration.py:204-227 test_real_closed_loop_reaches_report_states_through_cli_steps]
8. **回归门禁**：实现完成后回归 `python -B -m unittest discover -s tests -p "test_*.py" -q` 全量通过，且 `python -B -m superinterviewer.contracts.validate` 返回 `ok=true`；不得因新增 `__main__.py` / 组合根 / 多行收集模式破坏 7-1、7-2 既有测试（含 `tests/test_cli_shell_fake_runtime.py`、`tests/test_session_interaction_loop_integration.py`）。[Source: AGENTS.md#构建、测试与本地开发命令, 10-12行][Source: 7-2-session-interaction-loop-integration.md#Debug Log References, 197-198行]
9. **停在 review，不得直接登记 done**：本 Story 实现完成后状态必须停在 `review`，**不得**由 dev agent 直接登记 `done`。`done` 登记必须等待后续 code-review / re-review 产出 `Verdict: PASS` / `Done Eligibility: YES` / `Allowed Status Transition: review -> done` 三项证据，并在 done-registration 报告中引用 `PHASE-ISSUE-001`（`PROCESS-GATE-ALL`）证据标准后才可执行。[Source: _bmad-output/implementation-artifacts/AGENTS.md#状态判断, 22-26行][Source: phase-issue-ledger.md#PHASE-ISSUE-001, 26行]

## Tasks / Subtasks（任务/子任务）

> 本 Story 已完成 dev 实现，当前停在 `review`，不得直接登记 `done`。

- [x] Task 0（前置门禁，必须最先执行）：`preflight` triage
  - [x] 0.1 读取 `phase-issue-ledger.md`，筛选归属本 Story 或 `PROCESS-GATE-ALL` 的问题；确认 `PHASE-ISSUE-001` 为 `PROCESS-GATE-ALL` 非阻塞门禁（仅约束后续 `review -> done` 登记），`3-8` blocked 与 `6-3`~`6-6` ready-for-dev 不是本 Story blocker。
  - [x] 0.2 交叉核对 `sprint-status.yaml`、`story-index.md`、7-1/7-2 Story 正文与 done-registration，确认 `7-1`/`7-2` 为 `done`、本 Story 不回滚其状态。
  - [x] 0.3 实测确认当前无 `superinterviewer/__main__.py`，且 `run_session_loop` 当前无多行收集模式（`/answer`/`/send`/`/cancel`）。
- [x] Task 1：实现可启动 CLI 入口与组合根（AC: 1, 2, 6）
  - [x] 1.1 新增 `superinterviewer/__main__.py`，用 `argparse` 解析 `--workspace <path>`，明确默认 workspace 行为（建议默认指向 `cwd` 下具名子目录并自动创建，避免静默写入 cwd 根）。
  - [x] 1.2 在组合根（`__main__.py` 或 `superinterviewer/runtime/bootstrap.py` 辅助模块）装配 `RuntimeDependencies`：`store=WorkspaceStore(workspace)`、`memory=MemoryReadAdapter(workspace)`、`context_builder=ContextPackBuilder()`、`skill_loader=SkillLoader()`、`agent_harness=` fake harness（`3-8` blocked 前用 `FakeAgentHarness` 或等价聚合）、`reviewer_harness=ReviewerAgentFakeHarness()`、`validation_gate=RuntimeValidationGate()`；构造 `SuperInterviewerRuntime(dependencies)`。
  - [x] 1.3 入口调用 `run_session_loop(runtime, input_stream=sys.stdin, output_stream=sys.stdout)`，`/exit` 或 `EOF` 时干净退出。
  - [x] 1.4 不得复用 `tests/` 下任何 `runtime_for` / `_runtime_with_harness` test factory；组合根必须直接 `import` 生产模块。
- [x] Task 2：实现真实终端多行回答提交模式（AC: 3, 4）
  - [x] 2.1 在 `session_loop.py` 的交互循环中新增“回答收集态”：`/answer` 进入收集态并输出可读提示；收集态下逐行累积文本。
  - [x] 2.2 `/send` 把累积文本按 `\n` 连接，调用 `parse_raw_command(joined, submit_answer=True)` 产出 `RawCommand(intent="submit_answer")`，再交 `runtime.handle_raw_command`；`/cancel` 丢弃累积文本回到普通命令态。
  - [x] 2.3 收集态下的非法 token 与普通态下的 `ParseError` 均输出可读错误并继续循环（AC4）。
  - [x] 2.4 保持 `parser.py` 的 `RawIntent` 7 类枚举不变；`/answer`/`/send`/`/cancel` 作为循环控制 token，不进入 parser 意图枚举。
- [x] Task 3：保证 `/exit` 与只读边界（AC: 5）
  - [x] 3.1 `/exit` 经 `parse_raw_command` 产出 `RawCommand(intent="exit")`，交 Runtime 返回只读 `CliViewModel`；CLI 不写事件、不缓存状态。
  - [x] 3.2 通过真实 `events.jsonl` / `state.json` 前后对比验证 `/exit` 无副作用（对齐 `test_exit_does_not_persist_events`）。
- [x] Task 4：CLI 边界扫描（AC: 6）
  - [x] 4.1 新增/扩展静态扫描测试，断言 `parser.py`、`renderer.py`、`session_loop.py` 源码不含 `superinterviewer.storage` / `MemoryReadAdapter` / `WorkspaceStore` / `append_event` / `rebuild_state` / `StateGuard` 等禁用 import/符号。
  - [x] 4.2 确认组合根（`__main__.py` 或 `runtime/bootstrap.py`）是唯一允许 `import` storage/memory 的位置。
- [x] Task 5：真实终端 manual QA（AC: 7）
  - [x] 5.1 在真实终端复跑 AC7 给出的命令序列，记录每步可观察输出与 `events.jsonl` 事件类型序列、最终 `state.json` 为 `completed`。
  - [x] 5.2 在 Dev Agent Record 记录真实终端复跑证据（非 `StringIO` 喂入）。
- [x] Task 6：回归与契约校验（AC: 8）
  - [x] 6.1 `python -B -m unittest discover -s tests -p "test_*.py" -q` 全量通过。
  - [x] 6.2 `python -B -m superinterviewer.contracts.validate` 返回 `ok=true`。
  - [x] 6.3 7-1/7-2 既有测试无回归。
- [x] Task 7：状态停在 `review`（AC: 9）
  - [x] 7.1 实现完成后把 Story 与 `sprint-status.yaml` 推进到 `review`，**不**登记 `done`。
  - [x] 7.2 在 Dev Agent Record 写明 `done` 登记需等待 code-review/re-review 的 `PASS` / `Done Eligibility: YES` / `Allowed Status Transition: review -> done`。

## Dev Notes（开发说明）

### 实现边界

- 控制边界：**ORCHESTRATION（编排）输入边界**，与 7-1/7-2 一致。CLI 只负责“采集输入、提交 `RawCommand`、渲染 `CliViewModel`”，**不直接读写会话状态、不决定流程走向、不执行 Agent/Tool**。[Source: final-architecture-v1.md#1.1 架构模块边界, 43行 cli/ 行][Source: epics_v2-1.md#EPIC 7 Control Boundary, 204行]
- 本 Story 不修改 `SuperInterviewerRuntime` 内部编排逻辑（10 步提交顺序、Blocked/ReadOnly 短路、retryable_error 重试等）——只是为其提供一个可被终端用户触达的启动入口与组合根。若发现真实 Runtime 行为与预期不符，应视为 1-5 的缺陷反馈/修复 1-5，不在 CLI 层绕过或补偿。

### 控制边界硬约束（组合根位置）

- `parser.py`、`renderer.py`、`session_loop.py` **绝不得** `import` `superinterviewer.storage` / `superinterviewer.context.memory_read_adapter` / `WorkspaceStore` / `MemoryReadAdapter`，也不得引用 `append_event` / `rebuild_state` / `StateGuard`。这三个文件是纯粹的边界转换与交互代码。
- runtime 装配（构造 `RuntimeDependencies` 并 `import` storage/memory/agents/skills 的代码）必须放在**安全的 composition root**：推荐 `superinterviewer/__main__.py`（入口本身即组合根，最简方案）；若希望 wiring 可被单元测试直接覆盖，可把装配逻辑抽到 `superinterviewer/runtime/bootstrap.py`（runtime 层辅助模块，依赖方向 `runtime -> storage/agents/skills/context` 已与现状一致），`__main__.py` 只做 `argparse` + 调用 `bootstrap.build_runtime(workspace)` + 调用 `run_session_loop`。**二选一，不得把 storage/memory import 塞回 `parser.py`/`renderer.py`/`session_loop.py`。**
- AC6 的边界扫描只覆盖 `parser.py`、`renderer.py`、`session_loop.py` 三个文件；组合根（`__main__.py` 或 `runtime/bootstrap.py`）`import` storage/memory 是允许且必需的——这是依赖注入组合根的天然职责。

### 契约不变量（必须遵守）

- **FA-INV-01**：Runtime 是唯一 CONTROL_PLANE——CLI 不得自行决定任何流程走向，只能提交 `RawCommand` 并等待 Runtime 返回 `CliViewModel`。
- **FA-INV-02**：Runtime 是唯一 STATE OWNER——CLI 不得写状态；多行回答提交只生成 `RawCommand(intent="submit_answer")`，事件由 Runtime 提交。
- **FA-INV-03**：Runtime 是唯一 FLOW OWNER——`/done`、`/exit`、`/answer`+`/send` 等在 CLI 层只是输入/收集 token，能否推进流程完全由 Runtime 的 `StateGuard` 决定。
[Source: final-architecture-v1.md#5 最终不变量, 251-253行]

### 可修改/新增的文件位置

- `superinterviewer/__main__.py`（**新增**）——`python -m superinterviewer` 入口；`argparse` 解析 `--workspace`，装配 `RuntimeDependencies`（或调用 `runtime/bootstrap.py`），调用 `run_session_loop`。
- `superinterviewer/runtime/bootstrap.py`（**可选新增**，仅当选择把组合根抽到 runtime 层时）——`build_runtime(workspace) -> SuperInterviewerRuntime` 辅助函数，集中 `import` storage/memory/agents/skills 并构造 `RuntimeDependencies`。
- `superinterviewer/cli/session_loop.py`（**修改**）——在 `run_session_loop` 中新增“回答收集态”与 `/answer`/`/send`/`/cancel` 处理；保持 `run_cli_step` 对外接口形状不变。
- `superinterviewer/cli/parser.py`（**原则上不修改**）——`RawIntent` 7 类枚举不得扩展；多行提交继续走 `parse_raw_command(text, submit_answer=True)` 现有路径。
- `superinterviewer/cli/renderer.py`（**不修改**）。
- `superinterviewer/cli/fake_runtime.py`（**不得删除**，保留供 7-1 单元测试隔离）。
- 不得修改 `superinterviewer/runtime/runtime.py`、`superinterviewer/runtime/runtime_support.py`、`superinterviewer/storage/`、`superinterviewer/agents/`、`superinterviewer/skills/`、`superinterviewer/context/` 下任何文件（只 `import` 调用其公开接口）。
- 新增/扩展测试：可新增 `tests/test_cli_entrypoint_and_answer_submit_mode.py`（或等价命名），覆盖组合根 wiring、多行收集模式、边界扫描、`/exit` 无副作用；不得删除或弱化 7-1/7-2 既有测试。

### 不得越过的控制边界

本 Story **绝不能**：

- 让 `parser.py`/`renderer.py`/`session_loop.py` 直接 `import` `superinterviewer.storage` 或 `superinterviewer.context.memory_read_adapter`，或调用 `WorkspaceStore.append_event` / `rebuild_state` / `MemoryReadAdapter` / `StateGuard`。[Source: execution_graph.md#FORBIDDEN DEPENDENCIES, 157行][Source: mvp_execution_design.md#3.3 禁止依赖, 619行]
- 在组合根之外（即 `parser.py`/`renderer.py`/`session_loop.py`）构造 `RuntimeDependencies` 或 `SuperInterviewerRuntime`。
- 让 CLI 直接判断状态或流程走向（例如自行判断“当前能否提交回答”）——`/answer`+`/send` 只生成 `RawCommand`，能否提交由 Runtime 决定。
- 为了让入口“看起来能跑”而复用 `tests/` 下的 `runtime_for` / `_runtime_with_harness` test factory——入口必须 `import` 生产模块装配。
- 扩展 `parser.py` 的 `RawIntent` 7 类枚举（`/answer`/`/send`/`/cancel` 是交互层 token，不是命令意图）。
- 切换真实模型 harness——`3-8` 仍 `blocked`，`agent_harness` 必须继续用 fake harness；本 Story 不解决 fake 内容缺口。
- 回滚 `7-1`/`7-2` 的 `done` 状态，或修改 `7-1`/`7-2`/`3-8` 的 Story 正文与状态登记。

### 依赖前置

- **硬性依赖 1**：`7-1-cli-shell-fake-runtime`（done）——复用 `parser.py`、`renderer.py`、`fake_runtime.py`（保留）、`session_loop.py`（本 Story 修改）。
- **硬性依赖 2**：`7-2-session-interaction-loop-integration`（done）——`run_session_loop` 已接入真实 `SuperInterviewerRuntime.handle_raw_command`，本 Story 在其上补“可启动入口 + 多行收集模式”。
- **硬性依赖 3**：`1-5-runtime-full-closed-loop`（done）及其 follow-up `1-5-runtime-gap-repair`（done）、`1-5-menu-actions-repair`（done）——提供可跑通的真实 Runtime 与 `/menu allowed_actions`。
- **组合根所需生产模块（均已 done）**：`2-1`/`2-2`（`WorkspaceStore`）、`5-1`（`MemoryReadAdapter`）、`5-2`（`ContextPackBuilder`）、`6-1`（`SkillLoader`）、`1-3`（`RuntimeValidationGate`）、`3-5`（`ReviewerAgentFakeHarness`）、`3-1`~`3-5`（fake agent harness）。
- **不是本 Story blocker**：`3-8-real-model-harness-integration`（blocked）与 `6-3`/`6-4`/`6-5`/`6-6`（ready-for-dev）是真实模型接入轨道的硬前置，决定的是“内容是否真实”，不是“CLI 是否可启动”。本 Story 完成后闭环内容仍为 fake，直到该轨道完成。
- **`PHASE-ISSUE-001`**（`PROCESS-GATE-ALL`）：非本 Story dev/review 阻塞项；仅约束后续 `review -> done` 登记的证据标准。

### fake/stub/real runtime 策略

- 本 Story **不引入新的 fake/stub**。组合根装配的是**真实 `SuperInterviewerRuntime`**（real runtime），唯一“fake”成分是 `agent_harness` 仍用 `3-1`~`3-5` 交付的 fake harness——这是 `3-8` blocked 的既成事实，本 Story 不改变。
- `7-1` 的 `fake_runtime.py` 继续保留，仅供 `parser.py`/`renderer.py` 单元测试隔离，**不得**作为本 Story 入口的 Runtime。

### 测试方式

- 使用标准库 `unittest`。
- **组合根 wiring 测试**：断言 `__main__.py`（或 `bootstrap.build_runtime`）构造的 `SuperInterviewerRuntime` 使用真实生产依赖（`WorkspaceStore`、`MemoryReadAdapter`、`ContextPackBuilder`、`SkillLoader`、`RuntimeValidationGate`、`ReviewerAgentFakeHarness`），且 `agent_harness` 为 fake harness（`3-8` blocked 前提下）；不得引用 `tests/` 下 test factory。建议用 `tempfile.TemporaryDirectory()` 隔离 workspace。
- **多行回答提交模式测试**：用 `StringIO` 喂入 `/answer` + 多行 + `/send` 序列，断言只生成 `RawCommand(intent="submit_answer")`、`events.jsonl` 含 `answer_submitted`（及后续 `feedback_generated`），CLI 不直接写事件；`/cancel` 丢弃后无回答事件。
- **续跑与 `/exit` 测试**：非法输入后续跑（对齐 7-2 `test_session_loop_continues_after_parse_error`）；`/exit` 前后 `events.jsonl`/`state.json` 不变（对齐 `test_exit_does_not_persist_events`）。
- **边界扫描测试**：扩展 `test_cli_files_keep_storage_and_memory_boundaries_out`，覆盖 `parser.py`、`renderer.py`、`session_loop.py` 不含禁用 import/符号（对齐 7-2 既有扫描）。
- **回归**：`python -B -m unittest discover -s tests -p "test_*.py" -q` 全量通过；`python -B -m superinterviewer.contracts.validate` 返回 `ok=true`。
- **真实终端 manual QA**：AC7 序列在真实终端复跑，Dev Agent Record 记录可观察输出与事件序列。

### Project Structure Notes（项目结构说明）

```text
superinterviewer/
  __main__.py            <- 本 Story 新增：python -m superinterviewer 入口 + 组合根（或调用 runtime/bootstrap.py）
  cli/
    parser.py            <- 7-1/7-2 产出，本 Story 原则上不改（RawIntent 7 类不扩展）
    renderer.py          <- 7-1/7-2 产出，本 Story 不改
    fake_runtime.py      <- 7-1 产出，保留供单元测试隔离，不得作为入口 Runtime
    session_loop.py      <- 7-2 产出，本 Story 修改：新增 /answer /send /cancel 多行收集态
  runtime/
    runtime.py           <- 1-5 产出，本 Story 只 import 调用 handle_raw_command，不修改
    bootstrap.py         <- 本 Story 可选新增：build_runtime(workspace) 组合根辅助（依赖方向 runtime -> storage/agents/skills/context）
  storage/               <- 组合根 import WorkspaceStore，cli/ 不得 import
  context/               <- 组合根 import MemoryReadAdapter / ContextPackBuilder，cli/ 不得 import
  agents/                <- 组合根 import fake harness / ReviewerAgentFakeHarness，cli/ 不得 import
  skills/                <- 组合根 import SkillLoader，cli/ 不得 import
```

依赖方向遵循 `mvp_execution_design.md` 第 604-611 行：`cli -> runtime -> agents`，组合根是唯一允许向下 `import` storage/memory/agents/skills 的位置。

### References（来源引用）

- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md#1.1 架构模块边界表（cli/ 行）, 39-49行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md#5 最终不变量 FA-INV-01~03, 247-260行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#1.1 Runtime API（handle_raw_command 签名与职责表）, 44-80行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#3.1 CLI→Runtime→Agent→Reviewer→Commit 主流程, 538-554行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#3.2 关键流程状态规则（提交回答）, 566-574行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#3.3 禁止依赖（cli/ 不得直接调用 WorkspaceStore.append_event）, 614-621行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#FORBIDDEN DEPENDENCIES（CLI cannot access EventStore directly）, 150-159行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#MOCK STRATEGY MAP（L6 CLI full fake，7-1 阶段；7-2 已切真实 Runtime）, 186-197行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/prd-rewritten-v2.1.md#FR-7 接收用户回答, 179-189行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/prd-rewritten-v2.1.md#FR-8 提供状态感知菜单, 191-201行]
- [Source: _bmad-output/implementation-artifacts/stories/7-1-cli-shell-fake-runtime.md#AC3 多行回答提交只生成 RawCommand, 23行]
- [Source: _bmad-output/implementation-artifacts/stories/7-2-session-interaction-loop-integration.md#AC1 真实 Runtime 替换, 21行]
- [Source: _bmad-output/implementation-artifacts/stories/7-2-session-interaction-loop-integration.md#AC6 /exit 真实不修改状态, 26行]
- [Source: _bmad-output/implementation-artifacts/stories/7-2-session-interaction-loop-integration.md#AC8 CLI 仍不得直接访问 EventStore, 28行]
- [Source: _bmad-output/implementation-artifacts/stories/3-8-real-model-harness-integration.md#阻塞条件（6-3/6-4/6-5/6-6 硬前置）, 5-9行]
- [Source: _bmad-output/implementation-artifacts/stories/1-5-runtime-full-closed-loop.md#Acceptance Criteria（真实 Runtime 闭环）]
- [Source: _bmad-output/implementation-artifacts/audits/code-review/7-2-session-interaction-loop-integration-re-review-20260707-1230.md#Verdict PASS / Done Eligibility YES / Allowed Status Transition review -> done]
- [Source: _bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md#PHASE-ISSUE-001 PROCESS-GATE-ALL, 26行]
- [Source: superinterviewer/cli/session_loop.py:1-27 现有 run_session_loop / run_cli_step 实现]
- [Source: superinterviewer/cli/parser.py:54-102 parse_raw_command 与 _classify（submit_answer 路径）]
- [Source: superinterviewer/runtime/runtime.py:72-91 SuperInterviewerRuntime.handle_raw_command]
- [Source: superinterviewer/runtime/dependencies.py:60-68 RuntimeDependencies 字段]
- [Source: tests/test_runtime_real_eventstore.py:11-26, 37-68 参考 wiring（RealStoreMemoryAdapter/ContextPackBuilder/SkillLoader；本 Story 不得复用 test factory）]
- [Source: tests/test_session_interaction_loop_integration.py:38-50 _runtime_with_harness 参考 wiring；136-146 边界扫描；204-227 closed loop；297-314 /exit 无副作用]

说明：本 Story 依赖的 `RawCommand`/`CliViewModel` 契约首见于 Story 0-1、0-8；真实 `SuperInterviewerRuntime.handle_raw_command` 由 1-5 产出并在 7-2 接入 CLI。本 Story 不重新定义任何字段名或枚举 token，只为该链路补一个可启动入口与真实终端多行提交模式。

## Dev Agent Record（开发代理记录）

### Agent Model Used

GPT-5 Codex（Codex desktop）。

### Conditional Preflight Triage

Preflight Verdict：`GO`。

- P0：无。
- P1：无。
- P2：`P2-1` 引用行号小偏差；`P2-2` 收集态 `/exit` 语义未显式规定；`P2-3` 默认 workspace 行为需落地。
- Story Issue IDs：`PHASE-ISSUE-001`。
- `PHASE-ISSUE-001`：`DEFERRED_NON_BLOCKING`。该 Issue 为 `PROCESS-GATE-ALL`，仅约束后续 `review -> done` 登记，不阻塞本 Story dev/review。
- `3-8-real-model-harness-integration` blocked 与 `6-3`~`6-6` ready-for-dev：`DEFERRED_NON_BLOCKING`，归属真实模型内容轨道，不阻塞 7-3 的 CLI 启动入口与 fake harness 闭环。
- 阻塞类分类：无 `BLOCKED_PRODUCT_DECISION_REQUIRED`、无 `BLOCKED_SCOPE_EXPANSION_REQUIRED`、无 `BLOCKED_DEPENDENCY_APPROVAL_REQUIRED`。

P2 处置：
- `P2-1`：实现时按真实 `tests/test_runtime_real_eventstore.py:95-106` 的 wiring 意图核对，但组合根未复用任何 `tests/` factory；`tests/test_cli_entrypoint_and_answer_submit_mode.py` 通过 `build_runtime()` 真实入口闭环覆盖。
- `P2-2`：收集态下 `/exit` 视为非法控制 token，输出“请先 /send 提交或 /cancel 取消”并继续收集；`test_collecting_exit_token_continues_until_cancel_then_exit` 覆盖。
- `P2-3`：`--workspace` 缺省时使用当前目录下 `.superinterviewer-workspace`，自动创建，并在启动输出中打印 `Workspace:` 与默认说明；`test_default_workspace_is_named_child_and_announced` 覆盖。

### Debug Log References

- `python -B -m unittest tests.test_cli_entrypoint_and_answer_submit_mode -q`：先红（缺 `superinterviewer.__main__`），实现后绿，5/5 OK。
- `python -B -m unittest tests.test_cli_entrypoint_and_answer_submit_mode tests.test_cli_shell_fake_runtime tests.test_session_interaction_loop_integration -q`：29/29 OK。
- `python -B -m unittest discover -s tests -p "test_*.py" -q`：230/230 OK。
- `python -B -m superinterviewer.contracts.validate`：`ok=true`。
- `python C:\Users\Administrator\.codex\plugins\cache\sisyphuslabs\omo\4.12.1\skills\programming\scripts\python\check-no-excuse-rules.py superinterviewer\__main__.py superinterviewer\cli\session_loop.py tests\test_cli_entrypoint_and_answer_submit_mode.py`：no violations。
- LSP diagnostics：`superinterviewer/__main__.py`、`superinterviewer/cli/session_loop.py`、`tests/test_cli_entrypoint_and_answer_submit_mode.py` 均 no diagnostics。
- `git diff --check`：退出 0；仅 Windows CRLF warning（非实质 whitespace error）。

### Completion Notes List

- 新增 `superinterviewer/__main__.py`，支持 `python -m superinterviewer --workspace <path>`；未传 `--workspace` 时默认使用当前目录下 `.superinterviewer-workspace`，启动时显式输出 workspace。
- 入口组合根直接 import 并装配生产模块：`WorkspaceStore`、`MemoryReadAdapter`、`ContextPackBuilder`、`SkillLoader`、`RuntimeValidationGate`、`ReviewerAgentFakeHarness`，并通过 runtime-facing adapter 使用 `FakeAgentHarness`；未复用 `tests/` factory，未使用 `cli/fake_runtime.py`。
- 真实接口差异处理：`RuntimeDependencies.ContextPlan` 与 context 层 `ContextPlan` 形状不同；在组合根中做最小转换。由于 `3-8` 仍 blocked、fake harness 不消费真实 context 内容，当前 runtime 事件缺少完整 `source_refs` 时，组合根给 `ContextPackBuilder` 空 `MemorySlice` fallback；该 fallback 仅覆盖 fake harness 轨道，后续真实模型接入应移除或收紧。
- `run_session_loop` 增加回答收集态：`/answer` 进入；逐行记录；`/send` 提交按 `\n` 连接的完整回答；`/cancel` 丢弃；收集态 `/exit` 等控制 token 续跑并提示先 `/send` 或 `/cancel`。
- `parser.py` 的 `RawIntent` 7 类枚举未扩展；`/answer`、`/send`、`/cancel` 仅在 CLI 交互层处理。
- `/exit` 仍经 Runtime 返回只读 `CliViewModel`；CLI 不写事件、不访问 `WorkspaceStore.append_event`、不缓存状态。
- Manual QA（真实 `python -m` 进程，非 `StringIO`）：命令序列为 `resume_001 job_001 backend` -> `/answer` -> `第一行回答` -> `第二行回答` -> `/send` -> `/menu` -> `/done` -> `generate report` -> `/exit`；可观察输出包含 `Workspace: ...`、`进入回答收集`、`当前分析`、`生成报告`、`故事沉淀候选`；事件序列为 `session_created,answer_submitted,feedback_generated,session_ended,report_generated`；`answer_text=第一行回答\n第二行回答`；最终 `state.json.lifecycle_state=completed`。
- 建议台账状态变更：`PHASE-ISSUE-001` 保持 `OPEN -> OPEN`，本 Story dev/review 阶段标记 `DEFERRED` / `DEFERRED_NON_BLOCKING`；后续 done registration 必须引用 code-review/re-review 的 `PASS` / `Done Eligibility: YES` / `Allowed Status Transition: review -> done` 证据标准。
- 2026-07-07 17:11 状态登记：基于复审报告 `Verdict：PASS`、`Done Eligibility：YES`、`Allowed Status Transition：review -> done`，完成 `review -> done` 登记；代码提交 `b3344b1e3225b0c8a422f765d2dba4b7d5cb5c5a`；`PHASE-ISSUE-001` 作为 `PROCESS-GATE-ALL` 保持 `OPEN -> OPEN`。

### File List

- `superinterviewer/__main__.py`（新增）
- `superinterviewer/cli/session_loop.py`（修改）
- `tests/test_cli_entrypoint_and_answer_submit_mode.py`（新增）
- `_bmad-output/implementation-artifacts/stories/7-3-cli-entrypoint-and-answer-submit-mode.md`（状态、Tasks/Subtasks、Dev Agent Record、File List）
- `_bmad-output/implementation-artifacts/sprint-status.yaml`（`7-3-cli-entrypoint-and-answer-submit-mode: review`）

### Change Log

- 2026-07-07：实现 CLI 入口、多行回答提交模式、组合根 wiring、聚焦测试与 manual QA；状态推进到 `review`。
- 2026-07-07 17:11：执行 `status-registration-only-with-code-commit`，先提交已审计通过代码，再将 Story / sprint / story-index / ledger 同步为 `done` 登记状态。
