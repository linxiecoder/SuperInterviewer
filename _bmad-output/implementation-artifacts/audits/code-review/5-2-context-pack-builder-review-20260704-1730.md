# Story 5-2 Code Review（对抗式审计）

- Story：`5-2-context-pack-builder`
- 审计时间：2026-07-04 17:30
- 审计性质：只读审计，未修改任何文件
- 审计代理模型：Claude Code（GLM-5.2）
- 审计范围：`superinterviewer/context/context_pack_builder.py`、`tests/test_context_pack_builder.py`、Story 文件、File List、前置 5-1 产物与审计、preflight、台账、控制边界 FA-INV-01~10、contraction.md §2.2~2.5

---

## Verdict：CHANGES_REQUESTED

## Done Eligibility：NO

## Done Blockers：`BLOCKED_P1_REPORT_GATE_READS_STATE_FROM_WRONG_SOURCE`

---

## P0：必须阻塞 done 的问题

无。

---

## P1：必须修复后才能 done 的问题

### P1-A：AC4 报告门禁从错误来源读取 `lifecycle_state` / `blocking_issue`（fake 测试掩盖真实数据缺陷）

**证据**

- 实现：`superinterviewer/context/context_pack_builder.py:159-167`（`_ensure_report_allowed` 从 `memory.replay_data` 读取 `lifecycle_state` / `blocking_issue`）；`superinterviewer/context/context_pack_builder.py:170-188`（`_latest_text` / `_latest_value` 在事件行的 `payload` 与顶层键中扫描这两个字段）。
- 5-1 `MemorySlice.replay_data` 实际为**原始事件流**（非重建状态）：`superinterviewer/context/memory_read_adapter.py:142`（`replay_data=events`），`superinterviewer/context/memory_read_adapter.py:133-146`（`read_for_context` 将 `events` 直接放入 `replay_data`，未携带任何 `SessionStateSnapshot`）。
- `lifecycle_state` / `blocking_issue` 是 **state.json 派生字段**，由 `state_rebuilder` 根据事件**类型**推导，而非事件 payload 字段：
  - `superinterviewer/contracts/state.schema.json:11-12, 68, 76`（`lifecycle_state` / `blocking_issue` 是 state 顶层字段）。
  - `superinterviewer/storage/state_rebuilder.py:30-35`（`SessionStateSnapshot.lifecycle_state` / `blocking_issue` 读取自 state 数据）；`state_rebuilder.py:98-99, 129, 145-155`（rebuilder 通过事件**类型**设置 `lifecycle_state="pending_report"` 等，而非从 payload 读取）。
- 真实事件 payload 不含 `lifecycle_state` / `blocking_issue`：`superinterviewer/contracts/fixtures/domain_event_valid.json` 首事件 payload 仅有 `resume_id/path/summary`；`superinterviewer/contracts/events.schema.json` 事件 required 字段为 `schema_version/event_id/event_type/...`，无 `lifecycle_state`。
- 测试用 fake `replay_data` 注入 `{"payload": {"lifecycle_state": "pending_report", "blocking_issue": None}}`：`tests/test_context_pack_builder.py:162-167`。该数据形态在 5-1 真实 `MemoryReadAdapter.read_for_context` 产出中**永不存在**。

**缺陷后果（失败场景）**

当 EPIC 3（`3-6-report-agent-fake-harness` / `3-8-real-model-harness-integration`）或 Runtime 以真实 `MemoryReadAdapter` 产出的 `MemorySlice` 调用 `ContextPackBuilder.build(plan("report"), memory)` 时：
1. `replay_data` 为真实事件流，所有事件 payload 均不含 `lifecycle_state` 键。
2. `_latest_value(memory.replay_data, "lifecycle_state")` 返回 `None`。
3. `_ensure_report_allowed` 判定 `lifecycle_state != "pending_report"` → 抛 `ContextPackBuildError`。
4. 结果：**即使会话真实处于 `pending_report` 且 `blocking_issue=null`，报告上下文永远构建失败**——AC4「允许在 `pending_report` 且 `blocking_issue=null` 时成功构建」的成功路径在真实数据下完全不可用。

**为什么是 P1 而非 P2**

- AC4 是硬性验收标准，明确要求「满足条件时成功构建」，当前实现的成功路径仅对伪造数据生效，对真实数据**永远失败**，等于 AC4 未被满足。
- 本 Story Dev Notes 与 fake 策略允许 fake `MemorySlice`，但 fake 必须反映真实数据形态；此处 fake `replay_data` 注入了真实事件流不会出现的 `lifecycle_state` payload 键，属于审计规则明令禁止的「用 fake 冒充 real」——fake 测试掩盖了真实数据下的功能性缺陷。
- 「不得因为实现看起来合理就放行」：实现逻辑自洽、测试全绿，但与 5-1 真实 `MemorySlice` 接口不匹配。

**台账建议**

新增归属 `5-2` 的 P1 issue（建议 `PHASE-ISSUE-026` 或由状态登记代理分配），状态 `IN_SCOPE_FOR_DEV`，在修复并补真实形态测试后建议 `RESOLVED_PENDING_REVIEW`。`PHASE-ISSUE-001`（PROCESS-GATE-ALL）保持 `OPEN`，本轮不登记 done。

---

## P2：可后续处理但需记录的问题

### P2-1：`context/__init__.py` 未导出 `ContextPackBuilder` / `ContextPack` / `ContextPackBuildError`（与 5-1 模式不一致）

**证据**

- 5-1 在包级导出全部公共符号：`superinterviewer/context/__init__.py:1-20`（`ContextPlan` / `MemoryReadAdapter` / `MemorySlice` 等均导出）。
- 5-2 新增符号未加入 `__init__.py`；Story Completion Notes 显式声明「未修改 `context/__init__.py`」：`_bmad-output/implementation-artifacts/stories/5-2-context-pack-builder.md:189`。
- 下游 `3-1`~`3-7`（EXECUTION）均依赖 `5-2`：`_bmad-output/implementation-artifacts/stories/story-index.md:44-50`。

**影响**：EPIC 3 消费方若按 5-1 既定模式 `from superinterviewer.context import ContextPackBuilder` 引入将失败（需退化为 `from superinterviewer.context.context_pack_builder import ...`）。不阻塞 3-1 preflight（子模块导入可用），但破坏包级接口一致性。

**分类**：`fix-before-next-story`（EPIC 3 是下一波 Story，接口契约一致性应在消费方开工前对齐；修复为在 `__init__.py` 增加三行 re-export，零风险）。

### P2-2：AC8 可追溯性测试偏弱

**证据**：`tests/test_context_pack_builder.py:137`（`self.assertTrue(output["source_refs"])`）仅断言 `source_refs` 非空，未显式断言「每个 fact 的 source_ref 均出现在 `ContextPack.source_refs` 中且可回溯到 `MemorySlice.source_refs`」。实现侧 `superinterviewer/context/context_pack_builder.py:132-141`（`_source_refs_for_facts`）逻辑正确，但测试未独立守护该不变量。

**分类**：`defer`（实现正确，仅为测试加固；不阻塞后续 Story，可在后续测试加固轮次统一处理）。

### P2-3：`question` 任务 `QUESTION_FACT_TYPES` 含 `coverage_plan_generated`

**证据**：`superinterviewer/context/context_pack_builder.py:14`（`QUESTION_FACT_TYPES = frozenset(("resume", "job", "coverage", "coverage_plan_generated"))`）。contraction.md §2.4 出题任务必需上下文为「当前简历、岗位、考点所需片段」（`contraction.md:385`），未列出 `coverage_plan_generated`。

**影响**：`coverage_plan_generated` 是 PlannerAgent 输出事件类型，将其纳入出题上下文属设计选择（可辩护：出题时参考已生成的覆盖计划），但超出 contraction.md §2.4 字面必需集合。非契约违反（仍是 MEMORY，非 FLOW），仅为潜在过度纳入。

**分类**：`defer`（设计决策，建议在后续契约 Story 回收 ContextPack 正式 schema 时一并核对；不阻塞 done 与后续 Story 开工）。

### P2-4：`blocking_issue` 字段缺失被等价为 `null`

**证据**：`superinterviewer/context/context_pack_builder.py:166-167`（`blocking_issue = _latest_value(...)`；`if blocking_issue is not None: raise`）。当事件流中无 `blocking_issue` 键时，`_latest_value` 返回 `None`，被等价为「无阻塞」放行。

**影响**：AC4 字面要求 `blocking_issue=null`；字段缺失与显式 `null` 语义等价是合理但宽松的解释。在真实数据下 `blocking_issue` 本就不在事件 payload（见 P1-A），该路径与 P1-A 同源；P1-A 修复后此语义需重新审定。

**分类**：`fix-before-integration`（影响报告生成集成语义，与 P1-A 同源；在 P1-A 修复时一并明确「缺失 vs null」的语义并补测试）。

### P2-5：`story-index.md` 状态快照滞后

**证据**：`_bmad-output/implementation-artifacts/stories/story-index.md:55` 显示 `5-2-context-pack-builder` 状态为 `ready-for-dev`；而 Story 正文 `_bmad-output/implementation-artifacts/stories/5-2-context-pack-builder.md:7` 为 `Status: review`，`_bmad-output/implementation-artifacts/sprint-status.yaml:69` 为 `5-2-context-pack-builder: review`。Story 正文与 sprint-status 已一致，仅为生成索引滞后。

**分类**：`fix-during-status-registration`（按 P2 硬性规则：仅表现为索引快照滞后且正文与 sprint-status 已一致，必须归为此类；不阻塞 `Done Eligibility`）。

---

## P2 Disposition

| P2 | 分类 | 结论 |
| --- | --- | --- |
| P2-1 `__init__.py` 未导出 5-2 符号 | `fix-before-next-story` | EPIC 3 消费方开工前在 `__init__.py` 增补三行 re-export |
| P2-2 AC8 可追溯性测试偏弱 | `defer` | 实现正确，后续测试加固轮次统一处理 |
| P2-3 `question` 含 `coverage_plan_generated` | `defer` | 设计决策，待契约 Story 回收时核对 |
| P2-4 `blocking_issue` 缺失等价 null | `fix-before-integration` | 与 P1-A 同源，P1-A 修复时一并明确语义并补测试 |
| P2-5 `story-index.md` 滞后 | `fix-during-status-registration` | 状态登记阶段刷新索引，不阻塞 done |

所有 P2 均已登记并分类，无 `BLOCKED_P2_TRIAGE_OR_FIX_REQUIRED`。但当前存在 P1-A，故 `Done Eligibility` 仍为 `NO`。

---

## AC Trace Matrix

| AC | 代码证据 | 测试证据 | 判定 |
| --- | --- | --- | --- |
| AC1 出题最小上下文（不含 story_library / 其他考点历史问答） | `context_pack_builder.py:14-15, 91-92, 105-113`（`QUESTION_FACT_TYPES` 不含 `story_card`/`question`/`answer`；`_select_facts` 过滤） | `tests/test_context_pack_builder.py:101-118`（`test_question_context_keeps_resume_job_coverage_and_excludes_story_library`，断言 `story library` 不在输出） | ✅ 满足 |
| AC2 评分最小上下文（当前题目/回答/考点，排除其他题目） | `context_pack_builder.py:16-17, 93-94, 120-125`（`FEEDBACK_FACT_TYPES` + `_fact_matches_scope` 按 `current_question_id`/`current_answer_id` 过滤） | `tests/test_context_pack_builder.py:120-138`（`test_feedback_context_keeps_current_question_answer_coverage_only`，断言 `unrelated question` 不在输出） | ✅ 满足 |
| AC3 冲突最小上下文（片段化 + source_refs，拒绝整份原文） | `context_pack_builder.py:18-19, 95-96, 150-156`（`_ensure_conflict_facts_are_fragmented` 校验 summary 非空且 span 有效，否则抛 `ContextPackBuildError`） | `tests/test_context_pack_builder.py:140-158`（`test_conflict_context_requires_fragmented_source_refs`，`whole_story` 场景断言抛异常） | ✅ 满足（策略=拒绝异常，与 Dev Record `5-2-...md:164` 一致） |
| AC4 报告门禁（`pending_report` 且 `blocking_issue=null` 才允许，否则抛异常） | `context_pack_builder.py:20-21, 97-98, 159-167`（`_ensure_report_allowed`） | `tests/test_context_pack_builder.py:160-184`（`test_report_context_requires_pending_report_without_blocking_issue`，pass + block 两场景） | ❌ **不满足**（见 P1-A：真实数据下 `lifecycle_state`/`blocking_issue` 不在 `replay_data` 事件 payload，成功路径永不触发；fake 测试数据形态不真实） |
| AC5 故事沉淀最小上下文（含 `default_review_status="unreviewed"`） | `context_pack_builder.py:22-23, 99-100, 202-209`（`_default_review_status`） | `tests/test_context_pack_builder.py:186-201`（`test_story_card_context_marks_default_review_status_unreviewed`） | ✅ 满足 |
| AC6 不主动读取完整故事库 | `context_pack_builder.py:64-79`（`build` 仅消费传入 `memory`；`question` 分支 `QUESTION_FACT_TYPES` 不含 `story_card`）；`context_pack_builder.py:7`（仅 import 类型，不 import `storage`/`MemoryReadAdapter`） | `tests/test_context_pack_builder.py:101-118`（story_card 被排除）+ `tests/test_context_pack_builder.py:221-227`（源码不含 `storage`/`MemoryReadAdapter`） | ✅ 满足 |
| AC7 禁止流程字段（无 `next_action`/`transition`/`state_change`） | `context_pack_builder.py:13, 78, 221-235`（`FORBIDDEN_FIELDS` + `_ensure_no_forbidden_fields` 递归扫描 `to_dict()`） | 每个测试均调用 `assert_no_forbidden_keys`（`tests/test_context_pack_builder.py:85-97, 118, 138, 158, 184, 201`） | ✅ 满足 |
| AC8 来源可追溯（复用 `MemorySlice.source_refs`，每片段有 source_refs） | `context_pack_builder.py:132-141`（`_source_refs_for_facts` 复用 `memory.source_refs`）+ `context_pack_builder.py:144-147`（`_ensure_facts_have_refs`） | `tests/test_context_pack_builder.py:137`（`assertTrue(output["source_refs"])`） | ⚠️ 满足但测试偏弱（见 P2-2） |
| AC9 未知 task_type 拒绝（含 `coverage_plan`/`next_actions`） | `context_pack_builder.py:26-32, 82-86`（`ContextTaskType` 枚举仅 5 值；`_parse_task_type` 抛 `ContextPackBuildError`） | `tests/test_context_pack_builder.py:214-219`（`coverage_plan`/`next_actions`/`unexpected_task` 均断言抛异常） | ✅ 满足 |
| AC10 构建结果确定性 | `context_pack_builder.py:64-79`（纯函数，无 IO，输入决定输出） | `tests/test_context_pack_builder.py:203-213`（两次 `build` 输出相等） | ✅ 满足 |
| AC11 不做二次记忆读取旁路 | `context_pack_builder.py:7`（仅 import `ContextPlan`/`MemoryFact`/`MemorySlice`/`SourceRef` 类型）+ `build(plan, memory)` 签名 | `tests/test_context_pack_builder.py:221-227`（`test_builder_does_not_import_storage_or_memory_read_adapter`） | ✅ 满足 |

---

## Boundary Check（FA-INV-01 ~ FA-INV-10）

| 不变量 | 核对结论 | 证据 |
| --- | --- | --- |
| FA-INV-01~05（Runtime/Agent/Tool 边界） | ✅ 不冲突 | 5-2 不实现 Runtime/Agent/Tool；`build` 只消费 `ContextPlan`+`MemorySlice` |
| FA-INV-06 Memory 只拥有 MEMORY，不拥有 FLOW | ✅ 一致 | `ContextPack` 字段为 `task_type`/`facts`/`source_refs`/`scope_summary`/`default_review_status`，无 `next_action`/`transition`/`state_change`；`context_pack_builder.py:13, 221-235` 递归兜底 |
| FA-INV-07 框架输出降级 | ✅ 不冲突 | 5-2 产出 `ContextPack`（上下文，非框架输出 AgentDraft/ToolResult/ReviewResult） |
| FA-INV-08 Agent 不依赖 Runtime 实现 | ✅ 一致 | `build` 不 import `runtime/`/`agents/`/`tools/` |
| FA-INV-09 `events.jsonl` 是事实源，`state.json` 可重建 | ⚠️ 接口缺口 | 5-2 不直接接触 events.jsonl/state.json，只消费 5-1 `MemorySlice`；但 AC4 需要 `lifecycle_state`/`blocking_issue`（state.json 派生字段），而 5-1 `MemorySlice.replay_data` 仅含原始事件、未携带 state 摘要 → 见 P1-A |
| FA-INV-10 无自由检索 | ✅ 一致 | `ContextPackBuilder` 是防止 Agent 绕过读 Memory 的闸门；`build` 仅接收 `memory` 参数，不读 storage（AC11 测试守护） |
| 禁止流程字段 | ✅ 一致 | 见 AC7 |
| 无 `storage/` import | ✅ 一致 | `context_pack_builder.py:7`；测试 `test_builder_does_not_import_storage_or_memory_read_adapter` 守护 |
| 不实现 Agent 业务逻辑 | ✅ 一致 | `report`/`story_card` 分支只做筛选与前置状态校验，不生成报告/故事卡片正文 |

**边界结论**：除 FA-INV-09 相关的 AC4 接口缺口（P1-A）外，控制边界全部一致。

---

## Test Evidence

| 测试命令 | 结果 | 证据 |
| --- | --- | --- |
| `python -B -m unittest tests.test_context_pack_builder -v` | `Ran 7 tests ... OK` | 7/7 通过，覆盖 AC1~AC11 各分支 |
| `python -B -m unittest tests.test_context_pack_builder tests.test_memory_read_adapter tests.test_event_store_append tests.test_event_store_replay_rebuild -q` | `Ran 32 tests ... OK` | 5-2 + 上游 5-1/2-1/2-2 聚焦回归通过，无回归 |
| `python -B -m unittest discover -q` | `Ran 132 tests ... OK` | 全量回归通过 |
| `python -B -m compileall -q superinterviewer/context tests/test_context_pack_builder.py` | 退出 0 | 字节码编译通过 |
| `git diff --check` | 退出 0 | 仅 LF/CRLF warning，无 whitespace error |

**测试质量评估**：

- 成功路径：5 种 task_type 均有成功构建测试（AC1~AC5）。
- 失败路径：`conflict` 未片段化、`report` 阻塞、未知 `task_type` 均有抛异常测试。
- 边界路径：禁用字段递归扫描、确定性、无旁路读取均有覆盖。
- **缺口**：`report` 成功/失败测试均使用不真实的 `replay_data` 形态（注入 `lifecycle_state`/`blocking_issue` 到事件 payload），未反映 5-1 真实 `MemorySlice` 形态 → 见 P1-A。这是「只测实现细节而没测真实行为」的典型表现。

---

## Status Consistency

| 项 | 值 | 一致性 |
| --- | --- | --- |
| Story 正文 Status | `review`（`5-2-context-pack-builder.md:7`） | — |
| `sprint-status.yaml` | `5-2-context-pack-builder: review`（`sprint-status.yaml:69`） | ✅ 与正文一致 |
| Dev Agent Record | 完整（Agent Model / Conditional Preflight Triage / Story Issue IDs / Issue Handling Summary / Debug Log / Completion Notes / File List / Suggested Ledger Status Changes / Change Log），`5-2-context-pack-builder.md:139-205` | ✅ 齐全 |
| File List | `context_pack_builder.py` + `test_context_pack_builder.py` + Story + sprint-status，`5-2-context-pack-builder.md:191-196` | ✅ 与实测产物一致（两个新文件均存在） |
| `story-index.md` | `ready-for-dev`（`story-index.md:55`） | ❌ 滞后（见 P2-5，`fix-during-status-registration`） |
| 前置 5-1 状态 | `done`（`sprint-status.yaml:68`） | ✅ 前置满足 |
| 前置 5-1 产物 | `memory_read_adapter.py` / `__init__.py` / 测试 / 复审 / done-registration 均实测在位 | ✅ 满足开工前置 |
| 台账 `PHASE-ISSUE-001` | `OPEN`（PROCESS-GATE-ALL，仅约束 done-registration） | ✅ 本轮不触发，保持 `OPEN` 正确 |

**一致性结论**：Story 正文 / sprint-status / Dev Agent Record / File List 一致；`story-index.md` 为生成索引滞后（P2-5，不阻塞）。前置依赖 5-1 状态与产物齐全。

---

## Required Fixes（给修复代理的最小修复清单）

1. **P1-A（必须修复）**：修正 AC4 报告门禁的 `lifecycle_state` / `blocking_issue` 数据来源。任选其一并保持测试与实现一致：
   - **方案 1（推荐）**：与 5-1 协调，在 `MemorySlice` 增加 `state_summary`（或携带 `SessionStateSnapshot`）字段，5-2 从该字段读取 `lifecycle_state` / `blocking_issue`；需新建台账 issue 追溯 5-1 接口扩展（属跨 Story 变更，须走 ledger）。
   - **方案 2**：5-2 `build` 增加可选 `state_summary` 参数（保持纯函数），由 Runtime 在调用前传入重建状态；`build` 不自行调用 `state_rebuilder`（避免越权与旁路）。
   - 无论哪种方案，**必须将测试的 fake `replay_data` 改为真实事件形态**（payload 不含 `lifecycle_state`），并通过 `state_summary` 或等价渠道提供状态，使测试反映真实数据流，消除「fake 冒充 real」。
2. **P2-1（建议在 P1-A 修复时一并处理）**：在 `superinterviewer/context/__init__.py` 增补 `ContextPackBuilder` / `ContextPack` / `ContextPackBuildError` 的 re-export，与 5-1 包级导出模式对齐。
3. **P2-4**：P1-A 修复后明确 `blocking_issue` 「字段缺失 vs 显式 null」的语义，补对应测试。
4. **P2-5**：状态登记阶段刷新 `story-index.md` 的 5-2 状态。

> P2-2、P2-3 可 `defer`，不阻塞本轮修复。

---

## Status Registration Handoff

- **Story Key**：`5-2-context-pack-builder`
- **Review Verdict**：`CHANGES_REQUESTED`
- **Done Eligibility**：`NO`
- **P0 Count**：0
- **P1 Count**：1（P1-A：报告门禁从错误来源读取 `lifecycle_state` / `blocking_issue`，fake 测试掩盖真实数据缺陷）
- **P2 Count**：5（P2-1 `fix-before-next-story`；P2-2 `defer`；P2-3 `defer`；P2-4 `fix-before-integration`；P2-5 `fix-during-status-registration`）
- **P2 Disposition Summary**：
  - P2-1 → `fix-before-next-story`
  - P2-2 → `defer`
  - P2-3 → `defer`
  - P2-4 → `fix-before-integration`
  - P2-5 → `fix-during-status-registration`
- **Blocking Codes**：`BLOCKED_P1_REPORT_GATE_READS_STATE_FROM_WRONG_SOURCE`
- **Allowed Status Transition**：`none`

> 依据硬性判定规则：存在 P1，`Verdict` 必须为 `CHANGES_REQUESTED`，`Done Eligibility` 必须为 `NO`，`Allowed Status Transition` 必须为 `none`。状态登记代理**不得**将 5-2 登记为 `done`；须保持 `review`，待 P1-A 修复并复审 `PASS` 且 `Done Eligibility=YES` 后方可推进 `review -> done`。`PHASE-ISSUE-001` 保持 `OPEN`。

---

## Ledger Issue Review

| Issue ID | 归属 Story | 当前状态 | 本轮处理 | 证据 | 台账建议更新 |
| --- | --- | --- | --- | --- | --- |
| `PHASE-ISSUE-001` | `PROCESS-GATE-ALL` | `OPEN` | 不触发（本轮只到 review，不登记 done） | `5-2-context-pack-builder.md:152,158,200`；preflight `5-2-...-preflight-...:48` | 保持 `OPEN`；后续 `review -> done` 登记时必须引用本审计的 `CHANGES_REQUESTED`/`Done Eligibility=NO` 与修复后复审的 `PASS`/`Done Eligibility=YES` |
| **新增 P1-A**（建议 `PHASE-ISSUE-026` 或由登记代理分配） | `5-2-context-pack-builder` | 新增 | 本审计识别，dev 未处理 | `context_pack_builder.py:159-167, 170-188`；`memory_read_adapter.py:142`；`state.schema.json:11-12`；`state_rebuilder.py:30-35, 129-155`；`tests/test_context_pack_builder.py:162-167` | 新建为 `IN_SCOPE_FOR_DEV`（P1，阻断 done）；修复并补真实形态测试后建议 `RESOLVED_PENDING_REVIEW` |

**台账判定**：

- 阻断问题（P1-A）未处理 → 不得 `PASS`，不得登记 `done`。
- `PHASE-ISSUE-001` 与当前 Story 无直接归属，按规则标为跟踪项（不要求 5-2 本轮修复），保持 `OPEN`。
- Story 声称「无归属 5-2 的台账 issue」（`5-2-context-pack-builder.md:157`）在本审计前成立，但本审计新发现 P1-A，须新建台账 issue 登记。

---

## 结论

`Verdict：CHANGES_REQUESTED`。`Done Eligibility：NO`。存在 1 个 P1（AC4 报告门禁从 `memory.replay_data` 事件 payload 读取 state 派生字段 `lifecycle_state`/`blocking_issue`，fake 测试数据形态不真实，掩盖了真实数据下报告成功路径永不触发的缺陷）。需修复 P1-A 并补真实形态测试后复审，方可推进 `review -> done`。5 个 P2 均已登记并分类。
