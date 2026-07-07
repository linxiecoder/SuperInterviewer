# 1-2-command-router Code Review（代码审计）

- 审计时间：2026-07-03 21:14
- 审计模式：`read-only`（只读审计，未修改任何文件）
- 目标 Story：`_bmad-output/implementation-artifacts/stories/1-2-command-router.md`
- 基线提交：`ff2c55043a22ccad9d5dafa7212243cb8c28e65c`
- 审计代理：GPT-5 Codex（review 阶段）

---

## Verdict：PASS

## Done Eligibility：YES

## Done Blockers：无

---

## P0：必须阻塞 done 的问题

无。

---

## P1：必须修复后才能 done 的问题

无。

---

## P2：可后续处理但需记录的问题

| P2 ID | 问题 | 分类 |
| --- | --- | --- |
| P2-1 | `story-index.md` 中 `1-2-command-router` 仍标记为 `ready-for-dev`，且总览计数未反映 `1-2` 进入 `review`，属快照滞后 | `fix-during-status-registration` |
| P2-2 | `PHASE-ISSUE-001`（`PROCESS-GATE-ALL`）台账仍为 `OPEN`，done registration 阶段必须声明采用的 review/re-review 证据标准 | `fix-during-status-registration` |
| P2-3 | `PHASE-ISSUE-002` 台账仍为 `OPEN`、证据字段为"待补"，需在状态登记同一步把状态回写为 `RESOLVED_PENDING_REVIEW`（或 `RESOLVED`）并填证据路径 | `fix-during-status-registration` |
| P2-4 | Story 文件缺少 `## Change Log` 章节（`0-1`、`1-1` 均有该章节），未记录 `ready-for-dev -> review` 的状态推进 | `fix-during-status-registration` |
| P2-5 | 0-1 产出的 `raw_command_valid.json` / `session_command_valid.json` 使用 `persona` 字段，而 AC7、`mvp_execution_design.md:560`、`events.schema.json:50-55`、`state.schema.json:48,90` 均要求 `persona_id`；1-2 实现本身字段无关（浅拷贝），但 fixture 命名与契约层其余部分不一致，将在 `1-4`/`1-5` 集成时暴露 | `fix-before-integration` |

---

## P2 Disposition：逐条列出每个 P2 的处理结论

- **P2-1**：`story-index.md` 仅表现为当前 Story 状态快照滞后。Story 正文 `Status: review`（`_bmad-output/implementation-artifacts/stories/1-2-command-router.md:7`）与 `sprint-status.yaml:40`（`1-2-command-router: review`）已一致。按 P2 硬性规则，必须分类为 `fix-during-status-registration`，不得分类为 `fix-before-next-story`。不阻塞当前 Story 的 `Done Eligibility：YES`。
- **P2-2**：`PHASE-ISSUE-001` 是跨 Story 流程门禁，触发时机为"每个 Story 的 done registration"（`_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:26`）。本审计为 review 阶段，done registration 报告尚未生成。Dev Agent Record 已声明沿用 `1-1` 的处理模式并引用复审证据标准（`1-2-command-router.md:142`）。状态登记代理须在 `1-2` done-registration 报告中显式声明采用的 review/re-review 证据标准。分类 `fix-during-status-registration`，不阻塞 `Done Eligibility：YES`。
- **P2-3**：`PHASE-ISSUE-002` 的阻断规则为"`1-2` review 前未给出'沿用/调整/产品接受'的结论，则不得登记 done"（`phase-issue-ledger.md:27`）。本审计已在 `Ledger Issue Review` 章节给出"沿用 0-1 已落地命名"的明确结论并附代码/测试证据，阻断条件未触发。台账回写（`OPEN -> RESOLVED_PENDING_REVIEW`）属于状态登记同一步动作（对齐 `1-1` 对 `PHASE-ISSUE-006` 的回写模式）。分类 `fix-during-status-registration`，不阻塞 `Done Eligibility：YES`。
- **P2-4**：`## Change Log` 章节缺失属非阻塞清洁度问题，可在状态登记同一步补写一行"`ready-for-dev -> review`"记录。分类 `fix-during-status-registration`，不阻塞 `Done Eligibility：YES`。
- **P2-5**：`persona` vs `persona_id` 不一致源于 0-1 的 fixture 内容（`superinterviewer/contracts/fixtures/raw_command_valid.json:9`、`session_command_valid.json:10`），不在 1-2 允许修改的文件范围内（1-2 仅可新增 `runtime/command_router.py` 与测试）。1-2 实现是字段无关的浅拷贝（`command_router.py:56-57,91-96`），inline 测试 `test_same_command_output_when_routed_twice` 已用 `persona_id` 验证 AC7（`tests/test_command_router.py:127-135`），故 1-2 本身满足 AC7。该不一致影响 `1-4`（`commit_domain_event` 构造 `session_created` 事件需要 `persona_id`，见 `events.schema.json:50-55`）与 `1-5` 闭环集成，但不影响当前 Story 登记 done。分类 `fix-before-integration`。

---

## Ledger Issue Review

已读取 `_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md` 全文，逐条核对归属 Story 与触发时机：

### `PHASE-ISSUE-001`（`PROCESS-GATE-ALL`）

- 台账状态：`OPEN`（`phase-issue-ledger.md:26`）。
- 归属：跨 Story 流程门禁，适用于所有 done registration。
- 本 Story 处理：Dev Agent Record 声明分类 `DEFERRED_NON_BLOCKING`，触发点为未来 done registration，沿用 `1-1` 证据标准模式（`1-2-command-router.md:142`）。
- 证据：`1-2-command-router.md:142`（Dev Agent Record 显式引用本 Issue 并声明处理模式）；`1-1-state-guard-done-registration-20260703-2020.md` 作为同模式先例。
- 判定：本 Story review 阶段不要求闭合；done registration 阶段必须显式声明证据标准。**保持 `OPEN`，等待状态登记阶段闭合**。不阻塞当前 `Done Eligibility`。

### `PHASE-ISSUE-002`（`1-2-command-router`，ProductDecision）

- 台账状态：`OPEN`，证据字段"待补"（`phase-issue-ledger.md:27`）。
- 归属：`1-2-command-router`，触发时机 `preflight`/`dev`/`review`。
- 阻断规则："`1-2` review 前未给出'沿用/调整/产品接受'的结论，则不得登记 done"。
- 本 Story 处理结论：**沿用 0-1 已落地命名**。
- 证据链：
  - 实现直接从 `superinterviewer/contracts/command.schema.json:26-34` 的 `x-raw-intent-to-command-role` 读取 7 类映射，未在 `command_router.py` 重定义 `intent`/`command_role` 字符串组（`command_router.py:123-143`）。
  - 落地的 7 个 token 为 `create_session_candidate`、`submit_answer_candidate`、`read_only_menu`、`finish_intent`、`exit_or_resume_display`、`conflict_resolution_candidate`、`report_request_candidate`（`command.schema.json:90-101`），与 `1-1` 消费端 `state_guard.py:8-16` 的 `CommandRole` `Literal` 完全一致，未产生第三份命名源。
  - 测试 `tests/test_command_router.py:91-103` 通过 fixture 驱动验证 7 类映射与 `session_command_valid.json` 一致。
  - Dev Agent Record 已记录决策依据（`1-2-command-router.md:143,152`）。
  - Preflight 报告 `_bmad-output/implementation-artifacts/audits/preflight/1-2-command-router-preflight-20260703-2200.md:62-70` 已给出同样建议结论并要求 review 阶段正式记录——本审计即为该正式记录。
- 判定：阻断条件（"review 前未给出结论"）**未触发**——结论已在本审计与 Dev Agent Record 中给出，且证据充分。**建议台账状态：`RESOLVED_PENDING_REVIEW`**，状态登记同一步回写证据路径。不阻塞 `Done Eligibility`。
- 备注：本 Issue 本质是"产品第一版 CLI 直觉"判断项，但 `command_role` 具体 token 已由 0-1（已 `done`，且 0-1 Dev Notes 明确为"首次工程化命名"）落地，并由 1-1 消费；1-2 若改名将直接破坏 0-1 契约与 1-1 枚举，因此"沿用 0-1 命名"是唯一一致性保持选择，产品判断空间已收窄至 0-1 阶段。token 本身的产品直觉问题归属 0-1，不回溯阻断 0-1。

### 其余台账问题

`PHASE-ISSUE-003`~`019` 归属其他 Story（`5-1`、`2-1`、`1-4`、`7-1`、`1-3`、`4-1`、`6-3`~`6-9`、`3-5`），与 `1-2-command-router` 无关，标为 `OUT_OF_SCOPE`，不要求当前 Story 修。

---

## AC Trace Matrix：每条 AC 对应代码、测试、证据

| AC | 要求 | 代码证据 | 测试证据 | 判定 |
| --- | --- | --- | --- | --- |
| AC1 | 7 类 intent → 7 类 command_role 完整映射 | `command_router.py:47-58,85-88,143`（字典驱动，映射源 `command.schema.json:26-34`） | `tests/test_command_router.py:91-103`（fixture 驱动 7 类逐一映射） | 满足 |
| AC2 | 复用 0-1 已落地 `command_role` 命名，不重定义 | `command_router.py:123-143`（从 `command.schema.json` 读取，无字符串重定义）；token 与 `state_guard.py:8-16` 一致 | `tests/test_command_router.py:91-103`（与 `session_command_valid.json` 对齐） | 满足 |
| AC3 | 输出不含 `state_decision`/`allowed`/`next_state`/`transition` | `command_router.py:17-21,47-58`（`SessionCommand` TypedDict 仅 4 字段） | `tests/test_command_router.py:19,102-103`（`FLOW_DECISION_FIELDS.isdisjoint` 断言） | 满足 |
| AC4 | 输入不得携带 `event_type`/`state_change`，携带则拒绝 | `command_router.py:44,99-102`（`FORBIDDEN_STATE_FIELDS` + `_reject_forbidden_fields`） | `tests/test_command_router.py:165-187`（两字段均断言拒绝） | 满足 |
| AC5 | 未知 `intent` 拒绝，不猜测映射 | `command_router.py:85-88`（`_command_role` 不在映射则抛 `CommandRouterError`） | `tests/test_command_router.py:157-163`（`unknown_intent` 断言拒绝） | 满足 |
| AC6 | 多行回答保留原文，不做内容处理 | `command_router.py:56-57,91-96`（`_payload` 浅拷贝 `dict(normalized_payload)`） | `tests/test_command_router.py:105-123`（含 `\n` 与多空格的原文逐字保留） | 满足 |
| AC7 | 创建会话 `resume_id`/`job_id`/`persona_id` 完整搬运 | `command_router.py:56-57,91-96`（payload 整体浅拷贝，不丢字段） | `tests/test_command_router.py:125-142`（inline `persona_id` 搬运 + 幂等） | 满足（注：0-1 fixture 用 `persona`，见 P2-5，但 1-2 实现字段无关，inline 测试用 `persona_id` 已证） |
| AC8 | 幂等/确定性转换 | `command_router.py:47-58`（纯函数，无随机性，模块级映射缓存只读） | `tests/test_command_router.py:125-142`（同输入两次输出相等） | 满足 |
| AC9 | 无副作用，不写 `events.jsonl`/`state.json`，不调 Agent/Tool/Memory | `command_router.py:113-143`（仅读 schema 文件，`route_command` 无 IO）；`1-2-command-router.md:169-170`（Dev Notes 声明） | `tests/test_command_router.py:82-88,144-153`（前后仓库文件集相等） | 满足 |
| AC10 | 至少 2 个失败样例：(a) 非法 intent；(b) 携带 `event_type` | `command_router.py:85-88,99-102` | `tests/test_command_router.py:157-163`（非法 intent）+ `165-175`（`event_type`）；另含 `state_change`（`177-187`） | 满足（提供 3 个失败样例，超过最低 2 个） |

---

## Boundary Check：逐条核对控制边界

| FA-INV | 内容 | 1-2 是否遵守 | 证据 |
| --- | --- | --- | --- |
| FA-INV-01 | Runtime 是唯一 CONTROL_PLANE | 是 | `command_router.py:47-58` 只做命令形态转换，不判定许可；`1-2-command-router.md:46` |
| FA-INV-02 | Runtime 是唯一 STATE OWNER（不得携带状态写入字段） | 是 | `command_router.py:44,99-102` 拒绝 `event_type`/`state_change`；`tests/test_command_router.py:165-187` |
| FA-INV-03 | Runtime 是唯一 FLOW OWNER（输出不得含流程决策字段） | 是 | `command_router.py:17-21` TypedDict 无决策字段；`tests/test_command_router.py:19,102-103` 断言 |
| FA-INV-04 | Agent Layer 只拥有 EXECUTION | 不适用（1-2 不涉及 Agent） | 未调用任何 Agent；`1-2-command-router.md:169` |
| FA-INV-05 | Tool Router 只拥有 TOOL ACCESS | 不适用（1-2 不涉及 Tool） | 未调用任何 Tool；`1-2-command-router.md:169` |
| FA-INV-06 | Memory Layer 只拥有 MEMORY | 不适用（1-2 不涉及 Memory） | 未调用 EventStore/Memory；`1-2-command-router.md:169` |
| FA-INV-07 | Policy 由 Runtime 强制，ReviewerAgent 只返回结果 | 不适用（1-2 不涉及 Reviewer） | — |
| FA-INV-08 | 框架输出先降级为 AgentDraft/ToolResult/ReviewResult | 不适用（1-2 不处理框架输出） | — |
| FA-INV-09 | `events.jsonl` 是事实源，`state.json` 是可重建快照 | 是 | `command_router.py` 不写任何 `events.jsonl`/`state.json`；`tests/test_command_router.py:144-153` |
| FA-INV-10 | `blocking_issue=fact_conflict` 是正交阻塞标记 | 不适用（1-2 不做状态判定，不把 `fact_conflict` 当生命周期态） | `route_command` 输出无 `lifecycle_state`/`blocking_issue` 字段 |

`FORBIDDEN DEPENDENCIES`（`execution_graph.md:150-159`）核对：1-2 未反向 import `state_guard.py`/`validation_gate.py`/`commit.py`/`runtime.py`，仅 import 标准库与 `command.schema.json`（只读）。无越界。

---

## Test Evidence：列出测试命令和结果

| 命令 | 结果 |
| --- | --- |
| `python -m unittest tests.test_command_router -v` | `Ran 7 tests ... OK` |
| `python -m unittest discover -s tests -v` | `Ran 73 tests ... OK`（含 0-1、1-1 全部回归测试） |
| `python superinterviewer/contracts/validate.py` | `ok: true`，全部 fixture `matched: true` |
| `python -m py_compile superinterviewer/runtime/command_router.py tests/test_command_router.py` | 退出码 0 |
| 代码体量 | `command_router.py` 110 pure LOC / 143 总行；`test_command_router.py` 133 pure LOC / 191 总行（均低于 250 行上限） |
| escape-hatch 扫描 | `grep -nE "Any\|type: ignore\|pyright: ignore\|except Exception\|except BaseException\|import asyncio\|pandas\|cast\(\|# noqa"` 无命中 |

测试质量核对：
- 成功路径：7 类 intent 逐一映射（`tests/test_command_router.py:91-103`）。
- 失败路径：非法 intent（`157-163`）、`event_type`（`165-175`）、`state_change`（`177-187`）。
- 边界路径：多行回答原文逐字保留（`105-123`）、幂等（`125-142`）、无文件系统副作用（`144-153`）。
- 测试以行为为主（输入→输出/异常），未陷入实现细节断言。

红灯/绿灯循环记录见 `1-2-command-router.md:156-161`，与本审计复跑结果一致。

---

## Status Consistency：Story 状态、sprint-status、Dev Agent Record、File List、story-index 一致性

| 项 | 值 | 来源 | 是否一致 |
| --- | --- | --- | --- |
| Story 正文 Status | `review` | `1-2-command-router.md:7` | — |
| `sprint-status.yaml` | `1-2-command-router: review`（`last_updated: 2026-07-03 22:45`） | `sprint-status.yaml:23,40` | 与 Story 正文一致 |
| Dev Agent Record | 已填写（Agent Model、Preflight Triage、验证记录、Completion Notes、File List 齐全） | `1-2-command-router.md:129-177` | 完整 |
| File List | `command_router.py`、`test_command_router.py`、Story 文件、`sprint-status.yaml` | `1-2-command-router.md:172-177` | 与实际产物一致（`git status` 确认 `command_router.py`、`test_command_router.py` 为新增未跟踪文件，存在） |
| `story-index.md` | `1-2-command-router` 标为 `ready-for-dev`，总览计数未含 `1-2` 的 `review` | `story-index.md:13-15,38` | **不一致（快照滞后）** → P2-1，分类 `fix-during-status-registration` |

前置依赖核对：
- `0-1-common-types-and-command-contracts`：`sprint-status.yaml:28` 为 `done`；`story-index.md:29` 为 `done`；`0-1` Story 正文 `Status: done`；产物 `command.schema.json`、fixtures、`tests/test_contract_schemas.py` 均存在并通过测试。前置满足。
- `1-1-state-guard`（并列节点）：`sprint-status.yaml:39` 为 `done`；产物 `state_guard.py`、`tests/test_state_guard.py` 存在并通过测试；`CommandRole` 枚举与 1-2 落地 token 一致。命名对齐满足。

---

## Required Fixes：给修复代理的最小修复清单

当前无 P0/P1，无需阻塞 done 的修复。以下为 P2 级修复清单（按分类归属处理）：

1. **（`fix-during-status-registration`，状态登记代理处理）**
   - 同步 `story-index.md` 中 `1-2-command-router` 状态为 `review`（以及登记 done 后同步为 `done`），刷新总览计数。
   - 生成 `1-2` done-registration 报告于 `_bmad-output/implementation-artifacts/audits/status/`，并在其中显式声明 `PHASE-ISSUE-001` 采用的证据标准（沿用 `1-1` 复审证据标准模式）。
   - 在状态登记同一步把 `phase-issue-ledger.md:27` 的 `PHASE-ISSUE-002` 状态由 `OPEN` 回写为 `RESOLVED_PENDING_REVIEW`（或 `RESOLVED`），证据字段填入 `superinterviewer/runtime/command_router.py`、`tests/test_command_router.py`、`1-2-command-router.md` Dev Agent Record 与本审计报告路径。
   - 在 Story 文件补 `## Change Log` 章节，记录 `ready-for-dev -> review`（及后续 `review -> done`）。

2. **（`fix-before-integration`，后续集成前处理，不在 1-2 范围）**
   - 修正 0-1 产出的 `superinterviewer/contracts/fixtures/raw_command_valid.json:9` 与 `session_command_valid.json:10` 的 `persona` 字段为 `persona_id`，使其与 AC7、`mvp_execution_design.md:560`、`events.schema.json:50-55`、`state.schema.json:48,90` 一致。该修复属 0-1 fixture 回写，须在 `1-4`/`1-5` 集成前完成；本审计不要求 1-2 修复（不在其允许修改范围）。

---

## Status Registration Handoff

- Story Key：`1-2-command-router`
- Review Verdict：`PASS`
- Done Eligibility：`YES`
- P0 Count：0
- P1 Count：0
- P2 Count：5
- P2 Disposition Summary：
  - P2-1（`story-index.md` 快照滞后）：`fix-during-status-registration`
  - P2-2（`PHASE-ISSUE-001` 证据标准声明）：`fix-during-status-registration`
  - P2-3（`PHASE-ISSUE-002` 台账回写）：`fix-during-status-registration`
  - P2-4（`## Change Log` 章节缺失）：`fix-during-status-registration`
  - P2-5（0-1 fixture `persona` vs `persona_id` 不一致）：`fix-before-integration`
- Blocking Codes：无
- Allowed Status Transition：`review -> done`

判定依据：`Verdict=PASS`、`Done Eligibility=YES`、`P0 Count=0`、`P1 Count=0`，且全部 P2 已登记并分类（无未分类 P2），测试证据完整（7 项单元测试 + 73 项回归 + 契约 fixture 校验全部通过），前置依赖 `0-1`/`1-1` 产物存在且一致，控制边界 FA-INV-01~10 未违反。`P2-5` 为 `fix-before-integration`，不影响当前 Story 登记 done。按硬性规则允许 `Allowed Status Transition：review -> done`。
