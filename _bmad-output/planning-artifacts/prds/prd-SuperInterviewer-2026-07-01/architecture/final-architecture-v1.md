---
title: SuperInterviewer v1 最终架构映射 v1
status: final-architecture
created: 2026-07-01
updated: 2026-07-01
scope: Control-Validated Architecture Mapping（控制权校验后的架构映射）
source_control_resolution: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/control-resolution-plan.md
source_prd: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/prd-rewritten-v2.1.md
source_system_design: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/system-design-v1.md
source_conflict_report: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/conflict_report.md
---

# SuperInterviewer v1 最终架构映射 v1

## 0. 设计前提

本文件是 `control-resolution-plan.md` 之后的 Step4 最终架构映射，不重新讨论控制权归属。

已锁定约束：

- CONTROL_PLANE（控制面）只能由 Runtime（运行时）持有。
- STATE（状态）与 FLOW（流程） ownership（所有权）已统一为 Runtime ONLY（仅运行时）。
- TOOL（工具）、MEMORY（记忆）、FLOW（流程）已完成重新分配。
- Agent（智能体）、Tool（工具）、Memory（记忆）和 LLM（大语言模型）输出都不能绕过 Runtime 更新 state（状态）。

最终架构范式保持为：外层确定性 Runtime（运行时）状态机 + 内层可替换 Agent Execution Harness（智能体执行壳）。

## 1. Control → Architecture Mapping（控制域到架构层映射）

| Control Domain（控制域） | 架构层 | 系统模块 | 系统属性 | 最终责任 |
| --- | --- | --- | --- | --- |
| CONTROL_PLANE（控制面） | Runtime Control Plane（运行时控制面） | `SuperInterviewerRuntime`、`StateGuard`、`CommandRouter`、`RuntimeValidationGate`、`StateCommitAdapter` | runtime（运行时） | 唯一决定 state write（状态写入）、flow decision（流程决策）、阻塞、重试、结束、报告生成入口和事件提交。 |
| ORCHESTRATION（编排） | Runtime Orchestration（运行时编排层） | `CommandRouter`、`ContextPlan`、`ActionDispatcher`、`Runtime Commit Pipeline`、`CLI Renderer` | runtime（运行时） | 把用户命令标准化为 `SessionCommand`，构建 `ContextPack`，调度 Agent task（智能体任务），接收审查结果并决定是否提交。 |
| EXECUTION（执行） | Agent Execution Layer（智能体执行层） | `AgentHarness`、`PlannerAgent`、`WriterAgent`、`EvaluatorAgent`、`ConflictAgent`、`ReportAgent`、`StoryAgent`、`ReviewerAgent` | agent（智能体） | 只执行推理和生成结构化 `AgentDraft` / `ReviewResult`；不得携带 state mutation（状态变更）或 next-state（下一状态）指令。 |
| TOOL_LAYER（工具层） | Tool Router Layer（工具路由层） | `ToolRouter`、`ToolPolicyEngine`、`NativeToolAdapter`、`MCPAdapter`、`ToolResultAdapter`、`MCPRegistry` | runtime + external system（运行时 + 外部系统） | Runtime 生成 `ToolRequest`；Tool Router 执行 allowlist（允许列表）、scope（范围）、privacy（隐私）、source_refs（来源引用）校验；工具只返回 `ToolResult`。 |
| MEMORY_LAYER（记忆层） | Workspace Memory Layer（本地工作区记忆层） | `WorkspaceStore`、`SessionStore`、`StoryStore`、`events.jsonl`、`state.json`、`MemoryReadAdapter`、`ContextPackBuilder` | runtime-managed storage（运行时管理的存储） | 保存 Runtime 已提交事实，提供 read model（读模型）、source_refs（来源引用）和 replay input（重放输入）；不得返回流程动作。 |
| POLICY_LAYER（策略层） | Runtime Policy Layer（运行时策略层） | `StateGuard`、`RuntimeValidationGate`、`ReviewerGate`、`ToolPolicyEngine`、`SkillContract`、`PrivacyPolicy`、`SourceRefPolicy` | runtime + agent validation（运行时 + 智能体校验） | 策略由 Runtime 强制执行；ReviewerAgent 只返回校验结果，不拥有策略提交权。 |

### 1.1 架构模块边界

| 模块 | 所属控制域 | 可做 | 不可做 |
| --- | --- | --- | --- |
| `cli/` | ORCHESTRATION（编排）输入边界 | 采集命令、展示状态感知菜单、提交 `RawCommand` | 不直接读写会话状态。 |
| `runtime/` | CONTROL_PLANE（控制面）与 ORCHESTRATION（编排） | 状态守卫、流程调度、事件提交、快照刷新、阻塞控制 | 不生成自然语言内容，不直接执行外部工具细节。 |
| `agents/` | EXECUTION（执行） | 生成题目、点评、冲突候选、报告草稿、故事卡片草稿、审查结果 | 不写 `events.jsonl`，不刷新 `state.json`，不决定生命周期迁移。 |
| `context/` | MEMORY_LAYER（记忆层）读取边界 | 按任务构建最小 `ContextPack` | 不让 Agent 自由检索完整工作区。 |
| `storage/` | MEMORY_LAYER（记忆层）持久化边界 | 追加事件、重建快照、保存报告和故事库产物 | 不解释业务流程，不自主触发下一步动作。 |
| `tools/` | TOOL_LAYER（工具层） | 工具发现、工具调用、MCP（Model Context Protocol，模型上下文协议）适配、结果脱敏 | 不提交业务事实，不绕过 Runtime 写状态。 |
| `skills/` | POLICY_LAYER（策略层）与 EXECUTION（执行）之间的协议 | 提供 task（任务）输入输出 schema（结构定义）、提示模板、权限声明、验收规则 | 不保存用户事实，不替代 Agent，不替代 Tool。 |

## 2. Framework Fit Analysis（受控版框架适配分析）

本节只评估框架能否放入已锁定 mapping（映射）内，不允许框架反向改变 CONTROL_PLANE（控制面）归属。

| Framework（框架） | 官方定位核对 | 是否侵入 CONTROL_PLANE（控制面） | 是否仅属于 EXECUTION layer（执行层） | 是否可插拔 | SuperInterviewer 决策 |
| --- | --- | --- | --- | --- | --- |
| LangGraph（图编排框架） | 官方定位为低层 orchestration runtime（编排运行时），面向 long-running stateful agents（长运行有状态智能体）、durable execution（持久执行）、human-in-the-loop（人在回路）和 persistence（持久化）。 | 是，若把 LangGraph graph（图）作为系统主流程或状态事实源，会直接侵入 CONTROL_PLANE。 | 默认不是；只有被 `AgentHarnessAdapter` 包装为单个 Agent task executor（智能体任务执行器）时才可降级为执行层。 | 可插拔，但必须通过 Runtime 适配层隔离。 | MVP 不启用；允许后续作为受控 EXECUTION plugin（执行插件）进入，不允许成为 Runtime 或 Memory owner。 |
| LangChain（语言模型应用框架） | 官方定位为 agent harness（智能体执行壳）和模型/工具集成框架；其 agents（智能体）基于 LangGraph 能力。 | 条件性侵入：若启用其内部持久化、工具循环或流程状态作为业务状态，会侵入；仅用 `create_agent` 风格执行壳则不侵入。 | 可以，仅限模型调用、工具意图生成、结构化输出和 middleware（中间件）能力。 | 可插拔。 | 允许作为可替换 Agent Harness（智能体执行壳），但不作为默认控制面；若采用 OpenAI Agents SDK，则 LangChain 保持候选实现。 |
| OpenAI Agents SDK（OpenAI 智能体 SDK） | 官方定位为轻量 agentic app（智能体应用）SDK，提供 Agents（智能体）、tools（工具）、handoffs（交接）、guardrails（护栏）、sessions（会话记忆）、MCP 和 tracing（追踪）。 | 条件性侵入：若把 SDK session（会话记忆）当业务状态或让 SDK 管理业务 flow（流程），会侵入；作为执行壳则不侵入。 | 是，作为默认 Agent Harness 执行层。 | 可插拔。 | 允许进入系统，建议作为 MVP 默认执行壳；业务 state、flow、memory 仍由 Runtime 和 Workspace Store 管。 |
| CrewAI（多智能体团队框架） | 官方把 Flows（流程）定义为管理 state（状态）和 control execution（控制执行）的结构，把 Crews（团队）定义为自治智能体协作单元。 | 是，CrewAI Flow 若进入主流程，会直接侵入 CONTROL_PLANE。 | Crews 可作为单个 Runtime task 下的执行单元；Flows 不可作为系统主编排。 | 技术上可插拔，但成本高。 | MVP 不采用；后续只允许 Crew 作为 isolated execution plugin（隔离执行插件），不允许 CrewAI Flow 替代 Runtime。 |
| AutoGen（微软多智能体框架） | 官方文档描述为 AI agents and applications（智能体和应用）框架；GitHub README 标记已进入 maintenance mode（维护模式），新项目建议迁移 Microsoft Agent Framework（微软智能体框架）。 | 是，若使用 Core runtime（核心运行时）或 distributed runtime（分布式运行时）承接业务流程，会侵入 CONTROL_PLANE。 | 可作为兼容性执行层，但不适合作为新系统默认路径。 | 可插拔，但不推荐新引入。 | 不作为 MVP 或新架构默认选择；只允许用于历史兼容、实验或迁移评估。 |
| Java AI frameworks（Java 人工智能框架，如 Spring AI、LangChain4j） | Spring AI（Spring 人工智能）提供模型、工具、MCP、RAG（检索增强生成）和 Chat Memory（聊天记忆）抽象；LangChain4j（Java 语言模型框架）提供 Java 侧 LLM provider（模型供应商）、tools（工具）、memory（记忆）、RAG 和 AI Services（智能服务）。 | 是，若用 Java 重写 Runtime 或让 Java 服务拥有状态事实源；否则不侵入。 | 只能作为外部 execution/service extension（执行/服务扩展）。 | 可插拔，建议通过 MCP、本地进程或显式 adapter（适配器）。 | Java 只能作为 extension（扩展），不能成为主 Runtime、控制面或事实源。 |

### 2.1 适配边界规则

- 任何框架如果自带 state（状态）、memory（记忆）、flow（流程）、tool loop（工具循环），在 SuperInterviewer 内都先降级为 EXECUTION candidate（执行候选）。
- 框架输出必须转换为 `AgentDraft`、`ToolResult` 或 `ReviewResult`，再进入 Runtime validation（运行时校验）。
- 框架内部 memory（记忆）不得成为业务 memory；只能保存临时 execution context（执行上下文），且不得写入 `events.jsonl` 或 `state.json`。
- 框架内部 tool call（工具调用）不得直接触达本地工作区写操作；写入必须由 Runtime 在 reviewer（审查器）通过后提交。

## 3. Architecture Synthesis（最终架构综合）

### 3.1 Runtime Architecture（运行时架构）

Runtime 是系统唯一 CONTROL_PLANE（控制面），采用确定性状态机。

核心模块：

| 模块 | 职责 |
| --- | --- |
| `SuperInterviewerRuntime` | 系统主入口，串联 command（命令）、state（状态）、agent task（智能体任务）、tool request（工具请求）和 commit（提交）。 |
| `CommandRouter` | 把 CLI 输入转换为 `SessionCommand`，不做最终 flow decision（流程决策）。 |
| `StateGuard` | 校验 `in_progress / pending_report / completed` 三态和 `blocking_issue=fact_conflict` 正交阻塞。 |
| `RuntimeValidationGate` | 对 AgentDraft 做 schema validation（结构校验）、source_refs（来源引用）校验、隐私校验和二次状态校验。 |
| `commit_domain_event` | 唯一状态提交入口，追加 `events.jsonl` 并触发 `state.json` 重建。 |
| `StateCommitAdapter` | Runtime 内部适配器，把已审查输出转为 `DomainEvent`；不得对外暴露。 |

运行时提交顺序固定为：

1. CLI Shell（命令行外壳）提交 `RawCommand`。
2. Runtime 标准化为 `SessionCommand`。
3. `StateGuard` 判定 allowed / blocked / readonly（允许/阻塞/只读）。
4. Runtime 构建 `ContextPack`。
5. Agent Layer 执行并返回 `AgentDraft`。
6. Runtime 做 schema validation（结构校验）。
7. ReviewerAgent 返回 `ReviewResult`。
8. Runtime 二次执行 `StateGuard`。
9. Runtime 追加 `DomainEvent` 到 `events.jsonl`。
10. Runtime 从事件重建 `state.json`。

### 3.2 Agent Architecture（智能体架构）

Agent Layer 只拥有 EXECUTION（执行），不拥有 state（状态）、flow（流程）、tool access（工具访问）或 memory（记忆）。

Agent 分层：

| Agent | 输出 | 控制边界 |
| --- | --- | --- |
| `PlannerAgent` | 考点分布、下一步动作候选 | 只给建议，不决定 flow。 |
| `WriterAgent` | 问题、追问、参考回答草稿 | 不写会话历史。 |
| `EvaluatorAgent` | 评分、证据化点评、改进建议 | 不保存点评，不更新考点状态。 |
| `ConflictAgent` | 冲突项、证据、处理选项 | 不设置 `blocking_issue`，只返回冲突候选。 |
| `ReportAgent` | `report.md` 草稿 | 不把会话转为 `completed`。 |
| `StoryAgent` | 故事卡片草稿、合并建议 | 不写可信故事视图，默认 `unreviewed`。 |
| `ReviewerAgent` | `accepted / retryable_error / blocking_error` | 不提交事件，不写状态。 |

Agent 输出统一进入 `AgentDraftAdapter`，字段不得包含 `next_state`、`state_change`、`commit_intent`、`transition`。

### 3.3 Tool Architecture（工具架构）

Tool Layer 由 Runtime 控制，Tool Router 只拥有 TOOL ACCESS（工具访问）。

结构：

| 模块 | 职责 |
| --- | --- |
| `ToolRouter` | 接收 Runtime 生成的 `ToolRequest`，选择本地工具或 MCP 工具。 |
| `ToolPolicyEngine` | 执行 allowlist（允许列表）、scope（范围）、privacy（隐私）、source_refs（来源引用）和读写权限检查。 |
| `NativeToolAdapter` | 包装本地文件、索引、检索等工具。 |
| `MCPAdapter` | 连接 MCP server（MCP 服务端），发现 tools/resources/prompts（工具/资源/提示模板）。 |
| `ToolResultAdapter` | 将工具输出归一化为不可提交事实的 `ToolResult`。 |

工具边界：

- Agent 不直接调用工具。
- Tool 不直接写 state。
- 写入型操作只能由 Runtime 在审查通过后调用 Store operation（存储操作）。
- Tool output（工具输出）默认是 untrusted context（不可信上下文），不得覆盖系统策略。

### 3.4 Memory Architecture（记忆架构）

Memory Layer 只拥有 MEMORY（记忆），不拥有 FLOW（流程）。

记忆分层：

| 层 | 存储 | 作用 |
| --- | --- | --- |
| Working Context（工作上下文） | 进程内对象 | 当前命令、当前题、当前回答和运行中校验结果。 |
| Short-term Memory（短期记忆） | 当前 session（会话）的 `events.jsonl` + `state.json` | 恢复最近交互、考点进展和下一步建议。 |
| Long-term Memory（长期记忆） | 简历、岗位、历史会话、报告、故事库、变更日志 | 按任务有界检索片段。 |
| Audit Memory（审计记忆） | event（事件）、report（报告）、story（故事）Markdown（标记文本）产物 | 保存出题理由、评分依据、冲突证据、状态变更原因和 source_refs。 |

记忆规则：

- `events.jsonl` 是唯一会话事实源。
- `state.json` 是可重建快照，不是事实源。
- Memory read（记忆读取）只能通过 `MemoryReadAdapter` 返回 facts（事实）、source_refs 和 replay data（重放数据）。
- Memory write（记忆写入）只能接受 Runtime 已提交的 `DomainEvent`。
- ContextPack Builder（上下文包构建器）负责最小上下文，不让 Agent 自由读取完整故事库。

### 3.5 MCP Integration Strategy（MCP 集成策略）

MCP 位于 Tool Router 之下，是工具和上下文源适配协议，不是 Runtime。

集成规则：

| 项 | 决策 |
| --- | --- |
| MCP Host（MCP 宿主） | SuperInterviewer Runtime 通过 Tool Router 充当受控 host/client（宿主/客户端）。 |
| MCP Server（MCP 服务端） | 默认只允许本地可信 server；远程 server 默认禁用。 |
| Capability discovery（能力发现） | 由 `MCPRegistry` 登记 tools/resources/prompts，并固化名称、schema 和版本。 |
| Tool execution（工具执行） | 所有 MCP tool call（工具调用）都必须经 `ToolPolicyEngine`。 |
| Data boundary（数据边界） | 远程 MCP、外部分享、远程仓库写入默认禁止；启用必须显式确认。 |
| State boundary（状态边界） | MCP 结果只形成 `ToolResult`，不得直接生成 `DomainEvent`。 |

### 3.6 Skill System Placement（技能系统放置）

Skill System（技能系统）放在 Runtime 与 Agent Execution Layer 之间，是任务协议层，不是控制面。

位置：

- `SkillLoader` 由 Runtime 调用。
- Skill 定义 task input/output schema（任务输入输出结构）、prompt template（提示模板）、allowed agents（允许智能体）、tool policy（工具策略）、privacy policy（隐私策略）和 reviewer requirement（审查要求）。
- Agent 执行 Skill，但不拥有 Skill 的策略解释权。
- ReviewerAgent 按 SkillContract（技能契约）审查输出。
- Runtime 才能根据审查结果提交事件。

内置 Skill 最终归属：

| Skill | 执行 Agent | 所属层 |
| --- | --- | --- |
| `coverage_plan_v1` | `PlannerAgent` | EXECUTION（执行）协议 |
| `question_generation_v1` | `WriterAgent` | EXECUTION（执行）协议 |
| `backend_feedback_v1` | `EvaluatorAgent` | EXECUTION（执行）协议 |
| `fact_conflict_v1` | `ConflictAgent` | EXECUTION（执行）协议 |
| `report_generation_v1` | `ReportAgent` | EXECUTION（执行）协议 |
| `story_card_v1` | `StoryAgent` | EXECUTION（执行）协议 |
| `review_contract_v1` | `ReviewerAgent` | POLICY_LAYER（策略层）校验协议 |

## 4. Final Decision Statement（最终决策声明）

### 4.1 LangGraph（图编排框架）是否允许进入系统

允许，但只允许作为受控 EXECUTION plugin（执行插件）进入。

限制：

- 不允许成为 CONTROL_PLANE（控制面）。
- 不允许拥有 SuperInterviewer lifecycle state（生命周期状态）。
- 不允许写 `events.jsonl` 或刷新 `state.json`。
- 不允许替代 Runtime State Guard（运行时状态守卫）。
- MVP 默认不启用；只有出现跨进程长运行图、复杂并行执行或人工修改中间执行状态的真实需求时，才通过 `AgentHarnessAdapter` 引入。

结论：LangGraph 可以进入系统，但不能进入控制面；MVP 不采用。

### 4.2 LangChain（语言模型应用框架）是否允许进入系统

允许，但只允许作为可替换 Agent Harness（智能体执行壳）或 integration layer（集成层）。

限制：

- 不允许接管业务 state（状态）、flow（流程）或 memory（记忆）。
- 不允许让 LangChain 内部 tool loop（工具循环）直接写本地工作区。
- 如果使用 LangChain agents（智能体），输出必须转换为 `AgentDraft` 并经过 RuntimeValidationGate。
- 若 MVP 已采用 OpenAI Agents SDK，LangChain 保持候选实现，不作为并行默认框架。

结论：LangChain 可以进入系统，但只能在 EXECUTION layer（执行层）或 provider integration（供应商集成）内使用。

### 4.3 Java 是否只能作为 extension（扩展）

是。Java 只能作为 extension（扩展），不能作为主 Runtime。

允许形态：

- Java 本地 worker（工作进程）作为 Tool Router 后端。
- Java MCP server（MCP 服务端）暴露受控 tools/resources/prompts。
- Spring AI（Spring 人工智能）或 LangChain4j（Java 语言模型框架）作为外部执行服务，返回 `ToolResult` 或 `AgentDraft`。

禁止形态：

- Java 服务拥有 `events.jsonl` 或 `state.json` 的提交权。
- Java Flow（流程）框架替代 Runtime State Guard。
- Java memory（记忆）组件成为业务 Memory Layer 的事实源。

结论：Java 只能作为 extension；不能成为控制面、事实源或流程所有者。

## 5. 最终不变量

| ID | 不变量 |
| --- | --- |
| FA-INV-01 | Runtime 是唯一 CONTROL_PLANE（控制面）。 |
| FA-INV-02 | Runtime 是唯一 STATE OWNER（状态所有者）。 |
| FA-INV-03 | Runtime 是唯一 FLOW OWNER（流程所有者）。 |
| FA-INV-04 | Agent Layer 只拥有 EXECUTION（执行）。 |
| FA-INV-05 | Tool Router 只拥有 TOOL ACCESS（工具访问）。 |
| FA-INV-06 | Memory Layer 只拥有 MEMORY（记忆）。 |
| FA-INV-07 | Policy（策略）由 Runtime 强制执行，ReviewerAgent 只返回审查结果。 |
| FA-INV-08 | 任何框架输出必须先降级为 `AgentDraft`、`ToolResult` 或 `ReviewResult`，再经 Runtime 决策。 |
| FA-INV-09 | `events.jsonl` 是事实源，`state.json` 是可重建快照。 |
| FA-INV-10 | `blocking_issue=fact_conflict` 是正交阻塞标记，不是第四种生命周期状态。 |

## 6. 外部资料核对

核对日期：2026-07-01。

| 资料 | 用途 |
| --- | --- |
| https://openai.github.io/openai-agents-python/ | 核对 OpenAI Agents SDK（OpenAI 智能体 SDK）的 Agents、tools、handoffs、guardrails、sessions、MCP、tracing 定位。 |
| https://docs.langchain.com/oss/python/langgraph/overview | 核对 LangGraph（图编排框架）的 orchestration runtime、durable execution、persistence、human-in-the-loop 定位。 |
| https://docs.langchain.com/oss/python/langchain/overview | 核对 LangChain（语言模型应用框架）的 agent harness、model/tool integration（模型/工具集成）定位。 |
| https://docs.crewai.com/en/introduction | 核对 CrewAI（多智能体团队框架）的 Flow/Crew 分层和状态/控制流能力。 |
| https://github.com/microsoft/autogen | 核对 AutoGen（微软多智能体框架）的 maintenance mode（维护模式）与新项目建议。 |
| https://docs.spring.io/spring-ai/reference/ | 核对 Spring AI（Spring 人工智能）的模型、工具、MCP、RAG、Chat Memory 能力。 |
| https://docs.langchain4j.dev/intro/ | 核对 LangChain4j（Java 语言模型框架）的 Java LLM 集成、tools、memory、RAG、AI Services 能力。 |
| https://modelcontextprotocol.io/docs/learn/architecture | 核对 MCP（Model Context Protocol，模型上下文协议）的 host/client/server 架构和 tools/resources/prompts primitives（原语）。 |
