# Story 3-6 Code Review（代码复审）

- Story：`3-6-report-agent-fake-harness`
- 复审时间：2026-07-07 19:04
- 复审性质：只读审计（除本报告外不修改任何文件）
- 目标 Story 文件：`_bmad-output/implementation-artifacts/stories/3-6-report-agent-fake-harness.md`
- Diff 源：未提交工作区改动（Story `baseline_commit=7f6744c` = 当前 HEAD；实现为未提交改动，含新增未跟踪文件 `superinterviewer/agents/report_agent.py`、`tests/test_report_agent_fake_harness.py`）
- 复审依据：Story AC/Tasks/Dev Notes/File List/Dev Agent Record、`story-index.md`、`sprint-status.yaml`、`phase-issue-ledger.md`、`final-architecture-v1.md`、`mvp_execution_design.md`、`contraction.md`、`control-resolution-plan.md`、`prd-rewritten-v2.1.md`、前置 Story 产物

---

## Verdict：PASS

## Done Eligibility：YES

## Done Blockers：无

---

## P0：必须阻塞 done 的问题

无。

## P1：必须修复后才能 done 的问题

无。

> 预检报告（`3-6-report-agent-fake-harness-preflight-20260707-1758.md` §5 P1-1）登记的 `fake_provider.py` 陈旧引用为 `IN_SCOPE_FOR_DEV` 非阻断项。本复审核实：实现已按前置范式正确处理（`report_agent.py` 不 import `fake_provider.py`，AST 测试 `tests/test_report_agent_fake_harness.py:239-256` 证实），该 P1 在实现层面已达"已处理且证据充分"。残留仅为 Story Dev Notes 文本陈旧（见 P2-1），降级为 P2。

## P2：可后续处理但需记录的问题

- **P2-1**：Story Dev Notes 仍引用从未落地的 `fake_provider.py`。
  - 证据：`3-6-report-agent-fake-harness.md:71`（"复用 `superinterviewer/agents/harness.py`、`superinterviewer/agents/fake_provider.py`（3-1~3-5 已落地）"）、`3-6-report-agent-fake-harness.md:125`（项目结构图列出 `fake_provider.py`）。Glob `superinterviewer/agents/*.py` 无此文件；3-1~3-4 均决定不创建（预检 §5 P1-1 证据）。实现 `report_agent.py:8-10` 仅 import `harness`/`context`/`contracts`，不依赖该文件。
- **P2-2**：`story-index.md` 状态快照滞后。
  - 证据：`story-index.md:54` 将 `3-6` 标为 `ready-for-dev`，overview `story-index.md:16` 记 `review=0`、`:13` 记 `ready-for-dev=11`；而 Story 正文 `3-6-report-agent-fake-harness.md:6` 与 `sprint-status.yaml:61` 均为 `review`，二者已一致。属生成索引投影滞后，不影响真实执行门禁（`sprint-status.yaml` 为权威状态源）。
- **P2-3**：无独立 `report` content JSON schema。
  - 证据：Glob `superinterviewer/contracts/*.json` 仅有顶层 `agent_draft.schema.json` 等，无 `report` 内容子 schema；`contraction.md:121` 规定 `content` 须匹配 Skill output schema，而 `report` 的 output schema 属 `6-8`（未 done）。3-6 以 AC 5 + FR-25（`prd-rewritten-v2.1.md:381`）作为事实 schema，与 3-1~3-4 范式一致。非 3-6 缺陷，为架构现状。
- **P2-4**：AC 7 "未提供足够信息判定" 边界场景与 `warnings` 字段声明未被测试显式断言。
  - 证据：`tests/test_report_agent_fake_harness.py:212-237` 仅覆盖"有 1 题点评但不足"场景并断言 `is_limited=True`，未构造"ContextPack 无任何 feedback 事实"边界，也未断言 `warnings` 含 `SAMPLE_LIMIT_WARNING`。实现已正确处理（`report_agent.py:237-243` 在 `is_limited=True` 时追加 `SAMPLE_LIMIT_WARNING`；无 feedback 事实时 `_evaluated_question_count` 返回 0 < 3 → `is_limited=True`）。行为正确，仅测试未显式覆盖。

## P2 Disposition：逐条列出每个 P2 的处理结论

- **P2-1 → `fix-during-status-registration`**：Story 自身文件文本刷新，status-registration 阶段可在登记 done 时一并清理（改 `3-6-...:71`、删除/修正 `:125`），无需代码改动。不影响后续 Story 开工或集成，不阻塞 done。
- **P2-2 → `fix-during-status-registration`**：`story-index.md` 仅表现为当前 Story 状态快照滞后，且 Story 正文状态与 `sprint-status.yaml` 已一致（均为 `review`）。按硬性规则必须分类为 `fix-during-status-registration`，不得分类为 `fix-before-next-story`。status-registration 阶段随 `review -> done` 一并刷新 `story-index.md` 与 overview 计数。不阻塞 done。
- **P2-3 → `defer`**：架构现状，与 3-1~3-4 一致；待 `6-8-skill-content-report-generation-v1` 落地 `output_schema` 时统一收口。不影响当前 Story 或后续 Story 开工/集成。
- **P2-4 → `defer`**：实现行为正确，仅测试断言非穷尽；非阻塞清洁度/质量项，可在后续测试加固轮补齐。不影响后续 Story 开工或集成。

> 所有 P2 已登记、已分类（4/4），无未分类 P2。当前无 P0/P1，测试证据完整，故允许 `Done Eligibility：YES`。

---

## Ledger Issue Review

权威台账：`_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md`。

### 归属 3-6 的台账 Issue

无（台账中无任何 Issue 的 `归属 Story` 为 `3-6-report-agent-fake-harness`；预检 §4.1 已确认）。3-6 未声称处理/关闭任何台账 Issue（Dev Agent Record `3-6-...:172` 明确"不关闭 `PHASE-ISSUE-024`/`025` 残余集成子项"），故无"声称处理但证据不足"的判定。

### 涉及 3-6 或跨 Story 门禁的 Issue

| Issue ID | 归属 | 状态 | 与 3-6 的关系 | 证据 | 处理结论 | 是否允许进入 done |
| --- | --- | --- | --- | --- | --- | --- |
| `PHASE-ISSUE-001` | `PROCESS-GATE-ALL` | `OPEN` | 跨 Story done-registration 证据标准门禁 | `phase-issue-ledger.md:26` | 本复审报告提供 `PASS` / `Done Eligibility=YES` / `Allowed Status Transition=review -> done` 作为 3-6 done 证据标准；Issue 保持 `OPEN`（PROCESS-GATE-ALL 跨 Story 属性，非本 Story 阻塞项） | 允许（证据标准已满足；Issue 本身保持 OPEN 不阻断） |
| `PHASE-ISSUE-015` | `6-8-skill-content-report-generation-v1` | `OPEN` | `report_generation_v1` Skill 内容占位 | `phase-issue-ledger.md:40` | `OUT_OF_SCOPE`：阻断规则为"`6-8` 未 done 时，不得把 **`3-6` 的真实模型切换**标为完成"。"真实模型切换" 属 `3-8` 范围，非 3-6 fake harness；3-6 自述不依赖 6-8（`3-6-...:87,100`） | 允许（范围外） |
| `PHASE-ISSUE-024` | `1-4-commit-domain-event` | `RESOLVED` | EPIC 3 集成子项 | `phase-issue-ledger.md:49` | `OUT_OF_SCOPE`：已 `RESOLVED`；3-6 不碰 commit/runtime/storage，不关闭残余集成子项（`3-6-...:172`） | 允许（已解决 + 范围外） |
| `PHASE-ISSUE-025` | `2-1-event-store-append` | `RESOLVED` | `source_refs` 非空策略 | `phase-issue-ledger.md:50` | `OUT_OF_SCOPE`：已 `RESOLVED`；3-6 AC 8 强制 `source_refs` 非空（`report_agent.py:42,55,66`），符合策略 | 允许（已解决 + 范围外） |
| `PHASE-ISSUE-029` | `runtime/fake-harness-ui-polish-follow-up` | `OPEN` | runtime/fake harness 机器 token 泄漏到 UI | `phase-issue-ledger.md:54` | `OUT_OF_SCOPE`：台账原文"不阻塞 `3-6-report-agent-fake-harness`" | 允许（范围外） |

### 是否允许状态进入 done

允许。无台账 OPEN 阻断项归属 3-6；`PHASE-ISSUE-001` 仅要求 done-registration 写明证据标准，本复审报告已满足；其余涉及项均 `OUT_OF_SCOPE` 或已 `RESOLVED`。

### 台账建议更新

- 无 3-6 归属 Issue 需要状态变更。
- done-registration 阶段应在台账 §4 追加一条 3-6 记录，引用本复审报告 `PASS` / `Done Eligibility=YES` / `Allowed Status Transition=review -> done` 作为 `PHASE-ISSUE-001` 证据标准；`PHASE-ISSUE-001` 保持 `OPEN`。
- `PHASE-ISSUE-024`/`025` 维持 `RESOLVED`，3-6 不登记关闭其残余集成子项（按 3-1~3-5 范式，剩余集成子项继续转入后续集成链路）。
- 台账当前 working-tree 修改（2 insertions）为 `PHASE-ISSUE-029` 注册（`phase-issue-ledger.md:54` 行 + §4 日志行），非 3-6 产物，3-6 File List 正确未列台账。

---

## AC Trace Matrix：每条 AC 对应代码、测试、证据

| AC | 代码证据 | 测试证据 | 结论 |
| --- | --- | --- | --- |
| AC 1 接口签名 | `report_agent.py:39`（`run(self, task, context, skill) -> AgentDraft`）；`harness.py:33-34`（`AgentHarness` Protocol 同签名） | `tests/test_report_agent_fake_harness.py:151`（`harness: AgentHarness = ReportAgentFakeHarness()`） | 满足 |
| AC 2 output_type/agent_id 固定 | `report_agent.py:62`（`agent_id="ReportAgent"`）、`:64`（`output_type="report"`） | `tests/test_report_agent_fake_harness.py:159-160` | 满足 |
| AC 3 绝不转为 completed | `report_agent.py:12-13`（`FORBIDDEN_FIELDS` + `FLOW_SEMANTIC_FIELDS` 含 `lifecycle_state`）、`:72`（调用 `_ensure_no_forbidden_fields`）、`:268-282`（递归键扫描实现，`:273` 拒绝 `lifecycle_state`/`report_generated`/`generated_event_id`/`report_id`） | `tests/test_report_agent_fake_harness.py:17`（`FORBIDDEN_FIELDS` 含 `lifecycle_state`）、`:85-97`（`assert_no_forbidden_keys` 递归）、`:209`（对 `first` 调用断言） | 满足 |
| AC 4 绝不自行提交事件 | `report_agent.py:1-10`（仅 import `harness`/`context`/`contracts`，无 `commit_domain_event`/`WorkspaceStore.append_event`/文件写入/网络） | `tests/test_report_agent_fake_harness.py:239-256`（AST 静态 import 边界测试，禁止 `storage`/`tools`/`runtime`） | 满足 |
| AC 5 report.md 草稿结构齐备 | `report_agent.py:44-56`（`content` 含 `summary`/`coverage_summary`/`weak_points`/`improvement_directions`/`next_session_suggestions`/`story_candidates`/`question_details`/`conflict_records`/`sample_limitations`） | `tests/test_report_agent_fake_harness.py:168-181`（逐字段 `assertIn`）、`:181`（`assertNotIn("report_summary", content)`，未复制旧桩形状） | 满足 |
| AC 6 前置状态校验不在 harness 内 | `report_agent.py` 全文无 `lifecycle_state`/`blocking_issue`/`pending_report` 判定逻辑（仅 `:189` 为输出 doc 文本）；Dev Notes `3-6-...:81` 记录假设边界 | 代码审视 + `tests/test_report_agent_fake_harness.py:154`（harness 在含 `pending_report`/`blocking_issue=null` 的 context 上正常运行，不强制拒绝） | 满足（代码审视，"不得做"型 AC） |
| AC 7 样本不足标记真实反映输入 | `report_agent.py:43`（`_sample_limitations(_evaluated_question_count(context), len(coverage_ids))`）、`:124-139`（`evaluated_count < 3` 或 `coverage_count < 2` → `is_limited=True` + reasons） | `tests/test_report_agent_fake_harness.py:182`（充足→`is_limited=False`）、`:212-237`（不足→`is_limited=True`，两个 reasons 均断言） | 满足（主路径；"未提供足够信息"+`warnings` 子句见 P2-4） |
| AC 8 来源追溯齐备 | `report_agent.py:42,66`（顶层 `source_refs`）、`:55`（`content.source_refs`）、`:162`（`question_details[].source_refs`）、`:196-200`（`_source_refs` 非空保证，含占位回退） | `tests/test_report_agent_fake_harness.py:185-189`（顶层/content/每条 question_details `source_refs` 非空） | 满足 |
| AC 9 禁止隐藏思维链 | `report_agent.py:14`（`CHAIN_OF_THOUGHT_MARKERS`）、`:73`（调用 `_ensure_no_chain_of_thought_text`）、`:285-300`（递归 marker 扫描）、`:69`（`audit_summary` 声明 fake，无推理过程） | `tests/test_report_agent_fake_harness.py:18`、`:100-114`（`assert_no_chain_of_thought_text`）、`:210`（对 `first` 调用）、`:207-208`（`ReviewerAgentFakeHarness` 判定 `accepted`，含 hidden-chain policy 检查） | 满足 |
| AC 10 冲突记录体现已解决前提 | `report_agent.py:52`（`conflict_records` 字段）、`:180-193`（`_conflict_records` 统一 `status="resolved"`，不输出未解决冲突） | `tests/test_report_agent_fake_harness.py:190-192`（每条 `conflict.status == "resolved"`） | 满足 |
| AC 11 confidence 与 audit_summary | `report_agent.py:67`（`confidence="medium"`）、`:69`（`audit_summary="此为 ReportAgent fake harness 固定输出，未调用真实模型生成报告；不提交事件，不设置完成状态。"`） | `tests/test_report_agent_fake_harness.py:165`（`assertEqual("medium", ...)`） | 满足 |
| AC 12 无 storage/tools/runtime import | `report_agent.py:8-10`（仅 `superinterviewer.agents.harness`、`superinterviewer.context`、`superinterviewer.contracts.skill_contract_validate`） | `tests/test_report_agent_fake_harness.py:239-256`（AST 解析 `report_agent.py`，断言无 `superinterviewer.runtime`/`storage`/`tools` 直接 import） | 满足 |
| AC 13 单元测试覆盖 | `tests/test_report_agent_fake_harness.py:148-260`（3 个测试：FR-25 形状+reviewer accepted、样本不足、import 边界） | `python -m unittest tests.test_report_agent_fake_harness tests.test_agents_package_exports -v` → 4/4 OK | 满足 |

---

## Boundary Check：逐条核对控制边界

权威来源：`final-architecture-v1.md:247-260`（FA-INV-01~10）。

| 不变量 | 权威来源 | 3-6 实现/测试证据 | 结论 |
| --- | --- | --- | --- |
| FA-INV-01 Runtime 是唯一 CONTROL_PLANE | `final-architecture-v1.md:251` | `report_agent.py` 不提交事件、不做状态判定；`:12,273` 拒绝 `event_type` | 一致 |
| FA-INV-02 Runtime 是唯一 STATE OWNER | `final-architecture-v1.md:252` | 不设 `lifecycle_state`；`report_agent.py:13,273`（`FLOW_SEMANTIC_FIELDS` 拒绝 `lifecycle_state`/`report_generated`/`generated_event_id`/`report_id`）；测试 `tests/test_report_agent_fake_harness.py:17` 含 `lifecycle_state` | 一致 |
| FA-INV-03 Runtime 是唯一 FLOW OWNER | `final-architecture-v1.md:253` | 不决定流程，无 `next_state`/`transition`/`commit_intent`（`report_agent.py:12,268-282`） | 一致 |
| FA-INV-04 Agent Layer 只拥有 EXECUTION | `final-architecture-v1.md:254` | 只返回 `AgentDraft`（`report_agent.py:39,57-74`） | 一致 |
| FA-INV-05 Tool Router 只拥有 TOOL ACCESS | `final-architecture-v1.md:255` | n/a（3-6 不涉及工具） | n/a |
| FA-INV-06 Memory Layer 只拥有 MEMORY | `final-architecture-v1.md:256` | 只读 `ContextPack`，不写 Memory | 一致 |
| FA-INV-07 Policy 由 Runtime 强制，ReviewerAgent 只返回审查结果 | `final-architecture-v1.md:257` | 不做 policy 判定 | 一致 |
| FA-INV-08 框架输出必须先降级为 AgentDraft/ToolResult/ReviewResult | `final-architecture-v1.md:258` | 输出降级为 `AgentDraft`（`report_agent.py:57`） | 一致 |
| FA-INV-09 events.jsonl 是事实源 | `final-architecture-v1.md:259` | 不写 events/state | 一致 |
| FA-INV-10 blocking_issue=fact_conflict 正交阻塞标记 | `final-architecture-v1.md:260` | 假设 `ContextPack` 已在 `blocking_issue=null` 前置下构建（Dev Notes `3-6-...:81`；`report_agent.py:189` doc 文本） | 一致 |

### ReportAgent 输出边界

- 权威：`mvp_execution_design.md:114`（"`ReportAgent` | `report.md` 草稿 | 将会话变为 `completed`"为禁止输出）；`final-architecture-v1.md:113`。
- 3-6：`report_agent.py:13,273` 主动拒绝 `lifecycle_state`/`completed` 语义字段；`:57-71` draft 不含任何完成态字段。一致。

### AgentDraft 禁止字段

- 权威：`contraction.md:128-136`（`next_state`/`state_change`/`transition`/`commit_intent`/`event_type`）；`mvp_execution_design.md:118`。
- 3-6：`report_agent.py:12` `FORBIDDEN_FIELDS` 与权威清单逐项一致；`:268-282` 递归扫描。一致。

### report 阻塞条件

- 权威：`contraction.md:531`、`control-resolution-plan.md:129`（"`report` 阻塞条件 = 存在未解决事实冲突、无来源追溯、样本不足未标记"）。
- 3-6 从源头规避三类：冲突已解决（`report_agent.py:188` `status="resolved"`）、来源追溯非空（`:42,55,66,196-200`）、样本不足真实标记（`:128-139` + `:54` `sample_size_marked=True`）。测试 `tests/test_report_agent_fake_harness.py:207-208` 证实 `ReviewerAgentFakeHarness` 判定 `accepted`（reviewer `_report_condition` `reviewer.py:165-175` 实质性检查三类阻塞条件）。一致。

### report_generated 事件契约

- 权威：`contraction.md:571`（payload `report_id`/`path`/`draft_id`/`review_id`/`sample_limitations`；状态效果 `lifecycle_state=completed` 是事件提交后效果，只允许一次）。
- 3-6：`report_agent.py:57-71` draft 只产出 `draft_id`，不生成 `report_id`/`generated_event_id`/事件本身；`:13,273` 拒绝 `report_id`/`generated_event_id`/`report_generated`。一致。

### 隐私 / hidden chain-of-thought

- 权威：`contraction.md:539`（不保存 hidden chain-of-thought）。
- 3-6：`report_agent.py:14,73,285-300` marker 递归扫描 + `:69` audit_summary 不含推理过程。一致。

### report source_refs 策略

- 权威：`contraction.md:552`（"report 必须有来源追溯和样本不足标记"）。
- 3-6：`report_agent.py:42,55,66,196-200`（顶层/content/question_details source_refs 非空）+ `:128-139`（样本不足标记）。一致。

### FR-25 验收标准

- 权威：`prd-rewritten-v2.1.md:370-381`（样本阈值 `:379` "< 3 题点评或 < 2 考点"；报告结构 `:381`）。
- 3-6：`report_agent.py:44-56` content 字段与 FR-25 结构逐项对应；`:128-139` 阈值与 `:379` 一致。一致。

### fake/stub/real runtime 策略

- 3-6 仅实现 fake harness（纯函数，无网络/磁盘副作用，无真实模型调用），未以 fake 冒充 real；真实模型接入属 `3-8`（`3-6-...:100-103`）。一致。

**结论：3-6 控制边界与 `FA-INV-01`~`FA-INV-10` 及全部权威契约一致，无越界。**

---

## Test Evidence：列出测试命令和结果

| 命令 | 结果 |
| --- | --- |
| `python -m unittest tests.test_report_agent_fake_harness tests.test_agents_package_exports -v` | `Ran 4 tests` → `OK`（4/4） |
| `python -m unittest tests.test_report_agent_fake_harness tests.test_agents_package_exports tests.test_reviewer_agent_fake_harness -q` | `Ran 17 tests` → `OK`（17/17） |
| `python -m unittest discover -s tests -p "test_*.py" -q` | `Ran 233 tests in 3.765s` → `OK`（233/233，全量回归无破坏） |
| `python -m superinterviewer.contracts.validate` | `{"ok": true, ...}`，`EXIT_CODE=0`（契约校验通过） |

测试质量评估：
- 成功路径：`test_run_returns_report_draft_with_fr25_shape_and_reviewer_accepted`（`tests/test_report_agent_fake_harness.py:149-210`）覆盖 FR-25 字段、source_refs、conflict resolved、reviewer accepted、禁用字段、hidden-CoT。
- 失败/边界路径：`test_run_marks_sample_limitations_when_feedback_or_coverage_is_insufficient`（`:212-237`）覆盖样本不足触发 `is_limited=True` 及两个 reasons。
- 静态边界：`test_report_agent_does_not_import_storage_tools_or_runtime_implementations`（`:239-256`）AST 校验 import 边界。
- 行为而非实现细节：reviewer accepted 断言（`:207-208`）通过真实 `ReviewerAgentFakeHarness.review`（`reviewer.py:47-64`）验证报告草稿实质性通过 report 阻塞条件，非 stub 直通。
- 已知非穷尽项：AC 7 "未提供足够信息"边界与 `warnings` 字段断言未显式覆盖（见 P2-4，行为已正确实现）。

---

## Status Consistency：Story 状态、sprint-status、Dev Agent Record、File List、story-index 一致性

| 项 | 值 | 证据 | 一致性 |
| --- | --- | --- | --- |
| Story 文件 Status | `review` | `3-6-report-agent-fake-harness.md:6` | — |
| sprint-status.yaml | `3-6 = review` | `sprint-status.yaml:61` | 与 Story 正文一致 ✓ |
| Dev Agent Record | 完整 | `3-6-...:149-151`（Agent Model）、`:153-162`（Debug Log）、`:164-175`（Implementation Plan）、`:177-185`（Completion Notes）、`:187-194`（File List）、`:196-198`（Change Log） | 完整 ✓ |
| File List | 6 项全部落盘且与 git status 一致 | `3-6-...:187-194`：`report_agent.py`（新增）、`agents/__init__.py`（修改）、`test_report_agent_fake_harness.py`（新增）、`test_agents_package_exports.py`（修改）、`sprint-status.yaml`（修改）、Story 自身 | 一致 ✓（git diff 证实 `__init__.py`/`test_agents_package_exports.py` 仅追加 `ReportAgentFakeHarness` 导出/断言，无范围蔓延） |
| story-index.md | `3-6 = ready-for-dev`（滞后） | `story-index.md:54`、overview `:13/:16` | 滞后于 Story 正文/sprint-status 的 `review`。判定为生成索引快照滞后（Story 正文与 sprint-status 已一致），不影响真实执行门禁 → P2-2 `fix-during-status-registration` |
| 台账 | 3-6 无归属 Issue；working-tree 2 insertions 为 `PHASE-ISSUE-029` 注册 | `phase-issue-ledger.md:54` + §4 日志行 | 非 3-6 产物；3-6 File List 正确未列台账 ✓ |
| 前置依赖 | `5-2`/`6-1`/`3-1`~`3-5` 全部 done，产物落盘，接口匹配 | `sprint-status.yaml:56-60,73,77`；`harness.py:33-34`（AgentHarness 接口匹配 `report_agent.py:39`）；`context/context_pack_builder.py:50-56,31`（ContextPack/ContextTaskType.REPORT 接口匹配）；`reviewer.py:47`（ReviewerAgentFakeHarness.review 接口匹配测试 `:207`） | 一致 ✓ |

**结论**：Story 正文、`sprint-status.yaml`、Dev Agent Record、File List、前置依赖均一致；`story-index.md` 为快照滞后（P2-2，不阻塞）；台账修改非 3-6 产物。状态一致性满足 done 条件。

---

## Required Fixes：给修复代理的最小修复清单

本复审 `Verdict=PASS`，无 P0/P1 必须修复项。下列 P2 为非阻塞项，建议在 status-registration 阶段或后续处理：

1. **[P2-1, `fix-during-status-registration`]** 清理 Story Dev Notes 中 `fake_provider.py` 陈旧引用：
   - `3-6-report-agent-fake-harness.md:71`：将"复用 `superinterviewer/agents/harness.py`、`superinterviewer/agents/fake_provider.py`（3-1~3-5 已落地）"改为仅"复用 `superinterviewer/agents/harness.py`"。
   - `3-6-report-agent-fake-harness.md:125`：删除 `fake_provider.py` 行（或改为 `fake_harness.py` 仅作 1-5 临时桩说明，非 3-6 复用面）。
   - 实现已正确不依赖该文件，无需代码改动。
2. **[P2-2, `fix-during-status-registration`]** 随 `review -> done` 登记，将 `story-index.md:54` 的 `3-6` 状态由 `ready-for-dev` 刷新为 `done`，并更新 overview 计数（`review`/`ready-for-dev`/`done` 计数）。
3. **[P2-3, `defer`]** 无独立 report content schema：保持现状（与 3-1~3-4 一致），待 `6-8` 落地 `output_schema` 时统一收口。无需当前动作。
4. **[P2-4, `defer`]** 可选测试加固：在 `tests/test_report_agent_fake_harness.py` 补充"ContextPack 无 feedback 事实"边界场景与 `warnings` 含 `SAMPLE_LIMIT_WARNING` 的断言（实现 `report_agent.py:237-243` 已正确处理）。可在后续测试加固轮补齐。

---

## Status Registration Handoff：给状态登记代理的结论

- **Story Key**：`3-6-report-agent-fake-harness`
- **Review Verdict**：`PASS`
- **Done Eligibility**：`YES`
- **P0 Count**：`0`
- **P1 Count**：`0`
- **P2 Count**：`4`
- **P2 Disposition Summary**：
  - P2-1 `fake_provider.py` 陈旧引用（Story Dev Notes `3-6-...:71,125`）→ `fix-during-status-registration`
  - P2-2 `story-index.md` 状态快照滞后（`story-index.md:54`）→ `fix-during-status-registration`
  - P2-3 无独立 report content schema（与 3-1~3-4 一致，待 6-8 收口）→ `defer`
  - P2-4 AC 7 "未提供足够信息"边界 + `warnings` 断言测试覆盖不足（行为已正确实现）→ `defer`
- **Blocking Codes**：无
- **Allowed Status Transition**：`review -> done`

### 登记依据

- `Verdict=PASS` 且 `Done Eligibility=YES` 且 `P0 Count=0` 且 `P1 Count=0`，满足 `Allowed Status Transition=review -> done` 硬性条件。
- 2 条 `fix-during-status-registration` P2（P2-1、P2-2）按规则不阻塞 `Done Eligibility=YES`，前提已全部满足：Story 正文（`review`）与 `sprint-status.yaml`（`review`）一致、File List 完整、Dev Agent Record 完整、测试证据完整（4/4、17/17、233/233、validate ok=true）、无 P0/P1。
- 2 条 `defer` P2（P2-3、P2-4）为非阻塞质量/架构项，不影响当前 Story 或后续 Story 开工/集成。
- 台账：`PHASE-ISSUE-001`（PROCESS-GATE-ALL）证据标准由本复审报告满足，保持 `OPEN`；`PHASE-ISSUE-015`/`024`/`025`/`029` 均 `OUT_OF_SCOPE` 或已 `RESOLVED`，不阻断。
- done-registration 阶段应在台账 §4 追加 3-6 记录，引用本复审报告作为 `PHASE-ISSUE-001` 证据标准；并按 `3-1`~`3-5` 范式登记 `PHASE-ISSUE-024`/`025` 为"TRANSFERRED（范围内子项通过；剩余集成子项继续转入后续集成）"，不关闭残余集成子项。

> 本次复审为只读审计，未修改任何代码、schema、fixture、Story 正文、`sprint-status.yaml`、`story-index.md` 或台账。
