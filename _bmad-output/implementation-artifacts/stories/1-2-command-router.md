---
baseline_commit: ff2c55043a22ccad9d5dafa7212243cb8c28e65c
---

# Story 1-2: CommandRouter 命令标准化（RawCommand→SessionCommand）

Status: done

## Story

作为 Runtime（运行时）内部的**命令路由器（CommandRouter）实现者**，
我想要实现 `route_command(raw: RawCommand) -> SessionCommand`，把 CLI Shell 提交的 7 类 `RawCommand` 意图标准化为 7 类带 `command_role` 的 `SessionCommand`，
以便 Runtime 后续能把标准化后的命令交给 `StateGuard` 做流程决策，而 `CommandRouter` 本身**不做任何最终 flow decision（流程决策）**，只做命令形态转换。

## Acceptance Criteria（验收标准）

1. **7 类 intent → 7 类 command_role 完整映射**：`route_command` 必须能把以下 7 类 `RawCommand.intent` 逐一映射为对应的 `SessionCommand.command_role`：创建会话选择简历/岗位/persona → 创建会话候选命令；多行回答提交 → 回答提交候选命令；`/menu` → 只读菜单命令；`/done` → 结束意图命令；`/exit` → 退出/恢复展示命令；冲突处理选择 → 冲突处理候选命令；报告生成请求 → 报告请求候选命令。[Source: contraction.md#2.1 RawCommand->SessionCommand mapping 最低映射规则表, 343-353行]
2. **命名产出的可追溯声明遵从**：由于 0-1 Story 已声明"源文档未给出 `RawCommand`/`SessionCommand` 逐字段 JSON 示例，具体字段名和枚举 token 是工程化命名"，本 Story 必须**复用 0-1 Story Dev Notes 中给出的 `command_role` 命名版本**（若 0-1 已落地实现代码，直接 import 其枚举；若 0-1 尚未落地，本 Story 需自行给出以下 7 个英文 token 作为权威命名，并在 Dev Notes 中显式标注："本 Story 是 `command_role` 具体 token 的首次工程化命名，后续 0-1/1-1/1-4/1-5 必须对齐本命名"）：`create_session_candidate`、`answer_submission_candidate`、`readonly_menu`、`end_intent_candidate`、`readonly_exit`、`conflict_resolution_candidate`、`report_request_candidate`。
3. **不做最终 flow decision**：`SessionCommand` 输出中不得包含 `state_decision`、`allowed`、`next_state`、`transition` 等流程决策字段；`route_command` 的输出只表达"这是什么类型的命令"，不表达"这个命令能不能执行"（后者是 `StateGuard` 的职责）。[Source: mvp_execution_design.md#1.1 Runtime API 职责表, 67行 route_command 规则][Source: contraction.md#2.1, 340行]
4. **CLI 不写事件**：`route_command` 的输入 `RawCommand` 不得携带 `event_type`、`state_change` 等状态写入字段；若输入中意外出现这些字段，`route_command` 必须拒绝并抛出明确错误，不得静默剥离后继续处理。[Source: contraction.md#2.1, 339行][Source: final-architecture-v1.md#5 最终不变量 FA-INV-01/02, 251-252行]
5. **未知 intent 拒绝**：给定一个不在 7 类枚举中的 `RawCommand.intent`（例如 `"unknown_intent"`），`route_command` 必须抛出明确错误，不得猜测映射到某个默认 `command_role`。[Source: 0-1-common-types-and-command-contracts.md#AC10, 22行 失败fixture—RawCommand]
6. **多行回答保留原文引用不做内容处理**：对多行回答提交类命令，`route_command` 只需把原始回答文本（或对其引用）搬运到 `SessionCommand` 的对应载荷字段，不得对回答内容做任何清洗、摘要、评分或语义处理——那些是 EPIC 3（Agent）的职责。[Source: epics_v2-1.md#EPIC 1 Scope.out, 18行][Source: mvp_execution_design.md#3.2 提交回答, 566-574行 第1步 "Runtime 先提交 answer_submitted，保存回答原文"（该提交本身属于 1-4，本 Story 只需正确搬运原文到 SessionCommand）]
7. **创建会话字段完整搬运**：对创建会话候选命令，`route_command` 必须把 `resume_id`、`job_id`、`persona_id` 三个字段从 `RawCommand` 完整搬运到 `SessionCommand`，不得丢字段。[Source: contraction.md#2.1 最低映射规则表, 347行][Source: mvp_execution_design.md#3.2 创建会话, 558-565行 第1步]
8. **幂等/确定性转换**：给定相同的 `RawCommand` 输入，`route_command` 必须每次返回结构一致的 `SessionCommand`（除非 `RawCommand` 本身携带时间戳等自然变化字段），不产生随机性或依赖外部可变状态。[Source: final-architecture-v1.md#5 最终不变量 FA-INV-01, 251行]
9. **无副作用**：`route_command` 不得写 `events.jsonl`、`state.json`，不得调用 Agent、Tool 或 Memory，只做纯数据转换。[Source: mvp_execution_design.md#3.3 写权限表, 622-630行][Source: execution_graph.md#L1 Runtime Bootstrap Layer L1.R2, 30行]
10. **失败样例覆盖**：至少提供 2 个失败样例的测试：(a) `intent` 非法；(b) `RawCommand` 携带禁止字段 `event_type`。两者都必须被 `route_command` 拒绝并抛出可读异常。

## Tasks / Subtasks（任务/子任务）

- [x] Task 1：确认/固化 `command_role` 7 类命名（AC: 2）
  - [x] 1.1 检查 0-1 Story 是否已落地具体 token；若未落地，采用本 Story 给出的命名并记录到 Dev Agent Record
- [x] Task 2：实现 `route_command(raw: RawCommand) -> SessionCommand`（AC: 1, 3, 6, 7, 8, 9）
  - [x] 2.1 实现 intent → command_role 映射表（字典驱动，不用 if-elif 硬编码链，便于后续扩展）
  - [x] 2.2 实现创建会话字段搬运逻辑
  - [x] 2.3 实现多行回答原文搬运逻辑
  - [x] 2.4 实现冲突处理选择、报告生成请求的字段搬运逻辑
- [x] Task 3：实现输入校验与拒绝路径（AC: 4, 5, 10）
  - [x] 3.1 校验 `RawCommand.intent` 在允许枚举内
  - [x] 3.2 校验 `RawCommand` 不含禁止字段（`event_type`、`state_change`）
- [x] Task 4：编写单元测试覆盖全部 AC（AC: 全部）

## Dev Notes（开发说明）

### 实现边界

- 本 Story 属于 **CONTROL_PLANE（控制面）与 ORCHESTRATION（编排）**，Runtime 是唯一 STATE OWNER 和 FLOW OWNER；`CommandRouter` 只做命令标准化，是编排链条的第一步，不做流程决策。[Source: final-architecture-v1.md#1 Control → Architecture Mapping, 32-33行]
- `CommandRouter` **不生成自然语言正文**，**不直接执行外部工具**，**不实现 Agent/Tool/Memory/CLI 的真实内容**——它只读取 `RawCommand` 字段并输出 `SessionCommand` 字段。
- `CommandRouter` 与 `StateGuard`（Story 1-1）是并列的 L1 Runtime Bootstrap 节点，二者互不调用彼此，都只被 Story 1-5 的 `handle_raw_command` 编排调用。[Source: execution_graph.md#L1 Runtime Bootstrap Layer, 27-32行]

### 契约不变量

- **FA-INV-01**：Runtime 是唯一 CONTROL_PLANE。
- **FA-INV-02**：Runtime 是唯一 STATE OWNER——`RawCommand`/`SessionCommand` 均不得携带状态写入字段。
- **FA-INV-03**：Runtime 是唯一 FLOW OWNER——`route_command` 明确不做 flow decision，避免与 `StateGuard` 职责重叠导致双重权威冲突。
[Source: final-architecture-v1.md#5 最终不变量, 251-253行]
- **"CLI 只生成命令，不写事件"**（`contraction.md` 第 339 行）。
- **"route_command 只做命令标准化，不做最终 flow decision"**（`contraction.md` 第 340 行；`mvp_execution_design.md` 第 67 行）。

### 可修改/新增的文件位置

- `superinterviewer/runtime/command_router.py`（新增）——`CommandRouter`/`route_command` 实现，以及（若 0-1 未落地）`command_role` 枚举的临时定义。
- 若 0-1（Common Types & Command Contracts）已产出 `superinterviewer/contracts/command.py`（或等价 schema 文件），本模块必须 `import` 复用其中的 `RawCommand`/`SessionCommand` 字段定义与 `intent`/`command_role` 枚举，不得重新定义。
- 不得创建或修改 `runtime/state_guard.py`（Story 1-1）、`runtime/validation_gate.py`（Story 1-3）、`runtime/commit.py`（Story 1-4）、`runtime/runtime.py`（Story 1-5）。

### 不得越过的控制边界

本 Story **绝不能**：

- 判定命令是否 `Allowed`/`Blocked`/`ReadOnly`——这是 Story 1-1 `StateGuard` 的职责，`CommandRouter` 只产出 `command_role`，不产出流程许可。
- 生成自然语言正文、执行外部工具、实现 Agent/Tool/Memory/CLI 真实内容。
- 调用 `WorkspaceStore.append_event` 或任何状态写入 API。
- 对多行回答内容做语义处理（评分、摘要、清洗）。

[Source: epics_v2-1.md#EPIC 1 Scope, 16-18行][Source: execution_graph.md#FORBIDDEN DEPENDENCIES, 150-159行]

### 依赖前置

- **硬依赖 0-1-common-types-and-command-contracts**：需要该 Story 产出的 `RawCommand`/`SessionCommand` 字段骨架与 `intent` 7 类枚举。0-1 Story 明确声明"具体字段名和枚举 token 是工程化命名"，因此本 Story 承担把 `command_role` 具体 token 首次固化的责任（见 AC2）；若与 0-1 并行开发导致命名冲突，**以本 Story 给出的 `command_role` token 为准**（因为 0-1 只定义骨架未定具体 `command_role` token 值），但 `intent` 枚举 token 仍以 0-1 为准。
- 本 Story 是 **execution_graph.md L1.R2 `CommandRouter`** 节点，依赖 **L0.C2**（`SessionState` schema，用于理解上下文但不直接读取）与 `RawCommand`/`SessionCommand` 契约（L0）。[Source: execution_graph.md#L1 Runtime Bootstrap Layer, 30行]
- 与 Story 1-1（`StateGuard`）互不依赖，可完全并行开发；两者仅通过共同消费的 `SessionCommand.command_role` 命名对齐（见 Story 1-1 Dev Notes "软依赖 0-1"一节）。

### fake/stub/real runtime 策略

- **real（真实实现）**：`CommandRouter` 应尽早做成真实实现，属于 execution_graph.md 明确标注"应尽早真实"的三个组件之一。[Source: execution_graph.md#MOCK STRATEGY MAP, 191行]
- 不需要 fake Agent、fake Memory、fake Store。
- 测试输入 `RawCommand` 可用手写字典/最小 dataclass，不需要等待 0-1 完整实现代码。

### 测试方式

- 使用标准库 `unittest`，不引入新的第三方依赖。
- 测试矩阵：对 7 类 `intent` 逐一构造 `RawCommand`，断言映射到正确的 `command_role` 且字段搬运正确（AC1, 6, 7）。
- 失败路径测试：非法 `intent`、携带禁止字段的 `RawCommand`（AC5, AC10）。
- 幂等性测试：同一 `RawCommand` 调用两次，输出结构一致（AC8）。
- 无副作用测试：调用前后不产生任何文件系统变化（AC9）。

## Project Structure Notes（项目结构说明）

```text
superinterviewer/
  runtime/
    state_guard.py     <- Story 1-1（不在本 Story 范围）
    command_router.py  <- 本 Story 的产出落在这里
    validation_gate.py <- Story 1-3（不在本 Story 范围）
    commit.py          <- Story 1-4（不在本 Story 范围）
    runtime.py          <- Story 1-5（不在本 Story 范围）
  contracts/            <- 0-1 Story 产出（若已存在则复用 RawCommand/SessionCommand 定义）
```

若 `superinterviewer/runtime/` 包尚不存在（本 Story 与 1-1 均可能是首次创建者），创建时需包含 `__init__.py`；若 1-1 已先创建，直接在其中新增 `command_router.py`。

### References（来源引用）

- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md#1 Control → Architecture Mapping, 28-38行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md#3.1 Runtime Architecture, 73-99行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md#5 最终不变量, 247-260行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#1.1 Runtime API, 46-80行（第67行 route_command 规则）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/架构/mvp_execution_design.md#3.2 关键流程状态规则, 556-599行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#3.3 Strict Ownership Rules, 600-631行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#2.1 RawCommand->SessionCommand mapping, 335-353行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md#EPIC 1 Runtime Core Loop, 11-41行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#L1 Runtime Bootstrap Layer, 23-33行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#DEPENDENCY DAG, 88-148行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#FORBIDDEN DEPENDENCIES, 150-159行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#MOCK STRATEGY MAP, 186-197行]
- [Source: _bmad-output/implementation-artifacts/stories/0-1-common-types-and-command-contracts.md#AC4-AC7, AC13（command_role 命名可追溯声明）]

说明：参考质量基准文件 `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/stories/E-01/E-01_story.md` 在当前工作区中不存在，改为严格对齐同批已存在的 `0-1-common-types-and-command-contracts.md`、`1-1-state-guard.md` 两份 Story 的章节结构与引用格式作为质量基准。

## Change Log

- 2026-07-03：实现 CommandRouter（命令路由器）命令标准化、禁止状态写入字段、未知 intent（意图）拒绝、无副作用验证和标准库 unittest（单元测试）覆盖，并将 Story 状态推进到 `review`。
- 2026-07-03：状态登记完成。复审 `Verdict=PASS`、`Done Eligibility=YES`、`Allowed Status Transition=review -> done`，按 `status-registration-only` 将 Story、`sprint-status.yaml` 与 `story-index.md` 同步为 `done`；登记报告见 `_bmad-output/implementation-artifacts/audits/status/1-2-command-router-done-registration-20260703-2209.md`。

## Dev Agent Record（开发代理记录）

### Agent Model Used

GPT-5 Codex

### Debug Log References

Conditional Preflight Triage：
- Preflight Verdict：`GO`
- P0：无。
- P1：无。
- P2 / 台账命中：
  - `PHASE-ISSUE-001`：`PROCESS-GATE-ALL`，分类 `DEFERRED_NON_BLOCKING`。触发点为未来 `done registration`，本 Story 只进入 `review`，建议台账状态维持 `OPEN`，后续完成登记时必须声明 review/re-review 证据标准。
  - `PHASE-ISSUE-002`：`1-2-command-router`，分类 `IN_SCOPE_FOR_DEV`。处理结论为“沿用 0-1 已落地命名”，实现直接从 `superinterviewer/contracts/command.schema.json` 的 `x-raw-intent-to-command-role` 读取映射，未在 `command_router.py` 重定义 `intent` / `command_role` 枚举字符串组。
  - 预检记录的 2 个非台账 P2 引用漂移（AC10 行号、`架构/mvp_execution_design.md` 路径格式）分类 `DEFERRED_NON_BLOCKING`。二者不影响实现判断，且不在 Story 允许修改区域内。
- 阻塞类分类：空；无 `BLOCKED_PRODUCT_DECISION_REQUIRED`、`BLOCKED_SCOPE_EXPANSION_REQUIRED`、`BLOCKED_DEPENDENCY_APPROVAL_REQUIRED`。

Story Issue IDs：
- `PHASE-ISSUE-001`
- `PHASE-ISSUE-002`

Preflight Closure Task：
- `PHASE-ISSUE-002`：已在实现和测试中闭环到 dev/review 阶段。`route_command` 沿用 0-1 / 1-1 已一致消费的命名：`create_session_candidate`、`submit_answer_candidate`、`read_only_menu`、`finish_intent`、`exit_or_resume_display`、`conflict_resolution_candidate`、`report_request_candidate`。
- 建议台账状态变更：`PHASE-ISSUE-002` -> `RESOLVED_PENDING_REVIEW`，证据为 `superinterviewer/runtime/command_router.py`、`tests/test_command_router.py` 以及本 Story Dev Agent Record；`PHASE-ISSUE-001` -> `DEFERRED`，后续 Story `1-2` done registration 阶段处理。

验证记录：
- 红灯：`python -m unittest tests.test_command_router -v`，实现前按预期因 `ModuleNotFoundError: No module named 'superinterviewer.runtime.command_router'` 失败。
- 绿灯：`python -m unittest tests.test_command_router -v`，`Ran 7 tests ... OK`。
- 回归：`python -m unittest discover -s tests -v`，`Ran 73 tests ... OK`。
- 契约 fixture 校验：`python superinterviewer\contracts\validate.py`，`ok: true`，全部输出项 `matched: true`。
- 编译检查：`python -m py_compile superinterviewer\runtime\command_router.py tests\test_command_router.py`，退出码 0。
- LSP 诊断：`superinterviewer\runtime\command_router.py` 与 `tests\test_command_router.py` 均为 `No diagnostics found`。
- 代码体量检查：`superinterviewer\runtime\command_router.py` 110 pure LOC；`tests\test_command_router.py` 133 pure LOC。

### Completion Notes List

- 新增 `route_command(raw: RawCommand) -> SessionCommand`，只做纯数据转换：保留 `raw_text`、写入 `raw_intent`、按 0-1 schema 映射 `command_role`，并在存在 `payload` 时原样浅拷贝到 `normalized_payload`。
- 创建会话、提交回答、冲突处理、报告请求、菜单、结束、退出 7 类 intent 均由 0-1 schema 的 `x-raw-intent-to-command-role` 驱动，避免与 `state_guard.py` 的 `CommandRole` 消费端出现第三份命名源。
- 明确拒绝未知 `intent`、`event_type`、`state_change` 和未知顶层字段；输出不含 `state_decision`、`allowed`、`next_state`、`transition`。
- 未调用 Agent、Tool、Memory、EventStore 或 `StateGuard`；未写 `events.jsonl`、`state.json` 或任何运行时状态文件。
- 未新增依赖；未修改 `runtime/state_guard.py`、`runtime/validation_gate.py`、`runtime/commit.py`、`runtime/runtime.py`。
- 状态登记完成：复审 `Verdict=PASS`、`Done Eligibility=YES`，本次登记报告为 `_bmad-output/implementation-artifacts/audits/status/1-2-command-router-done-registration-20260703-2209.md`。

### File List

- `superinterviewer/runtime/command_router.py`
- `tests/test_command_router.py`
- `_bmad-output/implementation-artifacts/stories/1-2-command-router.md`
- `_bmad-output/implementation-artifacts/sprint-status.yaml`
