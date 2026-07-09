# Story 9-2: 当前问题回答提交与中断恢复

Status: done

## Story

作为模拟面试用户，我想要对当前问题提交回答并在中断后恢复，以便我的回答不会丢失，也不会被系统自动重试造成状态不确定。

## Acceptance Criteria

1. Given 当前会话存在一个未回答的问题，When 用户提交回答，Then Runtime 先保存回答原文、提交时间和当前问题绑定关系，再进入点评流程。
2. 点评或报告生成中断时，恢复后保留回答并标记“上次回答已保存但未点评”，要求用户重新回答同题，不自动重试。

## Tasks/Subtasks

- [x] 提交回答时先保存回答原文、提交时间和当前问题绑定关系。
- [x] 保存成功后再进入点评流程。
- [x] 在点评或报告生成中断后恢复已保存回答状态。
- [x] 恢复时提示同题重新回答，不自动重试点评或报告生成。

## Dev Notes

- 来源：`_bmad-output/planning-artifacts/epics.md` Epic 9 / Story 9.2。
- 范围仅限当前问题回答提交、保存和中断恢复语义。
- 明确不做：岗位匹配评分、历史版本管理、搜索、加密、上传界面。

## Testing

- 验证回答保存发生在点评流程之前。
- 验证保存内容包含原文、提交时间和问题绑定关系。
- 验证中断恢复后保留回答、提示重新回答同题且不会自动重试。

## Change Log

- 2026-07-09：从 `epics.md` 拆分创建 Story 文件。
- 2026-07-09：status-registration-only 登记完成；before `Status: draft`，after `Status: done`。

## Dev Agent Record

### Agent Model Used

前序 9.x 子任务完成，本次仅做 status-registration-only 登记。

### Debug Log References

主线程验证命令：`python -m unittest discover -s tests -p "test_*.py"`；结果 334 tests OK，skipped=1。

### Completion Notes List

- 已实现回答先保存再点评的提交语义。
- 已实现中断恢复后保留回答且不自动重试的处理。
- 本次登记不修改源码、测试或规划文档。

### File List

前序实现文件由 9.x 子任务交付；本次 status-registration-only 只更新授权状态产物。

## QA Results

2026-07-09 status-registration-only：Done Eligibility（完成资格）为 `YES`。Allowed Status Transition：`draft -> done`（metadata catch-up，元数据追平）。P2 Disposition：无当前 Story 命中的未处置 P2；`PHASE-ISSUE-001` 保持 `OPEN -> OPEN`，非阻断。
