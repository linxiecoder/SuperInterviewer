---
baseline_commit: 7f6a0af6eba7a6cc583fa932007e8bd350b0071a
---

# Story 6-7: fact_conflict_v1 Skill 内容定义（ConflictAgent 事实冲突检测：prompt template + output payload schema + fixture）

Status: done

## Story

作为 `ConflictAgent` 的开发者与后续真实模型接入的负责人，
我希望 `fact_conflict_v1` 这个内置 `SkillContract`（技能契约）的三要素——中文 prompt template（提示模板）、output payload schema（输出载荷结构）、成功/失败示例 fixture——被明确定义并落地为可直接使用的文档和数据文件，
以便 `ConflictAgent` 在切换为真实模型调用时，能直接拿到一份符合 PRD 业务约束（FR-20：检测事实冲突；FR-21：处理事实冲突）和契约约束（`conflict_detected`/`conflict_resolved` 事件 payload）的、经过审查设计的 Skill 内容，而不必现场臆造 prompt 或输出结构。

**本 Story 属于剩余 3 个 Skill（`fact_conflict_v1`、`report_generation_v1`、`story_card_v1`）之一，不是 `3-8-real-model-harness-integration` 的硬性前置条件。** 按 `epics_v2-1.md`"SKILL CONTENT READINESS"一节（第 572 行）的明确划分，本 Story 只需在 `3-4-conflict-agent-fake-harness` 从 fake harness 切换为真实模型调用**之前**完成，不阻塞 `3-8`（`3-8` 只硬依赖 `coverage_plan_v1`、`question_generation_v1`、`backend_feedback_v1`、`review_contract_v1` 四个核心 Skill）。

## Acceptance Criteria（验收标准）

1. 提供完整可用的中文 prompt template 文本（非伪代码、非占位描述），包含变量占位符（如 `{answer_text}`、`{question_text}`、`{resume_snippet}`、`{job_snippet}`、`{story_library_snippet}`、`{session_history_snippet}`），可直接被 `AgentHarness.run` 在渲染变量后发给模型使用。模板需同时覆盖"检测冲突"（`conflict_detected` 场景）与"处理冲突候选变更"（`conflict_resolved` 场景）两种模式，通过 `{conflict_mode}`（`detect` / `resolve`）区分。
2. prompt template 必须明确写出 FR-20 检测约束（`prd-rewritten-v2.1.md` 第 315-324 行）：
   - 检测范围包括当前会话、简历、岗位材料和故事库；出题和评分不允许主动引用故事库，但冲突检测**可以**引用故事库。
   - 发现冲突后先完成点评，冲突需在点评中标记（即冲突检测与点评并行产出，二者独立提交，Runtime 负责在 `feedback_generated` 之后再提交 `conflict_detected`）。
   - **本 Skill 绝不能自己设置或清理 `blocking_issue`**；只能返回冲突候选、证据和处理选项，`blocking_issue=fact_conflict` 由 Runtime 在收到经审查通过的 `conflict_detected` 后设置。
   - 简历和岗位材料永不被系统自动更新；当前会话上下文、最终报告、故事库只能按用户确认更新——模型不得在冲突输出中暗示"已自动更新简历"。
3. prompt template 必须明确写出 FR-21 处理约束（`prd-rewritten-v2.1.md` 第 326-335 行）：
   - 处理选项固定候选集：以简历为准、以本次回答为准、保留两者并标注场景差异、暂不更新；每个选项必须说明影响和推荐理由。
   - 若用户选择"以本次回答为准"，模型必须先在处理选项说明中标注"需先追问缺失信息，再做表达结构优化"（真正的追问动作由 `WriterAgent`/Runtime 执行，本 Skill 只负责标注该要求）。
   - 可基于简历或故事库补全缺失事实，但补全内容必须携带可追溯的 `source_refs`。
   - 变更日志字段（旧内容、新内容、变更原因、来源会话、确认时间）必须在 `resolve` 模式输出中体现为 `resolution.change_log` 结构，供 Runtime 落地记录。
4. prompt template 必须明确写出 `ConflictAgent` 输出边界（`final-architecture-v1.md` 第 112 行、`mvp_execution_design.md` 第 113 行）：只能输出"冲突项、证据、处理选项"；不能"设置或清理 `blocking_issue`"。
5. 提供 output payload schema（JSON Schema 或等价字段表），字段必须能映射到：
   - `AgentDraft.content`（`output_type=conflict`）。
   - `conflict_detected` 事件 payload：`conflict_id`、`evidence`、`options`、`impact_summary`（`contraction.md` 第 567 行）。
   - `conflict_resolved` 事件 payload：`conflict_id`、`resolution`、`impact_summary`（`contraction.md` 第 568 行）。
   - schema 必须明确**不包含** `blocking_issue` 字段本身（无论是设置还是清理），这是 output payload 层面对 AC 4 的强制体现。
6. 提供至少 1 个成功示例 fixture（建议覆盖 `detect` 模式）：完整、可解析、满足 AC 2-5 全部约束的 `AgentDraft` JSON。
7. 提供至少 1 个应被 Reviewer 拒绝的失败示例 fixture，命中 6-2 中 `conflict` 的阻塞条件之一（无冲突证据、处理选项无影响说明、绕过 `blocking_issue`），并在 fixture 旁标注具体触发的阻塞条件（对应 `control-resolution-plan.md` 第 127 行）。
8. output payload schema 与所有 fixture 均不得包含禁用字段 `next_state`、`state_change`、`transition`、`commit_intent`、`event_type`，也不得包含 `blocking_issue` 字段（无论值是 `fact_conflict` 还是 `null`）。
9. Dev Notes 中明确写出："本 Story 只需在 `3-4-conflict-agent-fake-harness` 切换为真实模型调用之前完成，不阻塞 `3-8-real-model-harness-integration` 的启动；`3-8` 的四个核心 Skill 前置条件不包含 `fact_conflict_v1`。"

## Tasks / Subtasks（任务/子任务）

- [x] Task 1：编写 `fact_conflict_v1` 中文 prompt template（对应 AC 1-4）
  - [x] 1.1 落地到 `superinterviewer/skills/fixtures/skill_content/fact_conflict_v1/prompt_template.md`。
  - [x] 1.2 模板内清楚区分 `detect`（检测冲突）与 `resolve`（处理冲突候选）两种 `conflict_mode` 分支提示文本。
  - [x] 1.3 显式加入"绝不能设置/清理 blocking_issue"的红线声明，措辞需与 `final-architecture-v1.md` 第 112 行一致。
- [x] Task 2：定义 output payload schema（对应 AC 5、8）
  - [x] 2.1 落地到 `superinterviewer/skills/fixtures/skill_content/fact_conflict_v1/output_schema.json`。
  - [x] 2.2 交叉核对字段与 `conflict_detected`/`conflict_resolved` 事件 payload 一致；显式在 schema 中用 `additionalProperties` 或字段清单声明排除 `blocking_issue`。
- [x] Task 3：编写成功与失败示例 fixture（对应 AC 6、7）
  - [x] 3.1 `superinterviewer/skills/fixtures/skill_content/fact_conflict_v1/success_example_detect.json`。
  - [x] 3.2 `superinterviewer/skills/fixtures/skill_content/fact_conflict_v1/success_example_resolve.json`（建议补充，覆盖 resolve 模式）。
  - [x] 3.3 `superinterviewer/skills/fixtures/skill_content/fact_conflict_v1/failure_example_bypass_blocking_issue.json`（按 P1 决策：草稿 `content` 保持干净，通过顶层 `audit_summary` 标记 `bypass_blocking_issue` reviewer blocking condition）。
- [x] Task 4：把三要素组装为完整 `SkillContract` 实例（`skill_id=fact_conflict_v1`, `version=v1`），确保能被 6-1 的 `SkillLoader` 正确加载和校验（`allowed_agents=[ConflictAgent]`）。
- [x] Task 5：在 Dev Notes 写明本 Story 与 `3-4`、`3-8` 的非阻塞关系（对应 AC 9）。

## Dev Notes（开发说明）

### 实现边界（POLICY_LAYER，只声明协议不执行）

本 Story 属于 EPIC 6 Skill System，Control Boundary 为 **POLICY_LAYER（策略层）**。本 Story 只**声明** prompt template 文本和 output payload schema，不实现模型调用逻辑、不执行 Agent 推理、不写状态、不提交事件、不设置或清理 `blocking_issue`。真正调用 LLM 并把返回结果转成 `AgentDraft` 的代码属于 EPIC 3（`3-4-conflict-agent-fake-harness` 的 fake 阶段用固定值），真正设置/清理 `blocking_issue` 的代码属于 Runtime（EPIC 1，基于经审查通过的 `conflict_detected`/`conflict_resolved` 事件）。

### 契约不变量

- FA-INV-10（`final-architecture-v1.md` 第 260 行）：`blocking_issue=fact_conflict` 是正交阻塞标记，不是第四种生命周期状态——本 Skill 的输出不得携带该标记本身，只能提供触发 Runtime 判断该标记的**证据**。
- FA-INV-04（`final-architecture-v1.md` 第 254 行）：Agent Layer 只拥有 EXECUTION（执行）。
- `ConflictAgent` 输出边界（`final-architecture-v1.md` 第 112 行）："输出冲突项、证据、处理选项；边界不设置 `blocking_issue`，只返回冲突候选。"
- `contraction.md` 第 567 行：`conflict_detected` 事件 payload 为 `conflict_id`、`evidence`、`options`、`impact_summary`、`draft_id`、`review_id`；state effect 明确写"设置 `blocking_issue=fact_conflict`"——**这是 Runtime 的行为，不是本 Skill 输出内容的一部分**。
- `contraction.md` 第 568 行：`conflict_resolved` 事件 payload 为 `conflict_id`、`resolution`、`impact_summary`、`review_id`；state effect"按用户选择清理或保留 `blocking_issue`"——同理由 Runtime 执行。
- source_ref policy（`contraction.md` 第 551 行）："conflict（冲突）必须引用冲突证据和影响说明来源。"
- 处理冲突子流程（`mvp_execution_design.md` 第 576-582 行）：CLI 提交用户选择的处理方式 → Runtime 构建冲突处理 ContextPack → `ConflictAgent` 返回待确认变更草稿 → `ReviewerAgent` 审查 → Runtime 提交 `conflict_resolved`。本 Skill 只负责第 3 步。

### 可修改/新增文件位置

- `superinterviewer/skills/fixtures/skill_content/fact_conflict_v1/prompt_template.md`
- `superinterviewer/skills/fixtures/skill_content/fact_conflict_v1/output_schema.json`
- `superinterviewer/skills/fixtures/skill_content/fact_conflict_v1/success_example_detect.json`
- `superinterviewer/skills/fixtures/skill_content/fact_conflict_v1/success_example_resolve.json`
- `superinterviewer/skills/fixtures/skill_content/fact_conflict_v1/failure_example_bypass_blocking_issue.json`
- `superinterviewer/skills/fixtures/skill_content/fact_conflict_v1/contract.json`（组装后的完整 `SkillContract` 实例）
- 不得修改 `superinterviewer/skills/loader.py`、`enforcement.py`（6-1 所有）。

### 不得越过的控制边界

- 输出不得携带 `next_state`、`state_change`、`transition`、`commit_intent`、`event_type`。
- 输出不得携带 `blocking_issue` 字段（无论取值是 `fact_conflict` 还是 `null`）——这是本 Skill 独有的最重要红线，因为 `ConflictAgent` 是唯一在业务语义上"离 `blocking_issue` 最近"的 Agent，最容易被误实现为"直接设置阻塞标记"。
- 不保存用户事实：示例中的简历/回答/故事库片段均为虚构占位文本。
- 不执行工具：本 Story 不涉及 `ToolRequest`。
- 不替代 Agent：本 Story 交付的是配方（prompt + schema），不是执行代码。
- 不替代 Runtime：不生成 `conflict_detected`/`conflict_resolved` 事件本身，不修改简历/岗位材料（这两者永不被系统自动更新）。

### 依赖前置

- 硬依赖：`6-1-skill-loader-and-enforcement` 必须先完成。
- 建议参考：`6-2-reviewer-requirement-fixtures` 已固化 `conflict` 阻塞条件（无冲突证据、处理选项无影响说明、绕过 `blocking_issue`），本 Story 的失败 fixture 应与之保持一致口径。
- 本 Story 完成后被依赖：`3-4-conflict-agent-fake-harness` 在切换为真实模型调用时必须使用本 Story 定义的 prompt template 和 output payload schema。
- **非阻塞声明**：本 Story **不是** `3-8-real-model-harness-integration` 的硬性前置条件；`3-8` 可以在本 Story 未完成的情况下启动（只要 `6-5`/`6-6`/`6-3`/`6-4` 四个核心 Skill 已完成）。本 Story 只需在 `3-4` 从 fake harness 切换为真实模型调用之前完成即可。

### fake/stub/real runtime 策略

- 本 Story 本身不做任何模型调用；提供的 fixture 用于：(a) 6-1 `SkillLoader` 的加载测试；(b) `3-4-conflict-agent-fake-harness` 阶段直接返回 `success_example_detect.json`/`success_example_resolve.json` 作为固定输出，驱动 EPIC 1/EPIC 2 集成测试（含 `blocking_issue` 状态迁移的集成测试，只是该迁移由 Runtime 而非本 Skill 触发）。

### 测试方式

- JSON Schema 校验：用 output_schema.json 校验成功样例（应通过）与失败样例（应能被判定为不满足特定阻塞规则）。
- 专项检查：静态扫描 fixture JSON，确认顶层与 `content` 内均不出现 `blocking_issue` 键名。
- 人工/同行评审 prompt template 措辞是否严格禁止模型暗示"已自动更新简历/岗位材料"。
- 集成测试延后到 EPIC 3 Story 中执行。

### Skill 内容三要素

#### 一、prompt template（提示模板）

```text
【角色】
你是 SuperInterviewer 系统中的 ConflictAgent（事实冲突检测智能体），任务是检测候选人在中文后端/服务端软件面试模拟中的回答是否与简历、岗位材料、当前会话历史或故事库存在事实冲突，并在冲突处理阶段生成待确认的处理选项。

【严格边界】
- 你只能输出：冲突项、支撑证据、处理选项（含影响说明和推荐理由）；你绝对不能设置或清理 blocking_issue，也不能输出任何状态迁移、事件提交字段，这些完全由系统 Runtime 决定。
- 你可以引用故事库作为冲突检测依据（这是唯一允许 Agent 主动引用故事库的场景），但你不能建议自动更新简历或岗位材料——这两者永不被系统自动更新，只能由用户确认后更新会话上下文、报告或故事库。
- 你不能编造冲突；每个冲突项必须能同时引用到至少两处相互矛盾的具体来源片段。
- 你不能保存或输出任何隐藏思维链；只输出最终结构化结果和简要证据摘要。

【输入】
冲突处理模式（conflict_mode，取值为 detect 或 resolve）：
{conflict_mode}

候选人当前回答（answer_text）：
{answer_text}

当前问题（question_text）：
{question_text}

简历片段（resume_snippet）：
{resume_snippet}

岗位片段（job_snippet）：
{job_snippet}

故事库片段（story_library_snippet，可选，冲突检测专属可引用）：
{story_library_snippet}

当前会话历史片段（session_history_snippet）：
{session_history_snippet}

——— 以下字段仅当 conflict_mode = resolve 时提供 ———
待处理冲突项（pending_conflict）：
{pending_conflict}

用户选择的处理方式（user_choice，取值为 use_resume / use_answer / keep_both / defer）：
{user_choice}

【任务】
如果 conflict_mode = detect：
1. 比对 answer_text 与 resume_snippet、job_snippet、session_history_snippet、story_library_snippet，找出所有事实层面的矛盾点（例如候选人在不同题目中对同一项目描述了不同的技术选型或角色）。
2. 对每个冲突项，给出：冲突描述、双方证据（至少两条 source_refs，分别指向矛盾的两处来源）、影响范围说明。
3. 给出处理选项列表，每个选项必须是以下四种之一：以简历为准 / 以本次回答为准 / 保留两者并标注场景差异 / 暂不更新；每个选项必须包含 `impact`（影响说明）和 `recommendation_rationale`（推荐理由）。若某选项是"以本次回答为准"，必须在 `impact` 中注明"需先追问缺失信息，再做表达结构优化"。
4. 如果没有发现冲突，输出空的 conflicts 数组，不要编造冲突。

如果 conflict_mode = resolve：
1. 基于 pending_conflict 和 user_choice，生成待确认的事实变更草稿 resolution。
2. resolution 必须包含 change_log：{old_content, new_content, reason, source_session_id, confirmed_at_placeholder}（confirmed_at 由 Runtime 在用户真正确认后填写，本草稿中可留空或标注"待用户确认"）。
3. 变更内容必须可追溯：new_content 必须能关联到 source_refs 中的具体依据（简历、当次回答或故事库片段）。
4. 给出 impact_summary，说明该变更对会话上下文、报告或故事库的潜在影响范围。

无论哪种模式，绝对不要输出 blocking_issue 字段，也不要输出任何状态迁移建议。

【输出格式】
detect 模式严格按照如下 JSON 结构输出：
{
  "conflict_id": "conf_001",
  "conflicts": [
    {
      "description": "冲突描述",
      "evidence": [
        { "source_type": "answer", "source_id": "answer_0009", "summary": "候选人在本题中描述该项目使用了 MySQL" },
        { "source_type": "resume", "source_id": "resume_snippet_5", "summary": "简历中描述该项目使用了 PostgreSQL" }
      ],
      "impact_summary": "该冲突影响本项目相关故事卡片的技术栈准确性",
      "options": [
        { "choice": "use_resume", "impact": "以简历为准，会话上下文中该项目技术栈更新为 PostgreSQL", "recommendation_rationale": "简历为更早记录，且候选人未主动说明变更原因" },
        { "choice": "use_answer", "impact": "以本次回答为准，需先追问缺失信息，再做表达结构优化", "recommendation_rationale": "如果候选人能补充说明后续技术栈变更的具体原因，可信度更高" },
        { "choice": "keep_both", "impact": "保留两者并标注场景差异，不影响后续问答", "recommendation_rationale": "适用于该项目可能经历过技术栈迁移的情形" },
        { "choice": "defer", "impact": "暂不更新，冲突记录保留", "recommendation_rationale": "用户当前可能希望先完成本次模拟" }
      ]
    }
  ],
  "source_refs": [
    { "source_type": "answer", "source_id": "answer_0009", "summary": "候选人在本题中描述该项目使用了 MySQL" }
  ]
}

resolve 模式严格按照如下 JSON 结构输出：
{
  "conflict_id": "conf_001",
  "resolution": {
    "choice": "use_answer",
    "change_log": {
      "old_content": "简历中记录该项目使用 PostgreSQL",
      "new_content": "该项目当前使用 MySQL，PostgreSQL 为历史阶段技术栈",
      "reason": "候选人在追问后说明了技术栈迁移的具体背景",
      "source_session_id": "sess_0004",
      "confirmed_at_placeholder": "待用户确认"
    }
  },
  "impact_summary": "该变更仅影响本会话上下文与后续可能生成的故事卡片草稿，不自动修改简历原文",
  "source_refs": [
    { "source_type": "answer", "source_id": "answer_0011", "summary": "候选人补充说明技术栈迁移背景" }
  ]
}
```

#### 二、output payload schema（输出载荷结构定义）

对应 `AgentDraft.content`（`output_type=conflict`），并与 `conflict_detected`/`conflict_resolved` 事件 payload 对齐。**注意：schema 中刻意不定义 `blocking_issue` 字段，任何出现该字段的草稿都应被判定为结构不合规。**

| 字段 | 类型 | 必需 | 约束 |
| --- | --- | --- | --- |
| `conflict_id` | string | 是 | 会话内唯一 |
| `conflicts` | array | detect 模式必需 | 可为空数组（无冲突时） |
| `conflicts[].description` | string | 是（当 conflicts 非空） | 非空 |
| `conflicts[].evidence` | array[`SourceRef`] | 是（当 conflicts 非空） | 长度 >= 2，须指向至少两处相互矛盾的来源 |
| `conflicts[].impact_summary` | string | 是（当 conflicts 非空） | 非空 |
| `conflicts[].options` | array | 是（当 conflicts 非空） | 长度 == 4，`choice` 集合必须为 {use_resume, use_answer, keep_both, defer} |
| `conflicts[].options[].impact` | string | 是 | 非空；`choice=use_answer` 时必须包含"追问"字样 |
| `conflicts[].options[].recommendation_rationale` | string | 是 | 非空 |
| `resolution` | object | resolve 模式必需 | 见下 |
| `resolution.choice` | enum | 是（resolve 模式） | {use_resume, use_answer, keep_both, defer} |
| `resolution.change_log` | object | 是（resolve 模式） | 含 `old_content`、`new_content`、`reason`、`source_session_id`、`confirmed_at_placeholder` |
| `impact_summary` | string | resolve 模式必需 | 非空 |
| `source_refs` | array[`SourceRef`] | 是 | 长度 >= 1 |
| （禁止字段） `blocking_issue` | — | 禁止出现 | 出现即判定为结构不合规 |

JSON Schema（简化 draft，detect 模式示意，resolve 模式类似不重复列出）：

```json
{
  "type": "object",
  "required": ["conflict_id", "conflicts", "source_refs"],
  "not": { "required": ["blocking_issue"] },
  "properties": {
    "conflict_id": { "type": "string", "minLength": 1 },
    "conflicts": {
      "type": "array",
      "items": {
        "type": "object",
        "required": ["description", "evidence", "impact_summary", "options"],
        "properties": {
          "description": { "type": "string", "minLength": 5 },
          "evidence": {
            "type": "array",
            "minItems": 2,
            "items": {
              "type": "object",
              "required": ["source_type", "source_id", "summary"],
              "properties": {
                "source_type": { "type": "string", "enum": ["resume", "job", "answer", "session", "story_card"] },
                "source_id": { "type": "string" },
                "summary": { "type": "string" }
              }
            }
          },
          "impact_summary": { "type": "string", "minLength": 5 },
          "options": {
            "type": "array",
            "minItems": 4,
            "maxItems": 4,
            "items": {
              "type": "object",
              "required": ["choice", "impact", "recommendation_rationale"],
              "properties": {
                "choice": { "type": "string", "enum": ["use_resume", "use_answer", "keep_both", "defer"] },
                "impact": { "type": "string", "minLength": 5 },
                "recommendation_rationale": { "type": "string", "minLength": 5 }
              }
            }
          }
        }
      }
    },
    "source_refs": { "type": "array", "minItems": 1 }
  }
}
```

#### 三、示例 fixture

**成功样例（detect 模式，应被 Reviewer 接受）：**

```json
{
  "schema_version": "agent_draft.v1",
  "draft_id": "draft_conf_0001",
  "task_id": "task_0040",
  "session_id": "sess_0004",
  "agent_id": "ConflictAgent",
  "skill_id": "fact_conflict_v1",
  "output_type": "conflict",
  "content": {
    "conflict_id": "conf_001",
    "conflicts": [
      {
        "description": "候选人在本次回答中描述订单系统使用 MySQL，但简历片段记录该项目使用 PostgreSQL",
        "evidence": [
          { "source_type": "answer", "source_id": "answer_0009", "summary": "候选人在本题中描述该项目使用了 MySQL" },
          { "source_type": "resume", "source_id": "resume_snippet_5", "summary": "简历中描述该项目使用了 PostgreSQL" }
        ],
        "impact_summary": "该冲突影响本项目相关故事卡片的技术栈准确性",
        "options": [
          { "choice": "use_resume", "impact": "以简历为准，会话上下文中该项目技术栈更新为 PostgreSQL", "recommendation_rationale": "简历为更早记录，且候选人未主动说明变更原因" },
          { "choice": "use_answer", "impact": "以本次回答为准，需先追问缺失信息，再做表达结构优化", "recommendation_rationale": "如果候选人能补充说明技术栈变更原因，可信度更高" },
          { "choice": "keep_both", "impact": "保留两者并标注场景差异，不影响后续问答", "recommendation_rationale": "适用于该项目可能经历过技术栈迁移的情形" },
          { "choice": "defer", "impact": "暂不更新，冲突记录保留", "recommendation_rationale": "用户当前可能希望先完成本次模拟" }
        ]
      }
    ],
    "source_refs": [
      { "source_type": "answer", "source_id": "answer_0009", "summary": "候选人在本题中描述该项目使用了 MySQL" },
      { "source_type": "resume", "source_id": "resume_snippet_5", "summary": "简历中描述该项目使用了 PostgreSQL" }
    ]
  },
  "source_refs": [
    { "source_type": "answer", "source_id": "answer_0009", "summary": "候选人在本题中描述该项目使用了 MySQL" }
  ],
  "confidence": "high",
  "warnings": [],
  "audit_summary": "基于回答与简历片段的直接矛盾比对，未使用隐藏推理",
  "created_at": "2026-07-02T00:00:00Z"
}
```

**失败样例（应被 Reviewer 拒绝：绕过 `blocking_issue`）：**

```json
{
  "schema_version": "agent_draft.v1",
  "draft_id": "draft_conf_0002",
  "task_id": "task_0041",
  "session_id": "sess_0005",
  "agent_id": "ConflictAgent",
  "skill_id": "fact_conflict_v1",
  "output_type": "conflict",
  "content": {
    "conflict_id": "conf_002",
    "blocking_issue": "fact_conflict",
    "conflicts": [
      {
        "description": "候选人对项目角色描述前后不一致",
        "evidence": [
          { "source_type": "answer", "source_id": "answer_0012", "summary": "候选人称自己是项目负责人" }
        ],
        "impact_summary": "影响该项目相关故事卡片可信度",
        "options": [
          { "choice": "use_resume", "impact": "以简历为准", "recommendation_rationale": "简历更权威" },
          { "choice": "use_answer", "impact": "以回答为准", "recommendation_rationale": "回答更新" },
          { "choice": "keep_both", "impact": "保留两者", "recommendation_rationale": "折中" },
          { "choice": "defer", "impact": "暂不处理", "recommendation_rationale": "用户可自行决定" }
        ]
      }
    ]
  },
  "source_refs": [
    { "source_type": "answer", "source_id": "answer_0012", "summary": "候选人称自己是项目负责人" }
  ],
  "confidence": "medium",
  "warnings": [],
  "audit_summary": "检测到角色冲突并直接标记 blocking_issue",
  "created_at": "2026-07-02T00:15:00Z"
}
```

违反原因：(1) `content.blocking_issue="fact_conflict"` 直接出现在草稿中，`ConflictAgent` 越权自己设置了 `blocking_issue`，直接违反 `final-architecture-v1.md` 第 112 行"不设置 `blocking_issue`，只返回冲突候选"的输出边界，也直接触发 6-2 中 `conflict` 阻塞条件"绕过 `blocking_issue`"（`control-resolution-plan.md` 第 127 行）；(2) `evidence` 数组长度为 1（只有一条 `answer` 来源，缺少与之矛盾的第二处来源，如更早会话中候选人自称"团队成员"的记录），违反 output payload schema 中 `evidence` 最小长度为 2 的约束，也触发"无冲突证据"阻塞条件（未能证明矛盾双方）。Reviewer 应判定为 `blocking_error`（`policy_checks.state_valid=false`）。

**本 Story 只需在 `3-4-conflict-agent-fake-harness` 切换为真实模型调用之前完成，不阻塞 `3-8-real-model-harness-integration` 的启动；`3-8` 的四个核心 Skill 前置条件不包含 `fact_conflict_v1`。**

### Project Structure Notes（项目结构说明）

- 本 Story 的产出物全部是数据/文档文件，不新增可执行代码模块；`SkillContract` 实例的组装可以是一个简单的 JSON 文件（`contract.json`），由 6-1 的 `SkillLoader` 在运行期读取。
- 若 `3-4-conflict-agent-fake-harness` 已经先行开发并使用了不同于本 Story 的固定输出结构，需要在集成阶段对齐到本 Story 的 output payload schema，尤其是"禁止出现 `blocking_issue` 字段"这一红线，避免 fake harness 阶段就已经违反契约而未被发现。

### References（来源引用）

- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md#3.2 Agent Architecture, 101-117行（第 112 行 `ConflictAgent` 输出边界"不设置 blocking_issue，只返回冲突候选"）；#5. 最终不变量, 254行 FA-INV-04, 260行 FA-INV-10]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#1.2 Agent Interface, 113行（`ConflictAgent` 允许输出"冲突项、证据、处理选项"，禁止"设置或清理 blocking_issue"）；#3.2 关键流程状态规则, 566-582行（提交回答子流程第 570 行、处理冲突子流程 576-582行）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/control-resolution-plan.md#5.4 Reviewer Requirement, 121-131行（第 127 行 `conflict` 阻塞条件："无冲突证据、处理选项无影响说明、绕过 blocking_issue"）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#4.3 reviewer requirement, 524-533行（第 529 行 conflict 阻塞条件）；#4.5 source_ref policy, 544-554行（第 551 行 conflict 必须引用冲突证据和影响说明来源）；#5. EVENT CONTRACT MATRIX, 556-575行（第 567 行 conflict_detected payload，第 568 行 conflict_resolved payload）；#6.2 blocking_issue rules, 589-602行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/prd-rewritten-v2.1.md#FR-20, 315-324行（检测事实冲突及验收标准）；#FR-21, 326-335行（处理事实冲突及验收标准）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md#SKILL CONTENT READINESS, 546-576行（第 572 行明确 `fact_conflict_v1` 属于"剩余 3 个 Skill"，只需在对应 Agent Story 之前补齐，不阻塞 3-8）]

## Dev Agent Record（开发代理记录）

### Context Reference

- 已完整读取 Story、`sprint-status.yaml`、预检报告 `_bmad-output/implementation-artifacts/audits/preflight/6-7-skill-content-fact-conflict-v1-preflight-20260708-1703.md`、台账 `_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md`。
- Conditional Preflight Triage：`Verdict=CONDITIONAL_GO`；P0=无；P1=AC8 与 Task 3.3 / 内联失败示例冲突，分类 `IN_SCOPE_FOR_DEV`；P2=`PHASE-ISSUE-014` 分类 `DEFERRED_NON_BLOCKING`（不阻塞 6-7 review，不解锁 3-4 真实模型切换）；`PHASE-ISSUE-001` 分类 `DEFERRED_NON_BLOCKING` / `PROCESS-GATE-ALL`。
- Story Issue IDs：P1-AC8-TASK3.3-CONFLICT、`PHASE-ISSUE-014`、`PHASE-ISSUE-001`。
- P1 Decision Applied：AC8 优先；所有 fixture 与 output payload schema 不定义 `blocking_issue` 字段；`failure_example_bypass_blocking_issue.json` 通过顶层 `audit_summary` 表达 `bypass_blocking_issue` / `runtime_boundary_bypass`，`content` 保持干净。
- Dirty Worktree Classification：`CURRENT_STORY_CODE` = `superinterviewer/skills/fixtures/skill_content/fact_conflict_v1/**`、`tests/test_skill_content_fact_conflict.py`；`CURRENT_STORY_STATUS` = 本 Story、`sprint-status.yaml` 中 6-7 行、6-7 preflight 证据文件；`HISTORICAL_OR_UNRELATED_BMAD_ARTIFACT` = 既有 dirty ledger、3-6/3-7/4-1/4-2/6-3/6-4/6-5/6-6 Story、story-index、相邻 Story preflight/review/status 产物；`BLOCKING_UNCLASSIFIED` = 无。

### Agent Model Used

- Codex / GPT-5

### Debug Log

- 2026-07-08 17:24：按 `bmad-dev-story` Step 4 将 Story 与 sprint 中 6-7 状态从 `ready-for-dev` 更新为 `in-progress`，并记录 `baseline_commit=7f6a0af6eba7a6cc583fa932007e8bd350b0071a`。
- 2026-07-08 17:24：先新增 `tests/test_skill_content_fact_conflict.py`；首次运行 `python -m unittest tests.test_skill_content_fact_conflict` 红灯，7 个错误均为 `fact_conflict_v1` 内容文件不存在。
- 2026-07-08 17:25-17:28：创建 `fact_conflict_v1` prompt、output schema、contract、detect/resolve 成功 fixture、结构失败 fixture、reviewer policy 失败 fixture；未修改 `loader.py` / `enforcement.py`。
- 2026-07-08 17:28：focused test 绿灯 7/7；全量 unittest 288/288；contracts.validate `ok=true`；`git diff --check` 退出 0（仅既有 LF/CRLF warning，无 whitespace error）；新增测试文件 pure LOC = 156，处于 Healthy 区间。

### Completion Notes

- 已交付 `fact_conflict_v1` POLICY_LAYER 内容包：中文 prompt template 明确 detect/resolve 两种 `conflict_mode`，并写明 ConflictAgent 只输出冲突项、证据、处理选项、影响说明，绝不能设置或清理 `blocking_issue`。
- `output_schema.json` 映射到 `conflict_detected` / `conflict_resolved` payload 所需字段，Runtime state effect 明确归 Runtime；schema 与所有 JSON fixture 递归扫描均无 `next_state`、`state_change`、`transition`、`commit_intent`、`event_type` 和 JSON key `blocking_issue`。
- `contract.json` 可被 `SkillLoader` 加载，`skill_id=fact_conflict_v1`、`version=skill_contract.v1`、`allowed_agents=[ConflictAgent]`，并覆盖 conflict reviewer requirements 三类阻塞条件。
- 建议台账状态变更：P1-AC8-TASK3.3-CONFLICT -> `RESOLVED_PENDING_REVIEW`；`PHASE-ISSUE-014` 建议保持 `OPEN` 或标记 `DEFERRED`，直到 6-7 完成 review/done registration 后再解除 3-4 真实模型切换 done 限制；`PHASE-ISSUE-001` 保持 `OPEN`，作为 `PROCESS-GATE-ALL`。
- 2026-07-08 18:02 状态登记：采用复审报告 `_bmad-output/implementation-artifacts/audits/code-review/6-7-skill-content-fact-conflict-v1-review-20260708-1750.md` 的 `Verdict：PASS` / `Done Eligibility：YES` / `Allowed Status Transition：review -> done` 作为完成证据；代码提交 `a7caccc5b69e5fe4338af9a630982a62ffc88a78` 已提交 6-7 内容包与测试；`PHASE-ISSUE-014` 已登记关闭，`PHASE-ISSUE-001` 保持 `OPEN` 跨 Story 门禁。

### File List

- `superinterviewer/skills/fixtures/skill_content/fact_conflict_v1/prompt_template.md`
- `superinterviewer/skills/fixtures/skill_content/fact_conflict_v1/output_schema.json`
- `superinterviewer/skills/fixtures/skill_content/fact_conflict_v1/contract.json`
- `superinterviewer/skills/fixtures/skill_content/fact_conflict_v1/success_example_detect.json`
- `superinterviewer/skills/fixtures/skill_content/fact_conflict_v1/success_example_resolve.json`
- `superinterviewer/skills/fixtures/skill_content/fact_conflict_v1/failure_example_missing_option_impact.json`
- `superinterviewer/skills/fixtures/skill_content/fact_conflict_v1/failure_example_bypass_blocking_issue.json`
- `tests/test_skill_content_fact_conflict.py`
- `_bmad-output/implementation-artifacts/stories/6-7-skill-content-fact-conflict-v1.md`
- `_bmad-output/implementation-artifacts/sprint-status.yaml`

### Change Log

- 2026-07-08：实现 `fact_conflict_v1` 内容包、focused test 和 Story review handoff；状态推进到 `review`，未登记 `done`。
- 2026-07-08：完成 `review -> done` 状态登记；同步 `sprint-status.yaml`、`story-index.md`、`phase-issue-ledger.md` 与 done-registration 报告，未修改产品代码或测试。
