# Re-Review: 0-8-cli-view-model-schema

- 审计模式：只读复审；除本报告外未修改文件
- Story 文件：`_bmad-output/implementation-artifacts/stories/0-8-cli-view-model-schema.md`
- 原审计报告：`_bmad-output/implementation-artifacts/audits/code-review/1-1-state-guard-review-20260703-1614.md`
- 修复报告：`_bmad-output/implementation-artifacts/audits/fixes/1-1-state-guard-fix-20260703-1652.md`
- 生成时间：2026-07-03 17:47

## Verdict：BLOCKED

原因：本次输入的 Story 与原审计/修复报告不属于同一个 Story。用户指定的 Story 是 `0-8-cli-view-model-schema`，但原审计与修复报告均明确属于 `1-1-state-guard`；同时 `0-8-cli-view-model-schema` 当前已经是 `done`，不满足“sprint-status 当前仍为 review，不得提前 done”的复审门禁。

## Resolved Findings

1. `1-1-state-guard` 的原审计无 P0/P1，因此不存在可复审的 P0/P1 修复项。
   - 原审计 P0：无：`_bmad-output/implementation-artifacts/audits/code-review/1-1-state-guard-review-20260703-1614.md:20`
   - 原审计 P0 结论：`_bmad-output/implementation-artifacts/audits/code-review/1-1-state-guard-review-20260703-1614.md:22`
   - 原审计 P1：无：`_bmad-output/implementation-artifacts/audits/code-review/1-1-state-guard-review-20260703-1614.md:26`
   - 原审计 P1 结论：`_bmad-output/implementation-artifacts/audits/code-review/1-1-state-guard-review-20260703-1614.md:28`
   - 修复报告也记录 Fixed P0/P1 List 为无：`_bmad-output/implementation-artifacts/audits/fixes/1-1-state-guard-fix-20260703-1652.md:14`
   - 修复报告 P0/P1 明细为无：`_bmad-output/implementation-artifacts/audits/fixes/1-1-state-guard-fix-20260703-1652.md:16`

2. 若按 `0-8-cli-view-model-schema` 自身历史复审面核对，两个已知 P1 有测试锁定，问题复现时会失败。
   - Story 记录 P1 `P1_SOURCE_REF_VALIDATOR_INCOMPLETE` 已修复：`_bmad-output/implementation-artifacts/stories/0-8-cli-view-model-schema.md:274`
   - Story 记录 P1 `P1_NEXT_ACTIONS_ENUM_TOO_BROAD` 已修复：`_bmad-output/implementation-artifacts/stories/0-8-cli-view-model-schema.md:275`
   - validator 对每个 `SourceRef` 逐项调用既有校验：`superinterviewer/contracts/cli_view_model_validate.py:126`
   - `current_question.source_refs` 调用该校验：`superinterviewer/contracts/cli_view_model_validate.py:168`
   - `feedback_summary.source_refs` 调用该校验：`superinterviewer/contracts/cli_view_model_validate.py:223`
   - 顶层 `source_refs` 调用该校验：`superinterviewer/contracts/cli_view_model_validate.py:287`
   - `next_actions[].action` 被收窄到 FR-9 四值集合：`superinterviewer/contracts/cli_view_model_validate.py:35`
   - validator 拒绝非 FR-9 的 `next_actions[].action`：`superinterviewer/contracts/cli_view_model_validate.py:242`
   - 新增失败 fixture 列表包含 `invalid_next_action_generate_report.json` 与 `invalid_source_ref_missing_summary.json`：`tests/test_cli_view_model_contract.py:58`
   - 测试断言两个失败 fixture 的 expected error：`tests/test_cli_view_model_contract.py:205`
   - 测试实际调用 validator 并断言 expected error 命中：`tests/test_cli_view_model_contract.py:219`

3. 若按 `1-1-state-guard` 自身复审面核对，新增测试覆盖了 `PHASE-ISSUE-006`，问题复现时会失败。
   - Story 记录红阶段曾因 `PHASE-ISSUE-006 fixture is missing` 失败：`_bmad-output/implementation-artifacts/stories/1-1-state-guard.md:182`
   - Story 记录后续 `tests.test_state_guard` 7 个测试通过：`_bmad-output/implementation-artifacts/stories/1-1-state-guard.md:183`
   - Story 记录完整 `unittest discover` 66 个测试通过：`_bmad-output/implementation-artifacts/stories/1-1-state-guard.md:186`
   - 测试从 `session_state_valid.json` 加载 `in_progress + fact_conflict` fixture：`tests/test_state_guard.py:71`
   - 测试断言 submit/finish/report 被 Blocked、conflict 被 Allowed：`tests/test_state_guard.py:130`
   - 实现中 fact_conflict 阻塞 submit/finish：`superinterviewer/runtime/state_guard.py:62`
   - 实现中 fact_conflict 阻塞 report：`superinterviewer/runtime/state_guard.py:66`

## New Findings

1. **BLOCKER_TARGET_MISMATCH：复审输入不是同一条 Story，不能给出 PASS/YES。**
   - 原审计标题为 `1-1-state-guard`：`_bmad-output/implementation-artifacts/audits/code-review/1-1-state-guard-review-20260703-1614.md:1`
   - 原审计对象为 `stories/1-1-state-guard.md`：`_bmad-output/implementation-artifacts/audits/code-review/1-1-state-guard-review-20260703-1614.md:3`
   - 修复报告 Story Key 为 `1-1-state-guard`：`_bmad-output/implementation-artifacts/audits/fixes/1-1-state-guard-fix-20260703-1652.md:4`
   - 修复报告确认审计对象为 `stories/1-1-state-guard.md`：`_bmad-output/implementation-artifacts/audits/fixes/1-1-state-guard-fix-20260703-1652.md:10`
   - 本次用户指定 Story 文件为 `0-8-cli-view-model-schema.md`，该文件自身标题为 Story 0-8：`_bmad-output/implementation-artifacts/stories/0-8-cli-view-model-schema.md:5`

2. **BLOCKER_STATUS_NOT_REVIEW_FOR_DECLARED_STORY：声明的 `0-8` 已提前处于 done。**
   - `0-8-cli-view-model-schema.md` 当前 `Status: done`：`_bmad-output/implementation-artifacts/stories/0-8-cli-view-model-schema.md:7`
   - `sprint-status.yaml` 当前 `0-8-cli-view-model-schema: done`：`_bmad-output/implementation-artifacts/sprint-status.yaml:35`
   - Story Change Log 记录 0-8 已完成状态登记并同步为 done：`_bmad-output/implementation-artifacts/stories/0-8-cli-view-model-schema.md:227`
   - Dev Agent Record 也记录 0-8 已允许 `review -> done`：`_bmad-output/implementation-artifacts/stories/0-8-cli-view-model-schema.md:278`

3. **非阻断观察：`1-1-state-guard` 自身当前仍处于 review，满足“不得提前 done”的状态门槛，但这不能修复本次目标不一致。**
   - `1-1-state-guard.md` 当前 `Status: review`：`_bmad-output/implementation-artifacts/stories/1-1-state-guard.md:7`
   - `sprint-status.yaml` 当前 `1-1-state-guard: review`：`_bmad-output/implementation-artifacts/sprint-status.yaml:39`
   - 修复报告记录当前 Story 与 sprint-status 均为 review：`_bmad-output/implementation-artifacts/audits/fixes/1-1-state-guard-fix-20260703-1652.md:10`

## Done Eligibility：NO

不允许进入状态登记。当前报告不能作为 `0-8-cli-view-model-schema` 的状态登记依据，因为 `0-8` 已经是 `done`；也不能作为 `1-1-state-guard` 的正式 PASS/YES 复审依据，因为输出文件名、Story 文件和用户指定复审目标均指向 `0-8`。

## Evidence

- 原审计/修复报告归属 `1-1-state-guard`：`_bmad-output/implementation-artifacts/audits/code-review/1-1-state-guard-review-20260703-1614.md:1`
- 原审计对象为 `1-1-state-guard.md`：`_bmad-output/implementation-artifacts/audits/code-review/1-1-state-guard-review-20260703-1614.md:3`
- 修复报告 Story Key 为 `1-1-state-guard`：`_bmad-output/implementation-artifacts/audits/fixes/1-1-state-guard-fix-20260703-1652.md:4`
- 用户指定 Story 文件当前为 `Status: done`：`_bmad-output/implementation-artifacts/stories/0-8-cli-view-model-schema.md:7`
- sprint-status 中 `0-8-cli-view-model-schema` 当前为 `done`：`_bmad-output/implementation-artifacts/sprint-status.yaml:35`
- sprint-status 中 `1-1-state-guard` 当前为 `review`：`_bmad-output/implementation-artifacts/sprint-status.yaml:39`
- `0-8` 的 Dev Agent Record 记录两个 P1 已修复：`_bmad-output/implementation-artifacts/stories/0-8-cli-view-model-schema.md:274`
- `0-8` 的 File List 覆盖 schema、validator、fixtures 与测试：`_bmad-output/implementation-artifacts/stories/0-8-cli-view-model-schema.md:281`
- `1-1` 的 Dev Agent Record 记录测试证据：`_bmad-output/implementation-artifacts/stories/1-1-state-guard.md:179`
- `1-1` 的 File List 覆盖 StateGuard、fixture 与测试：`_bmad-output/implementation-artifacts/stories/1-1-state-guard.md:202`

## Verification Run

- `python -B -m unittest tests.test_state_guard -v`：7 tests OK
- `python -B -m unittest tests.test_cli_view_model_contract -v`：7 tests OK
- `python -B superinterviewer\contracts\validate.py`：`ok: true`
- `python -B -m unittest discover -v`：66 tests OK

## Status Registration Gate

当前不得进入状态登记。若要复审 `1-1-state-guard`，请使用 `stories/1-1-state-guard.md` 作为 Story 文件，并输出到 `1-1-state-guard-re-review-{YYYYMMDD-HHMM}.md`；若要复审 `0-8-cli-view-model-schema`，则应使用 `0-8` 的原审计与修复报告，但该 Story 当前已完成 done 登记，不应重复走 review -> done。
