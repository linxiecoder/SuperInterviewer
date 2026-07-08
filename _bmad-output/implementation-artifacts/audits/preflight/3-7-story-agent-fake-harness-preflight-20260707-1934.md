# Story 3-7 开工预检报告（Preflight）

- Story：`3-7-story-agent-fake-harness`
- Verdict：**CONDITIONAL_GO**
- 预检时间：2026-07-07 19:34
- 预检性质：只读审计（除本报告外不修改任何文件）
- 目标 Story 文件：`_bmad-output/implementation-artifacts/stories/3-7-story-agent-fake-harness.md`

---

## 0. 结论速览

| 项 | 值 |
| --- | --- |
| Verdict | CONDITIONAL_GO |
| P0 阻断 | 无 |
| P1（本 Story，非阻断） | 2 项：`fake_provider.py` 陈旧引用（`IN_SCOPE_FOR_DEV`，沿用 3-1~3-4 范式）；`epics_v2-1.md:66` 行号错引（排序事实正确，不影响实现判断） |
| P2（执行计划约束） | 4 项：`fake_harness.py` 临时桩 `story_card` 内容形状陷阱；无独立 story_card content schema；`PHASE-ISSUE-024`/`025` 残余集成子项不归 3-7 关闭；`PHASE-ISSUE-001` done-registration 证据标准 |
| 前置 Story 状态 | 全部 done（硬依赖 `5-2`、`6-1`；排序依赖 `3-1`~`3-5`；平行 `3-6` 已 done） |
| 前置产物落盘 | 全部存在（逐项核对通过） |
| 控制边界 | 与 `FA-INV-01`~`FA-INV-10` 一致 |
| 是否为 `3-8-real-model-harness-integration` | 否（3-8 特殊规则不适用；3-7 明确不依赖 6-9） |
| Execution Advice | Verdict 非 GO：**不建议在将下列条件写入 3-7 执行计划前进入 bmad-dev-story 实现**；条件写入后允许进入 bmad-dev-story |

---

## 1. 目标 Story 元数据提取

来源：`_bmad-output/implementation-artifacts/stories/3-7-story-agent-fake-harness.md`（下文记作 `3-7-...`）

| 字段 | 值 | 证据 |
| --- | --- | --- |
| Status | `ready-for-dev` | `3-7-story-agent-fake-harness.md:3` |
| 所属 EPIC | E-03 Agent Execution Layer | `3-7-...:7` |
| Control Boundary | EXECUTION（执行） | `3-7-...:55` |
| Acceptance Criteria | AC 1~13 | `3-7-...:13-27` |
| Tasks | Task 1~5（含子任务） | `3-7-...:29-51` |
| 硬依赖 | `5-2-context-pack-builder`、`6-1-skill-loader-and-enforcement` | `3-7-...:90-91` |
| 排序依赖 | `3-1`、`3-2`、`3-3`、`3-4`、`3-5`（fake harness 基线） | `3-7-...:11,92` |
| 平行关系 | `3-6-report-agent-fake-harness`（互不阻塞，可并行） | `3-7-...:59,93` |
| 不依赖 | `6-9-skill-content-story-card-v1`（真实 Skill 内容） | `3-7-...:94,106-107` |
| 可修改/新增文件 | `superinterviewer/agents/story_agent.py`（新增） | `3-7-...:75` |
| 复用文件 | `harness.py`、`fake_provider.py`（声明复用） | `3-7-...:76,131` |
| 不得越界 | 不写可信故事视图/`story_library/cards/*.md`、不提交 `story_card_upserted`/`story_card_confirmed`、不做前置状态判定、不依赖 6-9 prompt、`unreviewed` 不可翻转、不 import `storage/tools/runtime` | `3-7-...:79-86` |
| fake/stub/real 策略 | 仅 fake provider（纯函数，无网络/磁盘副作用） | `3-7-...:96-102` |
| Dev Agent Record | 待实现时填写 | `3-7-...:152-168` |

### 关键 AC 摘要（用于边界核对）

- AC 2：`output_type="story_card"`、`agent_id="StoryAgent"` — `3-7-...:16`
- AC 3：绝不写可信故事视图，无副作用（不写文件/不调 `commit_domain_event`） — `3-7-...:17`
- AC 4：`content.unreviewed` 恒为 `true`，无任何分支可翻转为已核对 — `3-7-...:18`
- AC 5：返回值顶层与 `content` 递归扫描均不得含 `next_state`/`state_change`/`transition`/`commit_intent`/`event_type` — `3-7-...:19`
- AC 6：`content.source_session_id`、`content.source_question_ids[]` 必须非空 — `3-7-...:20`
- AC 7：`content.conflict_status` 必须标注"无冲突/已处理" — `3-7-...:21`
- AC 8：`content.merge_suggestion` 字段必须存在（`null` 或结构化对象） — `3-7-...:22`
- AC 9：`content` 必须含 `project_context`/`theme`/`primary_coverage_id`/`secondary_coverage_ids[]` — `3-7-...:23`
- AC 10：`content` 不得含"用于出题/评分"意图字段 — `3-7-...:24`
- AC 12：不得 import `storage/`、`tools/`、`runtime/` — `3-7-...:26`

---

## 2. Preconditions Checked（前置 Story 状态与产物证据）

> 规则：不允许只看 `sprint-status.yaml` 状态。逐项核对前置 Story 是否 done，并核对 Dev Agent Record / done-registration、File List 与实际产物是否存在。
> 结论：无 `BLOCKED_PREDECESSOR_STATUS`，无 `BLOCKED_PREDECESSOR_ARTIFACTS`。

| 前置 Story | 依赖类型 | sprint-status | story-index | done-registration 证据（台账） | 实际产物落盘核对 |
| --- | --- | --- | --- | --- | --- |
| `5-2-context-pack-builder` | 硬依赖 | done `sprint-status.yaml:73` | done `story-index.md:60` | done-registration `20260704-1805`，复审 `PASS`/`Done Eligibility=YES`（台账 `phase-issue-ledger.md:75`） | `superinterviewer/context/context_pack_builder.py` ✓（Glob 确认） |
| `6-1-skill-loader-and-enforcement` | 硬依赖 | done `sprint-status.yaml:77` | done `story-index.md:61` | done-registration `20260704-2008`，复审 `PASS`/`Done Eligibility=YES`（台账 `phase-issue-ledger.md:78`） | `superinterviewer/skills/loader.py` ✓、`superinterviewer/skills/enforcement.py` ✓（Glob 确认） |
| `3-1-planner-agent-fake-harness` | 排序依赖 | done `sprint-status.yaml:56` | done `story-index.md:49` | done-registration `20260705-0015`（台账 `phase-issue-ledger.md:80`） | `superinterviewer/agents/harness.py` ✓、`planner_agent.py` ✓、`tests/test_planner_agent_fake_harness.py` ✓ |
| `3-2-writer-agent-fake-harness` | 排序依赖 | done `sprint-status.yaml:57` | done `story-index.md:50` | done-registration `20260705-1345`（台账 `phase-issue-ledger.md:82`） | `writer_agent.py` ✓、`tests/test_writer_agent_fake_harness.py` ✓ |
| `3-3-evaluator-agent-fake-harness` | 排序依赖 | done `sprint-status.yaml:58` | done `story-index.md:51` | done-registration `20260705-1457`（台账 `phase-issue-ledger.md:85`） | `evaluator_agent.py` ✓、`tests/test_evaluator_agent_fake_harness.py` ✓ |
| `3-4-conflict-agent-fake-harness` | 排序依赖 | done `sprint-status.yaml:59` | done `story-index.md:52` | done-registration `20260705-1608`（台账 `phase-issue-ledger.md:88`） | `conflict_agent.py` ✓、`tests/test_conflict_agent_fake_harness.py` ✓ |
| `3-5-reviewer-agent-fake-harness` | 排序依赖 | done `sprint-status.yaml:60` | done `story-index.md:53` | done-registration `20260705-1857`（台账 `phase-issue-ledger.md:92`） | `reviewer.py` ✓、`tests/test_reviewer_agent_fake_harness.py` ✓ |
| `3-6-report-agent-fake-harness` | 平行（非阻塞） | done `sprint-status.yaml:61` | done `story-index.md:54` | done-registration `20260707-1921`（台账 `phase-issue-ledger.md:118`） | `report_agent.py` ✓、`tests/test_report_agent_fake_harness.py` ✓ |

附加产物核对（3-7 复用面）：

- `superinterviewer/agents/__init__.py` ✓（由 `PHASE-ISSUE-028` 在 Phase 2 Wave 收尾时新增，台账 `phase-issue-ledger.md:53`）
- `superinterviewer/agents/harness.py` ✓ — `AgentHarness` Protocol 定义于 `harness.py`（`run(task, context, skill) -> AgentDraft` 签名，`mvp_execution_design.md:87-88`），3-7 复用此抽象接口，不重新实现（AC 1，`3-7-...:15,31-32`）
- `superinterviewer/agents/fake_harness.py` ✓ — 但为 Story 1-5 临时桩（`fake_harness.py:21` 自述 "ponytail: temporary fake for Story 1-5 integration tests; replace when Story 3-1..3-5 lands"），**非 3-7 权威复用面**（见 §5 P2-1）
- `superinterviewer/agents/fake_provider.py` ✗ — **该文件从未落地**（Glob `superinterviewer/agents/*.py` 无此文件）。3-7 声明复用它（`3-7-...:76,131`），属陈旧引用（见 §5 P1-1）

### 3-8 特殊规则适用性

目标 Story 为 `3-7`，**不是** `3-8-real-model-harness-integration`。3-8 的额外前置（`6-3`/`6-4`/`6-5`/`6-6` 全部 done + `prompt_template.md`/`output_schema.json`/fixture/`contract.json` 存在）**不适用于 3-7**。3-7 明确声明不依赖 `6-9-skill-content-story-card-v1`（`3-7-...:94,106-107`），故 `6-3`~`6-6` 与 `6-9` 的 `ready-for-dev` 状态不构成 3-7 阻塞。

---

## 3. 控制边界核对（FA-INV-01 ~ FA-INV-10）

权威来源：`final-architecture-v1.md:247-260`。

| 不变量 | 内容 | 3-7 一致性 | 证据 |
| --- | --- | --- | --- |
| FA-INV-01 | Runtime 是唯一 CONTROL_PLANE | 一致：3-7 不提交事件、不做前置状态判定 | `3-7-...:83-84` |
| FA-INV-02 | Runtime 是唯一 STATE OWNER | 一致：3-7 不写 `state.json`、不设生命周期 | `3-7-...:57` |
| FA-INV-03 | Runtime 是唯一 FLOW OWNER | 一致：3-7 不决定流程 | `3-7-...:55` |
| FA-INV-04 | Agent Layer 只拥有 EXECUTION | 一致：3-7 只返回 `AgentDraft` | `3-7-...:55,64`；`final-architecture-v1.md:254` |
| FA-INV-05 | Tool Router 只拥有 TOOL ACCESS | n/a（3-7 不涉及工具） | — |
| FA-INV-06 | Memory Layer 只拥有 MEMORY | n/a（3-7 只读 `ContextPack`，不写 Memory） | — |
| FA-INV-07 | Policy 由 Runtime 强制，ReviewerAgent 只返回审查结果 | 一致：3-7 不做 policy 判定、不做前置拒绝判定 | `3-7-...:84` |
| FA-INV-08 | 框架输出必须先降级为 `AgentDraft`/`ToolResult`/`ReviewResult` | 一致：3-7 输出 `AgentDraft` | `3-7-...:64-65`；`final-architecture-v1.md:258` |
| FA-INV-09 | `events.jsonl` 是事实源，`state.json` 是可重建快照 | 一致：3-7 不写 events/state | `3-7-...:57,83` |
| FA-INV-10 | `blocking_issue=fact_conflict` 是正交阻塞标记 | 一致：3-7 假设 `ContextPack` 已在冲突处理前提下构建，AC 7 强制 `conflict_status` 标注已处理 | `3-7-...:84`；`final-architecture-v1.md:260` |

### StoryAgent 输出边界一致性

- `final-architecture-v1.md:114`：`StoryAgent` 输出 = 故事卡片草稿、合并建议；控制边界 "不写可信故事视图，默认 `unreviewed`"。
- `mvp_execution_design.md:115`：`StoryAgent` 允许输出 "未核对故事卡片草稿、合并建议"；禁止输出 "写可信故事视图"。
- 3-7 AC 3/4（`3-7-...:17-18`）与上述权威边界逐字一致。

### AgentDraft 禁止字段一致性

- `contraction.md:128-136` 与 `mvp_execution_design.md:118`：禁止 `next_state`/`state_change`/`transition`/`commit_intent`/`event_type`。
- 3-7 AC 5（`3-7-...:19`）与 Task 3.1（`3-7-...:43`）覆盖同一清单。一致。

### story_card 阻塞条件与事件契约一致性

- `contraction.md:532` + `control-resolution-plan.md:130`：`story_card` 阻塞条件 = "未标记 `unreviewed`、无来源会话和题号、事实冲突未处理"。
- 3-7 AC 4/6/7（`3-7-...:18,20-21`）从源头规避这三类阻塞。一致。
- `contraction.md:573`：`story_card_upserted` 事件 payload = `card_id`/`candidate_id`/`unreviewed=true`/`draft_id`/`review_id`；状态效果 "写入或合并故事卡片，自动内容默认 `unreviewed`"。3-7 AC 3/4（`3-7-...:17-18`）+ Dev Notes（`3-7-...:67`）明确这是 Runtime 提交事件后的效果，`StoryAgent` 只产出 draft 内容，不产出 `card_id`。一致。
- `contraction.md:574`：`story_card_confirmed` 只能由"用户确认 -> Runtime"触发。3-7 AC 3/4（`3-7-...:17-18`）+ Dev Notes（`3-7-...:68`）明确 `StoryAgent` 绝无权限触碰此路径。一致。

### FR-27/FR-28/FR-29 验收标准一致性

- `prd-rewritten-v2.1.md:404`（FR-27）：冲突解决前不允许生成故事卡片。3-7 AC 7（`3-7-...:21`）一致。
- `prd-rewritten-v2.1.md:411`（FR-28）：自动生成的故事卡片必须标记为 `unreviewed`。3-7 AC 4（`3-7-...:18`）一致。
- `prd-rewritten-v2.1.md:413`（FR-28）：新素材与已有卡片主题重合但内容更完整时合并更新。3-7 AC 8（`3-7-...:22`）一致。
- `prd-rewritten-v2.1.md:423`（FR-29）：故事卡片可绑定一个主考点并附带多个次要考点。3-7 AC 9（`3-7-...:23`）一致。
- `prd-rewritten-v2.1.md:111`：story card 不能用于主动出题或评分。3-7 AC 10（`3-7-...:24`）一致。

**结论：3-7 控制边界与 `FA-INV-01`~`FA-INV-10` 及所有权威契约一致，无越界。**

---

## 4. Ledger Findings（台账命中分析）

权威台账：`_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md`（下文记作 `台账`）。

### 4.1 归属 3-7 的台账 Issue

**无。** 台账中无任何 Issue 的 `归属 Story` 字段为 `3-7-story-agent-fake-harness`。

### 4.2 涉及 3-7 或跨 Story 门禁的 Issue

| Issue ID | 归属 | 状态 | 与 3-7 的关系 | 阻断判定 |
| --- | --- | --- | --- | --- |
| `PHASE-ISSUE-001` | `PROCESS-GATE-ALL` | `OPEN`（台账 `:26`） | 跨 Story done-registration 证据标准门禁 | **非阻断（仅 done 门禁）**：阻断规则为 "done-registration 没写明证据标准则阻断为 `BLOCKED_LEDGER_OPEN`"，仅约束 done 阶段，不约束 preflight/dev（台账 `:26`） |
| `PHASE-ISSUE-016` | `6-9-skill-content-story-card-v1` | `OPEN`（台账 `:41`） | `story_card_v1` Skill 内容占位 | **非阻断（范围外）**：阻断规则为 "`6-9` 未 done 时，不得把 **`3-7` 的真实模型切换**标为完成"。"真实模型切换" 属 `3-8-real-model-harness-integration` 范围，非 3-7 fake harness。3-7 Story 自述 "`6-9` 是否已完成不影响本 Story 的开发和验收"（`3-7-...:107`） |
| `PHASE-ISSUE-024` | `1-4-commit-domain-event` | `RESOLVED`（台账 `:49`） | EPIC 3 集成子项（commit+rebuild、唯一入口扫描等） | **非阻断（已 RESOLVED）**：1-5 real EventStore regression T4~T9 关闭子项 (a)-(f)。3-1~3-6 done-registration 均登记 "TRANSFERRED（范围内子项通过；剩余集成子项继续转入后续集成）"。3-7 同理：不碰 commit/runtime/storage，只产出 `AgentDraft`，不关闭残余集成子项 |
| `PHASE-ISSUE-025` | `2-1-event-store-append` | `RESOLVED`（台账 `:50`） | `source_refs` 非空策略 | **非阻断（已 RESOLVED）**：1-5 regression 关闭。3-7 AC 6（`3-7-...:20`）+ `contraction.md:553`（story_card 必须引用来源会话和题号）已强制 `source_refs` 非空，符合策略 |
| `PHASE-ISSUE-029` | `runtime/fake-harness-ui-polish-follow-up` | `OPEN`（台账 `:54`） | runtime/fake harness 机器 token 泄漏到 UI | **非阻断（范围外）**：台账 `:54` 阻断规则原文仅声明 "不阻塞 `3-6-report-agent-fake-harness`"、不回滚 `7-1`/`7-2`/`7-3` done；3-7 同属 EPIC 3 fake harness，UI token 泄漏问题不归 3-7、不阻塞 3-7 |

### 4.3 命中规则应用

- 命中 P0：无 → 不触发 NO_GO。
- 命中当前 Story 的 P1（台账归属 3-7 的 P1）：无 → 不触发 "通常 NO_GO"。
- 命中当前 Story 的 P2（台账归属 3-7 的 OPEN P2）：无（`024`/`025` 已 RESOLVED，`001` 为 PROCESS-GATE-ALL，`016`/`029` 范围外）→ 严格意义上不触发 P2 CONDITIONAL_GO。
- 命中 ProductDecision：无。

> 台账层面 3-7 无 OPEN 阻断项。下述 §5 的 P1/P2 为**非台账来源的引用与产物核对发现**，按预检规则 "核对 Story 引用是否足以支撑执行；发现缺行号或模糊引用，按 P1 记录，但只有它会影响实现判断时才阻塞" 评估。

---

## 5. In Scope Issues（本 Story 范围内、须在开发中处理）

### P1-1：`fake_provider.py` 陈旧引用（非阻断，`IN_SCOPE_FOR_DEV`）

- **发现**：3-7 Story 声明 "复用 `superinterviewer/agents/harness.py`、`superinterviewer/agents/fake_provider.py`（3-1~3-6 已落地）"（`3-7-...:76`），并在项目结构图列出 `fake_provider.py`（`3-7-...:131`）。
- **事实**：`fake_provider.py` **从未落地**。Glob `superinterviewer/agents/*.py` 结果无此文件。3-1 将其标为 "（新增，可选）"；3-2、3-3、3-4 均明确决定**不创建**该文件，改为在各 Agent 文件内直接实现固定 fake 输出（3-6 预检 §5 P1-1 已核实同一结论）。
- **实际可复用面**：`superinterviewer/agents/harness.py`（`AgentHarness` Protocol）✓ 存在；共享 fake 模式判定工具从未被抽出。
- **是否影响实现判断**：**否**。3-1~3-4 的 Dev Agent Record 已固化 "不新增 `fake_provider.py`，在 Agent 文件内实现" 范式，3-6 已沿用，3-7 沿用即可。
- **分级与处置**：P1，`IN_SCOPE_FOR_DEV`，沿用 3-3/3-4/3-6 范式。**非阻断**。
- **证据**：`3-7-...:76,131`；Glob `superinterviewer/agents/*.py`（无 `fake_provider.py`）；3-6 预检 `_bmad-output/implementation-artifacts/audits/preflight/3-6-report-agent-fake-harness-preflight-20260707-1758.md:160-167`。

### P1-2：`epics_v2-1.md:66` 行号错引（非阻断）

- **发现**：3-7 Story 正文（`3-7-...:11`）与 References（`3-7-...:145`）将原文 "Source EPIC 还包含 `ReportAgent` 和 `StoryAgent`。它们复用 L4 的同一执行壳与审查路径，不改变本图的基础层级；对应 Story 应排在 L4 基线跑通之后" 归因到 `epics_v2-1.md` 第 66 行。
- **事实**：`epics_v2-1.md:66` 实际内容为 `  - `events.jsonl``（EPIC 2 Interfaces touched 列表项），**并非**该排序原文。该排序原文实际位于 `execution_graph.md:66`（"Source EPIC 还包含 `ReportAgent` 和 `StoryAgent`...对应 Story 应排在 L4 基线跑通之后"）。
- **是否影响实现判断**：**否**。3-7 的排序事实（排在 3-1~3-5 之后）本身正确且无歧义；正确来源 `execution_graph.md:66` 已在 3-7 References 中独立且正确引用（`3-7-...:146` "execution_graph.md#L4 Agent Execution Layer 节点表, 54-66行（第 66 行排序说明）"）；排序依赖在 Dev Notes（`3-7-...:92`）与 §0（`3-7-...:11`）亦有不带错引的重述。开发者不会因该错引对实现判断产生偏差。
- **分级与处置**：P1，`IN_SCOPE_FOR_DEV`（建议 dev/review 时把 `epics_v2-1.md:66` 更正为 `execution_graph.md:66`）。**非阻断**。
- **证据**：`3-7-...:11,145`；`epics_v2-1.md:66`；`execution_graph.md:66`。

### P2-1：`fake_harness.py` 临时桩 `story_card` 内容形状陷阱（非阻断）

- **发现**：`superinterviewer/agents/fake_harness.py:111-112` 的 `story_card` 分支返回 `{"story_card": "fake_story_card"}`。该形状与 3-7 AC 6/7/8/9 要求**严重不符**（缺 `source_session_id`/`source_question_ids[]`/`unreviewed`/`conflict_status`/`merge_suggestion`/`project_context`/`theme`/`primary_coverage_id`/`secondary_coverage_ids[]`，且无 `source_refs`）。
- **性质**：`fake_harness.py` 为 Story 1-5 临时桩（`fake_harness.py:21` 自述），**非 3-7 权威来源**。3-7 须新建 `story_agent.py`，按 AC 6/7/8/9 + FR-28/29（`prd-rewritten-v2.1.md:406-427`）实现故事卡片骨架，**不得复制**该桩内容形状。
- **分级与处置**：P2，`IN_SCOPE_FOR_DEV`。**非阻断**，但须写入执行计划作为实现约束。
- **证据**：`fake_harness.py:21,111-112`；`3-7-...:20-23`；`prd-rewritten-v2.1.md:406-427`。

### P2-2：无独立 story_card content schema（非阻断）

- **发现**：Glob `superinterviewer/contracts/*.json` 仅有 `agent_draft.schema.json`（顶层 AgentDraft 校验）等 schema，**无 `story_card` 内容子 schema**。`contraction.md:121` 规定 `content` "必须匹配 Skill output schema"，而 `story_card` 的 Skill output schema 属 `6-9` 范围（未 done）。
- **影响**：3-7 的 `content` 无独立 JSON schema 可校验，依赖 AC 6/7/8/9 + FR-28/29 作为事实 schema。此与 3-1~3-6 范式一致（各 Agent 内容形状由 AC 定义，无独立内容 schema）。
- **分级与处置**：P2，`IN_SCOPE_FOR_DEV`。**非阻断**。
- **证据**：Glob `superinterviewer/contracts/*.json`；`contraction.md:121`；`3-7-...:20-23`。

### P2-3：`PHASE-ISSUE-024`/`025` 残余集成子项不归 3-7 关闭（非阻断）

- **发现**：`PHASE-ISSUE-024`（台账 `:49`）/`025`（台账 `:50`）状态为 `RESOLVED`，但其 "剩余集成子项" 在 3-1~3-6 done-registration 中均登记为 "继续转入后续集成"。3-7 同属 EPIC 3 fake harness，不触碰 commit/runtime/storage，**不负责关闭**这些集成子项。
- **分级与处置**：P2，`DEFERRED_NON_BLOCKING`。**非阻断**，但须在执行计划声明 3-7 不关闭残余集成子项，避免误登记。
- **证据**：台账 `phase-issue-ledger.md:49,50`；`3-7-...:77,86`（不 import storage/tools/runtime）。

### P2-4：`PHASE-ISSUE-001` done-registration 证据标准（非阻断，done 阶段约束）

- **发现**：`PHASE-ISSUE-001`（PROCESS-GATE-ALL，台账 `:26`）要求每个 Story done-registration 写明采用的复审证据标准。
- **分级与处置**：P2，`DEFERRED_NON_BLOCKING`（仅约束 done 阶段，不约束 preflight/dev）。
- **证据**：台账 `phase-issue-ledger.md:26`。

---

## 6. Out of Scope Issues（不在 3-7 范围内，不构成阻塞）

| Issue ID | 归属 | 不在范围的原因 | 证据 |
| --- | --- | --- | --- |
| `PHASE-ISSUE-016` | `6-9` | 仅阻塞 3-7 的 "真实模型切换"（=3-8 范围），不阻塞 3-7 fake harness | 台账 `:41`；`3-7-...:94,107` |
| `PHASE-ISSUE-029` | `runtime/fake-harness-ui-polish-follow-up` | UI token 泄漏修复 follow-up，不阻塞 EPIC 3 fake harness | 台账 `:54` |
| `PHASE-ISSUE-010`/`011`/`012`/`013` | `6-3`/`6-4`/`6-5`/`6-6` | 仅硬阻塞 `3-8`，与 3-7 fake harness 无关 | 台账 `:35-38`；`story-index.md:56` |
| `PHASE-ISSUE-015` | `6-8` | 仅阻塞 3-6 真实模型切换 | 台账 `:40` |
| `PHASE-ISSUE-014` | `6-7` | 仅阻塞 3-4 真实模型切换 | 台账 `:39` |

---

## 7. Required During Dev（必须写入 3-7 执行计划的开发约束）

> Verdict 为 CONDITIONAL_GO。下列条件**必须写入本 Story 执行计划**后方可进入 bmad-dev-story 实现。

1. **不创建/不依赖 `fake_provider.py`**（P1-1）：该文件从未落地（3-1~3-4 均未创建）。在 `superinterviewer/agents/story_agent.py` 内直接实现 `StoryAgentFakeHarness` 固定 fake 输出，沿用 3-1~3-4/3-6 范式。复用面仅 `superinterviewer/agents/harness.py`（`AgentHarness` Protocol）。
2. **更正 `epics_v2-1.md:66` 错引**（P1-2）：dev/review 时把正文（`3-7-...:11`）与 References（`3-7-...:145`）中的 `epics_v2-1.md` 第 66 行更正为 `execution_graph.md:66`；排序事实不变。
3. **不复制 `fake_harness.py` 桩的 story_card 内容形状**（P2-1）：`fake_harness.py:111-112` 是 Story 1-5 临时桩，形状不符合 AC 6/7/8/9。3-7 `content` 必须按 AC 6/7/8/9（`3-7-...:20-23`）+ FR-28/29（`prd-rewritten-v2.1.md:406-427`）实现：`source_session_id`/`source_question_ids[]`/`unreviewed=true`/`conflict_status="resolved_or_none"`/`merge_suggestion=null`/`project_context`/`theme`/`primary_coverage_id`/`secondary_coverage_ids[]`。
4. **`unreviewed` 不可翻转**（AC 4，本 Story 唯一无例外硬约束）：`content.unreviewed` 恒为 `true`/`"unreviewed"`，代码层面确保无任何分支可输出 `false`/已核对；该标记翻转只能由用户确认后 Runtime 提交 `story_card_confirmed` 完成。`mvp_execution_design.md:597`、`prd-rewritten-v2.1.md:411`。
5. **`source_refs` 非空合规**（AC 6 / `PHASE-ISSUE-025`）：`content.source_session_id`、`content.source_question_ids[]` 必须非空（从 `ContextPack` 读取真实来源会话 ID 和题号，不可得时用占位值并在 `warnings` 声明）；`contraction.md:553`（story_card 必须引用来源会话和题号）。
6. **冲突状态已处理前提**（AC 7）：`content.conflict_status` 固定为 `"resolved_or_none"`（无冲突/已处理），不得输出任何"冲突未处理"状态。`contraction.md:532`、`control-resolution-plan.md:130`、`prd-rewritten-v2.1.md:404`（FR-27）。
7. **禁止字段与无副作用**（AC 3/5/10/12）：递归扫描无 `next_state`/`state_change`/`transition`/`commit_intent`/`event_type`；不调用 `commit_domain_event`/`WorkspaceStore.append_event`/`upsert_story_card` 或任何写入接口；`content` 不得含"用于出题/评分"意图字段；不 import `storage/`/`tools/`/`runtime/`。`contraction.md:128-136`、`mvp_execution_design.md:118`、`prd-rewritten-v2.1.md:111`。
8. **不关闭 `PHASE-ISSUE-024`/`025` 残余集成子项**（P2-3）：3-7 只产出 `AgentDraft`，不触碰 commit/runtime/storage；done-registration 时按 3-1~3-6 范式登记 "TRANSFERRED（范围内子项通过；剩余集成子项继续转入后续集成）"。
9. **done-registration 证据标准**（P2-4 / `PHASE-ISSUE-001`）：done 阶段须引用复审报告 `PASS`/`Done Eligibility=YES`/`Allowed Status Transition=review -> done` 作为证据标准。
10. **6-9 不阻塞 3-7**（范围外声明）：`6-9-skill-content-story-card-v1` 的 `ready-for-dev` 状态不影响 3-7 开发与验收（`3-7-...:107`）；仅在 `skill.skill_id` 字段层面做接口兼容。不得把 3-7 的真实模型切换标为完成（属 `3-8` 范围，受 `PHASE-ISSUE-016` 约束）。
11. **测试覆盖**（AC 13）：标准库 `unittest`，构造固定 fixture `AgentTask` + fake `ContextPack` 驱动，覆盖 AC 2~12 断言（重点：`unreviewed` 恒 `true` 且无分支可翻转、来源会话/题号非空、冲突状态已处理、无禁用字段、无写入副作用、无出题/评分意图字段）；不引入新依赖（仅 `uuid`/`datetime`/`unittest`）。

---

## 8. Files Read（实际读取文件）

### 必读输入文件

1. `_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md`（全文）
2. `_bmad-output/implementation-artifacts/stories/story-index.md`（全文）
3. `_bmad-output/implementation-artifacts/stories/3-7-story-agent-fake-harness.md`（全文）
4. `_bmad-output/implementation-artifacts/sprint-status.yaml`（全文）
5. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md`（全文）
6. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md`（全文）
7. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md`（全文）
8. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md`（全文）
9. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md`（全文）
10. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_contract_binding.md`（全文）

### 权威引用核对（Story References 中带行号的外部引用）

11. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/prd-rewritten-v2.1.md`（`105-124`、`392-431`，FR-27/28/29 + story card 不用于出题/评分）
12. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/control-resolution-plan.md`（`118-135`，story_card 阻塞条件）

### 同型预检参考（格式与范式核对）

13. `_bmad-output/implementation-artifacts/audits/preflight/3-6-report-agent-fake-harness-preflight-20260707-1758.md`（全文）

### 实际产物核对（落盘验证）

14. `superinterviewer/agents/fake_harness.py`（全文，确认 `story_card` 桩分支与 1-5 临时桩自述）
15. Glob：`superinterviewer/agents/*.py`、`tests/test_*agent*.py`、`superinterviewer/{context,skills}/*.py`
16. `_bmad/bmm/config.yaml`（语言/输出路径配置）

---

## 9. Evidence（关键证据，file_path:line_number）

### 前置 Story 状态

- `5-2` done：`sprint-status.yaml:73`、`story-index.md:60`、台账 `phase-issue-ledger.md:75`
- `6-1` done：`sprint-status.yaml:77`、`story-index.md:61`、台账 `phase-issue-ledger.md:78`
- `3-1` done：`sprint-status.yaml:56`、`story-index.md:49`、台账 `phase-issue-ledger.md:80`
- `3-2` done：`sprint-status.yaml:57`、`story-index.md:50`、台账 `phase-issue-ledger.md:82`
- `3-3` done：`sprint-status.yaml:58`、`story-index.md:51`、台账 `phase-issue-ledger.md:85`
- `3-4` done：`sprint-status.yaml:59`、`story-index.md:52`、台账 `phase-issue-ledger.md:88`
- `3-5` done：`sprint-status.yaml:60`、`story-index.md:53`、台账 `phase-issue-ledger.md:92`
- `3-6` done（平行，非阻塞）：`sprint-status.yaml:61`、`story-index.md:54`、台账 `phase-issue-ledger.md:118`

### 前置产物落盘

- `superinterviewer/agents/harness.py`（`AgentHarness` Protocol，`mvp_execution_design.md:87-88`）
- `superinterviewer/agents/planner_agent.py`、`writer_agent.py`、`evaluator_agent.py`、`conflict_agent.py`、`reviewer.py`、`report_agent.py`、`__init__.py`（Glob 确认存在）
- `superinterviewer/context/context_pack_builder.py`、`memory_read_adapter.py`（Glob 确认存在）
- `superinterviewer/skills/loader.py`、`enforcement.py`、`reviewer_requirement.py`（Glob 确认存在）
- `tests/test_planner_agent_fake_harness.py`、`test_writer_agent_fake_harness.py`、`test_evaluator_agent_fake_harness.py`、`test_conflict_agent_fake_harness.py`、`test_reviewer_agent_fake_harness.py`、`test_report_agent_fake_harness.py`（Glob 确认存在）

### 控制边界

- FA-INV-01~10：`final-architecture-v1.md:247-260`
- StoryAgent 输出边界：`final-architecture-v1.md:114`、`mvp_execution_design.md:115`
- Agent 输出边界表：`mvp_execution_design.md:106-118`
- AgentDraft 禁止字段：`contraction.md:128-136`、`mvp_execution_design.md:118`
- story_card 阻塞条件：`contraction.md:532`、`control-resolution-plan.md:130`
- `story_card_upserted` 事件契约：`contraction.md:573`
- `story_card_confirmed` 事件契约：`contraction.md:574`
- story_card `source_refs` 策略：`contraction.md:553`
- 沉淀故事卡片子流程：`mvp_execution_design.md:592-598`
- `story_library/cards/*.md` Runtime only：`mvp_execution_design.md:629`
- FR-27/28/29：`prd-rewritten-v2.1.md:396-427`（`:404` FR-27、`:411`/`:413` FR-28、`:423` FR-29）
- story card 不用于出题/评分：`prd-rewritten-v2.1.md:111`
- AgentDraft schema 字段：`contraction.md:110-126`（`agent_id` enum `:118`、`output_type` enum `:120`）
- L4 + StoryAgent 排序：`execution_graph.md:66`（正确来源）、`epics_v2-1.md:72-100`（EPIC 3 边界 `:85`）、`epics_v2-1.md:572`（`story_card_v1` 不在 3-8 四个硬前置 Skill 之列）

### `fake_provider.py` 陈旧引用

- 3-7 声明复用：`3-7-story-agent-fake-harness.md:76,131`
- 实际无此文件：Glob `superinterviewer/agents/*.py`
- 3-6 预检同类结论：`3-6-report-agent-fake-harness-preflight-20260707-1758.md:160-167`

### `epics_v2-1.md:66` 错引

- 3-7 错引处：`3-7-story-agent-fake-harness.md:11,145`
- `epics_v2-1.md:66` 实际内容：`epics_v2-1.md:66`（`events.jsonl`）
- 正确来源：`execution_graph.md:66`

### `fake_harness.py` 临时桩

- 自述临时桩：`superinterviewer/agents/fake_harness.py:21`
- story_card 内容形状（不符合 AC 6/7/8/9）：`superinterviewer/agents/fake_harness.py:111-112`

### 台账

- `PHASE-ISSUE-001`：`phase-issue-ledger.md:26`
- `PHASE-ISSUE-016`：`phase-issue-ledger.md:41`
- `PHASE-ISSUE-024`：`phase-issue-ledger.md:49`
- `PHASE-ISSUE-025`：`phase-issue-ledger.md:50`
- `PHASE-ISSUE-029`：`phase-issue-ledger.md:54`

---

## 10. Verdict

**CONDITIONAL_GO**

### 判定理由

1. **前置条件全部满足**：硬依赖 `5-2`、`6-1`，排序依赖 `3-1`~`3-5` 全部 done，平行 `3-6` 亦 done；Dev Agent Record / done-registration 证据齐备，实际产物全部落盘（Glob 逐项确认）。无 `BLOCKED_PREDECESSOR_STATUS`，无 `BLOCKED_PREDECESSOR_ARTIFACTS`。
2. **控制边界一致**：3-7 的 EXECUTION 边界、StoryAgent 输出边界（不写可信故事视图、默认 `unreviewed`）、AgentDraft 禁止字段、story_card 阻塞条件、`story_card_upserted`/`story_card_confirmed` 事件契约、FR-27/28/29 验收标准与 `FA-INV-01`~`FA-INV-10` 及全部权威契约逐项一致。
3. **无台账阻断**：无 P0；无归属 3-7 的 OPEN P1/P2；`PHASE-ISSUE-024`/`025` 已 RESOLVED；`PHASE-ISSUE-001` 仅 done 门禁；`PHASE-ISSUE-016`（6-9）/`029` 明确范围外（仅约束 3-7 真实模型切换 = 3-8，或 UI polish follow-up）。
4. **存在非阻断 P1 + 多项 P2 执行计划约束**：`fake_provider.py` 陈旧引用（P1，`IN_SCOPE_FOR_DEV`，不影响实现判断）；`epics_v2-1.md:66` 行号错引（P1，排序事实正确、正确来源已另引，不影响实现判断）；`fake_harness.py` 桩 story_card 内容形状陷阱（P2）；无独立 story_card content schema（P2）；残余集成子项不归 3-7 关闭（P2）；done 证据标准（P2）。须写入执行计划。
5. **与前序一致**：3-3、3-4、3-6 面对同类 `fake_provider.py` 陈旧引用 + `fake_harness.py` 桩陷阱 + `PHASE-ISSUE-024`/`025`/`001` 时均判定 `CONDITIONAL_GO`。3-7 同型，判定一致。

---

## 11. Execution Advice

- Verdict 为 **CONDITIONAL_GO（非 GO）**。按预检规则 "若 Verdict 不是 GO，不得建议执行实现"，**不建议在未将 §7 Required During Dev 条件写入 3-7 执行计划前进入 bmad-dev-story 实现**。
- **允许的进入路径**：将 §7 第 1~11 条写入本 Story 执行计划（作为开发约束）后，允许进入 `bmad-dev-story`。其中第 1（不依赖 `fake_provider.py`）、第 3（不复制 `fake_harness.py` 桩形状）、第 4（`unreviewed` 不可翻转）、第 5（来源会话/题号非空）、第 7（禁止字段/无副作用/不 import 越界）为实现前必须确认的硬约束；第 8~10 为 done/范围声明约束。
- **不得**在条件未写入执行计划前开始编码；**不得**在 3-7 范围内关闭 `PHASE-ISSUE-024`/`025` 残余集成子项；**不得**将 3-7 的真实模型切换标为完成（属 `3-8` 范围，受 `PHASE-ISSUE-016` 约束）。
- 本次预检为只读审计，未修改任何代码、schema、fixture、Story 正文、`sprint-status.yaml`、`story-index.md` 或台账。
