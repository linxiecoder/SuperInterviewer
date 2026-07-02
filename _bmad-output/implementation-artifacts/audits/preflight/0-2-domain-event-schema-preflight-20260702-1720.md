# Story 0-2 开工预检报告

Verdict：CONDITIONAL_GO

Story：0-2-domain-event-schema

## Blocking Items

### P0

- 无。未触发 `BLOCKED_PREDECESSOR_STATUS`；未触发 `BLOCKED_PREDECESSOR_ARTIFACTS`。

### P1

- `EVENT_TYPE_COUNT_CONFLICT`：目标 Story 内部对允许事件数量存在 15 / 16 冲突，且会影响实现判断。Story 正文开头写“15 个允许事件类型”，见 `_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:8`；AC5 明确列出 16 个值并要求不得多也不得少，见 `_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:17`；失败样例说明仍写“不在 15 个允许值中”，见 `_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:23`；任务项写“15 个枚举值”，见 `_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:32`；测试方式又写“15 个允许值”，见 `_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:97`。源文档实际支持 16 个事件类型：`mvp_execution_design.md` 从 `resume_registered` 到 `runtime_error_recorded`，见 `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md:232` 和 `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md:247`；`contraction.md` 也从 55 到 70 行列出 16 个枚举，见 `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md:55` 和 `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md:70`。该冲突会直接影响 schema 枚举、validator stub 和失败 fixture 的实现，因此在修正前不应进入 `bmad-dev-story`。

### P2

- `STORY_INDEX_STALE_STATUS`：`story-index.md` 对 0-1 的状态仍为 `ready-for-dev`，见 `_bmad-output/implementation-artifacts/stories/story-index.md:28`，并在一致性核对中声称无 Story 为 `done`，见 `_bmad-output/implementation-artifacts/stories/story-index.md:117`；但 0-1 Story 正文状态已经是 `done`，见 `_bmad-output/implementation-artifacts/stories/0-1-common-types-and-command-contracts.md:7`，`sprint-status.yaml` 也登记 0-1 为 `done`，见 `_bmad-output/implementation-artifacts/sprint-status.yaml:28`。0-1 code review 已把该问题列为 P2 且不阻塞 done，见 `_bmad-output/implementation-artifacts/audits/code-review/0-1-common-types-and-command-contracts-review-20260702-1615.md:15`。本项不阻塞 0-2 的前置产物判定，但会污染索引状态视图。

## Preconditions Checked

| 前置 / 复用项 | 状态证据 | 产物证据 | 判定 |
| --- | --- | --- | --- |
| 0-2 目标 Story | Story 状态为 `ready-for-dev`，见 `_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:3`；Sprint 状态为 `ready-for-dev`，见 `_bmad-output/implementation-artifacts/sprint-status.yaml:29`；Story Index 标记为可立即执行，见 `_bmad-output/implementation-artifacts/stories/story-index.md:29` | 本 Story 尚未实现，File List 待实现时填写，见 `_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:148` 和 `_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:150` | 状态可启动，但受 P1 内部冲突约束 |
| 0-1-common-types-and-command-contracts（非阻塞复用依赖） | 0-2 复用 0-1 的 `SourceRef` 和 `PrivacyClass`，见 `_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:82`；0-2 同时声明 L0 四个 Story 无前置依赖，见 `_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:84`；0-1 Story 状态为 `done`，见 `_bmad-output/implementation-artifacts/stories/0-1-common-types-and-command-contracts.md:7`；Sprint 状态为 `done`，见 `_bmad-output/implementation-artifacts/sprint-status.yaml:28` | 0-1 Dev Agent Record 记录测试与 JSON 解析，见 `_bmad-output/implementation-artifacts/stories/0-1-common-types-and-command-contracts.md:179` 到 `_bmad-output/implementation-artifacts/stories/0-1-common-types-and-command-contracts.md:185`；Completion Notes 记录已落地 `SourceRef` / `PrivacyClass` / `Confidence` 与命令契约，见 `_bmad-output/implementation-artifacts/stories/0-1-common-types-and-command-contracts.md:187` 到 `_bmad-output/implementation-artifacts/stories/0-1-common-types-and-command-contracts.md:194`；File List 覆盖 schema、fixtures 和测试，见 `_bmad-output/implementation-artifacts/stories/0-1-common-types-and-command-contracts.md:196` 到 `_bmad-output/implementation-artifacts/stories/0-1-common-types-and-command-contracts.md:209`；`common_types.schema.json` 定义 `SourceRef`，见 `superinterviewer/contracts/common_types.schema.json:31`；`command.schema.json` 定义 `RawCommand`，见 `superinterviewer/contracts/command.schema.json:36`；fixtures 存在并可读，见 `superinterviewer/contracts/fixtures/common_types_valid.json:1`、`superinterviewer/contracts/fixtures/common_types_invalid.json:1`、`superinterviewer/contracts/fixtures/raw_command_valid.json:1`、`superinterviewer/contracts/fixtures/raw_command_invalid.json:1`、`superinterviewer/contracts/fixtures/session_command_valid.json:1`、`superinterviewer/contracts/fixtures/session_command_invalid.json:1` | 0-1 前置/复用产物充足；未触发 `BLOCKED_PREDECESSOR_STATUS` 或 `BLOCKED_PREDECESSOR_ARTIFACTS` |

## Control Boundary Check

- 目标 Story 属于 CONTRACT_LAYER（契约层），见 `_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:44`。
- 目标 Story 明确只声明 `DomainEvent` schema、事件枚举和 payload 结构规则，见 `_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:46`，且不拥有 STATE / FLOW / EXECUTION / TOOL ACCESS / MEMORY，见 `_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:47`。
- 目标 Story 明确不实现事件追加、重放、Runtime 提交编排、Agent 内容或 Tool 结果，见 `_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:71` 到 `_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:76`。
- 允许新增位置限定为 `events.schema.json` 与两个 fixture 文件，见 `_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:61` 到 `_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:67`。
- final architecture 的 FA-INV-01 到 FA-INV-10 要求 Runtime 是唯一控制/状态/流程所有者，Agent / Tool / Memory / Policy 各自受限，且 `events.jsonl` 是事实源，见 `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:251` 到 `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:260`。0-2 的 CONTRACT_LAYER 边界与这些不变量一致。

## Fake / Stub / Real Runtime Strategy

- fake（假实现）：提供成功 fixture 与失败 fixture，见 `_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:88`。
- stub（桩实现）：提供 schema validator stub，供后续 EPIC 对齐字段语义，见 `_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:89`。
- real runtime（真实运行时）：不需要；本 Story 不涉及真实文件写入或事件重放，见 `_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:90`。
- EPIC 0 的投影也要求 fake fixture、validator stub，并明确不需要真实 Runtime，见 `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md:381` 到 `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md:383`。

## Files Read

- `C:\Users\Administrator\.agents\skills\bmad-check-implementation-readiness\SKILL.md`
- `C:\Users\Administrator\.agents\skills\bmad-check-implementation-readiness\steps\step-01-document-discovery.md`
- `_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md`
- `_bmad-output/implementation-artifacts/stories/story-index.md`
- `_bmad-output/implementation-artifacts/sprint-status.yaml`
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md`
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md`
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md`
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md`
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md`
- `_bmad-output/implementation-artifacts/stories/0-1-common-types-and-command-contracts.md`
- `_bmad-output/implementation-artifacts/audits/code-review/0-1-common-types-and-command-contracts-review-20260702-1615.md`
- `superinterviewer/contracts/common_types.schema.json`
- `superinterviewer/contracts/command.schema.json`
- `superinterviewer/contracts/fixtures/common_types_valid.json`
- `superinterviewer/contracts/fixtures/common_types_invalid.json`
- `superinterviewer/contracts/fixtures/raw_command_valid.json`
- `superinterviewer/contracts/fixtures/raw_command_invalid.json`
- `superinterviewer/contracts/fixtures/session_command_valid.json`
- `superinterviewer/contracts/fixtures/session_command_invalid.json`

## Evidence

- 目标 Story 状态：`_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:3`
- 目标 Story AC：`_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:11` 到 `_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:27`
- 目标 Story Tasks：`_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:29` 到 `_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:38`
- 目标 Story Dev Notes：`_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:40`
- 目标 Story 依赖前置：`_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:80` 到 `_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:84`
- L0 无前置：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md:130`
- Story Index 第一批可执行：`_bmad-output/implementation-artifacts/stories/story-index.md:67` 到 `_bmad-output/implementation-artifacts/stories/story-index.md:83`
- `DomainEvent` 源 schema 字段：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md:28` 到 `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md:49`
- EVENT CONTRACT MATRIX：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md:556` 到 `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md:575`
- FA-INV-01 到 FA-INV-10：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:251` 到 `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:260`

## Execution Advice

当前不允许进入 `bmad-dev-story`，因为 Verdict 不是 GO。

解除条件：先消除目标 Story 中 `event_type` 数量的 15 / 16 冲突，并把实现口径硬锁为源文档与 AC5 中的 16 个枚举值；随后重新运行本预检。0-1 前置/复用产物本次核对通过，不需要作为阻塞项处理。
