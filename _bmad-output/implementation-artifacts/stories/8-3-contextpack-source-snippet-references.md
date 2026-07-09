# Story 8-3: ContextPack 引用资料片段

Status: done

## Story

作为模拟面试用户，我想要出题、点评、冲突检测和报告能引用当前会话绑定的资料片段，以便生成内容能追溯到原始 Markdown 文件和行号范围。

## Acceptance Criteria

1. Given 当前会话已有简历和岗位片段缓存，When Runtime 构建问题生成、点评、冲突检测或报告任务的 ContextPack（上下文包），Then ContextPack 默认提供摘要和相关片段，不默认注入完整简历或岗位正文。
2. 每个发送给 LLM 的资料片段都带 SourceRef，能追溯到原 Markdown 路径和行号范围。

## Tasks/Subtasks

- [x] 在 ContextPack 构建中读取当前会话绑定的简历和岗位片段缓存。
- [x] 为问题生成、点评、冲突检测和报告任务提供摘要与相关片段。
- [x] 避免默认注入完整简历或岗位正文。
- [x] 为发送给 LLM 的每个资料片段附带可追溯 SourceRef。

## Dev Notes

- 来源：`_bmad-output/planning-artifacts/epics.md` Epic 8 / Story 8.3。
- 范围仅限 ContextPack 引用当前会话资料片段及 SourceRef 追溯。
- 明确不做：岗位匹配评分、历史版本管理、搜索、加密、上传界面。

## Testing

- 验证四类任务的 ContextPack 能包含摘要和相关片段。
- 验证 ContextPack 默认不注入完整简历或岗位正文。
- 验证每个资料片段的 SourceRef 可定位原 Markdown 路径和行号范围。

## Change Log

- 2026-07-09：从 `epics.md` 拆分创建 Story 文件。

## Dev Agent Record

### Agent Model Used

Codex

### Debug Log References

无。

### Completion Notes List

- `session_created` 事件携带片段 SourceRef，MemoryReadAdapter 将其作为事实来源。
- ContextPack question、feedback、conflict、report 选择规则覆盖 resume/job SourceRef。
- ContextPack 只传摘要和 SourceRef，不默认传完整 Markdown 正文。

### File List

- `superinterviewer/context/context_pack_builder.py`
- `superinterviewer/cli/session_loop.py`
- `superinterviewer/runtime/runtime_support.py`
- `tests/test_context_pack_builder.py`
- `tests/test_session_interaction_loop_integration.py`

## QA Results

PASS。合并评审见 `_bmad-output/implementation-artifacts/audits/code-review/8-1-8-4-local-markdown-library-review-20260709.md`。

状态登记：2026-07-09 status-registration-only 已基于合并评审的 `PASS` / `Done Eligibility: YES` / `Allowed Status Transition: review -> done` 完成登记；before `Status: review`，after `Status: done`。
