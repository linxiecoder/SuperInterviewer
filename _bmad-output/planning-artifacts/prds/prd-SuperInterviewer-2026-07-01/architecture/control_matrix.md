# SuperInterviewer v1 控制权归属矩阵（已应用控制权重分配方案）

> 本矩阵是 `control-resolution-plan.md` ARC-01 至 ARC-09 的机械应用结果。
> 权威来源：`final-architecture-v1.md` FA-INV-01 至 FA-INV-10。
> 控制权变更记录：2026-07-02 应用审计修复 P1-01。

## 控制权归属规则

- STATE_OWNER：只有 Runtime 拥有。所有组件的状态变更都必须经 Runtime commit_domain_event 提交。
- FLOW_OWNER：只有 Runtime 拥有。所有流程决策（允许、阻塞、重试、结束、报告生成、会话恢复）由 Runtime StateGuard 决定。
- EXEC_OWNER：调用 LLM 生成内容的组件拥有执行权，但输出必须降级为 AgentDraft 并经 RuntimeValidationGate 和 ReviewerAgent 审查。
- TOOL_OWNER：组件可通过 CLI 或本地文件访问工具，但所有工具调用由 Tool Router 统一管控，写入型操作只能由 Runtime 在审查通过后执行。
- MEMORY_OWNER：组件可读取记忆/持久化内容，但 Memory 只提供 read model、source_refs 和 replay data，不返回流程动作。
- RUNTIME_MEDIATED：该组件的业务动作是否必须经 Runtime 提交管线（commit_domain_event）才能影响状态。

## Runtime 控制面

| ID | 组件 | STATE_OWNER | FLOW_OWNER | EXEC_OWNER | TOOL_OWNER | MEMORY_OWNER | RUNTIME_MEDIATED | 判定依据 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| R-00 | Runtime（SuperInterviewerRuntime + StateGuard + RuntimeValidationGate + StateCommitAdapter） | **是** | **是** | 否 | 否 | 否 | 不适用 | FA-INV-01, FA-INV-02, FA-INV-03：Runtime 是唯一 CONTROL_PLANE、STATE OWNER 和 FLOW OWNER。 |

## 业务组件（控制权已重分配）

| ID | 组件 | STATE_OWNER | FLOW_OWNER | EXEC_OWNER | TOOL_OWNER | MEMORY_OWNER | RUNTIME_MEDIATED | 判定依据 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| C-01 | 本地工作区数据边界 | 否 | 否 | 否 | 是 | 是 | 否 | 策略约束组件，不产生状态变更或调度流程。 |
| C-02 | 简历资料登记与选择 | 否 | 否 | 否 | 是 | 是 | 是 | 登记/选择产生的记录由 Runtime 提交 resume_registered 事件。ARC-01。 |
| C-03 | 岗位资料登记与选择 | 否 | 否 | 否 | 是 | 是 | 是 | 登记/选择产生的记录由 Runtime 提交 job_registered 事件。ARC-01。 |
| C-04 | 面试官人设选择 | 否 | 否 | 否 | 是 | 是 | 是 | 人设保存由 Runtime 管理，作为 session_created 事件的一部分。ARC-01。 |
| C-05 | 会话创建 | 否 | 否 | 否 | 是 | 是 | 是 | 新建会话由 Runtime 提交 session_created 事件并设 lifecycle_state=in_progress。ARC-01, ARC-02。 |
| C-06 | 初始考点分布 | 否 | 否 | 否 | 否 | 是 | 是 | PlannerAgent 返回 AgentDraft(coverage_plan)，经 Reviewer 审查后由 Runtime 提交 coverage_plan_generated。ARC-01, ARC-06。 |
| C-07 | 问题生成 | 否 | 否 | **是** | 否 | 是 | 是 | WriterAgent 生成 AgentDraft(question)，经 Reviewer 审查后由 Runtime 提交 question_created。ARC-01, ARC-02, ARC-03, ARC-06。 |
| C-08 | 单题推进控制 | 否 | 否 | 否 | 是 | 否 | 否 | 展示层控制，不产生状态变更。流程推进由 Runtime StateGuard 管。ARC-02。 |
| C-09 | 回答提交 | 否 | 否 | 否 | 是 | 是 | 是 | 用户回答由 Runtime 先落盘提交 answer_submitted 事件。ARC-01, ARC-04。 |
| C-10 | 回答中断保留 | 否 | 否 | 否 | 是 | 是 | 是 | 未点评标记由 Runtime 通过事件和快照管理。ARC-01, ARC-04。 |
| C-11 | 回答评分与证据化点评 | 否 | 否 | **是** | 否 | 是 | 是 | EvaluatorAgent 返回 AgentDraft(feedback)，经 Reviewer 审查后由 Runtime 提交 feedback_generated。ARC-01, ARC-02, ARC-03, ARC-06。 |
| C-12 | 参考回答与表达改进 | 否 | 否 | **是** | 否 | 是 | 是 | 作为点评内容的一部分，由 EvaluatorAgent/WriterAgent 生成，经 Reviewer 审查后由 Runtime 保存。ARC-01, ARC-06。 |
| C-13 | 下一步动作建议 | 否 | 否 | 否 | 是 | 否 | 否 | Runtime 根据当前状态生成状态感知动作建议，不依赖 Agent 流程决策。ARC-02。 |
| C-14 | 当前问题追问 | 否 | 否 | **是** | 否 | 是 | 是 | WriterAgent 生成追问 AgentDraft(question)，经 Reviewer 审查后由 Runtime 提交 question_created。ARC-01, ARC-02, ARC-03, ARC-06。 |
| C-15 | 当前问题重复回答 | 否 | 否 | 否 | 是 | 是 | 是 | 重复回答由 Runtime 先落盘提交 answer_submitted，重新点评由 C-11 承担。ARC-01, ARC-04。 |
| C-16 | 考点分布展示 | 否 | 否 | 否 | 是 | 否 | 否 | 只读展示，不产生状态变更或流程。 |
| C-17 | 考点进展刷新 | 否 | 否 | 否 | 否 | 是 | 是 | 基于点评结果由 Runtime 计算并写入状态快照。ARC-01。 |
| C-18 | 状态感知菜单 | 否 | 否 | 否 | 是 | 否 | 否 | 展示层，只读取 Runtime 返回的 CliViewModel。ARC-02。 |
| C-19 | 会话生命周期状态 | 否 | 否 | 否 | 否 | 是 | 是 | 三态流转由 Runtime StateGuard 决定并通过 DomainEvent 提交。ARC-01, ARC-02, ARC-07。 |
| C-20 | 事实冲突检测 | 否 | 否 | **是** | 否 | 是 | 是 | ConflictAgent 返回 AgentDraft(conflict)，经 Reviewer 审查后由 Runtime 提交 conflict_detected 并设置 blocking_issue。ARC-01, ARC-02, ARC-06, ARC-07。 |
| C-21 | 冲突处理选项 | 否 | 否 | **是** | 是 | 是 | 是 | ConflictAgent 返回处理草稿，经 Reviewer 审查后由 Runtime 提交 conflict_resolved 并按用户选择清理或保留 blocking_issue。ARC-01, ARC-02, ARC-06, ARC-07。 |
| C-22 | 变更日志 | 否 | 否 | 否 | 是 | 是 | 是 | 变更记录由 Runtime 在冲突处理、故事合并等事件提交后追加。ARC-01, ARC-04。 |
| C-23 | 事件日志 | 否 | 否 | 否 | 是 | 是 | 是 | events.jsonl 是唯一事实源，只能由 Runtime commit_domain_event 追加。ARC-01, ARC-09。 |
| C-24 | 状态快照 | 否 | 否 | 否 | 是 | 是 | 是 | state.json 是可重建快照，由 Runtime 从事件重放生成。ARC-01, ARC-09。 |
| C-25 | 历史会话列表 | 否 | 否 | 否 | 是 | 否 | 否 | 只读展示，读取事件时间和状态变化。ARC-02。 |
| C-26 | 历史会话继续 | 否 | 否 | 否 | 是 | 是 | 是 | 恢复上下文由 Runtime 从事件重放，新增交互继续经 Runtime 提交管线。ARC-01, ARC-04, ARC-09。 |
| C-27 | 一次性报告生成 | 否 | 否 | 否 | 是 | 是 | 是 | ReportAgent 返回 AgentDraft(report)，经 Reviewer 审查后由 Runtime 提交 report_generated 并把状态变为 completed。ARC-01, ARC-02, ARC-06, ARC-08。 |
| C-28 | 项目档案管理 | 否 | 否 | 否 | 是 | 是 | 是 | 项目档案创建/编辑由 Runtime 管理，自动抽取内容默认 unreviewed。ARC-01, ARC-08。 |
| C-29 | 待沉淀素材池 | 否 | 否 | 否 | 否 | 是 | 是 | 素材候选由 Runtime 在 story_candidate_added 事件中记录。ARC-01。 |
| C-30 | 故事卡片生成与合并 | 否 | 否 | **是** | 是 | 是 | 是 | StoryAgent 返回 AgentDraft(story_card)，经 Reviewer 审查后由 Runtime 提交 story_card_upserted，默认 unreviewed。ARC-01, ARC-02, ARC-03, ARC-06, ARC-08。 |
| C-31 | 可信故事视图 | 否 | 否 | 否 | 是 | 是 | 是 | 用户确认由 Runtime 提交 story_card_confirmed 事件。ARC-01, ARC-08。 |
| C-32 | 故事库查看与编辑 | 否 | 否 | 否 | 是 | 是 | 是 | 编辑保存由 Runtime 管理，编辑后冲突检测/重复检测由 Runtime 调度。ARC-01, ARC-04。 |
| C-33 | 来源追溯与只读问答回看 | 否 | 否 | 否 | 是 | 否 | 否 | 只读展示，不产生状态变更。 |
| C-34 | 模型调用字段契约 | 否 | 否 | 否 | 否 | 是 | 否 | 策略约束，不产生状态变更。ContextPack 构建由 Runtime 控制。ARC-05。 |
| C-35 | 脱敏失败记录 | 否 | 否 | 否 | 是 | 是 | 是 | 失败记录由 Runtime 通过 runtime_error_recorded 事件追加。ARC-01。 |

## 冲突解决验证

| 验证项 | 结果 |
| --- | --- |
| STATE_OWNER 是否收敛为 Runtime ONLY | 是。35 个业务组件的 STATE_OWNER 全部为"否"，只有 R-00 Runtime 为"是"。 |
| FLOW_OWNER 是否收敛为 Runtime ONLY | 是。35 个业务组件的 FLOW_OWNER 全部为"否"，只有 R-00 Runtime 为"是"。 |
| Agent 是否不再同时拥有 EXEC_OWNER 和 FLOW_OWNER | 是。C-07、C-11、C-14、C-20、C-21、C-30 保留 EXEC_OWNER=是，但 FLOW_OWNER=否。 |
| Tool 是否不再拥有 STATE_OWNER | 是。所有 TOOL_OWNER=是的组件的 STATE_OWNER=否。 |
| Memory 是否不再参与 FLOW_OWNER | 是。所有 MEMORY_OWNER=是的组件的 FLOW_OWNER=否。 |
| LLM 输出是否必须经 Runtime | 是。所有 EXEC_OWNER=是的组件的 RUNTIME_MEDIATED=是。 |
