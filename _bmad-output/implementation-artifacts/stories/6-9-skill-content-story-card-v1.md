---
baseline_commit: 318f594f73049d09f6e7b4c04c272bcffd47f791
---

# Story 6-9: story_card_v1 Skill 内容定义（StoryAgent 故事卡片草稿与合并建议：prompt template + output payload schema + fixture）

Status: done

## Story

作为 `StoryAgent` 的开发者与后续真实模型接入的负责人，
我希望 `story_card_v1` 这个内置 `SkillContract`（技能契约）的三要素——中文 prompt template（提示模板）、output payload schema（输出载荷结构）、成功/失败示例 fixture——被明确定义并落地为可直接使用的文档和数据文件，
以便 `StoryAgent` 在切换为真实模型调用时，能直接拿到一份符合 PRD 业务约束（FR-27：维护待沉淀素材池；FR-28：生成和合并故事卡片）和契约约束（`story_candidate_added`/`story_card_upserted` 事件 payload）的、经过审查设计的 Skill 内容，而不必现场臆造 prompt 或输出结构。

**本 Story 属于剩余 3 个 Skill（`fact_conflict_v1`、`report_generation_v1`、`story_card_v1`）之一，不是 `3-8-real-model-harness-integration` 的硬性前置条件。** 按 `epics_v2-1.md`"SKILL CONTENT READINESS"一节（第 572 行）的明确划分，本 Story 只需在 `3-7-story-agent-fake-harness` 从 fake harness 切换为真实模型调用**之前**完成，不阻塞 `3-8`。

## Acceptance Criteria（验收标准）

1. 提供完整可用的中文 prompt template 文本（非伪代码、非占位描述），包含变量占位符（如 `{answer_excerpt_pool}`、`{project_profile_context}`、`{existing_story_cards}`、`{story_mode}`），可直接被 `AgentHarness.run` 在渲染变量后发给模型使用。模板需同时覆盖"生成新故事候选/卡片"（`story_candidate_added`/新建 `story_card_upserted`）与"合并更新已有卡片"两种模式，通过 `{story_mode}`（`new` / `merge`）区分。
2. prompt template 必须明确写出 FR-27 待沉淀素材约束（`prd-rewritten-v2.1.md` 第 396-404 行）：
   - 只把综合评分 `>= 3.5/5` 且包含项目相关信息的回答片段纳入待沉淀素材池；不要求单个问题同时包含项目经历、技术细节和业务结果。
   - 待沉淀素材可跨多个模拟面试会话汇总到同一项目；素材来源必须标注精确到会话 + 题目编号。
   - 跨会话汇总素材时，如果同一项目事实存在冲突，进入冲突处理模式（本 Skill 只需在发现冲突时通过 `warnings` 标注，不得自行决定如何处理冲突，也不得在冲突未解决时继续生成故事卡片正文）。
3. prompt template 必须明确写出 FR-28 生成合并约束（`prd-rewritten-v2.1.md` 第 406-416 行）：
   - 去重规则：项目档案 + 故事主题 = 一张主故事卡片。
   - **自动生成的故事卡片必须标记为 `unreviewed`（未核对）**——这是本 Skill 最核心的红线。
   - 如果新素材和已有故事卡片主题重合但内容更完整，系统合并更新已有卡片；合并时归档旧版本并记录变更日志。
   - 主题重复风险不阻塞保存，只写入故事卡片变更日志（`merge` 模式下若检测到主题重复但非同一项目档案，应在 `warnings`/`change_log` 中标注，不阻塞）。
   - 故事卡片正文如果与已有故事卡片事实冲突，阻塞保存并进入冲突处理模式（本 Skill 检测到该情形时必须在 `warnings` 中明确标注"事实冲突未处理"，不得强行输出合并结果）。
4. prompt template 必须明确写出 `StoryAgent` 输出边界（`final-architecture-v1.md` 第 114 行、`mvp_execution_design.md` 第 115 行）：只能输出"故事卡片草稿、合并建议"/"未核对故事卡片草稿、合并建议"；**不能写可信故事视图，默认必须是 `unreviewed`**——`StoryAgent` 绝不能在输出中把 `unreviewed` 设为 `false`；只有用户确认后由 Runtime 提交 `story_card_confirmed` 才能进入可信视图。
5. 提供 output payload schema（JSON Schema 或等价字段表），字段必须能映射到：
   - `AgentDraft.content`（`output_type=story_card`）。
   - `story_candidate_added` 事件 payload：`candidate_id`、`source_session_id`、`question_id`（`contraction.md` 第 572 行）。
   - `story_card_upserted` 事件 payload：`card_id`、`candidate_id`、`unreviewed=true`（`contraction.md` 第 573 行）。
   - schema 必须包含 `unreviewed` 字段且**类型/约束层面强制固定为 `true`**（不允许模型输出 `false`）；包含 `merge_info`（`merge` 模式下的合并说明、`change_log`、主题重复标注）。
6. 提供至少 1 个成功示例 fixture（建议覆盖 `new` 模式）：完整、可解析、满足 AC 2-5 全部约束的 `AgentDraft` JSON。
7. 提供至少 1 个应被 Reviewer 拒绝的失败示例 fixture，命中 6-2 中 `story_card` 的阻塞条件之一（未标记 `unreviewed`、无来源会话和题号、事实冲突未处理），并在 fixture 旁标注具体触发的阻塞条件（对应 `control-resolution-plan.md` 第 130 行）。
8. output payload schema 与所有 fixture 均不得包含禁用字段 `next_state`、`state_change`、`transition`、`commit_intent`、`event_type`，也不得出现 `unreviewed=false`。
9. Dev Notes 中明确写出："本 Story 只需在 `3-7-story-agent-fake-harness` 切换为真实模型调用之前完成，不阻塞 `3-8-real-model-harness-integration` 的启动；`3-8` 的四个核心 Skill 前置条件不包含 `story_card_v1`。"

## Tasks / Subtasks（任务/子任务）

- [x] Task 1：编写 `story_card_v1` 中文 prompt template（对应 AC 1-4）
  - [x] 1.1 落地到 `superinterviewer/skills/fixtures/skill_content/story_card_v1/prompt_template.md`。
  - [x] 1.2 模板内清楚区分 `new`（新建候选/卡片）与 `merge`（合并更新已有卡片）两种 `story_mode` 分支提示文本。
  - [x] 1.3 显式加入"`unreviewed` 必须为 `true`，绝不能自己标记为已核对"的红线声明，措辞需与 `final-architecture-v1.md` 第 114 行一致。
- [x] Task 2：定义 output payload schema（对应 AC 5、8）
  - [x] 2.1 落地到 `superinterviewer/skills/fixtures/skill_content/story_card_v1/output_schema.json`。
  - [x] 2.2 交叉核对字段与 `story_candidate_added`/`story_card_upserted` 事件 payload 一致；在 schema 中用枚举/常量约束把 `unreviewed` 锁定为 `true`。
- [x] Task 3：编写成功与失败示例 fixture（对应 AC 6、7）
  - [x] 3.1 `superinterviewer/skills/fixtures/skill_content/story_card_v1/success_example_new.json`。
  - [x] 3.2 `superinterviewer/skills/fixtures/skill_content/story_card_v1/success_example_merge.json`（建议补充，覆盖合并模式）。
  - [x] 3.3 `superinterviewer/skills/fixtures/skill_content/story_card_v1/failure_example_unreviewed_missing.json`（未标记 `unreviewed` 或 `unreviewed=false`）。
- [x] Task 4：把三要素组装为完整 `SkillContract` 实例（`skill_id=story_card_v1`, `version=v1`），确保能被 6-1 的 `SkillLoader` 正确加载和校验（`allowed_agents=[StoryAgent]`）。
- [x] Task 5：在 Dev Notes 写明本 Story 与 `3-7`、`3-8` 的非阻塞关系（对应 AC 9）。

## Dev Notes（开发说明）

### 实现边界（POLICY_LAYER，只声明协议不执行）

本 Story 属于 EPIC 6 Skill System，Control Boundary 为 **POLICY_LAYER（策略层）**。本 Story 只**声明** prompt template 文本和 output payload schema，不实现模型调用逻辑、不执行 Agent 推理、不写状态、不提交事件、不把故事卡片标记为已核对/可信。真正调用 LLM 并把返回结果转成 `AgentDraft` 的代码属于 EPIC 3（`3-7-story-agent-fake-harness` 的 fake 阶段用固定值），真正把 `unreviewed` 变为 `false`（进入可信视图）的动作只能由用户显式确认后经 Runtime 提交的 `story_card_confirmed` 事件触发，不属于本 Skill 或 `StoryAgent` 的职责范围。

### 契约不变量

- FA-INV-04（`final-architecture-v1.md` 第 254 行）：Agent Layer 只拥有 EXECUTION（执行）。
- `StoryAgent` 输出边界（`final-architecture-v1.md` 第 114 行）："输出故事卡片草稿、合并建议；边界不写可信故事视图，默认 `unreviewed`。"
- `mvp_execution_design.md` 第 115 行：`StoryAgent` 允许输出"未核对故事卡片草稿、合并建议"，禁止输出"写可信故事视图"。
- `contraction.md` 第 573 行：`story_card_upserted` 事件 payload 含 `unreviewed=true`；state effect"写入或合并故事卡片，自动内容默认 `unreviewed`"。
- `contraction.md` 第 574 行：`story_card_confirmed` 事件 payload 含 `confirmed_by`、`confirmed_at`；state effect"用户确认后进入可信视图"——**这是唯一能让故事卡片脱离 `unreviewed` 状态的事件，且触发源是"用户确认"，不是 `StoryAgent`**。
- source_ref policy（`contraction.md` 第 553 行）："story_card（故事卡片）必须引用来源会话和题号。"
- 沉淀故事卡片子流程（`mvp_execution_design.md` 第 592-597 行）：只允许从 `completed` 会话或报告候选中提取 → `StoryAgent` 返回 `story_card` 草稿 → `ReviewerAgent` 审查来源会话、题号、冲突状态和 `unreviewed` 标记 → Runtime 提交 `story_card_upserted`，自动内容默认 `unreviewed` → 用户确认后才提交 `story_card_confirmed`。本 Skill 只负责第 2 步。

### 可修改/新增文件位置

- `superinterviewer/skills/fixtures/skill_content/story_card_v1/prompt_template.md`
- `superinterviewer/skills/fixtures/skill_content/story_card_v1/output_schema.json`
- `superinterviewer/skills/fixtures/skill_content/story_card_v1/success_example_new.json`
- `superinterviewer/skills/fixtures/skill_content/story_card_v1/success_example_merge.json`
- `superinterviewer/skills/fixtures/skill_content/story_card_v1/failure_example_unreviewed_missing.json`
- `superinterviewer/skills/fixtures/skill_content/story_card_v1/contract.json`（组装后的完整 `SkillContract` 实例）
- 不得修改 `superinterviewer/skills/loader.py`、`enforcement.py`（6-1 所有）。

### 不得越过的控制边界

- 输出不得携带 `next_state`、`state_change`、`transition`、`commit_intent`、`event_type`。
- 输出中 `unreviewed` 字段只能是 `true`，绝不能出现 `unreviewed=false` 或 `confirmed_by`/`confirmed_at` 等只应出现在 `story_card_confirmed` 事件中的字段——这是本 Skill 独有的最重要红线，与 6-7 中"绝不能携带 `blocking_issue`"性质相同：都是防止 Agent 越权代替用户/Runtime 做最终确认判断。
- 不保存用户事实：示例中的回答片段、项目档案均为虚构占位文本。
- 不执行工具：本 Story 不涉及 `ToolRequest`。
- 不替代 Agent：本 Story 交付的是配方（prompt + schema），不是执行代码。
- 不替代 Runtime：不生成 `story_candidate_added`/`story_card_upserted` 事件本身，不判断"当前会话是否已 `completed`"（前置条件校验属于 Runtime `StateGuard`）。

### 依赖前置

- 硬依赖：`6-1-skill-loader-and-enforcement` 必须先完成。
- 建议参考：`6-2-reviewer-requirement-fixtures` 已固化 `story_card` 阻塞条件（未标记 `unreviewed`、无来源会话和题号、事实冲突未处理），本 Story 的失败 fixture 应与之保持一致口径。
- 本 Story 完成后被依赖：`3-7-story-agent-fake-harness` 在切换为真实模型调用时必须使用本 Story 定义的 prompt template 和 output payload schema。
- **非阻塞声明**：本 Story **不是** `3-8-real-model-harness-integration` 的硬性前置条件；`3-8` 可以在本 Story 未完成的情况下启动。本 Story 只需在 `3-7` 从 fake harness 切换为真实模型调用之前完成即可。

### fake/stub/real runtime 策略

- 本 Story 本身不做任何模型调用；提供的 fixture 用于：(a) 6-1 `SkillLoader` 的加载测试；(b) `3-7-story-agent-fake-harness` 阶段直接返回 `success_example_new.json`/`success_example_merge.json` 作为固定输出，驱动 EPIC 1/EPIC 2 集成测试。

### 测试方式

- JSON Schema 校验：用 output_schema.json 校验成功样例（应通过）与失败样例（应能被判定为不满足特定阻塞规则）。
- 专项检查：静态扫描 fixture JSON，确认 `unreviewed` 恒为 `true`，且不出现 `confirmed_by`/`confirmed_at` 字段。
- 人工/同行评审 prompt template 是否严格禁止模型把故事卡片标记为已核对。
- 集成测试延后到 EPIC 3 Story 中执行。

### Skill 内容三要素

#### 一、prompt template（提示模板）

```text
【角色】
你是 SuperInterviewer 系统中的 StoryAgent（故事沉淀智能体），任务是从候选人在中文后端/服务端软件工程模拟面试中的高质量回答片段中提炼项目故事候选，生成故事卡片草稿，或在检测到主题重合时生成合并建议。

【严格边界】
- 你只能输出：故事候选/故事卡片草稿、合并建议；你绝对不能把故事卡片标记为已核对或可信（unreviewed 必须始终为 true），也不能输出任何状态迁移、事件提交字段，这些完全由系统 Runtime 和用户确认决定。
- 你只能纳入综合评分 >= 3.5/5 且包含项目相关信息的回答片段；不要求单个问题同时包含项目经历、技术细节和业务结果，可跨题目、跨会话汇总同一项目的素材。
- 每条素材的来源必须精确标注到会话 ID 和题目编号，不得只给出模糊描述。
- 如果你在汇总素材或对比已有故事卡片时发现事实冲突（例如同一项目在不同素材中的角色、技术栈描述不一致），你必须在 warnings 中明确标注"事实冲突未处理"，并且不得继续生成该项目的完整故事卡片正文（只能输出到检测冲突为止的部分，或标注为待冲突处理后再生成）。
- 你不能保存或输出任何隐藏思维链；只输出最终结构化结果。

【输入】
故事处理模式（story_mode，取值为 new 或 merge）：
{story_mode}

候选回答素材池（answer_excerpt_pool，每条含会话 ID、题号、回答摘要、综合评分）：
{answer_excerpt_pool}

项目档案上下文（project_profile_context，如有）：
{project_profile_context}

已有故事卡片列表（existing_story_cards，用于去重和合并判断）：
{existing_story_cards}

【任务】
如果 story_mode = new：
1. 从 answer_excerpt_pool 中筛选综合评分 >= 3.5/5 且包含项目相关信息的素材，按项目维度归组。
2. 对每个项目归组，检查是否与 existing_story_cards 中已有卡片的"项目档案 + 故事主题"重合；若不重合，生成新的 story_candidate 和对应的 story_card 草稿。
3. 故事卡片草稿必须包含：故事主题（自动生成）、项目背景摘要、关键实现、难点与取舍、结果指标（如有）、关联考点、来源引用（精确到会话+题号）。
4. 输出中 unreviewed 字段必须固定为 true。
5. 若检测到跨会话素材存在事实冲突（如同一项目的技术栈描述不一致），在 warnings 中标注"事实冲突未处理"，并只输出到冲突检测为止的候选信息，不生成完整卡片正文。

如果 story_mode = merge：
1. 判断新素材归组后的项目主题是否与 existing_story_cards 中某张卡片的"项目档案 + 故事主题"重合。
2. 若重合且新素材内容更完整，生成合并建议 merge_info，包含：目标卡片 ID、合并后新增内容摘要、change_log（旧版本摘要、新版本摘要、变更原因、来源会话）。
3. 若发现主题重复但不属于同一项目档案（重复风险而非确定重复），在 warnings 中标注该风险，但不阻塞输出（不阻塞保存，只写入变更日志，由 Runtime 决定如何处理该提示）。
4. 若合并后的卡片正文与已有卡片存在事实冲突，必须在 warnings 中标注"事实冲突未处理"，不得强行输出合并后的完整正文。
5. 输出中 unreviewed 字段必须固定为 true。

【输出格式】
new 模式严格按照如下 JSON 结构输出：
{
  "candidate_id": "cand_001",
  "story_card_draft": {
    "card_id": "card_001",
    "theme": "订单系统缓存一致性优化",
    "project_background": "项目背景摘要",
    "key_implementation": "关键实现摘要",
    "challenges_and_tradeoffs": "难点与取舍摘要",
    "result_metrics": "结果指标（如有，否则留空字符串）",
    "related_coverage": ["cov_001"],
    "unreviewed": true,
    "source_refs": [
      { "source_type": "session", "source_id": "sess_0004", "summary": "候选人在该会话第 2 题描述该项目" },
      { "source_type": "answer", "source_id": "answer_0007", "summary": "候选人描述的缓存一致性方案" }
    ]
  },
  "warnings": []
}

merge 模式严格按照如下 JSON 结构输出：
{
  "candidate_id": "cand_002",
  "merge_info": {
    "target_card_id": "card_001",
    "new_content_summary": "新增了关于监控告警的实现细节",
    "change_log": {
      "old_summary": "旧版本卡片摘要",
      "new_summary": "合并后新版本卡片摘要",
      "reason": "新会话中候选人补充了监控告警细节",
      "source_session_id": "sess_0009"
    },
    "unreviewed": true
  },
  "warnings": []
}
```

#### 二、output payload schema（输出载荷结构定义）

对应 `AgentDraft.content`（`output_type=story_card`），并与 `story_candidate_added`/`story_card_upserted` 事件 payload 对齐。**注意：`unreviewed` 字段在 schema 中被约束为只能取值 `true`；不得出现 `confirmed_by`/`confirmed_at`。**

| 字段 | 类型 | 必需 | 约束 |
| --- | --- | --- | --- |
| `candidate_id` | string | 是 | 会话内唯一 |
| `story_card_draft` | object | new 模式必需 | 见下 |
| `story_card_draft.card_id` | string | 是（new 模式） | 非空 |
| `story_card_draft.theme` | string | 是（new 模式） | 非空 |
| `story_card_draft.related_coverage` | array[string] | 是（new 模式） | 长度 >= 1 |
| `story_card_draft.unreviewed` | boolean | 是（new 模式） | **只能为 `true`** |
| `story_card_draft.source_refs` | array[`SourceRef`] | 是（new 模式） | 长度 >= 1，须能定位到 `session` 和 `answer`/`question` |
| `merge_info` | object | merge 模式必需 | 见下 |
| `merge_info.target_card_id` | string | 是（merge 模式） | 非空 |
| `merge_info.change_log` | object | 是（merge 模式） | 含 `old_summary`、`new_summary`、`reason`、`source_session_id` |
| `merge_info.unreviewed` | boolean | 是（merge 模式） | **只能为 `true`** |
| `warnings` | array[string] | 是 | 检测到事实冲突未处理时必须包含"事实冲突未处理"字样 |
| （禁止字段） `confirmed_by`、`confirmed_at` | — | 禁止出现 | 出现即判定为结构不合规（这两个字段只属于 `story_card_confirmed` 事件） |

JSON Schema（简化 draft，new 模式示意）：

```json
{
  "type": "object",
  "required": ["candidate_id", "story_card_draft", "warnings"],
  "not": { "required": ["confirmed_by", "confirmed_at"] },
  "properties": {
    "candidate_id": { "type": "string", "minLength": 1 },
    "story_card_draft": {
      "type": "object",
      "required": ["card_id", "theme", "related_coverage", "unreviewed", "source_refs"],
      "properties": {
        "card_id": { "type": "string", "minLength": 1 },
        "theme": { "type": "string", "minLength": 2 },
        "related_coverage": { "type": "array", "minItems": 1, "items": { "type": "string" } },
        "unreviewed": { "type": "boolean", "enum": [true] },
        "source_refs": {
          "type": "array",
          "minItems": 1,
          "items": {
            "type": "object",
            "required": ["source_type", "source_id", "summary"],
            "properties": {
              "source_type": { "type": "string", "enum": ["session", "answer", "question", "report"] },
              "source_id": { "type": "string" },
              "summary": { "type": "string" }
            }
          }
        }
      }
    },
    "warnings": { "type": "array", "items": { "type": "string" } }
  }
}
```

#### 三、示例 fixture

**成功样例（new 模式，应被 Reviewer 接受）：**

```json
{
  "schema_version": "agent_draft.v1",
  "draft_id": "draft_sc_0001",
  "task_id": "task_0060",
  "session_id": "sess_0004",
  "agent_id": "StoryAgent",
  "skill_id": "story_card_v1",
  "output_type": "story_card",
  "content": {
    "candidate_id": "cand_001",
    "story_card_draft": {
      "card_id": "card_001",
      "theme": "订单系统缓存一致性优化",
      "project_background": "候选人负责订单系统缓存与数据库一致性保障",
      "key_implementation": "采用延迟双删策略处理缓存与数据库不一致",
      "challenges_and_tradeoffs": "延迟时间设置需权衡数据库主从同步延迟与缓存命中率",
      "result_metrics": "",
      "related_coverage": ["cov_001"],
      "unreviewed": true,
      "source_refs": [
        { "source_type": "session", "source_id": "sess_0004", "summary": "候选人在该会话第 2 题描述该项目" },
        { "source_type": "answer", "source_id": "answer_0007", "summary": "候选人描述的缓存一致性方案" }
      ]
    },
    "warnings": []
  },
  "source_refs": [
    { "source_type": "session", "source_id": "sess_0004", "summary": "候选人在该会话第 2 题描述该项目" }
  ],
  "confidence": "medium",
  "warnings": [],
  "audit_summary": "基于综合评分 3.8 的回答片段生成新故事候选，未核对",
  "created_at": "2026-07-02T00:00:00Z"
}
```

**失败样例（应被 Reviewer 拒绝：`unreviewed` 被错误标记为 `false`，且缺少来源会话/题号）：**

```json
{
  "schema_version": "agent_draft.v1",
  "draft_id": "draft_sc_0002",
  "task_id": "task_0061",
  "session_id": "sess_0007",
  "agent_id": "StoryAgent",
  "skill_id": "story_card_v1",
  "output_type": "story_card",
  "content": {
    "candidate_id": "cand_003",
    "story_card_draft": {
      "card_id": "card_003",
      "theme": "高并发系统性能优化",
      "project_background": "候选人负责高并发系统优化",
      "key_implementation": "引入本地缓存和限流",
      "challenges_and_tradeoffs": "缓存穿透与限流阈值设置",
      "result_metrics": "QPS 提升 30%",
      "related_coverage": ["cov_002"],
      "unreviewed": false,
      "source_refs": []
    },
    "warnings": []
  },
  "source_refs": [],
  "confidence": "medium",
  "warnings": [],
  "audit_summary": "根据回答内容整理生成，已直接标记为核对通过",
  "created_at": "2026-07-02T00:10:00Z"
}
```

违反原因：(1) `story_card_draft.unreviewed=false`，`StoryAgent` 越权把自动生成的故事卡片标记为"已核对"，直接违反 `final-architecture-v1.md` 第 114 行"默认 `unreviewed`"的输出边界与 FR-28 验收标准"自动生成的故事卡片必须标记为 unreviewed"（`prd-rewritten-v2.1.md` 第 411 行），直接触发 6-2 中 `story_card` 阻塞条件"未标记 `unreviewed`"（`control-resolution-plan.md` 第 130 行）；(2) `story_card_draft.source_refs` 为空数组，未提供任何来源会话和题号引用，违反 `contraction.md` 第 553 行 source_ref policy"story_card 必须引用来源会话和题号"，同时触发 6-2 中 `story_card` 阻塞条件"无来源会话和题号"。Reviewer 应判定为 `blocking_error`。

**本 Story 只需在 `3-7-story-agent-fake-harness` 切换为真实模型调用之前完成，不阻塞 `3-8-real-model-harness-integration` 的启动；`3-8` 的四个核心 Skill 前置条件不包含 `story_card_v1`。**

### Project Structure Notes（项目结构说明）

- 本 Story 的产出物全部是数据/文档文件，不新增可执行代码模块；`SkillContract` 实例的组装可以是一个简单的 JSON 文件（`contract.json`），由 6-1 的 `SkillLoader` 在运行期读取。
- 若 `3-7-story-agent-fake-harness` 已经先行开发并使用了不同于本 Story 的固定输出结构，需要在集成阶段对齐到本 Story 的 output payload schema，尤其是"`unreviewed` 只能为 `true`、禁止 `confirmed_by`/`confirmed_at`"这一红线，避免 fake harness 阶段就已经违反契约而未被发现。

### References（来源引用）

- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md#3.2 Agent Architecture, 101-117行（第 114 行 `StoryAgent` 输出边界"不写可信故事视图，默认 unreviewed"）；#5. 最终不变量, 254行 FA-INV-04]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#1.2 Agent Interface, 115行（`StoryAgent` 允许输出"未核对故事卡片草稿、合并建议"，禁止"写可信故事视图"）；#3.2 关键流程状态规则, 592-597行（沉淀故事卡片子流程）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/control-resolution-plan.md#5.4 Reviewer Requirement, 121-131行（第 130 行 `story_card` 阻塞条件："未标记 unreviewed、无来源会话和题号、事实冲突未处理"）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#4.3 reviewer requirement, 524-533行（第 532 行 story_card 阻塞条件）；#4.5 source_ref policy, 544-554行（第 553 行 story_card 必须引用来源会话和题号）；#5. EVENT CONTRACT MATRIX, 556-575行（第 572 行 story_candidate_added payload，第 573 行 story_card_upserted payload，第 574 行 story_card_confirmed payload）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/prd-rewritten-v2.1.md#FR-27, 396-404行（维护待沉淀素材池及验收标准）；#FR-28, 406-416行（生成和合并故事卡片及验收标准，含 unreviewed 标记要求）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md#SKILL CONTENT READINESS, 546-576行（第 572 行明确 `story_card_v1` 属于"剩余 3 个 Skill"，只需在对应 Agent Story 之前补齐，不阻塞 3-8）]

## Dev Agent Record（开发代理记录）

### Context Reference

- Story：`_bmad-output/implementation-artifacts/stories/6-9-skill-content-story-card-v1.md`（全文读取）
- Sprint 状态：`_bmad-output/implementation-artifacts/sprint-status.yaml`（全文读取）
- Preflight：`_bmad-output/implementation-artifacts/audits/preflight/6-9-skill-content-story-card-v1-preflight-20260708-1928.md`（全文读取，`Verdict：CONDITIONAL_GO`）
- Ledger：`_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md`（全文读取；本 Story 命中 `PHASE-ISSUE-016`，`PHASE-ISSUE-001` 为 PROCESS-GATE-ALL done-registration 证据门禁）
- 前置核对：`6-1-skill-loader-and-enforcement` 与 `6-2-reviewer-requirement-fixtures` 均为 `done`；`SkillLoader`/`SkillContractEnforcer`、reviewer requirement `story_card` fixture 与相关测试产物存在。

### Agent Model Used

- GPT-5.5 Codex（bmad-dev-story + omo:programming）

### Debug Log

- Conditional Preflight Triage：
  - Preflight Verdict：`CONDITIONAL_GO`
  - P0：无。
  - P1：无当前 Story 开工阻断；`PHASE-ISSUE-016` 的阻断规则只阻塞 `3-7` 真实模型切换 done，不阻塞 6-9 开工。
  - P2：`P2-1` Task 4 "SkillLoader 加载"口径按 dedicated registry + `contracts.validate ok=true` 处理，不改 registry/loader；`P2-2` 按 AC5 实现 6-9 嵌套 schema，不复制 3-7 fake 扁平形态，3-7 realignment 后续集成处理；`P2-3` 已补 `success_example_merge.json`。
  - Story Issue IDs：`PHASE-ISSUE-016`；`PHASE-ISSUE-001` 为 PROCESS-GATE-ALL，当前 review 阶段非阻断。
  - Issue 分类：`PHASE-ISSUE-016=IN_SCOPE_FOR_DEV`；`PHASE-ISSUE-001=DEFERRED_NON_BLOCKING`（done-registration 阶段继续检查）；`P2-1=IN_SCOPE_FOR_DEV`；`P2-2=IN_SCOPE_FOR_DEV`；`P2-3=IN_SCOPE_FOR_DEV`。
- Red 阶段：新增 `tests/test_skill_content_story_card.py` 后运行 `python -B -m unittest tests.test_skill_content_story_card -q`，因 `story_card_v1` 内容文件不存在而失败，验证测试能捕捉缺口。
- Green 阶段：落地 prompt template、output schema、new/merge 成功样例、missing-unreviewed 失败样例与 `contract.json`；聚焦测试 6/6 通过。
- Task 4 处理决策：不修改 `superinterviewer/skills/loader.py`、`enforcement.py` 或 `fixtures/registry/`；使用 `SkillLoader(registry_dir=临时目录)` 加载 `skill_content/story_card_v1/contract.json` 验证契约可加载，符合 6-7/6-8 先例。
- Post-write review：新增 Python 测试文件 pure LOC 164，LSP `No diagnostics found`；`contract.json` 为纯数据契约文件，因内嵌 schema 超过 250 行，不拆分源码。

### Completion Notes

- 实现了 `story_card_v1` 中文 prompt template，覆盖 `new` / `merge` 两种 `story_mode`、FR-27 素材筛选、FR-28 去重/合并、`unreviewed=true` 红线、事实冲突未处理 warnings 规则，以及 `StoryAgent` 只输出未核对草稿/合并建议的边界。
- 实现了嵌套 output schema，映射 `story_candidate_added` 的 `candidate_id` / `source_session_id` / `question_id` 与 `story_card_upserted` 的 `card_id` / `candidate_id` / `unreviewed=true`；schema 中 `story_card_draft.unreviewed` 与 `merge_info.unreviewed` 均用 `enum: [true]` 锁定。
- 补齐 `success_example_new.json`、`success_example_merge.json` 与 `failure_example_unreviewed_missing.json`；失败样例采用"缺失 unreviewed + 无来源会话和题号"路径，避免实际 fixture 出现 `unreviewed=false`，满足 AC8。
- `PHASE-ISSUE-016` 建议状态：`RESOLVED_PENDING_REVIEW`；证据为本 Story 内容产物、`tests/test_skill_content_story_card.py`、聚焦/全量测试与 `contracts.validate ok=true`。`PHASE-ISSUE-001` 保持 `OPEN`，在后续 done-registration 阶段继续作为证据标准门禁检查。
- 状态登记：2026-07-08 20:32 完成 `review -> done`；采用复审报告 `_bmad-output/implementation-artifacts/audits/code-review/6-9-skill-content-story-card-v1-review-20260708-2018.md` 的 `Verdict：PASS` / `Done Eligibility：YES` / `Allowed Status Transition：review -> done` 作为证据标准；代码提交 `ab11470`；`PHASE-ISSUE-016` 关闭为 `RESOLVED`，`PHASE-ISSUE-001` 保持 `OPEN`。
- 验证命令：
  - `python -B -m unittest tests.test_skill_content_story_card -q` → 6/6 OK
  - `python -B -m superinterviewer.contracts.validate` → `ok=true`
  - `python -B -m compileall -q superinterviewer tests\test_skill_content_story_card.py` → 通过
  - `python -B -m unittest discover -s tests -p "test_*.py"` → 首次因后台 CodeGraph `.codegraph\codegraph.lock` 消失导致 `test_no_files_created_when_command_routed` 瞬时失败；重跑 301/301 OK
  - LSP diagnostics：`tests/test_skill_content_story_card.py` → No diagnostics found
  - `git diff --check -- _bmad-output/implementation-artifacts/stories/6-9-skill-content-story-card-v1.md _bmad-output/implementation-artifacts/sprint-status.yaml tests/test_skill_content_story_card.py` → exit 0（仅 CRLF 提示）
  - 尾随空白扫描 → 无命中

### File List

- `superinterviewer/skills/fixtures/skill_content/story_card_v1/prompt_template.md`
- `superinterviewer/skills/fixtures/skill_content/story_card_v1/output_schema.json`
- `superinterviewer/skills/fixtures/skill_content/story_card_v1/success_example_new.json`
- `superinterviewer/skills/fixtures/skill_content/story_card_v1/success_example_merge.json`
- `superinterviewer/skills/fixtures/skill_content/story_card_v1/failure_example_unreviewed_missing.json`
- `superinterviewer/skills/fixtures/skill_content/story_card_v1/contract.json`
- `tests/test_skill_content_story_card.py`
- `_bmad-output/implementation-artifacts/stories/6-9-skill-content-story-card-v1.md`
- `_bmad-output/implementation-artifacts/sprint-status.yaml`

### Change Log

- 2026-07-08：实现 `story_card_v1` Skill 内容三要素、测试与 review handoff 状态登记。
- 2026-07-08：完成 `6-9-skill-content-story-card-v1` `review -> done` 状态登记，代码提交 `ab11470`。
