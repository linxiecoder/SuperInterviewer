--- SuperInterviewer v1 BMad 实现就绪审计报告

审计日期：2026-07-02
审计范围：14 份规划材料
审计模式：只读，不修改、不生成、不执行

---
# 一、最终结论

┌──────────┬────────────────┬──────────────────────────────────────────────────────────────────────────────────┐
│   Gate   │      结论      │                                       原因                                       │
├──────────┼────────────────┼──────────────────────────────────────────────────────────────────────────────────┤
│ Story    │                │ 材料体系完整且闭合，架构控制权已收敛，Epic                                       │
│ 拆分     │ CONDITIONAL_GO │ 目标/范围/依赖/验收标准稳定，可以开始拆 Story；但有 2 个 P1 条件项需在首批 Story │
│ Gate     │                │  拆分时作为约束吸收                                                              │
├──────────┼────────────────┼──────────────────────────────────────────────────────────────────────────────────┤
│ Story    │                │ 第一批 Story（L0 Contract Bootstrap + L1 Runtime                                 │
│ 执行     │ CONDITIONAL_GO │ Bootstrap）可以开始执行，因为它们不依赖下列 P1 条件项的解决；后续 Story          │
│ Gate     │                │ 执行需先补齐 P1 条件                                                             │
└──────────┴────────────────┴──────────────────────────────────────────────────────────────────────────────────┘

最高严重级别：P1

---
# 二、P0 阻断项

无。

未发现必须阻止 Story 拆分或第一批 Story 执行的结构性缺陷。以下是排除 P0 的关键证据：

1. PRD v2.1 的 FR-1 至 FR-29、NFR-1 至 NFR-8、SM-1 至 SM-7 均完整，且有清晰验收标准（prd-rewritten-v2.1.md:116-496）。
2. conflict_report.md 中识别的 5 类 HIGH 控制权冲突（conflict_report.md:11-19），已被 control-resolution-plan.md（第 45-63 行重分配表）和 final-architecture-v1.md（第 248-261 行最终不变量）明确吸收和解决。
3. architecture_gate_report.md:12 给出 PASS 结论，且无 BLOCKER。
4. execution_graph.md 的 DAG 未发现循环依赖（execution_graph.md:89-114 节点级依赖 + contraction.md:566 循环检查结果）。

---
# 三、P1 条件项

P1-01：control_matrix.md 未同步更新为最终控制权归属

问题： control_matrix.md 仍保留原始冲突状态（27 个组件标记为 STATE_OWNER，6 个组件标记为 Agent FLOW_OWNER 等），而 control-resolution-plan.md 要求"应用本方案后，控制矩阵必须满足：Runtime ONLY owns STATE；Runtime ONLY owns FLOW"。当前矩阵是冲突版本，不是解决后版本。

证据：
- control_matrix.md:3-39：C-02 至 C-35 中有 27 个组件的 STATE_OWNER=是，6 个组件同时 EXEC_OWNER=是且 FLOW_OWNER=是
- control-resolution-plan.md:166-171（Final Stability Statement）：明确表示"当前系统是否可以进入 architecture design step？NO"，进入条件是"应用本方案后，控制矩阵必须满足..."
- final-architecture-v1.md:248-261（最终不变量 FA-INV-01 至 FA-INV-10）已锁定正确的控制权归属，但 control_matrix.md 文件本身未被更新

可接受的限定继续条件：
- 拆分 Story 时，以 final-architecture-v1.md 的不变量（FA-INV-01 到 FA-INV-10）和 control-resolution-plan.md 的最终控制权模型（第 26-42 行）为权威约束
- 所有 Story 的验收标准必须引用 final-architecture 而非 control_matrix 原始版本
- 第一批 Story 执行不受影响（L0 Contract Bootstrap 和 L1 Runtime Bootstrap 直接实现最终不变量）

建议修复方式： 将 control_matrix.md 更新为应用 control-resolution-plan.md 第 45-63 行重分配表后的版本，所有 STATE_OWNER 和 FLOW_OWNER 收敛为 Runtime ONLY，同时更新 control-resolution-plan.md 第 166-171 行的 Final Stability Statement 为 YES。

P1-02：CliViewModel 契约缺少完整 JSON Schema 定义

问题： contraction.md:207-224 的 CliViewModel 小节明确说明"源文档未提供完整 JSON 示例，因此本节只抽取可确认的机器边界，不新增展示功能"。mvp_execution_design.md 定义了 DomainEvent、state.json、AgentDraft、ToolRequest、ToolResult、ReviewResult 的完整 JSON schema，但 CliViewModel 没有等价的完整 schema。

证据：
- contraction.md:207-224："源文档未提供完整 JSON 示例"
- mvp_execution_design.md:174-427：其他 6 个核心 schema 均有完整 JSON 示例和字段约束
- epics_v2-1.md:289（E-00 验收标准）列出了 6 个 contracts/*.schema.json，但不包含 CliViewModel 的独立 schema 文件
- execution_graph.md:85：L6.C2 依赖 L0 CliViewModel，但 L0 只列出 5 个 C 节点，CliViewModel 只在补充引用中提及

可接受的限定继续条件：
- E-07 CLI Interface Layer 的 Story 拆分必须在验收标准中注明 CliViewModel schema 需补齐
- L0 到 L5 的 Story 执行不受阻塞，因为 CliViewModel 只在 L6 CLI 层消费
- 第一批 Story（L0-L4）可以正常执行

建议修复方式： 在 E-00 Contract Bootstrap 的 Story 拆分中增加一个 CliViewModel schema 定义子任务，或在 E-07 Story 拆分前补齐。

---
# 四、P2 改进项

P2-01：system-design-v1.md 与 final-architecture-v1.md 存在表述差异但已有权威裁定

system-design-v1.md:162-163 的回答点评流程图中 Agent Task → Tool Router 有直接连线，architecture_gate_report.md:51 将此标注为 Medium 风险并要求"实现时必须以 final-architecture-v1.md 覆盖解释"。权威顺序已明确，但两份文档未做同步修改，对后续 Story 实现者可能产生混淆。

P2-02：execution_graph.md 的 Story 候选列表粒度偏粗

execution_graph.md:200-215 的 10 个 Story 候选是层级维度的（一个 Story 覆盖整个 L0 或 L2），对于实际拆分来说粒度可能过大。后续 Story 拆分时需要进一步细分。

P2-03：Skill 内容定义（prompt template、input/output schema 具体字段）尚未落地

system-design-v1.md:392-424 和 contraction.md:375-447 定义了 SkillContract 的结构框架，但 7 个内置 Skill 的具体 prompt template 和 payload schema 内容没有在任何文档中定义。这不阻塞 Story 拆分和 E-00/E-06 的框架实现，但 E-03 Agent Execution Layer 的 Story 执行需要这些内容。

---
# 五、Traceability Matrix 摘要

PRD 需求/目标: FR-1/FR-2 简历岗位输入
对应 Epic: E-05, E-07 (M-02)
对应 Contract: RawCommand, ContextPack, DomainEvent(resume_registered/job_registered)
对应 Execution Graph 节点: L6.C1, L2.M2
验收证据: epics_v2-1.md:254-255
状态: OK
────────────────────────────────────────
PRD 需求/目标: FR-3/FR-4/FR-5 会话创建+考点+首题
对应 Epic: E-01, E-03, E-05, E-06, E-07 (M-10)
对应 Contract: SessionCommand, AgentTask, AgentDraft(coverage_plan/question),
  DomainEvent(session_created/coverage_plan_generated/question_created)
对应 Execution Graph 节点: L1.R1-R4, L2.E1, L4.A1-A2, L6.C3
验收证据: epics_v2-1.md:262
状态: OK
────────────────────────────────────────
PRD 需求/目标: FR-6/FR-7/FR-9 单题推进+回答+下一步
对应 Epic: E-01, E-02, E-03, E-05, E-06, E-07 (M-11)
对应 Contract: DomainEvent(answer_submitted/feedback_generated/next_actions_generated),
  AgentDraft(feedback/next_actions)
对应 Execution Graph 节点: L4.A3, L2.E1, L1.R3-R4
验收证据: epics_v2-1.md:263-264
状态: OK
────────────────────────────────────────
PRD 需求/目标: FR-8 状态感知菜单
对应 Epic: E-07 (M-01)
对应 Contract: CliViewModel, SessionState
对应 Execution Graph 节点: L6.C2
验收证据: epics_v2-1.md:206-210
状态: OK
────────────────────────────────────────
PRD 需求/目标: FR-10/FR-11 追问/重答
对应 Epic: E-01, E-03
对应 Contract: AgentDraft(question), DomainEvent(question_created/answer_submitted)
对应 Execution Graph 节点: L4.A2, L1.R4
验收证据: contraction.md:451-468 事件矩阵覆盖
状态: OK
────────────────────────────────────────
PRD 需求/目标: FR-12 面试官人设
对应 Epic: E-01, E-07
对应 Contract: SessionCommand, DomainEvent(session_created).persona_id
对应 Execution Graph 节点: L1.R2, L6.C1
验收证据: contraction.md:455 session_created payload 含 persona_id
状态: OK
────────────────────────────────────────
PRD 需求/目标: FR-13/FR-14/FR-15 考点展示/进展/建议
对应 Epic: E-01, E-03, E-05
对应 Contract: SessionState.coverage[], AgentDraft(next_actions)
对应 Execution Graph 节点: L2.M2, L4.A1
验收证据: contraction.md:76-97 SessionState schema
状态: OK
────────────────────────────────────────
PRD 需求/目标: FR-16/FR-17/FR-18/FR-19 评分/证据化点评/参考回答/刷新考点
对应 Epic: E-01, E-03, E-06 (M-11)
对应 Contract: AgentDraft(feedback), SkillContract(backend_feedback_v1)
对应 Execution Graph 节点: L4.A3, L3.S2
验收证据: mvp_execution_design.md:108-116 Agent 输出边界
状态: OK
────────────────────────────────────────
PRD 需求/目标: FR-20/FR-21 事实冲突检测与处理
对应 Epic: E-01, E-03, E-05 (M-12)
对应 Contract: AgentDraft(conflict), DomainEvent(conflict_detected/conflict_resolved), blocking_issue=fact_conflict
对应 Execution Graph 节点: L4.A4, L1.R1, L1.R4
验收证据: contraction.md:460-461, contraction.md:483-496
状态: OK
────────────────────────────────────────
PRD 需求/目标: FR-22/FR-23/FR-24 持久化/历史列表/继续
对应 Epic: E-02 (M-03, M-05), E-07
对应 Contract: events.jsonl, state.json, SessionState
对应 Execution Graph 节点: L2.E1, L2.M1, L6.C3
验收证据: contraction.md:29-109
状态: OK
────────────────────────────────────────
PRD 需求/目标: FR-25 一次性报告
对应 Epic: E-01, E-02, E-03, E-06, E-07 (M-13)
对应 Contract: DomainEvent(report_generated), AgentDraft(report), report.generated_event_id 幂等
对应 Execution Graph 节点: L4(ReportAgent), L1.R4
验收证据: contraction.md:464, mvp_execution_design.md:477-481
状态: OK
────────────────────────────────────────
PRD 需求/目标: FR-26/FR-27/FR-28/FR-29 故事库全套
对应 Epic: E-01, E-02, E-03, E-05, E-06, E-07 (M-14)
对应 Contract: DomainEvent(story_candidate_added/story_card_upserted/story_card_confirmed), AgentDraft(story_card),
  unreviewed 默认标记
对应 Execution Graph 节点: L4(StoryAgent), L1.R4
验收证据: contraction.md:465-468
状态: OK
────────────────────────────────────────
PRD 需求/目标: NFR-1 隐私本地边界
对应 Epic: E-02, E-04, E-05
对应 Contract: PrivacyClass, PrivacyPolicy, 远程 MCP 默认禁用
对应 Execution Graph 节点: L5.T2, L0.C4
验收证据: contraction.md:430-436
状态: OK
────────────────────────────────────────
PRD 需求/目标: NFR-2 模型调用最小化
对应 Epic: E-05, E-06
对应 Contract: ContextPlan/ContextPack 按任务最小化
对应 Execution Graph 节点: L2.M2
验收证据: contraction.md:275-291
状态: OK
────────────────────────────────────────
PRD 需求/目标: NFR-3/NFR-4 禁止保存隐藏推理/脱敏
对应 Epic: E-00, E-03, E-04
对应 Contract: audit_summary 字段, no_hidden_chain_of_thought 检查
对应 Execution Graph 节点: L1.R3, L4.A5
验收证据: contraction.md:430-434
状态: OK
────────────────────────────────────────
PRD 需求/目标: NFR-5 可追溯性
对应 Epic: 全 Epic
对应 Contract: source_refs 全链路
对应 Execution Graph 节点: 全层
验收证据: contraction.md:437-447
状态: OK
────────────────────────────────────────
PRD 需求/目标: NFR-6/NFR-7/NFR-8 可靠性/可用性/事实安全
对应 Epic: E-01, E-02, E-03
对应 Contract: events.jsonl 重放一致性, unreviewed 默认标记, 状态感知菜单
对应 Execution Graph 节点: L2.E1, L4, L6.C2
验收证据: mvp_execution_design.md:526-532 测试门禁
状态: OK
────────────────────────────────────────
PRD 需求/目标: SM-1 至 SM-7 成功指标
对应 Epic: 全 Epic
对应 Contract: 验收映射到 MVP Must Have M-01 至 M-16
对应 Execution Graph 节点: 全层
验收证据: epics_v2-1.md:253-271 MVP Coverage Check
状态: OK

结论：未发现孤儿 PRD 需求、孤儿 Epic 或孤儿 Contract。所有 FR、NFR、SM 均可追踪到 Epic、Contract 和 Execution Graph 节点。

---
# 六、Story 拆分前必须补齐的最小清单

1. （P1-01 修复或吸收声明） 在 Story 拆分文件中明确写入：Story 验收标准以 final-architecture-v1.md FA-INV-01~10 为权威约束，control_matrix.md 原始版本不作为实现依据。建议同时补更新 control_matrix.md，但如果不更新，拆分声明中必须包含此权威裁定。
2. （P1-02 范围标注） 在 E-07 或 E-00 相关的 Story 拆分中，注明 CliViewModel 需要补齐完整 JSON schema 定义。

---
# 七、Story 执行前必须补齐的最小清单

1. （仅适用于 E-03 及之后的 Story） 7 个内置 Skill 的 prompt template 和具体 payload schema 内容需在 E-03 Agent Execution Layer 的 Story 开始执行前完成定义（至少完成第一批 Agent 需要的 coverage_plan_v1、question_generation_v1、backend_feedback_v1 和 review_contract_v1）。

▎ 注：E-00 Contract Bootstrap 和 E-01/E-02 Runtime/Event 核心的 Story 可以不等此项，因为它们使用 fake/stub Agent 输出。

---
# 八、建议下一步

可以开始拆 Story，并可执行第一批低风险 Story。

具体来说：

- 立即可拆：全部 8 个 Epic（E-00 至 E-07）均可开始 Story 拆分，因为目标、范围、依赖、验收标准和执行顺序都已稳定。
- 立即可执行：E-00 Contract Bootstrap（execution_graph.md Story 1）和 L1 Runtime Bootstrap 中的 StateGuard + CommandRouter（Story 2）不依赖任何 P1 条件项的解决，可以立即开始编码。
- 有条件可执行：E-02 EventStore（Story 3）、E-06 SkillLoader（Story 4）及并行的 L6 CLI shell（Story 9）同样可以开始，前提是拆分声明已吸收 P1-01 的权威裁定。