---
title: SuperInterviewer v1 控制权重分配重构方案
status: final-control-resolution
created: 2026-07-01
updated: 2026-07-01
source_prd: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/prd-rewritten-v2.1.md
source_system_design: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/system-design-v1.md
source_conflict_report: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/conflict_report.md
scope: Control Ownership Reassignment（控制权重分配重构）
---

# Control Resolution Plan（控制权重分配方案）

## 0. Resolution Decision（重构判定）

| 项 | 判定 |
| --- | --- |
| 目标 | 恢复 SSOT（Single Source of Truth，单一事实源） |
| 核心归属 | Runtime（运行时）是唯一 STATE（状态）与 FLOW（流程）所有者 |
| 修复范围 | 控制权重分配，不修产品范围，不新增用户功能 |
| 允许修复方式 | REASSIGN（重新归属）、ISOLATE（隔离）、VALIDATE（校验） |
| 禁止修复方式 | 新增第四种会话状态、让 Agent（智能体）持有 state、让 Tool（工具）写 state、让 Memory（记忆）控制 flow、让 LLM（大语言模型）绕过 Runtime 更新 state |

## 1. Control Ownership Final Model（最终控制权模型）

| Layer | Owner |
|------|------|
| STATE | Runtime ONLY |
| FLOW | Runtime ONLY |
| EXECUTION | Agent Layer |
| TOOL ACCESS | Tool Router ONLY |
| MEMORY | Memory Layer ONLY |

### 1.1 Owner Definition（所有权定义）

| Owner | 可拥有 | 不可拥有 |
| --- | --- | --- |
| Runtime（运行时） | state write（状态写入）、flow decision（流程决策）、DomainEvent（领域事件）提交、`state.json` 刷新、`events.jsonl` 追加 | 自然语言生成、工具直连实现细节 |
| Agent Layer（智能体层） | execution（推理执行）、structured draft（结构化草稿）、recommendation candidate（建议候选） | state owner、flow owner、direct write（直接写入）、Memory owner |
| Tool Router（工具路由） | tool access policy（工具访问策略）、tool allowlist（工具允许列表）、ToolResult（工具结果）归一化 | state owner、flow owner、业务事实提交 |
| Memory Layer（记忆层） | local persistence（本地持久化）、read model（读模型）、source refs（来源引用）、replay（重放恢复） | flow owner、自主触发下一步动作、绕过 Runtime 改写状态 |
| ReviewerAgent（审查智能体） | validation result（校验结果）、`accepted / retryable_error / blocking_error` | state write、flow decision、tool write |

## 2. Conflict Reassignment Table（冲突重分配表）

| 冲突类别 | 影响数量 | 旧 owner | 新 owner | 迁移规则 | 是否需要 adapter layer（适配层） |
| --- | ---: | --- | --- | --- | --- |
| STATE_OWNER 冲突 | 27 | 业务组件、Agent、Tool、Memory 混合持有 STATE（状态） | Runtime ONLY | REASSIGN：所有状态提交权收敛为 Runtime 内部 `commit_domain_event`；组件只能提交 command（命令）或 draft（草稿） | 是：StateCommitAdapter（状态提交适配层），仅 Runtime 内部可调用 |
| FLOW_OWNER 冲突 | 6 | Agent 同时持有 EXECUTION（执行）与 FLOW（流程） | Runtime ONLY | REASSIGN：Agent 输出只作为 `AgentDraft`；下一步动作、生命周期跳转、阻塞解除由 Runtime State Guard（状态守卫）决定 | 是：AgentDraftAdapter（智能体草稿适配层），隔离推理结果与流程决策 |
| TOOL_STATE 冲突 | 18 | Tool 同时持有 TOOL ACCESS（工具访问）与 STATE（状态） | Runtime ONLY 写 state；Tool Router ONLY 管 tool access | ISOLATE：Tool 只能返回 `ToolResult`；任何 `events.jsonl`、`state.json`、report（报告）、story（故事）写入都改由 Runtime 提交 | 是：ToolResultAdapter（工具结果适配层），把工具结果降级为不可提交事实 |
| MEMORY_FLOW 冲突 | 20 | Memory 同时持有 MEMORY（记忆）与 FLOW（流程） | Runtime ONLY 管 flow；Memory Layer ONLY 管 memory | ISOLATE：Memory 只提供 read model、source refs、replay input；流程分支由 Runtime 根据 state 与 command 决定 | 是：MemoryReadAdapter（记忆只读适配层），禁止记忆层返回流程动作 |
| LLM->STATE 未经 Runtime | 7 | LLM/Agent 输出直接影响问题、点评、冲突、参考回答、故事卡片状态 | Runtime ONLY | VALIDATE：所有 LLM 输出必须先经过 schema validation（结构校验）、ReviewerAgent 审查、Runtime State Guard，再转成 DomainEvent | 是：RuntimeValidationGate（运行时校验门），未通过不得入库 |

### 2.1 Affected Components（影响组件）

| 冲突类别 | 组件 ID |
| --- | --- |
| STATE_OWNER 冲突 | C-02、C-03、C-04、C-05、C-06、C-07、C-09、C-10、C-11、C-12、C-14、C-15、C-17、C-19、C-20、C-21、C-22、C-23、C-24、C-26、C-27、C-28、C-29、C-30、C-31、C-32、C-35 |
| FLOW_OWNER 冲突 | C-07、C-11、C-14、C-20、C-21、C-30 |
| TOOL_STATE 冲突 | C-02、C-03、C-04、C-05、C-09、C-10、C-15、C-21、C-22、C-23、C-24、C-26、C-27、C-28、C-30、C-31、C-32、C-35 |
| MEMORY_FLOW 冲突 | C-02、C-03、C-04、C-05、C-06、C-07、C-09、C-10、C-11、C-14、C-15、C-19、C-20、C-21、C-26、C-27、C-30、C-31、C-32、C-34 |
| LLM->STATE 未经 Runtime | C-07、C-11、C-12、C-14、C-20、C-21、C-30 |

## 3. Control Boundary Rules（控制边界规则）

| Rule | Final Rule（最终规则） | Enforcement（强制点） |
| --- | --- | --- |
| State write rule（状态写入规则） | 只有 Runtime 可以写入 `events.jsonl`、刷新 `state.json`、保存 report/story 状态产物 | Runtime `commit_domain_event`；其他层无 state write API（应用程序接口） |
| Flow control rule（流程控制规则） | 只有 Runtime 可以决定允许、阻塞、重试、结束、进入报告生成或恢复会话 | Runtime State Guard；`blocking_issue=fact_conflict` 优先于所有继续动作 |
| Tool invocation rule（工具调用规则） | Agent 不直接调用工具；Tool Router 统一执行 allowlist（允许列表）、scope（范围）、privacy（隐私）与 source_refs（来源引用）校验 | Runtime 生成 `ToolRequest`；Tool Router 返回 `ToolResult`；Runtime 决定是否提交 |
| Memory update rule（记忆更新规则） | Memory Layer 只保存 Runtime 已提交事实；Memory 不得自主创建下一步动作或改变生命周期状态 | MemoryReadAdapter 只读；MemoryWrite 仅接受 Runtime 已接受的 DomainEvent |
| LLM output validation rule（大语言模型输出校验规则） | LLM 输出不得直接入库；必须通过 schema validation、source_refs 校验、ReviewerAgent 审查、Runtime State Guard | RuntimeValidationGate；失败输出只形成 error（错误）或 retryable draft（可重试草稿） |

## 4. Required Architecture Changes（必需架构变更）

| ID | Change Type | Target | Required Change | Acceptance Gate（验收门） |
| --- | --- | --- | --- | --- |
| ARC-01 | REASSIGN | 控制矩阵 STATE_OWNER | 所有 `STATE_OWNER=是` 改为 Runtime；业务组件列仅保留 command/draft/data role（命令/草稿/数据角色） | 任一非 Runtime 组件不得标记为 STATE_OWNER |
| ARC-02 | REASSIGN | 控制矩阵 FLOW_OWNER | 所有 `FLOW_OWNER=是` 改为 Runtime；RouterAgent 只产生命令意图，不拥有流程 | 任一 Agent 不得同时拥有 EXEC_OWNER 与 FLOW_OWNER |
| ARC-03 | ISOLATE | Agent Layer | Agent 输出统一为 `AgentDraft`，不得携带 commit intent（提交意图）或 next-state（下一状态）指令 | Agent 输出字段中无 state mutation（状态变更）字段 |
| ARC-04 | ISOLATE | Tool / MCP Layer（工具/MCP 层） | Tool 只能返回 `ToolResult`；写入型本地操作必须包装为 Runtime commit 后的 Store operation（存储操作） | Tool Router 不暴露 direct state write（直接状态写入）能力 |
| ARC-05 | ISOLATE | Memory Layer | Memory 只暴露 read model、source refs、replay data；不返回流程动作 | Memory API（接口）无 `next_action`、`transition`、`state_change` 字段 |
| ARC-06 | VALIDATE | LLM Output（大语言模型输出） | 所有 LLM 输出经过 schema validation、ReviewerAgent、Runtime State Guard | 未通过 reviewer 的输出不得生成 DomainEvent |
| ARC-07 | VALIDATE | Conflict Handling（冲突处理） | `blocking_issue=fact_conflict` 由 Runtime 设置、清理和校验 | 冲突未清理时，继续模拟、报告生成、受影响故事卡片保存均被阻塞 |
| ARC-08 | VALIDATE | Report / Story（报告/故事） | report 生成与 story upsert（故事写入/合并）必须检查 state、source_refs、`unreviewed` 标记 | `completed` 前无未解决冲突；自动故事卡片默认 `unreviewed` |
| ARC-09 | REASSIGN | Event Source（事件事实源） | `events.jsonl` 是事实源；`state.json` 是可重建快照；两者提交权归 Runtime | 状态恢复先 replay events（重放事件），再校验 snapshot（快照） |

## 5. Runtime Enforcement Model（运行时强制模型）

### 5.1 State Write Authority（状态写入权）

| Actor（参与者） | Can Write State（可写状态） | Scope（范围） |
| --- | --- | --- |
| Runtime | 是 | `DomainEvent`、`events.jsonl`、`state.json`、report 状态、story 状态、blocking issue（阻塞标记） |
| Agent Layer | 否 | 只能输出 `AgentDraft` |
| Tool Router | 否 | 只能输出 `ToolResult` |
| Memory Layer | 否 | 只能持久化 Runtime 已提交事实；不拥有提交决策 |
| ReviewerAgent | 否 | 只能输出 `ReviewResult` |
| CLI Shell（命令行外壳） | 否 | 只能提交 `RawCommand` 或用户输入 |

### 5.2 State Change Trigger Authority（状态变更触发权）

| Trigger Source（触发来源） | Can Trigger State Change（可触发状态变更） | Runtime Requirement（运行时要求） |
| --- | --- | --- |
| User Command（用户命令） | 是，作为 intent（意图） | 必须经 Command Router 标准化为 `SessionCommand` |
| Runtime Internal Rule（运行时内部规则） | 是 | 必须通过 State Guard 与当前 state 校验 |
| AgentDraft | 否，不能直接触发 | 只能作为 Runtime validation input（校验输入） |
| ToolResult | 否，不能直接触发 | 只能作为 Runtime validation input |
| Memory Replay（记忆重放） | 否，不能直接触发新变更 | 只能恢复已有事实，不得产生新事件 |

### 5.3 Read Authority（读取权）

| Actor | Read Scope（读取范围） | Constraint（约束） |
| --- | --- | --- |
| Runtime | 当前任务所需全部本地事实 | 必须遵守最小上下文原则 |
| Agent Layer | ContextPack（上下文包）内字段 | 不得自由读取完整故事库；冲突检测、故事沉淀、来源回看例外但仍需片段化 |
| Tool Router | `ToolRequest` 指定范围 | 必须记录 source_refs，错误日志必须脱敏 |
| Memory Layer | 本地 workspace 文件与索引 | 只提供事实与引用，不提供流程判断 |
| ReviewerAgent | Agent 输出、source_refs、schema、policy（策略） | 不接收 hidden chain-of-thought（隐藏思维链） |

### 5.4 Reviewer Requirement（审查要求）

| Output Type（输出类型） | Requires Reviewer（需要审查） | Blocking Conditions（阻塞条件） |
| --- | --- | --- |
| `question` | 是 | 无考点归属、无出题理由、主动引用故事库 |
| `feedback` | 是 | 无证据引用、岗位范围外评分、保存隐藏思维链 |
| `conflict` | 是 | 无冲突证据、处理选项无影响说明、绕过 `blocking_issue` |
| `next_actions` | 是 | 与当前 lifecycle state（生命周期状态）不匹配 |
| `report` | 是 | 存在未解决事实冲突、无来源追溯、样本不足未标记 |
| `story_card` | 是 | 未标记 `unreviewed`、无来源会话和题号、事实冲突未处理 |
| `tool_result` | 条件需要 | 影响 state、包含隐私正文、缺少 source_refs |

## 6. Runtime Commit Pipeline（运行时提交管线）

| Step | Owner | Input | Gate（门禁） | Output |
| --- | --- | --- | --- | --- |
| 1 | CLI Shell | `RawCommand` | 输入格式校验 | `SessionCommand` candidate（候选命令） |
| 2 | Runtime | `SessionCommand` | State Guard | `Allowed / Blocked / ReadOnly` |
| 3 | Runtime | allowed command | ContextPlan（上下文计划） | ContextPack |
| 4 | Agent Layer | ContextPack | skill contract（技能契约） | AgentDraft |
| 5 | Runtime | AgentDraft | schema validation | ValidatedDraft |
| 6 | ReviewerAgent | ValidatedDraft | policy/source/privacy/state review（策略/来源/隐私/状态审查） | ReviewResult |
| 7 | Runtime | accepted ReviewResult | State Guard 二次校验 | DomainEvent |
| 8 | Runtime | DomainEvent | append-only（只追加）事实源规则 | `events.jsonl` |
| 9 | Runtime | events replay | snapshot rebuild（快照重建） | `state.json` |
| 10 | CLI Renderer（命令行渲染器） | SessionState | view model（视图模型）校验 | 用户可见输出 |

## 7. Non-Negotiable Invariants（不可变更不变量）

| ID | Invariant（不变量） |
| --- | --- |
| INV-01 | Runtime 是唯一 STATE OWNER（状态所有者）。 |
| INV-02 | Runtime 是唯一 FLOW OWNER（流程所有者）。 |
| INV-03 | Agent Layer 只拥有 EXECUTION（执行），不得拥有 state 或 flow。 |
| INV-04 | Tool Router 只拥有 TOOL ACCESS（工具访问），Tool 不得写 state。 |
| INV-05 | Memory Layer 只拥有 MEMORY（记忆），不得参与 flow control（流程控制）。 |
| INV-06 | LLM 输出必须经过 Runtime validation（运行时校验）才可影响 state。 |
| INV-07 | `events.jsonl` 是会话事实源；`state.json` 是可重建快照。 |
| INV-08 | `blocking_issue=fact_conflict` 是正交阻塞标记，不是第四种生命周期状态。 |
| INV-09 | report 只能生成一次；生成前必须无未解决事实冲突。 |
| INV-10 | 自动生成 story card（故事卡片）默认 `unreviewed`，用户确认后才进入可信视图。 |

## 8. Final Stability Statement（最终稳定性声明）

| Question（问题） | Answer（答案） |
| --- | --- |
| 当前系统是否可以进入 architecture design step（架构设计步骤）？ | YES |
| 原因 | `control_matrix.md` 已于 2026-07-02 应用本方案 ARC-01 至 ARC-09 完成重分配。5 类 HIGH 控制权冲突已在矩阵层解决。 |
| 验证 | 控制矩阵满足：Runtime ONLY owns STATE；Runtime ONLY owns FLOW；Agent Layer owns EXECUTION only；Tool Router owns TOOL ACCESS only；Memory Layer owns MEMORY only；LLM output always passes RuntimeValidationGate。 |
| 后续 | 实现阶段以 `final-architecture-v1.md` FA-INV-01~10 为最高约束。 |
