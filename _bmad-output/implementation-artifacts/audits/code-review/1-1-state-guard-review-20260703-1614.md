# Code Review: 1-1-state-guard

- 审计对象：`_bmad-output/implementation-artifacts/stories/1-1-state-guard.md`（Status: review）
- 审计时间：2026-07-03 16:14
- 审计模式：只读（未修改任何文件）
- baseline_commit：`ff2c55043a22ccad9d5dafa7212243cb8c28e65c`

## Verdict：PASS

## Done Eligibility：YES

## Done Blockers：无

> 说明：本 Story 无 P0/P1，测试证据完整（66/66 通过并已实际复跑），全部 P2 已登记并分类。
> 余留的 `fix-during-status-registration` 项（ledger 回写、PROCESS-GATE 证据标准声明、story-index 同步）
> 按审计框架规则不阻塞 `Done Eligibility：YES`，但状态登记代理必须在登记 `done` 的同一步完成它们。

---

## P0：必须阻塞 done 的问题

无。

---

## P1：必须修复后才能 done 的问题

无。

---

## P2：可后续处理但需记录的问题

- **P2-1（状态快照滞后）**：`story-index.md:37` 显示 `1-1-state-guard` 状态为 `ready-for-dev`，而 Story 正文（`1-1-state-guard.md:7`）与 `sprint-status.yaml:39` 均为 `review`。Story 正文与 sprint-status 二者已一致，仅 story-index 是生成索引快照滞后，不影响真实执行门禁。
- **P2-2（PHASE-ISSUE-006 台账回写未完成）**：`PHASE-ISSUE-006` 的实质修复证据已存在（正向 fixture `session_20260703_fact_conflict` + 对应测试），但 `phase-issue-ledger.md:31` 该条状态仍为 `OPEN`，`完成证据` 列仍是"待补"。Dev Agent Record 明确写"未直接修改 `phase-issue-ledger.md`"（`1-1-state-guard.md:177`）。按 ledger §3，完成证据必须回写台账，否则登记不得写成无条件完成。
- **P2-3（PHASE-ISSUE-001 证据标准声明未落）**：`PHASE-ISSUE-001`（`PROCESS-GATE-ALL`）要求每次 `done registration` 报告显式写明采用的 review/re-review 证据标准（`phase-issue-ledger.md:26`）。本次仅到 `review`，Story 已将其分类为 `DEFERRED_NON_BLOCKING`（`1-1-state-guard.md:169`），尚未落地。
- **P2-4（command_role 命名跨 Story 漂移风险）**：本 Story 生产代码使用的 7 个 `command_role` token 与 `0-1`（已 done）权威契约 `command.schema.json:92-100` 完全一致；但 Story 1-1 AC 正文（如 AC3 的 `answer_submission_candidate`、AC6 的 `readonly_menu`/`readonly_exit`、AC7/8/9 的 `report_request_candidate` 语境）与 Story 1-2 AC2（`1-2-command-router.md:14`）仍使用旧 token（`answer_submission_candidate`/`readonly_menu`/`end_intent_candidate`/`readonly_exit`）。代码方向正确（对齐 done 契约 0-1），但 1-2 若按其 stale AC2 实现将与 0-1/1-1 三方漂移。该命名判断项由 `PHASE-ISSUE-002` 归属 `1-2`（`phase-issue-ledger.md:27`）跟踪。
- **P2-5（测试完整性微缺口）**：AC10（create_session）在 `blocking_issue=fact_conflict` 组合下未被显式断言。代码 `state_guard.py:58-59` 对 `create_session_candidate` 无条件 `Allowed`（与 contraction §6.2 "fact_conflict 只阻塞继续模拟/报告生成/受影响故事卡片保存" 一致，创建新会话不属于此三类，故行为正确），但 `test_fact_conflict_blocks_progress_and_report_when_fixture_loaded` 未覆盖该角色在 fact_conflict 下的路径。只读角色在 fact_conflict 下已被 `test_readonly_roles_when_valid_state_changes` 覆盖。

## P2 Disposition（逐条处理结论）

| P2 | 分类 | 理由 |
| --- | --- | --- |
| P2-1 | `fix-during-status-registration` | story-index 仅为状态快照滞后，Story 正文与 sprint-status 已一致；按硬性规则必须归此类，不得归 `fix-before-next-story`。 |
| P2-2 | `fix-during-status-registration` | 实质证据（fixture + 通过的测试）已就绪并经本审计复核；余留动作仅为把 `RESOLVED`/证据路径回写台账，属登记期簿记，不影响 done 实质条件。 |
| P2-3 | `fix-during-status-registration` | `PROCESS-GATE-ALL`，本质是 done-registration 阶段门禁；仅需在登记报告中声明证据标准即可闭合。 |
| P2-4 | `fix-before-next-story` | 不影响 1-1 登记 done（1-1 已正确对齐 0-1），但会影响 `1-2` 开工正确性；须在 `1-2` preflight（`PHASE-ISSUE-002`）以 0-1 为权威统一命名。 |
| P2-5 | `defer` | 纯测试完整性，行为已由契约与既有 AC10（in_progress+null）覆盖证明正确；非阻塞清洁度项。 |

> 无未分类 P2，故不触发 `BLOCKED_P2_TRIAGE_OR_FIX_REQUIRED`。

---

## AC Trace Matrix

| AC | 代码证据 | 测试证据 | 结论 |
| --- | --- | --- | --- |
| AC1 三态合法性 + 非法拒绝 | `state_guard.py:90-95`（`_parse_lifecycle_state`） | `test_state_guard.py:97-109`（`archived`→raise） | PASS |
| AC2 blocking_issue 两值 + 拒绝 | `state_guard.py:98-103`（`_parse_blocking_issue`） | `test_state_guard.py:97-109`（`pending_review`→raise） | PASS |
| AC3 fact_conflict 阻塞回答提交/继续 | `state_guard.py:62-65` | `test_state_guard.py:131,134`（submit/finish→BLOCKED） | PASS |
| AC4 fact_conflict 阻塞报告生成 | `state_guard.py:66-68` | `test_state_guard.py:134`（report→BLOCKED） | PASS |
| AC5 fact_conflict 不阻塞冲突处理 | `state_guard.py:60-61` | `test_state_guard.py:134`（conflict→ALLOWED） | PASS |
| AC6 只读命令始终 ReadOnly | `state_guard.py:56-57` | `test_state_guard.py:111-124`（全 3×2 组合） | PASS |
| AC7 completed 拒绝二次报告 | `state_guard.py:116-121`（`completed`→BLOCKED） | `test_state_guard.py:148`（completed→BLOCKED） | PASS |
| AC8 in_progress 拒绝报告 | `state_guard.py:116-121`（`in_progress`→BLOCKED） | `test_state_guard.py:146`（in_progress→BLOCKED） | PASS |
| AC9 pending_report+null 允许报告 | `state_guard.py:118-119` | `test_state_guard.py:147`（pending_report→ALLOWED） | PASS |
| AC10 create_session 允许 | `state_guard.py:58-59` | `test_state_guard.py:166`（in_progress+null→ALLOWED） | PASS（fact_conflict 组合未显式测，见 P2-5） |
| AC11 输出枚举封闭（3 值） | `state_guard.py:32-36`（`@unique StrEnum`） | `test_state_guard.py:90-95` | PASS |
| AC12 纯函数/无副作用/确定性 | `state_guard.py:49-71`（staticmethod，零 I/O，无跨调用状态） | `test_state_guard.py:179-197`（两次调用一致 + 无文件写入） | PASS |
| AC13 支持二次调用（幂等语义） | `state_guard.py:49`（无实例状态） | `test_state_guard.py:189-193` | PASS |

---

## Boundary Check（逐条核对控制边界）

| 边界 | 结论 | 证据 |
| --- | --- | --- |
| FA-INV-02：只判定不写状态 | 遵守 | `state_guard.py` 全文无 `open`/`write`/`append_event`；`test_state_guard.py:194-195` 断言无 `events.jsonl`/`state.json` 生成 |
| FA-INV-03：判定结果为唯一权威输出 | 遵守 | `evaluate` 仅返回 `StateDecision` 枚举，无其他副产物 |
| FA-INV-10：fact_conflict 正交、非第四态 | 遵守 | `LifecycleState`（`state_guard.py:17`）与 `BlockingIssue`（`:18`）独立类型；`_has_fact_conflict`（`:106-113`）单独判定，从未把 `fact_conflict` 混入 lifecycle 分支 |
| 不生成自然语言正文 | 遵守 | 仅返回枚举，无文本生成 |
| 不执行外部工具 | 遵守 | 仅 import 标准库 `dataclasses`/`enum`/`typing`（`state_guard.py:1-5`） |
| 不实现 Agent/Tool/Memory/CLI | 遵守 | 模块仅含 StateGuard 判定逻辑 |
| 不反向 import command_router/validation_gate/commit | 遵守 | 无相关 import；未创建/修改这些文件（File List 与 `git status` 一致） |
| 只在 `runtime/state_guard.py`(+`__init__.py`) 落地 | 遵守 | 新增文件与 Story 声明一致 |
| 复用 0-3 而非重定义 | 符合内联回退策略 | 0-3 仅产出 `state.schema.json`（JSON schema）+ validator stub，无可 import 的 Python 枚举；代码按 Dev Notes 回退策略以 `Protocol`（`state_guard.py:27-29`）只读 `lifecycle_state`/`blocking_issue` 两字段，未重定义 SessionState 全量 |

---

## Test Evidence（测试命令与结果）

| 命令 | 结果 |
| --- | --- |
| `python -B -m unittest tests.test_state_guard -v` | 7 passed（OK） |
| `python -B -m unittest tests.test_session_state_fixtures -v` | 2 passed（含 fact_conflict 正向 fixture 校验 OK） |
| `python -B -m unittest discover` | 66 passed（OK） |

- 关键断言复核：`test_fact_conflict_blocks_progress_and_report_when_fixture_loaded` 从 `session_state_valid.json` 加载 `in_progress+fact_conflict` 正向样例，并断言 `validate_session_state` 返回 `[]`（fixture 合法），再验证 submit/finish/report→BLOCKED、conflict→ALLOWED，闭合 `PHASE-ISSUE-006` 的可执行证据要求。

---

## Ledger Issue Review（台账问题审查）

| Issue | 归属 | 触发时机 | 本 Story 证据 | 建议状态 |
| --- | --- | --- | --- | --- |
| `PHASE-ISSUE-006` | `1-1-state-guard` | preflight/dev/review | fixture `session_state_valid.json`（`session_20260703_fact_conflict`, in_progress+fact_conflict, validator 通过）+ `test_state_guard.py:126-142`（阻塞/放行矩阵）；实质证据充分且已复核 | `RESOLVED`（证据充分）——**但台账条目本身仍为 `OPEN`，需在状态登记时回写**（见 P2-2） |
| `PHASE-ISSUE-001` | `PROCESS-GATE-ALL` | 每次 done registration | 本次仅到 review，Story 分类 `DEFERRED_NON_BLOCKING`；证据标准声明待 done 登记时落地 | 保持 `OPEN`，登记 done 时必须闭合（见 P2-3） |
| `PHASE-ISSUE-002` | `1-2-command-router` | 1-2 preflight/dev/review | 与本 Story 无关（1-1 已正确对齐 done 契约 0-1）；跨 Story 命名统一是 1-2 职责 | `OUT_OF_SCOPE`（1-1 不修；见 P2-4） |

- 是否允许状态进入 done：**允许**，前提是状态登记代理在同一步完成 P2-2（`PHASE-ISSUE-006` 台账回写为 `RESOLVED` 并填证据路径）与 P2-3（`PHASE-ISSUE-001` 证据标准声明）。
- 台账建议更新：登记时把 `PHASE-ISSUE-006` 状态改为 `RESOLVED`，完成证据填 `superinterviewer/contracts/fixtures/session_state_valid.json` + `tests/test_state_guard.py:126-142` + 本审计报告路径。

---

## Status Consistency（状态一致性）

| 载体 | 值 | 一致性 |
| --- | --- | --- |
| Story 正文 `1-1-state-guard.md:7` | `review` | 基准 |
| `sprint-status.yaml:39` | `review` | 一致 |
| Dev Agent Record（Completion Notes / Issue Handling） | 与实现、测试、fixture 对应 | 一致 |
| File List（`1-1-state-guard.md:204-209`） | 6 项，全部实际存在且与 `git status` 变更集吻合 | 一致 |
| `story-index.md:37` | `ready-for-dev` | **滞后**（快照未刷新，见 P2-1；不影响门禁） |

结论：Story 正文、sprint-status、Dev Agent Record、File List 四者一致且满足 done 实质条件；仅 story-index 快照滞后，属登记期同步项。

---

## Required Fixes（给修复代理的最小修复清单）

本 Story 无 P0/P1，**无需 dev 侧代码修复**。以下为状态登记阶段（status-registration-only 范围内）必须执行的簿记动作：

1. 将 `phase-issue-ledger.md` 中 `PHASE-ISSUE-006` 状态由 `OPEN` 改为 `RESOLVED`，`完成证据` 填 `superinterviewer/contracts/fixtures/session_state_valid.json`（`session_20260703_fact_conflict`）+ `tests/test_state_guard.py:126-142` + 本报告路径。
2. 在 done-registration 报告中显式引用 `PHASE-ISSUE-001` 并写明本次采用的 review 证据标准（单轮 review 即满足 Done Eligibility 的理由：无 P0/P1、AC 全覆盖、66/66 测试通过并经审计复跑）。
3. 同步 `story-index.md:37` 的 `1-1-state-guard` 状态为 `done`（或与 sprint-status 对齐）。

> P2-4（1-2 命名统一）与 P2-5（补 create_session+fact_conflict 测试）不在本 Story 修复范围，分别由 `1-2` preflight（`PHASE-ISSUE-002`）与后续清洁度处理承接。

---

## Status Registration Handoff（给状态登记代理的结论）

- **Story Key**：`1-1-state-guard`
- **Review Verdict**：`PASS`
- **Done Eligibility**：`YES`
- **P0 Count**：0
- **P1 Count**：0
- **P2 Count**：5
- **P2 Disposition Summary**：
  - P2-1 story-index 快照滞后 → `fix-during-status-registration`
  - P2-2 PHASE-ISSUE-006 台账回写 → `fix-during-status-registration`
  - P2-3 PHASE-ISSUE-001 证据标准声明 → `fix-during-status-registration`
  - P2-4 command_role 命名跨 1-2 漂移风险 → `fix-before-next-story`
  - P2-5 create_session+fact_conflict 测试缺口 → `defer`
- **Blocking Codes**：无
- **Allowed Status Transition**：`review -> done`

> 前置条件（登记时必须同步完成，属 status-registration-only 范围）：执行 Required Fixes 第 1–3 项。三项均为登记期簿记动作，不构成 P0/P1，符合 `Allowed Status Transition：review -> done` 的四项硬性条件（Verdict PASS + Done Eligibility YES + P0=0 + P1=0）。
