# Story 3-2 开工预检（Preflight）

- Story Key: `3-2-writer-agent-fake-harness`
- Preflight Time: `2026-07-05 00:30`（Asia/Shanghai）
- Mode: `read-only-audit`（除本报告外不修改任何文件）
- Auditor: `bmad-check-implementation-readiness`

## Verdict

`CONDITIONAL_GO`

可在遵守本报告"Required During Dev"与"In Scope Issues"前提下进入 `bmad-dev-story`。
不构成无条件 GO 的原因是台账中存在命中 EPIC 3（`3-1`~`3-5`）触发时序的 P2 残留项（`PHASE-ISSUE-024` / `PHASE-ISSUE-025`），按预检规则 P2 须写入执行计划并降级为 `CONDITIONAL_GO`。无 P0、无当前 Story 的 P1 阻断项。

## Story

`3-2-writer-agent-fake-harness` — WriterAgent fake harness（问题/追问/参考回答草稿）

- Story 文件: `_bmad-output/implementation-artifacts/stories/3-2-writer-agent-fake-harness.md:1`
- Story Status: `ready-for-dev`（`3-2-writer-agent-fake-harness.md:3`）
- sprint-status: `3-2-writer-agent-fake-harness: ready-for-dev`（`sprint-status.yaml:53`）
- story-index: `ready-for-dev`，"是（待两者落地）"（`story-index.md:45`）
- Control Boundary: **EXECUTION（执行）**（`3-2-writer-agent-fake-harness.md:49`）
- 硬依赖: `5-2-context-pack-builder`、`6-1-skill-loader-and-enforcement`（`3-2-writer-agent-fake-harness.md:78-79`）
- 软依赖: `0-4-agent-draft-schema`、`0-1-common-types-and-command-contracts`（`3-2-writer-agent-fake-harness.md:80`）
- 不依赖: `6-4-skill-content-question-generation-v1`（`3-2-writer-agent-fake-harness.md:81`，`104`）
- fake/real 策略: 只做 fake provider，不接入真实 OpenAI Agents SDK（`3-2-writer-agent-fake-harness.md:84-99`）
- 3-8 特殊规则: 不适用（目标 Story 为 `3-2`，非 `3-8-real-model-harness-integration`）

## Blocking Items

### P0

无。

### P1

无。当前 Story 范围内无 P1 issue。

### P2（须写入本 Story 执行计划，不阻断开工）

| Issue ID | 证据 | 归属/触发 | 处理方式 |
| --- | --- | --- | --- |
| `PHASE-ISSUE-025` | `phase-issue-ledger.md:50`（TRANSERRED）；`superinterviewer/storage/workspace_store.py:48-65`、`superinterviewer/storage/event_validation.py` | 归属 `2-1`，触发时机含 `EPIC 3（3-1~3-5）preflight、dev`（`phase-issue-ledger.md:50`） | 3-2 范围内处理方式与 3-1 一致：**不修改 `storage/`**，`WriterAgentFakeHarness` 只消费 `ContextPack` 并产出非空 `AgentDraft.source_refs`；子项 (a) 顶层未知字段拒绝、子项 (c) runtime 富化上移仍留给后续集成 Story。3-2 不直接改台账，保持 `TRANSFERRED`。 |
| `PHASE-ISSUE-024` | `phase-issue-ledger.md:49`（TRANSFERRED）；`superinterviewer/runtime/commit.py:97-105,28-50`、`tests/test_commit_domain_event.py:200-217` | 归属 `1-4`，触发时机含 `EPIC 3（3-1~3-5）集成时序`（`phase-issue-ledger.md:49`） | 3-2 范围内不触碰 `(a) StateCommitAdapter` 映射、`(d) 类型源统一`、`(f) handle_raw_command + WorkspaceStore` 事件类型映射——这些属 `1-5`/commit 路径。3-2 只产出 `AgentDraft`，不进入 commit 适配器。保持 `TRANSFERRED`，不回写。 |
| Story 内 `fake_provider.py` 未落地 | `3-2-writer-agent-fake-harness.md:66` 列出 `superinterviewer/agents/fake_provider.py`（复用或新增，与 3-1 共享）；3-1 File List 未含该文件（`3-1-planner-agent-fake-harness.md:218-220`），Glob 实测 `superinterviewer/agents/` 下无 `fake_provider.py` | 3-2 Dev Notes | Dev 须在 Dev Agent Record 记录：是新建 `fake_provider.py` 还是直接在 `writer_agent.py` 内实现 fake 判定。3-1 已用 `harness.py` + `planner_agent.py` 走"无 fake_provider.py"路径（`3-1-planner-agent-fake-harness.md:190`），建议 3-2 沿用同一风格以保持簇内一致。 |
| Story 内 follow_up 引用 `answer` 片段的契约依据偏弱 | `3-2-writer-agent-fake-harness.md:22`（AC 8）要求 follow_up 模式 `source_refs` 含 `source_type="answer"`；`contraction.md:549` 的 question source_ref policy 仅写"可引用简历/岗位片段" | 3-2 AC 8 vs `contraction.md:549` | AC 8 是对 follow_up（追问）的合理扩展（追问天然回指当前回答），与 `contraction.md:550` feedback"必须引用问题和回答"方向一致，但严格意义上超出 `contraction.md:549` 对 `question` 的明文枚举。Dev 须在 Dev Agent Record 记录该约定，并以代码层白名单 `{"resume","job","answer"}` 排除 `story_card`（`3-2-writer-agent-fake-harness.md:91`）。不阻塞。 |

### ProductDecision

无。本 Story 无产品判断项命中。`PHASE-ISSUE-011`（`6-4` 内容占位）归属 `6-4`，且 3-2 明确不依赖 `6-4`（`3-2-writer-agent-fake-harness.md:81,104`），不构成 3-2 的 ProductDecision 阻断。

## Preconditions Checked

| 前置 Story | 状态（sprint-status） | Story File List 产物证据 | 实际产物存在性 | 结论 |
| --- | --- | --- | --- | --- |
| `5-2-context-pack-builder`（硬） | `done`（`sprint-status.yaml:69`） | `superinterviewer/context/context_pack_builder.py`（5-2 File List） | Glob 确认 `superinterviewer/context/context_pack_builder.py` 存在；done-registration `_bmad-output/implementation-artifacts/audits/status/5-2-context-pack-builder-done-registration-20260704-1805.md` 存在 | PASS |
| `6-1-skill-loader-and-enforcement`（硬） | `done`（`sprint-status.yaml:73`） | `superinterviewer/skills/loader.py`、`enforcement.py`（6-1 File List） | Glob 确认 `superinterviewer/skills/loader.py`、`enforcement.py`、`reviewer_requirement.py`、`errors.py` 存在；done-registration `_bmad-output/implementation-artifacts/audits/status/6-1-skill-loader-and-enforcement-done-registration-20260704-2008.md` 存在 | PASS |
| `0-4-agent-draft-schema`（软） | `done`（`sprint-status.yaml:31`） | `superinterviewer/contracts/agent_draft.schema.json` | Glob 确认存在 | PASS |
| `0-1-common-types-and-command-contracts`（软） | `done`（`sprint-status.yaml:28`） | `superinterviewer/contracts/command.schema.json` 等 | 0-1~0-8 均为 done，契约层在位（`story-index.md:29`） | PASS |
| `3-1-planner-agent-fake-harness`（同簇 sibling，共享 `harness.py`/`fake_provider.py`） | `done`（`sprint-status.yaml:52`；`3-1-planner-agent-fake-harness.md:3`） | `superinterviewer/agents/harness.py`、`planner_agent.py`、`tests/test_planner_agent_fake_harness.py`（`3-1-planner-agent-fake-harness.md:218-220`） | Glob 确认 `harness.py`、`planner_agent.py`、`fake_harness.py` 存在；`harness.py` 含 `AgentHarness` Protocol 与 `AgentTask`（含 `skill_id` 可读，`harness.py:13-34`）；done-registration `_bmad-output/implementation-artifacts/audits/status/3-1-planner-agent-fake-harness-done-registration-20260705-0015.md` 存在 | PASS |

无 `BLOCKED_PREDECESSOR_STATUS`，无 `BLOCKED_PREDECESSOR_ARTIFACTS`。

### 3-8 特殊前置核对（不适用）

目标 Story 为 `3-2`，非 `3-8-real-model-harness-integration`，无需核对 `6-3`/`6-4`/`6-5`/`6-6` 全部 done 与 `prompt_template.md`/`output_schema.json`/fixture/`contract.json` 存在性。`3-8` 仍为 `blocked`（`sprint-status.yaml:59`），与 3-2 无关。

## Control Boundary 一致性核对（FA-INV-01 ~ FA-INV-10）

来源：`final-architecture-v1.md:251-260`。

| 不变量 | Story 3-2 对齐情况 | 证据 |
| --- | --- | --- |
| FA-INV-01 Runtime 唯一 CONTROL_PLANE | 3-2 不写 state、不决定 flow | `3-2-writer-agent-fake-harness.md:51`（不写会话历史，不调用工具，不决定流程） |
| FA-INV-02 Runtime 唯一 STATE OWNER | `WriterAgentFakeHarness` 无副作用，不写 `events.jsonl`/`state.json` | `3-2-writer-agent-fake-harness.md:25`（AC 11 不写会话历史） |
| FA-INV-03 Runtime 唯一 FLOW OWNER | 不产出 `next_state`/`transition` 等 | `3-2-writer-agent-fake-harness.md:24`（AC 10 禁止字段） |
| FA-INV-04 Agent Layer 只拥有 EXECUTION | Story Control Boundary 固定为 EXECUTION | `3-2-writer-agent-fake-harness.md:49` |
| FA-INV-05 Tool Router 只拥有 TOOL ACCESS | 3-2 不触碰 tools | `3-2-writer-agent-fake-harness.md:26`（AC 12 无 tools import） |
| FA-INV-06 Memory Layer 只拥有 MEMORY | 3-2 不触碰 storage | `3-2-writer-agent-fake-harness.md:26`（AC 12 无 storage import） |
| FA-INV-07 Policy 由 Runtime 强制，Reviewer 只返回结果 | 3-2 不实现 ReviewerAgent/ValidationGate | `3-2-writer-agent-fake-harness.md:72`（不得实现 RuntimeValidationGate 或 ReviewerAgent） |
| FA-INV-08 框架输出先降级为 AgentDraft/ToolResult/ReviewResult | fake harness 返回 `AgentDraft`（`output_type=question`） | `3-2-writer-agent-fake-harness.md:15-16`（AC 1-2） |
| FA-INV-09 events.jsonl 事实源 / state.json 快照 | 3-2 不写事实源 | `3-2-writer-agent-fake-harness.md:25`（AC 11） |
| FA-INV-10 fact_conflict 正交阻塞标记 | 3-2 不涉及 blocking_issue | `3-2-writer-agent-fake-harness.md:72`（不实现 StateGuard 逻辑） |

控制边界与 `final-architecture-v1.md` FA-INV-01~10 完全一致，无越界。

### 禁止字段与 source_ref policy 对齐

- 禁止字段清单 `next_state`/`state_change`/`transition`/`commit_intent`/`event_type`：`3-2-writer-agent-fake-harness.md:24,59` 与 `contraction.md:128-136`、`mvp_execution_design.md:118` 完全一致。
- source_ref policy：`contraction.md:549` "question 可引用简历/岗位片段"；3-2 白名单 `{"resume","job","answer"}` 排除 `story_card`（`3-2-writer-agent-fake-harness.md:91`），是对 `contraction.md:24` 9 值 `source_type` 枚举的**收紧**（不与契约冲突，且呼应 `mvp_execution_design.md:111` WriterAgent"不主动引用故事库"）。follow_up 追加 `answer` 见 P2 表第 4 行。

## Ledger Findings

台账范围筛选：归属 `3-2` 或 `PROCESS-GATE-ALL` 或触发时机含 EPIC 3 preflight 的问题。

| Issue ID | 归属 | 状态 | 是否命中 3-2 | 影响 |
| --- | --- | --- | --- | --- |
| `PHASE-ISSUE-001` | `PROCESS-GATE-ALL` | `OPEN`（`phase-issue-ledger.md:26`） | 仅 `done registration` 触发，preflight 阶段不阻断 | 不阻断开工；本轮不写 done registration |
| `PHASE-ISSUE-024` | `1-4`（TRANSFERRED 至 EPIC 3/1-5/2-1/2-2） | `TRANSFERRED`（`phase-issue-ledger.md:49`） | 触发时机含 EPIC 3 集成时序 | P2，见 Blocking Items 表 |
| `PHASE-ISSUE-025` | `2-1`（TRANSFERRED 至 5-1/EPIC 3） | `TRANSFERRED`（`phase-issue-ledger.md:50`） | 触发时机含 EPIC 3 preflight、dev | P2，见 Blocking Items 表 |
| `PHASE-ISSUE-011` | `6-4` | `OPEN`（`phase-issue-ledger.md:36`） | 3-2 明确不依赖 6-4 | 不阻断 3-2；仅阻塞 `3-8` |
| `PHASE-ISSUE-018` | `3-5` | `OPEN`（`phase-issue-ledger.md:43`） | 不归属 3-2 | 不阻断 3-2 |

无 P0、无当前 Story 的 P1。

## In Scope Issues

以下为本预检在 3-2 范围内发现、Dev 必须在本 Story 处理或记录的事项：

1. **`PHASE-ISSUE-025`（P2，TRANSFERRED）**：3-2 不得修改 `superinterviewer/storage/`；须保证 `WriterAgentFakeHarness` 产出非空 `AgentDraft.source_refs`，且 `agents/` 新增文件不 import `storage/`/`tools/`/`runtime/`。在 Dev Agent Record 记录 3-2 范围内证据；子项 (a)/(c) 仍留后续集成。
2. **`PHASE-ISSUE-024`（P2，TRANSFERRED）**：3-2 不得触碰 `commit.py` 的 `StateCommitAdapter` 映射、类型源统一、`handle_raw_command + WorkspaceStore` 事件类型映射；只产出 `AgentDraft`，不进入 commit 路径。
3. **`fake_provider.py` 落地决策（Story 内 P2）**：3-1 未创建 `fake_provider.py`，3-2 Dev Notes 把它列为"复用或新增"。Dev 须在 Dev Agent Record 明确：新建该文件或在 `writer_agent.py` 内联实现。建议与 3-1 风格一致（不新建 `fake_provider.py`，直接在 `writer_agent.py` 内实现 fake 判定与硬编码骨架）。
4. **follow_up `answer` source_ref 约定（Story 内 P2）**：AC 8 的 follow_up 含 `source_type="answer"` 超出 `contraction.md:549` 对 question 的明文枚举，须在 Dev Agent Record 记录该约定及其与 `contraction.md:550` feedback policy 的一致性。
5. **模式判定字段约定（AC 3，Story 内已授权）**：AC 3 允许 Dev 自行约定 `context.question_mode` 或从 context 是否携带"当前问题/当前回答"推断。Dev 须在 Dev Agent Record 记录最终采用的字段路径与判定逻辑。

## Out of Scope Issues

以下台账 issue 不归属 3-2，本预检不要求 3-2 处理，仅作记录：

- `PHASE-ISSUE-018`（归属 `3-5`）：ReviewerAgent 三态可观察样例，3-2 不实现 ReviewerAgent。
- `PHASE-ISSUE-011`/`012`/`013`/`014`/`015`/`016`（归属 `6-4`~`6-9`）：Skill 内容占位，3-2 不依赖任何 Skill 内容 Story。
- `PHASE-ISSUE-009`（归属 `4-1`）：ToolPolicyEngine 白名单，3-2 不触碰 tools。
- `PHASE-ISSUE-007`/`019`（归属 `7-1`）：CLI 文案与样张，3-2 不触碰 CLI。
- `PHASE-ISSUE-020`/`021`/`022`/`023`（归属 `0-1`/`1-3`/`1-4`，fix-before-wave-closeout 或 transferred 至 1-5/4-1）：与 3-2 无直接作用面。

## Required During Dev

进入 `bmad-dev-story` 后必须遵守：

1. **文件位置**：新增 `superinterviewer/agents/writer_agent.py`；复用 `superinterviewer/agents/harness.py`（已含 `AgentHarness` Protocol 与 `AgentTask`，`harness.py:13-34`）；不得新增/修改 `storage/`、`tools/`、`runtime/` 下实现文件（`3-2-writer-agent-fake-harness.md:62-67`）。
2. **接口签名**：`WriterAgentFakeHarness.run(task, context, skill) -> AgentDraft`，与 3-1 共享同一 `AgentHarness` 抽象（`3-2-writer-agent-fake-harness.md:15`，AC 1）。
3. **固定字段**：`agent_id="WriterAgent"`、`output_type="question"`、`schema_version="agent_draft.v1"`、`confidence="medium"`、`source_type` 白名单 `{"resume","job","answer"}`（绝不含 `story_card`）（`3-2-writer-agent-fake-harness.md:88-93`）。
4. **禁止字段防御性扫描**：递归扫描返回的 `AgentDraft`，不得出现 `next_state`/`state_change`/`transition`/`commit_intent`/`event_type`（AC 10）。
5. **静态 import 检查**：新增代码不得 import `storage/`/`tools/`/`runtime/`（AC 12）。
6. **单元测试**：至少覆盖 AC 2-11，`initial`/`follow_up` 两组 fixture 驱动；标准库 `unittest`，禁新依赖（`3-2-writer-agent-fake-harness.md:107-117`）。
7. **台账处理**：本 Story 推进到 `review` 前不触发 `done registration`，`PHASE-ISSUE-001` 保持 `OPEN`；`PHASE-ISSUE-024`/`025` 保持 `TRANSFERRED`，仅在 Dev Agent Record 写明 3-2 范围内证据，不直接改台账（与 3-1 处理方式一致，`3-1-planner-agent-fake-harness.md:187-190`）。
8. **Dev Agent Record**：记录第 5 项"模式判定字段约定"、第 3 项"fake_provider.py 决策"、第 4 项"follow_up answer 约定"。

## Files Read

- `_bmad-output/implementation-artifacts/stories/3-2-writer-agent-fake-harness.md`
- `_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md`
- `_bmad-output/implementation-artifacts/stories/story-index.md`
- `_bmad-output/implementation-artifacts/sprint-status.yaml`
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md`
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md`
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md`
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md`
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md`
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_contract_binding.md`
- `_bmad-output/implementation-artifacts/stories/3-1-planner-agent-fake-harness.md`（前置 sibling Dev Agent Record / File List 证据）
- `_bmad-output/implementation-artifacts/audits/status/3-1-planner-agent-fake-harness-done-registration-20260705-0015.md`
- `superinterviewer/agents/harness.py`（核对 `AgentHarness` Protocol 与 `AgentTask.skill_id` 可读）
- Glob 实测：`superinterviewer/agents/*.py`、`superinterviewer/context/*.py`、`superinterviewer/skills/*.py`、`superinterviewer/contracts/agent_draft*.json`、`tests/test_*planner*.py`、`_bmad-output/implementation-artifacts/audits/status/*5-2*done*`、`*6-1*done*`、`_bmad-output/implementation-artifacts/audits/preflight/3-2*`（确认无既有 3-2 preflight，无 `writer_agent.py`）

## Evidence

所有证据使用 `file_path:line_number`：

- Story Status: `3-2-writer-agent-fake-harness.md:3`（`ready-for-dev`）
- sprint-status: `sprint-status.yaml:53`（`3-2-writer-agent-fake-harness: ready-for-dev`）
- story-index: `story-index.md:45`（`ready-for-dev`，"是（待两者落地）"）
- Control Boundary: `3-2-writer-agent-fake-harness.md:49`（EXECUTION）
- 硬依赖 5-2: `3-2-writer-agent-fake-harness.md:78`；`sprint-status.yaml:69`（done）；`superinterviewer/context/context_pack_builder.py`（Glob 实测存在）
- 硬依赖 6-1: `3-2-writer-agent-fake-harness.md:79`；`sprint-status.yaml:73`（done）；`superinterviewer/skills/loader.py`（Glob 实测存在）
- 软依赖 0-4: `3-2-writer-agent-fake-harness.md:80`；`sprint-status.yaml:31`（done）；`superinterviewer/contracts/agent_draft.schema.json`（Glob 实测存在）
- 不依赖 6-4: `3-2-writer-agent-fake-harness.md:81,104`
- 共享 harness: `3-1-planner-agent-fake-harness.md:218`；`superinterviewer/agents/harness.py:13-34`（`AgentTask` 含 `skill_id`，`AgentHarness.run` 签名）
- 3-1 done: `3-1-planner-agent-fake-harness.md:3`；`sprint-status.yaml:52`；`_bmad-output/implementation-artifacts/audits/status/3-1-planner-agent-fake-harness-done-registration-20260705-0015.md:1-11`
- FA-INV-04/08: `final-architecture-v1.md:254,258`
- AgentHarness 签名: `mvp_execution_design.md:87-88`
- WriterAgent 输出边界: `mvp_execution_design.md:111`
- AgentDraft 禁止字段: `contraction.md:128-136`
- source_ref policy（question）: `contraction.md:549`
- source_type 9 值枚举: `contraction.md:24`
- FORBIDDEN DEPENDENCIES（agents 不 import runtime/storage/tools）: `execution_graph.md:154`
- 台账 PHASE-ISSUE-024: `phase-issue-ledger.md:49`
- 台账 PHASE-ISSUE-025: `phase-issue-ledger.md:50`
- 台账 PHASE-ISSUE-001: `phase-issue-ledger.md:26`
- 3-8 仍 blocked: `sprint-status.yaml:59`
- writer_agent.py 未存在：Glob `superinterviewer/agents/writer_agent.py` 返回 `No files found`
- fake_provider.py 未存在：Glob `superinterviewer/agents/*.py` 仅返回 `fake_harness.py`、`harness.py`、`planner_agent.py`

## Execution Advice

**允许进入 `bmad-dev-story`**，结论为 `CONDITIONAL_GO`。

理由：
1. 前置硬依赖 `5-2`、`6-1` 均为 `done` 且实际产物（`context_pack_builder.py`、`skills/loader.py`）与 done-registration 报告齐备；软依赖 `0-4`、`0-1` 均为 `done`；同簇 sibling `3-1` 已 done 并落地共享 `harness.py`（含 `AgentTask.skill_id` 可读）。
2. 控制边界与 FA-INV-01~10 完全一致，禁止字段清单与 `contraction.md` 一致，`source_type` 白名单是对契约枚举的收紧（不冲突）。
3. 无 P0、无当前 Story 的 P1；台账命中的 `PHASE-ISSUE-024`/`025` 均为 P2 TRANSFERRED，3-2 范围内只需遵守"不越界"即可，无须改台账。
4. `3-8` 特殊规则不适用；`6-4` 内容占位不阻断 3-2。

进入 `bmad-dev-story` 时须把本报告"In Scope Issues"第 1-5 项与"Required During Dev"全部写入执行计划，并在 Dev Agent Record 回写以下约定：模式判定字段路径、`fake_provider.py` 是否新建、follow_up `answer` source_ref 约定、3-2 范围内对 `PHASE-ISSUE-024`/`025` 的"不越界"证据。

本 Story 推进到 `review` 后，`done registration` 阶段须再核对 `PHASE-ISSUE-001` 证据标准（参照 3-1 done-registration 模式）。
