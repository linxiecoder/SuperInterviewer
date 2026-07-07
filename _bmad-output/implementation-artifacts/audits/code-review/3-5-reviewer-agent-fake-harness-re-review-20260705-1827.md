# 复审（Re-Review）— Story 3-5-reviewer-agent-fake-harness

> 只读复审（read-only）。本次复审未修改任何文件（除本报告外）。
> 工作区：`D:\Code\SuperInterviewer`
> 目标 Story：`_bmad-output/implementation-artifacts/stories/3-5-reviewer-agent-fake-harness.md`（Status: `review`）
> 原审计报告：`_bmad-output/implementation-artifacts/audits/code-review/3-5-reviewer-agent-fake-harness-review-20260705-1724.md`（Verdict: `CHANGES_REQUESTED`，P0=0，P1=2，Done Eligibility=NO）
> 修复报告：`_bmad-output/implementation-artifacts/audits/fixes/3-5-reviewer-agent-fake-harness-fix-20260705-1813.md`（Result: `READY_FOR_RE_REVIEW`）
> 复审时间：2026-07-05 18:27（Asia/Shanghai，+0800）
> 复审基线：`baseline_commit: cb6bbed9e6cf9230fa2ffd18f67d82003cf74087`（= HEAD；Story frontmatter），修复改动全部为工作树未提交状态。

## Verdict：PASS

依据硬性判定规则：原 2 个 P1 均已真实修复（见 Resolved Findings），新增红绿测试在旧代码上确实失败（见红绿验证），未引入新的 P0/P1（见 New Findings），P0=0、P1=0，故 `Verdict：PASS`。

## Done Eligibility：YES

依据硬性判定规则：P0=0 且 P1=0，`Done Eligibility：YES`。原 17 项 P2 全部保留并按原 disposition 处理，无 P2 因本轮修复升级为 P1，且无 P2 阻塞 done（disposition 分布与原审计一致）。

---

## 复审方法

本轮为聚焦复审，针对原审计 P1-1/P1-2 的修复进行逐项核对，并执行新增测试的红绿反向验证（推导旧代码行为以确认测试会在问题复现时失败）。复审覆盖：

1. 直读修复后的实现 `superinterviewer/agents/reviewer.py` 全文，与原审计引用行号逐行对照。
2. 直读新增/修改的测试 `tests/test_reviewer_agent_fake_harness.py`、`tests/test_reviewer_requirement.py`。
3. 直读修改的 fixture `feedback_pass.json`、`next_actions_pass.json`、`next_actions_block_state_mismatch.json`、`feedback_block_no_evidence.json`。
4. 反向推导旧代码（P1-1 的 `source_refs` 兜底分支、P1-2 的 `or not state_valid` 子句）在新增测试输入下的行为，确认测试确实会失败（红），以及在修复后通过（绿）。
5. 运行 `python -B -m unittest tests.test_reviewer_agent_fake_harness tests.test_reviewer_requirement -v`（11/11 OK）、全量回归 `python -B -m unittest discover -s tests -p "test_*.py" -q`（167/167 OK）、`python -B -m superinterviewer.contracts.validate`（`ok: true`）。
6. 核对 Story File List、Dev Agent Record、sprint-status、story-index 的一致性。
7. 复核原 17 项 P2 是否因本轮修复升级或恶化。

---

## Resolved Findings

### P1-1（AC 5 偏离）：空 `evidence_based_comments` + 非空 `source_refs` 被判 `accepted` — 已真实修复

**原问题**：`_feedback_has_evidence` 在 `evidence_based_comments` 为空时 `return bool(_source_refs(content))`，导致"空注释 + 非空 source_refs → 有证据 → accepted"，违反 AC 5 字面语义（空 `evidence_based_comments` 即应 `blocking_error` 标注"无证据引用"）。`feedback_pass.json` 亦完全缺失 `evidence_based_comments` 字段。

**修复验证（实现）**：`superinterviewer/agents/reviewer.py:205-209`
```python
def _feedback_has_evidence(content: JsonObject) -> bool:
    comments = _list(content.get("evidence_based_comments"))
    if not comments:
        return False            # ← 不再兜底 source_refs；空注释即无证据
    return all(bool(_source_refs(_object(comment))) for comment in comments)
```
触发处 `superinterviewer/agents/reviewer.py:113` `return not _feedback_has_evidence(content)`：空注释 → 返回 `False` → `not False`=`True` → "无证据引用" 触发 → `blocking_error`。✅ 修复正确，无 `source_refs` 兜底。

**修复验证（fixture）**：`superinterviewer/skills/fixtures/reviewer_requirements/cases/feedback_pass.json:11-19` 现含非空 `evidence_based_comments`，且每条 comment 绑定 2 条 `source_refs`，使 pass case 真正合法。`feedback_block_no_evidence.json:9-12` 仍为无 `evidence_based_comments` + `source_refs: []`，在修复后 `blocking_error` 路径仍正确触发。✅

**红绿反向验证**：新增测试 `tests/test_reviewer_agent_fake_harness.py:133-153` `test_feedback_when_comments_are_missing_blocks_even_with_source_refs`：
- 构造输入：取 `feedback_pass.json`（content 顶层 `source_refs` 非空，见 `feedback_pass.json:20-23`），从 content 中 `pop` 掉 `evidence_based_comments`，断言 `decision == "blocking_error"` 且 `issues` 含"无证据引用"。
- 旧代码行为：`_feedback_has_evidence` → 注释空 → `return bool(_source_refs(content))` → 非空 → `True` → "无证据引用" 不触发；其余 feedback 条件（岗位黑名单、隐藏思维链）未命中 → `issues=[]` → `policy_checks` 全 `True` → `decision="accepted"`。测试断言 `blocking_error` → **失败（红）**。✅
- 修复后行为：`_feedback_has_evidence` 返回 `False` → "无证据引用" 触发 → `blocking_error` → **通过（绿）**。✅

**fixture 防回归测试**：`tests/test_reviewer_agent_fake_harness.py:180-200` `test_feedback_pass_fixture_binds_each_comment_to_source_refs` 断言 pass fixture 的 `evidence_based_comments` 为非空 list 且每条 comment 的 `source_refs` 为非空 list。若有人回退 fixture（再次移除 `evidence_based_comments`），该测试 `self.fail`。✅

**结论**：P1-1 真实修复，红绿测试有效。

---

### P1-2（AC 7 偏离）：`next_actions` 把 `state_valid=False` 与 lifecycle 不匹配混为一谈，且 lifecycle 比较逻辑为死代码 — 已真实修复

**原问题**：`_next_actions_condition` 返回 `(current != "" and declared != "" and current != declared) or not _base_policy_checks(context)["state_valid"]`，第二个子句使 `state_valid=False` 无条件触发"与当前 lifecycle_state 不匹配"，错误归因；且 block fixture 无 `current_session_state`、`state_valid: false`，lifecycle 比较子句（`current != declared`）在整个测试套件中从未触发（死代码）。

**修复验证（实现）**：`superinterviewer/agents/reviewer.py:134-141`
```python
def _next_actions_condition(condition: str, content: JsonObject, context: ReviewContext) -> bool:
    match condition:
        case "与当前 lifecycle_state 不匹配":
            current = _current_session_field(context, "lifecycle_state")
            declared = _first_string(content, ("applicable_lifecycle_state", "lifecycle_state"))
            return current != "" and declared != "" and current != declared   # ← 已移除 `or not state_valid` 子句
        case _:
            return False
```
✅ `or not _base_policy_checks(context)["state_valid"]` 子句已移除。lifecycle 不匹配现仅由 `current_session_state.lifecycle_state` 与 content 声明状态真实不一致触发。`state_valid=False` 不再被误标为 lifecycle 不匹配；它仍会经 `review()` 的 `else` 分支产出独立的 `blocking_error` + "policy_checks 未通过" 标签（`reviewer.py:43-47`），与原审计建议"归入 `policy_checks 未通过`，不与 lifecycle 不匹配混同"一致。

**修复验证（fixture）**：
- `next_actions_block_state_mismatch.json:10,17,20`：content `lifecycle_state: "in_progress"`，`current_session_state.lifecycle_state: "completed"`（真实不一致），`policy_checks.state_valid: true`（从原 `false` 改为 `true`，使 block 完全由 lifecycle 不匹配触发，而非 policy 失败）。✅
- `next_actions_pass.json:10,17`：content `lifecycle_state: "in_progress"`，新增 `current_session_state.lifecycle_state: "in_progress"`（真实匹配），使 pass case 真正走过 lifecycle 匹配路径。✅

lifecycle 比较逻辑（`current != declared`）现已被 block case（不一致→触发）与 pass case（一致→不触发）双向覆盖，不再是死代码。✅

**红绿反向验证**：新增测试 `tests/test_reviewer_agent_fake_harness.py:155-178` `test_next_actions_when_state_policy_fails_without_lifecycle_mismatch_does_not_report_mismatch`：
- 构造输入：取 `next_actions_pass.json`（content `lifecycle_state="in_progress"`），设 `current_session_state.lifecycle_state="in_progress"`（匹配），设 `policy_checks.state_valid=False`，断言 `decision=="blocking_error"`、`issues` **不含**"与当前 `lifecycle_state` 不匹配"、**含**"policy_checks 未通过"。
- 旧代码行为：`_next_actions_condition` → `current="in_progress", declared="in_progress"` → `current != declared`=`False`；`or not state_valid` → `or not False` → `or True` → `True` → "与当前 lifecycle_state 不匹配" 触发并写入 `issues`。测试断言 `assertNotIn("与当前 `lifecycle_state` 不匹配", ...)` → **失败（红）**。✅
- 修复后行为：`_next_actions_condition` 仅返回 `current != declared`=`False` → 不触发；`state_valid=False` 经 `review()` else 分支 → `blocking_error` + "policy_checks 未通过"。测试三断言全过 → **通过（绿）**。✅

**6-2 回归适配验证**：`tests/test_reviewer_requirement.py:43-44` 将 `current_session_state` 声明为可选 review_context 字段（`OPTIONAL_REVIEW_CONTEXT_KEYS`）；`tests/test_reviewer_requirement.py:99-100` 将"blocking fixture 必须有 policy_checks=false"收窄到 `triggered_condition != "与当前 `lifecycle_state` 不匹配"` 的场景。该适配与 block fixture 改动（lifecycle mismatch 为纯语义阻塞、`policy_checks` 全 `true`）一致，未削弱 6-2 契约：pass case 仍断言全 `policy_checks=true`（`:83`），block case 仍断言 `triggered_condition ∈ requirement.blocking_conditions`（`:98`）。✅ 全量回归 167/167 通过。

**结论**：P1-2 真实修复，红绿测试有效，lifecycle 比较逻辑已活化。

---

## New Findings

**P0：无。**

**P1：无。**

本轮修复仅触及 `_feedback_has_evidence`（`reviewer.py:205-209`）、`_next_actions_condition`（`reviewer.py:134-141`）、3 个 fixture、2 个测试文件，改动范围最小（`git diff --stat`：4 个 tracked 文件 +21/-6；`reviewer.py`/`test_reviewer_agent_fake_harness.py` 为 untracked 新文件，已在原审计纳入）。逐项核查未引入新 P0/P1：

- `_feedback_has_evidence` 改动仅影响 feedback 类型"无证据引用"判定，无其他调用方；未导致任何原 accepted 路径错误翻转（`feedback_pass.json` 已同步补齐 `evidence_based_comments`，`feedback_block_no_evidence.json` 仍正确 block）。
- `_next_actions_condition` 移除 `or not state_valid` 子句后，`state_valid=False` 仍由 `review()` else 分支捕获为 `blocking_error`（仅标签从"与当前 lifecycle_state 不匹配"改为"policy_checks 未通过"，更准确）；不存在"原 block → 现 accepted"的错误翻转。`schema_valid=False` + `state_valid=False` 同时存在时返回 `retryable_error`（AC 10 正确语义，schema mismatch 应 retryable），非回归。
- fixture 改动未破坏 6-2 契约（全量回归 167/167、`test_reviewer_requirement` 4/4 通过）。
- 控制边界保持：`reviewer.py:10-13` 仍无 `superinterviewer.runtime`/`storage`/`tools` import；`review()` 仍为纯函数，不提交事件、不写状态（AST 扫描测试 `tests/test_reviewer_agent_fake_harness.py:220-237` 通过）。
- 原 17 项 P2 均未因本轮修复升级为 P1，亦未恶化（见下节）。

---

## 完整性核对

### Story File List 完整性

Story File List（`3-5-reviewer-agent-fake-harness.md:236-247`）共 10 项，与工作树状态逐一核对：

| File List 条目 | 工作树状态 | 一致性 |
| --- | --- | --- |
| `_bmad-output/implementation-artifacts/sprint-status.yaml` | M（`3-5: review`） | ✓ |
| `_bmad-output/implementation-artifacts/stories/3-5-reviewer-agent-fake-harness.md` | M | ✓ |
| `superinterviewer/agents/reviewer.py` | ??（untracked，新增） | ✓ |
| `superinterviewer/skills/fixtures/reviewer_requirements/cases/conflict_pass.json` | M（原实现期修改，本轮未动） | ✓ |
| `superinterviewer/skills/fixtures/reviewer_requirements/cases/feedback_pass.json` | M（本轮 P1-1 修复） | ✓ |
| `superinterviewer/skills/fixtures/reviewer_requirements/cases/next_actions_pass.json` | M（本轮 P1-2 修复） | ✓ |
| `superinterviewer/skills/fixtures/reviewer_requirements/cases/next_actions_block_state_mismatch.json` | M（本轮 P1-2 修复） | ✓ |
| `tests/test_reviewer_agent_fake_harness.py` | ??（untracked，新增） | ✓ |
| `tests/test_reviewer_requirement.py` | M（本轮 6-2 回归适配） | ✓ |
| `_bmad-output/implementation-artifacts/audits/fixes/3-5-reviewer-agent-fake-harness-fix-20260705-1813.md` | 新增 | ✓ |

修复报告"Files Changed"列出 8 项（不含 `sprint-status.yaml`、`conflict_pass.json`、原 Story 改动），与本轮 P1 修复实际触及范围一致；File List 为 Story 累计清单，含原实现产物，二者无矛盾。✅

### Dev Agent Record 完整性

`3-5-reviewer-agent-fake-harness.md:197-252` Dev Agent Record 齐备：

- **Agent Model Used**（`:201`）：`GPT-5 Codex`。✓
- **Debug Log References**（`:203-220`）：含原实现 Red/Green（`:209-210`）与本轮 P1 修复 Red/Green（`:216-219`），记录"先失败 3 项"与修复后"11/11 通过、167/167 通过"。✓
- **Completion Notes List**（`:222-234`）：逐条记录 P1-1（`:230`）、P1-2（`:231`）修复内容、6-2 回归适配（未单独列但 Debug Log `:218` 覆盖）、控制边界保持、Verification 命令与结果。✓
- **File List**（`:236-247`）：完整（见上）。✓
- **Change Log**（`:249-252`）：两行，分别记录原实现推进到 `review`、P1 修复后保持 `review`。✓
- **Review Follow-ups**（`:80-83`）：P1-1、P1-2 均已 `[x]` 勾选并附修复说明。✓

### 测试证据完整性

| 命令 | 结果 | 与修复报告一致性 |
| --- | --- | --- |
| `python -B -m unittest tests.test_reviewer_agent_fake_harness tests.test_reviewer_requirement -v` | 11/11 OK（0.041s） | ✓（修复报告称 11/11） |
| `python -B -m unittest discover -s tests -p "test_*.py" -q` | 167/167 OK（1.729s） | ✓（修复报告称 167/167） |
| `python -B -m superinterviewer.contracts.validate` | `ok: true`（全部 fixture `matched: true`） | ✓（修复报告称 `ok=true`） |

> 注：`validate` 输出中 `"summary must be a non-empty string"` 来自负向测试 fixture `cli_view_model/invalid_source_ref_missing_summary.json`（`expected: "rejected"`，`actual: "rejected"`，`matched: true`），属预期拒绝路径，非缺陷。

### sprint-status 一致性

- `_bmad-output/implementation-artifacts/sprint-status.yaml:56`：`3-5-reviewer-agent-fake-harness: review`。✓ 仍为 `review`，未提前 `done`。
- Story 正文 `Status:`（`3-5-reviewer-agent-fake-harness.md:7`）：`review`。✓
- `story-index.md:48`：`3-5` 仍为 `ready-for-dev`（快照滞后，原审计 P2-4，disposition=`fix-during-status-registration`，本轮按修复报告未处理，不阻塞 done）。

sprint-status 当前仍为 `review`，未提前 `done`，符合复审要求。✅

---

## 原 P2 复核（17 项，全部保留，无升级）

本轮 P1 修复未触及原 P2 对应代码路径（P2-9 `_question_answer_count:300-302`、P2-10 `_resolution_missing_impact:219-221`、P2-13 `review():39-47`、P2-17 `_policy_checks:185-186` 等均未改动），逐项确认无 P2 因修复升级为 P1，亦无恶化。disposition 分布与原审计一致：

- `fix-during-status-registration`（2 项）：P2-4（story-index 滞后）、P2-5（conflict_pass.json 跨 Story 修正说明）。
- `fix-before-integration`（3 项）：P2-1（1-5 集成用桩）、P2-2（tool_result 静默 accepted）、P2-3（skill 参数被忽略）。
- `fix-before-wave-closeout`（6 项）：P2-6、P2-9、P2-10、P2-12、P2-13、P2-17。
- `defer`（6 项）：P2-7、P2-8、P2-11、P2-14、P2-15、P2-16。

无 `fix-before-next-story`（3-6/3-7 为生成型 Agent，不消费 `ReviewerHarness`，不依赖本轮改动产物）。无 `BLOCKED_P2_TRIAGE_OR_FIX_REQUIRED`。

---

## Ledger Issue 复核

- **PHASE-ISSUE-018**（归属 3-5）：三态可观察样例（`tests/test_reviewer_agent_fake_harness.py:92,105,129`）与阻塞原因呈现方式（issues/required_changes，Dev Agent Record `:227`）齐备，本轮 P1 修复未改变该结论。建议 `OPEN -> RESOLVED_PENDING_REVIEW`（与原审计建议一致），本轮 PASS 后可关闭当前 Story 阻断。
- **PHASE-ISSUE-001**（PROCESS-GATE-ALL）：保持 `OPEN`，目标阶段为 done-registration。
- **PHASE-ISSUE-024/025**（TRANSFERRED）：3-5 范围内证据（无 runtime/storage/tools import、纯函数、source_refs 处理、未改 storage）保持，维持 `TRANSFERRED`。

台账问题均不阻塞 done。

---

## Status Registration Handoff

- **Story Key**：`3-5-reviewer-agent-fake-harness`
- **Re-Review Verdict**：`PASS`
- **Done Eligibility**：`YES`
- **P0 Count**：0
- **P1 Count**：0
- **New P0/P1**：无
- **P2 Count**：17（全部保留，disposition 不变）
- **Allowed Status Transition**：`review -> done`（满足"Verdict=PASS 且 Done Eligibility=YES 且 P0=0 且 P1=0"硬性条件）
- **sprint-status 当前状态**：`review`（未提前 `done`，符合复审只读要求）
- **status-registration 须附带处理**：P2-4（更新 `story-index.md:48` 为 `done`）、P2-5（在 done-registration 记录"6-2 `conflict_pass.json` 已由 3-5 修正：移除 pass case 的 `blocking_issue`，改为 `conflict_items`+`resolution_options`"）。

> 依据用户复审要求：只有 `Verdict：PASS` 且 `Done Eligibility：YES` 才允许进入状态登记。本轮满足该条件，可进入 done-registration。状态登记为独立后续步骤，本次复审未修改 sprint-status 或 Story Status。

---

## 复审结论

Story `3-5-reviewer-agent-fake-harness` 的两个 P1 均已真实修复：

1. **P1-1（AC 5）**：`_feedback_has_evidence` 移除 `source_refs` 兜底，空 `evidence_based_comments` 现正确触发 `blocking_error`；`feedback_pass.json` 补齐带 `source_refs` 的 evidence comments；新增红绿测试 `test_feedback_when_comments_are_missing_blocks_even_with_source_refs` 在旧代码失败、新代码通过。
2. **P1-2（AC 7）**：`_next_actions_condition` 移除 `or not state_valid` 子句，lifecycle 不匹配仅由真实状态不一致触发；`next_actions` pass/block fixture 显式携带匹配/不匹配的 `current_session_state.lifecycle_state`，lifecycle 比较逻辑已活化；新增红绿测试 `test_next_actions_when_state_policy_fails_without_lifecycle_mismatch_does_not_report_mismatch` 在旧代码失败、新代码通过。

未引入新的 P0/P1；Story File List、Dev Agent Record、测试证据完整；sprint-status 仍为 `review`，未提前 `done`；原 17 项 P2 全部保留且未升级。

`Verdict：PASS`，`Done Eligibility：YES`，`Allowed Status Transition：review -> done`，可进入状态登记。
