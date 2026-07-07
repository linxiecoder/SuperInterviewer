---
baseline_commit: ff2c55043a22ccad9d5dafa7212243cb8c28e65c
---

# Story 2-2: EventStore replay 重放与 state.json 重建

Status: done

## Story

作为 Runtime（运行时）的存储实现方（WorkspaceStore 内部机制），
我想要从某个会话完整的 `events.jsonl` 事件流确定性地重放（replay）并重建出一份 `state.json` 快照，
以便 `state.json` 始终能够被证明是「从事件历史派生出的只读快照」而不是独立的事实源——无论重放多少次、在什么时间重放，只要事件流不变，重建出的快照必须逐字节 / 逐字段一致。

## Acceptance Criteria（验收标准）

1. **确定性重放**：对同一份不变的 `events.jsonl`，调用 `rebuild_state(session_id)` 三次（或任意 N 次），三次输出的 `SessionState`（序列化为 JSON 后）完全相同（字段值、字段顺序不要求相同但语义等价即可，测试用字典/结构比较而非纯字符串比较）。
2. **`session_created` 初始化快照**：重放只含一条 `session_created` 事件的事件流，得到的 `state.json` 中 `lifecycle_state="in_progress"`、`blocking_issue=null`、`last_sequence=1`、`last_event_id` 等于该事件的 `event_id`。
3. **`answer_submitted` -> `feedback_generated` 序列重建一致快照**：重放 `session_created` -> `coverage_plan_generated` -> `question_created` -> `answer_submitted` -> `feedback_generated` 组成的完整事件序列，重建出的快照中 `answer_status.last_answer_id`、`current_question_id`、`last_sequence`、`last_event_id` 均正确反映最后一条事件。
4. **`conflict_detected` 设置阻塞标记**：重放包含 `conflict_detected` 事件的流，重建快照 `blocking_issue="fact_conflict"`；后续追加 `conflict_resolved` 事件后重放，`blocking_issue` 恢复为 `null`。
5. **`report_generated` 幂等在快照层面可验证**：重放包含恰好一条 `report_generated` 的事件流，快照 `report.status="generated"`、`report.generated_event_id` 等于该事件 `event_id`、`lifecycle_state="completed"`、`blocking_issue=null`（若事件流本身违反此约束——例如 `report_generated` 出现在 `blocking_issue` 未清除时——视为非法事件流，2-1 的 append 校验应已在写入时拒绝，本 Story 不需要重新处理该冲突场景，但需要在测试中说明这个假设）。
5b. `last_sequence` 必须始终等于 `events.jsonl` 最后一条事件的 `sequence`。
6. **空/不存在的会话**：对不存在 `events.jsonl` 文件的 `session_id` 调用 `rebuild_state`，抛出明确异常（不是返回一个假的空快照），避免静默产生错误状态。
7. **重放不产生新事件**：`rebuild_state` 是纯读取 + 计算操作，调用前后 `events.jsonl` 文件内容（行数、每行内容）必须完全不变——重放绝不能顺带写入或修改事件文件。
8. **重放不做流程决策**：重建出的 `SessionState` 只包含 mvp_execution_design.md 第 2.3 节定义的既有字段（`lifecycle_state`、`blocking_issue`、`coverage`、`question_order`、`answer_status`、`next_actions`、`report`、`story_deposit`、`last_event_id`、`last_sequence`、`updated_at` 等），不包含、不计算任何超出这些字段语义之外的"建议动作"字段。`next_actions` 字段本身允许存在（它是既有 schema 字段，值来源于历史 `next_actions_generated` 事件的 payload），但 `rebuild_state` 本身不得*生成*新的 next_actions 内容，只能回放历史事件中已记录的值。
9. **未知/格式错误的事件行处理**：若 `events.jsonl` 中某一行不是合法 JSON 或缺少必需字段（理论上不应发生，因为 2-1 的 append 已校验，但重放要对文件被外部篡改等异常情况有防御性处理），重放时抛出明确异常并指出出错的行号，而不是静默跳过或崩溃成不可读的堆栈。

## Tasks / Subtasks

- [x] Task 1：实现事件读取（AC: 6,7,9）
  - [x] 1.1 实现按 `session_id` 读取并按行解析 `events.jsonl` 为 `list[dict]`（对齐 `MemoryReadAdapter.read_events` 未来签名，但本 Story 只需内部函数，不需要对外暴露完整的 `MemoryReadAdapter` 类——那是 5-1 的范围）
  - [x] 1.2 会话文件不存在时抛出明确异常（例如 `SessionNotFoundError`）
  - [x] 1.3 逐行 JSON 解析失败或缺少必需字段时抛出明确异常，异常信息包含行号
  - [x] 1.4 确认整个读取过程是只读操作（只用 `open(path, "r")`，不触碰写模式）
- [x] Task 2：实现状态折叠（fold/reduce）逻辑（AC: 1,2,3,4,5,5b,8）
  - [x] 2.1 定义初始空状态骨架（`schema_version="session_state.v1"`，各字段初始默认值）
  - [x] 2.2 对每种 `event_type` 实现一个纯函数式的状态转换规则（`session_created` 初始化 `resume_id`/`job_id`/`persona_id`/`lifecycle_state`；`coverage_plan_generated` 填充 `coverage[]`；`question_created` 更新 `current_question_id`、追加 `question_order`；`answer_submitted` 更新 `answer_status.last_answer_id`；`feedback_generated` 清除 `pending_feedback_answer_id`；`conflict_detected` 设置 `blocking_issue="fact_conflict"`；`conflict_resolved` 清除 `blocking_issue`；`next_actions_generated` 更新 `next_actions[]`；`session_ended`/`report_generated` 更新 `lifecycle_state`/`report.*`；`story_candidate_added`/`story_card_upserted`/`story_card_confirmed` 更新 `story_deposit.*`）
  - [x] 2.3 按 `sequence` 顺序依次应用所有事件转换（事件已在 2-1 保证顺序递增，重放时仍应按 `sequence` 排序后再折叠，防御性处理）
  - [x] 2.4 折叠结束后设置 `last_event_id`、`last_sequence`、`updated_at`
  - [x] 2.5 确保折叠函数是纯函数（无副作用、无 IO、无随机性、无当前时间依赖——`updated_at` 应取自最后一条事件的 `occurred_at`，不是 `datetime.now()`，以保证确定性）
- [x] Task 3：暴露 `rebuild_state` 接口并可选落盘（AC: 1,7）
  - [x] 3.1 实现 `WorkspaceStore.rebuild_state(session_id: str) -> SessionState`（返回值为 dict 或对应数据类，签名对齐 mvp_execution_design.md 142-168 行）
  - [x] 3.2 明确本 Story 是否要求 `rebuild_state` 同时把结果写入磁盘 `state.json`——按 EPIC 2 AC 描述"重放得到 state.json"，建议实现为：`rebuild_state` 计算并返回快照，同时以幂等方式覆盖写入 `state.json` 文件（覆盖写快照文件本身是允许的，因为 `state.json` 定义就是"可重建快照"而非事实源；但绝不能覆盖或修改 `events.jsonl`）
  - [x] 3.3 验证多次调用 `rebuild_state` 覆盖写 `state.json` 不会导致 `events.jsonl` 被触碰
- [x] Task 4：编写单元测试（AC: 全部）
  - [x] 4.1 使用 `tempfile.TemporaryDirectory()` + 手写事件序列 fixture（复用或参照 2-1 测试中的合法事件构造方式）
  - [x] 4.2 覆盖 AC1-AC9 各至少一个测试用例
  - [x] 4.3 确定性测试：重放同一事件流 3 次，断言 3 次结果字典相等（`assertEqual`）

## Dev Notes（开发说明）

### 实现边界（Control Boundary）

- 本 Story 属于 **MEMORY_LAYER（记忆层）**。只负责"从已提交事实重放快照"，不产生新事实、不做流程决策、不推断下一步动作。
- `rebuild_state` 是**纯函数式重放**：给定相同输入（事件流），必须产生相同输出。任何非确定性来源（当前时间、随机数、外部 IO 顺序依赖、字典遍历顺序依赖等）都必须避免。
- 不得在重放过程中"就地"生成新的 `next_actions`、`coverage` 建议等内容——这些内容只能来自历史事件 payload 的回放，不能由本 Story 的折叠逻辑现场计算业务逻辑。若历史事件中没有记录某字段，使用 schema 定义的默认值。

### 契约不变量

- **FA-INV-06**：Memory Layer 只拥有 MEMORY，不拥有 FLOW。
- **FA-INV-09**：`events.jsonl` 是事实源，`state.json` 是可重建快照——本 Story 是这条不变量的核心实现者：必须保证 `state.json` 任何时候都可以被"事件流 + 本 Story 的重建逻辑"完全推导出来，不依赖任何额外的隐藏状态。
- **"Memory cannot control flow"**：重建出的 `SessionState` 不得包含 `next_action`、`transition`、`state_change` 字段（`next_actions[]` 是既有 schema 字段例外，见 AC 8 说明，其内容是历史回放而非现场决策）。
- mvp_execution_design.md 第 2.3 节状态约束（294-301 行）必须在重建逻辑中体现：`lifecycle_state` 三态枚举、`blocking_issue` 二态、`completed` 时 `blocking_issue` 必须为 `null`、`report.status=generated` 时 `lifecycle_state` 必须为 `completed`、`report.generated_event_id` 非空后不允许第二次 `report_generated`（该约束的写入侧已由 2-1 拦截，本 Story 只需在折叠逻辑中正确反映历史结果，不需要重新做写入时校验）、`last_sequence` 必须等于事件流最后一条 `sequence`。

### 可修改/新增的文件位置

- 建议修改：`superinterviewer/storage/workspace_store.py`（补全 2-1 中留空的 `rebuild_state` 方法）
- 建议新增或复用：`superinterviewer/storage/session_store.py`（2-1 已创建，本 Story 新增事件读取辅助函数 `read_events_for_session` 或类似命名，供 `rebuild_state` 和未来 5-1 的 `MemoryReadAdapter.read_events` 共同复用）
- 建议新增：`superinterviewer/storage/state_rebuilder.py`（专门存放"事件 -> 状态折叠"的纯函数逻辑，与文件 IO 分离，便于单元测试纯逻辑而不依赖磁盘）

### 不得越过的控制边界

- 不得实现任何 flow decision 逻辑；折叠函数只做"回放已发生的事实"，不做"决定接下来该发生什么"。
- 不得返回或计算 `next_action`、`transition`、`state_change`。
- 不得修改、覆盖、追加 `events.jsonl`——重放全程对事件文件只读。
- 不得引入数据库或缓存层；每次 `rebuild_state` 调用都应能够从零完整重放（MVP 阶段不需要增量快照优化，确定性和正确性优先于性能）。

### 依赖前置（严格顺序链）

- 依赖 **2-1-event-store-append** 的以下具体产物：
  - `superinterviewer/storage/session_store.py` 中的事件文件路径约定（`events.jsonl` 位置规则）必须复用，不能自行发明第二套路径规则。
  - 2-1 中实现的"读取当前会话已有事件列表"辅助函数应被本 Story 复用或重构为共享函数，而不是重新实现一份不一致的读取逻辑。
  - 2-1 保证的"写入时校验"（event_type 枚举、payload 匹配、sequence 递增、event_id 唯一、report_generated 幂等）是本 Story 折叠逻辑可以信赖的前提假设——即"能够被追加进 `events.jsonl` 的事件必然已经通过 2-1 校验"，因此本 Story 的折叠逻辑不需要重新做这些校验，只需要处理"文件被外部意外篡改"这种防御性场景（AC 9）。

### fake/stub/real 策略

- 本 Story **不需要 real Runtime**。折叠逻辑本身是要实现的 real 逻辑。
- 测试中使用 `tempfile.TemporaryDirectory()` 和手写事件序列 fixture（可以直接复用/扩展 2-1 测试中构造合法事件的辅助函数）。
- 不需要 fake Agent、fake Reviewer——这些与本 Story 无关；"fake Runtime 提交一组 session_created -> answer_submitted -> feedback_generated 事件"（epics_v2-1.md 61 行 AC 描述）在测试中只是指"手写这组事件字典并调用 `append_event` 或直接写入 fixture 文件"，不需要真正构造一个 Runtime 对象。

### 测试方式

- 使用标准库 `unittest`。
- 关键测试模式：
  1. 构造完整事件序列 fixture（覆盖尽可能多的 event_type），追加进临时 `events.jsonl`（可直接调用 2-1 的 `append_event` 复用校验后的合法写入路径，保证 fixture 本身也是"合法可追加"的，一举两得地验证 2-1 与 2-2 的集成）。
  2. 调用 `rebuild_state` 三次，断言三次输出的字典深度相等。
  3. 针对 AC2-AC5b 逐条构造最小事件序列并断言快照关键字段。
  4. 断言 `rebuild_state` 调用前后 `events.jsonl` 文件的 `mtime`/内容不变（可读取文件内容字符串前后比较）。
  5. 会话不存在场景：对空目录调用 `rebuild_state`，断言抛出异常。
  6. 篡改场景：手动写入一行非法 JSON 到 `events.jsonl`，断言重放抛出带行号的异常。
- **禁止引入新依赖**：使用标准库 `json`、`pathlib`、`tempfile`、`unittest`、`datetime`（仅用于解析 ISO 8601 字符串比较，不用于生成当前时间）。

### Project Structure Notes（项目结构说明）

- 延续 2-1 建立的 `superinterviewer/storage/` 包结构。
- `storage/` 不得 import `agents/` 或 `runtime/state_machine.py`（mvp_execution_design.md 616-618 行）。
- 若 0-2/0-3 契约 Story 已产出独立的 `SessionState` 数据类定义，复用之；否则在 `state_rebuilder.py` 中用普通 dict 或 `dataclass` 实现，并在 Dev Agent Record 中记录待回收对齐。

### References（来源引用）

- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md#3.4 Memory Architecture, 140-159行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md#5 最终不变量, 256行 FA-INV-06, 259行 FA-INV-09]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#1.4 Memory Interface, 142-168行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#2.3 state.json schema, 250-302行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#3.3 写权限, 622-630行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#1.3 SessionState schema, 72-108行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md#EPIC 2 Event Sourcing System, 43-70行（尤其 58,60,61 行 AC）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#L2 Event & Memory Layer, 34-42行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#FORBIDDEN DEPENDENCIES, 150-159行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/control-resolution-plan.md#5.2 State Change Trigger Authority, 101-109行（Memory Replay 不得触发新变更）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/control-resolution-plan.md#5.3 Read Authority, 111-119行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/prd-rewritten-v2.1.md#FR-22 持久化完整会话内容, 339-349行]

## Dev Agent Record（开发代理记录）

### Conditional Preflight Triage

- Preflight Verdict：`GO`
- P0：无
- P1：无
- P2：`P2-1` SessionState 无独立 Python 数据类；分类 `IN_SCOPE_FOR_DEV`
- P2：`P2-2` `SessionStore._read_events` 私有读取辅助需重构为共享函数；分类 `IN_SCOPE_FOR_DEV`
- P2：`P2-3` 折叠规则需明确 `resume_registered` / `job_registered` / `runtime_error_recorded` 行为；分类 `IN_SCOPE_FOR_DEV`
- Story Issue IDs：`PHASE-ISSUE-001`
- `PHASE-ISSUE-001`：分类 `DEFERRED_NON_BLOCKING`；当前 Story 只推进到 `review`，不执行 `done registration`。
- Blocking Classifications：无 `BLOCKED_PRODUCT_DECISION_REQUIRED`、无 `BLOCKED_SCOPE_EXPANSION_REQUIRED`、无 `BLOCKED_DEPENDENCY_APPROVAL_REQUIRED`

### Issue Handling Summary

- `P2-1`：未新增契约外数据类；新增 `SessionStateSnapshot` 包装重建字典，提供 Runtime 需要的属性访问与 `to_dict()` 序列化，待后续若契约层产出正式 Python 类型时回收对齐。
- `P2-2`：把 `events.jsonl` 读取提取为 `read_events_for_session`，`SessionStore.append_event` 与 `WorkspaceStore.rebuild_state` 共用同一路径规则；非法 JSON / 空行 / 非对象行保留 `events.jsonl:<line>` 错误定位。
- `P2-3`：`resume_registered` 回填 `resume_id`，`job_registered` 回填 `job_id`，`runtime_error_recorded` 在快照层保持 no-op；其余 13 种事件按 Story Task 2.2 折叠。
- `PHASE-ISSUE-001`：本轮未修改台账；建议当前 dev/review 阶段 disposition 为 `DEFERRED`，后续 `review -> done` 登记仍需引用 review/re-review 的 `PASS` 与 `Done Eligibility=YES` 证据标准。

### Suggested Ledger Status Changes

- `PHASE-ISSUE-001`：建议保持台账表状态 `OPEN`，本 Story dev/review handoff 标记为 `DEFERRED`；目标阶段为本 Story 后续 `done registration`。

### Agent Model Used

GPT-5 Codex

### Debug Log References

- 2026-07-04 02:56：开工登记，Story 与 sprint-status 从 `ready-for-dev` 推进到 `in-progress`，写入 `baseline_commit=ff2c55043a22ccad9d5dafa7212243cb8c28e65c`。
- 2026-07-04 02:57：红灯测试 `python -B -m unittest tests.test_event_store_replay_rebuild -q` 失败于 `ImportError: cannot import name 'SessionNotFoundError'`，证明缺少 2-2 读取/重建实现。
- 2026-07-04 02:58：实现共享读取、状态折叠与 `WorkspaceStore.rebuild_state` 后，聚焦测试通过：`Ran 8 tests ... OK`。
- 2026-07-04 02:59：2-1/2-2 聚焦回归通过：`python -B -m unittest tests.test_event_store_append tests.test_event_store_replay_rebuild -q`，`Ran 19 tests ... OK`。
- 2026-07-04 03:00：纯代码行数超限自查发现新测试文件 274 行，按 refactor 技能压缩未使用 fixture 分支后降至 248 行。
- 2026-07-04 03:01：`check-no-excuse-rules.py` 对 4 个变更 Python 文件输出 `no violations in 4 file(s)`。
- 2026-07-04 03:01：`py_compile` 通过：`session_store.py`、`workspace_store.py`、`state_rebuilder.py`、`test_event_store_replay_rebuild.py`。
- 2026-07-04 03:01：LSP diagnostics 对 `session_store.py`、`workspace_store.py`、`state_rebuilder.py`、`test_event_store_replay_rebuild.py` 均为 clean。
- 2026-07-04 03:01：全量回归通过：`python -B -m unittest discover -q`，`Ran 119 tests ... OK`。

### Completion Notes List

- 新增 `read_events_for_session` / `events_path_for_session` / `state_path_for_session`，保持 `<workspace_root>/sessions/<session_id>/events.jsonl` 与 `state.json` 路径规则集中在 storage 层。
- 新增 `SessionNotFoundError`，对不存在的会话事件流明确失败，不生成假空快照。
- 新增 `state_rebuilder.py` 纯折叠逻辑：按 `sequence` 排序重放，`updated_at` 取末条事件 `occurred_at`，不使用当前时间、随机数或 IO。
- `WorkspaceStore.rebuild_state` 读取事件、构建 `SessionStateSnapshot`、幂等覆盖写 `state.json`；测试证明多次重建不修改 `events.jsonl`。
- 快照层不生成 `next_action`、`transition`、`state_change`；`next_actions` 仅来自历史 `next_actions_generated` 事件。
- 测试覆盖 AC1-AC9：确定性三次重建、session_created 初始化、answer/feedback 序列、conflict set/clear、report completed、缺失文件、事件只读、非法 JSON 与缺字段行号错误。
- 状态登记：2026-07-04 13:37，依据复审报告 `_bmad-output/implementation-artifacts/audits/code-review/2-2-event-store-replay-rebuild-review-20260704-1333.md` 的 `PASS` / `Done Eligibility=YES` / `Allowed Status Transition=review -> done`，将 Story、`sprint-status.yaml` 与 `story-index.md` 同步登记为 `done`；P2-1 已在登记中修复，P2-2/P2-3/P2-4 保持 `defer`。

### File List

- `superinterviewer/storage/session_store.py`
- `superinterviewer/storage/state_rebuilder.py`
- `superinterviewer/storage/workspace_store.py`
- `tests/test_event_store_replay_rebuild.py`
- `_bmad-output/implementation-artifacts/stories/2-2-event-store-replay-rebuild.md`
- `_bmad-output/implementation-artifacts/sprint-status.yaml`

### Change Log

- 2026-07-04 03:01：实现 Story 2-2 EventStore replay/state.json rebuild，共享事件读取、纯状态折叠、`WorkspaceStore.rebuild_state` 落盘，以及 AC1-AC9 测试覆盖；Story 状态推进到 `review`。
- 2026-07-04 13:37：状态登记：依据复审 PASS 与 Done Eligibility YES，将 Story/sprint/story-index 从 `review` 登记为 `done`；未修改产品代码或测试。
