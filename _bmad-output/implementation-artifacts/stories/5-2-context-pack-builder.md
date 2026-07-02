# Story 5-2: ContextPackBuilder 最小上下文构建

Status: ready-for-dev

## Story

作为 Runtime（运行时）在把任务分派给 Agent 之前的上下文准备实现方，
我想要提供一个 `ContextPackBuilder`，把 `ContextPlan` 和 `MemoryReadAdapter` 产出的 `MemorySlice` 组装成按任务类型最小化的 `ContextPack`，
以便每一类 Agent（出题、评分、冲突检测、报告生成、故事沉淀）只拿到它完成当前任务所必需的事实片段和 source_refs，绝不会被动或主动地接触到与当前任务无关的完整记忆库。

## Acceptance Criteria（验收标准）

1. **出题任务最小上下文**：给定 `task_type="question"` 的 `ContextPlan`，构建出的 `ContextPack` 只包含当前简历（resume）、当前岗位（job）、当前考点（coverage item）所需片段，不包含故事库（story_library）内容，也不包含其他考点的完整历史问答。
2. **评分任务最小上下文**：给定 `task_type="feedback"` 的 `ContextPlan`，构建出的 `ContextPack` 包含当前题目（question）、当前回答（answer）、对应考点（coverage）和支持证据化点评所需的 `source_refs`；不包含未相关的其他题目内容。
3. **冲突检测任务最小上下文**：给定 `task_type="conflict"` 的 `ContextPlan`，构建出的 `ContextPack` 可以包含当前会话事实、简历、岗位和相关故事片段，但这些片段必须都是**片段化**（fragmented，即带明确 span/摘要而非整份原文）且都带 `source_refs`；不允许整份简历原文或整个故事库不加筛选地塞入。
4. **报告生成任务最小上下文**：给定 `task_type="report"` 的 `ContextPlan`，构建出的 `ContextPack` 包含已完成或待报告会话的事实、反馈、冲突状态、样本不足标记；且**只允许**在会话 `lifecycle_state="pending_report"` 且 `blocking_issue=null` 时成功构建——否则 `build()` 必须拒绝并抛出明确异常（不静默返回一个"看起来正常"的 ContextPack）。
5. **故事沉淀任务最小上下文**：给定 `task_type="story_card"` 的 `ContextPlan`，构建出的 `ContextPack` 包含完成会话或报告候选、来源会话 ID、题号、冲突状态；且明确标记后续自动生成的故事卡片默认应为 `unreviewed`（该标记信息作为上下文的一部分传递给 Agent，供其在草稿中体现，但 `ContextPackBuilder` 本身不生成故事卡片内容）。
6. **不主动读取完整故事库**：对任意 `task_type`，若 `ContextPlan.scope` 未显式要求故事库片段，`ContextPackBuilder` 不得主动调用 `MemoryReadAdapter` 去读取或在 `ContextPack` 中塞入故事库全文/全量索引。
7. **禁止流程字段**：任一 `task_type` 构建出的 `ContextPack` 都不包含 `next_action`、`transition`、`state_change` 字段或等价语义字段。
8. **来源可追溯**：`ContextPack` 中每个事实片段都可以通过其 `source_refs` 回溯到具体的来源文件、事件 ID 或故事卡片 ID（直接复用 `MemorySlice.source_refs`，不得丢失或替换为不可追溯的摘要）。
9. **未知 task_type 拒绝**：给定一个不在已定义任务类型集合（`question`/`feedback`/`conflict`/`report`/`story_card`，对齐 contraction.md 表中的 5 类任务；可能另有 `coverage_plan`/`next_actions` 等，需按上游 `AgentTask.output_type` 枚举核实）之内的 `task_type`，`build()` 拒绝并抛出明确异常。
10. **构建结果确定性**：给定相同的 `ContextPlan` 和相同的底层事件流（即相同的 `MemorySlice`），多次调用 `build()` 产生语义相等的 `ContextPack`（字段值一致，不要求字典键顺序一致）。
11. **不做二次记忆读取旁路**：`ContextPackBuilder.build(plan, memory)` 的 `memory: MemorySlice` 参数是唯一的事实输入来源；`build()` 内部不应该另行直接实例化或调用 `WorkspaceStore`/`SessionStore` 去获取本次调用参数之外的额外事实（如果需要更多事实，应该是上游 Runtime 构建更完整的 `MemorySlice` 传入，而不是 `ContextPackBuilder` 自己去越权多读）。

## Tasks / Subtasks

- [ ] Task 1：定义 `ContextPack` 结构（AC: 全部）
  - [ ] 1.1 若上游契约 Story 已产出 `ContextPack` 数据结构定义，复用；否则按 contraction.md 第 2.4 节（379-399 行）定义最小字段集（至少含 `task_type`、`facts`、`source_refs`、`scope_summary`）
  - [ ] 1.2 确保结构中不存在 `next_action`/`transition`/`state_change` 字段位
- [ ] Task 2：实现按 task_type 分派的最小化规则（AC: 1,2,3,4,5,6,9）
  - [ ] 2.1 `question`：从 `MemorySlice` 中筛选 resume/job/coverage 相关 facts，过滤掉 story_card 类型的 facts（除非 plan 显式要求）
  - [ ] 2.2 `feedback`：筛选 question/answer/coverage 相关 facts，附带证据化所需 source_refs
  - [ ] 2.3 `conflict`：筛选 session/resume/job/story 相关 facts，强制要求每条都已片段化（有 span/summary），拒绝掉未片段化的整份原文引用
  - [ ] 2.4 `report`：先检查 `MemorySlice`（或其中携带的 state 摘要）里的 `lifecycle_state`/`blocking_issue`，不满足 `pending_report` + `blocking_issue=null` 时直接拒绝；满足时组装反馈、冲突状态、样本不足标记
  - [ ] 2.5 `story_card`：筛选完成会话/报告候选相关 facts，附加 `default_review_status="unreviewed"` 标记字段（作为上下文提示，不是执行动作）
  - [ ] 2.6 未知 `task_type` -> 抛出明确异常
- [ ] Task 3：实现禁用字段防御性校验（AC: 7,11）
  - [ ] 3.1 构建完成后对输出结构做递归键扫描，断言不含禁用字段（生产代码内建的契约兜底，测试中也要独立验证）
  - [ ] 3.2 确认 `build()` 方法签名内不 import 或调用任何 `storage/` 模块——只依赖传入的 `memory: MemorySlice` 参数
- [ ] Task 4：暴露 `ContextPackBuilder` 类（AC: 全部）
  - [ ] 4.1 实现 `ContextPackBuilder.build(plan: ContextPlan, memory: MemorySlice) -> ContextPack`
  - [ ] 4.2 方法为纯函数（无 IO 副作用，输入决定输出）
- [ ] Task 5：编写单元测试（AC: 全部）
  - [ ] 5.1 使用固定工作区 fixture 生成 `MemorySlice`（可复用 5-1 测试中已验证的 `MemoryReadAdapter.read_for_context` 输出，或直接手写 fake `MemorySlice`）
  - [ ] 5.2 针对 5 种 `task_type` 分别构造 fake `ContextPlan` + fake/real `MemorySlice`，覆盖 AC1-AC5 各自的最小上下文断言
  - [ ] 5.3 覆盖 AC6-AC11 的边界/异常场景

## Dev Notes（开发说明）

### 实现边界（Control Boundary）

- 本 Story 属于 **MEMORY_LAYER（记忆层）**。`ContextPackBuilder` 是 Memory 侧对外呈现的"最后一道最小化闸门"——它决定 Agent 到底能看到什么，绝不决定 Agent 看到之后该做什么。
- `ContextPackBuilder.build` 是纯函数：`plan` + `memory` 决定 `context_pack`，不允许有隐藏的额外数据源。
- 不实现 Agent 本身（EPIC 3 范围）、不实现 `ContextPlan` 的生成逻辑（Runtime/EPIC 1 范围）——本 Story 只消费两者、产出 `ContextPack`。

### 按任务类型的最小上下文范围（核心设计参考，来自 contraction.md 第 2.4 节 383-390 行）

| 任务类型（task_type） | 必需上下文（Required Context） | 约束（Constraint） |
| --- | --- | --- |
| `question`（出题任务） | 当前简历、岗位、考点所需片段 | 不主动读取完整故事库 |
| `feedback`（评分任务） | 题目、回答、考点、必要来源引用 | 必须能支持证据化点评 |
| `conflict`（冲突检测） | 当前会话、简历、岗位、相关故事片段 | 必须片段化并带 source_refs |
| `report`（报告生成） | 已完成或待报告会话事实、反馈、冲突状态、样本不足标记 | 只允许在 `pending_report` 且 `blocking_issue=null` |
| `story_card`（故事沉淀） | 完成会话或报告候选、来源会话、题号、冲突状态 | 自动故事卡片默认 `unreviewed` |

通用规则（contraction.md 391-398 行）：最小上下文（按任务最小化模型输入）、可追溯（每个事实片段必须有 source_refs）、无流程动作（不得包含 next_action/transition/state_change）、无自由检索（Agent 不得自由读取完整工作区）。

### 契约不变量

- **FA-INV-06**：Memory Layer 只拥有 MEMORY，不拥有 FLOW。
- **FA-INV-09**：`events.jsonl` 是事实源，`state.json` 是可重建快照（本 Story 不直接接触这两者，只消费 5-1 已经从它们派生出的 `MemorySlice`）。
- **"Memory cannot control flow"**：`ContextPack` 不得包含 `next_action`、`transition`、`state_change`。
- **"Agent cannot depend on Runtime implementation" / "无自由检索"**：`ContextPackBuilder` 存在的核心目的就是防止 Agent 绕过它直接访问 `MemoryReadAdapter` 或存储层；本 Story 实现的正是这道"防止自由读取完整故事库"的闸门（EPIC 5 AC 148 行）。

### 可修改/新增的文件位置

- 建议新增：`superinterviewer/context/context_pack_builder.py`（`ContextPackBuilder` 类实现）
- 依赖 `superinterviewer/context/memory_read_adapter.py`（5-1 产物）产出的 `MemorySlice` 结构，但 `build()` 方法本身不应 import 或实例化 `MemoryReadAdapter`——它只接收已经构建好的 `memory: MemorySlice` 参数（对齐签名 `build(plan: ContextPlan, memory: MemorySlice) -> ContextPack`，调用方 Runtime 负责先调用 `MemoryReadAdapter.read_for_context` 再传给 `ContextPackBuilder.build`）。
- 若上游契约 Story 已产出 `ContextPack`/`ContextPlan` 正式定义，复用其字段名。

### 不得越过的控制边界

- 不得实现任何 flow decision 逻辑，不得返回 `next_action`/`transition`/`state_change`。
- 不得在 `build()` 内部直接 import `storage/` 或再次调用 `MemoryReadAdapter` 去获取参数之外的事实（AC11）——所有事实必须来自传入的 `memory` 参数。
- 不得让 `agents/` 直接绕过 `ContextPackBuilder` 去调用 `MemoryReadAdapter`——这是架构层面的约束（本 Story 无法在代码层面强制 `agents/` 的行为，但应确保 `ContextPackBuilder` 提供的接口足够完整，使得 Runtime 没有理由绕过它直接把 `MemorySlice` 传给 Agent）。
- 不得实现报告生成、故事卡片生成本身的业务逻辑（那是 Agent 的职责，EPIC 3）；`report`/`story_card` 分支只做上下文筛选和前置状态校验，不生成报告或故事卡片正文。

### 依赖前置（严格顺序链）

- 依赖 **5-1-memory-read-adapter** 的 `MemoryReadAdapter.read_for_context(plan: ContextPlan) -> MemorySlice` 方法——本 Story 的 `build()` 方法的 `memory` 参数类型即该方法的返回类型；必须确认 5-1 产出的 `MemorySlice` 字段（`facts`、`source_refs`、`summaries`、`replay_data`、`privacy_class`）已经稳定，再开始实现 `ContextPackBuilder` 的筛选逻辑。
- 间接依赖 **2-1**/**2-2**（通过 5-1 的 `MemorySlice` 已经封装了对事件流和状态快照的读取，本 Story 不需要再直接接触 `events.jsonl`/`state.json`）。
- 若 5-1 尚未落地为可导入模块，本 Story 无法开始编码；Dev Agent 应先确认 `MemoryReadAdapter` 存在且 `MemorySlice` 字段签名匹配。

### fake/stub/real 策略

- 本 Story **不需要 real Runtime**。`ContextPackBuilder.build` 本身是要实现的真实（real）纯函数逻辑。
- 测试中可以使用**固定工作区 fixture**（同 5-1，通过临时目录 + 真实 `append_event` 写入事件，再经真实 `MemoryReadAdapter.read_for_context` 得到真实 `MemorySlice`），用于端到端验证；也可以直接**手写 fake `MemorySlice`**（简单 dict/dataclass 字面量）来快速覆盖各 task_type 的边界场景，两种方式都允许，混合使用以兼顾集成真实性和测试速度。
- 使用 **fake `ContextPlan`**：不需要真实 Runtime 生成，直接手写 dict 或 dataclass 实例，为每个 `task_type` 构造对应 scope。
- 不需要 fake Agent——`ContextPackBuilder` 的消费方是 EPIC 3 的 Agent，与本 Story 无关，本 Story 只需验证 `ContextPack` 输出结构本身。

### 测试方式

- 使用标准库 `unittest`。
- 关键测试模式：
  1. 针对 5 种 `task_type`（`question`/`feedback`/`conflict`/`report`/`story_card`）各构造一个最小 `ContextPlan` + 对应 `MemorySlice`（真实或 fake），调用 `build()`，断言输出只包含该任务类型表格中列出的必需上下文，不包含无关内容（例如 `question` 任务的输出中不应出现 story_card 类型的 facts）。
  2. `report` 任务前置状态校验：构造 `lifecycle_state != "pending_report"` 或 `blocking_issue != null` 的 `MemorySlice`/state 摘要，断言 `build()` 拒绝并抛异常；再构造满足条件的场景，断言成功构建。
  3. `conflict` 任务片段化校验：构造包含"未片段化整份原文"的 fake facts，断言 `build()` 拒绝或过滤掉它们（依实现选择拒绝异常或静默过滤，任选一种但必须在 Dev Agent Record 中说明选择并保持测试与实现一致）。
  4. 禁用字段扫描：对每个 `task_type` 产出的 `ContextPack` 做递归键扫描，断言不存在 `next_action`/`transition`/`state_change`。
  5. 未知 `task_type` -> 断言抛出异常。
  6. 确定性：相同 `plan`+`memory` 调用两次 `build()`，断言两次输出语义相等。
  7. 无旁路读取：可通过在测试中传入一个"故意不完整"的 `MemorySlice`（缺少某些字段）并确认 `build()` 不会尝试自行补全（不会抛出"意外补全成功"的结果，而应该按缺失数据正常处理或报错，视具体字段而定）——用于间接验证 AC11（`build()` 没有偷偷读取额外数据源）。
- **禁止引入新依赖**：使用标准库 `json`、`pathlib`、`tempfile`、`unittest`、`dataclasses`。不要引入 `pydantic`。

### Project Structure Notes（项目结构说明）

- 新增文件位于 `superinterviewer/context/` 包内，与 5-1 的 `memory_read_adapter.py` 平级。
- 依赖方向：`context/` 依赖 `contracts/`（`ContextPlan`/`ContextPack`/`MemorySlice`/`SourceRef` 定义），可依赖 5-1 产出的 `MemorySlice` 类型定义，但不依赖 `storage/` 的具体读写函数（`build()` 只接收已构建好的 `MemorySlice` 参数，不自己调用 storage）。
- 不依赖 `agents/`、`tools/`、`runtime/`。

### References（来源引用）

- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md#3.4 Memory Architecture, 140-159行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md#5 最终不变量, 256行 FA-INV-06, 259行 FA-INV-09]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#1.4 Memory Interface, 142-168行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#2.3 ContextPlan definition, 367-377行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#2.4 ContextPack definition, 379-399行（按任务类型的 Required Context 表）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#2.5 MemorySlice definition, 400-411行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md#EPIC 5 Memory & Context System, 133-161行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#L2 Event & Memory Layer, 34-42行（L2.M2 ContextPackBuilder）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#Blocked Nodes, 226-235行（L2.M2 需要 L2.E1 和 L2.M1）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#FORBIDDEN DEPENDENCIES, 150-159行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/control-resolution-plan.md#5.3 Read Authority, 111-119行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/prd-rewritten-v2.1.md#FR-22 持久化完整会话内容, 339-349行]

## Dev Agent Record（开发代理记录）

### Agent Model Used

待实现时填写

### Debug Log References

待实现时填写

### Completion Notes List

待实现时填写

### File List

待实现时填写
