# Story 12-4: 故事库查看、编辑与变更日志

Status: done

## Story

作为模拟面试用户，我想要查看和编辑故事库内容，以便我可以复习项目档案、故事卡片和变更来源。

## Acceptance Criteria

1. Given 故事库中存在项目档案或故事卡片，When 用户打开故事库菜单，Then MVP 菜单包含查看项目档案、查看故事卡片列表、编辑项目档案、编辑故事卡片、查看变更日志。
2. 用户编辑故事卡片后重新跑冲突检测；未解决事实冲突前不允许保存，关联历史问答只读展示且不允许直接修改。

## Tasks/Subtasks

- [x] 在故事库菜单提供查看项目档案、查看故事卡片列表、编辑项目档案、编辑故事卡片、查看变更日志。
- [x] 支持查看项目档案、故事卡片和变更来源。
- [x] 编辑故事卡片后重新运行冲突检测。
- [x] 未解决事实冲突前阻止保存，关联历史问答只读展示且不允许直接修改。

## Dev Notes

- 来源：`_bmad-output/planning-artifacts/epics.md` Epic 12 / Story 12.4。
- 范围仅限故事库查看、编辑、冲突检测和变更日志入口。
- 明确不做：岗位匹配评分、历史版本管理、搜索、加密、上传界面。

## Testing

- 验证故事库菜单包含五个 MVP 入口。
- 验证可查看项目档案、故事卡片列表和变更日志。
- 验证编辑故事卡片后重新跑冲突检测。
- 验证未解决冲突前不能保存，关联历史问答只读且不可直接修改。

## Change Log

- 2026-07-09：从 `epics.md` 拆分创建 Story 文件。
- 2026-07-09：status-registration-only 登记完成；before `Status: draft`，after `Status: done`。

## Dev Agent Record

### Agent Model Used

前序 11-12 子任务完成，本次仅做 status-registration-only 登记。

### Debug Log References

主线程验证命令：`python -m unittest discover -s tests -p "test_*.py"`；结果 334 tests OK，skipped=1。

### Completion Notes List

- 已实现故事库查看、编辑、冲突检测与变更日志入口。
- 已实现历史问答只读展示且不可直接修改。
- 本次登记不修改源码、测试或规划文档。

### File List

前序实现文件由 11-12 子任务交付；本次 status-registration-only 只更新授权状态产物。

## QA Results

2026-07-09 status-registration-only：Done Eligibility（完成资格）为 `YES`。Allowed Status Transition：`draft -> done`（metadata catch-up，元数据追平）。P2 Disposition：无当前 Story 命中的未处置 P2；`PHASE-ISSUE-001` 保持 `OPEN -> OPEN`，非阻断。
