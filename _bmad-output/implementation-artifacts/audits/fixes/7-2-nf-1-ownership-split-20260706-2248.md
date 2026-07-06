# 7-2 NF-1 Ownership Split Fix Report

- 修复对象：`NF-1` / `SCOPE_VIOLATION_RUNTIME_MODIFICATION`
- 目标 Story：`7-2-session-interaction-loop-integration`
- 修复时间：2026-07-06 22:48
- 修复模式：归属剥离，不回退已验证正确的 Runtime 修复

## Result

`NF-1_CLOSED_BY_OWNERSHIP_TRANSFER`

## Source Evidence

- 指定必读审计：`_bmad-output/implementation-artifacts/audits/code-review/7-2-session-interaction-loop-integration-review-20260706-2123.md`
  - 该审计结论为 `PASS` / `Done Eligibility：YES`，并把 `allowed_actions` 不一致列为 P2-1。
- 最新 7-2 re-review 结论：用户提供为 `FAIL`，新增 P1 `NF-1` / `SCOPE_VIOLATION_RUNTIME_MODIFICATION`。
  - 本地仓库未发现单独保存的 `*7-2*re-review*.md` 或包含 `NF-1` 文本的报告文件。
  - 本报告承接该最新 FAIL 结论，作为本次归属修复证据。
- Story 边界：`_bmad-output/implementation-artifacts/stories/7-2-session-interaction-loop-integration.md`
  - Dev Notes 明确 7-2 不得修改 `superinterviewer/runtime/runtime.py`。
- Ledger：`_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md`
  - `PHASE-ISSUE-001` 保持 `OPEN`，本次不关闭。

## Ownership Decision

| 文件 | 功能事实 | 归属结论 |
| --- | --- | --- |
| `superinterviewer/runtime/runtime.py` | `_view()` 对 `read_only_menu` 使用状态级 menu actions | 转入 `1-5-menu-actions-repair` |
| `superinterviewer/runtime/runtime_support.py` | 新增 `_menu_actions()` / `_named_actions()` | 转入 `1-5-menu-actions-repair` |
| `superinterviewer/cli/session_loop.py` | CLI 持续循环与 `ParseError` 后继续读取 | 保留 7-2 |
| `tests/test_session_interaction_loop_integration.py` | 真实 Runtime 集成测试，观察 `/menu` 五状态与 CLI loop 行为 | 保留 7-2 集成测试范围 |

## 1-5 Follow-up

- 新增 Story：`_bmad-output/implementation-artifacts/stories/1-5-menu-actions-repair.md`
- Story Key：`1-5-menu-actions-repair`
- Status：`review`
- sprint-status：新增 `1-5-menu-actions-repair: review`
- story-index：新增对应 E-01 / CONTROL_PLANE row

## 7-2 Scope After Split

7-2 当前只保留以下范围：

- `superinterviewer/cli/session_loop.py`
- `superinterviewer/cli/renderer.py`
- `tests/test_cli_shell_fake_runtime.py`
- `tests/test_session_interaction_loop_integration.py`
- 7-2 Story / sprint / review 相关实现产物

7-2 不再承载：

- `superinterviewer/runtime/runtime.py`
- `superinterviewer/runtime/runtime_support.py`

## Status Boundary

- 未执行 `review -> done`。
- `7-2-session-interaction-loop-integration` 仍为 `review`。
- `PHASE-ISSUE-001` 仍为 `OPEN`。
- `_bmad-output/implementation-artifacts/audits/status/7-2-session-interaction-loop-integration-done-registration-20260706-2156.md` 已是 `BLOCKED` 报告，本次未把它改写为 done 登记。

## Re-review Handoff

下一轮 7-2 re-review 应检查：

1. 7-2 File List 和代码归属不包含 `runtime.py` / `runtime_support.py`。
2. Runtime `/menu allowed_actions` 修复作为 `1-5-menu-actions-repair` 的独立 follow-up 存在。
3. 7-2 的 CLI/session loop 与集成测试改动仍满足 AC1-AC9。

结论：NF-1 可按归属剥离关闭；7-2 可重新发起 re-review，但不得跳过 re-review 直接登记 `done`。
