# Story 11-2: 一次性报告生成门禁

Status: done

## Story

作为模拟面试用户，我想要通过菜单手动生成一次报告，以便我获得可复盘、可追溯且不会重复覆盖的最终产物。

## Acceptance Criteria

1. Given 当前会话处于 `pending_report`，When 用户选择生成报告，Then Runtime 先校验 `blocking_issue=null`，未解决事实冲突时阻塞报告生成并提示先处理冲突。
2. 报告只能生成一次，生成后会话变为 `completed`；再次生成报告被拒绝，并保留原 `report.generated_event_id`。

## Tasks/Subtasks

- [x] 在 `pending_report` 会话菜单中提供手动生成报告入口。
- [x] 生成前校验 `blocking_issue=null`。
- [x] 未解决事实冲突时阻塞生成并提示先处理冲突。
- [x] 生成成功后将会话转为 `completed`，并拒绝再次生成且保留原 `report.generated_event_id`。

## Dev Notes

- 来源：`_bmad-output/planning-artifacts/epics.md` Epic 11 / Story 11.2。
- 范围仅限一次性报告生成门禁和完成状态转换。
- 明确不做：岗位匹配评分、历史版本管理、搜索、加密、上传界面。

## Testing

- 验证仅 `pending_report` 会话可触发生成报告。
- 验证 `blocking_issue` 非空时阻塞报告生成并提示处理冲突。
- 验证报告生成后会话变为 `completed`。
- 验证二次生成被拒绝并保留原 `report.generated_event_id`。

## Change Log

- 2026-07-09：从 `epics.md` 拆分创建 Story 文件。
- 2026-07-09：status-registration-only 登记完成；before `Status: draft`，after `Status: done`。

## Dev Agent Record

### Agent Model Used

前序 11-12 子任务完成，本次仅做 status-registration-only 登记。

### Debug Log References

主线程验证命令：`python -m unittest discover -s tests -p "test_*.py"`；结果 334 tests OK，skipped=1。

### Completion Notes List

- 已实现一次性报告生成门禁。
- 已实现冲突阻塞、`completed` 转换和二次生成拒绝。
- 本次登记不修改源码、测试或规划文档。

### File List

前序实现文件由 11-12 子任务交付；本次 status-registration-only 只更新授权状态产物。

## QA Results

2026-07-09 status-registration-only：Done Eligibility（完成资格）为 `YES`。Allowed Status Transition：`draft -> done`（metadata catch-up，元数据追平）。P2 Disposition：无当前 Story 命中的未处置 P2；`PHASE-ISSUE-001` 保持 `OPEN -> OPEN`，非阻断。
