# Status Registration：1-5-menu-actions-repair

- Story Key：`1-5-menu-actions-repair`
- 登记时间：2026-07-07 00:34（Asia/Shanghai）
- 授权模式：`status-registration-only-with-code-commit`
- 代码/证据提交：`6d41024` `story(1-5-menu-actions-repair): implement runtime /menu allowed_actions repair`
- 复审报告：`_bmad-output/implementation-artifacts/audits/code-review/1-5-menu-actions-repair-review-20260707-0034.md`
- 归属剥离证据：`_bmad-output/implementation-artifacts/audits/fixes/7-2-nf-1-ownership-split-20260706-2248.md`

## Result

`DONE_REGISTERED`

## Git Branch

`codex-1-5-real-eventstore-regression`

## Git Dirty Worktree Before

- `git status --short --branch --untracked-files=all`：分支 `codex-1-5-real-eventstore-regression`；存在当前 Story runtime 代码、当前 Story 状态文件、7-2 in-progress 代码/测试、1-5-runtime-gap-repair 历史状态产物与多份历史审计产物。
- `git diff --stat`（HEAD `cd2406c`）：`superinterviewer/runtime/runtime.py`（+8/-1）、`superinterviewer/runtime/runtime_support.py`（+22）、`superinterviewer/cli/session_loop.py`（7-2 P2-2）、`tests/test_session_interaction_loop_integration.py`（+58/-5，7-2）、多份 Story/status/audit 文档；`1-5-menu-actions-repair.md`、`7-2-nf-1-ownership-split-...2248.md` 等为未跟踪新增。

## Git Change Classification

- `CURRENT_STORY_CODE`：`superinterviewer/runtime/runtime.py`、`superinterviewer/runtime/runtime_support.py`。证据：当前 Story File List 与复审“被审产物”一致；`git show --stat cd2406c -- superinterviewer/runtime/` 为空（7-2 commit 未触碰 runtime/）。
- `CURRENT_STORY_STATUS`：`_bmad-output/implementation-artifacts/stories/1-5-menu-actions-repair.md`、`_bmad-output/implementation-artifacts/sprint-status.yaml` 当前 Story 行、`_bmad-output/implementation-artifacts/stories/story-index.md` 当前 Story 行/汇总、`_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md` 中 `PHASE-ISSUE-001` 本 Story 登记行、本报告，以及当前 Story 证据产物 `_bmad-output/implementation-artifacts/audits/code-review/1-5-menu-actions-repair-review-20260707-0034.md`、`_bmad-output/implementation-artifacts/audits/fixes/7-2-nf-1-ownership-split-20260706-2248.md`、`_bmad-output/implementation-artifacts/audits/preflight/1-5-menu-actions-repair-preflight-20260706-2319.md`。
- `NON_CURRENT_STORY_CODE`：`superinterviewer/cli/session_loop.py`、`tests/test_session_interaction_loop_integration.py`，归属 `7-2-session-interaction-loop-integration` 的 in-progress 工作；复审明确其不属于本 Story，**未进入本次代码提交或状态登记**。
- `HISTORICAL_PHASE_STATUS`：已存在的其他历史 Story 文档、其他历史 review/preflight/fix/status 报告、`1-5-runtime-gap-repair.md`（untracked，归属 1-5-runtime-gap-repair）、`phase1-audit.md`、`phase2-audit.md` 等。
- `UNRELATED_OR_UNCLASSIFIED`：无。

## Historical Phase Commits

无。未提交历史代码均无本次需隔离提交的 PASS / Done Eligibility 证据；历史状态产物保持未提交，不进入当前 Story 代码提交或状态登记提交。

## Current Story Code/Evidence Commit

- Commit：`6d41024`
- Message：`story(1-5-menu-actions-repair): implement runtime /menu allowed_actions repair`
- Staged files（7）：`superinterviewer/runtime/runtime.py`、`superinterviewer/runtime/runtime_support.py`、`_bmad-output/implementation-artifacts/stories/1-5-menu-actions-repair.md`、`_bmad-output/implementation-artifacts/audits/fixes/7-2-nf-1-ownership-split-20260706-2248.md`、`_bmad-output/implementation-artifacts/audits/code-review/1-5-menu-actions-repair-review-20260707-0034.md`、`_bmad-output/implementation-artifacts/sprint-status.yaml`、`_bmad-output/implementation-artifacts/stories/story-index.md`。
- Staged check：`git show --stat 6d41024` 仅含上述 7 文件；`session_loop.py` / `test_session_interaction_loop_integration.py` 未进入。
- 共享元数据说明：`sprint-status.yaml` / `story-index.md` 整文件提交，携带 1-5-runtime-gap-repair(done)/1-5-menu-actions-repair(review)/7-1(done)/7-2(review) 既有未提交状态 catch-up；无 7-2 代码/测试文件。

## Remaining Dirty Files Before Status Registration

状态登记开始前仍存在已分类 dirty files：7-2 in-progress 代码/测试（`session_loop.py`、`test_session_interaction_loop_integration.py`）、1-5-runtime-gap-repair 历史状态产物、多份历史审计产物。当前 Story 代码已由 commit `6d41024` 隔离提交，未残留未分类代码变更。

## Story Status Before/After

- Before：`review`
- After：`done`

## Sprint Status Before/After

- Before：`1-5-menu-actions-repair: review`
- After：`1-5-menu-actions-repair: done`
- `last_updated`：`2026-07-06 22:48` -> `2026-07-07 00:34`

## Story Index Status Before/After

- Before：`review`
- After：`done`
- 同步更新当前 Story 相关汇总：`done 26 -> 27`，`review 2 -> 1`（仅剩 `7-2-session-interaction-loop-integration`）。

## Ledger Before/After

- `PHASE-ISSUE-001` Before：`OPEN`
- `PHASE-ISSUE-001` After：`OPEN`（`PROCESS-GATE-ALL`，本 Story 证据标准已登记，非阻断；按用户要求保持 `OPEN`）
- 本次追加证据（§4）：复审 `PASS` / `Done Eligibility=YES` / `Allowed Status Transition=review -> done`，代码提交 `6d41024`，本 status report。
- NF-1 / `SCOPE_VIOLATION_RUNTIME_MODIFICATION`：非台账条目（7-2 re-review 发现），由 fix report `NF-1_CLOSED_BY_OWNERSHIP_TRANSFER` + 1-5 Story 承接，本次不改变台账条目。

## Review Evidence

- `Verdict：PASS`：`_bmad-output/implementation-artifacts/audits/code-review/1-5-menu-actions-repair-review-20260707-0034.md`
- `Done Eligibility：YES`：同上
- `Allowed Status Transition：review -> done`：同上
- P0/P1：无

## P2 Reviewed

- P2-1：FR-8 引用缺行号 -> `fix-during-status-registration`
- P2-2：无 1-5 独立 focused test（行为已由 7-2 集成测试五状态直接断言） -> `fix-before-done`（非阻塞，契合 Story Task 4 deferral）
- P2-3：NF-1 FAIL re-review 未持久化 -> `fix-before-done`（非阻塞 1-5）
- P2-4：产物未提交 + 工作区混合 1-5/7-2 改动 -> `fix-before-done`（登记前必做，已由 commit `6d41024` 拆分提交闭环）
- P2-5：no_active 动作双处定义、`_menu_actions(None)` 不可达 -> `fix-before-done`（可选清理，非阻塞）

## P2 Fixed During Registration

- P2-4：本次代码/证据 commit `6d41024` 严格隔离 1-5 文件与 7-2 范围文件；7-2 CLI/test 改动未进入当前 Story 提交或登记。

## Remaining P2

- P2-1：`fix-during-status-registration`（FR-8 行号可后续补）
- P2-2：`fix-before-done`（非阻塞；可由后续 re-review 决定是否补独立 Runtime focused test）
- P2-3：`fix-before-done`（非阻塞；可后续持久化 NF-1 re-review 文本或在台账追加转移记录）
- P2-5：`fix-before-done`（可选清理）

## Files Modified

- `_bmad-output/implementation-artifacts/stories/1-5-menu-actions-repair.md`
- `_bmad-output/implementation-artifacts/sprint-status.yaml`
- `_bmad-output/implementation-artifacts/stories/story-index.md`
- `_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md`
- `_bmad-output/implementation-artifacts/audits/status/1-5-menu-actions-repair-done-registration-20260707-0034.md`

## Verification

- `python -B -m unittest tests.test_session_interaction_loop_integration tests.test_runtime_full_closed_loop tests.test_runtime_gap_repair -q`：24/24 OK。
- `python -B -m unittest discover -s tests -p "test_*.py" -q`：225/225 OK。
- `python -B -m superinterviewer.contracts.validate`：`ok=true`。
- `git show --stat 6d41024`：仅 7 个 1-5 范围文件，不含 `session_loop.py` / `test_session_interaction_loop_integration.py`。
- 回读一致性：Story（`Status: done`）/ `sprint-status.yaml`（`1-5-menu-actions-repair: done`）/ `story-index.md`（1-5 行 `done`，汇总 `done 27 / review 1`）/ ledger（`PHASE-ISSUE-001` 保持 `OPEN`，§4 已追加 1-5 证据条目）均与 `done` 登记结论一致。

## Final Git Status

登记完成后仍保留非本 Story dirty worktree：7-2 in-progress 文件（`session_loop.py`、`test_session_interaction_loop_integration.py`）、1-5-runtime-gap-repair 历史状态产物与多份历史审计产物未提交；本次没有 push。
