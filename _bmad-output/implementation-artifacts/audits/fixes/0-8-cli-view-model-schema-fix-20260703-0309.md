# Story 0-8 CliViewModel 结构定义审计修复报告

修复时间：2026-07-03 03:09（Asia/Shanghai）

Story：`0-8-cli-view-model-schema`

审计报告：`_bmad-output/implementation-artifacts/audits/code-review/0-8-cli-view-model-schema-review-20260703-0259.md`

Result：READY_FOR_RE_REVIEW

## Scope Check

- P0：无。
- P1：2 项，均属于当前 Story 的 Contract Layer（契约层）允许范围，修改面限定在 `superinterviewer/contracts/`、其 fixtures、既有 0-8 测试与 Story 记录。
- 未修改 `cli/`、`runtime/`、`story-index.md` 或状态登记文件。
- P2 `P2_STORY_INDEX_E00_STATUS_DRIFT` 只记录，不在本轮修复。

## Fixed P0/P1 List

| Finding | Result | Red Check | Fix |
| --- | --- | --- | --- |
| `P1_SOURCE_REF_VALIDATOR_INCOMPLETE` | FIXED | 新增 `invalid_source_ref_missing_summary.json` 后，`python -B superinterviewer\contracts\validate.py` 输出 `ok: false`，该 fixture 被误接受。 | `validate_source_refs()` 对每项 `SourceRef`（来源引用）复用 0-1 既有校验，覆盖顶层、`current_question`、`feedback_summary` 的 `source_refs`。 |
| `P1_NEXT_ACTIONS_ENUM_TOO_BROAD` | FIXED | 新增 `invalid_next_action_generate_report.json` 与 schema 断言后，`python -B -m unittest tests.test_cli_view_model_contract` 失败，证明 `next_actions` 仍接受 `generate_report`。 | schema 与 validator 为 `next_actions[].action` 单独声明 FR-9 四值集合：`follow_up`、`repeat_answer`、`select_coverage`、`end_session`。 |

## Tests Run

| Command | Result |
| --- | --- |
| `python -B -m unittest tests.test_cli_view_model_contract` | PASS，7 tests OK |
| `python -B superinterviewer\contracts\validate.py` | PASS，`ok: true`；0-8 的 2 个成功 fixture accepted、6 个失败 fixture rejected |
| `python -B -m unittest tests.test_tool_contract tests.test_skill_contract_validation tests.test_review_result_contract tests.test_cli_view_model_contract` | PASS，23 tests OK |
| `python -B -m unittest discover` | PASS，59 tests OK |
| `python -B -m json.tool superinterviewer\contracts\cli_view_model.schema.json` | PASS |
| `python -B -m compileall superinterviewer tests -q` | PASS |
| `python C:\Users\Administrator\.codex\plugins\cache\sisyphuslabs\omo\4.12.1\skills\programming\scripts\python\check-no-excuse-rules.py superinterviewer\contracts\validate.py superinterviewer\contracts\cli_view_model_validate.py tests\test_cli_view_model_contract.py` | PASS，no violations in 3 file(s) |
| LSP diagnostics on `superinterviewer/contracts/cli_view_model_validate.py` | PASS，No diagnostics found |
| LSP diagnostics on `superinterviewer/contracts/validate.py` | PASS，No diagnostics found |
| LSP diagnostics on `tests/test_cli_view_model_contract.py` | PASS，No diagnostics found |
| `git diff --check` | PASS，退出码 0；仅输出既有 LF/CRLF 工作树提示 |

## Files Changed

- `_bmad-output/implementation-artifacts/stories/0-8-cli-view-model-schema.md`
- `_bmad-output/implementation-artifacts/audits/fixes/0-8-cli-view-model-schema-fix-20260703-0309.md`
- `superinterviewer/contracts/cli_view_model.schema.json`
- `superinterviewer/contracts/cli_view_model_validate.py`
- `superinterviewer/contracts/validate.py`
- `superinterviewer/contracts/fixtures/cli_view_model/success_fact_conflict_narrowed.json`
- `superinterviewer/contracts/fixtures/cli_view_model/invalid_next_action_generate_report.json`
- `superinterviewer/contracts/fixtures/cli_view_model/invalid_source_ref_missing_summary.json`
- `tests/test_cli_view_model_contract.py`

## Remaining P2

| P2 | Status | Note |
| --- | --- | --- |
| `P2_STORY_INDEX_E00_STATUS_DRIFT` | REMAINING | 按用户要求，本轮只修 P0/P1；该索引漂移应在后续 0-8 状态登记或下一 Story 开工前处理。 |
