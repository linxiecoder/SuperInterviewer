# Code Review：7-2-session-interaction-loop-integration

- 审计对象：`_bmad-output/implementation-artifacts/stories/7-2-session-interaction-loop-integration.md`
- 工作区：`D:\Code\SuperInterviewer`
- baseline_commit：`8f507dfa7c3eb83ac564a6aa85c962942b0ba2ab`（7-1 done 基线）
- 审计时间：2026-07-06 21:23
- 审计模式：只读（未修改任何实现/测试/Story/台账文件；本报告为唯一产物）
- 审计员：bmad-code-review

> 说明：baseline `8f507dfa` 早于 `1-5-runtime-gap-repair`（commit `c669039`）。因此 `git diff 8f507dfa` 会把 gap-repair 已提交的 `runtime.py`/`runtime_support.py`/`test_runtime_gap_repair.py` 一并显示。本审计已区分：7-2 实际改动仅为工作区未提交的 `superinterviewer/cli/renderer.py`、`superinterviewer/cli/session_loop.py`、`tests/test_cli_shell_fake_runtime.py`（M）与新增 `tests/test_session_interaction_loop_integration.py`（??）。7-2 未修改 `runtime.py`/`runtime_support.py`（符合 AC 与 Dev Notes“不得修改 runtime.py”）。

---

## Verdict：PASS

## Done Eligibility：YES

## Done Blockers：无

- P0 Count：0
- P1 Count：0
- P2 Count：3
- Blocking Codes：无

---

## P0：必须阻塞 done 的问题

无。

---

## P1：必须修复后才能 done 的问题

无。

---

## P2：可后续处理但需记录的问题

### P2-1：renderer 的 FR-8 状态模板与真实 Runtime `allowed_actions` 在 4/5 状态下解耦；AC3 测试未校验 `allowed_actions` 一致性

- 现象（实测探针，只读运行）：
  - `fact_conflict` 场景下 `/menu`：`state_decision=ReadOnly`，`allowed_actions=[('exit','exit')]`，`next_actions=['end_session']`；但 renderer 模板（`superinterviewer/cli/renderer.py:45-47`）展示 `(handle_conflict, view_evidence, end_session)`。
  - `in_progress` / `pending_report` / `completed` 场景下 `/menu`：`state_decision=ReadOnly`，`allowed_actions=[('exit','exit')]`；renderer 模板（`renderer.py:54-63`）分别展示 6 / 3 / 4 个动作。
  - 仅 `no_active` 的 `allowed_actions=[view_history, view_story_library, exit]` 与 renderer 模板（`renderer.py:51-53`）一致。
- 根因：真实 Runtime 的 `allowed_actions` 由 `_actions(decision)` 产生（`superinterviewer/runtime/runtime_support.py:137-150`），对只读 `/menu` 命令 `StateDecision=ReadOnly` → `allowed_actions=[exit]`，是“命令级 StateGuard 过滤子集”；而 renderer 按 `lifecycle_state`/`blocking_issue`（`renderer.py:49,45`）选择 FR-8 状态模板，是“状态级展示模板”。7-1 的 `fake_runtime` 把 `allowed_actions` 当作状态级模板（如 `success_fact_conflict_narrowed.json` 的 `allowed_actions=[view_evidence, handle_conflict, end_session]`），与 renderer 模板一致；真实 Runtime 把 `allowed_actions` 实现为命令级子集，二者语义不一致。0-8 schema（`superinterviewer/contracts/cli_view_model.schema.json:198-201`）只要求 `label` 为非空字符串、`allowed_actions` 为数组，未规定其必须等于 FR-8 状态模板。
- 对 7-2 的影响：renderer 模板展示的动作并非来自真实 Runtime 的 `allowed_actions`（4/5 状态下 Runtime 只回 `[exit]`）。渲染出的 `/menu` 仍满足 FR-8 五条展示规则（`prd-rewritten-v2.1.md:191-201`），故 AC3 在“渲染结果”层面满足；但 AC3 测试 `test_menu_renders_real_runtime_state_matrix`（`tests/test_session_interaction_loop_integration.py:105-149`）只断言渲染文本中特定中文 label 的出现/缺失，未断言“渲染动作集合 == Runtime `allowed_actions`”，因此即便 Runtime `allowed_actions` 为空或漂移，该测试仍会通过——存在测试保真度缺口。
- 是否违反 FA-INV：不构成违反。renderer 读取 Runtime 返回的 `lifecycle_state`/`blocking_issue`（`renderer.py:151,160`）选择 FR-8 模板，并未自行判定会话状态或流程走向；`allowed_actions` 的“命令级子集”语义与 FR-8“状态级菜单模板”是两个不同语义层，渲染展示不等于控制决策，实际命令提交仍由 Runtime StateGuard 决定。FA-INV-01/03 未被违反。
- 归属与可修性：跨 7-1（renderer 模板设计）与 1-5/gap-repair（Runtime `allowed_actions` 命令级语义）的设计模糊，7-2 仅暴露而无法修复——AC2 要求 renderer 零改动复用、Dev Notes 明确“不得修改 `runtime.py`”。7-2 的 AC3 在字面意义上已满足。
- 处理结论：`fix-before-integration`。在真实用户集成前需明确 `allowed_actions` 的语义（状态级 FR-8 模板 vs 命令级 StateGuard 子集），并据此或修 Runtime `allowed_actions` 使其在 `/menu` 下回出 FR-8 状态动作集、或显式记录“renderer 以 FR-8 模板为准、`allowed_actions` 为命令级”的架构决策，同时加强 AC3 测试以校验渲染动作与 `allowed_actions` 的一致性（或显式断言二者解耦的预期）。不阻塞 7-2 登记 done。

### P2-2：`run_session_loop` 未处理 `ParseError`，单条非法输入会终止整个交互循环；缺失败路径测试

- 现象：`superinterviewer/cli/session_loop.py:16-23` 的 `run_session_loop` 直接调用 `run_cli_step` → `parse_raw_command`，parser 对未知输入抛 `ParseError`（`superinterviewer/cli/parser.py:56-57,82,102`），loop 无 try/except，首条非法输入即崩溃退出。
- 与 Task 1.2 的关系：Task 1.2 要求“补全为真正可持续运行的 REPL 式循环”。当前 loop 对合法输入可持续直到 `/exit`（`session_loop.py:22-23`），但对非法输入不具备韧性。AC1–AC9 均未要求输入错误处理，测试也只用合法输入（通过）。
- 审计维度命中：测试质量“失败路径”覆盖缺失（`tests/test_session_interaction_loop_integration.py` 无非法输入用例）。
- 处理结论：`fix-before-integration`。属 7-2 真实交互循环的健壮性项，不影响任何 AC、不影响下一个 Story 开工预检/前置产物/接口契约，不阻塞 7-2 登记 done；建议在真实用户集成前补 `ParseError` 兜底渲染与对应失败路径测试。

### P2-3：`story-index.md` 状态快照滞后（7-2 仍标 `in-progress`，应为 `review`）

- 现象：`_bmad-output/implementation-artifacts/stories/story-index.md:16` 与 `:68` 将 `7-2-session-interaction-loop-integration` 标为 `in-progress` 并附“命中 `BLOCKED_UPSTREAM_RUNTIME_GAP`”旧因；而 Story 正文（`7-2-...md:7` `Status: review`）与 `sprint-status.yaml:87`（`7-2-session-interaction-loop-integration: review`）均已为 `review`，二者一致。
- 判定：`story-index.md` 文件头自声明“只做索引与状态展示，不修改任何 EPIC/Contract/Story 正文”（`story-index.md:4`），仅为生成索引快照滞后，非执行门禁。按硬性规则，此类快照滞后必须分类为 `fix-during-status-registration`，不得分类为 `fix-before-next-story`。
- 处理结论：`fix-during-status-registration`。状态登记代理在登记时同步索引即可，不阻塞 `Done Eligibility：YES`。

---

## P2 Disposition

| P2 | 标题 | 分类 |
| --- | --- | --- |
| P2-1 | renderer FR-8 状态模板与真实 Runtime `allowed_actions` 在 4/5 状态解耦；AC3 测试未校验 `allowed_actions` 一致性 | `fix-before-integration` |
| P2-2 | `run_session_loop` 未处理 `ParseError`，缺失败路径测试 | `fix-before-integration` |
| P2-3 | `story-index.md` 状态快照滞后（7-2 标 `in-progress`） | `fix-during-status-registration` |

- 未分类 P2：无。
- `fix-during-status-registration`（P2-3）不阻塞 `Done Eligibility：YES`（Story 正文、`sprint-status.yaml`、File List、Dev Agent Record、测试证据、P0/P1 均满足 done 条件）。
- `fix-before-integration`（P2-1、P2-2）影响 7-2 真实集成相关项，但不影响当前 Story 登记 done。

---

## AC Trace Matrix

| AC | 结论 | 代码证据 | 测试证据 |
| --- | --- | --- | --- |
| AC1 真实 Runtime 替换 | 满足 | `superinterviewer/cli/session_loop.py:7`（`from superinterviewer.runtime.runtime import SuperInterviewerRuntime`）、`:13`（`runtime.handle_raw_command(raw_command)`）；不再 import `fake_runtime`；diff 确认移除 `RuntimeHandler` Protocol 与 `handle_raw_command` 默认值 | `tests/test_session_interaction_loop_integration.py:51-63`（注入真实 Runtime，落盘 `session_created`）、`:82-91`（静态断言源码含 `SuperInterviewerRuntime`、不含 `superinterviewer.cli.fake_runtime`/`WorkspaceStore`/`append_event`/`rebuild_state`） |
| AC2 parser/renderer 零改动复用（最小必要调整已记录） | 满足 | `parser.py` diff 为空（零改动）；`renderer.py` 仅两处最小调整：`DEFAULT_ACTION_LABELS`+`_action_label` 机器名回退（`renderer.py:14-28,135-142`）与 no_active `view_history` 字典顺序修正（`renderer.py:53`）；`_reject_forbidden`（`renderer.py:41,206-229`）与状态收窄（`renderer.py:45-47`）未放宽；差异原因已记 Dev Agent Record（`7-2-...md:213,193`）；真实 Runtime 按设计回机器名 label（`runtime_support.py:140-149`、`runtime.py:334-336`），0-8 schema 允许（`cli_view_model.schema.json:198-201`） | `tests/test_cli_shell_fake_runtime.py` 14/14 OK（7-1 接口未破坏）；`tests/test_session_interaction_loop_integration.py:105-149`（真实机器名 label 经回退仍渲染 FR-8 中文文案） |
| AC3 `/menu` 五种状态真实闭环 | 满足（渲染层面） | `renderer.py:39-66`（状态感知菜单模板） | `tests/test_session_interaction_loop_integration.py:105-149`：用真实命令序列驱动 no_active/in_progress/pending_report/completed/fact_conflict 五态，断言 FR-8 文案；`:149` 断言 `read_state(workspace)["blocking_issue"]=="fact_conflict"`。注：测试未校验 `allowed_actions` 一致性，见 P2-1 |
| AC4 `/done` 真实提交结束意图 | 满足 | `session_loop.py:10-13`（CLI 只提交 `RawCommand`，无“能否结束”判断） | `tests/test_session_interaction_loop_integration.py:176-195`（`/done` 后 `lifecycle_state==pending_report`，由 Runtime/StateGuard 决定）；`:125-127` |
| AC5 多行回答真实闭环 | 满足 | `parser.py:83-84`（多行 → `submit_answer`）；`session_loop.py:12`（CLI 只生成 `RawCommand`） | `tests/test_session_interaction_loop_integration.py:176-193`（多行 → `session_created,answer_submitted,feedback_generated,session_ended`）；`:209-242`（`conflict_detected` 路径） |
| AC6 `/exit` 真实不修改状态 | 满足 | `session_loop.py:22-23`（`/exit` 后 return，不写状态） | `tests/test_session_interaction_loop_integration.py:244-261`（`/exit` 前后事件 id 与 state 全等）；`:197-207`（同上） |
| AC7 端到端真实闭环冒烟 | 满足 | `session_loop.py:10-23` | `tests/test_session_interaction_loop_integration.py:151-174`（create→answer→done→report→completed，事件序列与 `state.json` 一致）；`:209-242`（含 conflict→resolve→done→report 全链路） |
| AC8 CLI 不得直接访问 EventStore | 满足 | `session_loop.py` 仅 import `runtime`/`parser`/`renderer`；`renderer.py`/`parser.py`/`fake_runtime.py` 均无 storage/Memory/StateGuard 引用 | `tests/test_session_interaction_loop_integration.py:82-103`（静态边界断言，覆盖 parser/renderer/session_loop）；`tests/test_cli_shell_fake_runtime.py` `CliBoundaryTests`（storage/agents/tools 等禁入，session_loop 例外允许 import runtime）；实测 `rg storage|MemoryReadAdapter|WorkspaceStore|append_event|rebuild_state|StateGuard|agents|tools|skills|context superinterviewer/cli` 无匹配 |
| AC9 fake Runtime 保留用于回归测试 | 满足 | `superinterviewer/cli/fake_runtime.py` 存在且未被删除（`:30-49` `handle_raw_command` fake、`:52-65` `sample_view_model`） | `tests/test_cli_shell_fake_runtime.py` 14/14 OK（独立于真实 Runtime 通过） |

---

## Boundary Check

| 不变量 | 结论 | 证据 |
| --- | --- | --- |
| FA-INV-01 Runtime 唯一 CONTROL_PLANE | 未违反 | CLI 与 Runtime 唯一交互为 `handle_raw_command`（`session_loop.py:13`）；renderer 读取 Runtime 返回的 `lifecycle_state`/`blocking_issue` 选择 FR-8 模板，未自行判定状态/流程 |
| FA-INV-02 Runtime 唯一 STATE OWNER | 未违反 | `cli/` 无 `append_event`/`rebuild_state`/state 写入（边界扫描无匹配；`session_loop.py:22-23` 仅 return） |
| FA-INV-03 Runtime 唯一 FLOW OWNER | 未违反 | `/done` 仅提交结束意图，是否进入 `pending_report` 由 Runtime 决定（`test:185-195`）；renderer 模板为 FR-8 展示，非流程决策 |
| FA-INV-04 Agent Layer 只拥有 EXECUTION | 未违反 | `cli/` 不 import `agents`（边界扫描无匹配） |
| FA-INV-05 Tool Router 只拥有 TOOL ACCESS | 未违反 | `cli/` 不 import `tools`（边界扫描无匹配） |
| FA-INV-06 Memory Layer 只拥有 MEMORY | 未违反 | `cli/` 不 import `MemoryReadAdapter`/`context`（边界扫描无匹配） |
| FA-INV-07 Policy 由 Runtime 强制 | 未违反 | CLI 不做 policy；renderer 不放宽禁止字段校验（`renderer.py:41,206-229`） |
| FA-INV-08 框架输出先降级为 AgentDraft/ToolResult/ReviewResult | 未违反 | CLI 只消费 Runtime 产出的 `CliViewModel` |
| FA-INV-09 events.jsonl 事实源、state.json 可重建快照 | 未违反 | CLI 不直接读 `events.jsonl`/`state.json`，只通过 Runtime 只读视图获取摘要（AC8） |
| FA-INV-10 `fact_conflict` 正交阻塞标记 | 未违反 | renderer 将 `blocking_issue` 与 `lifecycle_state` 分离处理（`renderer.py:44-47` 先判 `fact_conflict` 再 match `lifecycle_state`），未当作第四态 |

fake/stub/real 策略：7-2 按要求接入 **real** `SuperInterviewerRuntime.handle_raw_command`（`session_loop.py:7,13`），未用 fake 冒充 real；`fake_runtime.py` 保留用于 7-1 单元测试隔离（AC9）。分层测试策略落实：7-1 fake 单测 14/14 + 7-2 真实集成 9/9 并存。

---

## Test Evidence

| 命令 | 结果 |
| --- | --- |
| `python -B -m unittest tests.test_session_interaction_loop_integration -v` | Ran 9 tests — OK（9/9） |
| `python -B -m unittest tests.test_cli_shell_fake_runtime -v` | Ran 14 tests — OK（14/14，AC9 回归） |
| `python -B -m unittest discover -s tests -p "test_*.py" -q` | Ran 224 tests — OK（224/224 全量回归） |
| `python -B -m superinterviewer.contracts.validate` | `ok=True` |
| 边界扫描 `rg "superinterviewer\.storage|MemoryReadAdapter|WorkspaceStore|append_event|rebuild_state|StateGuard|superinterviewer\.agents|superinterviewer\.tools|superinterviewer\.skills|superinterviewer\.context" superinterviewer/cli` | No matches found |
| 只读探针（5 态 `/menu` 真实 `allowed_actions`） | no_active=[view_history,view_story_library,exit]；in_progress/pending_report/completed/fact_conflict 均为 [exit]（见 P2-1） |

Dev Agent Record 关键声明复核：9/9、14/14、224/224、`ok=true`、边界扫描无匹配、`fake_runtime.py` 保留——均独立复现一致。

---

## Status Consistency

| 项 | 值 | 一致性 |
| --- | --- | --- |
| Story 正文 Status | `review`（`7-2-...md:7`） | — |
| `sprint-status.yaml` | `7-2-session-interaction-loop-integration: review`（`:87`） | 与正文一致 ✓ |
| Dev Agent Record | `Result: READY_FOR_REVIEW`（`7-2-...md:211`） | 与正文一致 ✓ |
| File List | `session_loop.py`、`renderer.py`、`test_cli_shell_fake_runtime.py`、`test_session_interaction_loop_integration.py`（`7-2-...md:228-231`） | 与实际 7-2 改动一致 ✓（`M renderer.py`、`M session_loop.py`、`M test_cli_shell_fake_runtime.py`、`?? test_session_interaction_loop_integration.py`；`runtime.py`/`runtime_support.py`/`test_runtime_gap_repair.py` 属 gap-repair 已提交改动，非 7-2） |
| `story-index.md` | `7-2 = in-progress`（`:16,:68`，附 `BLOCKED_UPSTREAM_RUNTIME_GAP` 旧因） | **滞后**（正文与 sprint 均为 `review`）→ P2-3 `fix-during-status-registration` |
| 前置依赖 | `7-1=done`（`sprint-status.yaml:86`，复审 PASS `7-1-cli-shell-fake-runtime-review-20260706-1506.md`）、`1-5-runtime-full-closed-loop=done`（`:43`）、`1-5-runtime-gap-repair=done`（`:44`，复审 PASS `1-5-runtime-gap-repair-review-20260706-2008.md`） | 前置全部 done 且复审 PASS ✓ |
| 接口匹配 | Task 0.2：`SuperInterviewerRuntime.handle_raw_command(raw: RawCommand) -> CliViewModel` 为真实实例方法；`session_loop.py:13` 调用 `runtime.handle_raw_command(raw_command)` | 签名匹配 ✓ |
| 上游缺口 | 历史 `BLOCKED_UPSTREAM_RUNTIME_GAP`（conflict_detected 编排 + 无活跃只读视图）已由 `1-5-runtime-gap-repair` 修复并 done；实测 `_no_active_view`（`runtime.py:331-348`）存在、`conflict_detected` 在 e2e 测试中落盘（`test:233`） | 缺口真实关闭，7-2 未用 CLI workaround 伪造 ✓ |

---

## Ledger Issue Review

| Issue ID | 归属 | 触发时机 | Story 处理 | 证据 | 是否允许进 done | 台账建议 |
| --- | --- | --- | --- | --- | --- | --- |
| `PHASE-ISSUE-001` | `PROCESS-GATE-ALL` | 每个 Story 的 `done registration` | Dev Agent Record 正确识别并分类为 `DEFERRED_NON_BLOCKING`（`7-2-...md:180-182,206,222`）：仅约束后续 `review -> done` 登记，不阻塞 dev/review；本次 dev/review 未声称关闭，仅要求登记时引用复审 `PASS`/`Done Eligibility=YES`/`Allowed Status Transition=review -> done` 证据标准 | 本审计即提供该证据标准：`Verdict：PASS`、`Done Eligibility：YES`、`Allowed Status Transition：review -> done`、`P0=0`、`P1=0` | 允许（该 Issue 触发时机为 done-registration，非 review；本 review 已产出证据标准） | 保持 `OPEN`；done-registration 时引用本审计 `PASS`/`Done Eligibility=YES`/`Allowed Status Transition=review -> done` 作为 7-2 证据标准 |
| 历史 `BLOCKED_UPSTREAM_RUNTIME_GAP`（非正式台账 ID） | 7-2 内部阻塞诊断 | 7-2 dev | 已由 `1-5-runtime-gap-repair`（done，commit `c669039`）在 Runtime 层修复；7-2 本次仅做 CLI 接线与真实链路验证，未修改 `runtime.py`，未用 CLI 伪造 `fact_conflict`/`pending_report`/`completed` | `1-5-runtime-gap-repair` done 登记（`sprint-status.yaml:44`）、复审 PASS（`1-5-runtime-gap-repair-review-20260706-2008.md`）；实测 `_no_active_view` 与 `conflict_detected` 闭环在位 | 允许 | 无需台账动作（属 Story 内部诊断，已随 gap-repair 关闭） |

台账未发现归属 7-2 的其它 `OPEN`/`IN_PROGRESS` 阻断问题。`PHASE-ISSUE-002`~`028` 均归属其它 Story 或已 `RESOLVED`，与 7-2 无关，标 `OUT_OF_SCOPE`，不要求 7-2 修。

---

## Required Fixes

给修复代理的最小修复清单（均非阻塞 7-2 登记 done，按 P2 分类执行）：

1. **P2-3（`fix-during-status-registration`，状态登记阶段处理）**：同步 `story-index.md` 中 `7-2-session-interaction-loop-integration` 状态由 `in-progress` 改为 `review`/`done`，并移除“命中 `BLOCKED_UPSTREAM_RUNTIME_GAP`”旧因说明。
2. **P2-1（`fix-before-integration`，真实用户集成前处理）**：明确 `allowed_actions` 语义（状态级 FR-8 模板 vs 命令级 StateGuard 子集）。可选：(a) 在 Runtime `/menu` 只读视图回出 FR-8 状态动作集，使 `allowed_actions` 与 renderer 模板一致；或 (b) 显式记录“renderer 以 FR-8 模板为准、`allowed_actions` 为命令级”的架构决策。同时加强 `test_menu_renders_real_runtime_state_matrix`，断言渲染动作集合与 `allowed_actions` 的预期关系（一致或显式解耦）。
3. **P2-2（`fix-before-integration`，真实用户集成前处理）**：`run_session_loop` 增加 `ParseError`（及其它 CLI 层异常）兜底渲染并继续循环；补失败路径测试（非法输入不崩溃、给出可读错误后续行）。

---

## Status Registration Handoff

- Story Key：7-2-session-interaction-loop-integration
- Review Verdict：PASS
- Done Eligibility：YES
- P0 Count：0
- P1 Count：0
- P2 Count：3
- P2 Disposition Summary：
  - P2-1（renderer FR-8 状态模板与真实 Runtime `allowed_actions` 在 4/5 状态解耦；AC3 测试未校验 `allowed_actions` 一致性）→ `fix-before-integration`
  - P2-2（`run_session_loop` 未处理 `ParseError`，缺失败路径测试）→ `fix-before-integration`
  - P2-3（`story-index.md` 状态快照滞后，7-2 标 `in-progress`）→ `fix-during-status-registration`
- Blocking Codes：无
- Allowed Status Transition：review -> done

登记前置确认：
- `PHASE-ISSUE-001`（PROCESS-GATE-ALL）：本审计 `PASS`/`Done Eligibility=YES`/`Allowed Status Transition=review -> done` 即为 done-registration 应引用的证据标准；登记时在台账 `完成证据` 追加 7-2 条目并保持 Issue `OPEN`（跨 Story 门禁属性）。
- `story-index.md` 同步（P2-3）在状态登记阶段一并处理。
- P2-1、P2-2 登记为 `fix-before-integration` 跟踪项，不阻塞本次 `review -> done`。
