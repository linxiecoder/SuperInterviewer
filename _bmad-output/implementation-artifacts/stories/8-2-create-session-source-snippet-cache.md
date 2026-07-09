# Story 8-2: 创建会话时生成资料片段缓存

Status: done

## Story

作为本地 CLI 用户，我想要系统为选中的简历和岗位生成片段缓存，以便后续 LLM 上下文能引用摘要和 SourceRef（来源引用），而不是重复读取完整正文。

## Acceptance Criteria

1. Given 用户已选择一份有效简历和一个有效岗位，When Runtime 准备创建新会话，Then 系统按 Markdown 标题、段落和行号范围切分简历和岗位正文，且不调用 LLM。
2. 每个片段包含 `source_type`、`source_id`、`path`、`span`、`summary`，`source_type` 只能是 `resume` 或 `job`。

## Tasks/Subtasks

- [x] 在创建新会话前接收已选择的有效简历和岗位。
- [x] 按 Markdown 标题、段落和行号范围切分正文。
- [x] 为每个片段写入 `source_type`、`source_id`、`path`、`span`、`summary`。
- [x] 保证片段生成过程不调用 LLM，且 `source_type` 只允许 `resume` 或 `job`。

## Dev Notes

- 来源：`_bmad-output/planning-artifacts/epics.md` Epic 8 / Story 8.2。
- 范围仅限会话创建时的简历/岗位片段缓存生成。
- 明确不做：岗位匹配评分、历史版本管理、搜索、加密、上传界面。

## Testing

- 验证选中有效简历和岗位后会生成片段缓存。
- 验证片段按标题、段落和行号范围记录，并包含全部必需字段。
- 验证生成过程不调用 LLM，且非法 `source_type` 被拒绝。

## Change Log

- 2026-07-09：从 `epics.md` 拆分创建 Story 文件。

## Dev Agent Record

### Agent Model Used

Codex

### Debug Log References

无。

### Completion Notes List

- 创建会话前生成 `sessions/<session_id>/material_fragments.json`。
- 片段缓存由标准库按标题、段落和行号范围切分，不调用 LLM。
- `session_created` payload 保存片段缓存路径和 SourceRef。

### File List

- `superinterviewer/local_documents.py`
- `superinterviewer/cli/session_loop.py`
- `superinterviewer/runtime/runtime_support.py`
- `tests/test_local_documents.py`
- `tests/test_session_interaction_loop_integration.py`

## QA Results

PASS。合并评审见 `_bmad-output/implementation-artifacts/audits/code-review/8-1-8-4-local-markdown-library-review-20260709.md`。

状态登记：2026-07-09 status-registration-only 已基于合并评审的 `PASS` / `Done Eligibility: YES` / `Allowed Status Transition: review -> done` 完成登记；before `Status: review`，after `Status: done`。
