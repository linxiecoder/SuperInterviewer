# Story 5-1 Code Review — MemoryReadAdapter 只读事实、source_refs 与重放数据

- Review Date：2026-07-04 16:02 (Asia/Shanghai)
- Story Key：`5-1-memory-read-adapter`
- Reviewer：bmad-code-review (adversarial, read-only)
- Spec / Story File：`_bmad-output/implementation-artifacts/stories/5-1-memory-read-adapter.md`
- Baseline Commit：`ff2c55043a22ccad9d5dafa7212243cb8c28e65c`（story frontmatter）
- Diff Source：File List 中三个新增未跟踪文件（`superinterviewer/context/__init__.py`、`superinterviewer/context/memory_read_adapter.py`、`tests/test_memory_read_adapter.py`），全文作为新增 diff 审计（约 495 行，未超 3000 行分块阈值）。
- 上游前置：`2-1-event-store-append`（done）、`2-2-event-store-replay-rebuild`（done）——产物已存在并核验。
- 权威契约来源：`final-architecture-v1.md` FA-INV-01~10、`contraction.md` §2.3/§2.5、`epics_v2-1.md` EPIC 5、`common_types.schema.json`、`events.schema.json`。

---

## Verdict：CHANGES_REQUESTED

存在 1 个 P1（契约发散 + 合法输入崩溃），不满足 `Verdict：PASS` 的硬性条件（无 P0/P1 且测试证据完整）。

## Done Eligibility：NO

## Done Blockers

- `BLOCKED_SOURCE_TYPE_ENUM_DIVERGES_FROM_CONTRACT`（P1-A）

---

## P0：必须阻塞 done 的问题

无。

## P1：必须修复后才能 done 的问题

### P1-A：`ALLOWED_SOURCE_TYPES` 与 0-1 契约 `SourceRef.source_type` 枚举发散，`read_for_context` 对合法 DomainEvent 崩溃

**证据**

- 实现：`superinterviewer/context/memory_read_adapter.py:14`
  ```python
  ALLOWED_SOURCE_TYPES: Final = frozenset(("session", "question", "answer", "feedback", "report", "story_card"))
  ```
  仅 6 个值。
- 契约（0-1，done）：`superinterviewer/contracts/common_types.schema.json:42-54`，`SourceRef.source_type` 枚举为 9 个值：
  `resume`、`job`、`session`、`question`、`answer`、`feedback`、`report`、`story_card`、`tool_result`。
- 事件契约（0-2，done）：`superinterviewer/contracts/events.schema.json:240-245` 规定 `source_refs` 项引用 `common_types.schema.json#/$defs/SourceRef`；§`x-source-refs-policy`（15-34 行）对 `session_created`/`question_created`/`answer_submitted`/`feedback_generated`/`next_actions_generated` 等强制 `required_non_empty`。
- 崩溃路径：`memory_read_adapter.py:192-209`（`_source_ref_from_json`）在 `source_type not in ALLOWED_SOURCE_TYPES` 时 `raise MemorySliceContractError("source_type", "is not allowed")`（198-199 行）。
  - 当一个 in-scope 事件（例如 `question_created`）的 `source_refs` 含 `source_type="resume"`（合法，指向简历来源）时，`read_for_context` → `_fact_from_event`（169-179）→ `_source_refs_from_event`（182-189）→ `_source_ref_from_json`（192-209）抛 `MemorySliceContractError`。
  - `read_state`（120-123）与 `read_events`（125-129）不解析 `source_refs`，不触发；只有 `read_for_context` 崩溃。

**为何阻断 done**

- 这是“在合法 DomainEvent 上崩溃”的正确性缺陷，不是风格问题。任何用 `resume`/`job`/`tool_result` 作为 `source_type` 的 in-scope 事件都会让 `read_for_context` 不可用。
- Story Dev Notes §“可修改/新增的文件位置”第 73 行明确要求：“若上游 0-1（Common Types）/0-5 等契约 Story 已产出 … `SourceRef` 数据类定义（例如放在 `superinterviewer/contracts/`），必须复用；本 Story 不应自行定义第二套不一致的 `SourceRef` 结构。” 5-1 自定义 `SourceRef` 字段集合（5 字段）与契约一致，但 `source_type` 枚举从 9 值收窄到 6 值，构成“第二套不一致的 `SourceRef` 结构”，违反该硬性约束。
- AC5 列举的 6 个 `source_type` 与 0-1 契约的 9 值存在字面冲突；Story 未在 Dev Agent Record 或 Ledger 中披露该收窄，也未取得架构/产品签字（与 `PHASE-ISSUE-003` 处理声明“沿用 0-1 当前 5 字段契约”不一致——字段数一致但枚举被收窄）。
- 测试未覆盖：`tests/test_memory_read_adapter.py:113-124`（`source_type_for`）只产出 `session`/`question`/`answer`/`feedback` 四个值，从未构造 `resume`/`job`/`tool_result` 的 `source_ref`，缺陷路径无测试证据。

**修复方向（给修复代理）**

二选一，并补充测试：
1. 将 `ALLOWED_SOURCE_TYPES` 对齐 0-1 契约 9 值枚举（推荐，消除发散）；或
2. 若产品/架构确认 memory 读路径只暴露 6 类来源，则在 `_source_ref_from_json` 中改为“过滤掉排除类型”而非“抛异常”，并保证过滤后每条事实仍至少有一个合规 `SourceRef`（否则按 AC5 拒绝该事实），同时在 Story Dev Notes/Ledger 显式记录该豁免与签字链接。

无论哪种，必须新增覆盖 `resume`/`job`/`tool_result` `source_ref` 的测试用例。

---

## P2：可后续处理但需记录的问题

### P2-1：`next_actions`（复数）流语义字段存在于读输出，禁字段扫描存在盲区（AC6“等价语义字段”未闭环）

**证据**

- 禁字段集合：`memory_read_adapter.py:12` `FORBIDDEN_FIELDS = frozenset(("next_action", "transition", "state_change"))`（仅单数）。
- 扫描函数：`memory_read_adapter.py:247-261`（`_ensure_no_forbidden_fields`）按字面 key 匹配，`next_actions`（复数）不会被命中。
- `SessionState` 快照含 `next_actions` 键：`superinterviewer/storage/state_rebuilder.py:107`（`"next_actions": []` 初值）、`149`（`next_actions_generated` 事件写入）。`read_state`（`memory_read_adapter.py:120-123`）返回的 `SessionStateSnapshot.to_dict()` 含该键。
- `feedback_generated` 事件 payload 含 `next_actions`：`tests/test_memory_read_adapter.py:76`（`"next_actions": ["add metric example"]`）；契约 `events.schema.json:74-83` 将其列为 `feedback_generated` 必填字段。`read_events`（125-129）与 `read_for_context.replay_data`（140）原样回看，包含该字段。
- AC6（Story 正文第 22 行）：“任何层级都不包含 `next_action`、`transition`、`state_change` 字段**或等价语义字段**。” `next_actions`（复数“下一步动作列表”）与单数 `next_action` 语义等价性存在真实歧义。

**判定**

- 控制性契约 `contraction.md` §2.5（400-411 行）forbidden output 字面为 `next_action`、`transition`、`state_change`（3 个单数字段），5-1 已字面满足。
- `next_actions`（复数）来源于 0-3 状态 schema 与 0-2 事件 payload（均 done），非 5-1 引入；AC1（字段级相等）又要求 `read_state` 与 `rebuild_state` 一致，5-1 无法单方面剔除而不违约 AC1/0-3。
- 因此本条不作为 5-1 实现缺陷阻断 done，但 AC6“等价语义字段”未闭环，需架构签字判定 `next_actions` 是否属等价语义：若属，则升级为 P1 并需修订 0-3/AC1/AC6 或在 `read_state`/`read_for_context` 输出侧剥离该字段。
- 影响面：memory/flow 边界在集成（`5-2` ContextPackBuilder、`3-1`~`3-5` Agent 消费 MemorySlice、`1-5`/`7-2` 集成 Story）时会被放大。

**分类**：`fix-before-integration`（影响 `1-5`/`7-2`/`3-x` 等集成与真实 runtime Story，但不阻断 5-1 登记 done）。

### P2-2：`story-index.md` 对 5-1 状态快照滞后

**证据**

- `story-index.md:54`：`5-1-memory-read-adapter` 状态列为 `ready-for-dev`。
- Story 正文 `5-1-memory-read-adapter.md:7`：`Status: review`。
- `sprint-status.yaml:68`：`5-1-memory-read-adapter: review`。
- Story 正文与 sprint-status 已一致（均为 `review`），仅生成索引滞后。

**判定**：按 P2 硬性规则，属当前 Story 状态快照滞后且正文与 sprint-status 已一致，必须分类为 `fix-during-status-registration`，不得分类为 `fix-before-next-story`。不阻断 `Done Eligibility：YES`（前提：无 P0/P1 且其余条件满足——但本案因 P1-A 阻断，整体仍为 NO）。

**分类**：`fix-during-status-registration`。

### P2-3：部分 AC 的失败路径/边界路径测试缺失

**证据**

- AC2 `after_sequence=None`（返回全部事件）未测：`tests/test_memory_read_adapter.py:180-193` 仅覆盖 `after_sequence=2`。
- AC11 `source_ref_policy != "required"` 拒绝未测：`_validate_plan`（`memory_read_adapter.py:150-151`）会拒绝，但 `tests/test_memory_read_adapter.py:222-244` 只测空 `session_id` 与空 `scope`。
- AC11 空 `task_type` 拒绝未测：`_validate_plan:149` 会拒绝，无测试。
- AC9“不主动扩展 scope（不读取其他会话/故事库）”无直接断言：`read_for_context`（131-144）只读 `plan.session_id` 事件并按 scope 过滤，行为正确，但无测试显式断言“未读取其他会话或故事库”。

**判定**：行为实现正确，但测试证据不足。影响 `5-2`（依赖 5-1 的 `ContextPlan` 拒绝语义与 scope 不扩展保证）开工预检的可核验性。

**分类**：`fix-before-next-story`（影响 `5-2-context-pack-builder` 开工预检与契约证据）。

### P2-4：`SourceSpan.start/end` 未校验非负下限

**证据**

- 契约 `common_types.schema.json:71-79` 规定 `span.start`/`end` `minimum: 0`。
- 实现 `memory_read_adapter.py:212-218`（`_span_from_json`）→ `_int`（298-302）只校验为整数且非 bool，不校验 `>= 0`。

**判定**：非阻塞清洁度问题，不影响当前 Story 行为。

**分类**：`defer`。

### P2-5：`_validate_plan` 对 `source_ref_policy` 过度收紧

**证据**

- `memory_read_adapter.py:150-151`：`if plan.source_ref_policy != "required": raise InvalidContextPlanError(...)`。
- AC11（Story 第 27 行）只要求“缺 `session_id` 或 `scope` 为空且未显式声明全量”时拒绝，未要求 `source_ref_policy` 必须为 `"required"`。

**判定**：与 `contraction.md` §2.3 `source_ref_policy` “要求输出可回溯到来源”精神一致，属防御性收紧；但严格于 AC11 字面，可能在 `5-2` 产出其他策略值的 `ContextPlan` 时误拒。

**分类**：`fix-before-next-story`（影响 `5-2` ContextPlan 生产者）。

---

## P2 Disposition

| P2 编号 | 摘要 | 分类 |
| --- | --- | --- |
| P2-1 | `next_actions`（复数）流语义字段读输出未闭环，AC6“等价语义”待架构签字 | `fix-before-integration` |
| P2-2 | `story-index.md:54` 5-1 状态滞后为 `ready-for-dev` | `fix-during-status-registration` |
| P2-3 | AC2 `after_sequence=None`、AC11 `source_ref_policy`/`task_type` 失败路径、AC9 不扩展 scope 缺测试 | `fix-before-next-story` |
| P2-4 | `SourceSpan.start/end` 未校验 `minimum: 0` | `defer` |
| P2-5 | `_validate_plan` 对 `source_ref_policy` 收紧于 AC11 | `fix-before-next-story` |

所有 P2 均已登记并分类为五类之一，无未分类 P2。

---

## AC Trace Matrix

| AC | 代码证据 | 测试证据 | 结论 |
| --- | --- | --- | --- |
| AC1 `read_state`==`rebuild_state` 且不写盘 | `memory_read_adapter.py:120-123`（委托 `rebuild_session_state(read_events_for_session(...))`，不调用 `WorkspaceStore.rebuild_state`，不写 `state.json`）；对照 `workspace_store.py:38-45`（`rebuild_state` 会写 `state.json`） | `tests/test_memory_read_adapter.py:158-178`（断言 `expected==first==second`，`events.jsonl`/`state.json` 不变） | 满足。P1-A 预检推荐路径 (a) 已正确落地 |
| AC2 `read_events` 增量、升序、`None`=全部 | `memory_read_adapter.py:125-129`（`sorted` 按 `sequence`，`after_sequence` 过滤 `>N`，`None` 返回全部） | `tests/test_memory_read_adapter.py:180-193`（`after_sequence=2`→`[3,4,5]`） | 部分满足。`after_sequence=None` 未测（P2-3） |
| AC3 `read_events` 只读 | `memory_read_adapter.py:125-129`（仅 `read_events_for_session`，无写路径） | `tests/test_memory_read_adapter.py:192`（`events.jsonl` 不变） | 满足 |
| AC4 `read_for_context` 按 scope 过滤 | `memory_read_adapter.py:131-144,158-166` | `tests/test_memory_read_adapter.py:195-220`（scope=`question_005`，断言不含 `question text 3`/`q1 answer text`） | 满足 |
| AC5 每事实≥1 `SourceRef`，`source_type` 合规 | `memory_read_adapter.py:169-179,182-209` | `tests/test_memory_read_adapter.py:213,216,265-279` | 部分满足。`source_type` 枚举与 0-1 契约发散（P1-A） |
| AC6 禁止 `next_action`/`transition`/`state_change` | `memory_read_adapter.py:12,247-261` | `tests/test_memory_read_adapter.py:142-154,178,193,220` | 部分满足。字面 3 字段已禁；`next_actions`（复数）“等价语义”未闭环（P2-1） |
| AC7 `replay_data` 回看语义 | `memory_read_adapter.py:140`（`replay_data=events`） | `tests/test_memory_read_adapter.py:217`（`replay_data` event_ids=`["evt_005"]`） | 满足（回看内容）。`replay_data` 含 `next_actions` 见 P2-1 |
| AC8 不存在会话抛 `SessionNotFoundError` | `memory_read_adapter.py:120-123,125-129,131-133`（委托 `read_events_for_session`，默认 `require_existing=True`，`session_store.py:59-64` 抛 `SessionNotFoundError`） | `tests/test_memory_read_adapter.py:246-263`（三方法均断言 `SessionNotFoundError`） | 满足 |
| AC9 不主动扩展 scope | `memory_read_adapter.py:131-144`（仅读 `plan.session_id` 事件并按 scope 过滤，不读其他会话/故事库） | 无直接断言 | 行为正确，测试证据不足（P2-3） |
| AC10 `privacy_class` 透传 | `memory_read_adapter.py:178`（`privacy_class=_text(event,"privacy_class")`） | `tests/test_memory_read_adapter.py:215`（`facts[0].privacy_class=="sensitive"`） | 满足 |
| AC11 不可信 `ContextPlan` 拒绝 | `memory_read_adapter.py:147-155` | `tests/test_memory_read_adapter.py:222-244`（空 `session_id`、空 `scope`） | 部分满足。`source_ref_policy`/`task_type` 失败路径未测（P2-3/P2-5） |

---

## Boundary Check（FA-INV-01 ~ FA-INV-10）

| 不变量 | 结论 | 证据 |
| --- | --- | --- |
| FA-INV-01 Runtime 唯一 CONTROL_PLANE | 通过 | 5-1 不做控制决策；只读适配 |
| FA-INV-02 Runtime 唯一 STATE OWNER | 通过 | 5-1 不拥有状态，只读快照；不写 `state.json`（`memory_read_adapter.py:120-123`） |
| FA-INV-03 Runtime 唯一 FLOW OWNER | 关注 | `read_state` 返回的快照含 `next_actions`（`state_rebuilder.py:107,149`），`read_events`/`replay_data` 含 `feedback_generated.next_actions`。memory 读路径回看了 flow 语义字段，见 P2-1。未自行生成 flow 指令 |
| FA-INV-04 Agent Layer 只 EXECUTION | N/A | 本 Story 不涉及 Agent |
| FA-INV-05 Tool Router 只 TOOL ACCESS | N/A | 本 Story 不涉及 Tool |
| FA-INV-06 Memory Layer 只 MEMORY | 通过（带关注） | 5-1 只产 facts/source_refs/replay_data；不返回 `next_action`/`transition`/`state_change`（字面）。`next_actions`（复数）见 P2-1 |
| FA-INV-07 Policy 由 Runtime 强制 | N/A | 本 Story 不执行 Policy |
| FA-INV-08 框架输出先降级为 Draft/ToolResult/ReviewResult | N/A | 5-1 输出 `MemorySlice`，非 Agent 框架输出 |
| FA-INV-09 `events.jsonl` 事实源，`state.json` 可重建快照 | 通过 | `read_state` 不写 `state.json`，`read_events` 只读 `events.jsonl`；AC1 测试断言两文件不变（`tests/test_memory_read_adapter.py:176-177`） |
| FA-INV-10 `blocking_issue=fact_conflict` 正交阻塞 | N/A | 本 Story 不触碰生命周期/阻塞标记 |

**依赖方向**：`memory_read_adapter.py:7-9` 仅 import `superinterviewer.storage.event_validation`/`session_store`/`state_rebuilder`，不依赖 `agents/`/`tools/`/`runtime/`，符合 `mvp_execution_design.md` §3.3 `runtime -> context -> storage` 方向。Grep 确认仅 `context/__init__.py` 自引用，`agents/fake_harness.py` 未 import 本模块。无越界。

**fake/stub/real 策略**：实现为 real 读逻辑，构建于 2-1/2-2 real 存储之上；测试用 `tempfile.TemporaryDirectory()`+真实 `SessionStore.append_event` 写入（非 mock），`ContextPlan` 用 fake dataclass。与 Dev Notes 一致，无 fake 冒充 real。

---

## Test Evidence

命令与结果（本审计只读复跑，未修改任何文件）：

| 命令 | 结果 |
| --- | --- |
| `python -B -m unittest tests.test_memory_read_adapter -q` | `Ran 6 tests ... OK` |
| `python -B -m unittest tests.test_memory_read_adapter tests.test_event_store_append tests.test_event_store_replay_rebuild -q` | `Ran 25 tests ... OK`（2-1/2-2/5-1 聚焦回归） |
| `python -B -m unittest discover -q` | `Ran 125 tests ... OK`（全量回归） |

Dev Agent Record 声称的 `py_compile`、LSP clean、`check-no-excuse-rules.py` 未由本审计复跑（只读审计范围内未触发），但测试证据与 Story 记录一致。

**测试质量评估**

- 成功路径：AC1/AC4/AC5/AC8/AC10 覆盖。
- 失败路径：AC8（缺会话）、AC11（空 session_id/scope）、AC5（空 source_refs，`tests/test_memory_read_adapter.py:265-279`）覆盖。
- 边界路径：AC2 `after_sequence=2` 覆盖；`after_sequence=None`、`source_ref_policy`/`task_type` 失败、AC9 不扩展 scope 缺失（P2-3）。
- 测试以行为为主（断言输出结构、文件不变、异常类型），未陷入纯实现细节。`assert_no_forbidden_keys`（`tests/test_memory_read_adapter.py:142-154`）为契约兜底行为测试。
- 未发现用 fake 冒充 real：fixture 用真实 `append_event` 写入临时目录。

---

## Status Consistency

| 项 | 值 | 一致性 |
| --- | --- | --- |
| Story 正文 `Status` | `review`（`5-1-memory-read-adapter.md:7`） | — |
| `sprint-status.yaml` | `5-1-memory-read-adapter: review`（`:68`） | 与正文一致 ✓ |
| Dev Agent Record | 完整（Agent Model=GPT-5 Codex；Preflight、Issue Handling、Debug Log、File List、Change Log 齐全） | 与正文一致 ✓ |
| File List | 5 项：`context/__init__.py`、`context/memory_read_adapter.py`、`tests/test_memory_read_adapter.py`、Story 文件、`sprint-status.yaml` | 全部存在 ✓ |
| `story-index.md` | `5-1: ready-for-dev`（`:54`） | 滞后（P2-2，`fix-during-status-registration`） |
| 测试证据 | 6/25/125 全绿 | ✓ |
| P0/P1 | P1-A ×1 | 阻断 done |

**Story Index 一致性判定**：`story-index.md` 仅表现为当前 Story 状态快照滞后（生成索引未同步 5-1 推进到 `review`），Story 正文与 `sprint-status.yaml` 已一致，不影响真实执行门禁（5-1 的依赖前置 2-1/2-2 已 done，下游 5-2 依赖 5-1 落地而非 story-index 行）。按硬性规则分类 `fix-during-status-registration`。

---

## Required Fixes（给修复代理的最小修复清单）

1. **P1-A（阻断）**：将 `memory_read_adapter.py:14` `ALLOWED_SOURCE_TYPES` 对齐 0-1 契约 `common_types.schema.json:42-54` 的 9 值枚举；或在 `_source_ref_from_json`（192-209）改为过滤排除类型而非抛异常（须保证每事实仍≥1 合规 `SourceRef`，并在 Dev Notes/Ledger 记录豁免与签字）。新增覆盖 `resume`/`job`/`tool_result` `source_ref` 的测试用例（含 in-scope 事件触发 `read_for_context` 的成功与拒绝路径）。
2. **P2-3（建议与 P1-A 同批）**：补 `after_sequence=None`、`source_ref_policy != "required"`、空 `task_type`、AC9 不扩展 scope 的测试。
3. **P2-5**：确认 `_validate_plan:150-151` 对 `source_ref_policy` 的收紧是否与 5-2 契约一致；若不一致，放宽或显式记录。
4. **P2-1（集成前）**：提请架构签字 `next_actions`（复数）是否属 AC6“等价语义字段”；据结论在 `read_state`/`read_for_context` 输出侧处理或修订 AC6/0-3。
5. **P2-4（可 defer）**：`_span_from_json`/`_int` 增加 `start`/`end >= 0` 校验。
6. **P2-2（状态登记阶段）**：状态登记时同步 `story-index.md:54` 5-1 行。

---

## Ledger Issue Review

| Issue ID | Story 声称 | 证据 | 判定 |
| --- | --- | --- | --- |
| `PHASE-ISSUE-025` 子项 (b) | source_refs 非空策略校验，`IN_SCOPE_FOR_DEV`→`RESOLVED_PENDING_REVIEW` | `memory_read_adapter.py:170-172`（`_fact_from_event` 在 `source_refs` 为空时抛 `MemorySliceContractError`）；`tests/test_memory_read_adapter.py:265-279` 覆盖 | 建议对 5-1 范围内子项 (b) 标 `RESOLVED_PENDING_REVIEW` |
| `PHASE-ISSUE-025` 子项 (a) | 顶层未知字段拒绝未修，`DEFERRED` | 5-1 未修改 `event_validation.py`；在 `SourceRef` 输出侧要求严格 5 字段集合（`memory_read_adapter.py:13,195`） | 保持 `DEFERRED`（目标后续集成/EPIC 3） |
| `PHASE-ISSUE-003` | `SourceRef` 5 字段契约不扩展，`OPEN/DEFERRED` | `SourceRef` 字段集合（`memory_read_adapter.py:44-59`）与契约 5 字段一致；**但 `source_type` 枚举从 9 值收窄到 6 值（P1-A），Story 未披露** | 不得标 `RESOLVED`。建议保持 `OPEN`，并以 P1-A 为由要求补充枚举对齐与签字证据后再判 |
| `PHASE-ISSUE-001` | done 登记证据标准门禁，`OPEN` | 本轮仅推进到 `review`，未登记 `done` | 保持 `OPEN`，目标 5-1 后续 `done registration` |

**是否允许状态进入 done**：不允许（P1-A 阻断）。

**台账建议更新**

- `PHASE-ISSUE-025` 子项 (b)：`RESOLVED_PENDING_REVIEW`（5-1 范围内）。
- `PHASE-ISSUE-025` 子项 (a)：维持 `DEFERRED`。
- `PHASE-ISSUE-003`：维持 `OPEN`，并新增子项记录“5-1 `source_type` 枚举收窄（6 vs 9）”，绑定 P1-A 修复后再判。
- `PHASE-ISSUE-001`：维持 `OPEN`。

---

## Status Registration Handoff

- Story Key：`5-1-memory-read-adapter`
- Review Verdict：`CHANGES_REQUESTED`
- Done Eligibility：`NO`
- P0 Count：0
- P1 Count：1
- P2 Count：5
- P2 Disposition Summary：
  - P2-1 `next_actions`（复数）AC6 等价语义未闭环 → `fix-before-integration`
  - P2-2 `story-index.md:54` 状态滞后 → `fix-during-status-registration`
  - P2-3 AC2/AC9/AC11 失败与边界路径测试缺失 → `fix-before-next-story`
  - P2-4 `SourceSpan` 非负下限未校验 → `defer`
  - P2-5 `_validate_plan` `source_ref_policy` 收紧 → `fix-before-next-story`
- Blocking Codes：`BLOCKED_SOURCE_TYPE_ENUM_DIVERGES_FROM_CONTRACT`
- Allowed Status Transition：`none`

（因 `Verdict != PASS` 且 `Done Eligibility = NO` 且 `P1 Count = 1`，按硬性规则不得写 `review -> done`。）

---

## 审计声明

- 本次审计只读，未修改任何文件。
- 所有证据均使用 `file_path:line_number`。
- 未因实现“看起来合理”放行：P1-A 为合法输入崩溃，P2-1 为核心契约红线歧义，均未放行。
