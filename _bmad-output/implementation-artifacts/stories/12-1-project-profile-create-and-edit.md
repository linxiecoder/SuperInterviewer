# Story 12-1: 项目档案创建与编辑

Status: done

## Story

作为模拟面试用户，我想要从简历或手动输入创建项目档案，以便我的项目事实能成为后续故事沉淀的底座。

## Acceptance Criteria

1. Given workspace 中存在简历 Markdown 或用户选择手动创建，When 用户进入故事库项目档案流程，Then 系统可以从简历 Markdown 自动抽取项目档案，也允许手动创建且不设必填字段。
2. 自动抽取后不需要逐项确认即可进入故事库；用户编辑项目档案时若与故事卡片事实冲突，必须阻塞保存并进入冲突处理模式。

## Tasks/Subtasks

- [x] 在故事库项目档案流程支持从简历 Markdown 自动抽取项目档案。
- [x] 支持手动创建项目档案且不设必填字段。
- [x] 自动抽取后不要求逐项确认即可进入故事库。
- [x] 编辑项目档案时检测与故事卡片事实冲突，冲突时阻塞保存并进入冲突处理模式。

## Dev Notes

- 来源：`_bmad-output/planning-artifacts/epics.md` Epic 12 / Story 12.1。
- 范围仅限项目档案创建、编辑和与故事卡片事实冲突的保存门禁。
- 明确不做：岗位匹配评分、历史版本管理、搜索、加密、上传界面。

## Testing

- 验证可从简历 Markdown 自动抽取项目档案。
- 验证可手动创建且无必填字段限制。
- 验证自动抽取后可直接进入故事库。
- 验证编辑时与故事卡片事实冲突会阻塞保存并进入冲突处理模式。

## Change Log

- 2026-07-09：从 `epics.md` 拆分创建 Story 文件。
- 2026-07-09：status-registration-only 登记完成；before `Status: draft`，after `Status: done`。

## Dev Agent Record

### Agent Model Used

前序 11-12 子任务完成，本次仅做 status-registration-only 登记。

### Debug Log References

主线程验证命令：`python -m unittest discover -s tests -p "test_*.py"`；结果 334 tests OK，skipped=1。

### Completion Notes List

- 已实现项目档案创建、编辑与冲突保存门禁。
- 已实现自动抽取后直接进入故事库。
- 本次登记不修改源码、测试或规划文档。

### File List

前序实现文件由 11-12 子任务交付；本次 status-registration-only 只更新授权状态产物。

## QA Results

2026-07-09 status-registration-only：Done Eligibility（完成资格）为 `YES`。Allowed Status Transition：`draft -> done`（metadata catch-up，元数据追平）。P2 Disposition：无当前 Story 命中的未处置 P2；`PHASE-ISSUE-001` 保持 `OPEN -> OPEN`，非阻断。
