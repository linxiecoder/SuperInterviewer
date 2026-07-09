# Story 12-3: 故事卡片生成与合并

Status: done

## Story

作为模拟面试用户，我想要系统按项目生成或合并故事卡片，以便重复主题不会膨胀成多张卡片，新增素材也能补全旧卡片。

## Acceptance Criteria

1. Given 待沉淀素材池中存在可沉淀片段，When 用户从已完成报告或素材池触发故事卡片生成，Then 系统按项目维度汇总问答片段，自动生成故事主题，并按“项目档案 + 故事主题 = 一张主故事卡片”去重。
2. 新素材与已有主题重合但内容更完整时合并更新已有卡片；自动生成内容默认 `unreviewed` 并记录变更日志。

## Tasks/Subtasks

- [x] 支持从已完成报告或素材池触发故事卡片生成。
- [x] 按项目维度汇总问答片段并自动生成故事主题。
- [x] 按“项目档案 + 故事主题 = 一张主故事卡片”去重。
- [x] 新素材更完整且主题重合时合并更新已有卡片，自动生成内容默认 `unreviewed` 并记录变更日志。

## Dev Notes

- 来源：`_bmad-output/planning-artifacts/epics.md` Epic 12 / Story 12.3。
- 范围仅限故事卡片生成、去重、合并和变更日志记录。
- 明确不做：岗位匹配评分、历史版本管理、搜索、加密、上传界面。

## Testing

- 验证可从已完成报告或素材池触发生成。
- 验证按项目维度汇总并生成故事主题。
- 验证去重规则为“项目档案 + 故事主题 = 一张主故事卡片”。
- 验证合并更新保留 `unreviewed` 默认值并记录变更日志。

## Change Log

- 2026-07-09：从 `epics.md` 拆分创建 Story 文件。
- 2026-07-09：status-registration-only 登记完成；before `Status: draft`，after `Status: done`。

## Dev Agent Record

### Agent Model Used

前序 11-12 子任务完成，本次仅做 status-registration-only 登记。

### Debug Log References

主线程验证命令：`python -m unittest discover -s tests -p "test_*.py"`；结果 334 tests OK，skipped=1。

### Completion Notes List

- 已实现故事卡片生成、项目维度汇总、主题去重和合并更新。
- 已实现默认 `unreviewed` 与变更日志记录。
- 本次登记不修改源码、测试或规划文档。

### File List

前序实现文件由 11-12 子任务交付；本次 status-registration-only 只更新授权状态产物。

## QA Results

2026-07-09 status-registration-only：Done Eligibility（完成资格）为 `YES`。Allowed Status Transition：`draft -> done`（metadata catch-up，元数据追平）。P2 Disposition：无当前 Story 命中的未处置 P2；`PHASE-ISSUE-001` 保持 `OPEN -> OPEN`，非阻断。
