# Story 0-5 开工预检报告

Verdict：GO

Story：0-5-tool-request-result-schema

Execution Advice：允许进入 `bmad-dev-story`（BMAD 开发 Story 流程）。本结论未触发 `BLOCKED_PREDECESSOR_STATUS`、`BLOCKED_PREDECESSOR_ARTIFACTS` 或 `NO_GO`。

## Blocking Items

### P0

无。

### P1

1. 非阻塞路径口径项：目标 Story 在可修改位置中使用 `contracts/...` 简写，但当前代码目录与前置 0-1 实际产物均落在 `superinterviewer/contracts/...`。实现时应沿用 `superinterviewer/contracts/`，不要在仓库根目录另建 `contracts/`。该项不阻塞，因为目标 Story 的 Project Structure Notes 已引用 `mvp_execution_design.md` 推荐结构，且 0-1 File List 已给出现行落点。
   - 证据：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-5-tool-request-result-schema.md:66`
   - 证据：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-5-tool-request-result-schema.md:71`
   - 证据：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-5-tool-request-result-schema.md:97`
   - 证据：`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\architecture\mvp_execution_design.md:31`
   - 证据：`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\architecture\mvp_execution_design.md:39`
   - 证据：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-1-common-types-and-command-contracts.md:200`

### P2

1. `story-index.md` 仍保留生成时状态快照，显示 0-1 为 `ready-for-dev`，且声明与 sprint-status 一致；当前权威 Story 正文与 `sprint-status.yaml` 已显示 0-1 为 `done`。这不阻塞 0-5，因为前置状态以 Story 正文、Sprint 状态、Dev Agent Record、File List 和实际产物核对为准。
   - 证据：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\story-index.md:28`
   - 证据：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\story-index.md:114`
   - 证据：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-1-common-types-and-command-contracts.md:7`
   - 证据：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\sprint-status.yaml:28`

## Preconditions Checked

| 前置 Story | 前置来源 | 状态核对 | Dev Agent Record / File List | 实际产物核对 | 结论 |
| --- | --- | --- | --- | --- | --- |
| `0-1-common-types-and-command-contracts` | 0-5 明确依赖 0-1，`SourceRef`、`PrivacyClass` 必须复用 0-1 产出，不重新定义。证据：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-5-tool-request-result-schema.md:81` | Story 正文为 `done`，Sprint 状态为 `done`；code review 已 PASS。证据：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-1-common-types-and-command-contracts.md:7`；`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\sprint-status.yaml:28`；`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\audits\code-review\0-1-common-types-and-command-contracts-review-20260702-1615.md:11` | 已填写 Dev Agent Record、Completion Notes 和 File List。证据：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-1-common-types-and-command-contracts.md:173`；`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-1-common-types-and-command-contracts.md:187`；`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-1-common-types-and-command-contracts.md:196` | 0-1 File List 中的 schema、fixtures 与测试实际存在并可读。证据：`D:\Code\SuperInterviewer\superinterviewer\contracts\common_types.schema.json:1`；`D:\Code\SuperInterviewer\superinterviewer\contracts\common_types.schema.json:30`；`D:\Code\SuperInterviewer\superinterviewer\contracts\command.schema.json:1`；`D:\Code\SuperInterviewer\superinterviewer\contracts\command.schema.json:35`；`D:\Code\SuperInterviewer\superinterviewer\contracts\fixtures\common_types_valid.json:1`；`D:\Code\SuperInterviewer\superinterviewer\contracts\fixtures\common_types_invalid.json:1`；`D:\Code\SuperInterviewer\superinterviewer\contracts\fixtures\raw_command_valid.json:1`；`D:\Code\SuperInterviewer\superinterviewer\contracts\fixtures\raw_command_invalid.json:1`；`D:\Code\SuperInterviewer\superinterviewer\contracts\fixtures\session_command_valid.json:1`；`D:\Code\SuperInterviewer\superinterviewer\contracts\fixtures\session_command_invalid.json:1`；`D:\Code\SuperInterviewer\tests\test_contract_schemas.py:114` | PASS |
| `0-6-skill-contract-schema` | 目标 Story 明确不依赖 0-6，二者为同层并列关系。证据：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-5-tool-request-result-schema.md:82` | Sprint 当前为 `ready-for-dev`，但不是 0-5 前置。证据：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\sprint-status.yaml:33` | 不适用 | 不适用 | 非前置 |
| `0-7-review-result-schema` | 目标 Story 明确不依赖 0-7，二者为同层并列关系。证据：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-5-tool-request-result-schema.md:82` | Sprint 当前为 `ready-for-dev`，但不是 0-5 前置。证据：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\sprint-status.yaml:34` | 不适用 | 不适用 | 非前置 |
| `0-8-cli-view-model-schema` | 目标 Story 明确不依赖 0-8，二者为同层并列关系。证据：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-5-tool-request-result-schema.md:82` | Sprint 当前为 `ready-for-dev`，但不是 0-5 前置。证据：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\sprint-status.yaml:35` | 不适用 | 不适用 | 非前置 |

## Story 摘要抽取

- Status：`ready-for-dev`。证据：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-5-tool-request-result-schema.md:3`
- Acceptance Criteria（验收标准）：覆盖 `ToolRequest`、`ToolResult`、`ToolResult.status` 三值枚举、禁止 `event_type/state_change/DomainEvent`、复用 `PrivacyClass` 与 `SourceRef`、`ToolSpec`、成功/失败 fixtures、最小校验入口和改动范围限制。证据：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-5-tool-request-result-schema.md:13`；`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-5-tool-request-result-schema.md:17`；`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-5-tool-request-result-schema.md:18`；`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-5-tool-request-result-schema.md:19`；`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-5-tool-request-result-schema.md:20`；`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-5-tool-request-result-schema.md:21`；`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-5-tool-request-result-schema.md:22`；`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-5-tool-request-result-schema.md:26`；`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-5-tool-request-result-schema.md:27`
- Tasks（任务）：抽取字段、编写 schema、编写 fixtures、编写最小校验入口、自检控制边界。证据：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-5-tool-request-result-schema.md:31`；`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-5-tool-request-result-schema.md:35`；`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-5-tool-request-result-schema.md:40`；`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-5-tool-request-result-schema.md:43`；`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-5-tool-request-result-schema.md:46`
- Dev Notes（开发说明）：控制边界为 CONTRACT_LAYER，只声明 schema、枚举、边界规则和校验入口，不拥有 STATE/FLOW/EXECUTION/TOOL ACCESS/MEMORY。证据：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-5-tool-request-result-schema.md:53`；`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-5-tool-request-result-schema.md:54`
- 可修改/新增位置：新增 `tool.schema.json`、可选 `tool_spec.schema.json`、三类 fixtures、校验入口；实现时按当前项目结构落在 `superinterviewer/contracts/` 下。证据：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-5-tool-request-result-schema.md:66`；`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-5-tool-request-result-schema.md:67`；`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-5-tool-request-result-schema.md:68`；`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-5-tool-request-result-schema.md:69`；`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-5-tool-request-result-schema.md:70`；`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-5-tool-request-result-schema.md:71`
- 不得越过的控制边界：不得创建或修改 `tools/`、`runtime/`、`storage/` 实现，不得实现 ToolRouter 真实逻辑或 allowlist/denylist 运行时判定。证据：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-5-tool-request-result-schema.md:75`；`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-5-tool-request-result-schema.md:76`；`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-5-tool-request-result-schema.md:77`
- fake/stub/real runtime（假实现/桩实现/真实运行时）策略：L0 Contract 层仅需 schema fixtures + validator stub，不需要生产级校验框架或真实 Runtime。证据：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-5-tool-request-result-schema.md:87`

## 控制边界核对

| 架构不变量 | 核对结果 | 证据 |
| --- | --- | --- |
| FA-INV-01 Runtime（运行时）是唯一 CONTROL_PLANE（控制面） | PASS。0-5 只声明契约，不做流程控制。 | `D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\architecture\final-architecture-v1.md:251`；`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-5-tool-request-result-schema.md:53` |
| FA-INV-02 Runtime 是唯一 STATE OWNER（状态所有者） | PASS。0-5 不拥有 STATE，且 `ToolResult` 禁止携带状态写入或 DomainEvent 载荷。 | `D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\architecture\final-architecture-v1.md:252`；`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-5-tool-request-result-schema.md:54`；`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-5-tool-request-result-schema.md:59` |
| FA-INV-03 Runtime 是唯一 FLOW OWNER（流程所有者） | PASS。0-5 不拥有 FLOW，且不得实现 allowlist/denylist 运行时判定。 | `D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\architecture\final-architecture-v1.md:253`；`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-5-tool-request-result-schema.md:54`；`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-5-tool-request-result-schema.md:77` |
| FA-INV-04 Agent Layer（智能体层）只拥有 EXECUTION（执行） | PASS。0-5 不实现 Agent 执行，且下游 Runtime/Tool/Agent 仅消费契约。 | `D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\architecture\final-architecture-v1.md:254`；`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-5-tool-request-result-schema.md:54`；`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-5-tool-request-result-schema.md:83` |
| FA-INV-05 Tool Router（工具路由器）只拥有 TOOL ACCESS（工具访问） | PASS。0-5 的核心约束是 ToolRouter 只能消费 `ToolRequest/ToolResult`，本 Story 不实现工具执行。 | `D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\architecture\final-architecture-v1.md:255`；`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-5-tool-request-result-schema.md:55`；`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-5-tool-request-result-schema.md:76` |
| FA-INV-06 Memory Layer（记忆层）只拥有 MEMORY（记忆） | PASS。0-5 不触碰 storage 或 memory 读写。 | `D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\architecture\final-architecture-v1.md:256`；`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-5-tool-request-result-schema.md:54`；`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-5-tool-request-result-schema.md:75` |
| FA-INV-07 Policy（策略）由 Runtime 强制执行，ReviewerAgent 只返回审查结果 | PASS。0-5 只声明 ToolSpec 字段与策略边界，不实现 ToolPolicyEngine 判定。 | `D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\architecture\final-architecture-v1.md:257`；`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-5-tool-request-result-schema.md:21`；`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-5-tool-request-result-schema.md:77` |
| FA-INV-08 框架输出必须先降级为 `AgentDraft`（智能体草稿）、`ToolResult`（工具结果）或 `ReviewResult`（审查结果），再经 Runtime 决策 | PASS。0-5 定义的正是工具输出的降级产物 `ToolResult`，并禁止直接提交事实。 | `D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\architecture\final-architecture-v1.md:258`；`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-5-tool-request-result-schema.md:60`；`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\architecture\mvp_execution_design.md:390` |
| FA-INV-09 `events.jsonl` 是事实源，`state.json` 是可重建快照 | PASS。0-5 禁止 `ToolResult` 携带 `event_type`、`state_change`、`DomainEvent`，不写事实源。 | `D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\architecture\final-architecture-v1.md:259`；`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-5-tool-request-result-schema.md:18`；`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\epics_and_stories\contraction.md:205` |
| FA-INV-10 `blocking_issue=fact_conflict` 是正交阻塞标记，不是第四种生命周期状态 | PASS。0-5 不定义 lifecycle state 或 blocking issue。 | `D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\architecture\final-architecture-v1.md:260`；`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-5-tool-request-result-schema.md:53` |

## Evidence

1. 目标 Story 是 `0-5-tool-request-result-schema`，当前状态为 `ready-for-dev`。证据：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-5-tool-request-result-schema.md:1`；`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-5-tool-request-result-schema.md:3`
2. 0-5 的核心契约在规划文档中有明确来源：`ToolRequest` / `ToolResult` 字段、三值 status、禁止字段、Common Types、ToolSpec 字段均可追溯。证据：`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\architecture\mvp_execution_design.md:345`；`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\architecture\mvp_execution_design.md:351`；`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\architecture\mvp_execution_design.md:373`；`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\architecture\mvp_execution_design.md:389`；`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\architecture\mvp_execution_design.md:390`；`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\architecture\mvp_execution_design.md:186`；`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\epics_and_stories\contraction.md:197`；`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\epics_and_stories\contraction.md:205`；`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\epics_and_stories\contraction.md:428`
3. L0 Contract（契约）层要求先冻结共享机器契约，0-5 对应 L0.C4，供 ToolRouter、ToolPolicyEngine 和 Runtime 消费。证据：`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\epics_and_stories\execution_graph.md:11`；`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\epics_and_stories\execution_graph.md:18`
4. 禁止 Tool 直接写状态和禁止 `ToolResult` 带事件载荷有明确契约依据。证据：`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\epics_and_stories\execution_graph.md:155`；`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\epics_and_stories\contraction.md:468`；`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\epics_and_stories\contraction.md:479`
5. E-00 Contract Bootstrap（契约引导层）范围包含 `ToolRequest` / `ToolResult` schema 与最小 fake/失败 fixture。证据：`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\epics_and_stories\epics_v2-1.md:292`；`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\epics_and_stories\epics_v2-1.md:296`
6. fake/stub/real runtime 策略一致：L0 Contract 层策略为 schema fixtures + validator stub。证据：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-5-tool-request-result-schema.md:87`；`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\epics_and_stories\execution_graph.md:190`
7. 目标 Story 不是 `3-8-real-model-harness-integration`，因此 6-3/6-4/6-5/6-6 特殊硬阻塞核对规则不适用。证据：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-5-tool-request-result-schema.md:1`；`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\story-index.md:50`
8. 0-5 的直接前置 0-1 已 `done` 且有实际产物，不触发 `BLOCKED_PREDECESSOR_STATUS` 或 `BLOCKED_PREDECESSOR_ARTIFACTS`。证据：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-5-tool-request-result-schema.md:81`；`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-1-common-types-and-command-contracts.md:7`；`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\sprint-status.yaml:28`；`D:\Code\SuperInterviewer\superinterviewer\contracts\common_types.schema.json:30`；`D:\Code\SuperInterviewer\superinterviewer\contracts\common_types.schema.json:88`

## Files Read

- `D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-5-tool-request-result-schema.md`
- `D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\story-index.md`
- `D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\sprint-status.yaml`
- `D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\architecture\final-architecture-v1.md`
- `D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\architecture\mvp_execution_design.md`
- `D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\epics_and_stories\execution_graph.md`
- `D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\epics_and_stories\epics_v2-1.md`
- `D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\epics_and_stories\contraction.md`
- `D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-1-common-types-and-command-contracts.md`
- `D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\audits\code-review\0-1-common-types-and-command-contracts-review-20260702-1615.md`
- `D:\Code\SuperInterviewer\superinterviewer\contracts\common_types.schema.json`
- `D:\Code\SuperInterviewer\superinterviewer\contracts\command.schema.json`
- `D:\Code\SuperInterviewer\superinterviewer\contracts\fixtures\common_types_valid.json`
- `D:\Code\SuperInterviewer\superinterviewer\contracts\fixtures\common_types_invalid.json`
- `D:\Code\SuperInterviewer\superinterviewer\contracts\fixtures\raw_command_valid.json`
- `D:\Code\SuperInterviewer\superinterviewer\contracts\fixtures\raw_command_invalid.json`
- `D:\Code\SuperInterviewer\superinterviewer\contracts\fixtures\session_command_valid.json`
- `D:\Code\SuperInterviewer\superinterviewer\contracts\fixtures\session_command_invalid.json`
- `D:\Code\SuperInterviewer\tests\test_contract_schemas.py`
