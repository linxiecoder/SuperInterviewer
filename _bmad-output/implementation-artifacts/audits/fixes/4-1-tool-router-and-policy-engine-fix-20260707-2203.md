# Story 4-1 审计修复报告

## Result

Result：READY_FOR_RE_REVIEW

## Story Key

`4-1-tool-router-and-policy-engine`

## Audit Report Used

`_bmad-output/implementation-artifacts/audits/code-review/4-1-tool-router-and-policy-engine-review-20260707-2143.md`

## Fixed P0/P1 List

- P0：无。
- P1-1：已修复。`ToolRouter.execute` 合成的 `denied`/`error` `ToolResult.error` 从字符串错误码改为 `{"code": ...}` object，符合 0-5 `tool.schema.json` 中 `error` 为 `object|null` 的约束；测试覆盖 allowlist miss 与 adapter error 两条合成结果路径。

## Ledger Issues Handled

- `PHASE-ISSUE-009`：本次复核仍属于当前 Story 命中 Issue；P1-1 修复不改变该 Issue 的既有处理结论。
- `PHASE-ISSUE-001`：`PROCESS-GATE-ALL`，本阶段不做 done registration，保持只读检查。
- `PHASE-ISSUE-022`：保持 `RESOLVED`，本次未改变 `source_refs_required` 输入边界。

## Ledger Status Change Suggestions

- `PHASE-ISSUE-009`：建议 `RESOLVED_PENDING_REVIEW`，等待本次 re-review 确认。
- `PHASE-ISSUE-001`：建议保持 `OPEN`，留给后续 done registration 逐次引用。
- `PHASE-ISSUE-022`：建议保持 `RESOLVED`。

## P2 Reviewed

- P2-1（`story-index.md` 状态快照滞后）：`fix-during-status-registration`。
- P2-2（AC5 写入工具覆盖/护栏缺）：`defer`。
- P2-3（AC10 不可信上下文无显式测试）：`defer`。
- P2-4（默认读工具未端到端测试 + 虚构 path）：`defer`。
- P2-5（`resource_ids` 仅校验 `current_session`）：`defer`。
- P2-6（`superinterviewer/tools/` 缺 `__init__.py`）：`defer`。
- P2-7（畸形 allowlist-miss 请求下 `request_id`/`created_at` 可空）：`defer`。

## P2 Fixed With Reason

- 无。本次只修审计报告明确列出的 P1-1；P2 未阻塞 P1 修复、当前 Story 复审或进入下一个 Story。

## Remaining P2

- P2-1 至 P2-7 全部保留，按审计报告分类交由 status registration 或后续阶段处理。

## Files Changed

- `superinterviewer/tools/router.py`
- `tests/test_tool_router_and_policy_engine.py`
- `_bmad-output/implementation-artifacts/stories/4-1-tool-router-and-policy-engine.md`
- `_bmad-output/implementation-artifacts/audits/fixes/4-1-tool-router-and-policy-engine-fix-20260707-2203.md`

## Tests Run

- `python -B -m unittest tests.test_tool_router_and_policy_engine -q`：红灯，2 个失败均为预期原因，旧实现返回字符串 `error`。
- `python -B -m unittest tests.test_tool_router_and_policy_engine -q`：11/11 通过。
- `python -B -m unittest tests.test_tool_router_and_policy_engine tests.test_tool_contract -q`：18/18 通过。
- `python -B -m superinterviewer.contracts.validate`：`ok: true`。
- `python -B -m compileall superinterviewer tests -q`：通过。
- `python -B -m unittest discover -s tests -p "test_*.py" -q`：247/247 通过。
- `Select-String` 静态边界扫描：`superinterviewer/tools/*.py` 无 Runtime/Storage import、事件提交、`events.jsonl` 或 `state.json` 命中。
- `git diff --check`：退出 0；仅输出既有 LF/CRLF 工作树警告。

## Validation Evidence

- CodeGraph 重新读取 `superinterviewer/tools/router.py`，`_base_result` 当前返回 `error: {"code": error}`。
- `tests/test_tool_router_and_policy_engine.py` 新增 `error_code` helper，断言 `denied` 和 `error` 合成结果均使用 object error code。
- pure LOC：`superinterviewer/tools/router.py` 79，`tests/test_tool_router_and_policy_engine.py` 141，均低于 250 上限。

## Scope Boundaries Checked

- 审计报告 `review_for` 为 `4-1-tool-router-and-policy-engine`，适用于当前 Story Key。
- P1-1 修改落在允许路径：`superinterviewer/tools/router.py` 与当前 Story 对应测试文件。
- 未修改 `runtime/`、`storage/`、`agents/` 实现文件。
- 未新增依赖。
- 未修改审计报告原文。
- 未直接修改 `phase-issue-ledger.md`。
- 未修改 `story-index.md`。
- 未把 Story 或 `sprint-status.yaml` 推进到 `done`。

## Remaining Risks

- 需要 re-review 确认 `Verdict: PASS`、`Done Eligibility: YES` 和允许状态流转。
- P2-1 至 P2-7 仍按审计报告分类保留；其中 P2-1 只能在后续 `status-registration-only` 阶段处理。

## Next Step

Next Step：run bmad-code-review re-review
