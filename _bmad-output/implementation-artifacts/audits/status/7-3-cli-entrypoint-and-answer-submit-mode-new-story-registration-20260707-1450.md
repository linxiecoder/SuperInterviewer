# Status Registration：7-3-cli-entrypoint-and-answer-submit-mode

- Story Key：`7-3-cli-entrypoint-and-answer-submit-mode`
- 登记类型：**`new-story-registration`**（**不是** `review -> done`）
- 登记时间：2026-07-07 14:50（Asia/Shanghai，+0800）
- 登记模式：`status-registration-only`（仅状态登记与允许范围内的同步；未编写任何产品代码、未新增测试、未提交代码实现）
- 状态源：Story 正文（`_bmad-output/implementation-artifacts/stories/7-3-cli-entrypoint-and-answer-submit-mode.md`）+ `_bmad-output/implementation-artifacts/sprint-status.yaml`。`story-index.md` 仅作投影索引，不作为 source of truth。

## Before / After

| 项 | Before | After |
| --- | --- | --- |
| `7-3-cli-entrypoint-and-answer-submit-mode` Story 文件 | 不存在 | 存在，`Status: ready-for-dev` |
| `sprint-status.yaml` → `development_status.7-3-cli-entrypoint-and-answer-submit-mode` | 不存在 | `ready-for-dev` |
| `sprint-status.yaml` → `last_updated` | `2026-07-07 12:30` | `2026-07-07 14:50` |
| `sprint-status.yaml` Story 总数 | 40 | 41 |
| `story-index.md` Story 总数 / `ready-for-dev` 计数 | 40 / 11 | 41 / 12 |
| `7-1-cli-shell-fake-runtime` | `done` | `done`（未变） |
| `7-2-session-interaction-loop-integration` | `done` | `done`（未变） |
| `3-8-real-model-harness-integration` | `blocked` | `blocked`（未变） |
| `6-3`/`6-4`/`6-5`/`6-6` | `ready-for-dev` | `ready-for-dev`（未变） |
| `epic-7` | `in-progress` | `in-progress`（未变） |

## 登记性质声明

- 本次登记是 **`new-story-registration`**：把 EPIC 7 follow-up Story `7-3-cli-entrypoint-and-answer-submit-mode` 新增为 `ready-for-dev`。
- 本次登记 **不是** `review -> done`：`7-3` 尚未进入开发，没有 code-review / re-review 证据，不触发 `Done Eligibility` / `Allowed Status Transition: review -> done` 判定。
- 本次登记 **不编写任何产品代码、不新增测试、不提交代码实现**（`status-registration-only`）。
- 本次登记 **不回滚** `7-1` / `7-2` 的 `done`，**不改变** `3-8` 的 `blocked`，**不推进** `3-8`。

## 交叉核对依据

状态登记前已交叉核对以下来源（不止 `story-index.md`）：

- `AGENTS.md`（根）与 `_bmad-output/implementation-artifacts/AGENTS.md`：`status-registration-only` 授权面、`CONDITIONAL_GO` 非硬停需先 triage、`story-index.md` 仅投影索引。
- `_bmad-output/implementation-artifacts/sprint-status.yaml`：`epic-7: in-progress`、`7-1: done`、`7-2: done`、`3-8: blocked`、`6-3`~`6-6: ready-for-dev`；命名规则 `{epic_num}-{story_num}-{slug}`；follow-up 先例（`1-5-runtime-gap-repair`、`1-5-menu-actions-repair` 不回滚 `1-5` done）。
- `_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md`：`PHASE-ISSUE-001`（`PROCESS-GATE-ALL`）`OPEN`，非本 Story dev/review 阻塞项；`PHASE-ISSUE-010`~`013` 约束 `3-8` 在 `6-3`~`6-6` 未 done 前保持 `blocked`，与 `7-3` 无归属关系。
- `_bmad-output/implementation-artifacts/stories/7-1-cli-shell-fake-runtime.md`（done）：`parser.py`/`renderer.py`/`fake_runtime.py`/`session_loop.py` 已产出，多行回答走 `submit_answer` 路径，`/exit` 只读。
- `_bmad-output/implementation-artifacts/stories/7-2-session-interaction-loop-integration.md`（done）：`run_session_loop` 已接入真实 `SuperInterviewerRuntime.handle_raw_command`，`ParseError` 后续跑，`/exit` 无副作用，CLI 边界扫描已落地。
- `_bmad-output/implementation-artifacts/audits/code-review/7-2-session-interaction-loop-integration-re-review-20260707-1230.md`：`Verdict: PASS` / `Done Eligibility: YES` / `Allowed Status Transition: review -> done`（7-2 的 done 证据，非 7-3）。
- `_bmad-output/implementation-artifacts/stories/3-8-real-model-harness-integration.md`（blocked）：`6-3`/`6-4`/`6-5`/`6-6` 为真实模型接入硬前置；明确不是 `7-3` blocker。
- 真实源码现状：
  - `superinterviewer/cli/session_loop.py`：`run_session_loop(runtime, *, input_stream, output_stream)` 按行读取，无 `/answer`/`/send`/`/cancel` 多行收集态。
  - `superinterviewer/cli/parser.py`：`RawIntent` 7 类枚举（`create_session`/`submit_answer`/`menu`/`done`/`exit`/`resolve_conflict`/`generate_report`），`/answer` 当前会触发 `ParseError`。
  - `superinterviewer/runtime/runtime.py`：`SuperInterviewerRuntime.handle_raw_command(raw: RawCommand) -> CliViewModel` 真实实例方法。
  - `superinterviewer/runtime/dependencies.py`：`RuntimeDependencies(store, memory, context_builder, skill_loader, agent_harness, reviewer_harness, validation_gate)`。
  - `Glob superinterviewer/**/__main__.py`：**无任何匹配**——确认当前不存在 `python -m superinterviewer` 入口（`7-3` 要补的缺口）。
  - 生产装配类已就绪：`storage/workspace_store.py::WorkspaceStore`、`context/memory_read_adapter.py::MemoryReadAdapter`（5-1）、`context/context_pack_builder.py::ContextPackBuilder`（5-2）、`skills/loader.py::SkillLoader`（6-1）、`runtime/validation_gate.py::RuntimeValidationGate`（1-3）、`agents/reviewer.py::ReviewerAgentFakeHarness`（3-5）、`agents/fake_harness.py::FakeAgentHarness`（3-x fake，`3-8` blocked 前提下使用）。

## CONDITIONAL_GO Triage

- 触发：MVP / CLI 闭环 `CONDITIONAL_GO` 的两项用户可见缺口——(a) fake 内容（Runtime 仍用 fake harness，因 `3-8` blocked）；(b) 无可启动 CLI 入口（无 `__main__.py`、无组合根）。
- Triage 结论：**非硬停**。
  - 缺口 (a) fake 内容：归属 `6-3`~`6-6` + `3-8` 轨道，**不属于 `7-3`**；`3-8` 保持 `blocked`，`6-3`~`6-6` 保持 `ready-for-dev`，均非 `7-3` blocker。
  - 缺口 (b) CLI 入口/交互提交：**属于 `7-3`**；本 Story 予以承接。
- 无 `NO_GO`，无真实越权 blocker。`PHASE-ISSUE-001`（`PROCESS-GATE-ALL`）为非阻塞门禁，仅约束后续 `review -> done` 登记。

## PHASE-ISSUE-001

- 当前状态：`OPEN`。
- 类型：`PROCESS-GATE-ALL`。
- 判定：非本 Story `new-story-registration` 阻塞项；本次登记不修改台账。后续 `7-3` 若进入 `review -> done`，需在 done-registration 引用 code-review/re-review 的 `PASS` / `Done Eligibility: YES` / `Allowed Status Transition: review -> done` 证据标准。

## 新增 / 修改的文件

- 新增：`_bmad-output/implementation-artifacts/stories/7-3-cli-entrypoint-and-answer-submit-mode.md`（`Status: ready-for-dev`）。
- 修改：`_bmad-output/implementation-artifacts/sprint-status.yaml`（新增 `7-3` 条目为 `ready-for-dev`；`last_updated` → `2026-07-07 14:50`；Story 总数 40 → 41）。
- 修改：`_bmad-output/implementation-artifacts/stories/story-index.md`（新增 `7-3` 行；总数/计数同步；`new-story-registration` 说明）。
- 新增：本状态登记报告 `_bmad-output/implementation-artifacts/audits/status/7-3-cli-entrypoint-and-answer-submit-mode-new-story-registration-20260707-1450.md`。
- 未修改：`7-1`/`7-2`/`3-8` Story 正文、`superinterviewer/` 下任何产品代码、`tests/` 下任何测试、`phase-issue-ledger.md` 台账正文。

## 下一步

- 下一步是对 `7-3-cli-entrypoint-and-answer-submit-mode` 执行 `preflight`，然后进入 `dev-story`；**不是**直接执行 `3-8`。
- `7-3` 实现完成后必须停在 `review`，不得直接登记 `done`；`done` 需等待 code-review / re-review 的 `PASS` / `Done Eligibility: YES` / `Allowed Status Transition: review -> done`。
