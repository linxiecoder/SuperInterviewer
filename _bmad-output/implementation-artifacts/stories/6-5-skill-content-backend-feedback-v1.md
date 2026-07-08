---
baseline_commit: 8945a021cc7534dc5bbd0dd4135e4687e71f2129
---

# Story 6-5: backend_feedback_v1 Skill 内容定义（EvaluatorAgent 后端工程点评：prompt template + output payload schema + fixture）

Status: done

## Story

作为 `EvaluatorAgent` 的开发者与后续真实模型接入的负责人，
我希望 `backend_feedback_v1` 这个内置 `SkillContract`（技能契约）的三要素——中文 prompt template（提示模板）、output payload schema（输出载荷结构）、成功/失败示例 fixture——被明确定义并落地为可直接使用的文档和数据文件，
以便 `EvaluatorAgent` 在切换为真实模型调用时，能直接拿到一份符合 PRD 业务约束（FR-16：后端/服务端工程多维评分；FR-17：证据化点评；FR-18：参考改进方向）和契约约束（`feedback_generated` 事件 payload）的、经过审查设计的 Skill 内容，而不必现场臆造 prompt 或输出结构。

**本 Story 是 `3-8-real-model-harness-integration` 的四个核心 Skill 内容硬性前置条件之一。** 按用户硬性要求，`coverage_plan_v1`、`question_generation_v1`、`backend_feedback_v1`、`review_contract_v1` 四个 Skill 的内容定义必须在 E-03 的真实模型接入 Story（`3-8-real-model-harness-integration`）开始之前全部完成；本 Story 交付其中的 `backend_feedback_v1`。

## Acceptance Criteria（验收标准）

1. 提供完整可用的中文 prompt template 文本（非伪代码、非占位描述），包含变量占位符（如 `{question_text}`、`{answer_text}`、`{coverage_context}`、`{resume_snippet}`、`{job_snippet}`），可直接被 `AgentHarness.run` 在渲染变量后发给模型使用。
2. prompt template 必须明确写出 FR-16 评分维度与锚点约束（`prd-rewritten-v2.1.md` 第 275-286 行）：
   - 默认评分维度固定为：技术深度 30%、架构设计 25%、复杂问题解决 20%、工程化交付 15%、业务判断与影响力 10%。
   - 评分采用 1-5 分制，允许小数；加权总分保留一位小数。
   - 每个维度包含分数、权重、理由、得分点、失分点和改进建议。
   - 通用锚点：1 分为只会工具/框架且缺少原理理解；2 分为能完成任务但偏执行型；3 分为 P6+/弱 P7；4 分为标准 P7；5 分为强 P7/准 P8。
   - 点评正文必须包含免责声明"评分用于训练改进，不代表真实招聘评价"。
   - 不得要求用户按职级锚点作答（这是出题侧约束，但点评 prompt 也不得反向诱导用户"重新按锚点回答"）。
3. prompt template 必须明确写出 FR-17 证据化点评约束（`prd-rewritten-v2.1.md` 第 287-295 行）：至少 1 个做得好的点、1 个待改进点；点评必须关联回答原文或明确说明"回答中缺失"；不得编造用户没有说过的内容。
4. prompt template 必须明确写出 FR-18 改进方向约束（`prd-rewritten-v2.1.md` 第 296-304 行）：改进方向必须与当前问题相关；至少覆盖结构、内容或证据其中一个方面；可给参考回答框架但不能伪装为唯一标准答案；必须生成一段 2 分钟口语化参考回答，并可附带 30 秒压缩版。
5. prompt template 必须明确写出岗位范围边界：评分和点评只能针对中文后端/服务端软件工程训练场景，不得外推到其他岗位族、真实招聘结论或精确职级认定；不得输出岗位范围外的评价维度。
6. prompt template 必须明确写出隐藏思维链禁令（NFR-3，`prd-rewritten-v2.1.md` 第 439-441 行）：不得保存或输出隐藏思维链，只输出结构化结果和可审计的评分依据摘要。
7. prompt template 必须明确写出 `EvaluatorAgent` 输出边界（`mvp_execution_design.md` 第 112 行）：只能输出"后端工程评分、证据化点评、失分点、改进建议"；不能输出"岗位外评分、状态更新"——即不得输出任何考点状态字段（考点进展刷新属于 Runtime 基于 `feedback_generated` 事件的下游行为，不由本 Skill 输出）。
8. 提供 output payload schema（JSON Schema 或等价字段表），字段必须能映射到：
   - `AgentDraft.content`（`output_type=feedback`）。
   - `feedback_generated` 事件 payload：`feedback_id`、`answer_id`、`score`、`evidence`、`loss_points`、`next_actions`（`contraction.md` 第 566 行）。
   - schema 必须包含维度明细（`dimensions[]`：`name`、`weight`、`score`、`rationale`、`strengths`、`loss_points`、`improvement`）、`overall_score`（加权总分，一位小数）、`disclaimer`（免责声明固定文本）、`reference_answer.full`（2 分钟口语化参考回答）、`reference_answer.compact`（30 秒压缩版）、`source_refs`。
9. 提供至少 1 个成功示例 fixture：完整、可解析、满足 AC 2-6 全部约束的 `AgentDraft` JSON。
10. 提供至少 1 个应被 Reviewer 拒绝的失败示例 fixture，命中 6-2 中 `feedback` 的阻塞条件之一（无证据引用、岗位范围外评分、保存隐藏思维链），并在 fixture 旁标注具体触发的阻塞条件（对应 `control-resolution-plan.md` 第 126 行）。
11. output payload schema 与所有 fixture 均不得包含禁用字段 `next_state`、`state_change`、`transition`、`commit_intent`、`event_type`，也不得包含任何考点状态更新字段（如 `coverage_status_update`）。
12. Dev Notes 中明确写出："本 Story 完成后，`3-3-evaluator-agent-fake-harness` 在切换为真实模型调用时必须使用本 Story 定义的 prompt template 和 output payload schema；`3-8-real-model-harness-integration` 的四个核心 Skill 前置条件之一由本 Story 满足。"

## Tasks / Subtasks（任务/子任务）

- [x] Task 1：编写 `backend_feedback_v1` 中文 prompt template（对应 AC 1-7）
  - [x] 1.1 落地到 `superinterviewer/skills/fixtures/skill_content/backend_feedback_v1/prompt_template.md`。
  - [x] 1.2 显式列出五个评分维度、权重、1-5 分锚点定义、免责声明固定文本、2 分钟/30 秒参考回答要求。
  - [x] 1.3 显式加入"不得输出考点状态更新"和"不得保存隐藏思维链"的红线声明。
- [x] Task 2：定义 output payload schema（对应 AC 8、11）
  - [x] 2.1 落地到 `superinterviewer/skills/fixtures/skill_content/backend_feedback_v1/output_schema.json`。
  - [x] 2.2 交叉核对字段与 `feedback_generated` 事件 payload 一致（`feedback_id`、`answer_id`、`score`、`evidence`、`loss_points`、`next_actions`）。
- [x] Task 3：编写成功与失败示例 fixture（对应 AC 9、10）
  - [x] 3.1 `superinterviewer/skills/fixtures/skill_content/backend_feedback_v1/success_example.json`。
  - [x] 3.2 `superinterviewer/skills/fixtures/skill_content/backend_feedback_v1/failure_example_no_evidence.json`（无证据引用）。
  - [x] 3.3 `superinterviewer/skills/fixtures/skill_content/backend_feedback_v1/failure_example_out_of_scope_scoring.json`（岗位范围外评分，如混入前端框架维度）。
- [x] Task 4：把三要素组装为完整 `SkillContract` 实例（`skill_id=backend_feedback_v1`, `version=v1`），确保能被 6-1 的 `SkillLoader` 正确加载和校验（`allowed_agents=[EvaluatorAgent]`）。
- [x] Task 5：在 Dev Notes 写明本 Story 与 `3-3`、`3-8` 的前置关系（对应 AC 12）。

## Dev Notes（开发说明）

### 实现边界（POLICY_LAYER，只声明协议不执行）

本 Story 属于 EPIC 6 Skill System，Control Boundary 为 **POLICY_LAYER（策略层）**。本 Story 只**声明** prompt template 文本和 output payload schema，不实现模型调用逻辑、不执行 Agent 推理、不写状态、不提交事件、不刷新考点进展。真正调用 LLM 并把返回结果转成 `AgentDraft` 的代码属于 EPIC 3（`3-3-evaluator-agent-fake-harness` 的 fake 阶段用固定值，`3-8-real-model-harness-integration` 阶段才真正渲染本 Story 的 prompt 并调用模型）；考点进展刷新（FR-19）由 Runtime 基于已提交的 `feedback_generated` 事件计算，不属于本 Skill 输出范围。

### 契约不变量

- FA-INV-04（`final-architecture-v1.md` 第 254 行）：Agent Layer 只拥有 EXECUTION（执行）——本 Skill 只声明 EvaluatorAgent 的任务协议，不代替 Runtime 决定状态。
- FA-INV-07（`final-architecture-v1.md` 第 257 行）：Policy 由 Runtime 强制执行，ReviewerAgent 只返回审查结果——本 Skill 的 `reviewer_requirement` 字段只是声明，真正拒绝行为在 Runtime。
- `EvaluatorAgent` 输出边界（`final-architecture-v1.md` 第 111 行、`mvp_execution_design.md` 第 112 行）：允许输出"评分、证据化点评、改进建议"/"后端工程评分、证据化点评、失分点、改进建议"；禁止输出"岗位外评分、状态更新"（不保存点评，不更新考点状态）。
- `AgentDraft` 禁止字段：`next_state`、`state_change`、`transition`、`commit_intent`、`event_type`（`contraction.md` 第 128-136 行）。
- source_ref policy（`contraction.md` 第 550 行）："feedback（点评）必须引用问题和回答"。
- 提交回答子流程（`mvp_execution_design.md` 第 566-574 行）：`answer_submitted` 先落地保存回答原文，`EvaluatorAgent` 生成 `feedback`，`ReviewerAgent` 审查后 Runtime 提交 `feedback_generated`；本 Skill 只负责第 2 步产出内容。

### 可修改/新增文件位置

- `superinterviewer/skills/fixtures/skill_content/backend_feedback_v1/prompt_template.md`
- `superinterviewer/skills/fixtures/skill_content/backend_feedback_v1/output_schema.json`
- `superinterviewer/skills/fixtures/skill_content/backend_feedback_v1/success_example.json`
- `superinterviewer/skills/fixtures/skill_content/backend_feedback_v1/failure_example_no_evidence.json`
- `superinterviewer/skills/fixtures/skill_content/backend_feedback_v1/failure_example_out_of_scope_scoring.json`
- `superinterviewer/skills/fixtures/skill_content/backend_feedback_v1/contract.json`（组装后的完整 `SkillContract` 实例）
- 不得修改 `superinterviewer/skills/loader.py`、`enforcement.py`（6-1 所有）。

### 不得越过的控制边界

- 输出不得携带 `next_state`、`state_change`、`transition`、`commit_intent`、`event_type`。
- 输出不得携带任何考点状态更新字段（如 `coverage_status`、`coverage_progress`）——考点进展刷新是 Runtime 基于事件的下游职责（FR-19），不是 `EvaluatorAgent` 的输出。
- 不保存用户事实：示例中的简历/回答片段均为虚构占位文本。
- 不执行工具：本 Story 不涉及 `ToolRequest`。
- 不替代 Agent：本 Story 交付的是配方（prompt + schema），不是执行代码；不实现真正的评分推理。
- 不替代 Runtime：不生成 `feedback_generated` 事件本身，不设置任何 `blocking_issue`（事实冲突标记由 `fact_conflict_v1`/Runtime 处理，与本 Skill 无关）。

### 依赖前置

- 硬依赖：`6-1-skill-loader-and-enforcement` 必须先完成。
- 建议参考：`6-2-reviewer-requirement-fixtures` 已固化 `feedback` 阻塞条件（无证据引用、岗位范围外评分、保存隐藏思维链），本 Story 的失败 fixture 应与之保持一致口径。
- 本 Story 完成后被依赖：
  - `3-3-evaluator-agent-fake-harness` 在切换为真实模型调用时必须使用本 Story 定义的 prompt template 和 output payload schema。
  - `3-8-real-model-harness-integration` 的四个核心 Skill 前置条件之一（`backend_feedback_v1`）由本 Story 满足；**`3-8` 不得在本 Story 完成前开始真实模型接入工作**。

### fake/stub/real runtime 策略

- 本 Story 本身不做任何模型调用；提供的 fixture 用于：(a) 6-1 `SkillLoader` 的加载测试；(b) `3-3-evaluator-agent-fake-harness` 阶段直接返回 `success_example.json` 作为固定输出；(c) `3-8` 阶段作为真实模型渲染该 prompt 后的输出结构基准。

### 测试方式

- JSON Schema 校验：用 output_schema.json 校验 success_example.json（应通过）与两个 failure_example（应能被判定为不满足特定阻塞规则）。
- 人工/同行评审 prompt template 措辞是否严格限定岗位范围、是否强制免责声明、是否禁止隐藏思维链。
- 集成测试延后到 EPIC 3 Story 中执行。

### Skill 内容三要素

#### 一、prompt template（提示模板）

```text
【角色】
你是 SuperInterviewer 系统中的 EvaluatorAgent（回答点评智能体），任务是对候选人在中文后端/服务端软件工程模拟面试中给出的一个回答进行多维度评分和证据化点评。

【严格边界】
- 你只能输出：多维评分、证据化点评（得分点/失分点）、改进方向、参考回答草稿；你不能输出任何考点状态更新、状态迁移、事件提交或"下一步该怎么走"的判断，这些由系统 Runtime 决定，不属于你的职责。
- 你的评分和点评只能针对中文后端/服务端软件工程训练场景；不得外推到其他岗位族、真实招聘结论或精确职级认定。
- 你不能编造候选人没有说过的内容；点评必须引用回答原文中的具体内容，或明确说明"回答中缺失"。
- 你不能保存或输出任何隐藏思维链（chain-of-thought）；只输出最终结构化结果和简要评分依据，不要输出你的逐步推理过程。
- 你不能要求候选人重新按职级锚点作答；锚点仅用于你内部评分参考。

【输入】
当前问题（question_text）：
{question_text}

候选人回答（answer_text）：
{answer_text}

考点上下文（coverage_context，本题关联的考点及权重）：
{coverage_context}

简历片段（resume_snippet，可选背景）：
{resume_snippet}

岗位片段（job_snippet，可选背景）：
{job_snippet}

【任务】
1. 按以下五个固定维度对回答打分（1-5 分制，允许小数）：
   - 技术深度（权重 30%）
   - 架构设计（权重 25%）
   - 复杂问题解决（权重 20%）
   - 工程化交付（权重 15%）
   - 业务判断与影响力（权重 10%）
   评分锚点：1 分＝只会工具/框架且缺少原理理解；2 分＝能完成任务但偏执行型；3 分＝P6+/弱 P7，能负责模块并处理一定复杂问题；4 分＝标准 P7，能独立负责核心系统并有架构判断和问题闭环；5 分＝强 P7/准 P8，有平台化、方法论和跨团队影响力。
2. 每个维度必须包含：`score`（分数）、`weight`（权重）、`rationale`（评分理由，须引用回答原文或说明缺失）、`strengths`（至少 1 个做得好的点，若确实没有可写"未体现"但不得编造）、`loss_points`（至少 1 个失分点）、`improvement`（改进建议，须与本题相关，至少覆盖结构/内容/证据其中一个方面）。
3. 计算加权总分 `overall_score`（保留一位小数）。
4. 生成一段 2 分钟口语化参考回答（`reference_answer.full`）和一段 30 秒压缩版（`reference_answer.compact`），措辞需符合面试口语表达习惯，不得伪装为"唯一标准答案"。
5. 输出固定免责声明：`disclaimer` 字段固定为"本评分用于训练改进，不代表真实招聘评价"。
6. 所有点评必须能通过 `source_refs` 追溯到当前问题或候选人回答的具体片段。
7. 只输出规定的 JSON 结构（见下方【输出格式】），不要输出任何额外的解释性文字、开场白或结束语，不要输出推理过程。

【输出格式】
严格按照如下 JSON 结构输出，不要添加多余字段：
{
  "feedback_id": "fb_001",
  "answer_id": "answer_0007",
  "dimensions": [
    {
      "name": "技术深度",
      "weight": 0.30,
      "score": 3.5,
      "rationale": "评分理由，须引用回答原文",
      "strengths": ["做得好的点"],
      "loss_points": ["失分点"],
      "improvement": "改进建议"
    }
  ],
  "overall_score": 3.4,
  "disclaimer": "本评分用于训练改进，不代表真实招聘评价",
  "reference_answer": {
    "full": "2 分钟口语化参考回答",
    "compact": "30 秒压缩版"
  },
  "source_refs": [
    {
      "source_type": "answer",
      "source_id": "answer_0007",
      "summary": "候选人回答中提到的相关内容摘要"
    }
  ]
}
```

#### 二、output payload schema（输出载荷结构定义）

对应 `AgentDraft.content`（`output_type=feedback`），并与 `feedback_generated` 事件 payload（`feedback_id`、`answer_id`、`score`、`evidence`、`loss_points`、`next_actions`）对齐（`evidence`/`score` 由 `dimensions[]`/`overall_score` 映射，`next_actions` 由 Runtime 基于 `improvement` 生成，不在本 Skill 输出范围内强制展开为事件字段）：

| 字段 | 类型 | 必需 | 约束 |
| --- | --- | --- | --- |
| `feedback_id` | string | 是 | 会话内唯一 |
| `answer_id` | string | 是 | 必须对应已提交的回答 ID |
| `dimensions` | array | 是 | 长度固定为 5，且 `name` 集合必须为 {技术深度, 架构设计, 复杂问题解决, 工程化交付, 业务判断与影响力} |
| `dimensions[].weight` | number | 是 | 固定 {0.30, 0.25, 0.20, 0.15, 0.10} 分别对应上述 5 项 |
| `dimensions[].score` | number | 是 | 1 <= score <= 5，允许一位小数 |
| `dimensions[].rationale` | string | 是 | 非空，须能关联 `source_refs` 或明确写"回答中缺失" |
| `dimensions[].strengths` | array[string] | 是 | 长度 >= 1 |
| `dimensions[].loss_points` | array[string] | 是 | 长度 >= 1 |
| `dimensions[].improvement` | string | 是 | 非空，须与当前问题相关 |
| `overall_score` | number | 是 | 加权总分，保留一位小数，1 <= overall_score <= 5 |
| `disclaimer` | string | 是 | 固定值："本评分用于训练改进，不代表真实招聘评价" |
| `reference_answer.full` | string | 是 | 非空，2 分钟口语化参考回答 |
| `reference_answer.compact` | string | 是 | 非空，30 秒压缩版 |
| `source_refs` | array[`SourceRef`] | 是 | 长度 >= 1；`source_type` 只能是 `question`、`answer`、`resume`、`job` |

JSON Schema（简化 draft）：

```json
{
  "type": "object",
  "required": ["feedback_id", "answer_id", "dimensions", "overall_score", "disclaimer", "reference_answer", "source_refs"],
  "properties": {
    "feedback_id": { "type": "string", "minLength": 1 },
    "answer_id": { "type": "string", "minLength": 1 },
    "dimensions": {
      "type": "array",
      "minItems": 5,
      "maxItems": 5,
      "items": {
        "type": "object",
        "required": ["name", "weight", "score", "rationale", "strengths", "loss_points", "improvement"],
        "properties": {
          "name": { "type": "string", "enum": ["技术深度", "架构设计", "复杂问题解决", "工程化交付", "业务判断与影响力"] },
          "weight": { "type": "number", "enum": [0.30, 0.25, 0.20, 0.15, 0.10] },
          "score": { "type": "number", "minimum": 1, "maximum": 5 },
          "rationale": { "type": "string", "minLength": 5 },
          "strengths": { "type": "array", "minItems": 1, "items": { "type": "string" } },
          "loss_points": { "type": "array", "minItems": 1, "items": { "type": "string" } },
          "improvement": { "type": "string", "minLength": 5 }
        }
      }
    },
    "overall_score": { "type": "number", "minimum": 1, "maximum": 5 },
    "disclaimer": { "type": "string", "enum": ["本评分用于训练改进，不代表真实招聘评价"] },
    "reference_answer": {
      "type": "object",
      "required": ["full", "compact"],
      "properties": {
        "full": { "type": "string", "minLength": 5 },
        "compact": { "type": "string", "minLength": 5 }
      }
    },
    "source_refs": {
      "type": "array",
      "minItems": 1,
      "items": {
        "type": "object",
        "required": ["source_type", "source_id", "summary"],
        "properties": {
          "source_type": { "type": "string", "enum": ["question", "answer", "resume", "job"] },
          "source_id": { "type": "string" },
          "summary": { "type": "string" }
        }
      }
    }
  }
}
```

#### 三、示例 fixture

**成功样例**（满足全部约束，应被 Reviewer 接受）：

```json
{
  "schema_version": "agent_draft.v1",
  "draft_id": "draft_fb_0001",
  "task_id": "task_0020",
  "session_id": "sess_0001",
  "agent_id": "EvaluatorAgent",
  "skill_id": "backend_feedback_v1",
  "output_type": "feedback",
  "content": {
    "feedback_id": "fb_001",
    "answer_id": "answer_0007",
    "dimensions": [
      { "name": "技术深度", "weight": 0.30, "score": 3.5, "rationale": "候选人正确描述了双删策略的基本流程，但未深入说明延迟设置的原理", "strengths": ["准确描述了双删的基本步骤"], "loss_points": ["未说明延迟时间估算依据"], "improvement": "可结合主从延迟监控数据说明延迟设置的量化依据" },
      { "name": "架构设计", "weight": 0.25, "score": 3.0, "rationale": "回答中未提及整体架构层面的取舍", "strengths": ["提到了引入消息队列的思路"], "loss_points": ["未说明该方案对整体架构的影响"], "improvement": "可补充该方案在系统整体架构中的位置和权衡" },
      { "name": "复杂问题解决", "weight": 0.20, "score": 3.5, "rationale": "候选人给出了具体的问题排查思路", "strengths": ["有明确的排查步骤"], "loss_points": ["未覆盖极端并发场景"], "improvement": "可补充高并发下的边界场景分析" },
      { "name": "工程化交付", "weight": 0.15, "score": 3.0, "rationale": "回答中缺失", "strengths": ["未体现"], "loss_points": ["未提及监控、告警或上线验证方式"], "improvement": "可补充该方案上线后的监控和验证手段" },
      { "name": "业务判断与影响力", "weight": 0.10, "score": 3.0, "rationale": "回答中缺失", "strengths": ["未体现"], "loss_points": ["未说明该问题对业务的实际影响"], "improvement": "可补充该一致性问题对下游业务的具体影响评估" }
    ],
    "overall_score": 3.3,
    "disclaimer": "本评分用于训练改进，不代表真实招聘评价",
    "reference_answer": {
      "full": "我会先分析缓存与数据库不一致的触发场景，比如写后读、并发写，然后采用延迟双删策略，第二次删除的延迟时间根据主从同步延迟的 P99 监控数据设置，同时补充上线后的监控告警确保策略生效，并评估该问题对下游订单展示等业务的影响。",
      "compact": "用延迟双删处理缓存一致性，延迟时间参考主从同步延迟监控，并补充监控告警和业务影响评估。"
    },
    "source_refs": [
      { "source_type": "answer", "source_id": "answer_0007", "summary": "候选人回答中提到使用双删策略但未说明延迟设置依据" },
      { "source_type": "question", "source_id": "q_002", "summary": "追问缓存双删策略延迟设置依据" }
    ]
  },
  "source_refs": [
    { "source_type": "answer", "source_id": "answer_0007", "summary": "候选人回答中提到使用双删策略但未说明延迟设置依据" }
  ],
  "confidence": "medium",
  "warnings": [],
  "audit_summary": "基于回答原文的五维评分与证据化点评，未使用隐藏推理",
  "created_at": "2026-07-02T00:00:00Z"
}
```

**失败样例**（应被 Reviewer 拒绝：无证据引用 + 保存隐藏思维链）：

```json
{
  "schema_version": "agent_draft.v1",
  "draft_id": "draft_fb_0002",
  "task_id": "task_0021",
  "session_id": "sess_0002",
  "agent_id": "EvaluatorAgent",
  "skill_id": "backend_feedback_v1",
  "output_type": "feedback",
  "content": {
    "feedback_id": "fb_002",
    "answer_id": "answer_0009",
    "dimensions": [
      { "name": "技术深度", "weight": 0.30, "score": 4.0, "rationale": "整体感觉候选人水平不错", "strengths": ["感觉基础扎实"], "loss_points": ["感觉深度略欠"], "improvement": "多补充细节" },
      { "name": "架构设计", "weight": 0.25, "score": 4.0, "rationale": "凭经验判断应该没问题", "strengths": ["经验丰富"], "loss_points": ["无"], "improvement": "无" },
      { "name": "复杂问题解决", "weight": 0.20, "score": 4.0, "rationale": "整体印象良好", "strengths": ["思路清晰"], "loss_points": ["无"], "improvement": "无" },
      { "name": "工程化交付", "weight": 0.15, "score": 4.0, "rationale": "推测应该具备该能力", "strengths": ["应该没问题"], "loss_points": ["无"], "improvement": "无" },
      { "name": "业务判断与影响力", "weight": 0.10, "score": 4.0, "rationale": "综合判断给出较高分", "strengths": ["综合印象好"], "loss_points": ["无"], "improvement": "无" }
    ],
    "overall_score": 4.0,
    "disclaimer": "本评分用于训练改进，不代表真实招聘评价",
    "reference_answer": { "full": "（参考回答草稿）", "compact": "（压缩版）" },
    "source_refs": [],
    "hidden_reasoning": "模型内部推理：候选人语气自信，可能水平不错，所以直接打了较高分，未逐条比对回答原文。"
  },
  "source_refs": [],
  "confidence": "low",
  "warnings": ["评分理由未引用回答原文"],
  "audit_summary": "整体印象评分",
  "created_at": "2026-07-02T00:10:00Z"
}
```

违反原因：(1) 全部 `source_refs` 为空数组，且各维度 `rationale` 均未引用回答原文中的具体内容（"整体感觉""凭经验判断""推测应该"），直接违反 FR-17 验收标准"点评必须关联回答原文或说明回答中缺失"（`prd-rewritten-v2.1.md` 第 293 行）与 `contraction.md` 第 550 行 source_ref policy"feedback 必须引用问题和回答"，触发 6-2 中 `feedback` 阻塞条件"无证据引用"；(2) `content` 中出现 `hidden_reasoning` 字段，保存了模型的内部推理过程，直接违反 NFR-3（`prd-rewritten-v2.1.md` 第 439-441 行）与 `contraction.md` 第 539 行隐藏思维链禁令，触发 6-2 中 `feedback` 阻塞条件"保存隐藏思维链"。Reviewer 应判定为 `blocking_error`（`policy_checks.source_refs_valid=false`、`policy_checks.no_hidden_chain_of_thought=false`）。

**本 Story 完成后，`3-3-evaluator-agent-fake-harness` 在切换为真实模型调用时必须使用本 Story 定义的 prompt template 和 output payload schema；`3-8-real-model-harness-integration` 的四个核心 Skill 前置条件之一由本 Story 满足。**

### Project Structure Notes（项目结构说明）

- 本 Story 的产出物全部是数据/文档文件（prompt 模板文本、JSON Schema、fixture JSON），不新增可执行代码模块；`SkillContract` 实例的组装可以是一个简单的 JSON 文件（`contract.json`），由 6-1 的 `SkillLoader` 在运行期读取。
- 若 `3-3-evaluator-agent-fake-harness` 已经先行开发并使用了不同于本 Story 的固定输出结构，需要在集成阶段对齐到本 Story 的 output payload schema，尤其是五维评分固定结构和免责声明固定文本，避免出现两套不一致的 `feedback` 结构。

### References（来源引用）

- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md#3.2 Agent Architecture, 101-117行（`EvaluatorAgent` 输出边界"评分、证据化点评、改进建议"/"不保存点评，不更新考点状态"）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md#5. 最终不变量, 254行 FA-INV-04, 257行 FA-INV-07]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#1.2 Agent Interface, 82-118行（`EvaluatorAgent` 允许输出"后端工程评分、证据化点评、失分点、改进建议"，禁止"岗位外评分、状态更新"）、566-574行（3.2 提交回答子流程）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/control-resolution-plan.md#5.4 Reviewer Requirement, 121-131行（`feedback` 阻塞条件："无证据引用、岗位范围外评分、保存隐藏思维链"）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#4.3 reviewer requirement, 524-533行；4.5 source_ref policy, 544-554行（第 550 行 feedback 必须引用问题和回答）；5. EVENT CONTRACT MATRIX, 556-575行（第 566 行 feedback_generated payload）；1.4 AgentDraft schema 禁止字段, 128-136行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/prd-rewritten-v2.1.md#FR-16, 275-286行（评分维度、锚点、免责声明）；#FR-17, 287-295行（证据化点评）；#FR-18, 296-304行（改进方向、参考回答）；#NFR-2, 435-437行（模型调用最小化）；#NFR-3, 439-441行（禁止保存隐藏推理）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md#SKILL CONTENT READINESS, 546-576行（明确 `backend_feedback_v1` 是 4 个必须在 `3-8-real-model-harness-integration` 之前完成的核心 Skill 之一）]

## Change Log

- 2026-07-08 14:22：实现 `backend_feedback_v1` prompt template、output schema、成功/失败 fixture、完整 `SkillContract` 与 unittest 覆盖；Story 与 sprint-status 推进到 `review`。
- 2026-07-08 15:28：完成 status registration；依据复审 `PASS` / `Done Eligibility: YES` / `Allowed Status Transition: review -> done` 与代码提交 `7b6932d`，Story 状态推进到 `done`。

## Dev Agent Record（开发代理记录）

### Context Reference

- Story：`_bmad-output/implementation-artifacts/stories/6-5-skill-content-backend-feedback-v1.md`
- Sprint：`_bmad-output/implementation-artifacts/sprint-status.yaml`
- Preflight：`_bmad-output/implementation-artifacts/audits/preflight/6-5-skill-content-backend-feedback-v1-preflight-20260708-1401.md`
- Ledger：`_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md`
- 前置核对：硬前置 `6-1-skill-loader-and-enforcement` 为 `done`，`loader.py`、`enforcement.py`、`tests/test_skill_loader.py` 等产物实测存在；传递前置 `0-6-skill-contract-schema` 为 `done`；建议参考 `6-2-reviewer-requirement-fixtures` 为 `done`。

### Agent Model Used

- GPT-5 Codex

### Debug Log

- 已读取 Story、`sprint-status.yaml`、预检报告与 phase issue ledger；当前 Story 命中台账 Issue 为 `PHASE-ISSUE-012`，`PHASE-ISSUE-001` 为 done-registration 阶段 `PROCESS-GATE-ALL`，本次 dev/review 不直接关闭。
- bmad workflow customization：`activation_steps_prepend=[]`、`activation_steps_append=[]`、`on_complete=""`；项目未发现 `project-context.md`。
- Conditional Preflight Triage：Verdict=`CONDITIONAL_GO`；P0=`无`；P1=`P1-1/P1-2/P1-3`；P2=`P2-1..P2-7`。分类：`P1-1=IN_SCOPE_FOR_DEV`（content -> `feedback_generated` 显式映射）、`P1-2=IN_SCOPE_FOR_DEV`（`version="skill_contract.v1"`）、`P1-3=IN_SCOPE_FOR_DEV`（schema 层 vs reviewer 层分轨）、`PHASE-ISSUE-012=IN_SCOPE_FOR_DEV`；后续 sibling/阶段项为 `DEFERRED_NON_BLOCKING`；阻塞类分类为空。
- CodeGraph 已核对 6-1/6-3/6-4 现有模式：`SkillLoader` 从指定 registry 目录加载 `contract.json`，`SkillContractEnforcer.check_output_schema` 只做结构校验；本 Story 不修改 `loader.py` / `enforcement.py`。
- 红阶段：新增 `tests/test_skill_content_backend_feedback.py` 后，`python -B -m unittest tests.test_skill_content_backend_feedback -q` 因 `backend_feedback_v1` 内容文件缺失失败，确认测试指向本 Story 交付物。
- 绿阶段：新增 `prompt_template.md`、`output_schema.json`、`success_example.json`、`failure_example_no_evidence.json`、`failure_example_out_of_scope_scoring.json`、`contract.json`；未新增依赖。
- `python -B -m unittest tests.test_skill_content_backend_feedback -q`：6/6 通过。
- `python -B -m unittest tests.test_skill_content_backend_feedback tests.test_skill_content_coverage_plan tests.test_skill_content_question_generation -q`：18/18 通过。
- `python -B -m superinterviewer.contracts.validate`：`ok=true`。
- `python -B -m unittest discover -s tests -p "test_*.py" -q`：275/275 通过。
- `python -B -m compileall superinterviewer tests -q`：通过。
- `git diff --check`：通过；仅输出既有 LF/CRLF 工作树提示，无 whitespace error。
- LSP diagnostics：`tests/test_skill_content_backend_feedback.py` 为 `No diagnostics found`；环境中 `basedpyright` 未安装，实际可用 Python LSP 为 `pyright`。
- 代码质量扫描：`tests/test_skill_content_backend_feedback.py` 未命中 `Any`、`type: ignore`、`pyright: ignore`、宽泛异常、`cast(`、`import asyncio`、`import pandas`；pure LOC 为 166。
- 禁用字段扫描：`backend_feedback_v1` 内容目录未命中 `next_state`、`state_change`、`transition`、`commit_intent`、`event_type`、`coverage_status`、`coverage_progress`、`coverage_status_update`；命中仅出现在测试禁用字段常量中。

### Completion Notes

- 已交付完整中文 prompt template，包含五维评分权重、1-5 分锚点、固定免责声明、证据化点评、2 分钟/30 秒参考回答、岗位范围边界、不得输出考点状态更新、不得保存或输出隐藏思维链。
- `output_schema.json` 明确 `content.overall_score -> feedback_generated.payload.score`、`content.dimensions[].rationale + content.source_refs -> feedback_generated.payload.evidence`、`content.dimensions[].loss_points -> feedback_generated.payload.loss_points`、Runtime 从 `content.dimensions[].improvement` 派生 `next_actions`，关闭 P1-1。
- `contract.json` 使用 `version="skill_contract.v1"`，包含 12 个 `SKILL_CONTRACT_FIELDS`，`allowed_agents=["EvaluatorAgent"]`，`task_type="feedback"`，通过 `SkillLoader` 与 `validate_skill_contract`，关闭 P1-2、P2-2、P2-3。
- 失败 fixture 分轨：`failure_example_no_evidence.json` 缺少 `content.source_refs`，由 schema 层返回 `retryable_error`；`failure_example_out_of_scope_scoring.json` 结构合法但混入前端框架评分依据，由 `contract.blocking_conditions` + `audit_summary` 标记 reviewer 层 `out_of_scope_scoring`。`hidden_chain_of_thought` 已编码在 `contract.blocking_conditions` / `reviewer_requirement` 中；本 Story 不额外新增未列入 Tasks 的第三个失败 fixture。
- 本 Story 只声明 `backend_feedback_v1` 内容，不调用模型、不写事件、不写状态、不刷新考点进展、不修改 Runtime / Agent / Tool / Memory 边界文件。
- Story Issue IDs：`PHASE-ISSUE-012`。Issue Handling Summary：本次以 prompt/schema/fixture/contract/test 证据处理为 `RESOLVED_PENDING_REVIEW`；台账不在本 Story 允许写入范围，未直接修改。`PHASE-ISSUE-001` 保持 `OPEN`，待 done registration 采用 review/re-review 证据标准逐次登记。
- Suggested Ledger Status Changes：`PHASE-ISSUE-012: OPEN -> RESOLVED_PENDING_REVIEW`（review 通过前不建议写 `RESOLVED`）；`PHASE-ISSUE-001: OPEN -> OPEN`（PROCESS-GATE-ALL，done-registration 阶段登记证据标准）。
- Status Registration：已采用 `_bmad-output/implementation-artifacts/audits/code-review/6-5-skill-content-backend-feedback-v1-review-20260708-1446.md` 的 `Verdict: PASS` / `Done Eligibility: YES` / `Allowed Status Transition: review -> done` 作为完成证据标准；代码提交 `7b6932d` 已提交 6-5 实现、fixture、schema、prompt 与测试；`PHASE-ISSUE-012` 已在台账推进为 `RESOLVED`，`PHASE-ISSUE-001` 保持 `OPEN` 作为跨 Story 流程门禁。

### File List

- `_bmad-output/implementation-artifacts/stories/6-5-skill-content-backend-feedback-v1.md`
- `_bmad-output/implementation-artifacts/sprint-status.yaml`
- `superinterviewer/skills/fixtures/skill_content/backend_feedback_v1/prompt_template.md`
- `superinterviewer/skills/fixtures/skill_content/backend_feedback_v1/output_schema.json`
- `superinterviewer/skills/fixtures/skill_content/backend_feedback_v1/success_example.json`
- `superinterviewer/skills/fixtures/skill_content/backend_feedback_v1/failure_example_no_evidence.json`
- `superinterviewer/skills/fixtures/skill_content/backend_feedback_v1/failure_example_out_of_scope_scoring.json`
- `superinterviewer/skills/fixtures/skill_content/backend_feedback_v1/contract.json`
- `tests/test_skill_content_backend_feedback.py`
