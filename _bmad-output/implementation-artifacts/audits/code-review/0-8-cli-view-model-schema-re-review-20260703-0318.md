# Story 0-8 CliViewModel 结构定义代码复审报告

复审时间：2026-07-03 03:18（Asia/Shanghai）

复审对象：`0-8-cli-view-model-schema`

复审模式：`bmad-code-review` 严格只读复审。除本报告外，未修改 Story、`sprint-status.yaml`、`story-index.md`、实现文件或测试文件。

原审计报告：`_bmad-output/implementation-artifacts/audits/code-review/0-8-cli-view-model-schema-review-20260703-0259.md`

修复报告：`_bmad-output/implementation-artifacts/audits/fixes/0-8-cli-view-model-schema-fix-20260703-0309.md`

## Verdict：PASS

原审计的 2 个 P1 均已真实修复，均有对应的失败 fixture 与拒绝路径证据；新增测试在恢复缺陷后会真实失败（已用 mutation 探针验证，见下文 Test Evidence）；未发现新的 P0/P1；Story File List、Dev Agent Record、测试证据完整；`sprint-status.yaml` 与 Story 正文当前状态仍为 `review`，未提前登记为 `done`。

## Done Eligibility：YES

两个 Done Blocker（`P1_SOURCE_REF_VALIDATOR_INCOMPLETE`、`P1_NEXT_ACTIONS_ENUM_TOO_BROAD`）均已解除，且回归测试全绿，具备进入状态登记（status registration）资格。**注意**：本报告只给出复审结论，不执行状态登记；`done` 状态转换须由后续状态登记流程完成。

## Resolved Findings

### 1. `P1_SOURCE_REF_VALIDATOR_INCOMPLETE`（已修复）

- **原问题**：`validate_cli_view_model()` 只检查 `source_refs` 是否为 list，未校验每项 `SourceRef` 的字段结构，导致畸形 `SourceRef`（如缺少 `summary`）被误判为合法。
- **修复位置**：`superinterviewer/contracts/cli_view_model_validate.py:126-133` `validate_source_refs()` 现在对每一项调用复用自 0-1 的 `validate_source_ref()`（导入自 `superinterviewer/contracts/cli_view_model_validate.py:8`，定义于 `superinterviewer/contracts/tool_validate.py:69-85`），逐项校验 `source_type`（九值枚举）、`source_id`、`path`、`span.start`/`span.end`、`summary`。
- **覆盖范围核对**：三处调用点均已复用该函数——顶层 `source_refs`（`superinterviewer/contracts/cli_view_model_validate.py:287`）、`current_question.source_refs`（`superinterviewer/contracts/cli_view_model_validate.py:168`）、`feedback_summary.source_refs`（`superinterviewer/contracts/cli_view_model_validate.py:223`）。
- **失败 fixture 验证**：新增 `superinterviewer/contracts/fixtures/cli_view_model/invalid_source_ref_missing_summary.json`（缺少 `summary` 字段的顶层 `source_refs[0]`），`expected_error` 为 `"source_refs[0].summary is required"`。
- **测试证据**：`tests/test_cli_view_model_contract.py:207`（fixture 内容断言）、`tests/test_cli_view_model_contract.py:222`（校验入口断言 `validate_cli_view_model` 输出包含该错误）、`tests/test_cli_view_model_contract.py:247`（`validate.py` 入口断言该 fixture 被 `rejected`）。
- **独立复核**：本次复审直接调用 `validate_cli_view_model()` 对 `{"source_type":"resume"}`（缺少除 `source_type` 外全部字段）探针，返回非空错误列表（`source_refs[0].path is required`、`source_refs[0].summary is required` 等），证明修复生效，不再返回 `[]`。

### 2. `P1_NEXT_ACTIONS_ENUM_TOO_BROAD`（已修复）

- **原问题**：`next_actions[].action` 复用 `allowed_actions` 的 13 值全集，未按 Story AC #10 收窄为 FR-9 四类动作（`follow_up`、`repeat_answer`、`select_coverage`、`end_session`），导致 `generate_report` 等非法下一步动作被误接受。
- **修复位置**：
  - Schema：`superinterviewer/contracts/cli_view_model.schema.json:364-371` `NextAction.action` 现单独声明四值枚举，与 `AllowedAction.action`（`superinterviewer/contracts/cli_view_model.schema.json:182-196`，仍为 13 值全集）分离。
  - Validator：`superinterviewer/contracts/cli_view_model_validate.py:35` 新增 `FR9_NEXT_ACTIONS` 常量（四值），`superinterviewer/contracts/cli_view_model_validate.py:242` `validate_next_actions()` 改为对照 `FR9_NEXT_ACTIONS` 而非 `ALLOWED_ACTIONS`。
- **失败 fixture 验证**：新增 `superinterviewer/contracts/fixtures/cli_view_model/invalid_next_action_generate_report.json`（`next_actions[0].action = "generate_report"`），`expected_error` 为 `"next_actions[0].action is not allowed"`。
- **测试证据**：`tests/test_cli_view_model_contract.py:163`（schema `NextAction.action.enum` 断言等于 FR9 四值列表）、`tests/test_cli_view_model_contract.py:206`（fixture 内容断言）、`tests/test_cli_view_model_contract.py:222`（校验入口断言）、`tests/test_cli_view_model_contract.py:246`（`validate.py` 入口断言 `rejected`）。
- **`success_fact_conflict_narrowed.json` 联动修正**：该成功 fixture 原先 `next_actions` 使用了非 FR-9 值，修复中已同步调整为合法值 `end_session`（`superinterviewer/contracts/fixtures/cli_view_model/success_fact_conflict_narrowed.json:31-36`），避免成功 fixture 与新增边界约束冲突。
- **独立复核**：直接调用 `validate_cli_view_model()` 对 `next_actions=[{"action":"generate_report","reason":"probe"}]` 探针，返回包含 `"next_actions[0].action is not allowed"`，证明修复生效。

### 新增测试的失败复现能力（mutation 验证）

本次复审对 `superinterviewer/contracts/cli_view_model_validate.py` 做了临时 mutation（还原为修复前逻辑：`validate_source_refs()` 只做 list 检查、`validate_next_actions()` 复用 `ALLOWED_ACTIONS`），重跑 `python -B -m unittest tests.test_cli_view_model_contract`：

```
FAILED (failures=2)
```

复核确认失败原因分别对应 `invalid_next_action_generate_report.json`、`invalid_source_ref_missing_summary.json` 两个新增失败 fixture 的 `expected`/`actual` 不匹配（`validate.py` 报告中 `"actual": "accepted"` 而 `"expected": "rejected"`）。验证后已恢复原文件（`git status`/`git diff` 确认无残留改动，工作区与修复后状态一致）。此结果证明新增测试并非摆设性通过，而是在缺陷复现时会真实失败。

## New Findings

无。逐条核对如下：

- **控制边界**：修复的改动面（`superinterviewer/contracts/cli_view_model.schema.json`、`superinterviewer/contracts/cli_view_model_validate.py`、`superinterviewer/contracts/validate.py`、fixtures、`tests/test_cli_view_model_contract.py`）均在 Contract Layer 范围内，未触及 `cli/`、`runtime/` 可执行逻辑，符合 AC #21。
- **`allowed_actions` 与 `next_actions` 分离后的一致性**：`AllowedAction.action`（13 值）与 `NextAction.action`（FR-9 四值）现为两个独立 `$defs`，未见交叉污染；`success_fact_conflict_narrowed.json` 的联动修正未引入新的语义矛盾（收窄场景下 `allowed_actions` 仍含 `view_evidence`/`handle_conflict`/`end_session`，`next_actions` 改为合法的 `end_session`）。
- **`SourceRef` 复用未破坏既有 0-1 契约**：`validate_source_ref()` 定义与调用签名未被本次改动修改（`superinterviewer/contracts/tool_validate.py:69-85` 保持不变），只是被 0-8 的 `validate_source_refs()` 正确调用，属于向已有校验函数的追加依赖，不影响 0-1/0-5 既有测试（`tests.test_tool_contract` 在回归中仍为 PASS）。
- **回归测试**：`tests.test_tool_contract`、`tests.test_skill_contract_validation`、`tests.test_review_result_contract`、`tests.test_cli_view_model_contract`（23 tests）与 `unittest discover`（59 tests）均在本次复审中重新执行并确认 PASS（见 Test Evidence）。
- **P2 未扩大范围**：`P2_STORY_INDEX_E00_STATUS_DRIFT` 仍未修复，符合修复报告声明的"本轮只修 P0/P1"范围声明；未发现修复代理越权改动 `story-index.md`。

## AC 增量核对（仅覆盖本轮修复涉及的 AC）

| AC | 结论 | 证据 |
| --- | --- | --- |
| AC #10 `next_actions` 来自 FR-9 四类候选 | PASS | schema：`superinterviewer/contracts/cli_view_model.schema.json:364-371`；validator：`superinterviewer/contracts/cli_view_model_validate.py:35`、`superinterviewer/contracts/cli_view_model_validate.py:242`；测试：`tests/test_cli_view_model_contract.py:163`、`tests/test_cli_view_model_contract.py:246` |
| AC #14 `source_refs` list[SourceRef] | PASS | validator：`superinterviewer/contracts/cli_view_model_validate.py:126-133`、`superinterviewer/contracts/cli_view_model_validate.py:168`、`superinterviewer/contracts/cli_view_model_validate.py:223`、`superinterviewer/contracts/cli_view_model_validate.py:287`；测试：`tests/test_cli_view_model_contract.py:222`、`tests/test_cli_view_model_contract.py:247` |
| AC #20 最小校验入口完整性 | PASS | `superinterviewer/contracts/validate.py:106-107` 已注册两个新增失败 fixture 的 expected `rejected`；`python -B superinterviewer\contracts\validate.py` 本次复审重跑输出 `ok: true`，2 成功 fixture accepted、6 失败 fixture rejected |

## Test Evidence（本次复审独立重跑）

| 命令 / 检查 | 结果 |
| --- | --- |
| `python -B -m unittest tests.test_cli_view_model_contract -v` | PASS；7 tests OK |
| `python -B -m unittest tests.test_tool_contract tests.test_skill_contract_validation tests.test_review_result_contract tests.test_cli_view_model_contract` | PASS；23 tests OK |
| `python -B -m unittest discover` | PASS；59 tests OK |
| `python -B -m compileall superinterviewer tests -q` | PASS；退出码 0 |
| `python -B superinterviewer\contracts\validate.py` | PASS；输出 `ok: true`；`cli_view_model/invalid_next_action_generate_report.json` 与 `cli_view_model/invalid_source_ref_missing_summary.json` 均 `actual: rejected` 且 `matched: true` |
| `git diff --check` | PASS；退出码 0；仅既有 LF/CRLF 工作树提示 |
| Mutation 复核：还原 `validate_source_refs()`/`validate_next_actions()` 为修复前逻辑后重跑 `tests.test_cli_view_model_contract` | FAILED（2 failures），证明新增测试在缺陷复现时会真实失败；随后已恢复原文件 |
| 独立探针：`validate_cli_view_model()` 对畸形 `SourceRef`（仅含 `source_type`）| 返回非空错误列表（含 `source_refs[0].summary is required`），确认不再被误判为合法 |
| 独立探针：`validate_cli_view_model()` 对 `next_actions=[{"action":"generate_report",...}]` | 返回包含 `"next_actions[0].action is not allowed"`，确认不再被误判为合法 |

## Status Consistency：Story 状态、sprint-status、Dev Agent Record、File List 一致性

| 项 | 结论 | 证据 |
| --- | --- | --- |
| Story 状态 | PASS（仍为 `review`，未提前变更） | `_bmad-output/implementation-artifacts/stories/0-8-cli-view-model-schema.md:7` |
| sprint-status 状态 | PASS（仍为 `review`，未提前变更） | `_bmad-output/implementation-artifacts/sprint-status.yaml:35` |
| Dev Agent Record | PASS | Debug Log References 记录修复前后红/绿阶段：`_bmad-output/implementation-artifacts/stories/0-8-cli-view-model-schema.md:249-260`；Completion Notes 记录修复内容与理由：`_bmad-output/implementation-artifacts/stories/0-8-cli-view-model-schema.md:273-276` |
| Review Follow-ups | PASS | Story Tasks 区块已勾选并标注两个 P1 修复、P2 记录不修复：`_bmad-output/implementation-artifacts/stories/0-8-cli-view-model-schema.md:103-106` |
| File List | PASS | 覆盖 schema、validator、validate.py、全部 fixtures、测试、修复报告，逐项核对均存在（见本报告"独立文件存在性核对"） |
| 修复报告完整性 | PASS | `_bmad-output/implementation-artifacts/audits/fixes/0-8-cli-view-model-schema-fix-20260703-0309.md` 包含 Scope Check、Fixed P0/P1 List（含 Red Check）、Tests Run、Files Changed、Remaining P2 五个必需区块 |

### 独立文件存在性核对（File List 逐项验证结果）

复审对 Story `File List` 中列出的全部 15 个文件路径逐一执行存在性检查，全部存在，无缺失项：`_bmad-output/implementation-artifacts/stories/0-8-cli-view-model-schema.md`、`_bmad-output/implementation-artifacts/sprint-status.yaml`、`superinterviewer/contracts/cli_view_model.schema.json`、`superinterviewer/contracts/cli_view_model_validate.py`、`superinterviewer/contracts/validate.py`、6 个 fixtures 文件、`tests/test_cli_view_model_contract.py`、`_bmad-output/implementation-artifacts/audits/fixes/0-8-cli-view-model-schema-fix-20260703-0309.md`。

## P2 Disposition 复核

| P2 | Disposition | 复审结论 |
| --- | --- | --- |
| `P2_STORY_INDEX_E00_STATUS_DRIFT` | `fix-before-next-story`（沿用原审计结论） | 未修复，符合修复报告"本轮只修 P0/P1"声明；不阻塞本次 `PASS` 结论，但仍应在下一 Story 开工前或本轮状态登记时一并刷新 `story-index.md`。 |

## Status Registration Handoff：给状态登记代理的结论

- Story Key：0-8-cli-view-model-schema
- Re-Review Verdict：PASS
- Done Eligibility：YES
- P0 Count：0
- P1 Count：0（原 2 个已全部修复并验证）
- P2 Count：1（`P2_STORY_INDEX_E00_STATUS_DRIFT`，遗留，不阻塞）
- Allowed Status Transition：`review` → `done`（由后续状态登记流程执行，本报告不执行该转换）
