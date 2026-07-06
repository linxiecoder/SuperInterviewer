---
baseline_commit: ff2c55043a22ccad9d5dafa7212243cb8c28e65c
---

# Story 1-5: SuperInterviewerRuntime.handle_raw_command 完整闭环集成

Status: done

## Story

作为 SuperInterviewer 的**Runtime 集成实现者**，
我想要实现 `SuperInterviewerRuntime.handle_raw_command(raw: RawCommand) -> CliViewModel` 及其内部串联的全部 8 个方法（`route_command`、`evaluate_state`、`build_context`、`run_agent_task`、`review_draft`、`commit_domain_event`、`rebuild_state`），
以便系统能用 fake Agent Harness、fake Memory Adapter、fake Store（或真实的 EventStore/ContextPackBuilder/Skill 框架，取决于各自 Story 的完成状态）跑通"命令 -> 守卫 -> 上下文 -> 执行 -> 审查 -> 二次守卫 -> 提交 -> 重建 -> 视图模型"的完整闭环，且 Runtime 本身不生成任何自然语言正文，只产生状态决策、事件提交和视图模型。

## Acceptance Criteria（验收标准）

1. **10 步提交顺序完整落地**：`handle_raw_command` 内部必须严格按以下顺序编排（不得跳步、不得颠倒）：(1) 接收 `RawCommand`；(2) 调用 `route_command` 标准化为 `SessionCommand`；(3) 调用 `StateGuard.evaluate` 做初次判定（`Allowed`/`Blocked`/`ReadOnly`）；(4) 若 `Blocked` 或 `ReadOnly`，直接构造对应 `CliViewModel` 并返回，不再执行后续步骤；(5) 若 `Allowed`，调用 `build_context` 构建 `ContextPack`；(6) 调用 `run_agent_task` 得到 `AgentDraft`；(7) 调用 `RuntimeValidationGate` 做结构/来源/隐私初检；(8) 调用 `review_draft` 得到 `ReviewResult`；(9) 若 `decision=accepted`，调用 `commit_domain_event`（内部含二次 `StateGuard` 校验 + 追加 + 重建）；(10) 把最终 `SessionState`（或阻塞/错误信息）渲染为 `CliViewModel` 并返回。[Source: final-architecture-v1.md#3.1 Runtime Architecture 运行时提交顺序, 88-99行][Source: mvp_execution_design.md#3.1 CLI→Runtime→Agent→Reviewer→Commit 主流程, 538-554行][Source: control-resolution-plan.md#6 Runtime Commit Pipeline, 133-146行]
2. **Blocked 场景不执行 Agent/Tool/Commit**：给定一个初次 `StateGuard` 判定为 `Blocked` 的命令（例如 `blocking_issue=fact_conflict` 时的回答提交），`handle_raw_command` 必须直接返回携带阻塞原因的 `CliViewModel`，不得调用 `build_context`、`run_agent_task`、`review_draft` 或 `commit_domain_event`。[Source: epics_v2-1.md#EPIC 1 Acceptance Criteria, 27行]
3. **ReadOnly 场景不执行 Agent/Tool/Commit**：给定 `/menu` 或 `/exit` 类只读命令，`handle_raw_command` 必须只读取当前 `SessionState`（通过 `MemoryReadAdapter.read_state`，属于 Story 5-1 接口，本 Story 只需调用不需要实现）并渲染 `CliViewModel`，不得触发 Agent 执行或事件提交。[Source: epics_v2-1.md#EPIC 7 Acceptance Criteria, 209行]
4. **accepted review 后二次 StateGuard**：给定一个 `ReviewResult.decision=accepted` 的场景，`handle_raw_command` 必须通过调用 Story 1-4 的 `commit_domain_event`（其内部已包含二次 `StateGuard` 调用）来完成提交，不得自行绕过 `commit_domain_event` 直接调用底层 `append_event`。[Source: contraction.md#6.3 "Runtime double-check", 611行]
5. **retryable_error 有限重试**：给定 `ReviewResult.decision=retryable_error`，`handle_raw_command` 必须最多触发 1 次重试（重新调用 `run_agent_task` + `review_draft`），重试后仍失败则返回错误 `CliViewModel`，不提交事件。[Source: mvp_execution_design.md#1.2 AgentTask 字段表, 104行 retry_count "MVP 默认最大 1 次"]
6. **blocking_error 不提交**：给定 `ReviewResult.decision=blocking_error`，`handle_raw_command` 必须返回携带阻塞原因的 `CliViewModel`，不提交事件，不重试。[Source: contraction.md#1.5 决策行为表, 167行]
7. **含禁止字段的 AgentDraft 直接拒绝**：给定一个 `content` 中含 `next_state`/`transition`/`commit_intent`/`event_type` 的 `AgentDraft`，`handle_raw_command` 必须在调用 `RuntimeValidationGate` 后得到拒绝结果，返回 blocking error（阻塞错误），不写事件——且不得先送去 `review_draft` 才发现（初检必须先于 Reviewer 审查执行，二者顺序不可颠倒）。[Source: epics_v2-1.md#EPIC 1 Acceptance Criteria, 29行]
8. **fake 闭环可跑通**：给定 fake Agent Harness（对每个 `output_type` 返回固定合法 `AgentDraft`）、fake ReviewerHarness（返回固定 `accepted`）、fake ContextPackBuilder（返回固定 `ContextPack`）、真实（或 Story 2-1/2-2 的真实实现）Store，`handle_raw_command` 必须能完整跑通"创建会话 -> 提交回答 -> 生成点评"的一条闭环路径，产出可验证的 `events.jsonl` 内容和 `CliViewModel`。[Source: epics_v2-1.md#EPIC 1 Acceptance Criteria, 30行]
9. **不生成自然语言正文**：`SuperInterviewerRuntime` 自身的代码中不得包含任何面向用户的自然语言文本生成逻辑（题目文本、点评文本、报告文本等）——这些文本必须全部来自 `AgentDraft.content`（由 Agent 层或 fake harness 提供），Runtime 只做编排、判断和字段搬运。[Source: epics_v2-1.md#EPIC 1 Acceptance Criteria, 31行]
10. **route_command / evaluate_state / build_context / run_agent_task / review_draft / commit_domain_event / rebuild_state 全部可独立寻址**：`SuperInterviewerRuntime` 必须暴露这 7 个方法（加上 `handle_raw_command` 共 8 个）为可独立调用、可独立单元测试的方法，不得把全部逻辑塞进 `handle_raw_command` 一个函数体内。[Source: mvp_execution_design.md#1.1 Runtime API, 50-60行]
11. **CliViewModel 禁止字段检查**：`handle_raw_command` 的返回值不得包含 `event_type`、`state_change`、`DomainEvent`、`hidden_chain_of_thought`、完整简历正文、完整回答正文、完整故事卡片正文。[Source: contraction.md#1.7 CliViewModel schema 禁止字段, 329-331行]

## Tasks / Subtasks（任务/子任务）

- [x] Task 1：定义 `SuperInterviewerRuntime` 类骨架与全部 8 个方法签名（AC: 10）
  - [x] 1.1 `handle_raw_command(raw: RawCommand) -> CliViewModel`
  - [x] 1.2 `route_command(raw: RawCommand) -> SessionCommand`（内部委托 Story 1-2 的 `CommandRouter.route_command`）
  - [x] 1.3 `evaluate_state(command: SessionCommand) -> StateDecision`（内部委托 Story 1-1 的 `StateGuard.evaluate`，需先读取当前 `SessionState`）
  - [x] 1.4 `build_context(command: SessionCommand) -> ContextPack`（内部委托 Story 5-2 的 `ContextPackBuilder.build`）
  - [x] 1.5 `run_agent_task(task: AgentTask) -> AgentDraft`（内部委托 Story 3-1~3-5 的 fake/real `AgentHarness.run`）
  - [x] 1.6 `review_draft(draft: AgentDraft) -> ReviewResult`（内部委托 Story 3-5 的 `ReviewerHarness.review`）
  - [x] 1.7 `commit_domain_event(event: DomainEvent) -> SessionState`（内部委托 Story 1-4 的实现，不重新实现）
  - [x] 1.8 `rebuild_state(session_id: str) -> SessionState`（内部委托 Story 2-2 的 `WorkspaceStore.rebuild_state`）
- [x] Task 2：实现 `handle_raw_command` 的 10 步编排（AC: 1, 2, 3, 4, 5, 6, 7, 9, 11）
  - [x] 2.1 实现 Blocked/ReadOnly 短路分支
  - [x] 2.2 实现 Allowed 分支的完整 6 步链路
  - [x] 2.3 实现 RuntimeValidationGate 初检 -> Reviewer 审查的顺序（不可颠倒）
  - [x] 2.4 实现 retryable_error 的有限重试（最多 1 次）
  - [x] 2.5 实现 CliViewModel 渲染（不含禁止字段）
- [x] Task 3：搭建 fake Agent Harness / fake ReviewerHarness（AC: 8）
  - [x] 3.1 若 Story 3-1~3-5 已产出 fake harness，直接复用；否则本 Story 需自行搭建最小 fake（只为跑通闭环测试，不替代 EPIC 3 的正式产出）
- [x] Task 4：编写集成测试覆盖"创建会话->提交回答->生成点评"闭环（AC: 8）
- [x] Task 5：编写单元测试覆盖 AC 1-7, 9, 10, 11（AC: 全部）

## Dev Notes（开发说明）

### 实现边界

- 本 Story 属于 **CONTROL_PLANE（控制面）**，Runtime 是唯一 STATE OWNER 和 FLOW OWNER；本 Story 是 EPIC 1 的最终集成 Story，串联 Story 1-1/1-2/1-3/1-4 全部 Runtime 基础组件。
- 本 Story **绝不生成自然语言正文**（题目、点评、报告文本），**不直接执行外部工具**，**不实现 Agent/Tool/Memory/CLI 的真实内容**——所有实际内容生成、工具执行、持久化细节均来自被集成的上游 Story。
- 本 Story是 sprint-status.yaml 与用户任务描述中明确标注的**关键路径（critical path）汇合点**，对应 execution_graph.md 的 **Story 7**："Story 2 + Story 3 + Story 6 完成"（对照到本仓库细粒度编号：Story 2≈1-1/1-2, Story 3≈2-1/2-2, Story 6≈3-1~3-5 Agent fake harness）。[Source: execution_graph.md#STORY EXECUTION ORDER, 212行 Story 7 行]

### 契约不变量

- **FA-INV-01/02/03**：Runtime 是唯一 CONTROL_PLANE/STATE OWNER/FLOW OWNER——本 Story 的全部编排逻辑必须体现这三条：不允许任何被调用方（Agent/Tool/Memory）反向决定流程或状态。
- **FA-INV-04**：Agent Layer 只拥有 EXECUTION——`run_agent_task` 调用返回的 `AgentDraft` 必须经过 `RuntimeValidationGate`（Story 1-3）才能继续流转。
- **FA-INV-08**：任何框架输出必须先降级为 `AgentDraft`/`ToolResult`/`ReviewResult`，再经 Runtime 决策——本 Story 的 10 步编排正是这条不变量的集成体现。
[Source: final-architecture-v1.md#5 最终不变量, 251-258行]
- **Runtime double-check**、**Report once**、**Story trust** 等 `contraction.md` 第 6.3 节全部 transition constraints 均适用于本 Story 的编排逻辑，具体实现细节委托给 Story 1-1/1-4，本 Story 负责保证调用顺序正确。[Source: contraction.md#6.3 transition constraints, 604-615行]

### 全部上游依赖的接口签名（关键——防止误实现）

本 Story 是集成 Story，**不得重新实现**下列任何接口，只能 `import` 并调用：

**Story 1-1（state-guard）：**
```python
class StateGuard:
    def evaluate(self, command: SessionCommand, state: SessionState) -> StateDecision: ...
    # StateDecision = Literal["Allowed", "Blocked", "ReadOnly"]
```

**Story 1-2（command-router）：**
```python
class CommandRouter:
    def route_command(self, raw: RawCommand) -> SessionCommand: ...
    # SessionCommand.command_role in {create_session_candidate, answer_submission_candidate,
    #   readonly_menu, end_intent_candidate, readonly_exit,
    #   conflict_resolution_candidate, report_request_candidate}
```

**Story 1-3（runtime-validation-gate）：**
```python
class RuntimeValidationGate:
    def validate_agent_draft(self, draft: AgentDraft) -> ValidationResult: ...
    def validate_tool_result(self, result: ToolResult) -> ValidationResult: ...
    def validate_review_result(self, result: ReviewResult) -> ValidationResult: ...
    # ValidationResult: valid: bool, reason: str | None, violated_field: str | None
```

**Story 1-4（commit-domain-event）：**
```python
def commit_domain_event(event: DomainEvent, ...) -> SessionState: ...
# 内部已含二次 StateGuard 调用 + append_event + rebuild_state，本 Story 不得重复这些步骤
```

**Story 2-1（event-store-append）/ Story 2-2（event-store-replay-rebuild）：**
```python
class WorkspaceStore:
    def append_event(self, event: DomainEvent) -> None: ...
    def rebuild_state(self, session_id: str) -> SessionState: ...
class MemoryReadAdapter:
    def read_state(self, session_id: str) -> SessionState: ...
    def read_events(self, session_id: str, after_sequence: int | None = None) -> list[DomainEvent]: ...
```
[Source: mvp_execution_design.md#1.4 Memory Interface, 146-157行]

**Story 5-2（context-pack-builder）（依赖 5-1 memory-read-adapter）：**
```python
class ContextPackBuilder:
    def build(self, plan: ContextPlan, memory: MemorySlice) -> ContextPack: ...
class MemoryReadAdapter:
    def read_for_context(self, plan: ContextPlan) -> MemorySlice: ...
```
[Source: mvp_execution_design.md#1.4 Memory Interface, 147-148行][Source: contraction.md#2.4 ContextPack definition, 379-398行]

**Story 6-1（skill-loader-and-enforcement）：**
```python
class SkillLoader:
    def load(self, skill_id: str) -> SkillContract: ...
```
[Source: epics_v2-1.md#EPIC 6 Interfaces touched, 183行]

**Story 6-2（reviewer-requirement-fixtures）：** 提供 `ReviewerRequirement` 声明与阻塞条件 fixture，供 fake `ReviewerHarness` 在判定 `accepted`/`retryable_error`/`blocking_error` 时参考。

**Story 3-1~3-5（Agent fake harness：PlannerAgent/WriterAgent/EvaluatorAgent/ConflictAgent/ReviewerAgent）：**
```python
class AgentHarness:
    def run(self, task: AgentTask, context: ContextPack, skill: SkillContract) -> AgentDraft: ...
class ReviewerHarness:
    def review(self, draft: AgentDraft, context: ReviewContext, skill: SkillContract) -> ReviewResult: ...
```
[Source: mvp_execution_design.md#1.2 Agent Interface, 86-92行]

`AgentTask` 最小字段（本 Story 需要构造该对象传给 `run_agent_task`）：`task_id`、`session_id`、`agent_id`（7 类枚举）、`skill_id`、`output_type`（7 类枚举）、`context_pack_id`、`retry_count`（默认最大 1）。[Source: mvp_execution_design.md#1.2 AgentTask 字段表, 96-104行]

### 可修改/新增的文件位置

- `superinterviewer/runtime/runtime.py`（新增）——`SuperInterviewerRuntime` 类，串联全部方法。
- 本 Story **不得修改** `runtime/state_guard.py`（1-1）、`runtime/command_router.py`（1-2）、`runtime/validation_gate.py`（1-3）、`runtime/commit.py`（1-4）的内部实现——只能 import 调用其公开接口。若发现这些模块的接口签名与本 Story 假设不一致，应在 Dev Agent Record 中记录差异，并优先以已落地的实际签名为准调整本 Story 的调用代码，而不是反向修改上游模块签名（除非确认上游模块尚未实现，此时可协调对齐）。
- 若需要搭建 fake Agent Harness / fake ReviewerHarness 且 Story 3-1~3-5 尚未产出，可在 `superinterviewer/agents/fake_harness.py`（新增，明确标注"临时 fake，供 1-5 集成测试使用，待 3-1~3-5 落地后替换或复用"）。

### 不得越过的控制边界

本 Story **绝不能**：

- 重新实现 `StateGuard`、`CommandRouter`、`RuntimeValidationGate`、`commit_domain_event` 的内部逻辑——只能调用。
- 生成任何自然语言正文——所有文本内容来自 `AgentDraft.content`（fake 或 real）。
- 直接调用 `WorkspaceStore.append_event`——必须通过 Story 1-4 的 `commit_domain_event`。
- 让 `agents/`、`tools/`、`storage/` 反向 import `runtime/runtime.py`（依赖方向必须是 `cli -> runtime -> agents`，`runtime -> context -> storage`，`runtime -> tools`，`runtime -> skills`，不可逆）。
- 实现真实的 CLI 交互（EPIC 7 范围）、真实的 Agent 模型调用（EPIC 3 真实模型接入是 Story 3-8 的范围）、真实的 Tool 执行（EPIC 4 范围）。

[Source: mvp_execution_design.md#3.3 依赖方向, 604-612行][Source: execution_graph.md#FORBIDDEN DEPENDENCIES, 150-159行]

### 依赖前置（依赖面最广——集成 Story）

本 Story **不是无前置**，且是本组 5 个 Story 中依赖面最广的一个，明确列出：

| 依赖 Story | 必须提供的接口/能力 | 若未完成时的应对 |
| --- | --- | --- |
| 1-1 state-guard | `StateGuard.evaluate` | 无法开始本 Story 的初次/二次判定编排 |
| 1-2 command-router | `CommandRouter.route_command` | 无法开始命令标准化步骤 |
| 1-3 runtime-validation-gate | `RuntimeValidationGate.validate_*` | 无法实现初检步骤 |
| 1-4 commit-domain-event | `commit_domain_event` | 无法实现提交步骤（本 Story 不得重新实现） |
| 2-1 event-store-append | `WorkspaceStore.append_event` | 通过 1-4 间接依赖；若 1-4 已用 fake 对接，本 Story 集成测试也用同一 fake，待 2-1 落地后统一切换 |
| 2-2 event-store-replay-rebuild | `WorkspaceStore.rebuild_state` | 同上，通过 1-4 间接依赖 |
| 5-2 context-pack-builder（依赖 5-1） | `ContextPackBuilder.build` | 未完成时用 fake `ContextPack`（固定最小结构）替代，在 Dev Agent Record 标注 |
| 6-1 skill-loader-and-enforcement | `SkillLoader.load` | 未完成时用 fake `SkillContract`（固定最小结构）替代 |
| 6-2 reviewer-requirement-fixtures | `ReviewerRequirement` fixture | 未完成时 fake ReviewerHarness 直接返回固定 `accepted`，不查阅真实阻塞条件 |
| 3-1 planner-agent-fake-harness | `PlannerAgent` fake `AgentHarness.run` | 未完成时本 Story 自建最小 fake（见上文"可修改/新增的文件位置"） |
| 3-2 writer-agent-fake-harness | `WriterAgent` fake harness | 同上 |
| 3-3 evaluator-agent-fake-harness | `EvaluatorAgent` fake harness | 同上 |
| 3-4 conflict-agent-fake-harness | `ConflictAgent` fake harness | 同上 |
| 3-5 reviewer-agent-fake-harness | `ReviewerAgent` fake `ReviewerHarness.review` | 同上 |

本 Story 对应 execution_graph.md **STORY EXECUTION ORDER 表中的 Story 7**："L1.R3 RuntimeValidationGate + L1 full closed loop"，就绪条件为"Story 2 + Story 3 + Story 6 完成"，被明确标注为 **critical path（关键路径）**。[Source: execution_graph.md#STORY EXECUTION ORDER, 212行][Source: execution_graph.md#Critical Path, 239行]

### fake/stub/real runtime 策略

- 本 Story 是允许使用 **fake Agent Harness、fake Memory Adapter、fake Store** 跑通闭环的集成 Story——这是 EPIC 1 Acceptance Criteria 明确写出的验收路径（"给定 fake（假）Agent Harness、fake Memory Adapter、fake Store，能跑通 command -> guard -> draft -> review -> commit -> view model 的闭环"）。[Source: epics_v2-1.md#EPIC 1 Acceptance Criteria, 30行]
- 但 `StateGuard`（1-1）、`CommandRouter`（1-2）、`RuntimeValidationGate`（1-3）、`commit_domain_event`（1-4）四个 Runtime 基础组件**必须是 real（真实实现）**，不允许 fake——因为它们本身就是本组 Story 1-1~1-4 的产出，本 Story 只是首次把它们串联起来验证真实行为。
- `ContextPackBuilder`、`SkillLoader`、`AgentHarness`、`ReviewerHarness` 等**依赖外部尚未完成的 Story** 的组件，可以 fake，待各自 Story 落地后逐步替换为真实实现（这是渐进式集成策略，符合 execution_graph.md MOCK STRATEGY MAP 中"L4 Agent：fake/stub"和"L2 Memory：fake replay"的说明）。[Source: execution_graph.md#MOCK STRATEGY MAP, 192-194行]

### 测试方式

- 使用标准库 `unittest`。
- 单元测试：对 `route_command`/`evaluate_state`/`build_context`/`run_agent_task`/`review_draft`/`commit_domain_event`/`rebuild_state` 逐一测试（验证它们确实委托给对应上游模块，而不是重新实现逻辑）。
- 集成测试：构造一条"创建会话 -> 提交回答 -> 生成点评"的完整链路（AC8），使用 `tempfile.TemporaryDirectory()` 隔离工作区，断言最终 `events.jsonl` 内容和 `CliViewModel` 结构符合预期。
- 阻塞/只读/二次守卫/非法草稿拒绝/非法工具结果拒绝路径全部覆盖（对齐用户任务指令的测试要求）：
  1. Blocked 场景（AC2）。
  2. ReadOnly 场景（AC3）。
  3. accepted 后二次 StateGuard 拒绝场景（复用 Story 1-4 的拒绝路径，验证本 Story 正确处理其返回的异常/拒绝结果）（AC4）。
  4. 含禁止字段的 AgentDraft 被 RuntimeValidationGate 拒绝（AC7）。
  5. retryable_error 有限重试恰好 1 次（AC5）。
  6. blocking_error 不提交（AC6）。

## Project Structure Notes（项目结构说明）

```text
superinterviewer/
  runtime/
    state_guard.py       <- Story 1-1（依赖，import）
    command_router.py    <- Story 1-2（依赖，import）
    validation_gate.py   <- Story 1-3（依赖，import）
    commit.py             <- Story 1-4（依赖，import）
    runtime.py             <- 本 Story 的产出落在这里
  agents/
    fake_harness.py        <- 若 3-1~3-5 未完成，本 Story 可临时搭建（标注临时性质）
  context/                 <- Story 5-1/5-2 产出（依赖，import）
  skills/                  <- Story 6-1/6-2 产出（依赖，import）
  storage/                 <- Story 2-1/2-2 产出（通过 1-4 间接依赖）
  contracts/                <- 0-1~0-8 产出（依赖，import）
```

依赖方向遵循 `mvp_execution_design.md` 第 604-611 行：`cli -> runtime -> agents`、`runtime -> context -> storage`、`runtime -> tools`、`runtime -> skills`——本 Story 位于 `runtime/` 内，是这条依赖链的核心枢纽。

### References（来源引用）

- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md#3.1 Runtime Architecture, 73-99行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md#3.2 Agent Architecture, 101-118行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md#5 最终不变量, 247-260行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#1.1 Runtime API, 44-80行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#1.2 Agent Interface, 82-118行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#1.4 Memory Interface, 142-168行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#3.1 CLI→Runtime→Agent→Reviewer→Commit 主流程, 538-554行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#3.2 关键流程状态规则, 556-599行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#3.3 Strict Ownership Rules, 600-631行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#6 Implementation Readiness Checklist, 764-787行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/control-resolution-plan.md#5 Runtime Enforcement Model, 88-131行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/control-resolution-plan.md#6 Runtime Commit Pipeline, 133-146行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/control-resolution-plan.md#7 Non-Negotiable Invariants, 148-161行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#2.2 AgentTask definition, 355-365行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#2.3 ContextPlan definition, 367-377行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#2.4 ContextPack definition, 379-398行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#2.6 ReviewContext definition, 413-424行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#6 STATE MACHINE CONTRACT, 577-616行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md#EPIC 1 Runtime Core Loop, 11-41行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#L1 Runtime Bootstrap Layer, 23-33行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#DEPENDENCY DAG, 88-148行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#FORBIDDEN DEPENDENCIES, 150-159行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#MOCK STRATEGY MAP, 186-197行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#STORY EXECUTION ORDER, 198-241行（Story 7 行 212）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#Critical Path, 239行]
- [Source: _bmad-output/implementation-artifacts/stories/1-1-state-guard.md#StateGuard.evaluate 签名]
- [Source: _bmad-output/implementation-artifacts/stories/1-2-command-router.md#CommandRouter.route_command 签名]
- [Source: _bmad-output/implementation-artifacts/stories/1-3-runtime-validation-gate.md#RuntimeValidationGate 三个校验入口]
- [Source: _bmad-output/implementation-artifacts/stories/1-4-commit-domain-event.md#commit_domain_event 签名与二次守卫规则]
- [Source: _bmad-output/implementation-artifacts/stories/2-1-event-store-append.md#WorkspaceStore.append_event 签名]

说明：参考质量基准文件 `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/stories/E-01/E-01_story.md` 在当前工作区中不存在，改为严格对齐同批已存在的 `2-1-event-store-append.md`、`0-5-tool-request-result-schema.md` 以及本组 `1-1`~`1-4` 四份 Story 的章节结构与引用格式作为质量基准。本 Story 依赖面最广，因此在"全部上游依赖的接口签名"一节中逐一列出方法签名而非笼统引用，以防止开发代理误实现或重复实现已有能力。

## Change Log（变更日志）

- 2026-07-04 01:14：实现 `SuperInterviewerRuntime` 完整闭环、临时 fake Agent/Reviewer harness、闭环/边界测试，并将 Story 状态推进到 `review`。
- 2026-07-04 01:45：依据复审报告 `PASS`、`Done Eligibility=YES`、`Allowed Status Transition=review -> done` 完成状态登记，将 Story 状态从 `review` 更新为 `done`。
- 2026-07-06 03:13：依据 real EventStore regression 最终审计 `APPROVE_STATUS_REGISTRATION` 和 HEAD `35cfb45` 完成收尾登记；Story 状态保持 `done`，完成依据升级为真实 `WorkspaceStore` 闭环通过。

## Dev Agent Record（开发代理记录）

### Agent Model Used

GPT-5 Codex

### Conditional Preflight Triage（条件预检分流）

- Preflight Verdict：`GO`
- P0：无
- P1：
  - `P1-1`：`command_role` token 命名漂移。分类：`IN_SCOPE_FOR_DEV`。处理：以已 `done` 的 1-1/1-2 真实实现为准，使用 `submit_answer_candidate`、`read_only_menu`、`finish_intent`、`exit_or_resume_display` 等实际 token，不反向修改上游。
  - `P1-2`：`commit_domain_event` 签名差异。分类：`IN_SCOPE_FOR_DEV`。处理：以已 `done` 的 1-4 真实实现为准，通过 `CommitRequest` 和 `accepted_review_id` 调用，不反向修改上游。
- P2：无
- Story Issue IDs：`PHASE-ISSUE-001`
- `PHASE-ISSUE-001`：分类：`DEFERRED_NON_BLOCKING`。这是 done registration 阶段门禁，本 Story 目标是 `review`，不阻塞当前实现；本次未修改台账文件。
- 阻塞类分类：`BLOCKED_PRODUCT_DECISION_REQUIRED`、`BLOCKED_SCOPE_EXPANSION_REQUIRED`、`BLOCKED_DEPENDENCY_APPROVAL_REQUIRED` 均为空。

### Issue Handling Summary（问题处理摘要）

- `P1-1` 已闭环：Runtime 只消费 1-2 已落地的 `SessionCommand` 字段和真实 `command_role` token，测试覆盖 allowed、read-only、blocked 路径。
- `P1-2` 已闭环：Runtime 通过 1-4 的 `CommitRequest` 调用 `commit_domain_event`，不直接调用 `WorkspaceStore.append_event`。
- `PHASE-ISSUE-001` 未在本 Story 中改台账；建议保留为流程门禁，后续 `review -> done` 状态登记时按最新 review/re-review 证据处理。
- 未处理其他 Story 的台账问题，未顺手修复无关 P2。

### Real EventStore Regression Closeout（真实事件存储回归收尾）

- 登记范围：`status-registration-only / closeout`。
- Git preflight：`git rev-parse HEAD` 为 `35cfb452491cc56f0c9d2c61f24c3a0a43ca5f5d`；`git status --short -- superinterviewer tests` 为空。
- Before/After：Story 正文、`sprint-status.yaml`、`story-index.md` 中 `1-5-runtime-full-closed-loop` 均为 `done -> done`；本次不是重新推进代码状态，而是把完成依据同步为 real EventStore regression closeout。
- 审计依据：最新执行后审计结论 `APPROVE_STATUS_REGISTRATION`；`.omo/evidence/review-work-final-report.md` 为 `Overall Verdict: PASSED`；`.omo/evidence/review-work-final-head-lane-1-goal-constraint.md`、`lane-2-qa-execution.md`、`lane-3-code-quality-rerun.md`、`lane-4-security.md`、`lane-5-context-scope.md` 均为 `PASS` 且 `blocking_issues: None`。
- Evidence 依据：`.omo/evidence/task-1-1-5-real-eventstore-regression.txt` 至 `.omo/evidence/task-9-1-5-real-eventstore-regression.txt`，以及 `.omo/evidence/f1-1-5-real-eventstore-regression-plan-compliance.md` 至 `.omo/evidence/f4-1-5-real-eventstore-regression-scope-fidelity.md`。
- 验证摘要：80 focused tests OK；198 full tests OK；`contracts validate ok=true`；`compileall PASS`；real EventStore T9 5 tests OK；`git diff --check PASS`。后续 final-head lane 证据把 focused regression 扩展为 82 tests OK，仍为通过。
- Scope fidelity：未触碰 `superinterviewer/contracts/events.schema.json`、`superinterviewer/runtime/command_router.py`、`superinterviewer/context/*`、`superinterviewer/skills/*`、CLI/UI、3-1~3-4 real harness。
- P2 Disposition：`3-5 P2-1` / `P2-2` / `P2-3` 已随 1-5 real EventStore regression resolved；`O1` / `O2` / `O3` 是非阻塞观察，不作为本次状态登记 blocker。
- Dirty worktree 分类：全局 `_bmad-output` dirty 投影属于 pre-existing；本次登记不回滚、不混入产品代码。

### Debug Log References

- 红灯：`python -B -m unittest tests.test_runtime_full_closed_loop -q`，失败原因为 `ModuleNotFoundError: No module named 'superinterviewer.agents'`，证明缺少本 Story 产物。
- 绿灯：`python -B -m unittest tests.test_runtime_full_closed_loop -q`，结果：`Ran 6 tests ... OK`。
- 相关回归：`python -B -m unittest tests.test_state_guard tests.test_command_router tests.test_runtime_validation_gate tests.test_commit_domain_event tests.test_runtime_full_closed_loop -q`，结果：`Ran 41 tests ... OK`。
- 全量回归：`python -B -m unittest discover -q`，结果：`Ran 100 tests ... OK`。
- 语法检查：`python -B -m compileall superinterviewer tests -q`，结果：通过。
- 合同 fixture 校验：`python superinterviewer\contracts\validate.py`，结果：`"ok": true`。
- 禁用模式扫描：`rg -n "Any|type: ignore|pyright: ignore|except Exception|except BaseException|import asyncio|pandas|cast\(|# noqa|ValueError\(" superinterviewer/runtime/runtime.py superinterviewer/agents/fake_harness.py tests/test_runtime_full_closed_loop.py`，结果：无命中。
- Whitespace 检查：`git diff --check -- superinterviewer/runtime/runtime.py superinterviewer/agents/fake_harness.py tests/test_runtime_full_closed_loop.py _bmad-output/implementation-artifacts/stories/1-5-runtime-full-closed-loop.md _bmad-output/implementation-artifacts/sprint-status.yaml`，结果：通过；Git 提示 Story 和 sprint 文件后续可能 CRLF 转换。
- LSP 诊断：尝试调用 `mcp__lsp.diagnostics`，结果为 `Transport closed`，因此以 unittest、compileall、contract validate、rg 扫描替代。

### Completion Notes List

- 新增 `SuperInterviewerRuntime`，串联 `handle_raw_command`、`route_command`、`evaluate_state`、`build_context`、`run_agent_task`、`review_draft`、`commit_domain_event`、`rebuild_state` 八个入口。
- `CommandRouter`、`StateGuard`、`RuntimeValidationGate`、`commit_domain_event` 均通过公开接口委托调用，未重写 1-1~1-4 内部逻辑。
- `blocked` 与 `read_only` 决策会短路，不触发 context、agent、reviewer 或 commit。
- allowed 链路按 `context -> agent -> validation gate -> reviewer -> accepted commit -> view model` 编排；`retryable_error` 最多重试 1 次，`blocking_error` 不提交。
- `RuntimeValidationGate.validate_agent_draft` 在 Reviewer 前执行，能拒绝含禁止字段的 `AgentDraft`。
- accepted 后通过 Story 1-4 的 `commit_domain_event(CommitRequest(...))` 提交，不直接调用 `append_event`。
- 新增临时 fake Agent/Reviewer harness，仅用于本 Story 集成测试；后续 3-1~3-5 落地后替换或复用。
- Runtime 不生成题目、点评、报告等自然语言正文；视图只搬运 source refs、状态、token 与 fake/real Agent 输出。
- 未新增依赖；未修改 `state_guard.py`、`command_router.py`、`validation_gate.py`、`commit.py` 的内部实现；未修改台账文件。
- `runtime.py` 当前处于 250 pure LOC 的 warning band；若后续授权，可拆出 helper 模块继续压缩，但本 Story 未扩大产品文件范围。
- 状态登记：复审报告 `_bmad-output/implementation-artifacts/audits/code-review/1-5-runtime-full-closed-loop-review-20260704-0132.md` 为 `PASS` / `Done Eligibility=YES` / `review -> done`，无 P0/P1；本次仅同步 Story、sprint-status、story-index 与状态登记报告，未修改产品代码或测试。
- Real EventStore regression 收尾登记：HEAD `35cfb45` 的 final-head review-work lanes 均为 `PASS`，最新执行后审计结论为 `APPROVE_STATUS_REGISTRATION`；本次仅同步 Story、sprint-status、story-index 与状态登记报告，未修改产品代码、测试、contracts、runtime、storage、agents、context、skills、CLI/UI。

### Suggested Ledger Status Changes（建议台账状态变更）

- `PHASE-ISSUE-001`：建议状态为 `DEFERRED` 或保持 `OPEN` 作为 process gate；后续 `review -> done` 状态登记必须引用最新 review/re-review 证据和 `Done Eligibility=YES`。

### File List

- `_bmad-output/implementation-artifacts/stories/1-5-runtime-full-closed-loop.md`
- `_bmad-output/implementation-artifacts/sprint-status.yaml`
- `_bmad-output/implementation-artifacts/stories/story-index.md`
- `_bmad-output/implementation-artifacts/audits/status/1-5-real-eventstore-regression-done-registration-20260706-0313.md`
- `superinterviewer/runtime/runtime.py`
- `superinterviewer/agents/fake_harness.py`
- `tests/test_runtime_full_closed_loop.py`
