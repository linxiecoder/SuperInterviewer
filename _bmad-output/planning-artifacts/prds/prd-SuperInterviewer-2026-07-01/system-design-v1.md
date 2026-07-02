---
title: SuperInterviewer Agent Runtime 系统设计 v1
status: draft
created: 2026-07-01
updated: 2026-07-01
source_prd: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/prd-rewritten-v2.1.md
source_brief: _bmad-output/planning-artifacts/prds/product-brief-v1.md
source_validation: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/validation-report.md
scope: architecture-only; no product scope expansion
superseded_by: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md
superseded_note: 本文档的控制权归属和 Agent/Tool/Memory 边界表述已被 final-architecture-v1.md 覆盖。实现时以 final-architecture-v1.md 为准。
---

# SuperInterviewer Agent Runtime 系统设计 v1

> **⚠ 实现优先级声明：** 本文档中关于 Agent、Tool、Memory 的控制权边界表述已被 `final-architecture-v1.md` 覆盖。当本文描述与 `final-architecture-v1.md` 不一致时，以 `final-architecture-v1.md` FA-INV-01~10 为准。详见 `architecture_gate_report.md` Section C 风险矩阵。

## 0. 架构结论

SuperInterviewer v1 采用 **外层确定性 Runtime（运行时）状态机 + 内层 OpenAI Agents SDK（OpenAI 智能体 SDK）Agent Harness（智能体执行壳）**。

核心约束：

- 产品状态由本地 Runtime（运行时）代码持有，不交给 LLM（大语言模型）自行决定。
- OpenAI Agents SDK 只负责模型调用、tool（工具）调用、guardrails（护栏）、handoff（交接）和 trace（追踪）等 Agent 执行能力。
- LangGraph（图编排框架）不进入 MVP（最小可行产品）默认实现；除非后续出现长运行后台任务、跨进程恢复、复杂并行图或人工修改中间状态的强需求。
- 自研完整 Agent Loop（智能体循环）不采用；只自研业务状态机、数据契约、ContextPack（上下文包）和 Tool Router（工具路由）。

理由很直接：PRD 锁定的是本地 CLI（命令行界面）训练闭环、三态会话、严格事实冲突阻塞和本地持久化。它需要可控状态迁移，不需要一开始引入通用图运行平台。

## 1. Architecture Overview（架构总览）

### 1.1 架构范式

采用 **Stateful Orchestrated Agent（有状态编排式智能体）** 范式：

- Stateful（有状态）：会话、考点、回答、点评、冲突、报告、故事库都有本地状态与追溯。
- Orchestrated（编排式）：业务流程由 Runtime（运行时）显式调度，Agent 不直接改变生命周期状态。
- Agent（智能体）：LLM 只在明确任务边界内生成题目、点评、冲突候选、报告草稿和故事卡片草稿。

### 1.2 总体结构

```mermaid
flowchart TD
  CLI["CLI Shell（命令行外壳）"] --> Router["Command Router（命令路由）"]
  Router --> Runtime["Runtime State Machine（运行时状态机）"]
  Runtime --> Store["Workspace Store（本地工作区存储）"]
  Runtime --> Context["ContextPack Builder（上下文包构建器）"]
  Context --> Harness["OpenAI Agents SDK Harness（智能体执行壳）"]
  Harness --> Agents["Specialized Agents（专职智能体）"]
  Agents --> Review["Reviewer Gate（审查门）"]
  Review --> Runtime
  Runtime --> ToolRouter["Tool Router（工具路由）"]
  ToolRouter --> NativeTools["Native Tools（本地工具）"]
  ToolRouter --> MCP["MCP Adapter（MCP 适配层）"]
  Runtime --> Renderer["CLI Renderer（命令行渲染）"]
  Renderer --> CLI
```

### 1.3 分层边界

| 层 | 责任 | 不允许做的事 |
| --- | --- | --- |
| CLI Shell（命令行外壳） | 接收命令、展示菜单、采集多行回答 | 不直接读写会话状态 |
| Runtime State Machine（运行时状态机） | 校验状态、调度流程、提交事件、刷新快照 | 不生成自然语言内容 |
| Agent Harness（智能体执行壳） | 调用 LLM、执行专职 Agent、接入 guardrails（护栏） | 不持有产品真相状态 |
| Workspace Store（本地工作区存储） | 追加事件、写状态快照、保存 Markdown（标记文本）产物 | 不解释业务流程 |
| Tool / MCP Layer（工具/MCP 层） | 暴露受控工具、执行读写、归一化结果 | 不绕过 Runtime 直接变更产品状态 |
| Skill System（技能系统） | 提供可复用任务协议、提示模板、输入输出 schema（结构定义） | 不替代 Agent 或 Tool |

## 2. Runtime Design（运行时设计）

### 2.1 技术取舍

| 方案 | 优点 | 风险 | 结论 |
| --- | --- | --- | --- |
| OpenAI Agents SDK（OpenAI 智能体 SDK） | 少量 primitives（原语）即可支持 Agent、tools（工具）、handoffs（交接）、guardrails（护栏）、sessions（会话记忆）、MCP 和 tracing（追踪） | 如果把业务状态交给 SDK session（会话记忆），会和 PRD 的本地事件日志/状态快照冲突 | **采用为 Agent Harness（智能体执行壳）** |
| LangGraph（图编排框架） | 适合 long-running stateful agents（长运行有状态智能体）、durable execution（持久执行）、human-in-the-loop（人在回路）和复杂图 | 对本地 CLI MVP 偏重，容易把业务三态模型扩成通用图平台 | **MVP 不采用，作为后续升级候选** |
| 自研 Runtime（运行时） | 能精确表达 PRD 三态、阻塞标记、事件日志、本地隐私边界 | 若自研 LLM/tool loop（模型/工具循环）会重复造轮子 | **只自研业务状态机和持久化，不自研完整 Agent Loop** |

最终方案：`SuperInterviewerRuntime` 自主管理业务状态，调用 OpenAI Agents SDK 执行受控 Agent task（智能体任务）。

### 2.2 Runtime 控制流模型

Runtime 使用状态机而不是自由图。原因是 PRD 明确锁定三种生命周期状态，并把事实冲突定义为正交阻塞标记。

#### 2.2.1 App-level State（应用级状态）

| 状态 | 含义 | 允许入口 |
| --- | --- | --- |
| `idle` | 无活跃模拟 | 新建会话、打开历史、故事库、退出 |
| `active_session` | 当前有会话上下文 | 进入 session-level state（会话级状态） |

#### 2.2.2 Session-level State（会话级状态）

| 生命周期状态 | `blocking_issue` | 允许动作 | 禁止动作 |
| --- | --- | --- | --- |
| `in_progress` | `null` | 回答、追问、重答、选考点、结束模拟、查看分析 | 生成报告 |
| `in_progress` | `fact_conflict` | 查看证据、处理冲突、结束模拟 | 继续模拟、生成报告、保存受影响故事卡片 |
| `pending_report` | `null` | 查看历史、生成报告、退出 | 继续模拟 |
| `pending_report` | `fact_conflict` | 查看证据、处理冲突、退出 | 继续模拟、生成报告 |
| `completed` | `null` | 查看报告、沉淀故事、查看故事库、退出 | 继续模拟、重新生成报告 |

`completed` 不允许存在未解决 `blocking_issue=fact_conflict`；报告生成前必须清空阻塞标记。

### 2.3 运行时事件

所有状态变更都由事件驱动。`state.json` 是快照，`events.jsonl` 是事实源。

核心事件类型：

| 事件 | 触发 | 结果 |
| --- | --- | --- |
| `resume_registered` | 用户登记简历 | 写入简历索引，不修改原始简历 |
| `job_registered` | 用户登记岗位 | 写入岗位索引，要求后端/服务端岗位标记 |
| `session_created` | 选择一份简历 + 一个岗位 + 人设 | 状态变为 `in_progress` |
| `coverage_plan_generated` | PlannerAgent 完成考点分布 | 写入考点、权重、依据 |
| `question_created` | WriterAgent 出题 | 写入问题、考点、出题理由 |
| `answer_submitted` | 用户提交回答 | 先落盘回答原文，再调用 Agent |
| `feedback_generated` | EvaluatorAgent 完成点评 | 写入评分、证据、改进建议 |
| `conflict_detected` | ConflictAgent 发现事实冲突 | 设置 `blocking_issue=fact_conflict` |
| `conflict_resolved` | 用户确认处理方式 | 写变更日志，清理或保留阻塞 |
| `next_actions_generated` | PlannerAgent 生成下一步动作 | 写入四类动作候选与理由 |
| `session_ended` | 用户结束模拟 | 状态从 `in_progress` 到 `pending_report` |
| `report_generated` | 用户手动生成报告 | 状态从 `pending_report` 到 `completed` |
| `story_candidate_added` | 高价值回答进入素材池 | 写入来源会话 + 题号 |
| `story_card_upserted` | 生成/合并故事卡片 | 默认 `unreviewed` |

### 2.4 关键流程

#### 2.4.1 新建会话

```mermaid
sequenceDiagram
  participant U as User（用户）
  participant CLI as CLI
  participant RT as Runtime
  participant S as Store
  participant P as PlannerAgent
  participant W as WriterAgent
  U->>CLI: 选择简历、岗位、人设
  CLI->>RT: create_session command
  RT->>S: append session_created
  RT->>P: 生成考点分布
  P-->>RT: coverage_plan
  RT->>S: append coverage_plan_generated
  RT->>W: 生成第一题
  W-->>RT: question
  RT->>S: append question_created + update state.json
  RT-->>CLI: 展示第一题
```

#### 2.4.2 回答点评

```mermaid
flowchart TD
  A["answer_submitted（回答已提交）"] --> B["Persist first（先落盘）"]
  B --> C["Build ContextPack（构建上下文包）"]
  C --> D["EvaluatorAgent（点评评分）"]
  D --> E["ConflictAgent（事实冲突检测）"]
  E --> F["ReviewerAgent（契约审查）"]
  F --> G{"发现事实冲突？"}
  G -->|是| H["set blocking_issue=fact_conflict"]
  G -->|否| I["ProgressUpdater（刷新考点）"]
  H --> J["NextActionPlanner（只给冲突处理相关动作）"]
  I --> K["NextActionPlanner（四类下一步动作）"]
  J --> L["append events + update state.json"]
  K --> L
```

#### 2.4.3 报告生成

报告生成只能在 `pending_report` 且无阻塞时触发。

```mermaid
flowchart LR
  A["pending_report"] --> B{"blocking_issue == null?"}
  B -->|否| C["阻塞：先处理事实冲突"]
  B -->|是| D["ReportAgent 生成报告草稿"]
  D --> E["ReviewerAgent 检查追溯/隐私/样本不足"]
  E --> F{"通过？"}
  F -->|否| G["返回可修复错误，不转 completed"]
  F -->|是| H["保存 report.md + state=completed"]
```

## 3. Agent Design（智能体设计）

### 3.1 Agent 设计原则

- Agent 只生成候选内容，不直接提交状态。
- Runtime 对所有 Agent 输出做 schema validation（结构校验）。
- ReviewerAgent 独立运行，不和生成 Agent 共用提示上下文。
- 任何 Agent 都不能读取完整故事库，除非任务是冲突检测、故事沉淀或来源回看。
- 所有 Agent 输出都必须包含可审计字段，不保存 hidden chain-of-thought（隐藏思维链）。

### 3.2 SubAgent（子智能体）/ Component（组件）清单

| 名称 | 输入 | 输出 | 职责边界 | Tools / MCP 权限 |
| --- | --- | --- | --- | --- |
| `MainAgent`（主智能体） | Runtime task、ContextPack、skill policy | 结构化子任务结果 | 面向用户任务的总协调；不直接写文件 | 不直接调 MCP；只能调用受控 subagent |
| `RouterAgent`（路由智能体） | CLI 命令、当前 app/session state | `SessionCommand` | 识别命令意图；状态不合法时返回阻塞原因 | 默认无 LLM；无 MCP |
| `PlannerAgent`（规划智能体） | 简历片段、岗位片段、考点状态、上一轮点评 | 考点分布、下一步动作、选题策略 | 规划本次会话覆盖与下一步动作；不写报告/故事 | 只读 `SessionStore`、`ResumeStore`、`JobStore` |
| `WriterAgent`（写作智能体） | 考点、问题上下文、人设、输出约束 | 问题、追问、参考回答、展示文案 | 生成面试过程文本；不评分 | 无 MCP；只接收 ContextPack |
| `EvaluatorAgent`（点评评分智能体） | 当前问题、当前回答、关联考点、简历/岗位相关片段 | 多维评分、证据化点评、失分点、改进建议 | 只做后端/服务端工程训练点评 | 无 MCP；不可读完整故事库 |
| `ConflictAgent`（冲突检测智能体） | 当前回答、会话事实、简历事实、岗位事实、相关故事片段 | 冲突项、证据、处理选项 | 检测事实不一致，生成待确认变更项 | 只读检索工具；不可写 |
| `ReportAgent`（报告智能体） | 完整会话摘要、题目/回答/点评索引、冲突记录 | `report.md` 草稿 | 生成一次性报告；不改变会话状态 | 只读当前会话与来源 |
| `StoryAgent`（故事智能体） | 高价值回答片段、项目档案、相关故事卡片 | 素材候选、故事卡片草稿、合并建议 | 生成/合并故事卡片，默认 `unreviewed` | 只读来源；写入必须经 Runtime |
| `ReviewerAgent`（审查智能体） | Agent 输出、source refs（来源引用）、schema、policy | `accepted / retryable_error / blocking_error` | 检查结构、追溯、隐私、岗位范围、状态合法性 | 只读；不可调用写工具 |
| `ToolAgent`（工具智能体） | `ToolRequest` | `ToolResult` | 包装工具调用；统一错误、脱敏和审计 | 只能经 Tool Router |
| `SessionStore`（会话存储组件） | DomainEvent、query | events/state/report/story 文件 | 事件追加、快照重建、读模型输入片段 | 非 Agent；无 MCP |
| `SkillLoader`（技能加载器） | skill id、task type | SkillContract | 加载技能协议、schema、prompt 模板和执行策略 | 只读本地 skill 目录 |
| `MCPRegistry`（MCP 注册表） | server config、policy | MCP server descriptors | 发现和登记 MCP server（MCP 服务端） | 只管理 allowlist（允许列表） |

### 3.3 Agent 输出契约

所有 LLM 输出必须是结构化对象，至少包含：

| 字段 | 含义 |
| --- | --- |
| `task_id` | Runtime 分配的任务 ID |
| `session_id` | 当前会话 ID |
| `output_type` | `question / feedback / conflict / report / story_card / next_actions` |
| `content` | 用户可见内容 |
| `source_refs` | 来源引用，精确到会话、题号、回答或材料片段 |
| `confidence` | `high / medium / low` |
| `warnings` | 隐私、样本不足、低置信度等警告 |
| `audit_summary` | 可保存的审计摘要，不含隐藏推理 |

## 4. Memory Design（记忆设计）

### 4.1 Session State Machine（会话状态机）

会话状态以 `state.json` 保存当前快照，以 `events.jsonl` 重放恢复。任何恢复都先读事件日志，再校验快照版本。

`state.json` 最小结构：

```json
{
  "session_id": "session_20260701_001",
  "lifecycle_state": "in_progress",
  "blocking_issue": null,
  "resume_id": "resume_backend_001",
  "job_id": "job_backend_001",
  "persona_id": "default",
  "current_question_id": "q_003",
  "coverage": [],
  "next_actions": [],
  "report": {
    "status": "not_requested",
    "path": null
  },
  "updated_at": "2026-07-01T20:00:00+08:00"
}
```

### 4.2 Memory（记忆）分层

| 层 | 内容 | 存储 | 是否进 LLM 上下文 |
| --- | --- | --- | --- |
| Working Context（工作上下文） | 当前命令、当前题、当前回答、运行中校验结果 | 进程内对象 | 只筛选必要字段 |
| Short-term Memory（短期记忆） | 当前会话最近若干轮问答、点评、考点进展 | `events.jsonl` + `state.json` | 由 ContextPack 选取 |
| Long-term Memory（长期记忆） | 简历、岗位、历史会话、报告、故事库、变更日志 | 本地 workspace 文件 | 只按任务检索片段 |
| Audit Memory（审计记忆） | 出题理由、评分依据、冲突证据、状态变更原因 | events/report/story markdown | 可作为来源引用 |

### 4.3 Context Window（上下文窗口）管理

ContextPack Builder（上下文包构建器）负责模型输入最小化：

| 任务 | 必须包含 | 禁止默认包含 |
| --- | --- | --- |
| 出题 | 当前简历相关片段、岗位相关片段、考点分布、历史题目摘要 | 完整故事库、无关历史会话 |
| 点评 | 当前问题、当前回答、关联考点、简历/岗位相关片段 | 完整简历、完整岗位、完整故事库 |
| 冲突检测 | 当前回答、会话事实、简历事实、岗位事实、相关故事片段 | 无关故事卡片、隐藏推理 |
| 报告 | 当前会话完整可审计摘要、题目/回答/点评索引、冲突记录 | 模型运行草稿、隐藏推理 |
| 故事沉淀 | 高价值回答片段、项目档案、相关故事卡片 | 无关项目、非来源会话 |

预算策略：

- 每个 Agent task 先生成 `ContextPlan`，声明要读哪些来源。
- Runtime 根据 `ContextPlan` 构建 ContextPack，而不是让 Agent 自由检索。
- 超出窗口时优先保留当前题、当前回答、source_refs（来源引用）和状态约束；历史内容压缩为可审计摘要。
- Compaction（压缩）只保存事实摘要和引用 ID，不保存 hidden chain-of-thought（隐藏思维链）。

### 4.4 Retrieval（检索）策略与 RAG 边界

v1 不建设复杂知识库 RAG（Retrieval-Augmented Generation，检索增强生成）平台。

MVP 使用 **bounded retrieval（有界检索）**：

- 检索范围只能是当前选定简历、当前岗位、当前会话、相关项目档案和相关故事卡片。
- 检索方式优先使用结构化索引与关键词匹配；后续可加本地 embedding（向量嵌入）索引，但不得引入外部向量服务。
- 出题和评分不得主动使用故事库。
- 冲突检测和故事沉淀可以使用相关故事片段，但必须写入 source_refs。

## 5. Tool / MCP Layer（工具与 MCP 层）

### 5.1 MCP 在系统中的位置

MCP（Model Context Protocol，模型上下文协议）位于 Tool Router（工具路由）之下，是外部工具和上下文源的标准适配协议，不是业务 Runtime（运行时）。

```mermaid
flowchart TD
  Agent["Agent Task（智能体任务）"] --> TR["Tool Router（工具路由）"]
  TR --> Policy["Tool Policy Engine（工具策略引擎）"]
  Policy --> Native["Native Adapter（本地适配器）"]
  Policy --> MCPA["MCP Adapter（MCP 适配器）"]
  Native --> Files["Workspace Files（工作区文件）"]
  MCPA --> LocalMCP["Local MCP Server（本地 MCP 服务端）"]
  MCPA --> RemoteMCP["Remote MCP Server（远程 MCP 服务端，默认禁用）"]
```

### 5.2 Tool Router 设计

`ToolRequest` 最小字段：

```json
{
  "tool_name": "read_session_events",
  "caller": "ConflictAgent",
  "session_id": "session_20260701_001",
  "operation": "read",
  "scope": "current_session",
  "privacy_class": "private",
  "arguments": {}
}
```

路由规则：

| 规则 | 要求 |
| --- | --- |
| 状态先行 | Runtime 校验 session state 后才允许工具执行 |
| 最小权限 | Agent 只能看到当前任务允许的工具 |
| 读写分离 | 读工具可返回片段；写工具只能由 Runtime 调用 |
| 来源绑定 | 工具结果必须带 source_refs |
| 脱敏审计 | 错误日志不得写完整简历/完整回答 |
| 外部确认 | 任何外部服务写入或远程 MCP 调用必须显式确认 |

### 5.3 MCP Adapter 层

MCP Adapter（MCP 适配层）职责：

- 建立 MCP client（MCP 客户端）连接。
- 执行 capability discovery（能力发现），读取 tools/resources/prompts（工具/资源/提示模板）。
- 将 MCP tool schema（工具结构定义）转换成内部 `ToolSpec`。
- 对每个 tool 执行 allowlist（允许列表）、输入校验、输出脱敏。
- 把 MCP errors（错误）转换成 Runtime 可处理的 `ToolError`。
- 记录工具调用 trace（追踪）但不记录隐私正文。

MVP 默认只允许本地可信 MCP server；远程 MCP server 默认禁用。

### 5.4 安全与隔离策略

| 风险 | 策略 |
| --- | --- |
| 本地 MCP server 可执行命令 | 默认不允许命令型 MCP；启用时展示完整命令、参数和访问范围 |
| Prompt injection（提示注入）来自工具输出 | 工具输出标记为 untrusted context（不可信上下文），不得覆盖系统策略 |
| 数据外发 | 远程 MCP、外部分享、远程仓库写入默认禁用 |
| SSRF（服务端请求伪造） | 远程 MCP/OAuth 元数据请求必须限制 HTTPS、私有 IP 和重定向 |
| Tool poisoning（工具投毒） | MCP tool 名称、描述、schema 固定入库并版本化；变更需重新确认 |
| 越权写入 | Agent 不拿写工具；写入只由 Runtime 在 reviewer 通过后提交 |

## 6. Skill System Spec（技能系统规范）

### 6.1 Skill 严格定义

Skill（技能）是一个**本地、版本化、可校验的任务协议包**，用于规定某类 Agent task（智能体任务）的输入、输出、提示模板、依赖、权限和验收规则。

Skill 不是：

- 不是 Agent（智能体）。Agent 是执行者，Skill 是执行协议。
- 不是 Tool（工具）。Tool 执行动作，Skill 规定如何组织任务。
- 不是 Memory（记忆）。Skill 不保存用户会话事实。

### 6.2 Skill 目录结构

```text
skills/
  backend_feedback_v1/
    skill.yaml
    prompts/
      system.md
      user_template.md
    schemas/
      input.schema.json
      output.schema.json
    templates/
      feedback_card.md
    examples/
      valid_input.json
      valid_output.json
    tests/
      contract_cases.jsonl
```

### 6.3 Skill schema（技能结构定义）

```yaml
id: backend_feedback_v1
version: 1.0.0
description: 后端/服务端工程回答点评协议
input_schema: schemas/input.schema.json
output_schema: schemas/output.schema.json
prompt_templates:
  system: prompts/system.md
  user: prompts/user_template.md
dependencies:
  model_capabilities:
    - structured_output
  tools:
    - read_current_question
    - read_current_answer
execution_policy:
  allowed_agents:
    - EvaluatorAgent
  mcp_allowed: false
  external_service_allowed: false
  writes_allowed: false
  requires_reviewer: true
privacy_policy:
  allow_full_answer: true
  allow_full_resume: false
  allow_story_library: false
output_policy:
  must_include_source_refs: true
  must_include_training_disclaimer: true
  forbid_hidden_chain_of_thought: true
```

### 6.4 Skill 调用流程

```mermaid
sequenceDiagram
  participant RT as Runtime
  participant SL as SkillLoader
  participant A as Agent
  participant R as ReviewerAgent
  RT->>SL: load(skill_id, task_type)
  SL-->>RT: SkillContract
  RT->>RT: validate input schema
  RT->>A: run with prompt + ContextPack
  A-->>RT: structured output
  RT->>RT: validate output schema
  RT->>R: review output + policy
  R-->>RT: accepted / retryable_error / blocking_error
  RT->>RT: append event or return error
```

### 6.5 内置 Skill 候选

| Skill | 调用 Agent | 作用 |
| --- | --- | --- |
| `coverage_plan_v1` | PlannerAgent | 基于简历岗位生成考点分布 |
| `question_generation_v1` | WriterAgent | 生成第一题、追问、选考点新题 |
| `backend_feedback_v1` | EvaluatorAgent | 生成后端工程评分和证据化点评 |
| `fact_conflict_v1` | ConflictAgent | 检测冲突并生成处理选项 |
| `report_generation_v1` | ReportAgent | 生成一次性报告 |
| `story_card_v1` | StoryAgent | 生成/合并未核对故事卡片 |
| `review_contract_v1` | ReviewerAgent | 审查结构、追溯、隐私与状态合法性 |

## 7. Planner / Router / Reviewer 流程

### 7.1 完整运行时链路

```mermaid
flowchart TD
  A["User Input（用户输入）"] --> B["Command Router（命令路由）"]
  B --> C["State Guard（状态守卫）"]
  C --> D{"Action Type（动作类型）"}
  D -->|create_session| E["PlannerAgent: coverage plan"]
  D -->|answer| F["EvaluatorAgent: feedback"]
  D -->|answer| G["ConflictAgent: conflict scan"]
  D -->|handle_conflict| H["ConflictAgent: resolution draft"]
  D -->|generate_report| I["ReportAgent: report draft"]
  D -->|deposit_story| J["StoryAgent: story draft"]
  E --> K["ReviewerAgent"]
  F --> K
  G --> K
  H --> K
  I --> K
  J --> K
  K --> L{"Accepted?"}
  L -->|yes| M["Append DomainEvent（追加领域事件）"]
  L -->|retryable| N["Retry with bounded correction（有限重试）"]
  L -->|blocking| O["Return blocking reason（返回阻塞原因）"]
  M --> P["Update state.json（刷新快照）"]
  P --> Q["Render CLI view（渲染命令行视图）"]
```

### 7.2 数据流转

| 阶段 | 数据对象 | 说明 |
| --- | --- | --- |
| 输入 | `RawCommand` | CLI 原始命令或多行回答 |
| 路由 | `SessionCommand` | 标准化动作：`answer / follow_up / repeat_answer / end_session / generate_report` |
| 状态守卫 | `StateDecision` | 允许、阻塞或只读 |
| 上下文 | `ContextPack` | 当前任务最小必要上下文 |
| Agent 输出 | `AgentDraft` | 结构化候选内容 |
| 审查 | `ReviewResult` | 是否可提交，以及错误类型 |
| 提交 | `DomainEvent` | 追加到 `events.jsonl` 的事实事件 |
| 快照 | `SessionState` | `state.json` 当前可恢复状态 |
| 展示 | `CliViewModel` | 菜单、问题、点评、阻塞提示 |

### 7.3 Reviewer 是否独立闭环

ReviewerAgent 必须独立闭环，但不独立写状态。

闭环规则：

- ReviewerAgent 使用独立 prompt（提示词）、独立 ContextPack 和独立 schema。
- ReviewerAgent 不接收生成 Agent 的隐藏推理，只接收输出、来源引用和任务契约。
- ReviewerAgent 可以要求一次 bounded retry（有限重试），默认最多 1 次。
- ReviewerAgent 对以下问题直接 `blocking_error`：无来源引用、岗位范围外评分、报告前存在未解决冲突、保存完整隐藏推理、故事卡片未标记 `unreviewed`。
- ReviewerAgent 通过后，Runtime 才提交事件。

## 8. 本地持久化协议

### 8.1 工作区目录

```text
.superinterviewer/
  resumes/
    resume_backend_001.md
    index.json
  jobs/
    job_backend_001.md
    index.json
  sessions/
    session_20260701_001/
      events.jsonl
      state.json
      report.md
      artifacts/
        context_packs/
  story_library/
    projects/
      project_001.md
    cards/
      story_001.md
    changes.jsonl
  skills/
  mcp/
    registry.json
  logs/
    runtime.jsonl
```

### 8.2 写入原则

- `events.jsonl` 只追加，不覆盖。
- `state.json` 可重建，不能作为唯一事实源。
- `report.md` 只生成一次。
- 自动生成的项目档案和故事卡片默认 `unreviewed`。
- `logs/runtime.jsonl` 只记录脱敏摘要、错误码、task_id、source_refs，不记录完整隐私正文。

## 9. MVP Scope Definition（MVP 范围定义）

### 9.1 MVP 必须包含

| 组件 | MVP 能力 |
| --- | --- |
| CLI Shell | `/menu`、`/done`、`/exit`、状态感知菜单、多行回答兜底提交 |
| Workspace Store | 简历、岗位、会话、报告、故事库本地文件协议 |
| Runtime State Machine | `in_progress / pending_report / completed` 三态 + `blocking_issue=fact_conflict` |
| ContextPack Builder | 按任务最小化模型输入 |
| OpenAI Agents SDK Harness | Agent 运行、结构化输出、guardrails、trace |
| PlannerAgent | 初始考点分布、下一步动作 |
| WriterAgent | 第一题、追问、重答参考、选考点新题 |
| EvaluatorAgent | 后端工程多维评分、证据化点评 |
| ConflictAgent | 事实冲突检测与处理选项 |
| ReportAgent | 一次性报告 |
| StoryAgent | 待沉淀素材、未核对故事卡片 |
| ReviewerAgent | 输出契约、隐私、追溯、状态合法性审查 |
| SkillLoader | 加载本地 skill 协议与 schema |
| Tool Router | 本地读写工具 allowlist、脱敏、source_refs |

### 9.2 MVP 不包含

| 不包含项 | 原因 |
| --- | --- |
| LangGraph 运行时 | MVP 状态机简单，暂不需要持久图编排 |
| 远程 MCP 默认接入 | 隐私边界和外发确认未进入 PRD 产品功能 |
| 复杂 RAG 平台 | PRD 明确 v1 只做当前材料必要引用 |
| 多用户、权限、团队协作 | PRD out of scope（范围外） |
| Web/移动端/语音/视频 | PRD 锁定本地 CLI |
| 自动发布或外部同步 | PRD out of scope |
| 报告多版本管理 | PRD 规定报告只生成一次 |
| 故事库可信自动入库 | 自动内容必须 `unreviewed`，用户确认后才可信 |

### 9.3 最小闭环 Runtime Flow（运行时流程）

MVP 闭环必须能跑通：

1. 用户登记至少 1 份简历和 1 个后端/服务端岗位。
2. 用户选择简历、岗位和面试官人设，创建 `in_progress` 会话。
3. PlannerAgent 生成至少 3 个后端/服务端工程考点。
4. WriterAgent 生成第一题并保存出题理由。
5. 用户用 `/done` 提交回答，系统先保存回答原文。
6. EvaluatorAgent 生成评分和证据化点评。
7. ConflictAgent 检测冲突；若有冲突，设置 `blocking_issue=fact_conflict` 并阻塞继续模拟。
8. ReviewerAgent 审查输出契约、隐私和来源引用。
9. Runtime 写入事件并刷新 `state.json`。
10. 用户完成至少 3 题后手动结束模拟，状态变为 `pending_report`。
11. 用户手动生成报告；无阻塞冲突时保存 `report.md` 并变为 `completed`。
12. StoryAgent 从报告候选中生成 `unreviewed` 故事卡片，并保留来源会话 + 题号。

## 10. 工程实现边界

### 10.1 模块边界

建议代码模块：

```text
superinterviewer/
  cli/
  runtime/
    state_machine.py
    commands.py
    events.py
  agents/
    harness.py
    planner.py
    writer.py
    evaluator.py
    conflict.py
    report.py
    story.py
    reviewer.py
  context/
    builder.py
    retrieval.py
  storage/
    workspace.py
    session_store.py
    story_store.py
  skills/
    loader.py
    contracts.py
  tools/
    router.py
    native.py
    mcp_adapter.py
```

### 10.2 不变量

- 只有 Runtime 能提交 `DomainEvent`。
- 只有 `events.jsonl` 是会话事实源。
- `blocking_issue=fact_conflict` 是正交标记，不是第四种生命周期状态。
- 任何报告生成前必须检查 `blocking_issue == null`。
- 任何故事卡片进入可信视图前必须用户确认。
- Agent 输出没有 source_refs 时不得入库。
- 模型调用不得保存 hidden chain-of-thought（隐藏思维链）。
- 出题和评分不得主动检索故事库。

## 11. 外部资料核对

本设计参考并核对了以下公开资料：

- [OpenAI Agents SDK 文档](https://openai.github.io/openai-agents-python/)：确认 SDK 支持 Agents（智能体）、handoffs（交接）、guardrails（护栏）、sessions（会话记忆）、MCP 和 tracing（追踪）。
- [OpenAI Agents SDK GitHub](https://github.com/openai/openai-agents-python)：确认其定位为轻量多 Agent workflow（工作流）框架，并核对到 2026-06-24 的 `v0.17.7` release（发布版本）。
- [LangGraph 官方文档](https://docs.langchain.com/oss/python/langgraph/overview)：确认其强项是 long-running stateful agents（长运行有状态智能体）、durable execution（持久执行）、human-in-the-loop（人在回路）和 persistence（持久化）。
- [MCP Architecture 官方文档](https://modelcontextprotocol.io/docs/learn/architecture)：确认 MCP 是 host/client/server（宿主/客户端/服务端）架构，核心 primitives（原语）包括 tools/resources/prompts（工具/资源/提示模板）。
- [MCP Security Best Practices](https://modelcontextprotocol.io/docs/tutorials/security/security_best_practices)：确认本地 MCP server（MCP 服务端）与远程 MCP 需要最小权限、用户同意、命令展示、SSRF（服务端请求伪造）防护和 session（会话）安全。
- [Microsoft AutoGen GitHub](https://github.com/microsoft/autogen)：作为开源多 Agent 框架参考；因其 README 标注 AutoGen 已进入 maintenance mode（维护模式），不作为新项目首选。
- [CrewAI GitHub](https://github.com/crewAIInc/crewAI)：作为 Crews（自主团队）与 Flows（事件流）分层参考；MVP 不采用，避免引入过多自主协作抽象。

## 12. Open Questions（开放问题）

这些问题不阻塞 MVP 架构，但需要在实现前明确默认值：

| 问题 | 建议默认值 |
| --- | --- |
| 模型供应商是否只能 OpenAI | Runtime 保持 provider adapter（供应商适配器），MVP 默认 OpenAI |
| 是否使用 SQLite | MVP 可先使用文件协议；如果检索和索引复杂度上升，再引入 SQLite/FTS |
| 是否保存 ContextPack 产物 | 默认保存脱敏摘要和 source_refs，完整包仅 debug 模式且本地私有 |
| 是否支持远程 MCP | 默认不支持；后续必须经用户确认与 allowlist |
| 是否需要 LangGraph | 只有出现跨进程长运行图、复杂并行或人工修改中间状态时再引入 |
