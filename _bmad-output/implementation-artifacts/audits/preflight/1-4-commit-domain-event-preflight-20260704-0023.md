# Preflight 检查报告：1-4-commit-domain-event

> 类型：单 Story 开工预检（只读审计，除本报告外不修改任何文件）
> 工作区：D:\Code\SuperInterviewer
> 检查日期：2026-07-04 00:23
> 目标 Story：`_bmad-output/implementation-artifacts/stories/1-4-commit-domain-event.md`

## Verdict：GO

## Story

`1-4-commit-domain-event` —— `commit_domain_event` 唯一状态提交入口（EPIC 1 Runtime Core Loop，CONTROL_PLANE）。

- Story Status：`ready-for-dev`（`1-4-commit-domain-event.md:3`）
- sprint-status.yaml：`1-4-commit-domain-event: ready-for-dev`（`sprint-status.yaml:42`）
- story-index.md 阻塞原因："需 1-1 StateGuard 完成才能实现二次守卫调用"（`story-index.md:40`）

## Blocking Items

### P0
无。

### P1
无。Story 引用均带行号且经核对准确（见下文 "Story 引用核对"）。

### P2（已在本预检闭合，不阻塞 dev）

- **PHASE-ISSUE-005**（归属 `1-4-commit-domain-event`，触发时机含 preflight）：DomainEvent payload 矩阵是否覆盖 Runtime/EventStore 真实需求仍未验证。**本预检已完成矩阵核对，结论为无缺口**（见下文 "PHASE-ISSUE-005 payload 矩阵核对"）。台账状态建议由 `OPEN` 推进为 `RESOLVED_PENDING_DEV`，证据为本节；dev/done-registration 阶段须把证据回写 `phase-issue-ledger.md`。

### 非阻断项（仅记录，不进入 Blocking Items）

- **PHASE-ISSUE-001**（`PROCESS-GATE-ALL`，`OPEN`）：done-registration 阶段门禁，不作用于 preflight/dev。分类 `DEFERRED_NON_BLOCKING`，须在 1-4 done-registration 时引用并写明采用的 review/re-review 证据标准（与 1-1/1-2/1-3 一致做法）。

## Preconditions Checked（前置 Story 状态与产物证据）

### 硬依赖 1-1-state-guard —— done ✅
- 状态：`1-1-state-guard.md:7` Status: done；`sprint-status.yaml:39`；`story-index.md:37`。
- Dev Agent Record 完整：Agent Model Used = GPT-5 Codex（`1-1-state-guard.md:161`）；File List 完整（`1-1-state-guard.md:204-211`）。
- 产物存在：`superinterviewer/runtime/state_guard.py`（Glob 命中；`state_guard.py:48-71` 定义 `StateGuard.evaluate(command, state) -> StateDecision`，签名与 1-4 AC2 二次守卫调用要求一致）。
- 复核证据：`1-1-state-guard.md:155` 引用复审报告 `_bmad-output/implementation-artifacts/audits/code-review/1-1-state-guard-re-review-20260703-2013.md` 与 done-registration `1-1-state-guard-done-registration-20260703-2020.md`。
- 结论：**BLOCKED_PREDECESSOR_STATUS 不触发；BLOCKED_PREDECESSOR_ARTIFACTS 不触发**。

### 硬依赖 0-2-domain-event-schema —— done ✅
- 状态：`sprint-status.yaml:29`；`story-index.md:30`。
- 产物存在：`superinterviewer/contracts/events.schema.json`（Glob 命中；含 16 类 `event_type` 枚举 `events.schema.json:167-184`、`x-payload-required-fields` 覆盖全部 16 类 `events.schema.json:39-137`、`x-source-refs-policy` `events.schema.json:15-37`）；fixtures `domain_event_valid.json` / `domain_event_invalid.json` 存在。
- 结论：1-4 所需 `DomainEvent` 字段结构、事件枚举、payload 矩阵均有契约产物。

### 硬依赖 0-3-session-state-schema —— done ✅
- 状态：`sprint-status.yaml:30`；`story-index.md:31`。
- 产物存在：`superinterviewer/contracts/state.schema.json` + fixtures（`session_state_valid.json` / `session_state_invalid.json`，Glob 命中）；1-1 已在其 Dev Agent Record 中复用 `session_state_valid.json` 的 `session_20260703_fact_conflict` 正向样例（`1-1-state-guard.md:176`）。
- 结论：1-4 返回值形态 `SessionState` 的字段定义存在。

### 软依赖 2-1-event-store-append / 2-2-event-store-replay-rebuild —— ready-for-dev（未 done）⚠️ 但已被 Story 自身策略吸收
- 状态：`2-1-event-store-append: ready-for-dev`（`sprint-status.yaml:47`）；`2-2-event-store-replay-rebuild: ready-for-dev`（`sprint-status.yaml:48`）。
- 产物缺失：`superinterviewer/storage/*.py` Glob 无命中——`append_event` / `rebuild_state` 实现尚未落地。
- Story 1-4 已显式处理该软依赖：Dev Notes "软依赖 Story 2-1/2-2" 一节给出选项 (b)——按 `mvp_execution_design.md` §1.4 接口签名 `WorkspaceStore.append_event(event) -> None` / `rebuild_state(session_id) -> SessionState`（`mvp_execution_design.md:153-154`）写对接壳层 + 单元测试用 fake 实现，待 2-1/2-2 落地后切换为真实 import 并在 Dev Agent Record 记录临时状态（`1-4-commit-domain-event.md:83`）。
- 结论：**不构成 NO_GO**。属 "Required During Dev" 项：dev 必须按选项 (b) 实现 fake 壳层并在 Dev Agent Record 记录临时状态；若选择等待 2-1/2-2 落地再实现，需在执行计划中明示。

### 特殊规则核对（3-8 real-model-harness-integration）
本 Story 不是 3-8，跳过 6-3/6-4/6-5/6-6 + prompt_template.md/output_schema.json/fixture/contract.json 的额外核对。

## PHASE-ISSUE-005 payload 矩阵核对（本预检执行）

核对范围：事件枚举、payload 必需字段、source_refs 策略、禁止流程控制字段，三源交叉比对。

| 核对项 | contraction.md | mvp_execution_design.md | events.schema.json | 一致性 |
| --- | --- | --- | --- | --- |
| 16 类 `event_type` 枚举 | §1.2 行 53-70 | §2.2 行 229-248 | 行 167-184 | ✅ 三源完全一致 |
| 每类 payload 必需字段 | §5 EVENT CONTRACT MATRIX 行 556-575 | §2.2 行 218-228（约束表） | `x-payload-required-fields` 行 39-137 覆盖全部 16 类 | ✅ 完整，无缺口 |
| source_refs 策略 | §5 行 556-575 + §4.5 行 544-554 | §2.2 行 226 | `x-source-refs-policy` 行 15-37（resume/job 可空，其余 13 类非空，runtime_error_recorded 推荐） | ✅ 一致 |
| 禁止流程控制字段 | §1.4 行 128-136（`next_state`/`state_change`/`transition`/`commit_intent`/`event_type`） | §1.2 行 118 + §2.4 行 342 | events.schema.json 未在 payload 层强制禁止（payload 为开放 object） | ⚠️ 见下文 |

核对结论：
- **事件枚举与 payload 矩阵无缺口**：16 类事件及其 payload 必需字段在三源中完整且一致，覆盖 Runtime 提交入口与 EventStore 写入的全部需求。
- **1-4 的职责边界与矩阵一致**：1-4 AC9 明确 `commit_domain_event` 不生成 payload（`1-4-commit-domain-event.md:21`），只做"是否可以提交 / 如何提交"的编排；payload 完整结构校验由 2-1 的 `append_event` 承担（`2-1-event-store-append.md:17` AC5）。因此 1-4 只需消费事件枚举与禁止字段列表，不需要重新实现 payload schema 引擎。
- **禁止字段防线（AC5）有契约依据**：`next_state`/`state_change`/`transition`/`commit_intent` 在 `contraction.md:128-136` 与 `mvp_execution_design.md:118` 均有定义；1-4 AC5（`1-4-commit-domain-event.md:17`）要求在 `commit_domain_event` 提交前对 `DomainEvent.payload` 做纵深防御再校验，契约来源充分。events.schema.json 未在 payload 层强制禁止这些字段，正是 1-4 AC5 必须自实现该防线的理由——不构成缺口，而是 1-4 的明确职责。
- **状态效应与事件枚举对齐**：`contraction.md` §5 矩阵列出的 state effect（如 `conflict_detected` 设置 `blocking_issue=fact_conflict`、`report_generated` 推进 `lifecycle_state=completed`、`report_generated` 幂等）与 §6.2/§6.3 状态机约束（`contraction.md:589-615`）一致，1-4 通过调用 2-2 `rebuild_state` 得到符合约束的 `SessionState`（AC8）有契约保障。

最终结论：**payload 矩阵核对通过，无缺口**。PHASE-ISSUE-005 的 preflight 触发动作已完成；建议台账状态推进为 `RESOLVED_PENDING_DEV`，dev/done-registration 阶段回写证据。

## 控制边界核对（FA-INV-01 ~ FA-INV-10）

| 不变量 | 1-4 对应 AC / Dev Notes | 一致性 |
| --- | --- | --- |
| FA-INV-01 Runtime 唯一 CONTROL_PLANE | AC1 唯一提交入口；Dev Notes "实现边界" `1-4-commit-domain-event.md:43` | ✅ |
| FA-INV-02 Runtime 唯一 STATE OWNER | AC1/AC4/AC8；Dev Notes 契约不变量 `1-4-commit-domain-event.md:49` | ✅ |
| FA-INV-03 Runtime 唯一 FLOW OWNER | AC2 二次 StateGuard；Dev Notes `1-4-commit-domain-event.md:50` | ✅ |
| FA-INV-04 Agent 只拥有 EXECUTION | AC9 不生成业务内容；不得越过边界 `1-4-commit-domain-event.md:72` | ✅ |
| FA-INV-05 Tool Router 只拥有 TOOL ACCESS | 1-4 不涉及工具；`tools/` 不得 import 本模块 `1-4-commit-domain-event.md:73` | ✅ |
| FA-INV-06 Memory 只拥有 MEMORY | AC4 复用 2-1/2-2 的 append/rebuild，不控流 | ✅ |
| FA-INV-07 Policy 由 Runtime 强制执行 | AC2/AC5 在提交前强制二次守卫与禁止字段防线 | ✅ |
| FA-INV-08 框架输出降级为 AgentDraft/ToolResult/ReviewResult | AC5/AC6 `StateCommitAdapter` 把已审查输出转为 DomainEvent，不对外暴露 `1-4-commit-domain-event.md:18` | ✅ |
| FA-INV-09 events.jsonl 事实源，state.json 快照 | AC4/AC8 先追加后重建，返回值来自真实重建 `1-4-commit-domain-event.md:16,20`；Dev Notes `1-4-commit-domain-event.md:51` | ✅ |
| FA-INV-10 fact_conflict 正交阻塞 | 1-4 不判定阻塞（属 1-1），但二次 StateGuard 调用继承该语义 | ✅ |

结论：1-4 控制边界与 `final-architecture-v1.md` §5（`final-architecture-v1.md:247-260`）FA-INV-01~10 完全一致；与 `final-architecture-v1.md:86` `StateCommitAdapter` 行、`final-architecture-v1.md:85` `commit_domain_event` 行对齐。

## Story 引用核对（P1 级，缺行号/模糊才阻塞）

抽检关键引用，均带行号且经核对准确：

- `1-4-commit-domain-event.md:13` AC1 引用 `mvp_execution_design.md#3.3 写权限表, 626行` → 实际 `mvp_execution_design.md:626` 为 "events.jsonl | Runtime | 通过 commit_domain_event" ✅
- `1-4-commit-domain-event.md:14` AC2 引用 `contraction.md#6.3 Runtime double-check, 611行` → 实际 `contraction.md:611` 为 "Runtime double-check" ✅
- `1-4-commit-domain-event.md:16` AC4 引用 `mvp_execution_design.md#3.1 主流程 Step 9-10, 552-553行` → 实际 `mvp_execution_design.md:552-553` 为 Step 9/10 ✅
- `1-4-commit-domain-event.md:17` AC5 引用 `final-architecture-v1.md#5 FA-INV-08, 258行` → 实际 `final-architecture-v1.md:258` 为 FA-INV-08 ✅
- `1-4-commit-domain-event.md:18` AC6 引用 `final-architecture-v1.md#3.1 StateCommitAdapter, 86行` → 实际 `final-architecture-v1.md:86` 为 StateCommitAdapter 行 ✅
- `1-4-commit-domain-event.md:140` 引用 `2-1-event-store-append.md#Interfaces, 39-40行 append_event 签名` → 实际 `2-1-event-store-append.md:39` 为 "实现 SessionStore.append_event(event: dict) -> None...对齐 WorkspaceStore.append_event(event: DomainEvent) -> None" ✅
- `1-4-commit-domain-event.md:125` 引用 `mvp_execution_design.md#1.4 Memory Interface, 142-168行` → 实际 `mvp_execution_design.md:152-156` 定义 `WorkspaceStore.append_event` / `rebuild_state` ✅

结论：无缺行号或模糊引用，无 P1 阻塞。

## Ledger Findings（台账命中问题对开工的影响判断）

| Issue ID | 归属 | 状态 | 命中判定 | 对 1-4 开工影响 |
| --- | --- | --- | --- | --- |
| PHASE-ISSUE-001 | PROCESS-GATE-ALL | OPEN | 命中（done-registration 门禁） | 不作用于 preflight/dev；`DEFERRED_NON_BLOCKING`，done-registration 时处理 |
| PHASE-ISSUE-005 | 1-4-commit-domain-event | OPEN | **命中（当前 Story）** | preflight 触发动作=矩阵核对，**本预检已完成，无缺口**；推进 `RESOLVED_PENDING_DEV`，不阻塞 dev |
| PHASE-ISSUE-004 | 2-1-event-store-append | OPEN | 未命中（属 2-1） | 不阻塞 1-4（1-4 用 fake 壳层吸收软依赖） |
| PHASE-ISSUE-006 | 1-1-state-guard | RESOLVED | 未命中 | 1-1 已闭合 |
| PHASE-ISSUE-008/017 | 1-3-runtime-validation-gate | CLOSED | 未命中 | 不作用于 1-4 |
| 其他 PHASE-ISSUE-002~019 | 其他 Story | 多为 OPEN | 未命中（归属明确） | 不阻塞 1-4 |

台账命中规则应用：
- 命中 P0：无 → 不触发 NO_GO。
- 命中当前 Story P1：无。
- 命中当前 Story P2（PHASE-ISSUE-005）：本可在 preflight 闭合，核对结果无缺口，按规则记入本执行计划，不阻塞 dev。

## In Scope Issues（本 Story 范围内须处理）

1. **PHASE-ISSUE-005**：payload 矩阵核对——本预检已完成（无缺口）。dev 阶段须把核对证据回写 `phase-issue-ledger.md`（状态 `OPEN` → `RESOLVED_PENDING_DEV`，完成证据指向本 preflight 报告）。若 dev 过程中发现新事件类型或 payload 字段缺口，须登记为新 issue。
2. **PHASE-ISSUE-001**（共享门禁）：1-4 done-registration 时须引用本 Issue 并写明采用的 review/re-review 证据标准（参照 1-1/1-2/1-3 done-registration 写法）。

## Out of Scope Issues（不属于本 Story，不处理）

- PHASE-ISSUE-004（2-1 fixture 缺失）、PHASE-ISSUE-003（5-1 SourceRef 字段）、PHASE-ISSUE-007/019（7-1 CLI 文案）、PHASE-ISSUE-009（4-1 工具白名单）、PHASE-ISSUE-010~016（6-3~6-9 Skill 内容）、PHASE-ISSUE-018（3-5 ReviewerAgent 三态样例）——均归属其他 Story，不在 1-4 范围内处理。
- 注意：PHASE-ISSUE-004 归属 2-1，若 1-4 dev 选择等待 2-1 落地再切真实 import，须确认 2-1 已处理该 Issue；若 1-4 采用 fake 壳层路径则不受其阻塞。

## Required During Dev（本 Story 执行计划须写入的约束）

1. **2-1/2-2 软依赖处理**：dev 必须在以下两条路径中二选一并写入执行计划：
   - (a) 等待 2-1/2-2 落地后用真实 `append_event`/`rebuild_state` import 实现；或
   - (b) 按 `1-4-commit-domain-event.md:83` Dev Notes 选项 (b)，先写对接壳层 + 单元测试 fake 实现，待 2-1/2-2 落地后切换为真实 import。
   无论选哪条，须在 Dev Agent Record 记录所选路径与（若适用）临时 fake 状态。
2. **二次 StateGuard 调用**：必须 `import` 1-1 的 `StateGuard.evaluate`（`state_guard.py:50`），不得重新实现判定逻辑（`1-4-commit-domain-event.md:45,70`）。
3. **禁止字段防线（AC5）**：必须复用或参照 1-3 的禁止字段列表，避免两套不一致枚举（`1-4-commit-domain-event.md:29` Task 2.2）。
4. **唯一提交入口（AC1）**：`commit.py` 内部封装 `WorkspaceStore.append_event` 调用；`agents/`、`tools/`、`cli/`、`context/` 不得直接 import 调用（`1-4-commit-domain-event.md:13,73`）。须有静态 import 边界检查（Task 3 / 测试场景 5）。
5. **顺序不可颠倒（AC4/AC8）**：先 `append_event` 后 `rebuild_state`；追加失败直接抛异常，不尝试重建；返回值必须来自真实重建（`1-4-commit-domain-event.md:16,20`）。
6. **台账回写**：dev/done-registration 阶段须把 PHASE-ISSUE-005 证据回写 `phase-issue-ledger.md`；done-registration 须引用 PHASE-ISSUE-001 证据标准。
7. **不得越界**：不创建/修改 `state_guard.py`、`command_router.py`、`validation_gate.py`、`runtime.py`（`1-4-commit-domain-event.md:64`）；不实现 1-5 完整闭环（`1-4-commit-domain-event.md:74`）。

## Files Read（实际读取文件）

- `_bmad-output/implementation-artifacts/stories/1-4-commit-domain-event.md`
- `_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md`
- `_bmad-output/implementation-artifacts/stories/story-index.md`
- `_bmad-output/implementation-artifacts/sprint-status.yaml`
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md`
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md`
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md`
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md`
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_contract_binding.md`
- `_bmad-output/implementation-artifacts/stories/1-1-state-guard.md`
- `_bmad-output/implementation-artifacts/stories/2-1-event-store-append.md`
- `superinterviewer/runtime/state_guard.py`
- `superinterviewer/contracts/events.schema.json`
- Glob：`superinterviewer/runtime/*.py`、`superinterviewer/contracts/**/*`、`superinterviewer/storage/*.py`

## Evidence（关键证据，file_path:line_number）

- 目标 Story 状态：`_bmad-output/implementation-artifacts/stories/1-4-commit-domain-event.md:3`
- sprint 状态：`_bmad-output/implementation-artifacts/sprint-status.yaml:42`
- story-index 阻塞原因：`_bmad-output/implementation-artifacts/stories/story-index.md:40`
- 1-1 done 状态：`_bmad-output/implementation-artifacts/stories/1-1-state-guard.md:7`
- 1-1 产物 `StateGuard.evaluate` 签名：`superinterviewer/runtime/state_guard.py:50`
- 1-1 File List：`_bmad-output/implementation-artifacts/stories/1-1-state-guard.md:204-211`
- 1-1 复审/done 证据：`_bmad-output/implementation-artifacts/stories/1-1-state-guard.md:155`
- 0-2 产物 16 类事件枚举：`superinterviewer/contracts/events.schema.json:167-184`
- 0-2 产物 payload 必需字段：`superinterviewer/contracts/events.schema.json:39-137`
- 0-2 产物 source_refs 策略：`superinterviewer/contracts/events.schema.json:15-37`
- 矩阵源 contraction §5：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md:556-575`
- 禁止字段 contraction §1.4：`_bmad-output/.../contraction.md:128-136`
- 二次守卫契约 contraction §6.3：`_bmad-output/.../contraction.md:611`
- 写权限表 mvp_execution_design §3.3：`_bmad-output/.../mvp_execution_design.md:626`
- WorkspaceStore 接口 mvp_execution_design §1.4：`_bmad-output/.../mvp_execution_design.md:152-156`
- FA-INV-01~10：`_bmad-output/.../final-architecture-v1.md:251-260`
- commit_domain_event / StateCommitAdapter 模块职责：`_bmad-output/.../final-architecture-v1.md:85-86`
- 1-4 软依赖选项 (b)：`_bmad-output/implementation-artifacts/stories/1-4-commit-domain-event.md:83`
- 1-4 不得越界：`_bmad-output/implementation-artifacts/stories/1-4-commit-domain-event.md:64-76`
- 2-1 接口签名引用核对：`_bmad-output/implementation-artifacts/stories/2-1-event-store-append.md:39`
- 台账 PHASE-ISSUE-005：`_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:30`
- 台账 PHASE-ISSUE-001：`_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:26`
- 存储层缺失（Glob 无命中）：`superinterviewer/storage/*.py`

## Execution Advice

**允许进入 `bmad-dev-story`。**

依据：
- 硬依赖 1-1 / 0-2 / 0-3 全部 `done`，产物存在且签名/字段对齐（无 BLOCKED_PREDECESSOR_STATUS / BLOCKED_PREDECESSOR_ARTIFACTS）。
- 软依赖 2-1 / 2-2 虽未 done，但 Story 1-4 Dev Notes 已给出可执行的 fake 壳层策略（选项 b），不构成开工阻断。
- PHASE-ISSUE-005 的 preflight 矩阵核对在本预检中完成，无缺口；控制边界与 FA-INV-01~10 一致；引用行号经抽检准确。
- 无 P0/P1 阻塞项。

前置约束（须在 dev 启动时写入执行计划）：
1. 选定 2-1/2-2 软依赖处理路径（推荐选项 b：fake 壳层 + 单元测试，待 2-1/2-2 落地后切真实 import），并在 Dev Agent Record 记录。
2. dev/done-registration 阶段把 PHASE-ISSUE-005 核对证据回写 `phase-issue-ledger.md`；done-registration 引用 PHASE-ISSUE-001 证据标准。

本预检为只读审计，未修改任何代码、schema、fixture、Story 正文、`sprint-status.yaml`、`story-index.md` 或 `phase-issue-ledger.md`（台账回写动作留待 dev 阶段执行）。
