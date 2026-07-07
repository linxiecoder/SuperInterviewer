# Preflight（开工预检）：7-3-cli-entrypoint-and-answer-submit-mode

- Story Key：`7-3-cli-entrypoint-and-answer-submit-mode`
- 预检类型：单 Story 开工预检（`read-only audit`，除本报告外不修改任何文件）
- 预检时间：2026-07-07 15:07（Asia/Shanghai，+0800）
- 基线提交：`0191d7e4dd64aa34c093e1f0592c1dc9f6452da4`（与 Story 正文 `baseline_commit` 一致，`_bmad-output/implementation-artifacts/stories/7-3-cli-entrypoint-and-answer-submit-mode.md:2`）
- 状态源：Story 正文 + `_bmad-output/implementation-artifacts/sprint-status.yaml`；`story-index.md` 仅作投影索引（`AGENTS.md:28`、`_bmad-output/implementation-artifacts/AGENTS.md:22`）。

---

## Verdict：GO

Story `7-3-cli-entrypoint-and-answer-submit-mode` 满足开工预检全部硬性条件：所有硬前置 Story（`7-1`/`7-2`/`1-5` 及其 follow-up）均为 `done` 且产物实测存在；组合根所需生产模块（`2-1`/`2-2`/`5-1`/`5-2`/`6-1`/`1-3`/`3-5`/`3-1`~`3-5`）均已 `done` 且产物存在；台账无归属本 Story 的 P0/P1/P2 阻断项；控制边界与 `FA-INV-01~10`、EPIC 7、`execution_graph.md` FORBIDDEN DEPENDENCIES、`mvp_execution_design.md` §3.3 一致；Story 引用行号核对一致、足以支撑执行。`3-8` blocked 与 `6-3`~`6-6` ready-for-dev 是真实模型内容轨道的硬前置，**不是本 Story blocker**（本 Story 用 fake harness，既成事实）。允许进入 `bmad-dev-story`。

---

## Story：7-3-cli-entrypoint-and-answer-submit-mode

- 标题：CLI 启动入口与终端回答提交模式（`python -m superinterviewer` 可启动入口 + 真实终端多行回答提交模式）。
- Status：`ready-for-dev`（`_bmad-output/implementation-artifacts/stories/7-3-cli-entrypoint-and-answer-submit-mode.md:7`；`_bmad-output/implementation-artifacts/sprint-status.yaml:91`）。
- 所属 EPIC：E-07 CLI Interface Layer；控制边界：ORCHESTRATION（输入边界）。
- 依赖前置：`7-1`（done）、`7-2`（done）、`1-5`（done）及其 follow-up `1-5-runtime-gap-repair`（done）、`1-5-menu-actions-repair`（done）。
- 范围边界：只补“用户可见 CLI 启动入口 / 交互提交”缺口，**不解决真实模型内容缺口**（fake harness 内容仍由 `6-3`~`6-6` + `3-8` 轨道闭环）（`_bmad-output/implementation-artifacts/stories/7-3-cli-entrypoint-and-answer-submit-mode.md:9-13`）。
- AC 摘要：AC1 可启动入口（`__main__.py` + `--workspace` 默认行为明确）；AC2 入口使用真实 Runtime（不得用 `fake_runtime.py`/test factory）；AC3 真实终端多行回答提交模式（`/answer`→`/send`/`/cancel`，只生成 `RawCommand`，不扩展 `RawIntent` 7 类）；AC4 非法输入后续跑；AC5 `/exit` 不修改状态；AC6 CLI 边界扫描（`parser.py`/`renderer.py`/`session_loop.py` 不得 import storage/memory）；AC7 真实终端 manual QA 序列；AC8 回归门禁（unittest 全量 + contracts.validate ok）；AC9 停在 `review`，不得直接登记 `done`（`_bmad-output/implementation-artifacts/stories/7-3-cli-entrypoint-and-answer-submit-mode.md:21-44`）。

---

## Blocking Items（按 P0/P1/P2 分级）

### P0（阻断开工）
- 无。

### P1（通常阻断开工）
- 无。

### P2（非阻断，需写入执行计划）
- **P2-1（引用行号小偏差，非阻断）**：AC2 引用 `tests/test_runtime_real_eventstore.py:11-26, 37-68行 参考 wiring`（`_bmad-output/implementation-artifacts/stories/7-3-cli-entrypoint-and-answer-submit-mode.md:24`）。核对：`11-26` 为 import 段（准确，含 `FakeAgentHarness`/`ReviewerAgentFakeHarness`/`MemoryReadAdapter`/`WorkspaceStore` 等装配 import）；`37-68` 覆盖 `RealStoreMemoryAdapter`(37-58)/`ContextPackBuilder`(60-62)/`SkillLoader`(65-68) 辅助类，但**实际装配工厂函数 `runtime_for` 位于 `tests/test_runtime_real_eventstore.py:95-106`**，不在 37-68 区间内。该引用指向正确文件与正确区域，意图清晰（“参考 wiring，不得复用 test factory”），不影响实现判断——dev 打开文件即可定位 `runtime_for`。按规则记为 P2，不阻塞。
- **P2-2（实现期设计决策，非阻断）**：AC3/AC4 未显式规定“回答收集态下输入 `/exit`”的语义。`/answer`→`/send`/`/cancel` 为收集控制 token（`_bmad-output/implementation-artifacts/stories/7-3-cli-entrypoint-and-answer-submit-mode.md:25`），收集态下遇到 `/exit` 属边界情形（可视为非法 token 续跑，或取消收集后退出）。Story AC4 已要求“收集态下的非法控制 token 必须继续运行并给出可读错误”（`:26`），dev 可据此合理决策，不构成预检阻断。
- **P2-3（默认 workspace 行为需落地，非阻断）**：AC1 要求 `--workspace` 缺省时默认行为明确且在终端输出与 Dev Agent Record 中写明（`_bmad-output/implementation-artifacts/stories/7-3-cli-entrypoint-and-answer-submit-mode.md:23`）；Task 1.1 建议默认指向 `cwd` 下具名子目录并自动创建（`:55`）。该默认行为是 dev 需在实现期确定并记录的设计决策，Story 已充分框定，不构成预检阻断。

> 三项 P2 均不阻断开工，但 **dev-story 执行计划必须逐条记录处置结论**（P2-1 引用核对、P2-2 收集态 `/exit` 语义决策、P2-3 默认 workspace 行为与文档化）。

---

## Preconditions Checked（前置状态与产物证据）

> 规则：不只看 `sprint-status.yaml`，逐项核对前置 Story 的 Dev Agent Record、File List 与实际产物是否存在。

### 硬前置 1：`7-1-cli-shell-fake-runtime` —— done ✅
- 状态：`done`（`_bmad-output/implementation-artifacts/stories/7-1-cli-shell-fake-runtime.md:7`；`_bmad-output/implementation-artifacts/sprint-status.yaml:89`）。
- done-registration：台账 `_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:109-111` 引用复审 `_bmad-output/implementation-artifacts/audits/code-review/7-1-cli-shell-fake-runtime-review-20260706-1506.md` 的 `PASS` / `Done Eligibility=YES` / `Allowed Status Transition=review -> done`；代码提交 `8f507df`。
- Dev Agent Record：`_bmad-output/implementation-artifacts/stories/7-1-cli-shell-fake-runtime.md:176-241`（含 Conditional Preflight Triage、Debug Log、Completion Notes、File List）。
- File List 声明：`_bmad-output/implementation-artifacts/stories/7-1-cli-shell-fake-runtime.md:232-241`（parser.py / fake_runtime.py / renderer.py / session_loop.py / tests/test_cli_shell_fake_runtime.py）。
- 实际产物实测存在：`superinterviewer/cli/parser.py`、`superinterviewer/cli/renderer.py`、`superinterviewer/cli/fake_runtime.py`、`superinterviewer/cli/session_loop.py`（Glob `superinterviewer/cli/*.py` 全部命中）；`tests/test_cli_shell_fake_runtime.py`（Glob 命中）。
- 结论：状态与产物一致，**无 BLOCKED_PREDECESSOR_STATUS / BLOCKED_PREDECESSOR_ARTIFACTS**。

### 硬前置 2：`7-2-session-interaction-loop-integration` —— done ✅
- 状态：`done`（`_bmad-output/implementation-artifacts/stories/7-2-session-interaction-loop-integration.md:7`；`_bmad-output/implementation-artifacts/sprint-status.yaml:90`）。
- done-registration：台账 `_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:114` 引用复审 `_bmad-output/implementation-artifacts/audits/code-review/7-2-session-interaction-loop-integration-re-review-20260707-1230.md` 的 `Verdict: PASS` / `Done Eligibility: YES` / `Allowed Status Transition: review -> done`；`NF-1`/`P2-1`/`P2-2`/`P2-3` 均 CLOSED；代码/证据提交 `a14f053`。
- Dev Agent Record：`_bmad-output/implementation-artifacts/stories/7-2-session-interaction-loop-integration.md:167-246`。
- File List 声明：`_bmad-output/implementation-artifacts/stories/7-2-session-interaction-loop-integration.md:233-240`（session_loop.py / renderer.py / tests/test_cli_shell_fake_runtime.py / tests/test_session_interaction_loop_integration.py）。
- 关键行为已落地（7-3 在其上补入口+收集模式）：`run_session_loop` 已接入真实 `SuperInterviewerRuntime.handle_raw_command`（`superinterviewer/cli/session_loop.py:7,16-26`）；`ParseError` 后续跑（`superinterviewer/cli/session_loop.py:22-23`）；`/exit` 无副作用（测试 `tests/test_session_interaction_loop_integration.py:297-314`）；CLI 边界扫描已落地（`tests/test_session_interaction_loop_integration.py:136-146`）。
- 实际产物实测存在：`tests/test_session_interaction_loop_integration.py`（Glob 命中）。
- 结论：状态与产物一致，**无 BLOCKED_PREDECESSOR_STATUS / BLOCKED_PREDECESSOR_ARTIFACTS**。

### 硬前置 3：`1-5-runtime-full-closed-loop` + follow-up —— done ✅
- 状态：`1-5-runtime-full-closed-loop: done`、`1-5-runtime-gap-repair: done`、`1-5-menu-actions-repair: done`（`_bmad-output/implementation-artifacts/sprint-status.yaml:45-47`）。
- 产物实测：`superinterviewer/runtime/runtime.py`（Glob 命中）；`SuperInterviewerRuntime.handle_raw_command(self, raw: RawCommand) -> CliViewModel` 真实实例方法位于 `superinterviewer/runtime/runtime.py:82`（Story 引用 `:72-91` 核对一致）。
- done-registration：台账 `_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:112-113`（`1-5-runtime-gap-repair`、`1-5-menu-actions-repair` 均引用复审 `PASS` / `Done Eligibility=YES` / `Allowed Status Transition=review -> done`）。
- 结论：状态与产物一致。

### 组合根所需生产模块（均已 done，产物实测存在）✅
| 生产模块 | 来源 Story | 状态 | 产物证据 |
| --- | --- | --- | --- |
| `WorkspaceStore` | `2-1`/`2-2` | done | `superinterviewer/storage/workspace_store.py`（Glob 命中） |
| `MemoryReadAdapter` | `5-1` | done | `superinterviewer/context/memory_read_adapter.py`（Glob 命中） |
| `ContextPackBuilder` | `5-2` | done | `superinterviewer/context/context_pack_builder.py`（Glob 命中） |
| `SkillLoader` | `6-1` | done | `superinterviewer/skills/loader.py`（Glob 命中） |
| `RuntimeValidationGate` | `1-3` | done | `superinterviewer/runtime/validation_gate.py`（Glob 命中） |
| `ReviewerAgentFakeHarness` | `3-5` | done | `superinterviewer/agents/reviewer.py:43`（Grep `class ReviewerAgentFakeHarness` 命中） |
| `FakeAgentHarness`（agent_harness，3-8 blocked 前提下使用） | `3-1`~`3-5` | done | `superinterviewer/agents/fake_harness.py:20`（Grep `class FakeAgentHarness` 命中） |
| `RuntimeDependencies` 字段 | `1-5` | done | `superinterviewer/runtime/dependencies.py:60-68`（store/memory/context_builder/skill_loader/agent_harness/reviewer_harness/validation_gate，与 Story Task 1.2 装配清单一致） |

### 非本 Story blocker 的轨道（已确认不阻塞 7-3）
- `3-8-real-model-harness-integration: blocked`（`_bmad-output/implementation-artifacts/sprint-status.yaml:63`）；硬前置 `6-3`/`6-4`/`6-5`/`6-6` 均 `ready-for-dev`（`:79-82`）。本 Story 不是 `3-8`，3-8 专属规则（确认 6-3~6-6 全 done + prompt_template/output_schema/fixture/contract.json 存在）**不适用**；且 Story 明确声明这些是真实模型接入轨道的硬前置，决定“内容是否真实”而非“CLI 是否可启动”，7-3 用 fake harness（`_bmad-output/implementation-artifacts/stories/7-3-cli-entrypoint-and-answer-submit-mode.md:130-131,135-136`）。

### 缺口实测确认（7-3 要补的缺口真实存在）✅
- 无 `python -m superinterviewer` 入口：Glob `superinterviewer/**/__main__.py` → **No files found**（与 Story 声明 `_bmad-output/implementation-artifacts/stories/7-3-cli-entrypoint-and-answer-submit-mode.md:9` 一致；new-story-registration 亦实测 `_bmad-output/implementation-artifacts/audits/status/7-3-cli-entrypoint-and-answer-submit-mode-new-story-registration-20260707-1450.md:47`）。
- `run_session_loop` 当前按行读取，无 `/answer`/`/send`/`/cancel` 多行收集态：`superinterviewer/cli/session_loop.py:16-26`（`for raw_line in input_stream` 逐行处理，仅 `/exit` 退出）。
- `/answer` 当前触发 `ParseError`：`superinterviewer/cli/parser.py:79-102`（`_classify` 无 `/answer` 分支，落入 `_` → 不匹配 create_session 三段式 → `ParseError`）。

---

## Ledger Findings（台账命中）

来源：`_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md`。

| Issue ID | 归属 | 状态 | 是否命中 7-3 | 对开工的影响 |
| --- | --- | --- | --- | --- |
| `PHASE-ISSUE-001` | `PROCESS-GATE-ALL` | `OPEN` | 是（跨 Story 门禁，每个 Story 都需检查） | **非阻断**。触发时机为“每个 Story 的 `done registration`”（`phase-issue-ledger.md:26`）；阻断规则为“若当前 Story 的 done-registration 没有写明证据标准，本次登记必须阻断为 `BLOCKED_LEDGER_OPEN`”——**仅约束后续 `review -> done` 登记，不阻塞 dev**。Story AC9 已要求停在 `review`、done 登记需引用 `PASS`/`Done Eligibility: YES`/`Allowed Status Transition: review -> done`（`7-3-...md:44`）。分类 `DEFERRED_NON_BLOCKING`。 |
| `PHASE-ISSUE-007` | `7-1` | `RESOLVED` | 否 | 不影响（7-1 已 done）。 |
| `PHASE-ISSUE-019` | `7-1` | `RESOLVED` | 否 | 不影响（7-1 已 done）。 |
| `PHASE-ISSUE-009` | `4-1` | `OPEN` | 否 | 不归属 7-3，不影响。 |
| `PHASE-ISSUE-010~013` | `6-3`~`6-6` | `OPEN` | 否 | 约束 `3-8` 保持 blocked（`phase-issue-ledger.md:35-38`），**不约束 7-3**。 |
| `PHASE-ISSUE-014~016` | `6-7`~`6-9` | `OPEN` | 否 | 不归属 7-3，不影响。 |

**台账命中结论**：唯一命中项 `PHASE-ISSUE-001`（`PROCESS-GATE-ALL`）的阻断规则**明确只阻塞 `done registration`**，不阻塞 dev/review。按预检规则“命中当前 Story 的 P1：通常 NO_GO，除非阻断规则明确只阻塞 done”——本案命中项的阻断规则明确只阻塞 done，故**不构成 NO_GO**。无 P0/P1/P2/ProductDecision 阻断 7-3 开工。

---

## In Scope Issues（本 Story 范围内需 dev 处理）

1. **新增 `superinterviewer/__main__.py`**（AC1/AC2/Task 1）：`argparse` 解析 `--workspace`，装配 `RuntimeDependencies`（或调用 `runtime/bootstrap.py`），调用 `run_session_loop(runtime, input_stream=sys.stdin, output_stream=sys.stdout)`。装配必须用生产模块，**不得**复用 `tests/test_runtime_real_eventstore.py:95-106` 的 `runtime_for` 或 `tests/test_session_interaction_loop_integration.py:38-50` 的 `_runtime_with_harness` test factory（`7-3-...md:24,119,158`）。
2. **`session_loop.py` 新增多行回答收集态**（AC3/AC4/Task 2）：`/answer` 进入收集态并输出可读提示；逐行累积；`/send` 调 `parse_raw_command(joined, submit_answer=True)`（现有路径 `superinterviewer/cli/parser.py:54,83`）产出 `RawCommand(intent="submit_answer")` 交 `runtime.handle_raw_command`；`/cancel` 丢弃回普通态；收集态非法 token 与普通态 `ParseError` 均续跑。保持 `run_cli_step` 对外接口形状不变（`superinterviewer/cli/session_loop.py:10`）。
3. **`/exit` 只读无副作用**（AC5/Task 3）：`/exit` 经 `parse_raw_command` 产出 `RawCommand(intent="exit")`，交 Runtime 返回只读 `CliViewModel`；CLI 不写事件、不缓存状态。对齐 `tests/test_session_interaction_loop_integration.py:297-314`。
4. **CLI 边界扫描扩展**（AC6/Task 4）：扩展 `tests/test_session_interaction_loop_integration.py:136-146`（`test_cli_files_keep_storage_and_memory_boundaries_out`），覆盖 `parser.py`/`renderer.py`/`session_loop.py` 不含 `superinterviewer.storage`/`MemoryReadAdapter`/`WorkspaceStore`/`append_event`/`rebuild_state`/`StateGuard`。组合根（`__main__.py` 或 `runtime/bootstrap.py`）import storage/memory 是允许且必需的，不在扫描范围（`7-3-...md:92`）。
5. **真实终端 manual QA**（AC7/Task 5）：真实终端复跑 `create -> answer -> menu -> done -> report -> completed -> exit` 序列，记录可观察输出与 `events.jsonl` 事件类型序列（期望含 `session_created`/`answer_submitted`/`feedback_generated`/`session_ended`/`report_generated`，最终 `state.json` 为 `completed`）。对齐 `tests/test_session_interaction_loop_integration.py:204-227`。
6. **回归与契约校验**（AC8/Task 6）：`python -B -m unittest discover -s tests -p "test_*.py" -q` 全量通过；`python -B -m superinterviewer.contracts.validate` 返回 `ok=true`；7-1/7-2 既有测试无回归。
7. **状态停在 `review`**（AC9/Task 7）：实现完成后 Story 与 `sprint-status.yaml` 推进到 `review`，**不**登记 `done`；done 登记需等待 code-review/re-review 的 `PASS`/`Done Eligibility: YES`/`Allowed Status Transition: review -> done` 并引用 `PHASE-ISSUE-001` 证据标准。

---

## Out of Scope Issues（本 Story 范围外，不得触碰）

1. **真实模型内容**：fake harness 内容（`3-1`~`3-7` 交付的固定/半固定输出）仍由 `6-3`~`6-6` + `3-8` 轨道闭环。本 Story 完成后闭环内容仍为 fake，直到该轨道完成（`7-3-...md:11,130-131`）。dev **不得**切换真实模型 harness（`3-8` 仍 blocked）。
2. **`SuperInterviewerRuntime` 内部编排**：不修改 `superinterviewer/runtime/runtime.py`、`runtime_support.py` 的 10 步提交顺序、Blocked/ReadOnly 短路、retryable_error 重试等（`7-3-...md:86,109,159`）。若发现真实 Runtime 行为与预期不符，视为 1-5 缺陷反馈/修复 1-5，不在 CLI 层绕过。
3. **`parser.py` 的 `RawIntent` 7 类枚举**：不得扩展（`/answer`/`/send`/`/cancel` 是交互层 token，不是命令意图）（`7-3-...md:106,120`；实测 7 类枚举 `superinterviewer/cli/parser.py:10-18`）。
4. **`renderer.py`**：不修改（`7-3-...md:107`）。
5. **`fake_runtime.py`**：不得删除，保留供 7-1 单元测试隔离（`7-3-...md:108`）。
6. **`storage/`/`agents/`/`skills/`/`context/` 下任何文件**：只 `import` 调用公开接口，不得修改（`7-3-...md:109`）。
7. **`7-1`/`7-2`/`3-8` 的 Story 正文与状态登记**：不得回滚或修改（`7-3-...md:122`）。

---

## 控制边界核对（FA-INV-01 ~ FA-INV-10）

来源：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:247-260`。

| 不变量 | 内容 | 7-3 一致性 |
| --- | --- | --- |
| FA-INV-01 | Runtime 是唯一 CONTROL_PLANE | ✅ CLI 只提交 `RawCommand`、渲染 `CliViewModel`，不决定流程走向（AC1/AC3；`7-3-...md:96`） |
| FA-INV-02 | Runtime 是唯一 STATE OWNER | ✅ CLI 不写状态；多行提交只生成 `RawCommand`，事件由 Runtime 提交（AC3/AC5；`7-3-...md:97`） |
| FA-INV-03 | Runtime 是唯一 FLOW OWNER | ✅ `/done`/`/exit`/`/answer`+`/send` 在 CLI 层只是输入/收集 token，能否推进由 Runtime `StateGuard` 决定（AC3；`7-3-...md:98`） |
| FA-INV-04 | Agent Layer 只拥有 EXECUTION | ✅ 组合根 import agents 作为执行 harness，不越权（组合根 DI 天然职责） |
| FA-INV-05 | Tool Router 只拥有 TOOL ACCESS | ✅ 本 Story 不涉及 tools/，无影响 |
| FA-INV-06 | Memory Layer 只拥有 MEMORY | ✅ 组合根 import memory read adapter；CLI（parser/renderer/session_loop）不 import（AC6） |
| FA-INV-07 | Policy 由 Runtime 强制执行 | ✅ 本 Story 不改 Runtime/Reviewer，无影响 |
| FA-INV-08 | 框架输出必须降级为 AgentDraft/ToolResult/ReviewResult | ✅ 组合根用 fake harness（已符合契约的 `AgentDraft`/`ReviewResult`），不引入新框架输出 |
| FA-INV-09 | `events.jsonl` 是事实源，`state.json` 可重建快照 | ✅ AC5 `/exit` 不修改 `events.jsonl`/`state.json`，对齐只读语义 |
| FA-INV-10 | `blocking_issue=fact_conflict` 是正交阻塞标记 | ✅ 本 Story 不碰状态机，无影响 |

**模块边界核对**：`cli/` = ORCHESTRATION 输入边界，“采集命令、展示状态感知菜单、提交 `RawCommand`，不直接读写会话状态”（`final-architecture-v1.md:43`）；与 Story 声明一致（`7-3-...md:85`）。

**FORBIDDEN DEPENDENCIES 核对**：“CLI cannot access EventStore directly——CLI 只调用 `SuperInterviewerRuntime.handle_raw_command` 并渲染 `CliViewModel`”（`execution_graph.md:157`）；“`cli/` 不得直接调用 `WorkspaceStore.append_event`”（`mvp_execution_design.md:619`）。Story AC6 边界扫描与此一致（`7-3-...md:28,90,116`）。

**组合根位置核对**：依赖方向 `cli -> runtime -> agents`、`runtime -> context -> storage`、`runtime -> skills`（`mvp_execution_design.md:604-611`）。Story 把组合根放在 `__main__.py`（包入口）或 `runtime/bootstrap.py`（runtime 层辅助，依赖方向 `runtime -> storage/agents/skills/context` 已与现状一致），二选一；`parser.py`/`renderer.py`/`session_loop.py` 不得成为组合根（`7-3-...md:91-92,167`）。组合根 import storage/memory 是 DI 天然职责，不违反 FORBIDDEN DEPENDENCIES（其强制对象是 `cli/` 三文件，`7-3-...md:92`）。

**EPIC 7 契约绑定核对**：E-07 OUTPUT 为 `RawCommand`/CLI renderer 输出，“不得输出 SessionCommand、DomainEvent、AgentDraft、ReviewResult 或 ToolRequest”（`epics_contract_binding.md:16`）。组合根构造 `RuntimeDependencies`/`SuperInterviewerRuntime` 是依赖注入，不改变 CLI 层的运行时输出（仍为 `RawCommand` 输入 + 渲染 `CliViewModel` 输出），无越权。

**结论**：控制边界与 `FA-INV-01~10`、EPIC 7、`execution_graph.md`、`mvp_execution_design.md` §3.3 全部一致，无越界。

---

## Story 引用核对（是否足以支撑执行）

| Story 引用 | 核对结果 |
| --- | --- |
| `superinterviewer/cli/session_loop.py:1-27`（现有 `run_session_loop`/`run_cli_step`） | ✅ 准确（`session_loop.py:10` `run_cli_step`、`:16` `run_session_loop`，全文件 27 行；无多行收集态） |
| `superinterviewer/cli/parser.py:54-102`（`parse_raw_command`/`_classify`，submit_answer 路径） | ✅ 准确（`:54` `parse_raw_command`、`:79` `_classify`、`:83` `submit_answer` 路径；`:10-18` RawIntent 7 类枚举） |
| `superinterviewer/runtime/runtime.py:72-91`（`handle_raw_command`） | ✅ 准确（`:72` class、`:82` `handle_raw_command(self, raw: RawCommand) -> CliViewModel`） |
| `superinterviewer/runtime/dependencies.py:60-68`（`RuntimeDependencies` 字段） | ✅ 准确（`:60-68` 七字段） |
| `tests/test_runtime_real_eventstore.py:11-26, 37-68`（参考 wiring） | ⚠️ 基本准确（`11-26` import 段准确；`37-68` 覆盖 wiring 辅助类；实际 `runtime_for` 工厂在 `:95-106`）——见 P2-1，非阻断 |
| `tests/test_session_interaction_loop_integration.py:38-50, 136-146, 204-227, 297-314` | ✅ 全部准确（`:38-50` `_runtime_with_harness`、`:136-146` 边界扫描、`:204-227` 闭环、`:297-314` `/exit` 无副作用） |
| `AGENTS.md#构建、测试与本地开发命令, 9-14行`（AC1）/`10-12行`（AC8） | ✅ 准确（`AGENTS.md:7-14` 节；`:10-12` 含 unittest discover / 单模块 / contracts.validate） |
| `_bmad-output/implementation-artifacts/AGENTS.md#状态判断, 22-26行`（AC9） | ✅ 准确（`:20-26` 状态判断段，含 PASS+Done Eligibility 不自动等于 done 的规则） |
| `final-architecture-v1.md` FA-INV-01~03, 247-260行 | ✅ 准确（`:247-260` FA-INV-01~10 表） |
| `mvp_execution_design.md` §3.3 禁止依赖 614-621行（619 = cli/ 不得直接调用 WorkspaceStore.append_event） | ✅ 准确（`:614-621`；`:619` 原文一致） |
| `execution_graph.md` FORBIDDEN DEPENDENCIES 157行 | ✅ 准确（`:157` CLI cannot access EventStore directly） |
| `epics_v2-1.md` EPIC 7 Control Boundary 204行 | ✅ 准确（`:204` ORCHESTRATION 输入边界） |
| `contraction.md` §2.1 RawCommand mapping 335-353行 / §1.7 CliViewModel 207-331行 | ✅ 准确（`:335-353` 映射表；`:207-331` CliViewModel schema） |

**结论**：Story 引用足以支撑执行；仅 P2-1 一处行号小偏差（不影响实现判断）。无因缺行号或模糊引用而阻断的项。

---

## Required During Dev（执行期必须落实，写入 dev-story 执行计划）

1. **P2-1 引用核对**：dev 实现组合根 wiring 时，以 `tests/test_runtime_real_eventstore.py:11-26`（import）与 `:95-106`（`runtime_for` 装配）为参考，**不得复用**该 test factory；组合根必须直接 import 生产模块（`7-3-...md:24,119,158`）。
2. **P2-2 收集态 `/exit` 语义**：在 `session_loop.py` 收集态分支中显式决策 `/exit` 的处理（建议：收集态下 `/exit` 视为非法 token 续跑并提示“请先 /send 或 /cancel”，或取消收集后退出——二选一并写入 Dev Agent Record）。对齐 AC4“收集态非法 token 续跑”。
3. **P2-3 默认 workspace 行为**：`__main__.py` 的 `--workspace` 缺省行为必须明确（建议默认 `cwd` 下具名子目录并自动创建，避免静默写入 cwd 根），并在启动终端输出与 Dev Agent Record 中写明（`7-3-...md:23,55`）。
4. **组合根位置二选一**：`__main__.py`（入口即组合根）或 `runtime/bootstrap.py`（`build_runtime(workspace)` 辅助）。二者择一，**不得**把 storage/memory import 塞回 `parser.py`/`renderer.py`/`session_loop.py`（`7-3-...md:91`）。
5. **回归门禁**：实现完成后跑 `python -B -m unittest discover -s tests -p "test_*.py" -q`（全量）与 `python -B -m superinterviewer.contracts.validate`（`ok=true`），并确认 7-1/7-2 既有测试（`tests/test_cli_shell_fake_runtime.py`、`tests/test_session_interaction_loop_integration.py`）无回归（`7-3-...md:43,145`）。
6. **真实终端 manual QA**：AC7 序列必须在真实终端（非 `StringIO` 喂入）复跑，Dev Agent Record 记录每步可观察输出与 `events.jsonl` 事件类型序列、最终 `state.json` 为 `completed`（`7-3-...md:29-42,146`）。
7. **状态停在 `review`**：实现完成后推进到 `review`，**不**登记 `done`；done 登记需引用 code-review/re-review 的 `PASS`/`Done Eligibility: YES`/`Allowed Status Transition: review -> done` 与 `PHASE-ISSUE-001` 证据标准（`7-3-...md:44,77-79`；`_bmad-output/implementation-artifacts/AGENTS.md:24`）。
8. **不切换真实模型**：`agent_harness` 必须继续用 `FakeAgentHarness`（`3-8` blocked 前提下），本 Story 不解决 fake 内容缺口（`7-3-...md:121,135-136`）。

---

## Files Read（实际读取文件）

**实现产物 / 状态登记**：
- `_bmad-output/implementation-artifacts/stories/7-3-cli-entrypoint-and-answer-submit-mode.md`
- `_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md`
- `_bmad-output/implementation-artifacts/stories/story-index.md`
- `_bmad-output/implementation-artifacts/sprint-status.yaml`
- `_bmad-output/implementation-artifacts/stories/7-1-cli-shell-fake-runtime.md`
- `_bmad-output/implementation-artifacts/stories/7-2-session-interaction-loop-integration.md`
- `_bmad-output/implementation-artifacts/audits/status/7-3-cli-entrypoint-and-answer-submit-mode-new-story-registration-20260707-1450.md`
- `_bmad-output/implementation-artifacts/AGENTS.md`

**源码（核对 Story 引用行号 + 缺口确认）**：
- `superinterviewer/cli/session_loop.py`
- `superinterviewer/cli/parser.py`
- `superinterviewer/runtime/runtime.py`
- `superinterviewer/runtime/dependencies.py`
- `AGENTS.md`（根）
- 测试：`tests/test_session_interaction_loop_integration.py`、`tests/test_runtime_real_eventstore.py`

**架构 / 计划 / 契约文档**：
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md`
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md`
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md`
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md`
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md`
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_contract_binding.md`

**Glob/Grep 实测**：
- Glob `superinterviewer/**/__main__.py` → No files found（确认入口缺口）
- Glob `superinterviewer/cli/*.py`、`superinterviewer/runtime/*.py`、`superinterviewer/agents/*.py`、`superinterviewer/storage/*.py`、`superinterviewer/context/*.py`、`superinterviewer/skills/*.py` → 全部组合根所需模块命中
- Glob `tests/test_session_interaction_loop_integration.py`、`tests/test_runtime_real_eventstore.py` → 命中
- Grep `class (FakeAgentHarness|ReviewerAgentFakeHarness)` → `superinterviewer/agents/fake_harness.py:20`、`superinterviewer/agents/reviewer.py:43` 命中

---

## Evidence（证据，file_path:line_number）

- Story 状态与范围：`_bmad-output/implementation-artifacts/stories/7-3-cli-entrypoint-and-answer-submit-mode.md:7`（ready-for-dev）、`:9-13`（范围边界/不回滚 7-1/7-2/不解决 fake 内容）、`:21-44`（AC1-AC9）、`:50-79`（Tasks）、`:124-136`（依赖前置 + fake/stub/real 策略）。
- 前置 `7-1` done + 产物：`_bmad-output/implementation-artifacts/stories/7-1-cli-shell-fake-runtime.md:7`、`:232-241`（File List）；`_bmad-output/implementation-artifacts/sprint-status.yaml:89`；`_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:109-111`。
- 前置 `7-2` done + 产物：`_bmad-output/implementation-artifacts/stories/7-2-session-interaction-loop-integration.md:7`、`:233-240`（File List）、`:221-227`（Completion Notes）；`_bmad-output/implementation-artifacts/sprint-status.yaml:90`；`_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:114`。
- 前置 `1-5` + follow-up done：`_bmad-output/implementation-artifacts/sprint-status.yaml:45-47`；`superinterviewer/runtime/runtime.py:82`（`handle_raw_command`）；`_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:112-113`。
- 组合根生产模块：`superinterviewer/runtime/dependencies.py:60-68`（RuntimeDependencies 七字段）；`superinterviewer/agents/fake_harness.py:20`（FakeAgentHarness）；`superinterviewer/agents/reviewer.py:43`（ReviewerAgentFakeHarness）；`superinterviewer/storage/workspace_store.py`、`superinterviewer/context/memory_read_adapter.py`、`superinterviewer/context/context_pack_builder.py`、`superinterviewer/skills/loader.py`、`superinterviewer/runtime/validation_gate.py`（Glob 命中）。
- 缺口确认：Glob `superinterviewer/**/__main__.py` → No files found；`superinterviewer/cli/session_loop.py:16-26`（无多行收集态）；`superinterviewer/cli/parser.py:79-102`（`/answer` 落 ParseError）。
- 引用行号核对：`superinterviewer/cli/session_loop.py:10,16`；`superinterviewer/cli/parser.py:10-18,54,79,83`；`superinterviewer/runtime/runtime.py:72,82`；`superinterviewer/runtime/dependencies.py:60-68`；`tests/test_session_interaction_loop_integration.py:38-50,136-146,204-227,297-314`；`tests/test_runtime_real_eventstore.py:11-26,37-68,95-106`；`AGENTS.md:7-14`；`_bmad-output/implementation-artifacts/AGENTS.md:20-26`。
- 控制边界：`final-architecture-v1.md:43`（cli/ ORCHESTRATION）、`:247-260`（FA-INV-01~10）；`mvp_execution_design.md:604-611`（依赖方向）、`:614-621`（禁止依赖，`:619` cli/ 不得直接调用 WorkspaceStore.append_event）、`:538-554`（主流程）、`:566-574`（提交回答）、`:429-536`（CliViewModel）；`execution_graph.md:80-86`（L6 CLI）、`:150-159`（FORBIDDEN DEPENDENCIES，`:157` CLI cannot access EventStore directly）、`:186-197`（MOCK STRATEGY MAP）；`epics_v2-1.md:192-217`（EPIC 7，`:204` Control Boundary）；`contraction.md:335-353`（RawCommand mapping）、`:207-331`（CliViewModel）；`epics_contract_binding.md:16`（E-07 输出契约）。
- 台账：`_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:26`（PHASE-ISSUE-001，PROCESS-GATE-ALL，仅约束 done registration）、`:35-38`（PHASE-ISSUE-010~013 约束 3-8）。
- 3-8 轨道非 7-3 blocker：`_bmad-output/implementation-artifacts/sprint-status.yaml:63`（3-8 blocked）、`:79-82`（6-3~6-6 ready-for-dev）；`_bmad-output/implementation-artifacts/stories/7-3-cli-entrypoint-and-answer-submit-mode.md:130-131,135-136`。
- new-story-registration 交叉核对：`_bmad-output/implementation-artifacts/audits/status/7-3-cli-entrypoint-and-answer-submit-mode-new-story-registration-20260707-1450.md:42-48`（源码现状）、`:50-56`（CONDITIONAL_GO triage 非硬停）。

---

## Execution Advice（是否允许进入 bmad-dev-story）

**允许进入 `bmad-dev-story`。**

- Verdict 为 `GO`（非 `CONDITIONAL_GO`、非 `NO_GO`），满足“Verdict 为 GO 才建议执行实现”的条件。
- 三项 P2（P2-1 引用小偏差 / P2-2 收集态 `/exit` 语义 / P2-3 默认 workspace 行为）均为非阻断项，已写入上方“Required During Dev”，dev-story 执行计划须逐条落实并记录处置结论。
- dev-story 启动后建议按 Story Task 0 → Task 1 → Task 2 → Task 3 → Task 4 → Task 5 → Task 6 → Task 7 顺序推进：先做 `preflight` triage（确认 `PHASE-ISSUE-001` 非阻塞、`3-8`/`6-3`~`6-6` 非 7-3 blocker、实测无 `__main__.py` 与多行收集态），再实现入口+组合根、多行收集模式、`/exit` 边界、边界扫描、真实终端 QA、回归与契约校验，最后停在 `review`。
- 实现完成后**必须停在 `review`**，不得由 dev agent 直接登记 `done`；`done` 登记需等待 code-review/re-review 的 `PASS` / `Done Eligibility: YES` / `Allowed Status Transition: review -> done` 并引用 `PHASE-ISSUE-001` 证据标准（`7-3-...md:44`；`_bmad-output/implementation-artifacts/AGENTS.md:24`）。
