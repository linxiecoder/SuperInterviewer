# Story 7-1 开工预检报告（Preflight）

- 目标 Story：`7-1-cli-shell-fake-runtime`
- 预检类型：单 Story 开工预检（只读审计，除本报告外不修改任何文件）
- 预检时间：2026-07-06 14:23
- 工作区：`D:\Code\SuperInterviewer`
- 当前分支：`codex-1-5-real-eventstore-regression`

---

## Verdict: CONDITIONAL_GO

> 命中当前 Story 的 2 条 P2 / ProductDecision（`PHASE-ISSUE-007`、`PHASE-ISSUE-019`），且尚无产品确认。按预检规则“命中当前 Story 的 P2 → 可 CONDITIONAL_GO，但必须写入本 Story 执行计划”与“命中 ProductDecision 且无产品确认 → 最多 CONDITIONAL_GO”，给出 CONDITIONAL_GO。前置 Story 全部 done 且产物齐备，控制边界与 FA-INV-01~10 一致，引用充分。若 `Required During Dev` 中的样张/产品确认条件未写入执行计划并在 review 前完成，则不得进入实现。

## Story

`7-1-cli-shell-fake-runtime` — CLI Shell（RawCommand parser + CliViewModel renderer，使用 fake Runtime 返回固定 CliViewModel）

- Status：`ready-for-dev`（`_bmad-output/implementation-artifacts/stories/7-1-cli-shell-fake-runtime.md:3`）
- 控制边界：**ORCHESTRATION（编排）输入边界**，`cli/` 模块（`7-1-cli-shell-fake-runtime.md:71`）
- 依赖前置：`0-1`（RawCommand）、`0-8`（CliViewModel）（`story-index.md:65`；`7-1-cli-shell-fake-runtime.md:102-104`）
- fake/stub/real runtime 策略：**L6 CLI full fake**（`execution_graph.md:196`；`7-1-cli-shell-fake-runtime.md:110-112`）
- 可修改/新增文件：`superinterviewer/cli/parser.py`、`renderer.py`、`fake_runtime.py`、`session_loop.py`（均新增）（`7-1-cli-shell-fake-runtime.md:84-87`）
- 不得越过：不得 import `runtime/`、`storage/`、`agents/`、`tools/`、`skills/`、`context/`；不得直接调用 `WorkspaceStore.append_event`；不得读写 `events.jsonl`/`state.json`（`7-1-cli-shell-fake-runtime.md:88,95-99`）

---

## Blocking Items

### P0
无。

### P1
无。当前 Story 无 P1 命中；引用核对未发现会影响实现判断的缺行号或模糊引用（见 *References 核对*）。

### P2 / ProductDecision（不阻塞开工，但必须写入执行计划，且 review/done 前必须闭环）

| Issue ID | 归属 | 状态 | 阻断规则 | 证据 |
| --- | --- | --- | --- | --- |
| `PHASE-ISSUE-007` | `7-1-cli-shell-fake-runtime` | `OPEN` | `7-1` review 前未提供冲突态展示样张或产品接受记录，则不得 done（**只阻塞 done，不阻塞 dev 开工**） | `_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:32` |
| `PHASE-ISSUE-019` | `7-1-cli-shell-fake-runtime` | `OPEN` | `7-1` review 前无展示样张或产品接受记录，不得 done（**只阻塞 done，不阻塞 dev 开工**） | `_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:44` |

说明：台账 §2 阻断总则明确“本台账登记的问题均来自 Phase 0 人工验收的 P2 或产品确认项”，007/019 均源自 `phase1-audit.md` §6 产品判断项，属 ProductDecision。两条阻断规则均“只阻塞 done”，不阻塞 dev 开工；但因尚无产品确认，按规则上限为 CONDITIONAL_GO。

### PROCESS-GATE-ALL（非阻断，登记用）

| Issue ID | 归属 | 状态 | 说明 | 证据 |
| --- | --- | --- | --- | --- |
| `PHASE-ISSUE-001` | `PROCESS-GATE-ALL` | `OPEN` | done-registration 证据标准门禁；非开工阻断，dev 期间登记证据标准即可 | `_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:26` |

---

## Preconditions Checked（前置 Story 状态与产物证据）

> 不允许只看 sprint-status 状态。逐项核对前置 Story 正文 Status、Dev Agent Record、File List 与实际产物。

### 前置 1：`0-1-common-types-and-command-contracts`（RawCommand / SessionCommand / SourceRef）

- 正文 Status：`done`（`_bmad-output/implementation-artifacts/stories/0-1-common-types-and-command-contracts.md:7`）
- sprint-status：`done`（`_bmad-output/implementation-artifacts/sprint-status.yaml:28`）
- story-index：`done`（`_bmad-output/implementation-artifacts/stories/story-index.md:29`）
- Dev Agent Record：已填写（Agent Model Used: GPT-5 Codex；Debug Log；Completion Notes）（`0-1-common-types-and-command-contracts.md:173-194`）
- File List：已填写（`0-1-common-types-and-command-contracts.md:196-209`）
- 实际产物核对（全部存在）：
  - `superinterviewer/contracts/command.schema.json` — `RawCommand` 定义，`intent` 7 类枚举 `create_session`/`submit_answer`/`menu`/`done`/`exit`/`resolve_conflict`/`generate_report`（`superinterviewer/contracts/command.schema.json:48-58`），与 7-1 AC1 的 7 类意图逐一对应
  - `superinterviewer/contracts/command.schema.json:26-34` — `x-raw-intent-to-command-role` 映射，供 parser 对齐语义
  - `superinterviewer/contracts/common_types.schema.json` — `SourceRef`/`PrivacyClass`/`Confidence`
  - fixtures：`raw_command_valid.json`、`raw_command_invalid.json`、`session_command_valid.json`、`session_command_invalid.json`、`common_types_valid.json`、`common_types_invalid.json`（均存在于 `superinterviewer/contracts/fixtures/`）
  - `tests/test_contract_schemas.py` — 存在
- 结论：**done + 产物齐备**，无 `BLOCKED_PREDECESSOR_STATUS` / `BLOCKED_PREDECESSOR_ARTIFACTS`。

### 前置 2：`0-8-cli-view-model-schema`（CliViewModel schema + fixtures）

- 正文 Status：`done`（`_bmad-output/implementation-artifacts/stories/0-8-cli-view-model-schema.md:7`）
- sprint-status：`done`（`_bmad-output/implementation-artifacts/sprint-status.yaml:35`）
- story-index：`done`（`_bmad-output/implementation-artifacts/stories/story-index.md:36`）
- Dev Agent Record：已填写（Agent Model Used: GPT-5 Codex；Debug Log；Completion Notes）（`0-8-cli-view-model-schema.md:229-279`）
- File List：已填写（`0-8-cli-view-model-schema.md:281-297`）
- 实际产物核对（全部存在）：
  - `superinterviewer/contracts/cli_view_model.schema.json` — 13 个 `allowed_actions[].action` 枚举（`superinterviewer/contracts/cli_view_model.schema.json:182-196`），与 7-1 AC7-13 的菜单动作全集一致
  - 禁止字段声明 `event_type`/`state_change`/`DomainEvent`/`hidden_chain_of_thought` + 3 项内容语义（`superinterviewer/contracts/cli_view_model.schema.json:8-16`），结构化 `not` 约束（`:142-168`），与 7-1 AC13 一致
  - `lifecycle_state` 枚举 `in_progress`/`pending_report`/`completed`/`null`（`superinterviewer/contracts/cli_view_model.schema.json:52-63`），`blocking_issue` 枚举 `null`/`fact_conflict`（`:65-71`），`state_decision` 三态（`:72-79`）——支撑 7-1 AC7-11 的五种菜单状态
  - `next_actions[].action` 收窄为 FR-9 四值 `follow_up`/`repeat_answer`/`select_coverage`/`end_session`（`superinterviewer/contracts/cli_view_model.schema.json:366-371`）
  - 校验入口 `superinterviewer/contracts/cli_view_model_validate.py`、`superinterviewer/contracts/validate.py` — 存在
  - fixtures（8 个，均存在）：`success_full.json`、`success_fact_conflict_narrowed.json`、`invalid_action_enum.json`、`invalid_forbidden_field.json`、`invalid_lifecycle_state.json`、`invalid_missing_training_disclaimer.json`、`invalid_next_action_generate_report.json`、`invalid_source_ref_missing_summary.json`（`superinterviewer/contracts/fixtures/cli_view_model/`）
  - `tests/test_cli_view_model_contract.py` — 存在
- 结论：**done + 产物齐备**，无 `BLOCKED_PREDECESSOR_STATUS` / `BLOCKED_PREDECESSOR_ARTIFACTS`。AC15 要求 fake_runtime 复用/对齐 0-8 fixtures，目标 fixtures（`success_full.json`、`success_fact_conflict_narrowed.json`）已就绪。

### 3-8 特殊规则核对
目标 Story 不是 `3-8-real-model-harness-integration`，6-3/6-4/6-5/6-6 + prompt_template.md/output_schema.json/fixture/contract.json 额外检查不适用。

### 工作区现状
- `superinterviewer/cli/` 目录尚不存在（Glob 无结果）——7-1 为全新创建，无既有文件冲突。
- `superinterviewer/runtime/runtime.py:64` 已存在真实签名 `SuperInterviewerRuntime.handle_raw_command(self, raw: RawCommand) -> CliViewModel`，fake_runtime 可对齐该签名形状（见 *Required During Dev*）。

---

## 控制边界与 FA-INV-01~10 一致性核对

`final-architecture-v1.md:249-260` 定义 FA-INV-01~10。`final-architecture-v1.md:43` 的 `cli/` 行规定 CLI“采集命令、展示状态感知菜单、提交 RawCommand；不直接读写会话状态”。7-1 的边界行为与全部 10 条不变量一致：

| 不变量 | 一致性 | 证据 |
| --- | --- | --- |
| FA-INV-01 Runtime 唯一 CONTROL_PLANE | ✅ parser 只生成 RawCommand，不做流程决策；CLI 唯一调用 fake_runtime.handle_raw_command | `7-1-cli-shell-fake-runtime.md:77,95-99` |
| FA-INV-02 Runtime 唯一 STATE OWNER | ✅ RawCommand 不携带状态写入字段；renderer 防御性拒绝禁止字段；不读写 state.json/events.jsonl | `7-1-cli-shell-fake-runtime.md:78,95-98` |
| FA-INV-03 Runtime 唯一 FLOW OWNER | ✅ `/done` 仅结束意图、`/exit` 不修改状态；renderer 不做流程决策 | `7-1-cli-shell-fake-runtime.md:79,97` |
| FA-INV-04 Agent 只拥有 EXECUTION | ✅（N/A）CLI 不调用 Agent | `7-1-cli-shell-fake-runtime.md:96` |
| FA-INV-05 Tool 只拥有 TOOL ACCESS | ✅（N/A）CLI 不调用 Tool | `7-1-cli-shell-fake-runtime.md:96` |
| FA-INV-06 Memory 只拥有 MEMORY | ✅（N/A）CLI 不访问 storage/memory | `7-1-cli-shell-fake-runtime.md:95,98` |
| FA-INV-07 策略由 Runtime 强制 | ✅ renderer 防御性拒绝 ≠ 流程决策，明确声明 | `7-1-cli-shell-fake-runtime.md:97` |
| FA-INV-08 框架输出须降级 | ✅（N/A）CLI 不产出框架输出 | — |
| FA-INV-09 events.jsonl 事实源 / state.json 快照 | ✅ CLI 不直接读 events.jsonl/state.json，启动恢复只读 Runtime 只读快照 | `7-1-cli-shell-fake-runtime.md:40,95,98`；`execution_graph.md:157` |
| FA-INV-10 fact_conflict 正交阻塞，非第四态 | ✅ AC9 按 `blocking_issue=fact_conflict` 收窄，与 lifecycle_state 正交 | `7-1-cli-shell-fake-runtime.md:28,53-54`；`cli_view_model.schema.json:65-71` |

> 备注（P2 级，非阻断）：7-1 Dev Notes “契约不变量”一节仅显式点名 FA-INV-01/02/03（`7-1-cli-shell-fake-runtime.md:77-80`），FA-INV-09/FA-INV-10 仅在行为层遵守未显式引用 ID。不影响实现判断，建议在实现/Dev Agent Record 中补引 FA-INV-09/10 以增强可追溯性（见 *Required During Dev* #6）。

---

## References 核对（引用是否足以支撑执行）

抽查 7-1 References（`7-1-cli-shell-fake-runtime.md:143-168`）中关键引用，行号均准确，未发现会影响实现判断的模糊引用：

| 引用 | 核对结果 |
| --- | --- |
| `final-architecture-v1.md#1.1 架构模块边界表（cli/ 行）, 39-49行` | ✅ `final-architecture-v1.md:43` cli/ 行在 39-49 区间 |
| `final-architecture-v1.md#5 最终不变量 FA-INV-01~03, 247-260行` | ✅ `final-architecture-v1.md:249-260` FA-INV 表 |
| `mvp_execution_design.md#2.7 CliViewModel schema, 429-536行` | ✅ `mvp_execution_design.md:429` §2.7，禁止字段 `:534-536` |
| `mvp_execution_design.md#3.1 主流程, 538-554行` | ✅ `mvp_execution_design.md:540-554` Step 1/11 |
| `mvp_execution_design.md#3.2 状态规则, 566-599行` | ✅ `mvp_execution_design.md:556-599`，fact_conflict 收窄 `:574` |
| `mvp_execution_design.md#3.3 依赖方向与禁止依赖, 600-621行` | ✅ `mvp_execution_design.md:600-621`，cli/ 禁止 `:619`，依赖方向 `:604-611` |
| `contraction.md#2.1 RawCommand->SessionCommand mapping, 335-353行` | ✅ `contraction.md:335-353`，CLI 只生成命令不写事件 `:339` |
| `epics_v2-1.md#EPIC 7, 192-217行` | ✅ `epics_v2-1.md:192-217`，Scope.out `:199`，Control Boundary `:204`，AC `:205-210` |
| `execution_graph.md#L6 CLI Layer, 78-86行` | ✅ `execution_graph.md:78-86` |
| `execution_graph.md#FORBIDDEN DEPENDENCIES, 150-159行` | ✅ `execution_graph.md:150-159`，CLI cannot access EventStore `:157` |
| `execution_graph.md#MOCK STRATEGY MAP, 186-197行` | ✅ `execution_graph.md:186-197`，L6 full fake `:196` |
| `execution_graph.md#STORY EXECUTION ORDER Story 9, 198-215行` | ✅ `execution_graph.md:214` Story 9；`epics_v2-1.md`/`execution_graph.md:223` P3 并行簇 |

> 备注（P2 级，非阻断）：7-1 正文 `:11` 叙述“就绪条件为 Story 1 + Story 2 完成（约等于 0-1/0-8 契约 + 1-1/1-2 Runtime 基础组件）”，与权威的“依赖前置”一节（`:102-105`，仅依赖 0-1/0-8、明确“不依赖任何尚在开发中的 Runtime”）存在轻微表述歧义。但 `story-index.md:65` 与依赖前置一节一致仅列 0-1/0-8，且 1-1/1-2 均已 done（`sprint-status.yaml:39-40`），不影响实现判断。

> 备注：`prd-rewritten-v2.1.md`（FR-6/FR-7/FR-8）不在本次必读输入清单内，未独立核对其行号；但 7-1 AC7-13 已自含 FR-8 五种状态展示规则，AC 内容自洽，不阻塞实现。

---

## Ledger Findings

逐条筛选台账中 `归属 Story = 7-1` 或 `PROCESS-GATE-ALL` 的问题：

| Issue ID | 归属 | 触发时机 | 状态 | 是否影响开工 | 处理 |
| --- | --- | --- | --- | --- | --- |
| `PHASE-ISSUE-007` | 7-1 | 7-1 preflight、dev、review | OPEN | 不阻塞开工（阻断规则只阻塞 done） | 写入执行计划：review 前补冲突态展示样张/产品确认 |
| `PHASE-ISSUE-019` | 7-1 | 7-1 preflight、dev、review | OPEN | 不阻塞开工（阻断规则只阻塞 done） | 写入执行计划：review 前补一屏展示样张/产品确认 |
| `PHASE-ISSUE-001` | PROCESS-GATE-ALL | 每个 Story done registration | OPEN | 不阻塞开工（done 门禁） | dev 期间登记证据标准 |

台账其余 025 条问题归属其他 Story（0-1/1-2/1-3/1-4/1-5/2-1/3-x/4-1/5-1/5-2/6-x），与 7-1 无归属关系，列入 *Out of Scope Issues*。

---

## In Scope Issues（归属 7-1，须在本 Story 处理）

1. **`PHASE-ISSUE-007`**（P2 / ProductDecision，OPEN）：`fact_conflict` 的 CLI 文案表达待打磨。7-1 review 前须提供冲突态展示样张或产品接受记录。
   - 证据：`_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:32`
2. **`PHASE-ISSUE-019`**（P2 / ProductDecision，OPEN）：CLI fake runtime 须产出一屏展示样张，并由产品确认动作原因、引用摘要、路径暴露和文案语气。7-1 review 前须提供样张或产品接受记录。
   - 证据：`_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:44`

---

## Out of Scope Issues（不归属 7-1，本 Story 不处理）

| Issue ID | 归属 | 状态 | 说明 |
| --- | --- | --- | --- |
| `PHASE-ISSUE-002` | 1-2 | RESOLVED | 命名沿用，已闭环 |
| `PHASE-ISSUE-003` | 5-1 | RESOLVED | SourceRef 字段决策已闭环 |
| `PHASE-ISSUE-004` | 2-1 | RESOLVED | event_id 拒绝证据已闭环 |
| `PHASE-ISSUE-005` | 1-4 | RESOLVED | payload 矩阵核对已闭环 |
| `PHASE-ISSUE-006` | 1-1 | RESOLVED | fact_conflict 正向 fixture 已闭环 |
| `PHASE-ISSUE-008` | 1-3 | RESOLVED | 隐藏思维链策略已闭环 |
| `PHASE-ISSUE-009` | 4-1 | OPEN | 工具白名单/隐私边界，不属 7-1 |
| `PHASE-ISSUE-010`~`016` | 6-3~6-9 | OPEN | Skill 内容定义，不属 7-1 |
| `PHASE-ISSUE-017` | 1-3 | RESOLVED | retry/blocking 语义已闭环 |
| `PHASE-ISSUE-018` | 3-5 | RESOLVED | reviewer 三态样例已闭环 |
| `PHASE-ISSUE-020`~`028` | 0-1/1-3/1-4/1-5/2-1/3-5/5-2 | RESOLVED | 已闭环，不属 7-1 |

---

## Required During Dev（必须写入本 Story 执行计划）

1. **冲突态样张（PHASE-ISSUE-007）**：在 dev 期间为 `blocking_issue=fact_conflict` 状态产出一屏 CLI 展示样张，文案须用户可理解（动作收窄说明），并在 review 前取得产品接受记录；闭环后写回 7-1 Dev Agent Record 与台账。
2. **一屏样张 + 产品确认（PHASE-ISSUE-019）**：fake_runtime 须产出一屏展示样张（覆盖 FR-8 五种状态），并由产品确认 `allowed_actions[].reason`、`source_refs.summary` 粒度、`card_paths` 路径暴露、`message` 文案语气；review 前完成，闭环后写回 Dev Agent Record 与台账。
3. **fake_runtime 签名对齐**：`fake_runtime.handle_raw_command(raw) -> CliViewModel` 须与真实 `SuperInterviewerRuntime.handle_raw_command(self, raw: RawCommand) -> CliViewModel`（`superinterviewer/runtime/runtime.py:64`）签名形状一致，便于 7-2 无痛替换。注意 `RawCommand` Python 类型位于 `superinterviewer/runtime/command_router.py`（`runtime.py:7`），而 7-1 不得 import `runtime/`；按 Story 授权（`7-1-cli-shell-fake-runtime.md:103-104`），可在 `cli/` 内定义对齐 `command.schema.json` / `cli_view_model.schema.json` 的本地类型（TypedDict/dict）并标注 `# TODO`，不得重新定义字段名或枚举 token。
4. **复用 0-8 fixtures（AC15）**：fake_runtime 五种状态的固定 `CliViewModel` 应直接复用/对齐 0-8 产出的 `success_full.json`、`success_fact_conflict_narrowed.json` 等（`superinterviewer/contracts/fixtures/cli_view_model/`），不重复造轮子。
5. **禁止依赖强制**：`parser.py`/`renderer.py`/`fake_runtime.py`/`session_loop.py` 均不得 import `superinterviewer/storage/`、`runtime/`、`agents/`、`tools/`、`skills/`、`context/`，不得调用 `append_event`/`rebuild_state`（`7-1-cli-shell-fake-runtime.md:39,88,95-99`；`execution_graph.md:157`；`mvp_execution_design.md:619`）。依赖方向 `cli -> runtime -> agents` 不可逆（`mvp_execution_design.md:604-611`）。
6. **不变量可追溯（建议）**：在实现注释/Dev Agent Record 中显式补引 FA-INV-09（events.jsonl 事实源/state.json 快照）与 FA-INV-10（fact_conflict 正交阻塞），弥补 Dev Notes 仅点名 FA-INV-01/02/03 的缺口。
7. **台账门禁（PHASE-ISSUE-001）**：done registration 时须写明采用的 review/re-review 证据标准（`PASS` / `Done Eligibility=YES` / `Allowed Status Transition=review -> done`），否则登记降级为 `BLOCKED_LEDGER_OPEN`。

---

## Files Read（实际读取文件）

1. `_bmad-output/implementation-artifacts/stories/7-1-cli-shell-fake-runtime.md`
2. `_bmad-output/implementation-artifacts/stories/story-index.md`
3. `_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md`
4. `_bmad-output/implementation-artifacts/sprint-status.yaml`
5. `_bmad-output/implementation-artifacts/stories/0-1-common-types-and-command-contracts.md`
6. `_bmad-output/implementation-artifacts/stories/0-8-cli-view-model-schema.md`
7. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md`
8. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md`（§2.7/§3.1/§3.2/§3.3，行 429-628）
9. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md`
10. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md`
11. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md`
12. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_contract_binding.md`
13. `superinterviewer/contracts/command.schema.json`（产物核对）
14. `superinterviewer/contracts/cli_view_model.schema.json`（产物核对）
15. `superinterviewer/runtime/runtime.py`（fake_runtime 签名对齐核对）
16. Glob 核对：`superinterviewer/contracts/**/*`、`superinterviewer/cli/**/*`（空）、`superinterviewer/runtime/**/*.py`、`tests/**/*.py`

---

## Evidence（关键证据，file_path:line_number）

- 目标 Story Status=ready-for-dev：`_bmad-output/implementation-artifacts/stories/7-1-cli-shell-fake-runtime.md:3`
- 7-1 控制边界 ORCHESTRATION：`_bmad-output/implementation-artifacts/stories/7-1-cli-shell-fake-runtime.md:71`
- 7-1 依赖前置仅 0-1/0-8、无硬性阻塞：`_bmad-output/implementation-artifacts/stories/7-1-cli-shell-fake-runtime.md:102-105`
- 7-1 fake 策略 full fake：`_bmad-output/implementation-artifacts/stories/7-1-cli-shell-fake-runtime.md:110-112`；`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md:196`
- 7-1 禁止边界：`_bmad-output/implementation-artifacts/stories/7-1-cli-shell-fake-runtime.md:88,95-99`
- 7-1 显式不变量 FA-INV-01/02/03：`_bmad-output/implementation-artifacts/stories/7-1-cli-shell-fake-runtime.md:77-80`
- 前置 0-1 done：`_bmad-output/implementation-artifacts/stories/0-1-common-types-and-command-contracts.md:7`；`_bmad-output/implementation-artifacts/sprint-status.yaml:28`；`_bmad-output/implementation-artifacts/stories/story-index.md:29`
- 0-1 File List：`_bmad-output/implementation-artifacts/stories/0-1-common-types-and-command-contracts.md:196-209`
- RawCommand 7 类 intent 枚举：`superinterviewer/contracts/command.schema.json:48-58`
- 前置 0-8 done：`_bmad-output/implementation-artifacts/stories/0-8-cli-view-model-schema.md:7`；`_bmad-output/implementation-artifacts/sprint-status.yaml:35`；`_bmad-output/implementation-artifacts/stories/story-index.md:36`
- 0-8 File List：`_bmad-output/implementation-artifacts/stories/0-8-cli-view-model-schema.md:281-297`
- CliViewModel 13 个 allowed_actions 枚举：`superinterviewer/contracts/cli_view_model.schema.json:182-196`
- CliViewModel 禁止字段：`superinterviewer/contracts/cli_view_model.schema.json:8-16,142-168`
- CliViewModel lifecycle/blocking/state_decision 枚举：`superinterviewer/contracts/cli_view_model.schema.json:52-79`
- next_actions FR-9 四值：`superinterviewer/contracts/cli_view_model.schema.json:366-371`
- 真实 Runtime 签名（fake 对齐基准）：`superinterviewer/runtime/runtime.py:64`；RawCommand 导入 `:7`；CliViewModel=JsonObject `:37`；`_view` 产出 14 字段 `:229-239`
- FA-INV-01~10：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:249-260`
- cli/ 模块边界：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:43`
- L6 CLI 节点 / 禁止依赖 / 关键路径：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md:78-86,150-159,157,196,214,223`
- EPIC 7 Scope/Control Boundary/AC：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md:192-217`
- §2.7 CliViewModel / §3.1 主流程 / §3.2 状态规则 / §3.3 依赖方向：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md:429-536,538-554,556-599,600-621`
- contraction §0 CL-INV / §1.7 / §2.1：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md:7-16,207-331,335-353`
- E-07 契约绑定：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_contract_binding.md:16,29`
- 台账 007（7-1，OPEN，只阻塞 done）：`_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:32`
- 台账 019（7-1，OPEN，只阻塞 done）：`_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:44`
- 台账 001（PROCESS-GATE-ALL，OPEN，done 门禁）：`_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:26`
- `cli/` 目录不存在（Glob 无结果）→ 全新创建无冲突

---

## Execution Advice（是否允许进入 bmad-dev-story）

**CONDITIONAL_GO —— 有条件允许进入 `bmad-dev-story`。**

- 前置条件全部满足：`0-1`、`0-8` 均 done 且产物齐备；控制边界与 FA-INV-01~10 一致；引用充分；`cli/` 为全新目录无冲突；fake_runtime 签名对齐基准（`runtime.py:64`）已存在。
- 因 Verdict 非 GO（命中 2 条 P2/ProductDecision 且无产品确认），**不得无条件建议执行实现**。允许进入 `bmad-dev-story` 的前提是：本报告 *Required During Dev* 全部写入 Story 执行计划，且其中 #1（冲突态样张）、#2（一屏样张 + 产品确认）两项必须在 review 前完成并写回台账 `PHASE-ISSUE-007`/`019`，否则不得登记 done。
- 若产品侧在 dev 启动前已明确“接受当前文档声明、暂不出样张”，则可将 007/019 状态推进为 ACCEPTED 并附产品签字，届时可升级为 GO；当前无该证据，维持 CONDITIONAL_GO。
