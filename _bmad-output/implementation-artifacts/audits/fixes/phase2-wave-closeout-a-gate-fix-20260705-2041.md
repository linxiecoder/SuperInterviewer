# Phase 2 Wave closeout A 段门禁修复报告

Result：`A_GATE_REPAIR_REGISTERED`

修复时间：2026-07-05 20:41（Asia/Shanghai）

授权范围：仅处理 A 段门禁：`PHASE-ISSUE-021`、`PHASE-ISSUE-023`、3-5 的 `P2-6` / `P2-9` / `P2-10` / `P2-12` / `P2-13` / `P2-17`、1-5 的 `P2-22`。

禁止范围核对：未进入 1-5 真实依赖回归；未处理 `PHASE-ISSUE-020` / `PHASE-ISSUE-022` / `PHASE-ISSUE-024` / `PHASE-ISSUE-025` 的集成修复；未修改 `sprint-status.yaml`、`story-index.md` 或 Story done 状态。

## 修复证据

| 项 | Before | After | 证据 |
| --- | --- | --- | --- |
| `PHASE-ISSUE-021` | `OPEN`，forbidden field 仅 2/5、required field 仅单点、hidden chain marker 未覆盖子串/全角冒号 | `RESOLVED` | `agent_draft_invalid.json` 覆盖 5/5 forbidden fields；`tests/test_runtime_validation_gate.py` 覆盖全部 required fields 与 hidden marker 子串/全角冒号；`validation_gate.py` 增加 `_text_contains_hidden_chain_marker` |
| `PHASE-ISSUE-023` | `OPEN`，未覆盖 `READ_ONLY` 拒绝路径 | `RESOLVED` | `tests/test_commit_domain_event.py` 覆盖 `read_only_menu` -> `READ_ONLY`，断言 `CommitRejectedError` 且 `appended_events==[]`、`calls==[]` |
| 3-5 `P2-6` | `fix-before-wave-closeout`，blocking_issue 分支缺独立断言 | `RESOLVED` | `tests/test_reviewer_agent_fake_harness.py::test_report_when_blocking_issue_present_blocks_without_unresolved_conflict_content` |
| 3-5 `P2-9` | `fix-before-wave-closeout`，bool 可能被当作 `question_answer_count` | `RESOLVED` | `reviewer.py` / `reviewer_json.py` 中 bool 不再按 int 计数；对应 unittest 覆盖 |
| 3-5 `P2-10` | `fix-before-wave-closeout`，空 resolution options 不触发 | `RESOLVED` | 空 `resolution_options` 触发 `处理选项无影响说明`；对应 unittest 覆盖 |
| 3-5 `P2-12` | `fix-before-wave-closeout`，缺失 ID 时静默默认值 | `RESOLVED` | 缺失 `draft_id` 时返回 `blocking_error` 与 `draft 缺少必需标识`；对应 unittest 覆盖 |
| 3-5 `P2-13` | `fix-before-wave-closeout`，semantic blocking + schema mismatch 时 required_changes 不含 schema 修复 | `RESOLVED` | `required_changes` 同时保留 schema 修复与阻塞条件修复；对应 unittest 覆盖 |
| 3-5 `P2-17` | `fix-before-wave-closeout`，非 feedback hidden chain marker 标签不具体 | `RESOLVED` | 非 feedback draft 命中 hidden marker 时返回 `保存隐藏思维链`；对应 unittest 覆盖 |
| 1-5 `P2-22` | `fix-before-wave-closeout`，缺少 `superinterviewer/agents/__init__.py` | `RESOLVED` | 新增 `superinterviewer/agents/__init__.py` 与 `tests/test_agents_package_exports.py` |

## 结构调整

- `superinterviewer/agents/reviewer.py` 的 JSON traversal helper 抽到 `superinterviewer/agents/reviewer_json.py`。
- 纯 LOC 结果：`reviewer.py=217`，`reviewer_json.py=67`，`tests/test_reviewer_agent_fake_harness.py=247`（warning band，未超过 250）。

## Verification

- `python -B -m unittest tests.test_runtime_validation_gate tests.test_commit_domain_event tests.test_reviewer_agent_fake_harness -q`：Ran 35 tests，OK。
- `python -B -m unittest discover -q`：Ran 175 tests，OK。
- `python -B -m superinterviewer.contracts.validate`：`ok=true`。
- `git diff --check`：exit 0；仅 CRLF warning，无 whitespace error。

## P2 Disposition

- `RESOLVED`：`PHASE-ISSUE-021`、`PHASE-ISSUE-023`、3-5 `P2-6`、`P2-9`、`P2-10`、`P2-12`、`P2-13`、`P2-17`、1-5 `P2-22`。
- `Out of scope`：`PHASE-ISSUE-020`、`PHASE-ISSUE-022`、`PHASE-ISSUE-024`、`PHASE-ISSUE-025` 及 1-5 真实依赖回归，保持原有 `OPEN` / `TRANSFERRED` 状态。

Remaining `fix-before-wave-closeout`：A 段无剩余。
