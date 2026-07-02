---
title: SuperInterviewer MVP Execution Design Spec（最小可行产品执行设计规格）
status: ready-for-implementation
created: 2026-07-01
updated: 2026-07-01
scope: MVP coding-entry contract（最小可行产品编码入口契约）
source_final_architecture: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md
source_control_resolution: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/control-resolution-plan.md
source_prd: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/prd-rewritten-v2.1.md
source_system_design: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/system-design-v1.md
---

# SuperInterviewer MVP Execution Design Spec（最小可行产品执行设计规格）

## 0. 编码入口结论

MVP（Minimum Viable Product，最小可行产品）实现采用：**Runtime（运行时）唯一控制面 + OpenAI Agents SDK（OpenAI 智能体软件开发工具包）默认执行壳 + 本地文件事件源**。

不可变约束：

- Runtime（运行时）是唯一 CONTROL_PLANE（控制面）、STATE OWNER（状态所有者）和 FLOW OWNER（流程所有者）。
- Agent（智能体）只返回 `AgentDraft`（智能体草稿）或 `ReviewResult`（审查结果），不得写状态、决定流程或携带提交意图。
- Tool（工具）只返回 `ToolResult`（工具结果），不得生成 `DomainEvent`（领域事件）或写 `state.json`。
- Memory（记忆）只保存 Runtime 已提交事实，只通过 read model（读模型）和 source_refs（来源引用）提供上下文，不返回流程动作。
- `events.jsonl` 是唯一会话事实源；`state.json` 是可重建快照。
- `blocking_issue=fact_conflict` 是正交阻塞标记，不是第四种生命周期状态。

推荐代码模块：

```text
superinterviewer/
  cli/
  runtime/
  agents/
  context/
  storage/
  skills/
  tools/
  contracts/
```

`contracts/` 保存本文定义的 schema（结构定义）与共享数据类型，所有层只能依赖契约，不得越层调用实现。

## 1. Module API Design（模块应用程序接口设计）

### 1.1 Runtime API（运行时应用程序接口）

Runtime API 是唯一可改变会话事实的入口。CLI（命令行界面）、Agent、Tool、Memory 都不能绕过它。

```python
class SuperInterviewerRuntime:
    def handle_raw_command(self, raw: RawCommand) -> CliViewModel: ...
    def route_command(self, raw: RawCommand) -> SessionCommand: ...
    def evaluate_state(self, command: SessionCommand) -> StateDecision: ...
    def build_context(self, command: SessionCommand) -> ContextPack: ...
    def run_agent_task(self, task: AgentTask) -> AgentDraft: ...
    def review_draft(self, draft: AgentDraft) -> ReviewResult: ...
    def commit_domain_event(self, event: DomainEvent) -> SessionState: ...
    def rebuild_state(self, session_id: str) -> SessionState: ...
```

运行时职责：

| API | 输入 | 输出 | 规则 |
| --- | --- | --- | --- |
| `handle_raw_command` | `RawCommand` | `CliViewModel` | CLI 唯一入口，必须包含路由、状态守卫、执行、审查、提交和渲染。 |
| `route_command` | `RawCommand` | `SessionCommand` | 只做命令标准化，不做最终流程决策。 |
| `evaluate_state` | `SessionCommand` + 当前 `SessionState` | `StateDecision` | 阻塞规则优先于动作意图，`fact_conflict` 未清理时阻塞继续模拟和报告生成。 |
| `build_context` | `SessionCommand` | `ContextPack` | 由 Runtime 读取 Memory（记忆），按任务最小化上下文。 |
| `run_agent_task` | `AgentTask` | `AgentDraft` | 通过默认 OpenAI Agents SDK Harness（智能体执行壳）调用 Agent。 |
| `review_draft` | `AgentDraft` | `ReviewResult` | ReviewerAgent（审查智能体）只能审查，不提交。 |
| `commit_domain_event` | 已通过审查的 `DomainEvent` | `SessionState` | 唯一状态提交入口，追加 `events.jsonl` 并重建 `state.json`。 |
| `rebuild_state` | `session_id` | `SessionState` | 从 `events.jsonl` 重放，校验快照一致性。 |

Runtime 禁止事项：

- 不生成自然语言正文。
- 不把业务状态交给 OpenAI Agents SDK session（会话记忆）。
- 不允许 Agent 输出直接转状态，必须先过 schema validation（结构校验）和 `ReviewResult.accepted`。
- 不允许 ToolResult 直接入库，必须由 Runtime 转成明确 `DomainEvent`。

### 1.2 Agent Interface（智能体接口）

Agent 只拥有 EXECUTION（执行）。所有 Agent 都实现同一受控接口。

```python
class AgentHarness:
    def run(self, task: AgentTask, context: ContextPack, skill: SkillContract) -> AgentDraft: ...

class ReviewerHarness:
    def review(self, draft: AgentDraft, context: ReviewContext, skill: SkillContract) -> ReviewResult: ...
```

`AgentTask` 最小字段：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `task_id` | string | Runtime 分配的任务 ID。 |
| `session_id` | string | 当前会话 ID。 |
| `agent_id` | enum | `PlannerAgent`、`WriterAgent`、`EvaluatorAgent`、`ConflictAgent`、`ReportAgent`、`StoryAgent`、`ReviewerAgent`。 |
| `skill_id` | string | 绑定的 Skill（技能）契约 ID。 |
| `output_type` | enum | `coverage_plan`、`question`、`feedback`、`conflict`、`next_actions`、`report`、`story_card`。 |
| `context_pack_id` | string | Runtime 构建的上下文包 ID。 |
| `retry_count` | integer | 有限重试计数，MVP 默认最大 1 次。 |

Agent 输出边界：

| Agent | 允许输出 | 禁止输出 |
| --- | --- | --- |
| `PlannerAgent` | 考点分布、下一步动作候选、推荐理由 | `next_state`、流程跳转、事件提交。 |
| `WriterAgent` | 问题、追问、参考回答草稿、出题理由 | 会话写入、故事库主动引用。 |
| `EvaluatorAgent` | 后端工程评分、证据化点评、失分点、改进建议 | 岗位外评分、状态更新。 |
| `ConflictAgent` | 冲突项、证据、处理选项 | 设置或清理 `blocking_issue`。 |
| `ReportAgent` | `report.md` 草稿 | 将会话变为 `completed`。 |
| `StoryAgent` | 未核对故事卡片草稿、合并建议 | 写可信故事视图。 |
| `ReviewerAgent` | `ReviewResult` | 提交事件、写状态、调用写工具。 |

所有 AgentDraft（智能体草稿）不得包含以下字段：`next_state`、`state_change`、`transition`、`commit_intent`、`event_type`。

### 1.3 Tool Interface（工具接口）

Tool Router（工具路由）只拥有 TOOL ACCESS（工具访问）。Agent 不直接调用工具；Runtime 生成 `ToolRequest`。

```python
class ToolRouter:
    def execute(self, request: ToolRequest) -> ToolResult: ...
    def register(self, spec: ToolSpec) -> None: ...
    def list_allowed(self, caller: str, scope: str) -> list[ToolSpec]: ...
```

工具规则：

| 规则 | 说明 |
| --- | --- |
| 状态先行 | Runtime 通过 StateGuard（状态守卫）后才可发起工具请求。 |
| 最小权限 | `ToolRequest.scope` 必须限定到当前任务需要的会话、简历、岗位或故事片段。 |
| 读写分离 | Agent 任务只能触发读工具意图；写工具只能由 Runtime 在审查通过后调用 Store operation（存储操作）。 |
| 来源绑定 | 所有有效 `ToolResult` 必须带 `source_refs`。 |
| 脱敏日志 | 工具错误不得写完整简历、完整回答或完整故事卡片正文。 |
| 外部禁用 | 远程 MCP（Model Context Protocol，模型上下文协议）默认禁用，启用必须显式确认。 |

### 1.4 Memory Interface（记忆接口）

Memory（记忆）只拥有 MEMORY，不拥有 FLOW（流程）。

```python
class MemoryReadAdapter:
    def read_for_context(self, plan: ContextPlan) -> MemorySlice: ...
    def read_state(self, session_id: str) -> SessionState: ...
    def read_events(self, session_id: str, after_sequence: int | None = None) -> list[DomainEvent]: ...

class WorkspaceStore:
    def append_event(self, event: DomainEvent) -> None: ...
    def rebuild_state(self, session_id: str) -> SessionState: ...
    def save_report_once(self, session_id: str, markdown: str, source_refs: list[SourceRef]) -> str: ...
    def upsert_story_card(self, draft: StoryCardDraft, source_refs: list[SourceRef]) -> str: ...
```

Memory 读写规则：

| 操作 | 可调用方 | 规则 |
| --- | --- | --- |
| `read_for_context` | Runtime | 只返回当前任务需要的 facts（事实）、source_refs（来源引用）和摘要。 |
| `read_state` | Runtime、CLI renderer（命令行渲染器） | 只读快照，不作为事实源。 |
| `read_events` | Runtime | 用于恢复、审计和 source_refs 回看。 |
| `append_event` | Runtime only | 只追加，不覆盖。 |
| `save_report_once` | Runtime only | 只能在 `pending_report` 且无阻塞时调用一次。 |
| `upsert_story_card` | Runtime only | 自动生成内容必须默认 `unreviewed`。 |

## 2. Data Contracts（数据契约）

### 2.1 Common Types（通用类型）

```json
{
  "SourceRef": {
    "source_type": "resume|job|session|question|answer|feedback|report|story_card|tool_result",
    "source_id": "string",
    "path": "string|null",
    "span": {
      "start": "integer|null",
      "end": "integer|null"
    },
    "summary": "string"
  },
  "PrivacyClass": "public|private|sensitive",
  "Confidence": "high|medium|low"
}
```

### 2.2 DomainEvent schema（领域事件结构定义）

`DomainEvent` 是 `events.jsonl` 的唯一写入单元。每行一个 JSON 对象。

```json
{
  "schema_version": "domain_event.v1",
  "event_id": "evt_20260701_000001",
  "event_type": "answer_submitted",
  "aggregate_type": "session",
  "aggregate_id": "session_20260701_001",
  "session_id": "session_20260701_001",
  "sequence": 12,
  "causation_id": "cmd_20260701_000010",
  "correlation_id": "run_20260701_000003",
  "occurred_at": "2026-07-01T20:00:00+08:00",
  "actor": {
    "type": "user|runtime|agent|tool",
    "id": "runtime"
  },
  "payload": {},
  "source_refs": [],
  "privacy_class": "private",
  "audit_summary": "可保存的审计摘要，不包含隐藏思维链"
}
```

必需约束：

| 字段 | 约束 |
| --- | --- |
| `event_id` | 全局唯一，不复用。 |
| `sequence` | 单会话内严格递增。 |
| `event_type` | 只能来自允许事件枚举。 |
| `payload` | 必须匹配该 `event_type` 的专属 payload schema（载荷结构定义）。 |
| `source_refs` | 除注册简历/岗位等原始输入事件外，Agent 生成内容必须提供来源引用。 |
| `audit_summary` | 可保存摘要，不得包含 hidden chain-of-thought（隐藏思维链）。 |

允许事件枚举：

```text
resume_registered
job_registered
session_created
coverage_plan_generated
question_created
answer_submitted
feedback_generated
conflict_detected
conflict_resolved
next_actions_generated
session_ended
report_generated
story_candidate_added
story_card_upserted
story_card_confirmed
runtime_error_recorded
```

### 2.3 state.json schema（状态快照结构定义）

`state.json` 是可重建快照，不是事实源。

```json
{
  "schema_version": "session_state.v1",
  "session_id": "session_20260701_001",
  "lifecycle_state": "in_progress",
  "blocking_issue": null,
  "resume_id": "resume_backend_001",
  "job_id": "job_backend_001",
  "persona_id": "default",
  "current_question_id": "q_003",
  "coverage": [
    {
      "coverage_id": "cov_001",
      "name": "分布式系统设计",
      "weight": 0.25,
      "status": "new|in_progress|covered|weak",
      "evidence_refs": []
    }
  ],
  "question_order": ["q_001", "q_002", "q_003"],
  "answer_status": {
    "last_answer_id": "ans_003",
    "pending_feedback_answer_id": null
  },
  "next_actions": [],
  "report": {
    "status": "not_requested|pending|generated",
    "path": null,
    "generated_event_id": null
  },
  "story_deposit": {
    "candidate_count": 0,
    "unreviewed_card_count": 0
  },
  "last_event_id": "evt_20260701_000012",
  "last_sequence": 12,
  "updated_at": "2026-07-01T20:00:00+08:00"
}
```

状态约束：

- `lifecycle_state` 只能是 `in_progress`、`pending_report`、`completed`。
- `blocking_issue` 只能是 `null` 或 `fact_conflict`。
- `completed` 时 `blocking_issue` 必须为 `null`。
- `report.status=generated` 时 `lifecycle_state` 必须为 `completed`。
- `report.generated_event_id` 不为空后，不允许第二次 `report_generated`。
- `last_sequence` 必须等于 `events.jsonl` 最后一条事件的 sequence（序号）。

### 2.4 AgentDraft schema（智能体草稿结构定义）

```json
{
  "schema_version": "agent_draft.v1",
  "draft_id": "draft_20260701_000001",
  "task_id": "task_20260701_000001",
  "session_id": "session_20260701_001",
  "agent_id": "EvaluatorAgent",
  "skill_id": "backend_feedback_v1",
  "output_type": "feedback",
  "content": {},
  "source_refs": [],
  "confidence": "high",
  "warnings": [],
  "audit_summary": "评分依据摘要，不包含隐藏思维链",
  "created_at": "2026-07-01T20:00:00+08:00"
}
```

`output_type` 枚举：

```text
coverage_plan
question
feedback
conflict
next_actions
report
story_card
```

AgentDraft 验收规则：

| 规则 | 说明 |
| --- | --- |
| 结构必须匹配 Skill output schema（技能输出结构定义） | 不匹配则 `retryable_error`。 |
| 必须有 `source_refs` | 问题可引用简历/岗位片段；反馈必须引用问题和回答；故事必须引用会话和题号。 |
| 不得含隐藏思维链 | 只保存 `audit_summary`。 |
| 不得含状态字段 | 出现 `next_state`、`transition`、`commit_intent` 直接 `blocking_error`。 |
| 岗位范围必须正确 | 评分和问题必须限定中文后端/服务端软件工程训练。 |

### 2.5 ToolRequest / ToolResult schema（工具请求/工具结果结构定义）

`ToolRequest`：

```json
{
  "schema_version": "tool_request.v1",
  "request_id": "toolreq_20260701_000001",
  "task_id": "task_20260701_000001",
  "caller": "runtime",
  "tool_name": "read_session_events",
  "operation": "read",
  "scope": {
    "scope_type": "current_session",
    "session_id": "session_20260701_001",
    "resource_ids": []
  },
  "privacy_class": "private",
  "arguments": {},
  "source_refs_required": true,
  "created_at": "2026-07-01T20:00:00+08:00"
}
```

`ToolResult`：

```json
{
  "schema_version": "tool_result.v1",
  "result_id": "toolres_20260701_000001",
  "request_id": "toolreq_20260701_000001",
  "tool_name": "read_session_events",
  "status": "ok",
  "data": {},
  "source_refs": [],
  "warnings": [],
  "error": null,
  "privacy_summary": "未返回完整简历或完整回答正文",
  "created_at": "2026-07-01T20:00:00+08:00"
}
```

工具结果约束：

- `status` 只能是 `ok`、`denied`、`error`。
- `ToolResult` 不得包含 `event_type`、`state_change`、`DomainEvent`。
- 写入型工具只能由 Runtime 在 `ReviewResult.accepted` 后调用。
- 外部或远程工具默认 `denied`，除非用户显式启用并进入 allowlist（允许列表）。

### 2.6 ReviewResult schema（审查结果结构定义）

```json
{
  "schema_version": "review_result.v1",
  "review_id": "review_20260701_000001",
  "draft_id": "draft_20260701_000001",
  "task_id": "task_20260701_000001",
  "session_id": "session_20260701_001",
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
  "accepted_draft_hash": "sha256:...",
  "audit_summary": "审查摘要，不包含隐藏思维链",
  "created_at": "2026-07-01T20:00:00+08:00"
}
```

`decision` 枚举：

| 值 | 含义 | Runtime 行为 |
| --- | --- | --- |
| `accepted` | 可提交 | Runtime 二次 StateGuard 通过后生成并提交 `DomainEvent`。 |
| `retryable_error` | 可修复错误 | Runtime 最多触发 1 次有限重试，不写事件。 |
| `blocking_error` | 阻塞错误 | Runtime 返回阻塞原因，不写事件。 |

### 2.7 CliViewModel schema（命令行视图模型结构定义）

`CliViewModel` 是 Runtime 返回给 CLI（Command Line Interface，命令行界面）的唯一用户可见输出模型，只表达可渲染状态，不携带事件提交或流程控制意图。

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
| `story_deposit_summary` | object | 包含 `candidate_count`、`unreviewed_card_count`、`card_paths` |
| `message` | string or null | 错误、阻塞或只读提示；不得包含隐藏思维链 |
| `source_refs` | list[SourceRef] | 用户可见输出可追溯 |
| `privacy_summary` | string | 脱敏摘要 |

禁止字段：

CliViewModel 不得包含：`event_type`、`state_change`、`DomainEvent`、`hidden_chain_of_thought`、完整简历正文、完整回答正文、完整故事卡片正文。

## 3. Execution Flow（执行流程）

### 3.1 CLI → Runtime → Agent → Reviewer → Commit 主流程

| Step | Owner | 输入 | 门禁 | 输出 |
| --- | --- | --- | --- | --- |
| 1 | CLI Shell（命令行外壳） | 用户命令或多行回答 | 输入格式校验 | `RawCommand` |
| 2 | Runtime（运行时） | `RawCommand` | CommandRouter 标准化 | `SessionCommand` |
| 3 | Runtime | `SessionCommand` + `SessionState` | StateGuard | `Allowed / Blocked / ReadOnly` |
| 4 | Runtime | allowed command | ContextPlan（上下文计划） | `ContextPack` |
| 5 | Agent Harness（智能体执行壳） | `AgentTask` + `ContextPack` + `SkillContract` | Skill 输入校验 | `AgentDraft` |
| 6 | Runtime | `AgentDraft` | schema/source/privacy 初检 | `ValidatedDraft` |
| 7 | ReviewerAgent（审查智能体） | `ValidatedDraft` + policy（策略） | 独立审查 | `ReviewResult` |
| 8 | Runtime | accepted review | StateGuard 二次校验 | `DomainEvent` |
| 9 | Runtime | `DomainEvent` | append-only（只追加） | `events.jsonl` |
| 10 | Runtime | events replay（事件重放） | 快照一致性校验 | `state.json` |
| 11 | CLI Renderer（命令行渲染器） | `SessionState` | view model 校验 | 用户可见输出 |

### 3.2 关键流程状态规则

#### 创建会话

1. CLI 提交选择的 `resume_id`、`job_id`、`persona_id`。
2. Runtime 提交 `session_created`，状态为 `in_progress`。
3. PlannerAgent 返回 `coverage_plan`，Reviewer 通过后提交 `coverage_plan_generated`。
4. WriterAgent 返回第一题，Reviewer 通过后提交 `question_created`。
5. CLI 展示第一题、考点和出题理由。

#### 提交回答

1. Runtime 先提交 `answer_submitted`，保存回答原文。
2. EvaluatorAgent 生成 `feedback`。
3. ConflictAgent 生成 `conflict` 候选。
4. ReviewerAgent 分别审查点评和冲突候选。
5. Runtime 提交 `feedback_generated`。
6. 若存在事实冲突，Runtime 提交 `conflict_detected` 并设置 `blocking_issue=fact_conflict`。
7. Runtime 生成状态感知下一步动作。冲突未解决时，只展示查看证据、处理冲突、结束模拟。

#### 处理冲突

1. CLI 提交用户选择的处理方式。
2. Runtime 构建冲突处理 ContextPack。
3. ConflictAgent 返回待确认变更草稿。
4. ReviewerAgent 审查 source_refs、影响说明和隐私边界。
5. Runtime 提交 `conflict_resolved`，按用户选择清理或保留 `blocking_issue`。

#### 生成报告

1. 只允许在 `pending_report` 且 `blocking_issue=null` 时执行。
2. ReportAgent 返回 `report` 草稿。
3. ReviewerAgent 审查来源追溯、样本不足标记、隐私和无隐藏思维链。
4. Runtime 保存 `report.md`，提交 `report_generated`，状态变为 `completed`。
5. 任一会话只允许一次 `report_generated`。

#### 沉淀故事卡片

1. 只允许从 `completed` 会话或报告候选中提取。
2. StoryAgent 返回 `story_card` 草稿。
3. ReviewerAgent 审查来源会话、题号、冲突状态和 `unreviewed` 标记。
4. Runtime 提交 `story_card_upserted`，自动内容默认 `unreviewed`。
5. 用户确认后才提交 `story_card_confirmed` 并进入可信视图。

### 3.3 Strict Ownership Rules（严格所有权规则）

#### 依赖方向

```text
cli -> runtime -> agents
runtime -> context -> storage
runtime -> tools
runtime -> skills
agents -> contracts
tools -> contracts
storage -> contracts
```

禁止依赖：

- `agents/` 不得 import（导入） `storage/`、`tools/`、`runtime/`。
- `tools/` 不得 import `storage/session_store.py` 或提交事件。
- `storage/` 不得 import `agents/` 或 `runtime/state_machine.py`。
- `cli/` 不得直接调用 `WorkspaceStore.append_event`。
- `skills/` 不得保存用户事实或执行工具。

#### 写权限

| 资源 | 唯一写入方 | 备注 |
| --- | --- | --- |
| `events.jsonl` | Runtime | 通过 `commit_domain_event`。 |
| `state.json` | Runtime | 从事件重建。 |
| `report.md` | Runtime | 只能保存一次。 |
| `story_library/cards/*.md` | Runtime | 自动生成默认 `unreviewed`。 |
| `logs/runtime.jsonl` | Runtime / ToolRouter | 只允许脱敏摘要、错误码、ID 和 source_refs。 |

#### 测试门禁

进入编码阶段后，MVP 最小测试门禁应覆盖：

- `DomainEvent` 追加后可重建同一 `state.json`。
- AgentDraft 含 `next_state` 等禁用字段时被拒绝。
- ToolResult 不能直接生成 DomainEvent。
- `blocking_issue=fact_conflict` 存在时阻塞继续模拟和报告生成。
- `completed` 会话不能重新生成报告。
- 自动故事卡片默认 `unreviewed`。

## 4. Framework Binding（框架绑定）

### 4.1 OpenAI Agents SDK（OpenAI 智能体软件开发工具包）

MVP 默认执行层。

使用位置：

- `agents/harness.py`：包装 OpenAI Agents SDK 的 Agent run（智能体运行）、structured output（结构化输出）、guardrails（护栏）和 tracing（追踪）。
- `agents/reviewer.py`：作为独立 ReviewerAgent 审查通道。
- `agents/model_provider.py`：保留模型供应商适配入口，MVP 默认 OpenAI。

限制：

- SDK session（会话记忆）只能作为临时执行上下文，不是业务 Memory（记忆）。
- SDK tool call（工具调用）不得直接写工作区；工具访问必须通过 Runtime 生成 `ToolRequest`。
- SDK handoff（交接）只能在单个 Runtime task 内部使用，不得改变业务 flow（流程）。
- SDK trace（追踪）只能保存脱敏任务 ID、错误码、耗时和 source_refs，不保存完整隐私正文或隐藏思维链。

### 4.2 LangGraph（图编排框架）

MVP 不使用。

允许的未来形态：

- 只能通过 `AgentHarnessAdapter` 作为受控 EXECUTION plugin（执行插件）。
- 只能执行单个 Runtime task 内的长运行或并行 Agent 工作。
- 输出必须降级为 `AgentDraft` 或 `ReviewResult`。

禁止：

- 不得成为 Runtime。
- 不得拥有 `events.jsonl`、`state.json` 或业务 Memory。
- 不得替代 StateGuard 或 Runtime Commit Pipeline（运行时提交管线）。

### 4.3 LangChain（语言模型应用框架）

MVP 不作为默认框架。

允许的未来形态：

- 作为可替换 Agent Harness（智能体执行壳）。
- 作为模型供应商或中间件集成层。
- 输出必须转为 `AgentDraft`，再进入 RuntimeValidationGate（运行时校验门）。

禁止：

- 不得启用其内部 memory（记忆）作为业务事实源。
- 不得让 LangChain tool loop（工具循环）直接写本地工作区。
- 不得和 OpenAI Agents SDK 并行成为默认执行层。

### 4.4 Java

Java 只能作为 extension（扩展），不是主 Runtime。

允许：

- Java local worker（本地工作进程）作为 Tool Router 后端。
- Java MCP server（MCP 服务端）暴露受控 tools/resources/prompts。
- Spring AI（Spring 人工智能）或 LangChain4j（Java 语言模型框架）作为外部执行服务，返回 `ToolResult` 或 `AgentDraft`。

禁止：

- Java 服务写 `events.jsonl` 或 `state.json`。
- Java Flow（流程）框架替代 Runtime StateGuard。
- Java memory（记忆）组件成为业务 Memory Layer（记忆层）事实源。

## 5. MVP Scope Freeze（最小可行产品范围冻结）

### 5.1 Must Have（必须包含）

| 编号 | 能力 | 验收口径 |
| --- | --- | --- |
| M-01 | 本地 CLI（命令行界面） | 支持 `/menu`、`/done`、`/exit` 和状态感知菜单。 |
| M-02 | 简历与岗位本地输入 | 至少支持多份简历、多个后端/服务端岗位资料，创建会话时显式选择。 |
| M-03 | 会话三态状态机 | 只允许 `in_progress`、`pending_report`、`completed`。 |
| M-04 | 正交冲突阻塞 | `blocking_issue=fact_conflict` 阻塞继续模拟、报告生成和受影响故事保存。 |
| M-05 | 本地事件源 | `events.jsonl` 只追加，`state.json` 可重建。 |
| M-06 | ContextPack Builder（上下文包构建器） | 按任务最小化模型输入，出题和评分不得主动读取完整故事库。 |
| M-07 | OpenAI Agents SDK Harness | 执行 Agent、结构化输出、基础 guardrails 和脱敏 trace。 |
| M-08 | 六类执行 Agent | `PlannerAgent`、`WriterAgent`、`EvaluatorAgent`、`ConflictAgent`、`ReportAgent`、`StoryAgent`。 |
| M-09 | ReviewerAgent 独立审查 | 审查结构、来源、隐私、状态合法性和岗位范围。 |
| M-10 | 初始考点与第一题 | 每会话至少 3 个后端/服务端考点，第一题含考点和出题理由。 |
| M-11 | 回答点评 | 回答先落盘，点评包含评分、证据、失分点、改进建议和下一步动作。 |
| M-12 | 事实冲突检测与处理 | 检测当前会话、简历、岗位和相关故事片段冲突，提供处理选项。 |
| M-13 | 一次性报告 | 只能手动生成一次，生成前必须无未解决冲突。 |
| M-14 | 故事素材沉淀 | 高价值项目相关回答可生成 `unreviewed` 故事卡片，保留来源会话和题号。 |
| M-15 | 本地 SkillContract（技能契约） | 每类 Agent task 有输入/输出 schema、权限和 reviewer 要求。 |
| M-16 | Tool Router | 本地读写工具 allowlist、source_refs、脱敏错误和远程默认禁用。 |

### 5.2 Should Have（应该包含）

这些不扩展产品范围，但能降低实现风险。

| 编号 | 能力 | 说明 |
| --- | --- | --- |
| S-01 | 合同测试样例 | 为 `AgentDraft`、`ReviewResult`、`DomainEvent`、`state.json` 提供最小 JSON fixtures（样例数据）。 |
| S-02 | 本地 fake harness（假执行壳） | 在无模型密钥时跑通 Runtime 提交流程和 CLI smoke test（冒烟测试）。 |
| S-03 | 导入边界测试 | 防止 `agents/` 直接依赖 `storage/`、`tools/` 或 `runtime/`。 |
| S-04 | 快照一致性校验命令 | 对比 `events.jsonl` 重放结果与 `state.json`。 |
| S-05 | 脱敏日志检查 | 确认日志不包含完整简历、完整回答、完整故事正文或隐藏思维链。 |
| S-06 | 单会话样例闭环 | 一个样例从创建会话、回答 3 题、报告生成到故事卡片沉淀跑通。 |

### 5.3 Explicitly Out of Scope（明确范围外）

| 范围外项 | 原因 |
| --- | --- |
| 非后端/服务端岗位族支持 | PRD 锁定中文后端/服务端软件工程训练。 |
| 真实招聘评分、候选人筛选、录用建议 | 产品定位是训练，不是招聘决策。 |
| Web（网页）、移动端、语音、视频、Avatar（虚拟形象） | MVP 锁定本地 CLI。 |
| 多用户账号、团队协作、权限审批、企业合规报表 | PRD out of scope（范围外）。 |
| 复杂 RAG（检索增强生成）平台 | MVP 只做当前材料必要引用和有界检索。 |
| 远程 MCP 默认接入 | 隐私和外发风险高，默认禁用。 |
| LangGraph 运行时 | MVP 三态状态机足够，不引入持久图编排。 |
| LangChain 默认执行层 | OpenAI Agents SDK 是默认执行层，LangChain 只保留候选。 |
| Java 主 Runtime | Java 只能作为扩展 worker 或 MCP server。 |
| 自动发布、外部同步、远程仓库写入 | 隐私边界未进入产品范围。 |
| 报告多版本管理 | 报告只能生成一次。 |
| 故事库可信自动入库 | 自动内容必须 `unreviewed`，用户确认后才可信。 |
| 保存 hidden chain-of-thought（隐藏思维链） | NFR 明确禁止。 |

## 6. Implementation Readiness Checklist（实现就绪清单）

编码前必须先落地以下契约文件或等价测试：

- `contracts/events.schema.json`：覆盖 `DomainEvent` 与事件 payload。
- `contracts/state.schema.json`：覆盖 `state.json` 快照。
- `contracts/agent_draft.schema.json`：覆盖所有 Agent 输出。
- `contracts/tool.schema.json`：覆盖 `ToolRequest` 与 `ToolResult`。
- `contracts/review_result.schema.json`：覆盖审查结果。
- `runtime/state_guard.py`：实现三态和 `blocking_issue=fact_conflict` 判定。
- `runtime/commit.py`：唯一 `commit_domain_event`。
- `storage/session_store.py`：只追加事件和重建快照。
- `agents/harness.py`：默认 OpenAI Agents SDK 执行壳，支持 fake harness。
- `agents/reviewer.py`：独立 ReviewerAgent 通道。

第一批编码顺序建议：

1. 先实现 contracts（契约）和 `StateGuard`。
2. 再实现 `WorkspaceStore` 的 append/replay/rebuild。
3. 再实现 Runtime 主流程的 command -> guard -> commit。
4. 再接 fake AgentHarness 跑通一条无模型闭环。
5. 最后替换为 OpenAI Agents SDK Harness，并保留 fake harness 用于测试。

不得先做 UI（用户界面）优化、LangGraph 接入、远程 MCP、复杂 RAG 或 Java 服务。
