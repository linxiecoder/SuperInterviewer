# Story 12-2: 待沉淀素材池

Status: done

## Story

作为模拟面试用户，我想要系统收集高价值项目相关回答片段，以便后续可以跨会话汇总成可复用故事。

## Acceptance Criteria

1. Given 已完成点评的回答片段包含项目相关信息，When 综合评分 `>= 3.5/5`，Then 系统把该片段纳入待沉淀素材池，并标注来源会话和题目编号。
2. 跨会话汇总同一项目素材时，如果事实存在冲突，进入冲突处理模式，冲突解决前不允许生成故事卡片。

## Tasks/Subtasks

- [x] 识别已完成点评且包含项目相关信息的回答片段。
- [x] 将综合评分 `>= 3.5/5` 的片段纳入待沉淀素材池。
- [x] 为素材标注来源会话和题目编号。
- [x] 跨会话汇总同一项目素材时检测事实冲突，并在冲突解决前阻止生成故事卡片。

## Dev Notes

- 来源：`_bmad-output/planning-artifacts/epics.md` Epic 12 / Story 12.2。
- 范围仅限高价值项目相关回答片段的素材池沉淀和冲突门禁。
- 明确不做：岗位匹配评分、历史版本管理、搜索、加密、上传界面。

## Testing

- 验证综合评分 `>= 3.5/5` 且包含项目信息的片段进入素材池。
- 验证素材记录来源会话和题目编号。
- 验证跨会话事实冲突进入冲突处理模式。
- 验证冲突解决前不允许生成故事卡片。

## Change Log

- 2026-07-09：从 `epics.md` 拆分创建 Story 文件。
- 2026-07-09：status-registration-only 登记完成；before `Status: draft`，after `Status: done`。

## Dev Agent Record

### Agent Model Used

前序 11-12 子任务完成，本次仅做 status-registration-only 登记。

### Debug Log References

主线程验证命令：`python -m unittest discover -s tests -p "test_*.py"`；结果 334 tests OK，skipped=1。

### Completion Notes List

- 已实现高价值项目相关回答片段素材池。
- 已实现素材来源标注与跨会话事实冲突门禁。
- 本次登记不修改源码、测试或规划文档。

### File List

前序实现文件由 11-12 子任务交付；本次 status-registration-only 只更新授权状态产物。

## QA Results

2026-07-09 status-registration-only：Done Eligibility（完成资格）为 `YES`。Allowed Status Transition：`draft -> done`（metadata catch-up，元数据追平）。P2 Disposition：无当前 Story 命中的未处置 P2；`PHASE-ISSUE-001` 保持 `OPEN -> OPEN`，非阻断。
