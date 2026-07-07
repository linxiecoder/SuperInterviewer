---
baseline_commit: 138fec1dbc18597abacc5308401875a595979ef3
---

# Story 7-1: CLI Shell（RawCommand parser + CliViewModel renderer，使用 fake Runtime 返回固定 CliViewModel）

Status: done

## Story

作为 SuperInterviewer 的**CLI Shell（命令行外壳）实现者**，
我想要实现一个 `RawCommand` 解析器（parser）和一个 `CliViewModel` 渲染器（renderer），并搭建一个 fake Runtime（返回固定、结构合法的 `CliViewModel` 样例）来驱动它们的开发与测试，
以便在真实 `SuperInterviewerRuntime.handle_raw_command`（Story 1-5）尚未就绪时，CLI 层就能独立验证：用户输入能否被正确封装为 `RawCommand`，以及 Runtime 返回的 `CliViewModel` 能否被正确渲染为状态感知菜单，同时保证 CLI 层任何时候都不直接读写会话状态、不直接访问 `EventStore`。

本 Story 对应 `execution_graph.md` STORY EXECUTION ORDER 表中的 **Story 9**："L6 RawCommand parser + CliViewModel renderer with fake Runtime"，就绪条件为"Story 1 + Story 2 完成"（对照本仓库编号，约等于 0-1/0-8 契约 + 1-1/1-2 Runtime 基础组件），属于 **P3 Tool and CLI shell 可并行节点**——可与 Runtime（EPIC 1）、EventStore（EPIC 2）、Agent（EPIC 3）等其他 EPIC 的开发完全并行进行，因为它只依赖已冻结的契约（`RawCommand`、`CliViewModel` schema），不依赖任何尚在实现中的运行时逻辑。[Source: execution_graph.md#STORY EXECUTION ORDER, 214行 Story 9 行][Source: execution_graph.md#Parallel Candidates, 223行 P3 Tool and CLI shell]

## Acceptance Criteria（验收标准）

### RawCommand parser（原始命令解析器）

1. **7 类命令意图全部可解析**：parser 必须能把以下 7 类用户输入解析为结构合法的 `RawCommand`（字段与枚举严格对齐 Story 0-1 定义的 `RawCommand` schema，不得新增或重命名字段/枚举）：创建会话选择简历/岗位/persona、多行回答提交、`/menu`、`/done`、`/exit`、冲突处理选择、报告生成请求。[Source: contraction.md#2.1 RawCommand->SessionCommand mapping, 335-353行][Source: epics_v2-1.md#EPIC 7 Scope.in, 198行]
2. **parser 只生成命令，不写事件**：parser 产出的 `RawCommand` 中不得出现 `event_type`、`state_change` 等状态写入字段；parser 本身不得直接修改任何本地文件（不写 `events.jsonl`/`state.json`）。[Source: contraction.md#2.1, 339行 CLI 只生成命令，不写事件][Source: final-architecture-v1.md#5 最终不变量 FA-INV-01/FA-INV-02, 251-252行]
3. **多行回答提交只生成 RawCommand**：给定一段多行文本回答提交（含 `/done` 兜底提交或 `Ctrl+Enter` 增强提交触发），parser 必须只生成一个携带完整回答原文的 `RawCommand`（intent=多行回答提交），不得在 CLI 层对回答内容做任何清洗、摘要、评分或直接落盘为事件。[Source: prd-rewritten-v2.1.md#FR-7 接收用户回答, 179-189行][Source: epics_v2-1.md#EPIC 7 Acceptance Criteria, 208行]
4. **`/done` 只生成结束意图命令**：`/done` 必须被解析为携带"结束意图"的 `RawCommand`（对应 Story 1-2 `command_role="end_intent_candidate"` 的上游意图），parser 不得自行判断该会话能否进入 `pending_report`，该判定完全留给 Runtime 的 `StateGuard`。[Source: epics_v2-1.md#EPIC 7 Acceptance Criteria, 207行][Source: contraction.md#2.1 最低映射规则表, 350行]
5. **`/exit` 不携带状态修改意图**：`/exit` 必须被解析为只读退出/恢复展示类 `RawCommand`，parser 不得为其附加任何写意图字段。[Source: contraction.md#2.1 最低映射规则表, 351行][Source: epics_v2-1.md#EPIC 7 Acceptance Criteria, 209行]
6. **非法/未知输入拒绝**：给定无法归入 7 类意图的用户输入，parser 必须返回明确的解析错误（供 renderer 渲染为 `message`），不得猜测映射到某个默认意图或静默丢弃。[Source: 0-1-common-types-and-command-contracts.md#AC10, 22行]

### CliViewModel renderer（视图模型渲染器）—— FR-8 五种菜单状态

7. **无活跃模拟状态**：给定 `session_id=null`、`lifecycle_state=null` 的 `CliViewModel`，`/menu` 渲染必须展示"开始新模拟""继续进行中的历史模拟（对应 `allowed_actions` 中的 `view_history`）""故事库（对应 `view_story_library`）""退出（对应 `exit`）"四项；渲染器不得展示任何暗示已有活跃会话的动作（如 `answer`、`follow_up`）。[Source: prd-rewritten-v2.1.md#FR-8, 196行]
8. **`in_progress` 状态**：给定 `lifecycle_state=in_progress`、`blocking_issue=null` 的 `CliViewModel`，`/menu` 渲染必须展示"回到当前问题（渲染 `current_question`）""当前分析（渲染 `feedback_summary`，若存在）""下一步动作（渲染 `allowed_actions` 中的 `answer`/`follow_up`/`repeat_answer`/`select_coverage`/`end_session` 子集）""退出（`exit`）"。[Source: prd-rewritten-v2.1.md#FR-8, 197行]
9. **`blocking_issue=fact_conflict` 状态**：给定 `blocking_issue=fact_conflict` 的 `CliViewModel`，`/menu` 渲染必须**只**展示"处理冲突（`handle_conflict`）""查看证据（`view_evidence`）""结束模拟（`end_session`）"三项，不得展示 `answer`、`follow_up`、`repeat_answer`、`select_coverage`、`generate_report` 等继续模拟或报告生成类动作——即使 `CliViewModel.allowed_actions` 中意外携带了这些值，渲染器也必须以 `blocking_issue` 优先原则拒绝渲染它们（防御性渲染）。[Source: prd-rewritten-v2.1.md#FR-8, 198行][Source: epics_v2-1.md#EPIC 7 Acceptance Criteria, 206行][Source: mvp_execution_design.md#3.2 关键流程状态规则, 574行]
10. **`pending_report` 状态**：给定 `lifecycle_state=pending_report`、`blocking_issue=null` 的 `CliViewModel`，`/menu` 渲染必须**只**展示"查看历史（`view_history`）""生成报告（`generate_report`）""退出（`exit`）"三项，不得展示继续模拟类动作（`answer`/`follow_up`/`repeat_answer`/`select_coverage`）。[Source: prd-rewritten-v2.1.md#FR-8, 199行]
11. **`completed` 状态**：给定 `lifecycle_state=completed` 的 `CliViewModel`，`/menu` 渲染必须**只**展示"查看报告（`view_report`）""沉淀故事（`deposit_story`）""查看故事库（`view_story_library`）""退出（`exit`）"四项。[Source: prd-rewritten-v2.1.md#FR-8, 200行]
12. **活跃模拟期间不得打开其他历史模拟写入当前会话**：渲染器展示"继续进行中的历史模拟"或"查看历史"选项时，若当前已存在活跃会话（`lifecycle_state` 非 null），CLI 层不得提供任何会把用户带入"直接切换并写入当前活跃会话"的渲染路径；该约束在渲染层面体现为：渲染器不得为 `view_history` 动作生成暗示"可直接续写当前会话事实"的文案。[Source: prd-rewritten-v2.1.md#FR-8, 201行]
13. **禁止字段防御性渲染**：若 fake Runtime 返回的 `CliViewModel` 中意外出现 `event_type`、`state_change`、`DomainEvent`、`hidden_chain_of_thought` 或完整简历/回答/故事卡片正文，渲染器必须拒绝渲染并抛出/记录明确错误，不得静默渲染这些禁止内容。[Source: mvp_execution_design.md#2.7 CliViewModel schema 禁止字段, 534-536行]
14. **`message` 渲染**：渲染器必须能渲染 `CliViewModel.message` 字段承载的错误、阻塞或只读提示文案，且不得对其做二次加工（直接展示 Runtime 提供的文案）。[Source: mvp_execution_design.md#2.7 字段约束表, 530行]

### fake Runtime 与集成冒烟测试

15. **fake Runtime 覆盖 FR-8 五种状态**：`fake_runtime.py` 必须为"无活跃模拟""`in_progress`""`blocking_issue=fact_conflict`""`pending_report`""`completed`"五种状态各提供至少一个结构完整、通过 Story 0-8 `contracts/cli_view_model.schema.json` 校验的固定 `CliViewModel` 样例，建议直接复用/对齐 Story 0-8 产出的 fixtures（`success_full.json`、`success_fact_conflict_narrowed.json` 等），不重复造轮子。[Source: execution_graph.md#MOCK STRATEGY MAP, 196行 L6 CLI full fake][Source: 0-8-cli-view-model-schema.md#fake/stub/real runtime 策略, 185-188行]
16. **CLI smoke test（冒烟测试）**：用 fake Runtime，CLI 必须能完成"创建会话 -> 回答一题 -> 查看阻塞菜单（`blocking_issue=fact_conflict`）-> 请求报告"的端到端命令行交互冒烟测试，每一步都验证：(a) parser 产出的 `RawCommand` 结构合法；(b) fake Runtime 返回对应固定 `CliViewModel`；(c) renderer 渲染结果符合该状态下 FR-8 的展示规则。[Source: epics_v2-1.md#EPIC 7 Acceptance Criteria, 210行]
17. **CLI 不得直接访问 EventStore / 不得直接调用 `WorkspaceStore.append_event`**：本 Story 的 `parser.py`、`renderer.py`、`fake_runtime.py`、以及用于冒烟测试串联的临时 session loop 代码，均不得 `import` `superinterviewer/storage/` 下任何模块，也不得出现对 `append_event`、`rebuild_state` 等 Memory/Store 层函数的直接调用；CLI 唯一允许调用的"运行时入口"在本 Story 中是 `fake_runtime.py` 暴露的 `handle_raw_command` 同名接口（伪造实现）。[Source: execution_graph.md#FORBIDDEN DEPENDENCIES, 157行 CLI cannot access EventStore directly][Source: mvp_execution_design.md#3.3 禁止依赖, 619行 cli/ 不得直接调用 WorkspaceStore.append_event]
18. **启动恢复只读快照**：若本 Story 涉及"CLI 启动时展示当前会话状态摘要"的展示逻辑，该摘要必须完全来自 fake Runtime 返回的 `CliViewModel`（模拟 Runtime 暴露的只读快照），不得让 CLI 自行读取或解析 `state.json`/`events.jsonl` 文件。[Source: execution_graph.md#FORBIDDEN DEPENDENCIES, 157行][Source: epics_v2-1.md#EPIC 7 Dependencies, 202行]

## Tasks / Subtasks（任务/子任务）

- [x] Task 1：搭建 `fake_runtime.py`（AC: 15, 16, 17）
  - [x] 1.1 定义与真实 `SuperInterviewerRuntime.handle_raw_command(raw: RawCommand) -> CliViewModel` 完全一致的函数签名，便于 7-2 无痛替换
  - [x] 1.2 为 FR-8 五种状态各构造一个固定 `CliViewModel` 返回值（复用/对齐 0-8 fixtures）
  - [x] 1.3 实现一个最小的"命令 -> 固定返回值"映射表，使冒烟测试中的 4 步操作（创建会话/回答/查看阻塞菜单/请求报告）依次返回对应状态的 `CliViewModel`
- [x] Task 2：实现 `parser.py`（AC: 1-6）
  - [x] 2.1 实现 7 类意图的输入识别与 `RawCommand` 构造（严格复用 Story 0-1 定义的字段名与枚举 token，不重新定义）
  - [x] 2.2 实现输入校验与拒绝路径（非法输入返回明确错误）
  - [x] 2.3 实现多行回答的原文搬运（不做内容处理）
- [x] Task 3：实现 `renderer.py`（AC: 7-14）
  - [x] 3.1 实现 `/menu` 状态感知渲染：五种状态分别渲染（无活跃模拟/in_progress/fact_conflict/pending_report/completed）
  - [x] 3.2 实现防御性渲染：`blocking_issue=fact_conflict` 时即使 `allowed_actions` 异常也强制收窄展示集合
  - [x] 3.3 实现禁止字段检测与拒绝渲染
  - [x] 3.4 实现 `message`、`current_question`、`feedback_summary`、`report_path`、`story_deposit_summary` 等字段的渲染
- [x] Task 4：搭建冒烟测试用最小 session loop 骨架（AC: 16, 17, 18）
  - [x] 4.1 仅用于本 Story 内部驱动 parser -> fake_runtime -> renderer 三段串联，不实现真实交互循环（真实交互循环是 7-2 的范围）
  - [x] 4.2 明确标注该骨架为"临时冒烟测试驱动代码，7-2 将替换其内部 Runtime 调用为真实实现，不替换 parser/renderer"
- [x] Task 5：编写单元测试（AC: 全部）
  - [x] 5.1 覆盖 parser 的 7 类意图解析与非法输入拒绝
  - [x] 5.2 覆盖 renderer 的 5 种 `/menu` 状态渲染
  - [x] 5.3 覆盖 `/done`、多行回答、`/exit` 分别只产生对应 `RawCommand` 且不触发任何写操作
  - [x] 5.4 覆盖禁止字段防御性拒绝渲染
  - [x] 5.5 编写端到端冒烟测试（创建会话->回答一题->查看阻塞菜单->请求报告）

## Dev Notes（开发说明）

### 实现边界

- 控制边界：**ORCHESTRATION（编排）输入边界**。本 Story 属于 `cli/` 模块，只负责"采集命令、展示状态感知菜单、提交 `RawCommand`"，**不直接读写会话状态**。[Source: final-architecture-v1.md#1.1 架构模块边界, 43行 cli/ 行]
- CLI 只拥有 ORCHESTRATION 输入边界的最外层职责：不拥有 state write（状态写入）、flow decision（流程决策）、Agent execution（智能体执行）或 Tool access（工具访问）。[Source: epics_v2-1.md#EPIC 7 Control Boundary, 204行][Source: execution_graph.md#L6 CLI Layer, 80行]
- `parser.py` 只做"用户输入 -> `RawCommand`"的格式转换；`renderer.py` 只做"`CliViewModel` -> 终端展示文本"的格式转换。两者都是纯粹的边界转换代码，不得包含任何业务判断（例如"这个命令现在能不能执行"——那是 `StateGuard` 的职责，不是 CLI 的职责）。

### 契约不变量（必须遵守）

- **FA-INV-01**：Runtime 是唯一 CONTROL_PLANE（控制面）——CLI 不得自行决定任何流程走向，只能提交 `RawCommand` 并等待 Runtime（或本 Story 中的 fake Runtime）返回 `CliViewModel`。
- **FA-INV-02**：Runtime 是唯一 STATE OWNER（状态所有者）——parser 产出的 `RawCommand` 绝不能携带状态写入字段；renderer 也绝不能"顺手"帮用户做出等价于写状态的判断（例如自行判断"这个动作现在允许"而不是完全依赖 `CliViewModel.allowed_actions`）。
- **FA-INV-03**：Runtime 是唯一 FLOW OWNER（流程所有者）——`/done`、`/exit` 等命令在 CLI 层只是意图标签，具体能否推进流程完全由 Runtime 的 `StateGuard` 决定。
[Source: final-architecture-v1.md#5 最终不变量, 251-253行]

### 可修改/新增的文件位置

- `superinterviewer/cli/parser.py`（新增）——`RawCommand` 解析器。
- `superinterviewer/cli/renderer.py`（新增）——`CliViewModel` 渲染器。
- `superinterviewer/cli/fake_runtime.py`（新增）——fake Runtime，函数签名与 `SuperInterviewerRuntime.handle_raw_command` 完全一致，明确标注"临时 fake，供 7-1 单元测试与冒烟测试使用；7-2 集成真实 Runtime 后，本文件继续保留用于 CLI 层单元测试隔离，不删除"。
- `superinterviewer/cli/session_loop.py`（新增，仅搭建冒烟测试驱动骨架）——本 Story 中只用于把 parser/fake_runtime/renderer 串成一条可测试的调用链；真实的"持续读取用户输入的交互循环"属于 Story 7-2 范围，本 Story 只需保证这个骨架的接口形状（输入一条命令字符串 -> 输出渲染文本）足够稳定，让 7-2 替换内部 Runtime 依赖时不需要改动 parser/renderer 调用方式。
- 不得创建或修改 `superinterviewer/runtime/`、`superinterviewer/storage/`、`superinterviewer/agents/`、`superinterviewer/tools/`、`superinterviewer/skills/`、`superinterviewer/context/` 下任何文件。
- 依赖 `superinterviewer/contracts/` 下 Story 0-1（`RawCommand`/`SessionCommand`/`SourceRef` 等通用类型）与 Story 0-8（`CliViewModel` schema 与 fixtures）已产出或将产出的定义，只 `import` 复用，不重新定义字段名或枚举 token。

### 不得越过的控制边界

本 Story **绝不能**：

- 直接调用 `WorkspaceStore.append_event`，或以任何形式绕过 Runtime 直接读写 `events.jsonl`/`state.json`。[Source: mvp_execution_design.md#3.3 禁止依赖, 619行][Source: execution_graph.md#FORBIDDEN DEPENDENCIES, 157行]
- 直接调用 Agent 或 Tool（例如为了"提前展示点评"而自行拼装内容）。[Source: epics_v2-1.md#EPIC 7 Scope.out, 199行]
- 让 `parser.py`/`renderer.py` 承担任何流程决策（例如自行判断"当前是否处于 `fact_conflict`"而不是完全信任 `CliViewModel` 传入的字段值）——渲染层的"防御性拒绝"（AC9、AC13）不等于流程决策，仅是对不合法/危险输出的保护性拒绝，不得据此推导出新的状态或动作。
- 启动恢复时读取 `state.json`/`events.jsonl` 原始文件——只能读取（fake 或真实）Runtime 暴露的只读快照摘要，即本 Story 中 fake Runtime 返回的 `CliViewModel`。[Source: execution_graph.md#FORBIDDEN DEPENDENCIES, 157行]
- 让 `agents/`、`tools/`、`storage/`、`runtime/` 反向 import `cli/` 下任何模块（依赖方向必须是 `cli -> runtime -> agents`，不可逆）。[Source: mvp_execution_design.md#3.3 依赖方向, 604-611行]

### 依赖前置

- 依赖 Story 0-1（`RawCommand`）：`RawCommand` 的字段名、`intent` 7 类枚举 token 必须直接复用 0-1 的定义，不重新定义。若 0-1 尚未落地为可 import 的代码，本 Story 可先按 0-1 Story 文件 Dev Notes 中给出的字段与枚举命名内嵌使用，并标注 `# TODO: 0-1 落地后核对一致性`。[Source: 0-1-common-types-and-command-contracts.md#AC13 命名产出的可追溯声明, 25行]
- 依赖 Story 0-8（`CliViewModel`）：`CliViewModel` 的字段名、13 个 `allowed_actions.action` 枚举值、禁止字段全集必须直接复用 0-8 的定义与 fixtures。若 0-8 尚未落地为可 import 的代码，本 Story 可先内嵌使用其 schema 定义与 fixtures 内容，并标注同样的 TODO。
- **无硬性阻塞**：本 Story 不依赖任何尚在开发中的 Runtime/EventStore/Agent 实现，可与它们完全并行开发（`execution_graph.md` P3 并行簇）。[Source: execution_graph.md#Parallel Candidates, 223行]
- 下游消费方（不在本 Story 范围内）：Story 7-2 将把本 Story 产出的 `parser.py`/`renderer.py` 原样复用，只替换 `session_loop.py` 内部对 `fake_runtime.py` 的调用为对真实 `SuperInterviewerRuntime.handle_raw_command` 的调用。

### fake/stub/real runtime 策略

- 本 Story 严格遵循 `execution_graph.md` MOCK STRATEGY MAP 中 **L6 CLI 层策略：full fake（全假实现）**——"用 fake Runtime 返回固定 `CliViewModel`，先验证 parser 和 renderer"。[Source: execution_graph.md#MOCK STRATEGY MAP, 196行]
- `fake_runtime.py` 中的 `handle_raw_command` 实现是纯查表/固定返回，不做任何真实的命令路由、状态判定或事件提交逻辑——它只是一个"契约形状正确、内容固定"的替身。
- 本 Story **不得**尝试实现任何真实 Runtime 逻辑片段（哪怕是简化版的 `StateGuard` 判定）——这会导致 CLI 层与真实 Runtime（Story 1-1~1-5）出现两套并行且可能冲突的判定逻辑，违反 FA-INV-01/02/03。

### 测试方式

- 使用标准库 `unittest`。
- 单元测试重点：
  1. parser 对 7 类命令意图的解析（AC1、AC4、AC5）。
  2. parser 对非法输入的拒绝（AC6）。
  3. renderer 对 FR-8 五种 `/menu` 状态的渲染断言（AC7-AC11）——逐一构造 5 个固定 `CliViewModel` 输入，断言渲染输出包含且仅包含该状态规定的动作项文案。
  4. `/done` 只生成结束意图 `RawCommand`，不触发任何文件写入（可通过 mock 文件系统或断言测试期间工作目录无新文件产生来验证）（AC4）。
  5. 多行回答提交只生成携带原文的 `RawCommand`，不做内容处理（AC3）。
  6. `/exit` 不修改状态（同样通过断言无文件写入 + 渲染内容只读性验证）（AC5）。
  7. 禁止字段防御性拒绝渲染（AC13）。
  8. 端到端冒烟测试：创建会话 -> 回答一题 -> 查看阻塞菜单 -> 请求报告（AC16）。

### Project Structure Notes（项目结构说明）

```text
superinterviewer/
  cli/
    parser.py          <- 本 Story 产出：RawCommand 解析器
    renderer.py         <- 本 Story 产出：CliViewModel 渲染器
    fake_runtime.py      <- 本 Story 产出：fake Runtime（7-2 保留用于单元测试隔离）
    session_loop.py       <- 本 Story 产出临时骨架；7-2 替换其内部 Runtime 依赖
  runtime/                <- 不属于本 Story，只读契约不读实现
  storage/                 <- 不属于本 Story，禁止直接依赖
  contracts/                <- 依赖：0-1（RawCommand）、0-8（CliViewModel）
```

依赖方向遵循 `mvp_execution_design.md` 第 604-611 行：`cli -> runtime -> agents`——本 Story 位于依赖链最外层，只依赖 `contracts/`（通过契约定义）与（本 Story 内的）fake Runtime，不依赖任何实现层模块。

### References（来源引用）

- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md#1.1 架构模块边界表（cli/ 行）, 39-49行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md#5 最终不变量 FA-INV-01~03, 247-260行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#1.1 Runtime API（handle_raw_command 签名与职责表）, 44-80行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#2.7 CliViewModel schema（完整 JSON 示例、字段约束表、禁止字段）, 429-536行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#3.1 CLI→Runtime→Agent→Reviewer→Commit 主流程（Step 1 CLI Shell、Step 11 CLI Renderer）, 538-554行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#3.2 关键流程状态规则（fact_conflict 收窄 next_actions 场景）, 566-599行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#3.3 依赖方向与禁止依赖（cli/ 不得直接调用 WorkspaceStore.append_event）, 600-621行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#1.7 CliViewModel schema, 207-331行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#2.1 RawCommand->SessionCommand mapping（含最低映射规则表）, 335-353行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md#EPIC 7 CLI Interface Layer 完整定义（Scope/Dependencies/Control Boundary/Acceptance Criteria）, 192-217行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#L6 — CLI Layer 节点表, 78-86行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#DEPENDENCY DAG（L6.C1/L6.C2/L6.C3 依赖）, 88-148行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#FORBIDDEN DEPENDENCIES（CLI cannot access EventStore directly）, 150-159行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#MOCK STRATEGY MAP（L6 CLI full fake）, 186-197行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#STORY EXECUTION ORDER（Story 9 行）, 198-215行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#Parallel Candidates（P3 Tool and CLI shell）, 217-224行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#Blocked Nodes（L6 session interaction loop 行）, 226-235行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#Critical Path, 237-241行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/prd-rewritten-v2.1.md#FR-6 一次只推进一个问题, 170-177行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/prd-rewritten-v2.1.md#FR-7 接收用户回答, 179-189行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/prd-rewritten-v2.1.md#FR-8 提供状态感知菜单（五种状态展示规则）, 191-201行]
- [Source: _bmad-output/implementation-artifacts/stories/0-1-common-types-and-command-contracts.md#RawCommand/SessionCommand 字段与枚举命名]
- [Source: _bmad-output/implementation-artifacts/stories/0-8-cli-view-model-schema.md#CliViewModel schema、13 个 allowed_actions 枚举、禁止字段全集、fixtures 策略]
- [Source: _bmad-output/implementation-artifacts/stories/1-2-command-router.md#command_role 7 类命名（RawCommand.intent 映射目标，供 parser 对齐语义）]

说明：本 Story 依赖的 `RawCommand`/`SessionCommand` 命名首见于 Story 0-1、1-2；`CliViewModel` 结构首见于 Story 0-8。本 Story 不重新定义任何字段名或枚举 token，只负责实现"用户输入 -> RawCommand"与"CliViewModel -> 终端展示"两个方向的转换代码，以及供本方向独立测试用的 fake Runtime。

## Dev Agent Record（开发代理记录）

### Agent Model Used

GPT-5 Codex

### Conditional Preflight Triage

- Preflight Verdict：`CONDITIONAL_GO`
- P0：无
- P1：无
- P2 / ProductDecision：
  - `PHASE-ISSUE-007`：`IN_SCOPE_FOR_DEV`。来源为 phase issue ledger，归属 `7-1-cli-shell-fake-runtime`；修复范围落在 `renderer.py`、`fake_runtime.py`、`tests/test_cli_shell_fake_runtime.py` 和本 Story Dev Agent Record。处理方式：实现 `blocking_issue=fact_conflict` 菜单强制收窄，并记录冲突态一屏样张。
  - `PHASE-ISSUE-019`：`IN_SCOPE_FOR_DEV`。来源为 phase issue ledger，归属 `7-1-cli-shell-fake-runtime`；修复范围落在 `fake_runtime.py`、`renderer.py`、`tests/test_cli_shell_fake_runtime.py` 和本 Story Dev Agent Record。处理方式：fake Runtime 产出五种 FR-8 状态固定 `CliViewModel` 样例，测试验证 `allowed_actions[].reason`、`source_refs.summary`、`card_paths`、`message` 可观察渲染路径。
- Story Issue IDs：`PHASE-ISSUE-007`、`PHASE-ISSUE-019`
- 非本 Story 门禁：`PHASE-ISSUE-001` 为 `PROCESS-GATE-ALL` done-registration 证据标准门禁，本次仅记录为后续 `DEFERRED_NON_BLOCKING`，不修改台账。

### Preflight Closure Task Evidence

- `PHASE-ISSUE-007` 冲突态样张：

```text
SuperInterviewer CLI
消息: 存在事实冲突，已暂停继续模拟和报告生成。
- 处理冲突: 先处理冲突后才能继续模拟
- 查看证据: 存在事实冲突，需要先核对证据
- 结束模拟: 允许用户退出当前受阻流程
```

- `PHASE-ISSUE-019` 一屏样张证据：`sample_view_model("no_active" | "in_progress" | "fact_conflict" | "pending_report" | "completed")` 全部通过 `validate_cli_view_model`，`render_menu` 覆盖五种状态的允许动作和禁止动作断言。
- 建议台账状态变更：
  - `PHASE-ISSUE-007`: `OPEN -> RESOLVED_PENDING_REVIEW`
  - `PHASE-ISSUE-019`: `OPEN -> RESOLVED_PENDING_REVIEW`
  - `PHASE-ISSUE-001`: 保持 `OPEN`，后续 done-registration 继续逐 Story 检查

### Debug Log References

- Red：`python -m unittest tests.test_cli_shell_fake_runtime -q` 初次失败，原因为 `ModuleNotFoundError: No module named 'superinterviewer.cli'`，确认测试先于实现。
- Focused：`python -m unittest tests.test_cli_shell_fake_runtime -q`，14 tests OK。
- Adjacent regression：`python -m unittest tests.test_cli_shell_fake_runtime tests.test_cli_view_model_contract tests.test_command_router -q`，29 tests OK。
- Full regression：`python -m unittest discover -s tests -p "test_*.py" -q`，212 tests OK。
- Contract validation：`python -m superinterviewer.contracts.validate`，`ok=true`。
- Code quality：`python C:\Users\Administrator\.codex\plugins\cache\sisyphuslabs\omo\4.12.1\skills\programming\scripts\python\check-no-excuse-rules.py superinterviewer\cli\parser.py superinterviewer\cli\fake_runtime.py superinterviewer\cli\renderer.py superinterviewer\cli\session_loop.py tests\test_cli_shell_fake_runtime.py`，no violations。
- LSP：`mcp__lsp.diagnostics` on `superinterviewer\cli` and `tests\test_cli_shell_fake_runtime.py`，No diagnostics found。
- Diff hygiene：`git diff --check` only reported existing CRLF normalization warnings, no substantive whitespace defect.
- Pure LOC：`parser.py` 95、`fake_runtime.py` 138、`renderer.py` 180、`session_loop.py` 11、`tests/test_cli_shell_fake_runtime.py` 156，全部低于 200。

### Completion Notes List

- `parser.py` 实现 7 类 RawCommand intent：`create_session`、`submit_answer`、`menu`、`done`、`exit`、`resolve_conflict`、`generate_report`；多行回答原文搬运，不清洗、不评分、不落盘；未知输入抛出 `ParseError`。
- `fake_runtime.py` 保持 `handle_raw_command(raw: RawCommand) -> CliViewModel` 形状，使用 full fake 查表策略，不 import `runtime/`、`storage/`、`agents/`、`tools/`、`skills/` 或 `context/`。
- `renderer.py` 实现 FR-8 五种菜单状态；`fact_conflict` 强制只渲染 `handle_conflict`、`view_evidence`、`end_session`；递归拒绝 `event_type`、`state_change`、`DomainEvent`、`hidden_chain_of_thought` 等禁止字段。
- `session_loop.py` 仅提供 7-1 冒烟测试驱动：单条输入 -> parser -> fake Runtime -> renderer；真实交互循环仍留给 7-2。
- 后写自检：文件职责可一词命名（parser/fake runtime/renderer/smoke driver/tests）；未新增依赖；无 `Any`、`cast`、`type: ignore`；动态 JSON `match` 已用 `# noqa: MATCH_OK` 标注边界；测试覆盖会在回退实现时失败。
- 状态登记：2026-07-06 15:23 依据 `_bmad-output/implementation-artifacts/audits/code-review/7-1-cli-shell-fake-runtime-review-20260706-1506.md` 的 `Verdict：PASS`、`Done Eligibility：YES`、`Allowed Status Transition：review -> done` 完成 `review -> done`；当前 Story 代码提交为 `8f507df story(7-1-cli-shell-fake-runtime): implement reviewed changes`；P2-1/P2-2 已在登记阶段处理，P2-3/P2-4 保留 `fix-before-integration`，P2-5/P2-6/P2-7 保留 `defer`。

### File List

- `superinterviewer/cli/parser.py`
- `superinterviewer/cli/fake_runtime.py`
- `superinterviewer/cli/renderer.py`
- `superinterviewer/cli/session_loop.py`
- `tests/test_cli_shell_fake_runtime.py`
- `_bmad-output/implementation-artifacts/stories/7-1-cli-shell-fake-runtime.md`
- `_bmad-output/implementation-artifacts/sprint-status.yaml`
