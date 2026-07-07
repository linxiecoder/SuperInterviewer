# Story 5-2 开工预检报告（Preflight）

- Story：`5-2-context-pack-builder`
- 预检时间：2026-07-04 17:10
- 预检性质：只读审计，除本报告外未修改任何文件
- Verdict：**GO**

---

## Verdict

**GO**

- 前置 Story `5-1-memory-read-adapter` 已 `done`，产物（`memory_read_adapter.py` / `__init__.py` / 测试 / 复审 / done-registration）实测在位。
- 台账无任何 P0/P1/P2 issue 归属 `5-2`；`PHASE-ISSUE-001` 为 `PROCESS-GATE-ALL`，仅约束 done-registration 证据标准，不阻塞 dev 开工。
- 控制边界（MEMORY_LAYER / FA-INV-06 / FA-INV-09 / 禁止流程字段 / 无自由检索）与 `final-architecture-v1.md` 一致。
- `MemorySlice` / `ContextPlan` / `SourceRef` 字段已在 5-1 落地且稳定，5-2 可直接 import 复用。

---

## Story（目标 Story 元信息）

| 项 | 值 |
| --- | --- |
| Story Key | `5-2-context-pack-builder` |
| 标题 | ContextPackBuilder 最小上下文构建 |
| 所属 EPIC | E-05 Memory & Context System |
| 控制边界 | MEMORY_LAYER |
| 依赖前置 | `5-1-memory-read-adapter`（强依赖）；间接依赖 `2-1`/`2-2`（经 5-1 的 MemorySlice 封装） |
| Status（sprint-status.yaml） | `ready-for-dev`（`_bmad-output/implementation-artifacts/sprint-status.yaml:69`） |
| fake/stub/real 策略 | real 纯函数 `ContextPackBuilder.build`；测试可用固定 fixture + fake ContextPlan / fake MemorySlice；不需 real Runtime |
| 可修改文件位置 | 新增 `superinterviewer/context/context_pack_builder.py`；可 import 5-1 的 `MemorySlice` 类型；不得 import `storage/` |
| 不得越过边界 | 不返回 `next_action`/`transition`/`state_change`；`build()` 内不得 import storage 或再调用 MemoryReadAdapter；不实现 Agent 业务逻辑 |

> 注：命令参数模板中 `Story：0-8-cli-view-model-schema` 为模板残留占位，实际目标 Story 为 `5-2-context-pack-builder`（命令 `ARGUMENTS` 头部已明确指定）。

---

## Blocking Items

按 P0/P1/P2 分级。**本 Story 无阻断项。**

| 级别 | Issue ID | 归属 Story | 状态 | 是否阻断 5-2 开工 | 说明 |
| --- | --- | --- | --- | --- | --- |
| P0 | — | — | — | — | 无 |
| P1 | — | — | — | — | 无（台账无 P1 归属 5-2） |
| P2 | — | — | — | — | 无（台账无 P2 归属 5-2） |
| PROCESS-GATE | `PHASE-ISSUE-001` | `PROCESS-GATE-ALL` | `OPEN` | 否（仅约束 done-registration） | 触发时机为「每个 Story 的 done registration」，5-2 本轮只推进到 dev，不登记 done；不阻塞开工（`phase-issue-ledger.md:26`） |

---

## Preconditions Checked（前置 Story 状态与产物证据）

### 5-1-memory-read-adapter（直接前置，强依赖）

| 检查项 | 结论 | 证据 |
| --- | --- | --- |
| Status | `done` | `_bmad-output/implementation-artifacts/sprint-status.yaml:68`；`_bmad-output/implementation-artifacts/stories/story-index.md:54` |
| Story Dev Agent Record 已填写 | 是 | `_bmad-output/implementation-artifacts/stories/5-1-memory-read-adapter.md:130-228`（Agent Model / Review Follow-ups / Issue Handling / Debug Log / Completion Notes / File List / Change Log 齐全） |
| File List 已填写 | 是 | `_bmad-output/implementation-artifacts/stories/5-1-memory-read-adapter.md:216-222` |
| 实现产物存在 | 是 | `superinterviewer/context/memory_read_adapter.py`（实测 309 行，含 `MemoryReadAdapter` / `MemorySlice` / `ContextPlan` / `SourceRef` 定义）；`superinterviewer/context/__init__.py` |
| 测试产物存在 | 是 | `tests/test_memory_read_adapter.py`（实测存在） |
| 复审报告存在且 PASS | 是 | `_bmad-output/implementation-artifacts/audits/code-review/5-1-memory-read-adapter-re-review-20260704-1633.md`（实测存在，`PASS` / `Done Eligibility=YES`） |
| done-registration 报告存在 | 是 | `_bmad-output/implementation-artifacts/audits/status/5-1-memory-read-adapter-done-registration-20260704-1703.md`（实测存在） |
| `MemorySlice` 字段稳定 | 是 | `superinterviewer/context/memory_read_adapter.py:82-97`（`facts` / `source_refs` / `summaries` / `replay_data` / `privacy_class` 五字段，与 contraction.md §2.5 一致） |
| `ContextPlan` 字段稳定 | 是 | `superinterviewer/context/memory_read_adapter.py:110-115`（`session_id` / `task_type` / `scope` / `source_ref_policy`，与 contraction.md §2.3 一致） |
| `SourceRef` 9 值枚举对齐 0-1 | 是 | `superinterviewer/context/memory_read_adapter.py:14-16`（`ALLOWED_SOURCE_TYPES` 9 值），与 5-1 P1-A 修复一致（`5-1-memory-read-adapter.md:138`） |
| 禁用流程字段防御 | 是 | `superinterviewer/context/memory_read_adapter.py:12,249-263`（`FORBIDDEN_FIELDS` + `_ensure_no_forbidden_fields` 递归扫描） |

**结论**：5-1 状态 `done` + 产物齐全 + 字段签名稳定 → **满足 5-2 开工前置**。无 `BLOCKED_PREDECESSOR_STATUS`、无 `BLOCKED_PREDECESSOR_ARTIFACTS`。

### 2-1 / 2-2（间接前置，经 5-1 封装）

- `2-1-event-store-append`：`done`（`sprint-status.yaml:47`）；5-2 不直接接触 `events.jsonl`，仅消费 5-1 已封装的 `MemorySlice`（`5-2-context-pack-builder.md:91`）。
- `2-2-event-store-replay-rebuild`：`done`（`sprint-status.yaml:48`）；同上。
- 结论：间接前置不构成阻塞。

### 3-8-real-model-harness-integration 例外规则

5-2 不是 `3-8`，不触发该硬阻塞规则（`3-8` 仍 `blocked`，`sprint-status.yaml:59`）。无关。

---

## Ledger Findings（台账命中分析）

预检规则：必须判断台账命中问题是否影响开工。

| Issue ID | 归属 Story | 状态 | 触发时机 | 是否命中 5-2 dev | 阻断判定 |
| --- | --- | --- | --- | --- | --- |
| `PHASE-ISSUE-001` | `PROCESS-GATE-ALL` | `OPEN` | 每个 Story 的 `done registration` | 否（dev 阶段不触发 done-registration） | 不阻断开工；仅约束后续 done 登记证据标准 |
| `PHASE-ISSUE-003` | `5-1` | `RESOLVED` | 5-1 preflight/dev | 否（5-2 非归属 Story） | 不阻断 |
| `PHASE-ISSUE-025` | `2-1`（TRANSFERRED 至 5-1/EPIC 3） | `TRANSFERRED` | 5-1/EPIC 3 preflight/dev | 否（子项 (a) 顶层未知字段拒绝、(c) runtime 富化上移均转入 EPIC 3 / 后续集成，不在 5-2 修改范围；5-2 只消费 MemorySlice，不触碰 `event_validation.py`） | 不阻断 |
| `PHASE-ISSUE-007` | `7-1` | `OPEN` | 7-1 preflight/dev/review | 否 | 不阻断 |
| `PHASE-ISSUE-009` | `4-1` | `OPEN` | 4-1 preflight/dev/review | 否 | 不阻断 |
| `PHASE-ISSUE-010`~`016` | `6-3`~`6-9` | `OPEN` | 各 Skill Story | 否 | 不阻断 |
| `PHASE-ISSUE-018` | `3-5` | `OPEN` | 3-5 preflight/dev/review | 否 | 不阻断 |
| `PHASE-ISSUE-019` | `7-1` | `OPEN` | 7-1 preflight/dev/review | 否 | 不阻断 |
| `PHASE-ISSUE-020`~`025` | `0-1`/`1-3`/`1-4`/`2-1` | `OPEN`/`TRANSFERRED` | 各归属 Story 集成时序 | 否（5-2 不触碰 `session_created.persona` 字段、validation_gate、commit.py、event_validation.py） | 不阻断 |

**台账命中结论**：无任何 issue 归属 `5-2`；无 P0；无 P1 命中当前 Story；无 P2 命中当前 Story；无 `ProductDecision` 命中。`PHASE-ISSUE-001` 为跨 Story 流程门禁，仅约束 done-registration，不阻断 dev 开工。

---

## In Scope Issues（本 Story 范围内需在 dev 处理的事项）

无台账 issue 归属 5-2。以下为 Story 正文自身的实现要求（非台账 issue，但 dev 必须遵守），源自 `5-2-context-pack-builder.md`：

1. **ContextPack 结构定义缺口**：`superinterviewer/contracts/` 目录下无 `ContextPack` / `ContextPlan` / `MemorySlice` 正式 schema（实测 contracts/ 仅有 common_types/command/events/state/agent_draft/tool/skill_contract/review_result/cli_view_model 等已落地 schema）。5-2 Task 1.1 已预案：若上游无 `ContextPack` 定义，按 `contraction.md` §2.4（`contraction.md:379-399`）定义最小字段集（`task_type`/`facts`/`source_refs`/`scope_summary`）。**dev 必须在 Dev Agent Record 标注「ContextPack 为本 Story 自定义最小结构，待后续契约 Story 回收对齐」**（对齐 5-1 对 `ContextPlan`/`MemorySlice` 的同类处理，`5-1-memory-read-adapter.md:207`）。
2. **复用 5-1 类型**：5-2 应从 `superinterviewer/context/memory_read_adapter.py` import `MemorySlice` / `ContextPlan` / `SourceRef`（`5-2-context-pack-builder.md:117`），不得另起一套不一致的命名。
3. **`build()` 纯函数 + 无旁路读取**（AC11）：`build(plan, memory)` 内不得 import `storage/` 或再调用 `MemoryReadAdapter`（`5-2-context-pack-builder.md:84,92`）。
4. **禁用字段递归扫描**（AC7）：构建完成后对输出做递归键扫描，断言不含 `next_action`/`transition`/`state_change`（`5-2-context-pack-builder.md:38`）。
5. **`report` 前置状态校验**（AC4）：`lifecycle_state="pending_report"` + `blocking_issue=null` 才允许构建，否则抛明确异常，不静默返回。
6. **`conflict` 片段化校验**（AC3）：必须片段化（带 span/summary），拒绝整份原文；dev 须在 Dev Agent Record 说明「拒绝异常 or 静默过滤」的选择并保持测试与实现一致（`5-2-context-pack-builder.md:107`）。
7. **未知 task_type 拒绝**（AC9）：对齐 contraction.md 表中 5 类任务（`question`/`feedback`/`conflict`/`report`/`story_card`）；dev 须核实上游 `AgentTask.output_type` 枚举（`contraction.md:363` 列出 7 值 `coverage_plan`/`question`/`feedback`/`conflict`/`next_actions`/`report`/`story_card`）——若上游枚举含 `coverage_plan`/`next_actions`，dev 须在 Record 说明 5-2 对这两类的处理策略（拒绝 or 映射），避免与上游契约冲突。

---

## Out of Scope Issues（不在本 Story 范围、不得处理的事项）

| Issue ID | 归属 | 不在 5-2 范围的原因 |
| --- | --- | --- |
| `PHASE-ISSUE-025` 子项 (a) | EPIC 3 / 后续集成 | 顶层未知字段拒绝属 `event_validation.py` 缺口，5-2 不修改 storage 层（`phase-issue-ledger.md:50`） |
| `PHASE-ISSUE-025` 子项 (c) | EPIC 3 / 后续集成 | runtime 富化上移，5-2 不接触 runtime/commit（`phase-issue-ledger.md:50`） |
| `PHASE-ISSUE-020` | `0-1` | `session_created.persona` 字段回写，5-2 不触碰命令/事件 fixture |
| `PHASE-ISSUE-022`/`024` | `1-5`/`4-1`/EPIC 3 | validation_gate / commit 适配器集成，5-2 不接触 runtime/validation/commit |
| `PHASE-ISSUE-001` | `PROCESS-GATE-ALL` | done-registration 证据标准，5-2 本轮不登记 done |

---

## Required During Dev（dev 执行计划须写入的事项）

dev 进入 `bmad-dev-story` 时须在本 Story Dev Agent Record 写入以下处理计划：

1. **ContextPack 自定义声明**：在 Record 标注 ContextPack 为本 Story 按 contraction.md §2.4 自定义的最小结构（因 contracts/ 无正式 schema），字段集至少含 `task_type`/`facts`/`source_refs`/`scope_summary`，并标注「待后续契约 Story 回收对齐」（与 5-1 对 ContextPlan/MemorySlice 的处理一致）。
2. **task_type 枚举核实**：核实上游 `AgentTask.output_type` 7 值枚举（`contraction.md:363`），在 Record 说明 `coverage_plan`/`next_actions` 两类的处理策略（5-2 AC9 显式要求按上游枚举核实）。
3. **conflict 片段化策略声明**：在 Record 明确选择「拒绝异常」or「静默过滤」，并保持测试与实现一致（`5-2-context-pack-builder.md:107`）。
4. **无旁路读取自证**：在 Record 说明 `build()` 签名内未 import `storage/` 模块，仅依赖 `memory: MemorySlice` 参数（AC11）。
5. **5-1 类型复用证据**：在 File List / Completion Notes 记录从 `superinterviewer/context/memory_read_adapter.py` import 的 `MemorySlice`/`ContextPlan`/`SourceRef`。
6. **回归基线**：dev 完成后须跑 5-1/5-2 聚焦回归 + 全量 `python -B -m unittest discover -q`，确保不破坏 5-1 已落地的 125 测试基线（`5-1-memory-read-adapter.md:189,196`）。
7. **不登记 done**：本轮只推进到 `review`；`PHASE-ISSUE-001` 保持 `OPEN`，done-registration 留待后续复审 PASS 后处理。

---

## Files Read（实际读取文件）

1. `_bmad-output/implementation-artifacts/stories/5-2-context-pack-builder.md`
2. `_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md`
3. `_bmad-output/implementation-artifacts/stories/story-index.md`
4. `_bmad-output/implementation-artifacts/stories/5-1-memory-read-adapter.md`
5. `_bmad-output/implementation-artifacts/sprint-status.yaml`
6. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md`（§5 FA-INV-01~10，`final-architecture-v1.md:250-260`）
7. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md`（§2.3/§2.4/§2.5，`contraction.md:360-411`）
8. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md`（Blocked Nodes，`execution_graph.md:226-235`）
9. `superinterviewer/context/memory_read_adapter.py`（5-1 实测产物，验证 MemorySlice/ContextPlan/SourceRef 字段）
10. `superinterviewer/contracts/` 目录列举（验证无 ContextPack/ContextPlan/MemorySlice 正式 schema）

> `mvp_execution_design.md` / `epics_v2-1.md` / `epics_contract_binding.md` 经由 5-2 Story References 与本预检交叉引用核对，未单独全文展开读取（关键条款已由 contraction.md / final-architecture-v1.md / execution_graph.md 覆盖）。

---

## Evidence（证据，file_path:line_number）

- 5-2 Status `ready-for-dev`：`_bmad-output/implementation-artifacts/sprint-status.yaml:69`
- 5-2 Story 全文（AC/Tasks/Dev Notes/边界/依赖/fake 策略）：`_bmad-output/implementation-artifacts/stories/5-2-context-pack-builder.md:1-152`
- 5-2 控制边界 MEMORY_LAYER：`_bmad-output/implementation-artifacts/stories/5-2-context-pack-builder.md:52`
- 5-2 依赖 5-1：`_bmad-output/implementation-artifacts/stories/5-2-context-pack-builder.md:88-92`
- 5-1 Status `done`：`_bmad-output/implementation-artifacts/sprint-status.yaml:68`；`_bmad-output/implementation-artifacts/stories/story-index.md:54`
- 5-1 File List：`_bmad-output/implementation-artifacts/stories/5-1-memory-read-adapter.md:216-222`
- 5-1 实现产物：`superinterviewer/context/memory_read_adapter.py:1-309`；`superinterviewer/context/__init__.py`（Glob 实测存在）
- 5-1 测试产物：`tests/test_memory_read_adapter.py`（Bash `ls` 实测存在）
- 5-1 复审报告：`_bmad-output/implementation-artifacts/audits/code-review/5-1-memory-read-adapter-re-review-20260704-1633.md`（实测存在）
- 5-1 done-registration：`_bmad-output/implementation-artifacts/audits/status/5-1-memory-read-adapter-done-registration-20260704-1703.md`（实测存在）
- `MemorySlice` 字段稳定：`superinterviewer/context/memory_read_adapter.py:82-97`
- `ContextPlan` 字段稳定：`superinterviewer/context/memory_read_adapter.py:110-115`
- `SourceRef` 9 值枚举：`superinterviewer/context/memory_read_adapter.py:14-16`
- 禁用字段防御：`superinterviewer/context/memory_read_adapter.py:12,249-263`
- FA-INV-06（Memory 只拥有 MEMORY）：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:256`
- FA-INV-09（events.jsonl 是事实源）：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:259`
- ContextPack 契约（按任务类型的 Required Context 表 + 通用规则）：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md:379-399`
- MemorySlice 契约：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md:400-411`
- ContextPlan 契约：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md:367-377`
- `AgentTask.output_type` 7 值枚举：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md:363`
- L2.M2 ContextPackBuilder 阻塞依赖（需 L2.E1 EventStore + L2.M1 MemoryReadAdapter，二者均 done）：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md:230`
- 台账 `PHASE-ISSUE-001`（PROCESS-GATE-ALL，仅约束 done-registration）：`_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:26`
- 台账 `PHASE-ISSUE-025`（TRANSFERRED，子项 (a)/(c) 不在 5-2 范围）：`_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:50`
- 台账阻断总则（PROCESS-GATE-ALL 仅在触发时机到时阻断 done）：`_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:18-20`

### 控制边界一致性核对（FA-INV-01~10）

| 不变量 | 5-2 Story 对应声明 | 一致性 |
| --- | --- | --- |
| FA-INV-06 Memory 只拥有 MEMORY | `5-2-context-pack-builder.md:52,70`（MEMORY_LAYER，不实现 flow decision） | ✅ 一致 |
| FA-INV-09 events.jsonl 是事实源 | `5-2-context-pack-builder.md:71`（5-2 不直接接触 events.jsonl/state.json，只消费 5-1 派生的 MemorySlice） | ✅ 一致 |
| FA-INV-08 框架输出先降级为 AgentDraft/ToolResult/ReviewResult | 5-2 产出 ContextPack（非框架输出），不与该不变量冲突 | ✅ 不冲突 |
| 禁止流程字段（Memory cannot control flow） | `5-2-context-pack-builder.md:72,83`（ContextPack 不得含 next_action/transition/state_change） | ✅ 一致 |
| 无自由检索 | `5-2-context-pack-builder.md:73,85`（ContextPackBuilder 是防止 Agent 绕过它直接读 Memory 的闸门） | ✅ 一致 |

---

## Execution Advice（是否允许进入 bmad-dev-story）

**允许进入 `bmad-dev-story`。**

依据：

1. 前置 5-1 `done` 且产物齐全（实现/测试/复审/done-registration 均实测在位），`MemorySlice`/`ContextPlan`/`SourceRef` 字段签名稳定可 import。
2. 台账无 P0/P1/P2 issue 归属 5-2；`PHASE-ISSUE-001` 仅约束 done-registration，不阻断 dev。
3. 控制边界与 FA-INV-06/09 及 contraction.md §2.4 一致。
4. fake/stub/real 策略明确：real 纯函数 + fake ContextPlan/fake MemorySlice，不需 real Runtime。
5. 5-2 Task 1.1 已预案 ContextPack 自定义最小结构（contracts/ 无正式 schema），不构成阻塞。

dev 须按本报告 **Required During Dev** 节的 7 项写入执行计划，重点：ContextPack 自定义声明、task_type 枚举核实、conflict 片段化策略声明、无旁路读取自证、不登记 done。

---

## 结论

Verdict：**GO**。可进入 `bmad-dev-story` 实现 `5-2-context-pack-builder`。
