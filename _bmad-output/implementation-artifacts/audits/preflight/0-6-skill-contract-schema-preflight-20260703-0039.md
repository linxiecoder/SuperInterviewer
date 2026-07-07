# Story 0-6 开工预检审计

Verdict：GO

Story：0-6-skill-contract-schema

## Blocking Items

### P0

- 无。未发现 `BLOCKED_PREDECESSOR_STATUS` 或 `BLOCKED_PREDECESSOR_ARTIFACTS`。硬前置 0-1 已登记为 `done`，且其 Dev Agent Record（开发代理记录）与 File List（文件清单）已填充：`_bmad-output/implementation-artifacts/stories/0-1-common-types-and-command-contracts.md:7`、`_bmad-output/implementation-artifacts/stories/0-1-common-types-and-command-contracts.md:173`、`_bmad-output/implementation-artifacts/stories/0-1-common-types-and-command-contracts.md:196`。

### P1

- 非阻塞执行约束：目标 Story 的“可修改/新增文件位置”使用裸 `contracts/...` 路径，但当前已落地的前置产物实际位于 `superinterviewer/contracts/...`。实现时必须按现有包结构写入 `superinterviewer/contracts/skill_contract.schema.json` 与 `superinterviewer/contracts/fixtures/skill_contract/...`，不得新建仓库根目录 `contracts/`。证据：`_bmad-output/implementation-artifacts/stories/0-6-skill-contract-schema.md:94`、`_bmad-output/implementation-artifacts/stories/0-6-skill-contract-schema.md:95`、`_bmad-output/implementation-artifacts/stories/0-1-common-types-and-command-contracts.md:200`、`_bmad-output/implementation-artifacts/stories/0-5-tool-request-result-schema.md:178`、`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md:42`。
- 非阻塞引用约束：0-7 当前不是 `done`，但目标 Story 明确把 0-7 写成“依赖引用”，且允许在 0-7 未完成时按 `mvp_execution_design.md` 的三态枚举内嵌引用并标注 TODO。因此不触发 `BLOCKED_PREDECESSOR_STATUS`。证据：`_bmad-output/implementation-artifacts/sprint-status.yaml:34`、`_bmad-output/implementation-artifacts/stories/0-7-review-result-schema.md:3`、`_bmad-output/implementation-artifacts/stories/0-6-skill-contract-schema.md:114`、`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md:425`、`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md:426`、`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md:427`。

### P2

- `story-index.md` 仍是 Story 生成时的快照，显示 0-1 / 0-5 / 0-7 均为 `ready-for-dev`，而最新 `sprint-status.yaml` 与 Story 正文显示 0-1、0-5 已是 `done`。本次预检未只依赖 index，已以 Story 正文、sprint-status 和实际产物交叉核对。证据：`_bmad-output/implementation-artifacts/stories/story-index.md:28`、`_bmad-output/implementation-artifacts/stories/story-index.md:32`、`_bmad-output/implementation-artifacts/sprint-status.yaml:28`、`_bmad-output/implementation-artifacts/sprint-status.yaml:32`。
- 目标 Story 尚未实现，Dev Agent Record 与 File List 为空是正常开工前状态，不构成前置阻塞。证据：`_bmad-output/implementation-artifacts/stories/0-6-skill-contract-schema.md:3`、`_bmad-output/implementation-artifacts/stories/0-6-skill-contract-schema.md:149`、`_bmad-output/implementation-artifacts/stories/0-6-skill-contract-schema.md:153`、`_bmad-output/implementation-artifacts/stories/0-6-skill-contract-schema.md:163`。

## Preconditions Checked

| 前置 / 引用 | 状态判定 | 产物证据 | 结论 |
| --- | --- | --- | --- |
| 0-1 Common Types & Command Contracts（硬前置） | Story 正文为 `done`，sprint-status 为 `done`。 | File List 包含 `superinterviewer/contracts/common_types.schema.json`、`superinterviewer/contracts/command.schema.json` 与 fixtures；实际 schema 含 `SourceRef`、`PrivacyClass`、`Confidence`、`RawCommand`、`SessionCommand` 定义。证据：`_bmad-output/implementation-artifacts/stories/0-1-common-types-and-command-contracts.md:7`、`_bmad-output/implementation-artifacts/sprint-status.yaml:28`、`_bmad-output/implementation-artifacts/stories/0-1-common-types-and-command-contracts.md:200`、`_bmad-output/implementation-artifacts/stories/0-1-common-types-and-command-contracts.md:201`、`superinterviewer/contracts/common_types.schema.json:31`、`superinterviewer/contracts/common_types.schema.json:88`、`superinterviewer/contracts/common_types.schema.json:96`、`superinterviewer/contracts/command.schema.json:36`、`superinterviewer/contracts/command.schema.json:65`。 | 通过。 |
| 0-5 ToolRequest / ToolResult（校验入口与 ToolPolicy 相关参考） | Story 正文为 `done`，sprint-status 为 `done`。 | File List 包含 `tool.schema.json`、`tool_spec.schema.json`、`validate.py` 与 tool fixtures；实际校验入口覆盖 `tool_request`、`tool_result`、`tool_spec`。证据：`_bmad-output/implementation-artifacts/stories/0-5-tool-request-result-schema.md:7`、`_bmad-output/implementation-artifacts/sprint-status.yaml:32`、`_bmad-output/implementation-artifacts/stories/0-5-tool-request-result-schema.md:178`、`_bmad-output/implementation-artifacts/stories/0-5-tool-request-result-schema.md:180`、`superinterviewer/contracts/tool.schema.json:27`、`superinterviewer/contracts/tool.schema.json:112`、`superinterviewer/contracts/tool_spec.schema.json:16`、`superinterviewer/contracts/validate.py:46`、`superinterviewer/contracts/validate.py:260`。 | 通过；可复用现有 validator（校验器）入口。 |
| 0-7 ReviewResult（三态决策枚举引用，非硬前置） | `ready-for-dev`，未实现。 | 0-7 Dev Agent Record / File List 仍为“待实现时填写”；目标 0-6 明确允许 0-7 未完成时内嵌 `accepted` / `retryable_error` / `blocking_error` 并标注 TODO。证据：`_bmad-output/implementation-artifacts/stories/0-7-review-result-schema.md:3`、`_bmad-output/implementation-artifacts/stories/0-7-review-result-schema.md:117`、`_bmad-output/implementation-artifacts/stories/0-7-review-result-schema.md:133`、`_bmad-output/implementation-artifacts/stories/0-6-skill-contract-schema.md:114`、`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md:425`、`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md:426`、`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md:427`。 | 非阻塞；实现时必须使用内嵌三态枚举 TODO，不得重新发明第四态。 |

## Evidence

- 目标 Story 状态为 `ready-for-dev`：`_bmad-output/implementation-artifacts/stories/0-6-skill-contract-schema.md:3`。
- 目标 Story 的范围限定为 SkillContract 结构框架，不交付 7 个内置 Skill 的真实 prompt template（提示模板）或 output payload（输出载荷）内容：`_bmad-output/implementation-artifacts/stories/0-6-skill-contract-schema.md:11`、`_bmad-output/implementation-artifacts/stories/0-6-skill-contract-schema.md:62`。
- 验收标准覆盖 SkillContract 顶层字段、input/output schema、ReviewerRequirement、ToolPolicy、PrivacyPolicy、SourceRefPolicy、7 个内置 Skill fixture、失败 fixture 与最小校验入口：`_bmad-output/implementation-artifacts/stories/0-6-skill-contract-schema.md:15`、`_bmad-output/implementation-artifacts/stories/0-6-skill-contract-schema.md:18`、`_bmad-output/implementation-artifacts/stories/0-6-skill-contract-schema.md:19`、`_bmad-output/implementation-artifacts/stories/0-6-skill-contract-schema.md:20`、`_bmad-output/implementation-artifacts/stories/0-6-skill-contract-schema.md:21`、`_bmad-output/implementation-artifacts/stories/0-6-skill-contract-schema.md:22`、`_bmad-output/implementation-artifacts/stories/0-6-skill-contract-schema.md:23`、`_bmad-output/implementation-artifacts/stories/0-6-skill-contract-schema.md:24`、`_bmad-output/implementation-artifacts/stories/0-6-skill-contract-schema.md:27`。
- 可修改范围明确限制在契约与 fixture；禁止修改 `skills/`、`agents/` 实现逻辑，SkillLoader、ToolPolicyEngine、Reviewer 真实逻辑均在本 Story 范围外：`_bmad-output/implementation-artifacts/stories/0-6-skill-contract-schema.md:28`、`_bmad-output/implementation-artifacts/stories/0-6-skill-contract-schema.md:81`、`_bmad-output/implementation-artifacts/stories/0-6-skill-contract-schema.md:82`、`_bmad-output/implementation-artifacts/stories/0-6-skill-contract-schema.md:107`、`_bmad-output/implementation-artifacts/stories/0-6-skill-contract-schema.md:109`。
- fake/stub/real runtime（假实现/桩/真实运行时）策略匹配 L0 Contract 与 L3 Skill/Policy：schema fixtures + validator stub、fixture + stub：`_bmad-output/implementation-artifacts/stories/0-6-skill-contract-schema.md:120`、`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md:190`、`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md:193`。
- 控制边界与 final architecture（最终架构）FA-INV-01 到 FA-INV-10 一致：目标 Story 声明 Contract Layer 不拥有 STATE/FLOW/EXECUTION/TOOL ACCESS/MEMORY；FA-INV-01~10 将 Runtime、Agent、Tool、Memory、Policy、事实源和正交阻塞边界分别锁定。证据：`_bmad-output/implementation-artifacts/stories/0-6-skill-contract-schema.md:81`、`_bmad-output/implementation-artifacts/stories/0-6-skill-contract-schema.md:82`、`_bmad-output/implementation-artifacts/stories/0-6-skill-contract-schema.md:87`、`_bmad-output/implementation-artifacts/stories/0-6-skill-contract-schema.md:88`、`_bmad-output/implementation-artifacts/stories/0-6-skill-contract-schema.md:89`、`_bmad-output/implementation-artifacts/stories/0-6-skill-contract-schema.md:90`、`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:251`、`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:252`、`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:253`、`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:254`、`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:255`、`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:256`、`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:257`、`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:258`、`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:259`、`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:260`。
- 契约来源足以支撑实现：`contraction.md` 提供 SkillContract 字段、内置 Skill 列表、input/output schema、schema missing、reviewer requirement、privacy policy、source_ref policy；`mvp_execution_design.md` 提供 ReviewResult 三态行为语义；`epics_v2-1.md` 明确本 Story 不需具体 Skill 内容。证据：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md:483`、`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md:489`、`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md:502`、`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md:518`、`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md:519`、`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md:520`、`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md:523`、`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md:535`、`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md:544`、`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md:425`、`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md:426`、`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md:427`、`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md:550`、`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md:556`。
- `3-8-real-model-harness-integration` 的额外 6-3/6-4/6-5/6-6 检查不适用于本目标 Story；该特殊规则仍在 index 与 sprint-status 中保持 blocked。证据：`_bmad-output/implementation-artifacts/stories/story-index.md:50`、`_bmad-output/implementation-artifacts/stories/story-index.md:109`、`_bmad-output/implementation-artifacts/sprint-status.yaml:59`。

## Files Read

- `C:/Users/Administrator/.agents/skills/bmad-check-implementation-readiness/SKILL.md`
- `C:/Users/Administrator/.agents/skills/bmad-check-implementation-readiness/steps/step-01-document-discovery.md`
- `_bmad/bmm/config.yaml`
- `_bmad-output/implementation-artifacts/stories/story-index.md`
- `_bmad-output/implementation-artifacts/stories/0-6-skill-contract-schema.md`
- `_bmad-output/implementation-artifacts/sprint-status.yaml`
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md`
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md`
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md`
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md`
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md`
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_contract_binding.md`
- `_bmad-output/implementation-artifacts/stories/0-1-common-types-and-command-contracts.md`
- `_bmad-output/implementation-artifacts/stories/0-5-tool-request-result-schema.md`
- `_bmad-output/implementation-artifacts/stories/0-7-review-result-schema.md`
- `superinterviewer/contracts/common_types.schema.json`
- `superinterviewer/contracts/command.schema.json`
- `superinterviewer/contracts/tool.schema.json`
- `superinterviewer/contracts/tool_spec.schema.json`
- `superinterviewer/contracts/validate.py`
- `C:/Users/Administrator/.codex/memories/MEMORY.md`

## Execution Advice

允许进入 `bmad-dev-story`。

执行约束：

- 写入位置必须沿用当前实际包结构：`superinterviewer/contracts/skill_contract.schema.json` 与 `superinterviewer/contracts/fixtures/skill_contract/...`，不得在仓库根目录新建 `contracts/`。
- 0-7 尚未完成时，`ReviewerRequirement.blocking_conditions` 只能按 `mvp_execution_design.md` 的三态枚举内嵌引用并标注 TODO，不得重新定义 decision（决策）枚举或引入第四态。
- 只允许修改契约层 schema、fixtures 与既有 validator（校验器）；不得实现 SkillLoader、ToolPolicyEngine、ReviewerAgent 或真实 prompt/output payload 内容。
