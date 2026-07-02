# Architecture Gate Report（架构准入报告）

- Target（目标）：`final-architecture-v1.md`
- Gate（门禁）：Architecture Enforcement Validator（架构强制校验器）
- Run Date（执行日期）：2026-07-01
- Inputs（输入）：
  - `architecture/final-architecture-v1.md`
  - `architecture/control-resolution-plan.md`
  - `prd-rewritten-v2.1.md`
  - `system-design-v1.md`

## A. PASS / FAIL（通过 / 不通过）结论

**PASS（通过）。**

允许进入 coding / module design（编码 / 模块设计），前提是实现阶段以 `final-architecture-v1.md` 为最高架构约束，并把 `system-design-v1.md` 中任何较宽松表述都解释为必须经过 Runtime（运行时）控制面。

准入理由：

- Runtime（运行时）被明确定义为唯一 CONTROL_PLANE（控制面）、唯一 STATE OWNER（状态所有者）和唯一 FLOW OWNER（流程所有者）。
- Agent（智能体）、Tool（工具）、Memory（记忆）、MCP（Model Context Protocol，模型上下文协议）和外部 framework（框架）都被降级为受控执行输入或执行插件，不能直接提交状态。
- 所有 Agent 输出必须先转换为 `AgentDraft` / `ReviewResult`，再经过 `RuntimeValidationGate`（运行时校验门）、`ReviewerAgent`（审查智能体）和二次 `StateGuard`（状态守卫）。
- `events.jsonl` 是唯一事实源，`state.json` 是可重建快照，提交入口收敛为 Runtime 内部 `commit_domain_event`。

## B. BLOCKERS（阻塞项）

**无阻塞项。**

未发现必须阻止实现的架构设计缺陷。当前文档已经把原控制权冲突收敛到 Runtime，并为 framework（框架）、tool（工具）、memory（记忆）和 MCP（模型上下文协议）设置了可执行边界。

实现阶段不得突破以下非阻塞但强制的 gate condition（门禁条件）：

- `StateCommitAdapter` 只能是 Runtime 内部适配器，不得暴露给 Agent、Tool、Memory、MCP 或 Java extension（Java 扩展）。
- Agent 输出 schema（结构定义）必须禁止 `next_state`、`state_change`、`commit_intent`、`transition` 等状态变更字段。
- Tool / MCP 写入只能由 Runtime 在 reviewer（审查器）通过后调用 Store operation（存储操作）。
- OpenAI Agents SDK（OpenAI 智能体 SDK）、LangChain（语言模型应用框架）或 LangGraph（图编排框架）的 session（会话）、memory（记忆）、graph state（图状态）不得成为业务事实源。

## C. RISK MATRIX（风险矩阵）

| Area（区域） | Risk Level（风险级别） | Reason（原因） |
| --- | --- | --- |
| CONTROL-PLANE SAFETY（控制面安全） | Low（低） | 最终架构明确 Runtime 是唯一控制面、状态所有者和流程所有者，且提交顺序固定为 Runtime 决策后追加 DomainEvent（领域事件）。 |
| Runtime State Ownership（运行时状态所有权） | Low（低） | `events.jsonl` 被定义为唯一事实源，`state.json` 只是快照；Agent、Tool、Memory、Reviewer 都无 state write（状态写入）权限。 |
| LangGraph takeover（LangGraph 接管流程） | Low（低） | MVP（最小可行产品）不启用 LangGraph；后续只能作为受控 EXECUTION plugin（执行插件），不能作为主 graph（图）或事实源。 |
| LangChain hidden memory/state（LangChain 隐式记忆 / 状态） | Medium（中） | LangChain 可携带 middleware（中间件）、tool loop（工具循环）和基于 LangGraph 的 agent 能力；最终架构已限定其只能作为可替换 Agent Harness（智能体执行壳）。 |
| OpenAI Agents SDK control bleed（OpenAI 智能体 SDK 控制权外溢） | Medium（中） | SDK 自带 sessions（会话记忆）、tools（工具）、handoffs（交接）和 runner（运行器）能力；实现必须把它包在 Runtime task（运行时任务）内，不能让 SDK session 或 tool loop 成为业务状态/流程。 |
| Java implicit state writer（Java 隐式状态写入者） | Low（低） | 最终架构明确 Java 只能作为 extension（扩展），可返回 `ToolResult` 或 `AgentDraft`，不得拥有 `events.jsonl` / `state.json` 提交权。 |
| Tool / MCP isolation（工具 / MCP 隔离） | Medium（中） | MCP 天然暴露 tools/resources/prompts（工具/资源/提示模板）并支持工具调用；文档已要求 ToolPolicyEngine（工具策略引擎）、allowlist（允许列表）、scope（范围）和默认禁用远程 MCP。 |
| Memory affects flow（记忆影响流程） | Low（低） | MemoryReadAdapter（记忆只读适配器）只能返回 facts（事实）、source_refs（来源引用）和 replay data（重放数据），不得返回流程动作。 |
| Execution consistency（执行一致性） | Low（低） | Runtime commit pipeline（运行时提交管线）固定要求 schema validation（结构校验）-> ReviewerAgent -> 二次 StateGuard -> DomainEvent；未审查输出不得入库。 |
| System-design residual ambiguity（系统设计残余歧义） | Medium（中） | `system-design-v1.md` 中有 Agent Task 指向 Tool Router 的图示和若干工具权限描述；实现时必须以 `final-architecture-v1.md` 覆盖解释为 Runtime 生成 `ToolRequest` 后才允许工具执行。 |

## D. ALLOWED IMPLEMENTATION MODEL（允许实现模型）

### LangGraph（图编排框架）

**允许，但不进入 MVP 默认实现。**

允许条件：

- 只能作为受控 EXECUTION plugin（执行插件）。
- 必须通过 `AgentHarnessAdapter`（智能体执行壳适配器）包装为单个 Runtime task executor（运行时任务执行器）。
- 不得成为 CONTROL_PLANE（控制面）、Runtime（运行时）、Memory owner（记忆所有者）或 state store（状态存储）。
- 不得写 `events.jsonl`、刷新 `state.json` 或替代 `StateGuard`。

### LangChain（语言模型应用框架）

**允许，但只能作为可替换 Agent Harness（智能体执行壳）或 provider integration（供应商集成）。**

允许条件：

- 不得接管业务 state（状态）、flow（流程）或 memory（记忆）。
- 内部 tool loop（工具循环）不得直接写本地工作区。
- 输出必须转换为 `AgentDraft`，并经过 `RuntimeValidationGate` 与 `ReviewerAgent`。
- 如果 MVP 使用 OpenAI Agents SDK（OpenAI 智能体 SDK），LangChain 只能作为候选实现，不得并行成为第二套默认执行框架。

### OpenAI Agents SDK（OpenAI 智能体 SDK）

**允许作为 MVP 默认 Agent Harness（智能体执行壳），但不是不可替换的架构不变量。**

强制条件：

- OpenAI Agents SDK 只能承接 bounded agent task（有边界智能体任务），不能拥有业务生命周期、业务事实源或最终流程决策。
- SDK session（会话记忆）不得当作 SuperInterviewer 业务 memory（记忆）；业务事实仍以 Runtime 管理的 `events.jsonl` 为准。
- SDK tools（工具）如被启用，只能包装为 Runtime 生成的 `ToolRequest` 并经 Tool Router / ToolPolicyEngine 执行。
- SDK handoffs（交接）和 guardrails（护栏）只能产生执行结果或审查信号，不得直接生成 `DomainEvent`。

结论：MVP baseline（基线）可以默认使用 OpenAI Agents SDK；如果替换为其他执行壳，也必须完整满足 `AgentDraft`、`ReviewResult`、Reviewer gate（审查门）和 Runtime commit pipeline（运行时提交管线）。

### Java（Java 扩展）

**只能作为 extension（扩展）。**

允许形态：

- Java local worker（本地工作进程）作为 Tool Router 后端。
- Java MCP server（MCP 服务端）暴露受控 tools/resources/prompts。
- Spring AI（Spring 人工智能）或 LangChain4j（Java 语言模型框架）作为外部执行服务，返回 `ToolResult` 或 `AgentDraft`。

禁止形态：

- Java 服务拥有 `events.jsonl` 或 `state.json` 的提交权。
- Java flow framework（Java 流程框架）替代 Runtime State Guard。
- Java memory component（Java 记忆组件）成为业务 Memory Layer（记忆层）的事实源。

## E. FINAL ARCHITECTURE VERDICT（最终架构裁决）

**READY FOR IMPLEMENTATION: YES**

当前 final-architecture-v1 可以进入 coding / module design（编码 / 模块设计）。

实现必须从 Runtime-first（运行时优先）模块边界开始，而不是从框架能力开始：

1. 先落地 `SuperInterviewerRuntime`、`StateGuard`、`RuntimeValidationGate`、`commit_domain_event` 和事件/快照协议。
2. 再接入 Agent Harness（智能体执行壳），并强制所有输出降级为 `AgentDraft` / `ReviewResult`。
3. 再接入 Tool Router、MCP Adapter（MCP 适配器）和 MemoryReadAdapter。
4. 最后才考虑 LangChain、LangGraph 或 Java extension，且必须保持可拔插、不可写状态、不可接管流程。

## 辅助核对来源

- [OpenAI Agents SDK（OpenAI 智能体 SDK）](https://github.com/openai/openai-agents-python/blob/main/docs/index.md)
- [LangGraph（图编排框架）Overview](https://docs.langchain.com/oss/python/langgraph/overview)
- [LangChain（语言模型应用框架）v1](https://docs.langchain.com/oss/python/releases/langchain-v1)
- [MCP（Model Context Protocol，模型上下文协议）Architecture](https://modelcontextprotocol.io/docs/learn/architecture)
- [Spring AI（Spring 人工智能）Reference](https://docs.spring.io/spring-ai/reference/)
- [LangChain4j（Java 语言模型框架）Introduction](https://docs.langchain4j.dev/intro/)
