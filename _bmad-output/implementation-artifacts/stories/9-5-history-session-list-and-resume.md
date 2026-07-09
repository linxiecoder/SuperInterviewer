# Story 9-5: 历史会话列表与进行中会话继续

Status: done

## Story

作为模拟面试用户，我想要查看历史模拟列表并继续进行中的会话，以便我可以从上次的问题、点评和考点进展继续练习。

## Acceptance Criteria

1. Given workspace 中存在历史会话，When 用户打开历史模拟面试列表，Then CLI 展示会话标题、简历、岗位、日期、创建时间、最后更新时间和状态。
2. 用户只能继续 `in_progress` 会话，新交互追加到原会话；`pending_report` 和 `completed` 会话不允许继续模拟。

## Tasks/Subtasks

- [x] 从 workspace 读取历史会话列表。
- [x] 展示会话标题、简历、岗位、日期、创建时间、最后更新时间和状态。
- [x] 只允许继续 `in_progress` 会话。
- [x] 将继续后的新交互追加到原会话，并拒绝继续 `pending_report` 和 `completed` 会话。

## Dev Notes

- 来源：`_bmad-output/planning-artifacts/epics.md` Epic 9 / Story 9.5。
- 范围仅限历史会话列表展示和进行中会话继续。
- 明确不做：岗位匹配评分、历史版本管理、搜索、加密、上传界面。

## Testing

- 验证历史列表展示指定字段。
- 验证只有 `in_progress` 会话可继续。
- 验证继续会话的新交互追加到原会话，且 `pending_report`/`completed` 被拒绝。

## Change Log

- 2026-07-09：从 `epics.md` 拆分创建 Story 文件。
- 2026-07-09：status-registration-only 登记完成；before `Status: draft`，after `Status: done`。

## Dev Agent Record

### Agent Model Used

前序 9.x 子任务完成，本次仅做 status-registration-only 登记。

### Debug Log References

主线程验证命令：`python -m unittest discover -s tests -p "test_*.py"`；结果 334 tests OK，skipped=1。

### Completion Notes List

- 已实现历史会话列表展示。
- 已实现仅 `in_progress` 可继续，且新交互追加到原会话。
- 本次登记不修改源码、测试或规划文档。

### File List

前序实现文件由 9.x 子任务交付；本次 status-registration-only 只更新授权状态产物。

## QA Results

2026-07-09 status-registration-only：Done Eligibility（完成资格）为 `YES`。Allowed Status Transition：`draft -> done`（metadata catch-up，元数据追平）。P2 Disposition：无当前 Story 命中的未处置 P2；`PHASE-ISSUE-001` 保持 `OPEN -> OPEN`，非阻断。
