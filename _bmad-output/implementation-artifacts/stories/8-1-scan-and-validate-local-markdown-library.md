# Story 8-1: 扫描并校验本地 Markdown 资料库

Status: done

## Story

作为本地 CLI 用户，我想要系统扫描 workspace 内的简历和岗位 Markdown 文件，以便我能看到可选择的有效资料，并知道无效文件为什么不能选。

## Acceptance Criteria

1. Given workspace 中存在 `resumes/*.md` 和 `jobs/*.md`，When CLI 进入创建模拟流程，Then 系统读取每个 Markdown 的 frontmatter，并展示包含 `id` 和 `title` 的有效简历和岗位。
2. 缺少 frontmatter、`id`、`title`、`id` 为空或重复的文件不可选择，并在 CLI 中显示可读原因，且留在菜单。

## Tasks/Subtasks

- [x] 扫描 workspace 内 `resumes/*.md` 和 `jobs/*.md`。
- [x] 解析 Markdown frontmatter 中的 `id` 和 `title`。
- [x] 将缺失 frontmatter、缺失字段、空 `id`、重复 `id` 的资料标记为不可选择。
- [x] 在创建模拟流程展示有效资料和无效原因，并停留在菜单。

## Dev Notes

- 来源：`_bmad-output/planning-artifacts/epics.md` Epic 8 / Story 8.1。
- 范围仅限本地 Markdown 资料扫描、frontmatter 校验和 CLI 可选列表。
- 明确不做：岗位匹配评分、历史版本管理、搜索、加密、上传界面。

## Testing

- 验证有效简历和岗位包含 `id`、`title` 时可展示并可选择。
- 验证缺少 frontmatter、缺少/空 `id`、缺少 `title`、重复 `id` 时不可选择并展示可读原因。
- 验证存在无效文件时 CLI 仍停留在创建模拟菜单。

## Change Log

- 2026-07-09：从 `epics.md` 拆分创建 Story 文件。

## Dev Agent Record

### Agent Model Used

Codex

### Debug Log References

无。

### Completion Notes List

- 新增 `superinterviewer.local_documents`，扫描 workspace 内 `resumes/*.md` 和 `jobs/*.md`。
- frontmatter 仅支持标准库解析的 `key: value`，MVP 不引入额外依赖。
- CLI 创建流程展示有效资料，并输出不可选择文件原因。

### File List

- `superinterviewer/local_documents.py`
- `superinterviewer/cli/session_loop.py`
- `tests/test_local_documents.py`
- `tests/test_session_interaction_loop_integration.py`

## QA Results

PASS。合并评审见 `_bmad-output/implementation-artifacts/audits/code-review/8-1-8-4-local-markdown-library-review-20260709.md`。

状态登记：2026-07-09 status-registration-only 已基于合并评审的 `PASS` / `Done Eligibility: YES` / `Allowed Status Transition: review -> done` 完成登记；before `Status: review`，after `Status: done`。
