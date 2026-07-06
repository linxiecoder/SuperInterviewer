# Code Review：1-5-menu-actions-repair

- 审计对象：`_bmad-output/implementation-artifacts/stories/1-5-menu-actions-repair.md`
- 工作区：`D:\Code\SuperInterviewer`（分支 `codex-1-5-real-eventstore-regression`）
- baseline_commit：`cd2406c54f79506e7755e90b6ee36398391d8549`（= HEAD，Story frontmatter 自声明）
- 审计时间：2026-07-07 00:34（Asia/Shanghai）
- 审计模式：只读（本次审计未修改任何实现/测试/Story/台账/audit 文件；本报告为唯一产物）
- 审计员：bmad-code-review（单 reviewer 直接审计；runtime 改动仅 29 行，已逐条对权威契约源核对，无需 fan-out 子代理）
- diff 源：当前未提交工作区（`git diff HEAD`），按用户指定
- 触发背景：preflight `_bmad-output/implementation-artifacts/audits/preflight/1-5-menu-actions-repair-preflight-20260706-2319.md` 结论 `NO_GO`（唯一原因为 Story 已处 `review` 且实现已存在，非前置/边界/台账阻塞）；本审计按 preflight Execution Advice 直接审计未提交 diff 与 Story 一致性。

> 说明：工作区为混合未提交态——1-5 的 runtime 改动（`runtime.py`/`runtime_support.py`）与 7-2 的 P2-2 改动（`cli/session_loop.py` 的 `ParseError` 兜底 + `tests/test_session_interaction_loop_integration.py` +58 行）并存且均未提交。本审计仅把 1-5 归属范围内的改动（两个 runtime 文件 + 1-5 文书）作为审计对象；7-2 范围改动归属 7-2 re-review，不在本审计判定内。

---

## Verdict：PASS

Runtime `/menu allowed_actions` 状态级菜单修复**正确、最小、归属 1-5 follow-up**，与 FR-8 / C-18 / `allowed_actions[].action` 枚举 / renderer FR-8 模板逐状态一致；未引入 P0/P1；NF-1 / `SCOPE_VIOLATION_RUNTIME_MODIFICATION` 由归属剥离正确关闭（7-2 commit `cd2406c` 实测未触碰 `runtime/`）。

## Done Eligibility：YES

- P0 Count：0
- P1 Count：0
- P2 Count：5（均非阻塞 `review -> done`）
- Blocking Codes：无

## Allowed Status Transition：review -> done

条件：done-registration 前完成 P2-4（提交并按归属拆分 commit），并在登记时引用本审计 `PASS` / `Done Eligibility=YES` / `Allowed Status Transition=review -> done` 作为 `PHASE-ISSUE-001` 证据标准。

---

## P0：必须阻塞 done 的问题

无。

## P1：必须修复后才能 done 的问题

无。

## P2：可后续处理但需记录的问题

### P2-1：FR-8 引用缺行号

Story 正文 `_bmad-output/implementation-artifacts/stories/1-5-menu-actions-repair.md:15` 引用 `FR-8` 未给行号。权威源 `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/prd-rewritten-v2.1.md:191-193`。AC1 已枚举五状态、行为明确，不影响实现判断。

### P2-2：无 1-5 独立 focused test，但行为已被 7-2 集成测试直接断言

1-5 File List（`1-5-menu-actions-repair.md:70-75`）不含测试文件；`tests/test_*menu*.py` glob 无匹配。但 7-2 集成测试 `tests/test_session_interaction_loop_integration.py` 在本工作区已强化：通过 `_menu_view(runtime)` → `runtime.handle_raw_command(parse_raw_command("/menu"))` 直接断言五状态 `allowed_actions`——no_active=`(view_history, view_story_library, exit)`、in_progress=`IN_PROGRESS_MENU_ACTIONS`、pending_report=`PENDING_REPORT_MENU_ACTIONS`、completed=`COMPLETED_MENU_ACTIONS`、fact_conflict=`CONFLICT_MENU_ACTIONS=(handle_conflict, view_evidence, end_session)`。这关闭了 7-2 review P2-1 的测试保真度缺口。另 `tests/test_runtime_gap_repair.py:256-284` 已在 Runtime 层断言 no_active `allowed_actions`。结论：行为已充分验证，但测试归属挂在 7-2 文件下，1-5 无自有测试；与 Story Task 4「委托 7-2 集成测试观察、re-review 决定是否补独立 focused test」的显式 deferral 一致。

### P2-3：NF-1 触发源 FAIL re-review 未持久化

触发本 Story 的 7-2 最新 FAIL re-review（含 P1 `NF-1`）未在仓库持久化（fix report `7-2-nf-1-ownership-split-20260706-2248.md:17` 自述「本地仓库未发现」；本审计 grep `NF-1` 仅命中 1-5/7-2 文书与 preflight，无独立 re-review 文件）。属溯源缺口。对**本 Story** 的 review 证据无实质影响——1-5 正确性由直接 diff 审计 + 契约逐条核对 + 测试独立成立，不依赖该 FAIL 文本；该 FAIL 文本更关乎 7-2 re-review 证据链。

### P2-4：产物未提交 + 工作区混合 1-5/7-2 改动

1-5 Story 文件、fix report 为 untracked；`runtime.py`/`runtime_support.py` 改动未提交；且工作区同时含 7-2 的 `session_loop.py`/`test_session_interaction_loop_integration.py` 未提交改动。**不阻塞 review**（review 可直接审计未提交 diff，本审计已完成）；**阻塞 `review -> done` 登记**——登记前必须提交，且 commit 必须按归属拆分：1-5 commit = `runtime.py`+`runtime_support.py`+1-5 文书（story/fix/sprint/story-index）；7-2 commit = `session_loop.py`+test+7-2 文书。若不拆分，1-5 commit 会混入 7-2 范围文件，反噬 NF-1 归属剥离。

### P2-5：no_active 菜单动作双处定义，`_menu_actions(None)` 经 `/menu` 不可达

`handle_raw_command` 对无活跃会话短路到 `_no_active_view()`（`runtime.py:337-355`，硬编码 `[view_history, view_story_library, exit]`），不经过 `_view()`；故 `_menu_actions` 的 `case None` 分支（`runtime_support.py:157-158`）经公开 `/menu` 路径**不可达**（活跃会话 `lifecycle_state` 恒为 in_progress/pending_report/completed，不为 None）。两处输出目前一致，但需手工保持同步，是维护气味。非缺陷，防御性默认可接受。

---

## P2 Disposition

| P2 | 标题 | 分类 | 阻塞 review | 阻塞 done 登记 |
| --- | --- | --- | --- | --- |
| P2-1 | FR-8 引用缺行号 | `fix-during-status-registration` | 否 | 否 |
| P2-2 | 无 1-5 独立 focused test（行为已由 7-2 集成测试五状态直接断言） | `fix-before-done`（推荐，非阻塞；契合 Story Task 4 deferral） | 否 | 否 |
| P2-3 | NF-1 FAIL re-review 未持久化 | `fix-before-done`（推荐持久化以补全证据链；非阻塞 1-5） | 否 | 否 |
| P2-4 | 产物未提交 + 工作区混合 1-5/7-2 改动 | `fix-before-done`（登记前必做：提交 + 按归属拆分 commit） | 否 | **是**（登记前） |
| P2-5 | no_active 动作双处定义、`_menu_actions(None)` 不可达 | `fix-before-done`（可选清理；非阻塞） | 否 | 否 |

- 未分类 P2：无。
- `fix-during-status-registration`（P2-1）不阻塞 `Done Eligibility: YES`。
- `fix-before-done` 项中，仅 P2-4 为 done-registration 硬前置（提交 + 拆分）；P2-2/P2-3/P2-5 为推荐项，不阻塞。

---

## Correctness Evidence（修复正确性、最小性、归属）

### 最小性

`git diff HEAD -- superinterviewer/runtime/`：

- `runtime.py`：+1 import（`_menu_actions`）+ `_view()` 内把 `for action in _actions(decision)` 改为先按 `command_role=="read_only_menu"` 选择 `source_actions`（`_menu_actions(state.lifecycle_state, state.blocking_issue)` vs `_actions(decision)`）再迭代。共 8 行（`runtime.py:30,315-319`）。
- `runtime_support.py`：新增 `_menu_actions`（`runtime_support.py:153-168`）与 `_named_actions`（`:171-172`），插入在 `_actions` 与 `_next` 之间，未触碰任何既有函数。共 22 行。
- 无自然语言生成、无直接 `append_event`、无 CliViewModel 禁止字段、无 CLI/Agent/Storage 改动。最小且聚焦。

### 逐状态正确性

`_menu_actions` 输出 vs 权威源：

| 状态 | `_menu_actions` 输出 | FR-8 (prd:196-200) | C-18 (components.md:30) | renderer 模板 | 枚举合规 (mvp_execution_design.md:523) |
| --- | --- | --- | --- | --- | --- |
| `blocking_issue=fact_conflict` | `(handle_conflict, view_evidence, end_session)` | ✓ | ✓ | ✓ `renderer.py:46` | ✓ |
| `None`(no_active) | `(view_history, view_story_library, exit)` | ✓ | N/A | ✓ `renderer.py:53` | ✓ |
| `in_progress` | `(answer, follow_up, repeat_answer, select_coverage, end_session, exit)` | ✓ | N/A | ✓ `renderer.py:57` | ✓ |
| `pending_report` | `(view_history, generate_report, exit)` | ✓ | N/A | ✓ `renderer.py:59` | ✓ |
| `completed` | `(view_report, deposit_story, view_story_library, exit)` | ✓ | N/A | ✓ `renderer.py:63` | ✓ |

- 枚举核对：13 个动作全部落在 `allowed_actions[].action` 枚举内，无越界动作名。
- 语义取舍：`_actions(StateDecision.READ_ONLY)` 仍保留命令级 `[exit]` 语义（非 `/menu` 命令不变）；仅 `read_only_menu` 改用状态级集合——满足 AC2（不把状态级菜单动作扩散到提交/只读短路之外）。
- `fact_conflict` 优先于 `lifecycle_state` 匹配（`runtime_support.py:154-155`），与 C-18「存在 fact_conflict 时只展示处理冲突/查看证据/结束模拟」及 FA-INV-10 正交阻塞标记一致。
- `_view()` 调用 `self._command()` 安全：所有 `_view()` 调用路径均经 `handle_raw_command` → `route_command` 先行，`self._last_command` 必已设置。

---

## NF-1 / SCOPE_VIOLATION_RUNTIME_MODIFICATION 关闭判定：已关闭（归属剥离成立）

| 证据 | 结论 |
| --- | --- |
| `git show --stat cd2406c -- superinterviewer/runtime/` | **空**——7-2 commit 未触碰 `runtime/` |
| `git diff cd2406c --stat -- superinterviewer/runtime/` | 8+22 行改动**仅存于工作区**，可归 1-5 commit |
| 7-2 Story File List（`7-2-...md:235-239`） | 仅 `session_loop.py`/`renderer.py`/`test_cli_shell_fake_runtime.py`/`test_session_interaction_loop_integration.py` + 文书；**不含** runtime 文件 |
| 7-2 Story `:215` | 明确「7-2 排除范围：`runtime.py`、`runtime_support.py`」 |
| 7-2 Story `:208` | 记录 NF-1 按归属剥离转入 1-5-menu-actions-repair，不混入 7-2 code commit |
| 1-5 Story Dev Notes `:36-42` | 1-5 拥有 `runtime.py`/`runtime_support.py`，不拥有 CLI/test |
| fix report `7-2-nf-1-...2248.md:10` | `NF-1_CLOSED_BY_OWNERSHIP_TRANSFER` |

结论：NF-1 由归属剥离正确关闭——runtime 修复从未进入 7-2 commit，7-2 File List/Dev Notes 明确排除，1-5 follow-up 合法拥有 runtime 文件。**残留前置**：commit 尚未落盘（P2-4），git 级归属待提交拆分后坐实；paperwork 级关闭已自洽。

> 台账注：NF-1 **未**登记为 `PHASE-ISSUE-*` 条目（属 7-2 re-review 发现，非 phase-audit 来源），其关闭仅由 fix report + 7-2/1-5 Story Dev Notes 承载。这与本仓库实践一致（台账只跟 phase-audit P2），但意味着 NF-1 闭环无台账条目可引——若需更强溯源，可在台账 §4 追加一条 NF-1 转移记录（非阻塞）。

---

## Boundary Check（FA-INV-01~10）

| 不变量 | 结论 | 证据 |
| --- | --- | --- |
| FA-INV-01 Runtime 唯一 CONTROL_PLANE | 未违反 | 改动仅限 `runtime/`，无新控制面 |
| FA-INV-02 Runtime 唯一 STATE OWNER | 未违反 | `_menu_actions` 读取既有 `state.lifecycle_state`/`state.blocking_issue` 派生动作，不新增状态所有者 |
| FA-INV-03 Runtime 唯一 FLOW OWNER | 未违反 | `/menu` 只读展示，不改 flow 决策、不提交事件 |
| FA-INV-07 策略由 Runtime 强制 | 未违反 | 动作集合由 Runtime 派生，无 Reviewer/policy 参与 |
| FA-INV-09 events.jsonl 事实源 | 未违反 | 本 Story 不提交事件 |
| FA-INV-10 fact_conflict 正交阻塞 | 未违反 | `fact_conflict` 作正交分支（非第四态），与 C-18 一致 |

fake/stub/real：`_view()`/`_menu_actions` 为 real Runtime 产出，无 fake（与 Dev Notes `:46-47` 一致）。

---

## Test Evidence

| 命令 | 结果 |
| --- | --- |
| `python -B -m unittest tests.test_session_interaction_loop_integration tests.test_runtime_full_closed_loop tests.test_runtime_gap_repair -q` | Ran 24 tests — OK |
| `python -B -m unittest discover -s tests -p "test_*.py" -q` | Ran 225 tests — OK |
| `python -B -m superinterviewer.contracts.validate` | `ok=true`，`error_count=0` |

---

## Status Consistency

| 项 | 值 | 一致性 |
| --- | --- | --- |
| Story 正文 Status | `review`（`1-5-...md:7`） | — |
| `sprint-status.yaml` | `1-5-menu-actions-repair: review`（`:46`） | 与正文一致 ✓ |
| `story-index.md` | `1-5-menu-actions-repair = review`（`:45`） | 与正文一致 ✓ |
| Dev Agent Record | `Result: READY_FOR_REVIEW`（`1-5-...md:63`） | 与正文一致 ✓ |
| File List | `runtime.py`/`runtime_support.py` + 1-5 文书（`1-5-...md:70-75`） | 与实际 1-5 改动一致 ✓ |
| baseline_commit | `cd2406c` = HEAD | 一致 ✓ |
| 前置依赖 | `1-5-runtime-full-closed-loop=done`、`1-5-runtime-gap-repair=done` | 前置全部 done ✓ |

---

## Ledger Issue Review

| Issue ID | 归属 | 触发时机 | Story 处理 | 是否允许进 done | 台账建议 |
| --- | --- | --- | --- | --- | --- |
| `PHASE-ISSUE-001` | `PROCESS-GATE-ALL` | 每个 Story 的 `done registration` | Dev Agent Record 未声称关闭，仅要求登记时引用复审 `PASS`/`Done Eligibility=YES`/`Allowed Status Transition=review -> done` 证据标准 | 允许（本 review 已产出证据标准） | 保持 `OPEN`；done-registration 时引用本审计 `PASS`/`Done Eligibility=YES`/`Allowed Status Transition=review -> done` 作为 1-5 证据标准 |
| NF-1 / `SCOPE_VIOLATION_RUNTIME_MODIFICATION` | 7-2 re-review 发现（非台账条目） | 7-2 re-review | 由 fix report `NF-1_CLOSED_BY_OWNERSHIP_TRANSFER` + 1-5 Story 承接 | N/A（非台账条目） | 可选：台账 §4 追加 NF-1 转移记录以增强溯源（非阻塞） |

台账未发现归属 `1-5-menu-actions-repair` 的 `OPEN`/`IN_PROGRESS` 阻断 Issue（逐行核对 `phase-issue-ledger.md:24-53`）。

---

## Required Fixes

给修复/登记代理的最小清单（均非阻塞 `review -> done`，按 P2 分类执行）：

1. **P2-4（硬前置，登记前必做）**：提交并按归属拆分 commit——1-5 commit = `runtime.py`+`runtime_support.py`+1-5 Story+fix report+本 review report+1-5 status/index 同步；7-2 commit（另行）= `session_loop.py`+`test_session_interaction_loop_integration.py`+7-2 文书。**禁止把 7-2 范围文件并入 1-5 commit**。
2. **P2-1（`fix-during-status-registration`）**：补 `FR-8` 行号引用（`prd-rewritten-v2.1.md:191-193`）到 Story `:15`。
3. **P2-3（`fix-before-done`，推荐）**：持久化 7-2 最新 FAIL re-review（NF-1 来源）文本，或在台账 §4 追加 NF-1 转移记录。
4. **P2-2（`fix-before-done`，推荐）**：评估是否补 1-5 自有 Runtime focused test；当前 7-2 集成测试已直接断言五状态，行为不缺验证，契合 Story Task 4 deferral。
5. **P2-5（可选）**：清理 no_active 动作双处定义，或显式注释二者需同步。

---

## Status Registration Handoff

- Story Key：`1-5-menu-actions-repair`
- Review Verdict：**PASS**
- Done Eligibility：**YES**
- P0 Count：0 / P1 Count：0 / P2 Count：5
- Blocking Codes：无
- Allowed Status Transition：**review -> done**

登记前置确认：

- **P2-4（硬前置）**：提交并按归属拆分 commit（1-5 与 7-2 文件分离）。
- **`PHASE-ISSUE-001`（PROCESS-GATE-ALL，OPEN）**：本审计 `PASS`/`Done Eligibility=YES`/`Allowed Status Transition=review -> done` 即为 done-registration 应引用的证据标准；登记时在台账 `完成证据` 追加 1-5 条目并保持 Issue `OPEN`（跨 Story 门禁属性）。
- ledger 核对：无归属 1-5 的 `OPEN`/`IN_PROGRESS` 台账 Issue；`PHASE-ISSUE-001` 满足证据标准后非阻断。
- 推荐项（P2-1/P2-2/P2-3/P2-5）非阻塞，可在登记前或登记时一并处理。
