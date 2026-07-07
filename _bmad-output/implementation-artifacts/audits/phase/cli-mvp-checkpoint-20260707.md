# CLI/MVP 阶段人工验收 Checkpoint（2026-07-07）

> 范围：7-1 / 7-2 / 7-3 完成后，CLI 是否已具备"可人工体验的最小闭环"。
> 性质：人工验收 checkpoint，非代码审查、非 Story review 重做。
> 模式：read-only。未修改产品代码、测试、Story、`sprint-status.yaml`、`story-index.md`、`phase-issue-ledger.md`；本报告为本次唯一新增文件。

## 元信息

- 验收分支：`codex-1-5-real-eventstore-regression`
- Git preflight：`git status --short` 干净（无 dirty）；`git log --oneline -n 5` 显示 7-3 产物已提交（`212e2e3 docs(phase): register 7-3 review-to-done artifacts`、`b3344b1 story(7-3-...): implement reviewed changes`）。未触发 `CHECKPOINT_BLOCKED_DIRTY_7_3_ARTIFACTS`。
- 状态核对：`sprint-status.yaml` 中 `7-1=done`、`7-2=done`、`7-3=done`；`3-8-real-model-harness-integration=blocked`（本次未变更）；`3-6-report-agent-fake-harness=ready-for-dev`。`PHASE-ISSUE-001`（PROCESS-GATE-ALL）保持 `OPEN`，非阻断。
- 验收方式：真实 `python -m superinterviewer` 进程 + 管道 stdin（非 `StringIO` 喂入、非 test factory），workspace 全部位于系统 temp 目录（`C:/Users/Administrator/AppData/Local/Temp/si-cli-qa-ws-*`），未污染仓库工作区。
- CLI 契约确认来源：`superinterviewer/__main__.py`、`superinterviewer/cli/session_loop.py`、`superinterviewer/cli/parser.py` 与 `python -m superinterviewer --help`，未猜测命令。

## Checkpoint Verdict

`CONDITIONAL_GO`

主闭环完整可用，但存在用户可见的轻微文案/UX 问题（原始内部 token 泄漏到界面），不阻断继续 `3-6-report-agent-fake-harness`。

## Human Acceptance Summary

1. **CLI 可启动**：`python -m superinterviewer --workspace <path>` 正常进入交互循环；`--help` 可用；未传 `--workspace` 时默认 `cwd/.superinterviewer-workspace` 并在启动时打印 `Workspace:` 与默认说明（`__main__.py:146-162` + 单测 `test_default_workspace_is_named_child_and_announced` 覆盖；为避免在仓库 cwd 落地 dirty 目录，未在仓库内实测默认路径）。
2. **闭环可跑通**：`create → /answer → 多行 → /send → /menu → /done → generate report → /exit` 一次跑完，退出码 0，最终 `state.json.lifecycle_state=completed`。
3. **多行回答提交真实可用**：`/answer` 进入收集态并提示；逐行记录；`/send` 把多行按 `\n` 连接成**单个** `RawCommand(intent=submit_answer)`，`answer_text` 原文完整落盘（实测 `"第一行回答\n第二行回答"`，无 `\r`/无清洗/无摘要）。
4. **`/cancel` 真实无副作用**：取消后 `events.jsonl` 只有 `session_created`，**无** `answer_submitted`；state 停在 `in_progress`、`last_sequence=1`。
5. **收集态边界可理解**：收集态下误输入 `/menu`、`/exit` 不会退出循环、不会误提交，统一提示"回答收集中：请先 /send 提交或 /cancel 取消。"；普通态 `ParseError` 输出"输入无法识别: ..."并续跑（不崩溃、不退出）。
6. **事件/状态可观察且一致**：完整闭环产出 `session_created → answer_submitted → feedback_generated → session_ended → report_generated` 共 5 事件，`state.json` 为 `completed`、`last_sequence=5`、`last_event_id` 与末事件一致（重建一致）。
7. **无活跃会话只读视图不崩溃**：空 workspace 下 `/menu` 显示"当前没有活跃模拟"菜单（开始新模拟 / 继续历史 / 故事库 / 退出），`/exit` 干净退出，无任何事件落盘。
8. **仍是 fake harness**：评分/证据/报告内容均为 fake（`score=82`、`evidence=["fake_evidence"]`、`summary="fake_source_summary"`）；`3-8` 真实模型仍 `blocked`，本 checkpoint 不验收内容质量。

## Manual Steps Replayed

> 以下三组序列均由本验收实际执行（真实 `python -m` 进程）。建议人工验收者亲自重跑 Run A 与 Run B。

### Run A — 完整闭环（workspace: `si-cli-qa-ws-a`）

```text
python -m superinterviewer --workspace <tmp-ws>
resume_001 job_001 backend
/answer
第一行回答
第二行回答
/send
/menu
/done
generate report
/exit
```

### Run B — 取消 + 收集态误输入 + 非法输入续跑（workspace: `si-cli-qa-ws-b`）

```text
resume_001 job_001 backend
/answer
第一行A
/menu
/exit
第二行B
/cancel
/menu
garbage xyz
/exit
```

### Run C — 无活跃会话只读视图（workspace: `si-cli-qa-ws-c`）

```text
python -m superinterviewer --workspace <empty-ws>
/menu
/exit
```

## Observed Behavior

### Run A（完整闭环）

- 启动打印 `Workspace: C:\...\si-cli-qa-ws-a`。
- `resume_001 job_001 backend` → 渲染 `SuperInterviewer CLI` 菜单（`当前分析: 暂无评分`，动作含 `回答当前问题: runtime_allowed`、`结束模拟`、`退出`），即 `in_progress`。
- `/answer` → `进入回答收集，输入 /send 提交、/cancel 取消。`
- `第一行回答` → `已记录回答第 1 行。`；`第二行回答` → `已记录回答第 2 行。`
- `/send` → 再次渲染 `in_progress` 菜单；事件落盘 `answer_submitted`（`answer_text="第一行回答\n第二行回答"`）+ `feedback_generated`（`score=82`）。
- `/menu` → 渲染 `in_progress` 菜单，`消息: runtime_short_circuit`。
- `/done` → 渲染 `pending_report` 菜单（仅 `查看历史 / 生成报告 / 退出`）；事件 `session_ended`。
- `generate report` → 渲染 `completed` 菜单（`故事沉淀候选: 0` + `查看报告 / 沉淀故事 / 查看故事库 / 退出`）；事件 `report_generated`。
- `/exit` → 渲染 `completed` 只读视图后退出，退出码 0。
- `events.jsonl` 事件类型序列：`session_created, answer_submitted, feedback_generated, session_ended, report_generated`。
- `state.json`：`lifecycle_state=completed`、`last_sequence=5`、`report.status=generated`。

### Run B（取消 + 边界）

- `resume_001 job_001 backend` → `in_progress` 菜单。
- `/answer` → 进入收集；`第一行A` → `已记录回答第 1 行。`
- `/menu`（收集态）→ `回答收集中：请先 /send 提交或 /cancel 取消。`（未退出收集态）。
- `/exit`（收集态）→ 同上提示（**未退出循环**，符合 7-3 P2-2 决策）。
- `第二行B` → `已记录回答第 2 行。`
- `/cancel` → `已取消回答收集。`
- `/menu`（普通态）→ `in_progress` 菜单。
- `garbage xyz` → `输入无法识别: unsupported CLI input: garbage xyz`（续跑，未退出）。
- `/exit` → 退出，退出码 0。
- `events.jsonl`：仅 `session_created`（**无** `answer_submitted`）。
- `state.json`：`lifecycle_state=in_progress`、`last_sequence=1`。

### Run C（无活跃会话）

- `/menu` → `消息: 当前没有活跃模拟。` + 无活跃菜单（`开始新模拟 / 继续进行中的历史模拟 / 查看故事库 / 退出`），未崩溃。
- `/exit` → 再次渲染无活跃视图后退出，退出码 0。
- workspace 无 `sessions/` 目录、无事件落盘。

## User-Visible Issues

> 仅列人类可感知问题；均不阻断主闭环与 `3-6`。

1. **原始内部 token 泄漏到用户界面**：`/menu`、`/exit` 等只读命令渲染出 `消息: runtime_short_circuit`、`退出: runtime_read_only`、`继续进行中的历史模拟: runtime_no_active_session`、`查看故事库: runtime_no_active_session`、`回答当前问题: runtime_allowed` 等。这些是 runtime / fake harness 层的机器 token，对人类无意义。来源为 runtime 层（1-5）与 fake harness，**非 7-3 CLI 引入**；CLI 按 7-1 AC14 原样渲染 `CliViewModel.message`。属轻微文案/UX，建议作为 follow-up 登记到台账（归属 runtime/fake harness 层）。
2. **提交回答后 `当前分析: 暂无评分`**：`feedback_generated` 事件含 `score=82`，但 `CliViewModel.feedback_summary` 未被 fake harness 填充，菜单仍显示"暂无评分"。fake harness 内容缺口（`6-3`~`6-6` + `3-8` 轨道），非 CLI 缺陷，不阻断。
3. **无法通过键入命令恢复/查看已有会话**：parser 仅 7 类意图，无 `resume`/`view_history` token；历史会话只能通过新建会话或直接读 `events.jsonl`/`state.json` 间接观察。已知 CLI 范围限制（非 7-3 回归），不影响 `3-6`。

## Not Covered

- **fake harness 内容质量**：评分、点评、追问、报告正文均为 fake（`fake_evidence`、`fake_source_summary`、固定 `score=82`）。
- **`3-8` 真实模型接入**：仍 `blocked`，本次未变更、未声称已解除。
- **`6-3`~`6-9` Skill 内容定义**：仍 `ready-for-dev`，内容质量不在本次验收范围。
- **`report.md` 真实内容质量**：`report_generated` 事件已落盘 `path=sessions/session_001/report.md`，但其正文为 fake harness 产出，未验收。
- **默认 workspace 实地落盘**：为避免在仓库 cwd 产生 dirty 目录，默认路径仅由代码 + 单测确认，未在仓库内实测。

## Next Recommended Story

`CONDITIONAL_GO` → **可继续 `3-6-report-agent-fake-harness`**。

建议把"原始 token 泄漏到 UI"（`runtime_short_circuit` / `runtime_read_only` / `runtime_no_active_session` / `runtime_allowed` 等）作为非阻断 follow-up 登记到 `phase-issue-ledger.md`，归属 runtime / fake harness 层（不归属 7-3，不回滚 7-1/7-2/7-3 的 `done`），可在 `3-6` 或后续 Runtime 体验 Story 中收敛。

## 人工验收最应该亲自看的 3 个点

1. **跑一遍完整闭环**：`python -m superinterviewer --workspace ./tmp-ws`，依次输入 `resume_001 job_001 backend` → `/answer` → 两行文本 → `/send` → `/menu` → `/done` → `generate report` → `/exit`，确认能跑到底并达到 `completed`（看终端输出与 `state.json`）。
2. **跑 `/cancel` 路径并核对事件**：同样新建会话后 `/answer` → 输入一行 → `/cancel` → `/exit`，然后打开 `<ws>/sessions/session_001/events.jsonl`，确认**只有** `session_created`、**没有** `answer_submitted`。
3. **直观感受 `消息: runtime_short_circuit` 等 token 是否可接受作为 MVP 体验**：这是 `GO` 与 `CONDITIONAL_GO` 的分界点；若产品可接受"机器 token 暂时透出"，则可视作 `GO`，否则按 follow-up 收敛后再升 GO。
