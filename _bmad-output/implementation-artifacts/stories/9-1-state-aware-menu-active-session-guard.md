# Story 9-1: 状态感知菜单与活跃会话防串线

Status: done

## Story

作为本地 CLI 用户，我想要 CLI 根据当前会话状态展示可用动作，以便我不会在活跃模拟中误打开其他历史会话或触发非法流程。

## Acceptance Criteria

1. Given 当前 workspace 可能处于无活跃模拟、进行中、冲突处理、待生成报告或已完成状态，When 用户输入 `/menu` 或返回主菜单，Then CLI 只展示该状态允许的菜单项，并隐藏会导致串线或非法状态迁移的入口。
2. 活跃模拟期间不允许打开其他历史模拟，冲突处理模式只允许处理冲突、查看证据或结束模拟。

## Tasks/Subtasks

- [x] 基于当前 workspace/会话状态计算允许菜单项。
- [x] 在 `/menu` 或返回主菜单时隐藏非法入口。
- [x] 在活跃模拟期间阻止打开其他历史模拟。
- [x] 在冲突处理模式下只允许处理冲突、查看证据或结束模拟。

## Dev Notes

- 来源：`_bmad-output/planning-artifacts/epics.md` Epic 9 / Story 9.1。
- 范围仅限状态感知菜单和活跃会话防串线。
- 明确不做：岗位匹配评分、历史版本管理、搜索、加密、上传界面。

## Testing

- 验证各生命周期状态下菜单只显示允许动作。
- 验证活跃模拟期间不能打开其他历史模拟。
- 验证冲突处理模式下非法入口被隐藏或拒绝。

## Change Log

- 2026-07-09：从 `epics.md` 拆分创建 Story 文件。
- 2026-07-09：status-registration-only 登记完成；before `Status: draft`，after `Status: done`。

## Dev Agent Record

### Agent Model Used

前序 9.x 子任务完成，本次仅做 status-registration-only 登记。

### Debug Log References

主线程验证命令：`python -m unittest discover -s tests -p "test_*.py"`；结果 334 tests OK，skipped=1。

### Completion Notes List

- 已实现状态感知菜单项过滤。
- 已实现活跃会话防串线与冲突处理模式动作收窄。
- 本次登记不修改源码、测试或规划文档。

### File List

前序实现文件由 9.x 子任务交付；本次 status-registration-only 只更新授权状态产物。

## QA Results

2026-07-09 status-registration-only：Done Eligibility（完成资格）为 `YES`。Allowed Status Transition：`draft -> done`（metadata catch-up，元数据追平）。P2 Disposition：无当前 Story 命中的未处置 P2；`PHASE-ISSUE-001` 保持 `OPEN -> OPEN`，非阻断。
