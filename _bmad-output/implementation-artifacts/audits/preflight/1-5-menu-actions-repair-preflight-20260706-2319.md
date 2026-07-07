# Preflight：1-5-menu-actions-repair（单 Story 开工预检）

- 生成时间：2026-07-06 23:19
- 工作区：D:\Code\SuperInterviewer
- 目标 Story：`1-5-menu-actions-repair`（文件 `_bmad-output/implementation-artifacts/stories/1-5-menu-actions-repair.md`）
- 审计类型：只读开工预检（除本报告外不修改任何文件）
- 当前 HEAD：`cd2406c`（`story(7-2-session-interaction-loop-integration): implement reviewed changes`）

---

## Verdict

**NO_GO**

> 结论针对的问题是「是否允许进入 `bmad-dev-story`（实现）」。
>
> 本 Story 已处于 `review` 状态，Dev Agent Record 完整（`READY_FOR_REVIEW`），且实现已存在于工作区（未提交）。**dev 阶段已完成**，开工预检的前提（待实现）不成立。因此不建议进入 `bmad-dev-story`；下一正确步骤是独立 code-review → 提交 → `review -> done` 登记。
>
> 本 NO_GO **不是**台账/前置/边界维度阻塞：前置 Story 均 done 且产物在位、控制边界与 FA-INV-01~10 一致、台账无归属本 Story 的 P0/P1/P2。NO_GO 的唯一原因是 phase/state 不匹配（Story 已过 dev 阶段）。

## Story

`1-5-menu-actions-repair` — Runtime `/menu allowed_actions` 状态级菜单修复（7-2 NF-1 归属剥离 follow-up），控制边界 CONTROL_PLANE，EPIC 1。

## Blocking Items（按 P0/P1/P2 分级）

- **P0**：无。
- **P1**：无。
  - 台账无归属 `1-5-menu-actions-repair` 的 P1。
  - `PHASE-ISSUE-001`（PROCESS-GATE-ALL，OPEN）的阻断规则明确只阻塞 `review -> done` 登记（`_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:26`），不阻塞 dev kickoff，按规则非阻塞。
- **P2**（均非阻塞，须写入执行/审查计划）：
  - **P2-1（引用缺行号）**：Story 正文引用 `FR-8` 未给行号（`_bmad-output/implementation-artifacts/stories/1-5-menu-actions-repair.md:15`）。权威来源 `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/prd-rewritten-v2.1.md:191-193`。AC1 已枚举五状态、行为明确，不影响实现判断，非阻塞。
  - **P2-2（无独立 focused test）**：Story File List 不含测试文件（`_bmad-output/implementation-artifacts/stories/1-5-menu-actions-repair.md:70-75`）；Task 4 把五状态 `/menu` 验证委托 7-2 `tests/test_session_interaction_loop_integration.py`，并把「是否补独立 Runtime focused test」推迟到 re-review（`_bmad-output/implementation-artifacts/stories/1-5-menu-actions-repair.md:29`）。`tests/test_*menu*.py` 不存在（glob 无匹配）。review 阶段须确认 7-2 集成测试确覆盖五状态 `/menu allowed_actions`，否则补独立测试。
  - **P2-3（溯源缺口）**：触发本 Story 的 7-2 最新 FAIL re-review（含 P1 `NF-1`）未在仓库持久化（`_bmad-output/implementation-artifacts/audits/fixes/7-2-nf-1-ownership-split-20260706-2248.md:17` 自述「本地仓库未发现」）。审计溯源缺口，review 前建议持久化该 re-review 文本。
  - **P2-4（产物未提交）**：Story 文件、fix report 为 untracked，`runtime.py`/`runtime_support.py` 改动未提交（见下「实现已在工作区」证据）。`review -> done` 前须提交。
- **主阻断项（非 P0/P1/P2，属 process-state）**：Story 已 `review` 且 Dev Agent Record 完整、实现已在工作区（未提交）。开工预检前提不成立 —— 见 Execution Advice。

## Preconditions Checked（前置 Story 状态与产物证据）

| 前置 Story | 状态 | 产物证据 | 结论 |
| --- | --- | --- | --- |
| `1-5-runtime-full-closed-loop` | done（`_bmad-output/implementation-artifacts/stories/1-5-runtime-full-closed-loop.md:7`） | baseline `ff2c550`；Dev Agent Record/File List 在位；产物 `superinterviewer/runtime/runtime.py`、`superinterviewer/runtime/runtime_support.py`、`tests/test_runtime_full_closed_loop.py`（glob 确认存在） | 通过 |
| `1-5-runtime-gap-repair` | done（`_bmad-output/implementation-artifacts/stories/1-5-runtime-gap-repair.md:7`） | baseline `8f507df`；代码提交 `c669039`（`git log`）；Dev Agent Record `_bmad-output/implementation-artifacts/stories/1-5-runtime-gap-repair.md:245-303`；File List `_bmad-output/implementation-artifacts/stories/1-5-runtime-gap-repair.md:292-298`；产物 `tests/test_runtime_gap_repair.py`（glob 确认存在）；done-registration 报告 `_bmad-output/implementation-artifacts/audits/status/1-5-runtime-gap-repair-done-registration-20260706-2017.md`（git status 确认存在） | 通过 |
| 3-8 special case | N/A | 目标 Story 非 `3-8-real-model-harness-integration`，无需额外确认 6-3/6-4/6-5/6-6 与 prompt_template/output_schema/fixture/contract | N/A |

- 无 `BLOCKED_PREDECESSOR_STATUS`：两个前置均 done。
- 无 `BLOCKED_PREDECESSOR_ARTIFACTS`：两个前置的 Dev Agent Record、File List 与实际产物均在位。

## 控制边界核对（vs FA-INV-01~10）

权威来源：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:251-260`（FA-INV-01~10）与 `:41-49`（模块边界表）。

| 不变量 | 核对 | 结论 |
| --- | --- | --- |
| FA-INV-01 Runtime 唯一 CONTROL_PLANE | Story 修改 `runtime.py`/`runtime_support.py`（Runtime 文件）产出状态级菜单动作；不引入新控制面 | 一致 |
| FA-INV-02 Runtime 唯一 STATE OWNER | `_menu_actions` 读取既有 `state.lifecycle_state`/`state.blocking_issue` 派生动作，不新增状态所有者；`allowed_actions` 由 Runtime 派生（`contraction.md:217`） | 一致 |
| FA-INV-03 Runtime 唯一 FLOW OWNER | `/menu` 为只读展示命令，不改 flow 决策、不提交事件 | 一致 |
| FA-INV-04 Agent 只拥有 EXECUTION | 本 Story 不涉及 Agent（`/menu` 只读不跑 Agent） | 一致 |
| FA-INV-06 Memory 只拥有 MEMORY | 不触碰 storage | 一致 |
| FA-INV-07 策略由 Runtime 强制 | `/menu` 只读无 Reviewer 参与；动作集合由 Runtime 决定 | 一致 |
| FA-INV-08 框架输出先降级 | N/A（无框架输出） | 一致 |
| FA-INV-09 events.jsonl 事实源 | 本 Story 不提交事件 | 一致 |
| FA-INV-10 fact_conflict 正交阻塞标记 | `_menu_actions` 把 `fact_conflict` 作为正交分支处理（非第四态），与 C-18 一致（`components.md:30`） | 一致 |

- 归属边界：Story 拥有 `runtime.py`/`runtime_support.py`，不拥有 7-2 的 `cli/session_loop.py`/`cli/renderer.py`/`tests/test_session_interaction_loop_integration.py`（`_bmad-output/implementation-artifacts/stories/1-5-menu-actions-repair.md:36-42`），与模块边界表（`final-architecture-v1.md:43-44`：`cli/` 为输入边界、`runtime/` 为 CONTROL_PLANE+ORCHESTRATION）一致。
- 实现一致性（`git diff HEAD`）：仅追加 `_menu_actions`/`_named_actions`（`superinterviewer/runtime/runtime_support.py:153-172`）与 `_view()` 的 `read_only_menu` 分支（`superinterviewer/runtime/runtime.py:312-320`）；无自然语言生成、无直接 `append_event`、无 CliViewModel 禁止字段。动作枚举与 `mvp_execution_design.md:523` 完全匹配；`fact_conflict` 分支 `[handle_conflict, view_evidence, end_session]` 与 C-18（`components.md:30`）一致。

**结论：控制边界与 FA-INV-01~10 一致，无越界。**

## fake/stub/real 策略核对

- Runtime 编排 **real**：`_view()`/`_menu_actions` 是本 Story 产出，不允许 fake（`_bmad-output/implementation-artifacts/stories/1-5-menu-actions-repair.md:46-47`）。
- 本 Story 不涉及 Agent harness（`/menu` 只读，不跑 Agent），无 fake/real harness 取舍。
- 与 Story Dev Notes 一致。

## Story 引用充分性

- `FR-8` 引用缺行号 → P2-1（非阻塞，行为明确）。
- 其余引用明确：7-2 NF-1 来源、`runtime.py`/`runtime_support.py` 编辑点、五状态枚举、不得越过边界清单均具体。
- 引用足以支撑实现判断（实现已完成且与契约一致）。

## Ledger Findings

- 无归属 `1-5-menu-actions-repair` 的台账 Issue（逐行核对 `_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:24-53`）。
- `PHASE-ISSUE-001`（PROCESS-GATE-ALL，OPEN）：跨 Story 流程门禁，阻断规则仅约束 `review -> done` 登记（`phase-issue-ledger.md:26`），不阻塞 dev kickoff。
- `NF-1` / `SCOPE_VIOLATION_RUNTIME_MODIFICATION`（7-2 re-review P1，本 Story 触发源）：**不在台账登记**；由 fix report 记为 `NF-1_CLOSED_BY_OWNERSHIP_TRANSFER`（`_bmad-output/implementation-artifacts/audits/fixes/7-2-nf-1-ownership-split-20260706-2248.md:10`）。该最新 FAIL re-review 未在仓库持久化（`...2248.md:17`）→ P2-3。

## In Scope Issues（归属本 Story 或 PROCESS-GATE-ALL）

| Issue | 状态 | 对本 Story 影响 |
| --- | --- | --- |
| `PHASE-ISSUE-001`（PROCESS-GATE-ALL） | OPEN | 仅阻塞 `review -> done` 登记；review→done 时须引用复审 `PASS`/`Done Eligibility=YES`/`Allowed Status Transition=review -> done` 证据标准。dev 非阻塞。 |
| P2-1（FR-8 缺行号） | 新登记 | 非阻塞；补行号即可 |
| P2-2（无独立 focused test） | 新登记 | 非阻塞；review 阶段须闭环 |
| P2-3（NF-1 re-review 未持久化） | 新登记 | 非阻塞；review 前建议持久化 |
| P2-4（产物未提交） | 新登记 | 非阻塞；review→done 前须提交 |

## Out of Scope Issues（非本 Story 归属、不阻塞本 Story）

| Issue | 归属 | 状态 | 是否阻塞本 Story |
| --- | --- | --- | --- |
| `PHASE-ISSUE-009` | 4-1-tool-router-and-policy-engine | OPEN | 否 |
| `PHASE-ISSUE-010~016` | 6-3~6-9 skill content | OPEN | 否（阻塞 3-8） |
| `PHASE-ISSUE-020~028` | 0-1/1-3/1-4/2-1/3-5/1-5 等 | RESOLVED | 否 |

## Required During Dev（本 Story 实际已处 review，故为 review→done 前必做）

1. 提交未跟踪/未提交产物：Story 文件、`7-2-nf-1-ownership-split-20260706-2248.md`、`runtime.py`/`runtime_support.py` 改动（P2-4）。
2. 独立 code-review：Story 明确「等待独立 review」（`1-5-menu-actions-repair.md:79`），且 fix report 要求 7-2 不得跳过 re-review 直接登记 done（`7-2-nf-1-ownership-split-20260706-2248.md:71`）。
3. 确认 7-2 `tests/test_session_interaction_loop_integration.py` 覆盖五状态 `/menu allowed_actions`，或补独立 Runtime focused test（P2-2）。
4. 持久化 7-2 最新 FAIL re-review（NF-1 来源）文本（P2-3）。
5. `review -> done` 登记引用 `PHASE-ISSUE-001` 证据标准（复审 PASS/Done Eligibility=YES/Allowed Status Transition=review→done）。
6. 补 `FR-8` 行号引用（P2-1，非阻塞）。

## Files Read（实际读取文件）

- `_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md`（全量）
- `_bmad-output/implementation-artifacts/stories/story-index.md`（全量）
- `_bmad-output/implementation-artifacts/stories/1-5-menu-actions-repair.md`（全量）
- `_bmad-output/implementation-artifacts/sprint-status.yaml`（全量）
- `_bmad-output/implementation-artifacts/stories/1-5-runtime-gap-repair.md`（全量）
- `_bmad-output/implementation-artifacts/stories/1-5-runtime-full-closed-loop.md`（前 60 行：status/AC/Tasks/Dev Notes 边界）
- `_bmad-output/implementation-artifacts/audits/fixes/7-2-nf-1-ownership-split-20260706-2248.md`（全量）
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md`（全量）
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md`（grep：`allowed_actions`/`/menu`，命中 `:440,522,523,716`）
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md`（grep：`1-5-menu-actions-repair`/`NF-1`，无命中）
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md`（grep：`/menu`/`allowed_actions`，命中 `:198,206,295`）
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md`（grep：`allowed_actions`/`/menu`，命中 `:214,217,235`）
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_contract_binding.md`（grep：`1-5-menu-actions-repair`/`NF-1`，无命中）
- 代码/grep：`superinterviewer/runtime/runtime.py`、`superinterviewer/runtime/runtime_support.py`（`_menu_actions`/`_named_actions`/`read_only_menu`）、`superinterviewer/runtime/state_guard.py`
- git：`git status --short`、`git log --oneline -8`、`git diff HEAD -- superinterviewer/runtime/`
- glob：`tests/test_runtime_gap_repair.py`（存在）、`tests/test_runtime_full_closed_loop.py`（存在）、`tests/test_*menu*.py`（无匹配）

## Evidence（file_path:line_number）

- 目标 Story 状态 review：`_bmad-output/implementation-artifacts/stories/1-5-menu-actions-repair.md:7`
- sprint-status 登记 review：`_bmad-output/implementation-artifacts/sprint-status.yaml:46`
- story-index 登记 review + CONTROL_PLANE + 前置 `1-5`/`1-5-runtime-gap-repair`：`_bmad-output/implementation-artifacts/stories/story-index.md:45`
- baseline_commit = HEAD `cd2406c`：`_bmad-output/implementation-artifacts/stories/1-5-menu-actions-repair.md:2`
- Dev Agent Record 完整、`READY_FOR_REVIEW`：`_bmad-output/implementation-artifacts/stories/1-5-menu-actions-repair.md:49-66`
- Tasks 全部 `[x]`：`_bmad-output/implementation-artifacts/stories/1-5-menu-actions-repair.md:26-29`
- 归属边界（拥有 runtime.py/runtime_support.py，不拥有 CLI）：`_bmad-output/implementation-artifacts/stories/1-5-menu-actions-repair.md:36-42`
- 实现已在工作区（未提交），`_view()` 对 `read_only_menu` 用 `_menu_actions`：`superinterviewer/runtime/runtime.py:312-320`（`git diff HEAD`）
- `_menu_actions`/`_named_actions` 新增：`superinterviewer/runtime/runtime_support.py:153-172`（`git diff HEAD`）
- NF-1 归属剥离关闭：`_bmad-output/implementation-artifacts/audits/fixes/7-2-nf-1-ownership-split-20260706-2248.md:10`
- 最新 FAIL re-review 未持久化：`_bmad-output/implementation-artifacts/audits/fixes/7-2-nf-1-ownership-split-20260706-2248.md:17`
- 前置 1-5-runtime-full-closed-loop done：`_bmad-output/implementation-artifacts/stories/1-5-runtime-full-closed-loop.md:7`
- 前置 1-5-runtime-gap-repair done：`_bmad-output/implementation-artifacts/stories/1-5-runtime-gap-repair.md:7`
- 前置 1-5-runtime-gap-repair Dev Agent Record：`_bmad-output/implementation-artifacts/stories/1-5-runtime-gap-repair.md:245-303`
- 前置 1-5-runtime-gap-repair File List：`_bmad-output/implementation-artifacts/stories/1-5-runtime-gap-repair.md:292-298`
- `PHASE-ISSUE-001` OPEN、阻断规则仅约束 done 登记：`_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:26`
- FA-INV-01~10：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:251-260`
- 模块边界表（cli 输入边界 / runtime 控制面）：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:41-49`
- FR-8 来源（状态感知菜单）：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/prd-rewritten-v2.1.md:191-193`
- `allowed_actions[].action` 枚举：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md:523`
- `allowed_actions` 由 Runtime 派生：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md:214,217`
- C-18 fact_conflict 菜单 `[handle_conflict, view_evidence, end_session]`：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/components.md:30`
- 无独立 menu 测试：`tests/test_*menu*.py` glob 无匹配

## Execution Advice

**不允许进入 `bmad-dev-story`。**

理由：本 Story 已处于 `review` 状态（`1-5-menu-actions-repair.md:7`、`sprint-status.yaml:46`），Dev Agent Record 完整且 `Result=READY_FOR_REVIEW`（`1-5-menu-actions-repair.md:63`），实现已存在于工作区（`runtime.py:312-320`、`runtime_support.py:153-172`，未提交）。dev 阶段已完成，开工预检「是否可开始实现」的前提不成立。

下一正确步骤（非 dev）：
1. 独立 code-review（Story 明确「等待独立 review」，`1-5-menu-actions-repair.md:79`）。
2. 提交未跟踪/未提交产物（P2-4）。
3. 闭环 P2-2（五状态 `/menu` 测试覆盖）、P2-3（持久化 NF-1 re-review）、P2-1（FR-8 行号）。
4. `review -> done` 登记引用 `PHASE-ISSUE-001` 证据标准。

若意图从零重做 dev（不推荐）：须先显式 discard/stash 工作区未提交改动并 untrack Story/fix 文件，否则会与既有实现冲突或重复归属。即便如此，preflight 规则维度（前置/边界/台账）均 clean，规则上可 GO；但因实现已存在且与 FR-8/C-18/`allowed_actions` 枚举一致，重做无必要。

> 注：本报告为只读预检，未修改 Story、sprint-status、ledger 或任何代码。
