# Preflight 检查报告：7-2-session-interaction-loop-integration

- 检查时间：2026-07-06 15:33
- 检查类型：单 Story 开工预检（只读审计，除本报告外不修改任何文件）
- 目标 Story：`_bmad-output/implementation-artifacts/stories/7-2-session-interaction-loop-integration.md`
- 工作区：`D:\Code\SuperInterviewer`
- 当前分支：`codex-1-5-real-eventstore-regression`

---

## Verdict：GO

## Story：7-2-session-interaction-loop-integration

## Blocking Items：无

- P0：无
- P1：无
- P2：无
- ProductDecision：无

> 说明：台账中无任何 OPEN 问题归属 `7-2-session-interaction-loop-integration`；唯一与全流程相关的 `PHASE-ISSUE-001` 为 `PROCESS-GATE-ALL`，其阻断规则明确只阻塞 `done registration`，不阻塞 dev 开工（见下文 Ledger Findings）。

---

## Preconditions Checked（前置 Story 状态与产物证据）

### 前置 1：`7-1-cli-shell-fake-runtime`（硬性依赖 1，Story 7-2:93）

| 项 | 结论 | 证据 |
| --- | --- | --- |
| sprint-status 状态 | `done` | `_bmad-output/implementation-artifacts/sprint-status.yaml:85` |
| story-index 状态 | `done` | `_bmad-output/implementation-artifacts/stories/story-index.md:65` |
| Story 正文 Status | `done` | `_bmad-output/implementation-artifacts/stories/7-1-cli-shell-fake-runtime.md:7` |
| Dev Agent Record | 已填写（Agent Model、Debug Log、Completion Notes、File List） | `_bmad-output/implementation-artifacts/stories/7-1-cli-shell-fake-runtime.md:176-241` |
| File List 产物存在性 | 全部存在 | `superinterviewer/cli/parser.py`、`superinterviewer/cli/fake_runtime.py`、`superinterviewer/cli/renderer.py`、`superinterviewer/cli/session_loop.py`（Glob 命中）；`tests/test_cli_shell_fake_runtime.py`（Glob 命中） |
| fake Runtime 签名 | `handle_raw_command(raw: RawCommand) -> CliViewModel`，与真实 Runtime 形状一致 | `superinterviewer/cli/fake_runtime.py:30` |
| 7-1 骨架当前仍接 fake Runtime | 是（7-2 范围未被提前实现） | `superinterviewer/cli/session_loop.py:5`、`superinterviewer/cli/session_loop.py:14` |
| 完成登记报告 | 存在 | `_bmad-output/implementation-artifacts/audits/status/7-1-cli-shell-fake-runtime-done-registration-20260706-1523.md` |
| 代码提交 | `8f507df`（与 git log 一致） | `_bmad-output/implementation-artifacts/stories/7-1-cli-shell-fake-runtime.md:230`；git log HEAD~0 |
| 台账归属问题 | `PHASE-ISSUE-007`、`PHASE-ISSUE-019` 均 `RESOLVED` | `_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:32`、`_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:44` |

**结论**：`7-1` 已 `done`，File List 产物全部落盘且可 import，fake Runtime 保留、骨架未被提前替换为真实 Runtime。前置 1 通过，无 `BLOCKED_PREDECESSOR_STATUS`、无 `BLOCKED_PREDECESSOR_ARTIFACTS`。

### 前置 2：`1-5-runtime-full-closed-loop`（关键路径终点前置，Story 7-2:94）

| 项 | 结论 | 证据 |
| --- | --- | --- |
| sprint-status 状态 | `done` | `_bmad-output/implementation-artifacts/sprint-status.yaml:43` |
| story-index 状态 | `done` | `_bmad-output/implementation-artifacts/stories/story-index.md:41` |
| Story 正文 Status | `done` | `_bmad-output/implementation-artifacts/stories/1-5-runtime-full-closed-loop.md:7` |
| Dev Agent Record | 已填写 | `_bmad-output/implementation-artifacts/stories/1-5-runtime-full-closed-loop.md:263-339` |
| 真实 `handle_raw_command` 落地签名 | `def handle_raw_command(self, raw: RawCommand) -> CliViewModel`，与 `mvp_execution_design.md:52` 文档签名一致 | `superinterviewer/runtime/runtime.py:64`；`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md:52` |
| 10 步编排/Blocked/ReadOnly 短路/二次守卫/retryable/blocking 路径 | 已实现 | `superinterviewer/runtime/runtime.py:64-71`（短路）、`superinterviewer/runtime/runtime.py:152-177`（reviewed agent + 重试）、`superinterviewer/runtime/runtime.py:113-125`（commit 含二次守卫委托 1-4） |
| File List 产物存在性 | 全部存在 | `superinterviewer/runtime/runtime.py`（Glob 命中）、`superinterviewer/agents/fake_harness.py`（Glob 命中）、`tests/test_runtime_full_closed_loop.py`（Glob 命中） |
| real EventStore 回归收尾 | `APPROVE_STATUS_REGISTRATION`，HEAD `35cfb45`，198/198 full unittest OK、contracts validate ok=true | `_bmad-output/implementation-artifacts/stories/1-5-runtime-full-closed-loop.md:288-298`；`_bmad-output/implementation-artifacts/stories/story-index.md:119` |
| 完成登记报告 | 存在 | `_bmad-output/implementation-artifacts/audits/status/1-5-real-eventstore-regression-done-registration-20260706-0313.md` |
| 台账归属/转入问题 | `PHASE-ISSUE-020`~`028` 全部 `RESOLVED` | `_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:45-53`、`95-108` |

**结论**：`1-5` 已 `done` 且完成依据已升级为真实 `WorkspaceStore` 闭环通过；真实 `SuperInterviewerRuntime.handle_raw_command` 已落地、签名与文档一致、可被 7-2 直接 `import` 调用。前置 2 通过，无 `BLOCKED_PREDECESSOR_STATUS`、无 `BLOCKED_PREDECESSOR_ARTIFACTS`。

### 间接依赖（经 1-5 传递，Story 7-2:95）

`1-1`、`1-2`、`1-3`、`1-4`、`2-1`、`2-2`、`5-1`、`5-2`、`6-1`、`6-2`、`3-1`~`3-5` 全部 `done`（`_bmad-output/implementation-artifacts/sprint-status.yaml:39-56,68-74`）。7-2 不直接依赖它们的接口签名，只依赖"它们已通过 1-5 被正确集成"这一事实，已由 1-5 real EventStore 回收尾证据覆盖。

### 3-8 特例规则

目标 Story 不是 `3-8-real-model-harness-integration`，3-8 特例规则（额外确认 6-3/6-4/6-5/6-6 done 及 prompt_template/output_schema/fixture/contract.json 存在）不适用。7-2 不依赖真实模型接入（`3-8` 仍 `blocked`，`sprint-status.yaml:59`），只依赖 1-5 的 fake harness 闭环，符合 `epics_v2-1.md` SKILL CONTENT READINESS 结论（fake harness 闭环不需要真实模型）。

---

## 控制边界核对（FA-INV-01 ~ FA-INV-10）

目标 Story 控制边界为 **ORCHESTRATION（编排）输入边界**（`7-2-session-interaction-loop-integration.md:62`），与 `final-architecture-v1.md:43`（`cli/` 行 → ORCHESTRATION 输入边界）一致。逐项核对最终不变量：

| 不变量 | 一致性 | 证据 |
| --- | --- | --- |
| FA-INV-01 Runtime 唯一 CONTROL_PLANE | 一致 | AC8：CLI 唯一运行时入口为 `handle_raw_command`，`7-2-session-interaction-loop-integration.md:24`、`7-2-session-interaction-loop-integration.md:67` |
| FA-INV-02 Runtime 唯一 STATE OWNER | 一致 | 集成后 CLI 不得写状态，`7-2-session-interaction-loop-integration.md:68` |
| FA-INV-03 Runtime 唯一 FLOW OWNER | 一致 | 集成后 CLI 不得做流程决策，`7-2-session-interaction-loop-integration.md:69` |
| FA-INV-04 Agent 只拥有 EXECUTION | 一致（CLI 不触达 agents） | `7-2-session-interaction-loop-integration.md:87` 禁止直接调用 Agent |
| FA-INV-05 Tool Router 只拥有 TOOL ACCESS | 一致（CLI 不触达 tools） | `7-2-session-interaction-loop-integration.md:87`、`79` |
| FA-INV-06 Memory 只拥有 MEMORY | 一致 | AC8：CLI 不得 import `storage/`/`WorkspaceStore`，`7-2-session-interaction-loop-integration.md:24`、`85` |
| FA-INV-07 Policy 由 Runtime 强制 | 一致（CLI 不做策略判定） | `7-2-session-interaction-loop-integration.md:62` |
| FA-INV-08 框架输出降级 | 一致（CLI 不消费框架输出） | 不适用 CLI 层 |
| FA-INV-09 events.jsonl 事实源 | 一致 | AC8：CLI 不得直接读写 `events.jsonl`/`state.json`，`7-2-session-interaction-loop-integration.md:85` |
| FA-INV-10 fact_conflict 正交阻塞 | 一致 | CLI 仅渲染 `CliViewModel.blocking_issue`，不自行判定，`7-2-session-interaction-loop-integration.md:88` |

控制边界核对无违规。FA-INV 来源：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:247-260`。

---

## fake/stub/real runtime 策略核对

- 7-2 是 EPIC 7 中**唯一要求接入 real Runtime** 的 Story，`handle_raw_command` 必须是 1-5 真实实现，不允许 fake（`7-2-session-interaction-loop-integration.md:100`）。
- 7-1 的 `fake_runtime.py` 必须保留，职责转为 CLI 层单元测试隔离夹具（AC9，`7-2-session-interaction-loop-integration.md:25`、`77`）。
- 与 `execution_graph.md` MOCK STRATEGY MAP（L6 CLI full fake 用于 7-1）和 STORY EXECUTION ORDER（Story 10 = final integration = 7-2，`execution_graph.md:215`）一致。

---

## Ledger Findings（台账命中与开工影响判断）

台账来源：`_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md`。

| Issue ID | 归属 Story | 状态 | 触发时机 | 对 7-2 开工的影响 |
| --- | --- | --- | --- | --- |
| `PHASE-ISSUE-001` | PROCESS-GATE-ALL | OPEN | 每个 Story 的 `done registration` | **不阻断 dev 开工**。其阻断规则为"若当前 Story 的 done-registration 没有写明证据标准，本次登记必须阻断为 `BLOCKED_LEDGER_OPEN`"（`phase-issue-ledger.md:26`），明确只阻塞 `done registration`，不阻塞 preflight/dev。按预检规则"命中当前 Story 的 P1：通常 NO_GO，除非阻断规则明确只阻塞 done"，本 Issue 即便视为 P1 也豁免。 |
| `PHASE-ISSUE-007` | 7-1 | RESOLVED | 7-1 preflight/dev/review | 已随 7-1 done 关闭，不影响 7-2。 |
| `PHASE-ISSUE-019` | 7-1 | RESOLVED | 7-1 preflight/dev/review | 已随 7-1 done 关闭，不影响 7-2。 |
| `PHASE-ISSUE-020`~`028` | 1-3/1-4/1-5/2-1/3-5 | RESOLVED | 各自 preflight/dev/review/Wave 收尾 | 已由 1-5 real EventStore regression 关闭，不影响 7-2。 |

**台账命中开工判断**：无 P0 命中；无 7-2 归属的 P1/P2 命中；无 7-2 归属的 ProductDecision 命中。`PHASE-ISSUE-001` 为流程门禁，不阻塞 dev 开工。

---

## In Scope Issues（本 Story 范围内需在 dev 阶段处理的事项）

无台账级 In Scope Issue（无 OPEN 问题归属 7-2）。以下为 Story 自身 AC/Tasks 已明确的执行项（非台账问题，仅供 dev 落实，不构成预检阻断）：

1. **Task 0.1**：dev 接手时再次确认 `sprint-status.yaml` 中 `1-5-runtime-full-closed-loop` 为 `done`（`7-2-session-interaction-loop-integration.md:30`）。预检时已为 `done`（`sprint-status.yaml:43`）。
2. **Task 0.2**：核对真实 `handle_raw_command` 签名与 1-5 文档是否一致，以 1-5 实际落地代码为准（`7-2-session-interaction-loop-integration.md:31`）。预检已核对一致：`superinterviewer/runtime/runtime.py:64`。
3. **Task 1**：移除 `session_loop.py` 对 `fake_runtime.py` 的调用，改为 `import` 真实 `SuperInterviewerRuntime`，补全持续交互循环（`7-2-session-interaction-loop-integration.md:32-35`）。
4. **Task 5.1**：静态扫描 `cli/` 无对 `storage/` 的 import（AC8，`7-2-session-interaction-loop-integration.md:45`）。
5. **Task 5.2**：确认 `fake_runtime.py` 未被删除且其原有单元测试仍可独立运行（AC9，`7-2-session-interaction-loop-integration.md:46`）。

---

## Out of Scope Issues（不属本 Story 范围、不阻断开工的台账项）

| Issue ID | 归属 | 状态 | 为何 Out of Scope |
| --- | --- | --- | --- |
| `PHASE-ISSUE-009` | 4-1 | OPEN | 4-1（ToolRouter/ToolPolicyEngine）非 7-2 依赖；7-2 不触达 tools 层。 |
| `PHASE-ISSUE-010`~`016` | 6-3~6-9 | OPEN | Skill 内容 Story，只硬阻塞 `3-8`（真实模型接入）；7-2 经 1-5 使用 fake harness，不依赖真实模型/Skill 内容。 |
| `PHASE-ISSUE-001` | PROCESS-GATE-ALL | OPEN | 跨 Story done-registration 证据标准门禁；触发时机为 `done registration`，非 dev 开工。 |

---

## Required During Dev（开发期必须遵守/注意，非预检阻断项）

以下为预检中发现、需 dev 代理在实现时重点关注的事项（不影响 GO 判定，但直接影响 AC 能否真正通过）：

1. **Runtime 构造形状差异（Task 0.2/1.1 的关键落点）**：7-1 的 fake `handle_raw_command` 是模块级裸函数 `(raw) -> CliViewModel`（`superinterviewer/cli/fake_runtime.py:30`）；真实 `handle_raw_command` 是 `SuperInterviewerRuntime` 实例方法 `(self, raw) -> CliViewModel`（`superinterviewer/runtime/runtime.py:64`），且构造需要 `RuntimeDependencies`（memory、context_builder、agent_harness、reviewer_harness、validation_gate、skill_loader、store，`superinterviewer/runtime/runtime.py:56`）。`session_loop.py` 现有 `RuntimeHandler` Protocol 为 `__call__(self, raw) -> CliViewModel`（`superinterviewer/cli/session_loop.py:10-11`），形状上可接受 `runtime.handle_raw_command` 绑定方法，但 dev 必须先构造真实 Runtime（含真实 `WorkspaceStore`，建议 `tempfile.TemporaryDirectory()` 隔离 + 1-5 的 fake harness）再注入。Story Task 0.2 已预见此差异（`7-2-session-interaction-loop-integration.md:31`）。

2. **AC2/AC3 真实 CliViewModel 字段差异（不得在 CLI 层补偿）**：真实 Runtime 的 `_view` 当前始终产出 `current_question=None`、`report_path=None`（`superinterviewer/runtime/runtime.py:229-239`），与 fake_runtime 从 0-8 fixtures 加载的富 CliViewModel（含 `current_question`，`superinterviewer/cli/fake_runtime.py:110,118`）存在细节差异。按 Story 明确规则（`7-2-session-interaction-loop-integration.md:63`：若真实 Runtime 行为与预期不符，视为 1-5 缺陷反馈/修复 1-5，不在 CLI 层"绕过"或"补偿"），dev 不得为"凑合跑通"放宽 renderer 校验或状态收窄逻辑；若 AC3 某状态因真实 Runtime 字段缺失而无法完整验证 FR-8，应记录为 1-5 发现，而非 CLI workaround。

3. **AC3 五状态真实驱动路径**：需通过真实命令序列驱动 Runtime 到达五状态——`in_progress`（`create_session`→`session_created`）、`fact_conflict`（`submit_answer`→反馈+冲突）、`pending_report`（`/done`=`finish_intent`→`session_ended`）、`completed`（`generate_report`=`report_request_candidate`→`report_generated`）、无活跃模拟（`/exit` 只读）。对应 Runtime 分支见 `superinterviewer/runtime/runtime.py:131-143`。dev 需用 tempdir 隔离的真实 `WorkspaceStore` 构造这些序列。

4. **AC8 静态边界检查**：完成集成后扫描 `cli/` 源码，断言不存在对 `storage/`、`WorkspaceStore`、`append_event`、`MemoryReadAdapter` 的直接 import/调用（`7-2-session-interaction-loop-integration.md:24,85`）。

5. **AC9 回归保护**：`fake_runtime.py` 原样保留，其单元测试（`tests/test_cli_shell_fake_runtime.py`）须仍可独立于真实 Runtime 环境运行（`7-2-session-interaction-loop-integration.md:25,77`）。

6. **排期约束（Story 最重要 Dev Note）**：本 Story 全部 AC 依赖真实 Runtime 行为，严格排在 1-5 完成之后才能真正验证通过（`7-2-session-interaction-loop-integration.md:51-58`）。预检时 1-5 已 `done`，该约束已满足；若 dev 期间发现 1-5 实际无法跑通某闭环路径，只能完成 Task 1 骨架后暂停并标注阻塞，不得伪造通过（`7-2-session-interaction-loop-integration.md:58,89`）。

---

## Story 引用充分性核对

目标 Story References（`7-2-session-interaction-loop-integration.md:136-159`）均带 `file#section, 行号` 格式。预检逐条核对代表性引用命中真实文件行号：

- `final-architecture-v1.md#5 最终不变量 FA-INV-01~03, 247-260行` → 命中 `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:247-260`（FA-INV-01~10 表）。
- `mvp_execution_design.md#1.1 Runtime API, 44-80行` → 命中 `mvp_execution_design.md:52`（`handle_raw_command` 签名）。
- `mvp_execution_design.md#3.3 禁止依赖, 614-621行` → 命中 `mvp_execution_design.md:614-621`（`cli/` 不得直接调用 `WorkspaceStore.append_event`）。
- `execution_graph.md#STORY EXECUTION ORDER Story 10, 213-215行` → 命中 `execution_graph.md:215`（Story 10 final integration）。
- `execution_graph.md#FORBIDDEN DEPENDENCIES, 157行` → 命中 `execution_graph.md:157`（CLI cannot access EventStore directly）。
- `execution_graph.md#Blocked Nodes, 235行` → 命中 `execution_graph.md:235`（L6 session interaction loop）。
- `execution_graph.md#Sequential Constraints 第7条, 264行` → 命中 `execution_graph.md:264`（CLI session interaction loop 必须最后集成）。
- `execution_graph.md#Critical Path, 239行` → 命中 `execution_graph.md:239`。
- `epics_v2-1.md#EPIC 7, 192-217行` → 命中 `epics_v2-1.md:192-217`。
- `contraction.md#1.7 CliViewModel schema, 207-331行` → 命中 `contraction.md:207-331`。
- `contraction.md#2.1 RawCommand->SessionCommand mapping, 335-353行` → 命中 `contraction.md:335-353`。

两处 section 级引用（`7-1-cli-shell-fake-runtime.md#parser/renderer/fake_runtime 接口约定`、`1-5-runtime-full-closed-loop.md#Acceptance Criteria 全部`）虽未给行号，但指向可读、已核对的章节，不影响实现判断，按预检规则不阻塞。

**结论**：引用充分，足以支撑执行。

---

## Files Read（实际读取文件）

1. `_bmad-output/implementation-artifacts/stories/7-2-session-interaction-loop-integration.md`
2. `_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md`
3. `_bmad-output/implementation-artifacts/stories/story-index.md`
4. `_bmad-output/implementation-artifacts/sprint-status.yaml`
5. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md`
6. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md`
7. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md`
8. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md`
9. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md`
10. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_contract_binding.md`
11. `_bmad-output/implementation-artifacts/stories/7-1-cli-shell-fake-runtime.md`（前置 1 核对）
12. `_bmad-output/implementation-artifacts/stories/1-5-runtime-full-closed-loop.md`（前置 2 核对）
13. `superinterviewer/runtime/runtime.py`（核对真实 `handle_raw_command` 签名与编排）
14. `superinterviewer/cli/session_loop.py`（核对 7-1 骨架当前接 fake Runtime、未被提前实现）
15. `superinterviewer/cli/fake_runtime.py`（核对 fake 签名与真实形状一致、保留）

并通过 Glob 核对落盘的产物：`superinterviewer/cli/{parser,fake_runtime,renderer,session_loop}.py`、`superinterviewer/runtime/runtime.py`、`superinterviewer/agents/fake_harness.py`、`tests/test_cli_shell_fake_runtime.py`、`tests/test_runtime_full_closed_loop.py`、`superinterviewer/contracts/fixtures/cli_view_model/{success_full,success_fact_conflict_narrowed}.json`、两份 done-registration 报告。

---

## Execution Advice：允许进入 `bmad-dev-story`

- Verdict 为 **GO**，允许开发代理进入 `bmad-dev-story` 推进 `7-2-session-interaction-loop-integration`。
- 前置 7-1、1-5 均 `done` 且产物齐备；真实 `SuperInterviewerRuntime.handle_raw_command` 已落地、签名与文档一致；控制边界与 FA-INV-01~10 一致；台账无 P0/P1/P2/ProductDecision 命中阻断开工。
- 进入 dev 后必须遵守本报告「Required During Dev」6 条事项，尤其第 1 条（Runtime 构造形状差异）与第 2/6 条（不得在 CLI 层补偿真实 Runtime 差异、不得伪造闭环通过）。
- 本预检为只读审计，未修改任何代码、schema、fixture、Story 正文、台账或 `sprint-status.yaml`。
