# Story 10-3: 参考改进方向、考点刷新与下一步建议

Status: done

## Story

作为模拟面试用户，我想要点评后看到参考回答、考点刷新和下一步建议，以便我能立刻知道如何继续练习。

## Acceptance Criteria

1. Given 当前回答已完成结构化点评，When Runtime 提交点评结果，Then 系统生成偏面试过程表达的 2 分钟口语化参考回答，并可附带 30 秒压缩版。
2. 对应考点进展刷新状态、掌握度和证据摘要，下一步建议包含推荐理由，薄弱回答优先建议重复回答或追问。

## Tasks/Subtasks

- [x] 在点评结果提交后生成 2 分钟口语化参考回答。
- [x] 支持附带 30 秒压缩版。
- [x] 刷新对应考点的状态、掌握度和证据摘要。
- [x] 输出带推荐理由的下一步建议，并让薄弱回答优先建议重复回答或追问。

## Dev Notes

- 来源：`_bmad-output/planning-artifacts/epics.md` Epic 10 / Story 10.3。
- 范围仅限点评后的参考回答、考点刷新和下一步建议。
- 明确不做：岗位匹配评分、历史版本管理、搜索、加密、上传界面。

## Testing

- 验证结构化点评完成后生成 2 分钟口语化参考回答。
- 验证可附带 30 秒压缩版。
- 验证考点进展刷新并记录证据摘要。
- 验证薄弱回答优先建议重复回答或追问。

## Change Log

- 2026-07-09：从 `epics.md` 拆分创建 Story 文件。
- 2026-07-09：status-registration-only 登记完成；before `Status: draft`，after `Status: done`。

## Dev Agent Record

### Agent Model Used

前序 10.x 子任务完成，本次仅做 status-registration-only 登记。

### Debug Log References

主线程验证命令：`python -m unittest discover -s tests -p "test_*.py"`；结果 334 tests OK，skipped=1。

### Completion Notes List

- 已实现参考回答、30 秒压缩版支持、考点刷新和下一步建议。
- 已实现薄弱回答优先重复回答或追问的推荐逻辑。
- 本次登记不修改源码、测试或规划文档。

### File List

前序实现文件由 10.x 子任务交付；本次 status-registration-only 只更新授权状态产物。

## QA Results

2026-07-09 status-registration-only：Done Eligibility（完成资格）为 `YES`。Allowed Status Transition：`draft -> done`（metadata catch-up，元数据追平）。P2 Disposition：无当前 Story 命中的未处置 P2；`PHASE-ISSUE-001` 保持 `OPEN -> OPEN`，非阻断。
