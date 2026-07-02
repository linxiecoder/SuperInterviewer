---
title: P1/P2 修复实现方案
status: ready-for-execution
created: 2026-07-02
source_audit: claude_audit/first_audit_report.md
scope: 只修复审计发现的 P1 和 P2 项，不新增产品功能、不改变架构决策、不改变 Epic 语义
---

# P1/P2 修复实现方案

## 0. 修复原则

1. **只读审计的延伸**：本方案只修复审计报告中的 P1（条件项）和 P2（改进项），不新增产品范围、不改变已锁定的架构决策。
2. **权威来源链**：`final-architecture-v1.md` > `control-resolution-plan.md` > `system-design-v1.md` > `control_matrix.md`（原始版本）。修复方向以权威来源为准。
3. **最小变更**：每个修复只动必须动的文件，列出精确变更范围。

---

## 修复 P1-01：control_matrix.md 同步更新为最终控制权归属

### 问题回顾

`control_matrix.md` 仍保留冲突状态。`control-resolution-plan.md:166-171` 的 Final Stability Statement 明确回答"当前系统是否可以进入 architecture design step？NO"，原因是"当前 `control_matrix.md` 仍存在 5 类 HIGH 控制权冲突"。

但 `final-architecture-v1.md:248-261` 的 FA-INV-01~10 已锁定正确归属，`architecture_gate_report.md:12` 给出 PASS。这说明架构设计步骤实际上是基于 `final-architecture-v1.md` 通过的，`control_matrix.md` 只是没有被回写。

### 变更文件清单

| 文件 | 变更类型 | 变更内容 |
|------|----------|----------|
| `architecture/control_matrix.md` | **重写** | 应用 `control-resolution-plan.md` 第 45-62 行重分配表，生成解决后版本 |
| `architecture/control-resolution-plan.md` | **更新第 163-171 行** | Final Stability Statement 从 NO 改为 YES |

### 变更 1：重写 `control_matrix.md`

#### 重写规则（从 `control-resolution-plan.md` 第 26-42 行和第 74-86 行 ARC-01~09 机械推导）

**控制权列重定义：**

原矩阵有 5 列控制权：`STATE_OWNER`、`FLOW_OWNER`、`EXEC_OWNER`、`TOOL_OWNER`、`MEMORY_OWNER`。

重写后的矩阵保留相同 5 列，但按以下规则重新赋值：

| 控制权列 | 重写规则 | 权威来源 |
|----------|----------|----------|
| `STATE_OWNER` | 全部组件改为 **否**，只保留 Runtime 拥有。矩阵增加一行 `R-00 Runtime` 标记为 **是**。 | ARC-01, INV-01, FA-INV-02 |
| `FLOW_OWNER` | 全部组件改为 **否**，只保留 Runtime 拥有。矩阵增加一行 `R-00 Runtime` 标记为 **是**。 | ARC-02, INV-02, FA-INV-03 |
| `EXEC_OWNER` | 保持不变——只有调用 LLM 的组件（C-07、C-11、C-12、C-14、C-20、C-21、C-30）保持 **是**。 | INV-03, FA-INV-04 |
| `TOOL_OWNER` | 保持不变——组件原有的 CLI/文件访问能力不变，但判定依据列说明"工具访问由 Tool Router 统一管控，组件不直接写状态"。 | ARC-04, INV-04, FA-INV-05 |
| `MEMORY_OWNER` | 保持不变——组件原有的记忆/持久化读取能力不变，但判定依据列说明"Memory 只提供 read model，不返回流程动作"。 | ARC-05, INV-05, FA-INV-06 |

**新增 `RUNTIME_MEDIATED` 标注列：**

为了表达"组件的业务动作（如写入点评、追加冲突标记）都必须由 Runtime 中介提交"这一事实，增加一列 `RUNTIME_MEDIATED（运行时中介）`。对于 components.md 中 `state change=是` 的组件，此列标记为 **是**，表示该组件的状态变更必须经 Runtime 提交管线。

#### 完整重写后矩阵

```markdown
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
```

#### 验收检查清单

- [ ] 新矩阵中 STATE_OWNER=是 只出现在 R-00 Runtime
- [ ] 新矩阵中 FLOW_OWNER=是 只出现在 R-00 Runtime
- [ ] 新矩阵中无组件同时 EXEC_OWNER=是 且 FLOW_OWNER=是
- [ ] 判定依据列引用 ARC-xx 和 FA-INV-xx 编号
- [ ] 组件列表与 `components.md` 的 C-01~C-35 完全一致

### 变更 2：更新 `control-resolution-plan.md` 第 163-171 行

将 Final Stability Statement 改为：

```markdown
## 8. Final Stability Statement（最终稳定性声明）

| Question（问题） | Answer（答案） |
| --- | --- |
| 当前系统是否可以进入 architecture design step（架构设计步骤）？ | YES |
| 原因 | `control_matrix.md` 已于 2026-07-02 应用本方案 ARC-01 至 ARC-09 完成重分配。5 类 HIGH 控制权冲突已在矩阵层解决。 |
| 验证 | 控制矩阵满足：Runtime ONLY owns STATE；Runtime ONLY owns FLOW；Agent Layer owns EXECUTION only；Tool Router owns TOOL ACCESS only；Memory Layer owns MEMORY only；LLM output always passes RuntimeValidationGate。 |
| 后续 | 实现阶段以 `final-architecture-v1.md` FA-INV-01~10 为最高约束。 |
```

---

## 修复 P1-02：补齐 CliViewModel 完整 JSON Schema

### 问题回顾

`contraction.md:207-224` 明确标注"源文档未提供完整 JSON 示例"。`mvp_execution_design.md` 为其他 6 个核心 schema 提供了完整 JSON 示例，但 CliViewModel 缺失。这导致 E-00 Contract Bootstrap 的 schema 覆盖不完整，E-07 CLI Interface Layer 的验收无机器可校验边界。

### 变更文件清单

| 文件 | 变更类型 | 变更内容 |
|------|----------|----------|
| `architecture/mvp_execution_design.md` | **新增 section** | 在 2.6 ReviewResult 之后新增 2.7 CliViewModel schema |
| `epics_and_stories/contraction.md` | **更新 section 1.7** | 用完整 JSON 示例替换"源文档未提供完整 JSON 示例"标注 |
| `epics_and_stories/epics_v2-1.md` | **更新 E-00 验收标准** | 增加 `contracts/cli_view_model.schema.json` |

### CliViewModel JSON Schema 设计

#### 设计来源（全部从现有文档抽取，不新增展示功能）

| 字段 | 来源文档 | 来源位置 |
|------|----------|----------|
| `session_id` | `contraction.md:213` | CliViewModel 字段表 |
| `lifecycle_state` | `contraction.md:214` + `prd-rewritten-v2.1.md:53-58` | 三态枚举 |
| `blocking_issue` | `contraction.md:215` + `prd-rewritten-v2.1.md:59` | null 或 fact_conflict |
| `state_decision` | `contraction.md:216` + `mvp_execution_design.md:66-68` | Allowed / Blocked / ReadOnly |
| `allowed_actions` | `contraction.md:217` + `prd-rewritten-v2.1.md:194-201`（FR-8） | 状态感知菜单动作 |
| `current_question` | `contraction.md:218` + `mvp_execution_design.md:280` state.json | 题目 + 考点 + 出题理由 |
| `feedback_summary` | `contraction.md:219` + `prd-rewritten-v2.1.md:276-283`（FR-16/17） | 评分 + 证据 + 失分点 + 改进 |
| `next_actions` | `prd-rewritten-v2.1.md:203-213`（FR-9） | 四类动作 + 推荐理由 |
| `report_path` | `contraction.md:220` + `mvp_execution_design.md:298` | 报告路径 |
| `story_deposit_summary` | `contraction.md:221` + `mvp_execution_design.md:286-288` | 故事卡片路径/状态 |
| `message` | `contraction.md:222` | 错误或阻塞提示 |
| `source_refs` | `contraction.md:223` | 可追溯来源引用 |
| `privacy_summary` | `contraction.md:224` | 脱敏摘要 |

#### 完整 JSON 示例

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

#### 字段约束表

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

#### 禁止字段

CliViewModel 不得包含：`event_type`、`state_change`、`DomainEvent`、`hidden_chain_of_thought`、完整简历正文、完整回答正文、完整故事卡片正文。

### 变更点明细

**变更 mvp_execution_design.md：** 在 Section 2.6 ReviewResult 之后新增 Section 2.7，内容为上述 JSON 示例和字段约束表。

**变更 contraction.md Section 1.7：** 将"源文档未提供完整 JSON 示例"替换为上述完整 JSON 示例和字段约束表，保留已有字段表作为来源对照。

**变更 epics_v2-1.md E-00 验收标准：** 在 `contracts/review_result.schema.json` 之后增加：
```
- `contracts/cli_view_model.schema.json` 覆盖 `CliViewModel`，必须包含状态感知 `allowed_actions` 枚举和禁止字段声明。
```

---

## 修复 P2-01：system-design-v1.md 残余歧义标注

### 问题回顾

`architecture_gate_report.md:51` 将 system-design-v1.md 的残余歧义标为 Medium 风险，要求"实现时必须以 final-architecture-v1.md 覆盖解释"。但 system-design-v1.md 本身没有被标注，实现者可能直接读取 system-design-v1.md 而不看 gate report。

### 变更文件清单

| 文件 | 变更类型 | 变更内容 |
|------|----------|----------|
| `system-design-v1.md` | **新增 frontmatter 字段 + 顶部警告** | 增加 `superseded_by` 指向 final-architecture-v1.md |

### 变更内容

在 `system-design-v1.md` 的 frontmatter（第 1-10 行）中新增：

```yaml
superseded_by: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md
superseded_note: 本文档的控制权归属和 Agent/Tool/Memory 边界表述已被 final-architecture-v1.md 覆盖。实现时以 final-architecture-v1.md 为准。
```

在 Section 0（架构结论，第 14 行）之前新增：

```markdown
> **⚠ 实现优先级声明：** 本文档中关于 Agent、Tool、Memory 的控制权边界表述已被 `final-architecture-v1.md` 覆盖。当本文描述与 `final-architecture-v1.md` 不一致时，以 `final-architecture-v1.md` FA-INV-01~10 为准。详见 `architecture_gate_report.md` Section C 风险矩阵。
```

---

## 修复 P2-02：execution_graph.md Story 候选粒度标注

### 问题回顾

`execution_graph.md:200-215` 的 10 个 Story 候选是层级维度的，粒度偏粗。

### 变更文件清单

| 文件 | 变更类型 | 变更内容 |
|------|----------|----------|
| `epics_and_stories/execution_graph.md` | **新增 section** | 在 STORY EXECUTION ORDER 末尾增加粒度说明 |

### 变更内容

在 `execution_graph.md` 的 `Readiness Verdict` 之后新增：

```markdown
## STORY GRANULARITY NOTE

上述 Story 候选列表（Story 1-10）是 **层级维度候选**，不是最终实现粒度。

后续拆分 Story 时建议按以下原则细化：

- Story 1 (L0 Contract Bootstrap) 建议拆为每个核心 schema 一个 Story：DomainEvent schema、SessionState schema、AgentDraft schema、ToolRequest/ToolResult schema、SkillContract schema、ReviewResult schema、CliViewModel schema、共享枚举与 fixtures。
- Story 2 (L1 Runtime Bootstrap) 建议拆为 StateGuard、CommandRouter、RuntimeValidationGate、commit_domain_event 各一个 Story。
- Story 3 (L2 EventStore) 建议拆为 append、replay、rebuild 各一个 Story。
- Story 6 (L4 Agent) 建议按 Agent 类型拆分：PlannerAgent、WriterAgent、EvaluatorAgent、ConflictAgent、ReviewerAgent 各一个 Story，ReportAgent 和 StoryAgent 排在基线跑通之后。
- 总 Story 数量预估：25-35 个。

最终粒度由 Story 拆分阶段决定。本节只标注候选列表的粒度意图，不改变 EPIC 或 Contract 定义。
```

---

## 修复 P2-03：Skill 内容定义缺失标注

### 问题回顾

7 个内置 Skill 的 prompt template 和具体 payload schema 内容没有在任何文档中定义。E-03 Agent Execution Layer 的 Story 执行需要这些内容。

### 变更文件清单

| 文件 | 变更类型 | 变更内容 |
|------|----------|----------|
| `epics_and_stories/epics_v2-1.md` | **新增 section** | 在 VALIDATION NOTES 之前新增 SKILL CONTENT READINESS |

### 变更内容

在 `epics_v2-1.md` 的 `VALIDATION NOTES` 之前新增：

```markdown
## SKILL CONTENT READINESS

### 状态

E-06 Skill System 的 SkillContract 结构框架已在 `contraction.md` Section 4 和 `mvp_execution_design.md` Section 4 定义。但 7 个内置 Skill 的具体 prompt template 和 payload schema **内容**尚未在任何文档中定义。

### 影响

| Story 范围 | 是否被阻塞 | 原因 |
|------------|------------|------|
| E-00 Contract Bootstrap | 否 | 只需 SkillContract 结构框架，不需具体 Skill 内容 |
| E-01 Runtime Core Loop | 否 | 使用 fake Agent harness |
| E-02 Event Sourcing | 否 | 不涉及 Skill 内容 |
| E-06 Skill System 框架 | 否 | 只需 SkillLoader 和 SkillContract 加载/校验能力 |
| E-03 Agent Execution（fake/stub） | 否 | fake harness 返回固定结构 |
| E-03 Agent Execution（real model） | **是** | 真实模型调用需要 prompt template 和 output payload schema |

### 补齐时机

在 E-03 的 Story 从 fake harness 切换到真实模型调用之前，必须完成以下 4 个 Skill 的内容定义：

1. `coverage_plan_v1`：PlannerAgent 考点覆盖计划的 prompt + output payload
2. `question_generation_v1`：WriterAgent 问题生成的 prompt + output payload
3. `backend_feedback_v1`：EvaluatorAgent 后端工程点评的 prompt + output payload
4. `review_contract_v1`：ReviewerAgent 审查规则的 prompt + policy checks payload

剩余 3 个 Skill（`fact_conflict_v1`、`report_generation_v1`、`story_card_v1`）可在对应 Agent Story 之前补齐。

### 建议

Skill 内容定义建议作为独立 Story 拆分，排在 E-06 SkillLoader 框架之后、E-03 真实 Agent 接入之前。每个 Skill 一个 Story，包含 prompt template 编写、output payload schema 定义和示例 fixture。
```

---

## 执行优先级和依赖关系

| 修复项 | 优先级 | 阻塞关系 | 建议执行时机 |
|--------|--------|----------|--------------|
| P1-01 control_matrix.md 重写 | **最高** | 阻塞 Story 拆分声明的合规性 | 立即执行 |
| P1-02 CliViewModel schema | **高** | 不阻塞 E-00~E-06 的 Story 执行，但阻塞 E-07 | 在 E-00 Story 拆分前完成 |
| P2-01 system-design-v1.md 标注 | 中 | 不阻塞任何 Story | 在第一批 Story 开始前完成 |
| P2-02 execution_graph 粒度标注 | 中 | 不阻塞任何 Story | 在 Story 拆分开始前完成 |
| P2-03 Skill 内容缺失标注 | 中 | 不阻塞 fake harness Story，阻塞 real Agent Story | 在 E-03 real Agent Story 之前完成 |

---

## 修复后的审计结论变化

| Gate | 修复前 | 修复后（预期） |
|------|--------|----------------|
| Story 拆分 Gate | CONDITIONAL_GO | **GO** |
| Story 执行 Gate | CONDITIONAL_GO（第一批可执行） | **GO**（全部可执行，Skill 内容按需补齐） |
| 最高严重级别 | P1 | **P2**（仅剩改进项） |
