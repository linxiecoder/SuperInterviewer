# Story 5-1: MemoryReadAdapter 只读事实、source_refs 与重放数据

Status: ready-for-dev

## Story

作为 Runtime（运行时）在构建上下文或恢复会话时的记忆读取实现方，
我想要提供一个 `MemoryReadAdapter`，把「已提交的事件流」和「可重建的状态快照」转换成结构化的只读事实（facts）、来源引用（source_refs）和重放数据（replay_data），
以便任何需要读取会话记忆的调用方（Runtime、未来的 ContextPackBuilder）都只能拿到经过整理的事实片段，而绝不能拿到或触发任何流程判断、状态变更或未来动作建议。

## Acceptance Criteria（验收标准）

1. **`read_state` 只读快照**：调用 `read_state(session_id)` 返回的 `SessionState` 与直接调用 2-2 的 `rebuild_state(session_id)` 得到的结果字段级相等；多次调用不改变磁盘上任何文件。
2. **`read_events` 支持增量读取**：调用 `read_events(session_id, after_sequence=N)` 只返回 `sequence > N` 的事件列表，且列表按 `sequence` 升序排列；`after_sequence=None` 或省略时返回该会话全部事件。
3. **`read_events` 是只读操作**：调用前后 `events.jsonl` 文件内容不变（复用 2-2 已验证的只读保证，在本 Story 的适配层再次确认没有引入新的写路径）。
4. **`read_for_context` 按 `ContextPlan.scope` 过滤**：给定一个限定 `scope`（例如只包含"当前题"和"当前回答"）的 `ContextPlan`，返回的 `MemorySlice.facts` 只包含 scope 范围内的事实，不包含 scope 之外的历史事件内容（例如不包含其他题目的问答，除非 scope 显式包含）。
5. **`MemorySlice` 每个事实都带 `source_refs`**：`read_for_context` 返回的 `MemorySlice.facts` 中，每一条事实都能关联到至少一个 `SourceRef`（`source_type` 为 `session`/`question`/`answer`/`feedback`/`report`/`story_card` 之一，`source_id` 指向具体的事件 ID 或会话内实体 ID）。
6. **`MemorySlice` 禁止流程字段**：`read_for_context`、`read_state`、`read_events` 三个方法的返回值中，任何层级都不包含 `next_action`、`transition`、`state_change` 字段或等价语义字段。
7. **`replay_data` 语义**：`MemorySlice.replay_data` 字段包含用于恢复/审计/来源回看的原始事件片段（例如与 scope 相关的原始 `DomainEvent` 列表或摘要），且只用于回看，不作为可执行指令。
8. **不存在会话的错误处理**：对不存在的 `session_id` 调用 `read_state`/`read_events`/`read_for_context`，抛出明确异常（复用或对齐 2-2 的 `SessionNotFoundError`），不返回静默的空结构伪装成"合法但空"的结果。
9. **`read_for_context` 不主动扩展 scope**：即使底层事件流中存在与当前任务无关的大量历史事实（例如故事库、历史会话），`read_for_context` 也不得在 `ContextPlan` 未要求的情况下主动读取或返回它们（呼应 EPIC 5 AC："不主动读取完整故事库"）。
10. **`privacy_class` 标记透传**：`MemorySlice` 中每条事实携带的 `privacy_class` 应与其来源 `DomainEvent.privacy_class` 一致，不得在读取过程中丢失或篡改隐私标记。
11. **不可信 ContextPlan 输入的处理**：若传入的 `ContextPlan` 缺少 `session_id` 或 `scope` 为空且未显式声明"允许全量"，`read_for_context` 应拒绝执行（抛出异常）而不是静默返回全部事实。

## Tasks / Subtasks

- [ ] Task 1：实现 `read_state` 和 `read_events`（AC: 1,2,3,8）
  - [ ] 1.1 `read_state(session_id)` 直接委托给 2-2 的 `WorkspaceStore.rebuild_state(session_id)`，不重新实现折叠逻辑
  - [ ] 1.2 `read_events(session_id, after_sequence=None)` 委托给 2-1/2-2 中已实现的事件读取辅助函数，在其结果上做 `after_sequence` 过滤和排序
  - [ ] 1.3 会话不存在时的异常从底层 `SessionNotFoundError` 直接传播或包装后传播，不吞掉
- [ ] Task 2：定义 `ContextPlan` -> scope 过滤规则（AC: 4,9,11）
  - [ ] 2.1 若上游 0-x 契约 Story 已产出 `ContextPlan` 数据结构定义，复用；否则按 contraction.md 第 2.3 节（367-377 行）自行定义最小字段集（`session_id`、`task_type`、`scope`、`source_ref_policy`）
  - [ ] 2.2 实现按 `scope` 声明（例如 `scope={"current_question": True, "current_answer": True}` 或等价结构）从全量事件/状态中筛出相关事实的过滤函数
  - [ ] 2.3 对 `session_id` 缺失或 `scope` 为空且无显式"全量"声明的 `ContextPlan`，拒绝执行并抛异常
- [ ] Task 3：实现 `MemorySlice` 构建（AC: 5,6,7,10）
  - [ ] 3.1 为过滤后的每条事实生成对应 `SourceRef`（`source_type`/`source_id`/`path`/`span`/`summary`）
  - [ ] 3.2 组装 `facts`、`source_refs`、`summaries`、`replay_data`、`privacy_class` 字段
  - [ ] 3.3 编写一个断言/校验步骤，确认输出结构中不含 `next_action`/`transition`/`state_change` 键（可用简单的递归字典键扫描做防御性单测，而不必是生产代码里的运行时校验，但建议在生产代码中也做一次防御性 assert 作为契约兜底）
- [ ] Task 4：暴露 `MemoryReadAdapter` 类（AC: 全部）
  - [ ] 4.1 实现 `MemoryReadAdapter.read_for_context(plan: ContextPlan) -> MemorySlice`
  - [ ] 4.2 实现 `MemoryReadAdapter.read_state(session_id: str) -> SessionState`
  - [ ] 4.3 实现 `MemoryReadAdapter.read_events(session_id: str, after_sequence: int | None = None) -> list[DomainEvent]`
  - [ ] 4.4 三个方法均为只读，不做写入调用
- [ ] Task 5：编写单元测试（AC: 全部）
  - [ ] 5.1 使用固定工作区 fixture（`tempfile.TemporaryDirectory()` + 预先用 2-1 的 `append_event` 写入一组事件）
  - [ ] 5.2 构造 fake `ContextPlan`（简单 dict 或 dataclass 实例，不需要真实 Runtime 生成）
  - [ ] 5.3 覆盖 AC1-AC11 各至少一个测试用例

## Dev Notes（开发说明）

### 实现边界（Control Boundary）

- 本 Story 属于 **MEMORY_LAYER（记忆层）**。只提供事实、read model（读模型）、source_refs 和 replay data，绝不返回流程动作。
- `MemoryReadAdapter` 是一个纯粹的读取适配层，其所有方法内部都应该只调用 2-1/2-2 已实现的存储原语（`append_event` 不会被本 Story 调用——本 Story 不写任何东西），不重新实现事件解析或状态折叠逻辑。
- 不实现 `ContextPackBuilder`（那是 5-2 的范围）；本 Story 只产出 `MemorySlice`，供 5-2 消费。

### 契约不变量

- **FA-INV-06**：Memory Layer 只拥有 MEMORY，不拥有 FLOW。
- **FA-INV-09**：`events.jsonl` 是事实源，`state.json` 是可重建快照——`read_state` 必须明确文档化"这是只读快照，不是事实源"，调用方不应把 `read_state` 的结果当作可信的唯一依据去做审计，审计应基于 `read_events`。
- **"Memory cannot control flow"**（execution_graph.md 156 行）：`MemoryReadAdapter` 的三个方法输出都不得包含 `next_action`、`transition`、`state_change`。
- contraction.md 第 2.5 节 MemorySlice definition（400-411 行）："forbidden output：不得返回 `next_action`、`transition`、`state_change`"——这是本 Story 最核心的契约红线，AC6 直接对应此条。
- control-resolution-plan.md 第 5.3 节（118 行）："Memory Layer：本地 workspace 文件与索引，只提供事实与引用，不提供流程判断"。

### 可修改/新增的文件位置

- 建议新增：`superinterviewer/context/memory_read_adapter.py`（`MemoryReadAdapter` 类实现）
- 该模块应 import `superinterviewer/storage/workspace_store.py` 和 `superinterviewer/storage/session_store.py`（2-1/2-2 产物），但不应重复实现事件读取或状态折叠逻辑。
- 若上游 0-1（Common Types）/0-5 等契约 Story 已产出 `ContextPlan`、`MemorySlice`、`SourceRef` 数据类定义（例如放在 `superinterviewer/contracts/`），必须复用；本 Story 不应自行定义第二套不一致的 `SourceRef` 结构。若尚未产出，自行按 contraction.md 定义并在 Dev Agent Record 标注待回收对齐。

### 不得越过的控制边界

- 不得实现任何 flow decision 逻辑，不得返回 `next_action`/`transition`/`state_change`。
- 不得写入任何文件——`MemoryReadAdapter` 全部方法都是只读；如果发现自己在写 `open(path, "w")` 或调用 `append_event`，说明设计走偏了。
- 不得让 `agents/` 直接 import 并调用本模块（架构要求 Agent 只能消费 `ContextPackBuilder` 产出的 `ContextPack`，不能绕过它直接读 Memory；`agents/` 不得 import `storage/`、`tools/`、`runtime/`，见 mvp_execution_design.md 616 行，`MemoryReadAdapter` 属于其下游读取路径，仍应保持"只被 Runtime/ContextPackBuilder 调用"的约束）。
- 不得实现复杂 RAG（检索增强生成）平台或语义搜索——EPIC 5 的 Scope 明确排除"复杂 RAG 平台"（epics_v2-1.md 140 行），本 Story 只做结构化的事件/状态过滤，不做向量检索。

### 依赖前置（严格顺序链）

- 依赖 **2-1-event-store-append** 的 `SessionStore`/`WorkspaceStore.append_event` 及其内部事件读取辅助函数（本 Story 的 `read_events` 直接复用它，不重新实现）。
- 依赖 **2-2-event-store-replay-rebuild** 的 `WorkspaceStore.rebuild_state(session_id) -> SessionState` 具体方法——本 Story 的 `read_state` 必须是对该方法的直接委托调用，且 `read_state` 的输出必须与直接调用 `rebuild_state` 完全一致（AC1 的字面要求）。
- 若 2-1/2-2 尚未落地为可导入的 Python 模块，本 Story 无法开始编码；Dev Agent 应先确认这两个上游模块存在且签名匹配，再开始实现。

### fake/stub/real 策略

- 本 Story **不需要 real Runtime**。`MemoryReadAdapter` 本身是要实现的真实（real）读取逻辑，构建在 2-1/2-2 的真实（real）存储逻辑之上。
- 测试中使用**固定工作区 fixture**：用 `tempfile.TemporaryDirectory()` + 调用真实的 2-1 `append_event` 写入一组预先设计好的事件序列（不是纯 mock，而是"真实写入到临时目录"，这样才能验证 `read_state` 与 `rebuild_state` 的一致性）。
- 测试中使用 **fake `ContextPlan`**：简单构造 dict 或 dataclass 实例，不需要真实 Runtime 生成 `ContextPlan`，因为 `ContextPlan` 生成逻辑属于 Runtime（EPIC 1），本 Story 只消费它。
- 不需要 fake Agent、fake Tool——与本 Story 无关。

### 测试方式

- 使用标准库 `unittest`。
- 关键测试模式：
  1. 固定 fixture：在临时目录写入 `session_created` -> `coverage_plan_generated` -> `question_created`(q1) -> `answer_submitted`(a1) -> `question_created`(q2) 事件序列。
  2. `read_state` 一致性：分别调用 `MemoryReadAdapter.read_state(sid)` 和 `WorkspaceStore.rebuild_state(sid)`，断言两者相等。
  3. `read_events` 增量：`read_events(sid, after_sequence=2)` 只返回 sequence 3,4,5 的事件，且升序。
  4. `read_for_context` scope 过滤：构造 scope 仅含"当前题(q2)"的 `ContextPlan`，断言返回的 `facts` 不包含 q1/a1 的内容（除非 scope 显式包含历史）。
  5. `source_refs` 完整性：遍历 `MemorySlice.facts`，断言每条都能在 `source_refs` 中找到对应条目。
  6. 禁止字段扫描：对 `MemorySlice`、`SessionState`、事件列表的序列化结果做递归键扫描，断言不存在 `next_action`/`transition`/`state_change` 键。
  7. 异常场景：不存在的 `session_id`、缺 `session_id` 的 `ContextPlan`、空 scope 且未声明全量的 `ContextPlan`，均断言抛出异常。
- **禁止引入新依赖**：使用标准库 `json`、`pathlib`、`tempfile`、`unittest`、`dataclasses`（如需要定义简单数据类）。不要引入 `pydantic`。

### Project Structure Notes（项目结构说明）

- 新增 `superinterviewer/context/` 包（含 `__init__.py`），与 `superinterviewer/storage/` 平级。
- 依赖方向：`context/` 依赖 `storage/` 和 `contracts/`，不依赖 `agents/`、`tools/`、`runtime/`（对齐 mvp_execution_design.md 第 3.3 节依赖方向图 604-611 行：`runtime -> context -> storage`，即 `context` 是 Runtime 与 storage 之间的中间层，本身不反向依赖 runtime）。
- 若发现 `contracts/` 目录下已有 `SourceRef`、`ContextPlan`、`MemorySlice` 的正式定义（来自 0-x 系列 Story），优先复用其字段名与类型，不要另起命名造成不一致。

### References（来源引用）

- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md#3.4 Memory Architecture, 140-159行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md#5 最终不变量, 256行 FA-INV-06, 259行 FA-INV-09]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#1.4 Memory Interface, 142-168行（MemoryReadAdapter 完整方法签名与读写规则表）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#3.3 写权限与依赖方向, 604-630行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#2.3 ContextPlan definition, 367-377行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#2.5 MemorySlice definition, 400-411行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md#EPIC 5 Memory & Context System, 133-161行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#L2 Event & Memory Layer, 34-42行（L2.M1 MemoryReadAdapter）]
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
