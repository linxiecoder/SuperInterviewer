# Story 0-7: ReviewResult 结构定义与三态决策

Status: ready-for-dev

## Story

作为 Contract Layer（契约层）的实现者，
我想为 `ReviewResult` 建立机器可校验的 schema（结构定义），并明确定义 `accepted`/`retryable_error`/`blocking_error` 三态决策枚举及其对应的 Runtime 行为约定，
以便 ReviewerAgent（审查智能体）、Runtime 的提交路径和后续所有 Agent Story 都能依赖同一份稳定的审查结果契约，不需要重新定义决策语义。

## Acceptance Criteria（验收标准）

1. 新增 `contracts/review_result.schema.json`，覆盖以下字段（字段名、类型、示例值以 `mvp_execution_design.md` 第 394-419 行 JSON 示例为唯一权威，`contraction.md` 第 140-159 行字段表用于交叉核对）：
   `schema_version`（固定值 `review_result.v1`）、`review_id`、`draft_id`、`task_id`、`session_id`、`reviewer_agent_id`、`decision`、`issues`、`required_changes`、`policy_checks`、`accepted_draft_hash`、`audit_summary`、`created_at`。
2. `decision` 字段必须是严格三态枚举，只能取值 `accepted`、`retryable_error`、`blocking_error`，不得增删（来源：`mvp_execution_design.md` 第 421-427 行、`contraction.md` 第 148 行、第 163-167 行）。schema 必须在校验层面拒绝任何第四个取值（如 `"rejected"`、`"pending"` 等）。
3. `policy_checks` 必须是一个对象，且必须逐一声明以下 6 个布尔子字段（不得缺项，也不得新增未定义子字段）：`schema_valid`、`source_refs_valid`、`privacy_valid`、`state_valid`、`domain_scope_valid`、`no_hidden_chain_of_thought`（来源：`mvp_execution_design.md` 第 407-414 行、`contraction.md` 第 151-156 行）。
4. `accepted_draft_hash` 字段类型必须为 `string or null`：当 `decision != accepted` 时该字段允许为 `null`；当 `decision == accepted` 时，schema 应声明该字段不得为 `null`（体现"accepted 必须绑定被接受草稿的摘要哈希"这一契约意图）。
5. `audit_summary` 字段必须存在且为字符串，schema 注释或描述中必须写明"不得包含隐藏思维链"这一契约约束（来源：`mvp_execution_design.md` 第 416 行、`contraction.md` 第 158 行），供后续 ReviewerAgent 实现时对照。
6. 必须在 Dev Notes 或 schema 描述中明确记录三态决策对应的 Runtime 行为语义（不要求本 Story 实现该行为，只要求 schema 层面有清晰的文档化描述，供 Runtime Story 消费）：
   - `accepted` → Runtime 二次 StateGuard（状态守卫）通过后生成并提交 `DomainEvent`。
   - `retryable_error` → Runtime 最多触发 1 次有限重试，不写事件。
   - `blocking_error` → Runtime 返回阻塞原因，不写事件。
   （来源：`mvp_execution_design.md` 第 423-427 行，与 `contraction.md` 第 161-167 行完全一致，无冲突。）
7. `session_id`、`task_id`、`draft_id` 等字段的类型定义不得重新发明新的 ID 格式规则；若 0-1 Story 已定义相关 ID 格式约束，直接复用引用，不重复定义。
8. 为 `ReviewResult` 提供至少 1 个"成功 fixture"（`decision=accepted`，`policy_checks` 全部为 `true`，`accepted_draft_hash` 非空）与至少 3 个"失败 fixture"：
   - 失败样例 A：`decision` 取值为枚举外的值（如 `"rejected"`），校验必须拒绝。
   - 失败样例 B：`policy_checks` 缺少 `no_hidden_chain_of_thought` 子字段，校验必须拒绝。
   - 失败样例 C：`decision=accepted` 但 `accepted_draft_hash=null`，校验必须拒绝（体现 AC #4 的约束）。
   - 建议额外提供 `decision=retryable_error` 与 `decision=blocking_error` 的合法样例，用于覆盖三态全部路径（非强制失败样例，但强烈建议纳入以提升后续测试覆盖）。
9. 提供最小校验入口，能对上述 fixtures 逐一执行校验并输出通过/拒绝结果，复用 0-5 Story（如已完成）建立的校验脚本模式，不重复建立新的校验框架。
10. 本 Story 不得新增、修改任何涉及 `runtime/`、`agents/`（实现）目录下的可执行逻辑；只允许新增/修改 `contracts/` 与其 fixtures 目录下的文件。ReviewerAgent 的真实审查逻辑属于 EPIC 3（Agent Execution Layer），不在本 Story 范围内。

## Tasks / Subtasks

- [ ] Task 1：抽取并冻结字段定义（AC #1-#5）
  - [ ] 1.1 从 `mvp_execution_design.md` 2.6 节抽取完整字段清单与 JSON 示例
  - [ ] 1.2 与 `contraction.md` 1.5 节字段表交叉核对，确认无遗漏字段
  - [ ] 1.3 明确 `decision` 三态枚举与 `policy_checks` 六项子字段的强制性（不可缺项）
- [ ] Task 2：编写 `contracts/review_result.schema.json`（AC #1-#4, #7）
  - [ ] 2.1 定义主结构与必填字段
  - [ ] 2.2 定义 `decision` 枚举约束
  - [ ] 2.3 定义 `policy_checks` 子结构，六项子字段均为必填布尔
  - [ ] 2.4 定义 `accepted_draft_hash` 的条件约束（`decision=accepted` 时不可为 null）
- [ ] Task 3：文档化三态决策的 Runtime 行为语义（AC #6）
  - [ ] 3.1 在 schema 描述字段或独立注释文件中写明三态各自对应的 Runtime 行为
- [ ] Task 4：编写 fixtures（AC #8）
  - [ ] 4.1 编写成功 fixture（`accepted`）
  - [ ] 4.2 编写失败 fixture A/B/C
  - [ ] 4.3 （建议）补充 `retryable_error`、`blocking_error` 合法样例
- [ ] Task 5：编写/复用最小校验入口（AC #9）
  - [ ] 5.1 若 0-5 已建立校验脚本，扩展其覆盖 `review_result.schema.json`
  - [ ] 5.2 若 0-5 尚未完成，独立编写最小校验函数，后续可合并
- [ ] Task 6：自检控制边界（AC #10）
  - [ ] 6.1 确认改动范围只在 `contracts/` 与其 fixtures 子目录

## Dev Notes（开发说明）

### 实现边界

- 控制边界：**CONTRACT_LAYER（契约层）**。本 Story 只声明 schema、枚举、决策语义文档和校验入口。
- 不拥有：STATE（状态）、FLOW（流程）、EXECUTION（执行）、TOOL ACCESS（工具访问）、MEMORY（记忆）。
- `ReviewResult.accepted` 只是提交前置条件，Runtime 仍必须二次 StateGuard 后才能提交（`execution_graph.md` 第 159 行 "Reviewer cannot commit"）——本 Story 不实现该提交逻辑，只在契约层面为这一约束留出清晰接口（`decision` 字段 + 文档化行为语义）。

### 契约不变量（必须遵守）

- FA-INV-07：Policy（策略）由 Runtime 强制执行，ReviewerAgent 只返回审查结果——`ReviewResult` schema 本身不得包含任何"提交""执行"类字段。
- FA-INV-08：任何框架输出必须先降级为 `AgentDraft`、`ToolResult` 或 `ReviewResult`，再经 Runtime 决策——`ReviewResult` 是该降级链条的终点之一。
- FA-INV-10：`blocking_issue=fact_conflict` 是正交阻塞标记，不是第四种生命周期状态——注意 `ReviewResult.decision=blocking_error` 是审查层面的阻塞，与 `SessionState.blocking_issue=fact_conflict`（会话层面的阻塞标记）是两个不同维度的概念，不要在实现中混淆或合并。
- CL-INV-01：Contract Layer 只声明 schema、枚举、边界规则和校验入口。
- CL-INV-06：Agent 输出必须降级为 `AgentDraft` 或 `ReviewResult`；任一输出不得绕过 Runtime 影响 state（状态）。

### 可修改/新增的文件位置

- `contracts/review_result.schema.json`（新增）
- `contracts/fixtures/review_result/*.json`（新增，成功 + 失败 + 三态样例）
- 校验入口：复用 0-5 建立的 `contracts/validate.py`（若存在），否则新增同名文件后续合并。

### 不得越过的控制边界

- 不得实现 `ReviewerHarness.review(...)` 的真实审查逻辑（`mvp_execution_design.md` 第 90-91 行）——这属于 EPIC 3 的 `3-5-reviewer-agent-fake-harness` 及后续真实模型接入 Story（3-8）。
- 不得实现 Runtime 侧对 `ReviewResult.decision` 的分支处理逻辑（如"收到 accepted 后如何调用 commit_domain_event"）——这属于 EPIC 1（Runtime Core Loop）。
- 本 Story 只交付"契约"，不交付"消费契约的行为代码"。

### 依赖前置与类型复用说明

- 依赖 0-1（Common Types & Command Contracts）：`session_id`、`task_id` 等 ID 字段格式约束应直接复用 0-1 的定义，不重新发明。
- 与 0-6（SkillContract）关系：0-6 的 `reviewer_requirement` 字段会引用本 Story 定义的 `decision` 枚举语义，但本 Story 不依赖 0-6，二者可并行开发；若并行开发，0-6 的 Dev 在引用 `decision` 枚举时应直接读取本 Story 产出的 `contracts/review_result.schema.json`，不重新定义。
- 与 0-5（ToolRequest/ToolResult）为同层并列关系，无依赖顺序要求。
- 下游消费方（不在本 Story 范围内实现）：ReviewerAgent（EPIC 3）、Runtime commit_domain_event 路径（EPIC 1）。

### fake/stub/real runtime 策略

- 按 `execution_graph.md` 第 190 行 MOCK STRATEGY MAP，L0 Contract 层策略为「schema fixtures + validator stub」。本 Story 只需产出 schema 与 fixtures，不需要实现真实的审查决策逻辑。

### 测试方式

- 使用标准库或项目已引入的 `jsonschema`（若 0-1/0-5 已引入则复用，不引入新依赖）。
- 测试内容：对每个 fixture 执行校验，重点验证 `decision` 枚举边界与 `policy_checks` 六项子字段的完整性校验，以及 AC #4 描述的条件约束（`accepted` 时 `accepted_draft_hash` 不可为 null）。

### Project Structure Notes（项目结构说明）

- 遵循 `mvp_execution_design.md` 第 30-42 行推荐模块结构，产出统一放在 `contracts/` 目录。
- 依赖方向遵循 `agents -> contracts`（`mvp_execution_design.md` 第 609 行），反向禁止；`ReviewResult` schema 属于 `contracts/`，`agents/` 只能引用不能修改。

### References（来源引用）

- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#2.6 ReviewResult schema, 第394-419行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#2.6 decision枚举与Runtime行为表, 第421-427行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#1.2 Agent Interface（ReviewerHarness定义）, 第82-118行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md#5. 最终不变量 FA-INV-01~10, 第247-260行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#0. Contract Layer Invariants CL-INV-01~06, 第7-16行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#1.5 ReviewResult schema, 第138-167行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md#EPIC 0 Acceptance Criteria, 第288-296行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#FORBIDDEN DEPENDENCIES（Reviewer cannot commit）, 第150-159行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#MOCK STRATEGY MAP, 第186-197行]

## Dev Agent Record（开发代理记录）

### Agent Model Used

待实现时填写

### Debug Log References

待实现时填写

### Completion Notes List

待实现时填写

### File List

待实现时填写
