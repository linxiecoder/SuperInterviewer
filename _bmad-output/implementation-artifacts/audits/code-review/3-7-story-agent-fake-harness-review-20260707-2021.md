# Story 3-7 Code Review（代码复审）

- Story：`3-7-story-agent-fake-harness`
- 复审时间：2026-07-07 20:21
- 复审性质：只读审计（除本报告外不修改任何文件；未修改代码、schema、fixture、Story 正文、`sprint-status.yaml`、`story-index.md` 或台账）
- 目标 Story 文件：`_bmad-output/implementation-artifacts/stories/3-7-story-agent-fake-harness.md`
- Diff 源：未提交工作区改动（Story `baseline_commit=f01139f18d0ffc5f8355241e2bb39057c447cdd8` = 当前 HEAD；实现为未提交改动，含新增未跟踪文件 `superinterviewer/agents/story_agent.py`、`tests/test_story_agent_fake_harness.py`）。`git status` 证实两文件均为未跟踪新增，无对既有共享模块的修改。
- 复审依据：Story AC/Tasks/Dev Notes/File List/Dev Agent Record、`story-index.md`、`sprint-status.yaml`、`phase-issue-ledger.md`、`final-architecture-v1.md`、`mvp_execution_design.md`、`contraction.md`、`control-resolution-plan.md`、`prd-rewritten-v2.1.md`、`agent_draft.schema.json`、`reviewer.py`（`_story_card_condition`）、前置 Story 产物、同型预检 `3-7-...-preflight-20260707-1934.md`、同型复审 `3-6-...-review-20260707-1904.md`。

---

## Verdict：PASS

## Done Eligibility：YES

## Done Blockers：无

---

## P0：必须阻塞 done 的问题

无。

## P1：必须修复后才能 done 的问题

无。

> 预检报告（`3-7-story-agent-fake-harness-preflight-20260707-1934.md` §5）登记的两项 P1 均为 `IN_SCOPE_FOR_DEV` 非阻断项，本复审核实实现已按前置范式正确处理：
> - **P1-1 `fake_provider.py` 陈旧引用**：实现 `superinterviewer/agents/story_agent.py:8` 仅 import `superinterviewer.agents.harness`（+ `context`/`contracts`），不依赖从未落地的 `fake_provider.py`；AST 测试 `tests/test_story_agent_fake_harness.py:188-214` 证实无 `storage`/`tools`/`runtime` import。该 P1 在实现层面已达"已处理且证据充分"。残留仅为 Story Dev Notes 文本陈旧（见 P2-1），降级为 P2。
> - **P1-2 `epics_v2-1.md:66` 行号错引**：排序事实（3-7 排在 3-1~3-5 之后）本身正确，正确来源 `execution_graph.md:66` 已在 Story References 独立引用（`3-7-...:150`）；Dev Agent Record `3-7-...:168` 已记录以 `execution_graph.md:66` 为准的处置证据。该错引不影响实现判断，且不在 bmad-dev-story 允许更新的 Story 正文区域内，残留为文档行号瑕疵（见 P2-1 同类文本清洁度），非阻断。

---

## P2：可后续处理但需记录的问题

- **P2-1**：Story Dev Notes 仍引用从未落地的 `fake_provider.py`，且 Project Structure Notes 列出该文件；同时残留 `epics_v2-1.md:66` 行号错引文本。
  - 证据：`3-7-story-agent-fake-harness.md:80`（"复用 `superinterviewer/agents/harness.py`、`superinterviewer/agents/fake_provider.py`（3-1~3-6 已落地）"）、`3-7-story-agent-fake-harness.md:136`（项目结构图列出 `fake_provider.py`）。Glob `superinterviewer/agents/*.py` 无此文件；3-1~3-4 均决定不创建（预检 §5 P1-1 证据）。实现 `story_agent.py:8` 仅 import `harness`，不依赖该文件。`epics_v2-1.md:66` 错引见 `3-7-...:11,145`，正确来源 `execution_graph.md:66`。
- **P2-2**：`story-index.md` 状态快照滞后。
  - 证据：`story-index.md:55` 将 `3-7` 标为 `ready-for-dev`，overview `story-index.md:13-16` 记 `ready-for-dev=10`、`review=0`、`done=30`；而 Story 正文 `3-7-story-agent-fake-harness.md:7` 与 `sprint-status.yaml:62` 均为 `review`，二者已一致。属生成索引投影滞后，不影响真实执行门禁（`sprint-status.yaml` 为权威状态源）。
- **P2-3**：无独立 `story_card` content JSON schema。
  - 证据：Glob `superinterviewer/contracts/*.json` 仅有顶层 `agent_draft.schema.json` 等，无 `story_card` 内容子 schema；`agent_draft.schema.json:133-135` 将 `content` 仅声明为 `{"type": "object"}`（无 `additionalProperties:false`）；`contraction.md:121` 规定 `content` 须匹配 Skill output schema，而 `story_card` 的 output schema 属 `6-9`（未 done）。3-7 以 AC 6/7/8/9 + FR-28/29（`prd-rewritten-v2.1.md:406-427`）作为事实 schema，与 3-1~3-6 范式一致。非 3-7 缺陷，为架构现状。
- **P2-4**：`StoryAgentFakeHarness` 未加入 `superinterviewer/agents/__init__.py` 包导出，也未在 `tests/test_agents_package_exports.py` 断言，打破 3-6 与 `PHASE-ISSUE-028` 建立的 agent 包边界约定。
  - 证据：`superinterviewer/agents/__init__.py:8,21` 导出了 `ReportAgentFakeHarness`（3-6 新增），但未导出 `StoryAgentFakeHarness`；`tests/test_agents_package_exports.py:17-29` 断言 6 个 fake harness（Planner/Writer/Evaluator/Conflict/Report/Reviewer）均可在 `agents` 包解析，但未对 `StoryAgentFakeHarness` 断言。3-7 File List（`3-7-...:184-187`）未列 `__init__.py` 或 `test_agents_package_exports.py`，未做对应更新。台账 `phase-issue-ledger.md:53`（`PHASE-ISSUE-028`）将 `__init__.py` 确立为 agent harness package 边界；3-6 复审 File List（`3-6-...-review-20260707-1904.md:188`）含 `__init__.py`/`test_agents_package_exports.py` 更新。3-7 未沿用。当前不影响功能（3-7 测试 `tests/test_story_agent_fake_harness.py:12` 直接从模块 import），全量测试 236/236 OK；但包导出面不完整，未来 `from superinterviewer.agents import StoryAgentFakeHarness` 将 `ImportError`。
- **P2-5**：`_skill_id` 防御性异常路径未被测试覆盖。
  - 证据：`superinterviewer/agents/story_agent.py:170-178`（`_skill_id` 在 `skill_id` 缺失/空串/非字符串时抛 `AgentHarnessContractError`）；测试固定 fixture `skill_contract()`（`tests/test_story_agent_fake_harness.py:62-63`）恒返回 `{"skill_id": "story_card_v1"}`，3 个测试均走 `case str() as text if text` 正常分支，未构造无效 `skill` 触发 raise。实现行为正确（契约违例 fail-fast，符合 6-1 SkillLoader 在 runtime 侧已强制 `skill_id` 的前置假设），仅失败路径测试缺失。

## P2 Disposition：逐条列出每个 P2 的处理结论

- **P2-1 → `fix-during-status-registration`**：Story 自身文件文本刷新，status-registration 阶段可在登记 done 时一并清理（改 `3-7-...:80` 去掉 `fake_provider.py`、删除/修正 `3-7-...:136` 结构图行；可选更正 `3-7-...:11,145` 的 `epics_v2-1.md:66` 为 `execution_graph.md:66`），无需代码改动。不影响后续 Story 开工或集成，不阻塞 done。
- **P2-2 → `fix-during-status-registration`**：`story-index.md` 仅表现为当前 Story 状态快照滞后，且 Story 正文状态（`review`）与 `sprint-status.yaml`（`review`）已一致。按硬性规则必须分类为 `fix-during-status-registration`，不得分类为 `fix-before-next-story`。status-registration 阶段随 `review -> done` 一并刷新 `story-index.md:55` 与 overview 计数（`review`/`ready-for-dev`/`done`）。不阻塞 done。
- **P2-3 → `defer`**：架构现状，与 3-1~3-6 一致；待 `6-9-skill-content-story-card-v1` 落地 `output_schema` 时统一收口。不影响当前 Story 或后续 Story 开工/集成。
- **P2-4 → `fix-before-wave-closeout`**：包边界清洁度/一致性问题，性质同 `PHASE-ISSUE-028`（该 Issue 亦分类为 `fix-before-wave-closeout`）。不影响当前 Story 登记 done；不影响下一个开工 Story 的预检（下一个可开工 Story 为 `4-1`/`6-3`~`6-9`，均不从 `agents` 包 import `StoryAgentFakeHarness`；`3-8` 仍 `blocked`）；不影响 `1-5`/`7-2`（已 done，不使用 StoryAgent）。可在 EPIC 3/agent 层 Wave 收尾前补齐 `__init__.py` 导出与 `test_agents_package_exports.py` 断言（各 1 行），或由 `3-8` 预检承接。
- **P2-5 → `defer`**：实现行为正确，仅失败路径测试非穷尽；非阻塞清洁度/质量项，可在后续测试加固轮补齐。不影响后续 Story 开工或集成。

> 所有 P2 已登记、已分类（5/5），无未分类 P2。当前无 P0/P1，测试证据完整，故允许 `Done Eligibility：YES`。

---

## Ledger Issue Review

权威台账：`_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md`。

### 归属 3-7 的台账 Issue

无（台账中无任何 Issue 的 `归属 Story` 为 `3-7-story-agent-fake-harness`；预检 §4.1 已确认）。3-7 未声称处理/关闭任何台账 Issue（Dev Agent Record `3-7-...:178` 明确"不关闭 `PHASE-ISSUE-024`/`025` 残余集成子项"），故无"声称处理但证据不足"的判定。

### 涉及 3-7 或跨 Story 门禁的 Issue

| Issue ID | 归属 | 状态 | 与 3-7 的关系 | 证据 | 处理结论 | 是否允许进入 done |
| --- | --- | --- | --- | --- | --- | --- |
| `PHASE-ISSUE-001` | `PROCESS-GATE-ALL` | `OPEN` | 跨 Story done-registration 证据标准门禁 | `phase-issue-ledger.md:26` | 本复审报告提供 `PASS` / `Done Eligibility=YES` / `Allowed Status Transition=review -> done` 作为 3-7 done 证据标准；Issue 保持 `OPEN`（PROCESS-GATE-ALL 跨 Story 属性，非本 Story 阻塞项） | 允许（证据标准已满足；Issue 本身保持 OPEN 不阻断） |
| `PHASE-ISSUE-016` | `6-9-skill-content-story-card-v1` | `OPEN` | `story_card_v1` Skill 内容占位 | `phase-issue-ledger.md:41` | `OUT_OF_SCOPE`：阻断规则为"`6-9` 未 done 时，不得把 **`3-7` 的真实模型切换**标为完成"。"真实模型切换" 属 `3-8-real-model-harness-integration` 范围，非 3-7 fake harness；3-7 自述不依赖 6-9（`3-7-...:94,107,110-111`） | 允许（范围外） |
| `PHASE-ISSUE-024` | `1-4-commit-domain-event` | `RESOLVED` | EPIC 3 集成子项 | `phase-issue-ledger.md:49` | 3-7 范围内子项已满足：不碰 commit/runtime/storage（`story_agent.py:8` 仅 import `harness`/`context`/`contracts`；AST 测试 `tests/test_story_agent_fake_harness.py:188-214` 证实）、只产出 `AgentDraft`（`story_agent.py:53-69`）、不提交事件。残余集成子项（commit+rebuild 真实重建一致性、唯一入口扫描等）不归 3-7 关闭，按 3-1~3-6 范式继续转入后续集成 | 允许（已 RESOLVED；3-7 范围内子项通过） |
| `PHASE-ISSUE-025` | `2-1-event-store-append` | `RESOLVED` | `source_refs` 非空策略 | `phase-issue-ledger.md:50` | 3-7 范围内子项已满足：顶层 `source_refs`（`story_agent.py:62`）与 `content.source_refs`（`story_agent.py:51`）恒非空（`_story_sources` 在无真实来源时回退占位 `SourceRef`，`story_agent.py:136-150`），符合 `contraction.md:553`（story_card 必须引用来源会话和题号）；测试 `tests/test_story_agent_fake_harness.py:150-151` 断言两者 `>=1`。残余子项 (a)/(c) 不归 3-7 关闭 | 允许（已 RESOLVED；3-7 范围内子项通过） |
| `PHASE-ISSUE-029` | `runtime/fake-harness-ui-polish-follow-up` | `OPEN` | runtime/fake harness 机器 token 泄漏到 UI | `phase-issue-ledger.md:54` | `OUT_OF_SCOPE`：台账原文"不阻塞 `3-6-report-agent-fake-harness`"、不回滚 `7-1`/`7-2`/`7-3` done；3-7 同属 EPIC 3 fake harness，仅产出 `AgentDraft`，不渲染 UI token，UI 泄漏问题不归 3-7、不阻塞 3-7 | 允许（范围外） |

### 每个 Issue 的证据

- `PHASE-ISSUE-001`：本复审报告 `Verdict：PASS` / `Done Eligibility：YES` / `Allowed Status Transition：review -> done`（见下文 Status Registration Handoff），即 3-7 done-registration 采用的证据标准。台账 `phase-issue-ledger.md:26`。
- `PHASE-ISSUE-016`：台账 `phase-issue-ledger.md:41` 阻断规则原文仅约束 "3-7 的真实模型切换"（=3-8）；3-7 不做真实模型调用（`3-7-...:102,110-111`；`story_agent.py` 全文无网络/SDK 调用，纯函数 fake harness）。
- `PHASE-ISSUE-024`：3-7 不碰 commit/runtime/storage 的证据：`story_agent.py:8-10` import 清单、`tests/test_story_agent_fake_harness.py:190-211` AST 断言；只产出 `AgentDraft`：`story_agent.py:53-69`。台账 `phase-issue-ledger.md:49`。
- `PHASE-ISSUE-025`：3-7 `source_refs` 非空证据：`story_agent.py:51,62,72-85,129-150`（真实来源或占位回退，恒非空）；`tests/test_story_agent_fake_harness.py:150-151`。台账 `phase-issue-ledger.md:50`。
- `PHASE-ISSUE-029`：台账 `phase-issue-ledger.md:54` 阻断规则原文"不阻塞 `3-6-report-agent-fake-harness`"；3-7 同型 fake harness，不渲染 UI。

### 是否允许状态进入 done

允许。无台账 OPEN 阻断项归属 3-7；`PHASE-ISSUE-001` 仅要求 done-registration 写明证据标准，本复审报告已满足；`PHASE-ISSUE-016`/`029` 范围外；`PHASE-ISSUE-024`/`025` 已 `RESOLVED` 且 3-7 范围内子项通过（残余集成子项按 3-1~3-6 范式继续转入后续集成，不由 3-7 关闭）。

### 台账建议更新

- 无 3-7 归属 Issue 需要状态变更。
- done-registration 阶段应在台账 §4 追加一条 3-7 记录，引用本复审报告 `PASS` / `Done Eligibility=YES` / `Allowed Status Transition=review -> done` 作为 `PHASE-ISSUE-001` 证据标准；`PHASE-ISSUE-001` 保持 `OPEN`。
- `PHASE-ISSUE-024`/`025` 维持 `RESOLVED`，3-7 按 3-1~3-6 范式登记为"TRANSFERRED（范围内子项通过；剩余集成子项继续转入后续集成）"，不关闭残余集成子项。
- 台账当前 working-tree 修改（`phase-issue-ledger.md` 的 3-6 done-registration 行 `:118-120` 与 `PHASE-ISSUE-029` 注册行 `:54/:117`）为 3-6 产物与 `PHASE-ISSUE-029` checkpoint 注册，非 3-7 产物，3-7 File List 正确未列台账。

---

## AC Trace Matrix：每条 AC 对应代码、测试、证据

| AC | 代码证据 | 测试证据 | 结论 |
| --- | --- | --- | --- |
| AC 1 接口签名 | `story_agent.py:36`（`run(self, task, context, skill) -> AgentDraft`）；`harness.py:33-34`（`AgentHarness` Protocol 同签名，3-7 复用不重新实现） | `tests/test_story_agent_fake_harness.py:119`（`harness: AgentHarness = StoryAgentFakeHarness()`） | 满足 |
| AC 2 output_type/agent_id 固定 | `story_agent.py:58`（`agent_id="StoryAgent"`）、`:60`（`output_type="story_card"`） | `tests/test_story_agent_fake_harness.py:128-129` | 满足 |
| AC 3 绝不写可信故事视图/无副作用 | `story_agent.py:8-10`（仅 import `harness`/`context`/`contracts`，无 `commit_domain_event`/`WorkspaceStore.append_event`/文件写入/网络） | `tests/test_story_agent_fake_harness.py:188-214`（AST 静态 import 边界 + 无 `commit_domain_event`/`story_library/cards`/`open`/`write`/`write_text`/`append_event` 调用） | 满足 |
| AC 4 unreviewed 恒 true，无分支可翻转 | `story_agent.py:40`（`"unreviewed": True`）、`:41`（`"review_status": "unreviewed"`）硬编码字面量，无任何条件分支 | `tests/test_story_agent_fake_harness.py:138-139`（`==True`/`=="unreviewed"`）、`:181`（占位场景亦 `True`）、`:215-216`（源码无 `"unreviewed": False`/`"review_status": "reviewed"` 字面量） | 满足 |
| AC 5 禁止字段顶层与 content 递归扫描 | `story_agent.py:12`（`FORBIDDEN_FIELDS = next_state/state_change/transition/commit_intent/event_type`）、`:68`（`run` 返回前调用 `_ensure_no_forbidden_fields`）、`:181-195`（递归 dict/list 扫描实现） | `tests/test_story_agent_fake_harness.py:17`、`:100-113`（`assert_no_forbidden_keys` 递归断言）、`:170`/`:186`（对 draft 调用） | 满足 |
| AC 6 来源会话与题号非空 | `story_agent.py:42-44`（`source_session_id`/`source_question_id`/`source_question_ids[]`）、`:72-85`（`_story_sources`，无真实来源时回退 `session_placeholder`/`question_placeholder` 并写 `warnings`） | `tests/test_story_agent_fake_harness.py:140-142`（真实：`session_001`/`question_001`）、`:182-183`（占位：`session_placeholder`/`question_placeholder`）、`:184-185`（`warnings` 含两条占位声明） | 满足 |
| AC 7 冲突状态标注已处理 | `story_agent.py:45`（`"conflict_status": "resolved_or_none"`） | `tests/test_story_agent_fake_harness.py:143`（`=="resolved_or_none"`）；`reviewer.py:186-187`（`_story_card_condition` "事实冲突未处理" 仅在 `blocking_issue=="fact_conflict"` 时触发，测试 `:158` 传 `None` 不触发 → reviewer `accepted` `:169`） | 满足 |
| AC 8 merge_suggestion 字段存在 | `story_agent.py:46`（`"merge_suggestion": None`，默认新建卡片分支，保留字段结构） | `tests/test_story_agent_fake_harness.py:144-145`（`in content` 且 `is None`） | 满足 |
| AC 9 故事卡片正文字段齐备 | `story_agent.py:47-50`（`project_context`/`theme`/`primary_coverage_id`/`secondary_coverage_ids[]`，从 context 读取或占位） | `tests/test_story_agent_fake_harness.py:146-149` | 满足 |
| AC 10 禁止主动出题/评分意图字段 | `content` 无任何出题/评分意图字段（`story_agent.py:39-52`） | `tests/test_story_agent_fake_harness.py:18`（`FORBIDDEN_INTENT_FIELDS`）、`:104`（`assert_no_forbidden_keys` 同时校验意图字段）、`:170`/`:186` | 满足 |
| AC 11 confidence 与 audit_summary | `story_agent.py:63`（`confidence="medium"`）、`:65`（`audit_summary="此为 StoryAgent fake harness 固定输出，未调用真实模型生成故事卡片；不写可信故事视图。"`，无推理过程） | `tests/test_story_agent_fake_harness.py:133`（`=="medium"`）、`:134`（`"fake harness" in audit_summary`） | 满足 |
| AC 12 无 storage/tools/runtime import | `story_agent.py:8-10`（仅 `superinterviewer.agents.harness`、`superinterviewer.context`、`superinterviewer.contracts.skill_contract_validate`） | `tests/test_story_agent_fake_harness.py:188-214`（AST 解析 `story_agent.py`，断言无 `superinterviewer.runtime`/`storage`/`tools` 直接 import） | 满足 |
| AC 13 单元测试覆盖 | `tests/test_story_agent_fake_harness.py:116-220`（3 个测试：成功路径+reviewer accepted、占位+warnings 边界、import/副作用静态边界） | `python -m unittest tests.test_story_agent_fake_harness -v` → `Ran 3 tests` → `OK`（3/3） | 满足（主路径；`_skill_id` 失败路径见 P2-5） |

---

## Boundary Check：逐条核对控制边界

权威来源：`final-architecture-v1.md:247-260`（FA-INV-01~10）。

| 不变量 | 权威来源 | 3-7 实现/测试证据 | 结论 |
| --- | --- | --- | --- |
| FA-INV-01 Runtime 是唯一 CONTROL_PLANE | `final-architecture-v1.md:251` | `story_agent.py` 不提交事件、不做状态判定；`:12` `FORBIDDEN_FIELDS` 含 `event_type`，`:181-195` 递归拒绝 | 一致 |
| FA-INV-02 Runtime 是唯一 STATE OWNER | `final-architecture-v1.md:252` | 不写 `state.json`、不设 `lifecycle_state`；`content` 无 `lifecycle_state`/`completed` 字段 | 一致 |
| FA-INV-03 Runtime 是唯一 FLOW OWNER | `final-architecture-v1.md:253` | 不决定流程，无 `next_state`/`transition`/`commit_intent`（`story_agent.py:12,181-195`） | 一致 |
| FA-INV-04 Agent Layer 只拥有 EXECUTION | `final-architecture-v1.md:254` | 只返回 `AgentDraft`（`story_agent.py:36,53-69`） | 一致 |
| FA-INV-05 Tool Router 只拥有 TOOL ACCESS | `final-architecture-v1.md:255` | n/a（3-7 不涉及工具） | n/a |
| FA-INV-06 Memory Layer 只拥有 MEMORY | `final-architecture-v1.md:256` | 只读 `ContextPack`，不写 Memory | 一致 |
| FA-INV-07 Policy 由 Runtime 强制，ReviewerAgent 只返回审查结果 | `final-architecture-v1.md:257` | 不做 policy 判定、不做前置拒绝判定（`story_agent.py` 全文无 `blocking_issue`/`lifecycle_state` 判定逻辑） | 一致 |
| FA-INV-08 框架输出必须先降级为 AgentDraft/ToolResult/ReviewResult | `final-architecture-v1.md:258` | 输出降级为 `AgentDraft`（`story_agent.py:53`） | 一致 |
| FA-INV-09 events.jsonl 是事实源 | `final-architecture-v1.md:259` | 不写 events/state | 一致 |
| FA-INV-10 blocking_issue=fact_conflict 正交阻塞标记 | `final-architecture-v1.md:260` | 假设 `ContextPack` 已在冲突处理前提下构建（Dev Notes `3-7-...:84`）；AC 7 强制 `conflict_status="resolved_or_none"` | 一致 |

### StoryAgent 输出边界

- 权威：`final-architecture-v1.md:114`、`mvp_execution_design.md:115`（`StoryAgent` 允许输出"未核对故事卡片草稿、合并建议"；禁止输出"写可信故事视图"，默认 `unreviewed`）。
- 3-7：`story_agent.py:40-46`（`unreviewed=true`/`review_status="unreviewed"`/`merge_suggestion=null`）；`:8-10` 无文件写入 import；AST 测试 `tests/test_story_agent_fake_harness.py:188-214` 证实无 `story_library/cards`/写入调用。一致。

### AgentDraft 禁止字段

- 权威：`contraction.md:128-136`、`mvp_execution_design.md:118`、`agent_draft.schema.json:6-12,40-73`（`next_state`/`state_change`/`transition`/`commit_intent`/`event_type`；`x-forbidden-field-scope: top_level_and_content_recursive`）。
- 3-7：`story_agent.py:12` `FORBIDDEN_FIELDS` 与权威清单逐项一致；`:181-195` 递归扫描；`:68` 运行时强制。一致。

### story_card 阻塞条件

- 权威：`contraction.md:532`、`control-resolution-plan.md:130`（"`story_card` 阻塞条件 = 未标记 `unreviewed`、无来源会话和题号、事实冲突未处理"）。
- 3-7 从源头规避三类：`unreviewed` 恒真（`story_agent.py:40-41`）、来源会话/题号恒非空（`:42-44,72-85`）、冲突已处理（`:45`）。`reviewer.py:178-189` `_story_card_condition` 实质性检查三类；测试 `tests/test_story_agent_fake_harness.py:153-169` 证实 `ReviewerAgentFakeHarness` 判定 `accepted`（非 stub 直通）。一致。

### story_card 事件契约

- 权威：`contraction.md:572`（`story_candidate_added` payload `candidate_id`/`source_session_id`/`question_id`/`draft_id`）、`:573`（`story_card_upserted` payload `card_id`/`candidate_id`/`unreviewed=true`/`draft_id`/`review_id`；状态效果"写入或合并故事卡片，自动内容默认 `unreviewed`"，Runtime 提交事件后效果）、`:574`（`story_card_confirmed` 只能由用户确认 -> Runtime 触发）。
- 3-7：`story_agent.py:53-67` draft 只产出 `draft_id`，不生成 `card_id`/`candidate_id`/事件本身；`content` 用 `source_session_id`/`source_question_id` 命名与事件契约 `:572` 一致；`StoryAgent` 绝无权限触碰 `story_card_confirmed` 路径。一致。

### story_card source_refs 策略

- 权威：`contraction.md:553`（"story_card 必须引用来源会话和题号"）、`agent_draft.schema.json:136-142`（顶层 `source_refs` `minItems:1`）。
- 3-7：`story_agent.py:51,62,72-85,129-150`（顶层与 `content` `source_refs` 恒非空，含占位回退）；测试 `:150-151`。一致。

### FR-27/FR-28/FR-29 验收标准

- 权威：`prd-rewritten-v2.1.md:404`（FR-27 冲突解决前不允许生成故事卡片）、`:411`（FR-28 自动生成故事卡片必须 `unreviewed`）、`:413`（FR-28 主题重合时合并）、`:423`（FR-29 主考点 + 多次要考点）、`:111`（story card 不用于主动出题/评分）。
- 3-7：AC 7/4/8/9/10 逐项对应（见 AC Trace Matrix）。一致。

### fake/stub/real runtime 策略

- 3-7 仅实现 fake harness（纯函数，无网络/磁盘副作用，无真实模型调用），未以 fake 冒充 real；`audit_summary` 显式声明"未调用真实模型生成故事卡片"（`story_agent.py:65`）。真实模型接入属 `3-8`（`3-7-...:108-111`）。一致。

**结论：3-7 控制边界与 `FA-INV-01`~`FA-INV-10` 及全部权威契约一致，无越界。**

---

## Test Evidence：列出测试命令和结果

| 命令 | 结果 |
| --- | --- |
| `python -m unittest tests.test_story_agent_fake_harness -v` | `Ran 3 tests in 0.006s` → `OK`（3/3） |
| `python -m unittest tests.test_planner_agent_fake_harness tests.test_writer_agent_fake_harness tests.test_evaluator_agent_fake_harness tests.test_conflict_agent_fake_harness tests.test_reviewer_agent_fake_harness tests.test_report_agent_fake_harness tests.test_story_agent_fake_harness -q` | `Ran 33 tests in 0.023s` → `OK`（33/33，EPIC 3 全 fake harness 套件无回归） |
| `python -m superinterviewer.contracts.validate` | `{"ok": true, ...}`，`EXIT_CODE=0`（契约校验通过） |
| `python -m unittest discover -s tests -p "test_*.py"` | `Ran 236 tests in 3.376s` → `OK`（236/236，全量回归无破坏） |

> 全量套件说明：首次运行曾出现 1 例环境性失败，断言为 `Items in the second set but not the first: '.codegraph\\codegraph.lock'`。根因：`tests/test_cli_shell_fake_runtime.py:26-32`（及 `tests/test_command_router.py:78`）的 `repo_file_set()` 用 `ROOT.rglob("*")` 仅过滤 `.git`/`__pycache__`，不过滤 `.codegraph/`；codegraph MCP 守护进程在测试运行瞬间创建/删除 `.codegraph/codegraph.lock`（该文件 `git check-ignore` 退出码 0，已 gitignore，非 3-7 产物）导致 before/after 文件集不一致。重跑确认 236/236 OK。该失败与 3-7 实现无关（3-7 仅新增 `story_agent.py`/`test_story_agent_fake_harness.py`，均非 `.codegraph` 路径）。

测试质量评估：
- 成功路径：`test_run_returns_unreviewed_story_card_with_required_source_shape_and_reviewer_accepted`（`tests/test_story_agent_fake_harness.py:117-170`）覆盖 AC 2/4/6/7/8/9/11 字段、顶层与 content `source_refs` 非空、`draft_id` 唯一性、`created_at` 可解析、禁用字段、意图字段。
- 边界路径：`test_run_uses_placeholders_and_warnings_when_context_lacks_source_refs`（`:172-186`）覆盖 `ContextPack` 无 source_refs 时占位回退 + `warnings` 声明 + `unreviewed` 仍恒真。
- 静态边界：`test_story_agent_has_no_forbidden_imports_or_side_effect_calls`（`:188-216`）AST 校验 import 边界 + 无副作用调用 + 无 `unreviewed` 翻转源码字面量。
- 行为而非实现细节：reviewer `accepted` 断言（`:153-169`）通过真实 `ReviewerAgentFakeHarness.review`（`reviewer.py:47-64`）+ `_story_card_condition`（`reviewer.py:178-189`）实质性检查三类 story_card 阻塞条件，非 stub 直通；`review_status`/`source_question_id` 字段被 reviewer 实际读取（`reviewer.py:181,184`），证明其为功能性字段而非冗余。
- 已知非穷尽项：`_skill_id` 防御性异常路径（`story_agent.py:170-178`）未覆盖（见 P2-5，行为已正确实现）。

---

## Status Consistency：Story 状态、sprint-status、Dev Agent Record、File List、story-index 一致性

| 项 | 值 | 证据 | 一致性 |
| --- | --- | --- | --- |
| Story 文件 Status | `review` | `3-7-story-agent-fake-harness.md:7` | — |
| sprint-status.yaml | `3-7 = review` | `sprint-status.yaml:62` | 与 Story 正文一致 ✓ |
| Dev Agent Record | 完整 | `3-7-...:158-191`（Agent Model `:160`、Debug Log `:164-170`、Completion Notes `:174-180`、File List `:184-187`、Change Log `:191`） | 完整 ✓ |
| File List | 4 项全部落盘且与 git status 一致 | `3-7-...:184-187`：`story_agent.py`（新增未跟踪 ✓）、`test_story_agent_fake_harness.py`（新增未跟踪 ✓）、Story 自身（已修改 ✓）、`sprint-status.yaml`（已修改 ✓） | 一致 ✓（`git status` 证实两新文件未跟踪；未修改任何共享模块） |
| story-index.md | `3-7 = ready-for-dev`（滞后） | `story-index.md:55`、overview `:13-16` | 滞后于 Story 正文/sprint-status 的 `review`。判定为生成索引快照滞后（Story 正文与 sprint-status 已一致），不影响真实执行门禁 → P2-2 `fix-during-status-registration` |
| 台账 | 3-7 无归属 Issue；working-tree 修改为 3-6 done-registration 行 + `PHASE-ISSUE-029` 注册 | `phase-issue-ledger.md:54,117-120` | 非 3-7 产物；3-7 File List 正确未列台账 ✓ |
| 前置依赖 | `5-2`/`6-1`/`3-1`~`3-5` 全部 done，`3-6` done（平行），产物落盘，接口匹配 | `sprint-status.yaml:56-61,73,77`；`harness.py:33-34`（`AgentHarness` 接口匹配 `story_agent.py:36`）；`reviewer.py:47`（`ReviewerAgentFakeHarness.review` 接口匹配测试 `:153`）；`context/context_pack_builder.py` `ContextTaskType.STORY_CARD`（接口匹配测试 `:14`） | 一致 ✓ |

**结论**：Story 正文、`sprint-status.yaml`、Dev Agent Record、File List、前置依赖均一致；`story-index.md` 为快照滞后（P2-2，不阻塞）；台账修改非 3-7 产物。状态一致性满足 done 条件。

---

## Required Fixes：给修复代理的最小修复清单

本复审 `Verdict=PASS`，无 P0/P1 必须修复项。下列 P2 为非阻塞项，建议在 status-registration 阶段或后续处理：

1. **[P2-1, `fix-during-status-registration`]** 清理 Story Dev Notes 中 `fake_provider.py` 陈旧引用与 `epics_v2-1.md:66` 行号错引：
   - `3-7-story-agent-fake-harness.md:80`：将"复用 `superinterviewer/agents/harness.py`、`superinterviewer/agents/fake_provider.py`（3-1~3-6 已落地）"改为仅"复用 `superinterviewer/agents/harness.py`"。
   - `3-7-story-agent-fake-harness.md:136`：删除 `fake_provider.py` 行。
   - 可选：`3-7-...:11,145` 将 `epics_v2-1.md` 第 66 行更正为 `execution_graph.md:66`（排序事实不变）。
   - 实现已正确不依赖该文件，无需代码改动。
2. **[P2-2, `fix-during-status-registration`]** 随 `review -> done` 登记，将 `story-index.md:55` 的 `3-7` 状态由 `ready-for-dev` 刷新为 `done`，并更新 overview 计数（`review`/`ready-for-dev`/`done`，`story-index.md:13-16`）。
3. **[P2-3, `defer`]** 无独立 story_card content schema：保持现状（与 3-1~3-6 一致），待 `6-9` 落地 `output_schema` 时统一收口。无需当前动作。
4. **[P2-4, `fix-before-wave-closeout`]** 补齐 agent 包边界：在 `superinterviewer/agents/__init__.py` 追加 `from superinterviewer.agents.story_agent import StoryAgentFakeHarness` 与 `__all__` 条目；在 `tests/test_agents_package_exports.py` 追加 `self.assertIs(StoryAgentFakeHarness, agents.StoryAgentFakeHarness)` 断言（镜像 3-6/`PHASE-ISSUE-028` 范式）。可在 EPIC 3 Wave 收尾前或由 `3-8` 预检承接。
5. **[P2-5, `defer`]** 可选测试加固：在 `tests/test_story_agent_fake_harness.py` 补充 `_skill_id` 失败路径测试（构造 `{"skill_id": ""}`/缺失/非字符串 `skill`，断言抛 `AgentHarnessContractError`，实现 `story_agent.py:170-178` 已正确处理）。可在后续测试加固轮补齐。

---

## Status Registration Handoff：给状态登记代理的结论

- **Story Key**：`3-7-story-agent-fake-harness`
- **Review Verdict**：`PASS`
- **Done Eligibility**：`YES`
- **P0 Count**：`0`
- **P1 Count**：`0`
- **P2 Count**：`5`
- **P2 Disposition Summary**：
  - P2-1 `fake_provider.py` 陈旧引用 + `epics_v2-1.md:66` 错引（Story Dev Notes `3-7-...:80,136,11,145`）→ `fix-during-status-registration`
  - P2-2 `story-index.md` 状态快照滞后（`story-index.md:55`）→ `fix-during-status-registration`
  - P2-3 无独立 story_card content schema（与 3-1~3-6 一致，待 6-9 收口）→ `defer`
  - P2-4 `StoryAgentFakeHarness` 未加入 `agents/__init__.py` 导出与 `test_agents_package_exports.py` 断言（打破 3-6/`PHASE-ISSUE-028` 包边界约定）→ `fix-before-wave-closeout`
  - P2-5 `_skill_id` 防御性异常路径未测试（`story_agent.py:170-178`，行为已正确实现）→ `defer`
- **Blocking Codes**：无
- **Allowed Status Transition**：`review -> done`

### 登记依据

- `Verdict=PASS` 且 `Done Eligibility=YES` 且 `P0 Count=0` 且 `P1 Count=0`，满足 `Allowed Status Transition=review -> done` 硬性条件。
- 2 条 `fix-during-status-registration` P2（P2-1、P2-2）按规则不阻塞 `Done Eligibility=YES`，前提已全部满足：Story 正文（`review`）与 `sprint-status.yaml`（`review`）一致、File List 完整、Dev Agent Record 完整、测试证据完整（3/3、33/33、236/236、validate ok=true）、无 P0/P1。
- 1 条 `fix-before-wave-closeout` P2（P2-4）为包边界清洁度项，不影响当前 Story 登记 done，不影响下一个开工 Story 预检，不影响 `1-5`/`7-2`/`3-8` 集成（`3-8` 仍 blocked）。
- 2 条 `defer` P2（P2-3、P2-5）为非阻塞质量/架构项，不影响当前 Story 或后续 Story 开工/集成。
- 台账：`PHASE-ISSUE-001`（PROCESS-GATE-ALL）证据标准由本复审报告满足，保持 `OPEN`；`PHASE-ISSUE-016`/`029` 范围外；`PHASE-ISSUE-024`/`025` 已 `RESOLVED` 且 3-7 范围内子项通过，不阻断。
- done-registration 阶段应在台账 §4 追加 3-7 记录，引用本复审报告作为 `PHASE-ISSUE-001` 证据标准；并按 `3-1`~`3-6` 范式登记 `PHASE-ISSUE-024`/`025` 为"TRANSFERRED（范围内子项通过；剩余集成子项继续转入后续集成）"，不关闭残余集成子项；不得把 3-7 的真实模型切换标为完成（属 `3-8` 范围，受 `PHASE-ISSUE-016` 约束）。

> 本次复审为只读审计，未修改任何代码、schema、fixture、Story 正文、`sprint-status.yaml`、`story-index.md` 或台账。
