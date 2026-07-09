# Story 8-4: CLI 选择式创建模拟会话并生成第一题

Status: done

## Story

作为本地 CLI 用户，我想要通过编号选择简历、岗位和 persona（面试官人设）创建模拟，以便不需要记复杂参数也能开始一次可追溯的模拟面试。

## Acceptance Criteria

1. Given 至少存在一份有效简历和一个有效岗位，When 用户从 CLI 菜单选择创建新模拟，Then CLI 依次展示简历列表、岗位列表和 persona 列表，persona 第一版固定为 `backend`、`system-design`、`behavioral`。
2. 创建成功后 `session_created` 保存 `resume_id`、`job_id`、`persona_id`，生成唯一会话标识、初始考点分布和第一题。

## Tasks/Subtasks

- [x] 在 CLI 菜单提供创建新模拟入口。
- [x] 按编号依次展示并选择有效简历、有效岗位和固定 persona 列表。
- [x] 创建会话时在 `session_created` 保存 `resume_id`、`job_id`、`persona_id`。
- [x] 创建成功后生成唯一会话标识、初始考点分布和第一题。

## Dev Notes

- 来源：`_bmad-output/planning-artifacts/epics.md` Epic 8 / Story 8.4。
- persona 第一版仅固定为 `backend`、`system-design`、`behavioral`。
- 明确不做：岗位匹配评分、历史版本管理、搜索、加密、上传界面。

## Testing

- 验证无有效简历或岗位时不能进入成功创建路径。
- 验证 CLI 按顺序展示简历、岗位和固定 persona 列表。
- 验证创建成功后保存三个选择 ID，并生成会话标识、初始考点分布和第一题。

## Change Log

- 2026-07-09：从 `epics.md` 拆分创建 Story 文件。

## Dev Agent Record

### Agent Model Used

Codex

### Debug Log References

无。

### Completion Notes List

- CLI 启动后展示工作台菜单，输入 `1` 进入编号选择流程。
- persona 第一版固定为 `backend`、`system-design`、`behavioral`。
- 编号创建生成唯一 session_id、初始 coverage，并触发 `WriterAgent` 生成第一题。
- CLI loop 保存活跃 session_id，后续 `/answer`、`/done` 等命令会继续写入同一个会话。

### File List

- `superinterviewer/__main__.py`
- `superinterviewer/cli/session_loop.py`
- `superinterviewer/runtime/runtime.py`
- `superinterviewer/runtime/runtime_support.py`
- `superinterviewer/storage/state_rebuilder.py`
- `tests/test_session_interaction_loop_integration.py`

## QA Results

PASS。合并评审见 `_bmad-output/implementation-artifacts/audits/code-review/8-1-8-4-local-markdown-library-review-20260709.md`。

状态登记：2026-07-09 status-registration-only 已基于合并评审的 `PASS` / `Done Eligibility: YES` / `Allowed Status Transition: review -> done` 完成登记；before `Status: review`，after `Status: done`。
