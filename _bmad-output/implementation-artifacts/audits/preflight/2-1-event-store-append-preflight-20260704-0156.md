# Story 2-1 开工预检报告（Implementation Readiness Preflight）

- Story：`2-1-event-store-append`
- 预检类型：单 Story 开工预检（只读审计，除本报告外不修改任何文件）
- 预检时间：2026-07-04 01:56
- 工作区：`D:\Code\SuperInterviewer`
- 目标 Story 文件：`_bmad-output/implementation-artifacts/stories/2-1-event-store-append.md`

---

## Verdict：CONDITIONAL_GO

Story 2-1 前置 0-2/0-3 均为 `done` 且产物齐备，控制边界与 FA-INV-01~10 一致，引用带行号可支撑实现。
存在一条归属本 Story 的 P2 台账问题（`PHASE-ISSUE-004`，OPEN）和一处 Story 正文文案错误（AC4/Task 1.1「15 种」与实际 16 种枚举不一致，P1 非阻塞），均不阻断开工，但必须在执行计划中落实处理动作并在 review/done 前关闭。

---

## Story

`2-1-event-store-append` — EventStore append-only 事件追加（EPIC 2 Event Sourcing System，MEMORY_LAYER）。
Status：`ready-for-dev`（`_bmad-output/implementation-artifacts/stories/2-1-event-store-append.md:3`）。

提取要点：
- AC1-AC10：只追加不覆盖、`event_id` 唯一、`sequence` 严格递增、`event_type` 枚举校验、payload 最小校验、`report_generated` 幂等、必需字段完整性、合法写入路径、拒绝无副作用、不做流程决策（`2-1-event-store-append.md:11-22`）。
- Tasks：事件校验器 / append-only 写入 / `append_event` 接口 / 单元测试（`2-1-event-store-append.md:24-44`）。
- 控制边界：MEMORY_LAYER，不得返回 `next_action`/`transition`/`state_change`，不实现 Runtime/commit/`rebuild_state`/`MemoryReadAdapter`（`2-1-event-store-append.md:48-74`）。
- 依赖前置：`0-2-domain-event-schema`、`0-3-session-state-schema`（`2-1-event-store-append.md:76-79`）。
- fake/stub/real 策略：本 Story 实现真实 `append_event` 逻辑；测试用 `tempfile.TemporaryDirectory()` + 手写 fixture；禁止引入新第三方依赖（`2-1-event-store-append.md:81-97`）。
- 可修改文件位置：建议新增 `superinterviewer/storage/session_store.py`、`superinterviewer/storage/workspace_store.py`，事件枚举/payload 校验复用 0-2 的 `superinterviewer/contracts/domain_event.py` 或 `events.schema.json`（`2-1-event-store-append.md:62-67`）。

---

## Blocking Items

### P0
无。

### P1（非阻塞，但须在 dev 阶段修正文案）
- **P1-1：AC4 与 Task 1.1 枚举计数文案错误（「15 种」与实际 16 种不一致）**
  - 证据：`_bmad-output/implementation-artifacts/stories/2-1-event-store-append.md:16`（AC4 文案「15 种允许枚举」）与 `:28`（Task 1.1「15 种允许值」），但同处实际列出的 `event_type` 共 16 个（`resume_registered`…`runtime_error_recorded`）。
  - 权威基线：`superinterviewer/contracts/events.schema.json:165-185`（`event_type.enum` 16 值）；`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md:51-70`（16 值表）；`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md:231-248`（16 值枚举）。
  - 阻断判定：不阻断开工。AC4 内嵌的枚举清单本身完整且与 0-2 落地产物一致，Dev Notes `:66-67` 已要求复用 0-2 的 `events.schema.json`、不得重复定义枚举，开发者会以 16 值为准。「15」为文案笔误，不影响实现判断，但须在 dev 阶段把「15 种」更正为「16 种」。

### P2
- **P2-1：`PHASE-ISSUE-004`（归属 2-1，OPEN）**
  - 证据：`_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:29`（归属 Story = `2-1-event-store-append`，触发时机 = `2-1` preflight、dev、review，状态 `OPEN`）。
  - 必须动作：在 EventStore append 实现中补齐无效 `event_id` 的拒绝证据，或由架构明确接受 schema 现状。
  - 阻断规则：`2-1` review 前无拒绝证据或接受记录，则不得 done（仅阻断 done，不阻断 dev）。
  - 处理路径：本 Story AC2（`event_id` 全局唯一拒绝，`:14`）与 AC7（必需字段完整性拒绝，`:19`）已要求实现该拒绝能力；dev 阶段必须产出对应失败 fixture/test 并在 review 时引用为完成证据。

### ProductDecision
无。

---

## Preconditions Checked

| 前置 Story | 状态 | 产物证据 | 结论 |
| --- | --- | --- | --- |
| `0-2-domain-event-schema` | `done`（`0-2-domain-event-schema.md:7`；`sprint-status.yaml:29`；`story-index.md:30`） | Dev Agent Record `0-2-domain-event-schema.md:148-193`；File List `:186-193`；实际产物均存在：`superinterviewer/contracts/events.schema.json`、`superinterviewer/contracts/fixtures/domain_event_valid.json`、`superinterviewer/contracts/fixtures/domain_event_invalid.json`、`tests/test_domain_event_contract.py`（见 `Bash ls` 实测） | 通过 |
| `0-3-session-state-schema` | `done`（`0-3-session-state-schema.md:7`；`sprint-status.yaml:30`；`story-index.md:31`） | Dev Agent Record `0-3-session-state-schema.md:145-187`；File List `:179-187`；实际产物均存在：`superinterviewer/contracts/state.schema.json`、`superinterviewer/contracts/fixtures/session_state_valid.json`、`superinterviewer/contracts/fixtures/session_state_invalid.json`、`tests/test_session_state_contract.py`、`tests/test_session_state_fixtures.py`（见 `Bash ls` 实测） | 通过 |

无 `BLOCKED_PREDECESSOR_STATUS`，无 `BLOCKED_PREDECESSOR_ARTIFACTS`。
本 Story 非 `3-8-real-model-harness-integration`，6-3/6-4/6-5/6-6 硬性检查不适用。

---

## Ledger Findings

### In Scope Issues（归属 2-1 或 PROCESS-GATE-ALL）
| Issue ID | 归属 | 状态 | 级别 | 阻断规则 | 对开工影响 |
| --- | --- | --- | --- | --- | --- |
| `PHASE-ISSUE-004` | `2-1-event-store-append` | `OPEN` | P2 | `2-1` review 前无拒绝证据或接受记录，则不得 done | 不阻断 dev；须在执行计划落实，dev 产出无效 `event_id` 拒绝证据后于 review 关闭 |
| `PHASE-ISSUE-001` | `PROCESS-GATE-ALL` | `OPEN` | P2（流程门禁） | done-registration 未写明证据标准则降级为 `BLOCKED_LEDGER_OPEN` | 不阻断 dev；仅约束 done registration 阶段 |

### Out of Scope Issues（归属其他 Story）
| Issue ID | 归属 Story | 状态 |
| --- | --- | --- |
| `PHASE-ISSUE-002` | `1-2-command-router` | `RESOLVED` |
| `PHASE-ISSUE-003` | `5-1-memory-read-adapter` | `OPEN` |
| `PHASE-ISSUE-005` | `1-4-commit-domain-event` | `CLOSED` |
| `PHASE-ISSUE-006` | `1-1-state-guard` | `RESOLVED` |
| `PHASE-ISSUE-007` | `7-1-cli-shell-fake-runtime` | `OPEN` |
| `PHASE-ISSUE-008` | `1-3-runtime-validation-gate` | `CLOSED` |
| `PHASE-ISSUE-009` | `4-1-tool-router-and-policy-engine` | `OPEN` |
| `PHASE-ISSUE-010` | `6-3-skill-content-coverage-plan-v1` | `OPEN` |
| `PHASE-ISSUE-011` | `6-4-skill-content-question-generation-v1` | `OPEN` |
| `PHASE-ISSUE-012` | `6-5-skill-content-backend-feedback-v1` | `OPEN` |
| `PHASE-ISSUE-013` | `6-6-skill-content-review-contract-v1` | `OPEN` |
| `PHASE-ISSUE-014` | `6-7-skill-content-fact-conflict-v1` | `OPEN` |
| `PHASE-ISSUE-015` | `6-8-skill-content-report-generation-v1` | `OPEN` |
| `PHASE-ISSUE-016` | `6-9-skill-content-story-card-v1` | `OPEN` |
| `PHASE-ISSUE-017` | `1-3-runtime-validation-gate` | `CLOSED` |
| `PHASE-ISSUE-018` | `3-5-reviewer-agent-fake-harness` | `OPEN` |
| `PHASE-ISSUE-019` | `7-1-cli-shell-fake-runtime` | `OPEN` |

来源：`_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:26-44`。

---

## Required During Dev

1. **复用 0-2 契约，不得重复定义枚举**：事件 `event_type` 16 值枚举与 `x-payload-required-fields` 必须复用 `superinterviewer/contracts/events.schema.json:39-184`，不得在 `storage/` 内重新定义一份不一致版本（Dev Notes `_bmad-output/implementation-artifacts/stories/2-1-event-store-append.md:66-67,103`）。
2. **修正 AC4/Task 1.1 文案**：将 `2-1-event-store-append.md:16` 与 `:28` 的「15 种」更正为「16 种」，与 `events.schema.json` 16 值枚举对齐（P1-1）。
3. **关闭 `PHASE-ISSUE-004`**：dev 阶段产出「无效 `event_id`（空/重复）被拒绝且文件不变」的 fixture/test 证据，满足 AC2/AC7；review 时引用该证据并将台账状态由 `OPEN` 推进为 `RESOLVED`（`phase-issue-ledger.md:29`）。
4. **`report_generated` 幂等基于事件流扫描**：按 Dev Notes `:79` 要求，幂等校验通过扫描当前会话事件流判断，不读取尚未实现的 `rebuild_state`/`state.json`，避免对 2-2 产生依赖。
5. **依赖方向**：`storage/` 只能依赖 `contracts/`，不得 import `agents/` 或 `runtime/state_machine.py`（`mvp_execution_design.md:616-618`）。
6. **写权限边界**：`events.jsonl` 唯一写入方是 Runtime（经 `commit_domain_event`）；本 Story 实现的是 Runtime 调用的底层存储原语，不得设计成可被 `agents/`/`tools/`/`cli/` 直接调用的公开入口（`mvp_execution_design.md:626`；`2-1-event-store-append.md:60,73`）。注意：`superinterviewer/runtime/commit.py:47-51` 已定义 `WorkspaceStore` Protocol（含 `append_event`/`rebuild_state`），2-1 的 `WorkspaceStore` 实现需与该 Protocol 签名对齐；`rebuild_state` 留给 2-2，可先占位。
7. **done registration**：登记 done 前按 `PHASE-ISSUE-001` 写明采用的 review/re-review 证据标准，否则降级为 `BLOCKED_LEDGER_OPEN`。

---

## Files Read

- `_bmad-output/implementation-artifacts/stories/2-1-event-store-append.md`
- `_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md`
- `_bmad-output/implementation-artifacts/stories/story-index.md`
- `_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md`
- `_bmad-output/implementation-artifacts/stories/0-3-session-state-schema.md`
- `_bmad-output/implementation-artifacts/sprint-status.yaml`
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md`
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md`（§1.4 140-170、§2.2 191-248、§3.3 600-641）
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md`
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md`（EPIC 2 43-70）
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md`（§0 7-16、§1.2 28-70、§1.3 72-108）
- `superinterviewer/contracts/events.schema.json`
- `superinterviewer/runtime/commit.py`（核对 `WorkspaceStore` Protocol 与写权限边界）
- 目录实测：`superinterviewer/contracts/`、`superinterviewer/contracts/fixtures/`、`superinterviewer/runtime/`、`tests/`（确认 0-2/0-3 产物存在、`storage/` 尚未创建）

> `epics_contract_binding.md` 未在本次预检中逐行读取（其契约绑定结论已由 `contraction.md` 与 `epics_v2-1.md` EPIC 2 范围体现，且本 Story 控制边界核对以 `final-architecture-v1.md` FA-INV-01~10 为准，已完成核对）。

---

## Evidence

- 目标 Story Status=ready-for-dev：`_bmad-output/implementation-artifacts/stories/2-1-event-store-append.md:3`
- 依赖前置声明：`_bmad-output/implementation-artifacts/stories/2-1-event-store-append.md:76-79`
- 0-2 done：`_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:7`；`_bmad-output/implementation-artifacts/sprint-status.yaml:29`
- 0-2 File List：`_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:186-193`
- 0-2 产物存在：`superinterviewer/contracts/events.schema.json:1-254`；`superinterviewer/contracts/fixtures/domain_event_valid.json`、`domain_event_invalid.json`（`Bash ls superinterviewer/contracts/fixtures/` 实测）
- 0-3 done：`_bmad-output/implementation-artifacts/stories/0-3-session-state-schema.md:7`；`_bmad-output/implementation-artifacts/sprint-status.yaml:30`
- 0-3 File List：`_bmad-output/implementation-artifacts/stories/0-3-session-state-schema.md:179-187`
- 0-3 产物存在：`superinterviewer/contracts/state.schema.json`；`session_state_valid.json`、`session_state_invalid.json`、`tests/test_session_state_contract.py`、`tests/test_session_state_fixtures.py`（`Bash ls` 实测）
- FA-INV-06/FA-INV-09：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:256,259`
- Memory 不能控流（FORBIDDEN DEPENDENCIES）：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md:156`
- 写权限（events.jsonl 唯一写入方=Runtime 经 commit_domain_event）：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md:626`
- 依赖方向（storage 不得 import agents/runtime）：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md:616-618`
- 事件枚举 16 值权威基线：`superinterviewer/contracts/events.schema.json:165-185`；`contraction.md:51-70`；`mvp_execution_design.md:231-248`
- AC4「15 种」文案与 16 值清单不一致：`_bmad-output/implementation-artifacts/stories/2-1-event-store-append.md:16`（计数）、`:16`（清单 16 项）、`:28`（Task 1.1「15 种」）
- `PHASE-ISSUE-004` 归属 2-1 / OPEN / 阻断 done：`_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:29`
- `PHASE-ISSUE-001` PROCESS-GATE-ALL / OPEN：`_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:26`
- Runtime 侧已存在 `WorkspaceStore` Protocol（`append_event`/`rebuild_state`）：`superinterviewer/runtime/commit.py:47-51`，`commit_domain_event` 调用 `store.append_event` 于 `:138`（2-1 实现须与之签名对齐）
- `storage/` 目录尚未创建（`Bash ls superinterviewer/storage/` 报 No such file or directory），符合本 Story「首次创建该目录树」预期：`_bmad-output/implementation-artifacts/stories/2-1-event-store-append.md:67,101`

---

## Execution Advice

允许进入 `bmad-dev-story`，但为 **CONDITIONAL_GO**，dev 执行计划必须包含：

1. 复用 `superinterviewer/contracts/events.schema.json` 的 16 值枚举与 `x-payload-required-fields`，不在 `storage/` 重复定义。
2. 修正 Story 正文 AC4/Task 1.1 的「15 种」→「16 种」文案（P1-1）。
3. 在 dev 中产出无效 `event_id` 拒绝证据以关闭 `PHASE-ISSUE-004`（P2-1），并在 review 前完成台账状态推进。
4. `WorkspaceStore` 实现签名对齐 `superinterviewer/runtime/commit.py:47-51` 的 Protocol；`rebuild_state` 留给 2-2 占位。
5. done registration 阶段按 `PHASE-ISSUE-001` 写明证据标准。

Verdict 非 `GO`，故不得在以上条件落实前直接进入实现收尾；但可在以上条件作为执行计划一部分的前提下开始 dev。
