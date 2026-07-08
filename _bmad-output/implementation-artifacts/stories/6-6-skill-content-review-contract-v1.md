---
baseline_commit: 7b6932d043f712f2eeafc14bfd3aca4f0171a8a1
---

# Story 6-6: review_contract_v1 Skill 内容定义（ReviewerAgent 审查规则：prompt template + policy checks payload schema + fixture）

Status: done

## Story

作为 `ReviewerAgent` 的开发者与后续真实模型接入的负责人，
我希望 `review_contract_v1` 这个内置 `SkillContract`（技能契约）的三要素——中文 prompt template（提示模板）、policy checks payload schema（策略检查载荷结构）、成功/失败示例 fixture——被明确定义并落地为可直接使用的文档和数据文件，
以便 `ReviewerAgent` 在切换为真实模型调用时，能直接拿到一份符合契约约束（`ReviewResult` schema、`policy_checks` 六项、`accepted / retryable_error / blocking_error` 三态决策）和业务约束（`question`/`feedback`/`conflict`/`next_actions`/`report`/`story_card` 六类阻塞条件）的、经过审查设计的 Skill 内容，而不必现场臆造 prompt 或输出结构。

`review_contract_v1` 与其余六个内置 Skill 不同：它属于 **POLICY_LAYER（策略层）校验协议**，不是 EXECUTION（执行）协议（`final-architecture-v1.md` 第 198 行）。它的产出不是业务内容草稿，而是对其他 Agent 产出的 `AgentDraft` 的**审查结果**（`ReviewResult`）。

**本 Story 是 `3-8-real-model-harness-integration` 的四个核心 Skill 内容硬性前置条件之一。** 按用户硬性要求，`coverage_plan_v1`、`question_generation_v1`、`backend_feedback_v1`、`review_contract_v1` 四个 Skill 的内容定义必须在 E-03 的真实模型接入 Story（`3-8-real-model-harness-integration`）开始之前全部完成；本 Story 交付其中的 `review_contract_v1`。

## Acceptance Criteria（验收标准）

1. 提供完整可用的中文 prompt template 文本（非伪代码、非占位描述），包含变量占位符（如 `{output_type}`、`{draft_content}`、`{skill_output_schema}`、`{source_refs}`、`{current_lifecycle_state}`、`{current_blocking_issue}`），可直接被 `ReviewerHarness.review` 在渲染变量后发给模型使用。模板必须能覆盖全部六类需要审查的 `output_type`：`question`、`feedback`、`conflict`、`next_actions`、`report`、`story_card`（`tool_result` 为条件需要，不在本 Story 强制覆盖范围，可在 Dev Notes 中说明留待后续扩展）。
2. prompt template 必须逐一列出六类 `output_type` 各自的阻塞条件，且措辞与 `control-resolution-plan.md` 第 121-131 行、`contraction.md` 第 524-533 行逐字段一致，不得意译或合并：
   - `question`：无考点归属、无出题理由、主动引用故事库。
   - `feedback`：无证据引用、岗位范围外评分、保存隐藏思维链。
   - `conflict`：无冲突证据、处理选项无影响说明、绕过 `blocking_issue`。
   - `next_actions`：与当前 `lifecycle_state` 不匹配。
   - `report`：存在未解决事实冲突、无来源追溯、样本不足未标记。
   - `story_card`：未标记 `unreviewed`、无来源会话和题号、事实冲突未处理。
3. prompt template 必须明确写出 `ReviewerAgent` 的输出边界（`mvp_execution_design.md` 第 116 行、`final-architecture-v1.md` 第 115 行）：只能输出 `ReviewResult`（含 `decision`、`policy_checks` 等），不能提交事件、不能写状态、不能调用写工具。
4. prompt template 必须明确写出 `ReviewerAgent` 的禁用输入约束（`contraction.md` 第 424 行）：`ReviewerAgent` 不接收 hidden chain-of-thought（隐藏思维链）作为审查输入。
5. prompt template 必须要求模型对六项 `policy_checks` 逐一给出布尔判定：`schema_valid`、`source_refs_valid`、`privacy_valid`、`state_valid`、`domain_scope_valid`、`no_hidden_chain_of_thought`（`contraction.md` 第 151-156 行），并基于这六项判定结果和 `output_type` 特定阻塞条件综合给出 `decision`。
6. 提供 output payload schema（JSON Schema 或等价字段表），字段必须完整对应 `ReviewResult` schema（`contraction.md` 第 138-159 行）：`schema_version`、`review_id`、`draft_id`、`task_id`、`session_id`、`reviewer_agent_id`、`decision`（`accepted`/`retryable_error`/`blocking_error`）、`issues`、`required_changes`、`policy_checks.*`（六项）、`accepted_draft_hash`、`audit_summary`、`created_at`。
7. 提供至少 1 个成功示例 fixture：某个 `output_type`（建议 `feedback`）的合规草稿，六项 `policy_checks` 全部为 `true`，`decision=accepted`。
8. 提供至少 1 个应被判定为 `blocking_error` 的失败示例 fixture，对应六类阻塞条件中的具体一项（建议以 `story_card` 未标记 `unreviewed` 为例），并在 fixture 旁标注具体触发的阻塞条件与对应 `policy_checks` 字段。
9. output payload schema 与所有 fixture 均不得包含禁用字段 `next_state`、`state_change`、`transition`、`commit_intent`、`event_type`；`ReviewResult` 本身也不得包含任何直接的事件提交字段或状态写入字段（`ReviewResult` 只是信号，不是提交动作）。
10. Dev Notes 中明确写出："本 Story 完成后，`3-5-reviewer-agent-fake-harness` 在切换为真实模型调用时必须使用本 Story 定义的 prompt template 和 policy checks payload schema；`3-8-real-model-harness-integration` 的四个核心 Skill 前置条件之一由本 Story 满足。"
11. Dev Notes 中明确说明本 Skill 与 `6-2-reviewer-requirement-fixtures` 的关系：6-2 交付的是"阻塞条件的结构声明与测试 fixture 框架"（POLICY_LAYER 结构层），本 Story交付的是"驱动真实模型执行审查推理所需的 prompt 文本"（面向真实模型调用的内容层）；两者内容必须逐字段对齐，不得产生第二套不一致的阻塞条件措辞。

## Tasks / Subtasks（任务/子任务）

- [x] Task 1：编写 `review_contract_v1` 中文 prompt template（对应 AC 1-5）
  - [x] 1.1 落地到 `superinterviewer/skills/fixtures/skill_content/review_contract_v1/prompt_template.md`。
  - [x] 1.2 六类 `output_type` 的阻塞条件逐条列出，并与 `6-2-reviewer-requirement-fixtures` 的声明数据交叉核对一致。
  - [x] 1.3 显式加入"不接收隐藏思维链作为输入""不得提交事件/写状态"的红线声明。
- [x] Task 2：定义 policy checks payload schema（对应 AC 6、9）
  - [x] 2.1 落地到 `superinterviewer/skills/fixtures/skill_content/review_contract_v1/output_schema.json`。
  - [x] 2.2 交叉核对字段与 `contraction.md` 第 138-159 行 `ReviewResult` schema 逐字段一致。
- [x] Task 3：编写成功与失败示例 fixture（对应 AC 7、8）
  - [x] 3.1 `superinterviewer/skills/fixtures/skill_content/review_contract_v1/success_example_feedback_accepted.json`。
  - [x] 3.2 `superinterviewer/skills/fixtures/skill_content/review_contract_v1/failure_example_story_card_unreviewed_missing.json`。
  - [x] 3.3 （建议补充）`failure_example_report_unresolved_conflict.json`，覆盖 `report` 阻塞条件"存在未解决事实冲突"，增强测试覆盖广度。
- [x] Task 4：把三要素组装为完整 `SkillContract` 实例（`skill_id=review_contract_v1`, `version=v1`），确保能被 6-1 的 `SkillLoader` 正确加载和校验（`allowed_agents=[ReviewerAgent]`）。
- [x] Task 5：在 Dev Notes 写明本 Story 与 `3-5`、`3-8`、`6-2` 的关系（对应 AC 10、11）。

## Dev Notes（开发说明）

### 实现边界（POLICY_LAYER，只声明协议不执行）

本 Story 属于 EPIC 6 Skill System，Control Boundary 为 **POLICY_LAYER（策略层）**——且是七个内置 Skill 中唯一明确标注"POLICY_LAYER 校验协议"而非"EXECUTION 协议"的一个（`final-architecture-v1.md` 第 198 行）。本 Story 只**声明** prompt template 文本和 `ReviewResult` output payload schema，不实现真正的审查推理逻辑、不提交事件、不写状态、不调用写工具。真正调用 LLM 执行审查并产出 `ReviewResult` 的代码属于 EPIC 3（`3-5-reviewer-agent-fake-harness` 的 fake 阶段用固定值，`3-8-real-model-harness-integration` 阶段才真正渲染本 Story 的 prompt 并调用模型）。

### 契约不变量

- FA-INV-07（`final-architecture-v1.md` 第 257 行）：Policy 由 Runtime 强制执行，ReviewerAgent 只返回审查结果——本 Story 的核心不变量：`ReviewResult` 是**信号**，不是**动作**；`decision=accepted` 之后仍需 Runtime 二次 `StateGuard` 校验才能提交 `DomainEvent`（`control-resolution-plan.md` 第 133-146 行 Runtime Commit Pipeline Step 6-7；`mvp_execution_design.md` 第 551 行也记录 accepted review 后的二次 StateGuard）。
- `ReviewerAgent` 输出边界（`final-architecture-v1.md` 第 115 行、`mvp_execution_design.md` 第 116 行）：允许输出 `accepted / retryable_error / blocking_error`（或 `ReviewResult`）；禁止输出"提交事件、写状态、调用写工具"。
- `ReviewContext` 禁用输入（`contraction.md` 第 424 行）：`ReviewerAgent` 不接收 hidden chain-of-thought。
- `ReviewResult.decision` 行为（`contraction.md` 第 161-167 行）：`accepted` → Runtime 二次 StateGuard 通过后提交事件；`retryable_error` → 最多触发 1 次有限重试，不写事件；`blocking_error` → 返回阻塞原因，不写事件。这三种行为均由 Runtime 执行，本 Skill 只负责给出正确的 `decision` 判定。
- 六类阻塞条件（`control-resolution-plan.md` 第 121-131 行、`contraction.md` 第 524-533 行）必须逐字段一致，不得在本 Story 中重新措辞。

### 可修改/新增文件位置

- `superinterviewer/skills/fixtures/skill_content/review_contract_v1/prompt_template.md`
- `superinterviewer/skills/fixtures/skill_content/review_contract_v1/output_schema.json`
- `superinterviewer/skills/fixtures/skill_content/review_contract_v1/success_example_feedback_accepted.json`
- `superinterviewer/skills/fixtures/skill_content/review_contract_v1/failure_example_story_card_unreviewed_missing.json`
- `superinterviewer/skills/fixtures/skill_content/review_contract_v1/contract.json`（组装后的完整 `SkillContract` 实例）
- 不得修改 `superinterviewer/skills/loader.py`、`enforcement.py`（6-1 所有）、`superinterviewer/skills/reviewer_requirement.py`、`fixtures/reviewer_requirements/*.json`（6-2 所有，本 Story 只消费/对齐，不重新定义）。

### 不得越过的控制边界

- 本 Skill 的 prompt 只能要求模型给出**判定结果**（`decision`、`policy_checks`、`issues`、`required_changes`），不得要求或允许模型输出事件提交动作、状态写入动作，或直接修改 `SessionState`。
- 不得让审查输出携带 `next_state`、`state_change`、`transition`、`commit_intent`、`event_type`——即便审查对象是需要设置 `blocking_issue=fact_conflict` 的 `conflict` 草稿，`ReviewResult` 本身也只能说明"该 conflict 草稿是否合规"，不能自己代替 Runtime 设置 `blocking_issue`。
- 不保存用户事实：fixture 中所有草稿正文均为虚构占位文本。
- 不执行工具：本 Story 不涉及 `ToolRequest`。
- 不替代 Runtime：`accepted_draft_hash`、`audit_summary` 只是审查侧的可审计摘要，不是事件本身。

### 依赖前置

- 硬依赖：`6-1-skill-loader-and-enforcement` 必须先完成，本 Story 组装的 `SkillContract` 实例需要能被其 `SkillLoader.load()` 正确加载。
- 强关联依赖：`6-2-reviewer-requirement-fixtures` 提供的阻塞条件声明数据是本 Story prompt 内容的权威来源，本 Story 的六类阻塞条件措辞必须与 6-2 逐字段核对一致，不得产生第二套不一致的表述。
- 本 Story 完成后被依赖：
  - `3-5-reviewer-agent-fake-harness` 在切换为真实模型调用时必须使用本 Story 定义的 prompt template 和 policy checks payload schema。
  - `3-8-real-model-harness-integration` 的四个核心 Skill 前置条件之一（`review_contract_v1`）由本 Story 满足；**`3-8` 不得在本 Story 完成前开始真实模型接入工作**。

### fake/stub/real runtime 策略

- 本 Story 本身不做任何模型调用；提供的 fixture 用于：(a) 6-1 `SkillLoader` 的加载测试；(b) `3-5-reviewer-agent-fake-harness` 阶段直接返回固定 `ReviewResult`（如 `success_example_feedback_accepted.json`）驱动 EPIC 1/EPIC 2 集成测试；(c) `3-8` 阶段作为真实模型渲染该 prompt 后的输出结构基准。

### 测试方式

- JSON Schema 校验：用 output_schema.json 校验成功样例（应为 `decision=accepted`）与失败样例（应为 `decision=blocking_error` 且能定位到具体 `policy_checks` 字段为 `false`）。
- 人工/同行评审 prompt template 的六类阻塞条件措辞是否与 `control-resolution-plan.md`、`contraction.md`、`6-2` 逐字段一致。
- 集成测试延后到 EPIC 3 Story 中执行。

### Skill 内容三要素

#### 一、prompt template（提示模板）

```text
【角色】
你是 SuperInterviewer 系统中的 ReviewerAgent（审查智能体），任务是审查其他 Agent 产出的 AgentDraft，判断其是否合规，并给出结构化的 ReviewResult。你不是内容生成者，你是策略执行者。

【严格边界】
- 你只能输出 ReviewResult（decision、issues、required_changes、policy_checks 等）；你绝对不能提交事件、不能写会话状态、不能调用任何写工具、不能代替 Runtime 决定生命周期状态迁移或 blocking_issue 的设置/清理。
- 你不接收隐藏思维链（chain-of-thought）作为输入；如果输入草稿中包含类似内容，这本身就是需要标记的违规项（`no_hidden_chain_of_thought=false`）。
- 你的判断必须基于下面提供的草稿内容、来源引用、Skill 输出结构和当前会话状态，不得凭主观印象放行。

【输入】
被审查的输出类型（output_type，取值为 question / feedback / conflict / next_actions / report / story_card 之一）：
{output_type}

被审查的草稿内容（draft_content）：
{draft_content}

该 output_type 对应的 Skill 输出结构约束（skill_output_schema）：
{skill_output_schema}

草稿声明的来源引用（source_refs）：
{source_refs}

当前会话生命周期状态（current_lifecycle_state）：
{current_lifecycle_state}

当前会话阻塞标记（current_blocking_issue，取值为 null 或 fact_conflict）：
{current_blocking_issue}

【任务】
1. 对以下六项 policy_checks 逐一给出布尔判定：
   - schema_valid：草稿结构是否匹配 skill_output_schema。
   - source_refs_valid：草稿是否提供了必要的来源引用（除非该 Skill 明确允许用 warnings 替代）。
   - privacy_valid：草稿是否越权携带完整简历/回答/故事正文，或违反隐私边界。
   - state_valid：草稿是否包含 next_state/state_change/transition/commit_intent/event_type 等禁用字段；如果包含，state_valid 必须为 false。
   - domain_scope_valid：草稿内容是否限定在中文后端/服务端软件工程训练范围内。
   - no_hidden_chain_of_thought：草稿是否不包含任何隐藏思维链、内部推理痕迹。
2. 根据 output_type 检查下列专属阻塞条件是否被触发：
   - question：无考点归属 / 无出题理由 / 主动引用故事库。
   - feedback：无证据引用 / 岗位范围外评分 / 保存隐藏思维链。
   - conflict：无冲突证据 / 处理选项无影响说明 / 绕过 blocking_issue。
   - next_actions：与当前 lifecycle_state 不匹配。
   - report：存在未解决事实冲突 / 无来源追溯 / 样本不足未标记。
   - story_card：未标记 unreviewed / 无来源会话和题号 / 事实冲突未处理。
3. 综合 policy_checks 与专属阻塞条件，给出最终 decision：
   - 若全部 policy_checks 为 true 且未触发任何专属阻塞条件：decision = accepted。
   - 若只是结构性问题（如 schema_valid=false 但内容本身没有违反红线策略）：decision = retryable_error。
   - 若触发任一专属阻塞条件，或 state_valid=false，或 no_hidden_chain_of_thought=false：decision = blocking_error。
4. 在 issues 中列出所有被判定为不合规的具体原因；在 required_changes 中给出可执行的修改建议（如果 decision != accepted）。
5. 生成 audit_summary：简要说明审查依据，不得包含隐藏思维链本身，只能是可审计摘要。
6. 只输出规定的 JSON 结构（见下方【输出格式】），不要输出任何额外解释性文字。

【输出格式】
严格按照如下 JSON 结构输出，不要添加多余字段：
{
  "review_id": "rev_001",
  "draft_id": "draft_0001",
  "decision": "accepted",
  "issues": [],
  "required_changes": [],
  "policy_checks": {
    "schema_valid": true,
    "source_refs_valid": true,
    "privacy_valid": true,
    "state_valid": true,
    "domain_scope_valid": true,
    "no_hidden_chain_of_thought": true
  },
  "accepted_draft_hash": "sha256_of_draft_or_null",
  "audit_summary": "审查依据摘要，不含隐藏思维链"
}
```

#### 二、output payload schema（policy checks payload 结构定义）

对应完整 `ReviewResult` schema（`contraction.md` 第 138-159 行）：

| 字段 | 类型 | 必需 | 约束 |
| --- | --- | --- | --- |
| `schema_version` | string | 是 | 固定为 `review_result.v1` |
| `review_id` | string | 是 | 审查 ID，会话内唯一 |
| `draft_id` | string | 是 | 被审查草稿 ID |
| `task_id` | string | 是 | Runtime 分配的任务 ID |
| `session_id` | string | 是 | 当前会话 ID |
| `reviewer_agent_id` | string | 是 | 固定为 `ReviewerAgent` |
| `decision` | enum | 是 | `accepted` \| `retryable_error` \| `blocking_error` |
| `issues` | array[string] | 是 | `decision != accepted` 时长度 >= 1 |
| `required_changes` | array[string] | 是 | `decision != accepted` 时建议长度 >= 1 |
| `policy_checks.schema_valid` | boolean | 是 | — |
| `policy_checks.source_refs_valid` | boolean | 是 | — |
| `policy_checks.privacy_valid` | boolean | 是 | — |
| `policy_checks.state_valid` | boolean | 是 | 出现禁用字段时必须为 `false` |
| `policy_checks.domain_scope_valid` | boolean | 是 | — |
| `policy_checks.no_hidden_chain_of_thought` | boolean | 是 | — |
| `accepted_draft_hash` | string or null | 是 | `decision=accepted` 时非 null，否则为 null |
| `audit_summary` | string | 是 | 非空，不含隐藏思维链 |
| `created_at` | datetime | 是 | ISO 8601 时间戳 |

JSON Schema（简化 draft）：

```json
{
  "type": "object",
  "required": ["schema_version", "review_id", "draft_id", "task_id", "session_id", "reviewer_agent_id", "decision", "issues", "required_changes", "policy_checks", "accepted_draft_hash", "audit_summary", "created_at"],
  "properties": {
    "schema_version": { "type": "string", "enum": ["review_result.v1"] },
    "review_id": { "type": "string", "minLength": 1 },
    "draft_id": { "type": "string", "minLength": 1 },
    "task_id": { "type": "string", "minLength": 1 },
    "session_id": { "type": "string", "minLength": 1 },
    "reviewer_agent_id": { "type": "string", "enum": ["ReviewerAgent"] },
    "decision": { "type": "string", "enum": ["accepted", "retryable_error", "blocking_error"] },
    "issues": { "type": "array", "items": { "type": "string" } },
    "required_changes": { "type": "array", "items": { "type": "string" } },
    "policy_checks": {
      "type": "object",
      "required": ["schema_valid", "source_refs_valid", "privacy_valid", "state_valid", "domain_scope_valid", "no_hidden_chain_of_thought"],
      "properties": {
        "schema_valid": { "type": "boolean" },
        "source_refs_valid": { "type": "boolean" },
        "privacy_valid": { "type": "boolean" },
        "state_valid": { "type": "boolean" },
        "domain_scope_valid": { "type": "boolean" },
        "no_hidden_chain_of_thought": { "type": "boolean" }
      }
    },
    "accepted_draft_hash": { "type": ["string", "null"] },
    "audit_summary": { "type": "string", "minLength": 1 },
    "created_at": { "type": "string", "format": "date-time" }
  }
}
```

#### 三、示例 fixture

**成功样例**（审查 `feedback` 草稿，判定为 `accepted`）：

```json
{
  "schema_version": "review_result.v1",
  "review_id": "rev_0001",
  "draft_id": "draft_fb_0001",
  "task_id": "task_0020",
  "session_id": "sess_0001",
  "reviewer_agent_id": "ReviewerAgent",
  "decision": "accepted",
  "issues": [],
  "required_changes": [],
  "policy_checks": {
    "schema_valid": true,
    "source_refs_valid": true,
    "privacy_valid": true,
    "state_valid": true,
    "domain_scope_valid": true,
    "no_hidden_chain_of_thought": true
  },
  "accepted_draft_hash": "sha256_9f8a...",
  "audit_summary": "五维评分均引用回答原文，未见隐藏推理，未见岗位范围外维度，结构与 backend_feedback_v1 output_schema 一致",
  "created_at": "2026-07-02T00:01:00Z"
}
```

**失败样例**（审查 `story_card` 草稿，判定为 `blocking_error`：未标记 `unreviewed`）：

```json
{
  "schema_version": "review_result.v1",
  "review_id": "rev_0002",
  "draft_id": "draft_sc_0005",
  "task_id": "task_0031",
  "session_id": "sess_0004",
  "reviewer_agent_id": "ReviewerAgent",
  "decision": "blocking_error",
  "issues": [
    "story_card 草稿未标记 unreviewed=true，违反 story_card 阻塞条件“未标记 unreviewed”"
  ],
  "required_changes": [
    "在草稿 content 中显式加入 unreviewed: true，且不得由 Agent 自行改为 false（该字段只能由用户确认后经 story_card_confirmed 事件变更）"
  ],
  "policy_checks": {
    "schema_valid": true,
    "source_refs_valid": true,
    "privacy_valid": true,
    "state_valid": true,
    "domain_scope_valid": true,
    "no_hidden_chain_of_thought": true
  },
  "accepted_draft_hash": null,
  "audit_summary": "story_card 草稿缺少 unreviewed 标记，触发 story_card 专属阻塞条件，其余五项 policy_checks 均为 true",
  "created_at": "2026-07-02T00:05:00Z"
}
```

违反原因：该 `story_card` 草稿缺少 `unreviewed=true` 标记，直接触发 6-2 与 `control-resolution-plan.md` 第 130 行、`contraction.md` 第 532 行中 `story_card` 专属阻塞条件"未标记 `unreviewed`"，也违反 FR-28 验收标准"自动生成的故事卡片必须标记为 unreviewed"（`prd-rewritten-v2.1.md` 第 411 行）与 `StoryAgent` 输出边界"默认 `unreviewed`"（`final-architecture-v1.md` 第 114 行）。即便六项通用 `policy_checks` 均为 `true`，专属阻塞条件命中仍应使最终 `decision=blocking_error`，这体现了本 Skill prompt 中"专属阻塞条件优先于通用 policy_checks 综合判定"的设计要求（对应 AC 5 的综合判定逻辑）。

**本 Story 完成后，`3-5-reviewer-agent-fake-harness` 在切换为真实模型调用时必须使用本 Story 定义的 prompt template 和 policy checks payload schema；`3-8-real-model-harness-integration` 的四个核心 Skill 前置条件之一由本 Story 满足。**

### Project Structure Notes（项目结构说明）

- 本 Story 的产出物全部是数据/文档文件，不新增可执行代码模块。`review_contract_v1` 的 `SkillContract` 实例的 `allowed_agents` 必须严格限定为 `[ReviewerAgent]`，避免其他 Agent 误用本 Skill。
- 本 Story 与 `6-2-reviewer-requirement-fixtures` 共享同一套阻塞条件语义来源（`control-resolution-plan.md` §5.4），但产出物层次不同：6-2 是结构声明和测试 fixture 框架（供 `SkillContractEnforcer`/单测使用），本 Story 是驱动真实模型执行审查推理的 prompt 文本（供 `3-8` 真实模型调用使用）。集成时若发现两者阻塞条件措辞不一致，应以 `control-resolution-plan.md`/`contraction.md` 原文为唯一权威来源进行修正。

### References（来源引用）

- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md#3.2 Agent Architecture, 115行（`ReviewerAgent` 输出 `accepted / retryable_error / blocking_error`，边界"不提交事件，不写状态"）；#3.6 Skill System Placement, 176-198行（第 198 行 `review_contract_v1` → `ReviewerAgent` → POLICY_LAYER 校验协议）；#5. 最终不变量, 257行 FA-INV-07]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#1.2 Agent Interface, 116行（`ReviewerAgent` 允许输出 `ReviewResult`，禁止"提交事件、写状态、调用写工具"）；#3.1 CLI -> Runtime -> Agent -> Reviewer -> Commit 主流程, 540-554行（第 551 行：accepted review 后 Runtime 二次 StateGuard 校验才提交 DomainEvent）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/control-resolution-plan.md#5.4 Reviewer Requirement, 121-131行（六类 output_type 阻塞条件表）；#6 Runtime Commit Pipeline, 133-146行（Step 6-7：ReviewerAgent 产出 ReviewResult 后，Runtime 二次 StateGuard 校验才提交 DomainEvent）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#1.5 ReviewResult schema, 138-159行（决策枚举、policy_checks 六项、decision 行为表）；#2.6 ReviewContext definition, 413-424行（禁用输入：不接收隐藏思维链）；#4.3 reviewer requirement, 524-533行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/prd-rewritten-v2.1.md#FR-28, 406-416行（第 411 行故事卡片必须标记 unreviewed）；#NFR-3, 439-441行（禁止保存隐藏推理）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md#SKILL CONTENT READINESS, 546-576行（明确 `review_contract_v1` 是 4 个必须在 `3-8-real-model-harness-integration` 之前完成的核心 Skill 之一）]

## Dev Agent Record（开发代理记录）

### Context Reference

- Story 全文、`sprint-status.yaml` 全文、预检报告 `6-6-skill-content-review-contract-v1-preflight-20260708-1546.md` 全文、`phase-issue-ledger.md` 全文已读取。
- 前置 Story `6-1-skill-loader-and-enforcement`、`6-2-reviewer-requirement-fixtures` 已再次核对为 `done`，且 `SkillLoader`/`SkillContractEnforcer`/`ReviewerRequirement` 相关产物与测试文件存在。
- 允许修改范围：`superinterviewer/skills/fixtures/skill_content/review_contract_v1/*`、`tests/test_skill_content_review_contract.py`、本 Story 允许记录区域、`sprint-status.yaml` 中本 Story 状态。

### Agent Model Used

- GPT-5 Codex

### Debug Log

- Conditional Preflight Triage：`Verdict=CONDITIONAL_GO`；P0=无；P1=`PF-6-6-P1-1`（引用归属错误）分类 `IN_SCOPE_FOR_DEV`；P2=`PHASE-ISSUE-013` 分类 `IN_SCOPE_FOR_DEV`；`PHASE-ISSUE-001` 分类 `DEFERRED_NON_BLOCKING` 至 done registration；阻塞类为空。
- Preflight Closure Task：已将 `mvp_execution_design.md` Runtime Commit Pipeline Step 6-7 误引修正为 `control-resolution-plan.md` 第 133-146 行，并保留 `mvp_execution_design.md` 第 551 行作为二次 StateGuard 辅助出处。
- Red：新增 `tests/test_skill_content_review_contract.py` 后，聚焦测试因 `review_contract_v1` 目标目录文件缺失失败，符合预期。
- Green：新增 prompt template、ReviewResult output schema、成功/失败 fixture、完整 `SkillContract` 实例，聚焦测试通过。
- PHASE-ISSUE-013 Handling：已交付非 `PLACEHOLDER_ONLY` 的 `review_contract_v1` 内容，并用测试证明六类阻塞条件、ReviewerAgent allowlist、禁用控制字段和失败路径可验证。

### Completion Notes

- 已交付 `review_contract_v1` 中文 prompt template，覆盖 `question`、`feedback`、`conflict`、`next_actions`、`report`、`story_card` 六类 output_type 的阻塞条件，并声明 `tool_result` 为后续条件扩展范围。
- 已交付 ReviewResult payload schema 与三个 fixture：`feedback accepted`、`story_card missing unreviewed blocking_error`、`report unresolved conflict blocking_error`。
- 已交付 `contract.json`，`allowed_agents=[ReviewerAgent]`，并与 6-2 reviewer requirement fixture 逐字段对齐。
- Story 与 sprint 状态已推进到 `review`；未修改 ledger，建议台账状态变更见最终输出。
- 状态登记：复审 `PASS` / `Done Eligibility: YES` / `Allowed Status Transition: review -> done` 已确认；代码提交 `7f6a0af6eba7a6cc583fa932007e8bd350b0071a`；Story、sprint-status、story-index 已同步为 `done`；`PHASE-ISSUE-013` 已关闭为 `RESOLVED`，`PHASE-ISSUE-001` 仅登记本 Story 证据标准并保持 `OPEN`；未解锁 `3-8-real-model-harness-integration`。

### File List

- `_bmad-output/implementation-artifacts/stories/6-6-skill-content-review-contract-v1.md`
- `_bmad-output/implementation-artifacts/sprint-status.yaml`
- `superinterviewer/skills/fixtures/skill_content/review_contract_v1/prompt_template.md`
- `superinterviewer/skills/fixtures/skill_content/review_contract_v1/output_schema.json`
- `superinterviewer/skills/fixtures/skill_content/review_contract_v1/success_example_feedback_accepted.json`
- `superinterviewer/skills/fixtures/skill_content/review_contract_v1/failure_example_story_card_unreviewed_missing.json`
- `superinterviewer/skills/fixtures/skill_content/review_contract_v1/failure_example_report_unresolved_conflict.json`
- `superinterviewer/skills/fixtures/skill_content/review_contract_v1/contract.json`
- `tests/test_skill_content_review_contract.py`

### Change Log

- 2026-07-08：实现 `review_contract_v1` Skill 内容，补测试与 fixture，修正预检引用缺陷，推进 Story 到 `review`。
- 2026-07-08：基于复审 PASS 与代码提交 `7f6a0af6eba7a6cc583fa932007e8bd350b0071a` 完成 `review -> done` 状态登记。
