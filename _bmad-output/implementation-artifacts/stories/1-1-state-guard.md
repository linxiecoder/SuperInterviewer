# Story 1-1: StateGuard 三态生命周期与阻塞判定

Status: ready-for-dev

## Story

作为 Runtime（运行时）内部的**状态守卫（StateGuard）实现者**，
我想要实现一个纯函数式的 `StateGuard`，给定 `SessionCommand`（会话命令）与当前 `SessionState`（会话状态），输出 `Allowed` / `Blocked` / `ReadOnly` 三种状态决策（`StateDecision`），并强制 `in_progress / pending_report / completed` 三态生命周期与 `blocking_issue=fact_conflict` 正交阻塞规则，
以便 Runtime 在命令执行前后（初次判定 + accepted review 后二次判定）都能确定性地知道当前命令是否允许继续、被阻塞，还是只读，而不需要 Agent、Tool 或 Memory 参与这一判定。

## Acceptance Criteria（验收标准）

1. **三态枚举合法性**：`StateGuard` 的输入 `SessionState.lifecycle_state` 只能是 `in_progress`、`pending_report`、`completed` 三值之一；给定其他值时，`StateGuard` 必须拒绝判定并抛出明确配置错误，不得静默降级为某个默认状态。[Source: contraction.md#1.3 SessionState schema, 76-108行（第80行 lifecycle_state 约束、第104行 状态约束表）][Source: contraction.md#6.1 lifecycle_state rules, 579-587行]
2. **blocking_issue 只能是两值**：`SessionState.blocking_issue` 只能是 `null` 或 `fact_conflict`；给定其他值时拒绝判定。[Source: contraction.md#1.3 SessionState schema, 81行][Source: contraction.md#6.2 blocking_issue rules, 589-602行]
3. **blocking_issue=fact_conflict 阻塞继续模拟类命令**：当 `blocking_issue=fact_conflict` 时，回答提交候选命令（对应 Story 1-2 定义的 `command_role="answer_submission_candidate"`）、以及任何隐含"继续模拟"意图的命令必须被判定为 `Blocked`，无论当前 `lifecycle_state` 为何。[Source: contraction.md#6.2 blocking_issue rules, 589-602行][Source: control-resolution-plan.md#7 Non-Negotiable Invariants INV-08, 159行]
4. **blocking_issue=fact_conflict 阻塞报告生成类命令**：当 `blocking_issue=fact_conflict` 时，报告请求候选命令（`command_role="report_request_candidate"`）必须被判定为 `Blocked`。[Source: contraction.md#6.2 blocking_issue rules, 589-602行][Source: mvp_execution_design.md#3.2 生成报告, 584-591行 第1步]
5. **blocking_issue=fact_conflict 不阻塞冲突处理类命令**：当 `blocking_issue=fact_conflict` 时，冲突处理候选命令（`command_role="conflict_resolution_candidate"`）必须被判定为 `Allowed`——否则冲突永远无法被解决，形成死锁。[Source: mvp_execution_design.md#3.2 处理冲突, 576-582行][Source: contraction.md#5 EVENT CONTRACT MATRIX conflict_resolved 行, 568行]
6. **只读命令始终 ReadOnly**：只读菜单命令（`command_role="readonly_menu"`，对应 `/menu`）与退出/恢复展示命令（`command_role="readonly_exit"`，对应 `/exit`）必须始终被判定为 `ReadOnly`，不受 `lifecycle_state` 或 `blocking_issue` 影响，且 `StateGuard` 不得因这两类命令而暗示任何状态变更。[Source: contraction.md#2.1 RawCommand->SessionCommand mapping, 335-353行（/menu、/exit 行）][Source: epics_v2-1.md#EPIC 7 CLI Interface Layer Acceptance Criteria, 205-210行]
7. **completed 态拒绝二次报告生成**：当 `lifecycle_state=completed` 时，报告请求候选命令必须被判定为 `Blocked`（报告只能生成一次）。[Source: contraction.md#1.3 状态约束表, 108行][Source: control-resolution-plan.md#7 Non-Negotiable Invariants INV-09, 160行]
8. **in_progress 态拒绝报告生成**：当 `lifecycle_state=in_progress` 时（尚未进入 `pending_report`），报告请求候选命令必须被判定为 `Blocked`。[Source: mvp_execution_design.md#1.1 Runtime API 职责表, 68行 evaluate_state 规则："`fact_conflict` 未清理时阻塞继续模拟和报告生成"][Source: contraction.md#6.1 lifecycle_state rules, 583-585行]
9. **pending_report + blocking_issue=null 时允许报告生成**：当 `lifecycle_state=pending_report` 且 `blocking_issue=null` 时，报告请求候选命令必须被判定为 `Allowed`。[Source: mvp_execution_design.md#2.4 Task（报告生成）约束, 388行][Source: contraction.md#6.1 lifecycle_state rules, 584行]
10. **创建会话候选命令的判定**：创建会话候选命令（`command_role="create_session_candidate"`）在无 `blocking_issue` 约束场景下（新会话尚无历史状态或允许并行创建新会话）必须被判定为 `Allowed`。[Source: contraction.md#2.1 最低映射规则表, 347行][Source: epics_v2-1.md#EPIC 1 Acceptance Criteria, 27行]
11. **输出枚举封闭**：`StateGuard` 的输出 `StateDecision` 只能是 `Allowed`、`Blocked`、`ReadOnly` 三个字符串值之一，不得输出第四个值或 `None`。[Source: contraction.md#1.7 CliViewModel schema 字段约束表, 316-317行 state_decision 行][Source: mvp_execution_design.md#3.1 CLI→Runtime→Agent→Reviewer→Commit 主流程, 546行]
12. **纯函数、无副作用**：`StateGuard.evaluate` 不得写入 `events.jsonl`、`state.json`，不得调用任何工具或 Agent，不得保留跨调用的内部可变状态；给定相同的 `(command, state)` 输入，必须永远返回相同的 `StateDecision`（确定性）。[Source: final-architecture-v1.md#5 最终不变量 FA-INV-02/FA-INV-03, 252-253行][Source: contraction.md#6.3 transition constraints, 604-615行 "StateGuard first" 行 608]
13. **支持二次调用（幂等语义）**：`StateGuard.evaluate` 必须能够被 Runtime 调用两次（初次判定命令是否可执行、accepted review 后二次判定是否仍可提交），且两次调用不因"已调用过一次"而改变行为——`StateGuard` 不感知自己是第几次被调用。[Source: contraction.md#6.3 transition constraints, 611行 "Runtime double-check"][Source: mvp_execution_design.md#3.1 主流程, 546行第3步 + 551行第8步]

## Tasks / Subtasks（任务/子任务）

- [ ] Task 1：定义 `StateDecision` 枚举与 `StateGuard` 契约接口（AC: 11, 12, 13）
  - [ ] 1.1 定义 `StateDecision`（`Allowed` / `Blocked` / `ReadOnly`）
  - [ ] 1.2 定义 `StateGuard.evaluate(command: SessionCommand, state: SessionState) -> StateDecision` 签名（纯函数，无隐藏内部状态）
- [ ] Task 2：实现三态与 blocking_issue 输入合法性校验（AC: 1, 2）
- [ ] Task 3：实现 command_role × lifecycle_state × blocking_issue 判定表（AC: 3, 4, 5, 6, 7, 8, 9, 10）
  - [ ] 3.1 实现 `blocking_issue=fact_conflict` 优先规则（先于 lifecycle_state 判断继续模拟/报告生成类命令）
  - [ ] 3.2 实现只读命令的无条件 `ReadOnly` 短路判定
  - [ ] 3.3 实现报告生成命令的 `lifecycle_state` 判定分支（`in_progress`→Blocked，`pending_report`+`blocking_issue=null`→Allowed，`completed`→Blocked）
  - [ ] 3.4 实现创建会话候选命令与冲突处理候选命令的判定分支
- [ ] Task 4：编写单元测试覆盖全部 AC（AC: 全部）
  - [ ] 4.1 覆盖三态 × blocking_issue 的组合矩阵（至少覆盖 3×2=6 种基础组合，叠加 7 类 command_role）
  - [ ] 4.2 覆盖非法 `lifecycle_state`/`blocking_issue` 输入拒绝路径
  - [ ] 4.3 覆盖确定性（同输入两次调用结果一致）与无副作用（不产生任何文件写入）断言

## Dev Notes（开发说明）

### 实现边界

- 本 Story 属于 **CONTROL_PLANE（控制面）**，是 Runtime 唯一 STATE OWNER（状态所有者）与 FLOW OWNER（流程所有者）职责中的核心判定组件之一。[Source: final-architecture-v1.md#5 最终不变量 FA-INV-01/02/03, 251-253行]
- `StateGuard` 本身**不生成自然语言正文**，**不直接执行外部工具**，**不实现 Agent/Tool/Memory/CLI 的真实内容**——它只消费已由 0-3 定义的 `SessionState` 字段和已由 0-1/1-2 定义的 `SessionCommand.command_role`，输出一个枚举值。[Source: final-architecture-v1.md#1.1 架构模块边界, 44行 runtime/ 行]
- `StateGuard` 是 execution_graph.md 标注的**瓶颈节点（Bottleneck Node）**：唯一生命周期和阻塞决策入口，其余依赖节点（EventStore、Agent、Reviewer）都间接依赖它的判定结果才能提交。[Source: execution_graph.md#CRITICAL PATH ANALYSIS Bottleneck Nodes, 250行]

### 契约不变量

- **FA-INV-01**：Runtime 是唯一 CONTROL_PLANE。
- **FA-INV-02**：Runtime 是唯一 STATE OWNER——`StateGuard` 只做判定，不做写入。
- **FA-INV-03**：Runtime 是唯一 FLOW OWNER——`StateGuard` 的判定结果是 Runtime 流程决策的唯一权威输入。
- **FA-INV-10**：`blocking_issue=fact_conflict` 是正交阻塞标记，不是第四种生命周期状态——`StateGuard` 的判定逻辑必须把 `lifecycle_state`（三态）和 `blocking_issue`（正交标记）当作两个独立维度组合判断，不得把 `fact_conflict` 实现为第四个 `lifecycle_state` 值。
[Source: final-architecture-v1.md#5 最终不变量, 251-260行]
- **INV-01/INV-02/INV-03**：与 FA-INV-01/02/03 一致的 Runtime 强制模型表述。[Source: control-resolution-plan.md#7 Non-Negotiable Invariants, 152-154行]
- **INV-08**：`blocking_issue=fact_conflict` 优先于所有继续动作。[Source: control-resolution-plan.md#7 Non-Negotiable Invariants, 159行]
- **StateGuard first**（`contraction.md` 第 608 行）：`SessionCommand` 必须先经过 `StateGuard`，输出 `Allowed / Blocked / ReadOnly`。
- **Runtime double-check**（`contraction.md` 第 611 行）：accepted review 后必须二次执行 `StateGuard`，才能生成 `DomainEvent`——本 Story 只需保证 `evaluate` 可被安全重复调用；二次调用的编排逻辑属于 Story 1-4。

### 可修改/新增的文件位置

- `superinterviewer/runtime/state_guard.py`（新增）——`StateDecision` 枚举 + `StateGuard` 类/函数实现。
- 若 0-3（SessionState schema）已产出 `superinterviewer/contracts/` 下的状态定义，本模块必须 `import` 复用，不得重新定义 `lifecycle_state`/`blocking_issue` 枚举。若 0-3 尚未落地，先在 `state_guard.py` 内联最小字段读取逻辑（只读取 `lifecycle_state`、`blocking_issue` 两个字段，不解析 `SessionState` 全部字段），并在 Dev Agent Record 中记录"临时内联，待 0-3 落地后对齐"。
- 不得创建或修改 `runtime/command_router.py`（Story 1-2）、`runtime/validation_gate.py`（Story 1-3）、`runtime/commit.py`（Story 1-4）、`runtime/runtime.py`（Story 1-5）——这些是其他 Story 的范围。
[Source: mvp_execution_design.md#6 Implementation Readiness Checklist, 773行 "runtime/state_guard.py：实现三态和 blocking_issue=fact_conflict 判定"]

### 不得越过的控制边界

本 Story **绝不能**：

- 生成任何自然语言正文（问题、点评、报告文本等）。
- 直接执行外部工具（文件读写、网络调用等）——`StateGuard` 是纯内存判定函数。
- 实现 Agent（`agents/`）、Tool（`tools/`）、Memory（`storage/`、`context/`）或 CLI（`cli/`）的真实内容。
- 调用 `WorkspaceStore.append_event` 或任何形式的状态写入 API——写入只能发生在 Story 1-4 的 `commit_domain_event`。
- 反向 `import` `runtime/command_router.py`、`runtime/validation_gate.py` 或 `runtime/commit.py`（避免循环依赖；`StateGuard` 应是无依赖的最底层模块）。

[Source: mvp_execution_design.md#3.3 Strict Ownership Rules 依赖方向, 604-619行][Source: execution_graph.md#FORBIDDEN DEPENDENCIES, 150-159行]

### 依赖前置

- **硬依赖 0-3-session-state-schema**：需要该 Story 产出的 `SessionState.lifecycle_state`（三态枚举）与 `SessionState.blocking_issue`（`null`/`fact_conflict`）字段定义。若 0-3 尚未落地，按上文"可修改/新增的文件位置"一节的内联策略处理。
- **软依赖 0-1-common-types-and-command-contracts**：`StateGuard.evaluate` 的第一个参数是 `SessionCommand`，其 `command_role` 字段的 7 类枚举值由 0-1 定义骨架、由 **Story 1-2（CommandRouter）** 首次给出具体英文 token 命名（`create_session_candidate`、`answer_submission_candidate`、`readonly_menu`、`end_intent`、`readonly_exit`、`conflict_resolution_candidate`、`report_request_candidate`）。本 Story 的判定表必须使用与 Story 1-2 完全一致的 `command_role` 字符串；如两个 Story 并行开发导致命名不一致，以 **Story 1-2 Dev Notes** 中的命名为权威版本进行对齐。
- execution_graph.md 中，本 Story 对应节点 **L1.R1 `StateGuard`**，依赖 **L0.C2**（`state.json`/`SessionState` schema）。[Source: execution_graph.md#L1 Runtime Bootstrap Layer, 29行]

### fake/stub/real runtime 策略

- **real（真实实现）**：`StateGuard` 应尽早做成真实实现，不使用 fake——它是 execution_graph.md MOCK STRATEGY MAP 中明确标注"`StateGuard`、`CommandRouter`、`RuntimeValidationGate` 应尽早真实"的三个组件之一。[Source: execution_graph.md#MOCK STRATEGY MAP, 191行]
- 不需要 fake Agent、fake Memory 或 fake Store——本 Story 不依赖它们。
- 测试中的 `SessionCommand`、`SessionState` 输入可以是手写字典/最小 dataclass 实例（不需要等待 0-1/0-3 的完整实现代码落地，只需字段名和取值范围与其 schema 一致）。

### 测试方式

- 使用标准库 `unittest`。
- 不引入新的第三方依赖（当前 `requirements.txt` 只有 `openai-agents>=0.17.7`）。
- 测试矩阵建议：对每个 `command_role`（7 类）× 每个 `lifecycle_state`（3 类）× `blocking_issue`（2 类）的组合，至少覆盖判定表中显式规定的分支（不需要穷举全部 42 种组合，但必须覆盖 AC 1-13 逐条对应的场景）。
- 关键测试用例：
  1. `blocking_issue=fact_conflict` + 回答提交候选命令 → `Blocked`（AC3）。
  2. `blocking_issue=fact_conflict` + 冲突处理候选命令 → `Allowed`（AC5）。
  3. `lifecycle_state=completed` + 报告请求候选命令 → `Blocked`（AC7）。
  4. `lifecycle_state=pending_report` + `blocking_issue=null` + 报告请求候选命令 → `Allowed`（AC9）。
  5. `/menu` 命令在任意 `lifecycle_state`/`blocking_issue` 组合下 → 始终 `ReadOnly`（AC6）。
  6. 非法 `lifecycle_state`（如 `"archived"`）→ 抛出配置错误（AC1）。
  7. 同一输入调用两次 → 结果一致，且不产生任何文件系统写入（AC12、AC13）。

## Project Structure Notes（项目结构说明）

```text
superinterviewer/
  runtime/
    state_guard.py     <- 本 Story 的产出落在这里
    command_router.py  <- Story 1-2（不在本 Story 范围）
    validation_gate.py <- Story 1-3（不在本 Story 范围）
    commit.py          <- Story 1-4（不在本 Story 范围）
    runtime.py         <- Story 1-5（不在本 Story 范围）
  contracts/            <- 0-1~0-8 Story 产出（若已存在则复用）
```

当前仓库尚无 `superinterviewer/` 目录（仅有根 `main.py` 与 `requirements.txt`），本 Story 可能是首次创建 `superinterviewer/runtime/` 包（含 `__init__.py`）的 Story 之一；若 1-2/1-3/1-4 已先创建该包，直接在其中新增 `state_guard.py`，不要重建包结构。

### References（来源引用）

- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md#3.1 Runtime Architecture, 73-99行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md#5 最终不变量, 247-260行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#1.1 Runtime API, 46-80行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#2.3 state.json schema, 250-302行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#3.1 CLI→Runtime→Agent→Reviewer→Commit 主流程, 538-554行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#3.2 关键流程状态规则, 556-599行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#3.3 Strict Ownership Rules, 600-631行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#6 Implementation Readiness Checklist, 764-787行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/control-resolution-plan.md#5 Runtime Enforcement Model, 88-131行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/control-resolution-plan.md#7 Non-Negotiable Invariants, 148-161行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#1.3 SessionState schema, 72-108行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#1.7 CliViewModel schema, 207-331行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#2.1 RawCommand->SessionCommand mapping, 335-353行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#6 STATE MACHINE CONTRACT, 577-616行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md#EPIC 1 Runtime Core Loop, 11-41行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#L1 Runtime Bootstrap Layer, 23-33行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#DEPENDENCY DAG, 88-148行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#FORBIDDEN DEPENDENCIES, 150-159行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#CRITICAL PATH ANALYSIS Bottleneck Nodes, 245-254行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#MOCK STRATEGY MAP, 186-197行]

说明：参考质量基准文件 `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/stories/E-01/E-01_story.md` 在当前工作区中不存在，改为严格对齐同批已存在的 `0-1-common-types-and-command-contracts.md`、`0-5-tool-request-result-schema.md`、`2-1-event-store-append.md` 三份 Story 的章节结构与引用格式作为质量基准。

## Dev Agent Record（开发代理记录）

### Agent Model Used

待实现时填写

### Debug Log References

待实现时填写

### Completion Notes List

待实现时填写

### File List

待实现时填写
