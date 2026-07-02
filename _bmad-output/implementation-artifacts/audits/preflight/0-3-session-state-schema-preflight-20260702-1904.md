# Story 0-3 开工预检审计

Verdict：GO

Story：0-3-session-state-schema

审计时间：2026-07-02 19:04（Asia/Shanghai）

## Blocking Items

| Severity | Item | Evidence | 结论 |
| --- | --- | --- | --- |
| P0 | 无阻塞项。 | `D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-3-session-state-schema.md:3` | 不阻塞。 |
| P1 | 非阻塞引用问题：AC4 的 `final-architecture-v1.md#5. 最终不变量, FA-INV-10` 内联引用未直接写行号。 | `D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-3-session-state-schema.md:16` | 已由同一 Story 的 Dev Notes / References 提供 `247-260行`，实现判断不受影响：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-3-session-state-schema.md:56`、`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-3-session-state-schema.md:121`。 |
| P2 | 目标 Story 的 `mvp_execution_design.md#3.3 Strict Ownership Rules, 632-641行` 引用标题与实际读取片段的“测试门禁”标题不完全一致。 | `D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-3-session-state-schema.md:123`、`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\architecture\mvp_execution_design.md:632` | 行号有效，语义是“completed 会话不能重新生成报告”，不阻塞。 |

未触发 `BLOCKED_PREDECESSOR_STATUS`：前置 / 复用 Story 状态为 `done`。

未触发 `BLOCKED_PREDECESSOR_ARTIFACTS`：前置 / 复用 Story 声明产物均已在文件系统中存在并可读。

未触发 `NO_GO`：目标 Story 不是 `3-8-real-model-harness-integration`，不适用 6-3/6-4/6-5/6-6 与 real model 特例门禁。

## Preconditions Checked

| 前置 / 复用 Story | 状态证据 | Dev Agent Record 证据 | File List 证据 | 实际产物证据 | 判定 |
| --- | --- | --- | --- | --- | --- |
| `0-1-common-types-and-command-contracts` | Story 自身为 `done`：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-1-common-types-and-command-contracts.md:7`；Sprint 状态为 `done`：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\sprint-status.yaml:28` | Dev Agent Record 存在：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-1-common-types-and-command-contracts.md:173`；测试与 JSON 解析记录存在：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-1-common-types-and-command-contracts.md:181`、`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-1-common-types-and-command-contracts.md:183`；完成说明登记为 done：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-1-common-types-and-command-contracts.md:194` | File List 起始：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-1-common-types-and-command-contracts.md:196`；核心文件列出：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-1-common-types-and-command-contracts.md:200`、`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-1-common-types-and-command-contracts.md:201`、`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-1-common-types-and-command-contracts.md:202`、`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-1-common-types-and-command-contracts.md:207`、`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-1-common-types-and-command-contracts.md:209` | `D:\Code\SuperInterviewer\superinterviewer\contracts\common_types.schema.json:1`、`D:\Code\SuperInterviewer\superinterviewer\contracts\command.schema.json:1`、`D:\Code\SuperInterviewer\superinterviewer\contracts\fixtures\common_types_valid.json:1`、`D:\Code\SuperInterviewer\superinterviewer\contracts\fixtures\common_types_invalid.json:1`、`D:\Code\SuperInterviewer\superinterviewer\contracts\fixtures\raw_command_valid.json:1`、`D:\Code\SuperInterviewer\superinterviewer\contracts\fixtures\raw_command_invalid.json:1`、`D:\Code\SuperInterviewer\superinterviewer\contracts\fixtures\session_command_valid.json:1`、`D:\Code\SuperInterviewer\superinterviewer\contracts\fixtures\session_command_invalid.json:1`、`D:\Code\SuperInterviewer\tests\test_contract_schemas.py:1` | PASS |

说明：目标 Story 正文声明 0-2 / 0-4 不是阻塞前置，且 L0 Contract Bootstrap 组内 Story 可并行；本预检未把 0-2 / 0-4 作为开工阻塞门槛。证据：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-3-session-state-schema.md:84`、`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-3-session-state-schema.md:85`。

## Target Story Extraction

| 检查项 | 证据 | 结论 |
| --- | --- | --- |
| Status | `D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-3-session-state-schema.md:3` | `ready-for-dev`。 |
| Acceptance Criteria | AC1 起始：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-3-session-state-schema.md:13`；AC16：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-3-session-state-schema.md:28` | 覆盖字段完整性、枚举、跨字段约束、fixture 和复用 `SourceRef`。 |
| Tasks | `D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-3-session-state-schema.md:32`、`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-3-session-state-schema.md:39` | 任务范围是 state schema、fixtures 和 validator 说明。 |
| Dev Notes | `D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-3-session-state-schema.md:41` | 已提供实现边界、契约不变量、可修改文件、禁止越界、依赖与测试方式。 |
| 依赖前置 | `D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-3-session-state-schema.md:81`、`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-3-session-state-schema.md:83`、`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-3-session-state-schema.md:85` | 复用 0-1 类型；0-2/0-4 不阻塞；L0 组内无前置依赖。 |
| 可修改文件位置 | `D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-3-session-state-schema.md:62`、`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-3-session-state-schema.md:64`、`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-3-session-state-schema.md:65`、`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-3-session-state-schema.md:66` | 仅允许新增 `state.schema.json` 和两个 session_state fixture。 |
| 不得修改 / 不得越界 | `D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-3-session-state-schema.md:68`、`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-3-session-state-schema.md:70`、`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-3-session-state-schema.md:74`、`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-3-session-state-schema.md:77` | 不得改 0-1/0-2/0-4 schema；不得实现 replay、StateGuard、CLI 展示、Agent 或 Tool 结果。 |
| fake / stub / real runtime 策略 | `D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-3-session-state-schema.md:88`、`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-3-session-state-schema.md:90`、`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-3-session-state-schema.md:91`、`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-3-session-state-schema.md:92` | fake fixture + validator stub；不需要 real runtime。 |

## Architecture Boundary Check

| FA Invariant | final-architecture-v1.md Evidence | Story Evidence | 判定 |
| --- | --- | --- | --- |
| FA-INV-01 Runtime 是唯一 CONTROL_PLANE | `D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\architecture\final-architecture-v1.md:251` | Story 属于 CONTRACT_LAYER 且不拥有控制面：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-3-session-state-schema.md:45`、`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-3-session-state-schema.md:47` | 一致。 |
| FA-INV-02 Runtime 是唯一 STATE OWNER | `D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\architecture\final-architecture-v1.md:252` | Story 声明 `SessionState` 只能由 Runtime 写入 / 重建：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-3-session-state-schema.md:53` | 一致。 |
| FA-INV-03 Runtime 是唯一 FLOW OWNER | `D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\architecture\final-architecture-v1.md:253` | Story 不实现 StateGuard / 三态判定执行逻辑：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-3-session-state-schema.md:75` | 一致。 |
| FA-INV-04 Agent Layer 只拥有 EXECUTION | `D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\architecture\final-architecture-v1.md:254` | Story 禁止生成 Agent 内容：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-3-session-state-schema.md:77` | 一致。 |
| FA-INV-05 Tool Router 只拥有 TOOL ACCESS | `D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\architecture\final-architecture-v1.md:255` | Story 禁止生成 Tool 执行结果：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-3-session-state-schema.md:77` | 一致。 |
| FA-INV-06 Memory Layer 只拥有 MEMORY | `D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\architecture\final-architecture-v1.md:256` | Story 不拥有 MEMORY，且不实现 events replay 重建：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-3-session-state-schema.md:48`、`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-3-session-state-schema.md:74` | 一致。 |
| FA-INV-07 Policy 由 Runtime 强制执行 | `D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\architecture\final-architecture-v1.md:257` | Story 只提供 schema validator stub，不做 Runtime policy 提交：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-3-session-state-schema.md:91` | 一致。 |
| FA-INV-08 输出先降级再经 Runtime 决策 | `D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\architecture\final-architecture-v1.md:258` | Story 不处理框架输出，也不生成 Agent / Tool 结果：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-3-session-state-schema.md:77` | 一致。 |
| FA-INV-09 `events.jsonl` 是事实源，`state.json` 是可重建快照 | `D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\architecture\final-architecture-v1.md:259` | Story 明确 `state.json` 是快照不是事实源：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-3-session-state-schema.md:49`、`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-3-session-state-schema.md:54` | 一致。 |
| FA-INV-10 `blocking_issue=fact_conflict` 是正交阻塞标记 | `D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\architecture\final-architecture-v1.md:260` | Story AC 与 Dev Notes 均声明其不是第四种生命周期状态：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-3-session-state-schema.md:16`、`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-3-session-state-schema.md:55` | 一致。 |

## Reference Sufficiency Check

| 范围 | Evidence | 判定 |
| --- | --- | --- |
| SessionState 字段、schema_version、三态、blocking_issue、报告状态、幂等、序号约束 | `D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\architecture\mvp_execution_design.md:250`、`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\architecture\mvp_execution_design.md:256`、`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\architecture\mvp_execution_design.md:296`、`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\architecture\mvp_execution_design.md:301`；`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\epics_and_stories\contraction.md:72`、`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\epics_and_stories\contraction.md:78`、`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\epics_and_stories\contraction.md:100`、`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\epics_and_stories\contraction.md:108` | 足以支撑实现。 |
| 生命周期与阻塞迁移规则 | `D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\epics_and_stories\contraction.md:579`、`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\epics_and_stories\contraction.md:587`、`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\epics_and_stories\contraction.md:589`、`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\epics_and_stories\contraction.md:604`；`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\prd-rewritten-v2.1.md:53`、`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\prd-rewritten-v2.1.md:59` | 足以支撑实现。 |
| `coverage[].status` 英文 token 与中文业务含义 | `D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\architecture\mvp_execution_design.md:269`、`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\prd-rewritten-v2.1.md:261` | 足以支撑实现。 |
| L0 Contract Bootstrap 与 mock/stub 策略 | `D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\epics_and_stories\execution_graph.md:9`、`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\epics_and_stories\execution_graph.md:16`、`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\epics_and_stories\execution_graph.md:190`；`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\epics_and_stories\epics_v2-1.md:273`、`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\epics_and_stories\epics_v2-1.md:281`、`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\epics_and_stories\epics_v2-1.md:381`、`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\epics_and_stories\epics_v2-1.md:383` | 足以支撑实现。 |

## Files Read

- `C:\Users\Administrator\.agents\skills\bmad-check-implementation-readiness\SKILL.md`
- `C:\Users\Administrator\.agents\skills\bmad-check-implementation-readiness\steps\step-01-document-discovery.md`
- `D:\Code\SuperInterviewer\_bmad\bmm\config.yaml`
- `D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-3-session-state-schema.md`
- `D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\story-index.md`
- `D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\sprint-status.yaml`
- `D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\architecture\final-architecture-v1.md`
- `D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\architecture\mvp_execution_design.md`
- `D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\epics_and_stories\execution_graph.md`
- `D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\epics_and_stories\epics_v2-1.md`
- `D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\epics_and_stories\contraction.md`
- `D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\prd-rewritten-v2.1.md`
- `D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-1-common-types-and-command-contracts.md`
- `D:\Code\SuperInterviewer\superinterviewer\contracts\common_types.schema.json`
- `D:\Code\SuperInterviewer\superinterviewer\contracts\command.schema.json`
- `D:\Code\SuperInterviewer\superinterviewer\contracts\fixtures\common_types_valid.json`
- `D:\Code\SuperInterviewer\superinterviewer\contracts\fixtures\common_types_invalid.json`
- `D:\Code\SuperInterviewer\superinterviewer\contracts\fixtures\raw_command_valid.json`
- `D:\Code\SuperInterviewer\superinterviewer\contracts\fixtures\raw_command_invalid.json`
- `D:\Code\SuperInterviewer\superinterviewer\contracts\fixtures\session_command_valid.json`
- `D:\Code\SuperInterviewer\superinterviewer\contracts\fixtures\session_command_invalid.json`
- `D:\Code\SuperInterviewer\tests\__init__.py`
- `D:\Code\SuperInterviewer\tests\test_contract_schemas.py`

## Evidence

- 目标 Story 状态：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-3-session-state-schema.md:3`
- 目标 Story AC 起始：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-3-session-state-schema.md:11`
- 目标 Story Tasks 起始：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-3-session-state-schema.md:30`
- 目标 Story Dev Notes 起始：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-3-session-state-schema.md:41`
- 目标 Story 可修改文件位置：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-3-session-state-schema.md:62`
- 目标 Story 控制边界：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-3-session-state-schema.md:70`
- 目标 Story 依赖前置：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-3-session-state-schema.md:81`
- 目标 Story fake/stub/real runtime 策略：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-3-session-state-schema.md:88`
- Story Index 0-3 行：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\story-index.md:30`
- Story Index 第一批可执行：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\story-index.md:69`、`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\story-index.md:75`
- Sprint status 0-1 / 0-3：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\sprint-status.yaml:28`、`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\sprint-status.yaml:30`
- final-architecture FA-INV 起始：`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\architecture\final-architecture-v1.md:247`
- mvp_execution_design state schema 起始：`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\architecture\mvp_execution_design.md:250`
- execution_graph L0 C2：`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\epics_and_stories\execution_graph.md:16`
- epics_v2-1 EPIC 0 scope：`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\epics_and_stories\epics_v2-1.md:273`
- contraction SessionState schema 起始：`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\epics_and_stories\contraction.md:72`

## Execution Advice

允许进入 `bmad-dev-story`。

执行时必须限制在目标 Story 声明的文件范围内：新增 `superinterviewer/contracts/state.schema.json`、`superinterviewer/contracts/fixtures/session_state_valid.json`、`superinterviewer/contracts/fixtures/session_state_invalid.json`，并按需新增最小标准库校验测试；不得修改 `common_types.schema.json`、`events.schema.json`、`agent_draft.schema.json`，不得实现 EventStore replay、StateGuard、CLI 展示、Agent 内容生成或 Tool 执行。
