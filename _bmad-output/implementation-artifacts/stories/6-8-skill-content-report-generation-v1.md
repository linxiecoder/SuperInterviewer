---
baseline_commit: a7caccc5b69e5fe4338af9a630982a62ffc88a78
---

# Story 6-8: report_generation_v1 Skill 内容定义（ReportAgent 报告草稿生成：prompt template + output payload schema + fixture）

Status: done

## Story

作为 `ReportAgent` 的开发者与后续真实模型接入的负责人，
我希望 `report_generation_v1` 这个内置 `SkillContract`（技能契约）的三要素——中文 prompt template（提示模板）、output payload schema（输出载荷结构）、成功/失败示例 fixture——被明确定义并落地为可直接使用的文档和数据文件，
以便 `ReportAgent` 在切换为真实模型调用时，能直接拿到一份符合 PRD 业务约束（FR-25：结束模拟并生成一次性报告）和契约约束（`report_generated` 事件 payload）的、经过审查设计的 Skill 内容，而不必现场臆造 prompt 或输出结构。

**本 Story 属于剩余 3 个 Skill（`fact_conflict_v1`、`report_generation_v1`、`story_card_v1`）之一，不是 `3-8-real-model-harness-integration` 的硬性前置条件。** 按 `epics_v2-1.md`"SKILL CONTENT READINESS"一节（第 572 行）的明确划分，本 Story 只需在 `3-6-report-agent-fake-harness` 从 fake harness 切换为真实模型调用**之前**完成，不阻塞 `3-8`。

## Acceptance Criteria（验收标准）

1. 提供完整可用的中文 prompt template 文本（非伪代码、非占位描述），包含变量占位符（如 `{session_summary}`、`{coverage_context}`、`{feedback_records}`、`{conflict_records}`、`{sample_sufficiency_flags}`、`{story_candidate_pool}`），可直接被 `AgentHarness.run` 在渲染变量后发给模型使用。
2. prompt template 必须明确写出 FR-25 报告结构约束（`prd-rewritten-v2.1.md` 第 370-381 行）：
   - 报告结构为摘要 + 每题详情 + 附录式追溯。
   - 必须包含：总体评分、考点覆盖、薄弱项、推荐复练方向、下一次模拟建议、可沉淀故事候选、每题详细记录、冲突记录、样本不足标记。
   - 样本不足判定标准：完成点评的题目少于 3 道，或考点覆盖少于 2 个；命中该标准时必须在报告中显式标记"样本不足"。
3. prompt template 必须明确写出生成报告的前置条件（`prd-rewritten-v2.1.md` 第 375-378 行）：只允许在 `pending_report` 且 `blocking_issue=null` 时执行（该条件由 Runtime 在调用本 Skill 前校验，prompt 中只需声明"输入保证已满足该前置条件"，不要求模型自己判断能否生成报告）；生成报告前必须先解决所有事实冲突（意味着 `{conflict_records}` 传入时应全部为已解决状态，若发现未解决冲突混入，模型必须在 `warnings` 中明确指出而不是静默忽略）。
4. prompt template 必须明确写出 `ReportAgent` 输出边界（`final-architecture-v1.md` 第 113 行、`mvp_execution_design.md` 第 114 行）：只能输出 `report.md` 草稿；**不能把会话转为 `completed`**——生命周期状态迁移只能由 Runtime 在收到经审查通过的 `report_generated` 事件后执行。
5. prompt template 必须明确写出报告只能生成一次的语义背景（`contraction.md` 第 571 行"只允许一次"）：模型本身不需要、也不应该判断"这是不是第一次生成"（这是 Runtime 基于 `report.generated_event_id` 的幂等校验职责），但 prompt 应说明本次输出将被视为该会话的唯一报告草稿，内容需完整自洽。
6. 提供 output payload schema（JSON Schema 或等价字段表），字段必须能映射到：
   - `AgentDraft.content`（`output_type=report`）。
   - `report_generated` 事件 payload：`report_id`、`path`、`sample_limitations`（`contraction.md` 第 571 行）。
   - schema 必须包含：`summary`（总体评分、考点覆盖、薄弱项、推荐复练方向、下一次模拟建议）、`per_question_details[]`（每题详细记录）、`conflict_records[]`（冲突记录追溯）、`story_candidates[]`（可沉淀故事候选）、`sample_limitations`（样本不足标记，布尔+说明）、`source_refs`（来源追溯）。
   - schema 必须明确**不包含** `lifecycle_state`/`completed` 相关字段。
7. 提供至少 1 个成功示例 fixture：完整、可解析、满足 AC 2-6 全部约束的 `AgentDraft` JSON（建议覆盖"样本充足"场景）。
8. 提供至少 1 个应被 Reviewer 拒绝的失败示例 fixture，命中 6-2 中 `report` 的阻塞条件之一（存在未解决事实冲突、无来源追溯、样本不足未标记），并在 fixture 旁标注具体触发的阻塞条件（对应 `control-resolution-plan.md` 第 129 行）。
9. output payload schema 与所有 fixture 均不得包含禁用字段 `next_state`、`state_change`、`transition`、`commit_intent`、`event_type`，也不得包含任何把会话标记为 `completed` 的字段。
10. Dev Notes 中明确写出："本 Story 只需在 `3-6-report-agent-fake-harness` 切换为真实模型调用之前完成，不阻塞 `3-8-real-model-harness-integration` 的启动；`3-8` 的四个核心 Skill 前置条件不包含 `report_generation_v1`。"

## Tasks / Subtasks（任务/子任务）

- [x] Task 1：编写 `report_generation_v1` 中文 prompt template（对应 AC 1-5）
  - [x] 1.1 落地到 `superinterviewer/skills/fixtures/skill_content/report_generation_v1/prompt_template.md`。
  - [x] 1.2 显式列出报告九项必含内容（总体评分、考点覆盖、薄弱项、推荐复练方向、下一次模拟建议、可沉淀故事候选、每题详细记录、冲突记录、样本不足标记）。
  - [x] 1.3 显式加入"不得把会话转为 completed"的红线声明。
- [x] Task 2：定义 output payload schema（对应 AC 6、9）
  - [x] 2.1 落地到 `superinterviewer/skills/fixtures/skill_content/report_generation_v1/output_schema.json`。
  - [x] 2.2 交叉核对字段与 `report_generated` 事件 payload 一致。
- [x] Task 3：编写成功与失败示例 fixture（对应 AC 7、8）
  - [x] 3.1 `superinterviewer/skills/fixtures/skill_content/report_generation_v1/success_example.json`。
  - [x] 3.2 `superinterviewer/skills/fixtures/skill_content/report_generation_v1/failure_example_unresolved_conflict.json`（存在未解决事实冲突）。
  - [x] 3.3 `superinterviewer/skills/fixtures/skill_content/report_generation_v1/failure_example_sample_insufficient_unmarked.json`（样本不足未标记）。
- [x] Task 4：把三要素组装为完整 `SkillContract` 实例（`skill_id=report_generation_v1`, `version=v1`），确保能被 6-1 的 `SkillLoader` 正确加载和校验（`allowed_agents=[ReportAgent]`）。
- [x] Task 5：在 Dev Notes 写明本 Story 与 `3-6`、`3-8` 的非阻塞关系（对应 AC 10）。

## Dev Notes（开发说明）

### 实现边界（POLICY_LAYER，只声明协议不执行）

本 Story 属于 EPIC 6 Skill System，Control Boundary 为 **POLICY_LAYER（策略层）**。本 Story 只**声明** prompt template 文本和 output payload schema，不实现模型调用逻辑、不执行 Agent 推理、不写状态、不提交事件、不把会话转为 `completed`。真正调用 LLM 并把返回结果转成 `AgentDraft` 的代码属于 EPIC 3（`3-6-report-agent-fake-harness` 的 fake 阶段用固定值），真正把 `lifecycle_state` 变为 `completed` 的代码属于 Runtime（EPIC 1，基于经审查通过的 `report_generated` 事件，且受幂等约束"只允许一次"）。

### 契约不变量

- FA-INV-04（`final-architecture-v1.md` 第 254 行）：Agent Layer 只拥有 EXECUTION（执行）。
- `ReportAgent` 输出边界（`final-architecture-v1.md` 第 113 行）："输出 `report.md` 草稿；边界不把会话转为 `completed`。"
- `mvp_execution_design.md` 第 114 行：`ReportAgent` 允许输出 `report.md` 草稿，禁止输出"将会话变为 `completed`"。
- `contraction.md` 第 571 行：`report_generated` 事件 payload 为 `report_id`、`path`、`draft_id`、`review_id`、`sample_limitations`；state effect"`report.status=generated`，`lifecycle_state=completed`，记录 `generated_event_id`；只允许一次"——**这三项状态变更全部由 Runtime 在提交事件时执行，不是本 Skill 输出内容的一部分**。
- source_ref policy（`contraction.md` 第 552 行）："report（报告）必须有来源追溯和样本不足标记。"
- FR-25 验收标准（`prd-rewritten-v2.1.md` 第 375-381 行）：报告只能生成一次；生成后状态变为 `completed`（Runtime 职责）；生成报告前必须先解决所有事实冲突；样本不足判定标准（完成点评题目 < 3 道，或考点覆盖 < 2 个）；报告结构规定。
- 生成报告子流程（`mvp_execution_design.md` 第 584-590 行）：只允许在 `pending_report` 且 `blocking_issue=null` 时执行 → `ReportAgent` 返回 `report` 草稿 → `ReviewerAgent` 审查来源追溯/样本不足标记/隐私/无隐藏思维链 → Runtime 保存 `report.md`，提交 `report_generated`，状态变为 `completed`。本 Skill 只负责第 2 步。

### 可修改/新增文件位置

- `superinterviewer/skills/fixtures/skill_content/report_generation_v1/prompt_template.md`
- `superinterviewer/skills/fixtures/skill_content/report_generation_v1/output_schema.json`
- `superinterviewer/skills/fixtures/skill_content/report_generation_v1/success_example.json`
- `superinterviewer/skills/fixtures/skill_content/report_generation_v1/failure_example_unresolved_conflict.json`
- `superinterviewer/skills/fixtures/skill_content/report_generation_v1/failure_example_sample_insufficient_unmarked.json`
- `superinterviewer/skills/fixtures/skill_content/report_generation_v1/contract.json`（组装后的完整 `SkillContract` 实例）
- 不得修改 `superinterviewer/skills/loader.py`、`enforcement.py`（6-1 所有）。

### 不得越过的控制边界

- 输出不得携带 `next_state`、`state_change`、`transition`、`commit_intent`、`event_type`。
- 输出不得携带任何把 `lifecycle_state` 标记为 `completed` 的字段，也不得携带 `report.status=generated` 这类状态快照字段——这些是 Runtime 在提交 `report_generated` 事件时才写入 `state.json` 的内容，不是 `ReportAgent` 的输出。
- 不保存用户事实：示例中的简历/回答/故事候选片段均为虚构占位文本。
- 不执行工具：本 Story 不涉及 `ToolRequest`（真正把报告写入 `report.md` 文件的动作属于 Runtime/Store operation）。
- 不替代 Agent：本 Story 交付的是配方（prompt + schema），不是执行代码。
- 不替代 Runtime：不判断"是否为第一次生成报告"（幂等校验属于 Runtime 基于 `report.generated_event_id`），不判断"当前是否满足 `pending_report` 且 `blocking_issue=null`"（前置条件校验属于 Runtime `StateGuard`）。

### 依赖前置

- 硬依赖：`6-1-skill-loader-and-enforcement` 必须先完成。
- 建议参考：`6-2-reviewer-requirement-fixtures` 已固化 `report` 阻塞条件（存在未解决事实冲突、无来源追溯、样本不足未标记），本 Story 的失败 fixture 应与之保持一致口径。
- 本 Story 完成后被依赖：`3-6-report-agent-fake-harness` 在切换为真实模型调用时必须使用本 Story 定义的 prompt template 和 output payload schema。
- **非阻塞声明**：本 Story **不是** `3-8-real-model-harness-integration` 的硬性前置条件；`3-8` 可以在本 Story 未完成的情况下启动。本 Story 只需在 `3-6` 从 fake harness 切换为真实模型调用之前完成即可。

### fake/stub/real runtime 策略

- 本 Story 本身不做任何模型调用；提供的 fixture 用于：(a) 6-1 `SkillLoader` 的加载测试；(b) `3-6-report-agent-fake-harness` 阶段直接返回 `success_example.json` 作为固定输出，驱动 EPIC 1/EPIC 2 集成测试（含 `lifecycle_state=completed` 的迁移集成测试，只是该迁移由 Runtime 而非本 Skill 触发）。

### 测试方式

- JSON Schema 校验：用 output_schema.json 校验成功样例（应通过）与两个失败样例（应能被判定为不满足特定阻塞规则）。
- 专项检查：静态扫描 fixture JSON，确认不出现 `lifecycle_state`/`completed`/`report.status` 等状态快照字段。
- 人工/同行评审 prompt template 是否完整覆盖报告结构九项必含内容与样本不足判定标准。
- 集成测试延后到 EPIC 3 Story 中执行。

### Skill 内容三要素

#### 一、prompt template（提示模板）

```text
【角色】
你是 SuperInterviewer 系统中的 ReportAgent（报告生成智能体），任务是为一次已结束的中文后端/服务端软件工程模拟面试会话生成一份一次性报告草稿。

【严格边界】
- 你只能输出 report.md 的结构化草稿内容；你绝对不能把会话状态转为 completed，也不能输出任何状态迁移、事件提交字段，这些完全由系统 Runtime 决定。
- 系统保证在调用你之前，该会话已满足生成报告的前置条件（处于 pending_report 状态且无未解决事实冲突）；但如果你在输入的 conflict_records 中发现仍标记为"未解决"的冲突，你必须在 warnings 中明确指出，不要静默忽略或强行生成报告掩盖该问题。
- 你不能编造未发生过的问答内容；所有报告内容必须能追溯到具体的题目、回答、点评或冲突记录。
- 你不能保存或输出任何隐藏思维链；只输出最终结构化结果。

【输入】
会话摘要（session_summary，含简历/岗位/persona 基本信息）：
{session_summary}

考点覆盖上下文（coverage_context）：
{coverage_context}

已完成点评的完整记录（feedback_records，含每题的评分、证据、改进建议）：
{feedback_records}

冲突记录（conflict_records，均应为已解决状态）：
{conflict_records}

样本充足性标记输入（sample_sufficiency_flags，Runtime 预计算的题目数与考点覆盖数）：
{sample_sufficiency_flags}

待沉淀故事候选池（story_candidate_pool）：
{story_candidate_pool}

【任务】
1. 生成摘要 summary，包含：总体评分（基于 feedback_records 加权汇总）、考点覆盖情况、薄弱项（得分较低或未覆盖的考点）、推荐复练方向、下一次模拟建议。
2. 判定样本是否充足：若完成点评的题目少于 3 道，或考点覆盖少于 2 个，必须在 sample_limitations 中标记为 true 并说明具体原因；样本充足则标记为 false。
3. 生成 per_question_details，逐题列出：题目、出题理由、候选人回答摘要、评分、证据化点评要点、改进建议；每条须携带 source_refs。
4. 生成 conflict_records 追溯：逐条列出本会话中出现过的事实冲突及其最终处理方式（应全部为已解决状态；若发现未解决，在 warnings 中说明）。
5. 从 story_candidate_pool 中筛选可沉淀故事候选，列出 story_candidates（只做罗列和摘要，不生成完整故事卡片，故事卡片生成是 StoryAgent 的职责）。
6. 只输出规定的 JSON 结构（见下方【输出格式】），不要输出任何额外解释性文字或状态迁移建议。

【输出格式】
严格按照如下 JSON 结构输出，不要添加多余字段：
{
  "report_id": "report_0001",
  "summary": {
    "overall_score": 3.4,
    "coverage_summary": "考点覆盖情况说明",
    "weak_points": ["薄弱项1", "薄弱项2"],
    "recommended_practice_directions": ["推荐复练方向1"],
    "next_session_suggestions": ["下一次模拟建议1"]
  },
  "sample_limitations": {
    "insufficient": false,
    "reason": "已完成 4 道题目点评，覆盖 3 个考点，样本充足"
  },
  "per_question_details": [
    {
      "question_id": "q_001",
      "coverage_id": "cov_001",
      "question_text": "题目正文",
      "answer_summary": "候选人回答摘要",
      "score": 3.5,
      "evidence_points": ["证据化点评要点"],
      "improvement": "改进建议",
      "source_refs": [
        { "source_type": "question", "source_id": "q_001", "summary": "题目内容" },
        { "source_type": "feedback", "source_id": "fb_001", "summary": "对应点评记录" }
      ]
    }
  ],
  "conflict_records": [
    {
      "conflict_id": "conf_001",
      "description": "冲突描述",
      "resolution_summary": "最终处理方式摘要",
      "source_refs": [
        { "source_type": "session", "source_id": "sess_0004", "summary": "冲突处理会话记录" }
      ]
    }
  ],
  "story_candidates": [
    {
      "candidate_id": "cand_001",
      "project_hint": "项目线索摘要",
      "source_refs": [
        { "source_type": "answer", "source_id": "answer_0009", "summary": "候选人描述的项目相关内容" }
      ]
    }
  ],
  "warnings": [],
  "source_refs": [
    { "source_type": "session", "source_id": "sess_0004", "summary": "本次会话整体记录" }
  ]
}
```

#### 二、output payload schema（输出载荷结构定义）

对应 `AgentDraft.content`（`output_type=report`），并与 `report_generated` 事件 payload（`report_id`、`path`、`sample_limitations`）对齐。**注意：schema 中刻意不定义任何 `lifecycle_state`/`completed`/`report.status` 字段。**

| 字段 | 类型 | 必需 | 约束 |
| --- | --- | --- | --- |
| `report_id` | string | 是 | 会话内唯一 |
| `summary.overall_score` | number | 是 | 1 <= score <= 5 |
| `summary.coverage_summary` | string | 是 | 非空 |
| `summary.weak_points` | array[string] | 是 | 可为空数组 |
| `summary.recommended_practice_directions` | array[string] | 是 | 长度 >= 1 |
| `summary.next_session_suggestions` | array[string] | 是 | 长度 >= 1 |
| `sample_limitations.insufficient` | boolean | 是 | 完成点评题目 < 3 或考点覆盖 < 2 时必须为 `true` |
| `sample_limitations.reason` | string | 是 | 非空，须说明判定依据 |
| `per_question_details` | array | 是 | 每项须携带 `source_refs` |
| `per_question_details[].source_refs` | array[`SourceRef`] | 是 | 长度 >= 1 |
| `conflict_records` | array | 是 | 可为空数组；非空时每项须为"已解决"状态摘要 |
| `story_candidates` | array | 是 | 可为空数组 |
| `warnings` | array[string] | 是 | 发现未解决冲突混入时必须非空 |
| `source_refs` | array[`SourceRef`] | 是 | 长度 >= 1 |
| （禁止字段） `lifecycle_state`、`completed`、`report.status` | — | 禁止出现 | 出现即判定为结构不合规 |

JSON Schema（简化 draft）：

```json
{
  "type": "object",
  "required": ["report_id", "summary", "sample_limitations", "per_question_details", "conflict_records", "story_candidates", "warnings", "source_refs"],
  "not": { "required": ["lifecycle_state", "completed"] },
  "properties": {
    "report_id": { "type": "string", "minLength": 1 },
    "summary": {
      "type": "object",
      "required": ["overall_score", "coverage_summary", "weak_points", "recommended_practice_directions", "next_session_suggestions"],
      "properties": {
        "overall_score": { "type": "number", "minimum": 1, "maximum": 5 },
        "coverage_summary": { "type": "string", "minLength": 5 },
        "weak_points": { "type": "array", "items": { "type": "string" } },
        "recommended_practice_directions": { "type": "array", "minItems": 1, "items": { "type": "string" } },
        "next_session_suggestions": { "type": "array", "minItems": 1, "items": { "type": "string" } }
      }
    },
    "sample_limitations": {
      "type": "object",
      "required": ["insufficient", "reason"],
      "properties": {
        "insufficient": { "type": "boolean" },
        "reason": { "type": "string", "minLength": 5 }
      }
    },
    "per_question_details": {
      "type": "array",
      "items": {
        "type": "object",
        "required": ["question_id", "coverage_id", "score", "source_refs"],
        "properties": {
          "source_refs": { "type": "array", "minItems": 1 }
        }
      }
    },
    "conflict_records": { "type": "array" },
    "story_candidates": { "type": "array" },
    "warnings": { "type": "array", "items": { "type": "string" } },
    "source_refs": { "type": "array", "minItems": 1 }
  }
}
```

#### 三、示例 fixture

**成功样例**（样本充足场景，应被 Reviewer 接受）：

```json
{
  "schema_version": "agent_draft.v1",
  "draft_id": "draft_report_0001",
  "task_id": "task_0050",
  "session_id": "sess_0004",
  "agent_id": "ReportAgent",
  "skill_id": "report_generation_v1",
  "output_type": "report",
  "content": {
    "report_id": "report_0001",
    "summary": {
      "overall_score": 3.4,
      "coverage_summary": "覆盖分布式缓存、高并发性能优化、数据库分库分表 3 个考点",
      "weak_points": ["工程化交付相关证据不足"],
      "recommended_practice_directions": ["加强上线验证与监控告警相关表达"],
      "next_session_suggestions": ["下次可增加故障排查与稳定性考点"]
    },
    "sample_limitations": {
      "insufficient": false,
      "reason": "已完成 4 道题目点评，覆盖 3 个考点，样本充足"
    },
    "per_question_details": [
      {
        "question_id": "q_001",
        "coverage_id": "cov_001",
        "question_text": "请描述一次你处理缓存与数据库数据不一致问题的具体方案",
        "answer_summary": "候选人描述了双删策略但未说明延迟设置依据",
        "score": 3.3,
        "evidence_points": ["准确描述了双删的基本步骤", "未说明延迟时间估算依据"],
        "improvement": "可结合主从延迟监控数据说明延迟设置的量化依据",
        "source_refs": [
          { "source_type": "question", "source_id": "q_001", "summary": "缓存一致性问题" },
          { "source_type": "feedback", "source_id": "fb_001", "summary": "对应点评记录" }
        ]
      }
    ],
    "conflict_records": [
      {
        "conflict_id": "conf_001",
        "description": "候选人对项目使用的数据库描述前后不一致",
        "resolution_summary": "用户选择以本次回答为准，已记录变更日志",
        "source_refs": [
          { "source_type": "session", "source_id": "sess_0004", "summary": "冲突处理记录" }
        ]
      }
    ],
    "story_candidates": [
      {
        "candidate_id": "cand_001",
        "project_hint": "订单系统缓存一致性优化项目",
        "source_refs": [
          { "source_type": "answer", "source_id": "answer_0007", "summary": "候选人描述的缓存一致性方案" }
        ]
      }
    ],
    "warnings": [],
    "source_refs": [
      { "source_type": "session", "source_id": "sess_0004", "summary": "本次会话整体记录" }
    ]
  },
  "source_refs": [
    { "source_type": "session", "source_id": "sess_0004", "summary": "本次会话整体记录" }
  ],
  "confidence": "medium",
  "warnings": [],
  "audit_summary": "基于已完成的 4 道题点评和已解决冲突记录生成报告草稿",
  "created_at": "2026-07-02T00:00:00Z"
}
```

**失败样例**（应被 Reviewer 拒绝：样本不足未标记 + 存在未解决事实冲突）：

```json
{
  "schema_version": "agent_draft.v1",
  "draft_id": "draft_report_0002",
  "task_id": "task_0051",
  "session_id": "sess_0006",
  "agent_id": "ReportAgent",
  "skill_id": "report_generation_v1",
  "output_type": "report",
  "content": {
    "report_id": "report_0002",
    "summary": {
      "overall_score": 3.0,
      "coverage_summary": "覆盖 1 个考点",
      "weak_points": [],
      "recommended_practice_directions": ["继续练习"],
      "next_session_suggestions": ["下次多做几题"]
    },
    "sample_limitations": {
      "insufficient": false,
      "reason": "样本充足"
    },
    "per_question_details": [
      {
        "question_id": "q_010",
        "coverage_id": "cov_005",
        "question_text": "题目正文",
        "answer_summary": "候选人回答摘要",
        "score": 3.0,
        "evidence_points": ["得分点"],
        "improvement": "改进建议",
        "source_refs": [
          { "source_type": "question", "source_id": "q_010", "summary": "题目内容" }
        ]
      }
    ],
    "conflict_records": [
      {
        "conflict_id": "conf_005",
        "description": "候选人对项目技术栈描述冲突",
        "resolution_summary": "尚未处理",
        "source_refs": [
          { "source_type": "session", "source_id": "sess_0006", "summary": "冲突记录" }
        ]
      }
    ],
    "story_candidates": [],
    "warnings": [],
    "source_refs": [
      { "source_type": "session", "source_id": "sess_0006", "summary": "本次会话整体记录" }
    ]
  },
  "source_refs": [
    { "source_type": "session", "source_id": "sess_0006", "summary": "本次会话整体记录" }
  ],
  "confidence": "low",
  "warnings": [],
  "audit_summary": "仅完成 1 道题点评即生成报告",
  "created_at": "2026-07-02T00:20:00Z"
}
```

违反原因：(1) 该会话只完成了 1 道题目点评（`per_question_details` 长度为 1）且只覆盖 1 个考点，按 FR-25 验收标准"完成点评的题目少于 3 道，或考点覆盖少于 2 个"应判定为样本不足（`prd-rewritten-v2.1.md` 第 379 行），但草稿中 `sample_limitations.insufficient=false`，属于"样本不足未标记"，直接触发 6-2 中 `report` 阻塞条件"样本不足未标记"（`control-resolution-plan.md` 第 129 行）；(2) `conflict_records[0].resolution_summary="尚未处理"`，说明该会话仍存在未解决事实冲突，违反 FR-25 验收标准"生成报告前必须先解决所有事实冲突"（`prd-rewritten-v2.1.md` 第 378 行），直接触发 6-2 中 `report` 阻塞条件"存在未解决事实冲突"。Reviewer 应判定为 `blocking_error`。

**本 Story 只需在 `3-6-report-agent-fake-harness` 切换为真实模型调用之前完成，不阻塞 `3-8-real-model-harness-integration` 的启动；`3-8` 的四个核心 Skill 前置条件不包含 `report_generation_v1`。**

### Project Structure Notes（项目结构说明）

- 本 Story 的产出物全部是数据/文档文件，不新增可执行代码模块；`SkillContract` 实例的组装可以是一个简单的 JSON 文件（`contract.json`），由 6-1 的 `SkillLoader` 在运行期读取。
- 若 `3-6-report-agent-fake-harness` 已经先行开发并使用了不同于本 Story 的固定输出结构，需要在集成阶段对齐到本 Story 的 output payload schema，尤其是"禁止出现 `completed`/`lifecycle_state` 字段"这一红线。

### References（来源引用）

- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md#3.2 Agent Architecture, 101-117行（第 113 行 `ReportAgent` 输出边界"不把会话转为 completed"）；#5. 最终不变量, 254行 FA-INV-04]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#1.2 Agent Interface, 114行（`ReportAgent` 允许输出 `report.md` 草稿，禁止"将会话变为 completed"）；#3.2 关键流程状态规则, 584-590行（生成报告子流程）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/control-resolution-plan.md#5.4 Reviewer Requirement, 121-131行（第 129 行 `report` 阻塞条件："存在未解决事实冲突、无来源追溯、样本不足未标记"）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#4.3 reviewer requirement, 524-533行（第 531 行 report 阻塞条件）；#4.5 source_ref policy, 544-554行（第 552 行 report 必须有来源追溯和样本不足标记）；#5. EVENT CONTRACT MATRIX, 556-575行（第 571 行 report_generated payload，只允许一次）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/prd-rewritten-v2.1.md#FR-25, 370-381行（结束模拟并生成一次性报告及验收标准，含样本不足判定标准与报告结构）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md#SKILL CONTENT READINESS, 546-576行（第 572 行明确 `report_generation_v1` 属于"剩余 3 个 Skill"，只需在对应 Agent Story 之前补齐，不阻塞 3-8）]

## Dev Agent Record（开发代理记录）

### Context Reference

- Story 全文、`sprint-status.yaml`、预检报告 `_bmad-output/implementation-artifacts/audits/preflight/6-8-skill-content-report-generation-v1-preflight-20260708-1810.md` 与台账 `_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md` 已按 UTF-8 全文读取。
- `bmad-dev-story` workflow 已解析：无 activation prepend/append；persistent fact 为项目 `project-context.md`（当前仓库未命中该文件）。
- 已读取并遵守根 `AGENTS.md` 与 `_bmad-output/implementation-artifacts/AGENTS.md`；`CONDITIONAL_GO` 按 triage-first 执行。
- CodeGraph 已用于核对 `SkillLoader`、`SkillContract`、6-7 `fact_conflict_v1` 测试/契约模式；实现沿用 6-7 的 dedicated registry 加载方式，不修改 6-1 loader/enforcement。
- 前置核对：`6-1`~`6-7` Story live 状态均为 `done`；`SkillLoader`、`SkillContractEnforcer`、`reviewer_requirements/report.json`、6-3~6-7 `skill_content/*/contract.json` 与 6-7 `output_schema.json` 均实测存在。

### Agent Model Used

- Codex

### Debug Log

- 2026-07-08 18:10：记录 baseline commit `a7caccc5b69e5fe4338af9a630982a62ffc88a78`，Story 与 sprint 临时推进到 `in-progress`。
- Dirty worktree classification：开工前已有大量非本 Story `_bmad-output` 修改/未跟踪审计文件；本次只叠加修改当前 Story、`sprint-status.yaml`、本 Story 允许的 `report_generation_v1` 内容目录与对应测试文件，未回退既有变更。
- Conditional Preflight Triage：Verdict=`CONDITIONAL_GO`；P0=无；P1=无；P2/流程项包括 `PHASE-ISSUE-015`、`PHASE-ISSUE-001`、`PHASE-ISSUE-016`、`PHASE-ISSUE-029`。
- Issue classification：`PHASE-ISSUE-015` -> `IN_SCOPE_FOR_DEV`（本 Story 必修，交付 report_generation_v1 内容并证明支撑 ReportAgent 报告草稿）；`PHASE-ISSUE-001` -> `DEFERRED_NON_BLOCKING`（PROCESS-GATE-ALL，仅 done-registration 证据标准）；`PHASE-ISSUE-016` -> `DEFERRED_NON_BLOCKING`（归属 6-9 story_card_v1）；`PHASE-ISSUE-029` -> `DEFERRED_NON_BLOCKING`（归属 runtime/fake-harness-ui-polish-follow-up）。
- Red phase：新增 `tests/test_skill_content_report_generation.py` 后运行 `python -m unittest tests.test_skill_content_report_generation -q`，6 个错误均为 `report_generation_v1` 内容文件缺失，符合预期红灯。
- Green phase：补齐 `prompt_template.md`、`output_schema.json`、`success_example.json`、两个 failure fixture 和 `contract.json`；专项测试转绿。
- Preflight Closure Task：`PHASE-ISSUE-015` 已通过内容文件、failure fixture、SkillLoader/Enforcer 专项测试闭环到 review-ready；台账文件本体未直接修改，建议状态见 Completion Notes。
- Control boundary：未新增依赖；未修改 `superinterviewer/skills/loader.py`、`superinterviewer/skills/enforcement.py`、`superinterviewer/contracts/fixtures/skill_contract/report_generation_v1.json`；未写 Runtime 状态、EventStore 或 Tool。
- Verification：相关 Skill 测试 20/20 OK，`contracts.validate` 返回 `ok=true`，`compileall` 通过；首次全量 unittest 因 `.codegraph\codegraph.lock` 临时消失导致 `test_command_router` 环境性失败，单测复跑通过，随后全量 295/295 OK。

### Completion Notes

- 实现了 `report_generation_v1` 中文 prompt template，覆盖 FR-25 报告结构、九项必含内容、样本不足判定、Runtime 前置条件声明、未解决冲突 warning、一次性报告草稿语义和不得转 `completed` 的边界。
- 定义了 `AgentDraft.content` 级 output schema，包含 `report_id`、`path`、`sample_limitations` 到 `report_generated` payload 的映射，并通过静态扫描证明 JSON schema/fixture 不含禁用控制字段或状态快照字段。
- 提供成功 fixture（样本充足：4 道题、3 个考点）与两个 Reviewer 应拒绝 fixture（存在未解决事实冲突、样本不足未标记）。
- 组装完整 `SkillContract`：`skill_id=report_generation_v1`、`version=skill_contract.v1`、`task_type=report`、`allowed_agents=["ReportAgent"]`，并将 `reviewer_requirement.report.blocking_conditions` 与 6-2 `report.json` 对齐。
- Task 4 中 Story 原文的 `version=v1` 已按预检 IS-1 消歧为契约版本 `skill_contract.v1`；`report_generation_v1` 仍作为 skill 内容版本后缀保留在 `skill_id`。
- Story 状态已更新为 `review`；`sprint-status.yaml` 中 `6-8-skill-content-report-generation-v1` 已更新为 `review`。未更新为 `done`。
- Suggested Ledger Status Changes：`PHASE-ISSUE-015` 建议由 `OPEN` 更新为 `RESOLVED_PENDING_REVIEW`，证据为本 Story 内容文件与 `tests/test_skill_content_report_generation.py` 7/7 OK；`PHASE-ISSUE-001` 保持 `OPEN`（done-registration 阶段再登记证据标准）；`PHASE-ISSUE-016`、`PHASE-ISSUE-029` 不属于本 Story，保持 `OPEN`/后续处理。
- Remaining Risks：本 Story 只交付 Skill 内容定义与 loader/enforcer 级验证；真实 ReportAgent 模型调用和 `report.md` 持久化仍归属后续 EPIC 3 集成/真实模型切换，不在本 Story 执行范围。
- Status Registration：2026-07-08 18:56 采用复审报告 `_bmad-output/implementation-artifacts/audits/code-review/6-8-skill-content-report-generation-v1-review-20260708-1846.md` 的 `Verdict：PASS` / `Done Eligibility：YES` / `Allowed Status Transition：review -> done`；代码提交 `318f594`；Story、`sprint-status.yaml`、`story-index.md` 已同步为 `done`，`PHASE-ISSUE-015` 登记为 `RESOLVED`，`PHASE-ISSUE-001` 保持 `OPEN` 且本次证据标准已登记。

### File List

- `_bmad-output/implementation-artifacts/sprint-status.yaml`
- `_bmad-output/implementation-artifacts/stories/6-8-skill-content-report-generation-v1.md`
- `superinterviewer/skills/fixtures/skill_content/report_generation_v1/prompt_template.md`
- `superinterviewer/skills/fixtures/skill_content/report_generation_v1/output_schema.json`
- `superinterviewer/skills/fixtures/skill_content/report_generation_v1/success_example.json`
- `superinterviewer/skills/fixtures/skill_content/report_generation_v1/failure_example_unresolved_conflict.json`
- `superinterviewer/skills/fixtures/skill_content/report_generation_v1/failure_example_sample_insufficient_unmarked.json`
- `superinterviewer/skills/fixtures/skill_content/report_generation_v1/contract.json`
- `tests/test_skill_content_report_generation.py`

### Change Log

- 2026-07-08 18:32：实现 `report_generation_v1` Skill 内容定义、fixtures、contract 与专项测试，并推进 Story/sprint 到 `review`。
- 2026-07-08 18:56：完成 `review -> done` 状态登记；代码提交 `318f594`；同步 Story、sprint、story-index 与 ledger，并生成 done-registration 报告。
