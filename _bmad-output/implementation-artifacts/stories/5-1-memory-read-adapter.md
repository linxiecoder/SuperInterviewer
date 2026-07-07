---
baseline_commit: ff2c55043a22ccad9d5dafa7212243cb8c28e65c
---

# Story 5-1: MemoryReadAdapter 只读事实、source_refs 与重放数据

Status: done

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

- [x] Task 1：实现 `read_state` 和 `read_events`（AC: 1,2,3,8）
  - [x] 1.1 `read_state(session_id)` 直接委托给 2-2 的 `WorkspaceStore.rebuild_state(session_id)`，不重新实现折叠逻辑
  - [x] 1.2 `read_events(session_id, after_sequence=None)` 委托给 2-1/2-2 中已实现的事件读取辅助函数，在其结果上做 `after_sequence` 过滤和排序
  - [x] 1.3 会话不存在时的异常从底层 `SessionNotFoundError` 直接传播，不吞掉
- [x] Task 2：定义 `ContextPlan` -> scope 过滤规则（AC: 4,9,11）
  - [x] 2.1 若上游 0-x 契约 Story 已产出 `ContextPlan` 数据结构定义，复用；否则按 contraction.md 第 2.3 节（367-377 行）自行定义最小字段集（`session_id`、`task_type`、`scope`、`source_ref_policy`）
  - [x] 2.2 实现按 `scope` 声明（例如 `scope={"current_question": True, "current_answer": True}` 或等价结构）从全量事件/状态中筛出相关事实的过滤函数
  - [x] 2.3 对 `session_id` 缺失或 `scope` 为空且无显式"全量"声明的 `ContextPlan`，拒绝执行并抛异常
- [x] Task 3：实现 `MemorySlice` 构建（AC: 5,6,7,10）
  - [x] 3.1 为过滤后的每条事实生成对应 `SourceRef`（`source_type`/`source_id`/`path`/`span`/`summary`）
  - [x] 3.2 组装 `facts`、`source_refs`、`summaries`、`replay_data`、`privacy_class` 字段
  - [x] 3.3 编写一个断言/校验步骤，确认输出结构中不含 `next_action`/`transition`/`state_change` 键（可用简单的递归字典键扫描做防御性单测，而不必是生产代码里的运行时校验，但建议在生产代码中也做一次防御性 assert 作为契约兜底）
- [x] Task 4：暴露 `MemoryReadAdapter` 类（AC: 全部）
  - [x] 4.1 实现 `MemoryReadAdapter.read_for_context(plan: ContextPlan) -> MemorySlice`
  - [x] 4.2 实现 `MemoryReadAdapter.read_state(session_id: str) -> SessionState`
  - [x] 4.3 实现 `MemoryReadAdapter.read_events(session_id: str, after_sequence: int | None = None) -> list[DomainEvent]`
  - [x] 4.4 三个方法均为只读，不做写入调用
- [x] Task 5：编写单元测试（AC: 全部）
  - [x] 5.1 使用固定工作区 fixture（`tempfile.TemporaryDirectory()` + 预先用 2-1 的 `append_event` 写入一组事件）
  - [x] 5.2 构造 fake `ContextPlan`（简单 dict 或 dataclass 实例，不需要真实 Runtime 生成）
  - [x] 5.3 覆盖 AC1-AC11 各至少一个测试用例
- [x] Review Follow-ups
  - [x] [P1-A] 将 `MemoryReadAdapter` 的 `SourceRef.source_type` 允许枚举对齐 0-1 `common_types.schema.json` 的 9 值契约，并补 `read_for_context` 对 `resume` / `job` / `tool_result` 合法来源引用的覆盖。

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

GPT-5 Codex

### Review Follow-ups

- [x] [P1-A] `BLOCKED_SOURCE_TYPE_ENUM_DIVERGES_FROM_CONTRACT`：已把 `superinterviewer/context/memory_read_adapter.py` 的 `ALLOWED_SOURCE_TYPES` 从 6 值对齐为 0-1 `SourceRef.source_type` 9 值契约；`tests/test_memory_read_adapter.py` 的 in-scope `question_created` fixture 现在携带 `resume`、`job`、`tool_result` 三类合法 `SourceRef`，并断言 `read_for_context` 成功返回。

### Conditional Preflight Triage

- Preflight Verdict：`CONDITIONAL_GO`
- P0：无
- P1：`P1-A` `read_state` 直接委托 `WorkspaceStore.rebuild_state` 会写 `state.json`，与 AC1 只读要求冲突；分类 `IN_SCOPE_FOR_DEV`
- P2：`PHASE-ISSUE-025` 子项 (b) `source_refs` 非空策略校验；分类 `IN_SCOPE_FOR_DEV`
- P2：`PHASE-ISSUE-025` 子项 (a) 顶层未知字段拒绝；分类 `DEFERRED_NON_BLOCKING`（`event_validation.py` 缺口不在本 Story 修改范围；本 Story 在 `MemorySlice` / `SourceRef` 输出侧执行 5 字段契约）
- P2：`PHASE-ISSUE-003` `SourceRef` 字段集合长期是否扩展 `timestamp` / `actor`；分类 `DEFERRED_NON_BLOCKING`（本 Story 沿用 0-1 当前 5 字段契约；产品/架构签字留给 review/done 前）
- P2：`PHASE-ISSUE-001` `PROCESS-GATE-ALL` done-registration 证据标准门禁；分类 `DEFERRED_NON_BLOCKING`（本轮只推进到 `review`，不登记 `done`）
- Blocking Classifications：无 `BLOCKED_PRODUCT_DECISION_REQUIRED`、无 `BLOCKED_SCOPE_EXPANSION_REQUIRED`、无 `BLOCKED_DEPENDENCY_APPROVAL_REQUIRED`

### Story Issue IDs

- `PHASE-ISSUE-003`
- `PHASE-ISSUE-025`
- `PHASE-ISSUE-001`

### Issue Handling Summary

- `P1-A`：已采用预检推荐路径 (a)，`read_state` 调用 `read_events_for_session` + `rebuild_session_state`，避免 `WorkspaceStore.rebuild_state` 的 `state.json` 覆盖写；测试证明 `read_state` 多次调用不改变 `events.jsonl` 或既有 `state.json`。
- `PHASE-ISSUE-025` 子项 (b)：已在 `MemoryReadAdapter.read_for_context` 的事实构建路径中强制每条 fact 至少有一个 `SourceRef`；`tests/test_memory_read_adapter.py::MemoryReadAdapterTests.test_read_for_context_rejects_fact_without_source_refs` 覆盖空 `source_refs` 拒绝。
- `PHASE-ISSUE-025` 子项 (a)：本 Story 未修改 `event_validation.py`；已在 `SourceRef` 输出侧要求严格 5 字段集合，并在测试中断言 `MemorySlice` 顶层字段与 `SourceRef` 字段集合精确匹配。建议 `event_validation.py` 顶层未知字段拒绝缺口继续由 `PHASE-ISSUE-025` 跟踪到后续集成修复。
- `PHASE-ISSUE-003`：本 Story 继续沿用当前 `SourceRef` 5 字段契约；`timestamp` / `actor` 可通过 `replay_data` 内原始 `DomainEvent.occurred_at` / `actor` 回看，不在本 Story 扩展 `SourceRef` 字段。
- `PHASE-ISSUE-001`：本轮未执行 `done registration`；建议保持台账状态 `OPEN`，后续 `review -> done` 登记时引用 code-review / re-review 的 `PASS` 与 `Done Eligibility=YES` 证据标准。

### Suggested Ledger Status Changes

- `PHASE-ISSUE-025`：建议对 5-1 范围内子项 (b) 和 `MemorySlice`/`SourceRef` 输出侧契约标记为 `RESOLVED_PENDING_REVIEW`；`event_validation.py` 顶层未知字段拒绝和 runtime 富化上移子项保持 `DEFERRED`，目标为后续集成 / EPIC 3。
- `PHASE-ISSUE-003`：建议保持 `OPEN` 或 `DEFERRED`，目标阶段为 5-1 review/done 前的产品/架构确认；本 Story 已提供不扩展字段的 dev 证据与理由。
- `PHASE-ISSUE-001`：建议保持 `OPEN`，目标阶段为 5-1 后续 `done registration`。

### Fix Session 2026-07-04 16:15

- Result：`READY_FOR_RE_REVIEW`
- 修复范围：仅修审计报告 `_bmad-output/implementation-artifacts/audits/code-review/5-1-memory-read-adapter-review-20260704-1602.md` 明确列出的 P1-A；P0 无；P2 仅登记，不在本次实现阶段处理。
- P1-A 修复方式：`superinterviewer/context/memory_read_adapter.py` 将 `ALLOWED_SOURCE_TYPES` 对齐 0-1 `common_types.schema.json` 的 9 值枚举（`resume`、`job`、`session`、`question`、`answer`、`feedback`、`report`、`story_card`、`tool_result`）。
- P1-A 测试证据：`tests/test_memory_read_adapter.py` 的 in-scope `question_created` fixture 携带 `resume` / `job` / `tool_result` 三类合法 `SourceRef`；修复前 `python -B -m unittest tests.test_memory_read_adapter -q` 失败于 `MemorySliceContractError: source_type is not allowed`，修复后通过。
- 文件路径：`superinterviewer/context/memory_read_adapter.py`、`tests/test_memory_read_adapter.py`、`_bmad-output/implementation-artifacts/stories/5-1-memory-read-adapter.md`、`_bmad-output/implementation-artifacts/audits/fixes/5-1-memory-read-adapter-fix-20260704-1615.md`。
- P2 处理：P2-1 `fix-before-integration`、P2-2 `fix-during-status-registration`、P2-3 `fix-before-next-story`、P2-4 `defer`、P2-5 `fix-before-next-story` 均已记录到修复报告 Remaining P2；本次未修 P2。
- 台账处理：台账只读；建议 `PHASE-ISSUE-003` 中与 5-1 `source_type` 枚举收窄相关子项在复审确认后记为 `RESOLVED_PENDING_REVIEW`，`PHASE-ISSUE-025` 5-1 范围内子项 (b) 继续等待复审确认，`PHASE-ISSUE-001` 保持 `OPEN`。

### Debug Log References

- 2026-07-04 15:20：红灯测试 `python -B -m unittest tests.test_memory_read_adapter -q` 失败于 `ModuleNotFoundError: No module named 'superinterviewer.context'`，证明测试先于实现落地。
- 2026-07-04 15:20：实现 `superinterviewer/context/__init__.py` 与 `superinterviewer/context/memory_read_adapter.py` 后，聚焦测试通过：`python -B -m unittest tests.test_memory_read_adapter -q`，`Ran 6 tests ... OK`。
- 2026-07-04 15:22：2-1/2-2/5-1 聚焦回归通过：`python -B -m unittest tests.test_memory_read_adapter tests.test_event_store_append tests.test_event_store_replay_rebuild -q`，`Ran 25 tests ... OK`。
- 2026-07-04 15:22：`py_compile` 通过：`superinterviewer/context/__init__.py`、`superinterviewer/context/memory_read_adapter.py`、`tests/test_memory_read_adapter.py`。
- 2026-07-04 15:22：纯代码行数检查：`memory_read_adapter.py=240`、`context/__init__.py=22`、`tests/test_memory_read_adapter.py=233`。
- 2026-07-04 15:22：`check-no-excuse-rules.py` 对 3 个新增 Python 文件输出 `no violations in 3 file(s)`。
- 2026-07-04 15:23：全量回归通过：`python -B -m unittest discover -q`，`Ran 125 tests ... OK`。
- 2026-07-04 15:23：LSP diagnostics 对 `superinterviewer/context/memory_read_adapter.py` 与 `tests/test_memory_read_adapter.py` 均为 clean。
- 2026-07-04 15:23：`git diff --check` 对本轮修改目标无 whitespace error，仅提示 `sprint-status.yaml` 工作区换行将被 Git 触碰时替换为 CRLF。
- 2026-07-04 16:15：P1-A 红灯测试：`python -B -m unittest tests.test_memory_read_adapter -q` 失败于 `MemorySliceContractError: source_type is not allowed`，证明 `resume` / `job` / `tool_result` 合法来源引用在旧实现中会崩溃。
- 2026-07-04 16:15：P1-A 修复后聚焦测试通过：`python -B -m unittest tests.test_memory_read_adapter -q`，`Ran 6 tests ... OK`。
- 2026-07-04 16:15：2-1/2-2/5-1 聚焦回归通过：`python -B -m unittest tests.test_memory_read_adapter tests.test_event_store_append tests.test_event_store_replay_rebuild -q`，`Ran 25 tests ... OK`。
- 2026-07-04 16:15：`py_compile` / `compileall` 通过：`python -B -m compileall -q superinterviewer\context tests\test_memory_read_adapter.py`。
- 2026-07-04 16:15：全量回归通过：`python -B -m unittest discover -q`，`Ran 125 tests ... OK`。
- 2026-07-04 16:15：no-excuse 规则通过：`python C:\Users\Administrator\.codex\plugins\cache\sisyphuslabs\omo\4.12.1\skills\programming\scripts\python\check-no-excuse-rules.py superinterviewer\context\memory_read_adapter.py tests\test_memory_read_adapter.py`，`no violations in 2 file(s)`。
- 2026-07-04 16:15：LSP diagnostics 对 `superinterviewer/context/memory_read_adapter.py` 与 `tests/test_memory_read_adapter.py` 均为 clean。
- 2026-07-04 16:15：纯代码行数检查：`memory_read_adapter.py=242`、`tests/test_memory_read_adapter.py=244`，均低于 250 上限。
- 2026-07-04 16:15：`git diff --check` 退出码 0；仅输出既有工作区 LF/CRLF warning，无 whitespace error。

### Completion Notes List

- 新增 `MemoryReadAdapter`，提供 `read_state`、`read_events`、`read_for_context` 三个只读方法。
- `read_state` 复用 2-2 的纯折叠函数，满足与 `WorkspaceStore.rebuild_state` 字段级相等，同时避免写 `state.json`。
- `read_events` 复用 2-1/2-2 的 `read_events_for_session`，支持 `after_sequence` 增量过滤并保持升序。
- 自定义最小 `ContextPlan` / `ContextScope` / `MemorySlice` / `SourceRef` 数据类，待正式契约类型落地后回收对齐。
- `read_for_context` 按 scope 过滤事实，不主动扩展到历史问答；facts、source_refs、summaries、replay_data 与 privacy_class 均可序列化回看。
- 输出路径执行禁用流程字段扫描，不返回 `next_action`、`transition`、`state_change`。
- 未新增任何第三方依赖，未修改 storage、runtime、agents、tools 或 contracts 产品代码。
- 本次修复只处理 P1-A：对齐 `SourceRef.source_type` 9 值契约，关闭合法 `resume` / `job` / `tool_result` 输入在 `read_for_context` 中崩溃的问题。
- 本次未处理 P2：P2-1、P2-2、P2-3、P2-4、P2-5 均按审计分类保留到对应阶段；未修改 `story-index.md`、`sprint-status.yaml` done 状态或台账文件。
- 2026-07-04 17:03 状态登记：依据 `_bmad-output/implementation-artifacts/audits/code-review/5-1-memory-read-adapter-re-review-20260704-1633.md` 的 `PASS` / `Done Eligibility=YES` / `Allowed Status Transition=review -> done` 完成 `done` 登记；P2-2 已在 `story-index.md` 同步，P2-3/P2-5 写入 5-2 开工前门禁，P2-1/P2-4 保留到后续阶段。

### File List

- `superinterviewer/context/__init__.py`
- `superinterviewer/context/memory_read_adapter.py`
- `tests/test_memory_read_adapter.py`
- `_bmad-output/implementation-artifacts/stories/5-1-memory-read-adapter.md`
- `_bmad-output/implementation-artifacts/sprint-status.yaml`
- `_bmad-output/implementation-artifacts/audits/fixes/5-1-memory-read-adapter-fix-20260704-1615.md`

### Change Log

- 2026-07-04 15:27：实现 Story 5-1 MemoryReadAdapter 只读事实、source_refs 与 replay_data，补充 AC1-AC11 测试覆盖，并将 Story 状态推进到 `review`。
- 2026-07-04 16:15：修复 P1-A `SourceRef.source_type` 枚举发散问题，补合法 `resume` / `job` / `tool_result` 读路径覆盖；Story 保持 `review`，等待 re-review。
- 2026-07-04 17:03：状态登记为 `done`；同步 `sprint-status.yaml`、`story-index.md` 与 `phase-issue-ledger.md`，未修改产品代码或测试。
