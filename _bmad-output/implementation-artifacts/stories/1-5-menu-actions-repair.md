---
baseline_commit: cd2406c54f79506e7755e90b6ee36398391d8549
---

# Story 1-5: Menu Actions Repair（Runtime /menu allowed_actions 收尾修复）

Status: done

> **背景与来源**：7-2 P2 修复后，最新复审结论（用户提供）新增 P1 `NF-1` / `SCOPE_VIOLATION_RUNTIME_MODIFICATION`：`superinterviewer/runtime/runtime.py`、`superinterviewer/runtime/runtime_support.py` 中的 `/menu allowed_actions` 修复逻辑正确，但违反 `7-2-session-interaction-loop-integration` Dev Notes 的“不得修改 runtime.py”边界。按“路径 1：归属剥离”，该 Runtime 层修复保留功能行为，但归属到本 1-5 follow-up；7-2 只保留 CLI/session loop 与集成测试范围内的改动。

## Story

作为 Runtime Core Loop 的维护者，
我想要让真实 Runtime 在处理 `/menu` 只读命令时返回与当前会话状态匹配的 `allowed_actions`，
以便 CLI renderer 不再只能从 `ReadOnly` 命令级决策得到 `[exit]`，而是能观察到符合 FR-8 的状态级菜单动作集合。

## Acceptance Criteria（验收标准）

1. `/menu` 在 `no_active`、`in_progress`、`pending_report`、`completed`、`blocking_issue=fact_conflict` 五类状态下返回状态级 `allowed_actions`。
2. 非 `/menu` 命令仍沿用命令级 `StateDecision` 派生动作，不把状态级菜单动作扩散到提交/只读短路之外。
3. 该修复归属 Runtime follow-up，不计入 7-2 的代码归属或 7-2 code commit。
4. 7-2 可继续用真实集成测试观察该 Runtime 行为，但 7-2 Story/File List 不声明拥有 `runtime.py` / `runtime_support.py`。

## Tasks / Subtasks（任务/子任务）

- [x] Task 1：在 Runtime support 层提供状态级 `/menu` actions 映射。
- [x] Task 2：让 `SuperInterviewerRuntime._view()` 仅在当前命令为 `read_only_menu` 时使用状态级 menu actions。
- [x] Task 3：保留非 `/menu` 命令的原有 `_actions(StateDecision)` 语义。
- [x] Task 4：通过 7-2 真实集成测试观察五状态 `/menu` 输出；本 Story 后续 re-review 可决定是否需要补独立 Runtime focused test。

## Dev Notes（开发说明）

### 归属边界

- 本 Story 是 `1-5-runtime-full-closed-loop` 的 follow-up，不回滚 `1-5-runtime-full-closed-loop` 或 `1-5-runtime-gap-repair` 的 `done` 状态。
- 本 Story 可拥有：
  - `superinterviewer/runtime/runtime.py`
  - `superinterviewer/runtime/runtime_support.py`
- 本 Story 不拥有 7-2 的 CLI 接线职责：
  - `superinterviewer/cli/session_loop.py`
  - `superinterviewer/cli/renderer.py`
  - `tests/test_session_interaction_loop_integration.py`

### 设计取舍

- `_actions(StateDecision.READ_ONLY)` 仍表示命令级只读短路动作，因此保留 `[exit]` 语义。
- `/menu` 是状态展示命令，`allowed_actions` 应表达 FR-8 状态级菜单动作集合；因此 `_view()` 在 `command_role == "read_only_menu"` 时改用状态级 `_menu_actions(lifecycle_state, blocking_issue)`。

## Dev Agent Record（开发代理记录）

### Agent Model Used

Codex GPT-5

### Debug Log References

- 2026-07-06 22:48：按 NF-1 归属剥离要求创建本 follow-up，承接当前未提交的 Runtime `/menu allowed_actions` 修复。
- 当前功能修复点：`runtime.py` 在 `_view()` 内对 `read_only_menu` 分支使用 `_menu_actions(...)`；`runtime_support.py` 新增 `_menu_actions(...)` 与 `_named_actions(...)`。
- 归属修复报告：`_bmad-output/implementation-artifacts/audits/fixes/7-2-nf-1-ownership-split-20260706-2248.md`。

### Completion Notes List

- Result：`READY_FOR_REVIEW`。
- Runtime 修复保留，不回退功能行为。
- 7-2 不再声明拥有 `runtime.py` / `runtime_support.py`；这两个文件归属本 follow-up。
- `PHASE-ISSUE-001` 保持 `OPEN`；本 Story 未执行任何 `review -> done` 状态登记。

### File List

- `_bmad-output/implementation-artifacts/stories/1-5-menu-actions-repair.md`
- `_bmad-output/implementation-artifacts/audits/fixes/7-2-nf-1-ownership-split-20260706-2248.md`
- `_bmad-output/implementation-artifacts/audits/code-review/1-5-menu-actions-repair-review-20260707-0034.md`
- `_bmad-output/implementation-artifacts/sprint-status.yaml`
- `_bmad-output/implementation-artifacts/stories/story-index.md`
- `superinterviewer/runtime/runtime.py`
- `superinterviewer/runtime/runtime_support.py`
- `_bmad-output/implementation-artifacts/audits/status/1-5-menu-actions-repair-done-registration-20260707-0034.md`

### Change Log

- 2026-07-06：新增 1-5 follow-up `1-5-menu-actions-repair`，承接 7-2 NF-1 中 runtime `/menu allowed_actions` 修复的代码归属；状态设为 `review`，等待独立 review。
- 2026-07-07：独立 code-review `PASS` / `Done Eligibility=YES` / `Allowed Status Transition=review -> done`（`_bmad-output/implementation-artifacts/audits/code-review/1-5-menu-actions-repair-review-20260707-0034.md`）；代码提交 `6d41024`；状态 `review -> done`，`PHASE-ISSUE-001` 保持 `OPEN`。
