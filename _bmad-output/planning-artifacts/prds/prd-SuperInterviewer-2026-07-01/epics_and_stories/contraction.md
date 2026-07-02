# CONTRACT LAYER

> 本文件从 `epics_v2-1.md`、`mvp_execution_design.md`、`final-architecture-v1.md` 和 `control-resolution-plan.md` 抽取显式 Contract Layer（契约层）。
>
> 本文件只做 contract extraction（契约抽取）：不修改 EPIC（史诗）目标、范围、依赖、验收标准或架构控制权。

## 0. Contract Layer Invariants（契约层不变量）

| ID | Contract Rule（契约规则） |
| --- | --- |
| CL-INV-01 | Contract Layer（契约层）只声明 schema（结构定义）、枚举、边界规则和校验入口，不拥有 STATE（状态）、FLOW（流程）、EXECUTION（执行）、TOOL ACCESS（工具访问）或 MEMORY（记忆）。 |
| CL-INV-02 | Runtime（运行时）是唯一 CONTROL_PLANE（控制面）、STATE OWNER（状态所有者）和 FLOW OWNER（流程所有者）。 |
| CL-INV-03 | EPIC（史诗）只能消费或实现 contract（契约），不能把 contract 定义埋回 EPIC 文本。 |
| CL-INV-04 | `events.jsonl` 是唯一会话事实源；`state.json` 是可重建快照。 |
| CL-INV-05 | `blocking_issue=fact_conflict` 是正交阻塞标记，不是第四种 lifecycle state（生命周期状态）。 |
| CL-INV-06 | Agent（智能体）输出必须降级为 `AgentDraft` 或 `ReviewResult`；Tool（工具）输出必须降级为 `ToolResult`；任一输出不得绕过 Runtime 影响 state（状态）。 |

## 1. CORE DATA CONTRACTS（核心数据契约）

### 1.1 Common Types（通用类型）

| Contract（契约） | Required Fields（必需字段） | Enum / Constraint（枚举/约束） |
| --- | --- | --- |
| `SourceRef` | `source_type`、`source_id`、`path`、`span.start`、`span.end`、`summary` | `source_type` 只能是 `resume`、`job`、`session`、`question`、`answer`、`feedback`、`report`、`story_card`、`tool_result`。 |
| `PrivacyClass` | value | 只能是 `public`、`private`、`sensitive`。 |
| `Confidence` | value | 只能是 `high`、`medium`、`low`。 |

### 1.2 DomainEvent schema（领域事件结构定义）

`DomainEvent` 是 `events.jsonl` 的唯一写入单元。每行一个 JSON（JavaScript Object Notation，数据交换格式）对象。

| Field（字段） | Type / Enum（类型/枚举） | Contract Rule（契约规则） |
| --- | --- | --- |
| `schema_version` | string | 固定为 `domain_event.v1`。 |
| `event_id` | string | 全局唯一，不复用。 |
| `event_type` | enum | 只能来自允许事件枚举。 |
| `aggregate_type` | string | MVP（Minimum Viable Product，最小可行产品）会话聚合为 `session`。 |
| `aggregate_id` | string | 聚合 ID。 |
| `session_id` | string | 当前会话 ID。 |
| `sequence` | integer | 单会话内严格递增。 |
| `causation_id` | string | 触发命令或上游原因 ID。 |
| `correlation_id` | string | 单次运行或链路关联 ID。 |
| `occurred_at` | datetime | ISO 8601 时间戳。 |
| `actor.type` | enum | `user`、`runtime`、`agent`、`tool`。 |
| `actor.id` | string | 参与者 ID。 |
| `payload` | object | 必须匹配该 `event_type` 的专属 payload schema（载荷结构定义）。 |
| `source_refs` | list[`SourceRef`] | 除注册简历/岗位等原始输入事件外，Agent 生成内容必须提供来源引用。 |
| `privacy_class` | `PrivacyClass` | 默认按本地隐私边界标记。 |
| `audit_summary` | string | 可保存审计摘要，不得包含 hidden chain-of-thought（隐藏思维链）。 |

允许事件枚举：

| event_type | Source（来源） |
| --- | --- |
| `resume_registered` | 用户输入 / Runtime 提交 |
| `job_registered` | 用户输入 / Runtime 提交 |
| `session_created` | Runtime |
| `coverage_plan_generated` | PlannerAgent -> ReviewerAgent -> Runtime |
| `question_created` | WriterAgent -> ReviewerAgent -> Runtime |
| `answer_submitted` | 用户输入 -> Runtime |
| `feedback_generated` | EvaluatorAgent -> ReviewerAgent -> Runtime |
| `conflict_detected` | ConflictAgent -> ReviewerAgent -> Runtime |
| `conflict_resolved` | 用户处理选择 -> Runtime |
| `next_actions_generated` | Runtime |
| `session_ended` | 用户结束意图 -> Runtime |
| `report_generated` | ReportAgent -> ReviewerAgent -> Runtime |
| `story_candidate_added` | StoryAgent -> ReviewerAgent -> Runtime |
| `story_card_upserted` | StoryAgent -> ReviewerAgent -> Runtime |
| `story_card_confirmed` | 用户确认 -> Runtime |
| `runtime_error_recorded` | Runtime |

### 1.3 SessionState schema（会话状态结构定义）

`SessionState` 对应 `state.json`。它是从 `events.jsonl` 重放得到的可重建快照，不是事实源。

| Field（字段） | Type / Enum（类型/枚举） | Contract Rule（契约规则） |
| --- | --- | --- |
| `schema_version` | string | 固定为 `session_state.v1`。 |
| `session_id` | string | 当前会话 ID。 |
| `lifecycle_state` | enum | 只能是 `in_progress`、`pending_report`、`completed`。 |
| `blocking_issue` | enum or null | 只能是 `null` 或 `fact_conflict`。 |
| `resume_id` | string | 会话绑定简历 ID。 |
| `job_id` | string | 会话绑定岗位 ID。 |
| `persona_id` | string | 会话 persona（角色设定）ID。 |
| `current_question_id` | string or null | 当前题目 ID。 |
| `coverage[]` | list | 每项包含 `coverage_id`、`name`、`weight`、`status`、`evidence_refs`。 |
| `question_order[]` | list[string] | 题目顺序。 |
| `answer_status.last_answer_id` | string or null | 最近回答 ID。 |
| `answer_status.pending_feedback_answer_id` | string or null | 待点评回答 ID。 |
| `next_actions[]` | list | Runtime 生成的状态感知下一步动作。 |
| `report.status` | enum | `not_requested`、`pending`、`generated`。 |
| `report.path` | string or null | 报告路径。 |
| `report.generated_event_id` | string or null | 报告生成事件 ID；不为空后禁止第二次 `report_generated`。 |
| `story_deposit.candidate_count` | integer | 故事候选数。 |
| `story_deposit.unreviewed_card_count` | integer | 未核对故事卡片数。 |
| `last_event_id` | string | 最新事件 ID。 |
| `last_sequence` | integer | 必须等于 `events.jsonl` 最后一条事件的 `sequence`。 |
| `updated_at` | datetime | ISO 8601 时间戳。 |

状态约束：

| Constraint（约束） | Rule（规则） |
| --- | --- |
| 生命周期枚举 | `lifecycle_state` 只能是三态：`in_progress`、`pending_report`、`completed`。 |
| 阻塞标记 | `blocking_issue` 只能是 `null` 或 `fact_conflict`。 |
| 完成态 | `completed` 时 `blocking_issue` 必须为 `null`。 |
| 报告状态 | `report.status=generated` 时 `lifecycle_state` 必须为 `completed`。 |
| 报告幂等 | `report.generated_event_id` 已存在时，不允许第二次 `report_generated`。 |

### 1.4 AgentDraft schema（智能体草稿结构定义）

| Field（字段） | Type / Enum（类型/枚举） | Contract Rule（契约规则） |
| --- | --- | --- |
| `schema_version` | string | 固定为 `agent_draft.v1`。 |
| `draft_id` | string | 草稿 ID。 |
| `task_id` | string | Runtime 分配的任务 ID。 |
| `session_id` | string | 当前会话 ID。 |
| `agent_id` | enum | `PlannerAgent`、`WriterAgent`、`EvaluatorAgent`、`ConflictAgent`、`ReportAgent`、`StoryAgent`、`ReviewerAgent`。 |
| `skill_id` | string | 绑定的 SkillContract（技能契约）ID。 |
| `output_type` | enum | `coverage_plan`、`question`、`feedback`、`conflict`、`next_actions`、`report`、`story_card`。 |
| `content` | object | 必须匹配 Skill output schema（技能输出结构定义）。 |
| `source_refs` | list[`SourceRef`] | 必须提供，除非 SkillContract 明确允许 warnings（警告）替代。 |
| `confidence` | `Confidence` | 输出置信度。 |
| `warnings` | list[string] | 明确警告。 |
| `audit_summary` | string | 可保存依据摘要，不包含隐藏思维链。 |
| `created_at` | datetime | ISO 8601 时间戳。 |

禁止字段：

| Forbidden Field（禁用字段） | Runtime Behavior（运行时行为） |
| --- | --- |
| `next_state` | 直接 `blocking_error`，不写事件。 |
| `state_change` | 直接 `blocking_error`，不写事件。 |
| `transition` | 直接 `blocking_error`，不写事件。 |
| `commit_intent` | 直接 `blocking_error`，不写事件。 |
| `event_type` | 直接 `blocking_error`，不写事件。 |

### 1.5 ReviewResult schema（审查结果结构定义）

| Field（字段） | Type / Enum（类型/枚举） | Contract Rule（契约规则） |
| --- | --- | --- |
| `schema_version` | string | 固定为 `review_result.v1`。 |
| `review_id` | string | 审查 ID。 |
| `draft_id` | string | 被审查草稿 ID。 |
| `task_id` | string | Runtime 分配的任务 ID。 |
| `session_id` | string | 当前会话 ID。 |
| `reviewer_agent_id` | string | 审查 Agent ID，MVP 使用 `ReviewerAgent`。 |
| `decision` | enum | `accepted`、`retryable_error`、`blocking_error`。 |
| `issues` | list | 审查问题。 |
| `required_changes` | list | 必要修改项。 |
| `policy_checks.schema_valid` | boolean | schema 校验结果。 |
| `policy_checks.source_refs_valid` | boolean | 来源引用校验结果。 |
| `policy_checks.privacy_valid` | boolean | 隐私边界校验结果。 |
| `policy_checks.state_valid` | boolean | 状态字段/状态影响校验结果。 |
| `policy_checks.domain_scope_valid` | boolean | 中文后端/服务端岗位范围校验结果。 |
| `policy_checks.no_hidden_chain_of_thought` | boolean | 隐藏思维链检查结果。 |
| `accepted_draft_hash` | string or null | 被接受草稿摘要哈希。 |
| `audit_summary` | string | 审查摘要，不包含隐藏思维链。 |
| `created_at` | datetime | ISO 8601 时间戳。 |

决策行为：

| decision | Runtime Behavior（运行时行为） |
| --- | --- |
| `accepted` | Runtime 二次 StateGuard（状态守卫）通过后生成并提交 `DomainEvent`。 |
| `retryable_error` | Runtime 最多触发 1 次有限重试，不写事件。 |
| `blocking_error` | Runtime 返回阻塞原因，不写事件。 |

### 1.6 ToolRequest / ToolResult schema（工具请求/工具结果结构定义）

#### ToolRequest

| Field（字段） | Type / Enum（类型/枚举） | Contract Rule（契约规则） |
| --- | --- | --- |
| `schema_version` | string | 固定为 `tool_request.v1`。 |
| `request_id` | string | 工具请求 ID。 |
| `task_id` | string | Runtime 任务 ID。 |
| `caller` | string | 只能由 Runtime 生成有效工具请求。 |
| `tool_name` | string | 工具名，必须在 allowlist（允许列表）中。 |
| `operation` | enum | 至少区分 `read` 与写入型 operation（操作）。 |
| `scope.scope_type` | string | 必须限定到当前任务所需范围。 |
| `scope.session_id` | string or null | 会话范围。 |
| `scope.resource_ids[]` | list[string] | 限定资源 ID。 |
| `privacy_class` | `PrivacyClass` | 请求隐私等级。 |
| `arguments` | object | 工具参数。 |
| `source_refs_required` | boolean | 有效结果默认要求来源引用。 |
| `created_at` | datetime | ISO 8601 时间戳。 |

#### ToolResult

| Field（字段） | Type / Enum（类型/枚举） | Contract Rule（契约规则） |
| --- | --- | --- |
| `schema_version` | string | 固定为 `tool_result.v1`。 |
| `result_id` | string | 工具结果 ID。 |
| `request_id` | string | 对应工具请求 ID。 |
| `tool_name` | string | 工具名。 |
| `status` | enum | 只能是 `ok`、`denied`、`error`。 |
| `data` | object | 工具数据，默认是 untrusted context（不可信上下文）。 |
| `source_refs` | list[`SourceRef`] | 有效结果必须提供来源引用。 |
| `warnings` | list[string] | 警告。 |
| `error` | object or null | 错误摘要、错误码、ID，不得含完整隐私正文。 |
| `privacy_summary` | string | 脱敏说明。 |
| `created_at` | datetime | ISO 8601 时间戳。 |

`ToolResult` 禁止包含 `event_type`、`state_change` 或 `DomainEvent`。

### 1.7 CliViewModel schema（命令行视图模型结构定义）

`CliViewModel` 是 Runtime 返回给 CLI（Command Line Interface，命令行界面）的唯一用户可见输出模型。它只表达现有 source contract（来源契约）中的可渲染字段，不新增展示功能。

| Field（字段） | Source Contract（来源契约） | Contract Rule（契约规则） |
| --- | --- | --- |
| `session_id` | `SessionState.session_id` | 绑定当前会话。 |
| `lifecycle_state` | `SessionState.lifecycle_state` | CLI `/menu` 必须基于当前生命周期展示动作。 |
| `blocking_issue` | `SessionState.blocking_issue` | `fact_conflict` 存在时，不展示继续模拟或报告生成动作。 |
| `state_decision` | `StateDecision` | 只能表达 `Allowed`、`Blocked`、`ReadOnly`。 |
| `allowed_actions` | Runtime StateGuard | 只包含当前状态允许动作。 |
| `current_question` | `SessionState.current_question_id` + question source refs | 展示当前题、考点和出题理由。 |
| `feedback_summary` | `feedback_generated` event | 展示点评摘要、证据、失分点、改进建议。 |
| `report_path` | `SessionState.report.path` | 报告生成后展示路径。 |
| `story_card_paths` | story event / state summary | 展示故事卡片产物路径或未核对状态。 |
| `message` | Runtime | 错误、阻塞或只读提示；不得包含隐藏思维链。 |
| `source_refs` | list[`SourceRef`] | 用户可见输出可追溯。 |
| `privacy_summary` | string | 展示脱敏摘要，不展示完整隐私正文。 |

完整 JSON（JavaScript Object Notation，数据交换格式）示例：

```json
{
  "schema_version": "cli_view_model.v1",
  "session_id": "session_20260701_001",
  "lifecycle_state": "in_progress",
  "blocking_issue": null,
  "state_decision": "Allowed",
  "allowed_actions": [
    {
      "action": "answer",
      "label": "回答当前问题",
      "reason": "当前有未回答问题"
    },
    {
      "action": "follow_up",
      "label": "继续追问",
      "reason": "上一轮回答中有可深入的技术细节"
    },
    {
      "action": "repeat_answer",
      "label": "重复回答",
      "reason": null
    },
    {
      "action": "select_coverage",
      "label": "选择考点继续模拟",
      "reason": null
    },
    {
      "action": "end_session",
      "label": "结束模拟",
      "reason": null
    }
  ],
  "current_question": {
    "question_id": "q_003",
    "question_text": "请描述你在分布式系统中处理数据一致性的经验",
    "coverage_id": "cov_001",
    "coverage_name": "分布式系统设计",
    "rationale": "简历中提到了分布式缓存项目，需要验证一致性方案理解深度",
    "source_refs": []
  },
  "feedback_summary": {
    "has_feedback": true,
    "score": {
      "weighted_total": 3.8,
      "dimensions": [
        {
          "name": "技术深度",
          "weight": 0.30,
          "score": 4.0,
          "rationale": "...",
          "gains": ["..."],
          "losses": ["..."],
          "improvements": ["..."]
        }
      ],
      "training_disclaimer": "评分用于训练改进，不代表真实招聘评价"
    },
    "reference_answer_available": true,
    "source_refs": []
  },
  "next_actions": [
    {
      "action": "follow_up",
      "reason": "建议深入追问缓存失效场景的处理"
    }
  ],
  "report_path": null,
  "story_deposit_summary": {
    "candidate_count": 0,
    "unreviewed_card_count": 0,
    "card_paths": []
  },
  "message": null,
  "source_refs": [],
  "privacy_summary": "未返回完整简历或完整回答正文"
}
```

字段约束：

| 字段 | 类型 | 约束 |
|------|------|------|
| `schema_version` | string | 固定为 `cli_view_model.v1` |
| `session_id` | string or null | 无活跃会话时为 null |
| `lifecycle_state` | enum or null | 只能是 `in_progress`、`pending_report`、`completed` 或 null（无会话） |
| `blocking_issue` | enum or null | 只能是 `null` 或 `fact_conflict` |
| `state_decision` | enum | `Allowed`、`Blocked`、`ReadOnly` |
| `allowed_actions[]` | list | 每项包含 `action`（枚举）、`label`（展示文案）、`reason`（推荐理由或 null） |
| `allowed_actions[].action` | enum | `answer`、`follow_up`、`repeat_answer`、`select_coverage`、`end_session`、`generate_report`、`deposit_story`、`handle_conflict`、`view_evidence`、`view_report`、`view_story_library`、`view_history`、`exit` |
| `current_question` | object or null | 包含 `question_id`、`question_text`、`coverage_id`、`coverage_name`、`rationale`、`source_refs` |
| `feedback_summary` | object or null | 包含 `has_feedback`、`score`（可选）、`reference_answer_available`、`source_refs` |
| `feedback_summary.score.training_disclaimer` | string | 必须包含训练用途边界声明（FR-16） |
| `next_actions[]` | list | 来自 FR-9 的四类动作候选 |
| `report_path` | string or null | 报告生成后才有值 |
| `story_deposit_summary` | object | 包含 `candidate_count`、`unreviewed_card_count`、`card_paths`；对应上方来源映射中的 story event / state summary。 |
| `message` | string or null | 错误、阻塞或只读提示；不得包含隐藏思维链 |
| `source_refs` | list[SourceRef] | 用户可见输出可追溯 |
| `privacy_summary` | string | 脱敏摘要 |

禁止字段：

CliViewModel 不得包含：`event_type`、`state_change`、`DomainEvent`、`hidden_chain_of_thought`、完整简历正文、完整回答正文、完整故事卡片正文。

## 2. EXECUTION CONTRACTS（执行契约）

### 2.1 RawCommand -> SessionCommand mapping（原始命令到会话命令映射）

| Step（步骤） | Input（输入） | Owner（所有者） | Gate（门禁） | Output（输出） | Constraint（约束） |
| --- | --- | --- | --- | --- | --- |
| 1 | 用户命令、多行回答、`/menu`、`/done`、`/exit`、创建会话选择 | CLI Shell（命令行外壳） | 输入格式校验 | `RawCommand` | CLI 只生成命令，不写事件。 |
| 2 | `RawCommand` | Runtime / `CommandRouter` | 标准化 | `SessionCommand` | `route_command` 只做命令标准化，不做最终 flow decision（流程决策）。 |
| 3 | `SessionCommand` + 当前 `SessionState` | Runtime / `StateGuard` | 三态与阻塞检查 | `Allowed` / `Blocked` / `ReadOnly` | `blocking_issue=fact_conflict` 优先于继续模拟和报告生成。 |

最低映射规则：

| RawCommand Intent（原始命令意图） | SessionCommand Role（会话命令角色） | State Rule（状态规则） |
| --- | --- | --- |
| 创建会话选择简历/岗位/persona | 创建会话候选命令 | Runtime 可提交 `session_created` 并进入 `in_progress`。 |
| 多行回答提交 | 回答提交候选命令 | Runtime 先提交 `answer_submitted`，再触发反馈和冲突审查流程。 |
| `/menu` | 只读菜单命令 | 不修改状态，只返回当前允许动作。 |
| `/done` | 结束意图命令 | Runtime 决定能否进入 `pending_report` 或被阻塞。 |
| `/exit` | 退出/恢复展示命令 | 不修改状态，只展示 Runtime 或只读快照提供的最新状态摘要。 |
| 冲突处理选择 | 冲突处理候选命令 | Runtime 构建冲突处理 `ContextPack`，审查后提交 `conflict_resolved`。 |
| 报告生成请求 | 报告请求候选命令 | 只允许在 `pending_report` 且 `blocking_issue=null` 时执行。 |

### 2.2 AgentTask definition（智能体任务定义）

| Field（字段） | Type / Enum（类型/枚举） | Contract Rule（契约规则） |
| --- | --- | --- |
| `task_id` | string | Runtime 分配的任务 ID。 |
| `session_id` | string | 当前会话 ID。 |
| `agent_id` | enum | `PlannerAgent`、`WriterAgent`、`EvaluatorAgent`、`ConflictAgent`、`ReportAgent`、`StoryAgent`、`ReviewerAgent`。 |
| `skill_id` | string | 绑定唯一 `SkillContract`。 |
| `output_type` | enum | `coverage_plan`、`question`、`feedback`、`conflict`、`next_actions`、`report`、`story_card`。 |
| `context_pack_id` | string | Runtime 构建的上下文包 ID。 |
| `retry_count` | integer | 有限重试计数；MVP 默认最大 1 次。 |

### 2.3 ContextPlan definition（上下文计划定义）

`ContextPlan` 由 Runtime 基于 `SessionCommand` 生成，作为 Memory（记忆）读取的计划输入。Memory 不直接决策。

| Field / Obligation（字段/义务） | Contract Rule（契约规则） |
| --- | --- |
| `session_id` | 限定当前会话。 |
| `task_type` | 可由 `AgentTask.output_type` 或当前命令推导，用于上下文最小化。 |
| `scope` | 限定简历、岗位、当前题、当前回答、相关故事片段或报告候选范围。 |
| `source_ref_policy` | 要求输出可回溯到来源文件、事件或故事卡片。 |
| forbidden output（禁用输出） | `ContextPlan` 不得表达 `next_action`、`transition`、`state_change`。 |

### 2.4 ContextPack definition（上下文包定义）

`ContextPack` 由 `ContextPackBuilder.build(plan: ContextPlan, memory: MemorySlice) -> ContextPack` 生成，供 Agent 和 Reviewer 使用。

| Task（任务） | Required Context（必需上下文） | Constraint（约束） |
| --- | --- | --- |
| 出题任务 | 当前简历、岗位、考点所需片段 | 不主动读取完整故事库。 |
| 评分任务 | 题目、回答、考点、必要来源引用 | 必须能支持证据化点评。 |
| 冲突检测 | 当前会话、简历、岗位、相关故事片段 | 必须片段化并带 `source_refs`。 |
| 报告生成 | 已完成或待报告会话事实、反馈、冲突状态、样本不足标记 | 只允许在 `pending_report` 且 `blocking_issue=null`。 |
| 故事沉淀 | 完成会话或报告候选、来源会话、题号、冲突状态 | 自动故事卡片默认 `unreviewed`。 |

通用规则：

| Rule（规则） | Constraint（约束） |
| --- | --- |
| 最小上下文 | 按任务最小化模型输入。 |
| 可追溯 | 每个事实片段必须有 `source_refs`。 |
| 无流程动作 | 不得包含 `next_action`、`transition`、`state_change`。 |
| 无自由检索 | Agent 不得自由读取完整工作区。 |

### 2.5 MemorySlice definition（记忆片段定义）

`MemorySlice` 是 `MemoryReadAdapter.read_for_context(plan: ContextPlan) -> MemorySlice` 的输出。它只提供 facts（事实）、read model（读模型）、source_refs（来源引用）和 replay data（重放数据）。

| Field / Segment（字段/片段） | Contract Rule（契约规则） |
| --- | --- |
| `facts` | 当前任务需要的本地事实。 |
| `source_refs` | 每个事实的来源引用。 |
| `summaries` | 可保存摘要，不包含隐藏思维链。 |
| `replay_data` | 用于恢复、审计和 source_refs 回看。 |
| `privacy_class` | 按 `PrivacyClass` 标记。 |
| forbidden output（禁用输出） | 不得返回 `next_action`、`transition`、`state_change`。 |

### 2.6 ReviewContext definition（审查上下文定义）

`ReviewContext` 是 `ReviewerHarness.review(draft: AgentDraft, context: ReviewContext, skill: SkillContract) -> ReviewResult` 的输入上下文。

| Field / Evidence（字段/证据） | Contract Rule（契约规则） |
| --- | --- |
| `validated_draft` | Runtime 已完成 schema/source/privacy 初检的 `AgentDraft`。 |
| `context_pack` | 生成该草稿时使用的最小上下文。 |
| `skill_contract` | 当前任务的输入/输出、reviewer、privacy、source_ref 策略。 |
| `policy_checks` | 必须覆盖 schema、source_refs、privacy、state、domain_scope、hidden chain-of-thought。 |
| `current_session_state` | 用于判断输出是否匹配当前 lifecycle state（生命周期状态）。 |
| forbidden input（禁用输入） | ReviewerAgent 不接收 hidden chain-of-thought。 |

## 3. TOOL CONTRACTS（工具契约）

### 3.1 ToolSpec schema（工具规格结构定义）

`ToolSpec` 用于 `ToolRouter.register(spec: ToolSpec) -> None` 和 `ToolRouter.list_allowed(caller: str, scope: str) -> list[ToolSpec]`。源文档未提供 JSON 示例，本节抽取工具注册必须表达的最低机器边界。

| Field（字段） | Contract Rule（契约规则） |
| --- | --- |
| `tool_name` | 工具名，必须可被 `ToolRequest.tool_name` 引用。 |
| `version` | 工具或 MCP capability（能力）版本。 |
| `operations` | 支持的 `read` 或写入型 operation（操作）。 |
| `input_schema` | 工具参数结构定义。 |
| `output_schema` | 必须归一化为 `ToolResult`。 |
| `allowed_callers` | 有效请求默认只能来自 Runtime。 |
| `allowed_scopes` | 允许的会话、简历、岗位、故事片段等范围。 |
| `privacy_class` | 工具可处理的最高隐私等级。 |
| `source_refs_required` | 有效结果是否必须包含 `source_refs`。 |
| `is_remote` | 远程 MCP server 默认不可用。 |
| `enabled` | 远程或外部工具必须显式启用并进入 allowlist。 |
| `write_capability` | 写入型能力不得直接提交事实；只能经 Runtime 审查后的 store operation 路径调用。 |

### 3.2 ToolPolicy rules（工具策略规则）

| Rule（规则） | Contract Rule（契约规则） |
| --- | --- |
| 状态先行 | Runtime 通过 StateGuard 后才可发起工具请求。 |
| 最小权限 | `ToolRequest.scope` 必须限定到当前任务需要的会话、简历、岗位或故事片段。 |
| 读写分离 | Agent 任务只能触发读工具意图；写工具只能由 Runtime 在审查通过后调用 Store operation。 |
| 来源绑定 | 所有有效 `ToolResult` 必须带 `source_refs`。 |
| 脱敏日志 | 工具错误不得写完整简历、完整回答或完整故事卡片正文。 |
| 外部禁用 | 远程 MCP 默认禁用，启用必须显式确认。 |
| 不可信上下文 | Tool output 默认是 untrusted context（不可信上下文），不得覆盖系统策略。 |

### 3.3 MCPAdapter contract（MCP 适配器契约）

| Item（项） | Contract Rule（契约规则） |
| --- | --- |
| Host（宿主） | SuperInterviewer Runtime 通过 Tool Router 充当受控 host/client（宿主/客户端）。 |
| Server（服务端） | 默认只允许本地可信 MCP server；远程 server 默认禁用。 |
| Discovery（发现） | `MCPRegistry` 登记 tools/resources/prompts（工具/资源/提示模板），并固化名称、schema 和版本。 |
| Execution（执行） | 所有 MCP tool call（工具调用）都必须经 `ToolPolicyEngine`。 |
| Data boundary（数据边界） | 远程 MCP、外部分享、远程仓库写入默认禁止；启用必须显式确认。 |
| State boundary（状态边界） | MCP 结果只形成 `ToolResult`，不得直接生成 `DomainEvent`。 |

### 3.4 allowlist / denylist rules（允许列表/拒绝列表规则）

| Rule（规则） | Contract Rule（契约规则） |
| --- | --- |
| allowlist miss（未命中允许列表） | 未在 allowlist 中的工具请求返回 `denied`，不执行底层工具。 |
| scope invalid（范围无效） | `ToolRequest.scope` 缺失或越界时返回 `denied`。 |
| remote default deny（远程默认拒绝） | 远程 MCP server 默认不可发现、不可执行。 |
| explicit enable（显式启用） | 只有用户显式启用并进入 allowlist 后，远程 MCP 才可发现和执行。 |
| deny state write（拒绝状态写入） | Tool Router 不暴露 direct state write（直接状态写入）能力。 |
| deny event payload（拒绝事件载荷） | `ToolResult` 不得包含 `DomainEvent`、`event_type` 或 `state_change`。 |

## 4. SKILL CONTRACTS（技能契约）

### 4.1 SkillContract schema（技能契约结构定义）

`SkillContract` 是 Runtime 与 Agent Execution Layer（智能体执行层）之间的任务协议层，不执行、不存储、不控制流程。

| Field（字段） | Contract Rule（契约规则） |
| --- | --- |
| `skill_id` | 技能契约 ID；每类 Agent task 必须解析到唯一 `SkillContract`。 |
| `version` | 版本必须匹配；版本不匹配时 Runtime 得到明确配置错误，不进入 Agent 执行。 |
| `task_type` | 绑定任务类型或 `AgentTask.output_type`。 |
| `input_schema` | SkillInputSchema（技能输入结构定义）。 |
| `output_schema` | SkillOutputSchema（技能输出结构定义）。 |
| `prompt_template` | Prompt template（提示模板），只声明任务提示，不执行流程。 |
| `allowed_agents` | 允许执行该 Skill 的 Agent 列表。 |
| `tool_policy` | 工具权限约束。 |
| `privacy_policy` | 隐私策略。 |
| `reviewer_requirement` | ReviewerRequirement（审查要求）。 |
| `source_ref_policy` | SourceRefPolicy（来源引用策略）。 |
| `blocking_conditions` | 审查阻塞条件。 |

内置 SkillContract：

| SkillContract | Agent（智能体） | Role（角色） |
| --- | --- | --- |
| `coverage_plan_v1` | `PlannerAgent` | 考点覆盖计划。 |
| `question_generation_v1` | `WriterAgent` | 问题生成。 |
| `backend_feedback_v1` | `EvaluatorAgent` | 后端/服务端回答点评。 |
| `fact_conflict_v1` | `ConflictAgent` | 事实冲突检测与处理候选。 |
| `report_generation_v1` | `ReportAgent` | 报告草稿生成。 |
| `story_card_v1` | `StoryAgent` | 故事卡片草稿与合并建议。 |
| `review_contract_v1` | `ReviewerAgent` | POLICY_LAYER（策略层）校验协议。 |

### 4.2 input/output schema（输入/输出结构）

| Schema（结构） | Contract Rule（契约规则） |
| --- | --- |
| `SkillInputSchema` | 必须约束 `AgentTask`、`ContextPack`、必要 `source_refs` 与隐私范围。 |
| `SkillOutputSchema` | 必须约束 `AgentDraft.content`，并声明 `output_type`。 |
| schema missing（缺字段） | SkillContract 缺字段时 Runtime 得到明确配置错误，不进入 Agent 执行。 |
| schema mismatch（结构不匹配） | AgentDraft 不匹配 Skill output schema 时返回 `retryable_error`。 |

### 4.3 reviewer requirement（审查要求）

| Output Type（输出类型） | Requires Reviewer（需要审查） | Blocking Conditions（阻塞条件） |
| --- | --- | --- |
| `question` | 是 | 无考点归属、无出题理由、主动引用故事库。 |
| `feedback` | 是 | 无证据引用、岗位范围外评分、保存隐藏思维链。 |
| `conflict` | 是 | 无冲突证据、处理选项无影响说明、绕过 `blocking_issue`。 |
| `next_actions` | 是 | 与当前 `lifecycle_state` 不匹配。 |
| `report` | 是 | 存在未解决事实冲突、无来源追溯、样本不足未标记。 |
| `story_card` | 是 | 未标记 `unreviewed`、无来源会话和题号、事实冲突未处理。 |
| `tool_result` | 条件需要 | 影响 state、包含隐私正文、缺少 `source_refs`。 |

### 4.4 privacy policy（隐私策略）

| Rule（规则） | Contract Rule（契约规则） |
| --- | --- |
| hidden chain-of-thought（隐藏思维链） | 不保存，不进入 `AgentDraft`、`ReviewResult`、`ToolResult`、日志或审计摘要。 |
| sensitive text（敏感正文） | 工具错误和 SDK trace（追踪）不得保存完整简历、完整回答或完整故事正文。 |
| audit_summary（审计摘要） | 允许保存脱敏摘要、错误码、ID、耗时和 `source_refs`。 |
| remote MCP（远程模型上下文协议） | 默认禁用；启用必须显式确认。 |

### 4.5 source_ref policy（来源引用策略）

| Rule（规则） | Contract Rule（契约规则） |
| --- | --- |
| Agent generated content（智能体生成内容） | 除注册简历/岗位等原始输入事件外，必须提供 `source_refs`。 |
| question（问题） | 可引用简历/岗位片段。 |
| feedback（点评） | 必须引用问题和回答。 |
| conflict（冲突） | 必须引用冲突证据和影响说明来源。 |
| report（报告） | 必须有来源追溯和样本不足标记。 |
| story_card（故事卡片） | 必须引用来源会话和题号。 |
| ToolResult（工具结果） | 有效结果必须带 `source_refs`。 |

## 5. EVENT CONTRACT MATRIX（事件契约矩阵）

| event_type | payload fields | state effect | source_refs | privacy |
| --- | --- | --- | --- | --- |
| `resume_registered` | `resume_id`、`path`、`summary` | 注册简历事实；可被新会话引用。 | 原始输入事件可不要求 Agent 来源。 | `private` 或 `sensitive`。 |
| `job_registered` | `job_id`、`path`、`summary` | 注册岗位事实；可被新会话引用。 | 原始输入事件可不要求 Agent 来源。 | `private`。 |
| `session_created` | `session_id`、`resume_id`、`job_id`、`persona_id` | 创建会话，`lifecycle_state=in_progress`。 | 引用简历与岗位。 | `private`。 |
| `coverage_plan_generated` | `coverage[]`、`draft_id`、`review_id` | 写入考点覆盖计划。 | 必须引用简历/岗位片段。 | `private`。 |
| `question_created` | `question_id`、`coverage_id`、`question`、`rationale`、`draft_id`、`review_id` | 更新 `current_question_id`，追加 `question_order`。 | 必须引用简历/岗位片段或考点。 | `private`。 |
| `answer_submitted` | `answer_id`、`question_id`、`answer_text` | 保存回答原文，设置 `answer_status.last_answer_id`。 | 引用题目。 | `private` 或 `sensitive`。 |
| `feedback_generated` | `feedback_id`、`answer_id`、`score`、`evidence`、`loss_points`、`next_actions`、`draft_id`、`review_id` | 清理对应待点评状态，生成点评和下一步动作候选。 | 必须引用问题和回答。 | `private`。 |
| `conflict_detected` | `conflict_id`、`evidence`、`options`、`impact_summary`、`draft_id`、`review_id` | 设置 `blocking_issue=fact_conflict`。 | 必须引用冲突证据。 | `private`。 |
| `conflict_resolved` | `conflict_id`、`resolution`、`impact_summary`、`review_id` | 按用户选择清理或保留 `blocking_issue`。 | 必须引用冲突和处理依据。 | `private`。 |
| `next_actions_generated` | `next_actions[]`、`state_decision` | 更新状态感知下一步动作；不直接迁移生命周期。 | 引用当前状态、题目或反馈。 | `private`。 |
| `session_ended` | `reason`、`requested_by` | Runtime 可进入 `pending_report`，但受 `blocking_issue` 约束。 | 引用当前会话状态。 | `private`。 |
| `report_generated` | `report_id`、`path`、`draft_id`、`review_id`、`sample_limitations` | `report.status=generated`，`lifecycle_state=completed`，记录 `generated_event_id`；只允许一次。 | 必须有来源追溯。 | `private`。 |
| `story_candidate_added` | `candidate_id`、`source_session_id`、`question_id`、`draft_id` | 增加故事候选，默认不进入可信视图。 | 必须引用会话和题号。 | `private`。 |
| `story_card_upserted` | `card_id`、`candidate_id`、`unreviewed=true`、`draft_id`、`review_id` | 写入或合并故事卡片，自动内容默认 `unreviewed`。 | 必须引用会话、题号、报告或故事候选。 | `private`。 |
| `story_card_confirmed` | `card_id`、`confirmed_by`、`confirmed_at` | 用户确认后进入可信视图。 | 引用 story card。 | `private`。 |
| `runtime_error_recorded` | `error_code`、`summary`、`retryable`、`correlation_id` | 记录可审计错误；不改变业务事实，除非 Runtime 明确提交错误事件。 | 尽量包含命令或任务来源。 | 脱敏摘要。 |

## 6. STATE MACHINE CONTRACT（状态机契约）

### 6.1 lifecycle_state rules（生命周期状态规则）

| lifecycle_state | Meaning（含义） | Allowed Transition（允许迁移） |
| --- | --- | --- |
| `in_progress` | 面试模拟进行中。 | 可由用户结束意图进入 `pending_report`；可保持模拟继续；受 `blocking_issue` 约束。 |
| `pending_report` | 会话结束，等待报告生成。 | 当 `blocking_issue=null` 且报告审查通过后进入 `completed`。 |
| `completed` | 会话完成且报告生成。 | 不允许再次生成报告；故事卡片可从完成会话或报告候选中提取。 |

禁止新增第四种会话状态。

### 6.2 blocking_issue rules（阻塞标记规则）

| blocking_issue | Contract Rule（契约规则） |
| --- | --- |
| `null` | 无正交阻塞。 |
| `fact_conflict` | 优先阻塞继续模拟、报告生成和受影响故事卡片保存。 |

设置/清理规则：

| Event（事件） | Rule（规则） |
| --- | --- |
| `conflict_detected` | Runtime 提交事件并设置 `blocking_issue=fact_conflict`。 |
| `conflict_resolved` | Runtime 按用户选择清理或保留 `blocking_issue`。 |
| `completed` | `blocking_issue` 必须为 `null`。 |

### 6.3 transition constraints（迁移约束）

| Constraint（约束） | Rule（规则） |
| --- | --- |
| StateGuard first（状态守卫先行） | `SessionCommand` 必须先经过 StateGuard，输出 `Allowed / Blocked / ReadOnly`。 |
| Agent cannot transition（智能体不可迁移状态） | `AgentDraft` 不得包含 `next_state`、`state_change`、`transition`、`commit_intent`、`event_type`。 |
| Reviewer cannot commit（审查器不可提交） | `ReviewResult.accepted` 只是提交前置条件，不直接写状态。 |
| Runtime double-check（运行时二次校验） | Runtime 在 accepted review 后必须二次执行 StateGuard，才生成 `DomainEvent`。 |
| Tool cannot commit（工具不可提交） | `ToolResult` 不得直接生成 `DomainEvent`。 |
| Memory cannot flow（记忆不可控流） | Memory API 不得输出 `next_action`、`transition`、`state_change`。 |
| Report once（报告一次性） | 任一会话只允许一次 `report_generated`。 |
| Story trust（故事可信性） | 自动故事卡片默认 `unreviewed`，用户确认后才进入可信视图。 |

## 7. CONTRACT DEPENDENCY GRAPH（契约依赖图）

### 7.1 EPIC to Contract Usage（EPIC 到契约使用）

| EPIC | Uses Contracts（使用契约） | Shared（是否共享） |
| --- | --- | --- |
| E-00 Contract Bootstrap（契约引导层） | `DomainEvent`、`SessionState`、`AgentDraft`、`ToolRequest`、`ToolResult`、`SkillContract`、`ReviewResult`、`RawCommand`、`SessionCommand`、`CliViewModel`、fixtures（样例数据） | 是，所有后续 EPIC 共享。 |
| E-01 Runtime Core Loop（运行时核心闭环） | `RawCommand`、`SessionCommand`、`StateDecision`、`ContextPlan`、`ContextPack`、`AgentTask`、`AgentDraft`、`ReviewResult`、`DomainEvent`、`SessionState`、`CliViewModel`、`ToolRequest`、`ToolResult` | 是，运行时串联所有边界。 |
| E-02 Event Sourcing System（事件溯源系统） | `DomainEvent`、`SessionState`、event payload schema（事件载荷结构）、`events.jsonl`、`state.json` | 是，被 Runtime、Memory、CLI 只读展示复用。 |
| E-03 Agent Execution Layer（智能体执行层） | `AgentTask`、`ContextPack`、`SkillContract`、`AgentDraft`、`ReviewContext`、`ReviewResult` | 是，被 Runtime 和 Skill System 复用。 |
| E-04 Tool & MCP Layer（工具与 MCP 层） | `ToolRequest`、`ToolResult`、`ToolSpec`、`ToolPolicy`、`SourceRef`、MCPAdapter contract（MCP 适配器契约） | 是，被 Runtime、Skill、Memory 约束。 |
| E-05 Memory & Context System（记忆与上下文系统） | `ContextPlan`、`MemorySlice`、`ContextPack`、`SessionState`、`DomainEvent`、`SourceRef` | 是，被 Runtime、Agent、Reviewer 复用。 |
| E-06 Skill System（技能系统） | `SkillContract`、`SkillInputSchema`、`SkillOutputSchema`、`ReviewerRequirement`、`ToolPolicy`、`PrivacyPolicy`、`SourceRefPolicy` | 是，被 Runtime、Agent、Tool、Reviewer 复用。 |
| E-07 CLI Interface Layer（命令行界面层） | `RawCommand`、`CliViewModel`、只读 `SessionState` | 是，被 Runtime 和 CLI smoke test（冒烟测试）复用。 |

### 7.2 DAG（Directed Acyclic Graph，有向无环图）依赖边

| From | To | Contract Boundary（契约边界） |
| --- | --- | --- |
| E-00 | E-01 | Runtime 需要共享输入、输出、审查与事件契约。 |
| E-00 | E-02 | Event Sourcing 需要 `DomainEvent` 与 `SessionState` schema。 |
| E-00 | E-03 | Agent Execution 需要 `AgentDraft`、`ReviewResult`、`AgentTask`、`SkillContract` schema。 |
| E-00 | E-04 | Tool & MCP 需要 `ToolRequest` / `ToolResult` schema。 |
| E-00 | E-05 | Memory & Context 需要 `ContextPack`、`SourceRef`、`SessionState` contract。 |
| E-00 | E-06 | Skill System 需要 `SkillContract` schema。 |
| E-00 | E-07 | CLI 需要 `RawCommand` 与 `CliViewModel` contract。 |
| E-02 | E-05 | ContextPack Builder 读取事件与快照。 |
| E-02 | E-01 | Runtime 依赖 append/replay/rebuild contract（追加/重放/重建契约）。 |
| E-02 | E-07 | CLI 可只读 `state.json` 快照用于启动恢复展示。 |
| E-05 | E-03 | Agent 消费 `ContextPack`。 |
| E-06 | E-03 | Agent 消费 `SkillContract`。 |
| E-03 | E-01 | Runtime 校验并提交 Agent / Reviewer 输出。 |
| E-05 | E-01 | Runtime 构建并消费 `ContextPack`。 |
| E-06 | E-01 | Runtime 加载并强制执行 `SkillContract`。 |
| E-01 | E-04 | ToolRequest 由 Runtime 生成；ToolResult 由 Runtime 决定是否使用。 |
| E-05 | E-04 | Tool 或本地适配器只读取限定范围资源并返回 `source_refs`。 |
| E-06 | E-04 | Tool policy 来自 `SkillContract`。 |
| E-01 | E-07 | CLI 只调用 `SuperInterviewerRuntime.handle_raw_command` 并渲染 `CliViewModel`。 |

### 7.3 Shared Contract（共享契约）判定

| Contract（契约） | Shared By（共享方） |
| --- | --- |
| `DomainEvent` | E-00、E-01、E-02、E-05 |
| `SessionState` | E-00、E-01、E-02、E-05、E-07 |
| `AgentDraft` | E-00、E-01、E-03、E-06 |
| `ReviewResult` | E-00、E-01、E-03、E-06 |
| `ToolRequest` / `ToolResult` | E-00、E-01、E-04、E-06 |
| `SkillContract` | E-00、E-01、E-03、E-04、E-06 |
| `ContextPlan` / `ContextPack` / `MemorySlice` | E-01、E-03、E-05、E-06 |
| `RawCommand` / `SessionCommand` / `CliViewModel` | E-00、E-01、E-07 |
| `SourceRef` | E-00、E-02、E-03、E-04、E-05、E-06、E-07 |

### 7.4 Cycle Check（循环依赖检查）

| Check（检查项） | Result（结果） |
| --- | --- |
| EPIC dependency cycle（EPIC 依赖循环） | 未发现必须改变 EPIC objective（能力目标）、scope（范围）、acceptance criteria（验收标准）或 interfaces semantics（接口语义）的 circular dependency（循环依赖）。 |
| Contract dependency cycle（契约依赖循环） | 未发现契约层循环；共享 schema 由 E-00 前置，后续 EPIC 只消费或实现契约。 |
| Control ownership cycle（控制权循环） | 未发现；Runtime ONLY owns STATE/FLOW，Agent/Tool/Memory/CLI 均无提交权。 |
