# Story 11-1: 结束模拟并进入待生成报告

Status: done

## Story

作为模拟面试用户，我想要手动结束当前模拟，以便会话进入待生成报告状态，但不会自动生成报告。

## Acceptance Criteria

1. Given 当前会话处于 `in_progress`，When 用户选择结束模拟或输入 `/exit`，Then Runtime 将会话生命周期转为 `pending_report`，不自动生成报告。
2. 即使无有效内容也保留最小会话，后续报告生成时按完成点评题目少于 3 道或考点覆盖少于 2 个标记“样本不足”。

## Tasks/Subtasks

- [x] 在 `in_progress` 会话中支持结束模拟或 `/exit`。
- [x] 将会话生命周期转为 `pending_report`。
- [x] 确保结束模拟不会自动生成报告。
- [x] 保留最小会话，并在后续报告生成时识别“样本不足”条件。

## Dev Notes

- 来源：`_bmad-output/planning-artifacts/epics.md` Epic 11 / Story 11.1。
- 范围仅限手动结束模拟、进入 `pending_report` 和样本不足标记前提。
- 明确不做：岗位匹配评分、历史版本管理、搜索、加密、上传界面。

## Testing

- 验证 `in_progress` 会话结束后变为 `pending_report`。
- 验证结束模拟不会触发自动报告生成。
- 验证无有效内容仍保留最小会话。
- 验证完成点评题目少于 3 道或考点覆盖少于 2 个时标记“样本不足”。

## Change Log

- 2026-07-09：从 `epics.md` 拆分创建 Story 文件。
- 2026-07-09：status-registration-only 登记完成；before `Status: draft`，after `Status: done`。

## Dev Agent Record

### Agent Model Used

前序 11-12 子任务完成，本次仅做 status-registration-only 登记。

### Debug Log References

主线程验证命令：`python -m unittest discover -s tests -p "test_*.py"`；结果 334 tests OK，skipped=1。

### Completion Notes List

- 已实现结束模拟进入 `pending_report`。
- 已实现不自动生成报告和样本不足前提。
- 本次登记不修改源码、测试或规划文档。

### File List

前序实现文件由 11-12 子任务交付；本次 status-registration-only 只更新授权状态产物。

## QA Results

2026-07-09 status-registration-only：Done Eligibility（完成资格）为 `YES`。Allowed Status Transition：`draft -> done`（metadata catch-up，元数据追平）。P2 Disposition：无当前 Story 命中的未处置 P2；`PHASE-ISSUE-001` 保持 `OPEN -> OPEN`，非阻断。
