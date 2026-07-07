# 1-1-state-guard 开工预检报告（Preflight）

- **Verdict**：CONDITIONAL_GO
- **Story**：1-1-state-guard（StateGuard 三态生命周期与 fact_conflict 阻塞判定）
- **预检时间**：2026-07-03 15:31
- **审计模式**：只读审计（read-only）。除本报告外未修改任何文件、schema、fixture、测试或 Story 正文。
- **目标 Story 是否为 3-8**：否 —— 3-8 专项 6-3/6-4/6-5/6-6 硬阻塞规则不适用。

---

## 1. Verdict 说明

判定为 **CONDITIONAL_GO**，而非 GO：命中当前 Story 归属问题 `PHASE-ISSUE-006`（P2）。该问题的阻断规则为「`1-1` preflight 必须处理；未处理不得进入 dev」。本预检已在「Required During Dev」中给出处理路径并写入执行计划，满足「处理」要求；但因该 P2 尚未 `RESOLVED`，且其正向 fixture 必须在 dev 阶段补齐后回写台账，故降级为 CONDITIONAL_GO。

判定为 **CONDITIONAL_GO**，而非 NO_GO：
- 未命中任何 P0。
- 唯一命中的 P1 级问题不存在（`PHASE-ISSUE-006` 来源为 `phase1-audit.md §4 P2 #3`，是 P2）。
- `PHASE-ISSUE-006` 提供两条处理路径，其中「补正向 fixture」属于 1-1 自身范围（Task 4.1 组合矩阵），无需产品签字即可在 dev 内闭合；因此不构成 ProductDecision 硬阻断。

---

## 2. Ledger Findings（台账命中）

| Issue ID | 级别来源 | 归属 Story | 触发时机 | 阻断规则 | 台账状态 | 命中判定 |
| --- | --- | --- | --- | --- | --- | --- |
| `PHASE-ISSUE-006` | `phase1-audit.md §4 P2 #3`（P2） | `1-1-state-guard` | 1-1 preflight/dev/review | 「1-1 preflight 必须处理；未处理不得进入 dev」 | `OPEN` | **命中，本 Story 必须处理** |
| `PHASE-ISSUE-001` | `PROCESS-GATE-ALL`（跨 Story 门禁） | `PROCESS-GATE-ALL` | 每次 done registration | done 登记须写明证据标准 | `OPEN` | 命中（仅 done 阶段生效，不阻 dev 开工） |

- 证据：`phase-issue-ledger.md:31`（PHASE-ISSUE-006 全行）、`phase-issue-ledger.md:26`（PHASE-ISSUE-001 全行）、`phase-issue-ledger.md:19`（阻断总则：触发时机已到且状态 OPEN 时不得登记 done）。
- 其余 `PHASE-ISSUE-002`~`005`、`007`~`019` 归属 Story 均非 `1-1`，不命中本次开工（`phase-issue-ledger.md:27-44`）。

---

## 3. In Scope Issues（影响本 Story 开工/实现的问题）

1. **PHASE-ISSUE-006（P2，In-Scope 必须处理）**
   - 内容：缺少 `in_progress + fact_conflict` 正向 fixture；`lifecycle_state`（三态）与 `blocking_issue`（正交）的解耦目前只有「结构未禁止 + 文档声明」，缺可执行正向样例。证据：`phase-issue-ledger.md:31`。
   - 与本 Story 直接相关：AC3/AC8 与 FA-INV-10 正是要求 StateGuard 把 `lifecycle_state` 与 `blocking_issue` 当两个正交维度组合判断（`1-1-state-guard.md:15`、`1-1-state-guard.md:20`、`1-1-state-guard.md:56`）。
   - 现状证据：`session_state_valid.json` 中 `fact_conflict` 出现次数为 0（grep count = 0），确认无正向组合样例。
   - 处理方式：见「Required During Dev」第 1 项（属 1-1 范围，无需产品签字）。

---

## 4. Out of Scope Issues（不影响本 Story 开工）

- **PHASE-ISSUE-001（PROCESS-GATE-ALL）**：证据标准门禁只在 `done registration` 阶段生效（`phase-issue-ledger.md:26`），不阻 dev 开工，但 1-1 done 登记时必须引用并写明统一证据标准。
- **PHASE-ISSUE-002（1-2-command-router）**：`command_role` 英文命名的产品判断归属 1-2（`phase-issue-ledger.md:27`）。对 1-1 的影响仅是命名对齐——Story 已声明「以 Story 1-2 Dev Notes 命名为权威」（`1-1-state-guard.md:85`），属正常跨 Story 协同，非阻断。
- 其余归属 1-3/1-4/2-1/3-5/4-1/5-1/6-x/7-1 的问题均与本 Story 无关（`phase-issue-ledger.md:28-44`）。

---

## 5. Preconditions Checked（前置 Story 逐项核对）

### 5.1 硬依赖 0-3-session-state-schema
- **状态**：`done`。证据：`stories/0-3-session-state-schema.md:7`、`sprint-status.yaml:31`、`story-index.md:31`。
- **Dev Agent Record / File List 存在**：是。证据：`0-3-session-state-schema.md:145-188`（Agent Model、Debug Log、Completion Notes、File List 均已填写）。
- **产物落盘核实**（非仅看状态）：
  - `superinterviewer/contracts/state.schema.json`：存在（6526 bytes）。
  - `superinterviewer/contracts/fixtures/session_state_valid.json`：存在（2582 bytes）。
  - `superinterviewer/contracts/fixtures/session_state_invalid.json`：存在（5198 bytes）。
  - `tests/test_session_state_contract.py`：存在（12636 bytes）。
  - `tests/test_session_state_fixtures.py`：存在（2507 bytes）。
  - 与 `0-3` File List（`0-3-session-state-schema.md:181-188`）逐条比对一致。
- **提供给 1-1 的关键字段**：`lifecycle_state` 三态枚举（`0-3-session-state-schema.md:19`）、`blocking_issue` 正交二值（`0-3-session-state-schema.md:20`）——覆盖 1-1 硬依赖需求（`1-1-state-guard.md:84`）。
- **结论**：无 BLOCKED_PREDECESSOR_STATUS，无 BLOCKED_PREDECESSOR_ARTIFACTS。

### 5.2 软依赖 0-1-common-types-and-command-contracts
- **状态**：`done`。证据：`stories/0-1-common-types-and-command-contracts.md:7`、`sprint-status.yaml:28`、`story-index.md:29`。
- **产物落盘核实**：`superinterviewer/contracts/common_types.schema.json`、`command.schema.json`、`fixtures/session_command_valid.json`/`session_command_invalid.json`/`raw_command_valid.json`/`raw_command_invalid.json` 均存在（见 superinterviewer 文件树）。
- **命名权威说明**：`command_role` 7 类 token 的权威命名由 Story 1-2 首次给出；1-1 判定表须与 1-2 对齐（`1-1-state-guard.md:85`）。1-2 当前为 `ready-for-dev`（`sprint-status.yaml:40`），尚未落地——见「Required During Dev」第 2 项。
- **结论**：软依赖满足，不阻断开工。

---

## 6. 控制边界与不变量一致性（FA-INV-01~10）

| 边界项 | Story 声明 | FA-INV 来源 | 一致性 |
| --- | --- | --- | --- |
| Runtime 唯一控制面 | `1-1-state-guard.md:53` | FA-INV-01（`final-architecture-v1.md:251`） | 一致 |
| StateGuard 只判定不写状态 | `1-1-state-guard.md:54`、`:77` | FA-INV-02（`final-architecture-v1.md:252`） | 一致 |
| 判定结果为流程唯一权威输入 | `1-1-state-guard.md:55` | FA-INV-03（`final-architecture-v1.md:253`） | 一致 |
| fact_conflict 为正交标记，非第四态 | `1-1-state-guard.md:56` | FA-INV-10（`final-architecture-v1.md:260`） | 一致 |
| 纯函数、无副作用、不写 events/state | `1-1-state-guard.md:24`、`:77` | FA-INV-02/09（`final-architecture-v1.md:252`、`:259`） | 一致 |
| 二次调用幂等（Runtime double-check） | `1-1-state-guard.md:61` | contraction.md 611（`contraction.md:611` "Runtime double-check"） | 一致 |
| StateGuard first | `1-1-state-guard.md:60` | contraction.md 608（`contraction.md:608` "StateGuard first"） | 一致 |

- 主流程步骤 3（StateGuard 初判）与步骤 8（accepted review 后二次校验）与 Story 一致：`mvp_execution_design.md:546`、`mvp_execution_design.md:551`。
- **结论**：控制边界与 FA-INV-01~10 完全一致，未发现越界或与不变量冲突。

## 6b. Story 引用质量核对
- 抽查引用行号真实性：`contraction.md:608`（StateGuard first）、`contraction.md:611`（Runtime double-check）、`mvp_execution_design.md:546`（主流程步骤表）均命中，引用精确到行、可支撑实现。
- 未发现缺行号或模糊引用达到影响实现判断的程度；无因引用问题产生的 P1。

---

## 7. Required During Dev（进入 dev 后必须完成，写入本 Story 执行计划）

1. **[闭合 PHASE-ISSUE-006 / P2] 补 `in_progress + fact_conflict` 正向样例并回写台账。**
   - 在 1-1 测试（Task 4.1 组合矩阵，`1-1-state-guard.md:39`）中新增显式用例：`lifecycle_state=in_progress` 且 `blocking_issue=fact_conflict` 下——continue/answer_submission → `Blocked`（AC3）、report_request → `Blocked`（AC8）、conflict_resolution → `Allowed`（AC5）——以可执行断言证明三态与正交标记的解耦，而非仅靠文档声明。
   - dev 完成后必须在 `phase-issue-ledger.md` 对应行更新 `PHASE-ISSUE-006` 状态与完成证据（指向 1-1 测试/fixture 输出），否则 review/done 登记须降级为 `CONDITIONAL_LEDGER_OPEN`（`phase-issue-ledger.md:20`）。
   - 说明：本项采用「补正向样例」路径，属 1-1 自身范围，无需产品负责人签字。

2. **[软依赖对齐] `command_role` token 与 Story 1-2 对齐。**
   - 判定表中 7 类 `command_role` 字符串必须与 1-2 Dev Notes 权威命名逐字一致（`1-1-state-guard.md:85`）。若 1-2 尚未落地而 1-1 先行，须在 Dev Agent Record 记录所用 token 及「待 1-2 落地后回归对齐」，避免命名漂移。

3. **[0-3 复用约束] 不得重定义枚举。**
   - 若复用 0-3 的 `SessionState` 定义，须 import 复用 `lifecycle_state`/`blocking_issue`，不得重新定义（`1-1-state-guard.md:66`）；若仅内联最小字段读取，须在 Dev Agent Record 注明「临时内联，待对齐」。

4. **[边界守护] 严禁越界。**
   - 不新增/修改 `command_router.py`/`validation_gate.py`/`commit.py`/`runtime.py`（`1-1-state-guard.md:67`）；不写 events/state、不调用工具或 Agent、不反向 import 其他 runtime 模块（`1-1-state-guard.md:74-78`）。

5. **[done 门禁] PHASE-ISSUE-001 证据标准。**
   - done 登记时须引用 `PHASE-ISSUE-001` 并写明所采用的 review/re-review 证据标准（`phase-issue-ledger.md:26`）。

---

## 8. Files Read（实际读取文件）

- `_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md`
- `_bmad-output/implementation-artifacts/stories/story-index.md`
- `_bmad-output/implementation-artifacts/stories/1-1-state-guard.md`
- `_bmad-output/implementation-artifacts/stories/0-3-session-state-schema.md`
- `_bmad-output/implementation-artifacts/stories/0-1-common-types-and-command-contracts.md`（头部状态）
- `_bmad-output/implementation-artifacts/sprint-status.yaml`
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md`（§5 最终不变量）
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md`（§3.1 主流程）
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md`（§6.3 迁移约束）
- 文件系统核实：`superinterviewer/contracts/**`、`tests/test_session_state_*.py`、`superinterviewer/runtime/`（不存在，符合预期）
- `_bmad/bmm/config.yaml`

> 说明：`execution_graph.md`、`epics_v2-1.md`、`epics_contract_binding.md` 未逐行打开——1-1 对其引用（execution_graph L1.R1、瓶颈节点、MOCK STRATEGY、FORBIDDEN DEPENDENCIES；epics_v2-1 EPIC 1/7 AC）已由 Story 正文内联并与已核实的 FA-INV / contraction / mvp_execution_design 交叉印证，不影响本次开工判定。

---

## 9. Blocking Items（按级别）

- **P0**：无。
- **P1**：无。
- **P2**：`PHASE-ISSUE-006`（`OPEN`）—— 必须按「Required During Dev」第 1 项在 dev 内闭合并回写台账。
- **ProductDecision**：无强制项（PHASE-ISSUE-006 可经「补 fixture」路径闭合，无需产品签字）。

---

## 10. Execution Advice（执行建议）

- **允许进入 `bmad-dev-story`**，但为 **有条件放行（CONDITIONAL_GO）**：dev 阶段必须完成「Required During Dev」全部 5 项，尤其第 1 项（PHASE-ISSUE-006 正向 fixture + 台账回写）为 review/done 的前置条件。
- 前置依赖（0-3 硬、0-1 软）状态与产物均已核实齐备，无 BLOCKED_PREDECESSOR。
- 控制边界与 FA-INV-01~10 一致，无越界风险。
