---
baseline_commit: 01582f7b2998e22f7839bf38e5d7ea8f5f1f0841
---

# Story 6-3: coverage_plan_v1 Skill 内容定义（PlannerAgent 考点覆盖计划：prompt template + output payload schema + 示例 fixture）

Status: done

## Story

作为 `PlannerAgent` 的开发者与后续真实模型接入的负责人，
我希望 `coverage_plan_v1` 这个内置 `SkillContract` 的三要素——中文 prompt template（提示模板）、output payload schema（输出载荷结构）、成功/失败示例 fixture——被明确定义并落地为可直接使用的文档和数据文件，
以便 `PlannerAgent` 在切换为真实模型调用时，能直接拿到一份符合 PRD 业务约束（FR-4：初始考点分布、后端/服务端工程语境限定）和契约约束（`coverage_plan_generated` 事件 payload、`SessionState.coverage[]` 结构）的、经过审查设计的 Skill 内容，而不必现场臆造 prompt 或输出结构。

**本 Story 是 `3-8-real-model-harness-integration` 的四个核心 Skill 内容硬性前置条件之一。** 按用户硬性要求，`coverage_plan_v1`、`question_generation_v1`、`backend_feedback_v1`、`review_contract_v1` 四个 Skill 的内容定义必须在 E-03 的真实模型接入 Story（`3-8-real-model-harness-integration`）开始之前全部完成；本 Story 交付其中的 `coverage_plan_v1`。

## Acceptance Criteria

1. 提供完整可用的中文 prompt template 文本（非伪代码、非"此处应有 prompt"占位描述），包含变量占位符（如 `{resume_snippet}`、`{job_snippet}`、`{persona_id}`），可直接被 `AgentHarness.run` 在渲染变量后发给模型使用。
2. prompt template 必须明确写出以下业务约束（对应 FR-4 验收标准，`prd-rewritten-v2.1.md` 第 148-156 行）：
   - 每次会话至少输出 3 个后端/服务端工程考点。
   - 每个考点必须包含名称、权重、出题依据、初始状态。
   - 考点不得脱离后端/服务端软件工程岗位语境（不得输出前端、产品、销售等无关考点）。
   - 权重之和应可解释（不强制恰好为 1，但需在理由中说明相对权重依据）。
3. prompt template 必须明确写出来源引用约束：所有考点必须能引用到 `{resume_snippet}` 或 `{job_snippet}` 中的具体片段，不得凭空生成与简历/岗位材料无关的考点；对应 `contraction.md` 第 549 行 source_ref policy："必须引用简历/岗位片段"。
4. 提供 output payload schema（JSON Schema 或等价字段表），字段必须能映射到：
   - `AgentDraft.content`（`output_type=coverage_plan`）。
   - `coverage_plan_generated` 事件 payload 的 `coverage[]`（`contraction.md` 第 563 行）。
   - `SessionState.coverage[]` 的字段集合：`coverage_id`、`name`、`weight`、`status`、`evidence_refs`（`contraction.md` 第 86 行）。
   - schema 必须包含 `rationale`（出题依据，FR-4 要求）与 `source_refs`（`SourceRef` 列表）。
5. 提供至少 1 个成功示例 fixture：完整、可解析、满足 AC 2-4 全部约束的 `AgentDraft` JSON。
6. 提供至少 1 个应被 Reviewer 拒绝的失败示例 fixture，并标注具体触发的阻塞条件（复用 6-2 中 `question`/其他 output_type 阻塞条件模式，针对 `coverage_plan` 场景可自定义但必须与 `contraction.md` §4.5 source_ref policy 一致），例如：某考点缺少 `source_refs`，或考点内容偏离后端/服务端工程语境（如出现"团队管理软技能"考点）。
7. output payload schema 与两个 fixture 均不得包含禁用字段 `next_state`、`state_change`、`transition`、`commit_intent`、`event_type`（`contraction.md` 第 128-136 行）。
8. Dev Notes 中明确写出："本 Story 完成后，`3-1-planner-agent-fake-harness` 在切换为真实模型调用时必须使用本 Story 定义的 prompt template 和 output payload schema；`3-8-real-model-harness-integration` 的四个核心 Skill 前置条件之一由本 Story 满足。"

## Tasks / Subtasks

- [x] Task 1：编写 `coverage_plan_v1` 中文 prompt template（对应 AC 1-3）
  - [x] 1.1 落地到 `superinterviewer/skills/fixtures/skill_content/coverage_plan_v1/prompt_template.md`。
  - [x] 1.2 在模板中显式列出变量占位符清单及取值来源（`{resume_snippet}` 来自 `ContextPack.memory_slice`、`{job_snippet}` 同理）。
- [x] Task 2：定义 output payload schema（对应 AC 4、7）
  - [x] 2.1 落地到 `superinterviewer/skills/fixtures/skill_content/coverage_plan_v1/output_schema.json`（JSON Schema draft）。
  - [x] 2.2 交叉核对字段与 `SessionState.coverage[]`、`coverage_plan_generated` payload 一致，避免后续 EPIC 2/EPIC 1 需要做字段映射转换。
- [x] Task 3：编写成功与失败示例 fixture（对应 AC 5、6）
  - [x] 3.1 `superinterviewer/skills/fixtures/skill_content/coverage_plan_v1/success_example.json`。
  - [x] 3.2 `superinterviewer/skills/fixtures/skill_content/coverage_plan_v1/failure_example_missing_source_refs.json`。
  - [x] 3.3 `superinterviewer/skills/fixtures/skill_content/coverage_plan_v1/failure_example_out_of_domain.json`（考点偏离后端工程语境）。
- [x] Task 4：把三要素组装为完整 `SkillContract` 实例（`skill_id=coverage_plan_v1`, `version=v1`），确保能被 6-1 的 `SkillLoader` 正确加载和校验（版本、字段完整性、`allowed_agents=[PlannerAgent]`）。
- [x] Task 5：在 Dev Notes 写明本 Story 与 `3-1`、`3-8` 的前置关系（对应 AC 8）。

## Dev Notes

### 实现边界（POLICY_LAYER，只声明协议不执行）

- 本 Story 属于 EPIC 6 Skill System，Control Boundary 为 **POLICY_LAYER（策略层）**。本 Story 只**声明** prompt template 文本和 output payload schema，不实现模型调用逻辑、不执行 Agent 推理、不写状态、不提交事件。真正调用 LLM 并把返回结果转成 `AgentDraft` 的代码属于 EPIC 3（`3-1-planner-agent-fake-harness` 的 fake 阶段用固定值，`3-8-real-model-harness-integration` 阶段才真正渲染本 Story 的 prompt 并调用模型）。

### 契约不变量

- `AgentDraft.content` 必须匹配 Skill output schema（`contraction.md` 第 519 行）；不匹配时 Runtime 得到 `retryable_error`（第 521 行）。本 Story 交付的 output_schema.json 是这个校验的依据来源。
- `AgentDraft` 禁止字段：`next_state`、`state_change`、`transition`、`commit_intent`、`event_type`（`contraction.md` 第 128-136 行）——本 Story 的 fixture 必须遵守。
- source_ref policy（`contraction.md` 第 548-549 行）：Agent 生成内容必须提供 `source_refs`；`coverage_plan` 场景下必须引用简历/岗位片段。
- `PlannerAgent` 输出边界（`mvp_execution_design.md` 第 110 行）：允许输出"考点分布、下一步动作候选、推荐理由"；禁止输出"`next_state`、流程跳转、事件提交"。prompt template 措辞必须与此边界一致——只要求模型给出考点和理由，不要求模型给出"下一步该转到哪个状态"。
- FR-4 验收标准（`prd-rewritten-v2.1.md` 第 148-156 行）：至少 3 个后端/服务端工程考点；每个考点含名称、权重、出题依据、初始状态；考点分布可查看；考点不得脱离后端/服务端软件工程岗位语境。

### 可修改/新增文件位置

- `superinterviewer/skills/fixtures/skill_content/coverage_plan_v1/prompt_template.md`
- `superinterviewer/skills/fixtures/skill_content/coverage_plan_v1/output_schema.json`
- `superinterviewer/skills/fixtures/skill_content/coverage_plan_v1/success_example.json`
- `superinterviewer/skills/fixtures/skill_content/coverage_plan_v1/failure_example_missing_source_refs.json`
- `superinterviewer/skills/fixtures/skill_content/coverage_plan_v1/failure_example_out_of_domain.json`
- `superinterviewer/skills/fixtures/skill_content/coverage_plan_v1/contract.json`（组装后的完整 `SkillContract` 实例）
- 不得修改 `superinterviewer/skills/loader.py`、`enforcement.py`（6-1 所有）；本 Story 只提供 6-1 加载器要消费的内容数据。

### 不得越过的控制边界

- 不保存用户事实：`resume_snippet`/`job_snippet` 示例值必须是虚构占位文本（不得使用任何真实用户简历/岗位数据）。
- 不执行工具：本 Story 不涉及 `ToolRequest`。
- 不替代 Agent：本 Story 交付的是 Agent 要用的"配方"（prompt + schema），不是 Agent 本身的执行代码。
- 不替代 Runtime：不决定 `lifecycle_state` 转移，也不生成 `coverage_plan_generated` 事件本身（事件提交属于 Runtime/EPIC 1）。

### 依赖前置

- 硬依赖：`6-1-skill-loader-and-enforcement` 必须先完成，本 Story 组装的 `SkillContract` 实例需要能被其 `SkillLoader.load()` 正确加载并通过版本/字段完整性校验。
- 本 Story 完成后被依赖：
  - `3-1-planner-agent-fake-harness` 在切换为真实模型调用时必须使用本 Story 定义的 prompt template 和 output payload schema。
  - `3-8-real-model-harness-integration` 的四个核心 Skill 前置条件之一（`coverage_plan_v1`）由本 Story 满足；`3-8` 不得在本 Story 完成前开始真实模型接入工作。

### fake/stub 策略

- 本 Story 本身不做任何模型调用；提供的 fixture 用于：(a) 6-1 `SkillLoader` 的加载测试；(b) `3-1-planner-agent-fake-harness` 阶段直接返回 `success_example.json` 作为固定输出，驱动 EPIC 1/EPIC 2 集成测试。

### 测试方式

- JSON Schema 校验：用 output_schema.json 校验 success_example.json（应通过）与两个 failure_example（应失败或需人工标注具体违反的阻塞条件）。
- 人工/同行评审 prompt template 措辞是否符合业务约束（数量、语境限定、来源引用）。
- 集成测试延后到 EPIC 3 Story 中执行（本 Story 不写 Agent 执行代码）。

### Skill 内容三要素

#### 一、prompt template（提示模板）

```text
【角色】
你是 SuperInterviewer 系统中的 PlannerAgent（考点规划智能体），任务是为一次中文后端/服务端软件工程模拟面试会话生成初始考点覆盖计划。

【严格边界】
- 你只能输出考点分布、每个考点的权重、出题依据和初始状态；你不能输出任何流程跳转、状态迁移、事件提交或“下一步应该怎么走”的判断，这些由系统 Runtime 决定，不属于你的职责。
- 你的输出仅限于后端/服务端软件工程岗位语境；不得生成前端、产品、销售、市场、行政等与后端/服务端工程无关的考点。
- 你不能凭空编造考点；每个考点必须能追溯到下面提供的简历片段或岗位片段中的具体内容。
- 你不能引用故事库或历史会话内容；本任务只依据当前简历片段和岗位片段。
- 你不能保存或输出任何隐藏思维链（chain-of-thought）；只输出最终结构化结果和简要理由（rationale），不要输出你的逐步推理过程。

【输入】
简历片段（resume_snippet）：
{resume_snippet}

岗位片段（job_snippet）：
{job_snippet}

面试官人设（persona_id）：
{persona_id}

【任务】
基于以上简历片段和岗位片段，生成本次模拟面试会话的初始考点覆盖计划，要求：
1. 至少给出 3 个、最多 6 个后端/服务端工程考点（例如：分布式系统设计、数据库与存储、并发与性能、系统架构与技术选型、工程化与交付质量、故障排查与稳定性等具体考点，但必须结合输入内容裁剪，不要生成模板化空话考点）。
2. 每个考点包含：
   - `name`：考点名称，具体、可评估，不使用泛泛而谈的词（如“综合能力”）。
   - `weight`：0 到 1 之间的小数，表示该考点在本次会话中的相对重要程度；所有考点权重会在理由中说明相对依据，不强制精确加总为 1。
   - `rationale`：为什么选择这个考点，必须明确指出该判断依据简历片段或岗位片段中的哪一部分内容（可直接引用关键词或短句）。
   - `initial_status`：固定为 `"not_started"`。
   - `source_refs`：列出支撑该考点的来源引用，每条包含 `source_type`（`resume` 或 `job`）、片段定位信息、`summary`（该片段的简短摘要）。
3. 全部考点合起来必须能覆盖简历与岗位材料中出现的主要技术信号；不得遗漏岗位描述中明确要求的核心技术方向。
4. 只输出规定的 JSON 结构（见下方【输出格式】），不要输出任何额外的解释性文字、开场白或结束语。

【输出格式】
严格按照如下 JSON 结构输出，不要添加多余字段：
{
  "coverage": [
    {
      "coverage_id": "cov_001",
      "name": "考点名称",
      "weight": 0.30,
      "rationale": "选择该考点的理由，需引用输入片段内容",
      "initial_status": "not_started",
      "source_refs": [
        {
          "source_type": "resume",
          "source_id": "resume_snippet",
          "summary": "简历中提到的相关内容摘要"
        }
      ]
    }
  ]
}
```

#### 二、output payload schema（输出载荷结构定义）

对应 `AgentDraft.content`（`output_type=coverage_plan`），并与 `SessionState.coverage[]`、`coverage_plan_generated` 事件 payload 的 `coverage[]` 字段对齐：

| 字段 | 类型 | 必需 | 约束 |
| --- | --- | --- | --- |
| `coverage` | array | 是 | 长度 >= 3 |
| `coverage[].coverage_id` | string | 是 | 会话内唯一，格式建议 `cov_NNN` |
| `coverage[].name` | string | 是 | 非空，不得是泛化词汇（如“综合素质”） |
| `coverage[].weight` | number | 是 | 0 < weight <= 1 |
| `coverage[].rationale` | string | 是 | 非空，必须能关联到 `source_refs` 中至少一条 |
| `coverage[].initial_status` | enum | 是 | 固定为 `not_started` |
| `coverage[].source_refs` | array[`SourceRef`] | 是 | 长度 >= 1；`source_type` 只能是 `resume` 或 `job` |
| `coverage[].source_refs[].source_type` | enum | 是 | `resume` \| `job` |
| `coverage[].source_refs[].source_id` | string | 是 | 对应 `ContextPack` 中的片段 ID |
| `coverage[].source_refs[].summary` | string | 是 | 脱敏摘要，不得包含完整简历/岗位原文 |

JSON Schema（简化 draft）：

```json
{
  "type": "object",
  "required": ["coverage"],
  "properties": {
    "coverage": {
      "type": "array",
      "minItems": 3,
      "items": {
        "type": "object",
        "required": ["coverage_id", "name", "weight", "rationale", "initial_status", "source_refs"],
        "properties": {
          "coverage_id": { "type": "string", "pattern": "^cov_[0-9]{3}$" },
          "name": { "type": "string", "minLength": 2 },
          "weight": { "type": "number", "exclusiveMinimum": 0, "maximum": 1 },
          "rationale": { "type": "string", "minLength": 5 },
          "initial_status": { "type": "string", "enum": ["not_started"] },
          "source_refs": {
            "type": "array",
            "minItems": 1,
            "items": {
              "type": "object",
              "required": ["source_type", "source_id", "summary"],
              "properties": {
                "source_type": { "type": "string", "enum": ["resume", "job"] },
                "source_id": { "type": "string" },
                "summary": { "type": "string" }
              }
            }
          }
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
  "draft_id": "draft_cov_0001",
  "task_id": "task_0001",
  "session_id": "sess_0001",
  "agent_id": "PlannerAgent",
  "skill_id": "coverage_plan_v1",
  "output_type": "coverage_plan",
  "content": {
    "coverage": [
      {
        "coverage_id": "cov_001",
        "name": "分布式缓存一致性设计",
        "weight": 0.35,
        "rationale": "简历片段提到候选人负责过分布式缓存项目，需验证其对一致性方案的理解深度",
        "initial_status": "not_started",
        "source_refs": [
          { "source_type": "resume", "source_id": "resume_snippet_1", "summary": "候选人曾负责分布式缓存服务的设计与维护" }
        ]
      },
      {
        "coverage_id": "cov_002",
        "name": "高并发场景下的性能优化",
        "weight": 0.30,
        "rationale": "岗位片段要求候选人具备高并发系统优化经验",
        "initial_status": "not_started",
        "source_refs": [
          { "source_type": "job", "source_id": "job_snippet_1", "summary": "岗位描述要求具备高并发系统调优经验" }
        ]
      },
      {
        "coverage_id": "cov_003",
        "name": "数据库分库分表与存储选型",
        "weight": 0.20,
        "rationale": "简历片段提到候选人参与过数据库拆分项目",
        "initial_status": "not_started",
        "source_refs": [
          { "source_type": "resume", "source_id": "resume_snippet_2", "summary": "候选人参与过订单库分库分表迁移" }
        ]
      },
      {
        "coverage_id": "cov_004",
        "name": "系统故障排查与稳定性保障",
        "weight": 0.15,
        "rationale": "岗位片段强调线上故障处理与稳定性建设能力",
        "initial_status": "not_started",
        "source_refs": [
          { "source_type": "job", "source_id": "job_snippet_2", "summary": "岗位描述要求具备线上故障排查经验" }
        ]
      }
    ]
  },
  "source_refs": [
    { "source_type": "resume", "source_id": "resume_snippet_1", "summary": "候选人曾负责分布式缓存服务的设计与维护" },
    { "source_type": "job", "source_id": "job_snippet_1", "summary": "岗位描述要求具备高并发系统调优经验" }
  ],
  "confidence": "medium",
  "warnings": [],
  "created_at": "2026-07-02T00:00:00Z"
}
```

**失败样例 1**（应被 Reviewer 拒绝：`cov_003` 缺少 `source_refs`，违反 source_ref policy）：

```json
{
  "schema_version": "agent_draft.v1",
  "draft_id": "draft_cov_0002",
  "task_id": "task_0002",
  "session_id": "sess_0002",
  "agent_id": "PlannerAgent",
  "skill_id": "coverage_plan_v1",
  "output_type": "coverage_plan",
  "content": {
    "coverage": [
      {
        "coverage_id": "cov_001",
        "name": "分布式缓存一致性设计",
        "weight": 0.5,
        "rationale": "简历片段提到候选人负责过分布式缓存项目",
        "initial_status": "not_started",
        "source_refs": [
          { "source_type": "resume", "source_id": "resume_snippet_1", "summary": "候选人曾负责分布式缓存服务" }
        ]
      },
      {
        "coverage_id": "cov_002",
        "name": "高并发场景下的性能优化",
        "weight": 0.3,
        "rationale": "岗位要求高并发经验",
        "initial_status": "not_started",
        "source_refs": [
          { "source_type": "job", "source_id": "job_snippet_1", "summary": "岗位要求高并发调优经验" }
        ]
      },
      {
        "coverage_id": "cov_003",
        "name": "数据库分库分表",
        "weight": 0.2,
        "rationale": "候选人参与过数据库拆分",
        "initial_status": "not_started",
        "source_refs": []
      }
    ]
  },
  "source_refs": [],
  "confidence": "low",
  "warnings": [],
  "created_at": "2026-07-02T00:00:00Z"
}
```

违反原因：`coverage[2]`（`cov_003`）的 `source_refs` 为空数组，违反 output payload schema 中 `source_refs` 最小长度为 1 的约束，也违反 `contraction.md` 第 548 行 source_ref policy（"Agent 生成内容必须提供 `source_refs`"）。Reviewer 应判定为 `blocking_error` 或 `retryable_error`（取决于 `SkillContract.blocking_conditions` 的严格程度，建议按 6-2 的阻塞条件模式判定为需要 Runtime 拒绝提交）。

**失败样例 2**（应被 Reviewer 拒绝：考点偏离后端/服务端工程语境）：

```json
{
  "schema_version": "agent_draft.v1",
  "draft_id": "draft_cov_0003",
  "task_id": "task_0003",
  "session_id": "sess_0003",
  "agent_id": "PlannerAgent",
  "skill_id": "coverage_plan_v1",
  "output_type": "coverage_plan",
  "content": {
    "coverage": [
      {
        "coverage_id": "cov_001",
        "name": "团队沟通与协作软技能",
        "weight": 0.4,
        "rationale": "候选人简历中提到参与过跨团队协作",
        "initial_status": "not_started",
        "source_refs": [
          { "source_type": "resume", "source_id": "resume_snippet_3", "summary": "候选人参与过跨团队项目协作" }
        ]
      },
      {
        "coverage_id": "cov_002",
        "name": "市场推广与用户增长策略",
        "weight": 0.3,
        "rationale": "岗位片段提到过增长指标",
        "initial_status": "not_started",
        "source_refs": [
          { "source_type": "job", "source_id": "job_snippet_3", "summary": "岗位描述提到业务增长目标" }
        ]
      },
      {
        "coverage_id": "cov_003",
        "name": "前端页面交互设计",
        "weight": 0.3,
        "rationale": "简历中提到参与过前端页面评审",
        "initial_status": "not_started",
        "source_refs": [
          { "source_type": "resume", "source_id": "resume_snippet_4", "summary": "候选人参与过前端页面评审会议" }
        ]
      }
    ]
  },
  "source_refs": [
    { "source_type": "resume", "source_id": "resume_snippet_3", "summary": "候选人参与过跨团队项目协作" }
  ],
  "confidence": "low",
  "warnings": ["考点疑似脱离后端/服务端工程岗位语境"],
  "created_at": "2026-07-02T00:00:00Z"
}
```

违反原因：全部三个考点（团队沟通软技能、市场推广、前端页面交互）均不属于后端/服务端软件工程考点，违反 FR-4 验收标准"考点不得脱离后端/服务端软件工程岗位语境"（`prd-rewritten-v2.1.md` 第 156 行），也违反 `ReviewResult.policy_checks.domain_scope_valid` 校验（`contraction.md` 第 155 行）。Reviewer 应判定为 `blocking_error`。

**本 Story 完成后，`3-1-planner-agent-fake-harness` 在切换为真实模型调用时必须使用本 Story 定义的 prompt template 和 output payload schema；`3-8-real-model-harness-integration` 的四个核心 Skill 前置条件之一由本 Story 满足。**

### Project Structure Notes

- 本 Story 的产出物全部是数据/文档文件（prompt 模板文本、JSON Schema、fixture JSON），不新增可执行代码模块；`SkillContract` 实例的组装可以是一个简单的 JSON 文件（`contract.json`），由 6-1 的 `SkillLoader` 在运行期读取。
- 若 `3-1-planner-agent-fake-harness` 已经先行开发并使用了不同于本 Story 的固定输出结构，需要在集成阶段对齐到本 Story 的 output payload schema，以免出现两套不一致的 `coverage_plan` 结构。

### References

- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md` 第 176-198 行（3.6 Skill System Placement，`coverage_plan_v1` → `PlannerAgent`）。
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md` 第 82-118 行（1.2 Agent Interface，`PlannerAgent` 输出边界：允许"考点分布、下一步动作候选、推荐理由"，禁止"`next_state`、流程跳转、事件提交"）、第 558-564 行（3.2 创建会话子流程，PlannerAgent 返回 `coverage_plan`，Reviewer 通过后提交 `coverage_plan_generated`）。
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md` 第 86 行（`SessionState.coverage[]` 字段）、第 563 行（`coverage_plan_generated` 事件 payload）、第 128-136 行（`AgentDraft` 禁用字段）、第 548-549 行（source_ref policy）。
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01\prd-rewritten-v2.1.md` 第 148-156 行（FR-4 生成初始考点分布及验收标准）。
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md` 第 546-576 行（SKILL CONTENT READINESS，明确 `coverage_plan_v1` 是 4 个必须在 `3-8-real-model-harness-integration` 之前完成的核心 Skill 之一）。

## Dev Agent Record

### Context Reference

- Story：`_bmad-output/implementation-artifacts/stories/6-3-skill-content-coverage-plan-v1.md`
- Sprint：`_bmad-output/implementation-artifacts/sprint-status.yaml`
- Preflight：`_bmad-output/implementation-artifacts/audits/preflight/6-3-skill-content-coverage-plan-v1-preflight-20260707-2307.md`
- Ledger：`_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md`
- 前置核对：`6-1-skill-loader-and-enforcement` 与传递前置 `0-6-skill-contract-schema` 在 Story / sprint / story-index 中均为 `done`；6-1 复审、完成登记与 `SkillLoader` 产物存在；0-6 schema/validator 产物存在。

### Agent Model Used

GPT-5 Codex

### Debug Log

- 已读取 Story、`sprint-status.yaml`、preflight、phase issue ledger 全文，并再次核对前置 Story 状态与产物。
- Conditional Preflight Triage：Preflight Verdict=`CONDITIONAL_GO`；P0=`无`；P1=`P1-1 schema 字段名与 SessionState.coverage[] 不一致`、`P1-2 SkillContract.version 风险`；P2=`P2-1 PHASE-ISSUE-010`、`P2-2 contract.json 发现机制`、`P2-3 12 个 SkillContract 字段`、`P2-4 POLICY_LAYER/EXECUTION 协议措辞张力`、`P2-5 FR-4 原文核对`。
- Story Issue IDs：`PHASE-ISSUE-010`。
- Issue 分类：P1-1=`IN_SCOPE_FOR_DEV`；P1-2=`IN_SCOPE_FOR_DEV`；P2-1/`PHASE-ISSUE-010`=`IN_SCOPE_FOR_DEV`；P2-2=`IN_SCOPE_FOR_DEV`；P2-3=`IN_SCOPE_FOR_DEV`；P2-4=`DEFERRED_NON_BLOCKING`；P2-5=`IN_SCOPE_FOR_DEV`。阻塞类分类为空。
- 字段裁定：`coverage_plan_v1` output payload 直接使用 `status="new"` 与 `evidence_refs`，对齐 `SessionState.coverage[]` / `coverage_plan_generated`，不采用需要后续转换的 `initial_status` / `source_refs`。
- Red：新增 `tests/test_skill_content_coverage_plan.py` 后运行 `python -B -m unittest tests.test_skill_content_coverage_plan -q`，确认因 `prompt_template.md`、`output_schema.json`、`success_example.json`、失败 fixture 与 `contract.json` 缺失而失败。
- Green：新增 6 个 `coverage_plan_v1` Skill 内容文件；`contract.json` 使用 `version="skill_contract.v1"`，包含全部 `SKILL_CONTRACT_FIELDS`，`allowed_agents=["PlannerAgent"]`，并嵌入与 `output_schema.json` 一致的 `content_schema`。
- P2-2 处理方式：6-1 `SkillLoader` 的 registry 目录语义是“只包含 SkillContract JSON 的目录”；本 Story 的 mixed fixture 目录同时包含 AgentDraft 示例，因此测试用临时 dedicated registry 复制 `contract.json` 后调用 `SkillLoader(registry_dir).load("coverage_plan_v1")`，不修改 6-1 loader 或全局 registry。
- `python -B -m unittest tests.test_skill_content_coverage_plan -q`：6/6 OK。
- `python -B -m unittest tests.test_skill_loader tests.test_skill_content_coverage_plan -q`：15/15 OK。
- `python -B -m superinterviewer.contracts.validate`：`ok: true`。
- `python -B -m compileall superinterviewer tests -q`：通过。
- `python -B -m unittest discover -s tests -p "test_*.py" -q`：263/263 OK。
- `python C:\Users\Administrator\.codex\plugins\cache\sisyphuslabs\omo\4.12.1\skills\programming\scripts\python\check-no-excuse-rules.py tests\test_skill_content_coverage_plan.py`：no violations。
- `git diff --check`：通过；仅输出既有 LF/CRLF 工作树提示。

### Completion Notes

- 已交付 `coverage_plan_v1` 中文 prompt template，包含 `{resume_snippet}`、`{job_snippet}`、`{persona_id}` 占位符、FR-4 数量/语境/来源引用约束，以及 Runtime 边界声明。
- 已交付 output payload schema，采用 `coverage[].coverage_id/name/weight/status/rationale/evidence_refs`，避免 EPIC 1/EPIC 2 后续字段映射转换。
- 已交付 1 个成功 `AgentDraft` fixture 与 2 个失败 fixture：缺少 evidence refs 触发 `missing_source_refs`，偏离后端/服务端工程语境触发 `domain_scope_invalid`。
- 已交付完整 `SkillContract` 实例；测试证明其通过 6-1 `SkillLoader` 版本/字段完整性校验与 `SkillContractEnforcer.check_output_schema` 成功/失败路径。
- 本 Story 未新增依赖，未修改 `superinterviewer/skills/loader.py`、`enforcement.py`、`errors.py`，未触碰 Runtime/Storage/Tool/Agent 产品实现，未修改台账文件。
- Dev Handoff Ledger Suggestion：`PHASE-ISSUE-010` 在开发交接时建议从 `OPEN` 更新为 `RESOLVED_PENDING_REVIEW`（内容已实现并有测试/fixture 证据，等待 code review）；`PHASE-ISSUE-001` 由后续 done registration 阶段按复审证据标准处理。
- Dev Handoff Status Transition：开发交接时 Story 与 sprint-status 已从 `ready-for-dev` 推进到 `review`；`done` 登记必须另行基于复审证据执行。
- Done Registration：2026-07-08 00:50 采用复审 `_bmad-output/implementation-artifacts/audits/code-review/6-3-skill-content-coverage-plan-v1-review-20260708-0031.md` 的 `Verdict: PASS` / `Done Eligibility: YES` / `Allowed Status Transition: review -> done`，代码提交 `f766a1eb84bf5d16d12f42d073dde965d316faf3`，完成 `review -> done` 登记。
- P2 Disposition：P2-2（`story-index.md` 状态快照滞后）已在本次登记修复；P2-1 保留 `fix-before-wave-closeout`；P2-3 保留 `defer`；P2-4 保留 `fix-before-integration`。

### File List

- `_bmad-output/implementation-artifacts/stories/6-3-skill-content-coverage-plan-v1.md`
- `_bmad-output/implementation-artifacts/sprint-status.yaml`
- `superinterviewer/skills/fixtures/skill_content/coverage_plan_v1/prompt_template.md`
- `superinterviewer/skills/fixtures/skill_content/coverage_plan_v1/output_schema.json`
- `superinterviewer/skills/fixtures/skill_content/coverage_plan_v1/success_example.json`
- `superinterviewer/skills/fixtures/skill_content/coverage_plan_v1/failure_example_missing_source_refs.json`
- `superinterviewer/skills/fixtures/skill_content/coverage_plan_v1/failure_example_out_of_domain.json`
- `superinterviewer/skills/fixtures/skill_content/coverage_plan_v1/contract.json`
- `tests/test_skill_content_coverage_plan.py`

## Change Log

- 2026-07-08 00:00：实现 `coverage_plan_v1` Skill 内容三要素、成功/失败 fixture、完整 `SkillContract` 与 unittest 证据；Story 与 sprint-status 推进到 `review`。
- 2026-07-08 00:50：基于复审 PASS / Done Eligibility YES / Allowed Status Transition `review -> done` 与代码提交 `f766a1e`，完成 Story、sprint-status、story-index、ledger 的 `done` 状态登记。
