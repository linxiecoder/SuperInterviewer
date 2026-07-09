# Story 10-4: 事实冲突检测与阻塞标记

Status: done

## Story

作为模拟面试用户，我想要系统识别回答与资料或故事库之间的事实冲突，以便我能先澄清事实，再继续模拟或生成报告。

## Acceptance Criteria

1. Given 当前回答已完成点评，When 系统检测当前会话、简历、岗位材料和故事库中的事实冲突，Then 冲突检测可以引用故事库，但出题和评分不允许主动引用故事库。
2. 未解决冲突设置 `blocking_issue=fact_conflict`，阻塞继续模拟和报告生成，但不把冲突建成第四种生命周期状态。

## Tasks/Subtasks

- [x] 在回答点评完成后检测当前会话、简历、岗位材料和故事库之间的事实冲突。
- [x] 允许冲突检测引用故事库。
- [x] 保证出题和评分不主动引用故事库。
- [x] 对未解决冲突设置 `blocking_issue=fact_conflict`，并阻塞继续模拟和报告生成。

## Dev Notes

- 来源：`_bmad-output/planning-artifacts/epics.md` Epic 10 / Story 10.4。
- 冲突使用 `blocking_issue=fact_conflict` 表达，不新增第四种生命周期状态。
- 明确不做：岗位匹配评分、历史版本管理、搜索、加密、上传界面。

## Testing

- 验证冲突检测可使用故事库证据。
- 验证出题和评分路径不会主动引用故事库。
- 验证未解决冲突设置 `blocking_issue=fact_conflict` 并阻塞继续模拟和报告生成。
- 验证不会新增冲突生命周期状态。

## Change Log

- 2026-07-09：从 `epics.md` 拆分创建 Story 文件。
- 2026-07-09：status-registration-only 登记完成；before `Status: draft`，after `Status: done`。

## Dev Agent Record

### Agent Model Used

前序 10.x 子任务完成，本次仅做 status-registration-only 登记。

### Debug Log References

主线程验证命令：`python -m unittest discover -s tests -p "test_*.py"`；结果 334 tests OK，skipped=1。

### Completion Notes List

- 已实现事实冲突检测与 `blocking_issue=fact_conflict` 阻塞标记。
- 已保持冲突检测可引用故事库、出题和评分不主动引用故事库的边界。
- 本次登记不修改源码、测试或规划文档。

### File List

前序实现文件由 10.x 子任务交付；本次 status-registration-only 只更新授权状态产物。

## QA Results

2026-07-09 status-registration-only：Done Eligibility（完成资格）为 `YES`。Allowed Status Transition：`draft -> done`（metadata catch-up，元数据追平）。P2 Disposition：无当前 Story 命中的未处置 P2；`PHASE-ISSUE-001` 保持 `OPEN -> OPEN`，非阻断。
