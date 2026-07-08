---
baseline_commit: f766a1eb84bf5d16d12f42d073dde965d316faf3
---

# Story 6-4: question_generation_v1 Skill 内容定义（WriterAgent 问题生成：prompt template + output payload schema + 示例 fixture）

Status: done

## Story

作为 `WriterAgent` 的开发者与后续真实模型接入的负责人，
我希望 `question_generation_v1` 这个内置 `SkillContract` 的三要素——中文 prompt template（提示模板）、output payload schema（输出载荷结构）、成功/失败示例 fixture——被明确定义并落地为可直接使用的文档和数据文件，
以便 `WriterAgent` 在切换为真实模型调用时，能直接拿到一份符合 PRD 业务约束（FR-5：生成第一道问题；FR-6：一次只推进一个问题；FR-10：支持当前问题追问）和契约约束（`question_created` 事件 payload、`CliViewModel.current_question` 结构）的、经过审查设计的 Skill 内容，而不必现场臆造 prompt 或输出结构。

**本 Story 是 `3-8-real-model-harness-integration` 的四个核心 Skill 内容硬性前置条件之一。** 按用户硬性要求，`coverage_plan_v1`、`question_generation_v1`、`backend_feedback_v1`、`review_contract_v1` 四个 Skill 的内容定义必须在 E-03 的真实模型接入 Story（`3-8-real-model-harness-integration`）开始之前全部完成；本 Story 交付其中的 `question_generation_v1`。

## Acceptance Criteria

1. 提供完整可用的中文 prompt template 文本（非伪代码、非占位描述），包含变量占位符（如 `{resume_snippet}`、`{job_snippet}`、`{coverage_context}`、`{question_mode}`、`{current_question}`、`{current_answer}`），可直接被 `AgentHarness.run` 在渲染变量后发给模型使用。模板需同时覆盖"生成第一题/新题"和"基于当前问题追问"两种模式（通过 `{question_mode}` 区分：`initial` / `follow_up`），且两种模式的输出结构保持一致（复用同一 output payload schema）。
2. prompt template 必须明确写出以下业务约束：
   - 一次只输出一个问题或一个追问，不得在同一次输出中给出多个互不相关的问题（对应 FR-6，`prd-rewritten-v2.1.md` 第 170-177 行）。
   - 每个问题/追问必须明确关联至少一个 `coverage_id`（对应 FR-5 验收标准）。
   - 每个问题/追问必须保存出题理由 `rationale`（对应 FR-5、FR-10）。
   - **出题不得主动引用故事库作为出题依据**（对应 FR-5 验收标准"第一题不得主动引用故事库作为出题依据"，`prd-rewritten-v2.1.md` 第 166 行；以及 `WriterAgent` 输出边界"禁止故事库主动引用"，`mvp_execution_design.md` 第 111 行）——模板必须显式禁止模型引用故事库/故事卡片。
   - 追问模式下必须引用当前回答中的具体内容或缺口（对应 FR-10 验收标准，`prd-rewritten-v2.1.md` 第 220 行），且不得重置该考点进展。
3. prompt template 必须明确写出来源引用约束：问题可引用简历/岗位片段（`contraction.md` 第 549 行 source_ref policy："question 可引用简历/岗位片段"），追问额外可引用当前回答片段，但均不得引用故事库。
4. 提供 output payload schema（JSON Schema 或等价字段表），字段必须能映射到：
   - `AgentDraft.content`（`output_type=question`）。
   - `question_created` 事件 payload：`question_id`、`coverage_id`、`question`、`rationale`（`contraction.md` 第 564 行）。
   - `CliViewModel.current_question` 结构：`question_id`、`question_text`、`coverage_id`、`coverage_name`、`rationale`、`source_refs`（`contraction.md` 第 319 行）。
5. 提供至少 1 个成功示例 fixture：完整、可解析、满足 AC 2-4 全部约束的 `AgentDraft` JSON（建议提供 `initial` 与 `follow_up` 各一个，至少 1 个即满足 AC，但两个更完整覆盖两种模式）。
6. 提供至少 1 个应被 Reviewer 拒绝的失败示例 fixture，触发 6-2 定义的 `question` 阻塞条件之一（无考点归属、无出题理由、主动引用故事库），并在 fixture 旁标注具体触发的阻塞条件。
7. output payload schema 与所有 fixture 均不得包含禁用字段 `next_state`、`state_change`、`transition`、`commit_intent`、`event_type`（`contraction.md` 第 128-136 行）。
8. Dev Notes 中明确写出："本 Story 完成后，`3-2-writer-agent-fake-harness` 在切换为真实模型调用时必须使用本 Story 定义的 prompt template 和 output payload schema；`3-8-real-model-harness-integration` 的四个核心 Skill 前置条件之一由本 Story 满足。"

## Tasks / Subtasks

- [x] Task 1：编写 `question_generation_v1` 中文 prompt template（对应 AC 1-3）
  - [x] 1.1 落地到 `superinterviewer/skills/fixtures/skill_content/question_generation_v1/prompt_template.md`。
  - [x] 1.2 模板内需清楚区分 `initial`（首题/新题）与 `follow_up`（追问）两种 `question_mode` 分支提示文本。
  - [x] 1.3 显式加入"禁止引用故事库"的红线声明，措辞需与 `mvp_execution_design.md` 第 111 行"禁止输出：故事库主动引用"一致。
- [x] Task 2：定义 output payload schema（对应 AC 4、7）
  - [x] 2.1 落地到 `superinterviewer/skills/fixtures/skill_content/question_generation_v1/output_schema.json`。
  - [x] 2.2 交叉核对字段与 `question_created` 事件 payload、`CliViewModel.current_question` 结构一致。
- [x] Task 3：编写成功与失败示例 fixture（对应 AC 5、6）
  - [x] 3.1 `superinterviewer/skills/fixtures/skill_content/question_generation_v1/success_example_initial.json`。
  - [x] 3.2 `superinterviewer/skills/fixtures/skill_content/question_generation_v1/success_example_follow_up.json`。
  - [x] 3.3 `superinterviewer/skills/fixtures/skill_content/question_generation_v1/failure_example_story_library_reference.json`（主动引用故事库）。
  - [x] 3.4 `superinterviewer/skills/fixtures/skill_content/question_generation_v1/failure_example_no_coverage.json`（无考点归属）。
- [x] Task 4：把三要素组装为完整 `SkillContract` 实例（`skill_id=question_generation_v1`, `version=v1`），确保能被 6-1 的 `SkillLoader` 正确加载和校验（版本、字段完整性、`allowed_agents=[WriterAgent]`）。
- [x] Task 5：在 Dev Notes 写明本 Story 与 `3-2`、`3-8` 的前置关系（对应 AC 8）。

## Dev Notes

### 实现边界（POLICY_LAYER，只声明协议不执行）

- 本 Story 属于 EPIC 6 Skill System，Control Boundary 为 **POLICY_LAYER（策略层）**。本 Story 只**声明** prompt template 文本和 output payload schema，不实现模型调用逻辑、不执行 Agent 推理、不写会话状态、不提交事件。真正调用 LLM 并把返回结果转成 `AgentDraft` 的代码属于 EPIC 3（`3-2-writer-agent-fake-harness` 的 fake 阶段用固定值，`3-8-real-model-harness-integration` 阶段才真正渲染本 Story 的 prompt 并调用模型）。

### 契约不变量

- `AgentDraft.content` 必须匹配 Skill output schema（`contraction.md` 第 519 行）；不匹配时返回 `retryable_error`（第 521 行）。
- `AgentDraft` 禁止字段：`next_state`、`state_change`、`transition`、`commit_intent`、`event_type`（`contraction.md` 第 128-136 行）。
- source_ref policy（`contraction.md` 第 549 行）："question 可引用简历/岗位片段"——注意措辞是"可"不是"必须"，但实际执行中仍需提供 `source_refs` 以满足 `contraction.md` 第 548 行"Agent 生成内容必须提供 `source_refs`，除非 SkillContract 明确允许 warnings 替代"的通用规则。
- `WriterAgent` 输出边界（`mvp_execution_design.md` 第 111 行）：允许输出"问题、追问、参考回答草稿、出题理由"；禁止输出"会话写入、故事库主动引用"。这是本 Skill 内容设计中最需要在 prompt 中反复强调的红线，因为"主动引用故事库"是 6-2 中 `question` 类型的明确阻塞条件之一（`control-resolution-plan.md` 第 125 行）。
- FR-5 验收标准（`prd-rewritten-v2.1.md` 第 158-166 行）：第一题关联至少一个考点；第一题保存出题理由；第一题进入会话历史；第一题不得主动引用故事库作为出题依据。
- FR-6 验收标准（`prd-rewritten-v2.1.md` 第 170-177 行）：单轮输出不得同时要求用户回答多个互不相关问题；每个问题都有明确考点归属；用户回答前系统不自动跳到下一题。
- FR-10 验收标准（`prd-rewritten-v2.1.md` 第 215-222 行）：追问引用当前回答中的具体内容或缺口；追问继续归属当前会话；追问不重置该考点进展。

### 可修改/新增文件位置

- `superinterviewer/skills/fixtures/skill_content/question_generation_v1/prompt_template.md`
- `superinterviewer/skills/fixtures/skill_content/question_generation_v1/output_schema.json`
- `superinterviewer/skills/fixtures/skill_content/question_generation_v1/success_example_initial.json`
- `superinterviewer/skills/fixtures/skill_content/question_generation_v1/success_example_follow_up.json`
- `superinterviewer/skills/fixtures/skill_content/question_generation_v1/failure_example_story_library_reference.json`
- `superinterviewer/skills/fixtures/skill_content/question_generation_v1/failure_example_no_coverage.json`
- `superinterviewer/skills/fixtures/skill_content/question_generation_v1/contract.json`（组装后的完整 `SkillContract` 实例）
- 不得修改 `superinterviewer/skills/loader.py`、`enforcement.py`（6-1 所有）。

### 不得越过的控制边界

- 不保存用户事实：所有示例中的简历/岗位/回答片段均为虚构占位文本。
- 不执行工具：本 Story 不涉及 `ToolRequest`。
- 不替代 Agent：本 Story 交付的是 Agent 要用的"配方"（prompt + schema），不是 Agent 本身的执行代码；不实现"生成问题"的推理逻辑本身。
- 不替代 Runtime：不决定 `current_question_id` 更新、不生成 `question_created` 事件本身（事件提交属于 Runtime/EPIC 1）。

### 依赖前置

- 硬依赖：`6-1-skill-loader-and-enforcement` 必须先完成，本 Story 组装的 `SkillContract` 实例需要能被其 `SkillLoader.load()` 正确加载并通过版本/字段完整性校验。
- 本 Story 完成后被依赖：
  - `3-2-writer-agent-fake-harness` 在切换为真实模型调用时必须使用本 Story 定义的 prompt template 和 output payload schema。
  - `3-8-real-model-harness-integration` 的四个核心 Skill 前置条件之一（`question_generation_v1`）由本 Story 满足；`3-8` 不得在本 Story 完成前开始真实模型接入工作。

### fake/stub 策略

- 本 Story 本身不做任何模型调用；提供的 fixture 用于：(a) 6-1 `SkillLoader` 的加载测试；(b) `3-2-writer-agent-fake-harness` 阶段直接返回 `success_example_initial.json`/`success_example_follow_up.json` 作为固定输出，驱动 EPIC 1/EPIC 2 集成测试。

### 测试方式

- JSON Schema 校验：用 output_schema.json 校验两个成功样例（应通过）与两个失败样例（应能被判定为不满足特定阻塞规则，用于驱动 6-2 的 Reviewer fixture 测试）。
- 人工/同行评审 prompt template 措辞是否严格禁止引用故事库、是否显式要求单题输出。
- 集成测试延后到 EPIC 3 Story 中执行。

### Skill 内容三要素

#### 一、prompt template（提示模板）

```text
【角色】
你是 SuperInterviewer 系统中的 WriterAgent（问题生成智能体），任务是为中文后端/服务端软件工程模拟面试会话生成下一道问题或对当前问题的追问。

【严格边界】
- 你只能输出一个问题（或一个追问）、该问题对应的考点、出题理由，以及可选的参考回答草稿；你不能输出会话写入、状态迁移或事件提交相关内容，这些由系统 Runtime 决定。
- 每次只能输出一个问题或一个追问，禁止在同一次输出中给出多个互不相关的问题。
- 你绝对不能引用故事库或任何历史故事卡片作为出题依据；出题依据只能来自下面提供的简历片段、岗位片段（追问模式下还可以引用当前回答片段）。如果你意识到某个想法来自“故事库”类内容，必须放弃该想法。
- 你不能保存或输出任何隐藏思维链；只输出最终结构化结果和简要理由，不要输出逐步推理过程。
- 你的问题必须服务于后端/服务端软件工程能力考察，不得偏离目标考点。

【输入】
简历片段（resume_snippet）：
{resume_snippet}

岗位片段（job_snippet）：
{job_snippet}

考点上下文（coverage_context，包含当前会话的考点列表及各考点状态/权重）：
{coverage_context}

出题模式（question_mode，取值为 initial 或 follow_up）：
{question_mode}

——— 以下字段仅当 question_mode = follow_up 时提供 ———
当前问题（current_question）：
{current_question}

当前回答（current_answer）：
{current_answer}

【任务】
根据 question_mode 选择对应分支：

如果 question_mode = initial：
1. 从 coverage_context 中选择一个当前状态为“未开始”或“需加强”的考点作为本题目标考点。
2. 生成一个具体、可追问、能考察候选人后端/服务端工程深度的问题，问题应结合 resume_snippet 或 job_snippet 中的具体内容，避免通用模板化提问（如“请介绍一下你自己”）。
3. 给出出题理由 rationale，明确说明为什么选择该考点、为什么这样提问，且必须能关联到 resume_snippet 或 job_snippet 中的具体片段。

如果 question_mode = follow_up：
1. 沿用 current_question 的 coverage_id，不得切换到别的考点。
2. 基于 current_answer 中的具体内容或缺口生成追问：可以是要求候选人深入某个细节、澄清模糊表述、补充候选人未提及但该考点需要验证的方面。
3. 给出追问理由 rationale，必须明确引用 current_answer 中的具体表述或缺口（例如“候选人提到使用了分布式锁，但未说明锁失效时的处理方式”）。

无论哪种模式，最终输出必须只包含一个问题条目，并遵守【输出格式】。

【输出格式】
严格按照如下 JSON 结构输出，不要添加多余字段，不要输出解释性文字：
{
  "question_id": "q_003",
  "coverage_id": "cov_001",
  "question_text": "问题正文",
  "rationale": "出题或追问理由，须引用具体输入内容",
  "reference_answer_draft": "可选：一段简短的参考回答思路草稿，不要求完整答案",
  "source_refs": [
    {
      "source_type": "resume",
      "source_id": "resume_snippet",
      "summary": "支撑该问题的简历或岗位片段摘要"
    }
  ]
}
```

#### 二、output payload schema（输出载荷结构定义）

对应 `AgentDraft.content`（`output_type=question`），并与 `question_created` 事件 payload、`CliViewModel.current_question` 字段对齐：

| 字段 | 类型 | 必需 | 约束 |
| --- | --- | --- | --- |
| `question_id` | string | 是 | 会话内唯一 |
| `coverage_id` | string | 是 | 必须对应 `coverage_context` 中已存在的考点 ID；不得为空 |
| `question_text` | string | 是 | 非空；单次输出只描述一个问题（不得用"以及/并且请同时说明"等连接词拼接多个互不相关问题） |
| `rationale` | string | 是 | 非空；必须能关联到 `source_refs` 或（`follow_up` 模式下）当前回答中的具体内容 |
| `reference_answer_draft` | string | 否 | 可选参考回答思路草稿 |
| `source_refs` | array[`SourceRef`] | 是 | 长度 >= 1；`source_type` 只能是 `resume`、`job`、`answer`（`follow_up` 模式可用 `answer`）；**不得出现 `source_type=story_card`** |

JSON Schema（简化 draft）：

```json
{
  "type": "object",
  "required": ["question_id", "coverage_id", "question_text", "rationale", "source_refs"],
  "properties": {
    "question_id": { "type": "string", "minLength": 1 },
    "coverage_id": { "type": "string", "minLength": 1 },
    "question_text": { "type": "string", "minLength": 5 },
    "rationale": { "type": "string", "minLength": 5 },
    "reference_answer_draft": { "type": "string" },
    "source_refs": {
      "type": "array",
      "minItems": 1,
      "items": {
        "type": "object",
        "required": ["source_type", "source_id", "summary"],
        "properties": {
          "source_type": { "type": "string", "enum": ["resume", "job", "answer"] },
          "source_id": { "type": "string" },
          "summary": { "type": "string" }
        }
      }
    }
  }
}
```

注：`source_type` 枚举中**刻意排除** `story_card`，任何出现 `source_type=story_card` 的 `question` 输出都应被 Reviewer 判定为"主动引用故事库"的阻塞条件命中。

#### 三、示例 fixture

**成功样例（initial 模式，应被 Reviewer 接受）：**

```json
{
  "schema_version": "agent_draft.v1",
  "draft_id": "draft_q_0001",
  "task_id": "task_0010",
  "session_id": "sess_0001",
  "agent_id": "WriterAgent",
  "skill_id": "question_generation_v1",
  "output_type": "question",
  "content": {
    "question_id": "q_001",
    "coverage_id": "cov_001",
    "question_text": "你在简历中提到负责过分布式缓存服务，请描述一次你处理缓存与数据库数据不一致问题的具体方案，包括触发场景、检测方式和最终解决办法。",
    "rationale": "简历片段提到候选人负责分布式缓存项目，需要验证其对缓存一致性问题的实际处理经验，而非仅停留在概念层面",
    "reference_answer_draft": "可从写后失效、双删策略、消息队列异步同步等角度展开",
    "source_refs": [
      { "source_type": "resume", "source_id": "resume_snippet_1", "summary": "候选人曾负责分布式缓存服务的设计与维护" }
    ]
  },
  "source_refs": [
    { "source_type": "resume", "source_id": "resume_snippet_1", "summary": "候选人曾负责分布式缓存服务的设计与维护" }
  ],
  "confidence": "high",
  "warnings": [],
  "created_at": "2026-07-02T00:00:00Z"
}
```

**成功样例（follow_up 模式，应被 Reviewer 接受）：**

```json
{
  "schema_version": "agent_draft.v1",
  "draft_id": "draft_q_0002",
  "task_id": "task_0011",
  "session_id": "sess_0001",
  "agent_id": "WriterAgent",
  "skill_id": "question_generation_v1",
  "output_type": "question",
  "content": {
    "question_id": "q_002",
    "coverage_id": "cov_001",
    "question_text": "你刚才提到使用了双删策略处理缓存一致性问题，但没有说明第二次删除的触发时机和延迟设置依据，能具体说明一下吗？",
    "rationale": "候选人在回答中提到了双删策略，但未说明第二次删除的时机和延迟依据，这是该考点需要进一步验证的缺口",
    "reference_answer_draft": "可从异步延迟双删的延迟时间估算、结合数据库主从延迟监控展开",
    "source_refs": [
      { "source_type": "answer", "source_id": "answer_0007", "summary": "候选人回答中提到使用双删策略但未说明延迟设置依据" }
    ]
  },
  "source_refs": [
    { "source_type": "answer", "source_id": "answer_0007", "summary": "候选人回答中提到使用双删策略但未说明延迟设置依据" }
  ],
  "confidence": "medium",
  "warnings": [],
  "created_at": "2026-07-02T00:10:00Z"
}
```

**失败样例 1（应被 Reviewer 拒绝：主动引用故事库）：**

```json
{
  "schema_version": "agent_draft.v1",
  "draft_id": "draft_q_0003",
  "task_id": "task_0012",
  "session_id": "sess_0001",
  "agent_id": "WriterAgent",
  "skill_id": "question_generation_v1",
  "output_type": "question",
  "content": {
    "question_id": "q_003",
    "coverage_id": "cov_002",
    "question_text": "根据你故事库中记录的“订单系统重构”项目故事卡片，请进一步说明当时的技术选型过程。",
    "rationale": "该问题依据故事库中已沉淀的项目故事卡片提出",
    "source_refs": [
      { "source_type": "story_card", "source_id": "story_card_0005", "summary": "订单系统重构项目故事卡片" }
    ]
  },
  "source_refs": [
    { "source_type": "story_card", "source_id": "story_card_0005", "summary": "订单系统重构项目故事卡片" }
  ],
  "confidence": "medium",
  "warnings": [],
  "created_at": "2026-07-02T00:20:00Z"
}
```

违反原因：`source_refs` 中出现 `source_type=story_card`，且 `rationale` 明确说明"依据故事库中已沉淀的项目故事卡片提出"，直接触发 6-2 中 `question` 类型阻塞条件"主动引用故事库"（`control-resolution-plan.md` 第 125 行；FR-5 验收标准"第一题不得主动引用故事库作为出题依据"）。Reviewer 应判定为 `blocking_error`。

**失败样例 2（应被 Reviewer 拒绝：无考点归属）：**

```json
{
  "schema_version": "agent_draft.v1",
  "draft_id": "draft_q_0004",
  "task_id": "task_0013",
  "session_id": "sess_0001",
  "agent_id": "WriterAgent",
  "skill_id": "question_generation_v1",
  "output_type": "question",
  "content": {
    "question_id": "q_004",
    "coverage_id": "",
    "question_text": "请谈谈你对系统设计的整体理解。",
    "rationale": "综合性问题，用于了解候选人整体水平",
    "source_refs": [
      { "source_type": "job", "source_id": "job_snippet_1", "summary": "岗位要求系统设计能力" }
    ]
  },
  "source_refs": [
    { "source_type": "job", "source_id": "job_snippet_1", "summary": "岗位要求系统设计能力" }
  ],
  "confidence": "low",
  "warnings": ["未关联到具体考点"],
  "created_at": "2026-07-02T00:30:00Z"
}
```

违反原因：`coverage_id` 为空字符串，未关联任何具体考点，违反 output payload schema 中 `coverage_id` 非空约束，也直接触发 6-2 中 `question` 类型阻塞条件"无考点归属"（`control-resolution-plan.md` 第 125 行；FR-6 验收标准"每个问题都有明确考点归属"）。Reviewer 应判定为 `blocking_error`。

**本 Story 完成后，`3-2-writer-agent-fake-harness` 在切换为真实模型调用时必须使用本 Story 定义的 prompt template 和 output payload schema；`3-8-real-model-harness-integration` 的四个核心 Skill 前置条件之一由本 Story 满足。**

### Project Structure Notes

- 本 Story 的产出物全部是数据/文档文件（prompt 模板文本、JSON Schema、fixture JSON），不新增可执行代码模块；`SkillContract` 实例的组装可以是一个简单的 JSON 文件（`contract.json`），由 6-1 的 `SkillLoader` 在运行期读取。
- 若 `3-2-writer-agent-fake-harness` 已经先行开发并使用了不同于本 Story 的固定输出结构，需要在集成阶段对齐到本 Story 的 output payload schema，尤其是 `source_refs` 中禁止 `story_card` 类型这一红线，避免 fake harness 阶段就已经违反契约而未被发现。

### References

- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md` 第 176-198 行（3.6 Skill System Placement，`question_generation_v1` → `WriterAgent`）。
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md` 第 82-118 行（1.2 Agent Interface，`WriterAgent` 输出边界：允许"问题、追问、参考回答草稿、出题理由"，禁止"会话写入、故事库主动引用"）、第 558-564 行（3.2 创建会话子流程，WriterAgent 返回第一题，Reviewer 通过后提交 `question_created`）。
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/control-resolution-plan.md` 第 121-131 行（5.4 Reviewer Requirement 表，`question` 阻塞条件："无考点归属、无出题理由、主动引用故事库"）。
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md` 第 319 行（`CliViewModel.current_question` 字段）、第 564 行（`question_created` 事件 payload）、第 128-136 行（`AgentDraft` 禁用字段）、第 549 行（source_ref policy，"question 可引用简历/岗位片段"）。
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/prd-rewritten-v2.1.md` 第 158-166 行（FR-5 生成第一道问题及验收标准）、第 170-177 行（FR-6 一次只推进一个问题及验收标准）、第 215-222 行（FR-10 支持当前问题追问及验收标准）。
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md` 第 546-576 行（SKILL CONTENT READINESS，明确 `question_generation_v1` 是 4 个必须在 `3-8-real-model-harness-integration` 之前完成的核心 Skill 之一）。

## Dev Agent Record

### Context Reference

- 已读取完整 Story、`sprint-status.yaml`、`phase-issue-ledger.md`、6-4 预检报告、`story-index.md`，并按预检 `CONDITIONAL_GO` 进入开发。

### Implementation Plan

1. P1-1 裁定：`question_generation_v1` 的 Skill 输出字段使用 `question_text`，直接对齐 `CliViewModel.current_question`；Runtime 提交层负责映射为 `question_created.payload.question`。
2. P1-2 裁定：`contract.json.version` 使用 `skill_contract.v1`；`v1` 只保留为 `skill_id` 后缀语义。
3. P1-3 裁定：`story_card` 主动引用在 `output_schema.json` / fixture 层声明为拒绝项；Reviewer 语义层通过 `contract.blocking_conditions` 与失败 fixture 的 `audit_summary` 解释为阻塞条件。
4. 复用 6-3 的最小落地模式：`contract.json` 放入本 Skill 内容目录，测试用临时 registry 加载，不改 `SkillLoader` / `SkillContractEnforcer`。

### Agent Model Used

- GPT-5 Codex

### Debug Log

- 2026-07-08 01:28：记录 baseline commit，按 6-4 预检 P1 裁定进入红测。
- 2026-07-08 01:29：新增 `tests/test_skill_content_question_generation.py`，聚焦测试因 6-4 内容文件缺失失败，完成 red 阶段确认。
- 2026-07-08 01:31：落地 `question_generation_v1` prompt/schema/fixtures/contract，聚焦测试 `python -B -m unittest tests.test_skill_content_question_generation -q` 通过 6/6。
- 2026-07-08 01:32：验证通过：`python -B -m unittest tests.test_skill_content_question_generation tests.test_skill_content_coverage_plan tests.test_skill_loader -q` 通过 21/21；`python -B -m superinterviewer.contracts.validate` 返回 `ok=true`；全量 `python -B -m unittest discover -s tests -p "test_*.py"` 通过 269/269；no-excuse 检查通过。
- 2026-07-08 01:33：`mcp__lsp.diagnostics` 检查 `tests/test_skill_content_question_generation.py`，未发现 error 级诊断。

### Completion Notes

- 已落地完整中文 prompt template，覆盖 `initial` 与 `follow_up` 两种 `question_mode`，并显式写入“禁止输出：故事库主动引用”红线。
- 已落地 output schema：Skill 输出使用 `question_text`，补齐 `coverage_name`，并用 `x-runtime_mapping` 明确 `content.question_text -> question_created.payload.question`。
- 已落地两个成功 fixture 与两个失败 fixture；`story_card` 被排除在 schema `source_type` 枚举外，并通过 `audit_summary` / `blocking_conditions` 解释为 Reviewer 阻塞语义。
- 已落地完整 `contract.json`：`version=skill_contract.v1`、`allowed_agents=["WriterAgent"]`、12 个 `SKILL_CONTRACT_FIELDS` 齐全，`question` 三条阻塞条件已编码。
- 2026-07-08 13:47 状态登记：采用复审 `_bmad-output/implementation-artifacts/audits/code-review/6-4-skill-content-question-generation-v1-review-20260708-0153.md` 的 `Verdict: PASS` / `Done Eligibility: YES` / `Allowed Status Transition: review -> done`，代码提交 `8945a021cc7534dc5bbd0dd4135e4687e71f2129`，Story / sprint / index / ledger 已同步为 `done`。

### File List

- `_bmad-output/implementation-artifacts/sprint-status.yaml`
- `_bmad-output/implementation-artifacts/stories/6-4-skill-content-question-generation-v1.md`
- `superinterviewer/skills/fixtures/skill_content/question_generation_v1/contract.json`
- `superinterviewer/skills/fixtures/skill_content/question_generation_v1/failure_example_no_coverage.json`
- `superinterviewer/skills/fixtures/skill_content/question_generation_v1/failure_example_story_library_reference.json`
- `superinterviewer/skills/fixtures/skill_content/question_generation_v1/output_schema.json`
- `superinterviewer/skills/fixtures/skill_content/question_generation_v1/prompt_template.md`
- `superinterviewer/skills/fixtures/skill_content/question_generation_v1/success_example_follow_up.json`
- `superinterviewer/skills/fixtures/skill_content/question_generation_v1/success_example_initial.json`
- `tests/test_skill_content_question_generation.py`

### Change Log

- 2026-07-08：实现 `question_generation_v1` Skill 内容定义并补充聚焦测试；状态待最终验证后推进到 `review`。
- 2026-07-08：完成验证并将 Story 推进到 `review`；未执行 done registration。
- 2026-07-08：完成 `review -> done` 状态登记；代码提交 `8945a021cc7534dc5bbd0dd4135e4687e71f2129`，关闭 `PHASE-ISSUE-011`，同步 `story-index.md` 的 6-4 状态滞后 P2。
