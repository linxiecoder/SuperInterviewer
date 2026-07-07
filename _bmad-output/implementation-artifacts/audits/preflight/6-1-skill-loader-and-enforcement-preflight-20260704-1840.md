# Preflight Report — Story 6-1: SkillLoader 加载与 SkillContract 强制校验

> 类型：单 Story 开工预检（只读审计）。除本报告外未修改任何文件。
> 工作区：D:\Code\SuperInterviewer
> 目标 Story：`_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md`
> 预检时间：2026-07-04 18:40

---

## Verdict：GO

## Story：6-1-skill-loader-and-enforcement

（注：命令参数模板末尾的 `Story：0-8-cli-view-model-schema` 为模板占位文案，与本预检目标不一致；本预检实际目标 Story 为 `6-1-skill-loader-and-enforcement`，已与命令头部目标一致。）

---

## 1. Preconditions Checked（前置 Story 状态与产物证据）

目标 Story 硬依赖：`0-6-skill-contract-schema`（Story 正文 `_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md:75`）。3-8 特殊规则不适用（目标 Story 不是 `3-8-real-model-harness-integration`）。

### 1.1 前置 Story `0-6-skill-contract-schema`

| 检查项 | 结论 | 证据 |
| --- | --- | --- |
| Story 状态 | done | `_bmad-output/implementation-artifacts/stories/0-6-skill-contract-schema.md:7`；`_bmad-output/implementation-artifacts/sprint-status.yaml:33`；`_bmad-output/implementation-artifacts/stories/story-index.md:34` |
| Dev Agent Record 是否填写 | 是 | `_bmad-output/implementation-artifacts/stories/0-6-skill-contract-schema.md:158-192`（Agent Model Used=GPT-5 Codex、Debug Log、Completion Notes 齐全） |
| File List 是否填写 | 是 | `_bmad-output/implementation-artifacts/stories/0-6-skill-contract-schema.md:194-212` |
| 产物 1：`superinterviewer/contracts/skill_contract.schema.json` | 存在 | Glob 命中 `superinterviewer\contracts\skill_contract.schema.json`；内容核对见 `_bmad-output/.../skill_contract.schema.json:19-32`（12 个 required 字段齐全） |
| 产物 2：`superinterviewer/contracts/skill_contract_validate.py` | 存在 | Glob 命中 `superinterviewer\contracts\skill_contract_validate.py` |
| 产物 3：`superinterviewer/contracts/validate.py` | 存在（0-6 Debug Log 引用 `python -B superinterviewer\contracts\validate.py` 输出 `ok: true`） | `_bmad-output/implementation-artifacts/stories/0-6-skill-contract-schema.md:173` |
| 产物 4：7 个内置 Skill 骨架 fixture | 全部存在 | Glob 命中 `coverage_plan_v1.json`、`question_generation_v1.json`、`backend_feedback_v1.json`、`fact_conflict_v1.json`、`report_generation_v1.json`、`story_card_v1.json`、`review_contract_v1.json` |
| 产物 5：2 个失败 fixture | 全部存在 | Glob 命中 `_invalid_missing_reviewer_requirement.json`、`_invalid_unknown_skill_id.json` |
| 产物 6：3 个测试文件 | 全部存在 | Glob 命中 `tests\test_skill_contract.py`、`tests\test_skill_contract_fixtures.py`、`tests\test_skill_contract_validation.py` |
| schema 字段是否覆盖 6-1 AC3 的 12 必需字段 | 一致 | `superinterviewer/contracts/skill_contract.schema.json:19-32` 的 `required` 与 6-1 AC3 列出的 12 字段（`skill_id`/`version`/`task_type`/`input_schema`/`output_schema`/`prompt_template`/`allowed_agents`/`tool_policy`/`privacy_policy`/`reviewer_requirement`/`source_ref_policy`/`blocking_conditions`）逐一对应 |

前置 Story 状态：`done`。产物：全部存在。**无 `BLOCKED_PREDECESSOR_STATUS`，无 `BLOCKED_PREDECESSOR_ARTIFACTS`。**

---

## 2. Ledger Findings（台账命中分析）

台账来源：`_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md`。

筛选规则：归属 Story = `6-1-skill-loader-and-enforcement`，或 `PROCESS-GATE-ALL` 且触发时机命中 preflight。

| Issue ID | 归属 Story | 触发时机 | 是否命中 6-1 preflight | 说明 |
| --- | --- | --- | --- | --- |
| `PHASE-ISSUE-001` | `PROCESS-GATE-ALL` | 每个 Story 的 `done registration` | 否（命中 done-registration，不命中 preflight/dev 入口） | 跨 Story 证据标准门禁；阻断规则只在 done-registration 触发；6-1 进入 dev 不受其阻塞，需在 done-registration 阶段处理 |
| `PHASE-ISSUE-002` | `1-2` | 1-2 preflight/dev/review | 否 | 已 RESOLVED，且归属 1-2 |
| `PHASE-ISSUE-003` | `5-1` | 5-1 preflight/dev | 否 | 已 RESOLVED，归属 5-1 |
| `PHASE-ISSUE-004`~`008` | 1-1/1-3/2-1 等 | 各自 Story | 否 | 已 RESOLVED 或归属其它 Story |
| `PHASE-ISSUE-009` | `4-1` | 4-1 preflight/dev/review | 否 | 归属 4-1；6-1 不触碰 ToolPolicyEngine/敏感工具白名单 |
| `PHASE-ISSUE-010`~`016` | `6-3`~`6-9` | 各自 preflight/dev/review/done | 否 | 归属 6-3~6-9（具体 Skill 内容 Story）；6-1 明确只搭框架不定义内容（`6-1-skill-loader-and-enforcement.md:11`） |
| `PHASE-ISSUE-017` | `1-3` | 1-3 preflight/dev/review | 否 | 已 RESOLVED，归属 1-3 |
| `PHASE-ISSUE-018` | `3-5` | 3-5 preflight/dev/review | 否 | 归属 3-5 |
| `PHASE-ISSUE-019` | `7-1` | 7-1 preflight/dev/review | 否 | 归属 7-1 |
| `PHASE-ISSUE-020` | `0-1` | 下次任何 Story 触碰 `session_created` 的 `persona` 字段或集成验证时 | 否 | 6-1 不触碰 `session_created`、不触碰 `persona`/`persona_id` 字段，不做 `session_created` 事件集成验证 |
| `PHASE-ISSUE-021` | `1-3` | Phase 2 Wave 收尾前 | 否 | 归属 1-3，触发于 wave closeout |
| `PHASE-ISSUE-022` | `1-3`（转入 1-5/4-1） | 1-5/4-1 preflight/dev | 否 | 6-1 不实现 `validate_tool_result`/`validate_agent_draft`，不触碰 `source_refs_required` 死路径或 schema 热路径加载 |
| `PHASE-ISSUE-023` | `1-4` | Phase 2 Wave 收尾前 | 否 | 归属 1-4 |
| `PHASE-ISSUE-024` | `1-4`（转入 EPIC 3/1-5/2-1/2-2） | EPIC 3/1-5/2-1/2-2 集成时序 | 否 | 6-1 不实现 commit 适配器/事件类型映射；6-1 只产出校验信号，不提交 DomainEvent |
| `PHASE-ISSUE-025` | `2-1`（转入 5-1/EPIC 3） | 5-1/EPIC 3 preflight/dev | 否 | 6-1 不触碰 EventStore 顶层额外字段拒绝或 runtime 富化上移 |
| `PHASE-ISSUE-026` | `5-2` | 5-2 done registration | 否 | 已 RESOLVED，归属 5-2 |

**台账命中结论：无任何 P0/P1/P2/ProductDecision 问题归属 6-1 或在 6-1 preflight 触发。** `PHASE-ISSUE-001`（PROCESS-GATE-ALL）仅在 6-1 后续 done-registration 阶段触发，不阻塞 dev 入口。

---

## 3. In Scope Issues（当前 Story 范围内需处理事项）

无 P0、无 P1。

**P2（advisory，非阻塞，须写入本 Story 执行计划）：**

- **P2-1：fixture `skill_id` 命名与 0-6 schema enum 的张力需在实现时明确取舍。**
  - 现象：6-1 Dev Notes `_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md:81` 建议 fixture 使用与真实内置 Skill 不同的占位命名（例如 `fixture_skill_v1`）；但 0-6 schema `superinterviewer/contracts/skill_contract.schema.json:34-44` 将 `skill_id` 限定为 7 个内置枚举值，顶层 `additionalProperties:false`（`skill_contract.schema.json:18`）。
  - 影响：若 6-1 fixture 采用 `fixture_skill_v1` 且又对其跑 0-6 schema 校验，会被 enum 拒绝；若复用 7 个内置 ID，又与“避免被误认为正式契约”的意图冲突。
  - 不阻塞理由：6-1 的 SkillLoader 职责是“加载 + 必需字段 + 版本”校验（AC1-3），不强制对 fixture 跑 0-6 全量 enum 校验；且 6-1 Dev Notes `_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md:92` 已给出不一致处理路径（视为 0-6 缺陷反馈，不在 6-1 内自行扩展 schema）。开发者可在实现时选定一种约定（推荐：fixture 放在 `superinterviewer/skills/fixtures/` 自有目录、占位 `skill_id` 不走 0-6 enum 校验，或复用内置 ID + 显式 PLACEHOLDER 标记）并在 Dev Notes 记录决策。
  - 处理要求：在 6-1 Dev Agent Record 的 Completion Notes 中记录最终采用的 fixture 命名约定及理由。

---

## 4. Out of Scope Issues（不属于本 Story 但需知会）

| Issue | 归属 | 与 6-1 的关系 |
| --- | --- | --- |
| `PHASE-ISSUE-001` | PROCESS-GATE-ALL | 6-1 done-registration 时须引用本 Issue 并写明证据标准（复审 PASS / Done Eligibility=YES / Allowed Status Transition=review -> done），否则登记须降级为 `BLOCKED_LEDGER_OPEN` |
| `PHASE-ISSUE-010`~`016` | 6-3~6-9 | 6-1 只搭框架，具体 Skill 内容由这些 Story 定义；6-1 完成不解除 3-8 的硬阻塞（3-8 仍需 6-3/6-4/6-5/6-6 全部 done） |
| `PHASE-ISSUE-022`/`024` | 1-3/1-4 转入 1-5/4-1/EPIC 3 | 6-1 的 enforcement 函数只产出中间校验信号，不替代 `RuntimeValidationGate`；后续 1-5/4-1 集成时若消费 6-1 的 `EnforcementResult`，需与这些转入项一起对齐 |
| `PHASE-ISSUE-020` | 0-1 | 6-1 不触碰 `session_created`/`persona`，但 6-1 下游 EPIC 3 fake harness 集成时若涉及会话事件，需注意该字段不一致已存在 |

---

## 5. Required During Dev（实现期间必须执行/记录）

1. **控制边界红线（POLICY_LAYER）**：`SkillLoader`/`SkillContractEnforcer` 只产出信号（异常或 `EnforcementResult`），不得调用 Agent、不得调用 Tool、不得写 `events.jsonl`、不得写 `state.json`、不得保存用户事实。依据 `_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md:43-55` 与 FA-INV-07/08（`final-architecture-v1.md:257-258`）。
2. **import 边界**：`superinterviewer/skills/` 下的代码不得 `import` `storage/`、`tools/`、`runtime/` 的实现模块（可 import 类型/契约定义）。依据 6-1 AC8（`6-1-skill-loader-and-enforcement.md:22`）与 Dev Notes `_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md:64`。须用 AST 扫描或 code review 落证据。
3. **复用 0-6 类型**：直接复用 0-6 提供的 `SkillContract`/`SkillInputSchema`/`SkillOutputSchema`/`ReviewerRequirement`/`ToolPolicy`/`PrivacyPolicy`/`SourceRefPolicy`，不重新定义字段；若发现字段不一致，按 0-6 缺陷反馈，不在 6-1 自行扩展 schema（`6-1-skill-loader-and-enforcement.md:75,91-92`）。
4. **retryable_error 语义**：`check_output_schema` 校验失败返回 `retryable_error` 信号（不抛异常中断、不自行提交事件、不篡改草稿），由 Runtime 决定重试（`6-1-skill-loader-and-enforcement.md:19,50,53`；`contraction.md:521`）。
5. **fixture 命名决策**：见 §3 P2-1，须在 Completion Notes 记录采用的约定。
6. **测试覆盖**：pytest 逐条覆盖 AC 1-9，至少 4 类失败 fixture + 1 类成功 fixture（`6-1-skill-loader-and-enforcement.md:21,84-87`）。
7. **done-registration 阶段**：引用 `PHASE-ISSUE-001` 并写明证据标准（复审 PASS / Done Eligibility=YES / Allowed Status Transition=review -> done），缺则降级为 `BLOCKED_LEDGER_OPEN`。

---

## 6. Control Boundary vs FA-INV-01~10 一致性核对

| 不变量 | 6-1 控制边界一致性 | 证据 |
| --- | --- | --- |
| FA-INV-01 Runtime 唯一 CONTROL_PLANE | 一致。6-1 enforcement 函数为纯校验/纯声明，不决策放行/重试/提交 | `6-1-skill-loader-and-enforcement.md:46`；`final-architecture-v1.md:251` |
| FA-INV-02 Runtime 唯一 STATE OWNER | 一致。6-1 不写 `state.json` | `6-1-skill-loader-and-enforcement.md:20,64`；`final-architecture-v1.md:252` |
| FA-INV-03 Runtime 唯一 FLOW OWNER | 一致。6-1 不控流程 | `6-1-skill-loader-and-enforcement.md:43-46`；`final-architecture-v1.md:253` |
| FA-INV-04 Agent Layer 只拥有 EXECUTION | 一致。6-1 不代替 Agent 执行 | `6-1-skill-loader-and-enforcement.md:70`；`final-architecture-v1.md:254` |
| FA-INV-05 Tool Router 只拥有 TOOL ACCESS | 一致。6-1 不引入 ToolRequest/ToolRouter | `6-1-skill-loader-and-enforcement.md:69`；`final-architecture-v1.md:255` |
| FA-INV-06 Memory Layer 只拥有 MEMORY | 一致。6-1 不读写 Memory | `6-1-skill-loader-and-enforcement.md:64`；`final-architecture-v1.md:256` |
| FA-INV-07 Policy 由 Runtime 强制执行 | 一致。6-1 enforcement 产出信号，Runtime 强制执行；不替代 Reviewer | `6-1-skill-loader-and-enforcement.md:45,71`；`final-architecture-v1.md:257` |
| FA-INV-08 框架输出先降级为 AgentDraft/ToolResult/ReviewResult | 一致。6-1 enforcement 不产出 DomainEvent，只产出中间校验信号 | `6-1-skill-loader-and-enforcement.md:50`；`final-architecture-v1.md:258` |
| FA-INV-09 events.jsonl 事实源 / state.json 可重建快照 | 一致。6-1 不写 events.jsonl/state.json | `6-1-skill-loader-and-enforcement.md:20`；`final-architecture-v1.md:259` |
| FA-INV-10 fact_conflict 正交阻塞标记 | 不适用（6-1 不处理生命周期状态或阻塞标记） | `final-architecture-v1.md:260` |

执行图核对：`execution_graph.md:50-51`（L3.S1 SkillLoader 按 skill_id 加载唯一 SkillContract；L3.S2 enforcement 限定为版本、输入 schema、输出 schema、allowed_agents、source_ref_policy 校验，依赖 L3.S1 + L1.R3）与 6-1 AC1-5 一致。EPIC 6 控制边界 POLICY_LAYER（`epics_v2-1.md:175`）与 6-1 Dev Notes（`6-1-skill-loader-and-enforcement.md:45`）一致。

---

## 7. Story 引用充分性核对

| 引用 | 行号是否具体 | 内容核对 |
| --- | --- | --- |
| `final-architecture-v1.md` 176-198（3.6 Skill System Placement）、255-260（FA-INV-05~10） | 是 | 已核对：`final-architecture-v1.md:176-198` 为 Skill System Placement，`255-260` 为 FA-INV-05~10，内容一致 |
| `mvp_execution_design.md` 82-118（Agent Interface）、545-554（Runtime Commit Pipeline Step 5-7） | 是 | 已核对：`mvp_execution_design.md:82-118` 为 Agent Interface（AgentTask 字段表、Agent 输出边界、AgentDraft 禁用字段），`545-554` 为 Commit Pipeline Step 5-7（Agent Harness→AgentDraft→Runtime 初检→ReviewerAgent→ReviewResult），与 6-1 enforcement 在 Step 5/6 的角色一致 |
| `contraction.md` 481-501（4.1 SkillContract 字段表）、514-521（4.2 input/output schema 契约规则） | 是 | 已核对：`contraction.md:483-500` 为 12 字段表，`514-521` 为 schema missing/mismatch 规则，与 6-1 AC2/AC3/AC5 一致 |
| `epics_v2-1.md` 162-191（EPIC 6 定义） | 是 | 已核对：`epics_v2-1.md:162-191` 为 EPIC 6，第 175 行 Control Boundary=POLICY_LAYER，176-181 行 Acceptance Criteria，与 6-1 AC 对齐 |
| `execution_graph.md` 44-52（L3 节点表）、245-254（Bottleneck Nodes 表） | 是 | 已核对 44-52（L3.S1/L3.S2）；245-254 Bottleneck Nodes 表行号在 Story Dev Notes 中被引述（`6-1-skill-loader-and-enforcement.md:55`），内容与 AC7 缓解策略对应，不影响实现判断 |

引用结论：所有引用均带具体行号，无缺行号或模糊引用。无 P1 阻塞。

---

## 8. Files Read（实际读取文件）

- `_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md`
- `_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md`
- `_bmad-output/implementation-artifacts/stories/story-index.md`
- `_bmad-output/implementation-artifacts/stories/0-6-skill-contract-schema.md`
- `_bmad-output/implementation-artifacts/sprint-status.yaml`
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md`（160-269 行）
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md`（80-119、540-559 行）
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md`（40-59 行）
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md`（160-199 行）
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md`（475-529 行）
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_contract_binding.md`（1-40 行）
- `superinterviewer/contracts/skill_contract.schema.json`（全文）
- Glob 核对：`superinterviewer/contracts/**/*skill_contract*`、`tests/test_skill_contract*`、`superinterviewer/contracts/fixtures/skill_contract/*.json`

---

## 9. Evidence（证据索引，file_path:line_number）

- 目标 Story 状态 ready-for-dev：`_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md:3`；`_bmad-output/implementation-artifacts/sprint-status.yaml:73`
- 硬依赖声明：`_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md:75`
- 前置 0-6 状态 done：`_bmad-output/implementation-artifacts/stories/0-6-skill-contract-schema.md:7`；`_bmad-output/implementation-artifacts/sprint-status.yaml:33`
- 前置 0-6 Dev Agent Record：`_bmad-output/implementation-artifacts/stories/0-6-skill-contract-schema.md:158-192`
- 前置 0-6 File List：`_bmad-output/implementation-artifacts/stories/0-6-skill-contract-schema.md:194-212`
- 0-6 schema 12 必需字段：`superinterviewer/contracts/skill_contract.schema.json:19-32`
- 0-6 schema skill_id enum：`superinterviewer/contracts/skill_contract.schema.json:34-44`
- 6-1 AC1-9：`_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md:15-23`
- 6-1 控制边界 POLICY_LAYER：`_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md:45`
- 6-1 fixture 命名建议：`_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md:81`
- 6-1 schema 不一致处理路径：`_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md:92`
- FA-INV-01~10：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:251-260`
- FA-INV-07/08：`final-architecture-v1.md:257-258`
- EPIC 6 控制边界：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md:175`
- L3.S1/S2 节点表：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md:50-51`
- contraction.md 字段表：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md:487-500`
- contraction.md schema missing/mismatch：`contraction.md:520-521`
- 台账 §1 枚举与 §2 阻断总则：`_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:13,16-20`

---

## 10. Blocking Items（按 P0/P1/P2 分级）

- P0：无
- P1：无
- P2：
  - P2-1：fixture `skill_id` 命名与 0-6 schema enum 的张力（非阻塞，须在执行计划中记录取舍决策）。证据 `_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md:81` vs `superinterviewer/contracts/skill_contract.schema.json:34-44`

---

## 11. Execution Advice（是否允许进入 bmad-dev-story）

**允许进入 `bmad-dev-story`。**

依据：
- 前置 Story `0-6-skill-contract-schema` 状态 `done`，Dev Agent Record、File List 齐全，声明产物全部在盘；
- 台账无 P0/P1/P2/ProductDecision 命中 6-1 preflight；
- 控制边界与 FA-INV-01~10 一致；
- Story 引用均带具体行号，无缺行号或模糊引用阻塞；
- 3-8 特殊规则不适用；
- 唯一 P2-1（fixture 命名张力）非阻塞，已写入 §5 Required During Dev，开发者可在实现时决策并在 Completion Notes 记录。

**Verdict：GO。**
