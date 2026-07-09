# Story 8.1-8.4 Code Review：本地 Markdown 资料库、片段缓存、ContextPack 引用与 CLI 创建

## 结论

- Verdict（评审结论）：PASS
- Done Eligibility（完成资格）：YES，代码与测试已满足 8.1-8.4 的验收条件。
- Allowed Status Transition（允许状态迁移）：review -> done，但本轮未执行状态登记；原因是用户明确禁止修改 `sprint-status.yaml`，而 done registration（完成登记）必须同步 Story、`sprint-status.yaml`、索引/台账/报告后才可落地。

## 审查范围

- Story：`8-1-scan-and-validate-local-markdown-library.md`、`8-2-create-session-source-snippet-cache.md`、`8-3-contextpack-source-snippet-references.md`、`8-4-cli-guided-session-creation-first-question.md`
- 代码：`superinterviewer/local_documents.py`、`superinterviewer/context/memory_read_adapter.py`、`superinterviewer/context/context_pack_builder.py`、`superinterviewer/cli/session_loop.py`、`superinterviewer/runtime/runtime.py`、`superinterviewer/runtime/runtime_support.py`、`superinterviewer/storage/state_rebuilder.py`
- 测试：`tests/test_local_documents.py`、`tests/test_memory_read_adapter.py`、`tests/test_context_pack_builder.py`、`tests/test_session_interaction_loop_integration.py`

## 发现与处理

- P1：资料片段 SourceRef（来源引用）按 `source_id` 去重会丢失同一简历/岗位的多个片段；ContextPack（上下文包）也可能在相同 `source_id`、不同 `source_type` 时混入无关来源。已修复为按完整 SourceRef 身份去重，并补充回归测试。
- P1：片段缓存只在简历和岗位都没有正文片段时才 fallback（兜底），导致单个空正文资料没有 SourceRef。已修复为逐文档 fallback，并补充回归测试。
- P2 disposition（P2 处置结论）：未发现新的 P2。`PHASE-ISSUE-001` 为 `PROCESS-GATE-ALL`，保持 `OPEN`，本 review 已写明证据标准；done registration 阶段仍需按台账规则逐次登记。

## 验证

- `python -m unittest tests.test_local_documents tests.test_memory_read_adapter tests.test_context_pack_builder`：OK，19 tests。
- `python -m unittest tests.test_session_interaction_loop_integration`：OK，11 tests。
- `python -m unittest tests.test_local_documents tests.test_memory_read_adapter tests.test_context_pack_builder tests.test_session_interaction_loop_integration`：OK，29 tests。
- `python -m unittest discover -s tests -p "test_*.py"`：当前被未跟踪的 Story 10 测试 `tests/test_story_10_runtime_feedback.py` 阻断，失败项为结构化反馈分数与冲突处理视图；该测试不属于 8.1-8.4 授权范围。此前在该未跟踪测试出现/纳入前，完整 discover 通过 323 tests，skipped=1。
- `python -m superinterviewer.contracts.validate`：`ok=true`。
- `git diff --check`：无 whitespace error；仅现有 CRLF 提示。

## 状态说明

本轮不修改 `sprint-status.yaml`，不提交 git。因此 8.1-8.4 的 Story 文件仍保持 `Status: review`，实际 `review -> done` 状态迁移留给后续获得 `sprint-status.yaml` 修改授权的 status-registration-only 步骤。
