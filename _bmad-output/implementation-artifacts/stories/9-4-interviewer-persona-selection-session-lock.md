# Story 9-4: 面试官人设选择与会话锁定

Status: done

## Story

作为模拟面试用户，我想要在模拟开始前选择面试官人设，以便后续新会话能按我选择的风格出题和追问，但评分标准保持一致。

## Acceptance Criteria

1. Given 当前没有活跃模拟，When 用户输入 `/switch_mode`，Then CLI 展示默认综合型、强压迫式深挖、温和但高标准、先听完整回答再追问漏洞、结构化复盘型、业务影响力型。
2. 人设选择保存为后续新模拟默认值；活跃模拟中输入 `/switch_mode` 只能查看当前人设说明，不允许切换；历史会话继续时沿用该会话创建时的人设。

## Tasks/Subtasks

- [x] 在无活跃模拟时通过 `/switch_mode` 展示六类人设。
- [x] 保存所选人设为后续新模拟默认值。
- [x] 活跃模拟中只允许查看当前人设说明，不允许切换。
- [x] 继续历史会话时沿用会话创建时的人设。

## Dev Notes

- 来源：`_bmad-output/planning-artifacts/epics.md` Epic 9 / Story 9.4。
- 范围仅限面试官人设选择、默认值保存和会话锁定。
- 明确不做：岗位匹配评分、历史版本管理、搜索、加密、上传界面。

## Testing

- 验证无活跃模拟时 `/switch_mode` 展示六类人设并可保存默认值。
- 验证活跃模拟中 `/switch_mode` 不允许切换。
- 验证继续历史会话时使用原会话人设。

## Change Log

- 2026-07-09：从 `epics.md` 拆分创建 Story 文件。
- 2026-07-09：status-registration-only 登记完成；before `Status: draft`，after `Status: done`。

## Dev Agent Record

### Agent Model Used

前序 9.x 子任务完成，本次仅做 status-registration-only 登记。

### Debug Log References

主线程验证命令：`python -m unittest discover -s tests -p "test_*.py"`；结果 334 tests OK，skipped=1。

### Completion Notes List

- 已实现面试官人设选择、默认值保存和活跃会话锁定。
- 已实现历史会话继续时沿用创建时人设。
- 本次登记不修改源码、测试或规划文档。

### File List

前序实现文件由 9.x 子任务交付；本次 status-registration-only 只更新授权状态产物。

## QA Results

2026-07-09 status-registration-only：Done Eligibility（完成资格）为 `YES`。Allowed Status Transition：`draft -> done`（metadata catch-up，元数据追平）。P2 Disposition：无当前 Story 命中的未处置 P2；`PHASE-ISSUE-001` 保持 `OPEN -> OPEN`，非阻断。
