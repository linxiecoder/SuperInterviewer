---
baseline_commit: ddfd27ee141470f6189fce3fdfb0a534220c33d6
---

# Story 3-8: OpenAI Agents SDK 真实模型接入（用真实 Agent Harness 取代 fake provider，同时保留 fake harness 供测试）

Status: done

> 阻塞已解除：本 Story 已完成 `blocked -> ready-for-dev` 状态迁移。
>
> 解除依据：`6-3-skill-content-coverage-plan-v1`、`6-4-skill-content-question-generation-v1`、`6-5-skill-content-backend-feedback-v1`、`6-6-skill-content-review-contract-v1` 均已在 `sprint-status.yaml` 标记为 `done`；`PHASE-ISSUE-010`、`PHASE-ISSUE-011`、`PHASE-ISSUE-012`、`PHASE-ISSUE-013` 均已 `RESOLVED`；四个核心 Skill 的 `prompt_template.md`、`output_schema.json`、fixture 与 `contract.json` 均已落地且非 `PLACEHOLDER_ONLY` 占位；`3-1`~`3-7` fake harness 均为 `done`。
>
> 本登记仅解除开发门禁，不包含任何真实模型接入实现；不得解释为 `3-8` 已完成，也不得解释为真实 harness、OpenAI Agents SDK 调用、provider 切换或真实输出校验已经落地。

## Readiness Preflight 携带风险

- R1：0-6 占位 fixture 与 6-3/6-4/6-5/6-6 权威 `contract.json` 并存。3-8 开发必须通过 `SkillLoader` 加载权威 Skill 内容，并明确注册/发现机制，不得误用 0-6 占位。
- R2：每个 Skill 同时存在 `prompt_template.md` 与 `contract.json.prompt_template`。3-8 渲染时应优先使用 `SkillContract.prompt_template` 字段，或对 Markdown 全文做安全转义，不得直接拼接未转义字符串。
- R3：`review_contract_v1` 的 report 失败 fixture 存在 `state_valid` 语义标注与 prompt template 定义不一致的风险，3-8 开发前或开发中必须修复。

附加说明：`6-7`、`6-8`、`6-9` 也已为 `done`，因此 Task 9（`ConflictAgentRealHarness`、`ReportAgentRealHarness`、`StoryAgentRealHarness`）的内容前置也已满足；是否纳入 3-8 本次开发范围仍由 3-8 dev-story preflight 决定。

## Story

作为 SuperInterviewer v1 Agent Execution Layer（智能体执行层，EPIC 3）的开发者，
我想要在 `agents/harness.py` 中新增一个真实的 Agent Harness 实现，包装 OpenAI Agents SDK（OpenAI 智能体软件开发工具包）的 Agent run（智能体运行）、structured output（结构化输出）、guardrails（护栏）和 tracing（追踪）能力，让 `PlannerAgent`、`WriterAgent`、`EvaluatorAgent`、`ConflictAgent`、`ReviewerAgent`（以及排在基线之后的 `ReportAgent`、`StoryAgent`）在检测到有效模型密钥时，改用真实模型调用生成 `AgentDraft`/`ReviewResult`，而不是继续使用 3-1~3-7 交付的固定/半固定 fake harness 输出，
以便 SuperInterviewer 的模拟面试训练闭环最终能产出真正由大语言模型生成的、语境相关的问题、点评、冲突候选、报告和故事卡片，而不是永久停留在 fake harness 的占位输出阶段；同时**必须继续保留 fake harness**，供无模型密钥环境、CI（持续集成）测试和离线开发场景使用。

本 Story 的真实模型调用必须使用 6-3/6-4/6-5/6-6 四个 Skill 内容定义 Story 中已经落地的中文 prompt template 和 output payload schema，不得在本 Story 内临时现场编写新的 prompt 文本或重新定义 output 结构——那些内容的权威来源是对应的 Skill Story，本 Story 只负责"渲染 prompt 变量 -> 调用 SDK -> 把 SDK 返回结果适配为符合 schema 的 `AgentDraft`"这条集成链路。

## Acceptance Criteria（验收标准）

1. **真实 SDK 调用必须使用 6-3/6-4/6-5/6-6 定义的 prompt template**：`PlannerAgentRealHarness`（覆盖 `coverage_plan_v1`）、`WriterAgentRealHarness`（覆盖 `question_generation_v1`）、`EvaluatorAgentRealHarness`（覆盖 `backend_feedback_v1`）、`ReviewerAgentRealHarness`（覆盖 `review_contract_v1`）在构造发送给模型的提示文本时，必须直接加载并渲染对应 Skill Story 交付的 `prompt_template.md`（或等价的 `SkillContract.prompt_template` 字段），不得绕过 `SkillLoader`（6-1）自行拼接 prompt 字符串。四个 Skill 若在开发本 Story 时未全部标记 `done`，则不得开始本 AC 的实现工作（见阻塞条件）。
2. **真实 SDK 输出必须匹配对应 output payload schema**：`AgentHarness.run` 返回的 `AgentDraft.content` 必须能通过对应 Skill Story 交付的 `output_schema.json` 校验（复用 `6-1-skill-loader-and-enforcement` 的 `SkillContractEnforcer.check_output_schema`），校验失败时必须返回可触发 Runtime `retryable_error` 路径的信号，不得静默篡改或丢弃校验失败的字段。
3. **fake harness 必须保留供测试**：3-1~3-7 交付的 `PlannerAgentFakeHarness`、`WriterAgentFakeHarness`、`EvaluatorAgentFakeHarness`、`ConflictAgentFakeHarness`、`ReviewerAgentFakeHarness`、`ReportAgentFakeHarness`、`StoryAgentFakeHarness` 必须在本 Story 完成后依然可独立运行、依然通过原有单元测试，不得被删除、不得被真实 harness 的新增代码破坏其行为；本 Story 只新增真实 harness 实现和一个按"是否存在有效模型密钥"切换实现的选择机制（例如 `agents/model_provider.py` 中的 provider 选择函数），不修改 fake harness 内部逻辑。
4. **SDK session 限制落实**：真实 harness 对 OpenAI Agents SDK session（会话记忆）的使用只能作为单次调用内的临时执行上下文，不得把 SDK session 当作业务 Memory（记忆）使用，不得让 SDK session 跨越多个 Runtime task 持久化业务事实（`mvp_execution_design.md` 第 657 行）。
5. **SDK tool call 限制落实**：若真实 harness 启用了 SDK 内建的 tool call（工具调用）能力，该能力绝不能直接写工作区文件系统或直接调用本地/远程资源；任何工具访问诉求都必须转换为 Runtime 生成的 `ToolRequest`，交给 EPIC 4 的 `ToolRouter` 处理，SDK tool call 本身不得绕过这条路径（`mvp_execution_design.md` 第 658 行）。
6. **SDK handoff 限制落实**：若真实 harness 使用 SDK 的 handoff（交接）机制在多个 sub-agent 间传递任务，该机制只能在单个 Runtime task 内部使用，不得改变业务 flow（流程）、不得让 handoff 结果直接决定 `lifecycle_state` 迁移或事件提交（`mvp_execution_design.md` 第 659 行）。
7. **SDK trace 限制落实**：真实 harness 启用的 SDK trace（追踪）功能只能保存脱敏任务 ID、错误码、耗时和 `source_refs`，绝不保存完整隐私正文（完整简历、完整回答、完整故事卡片正文）或隐藏思维链（`mvp_execution_design.md` 第 660 行；`contraction.md` 第 539 行）。
8. **降级链条不变**：真实 harness 的返回值必须和 fake harness 一样先降级为 `AgentDraft`/`ReviewResult`，再交给 Runtime `RuntimeValidationGate` 决策（FA-INV-08，`final-architecture-v1.md` 第 258 行）；真实 harness 不得新增任何绕过该降级链条的直接状态写入路径。
9. **禁止字段检查同样适用于真实输出**：真实模型返回内容适配为 `AgentDraft` 后，必须同样满足 3-1~3-7 已经验证的"禁止字段"约束（`next_state`/`state_change`/`transition`/`commit_intent`/`event_type` 不得出现）；若模型返回内容包含这些字段（可能因为模型幻觉产生），适配层必须能检测并拒绝/清理，不得直接传递给 Runtime。
10. **模型密钥缺失时必须自动降级为 fake harness**：provider 选择机制在检测不到有效模型密钥（或显式配置为强制 fake 模式）时，必须自动路由到对应的 fake harness 实现，不得报错崩溃或要求用户手动切换代码。
11. **无 storage/tools/runtime import 越权**：真实 harness 代码同样不得 `import` `superinterviewer/storage/`、`superinterviewer/tools/`、`superinterviewer/runtime/` 的实现模块；工具访问必须通过 Runtime 生成的 `ToolRequest` 间接完成，不得在 `agents/` 内直接实现工具调用逻辑。
12. **单元测试与集成测试覆盖**：至少覆盖 AC 1-11 的断言；真实模型调用部分的测试应支持在无真实网络/无真实密钥的 CI 环境下用 SDK 官方提供的 mock/test 模式或录制回放（VCR 风格）方式运行，不得要求 CI 环境必须持有真实生产密钥才能通过测试。

## Tasks / Subtasks（任务/子任务）

> 以下任务列表供开发阶段参考。本 Story 已解除阻塞并进入 `ready-for-dev`；3-8 dev-story 仍必须先执行 Task 0，不得跳过前置核对。

- [x] Task 0（前置门禁，必须最先确认）：确认 `6-3`、`6-4`、`6-5`、`6-6` 四个 Skill Story 在 sprint-status.yaml 中均已标记为 `done`，且各自的 `prompt_template.md`/`output_schema.json`/fixture 文件已实际落地在仓库中；若任一未满足，立即停止后续任务，不得继续。
- [x] Task 1：设计并实现 provider 选择机制（AC 3, 10）
  - [x] 1.1 在 `superinterviewer/agents/model_provider.py` 中实现"是否存在有效模型密钥"判定函数
  - [x] 1.2 实现按 Agent 类型分派到 real/fake harness 的路由逻辑，保持 `AgentHarness.run(task, context, skill)` 统一签名
- [x] Task 2：实现 `PlannerAgentRealHarness`（AC 1, 2, 9）
  - [x] 2.1 从 `SkillLoader.load("coverage_plan_v1")` 加载 6-3 交付的 `SkillContract`
  - [x] 2.2 渲染 `prompt_template`，调用 OpenAI Agents SDK
  - [x] 2.3 把 SDK 返回结果适配为 `AgentDraft`，用 `SkillContractEnforcer.check_output_schema` 校验
  - [x] 2.4 禁止字段扫描
- [x] Task 3：实现 `WriterAgentRealHarness`（覆盖 6-4，同 Task 2 模式）
- [x] Task 4：实现 `EvaluatorAgentRealHarness`（覆盖 6-5，同 Task 2 模式）
- [x] Task 5：实现 `ReviewerAgentRealHarness`（覆盖 6-6，同 Task 2 模式）
- [x] Task 6：落实 SDK 使用限制（AC 4-7）
  - [x] 6.1 SDK session 生命周期限定在单次调用内
  - [x] 6.2 若使用 SDK tool call，确保转换为 `ToolRequest` 交由 Runtime/ToolRouter 处理
  - [x] 6.3 若使用 SDK handoff，限定在单个 Runtime task 内部
  - [x] 6.4 SDK trace 配置仅保存脱敏摘要
- [x] Task 7：回归验证 fake harness 未被破坏（AC 3）
  - [x] 7.1 重跑 3-1~3-7 的既有单元测试，确认全部通过
- [x] Task 8：编写真实/fake 切换集成测试（AC 12）
- [ ] Task 9（可选，视排期）：`ReportAgentRealHarness`、`StoryAgentRealHarness`、`ConflictAgentRealHarness` 的真实接入（这三者对应的 Skill 内容 `report_generation_v1`/`story_card_v1`/`fact_conflict_v1` 不在本 Story 的四个硬性前置条件之列，可视排期在本 Story 或后续 Story 中完成，但仍需各自的 Skill 内容 Story 先完成）。

## Dev Notes（开发说明）

### 阻塞条件（Blocking Conditions）—— 已解除，仍需开发前复核

本 Story 原先要求以下 4 个 Skill 内容定义 Story 全部完成（标记为 `done`）后才可开始实现。2026-07-08 21:22 的 unblock/readiness 登记已确认四项均满足，因此本 Story 可进入 `ready-for-dev`；开发前仍需在 Task 0 复核实际产物。

| 前置 Skill Story | 对应 Agent | 必须交付的具体产物 |
| --- | --- | --- |
| `6-3-skill-content-coverage-plan-v1` | `PlannerAgent` | 中文 prompt template（`prompt_template.md`）+ output payload schema（`output_schema.json`）+ 成功/失败示例 fixture；组装后的完整 `SkillContract` 实例（`contract.json`）。 |
| `6-4-skill-content-question-generation-v1` | `WriterAgent` | 同上结构：`question_generation_v1` 的 prompt template + output payload schema + fixture + `SkillContract` 实例。 |
| `6-5-skill-content-backend-feedback-v1` | `EvaluatorAgent` | 同上结构：`backend_feedback_v1` 的 prompt template + output payload schema + fixture + `SkillContract` 实例。 |
| `6-6-skill-content-review-contract-v1` | `ReviewerAgent` | `review_contract_v1` 的 prompt template（审查规则提示）+ policy checks payload schema + fixture + `SkillContract` 实例。 |

**权威依据**：`epics_and_stories/epics_v2-1.md` 第 546-576 行"SKILL CONTENT READINESS"一节明确写出：

> "在 E-03 的 Story 从 fake harness 切换到真实模型调用之前，必须完成以下 4 个 Skill 的内容定义：`coverage_plan_v1`、`question_generation_v1`、`backend_feedback_v1`、`review_contract_v1`。"

以及影响分析表（第 554-561 行）："E-03 Agent Execution（real model）"一行明确标注"是否被阻塞：**是**"，"原因：真实模型调用需要 prompt template 和 output payload schema"。

**除四个核心 Skill 前置条件外，本 Story 还硬依赖 `3-1`~`3-5`（PlannerAgent/WriterAgent/EvaluatorAgent/ConflictAgent/ReviewerAgent fake harness 全部跑通）**，因为真实 harness 与 fake harness 共享同一 `AgentHarness` 抽象接口和 provider 切换机制，若基线 fake harness 尚未验证通过，真实 harness 的集成测试无法建立可信的对照基准。

**极其重要——本次状态迁移不做任何实现，不声称真实接入完成**：

- 本次登记只把 `3-8` 从 `blocked` 迁移为 `ready-for-dev`，供后续 dev-story 引用。
- 真实 harness、SDK 调用、provider 选择、trace/tool/session/handoff 限制和 schema 校验均尚未实现。
- 开发阶段必须处理上方 R1/R2/R3 风险，并继续遵守 AC 1-12。

### 实现边界（Control Boundary: EXECUTION）

- 本 Story 仍属于 **EPIC 3 Agent Execution Layer**，Control Boundary 固定为 **EXECUTION（执行）**。真实 harness 和 fake harness 一样，只产出 `AgentDraft`/`ReviewResult`，不写状态、不决定流程、不直接调用工具。
- 真实 harness 的引入不改变 Agent 输出边界表（`mvp_execution_design.md` 第 106-118 行）——`PlannerAgent`/`WriterAgent`/`EvaluatorAgent`/`ConflictAgent`/`ReportAgent`/`StoryAgent`/`ReviewerAgent` 各自的允许输出/禁止输出规则在真实模型接入后依然适用，且更需要严格校验（因为真实模型输出比 fake harness 固定输出更不可预测）。

### 契约不变量（必须遵守）

- **FA-INV-04**：Agent Layer 只拥有 EXECUTION（执行）。
- **FA-INV-08**：任何框架输出必须先降级为 `AgentDraft`、`ToolResult` 或 `ReviewResult`，再经 Runtime 决策——真实 SDK 输出必须经过与 fake harness 完全一致的降级适配层。
- OpenAI Agents SDK 框架绑定限制（`mvp_execution_design.md` 第 655-660 行）：SDK session 只能作为临时执行上下文；SDK tool call 不得直接写工作区；SDK handoff 只能在单个 Runtime task 内部使用；SDK trace 只能保存脱敏摘要。
- `AgentDraft` 禁止字段清单（`contraction.md` 第 128-136 行）依然适用于真实模型输出。
- 实现就绪清单第 5 步建议（`mvp_execution_design.md` 第 764-787 行附近，编码顺序第 5 步"最后替换为 OpenAI Agents SDK Harness，并保留 fake harness 用于测试"）——本 Story 正是这一步骤的落地。

### 可修改/新增文件位置（仅供阻塞解除后参考，本次不实施）

- `superinterviewer/agents/harness.py`（扩展，新增真实 harness 实现或抽象基类的真实子类）
- `superinterviewer/agents/model_provider.py`（新增/扩展，provider 选择与密钥检测逻辑）
- `superinterviewer/agents/planner_agent.py`、`writer_agent.py`、`evaluator_agent.py`、`reviewer_agent.py`（各自扩展新增 Real Harness 类，不修改已有 Fake Harness 类的行为）
- 不得新增或修改 `superinterviewer/storage/`、`superinterviewer/tools/`、`superinterviewer/runtime/` 下的实现文件。

### 不得越过的控制边界

- **不得**跳过 Task 0 前置核对直接实现真实 harness。
- **不得**修改或删除 3-1~3-7 交付的 fake harness 实现的对外行为（可以新增文件，不可破坏既有测试）。
- **不得**让 SDK session/tool call/handoff/trace 越过 `mvp_execution_design.md` 第 655-660 行列出的四条限制。
- **不得** `import` `superinterviewer/storage/`、`superinterviewer/tools/`、`superinterviewer/runtime/` 的任何实现模块。
- **不得**在 prompt 渲染环节绕过 `SkillLoader`（6-1）现场拼接 prompt 字符串——所有 prompt 文本都必须来自 6-3/6-4/6-5/6-6 交付的 `prompt_template`。

### 依赖前置

- **硬性阻塞依赖（前置门禁）**：`6-3-skill-content-coverage-plan-v1`、`6-4-skill-content-question-generation-v1`、`6-5-skill-content-backend-feedback-v1`、`6-6-skill-content-review-contract-v1` 必须全部标记为 `done`。
- **硬依赖**：`3-1-planner-agent-fake-harness`、`3-2-writer-agent-fake-harness`、`3-3-evaluator-agent-fake-harness`、`3-4-conflict-agent-fake-harness`、`3-5-reviewer-agent-fake-harness`（全部 fake harness 已跑通，即 L4 基线完整可用）。
- 软性关联（非本 Story 硬性前置，但影响 Task 9 范围）：`6-7-skill-content-fact-conflict-v1`、`6-8-skill-content-report-generation-v1`、`6-9-skill-content-story-card-v1`——这三个 Skill 用于 `ConflictAgent`/`ReportAgent`/`StoryAgent` 的真实接入，按 `epics_v2-1.md` 第 572 行"可在对应 Agent Story 之前补齐"，不属于本 Story 的四个硬性前置条件，但若要在本 Story 范围内一并完成这三者的真实接入，仍需先完成对应 Skill Story。

### fake/stub/real runtime 策略

- 本 Story 是整个项目从 "全 fake harness" 过渡到 "真实模型 + fake harness 并存" 的唯一切换点。
- 切换后的默认行为：有有效模型密钥时使用真实 harness；无密钥或显式强制 fake 模式时自动降级为 fake harness——两条路径共用同一个 `AgentHarness.run(task, context, skill) -> AgentDraft` 签名，调用方（Runtime）无需关心当前走的是哪条路径。
- fake harness 在真实接入完成后依然是一等公民，不是"过渡期临时代码"，需要长期保留用于测试、CI 和离线开发。

### 测试方式（阻塞解除后适用）

- 单元测试覆盖 provider 选择逻辑、真实 harness 的 prompt 渲染与输出适配、SDK 限制的合规检查。
- 集成测试建议使用 SDK 官方提供的 mock/test 模式或录制回放机制，避免 CI 依赖真实生产密钥。
- 回归测试：确保 3-1~3-7 的既有单元测试在本 Story 完成后依然全部通过。

### References（来源引用）

- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#4.1 OpenAI Agents SDK 使用位置与限制, 645-661行（本 Story 的核心权威依据：agents/harness.py 使用位置；SDK session/tool call/handoff/trace 四条限制）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#6. Implementation Readiness Checklist, 764-787行附近（编码顺序建议第 5 步"最后替换为 OpenAI Agents SDK Harness，并保留 fake harness 用于测试"）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md#5. 最终不变量, 247-260行 FA-INV-04、FA-INV-08]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md#SKILL CONTENT READINESS, 546-576行（本 Story 阻塞条件的权威依据：影响分析表 554-561 行、补齐时机 563-572 行）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#1.4 AgentDraft schema, 110-136行（禁用字段表，真实模型输出同样适用）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#4.2 input/output schema, 514-521行（schema mismatch 时返回 retryable_error）]
- [Source: _bmad-output/implementation-artifacts/stories/6-3-skill-content-coverage-plan-v1.md（第 30 行、83 行明确本 Story 与 6-3 的前置关系）]
- [Source: _bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md（SkillLoader/SkillContractEnforcer 机制，供真实 harness 复用 prompt 加载与 output schema 校验）]
- [Source: _bmad-output/implementation-artifacts/stories/3-1-planner-agent-fake-harness.md（第 103-107 行"与 3-8 的关系"一节，说明 fake harness 与真实 harness 共享同一接口签名的设计意图）]

## Dev Agent Record（开发代理记录）

### Agent Model Used

Codex（GPT-5.5）。

### Debug Log References

- Conditional Preflight Triage：`Verdict=UNBLOCK_CONDITIONAL`（按本次 dev-story 规则作为 `CONDITIONAL_GO` 处理）；P0/P1：无；P2/风险：R1、R2、R3 均分类为 `IN_SCOPE_FOR_DEV`；Task 9 分类为 `DEFERRED_NON_BLOCKING`（本次无覆盖全部 7 个 Agent 授权）。
- Story Issue IDs：`PHASE-ISSUE-010`、`PHASE-ISSUE-011`、`PHASE-ISSUE-012`、`PHASE-ISSUE-013`。
- R1：`AuthoritativeSkillContractLoader` 通过 `SkillLoader` 子类只读取 `superinterviewer/skills/fixtures/skill_content/<skill>/contract.json`，避免误扫 0-6 占位或同目录样例。
- R2：prompt 渲染只使用 `SkillContract.prompt_template` 字段，并用 JSON 序列化值替换占位符；测试证明传入 stale `prompt_template` 不会被使用。
- R3：修复 `review_contract_v1/failure_example_report_unresolved_conflict.json`，将 report 专属阻塞条件与 `state_valid` 语义对齐。
- LSP diagnostics：尝试对改动 Python 文件运行 LSP diagnostics，但 LSP 服务返回 `Transport closed`，未取得可用诊断结果；以 compileall、no-excuse、聚焦测试和全量 unittest 作为替代验证证据。

### Completion Notes List

- 已新增 `PlannerAgentRealHarness`、`WriterAgentRealHarness`、`EvaluatorAgentRealHarness`、`ReviewerAgentRealHarness`，统一把 SDK 输出降级为 `AgentDraft` / `ReviewResult`，再执行本地 schema 校验和禁用字段扫描。
- 已新增 `superinterviewer/agents/model_provider.py`：无 `OPENAI_API_KEY` 或显式 `SUPERINTERVIEWER_AGENT_PROVIDER=fake` 时使用 fake harness；有 key 时仅四个核心 Agent 使用 real harness；`ConflictAgent`、`ReportAgent`、`StoryAgent` 因 Task 9 未授权继续走 fake。
- SDK session/tool/handoff 均默认禁用；SDK trace 默认禁用，测试断言 trace metadata 只含 `task_id`、`agent_id`、`skill_id`、`source_ref_ids`，不保存完整简历、回答或故事正文。
- fake harness 未修改，3-1~3-7 fake harness 回归通过。
- 建议台账状态：`PHASE-ISSUE-010`~`013` 保持 `RESOLVED`；R1/R2/R3 建议记为 `RESOLVED_PENDING_REVIEW`，等待 3-8 code review 审计确认。
- 状态登记：2026-07-08 22:29 依据复审 `_bmad-output/implementation-artifacts/audits/code-review/3-8-real-model-harness-integration-review-20260708-2215.md` 的 `PASS` / `Done Eligibility: YES` / `Allowed Status Transition: review -> done`，以及代码提交 `17f7a38`，完成 `review -> done` 登记；Task 9 未授权未执行。

### File List

- `superinterviewer/agents/harness.py`
- `superinterviewer/agents/model_provider.py`
- `superinterviewer/skills/fixtures/skill_content/review_contract_v1/failure_example_report_unresolved_conflict.json`
- `tests/test_real_model_harness_integration.py`
- `tests/test_skill_content_review_contract.py`
- `_bmad-output/implementation-artifacts/stories/3-8-real-model-harness-integration.md`
- `_bmad-output/implementation-artifacts/sprint-status.yaml`

### Change Log

- 2026-07-08：实现 3-8 四核心 Agent real harness、provider 切换、R1/R2/R3 闭环与回归测试；Story 状态推进到 `review`，Task 9 未授权未执行。
- 2026-07-08 22:29：完成 `status-registration-only-with-code-commit` 登记；代码提交 `17f7a38` 已先行落地，Story 状态登记为 `done`，P2-1/P2-2 已在本次登记中处理，P2-3/P2-4/P2-5 保留为后续 Runtime/真实调用集成前事项，P2-6 保留为 `defer`。
