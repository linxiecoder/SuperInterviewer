---
baseline_commit: 8f507dfa7c3eb83ac564a6aa85c962942b0ba2ab
---

# Story 7-2: Session Interaction Loop 最终集成（CLI 真实调用 SuperInterviewerRuntime.handle_raw_command，不再使用 fake Runtime）

Status: review

> **排期警示（必须在开发前确认）**：本 Story 是 `execution_graph.md` STORY EXECUTION ORDER 表中的 **Story 10："L6 session interaction loop integration"**，就绪条件为 **"Story 7 + Story 9 完成"**（对照本仓库编号：Story 7 = `1-5-runtime-full-closed-loop`，Story 9 = `7-1-cli-shell-fake-runtime`），被明确标注为 **final integration（最终集成）**，也是 Critical Path（关键路径）"Story 1 -> Story 2 -> Story 3 -> Story 5 -> Story 6 -> Story 7 -> Story 10"的终点。[Source: execution_graph.md#STORY EXECUTION ORDER, 213-215行][Source: execution_graph.md#Critical Path, 239行]
>
> 本 Story 的 Status 标注为 `ready-for-dev` 表示"上下文已完整、可安排开发代理接手"，但**严格排在 `1-5-runtime-full-closed-loop` 真正完成并通过其自身验收标准之后，本 Story 才能被真正验证通过**。若开发代理在 `1-5` 未完成、`SuperInterviewerRuntime.handle_raw_command` 尚不可用或尚未跑通"创建会话->提交回答->生成点评"闭环的情况下强行开始本 Story 的集成工作，将无法通过 AC 中任何一条依赖真实 Runtime 行为的验收标准（AC1-AC8 全部依赖真实 Runtime），只能在该情况下退回到"仅完成代码骨架、标注为阻塞等待"的状态，不得伪造通过。开发代理接手本 Story 前，必须先确认 `sprint-status.yaml` 中 `1-5-runtime-full-closed-loop` 的状态已为 `done`。

## Story

作为 SuperInterviewer 的**CLI 与 Runtime 最终集成实现者**，
我想要把 Story 7-1 产出的 `parser.py`/`renderer.py` 与真实的 `SuperInterviewerRuntime.handle_raw_command`（Story 1-5 产出）串联成一个持续运行的会话交互循环（session interaction loop），
以便用户在终端中输入的每一条命令都真正驱动一次完整的"命令标准化 -> 状态守卫 -> 上下文构建 -> Agent 执行 -> 审查 -> 提交 -> 重建 -> 渲染"闭环，而不再依赖 Story 7-1 中的 fake Runtime，从而完成 EPIC 7 与整个 execution_graph.md 关键路径的最终集成。

## Acceptance Criteria（验收标准）

1. **真实 Runtime 替换**：`session_loop.py` 中对 `handle_raw_command` 的调用必须指向 Story 1-5 产出的真实 `SuperInterviewerRuntime.handle_raw_command(raw: RawCommand) -> CliViewModel`，不得再调用 Story 7-1 的 `fake_runtime.py`。[Source: execution_graph.md#STORY EXECUTION ORDER, 215行 Story 10][Source: execution_graph.md#Sequential Constraints, 264行 "CLI session interaction loop 必须最后集成，不直接绕过 Runtime"]
2. **parser/renderer 零改动复用**：Story 7-1 产出的 `parser.py`、`renderer.py` 在本 Story 中**不得修改其对外接口形状**（输入用户原始文本 -> 输出合法 `RawCommand`；输入合法 `CliViewModel` -> 输出渲染文本）；若发现真实 `CliViewModel` 与 7-1 假设的结构有细节差异，应优先核对差异来源（0-8 schema 是否变化）并只做最小必要调整，同时在 Dev Agent Record 中记录差异原因，不得为了"凑合跑通"而放宽 renderer 的禁止字段校验或状态收窄逻辑。
3. **`/menu` 五种状态感知菜单在真实闭环下成立**：分别执行"无活跃模拟""`in_progress`""`blocking_issue=fact_conflict`""`pending_report`""`completed`"五种真实场景（通过真实提交命令序列驱动 Runtime 到达对应状态，而不是像 7-1 那样直接构造固定 `CliViewModel`），验证 `/menu` 渲染结果仍满足 FR-8 的五条展示规则。[Source: prd-rewritten-v2.1.md#FR-8, 191-201行][Source: epics_v2-1.md#EPIC 7 Acceptance Criteria, 206行]
4. **`/done` 真实提交结束意图**：真实执行 `/done`，验证 CLI 侧只提交了结束意图 `RawCommand`，由真实 `StateGuard`（通过 Runtime 编排）决定是进入 `pending_report` 还是被 `Blocked`；CLI 侧代码本身不包含任何"能否结束"的判断逻辑。[Source: epics_v2-1.md#EPIC 7 Acceptance Criteria, 207行]
5. **多行回答提交真实闭环**：真实提交一段多行回答，验证：(a) CLI 只生成 `RawCommand`，不直接写回答事件；(b) Runtime 真实完成 `answer_submitted` -> `feedback_generated`（及可能的 `conflict_detected`）的事件提交；(c) 最终 CLI 渲染出的 `CliViewModel.feedback_summary` 或 `blocking_issue` 与 Runtime 提交的真实事件一致。[Source: epics_v2-1.md#EPIC 7 Acceptance Criteria, 208行][Source: mvp_execution_design.md#3.2 提交回答, 566-574行]
6. **`/exit` 真实不修改状态**：真实执行 `/exit` 前后，通过 Runtime 只读接口验证 `SessionState`（或其等价的可观察快照）未发生任何变化；`/exit` 渲染出的状态摘要必须来自 Runtime 返回的最新 `CliViewModel`，不得来自 CLI 自行缓存的旧数据。[Source: epics_v2-1.md#EPIC 7 Acceptance Criteria, 209行]
7. **端到端真实闭环冒烟测试**：不再使用 fake Runtime，构造一条"创建会话 -> 回答一题 -> 触发/处理冲突（若测试场景需要）-> 请求报告"的真实端到端命令行交互测试，验证每一步 CLI 展示内容与 `events.jsonl`/重建后 `state.json` 的真实内容一致。[Source: epics_v2-1.md#EPIC 7 Acceptance Criteria, 210行（本条在 7-1 是 fake 版本，本 Story 是其真实版本）]
8. **CLI 仍不得直接访问 EventStore**：完成真实集成后，`parser.py`/`renderer.py`/`session_loop.py` 中依然不得出现对 `WorkspaceStore.append_event`、`MemoryReadAdapter` 等 Memory/Store 层模块的直接 `import` 或调用——唯一允许的运行时入口是 `SuperInterviewerRuntime.handle_raw_command`；启动恢复展示同样只能通过该入口获取只读快照摘要。[Source: execution_graph.md#FORBIDDEN DEPENDENCIES, 157行][Source: mvp_execution_design.md#3.3 禁止依赖, 619行]
9. **fake Runtime 保留用于回归测试**：本 Story 完成后，Story 7-1 的 `fake_runtime.py` 必须原样保留在代码库中（不得删除），继续用于 `parser.py`/`renderer.py` 的隔离单元测试（不依赖真实 Runtime、不需要真实 EventStore 环境即可跑通的快速测试），本 Story 新增的是"使用真实 Runtime"的集成测试，两者并存、职责不同。[Source: 用户任务指令："保留 7-1 的 fake Runtime 用于单元测试隔离"]

## Tasks / Subtasks（任务/子任务）

- [x] Task 0：前置确认（阻塞检查，不计入常规工作量，但必须执行）
  - [x] 0.1 确认 `sprint-status.yaml` 中 `1-5-runtime-full-closed-loop` 状态为 `done`；若非 `done`，记录当前实际状态到 Dev Agent Record，并只完成 Task 1（骨架搭建）后暂停，等待 1-5 完成
  - [x] 0.2 核对 `SuperInterviewerRuntime.handle_raw_command` 真实签名与 Story 1-5 文档中给出的签名是否一致；如有差异，以 1-5 实际落地代码为准调整本 Story 调用方式
- [x] Task 1：修改 `session_loop.py`，替换 Runtime 依赖（AC: 1, 2）
  - [x] 1.1 移除对 `fake_runtime.py` 的调用，改为 `import` 真实 `SuperInterviewerRuntime`
  - [x] 1.2 实现持续读取用户输入的真实交互循环（此前 7-1 只有驱动骨架，本 Story 补全为真正可持续运行的 REPL 式循环）
  - [x] 1.3 核对 parser/renderer 接口零改动兼容，记录任何必要的最小调整
- [x] Task 2：验证 FR-8 五种状态在真实闭环下的展示（AC: 3）
  - [x] 2.1 构造真实命令序列驱动到"无活跃模拟"状态并验证菜单
  - [x] 2.2 构造真实命令序列驱动到 `in_progress` 并验证菜单
  - [x] 2.3 构造真实命令序列驱动出 `blocking_issue=fact_conflict` 并验证菜单收窄
  - [x] 2.4 构造真实命令序列驱动到 `pending_report` 并验证菜单
  - [x] 2.5 构造真实命令序列驱动到 `completed` 并验证菜单
- [x] Task 3：验证 `/done`、多行回答、`/exit` 的真实行为边界（AC: 4, 5, 6）
- [x] Task 4：端到端真实闭环冒烟测试（AC: 7）
- [x] Task 5：控制边界回归检查（AC: 8, 9）
  - [x] 5.1 静态检查 `cli/` 目录下无任何对 `storage/` 的 import
  - [x] 5.2 确认 `fake_runtime.py` 未被删除且其原有单元测试仍可独立运行（不依赖真实 Runtime）
- [x] Task 6：编写/更新测试套件（AC: 全部）

## Dev Notes（开发说明）

### ⚠️ 排期约束（最重要的 Dev Note，务必在开发前重读）

本 Story **严格排在 `1-5-runtime-full-closed-loop` 完成之后才能真正验证通过**。原因：

- 本 Story 的全部 AC（AC1-AC8）都要求"真实"的 Runtime 行为——真实的 `StateGuard` 判定、真实的事件提交、真实的 Agent/Reviewer 闭环产出。这些行为的正确性完全由 Story 1-5 保证，本 Story 不重新实现、也无法独立验证它们。
- `execution_graph.md` 的 Blocked Nodes 表明确写出："L6 session interaction loop 需要 Runtime closed loop 和 CliViewModel renderer"——前者是 1-5，后者是 7-1。[Source: execution_graph.md#Blocked Nodes, 235行]
- `execution_graph.md` Sequential Constraints 第 7 条明确写出："CLI session interaction loop 必须最后集成，不直接绕过 Runtime"。[Source: execution_graph.md#Sequential Constraints, 264行]
- 若开发代理在 1-5 未完成时试图"提前对接"，唯一安全的做法是：只完成 Task 1 的骨架修改（把 import 从 fake 换成真实模块路径，哪怕真实模块当前还跑不通），其余全部集成验证任务必须标注为阻塞等待，不得用变通手段（例如继续用 fake 数据伪造测试通过）冒充完成。

### 实现边界

- 控制边界：**ORCHESTRATION（编排）输入边界**，与 7-1 相同——本 Story 不新增 CLI 的职责范围，只是把 7-1 已经验证过接口形状的 parser/renderer 接上真实数据源。CLI 仍然只采集输入、提交 `RawCommand`、渲染 `CliViewModel`，不拥有 state write、flow decision、Agent execution 或 Tool access。[Source: epics_v2-1.md#EPIC 7 Control Boundary, 204行]
- 本 Story 不修改、不重新实现 Story 1-5 的 `SuperInterviewerRuntime` 内部编排逻辑（10 步提交顺序、Blocked/ReadOnly 短路、retryable_error 重试等）——只是作为其调用方接入。若发现真实 Runtime 行为与预期不符，应视为 1-5 的缺陷去反馈/修复 1-5，而不是在 CLI 层"绕过"或"补偿"。

### 契约不变量（必须遵守）

- **FA-INV-01**：Runtime 是唯一 CONTROL_PLANE——本 Story 完成后，CLI 与真实 Runtime 的唯一交互方式仍是 `handle_raw_command`，任何试图让 CLI 直接判断状态或流程走向的代码都违反此不变量。
- **FA-INV-02**：Runtime 是唯一 STATE OWNER——集成后 CLI 依然不得写状态。
- **FA-INV-03**：Runtime 是唯一 FLOW OWNER——集成后 CLI 依然不得做流程决策。
[Source: final-architecture-v1.md#5 最终不变量, 251-253行]

### 可修改/新增的文件位置

- `superinterviewer/cli/session_loop.py`（修改，7-1 已创建骨架）——替换内部 Runtime 依赖为真实 `SuperInterviewerRuntime`，补全持续交互循环逻辑。
- `superinterviewer/cli/parser.py`（原则上不修改，仅在发现与真实 `CliViewModel`/`RawCommand` 落地实现有必要的最小差异时才做最小调整，并记录原因）。
- `superinterviewer/cli/renderer.py`（同上，原则上不修改）。
- `superinterviewer/cli/fake_runtime.py`（**不得删除**，保留供单元测试隔离使用）。
- 不得修改 `superinterviewer/runtime/runtime.py`（Story 1-5 产出）的内部实现——只能 `import` 调用其公开的 `handle_raw_command`。
- 不得修改 `superinterviewer/storage/`、`superinterviewer/agents/`、`superinterviewer/tools/`、`superinterviewer/skills/`、`superinterviewer/context/` 下任何文件。

### 不得越过的控制边界

本 Story **绝不能**：

- 直接调用 `WorkspaceStore.append_event`，或以任何形式绕过 `SuperInterviewerRuntime.handle_raw_command` 直接读写 `events.jsonl`/`state.json`。[Source: mvp_execution_design.md#3.3 禁止依赖, 619行][Source: execution_graph.md#FORBIDDEN DEPENDENCIES, 157行]
- 让启动恢复逻辑读取 `state.json`/`events.jsonl` 原始文件——只能通过 Runtime 暴露的只读快照摘要（即调用 `handle_raw_command` 对应的只读命令，如 `/exit`/`/menu`，获取 `CliViewModel`）获取状态摘要。[Source: execution_graph.md#FORBIDDEN DEPENDENCIES, 157行]
- 直接调用 Agent、Tool 或 Memory 层的任何实现细节——所有内容生成、工具执行、持久化均通过真实 Runtime 编排完成。
- 为了让集成测试"看起来通过"而放宽 renderer 对禁止字段的校验，或放宽状态收窄逻辑（例如 `blocking_issue=fact_conflict` 时的动作收窄）。
- 在 1-5 未完成时，用变通手段伪造闭环验证通过（见上文排期约束）。

### 依赖前置

- **硬性依赖 1**：`7-1-cli-shell-fake-runtime` 必须已完成——本 Story 直接复用其 `parser.py`、`renderer.py`、`fake_runtime.py`（保留）与 `session_loop.py`（骨架，本 Story 在其基础上修改）。
- **硬性依赖 2（关键路径终点前置）**：`1-5-runtime-full-closed-loop` 必须已完成，且其自身全部验收标准（10 步提交顺序、Blocked/ReadOnly 短路、accepted 后二次 StateGuard、retryable_error 有限重试、blocking_error 不提交、fake 闭环可跑通、不生成自然语言正文、CliViewModel 禁止字段检查等）均已通过验收——本 Story 的"真实闭环"验证质量完全取决于 1-5 的完成质量。[Source: execution_graph.md#STORY EXECUTION ORDER, 215行][Source: 1-5-runtime-full-closed-loop.md#Acceptance Criteria, 全部]
- 间接依赖（通过 1-5 传递）：Story 1-1（StateGuard）、1-2（CommandRouter）、1-3（RuntimeValidationGate）、1-4（commit_domain_event）、2-1/2-2（EventStore）、5-1/5-2（Memory/ContextPack）、6-1/6-2（Skill）、3-1~3-5（Agent fake/real harness）——本 Story 不直接依赖它们的接口签名，只依赖它们已经通过 1-5 被正确集成这一事实。
- 本 Story 是 EPIC 7 的最后一个 Story，完成后 EPIC 7 状态应更新为 `done`（该更新属于后续 sprint 管理动作，不在本 Story 的实现范围内）。

### fake/stub/real runtime 策略

- 本 Story 是 EPIC 7 中**唯一要求接入 real（真实）Runtime** 的 Story——`SuperInterviewerRuntime.handle_raw_command` 必须是 Story 1-5 的真实实现，不允许 fake。
- Story 7-1 的 `fake_runtime.py` **必须保留**，作用从"驱动 CLI 层独立开发"转变为"CLI 层单元测试隔离夹具（fixture）"：`parser.py`/`renderer.py` 的单元测试应继续使用 `fake_runtime.py` 提供的固定 `CliViewModel`，无需启动真实 Runtime 环境即可快速运行；只有本 Story 新增的集成测试/冒烟测试才需要真实 Runtime 环境（真实 `events.jsonl` 工作区，建议用 `tempfile.TemporaryDirectory()` 隔离）。
- 这一"分层测试"策略对齐 `execution_graph.md` 的一般原则：契约消费方尽量用 fixture 隔离测试，只有最终集成 Story 才引入完整真实链路。[Source: execution_graph.md#MOCK STRATEGY MAP, 186-197行]

### 测试方式

- 使用标准库 `unittest`。
- **单元测试（继续使用 fake Runtime，不依赖 1-5）**：直接复用/沿用 Story 7-1 已有的 parser/renderer 单元测试，验证本 Story 未破坏其接口约定。
- **集成测试（依赖真实 Runtime，只能在 1-5 完成后运行）**：
  1. 五种 `/menu` 状态的真实闭环验证（AC3），使用 `tempfile.TemporaryDirectory()` 隔离工作区，通过真实命令序列把 Runtime 驱动到对应状态。
  2. `/done` 真实提交结束意图，验证 Runtime（而非 CLI）决定是否进入 `pending_report`（AC4）。
  3. 多行回答提交真实闭环，验证事件序列与最终渲染一致（AC5）。
  4. `/exit` 前后状态不变（AC6）。
  5. 端到端真实闭环冒烟测试：创建会话->回答一题->（可选）处理冲突->请求报告（AC7）。
  6. 控制边界静态检查：扫描 `cli/` 目录源码，断言不存在对 `storage/`/`WorkspaceStore`/`append_event` 的直接引用（AC8）。
  7. 回归检查：`fake_runtime.py` 存在且其原有单元测试仍可独立于真实 Runtime 环境运行（AC9）。
- 若开发代理在 1-5 尚未完成时被要求先行推进本 Story，只能运行第一类"单元测试（fake Runtime）"，其余测试必须标记为 `skip`（跳过）并注明原因"等待 1-5-runtime-full-closed-loop 完成"，不得删除或伪造这些测试使其"通过"。

## Project Structure Notes（项目结构说明）

```text
superinterviewer/
  cli/
    parser.py           <- 7-1 产出，本 Story 原则上不改
    renderer.py           <- 7-1 产出，本 Story 原则上不改
    fake_runtime.py         <- 7-1 产出，本 Story 保留用于单元测试隔离
    session_loop.py           <- 7-1 产出骨架，本 Story 修改：接入真实 Runtime + 补全持续交互循环
  runtime/
    runtime.py               <- 1-5 产出，本 Story 只 import 调用其 handle_raw_command，不修改
  contracts/                    <- 依赖：0-1（RawCommand）、0-8（CliViewModel）
```

依赖方向遵循 `mvp_execution_design.md` 第 604-611 行：`cli -> runtime -> agents`——本 Story 是这条依赖链在 `cli/` 侧的最终落地，`cli/` 依然只依赖 `runtime/` 的公开接口，不越层依赖 `agents/`、`storage/`、`tools/`。

### References（来源引用）

- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md#1.1 架构模块边界表（cli/ 行）, 39-49行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md#5 最终不变量 FA-INV-01~03, 247-260行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#1.1 Runtime API（handle_raw_command 签名与职责表）, 44-80行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#2.7 CliViewModel schema, 429-536行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#3.1 CLI→Runtime→Agent→Reviewer→Commit 主流程, 538-554行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#3.2 关键流程状态规则（提交回答/处理冲突/生成报告）, 566-599行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#3.3 禁止依赖, 614-621行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#2.1 RawCommand->SessionCommand mapping, 335-353行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#1.7 CliViewModel schema, 207-331行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md#EPIC 7 CLI Interface Layer 完整定义, 192-217行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#L6 — CLI Layer 节点表（L6.C3 session interaction loop）, 78-86行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#DEPENDENCY DAG（L6.C3 依赖 L1.R2/L1.R3/L2.E1/L4.A5）, 88-148行（148行）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#FORBIDDEN DEPENDENCIES, 150-159行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#MOCK STRATEGY MAP（L6 CLI full fake）, 186-197行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#STORY EXECUTION ORDER（Story 10 行）, 198-215行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#Blocked Nodes（L6 session interaction loop 行）, 226-235行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#Sequential Constraints（第7条）, 256-264行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#Critical Path, 237-241行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/prd-rewritten-v2.1.md#FR-6 一次只推进一个问题, 170-177行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/prd-rewritten-v2.1.md#FR-7 接收用户回答, 179-189行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/prd-rewritten-v2.1.md#FR-8 提供状态感知菜单, 191-201行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/prd-rewritten-v2.1.md#FR-12 管理面试官人设（/switch_mode 相关规则）, 233-242行]
- [Source: _bmad-output/implementation-artifacts/stories/7-1-cli-shell-fake-runtime.md#parser/renderer/fake_runtime 接口约定]
- [Source: _bmad-output/implementation-artifacts/stories/1-5-runtime-full-closed-loop.md#Acceptance Criteria 全部（本 Story 真实闭环验证的前置条件）]

说明：FR-12（`/switch_mode`）在 EPIC 7 的正式 Scope/AC 中未被列为本 Story 的直接验收项，但因其与"活跃模拟中不允许切换人设，只能查看"这一状态感知行为高度相关（与 FR-8 菜单状态感知同源），本 Story 在实现真实交互循环时若涉及 `/switch_mode` 命令的解析与渲染，应遵循 FR-12 的规则；若 `/switch_mode` 尚未在 Story 7-1 的 7 类命令意图中落地，本 Story 不强制补充其实现，只需保证不与 FR-12 规则冲突。

## Dev Agent Record（开发代理记录）

### Agent Model Used

Codex GPT-5

### Conditional Preflight Triage（条件预检分流）

- Preflight Verdict：`GO`
- P0：无。
- P1：无。
- P2：无。
- ProductDecision：无。
- Story Issue IDs：`PHASE-ISSUE-001`。
- Issue 分类：`PHASE-ISSUE-001` -> `DEFERRED_NON_BLOCKING`（`PROCESS-GATE-ALL`，仅约束后续 `review -> done` 状态登记，不阻塞本 Story dev/review；本次不直接修改 ledger）。
- 上游 Runtime 缺口复核：此前记录的 `BLOCKED_UPSTREAM_RUNTIME_GAP` 已由 follow-up Story `1-5-runtime-gap-repair` 修复并登记为 `done`（code commit `c66903983c451262483097a1f57fb12c22f3141a`；status report `_bmad-output/implementation-artifacts/audits/status/1-5-runtime-gap-repair-done-registration-20260706-2017.md`）。本次恢复验证未发现新的 `BLOCKED_UPSTREAM_RUNTIME_GAP`。

### Debug Log References

- 2026-07-06 16:04：按 `bmad-dev-story` Step 4 将 Story 与 `sprint-status.yaml` 从 `ready-for-dev` 推进到 `in-progress`，写入 `baseline_commit=8f507dfa7c3eb83ac564a6aa85c962942b0ba2ab`。
- Conditional Preflight Triage：预检报告 `_bmad-output/implementation-artifacts/audits/preflight/7-2-session-interaction-loop-integration-preflight-20260706-1533.md` 的 `Verdict` 为 `GO`；P0/P1/P2/ProductDecision 均无。
- Story Issue IDs：`PHASE-ISSUE-001`（`PROCESS-GATE-ALL`）。分类：`DEFERRED_NON_BLOCKING`，触发时机为后续 `done registration`，不阻塞本次 dev；建议台账状态本次保持 `OPEN`，后续 done-registration 需写明采用的 review/re-review 证据标准。
- 前置核对：`sprint-status.yaml` 中 `1-5-runtime-full-closed-loop=done`、`7-1-cli-shell-fake-runtime=done`；前置产物 `superinterviewer/cli/parser.py`、`superinterviewer/cli/renderer.py`、`superinterviewer/cli/fake_runtime.py`、`superinterviewer/cli/session_loop.py`、`superinterviewer/runtime/runtime.py`、`superinterviewer/agents/fake_harness.py`、`tests/test_cli_shell_fake_runtime.py`、`tests/test_runtime_full_closed_loop.py`、两份 status report 均存在。
- Task 0.2 核对：`SuperInterviewerRuntime.handle_raw_command(self, raw: RawCommand) -> CliViewModel` 为真实实例方法；本 Story 在 `session_loop.py` 中显式接收 `SuperInterviewerRuntime` 并调用 `runtime.handle_raw_command(raw_command)`，未构造或访问 Store。
- 历史阻塞诊断：初次 7-2 开发时，只读探针显示 `menu_before_create.lifecycle_state=in_progress`、`submit_view.blocking_issue=None`、`event_types=['session_created', 'answer_submitted', 'feedback_generated', 'conflict_resolved']`，因此分类为 `BLOCKED_UPSTREAM_RUNTIME_GAP`，未推进 `review`。
- 上游修复复核：`sprint-status.yaml` 已显示 `1-5-runtime-gap-repair: done`；其 Story/status/review 产物确认补齐 `conflict_detected` 编排和无活跃只读视图，允许 7-2 恢复 Task 2-6。
- Red：`python -B -m unittest tests.test_session_interaction_loop_integration -v` 首次新增 7-2 状态矩阵测试失败，原因是真实 Runtime 的 `allowed_actions.label` 是机器名（如 `answer`、`view_history`），renderer 优先展示机器名，FR-8 中文菜单未满足；这是 7-2 允许的 renderer 最小兼容调整，不是 Runtime 缺口。
- Green：`python -B -m unittest tests.test_session_interaction_loop_integration -v` 9/9 OK。
- 7-1 回归：`python -B -m unittest tests.test_cli_shell_fake_runtime -v` 14/14 OK。
- Focused regression：`python -B -m unittest tests.test_runtime_gap_repair tests.test_runtime_full_closed_loop tests.test_runtime_real_eventstore tests.test_session_interaction_loop_integration tests.test_event_store_replay_rebuild tests.test_state_guard tests.test_cli_shell_fake_runtime -q` 57/57 OK。
- Full regression：`python -B -m unittest discover -s tests -p "test_*.py" -q` 224/224 OK。
- Contract validation：`python -B -m superinterviewer.contracts.validate` 返回 `ok=true`。
- Static/no-excuse：`python C:\Users\Administrator\.codex\plugins\cache\sisyphuslabs\omo\4.12.1\skills\programming\scripts\python\check-no-excuse-rules.py superinterviewer\cli\session_loop.py superinterviewer\cli\renderer.py tests\test_session_interaction_loop_integration.py tests\test_cli_shell_fake_runtime.py` 返回 `no violations in 4 file(s)`。
- Compile：`python -B -m py_compile superinterviewer\cli\session_loop.py superinterviewer\cli\renderer.py tests\test_session_interaction_loop_integration.py tests\test_cli_shell_fake_runtime.py` OK。
- Boundary scan：`rg -n "superinterviewer\.storage|MemoryReadAdapter|WorkspaceStore|append_event|rebuild_state|StateGuard" superinterviewer\cli` 无匹配。
- Diff check：`git diff --check` 仅输出 Windows LF/CRLF 提示，无 whitespace error。

### Issue Handling Summary

- `PHASE-ISSUE-001`：`DEFERRED` 到本 Story 后续 `review -> done` 状态登记；done-registration 时必须引用 review/re-review 的 `PASS`、`Done Eligibility=YES`、`Allowed Status Transition=review -> done` 证据标准。
- 历史 `BLOCKED_UPSTREAM_RUNTIME_GAP`：已由 `1-5-runtime-gap-repair` 在 Runtime 层修复；7-2 本次只做 CLI 接线、renderer 展示兼容和真实链路验证，未修改 `superinterviewer/runtime/runtime.py`，未用 CLI workaround 伪造 `fact_conflict`、`pending_report` 或 `completed`。
- `NF-1` / `SCOPE_VIOLATION_RUNTIME_MODIFICATION`：最新 7-2 re-review（用户提供）指出 P2 修复后的 `runtime.py` / `runtime_support.py` 逻辑正确但不属于 7-2。已按“路径 1：归属剥离”转入 `1-5-menu-actions-repair`；7-2 不声明拥有这两个 Runtime 文件，不把 Runtime 修复混入 7-2 code commit。

### Ownership Split Follow-up

- 归属修复报告：`_bmad-output/implementation-artifacts/audits/fixes/7-2-nf-1-ownership-split-20260706-2248.md`。
- Runtime follow-up：`_bmad-output/implementation-artifacts/stories/1-5-menu-actions-repair.md`，Status：`review`。
- 7-2 保留范围：CLI/session loop 接线、`ParseError` 后继续循环、真实 Runtime 集成测试。
- 7-2 排除范围：`superinterviewer/runtime/runtime.py`、`superinterviewer/runtime/runtime_support.py`。
- `PHASE-ISSUE-001` 保持 `OPEN`；本次不执行 `review -> done` 登记。

### Completion Notes List

- Result：`READY_FOR_REVIEW`。
- `session_loop.py` 不再默认调用 `fake_runtime.py`，通过真实 `SuperInterviewerRuntime.handle_raw_command` 渲染单步命令，并提供持续读取直到 `/exit` 的 loop。
- parser 对外接口未修改；renderer 对外接口未修改，仅在真实 Runtime 返回机器名 action label 时回退到 7-1 已验证的中文展示 label，保持 FR-8 菜单文案。
- `fake_runtime.py` 未删除，7-1 的 fake Runtime 单元测试仍独立通过。
- 已通过真实命令序列验证五种 `/menu` 状态：无活跃模拟、`in_progress`、`blocking_issue=fact_conflict`、`pending_report`、`completed`。
- 已验证 `/done` 只提交结束意图，进入 `pending_report` 由 Runtime/StateGuard 决定；多行回答真实提交 `answer_submitted -> feedback_generated`；`/exit` 前后事件与状态快照不变。
- 已验证真实端到端闭环：创建会话 -> 多行回答 -> `conflict_detected` -> 处理冲突 -> `/done` -> 报告生成 -> `completed`。
- CLI 代码边界保持：`parser.py`/`renderer.py`/`session_loop.py` 未直接 import Store/Memory/StateGuard，未调用 `append_event`/`rebuild_state`。

### Suggested Ledger Status Changes

- `PHASE-ISSUE-001`（PROCESS-GATE-ALL）：建议保持 `OPEN`；本 Story dev/review 阶段建议状态为 `DEFERRED`，后续 `review -> done` 登记时引用本 Story code-review/re-review 的 `PASS` / `Done Eligibility=YES` / `Allowed Status Transition=review -> done` 证据标准。

### File List

- `_bmad-output/implementation-artifacts/stories/7-2-session-interaction-loop-integration.md`
- `_bmad-output/implementation-artifacts/sprint-status.yaml`
- `superinterviewer/cli/session_loop.py`
- `superinterviewer/cli/renderer.py`
- `tests/test_cli_shell_fake_runtime.py`
- `tests/test_session_interaction_loop_integration.py`

### Change Log

- 2026-07-06：按 NF-1 / `SCOPE_VIOLATION_RUNTIME_MODIFICATION` 执行归属剥离；Runtime `/menu allowed_actions` 修复转入 `1-5-menu-actions-repair` follow-up，7-2 保持 `review`，未执行 `review -> done` 登记。
- 2026-07-06：恢复 7-2 blocked Story，基于 `1-5-runtime-gap-repair` 上游修复补齐真实 Runtime 集成测试；修正 renderer 对真实 Runtime 机器名 action label 的中文展示 fallback；全量测试 224/224 OK；Story/sprint 状态推进到 `review`。
