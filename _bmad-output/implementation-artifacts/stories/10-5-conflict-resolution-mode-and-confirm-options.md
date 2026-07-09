# Story 10-5: 冲突处理模式与确认选项

Status: done

## Story

作为模拟面试用户，我想要用清晰选项处理事实冲突，以便我能决定以哪个事实为准并保留变更追溯。

## Acceptance Criteria

1. Given 当前会话存在 `blocking_issue=fact_conflict`，When 用户进入冲突处理模式，Then CLI 只允许处理冲突、查看证据或结束模拟，并以选择题形式展示待确认事实变更项。
2. 默认选项包含以简历为准、以本次回答为准、保留两者并标注场景差异、暂不更新；每个选项说明影响、优缺点、系统推荐方案和推荐理由。

## Tasks/Subtasks

- [x] 在 `blocking_issue=fact_conflict` 存在时进入冲突处理模式。
- [x] 限制 CLI 只允许处理冲突、查看证据或结束模拟。
- [x] 以选择题形式展示待确认事实变更项。
- [x] 提供四类默认选项，并为每项展示影响、优缺点、系统推荐方案和推荐理由。

## Dev Notes

- 来源：`_bmad-output/planning-artifacts/epics.md` Epic 10 / Story 10.5。
- 范围仅限事实冲突处理模式和确认选项。
- 明确不做：岗位匹配评分、历史版本管理、搜索、加密、上传界面。

## Testing

- 验证存在 `blocking_issue=fact_conflict` 时可进入冲突处理模式。
- 验证模式内只允许三类动作。
- 验证四类默认选项及说明字段完整展示。

## Change Log

- 2026-07-09：从 `epics.md` 拆分创建 Story 文件。
- 2026-07-09：status-registration-only 登记完成；before `Status: draft`，after `Status: done`。

## Dev Agent Record

### Agent Model Used

前序 10.x 子任务完成，本次仅做 status-registration-only 登记。

### Debug Log References

主线程验证命令：`python -m unittest discover -s tests -p "test_*.py"`；结果 334 tests OK，skipped=1。

### Completion Notes List

- 已实现冲突处理模式的动作收窄。
- 已实现四类默认确认选项及影响、优缺点、系统推荐方案和推荐理由。
- 本次登记不修改源码、测试或规划文档。

### File List

前序实现文件由 10.x 子任务交付；本次 status-registration-only 只更新授权状态产物。

## QA Results

2026-07-09 status-registration-only：Done Eligibility（完成资格）为 `YES`。Allowed Status Transition：`draft -> done`（metadata catch-up，元数据追平）。P2 Disposition：无当前 Story 命中的未处置 P2；`PHASE-ISSUE-001` 保持 `OPEN -> OPEN`，非阻断。
