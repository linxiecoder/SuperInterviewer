# Story 0-4 开工预检报告

Verdict：GO

Story：0-4-agent-draft-schema

Execution Advice：允许进入 `bmad-dev-story`（BMAD 开发 Story 流程）。本结论未触发 `BLOCKED_PREDECESSOR_STATUS`、`BLOCKED_PREDECESSOR_ARTIFACTS` 或 `NO_GO`。

## Blocking Items

### P0

无。

### P1

1. 非阻塞引用质量项：目标 Story 的 AC3 把 `mvp_execution_design.md:118` 标成 Agent Interface 表中的 `agent_id` 枚举来源，但该行实际是 AgentDraft 禁用字段声明；可执行判断不受影响，因为 `mvp_execution_design.md:100` 和 `contraction.md:118` 已分别给出七个 `agent_id` 枚举值。
   - 证据：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-4-agent-draft-schema.md:15`
   - 证据：`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\architecture\mvp_execution_design.md:100`
   - 证据：`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\architecture\mvp_execution_design.md:118`
   - 证据：`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\epics_and_stories\contraction.md:118`

### P2

1. `story-index.md` 仍保留生成时状态快照，显示 0-1 为 `ready-for-dev`，但当前权威 Story 正文和 `sprint-status.yaml` 已显示 0-1 为 `done`。这不阻塞 0-4，因为前置状态以当前 Story 正文、Sprint 状态和产物核对为准。
   - 证据：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\story-index.md:28`
   - 证据：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\story-index.md:114`
   - 证据：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-1-common-types-and-command-contracts.md:7`
   - 证据：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\sprint-status.yaml:28`

## Preconditions Checked

| 前置 Story | 前置来源 | 状态核对 | Dev Agent Record / File List | 实际产物核对 | 结论 |
| --- | --- | --- | --- | --- | --- |
| `0-1-common-types-and-command-contracts` | 0-4 复用 0-1 的 `SourceRef` 和 `Confidence`，不得重新定义。证据：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-4-agent-draft-schema.md:84` | Story 正文为 `done`，Sprint 状态为 `done`。证据：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-1-common-types-and-command-contracts.md:7`；`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\sprint-status.yaml:28` | 已填写 Dev Agent Record、Completion Notes 和 File List。证据：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-1-common-types-and-command-contracts.md:173`；`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-1-common-types-and-command-contracts.md:187`；`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-1-common-types-and-command-contracts.md:196` | `common_types.schema.json` 实际存在并定义 `SourceRef` / `Confidence`；0-1 File List 的 JSON 产物均可解析。证据：`D:\Code\SuperInterviewer\superinterviewer\contracts\common_types.schema.json:1`；`D:\Code\SuperInterviewer\superinterviewer\contracts\common_types.schema.json:30`；`D:\Code\SuperInterviewer\superinterviewer\contracts\common_types.schema.json:96`；`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\audits\code-review\0-1-common-types-and-command-contracts-review-20260702-1615.md:123` | PASS |
| `0-2-domain-event-schema` | 目标 Story 明确不依赖 0-2 完成。证据：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-4-agent-draft-schema.md:85` | Sprint 当前为 `done`，但不作为 0-4 前置。证据：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\sprint-status.yaml:29` | 不适用 | 不适用 | 非前置 |
| `0-3-session-state-schema` | 目标 Story 明确不依赖 0-3 完成。证据：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-4-agent-draft-schema.md:85` | Sprint 当前为 `done`，但不作为 0-4 前置。证据：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\sprint-status.yaml:30` | 不适用 | 不适用 | 非前置 |

## Story 摘要抽取

- Status：`ready-for-dev`。证据：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-4-agent-draft-schema.md:3`
- Acceptance Criteria（验收标准）：覆盖字段完整性、固定 `schema_version`、`agent_id` / `output_type` 枚举、复用 0-1 的 `Confidence` / `SourceRef`、五个禁用字段、`source_refs`、`audit_summary`、`content` 委托、成功/失败 fixtures（样例数据）。证据：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-4-agent-draft-schema.md:13`
- Tasks（任务）：只新增 `agent_draft.schema.json` 与 `agent_draft_valid/invalid` fixtures，并写最小 validator（校验器）说明。证据：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-4-agent-draft-schema.md:31`
- 可修改/新增位置：仅 `superinterviewer/contracts/agent_draft.schema.json`、`superinterviewer/contracts/fixtures/agent_draft_valid.json`、`superinterviewer/contracts/fixtures/agent_draft_invalid.json`。证据：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-4-agent-draft-schema.md:63`
- 禁止修改位置：不得修改 `common_types.schema.json`、`events.schema.json`、`state.schema.json`。证据：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-4-agent-draft-schema.md:69`
- 不得越界：不得实现真实 Agent 内容生成、`RuntimeValidationGate` 真实拒绝分支、具体 Skill `content` 结构、ReviewerAgent 审查逻辑。证据：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-4-agent-draft-schema.md:73`
- fake/stub/real runtime（假实现/桩实现/真实运行时）策略：本 Story 需要最小成功/失败 fixture 与 validator stub，不需要真实模型调用或 Runtime 校验分支。证据：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-4-agent-draft-schema.md:91`

## 控制边界核对

| 架构不变量 | 核对结果 | 证据 |
| --- | --- | --- |
| FA-INV-01 Runtime（运行时）是唯一 CONTROL_PLANE（控制面） | PASS。0-4 只声明契约，不做流程控制。 | `D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\architecture\final-architecture-v1.md:251`；`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-4-agent-draft-schema.md:47` |
| FA-INV-02 Runtime 是唯一 STATE OWNER（状态所有者） | PASS。0-4 不拥有 STATE，并通过禁用字段阻止状态写入意图。 | `D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\architecture\final-architecture-v1.md:252`；`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-4-agent-draft-schema.md:48`；`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-4-agent-draft-schema.md:49` |
| FA-INV-03 Runtime 是唯一 FLOW OWNER（流程所有者） | PASS。0-4 不拥有 FLOW，且禁止 `transition` 等字段。 | `D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\architecture\final-architecture-v1.md:253`；`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\epics_and_stories\contraction.md:134` |
| FA-INV-04 Agent Layer（智能体层）只拥有 EXECUTION（执行） | PASS。0-4 的禁用字段规则正是该不变量的机器化体现。 | `D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\architecture\final-architecture-v1.md:254`；`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-4-agent-draft-schema.md:53`；`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\architecture\final-architecture-v1.md:103` |
| FA-INV-05 Tool Router（工具路由器）只拥有 TOOL ACCESS（工具访问） | PASS。0-4 不涉及 Tool（工具）执行。 | `D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\architecture\final-architecture-v1.md:255`；`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-4-agent-draft-schema.md:48` |
| FA-INV-06 Memory Layer（记忆层）只拥有 MEMORY（记忆） | PASS。0-4 不涉及 Memory（记忆）读写。 | `D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\architecture\final-architecture-v1.md:256`；`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-4-agent-draft-schema.md:48` |
| FA-INV-07 Policy（策略）由 Runtime 强制执行，ReviewerAgent（审查智能体）只返回审查结果 | PASS。0-4 只声明拒绝规则与 fixture，不实现 Runtime 或 ReviewerAgent 逻辑。 | `D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\architecture\final-architecture-v1.md:257`；`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-4-agent-draft-schema.md:76`；`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-4-agent-draft-schema.md:78` |
| FA-INV-08 框架输出必须先降级为 `AgentDraft`（智能体草稿）、`ToolResult`（工具结果）或 `ReviewResult`（审查结果），再经 Runtime 决策 | PASS。0-4 定义的正是 Agent 输出降级产物。 | `D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\architecture\final-architecture-v1.md:258`；`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-4-agent-draft-schema.md:54`；`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\epics_and_stories\execution_graph.md:17` |
| FA-INV-09 `events.jsonl` 是事实源，`state.json` 是可重建快照 | PASS。0-4 禁止 `event_type` 并不写事件或状态。 | `D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\architecture\final-architecture-v1.md:259`；`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\epics_and_stories\contraction.md:136` |
| FA-INV-10 `blocking_issue=fact_conflict` 是正交阻塞标记，不是第四种生命周期状态 | PASS。0-4 不定义 lifecycle state（生命周期状态）或 blocking issue（阻塞问题）。 | `D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\architecture\final-architecture-v1.md:260`；`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-4-agent-draft-schema.md:76` |

## Evidence

1. 目标 Story 是 `0-4-agent-draft-schema` 且当前为 `ready-for-dev`。证据：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-4-agent-draft-schema.md:1`；`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-4-agent-draft-schema.md:3`
2. 0-4 的字段范围由 AgentDraft 源契约支撑：`schema_version`、`agent_id`、`output_type`、`source_refs`、`confidence`、`audit_summary` 等字段在上游文档中有明确来源。证据：`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\architecture\mvp_execution_design.md:307`；`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\architecture\mvp_execution_design.md:311`；`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\architecture\mvp_execution_design.md:315`；`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\epics_and_stories\contraction.md:114`
3. 禁用字段和 Runtime 行为有明确契约依据。证据：`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\epics_and_stories\contraction.md:128`；`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\epics_and_stories\contraction.md:132`；`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\epics_and_stories\contraction.md:133`；`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\epics_and_stories\contraction.md:134`；`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\epics_and_stories\contraction.md:135`；`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\epics_and_stories\contraction.md:136`
4. L0 Contract（契约）节点无前置，`AgentDraft` 是 L0.C3，供 Agent 和 RuntimeValidationGate 消费。证据：`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\epics_and_stories\execution_graph.md:17`；`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\epics_and_stories\execution_graph.md:130`
5. E-00 Contract Bootstrap（契约引导层）范围包含 `AgentDraft` schema、fixtures 和 schema validation 入口，不包含 Runtime、Agent、Tool、Memory 或 CLI 实现。证据：`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\epics_and_stories\epics_v2-1.md:280`；`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\epics_and_stories\epics_v2-1.md:281`；`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\epics_and_stories\epics_v2-1.md:291`；`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\epics_and_stories\epics_v2-1.md:296`
6. fake/stub/real runtime 策略一致：本 Story 只需要 fixture 与 validator stub，不需要真实 Runtime。证据：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-4-agent-draft-schema.md:91`；`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-4-agent-draft-schema.md:92`；`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-4-agent-draft-schema.md:93`；`D:\Code\SuperInterviewer\_bmad-output\planning-artifacts\prds\prd-SuperInterviewer-2026-07-01\epics_and_stories\execution_graph.md:190`
7. 目标 Story 不是 `3-8-real-model-harness-integration`，因此 6-3/6-4/6-5/6-6 特殊硬阻塞核对规则不适用。证据：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-4-agent-draft-schema.md:1`；`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\story-index.md:50`
8. 目标产出路径已由 Story 限定；实现时只应在 Story 指定的三个路径内新增。证据：`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-4-agent-draft-schema.md:65`；`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-4-agent-draft-schema.md:66`；`D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-4-agent-draft-schema.md:67`

## Files Read

- `D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\stories\0-4-agent-draft-schema.md`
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
