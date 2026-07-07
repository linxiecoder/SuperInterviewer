# Code Review — Story 3-5-reviewer-agent-fake-harness

> 只读审计（read-only）。本次审计未修改任何文件。
> 工作区：`D:\Code\SuperInterviewer`
> 目标 Story：`_bmad-output/implementation-artifacts/stories/3-5-reviewer-agent-fake-harness.md`（Status: `review`）
> 审计时间：2026-07-05 17:24（Asia/Shanghai）
> 审计基线：`baseline_commit: cb6bbed9e6cf9230fa2ffd18f67d82003cf74087`（= HEAD；Story frontmatter）
> 审计范围（File List，story:222-228）：
> - `superinterviewer/agents/reviewer.py`（新增，untracked）
> - `tests/test_reviewer_agent_fake_harness.py`（新增，untracked）
> - `superinterviewer/skills/fixtures/reviewer_requirements/cases/conflict_pass.json`（修改）
> - `_bmad-output/implementation-artifacts/sprint-status.yaml`（修改：3-5 → review）
> - `_bmad-output/implementation-artifacts/stories/3-5-reviewer-agent-fake-harness.md`（修改）

## 审计方法与子代理执行情况

本次审计启动 6 个并行对抗式审查子代理（Blind Hunter / Acceptance Auditor / Edge Case Hunter / Boundary & FA-INV / Test Quality & Regression / Ledger & Status）。其中 **Blind Hunter、Acceptance Auditor 两个层成功返回**；**Edge Case Hunter、Boundary & FA-INV、Test Quality & Regression、Ledger & Status 四个层在 launch 后丢失**（`TaskOutput` 返回 "No task found"），记入 `{failed_layers}`。

为补偿丢失的四个层，主审计代理对它们负责的维度进行了直接验证：
- **Edge Case**：直接读取全部 12 个 case fixture + 7 个 requirement 声明，并构造边界输入推理（见下文 P2 证据）。
- **Boundary / FA-INV**：直接核对 `reviewer.py` 全部 import、`review()` 函数体、`fake_harness.py` 桩、1-5 集成测试 import（`tests/test_runtime_full_closed_loop.py:10,163,215`），并复用 preflight 的 FA-INV-01~10 矩阵。
- **Test Quality & Regression**：直接运行 `python -B -m unittest discover -s tests -p "test_*.py" -q`（164/164 OK）、`tests.test_reviewer_agent_fake_harness tests.test_reviewer_requirement -v`（8/8 OK），并核对 `conflict_pass.json` 改动对 6-2 回归的影响。
- **Ledger & Status**：直接读取 `phase-issue-ledger.md` 中 PHASE-ISSUE-018/001/024/025 的台账行与处理记录。

主审计代理的直接验证与两个成功子代理的发现相互印证，结论一致。下文所有证据均使用 `file_path:line_number`。

---

## Verdict：CHANGES_REQUESTED

依据硬性判定规则：存在 2 个 P1（无 P0），`Verdict` 必须为 `CHANGES_REQUESTED` 或 `BLOCKED`。两个 P1 均为可修复的 AC 偏离（非结构性破坏），故定为 `CHANGES_REQUESTED`。

## Done Eligibility：NO

依据硬性判定规则：有任何 P0 或 P1，`Done Eligibility` 必须为 `NO`。

## Done Blockers

- `BLOCKED_AC5_EVIDENCE_DEVIATION`（P1-1）
- `BLOCKED_AC7_STATE_VALID_CONFLATION`（P1-2）

---

## P0：必须阻塞 done 的问题

无。

## P1：必须修复后才能 done 的问题

### P1-1（AC 5 偏离）：空 `evidence_based_comments` + 非空 `source_refs` 被判 `accepted`，违反 AC 5 字面语义

**AC 5（story:28）**："`draft.content.evidence_based_comments` 为空或其中存在未关联 `source_refs` 的条目 -> `blocking_error`，标注'无证据引用'。"

**实现（`superinterviewer/agents/reviewer.py:205-209`）**：
```python
def _feedback_has_evidence(content: JsonObject) -> bool:
    comments = _list(content.get("evidence_based_comments"))
    if not comments:
        return bool(_source_refs(content))   # ← 空注释 + 非空 source_refs → 返回 True（有证据）
    return all(bool(_source_refs(_object(comment))) for comment in comments)
```
触发条件为 `not _feedback_has_evidence(content)`（`reviewer.py:113`）。当 `evidence_based_comments` 为空/缺失但 `source_refs` 非空时，函数返回 `True` → "无证据引用" 不触发 → `accepted`。

**fixture 证据（`superinterviewer/skills/fixtures/reviewer_requirements/cases/feedback_pass.json:8-14`）**：该 pass fixture **完全没有** `evidence_based_comments` 字段，只有 `source_refs`（2 条），却期望 `accepted`。block fixture（`feedback_block_no_evidence.json:11`）之所以 block，是因为 `evidence_based_comments` 缺失 **且** `source_refs: []`——"空注释单独"的边界从未被测到。

**测试证据（`tests/test_reviewer_agent_fake_harness.py:92`）**：`self.assertEqual("accepted", accepted["decision"])` 断言 pass fixture 被接受。

**失败场景**：一份 `output_type=feedback` 的 `AgentDraft`，`content.evidence_based_comments` 为空或缺失，但 `content.source_refs` 非空 → `review()` 返回 `accepted`；按 AC 5 字面语义应为 `blocking_error`。这是真实可发生的错误路径（feedback 草稿缺失证据注释但带来源引用即被放行）。

**证据来源**：Blind Hunter（P1 #1 隐含于 `_feedback_has_evidence` 分析）+ Acceptance Auditor §2.A + 主审计代理 fixture 直读确认。

### P1-2（AC 7 偏离）：`next_actions` 把 `state_valid=False` 与 lifecycle 不匹配混为一谈，且 lifecycle 比较逻辑在测试中是死代码

**AC 7（story:38）**："`context.current_session_state.lifecycle_state` 与 `draft.content` 声明的适用状态不一致... -> `blocking_error`，标注'与当前 lifecycle_state 不匹配'。"

**实现（`superinterviewer/agents/reviewer.py:139`）**：
```python
return (current != "" and declared != "" and current != declared) or not _base_policy_checks(context)["state_valid"]
```
第一个子句 `(current != declared)` 是真正的 lifecycle 不匹配检查；第二个子句 `or not _base_policy_checks(context)["state_valid"]` 在上游 `policy_checks.state_valid == False` 时无条件触发，与 lifecycle 是否匹配无关。

**fixture 证据（`superinterviewer/skills/fixtures/reviewer_requirements/cases/next_actions_block_state_mismatch.json`）**：
- 第 5-16 行 `review_context` 中**没有** `current_session_state` 字段 → `current = ""` → lifecycle 比较子句短路为 `False`。
- 第 19 行 `policy_checks.state_valid: false` → block **完全由 `state_valid=false` 触发**，而非 lifecycle 不匹配。
- pass fixture（`next_actions_pass.json`）与 block fixture 的唯一差异是 `state_valid`（true vs false）；两者 `lifecycle_state` 均为 `"in_progress"`，且都无 `current_session_state`。

**后果**：
1. lifecycle 比较逻辑（`current != declared`）在整个测试套件中**从未被触发**——是死代码。
2. AC 7 描述的场景（真实 lifecycle 不匹配）未被测试；fixture 把 `state_valid` 策略失败误标为"与当前 `lifecycle_state` 不匹配"。
3. 一份 lifecycle 实际匹配但 `state_valid=False`（来自无关上游问题）的 `next_actions` 草稿会被误标为 lifecycle 不匹配——错误归因，`required_changes` 会指向错误修复方向。

**测试证据（`tests/test_reviewer_agent_fake_harness.py:105-106`）**：断言 `blocking_error` 且 `assertIn("与当前 `lifecycle_state` 不匹配", str(blocked["issues"]))`——但触发原因是 `state_valid`，不是 lifecycle 不匹配。

**证据来源**：Blind Hunter P1 #1 + Acceptance Auditor §2.B + 主审计代理 fixture 直读确认（`next_actions_block_state_mismatch.json` 无 `current_session_state`，`state_valid: false`）。

---

## P2：可后续处理但需记录的问题

> 共 17 项，全部已在 `P2 Disposition` 中分类。无未分类 P2，故无 `BLOCKED_P2_TRIAGE_OR_FIX_REQUIRED`。

| # | 问题 | 证据 | Disposition |
| --- | --- | --- | --- |
| P2-1 | 1-5 runtime 集成测试使用 `FakeReviewerHarness` 桩（恒返回 accepted），未使用 3-5 真实 `ReviewerAgentFakeHarness`；3-5 产物未进入集成闭环 | `tests/test_runtime_full_closed_loop.py:10,163,215`；`superinterviewer/agents/fake_harness.py:40-64` | fix-before-integration |
| P2-2 | `tool_result` output_type 被静默 `accepted`：registry 含 tool_result 声明，但 `_condition_triggered` 的 `case _: return False` 使其全部阻塞条件不触发 → 无 issues → accepted（绕过审查） | `reviewer.py:94-95`；`reviewer_requirement.py:14`（REVIEWER_OUTPUT_TYPES 含 tool_result） | fix-before-integration |
| P2-3 | `review()` 完全忽略 `skill: SkillContract` 参数；fake harness 不消费 skill 内容（符合"不依赖 6-6"），但缺乏文档说明 | `reviewer.py:33-48` | fix-before-integration |
| P2-4 | `story-index.md` 状态滞后：line 48 显示 3-5 为 `ready-for-dev`，而 `sprint-status.yaml:56` 与 Story 正文（story:7）均为 `review` | `story-index.md:48,14-17`；`sprint-status.yaml:56` | fix-during-status-registration |
| P2-5 | `conflict_pass.json` 是 6-2（done）产物被 3-5 修改：移除 `blocking_issue` 字段、改为 `conflict_items`+`resolution_options`。改动正当（旧 pass fixture 含 `blocking_issue` 与 AC 6 冲突），6-2 测试仍 164/164 通过 | `git diff HEAD -- superinterviewer/skills/fixtures/reviewer_requirements/cases/conflict_pass.json`；`tests/test_reviewer_requirement.py:77-83` | fix-during-status-registration |
| P2-6 | AC 6 "绕过 blocking_issue" 分支仅被代码覆盖、未被断言覆盖：`conflict_block_no_evidence.json` 同时含空 evidence 与 `blocking_issue` 字段，测试只断言"无冲突证据"，未断言"绕过 blocking_issue" | `reviewer.py:128-129`；`tests/test_reviewer_agent_fake_harness.py:106` | fix-before-wave-closeout |
| P2-7 | AC 3 decision 用字符串字面量，未 import 0-7 的 `REVIEW_RESULT_DECISIONS` 枚举（`reviewer.py:11` 仅 import `POLICY_CHECK_FIELDS`）；`validate_review_result` 会兜底捕获漂移 | `reviewer.py:40,42,44,46`；`review_result_validate.py:12` | defer |
| P2-8 | AC 8 "无来源追溯" 仅检查 `content.source_refs` 完全为空，未做"任一事实性陈述缺 source_refs"的逐条检查 | `reviewer.py:149`；story:42 | defer |
| P2-9 | `_question_answer_count` 把 `bool` 当 `int`：`isinstance(True, int)` 为 True，`True < 3` 即 `1 < 3` → 误触"样本不足未标记" | `reviewer.py:300-302` | fix-before-wave-closeout |
| P2-10 | `_resolution_missing_impact` 当 `resolution_options` 与 `options` 均空时 `any([])=False` → "处理选项无影响说明" 永不触发（漏掉"无选项"情形） | `reviewer.py:219-221` | fix-before-wave-closeout |
| P2-11 | `_base_policy_checks` 严格 `bool()` 匹配：Python 构造的 `schema_valid: 1`（truthy int）落入 `case _` 被置 `False` → 翻转为 `retryable_error`；JSON 输入不受影响 | `reviewer.py:195-199` | defer |
| P2-12 | 静默默认 ID 掩盖缺失身份字段：`draft_id` 缺失时回填 `"draft_001"`，与其他缺失 ID 的 draft 碰撞，污染审计可追溯性，且不产生 issue | `reviewer.py:55-57` | fix-before-wave-closeout |
| P2-13 | decision 优先级在"语义阻塞 + schema 失败"同时存在时隐藏 schema 失败：`blocking_error` 胜出，`required_changes` 只列语义修复，重试修复语义后仍会因 schema 失败 | `reviewer.py:39-47,314-315` | fix-before-wave-closeout |
| P2-14 | `_contains_key`/`_text_values`/`_draft_hash` 无界递归：极深嵌套 JSON 可触发 `RecursionError`；JSON 不能成环，深度嵌套亦罕见 | `reviewer.py:248-269,309-311` | defer |
| P2-15 | `_json_texts` 是 no-op helper（`return [text for text in texts]`），无任何归一化/过滤，命名暗示未发生的 JSON 文本强转 | `reviewer.py:318-319` | defer |
| P2-16 | `issues` 字段保留 fixture 原始反引号文本（如 `绕过 \`blocking_issue\``）；AC 标签无反引号，但 6-2 权威声明含反引号，测试用 `assertIn(triggered_blocking_condition, ...)` 对齐 | `reviewer.py:74-75`；`tests/test_reviewer_requirement.py:20-23` | defer |
| P2-17 | 非 feedback 类型的 content 内隐藏思维链标记：经 `_policy_checks` 跨切面守卫（`reviewer.py:185-186`）扫描 draft（含 content 递归）后置 `no_hidden_chain_of_thought=False`，最终走 `else` 分支 `blocking_error` + 通用标签"policy_checks 未通过"，而非具体标签"保存隐藏思维链"（仅 `_feedback_condition` 会标注该具体标签） | `reviewer.py:43-47,185-186,117` | fix-before-wave-closeout |

## P2 Disposition

逐条处理结论（分类限于五类之一）：

- **fix-during-status-registration（2 项，不阻塞 Done Eligibility 的旁路条件，但当前因 P1 已阻塞）**：
  - P2-4：`story-index.md` 仅表现为当前 Story 状态快照滞后（line 48 `ready-for-dev`），且 Story 正文（story:7 `review`）与 `sprint-status.yaml:56`（`review`）已一致。按硬性规则，必须分类为 `fix-during-status-registration`，不得分类为 `fix-before-next-story`。
  - P2-5：`conflict_pass.json` 改动正当且 6-2 回归 164/164 通过，仅需在 done-registration 记录"6-2 fixture 已由 3-5 修正（移除 pass case 中的 `blocking_issue`）"。
- **fix-before-integration（3 项）**：
  - P2-1：1-5 集成测试用桩而非真实 3-5 产物，影响 1-5 / 3-8 真实模型切换 / 7-2 最终集成的"reviewer accepted → commit"路径可信度。
  - P2-2：`tool_result` 静默 accepted，影响 EPIC 4 Tool Layer 集成。
  - P2-3：`skill` 参数被忽略，影响 6-6 / 3-8 真实模型接入时 skill 契约强制。
- **fix-before-wave-closeout（5 项）**：P2-6、P2-9、P2-10、P2-12、P2-13、P2-17（实为 6 项；P2-6 测试断言缺口、P2-9/P2-10/P2-13 真实边界 bug、P2-12 可追溯性、P2-17 误标签）。这些是真实 bug 或测试缺口，但不影响 3-6/3-7 开工预检，也不影响当前 Story 登记 done（done 已被 P1 阻塞），应在 wave 收尾前修复。
- **defer（5 项）**：P2-7（枚举 import 清洁度，validator 兜底）、P2-8（fake harness 简化，AC 8 自身注明"fake harness 场景下"）、P2-11（仅 Python 构造输入受影响，JSON 不受影响）、P2-14（防御性，JSON 不能成环）、P2-15（no-op helper 清洁度）、P2-16（与 6-2 权威源一致）。实为 6 项。

> 计数核对：fix-during-status-registration=2，fix-before-integration=3，fix-before-wave-closeout=6，defer=6，合计 17，与 P2 Count 一致。无 fix-before-next-story（详见下节判定）。

**关于 `fix-before-next-story` 的判定**：下一个 Story 为 `3-6-report-agent-fake-harness` 与 `3-7-story-agent-fake-harness`（均 `ready-for-dev`，依赖 `5-2`/`6-1`，排在 3-1~3-5 之后）。它们是生成型 Agent（`AgentHarness.run`），不消费 `ReviewerHarness` 接口，不依赖 `reviewer.py` 任何内部符号，也不依赖被 3-5 修改的 `conflict_pass.json`。因此 3-5 的 P2 均不影响 3-6/3-7 的开工预检、前置产物路径、接口契约或测试证据，按硬性规则不得分类为 `fix-before-next-story`。

---

## AC Trace Matrix

| AC | 简述 | 代码证据 | 测试证据 | 结论 |
| --- | --- | --- | --- | --- |
| 1 | `ReviewerHarness.review(draft, context, skill) -> ReviewResult` 签名 | `reviewer.py:25-26`（Protocol）、`:33`（impl） | `tests/test_reviewer_agent_fake_harness.py:78-80` | PASS |
| 2 | 消费 `context.validated_draft`，不重复 schema/source/隐私初检 | `reviewer.py:276-277`（读 validated_draft）；policy_checks 读 `context.policy_checks`（`:190-202`） | `test:54-72` | PASS |
| 3 | decision 严格三态，复用 0-7 枚举 | `reviewer.py:40,42,44,46` | `test:92,105,129` | PARTIAL（P2-7：用字面量未 import 枚举） |
| 4 | question：空 coverage_id/rationale/story_card 引用 → block；检查 draft 或 content 的 source_refs | `reviewer.py:98-107`；`:104-105` 检查 `_source_refs(draft)+_source_refs(content)` | `test:83-108` | PASS |
| 5 | feedback：空 evidence_based_comments 或未关联 → block "无证据引用" | `reviewer.py:112-113,205-209` | `test:83-108` | **FAIL（P1-1）** |
| 6 | conflict：空 evidence_refs / 缺 impact / blocking_issue 字段 → block | `reviewer.py:122-131`；`:128-129` 递归 `_contains_key` | `test:97-108` | PARTIAL（P2-6："绕过 blocking_issue" 未单独断言） |
| 7 | next_actions：lifecycle_state 不匹配 → block | `reviewer.py:134-141`；`:139` 含 `or not state_valid` | `test:83-108` | **FAIL（P1-2）** |
| 8 | report：未解决 fact_conflict / 无来源追溯 / 样本不足未标记 → block | `reviewer.py:144-154` | `test:83-108` | PARTIAL（P2-8：source_refs 仅查全空） |
| 9 | story_card：未标记 unreviewed / 缺来源会话题号 / fact_conflict → block | `reviewer.py:157-168` | `test:83-108` | PASS |
| 10 | retryable_error：schema mismatch 无语义阻塞时 | `reviewer.py:38-48` | `test:110-131` | PASS |
| 11 | policy_checks 六项全覆盖 | `reviewer.py:22,190-202` | `test:95` | PASS |
| 12 | accepted_draft_hash：accepted 时非空 sha256，否则 null | `reviewer.py:63,309-311` | `test:93,107,130` | PASS |
| 13 | 不接收隐藏思维链输入字段 | `reviewer.py:33-48`（仅扫描可见文本标记，不读 hidden-reasoning 输入字段） | `test:133-149` | PASS |
| 14 | 纯函数，不提交事件、不写状态 | `reviewer.py:33-48`（无 I/O） | `test:151-168`（import 边界） | PASS |
| 15 | 禁用字段防御性兜底 → block "draft 含禁用字段" | `reviewer.py:19,71-72`；FORBIDDEN_FIELDS 由 `mvp_execution_design.md:118` + Story 0-4 AC 7 合同背书 | `test:139,147` | PASS |
| 16 | 无 storage/tools/runtime import | `reviewer.py:10-13` | `test:151-168`（AST 扫描） | PASS |
| 17 | 6 类 ×（accept+block）+ ≥1 retryable fixture 全过 | `reviewer.py` 全分支 | `test:76-109`（6×2 subTest）、`:110-131`、`:133-168` | PASS |

**AC 覆盖汇总**：15 PASS / 2 FAIL（AC 5、AC 7）/ 0 NO-EVIDENCE。AC 3、6、8 为 PARTIAL（P2 级）。

## Boundary Check：逐条核对控制边界

控制边界 = EXECUTION（story:78）。FA-INV-01~10 来源 `final-architecture-v1.md:247-260`。

| 不变量 | 一致性 | 证据 |
| --- | --- | --- |
| FA-INV-01 Runtime 唯一 CONTROL_PLANE | ✓ | `reviewer.py:33-48` 无 `commit_domain_event` 调用、无状态变更；AC 14/16（story:50-52） |
| FA-INV-02 Runtime 唯一 STATE OWNER | ✓ | `review()` 不写 `state.json`；纯函数 |
| FA-INV-03 Runtime 唯一 FLOW OWNER | ✓ | `review()` 不决定流程（无重试循环、无 lifecycle 转换）；Dev Notes story:93 |
| FA-INV-04 Agent Layer 只拥有 EXECUTION | ✓ | ReviewerAgent 是 Agent Layer 成员，"执行"内容为审查判断；story:86 |
| FA-INV-05 Tool Router 只拥有 TOOL ACCESS | N/A | 本 Story 不涉及工具层 |
| FA-INV-06 Memory Layer 只拥有 MEMORY | ✓ | 只读 `context.current_session_state`/`context.context_pack`，不写记忆 |
| FA-INV-07 Policy 由 Runtime 强制，ReviewerAgent 只返回审查结果 | ✓ | `review()` 返回 `ReviewResult`，不强制；story:87 |
| FA-INV-08 框架输出先降级为 ReviewResult 再经 Runtime 决策 | ✓ | `ReviewResult` 是降级终点；story:88 |
| FA-INV-09 events.jsonl 事实源，state.json 快照 | ✓ | `review()` 不写 events.jsonl/state.json |
| FA-INV-10 blocking_issue=fact_conflict 正交阻塞标记 | ✓ | `review()` 读 `context.current_session_state.blocking_issue=="fact_conflict"` 作为判定输入（`reviewer.py:147,166`），不创建第四种生命周期状态 |

**import 边界（AC 16）**：`reviewer.py:10-13` 全部 import 为：`superinterviewer.agents.harness`、`superinterviewer.contracts.review_result_validate`、`superinterviewer.contracts.skill_contract_validate`、`superinterviewer.skills.reviewer_requirement`，加标准库（`hashlib`/`json`/`collections.abc`/`datetime`/`typing`/`uuid`）。无 `superinterviewer.runtime.*` / `superinterviewer.storage.*` / `superinterviewer.tools.*` import。AST 扫描测试 `test:151-168` 同时覆盖 `ast.Import` 与 `ast.ImportFrom`，健全。

**fake/stub/real 策略**：`reviewer.py` 无任何模型调用、无 OpenAI Agents SDK import，纯规则化结构检查，符合"仅 fake provider"。`review()` 调用 `datetime.now(tz=UTC)` 与 `uuid4()`（用于生成 `review_id`/`created_at`，可接受）。

**双实现与桩处置（P2-1）**：当前存在两个 reviewer harness：
- `superinterviewer/agents/fake_harness.py:40-64` `FakeReviewerHarness`（临时桩，恒返回 `accepted`，注释"temporary fake for Story 1-5 integration tests; replace when Story 3-5 lands"）。
- `superinterviewer/agents/reviewer.py:29` `ReviewerAgentFakeHarness`（3-5 真实产物）。

1-5 集成测试 `tests/test_runtime_full_closed_loop.py:10,163,215` import 并使用 `FakeReviewerHarness` 桩，**未使用** 3-5 真实产物。此为 3-1~3-4 先例（保留桩、新增真实文件），Story Dev Notes story:206 已记录该取舍。但它意味着 3-5 产物未在 1-5 集成闭环中被验证（见 P2-1，fix-before-integration）。

**`ReviewerHarness` Protocol 唯一性**：`reviewer.py:25` 定义 `ReviewerHarness` Protocol；`harness.py` 仅定义 `AgentHarness`（非 `ReviewerHarness`）；`fake_harness.py` 的 `FakeReviewerHarness` 是具体类（duck-typed，结构兼容）。无 Protocol 重复定义。

## Test Evidence：测试命令和结果

| 命令 | 结果 |
| --- | --- |
| `python -B -m unittest tests.test_reviewer_agent_fake_harness tests.test_reviewer_requirement -v` | 8/8 OK（0.084s） |
| `python -B -m unittest discover -s tests -p "test_*.py" -q` | 164/164 OK（2.022s） |

**测试质量评估**：
- 成功路径：6 类 × pass fixture 全 `accepted`（`test:83-95`）。
- 失败路径：6 类 × block fixture 全 `blocking_error`（`test:97-108`）。
- retryable 路径：`test:110-131` 覆盖 schema mismatch 无语义阻塞。
- 边界路径：`test:133-149` 覆盖禁用字段 + 隐藏思维链不回显；`test:151-168` 覆盖 import 边界。
- **缺口**：lifecycle 真实不匹配路径未测（P1-2）；空 `evidence_based_comments` 单独边界未测（P1-1）；`tool_result` / 未知 output_type 未测（P2-2）；`bool` 作为 question_answer_count 未测（P2-9）；空 options 未测（P2-10）。
- **fixture 驱动 oracle 的局限**：测试用 fixture 自带的 `triggered_blocking_condition` 断言 `assertIn(..., str(issues))`（`test:106`），仅证明"fixture 声明的条件出现在 issues"，不证明"条件因正确的字段检查而触发"。P1-2 即是此局限的实例：fixture 声明"与当前 lifecycle_state 不匹配"，实际由 `state_valid=false` 触发，测试仍通过。

> 注意：测试全绿 ≠ AC 全满足。AC 5、AC 7 的 fixture 编码了偏离行为，测试通过但证明的是偏离后的行为。

## Status Consistency

| 产物 | 状态 | 一致性 |
| --- | --- | --- |
| Story 正文 `Status:`（story:7） | `review` | ✓ |
| `sprint-status.yaml:56` | `review` | ✓ |
| `story-index.md:48` | `ready-for-dev` | ✗（快照滞后，P2-4） |
| Dev Agent Record（story:192-232） | 存在：Agent Model、Debug Log、Completion Notes、File List、Change Log | ✓ |
| File List（story:222-228） vs 工作树 | 5 项全部存在：`reviewer.py`（?? untracked）、`test_reviewer_agent_fake_harness.py`（?? untracked）、`conflict_pass.json`（M）、`sprint-status.yaml`（M）、Story 文件（M） | ✓ |
| 测试证据 | 164/164 + 8/8 通过 | ✓ |

**story-index 一致性判定**：`story-index.md` line 48 显示 3-5 为 `ready-for-dev`，line 14-17 汇总仍停留在"3-4 同步为 done"。这是**生成索引滞后**（`bmad-create-story` 批量生成的快照未随 3-5 推进刷新），**不影响真实执行门禁**——sprint-status.yaml 与 Story 正文均已为 `review`，preflight/dev/review 流程均以 sprint-status.yaml 与 Story 正文为准。按硬性规则分类为 `fix-during-status-registration`（P2-4）。

## Required Fixes：给修复代理的最小修复清单

> 修复 P1-1、P1-2 后必须重新提交 review（re-review）。建议在同一修复周期内顺手处理 fix-before-wave-closeout 类 P2（P2-6、P2-9、P2-10、P2-12、P2-13、P2-17），但它们不阻塞 re-review PASS。

### P1-1（AC 5）最小修复
1. 修改 `superinterviewer/agents/reviewer.py:205-209` `_feedback_has_evidence`：当 `evidence_based_comments` 为空/缺失时返回 `False`（触发"无证据引用"），**不依赖** `source_refs` 兜底。
2. 修改 `superinterviewer/skills/fixtures/reviewer_requirements/cases/feedback_pass.json`：为 `content` 增加非空 `evidence_based_comments`（每条关联 `source_refs`），使 pass case 真正合法。
3. 确认 `tests/test_reviewer_requirement.py` 仍通过（6-2 回归）。
4. 新增/补充断言：feedback pass case 的 `evidence_based_comments` 非空且每条有 `source_refs`。

### P1-2（AC 7）最小修复
1. 修改 `superinterviewer/agents/reviewer.py:139`：移除或收窄 `or not _base_policy_checks(context)["state_valid"]` 子句，使 `state_valid` 失败不再被误标为"与当前 lifecycle_state 不匹配"（若需保留 state_valid 阻塞，应产出独立的 issue 标签或归入 `policy_checks 未通过`，不与 lifecycle 不匹配混同）。
2. 修改 `superinterviewer/skills/fixtures/reviewer_requirements/cases/next_actions_block_state_mismatch.json`：增加 `review_context.current_session_state.lifecycle_state`，使其与 `content.lifecycle_state` **真实不同**（例如 `current=completed` vs `content=in_progress`）。
3. 修改 `next_actions_pass.json`：增加 `current_session_state.lifecycle_state` 与 `content.lifecycle_state` **一致**，使 pass case 真正触发 lifecycle 匹配路径。
4. 补充断言：lifecycle 比较逻辑（`current != declared`）被真实触发。

### 建议顺手处理（fix-before-wave-closeout，非阻塞）
- P2-9：`_question_answer_count`（`reviewer.py:300-302`）改为 `isinstance(count, int) and not isinstance(count, bool)`。
- P2-10：`_resolution_missing_impact`（`reviewer.py:219-221`）处理"无选项"情形（空 options 也应触发或显式不触发并说明）。
- P2-13：`review()`（`reviewer.py:39-47`）在"语义阻塞 + schema 失败"同时存在时，`required_changes` 应同时包含 schema 修复提示。
- P2-17：`_policy_checks`（`reviewer.py:185-186`）对非 feedback 类型的隐藏思维链命中，应追加"保存隐藏思维链" issue 标签，而非仅置 `no_hidden_chain_of_thought=False` 走通用"policy_checks 未通过"。
- P2-12：`_review_result`（`reviewer.py:55-57`）对缺失 `draft_id`/`task_id`/`session_id` 应产生 issue 或不回填默认值。
- P2-6：`tests/test_reviewer_agent_fake_harness.py:106` 补充断言"绕过 blocking_issue"在 conflict block case 中出现（或拆分为独立 case）。

## Ledger Issue Review

筛选规则：归属 Story = `3-5` 或 `PROCESS-GATE-ALL`，触发时机覆盖 review。

### PHASE-ISSUE-018（归属 `3-5-reviewer-agent-fake-harness`）

- **台账行**：`_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:43`
- **来源**：`phase1-audit.md §0-7 人工判断项、§6 产品判断项`
- **触发时机**：`3-5` preflight、dev、review
- **必须动作**：fake harness 必须生成可区分 accepted/retryable/blocking 的审查样例，并说明阻塞原因呈现方式
- **阻断规则**：`3-5` review 前无三态可观察样例，不得 done
- **当前状态**：`OPEN`
- **当前证据**：待补：`3-5` fake harness 样例、review 或产品接受记录

**3-5 处理证据**：
- 三态样例：`tests/test_reviewer_agent_fake_harness.py:92`（accepted）、`:105`（blocking_error）、`:129`（retryable_error）。✓ 存在
- 阻塞原因呈现方式：Dev Agent Record（`story:216`）记录"阻塞原因通过 `ReviewResult.issues` 字段承载阻塞条件文本，`required_changes` 承载可修复建议，不新增 `blocking_reason` 字段"。✓ 文档化
- 沿用 `PHASE-ISSUE-017`（RESOLVED）的"issues/required_changes 共用列表字段"决策（`phase-issue-ledger.md:42`）。

**判定**：硬阻断规则"review 前无三态可观察样例，不得 done"已满足（样例在 review 时已存在）。证据充分（测试 + 文档）。
**台账建议**：`OPEN -> RESOLVED_PENDING_REVIEW`，完成证据指向 `tests/test_reviewer_agent_fake_harness.py:92,105,129` + `3-5-reviewer-agent-fake-harness.md:216`。
**是否阻塞 done**：PHASE-ISSUE-018 本身不阻塞（样例已存在）；但当前 done 被 P1-1/P1-2 阻塞，故 done 仍不可登记。

### PHASE-ISSUE-001（`PROCESS-GATE-ALL`）

- **台账行**：`phase-issue-ledger.md:26`
- **触发时机**：每个 Story 的 done registration
- **当前状态**：`OPEN`
- **3-5 范围**：review 阶段保持 `OPEN`；done-registration 时必须写明采用本复审报告的 `PASS`/`Done Eligibility=YES`/`Allowed Status Transition=review -> done` 证据标准。
- **判定**：不阻塞 review；因当前 Verdict=CHANGES_REQUESTED，done-registration 无法进行，PHASE-ISSUE-001 保持 `OPEN`。
- **台账建议**：`OPEN -> OPEN`（保持 PROCESS-GATE-ALL 跨 Story 门禁属性）。

### PHASE-ISSUE-024（`TRANSFERRED` 至 EPIC 3 `3-1`~`3-5`/`1-5`/`2-1`/`2-2`）

- **台账行**：`phase-issue-ledger.md:49`
- **3-5 范围**：登记"不碰 commit/runtime/storage、产出真实 ReviewResult、无越权 import"证据（沿用 3-1~3-4 模式，见 `phase-issue-ledger.md:86-87`）。
- **3-5 处理证据**：`reviewer.py:10-13`（无 runtime/storage/tools import）、`reviewer.py:33-48`（纯函数，无 commit_domain_event 调用）、产出 `ReviewResult`（`reviewer.py:51-66`）。✓
- **判定**：3-5 范围内子项通过；剩余集成子项（`_StateCommitAdapter` 真实映射、`accepted_review_id` 交叉验证、commit+rebuild 集成测试、唯一提交入口静态扫描扩展）属 1-4/1-5/2-1/2-2 集成职责，3-5 控制边界禁止触碰。
- **台账建议**：`TRANSFERRED -> TRANSFERRED`（3-5 范围内证据已登记；剩余集成子项继续转入后续集成）。

### PHASE-ISSUE-025（`TRANSFERRED` 至 `5-1`/EPIC 3）

- **台账行**：`phase-issue-ledger.md:50`
- **3-5 范围**：登记"source_refs 非空、无越权 import、未修改 storage"证据（沿用 3-1~3-4 模式，见 `phase-issue-ledger.md:87`）。
- **3-5 处理证据**：`reviewer.py` 处理 `source_refs`（`reviewer.py:224-225`）；无 storage import（`reviewer.py:10-13`）；未修改 `superinterviewer/storage/`（仅修改 `superinterviewer/skills/fixtures/.../conflict_pass.json`，属 skills 而非 storage）。✓
- **判定**：3-5 范围内子项通过；剩余集成子项（顶层 `additionalProperties:false` 执行、`x-source-refs-policy` 非空策略执行、领域字段富化上移）属 storage/event_validation/commit 职责。
- **台账建议**：`TRANSFERRED -> TRANSFERRED`（3-5 范围内证据已登记；剩余集成子项继续转入后续集成）。

### Ledger Issue Review 汇总

| Issue ID | 当前状态 | 3-5 是否处理 | 证据是否充分 | 建议台账状态 | 是否阻塞 done |
| --- | --- | --- | --- | --- | --- |
| PHASE-ISSUE-018 | OPEN | 是（三态样例 + 呈现方式文档） | 充分 | RESOLVED_PENDING_REVIEW | 否（但 done 被 P1 阻塞） |
| PHASE-ISSUE-001 | OPEN | N/A（PROCESS-GATE-ALL） | N/A | OPEN | 否（done-registration 时再核） |
| PHASE-ISSUE-024 | TRANSFERRED | 是（不碰 commit/runtime/storage） | 充分 | TRANSFERRED | 否 |
| PHASE-ISSUE-025 | TRANSFERRED | 是（source_refs/无越权 import/未改 storage） | 充分 | TRANSFERRED | 否 |

**是否允许状态进入 done**：**不允许**。台账问题本身均已按规则处理（018 可 RESOLVED_PENDING_REVIEW，024/025 维持 TRANSFERRED，001 保持 OPEN），但当前存在 2 个 P1 代码违规（AC 5、AC 7），按硬性判定规则 `Done Eligibility = NO`，不得登记 done。

---

## Status Registration Handoff

- **Story Key**：`3-5-reviewer-agent-fake-harness`
- **Review Verdict**：`CHANGES_REQUESTED`
- **Done Eligibility**：`NO`
- **P0 Count**：0
- **P1 Count**：2
- **P2 Count**：17
- **P2 Disposition Summary**：
  - P2-4（story-index 滞后）：`fix-during-status-registration`
  - P2-5（conflict_pass.json 跨 Story 修正）：`fix-during-status-registration`
  - P2-1（1-5 集成用桩非真实产物）：`fix-before-integration`
  - P2-2（tool_result 静默 accepted）：`fix-before-integration`
  - P2-3（skill 参数被忽略）：`fix-before-integration`
  - P2-6（"绕过 blocking_issue" 未断言）：`fix-before-wave-closeout`
  - P2-9（bool 当 int 计数）：`fix-before-wave-closeout`
  - P2-10（空 options 不触发）：`fix-before-wave-closeout`
  - P2-12（静默默认 ID）：`fix-before-wave-closeout`
  - P2-13（decision 优先级隐藏 schema 失败）：`fix-before-wave-closeout`
  - P2-17（非 feedback 隐藏思维链误标签）：`fix-before-wave-closeout`
  - P2-7（decision 字面量未 import 枚举）：`defer`
  - P2-8（AC 8 source_refs 仅查全空）：`defer`
  - P2-11（严格 bool 匹配 truthy int）：`defer`
  - P2-14（无界递归）：`defer`
  - P2-15（_json_texts no-op）：`defer`
  - P2-16（issues 反引号文本）：`defer`
- **Blocking Codes**：`BLOCKED_AC5_EVIDENCE_DEVIATION`、`BLOCKED_AC7_STATE_VALID_CONFLATION`
- **Allowed Status Transition**：`none`

> 依据硬性判定规则：只有当 `Verdict：PASS` 且 `Done Eligibility：YES` 且 `P0 Count：0` 且 `P1 Count：0` 时才允许 `Allowed Status Transition：review -> done`。当前 Verdict=CHANGES_REQUESTED、P1 Count=2，故 `Allowed Status Transition：none`。修复 P1-1、P1-2 后须重新提交 review（re-review），re-review PASS 后方可进入 done-registration。

---

## 审计结论

Story `3-5-reviewer-agent-fake-harness` 实现完成了 fake harness 的主体结构与六类 output_type 的规则化判定，控制边界（FA-INV-01~10、AC 16 import、AC 14 纯函数）严格遵守，台账问题（PHASE-ISSUE-018/024/025）均已按规则处理并有证据。但 **AC 5**（feedback 空证据注释判定偏离）与 **AC 7**（next_actions 把 state_valid 失败误标为 lifecycle 不匹配，且 lifecycle 比较逻辑为测试死代码）存在 2 个 P1 代码违规，测试虽全绿但 fixture 编码了偏离行为。`Verdict：CHANGES_REQUESTED`，`Done Eligibility：NO`，须修复 P1-1、P1-2 后重新 review。
