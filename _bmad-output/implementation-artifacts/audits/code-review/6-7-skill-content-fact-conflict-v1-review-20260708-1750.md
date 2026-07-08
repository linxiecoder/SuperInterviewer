# Code Review（代码审计）- 6-7-skill-content-fact-conflict-v1

> 本文件为单 Story 实现的严格只读审计。除本报告外未修改任何文件（未改 Story、台账、sprint-status、story-index、代码、schema、fixture）。
> 审计时间：2026-07-08 17:50（local，Asia/Shanghai）。
> 目标 Story：`_bmad-output/implementation-artifacts/stories/6-7-skill-content-fact-conflict-v1.md`。
> 工作区：`D:\Code\SuperInterviewer`，当前分支 `codex-1-5-real-eventstore-regression`，Story frontmatter `baseline_commit: 7f6a0af6eba7a6cc583fa932007e8bd350b0071a`（即 6-6 done 提交）。
> 审计基线：6-7 实现文件均为未跟踪/未提交工作区产物（`fact_conflict_v1/` 目录 7 文件 + `tests/test_skill_content_fact_conflict.py`），与 6-3/6-4/6-5/6-6 "review 阶段评未提交工作区、done-registration 阶段提交" 的既有模式一致（`git ls-files --others` 实测确认）。
> 审计方法：对照 Story AC/Tasks/Dev Notes/File List、`story-index.md`、`sprint-status.yaml`、`phase-issue-ledger.md`、`final-architecture-v1.md`、`mvp_execution_design.md`、`contraction.md`、`prd-rewritten-v2.1.md`、`epics_v2-1.md`、6-7 preflight、6-1/6-2 产物、6-6 复审模式，逐 AC/逐边界/逐台账核对，所有结论带 `file_path:line_number` 证据。

---

## Verdict：PASS

理由：无 P0、无 P1。9 条 AC 中 AC1/AC3/AC4/AC5/AC6/AC7/AC8/AC9 全部有代码 + 测试证据（`file_path:line_number`）；AC2 的 4 个 FR-20 子项中 3 个模型面向子项（检测范围/故事库可引用、绝设 `blocking_issue`、简历岗位永不自动更新）已在 prompt 明确写出并测试，仅 bullet 2（FR-20:320「先完成点评、冲突在点评中标记、`conflict_detected` 在 `feedback_generated` 后提交」）为 Runtime/EvaluatorAgent 编排上下文而非 ConflictAgent 输出约束，未在 prompt 写出，归 P2-1（不影响模型冲突输出正确性，实际编排由 Runtime `1-5`/`1-5-runtime-gap-repair` 已 done 强制执行）。`conflict` reviewer 阻塞条件与 `reviewer_requirements/conflict.json:4-8` 逐字段严格相等（测试断言）；output schema 与 `contraction.md:567-568` 事件 payload 对齐并显式排除 `blocking_issue`（`additionalProperties:false` 全层 + 递归扫描测试）；FA-INV-01~10 全部一致，未越界修改 6-1/6-2/0-6/0-7 任何禁改文件（`git diff` 实测为空）；聚焦测试 7/7、全量 288/288、`contracts.validate ok=true`。仅 3 条 P2，均已登记并分类，均不阻塞 done。

> 按 P2 硬性规则：所有 P2 已登记、已分类，且无 P0/P1，测试证据完整 -> 允许 `Done Eligibility：YES`。

---

## Done Eligibility：YES

## Done Blockers：无

---

## P0：必须阻塞 done 的问题

无。

---

## P1：必须修复后才能 done 的问题

无。

> 预检 P1 `P1-AC8-TASK3.3-CONFLICT`（AC8 与 Task 3.3 / 内联失败示例对 `blocking_issue` 措辞冲突，`6-7-preflight-20260708-1703.md:119-130` §5.2，非台账项）已在 dev 阶段按预检「同族模式默认解」落地：实际 fixture `failure_example_bypass_blocking_issue.json` 的 `content` 保持干净（无 `blocking_issue`），改以顶层 `audit_summary` 标记 `bypass_blocking_issue`（`failure_example_bypass_blocking_issue.json:81`）；Task 3.3 括注已订正为「按 P1 决策：草稿 `content` 保持干净，通过顶层 `audit_summary` 标记」（`6-7-...md:53`）；测试对所有 fixture 含失败 fixture 断言 `assert_no_forbidden_fields` 并对 `blocking_issue` 键名做专项递归扫描（`tests/test_skill_content_fact_conflict.py:54-66,201-208`）。该预检 P1 核心关切（实现判断歧义）已消解，不计入本审计 P1。
>
> 残留：预检 §8.1 item 1 要求「据此订正 Task 3.3 括注与内联示例」，dev 订正了 Task 3.3 但**未订正 Story 正文内联失败示例**（`6-7-...md:332-372` 仍展示 `content.blocking_issue="fact_conflict"`，:345），与 AC8 / Task 3.3 / 实际交付 fixture 三者矛盾。该残留为文档一致性 P2-2（见下），非 P1——实际交付物正确且已测试，内联示例仅为 Story 正文说明性文档，不影响真实执行门禁或下游接口。

---

## P2：可后续处理但需记录的问题

### P2-1｜prompt_template.md 未明确写出 AC2 bullet 2（FR-20:320 编排顺序）

- 现象：AC2（`6-7-...md:20-24`）要求 prompt 明确写出 4 条 FR-20 检测约束。`prompt_template.md` 已写出 bullet 1（检测范围 + 故事库可引用，`:6,23`）、bullet 3（绝设 `blocking_issue`，`:5,44`）、bullet 4（简历岗位永不自动更新，`:7`），但**未写出 bullet 2**：`prd-rewritten-v2.1.md:320`「系统发现事实冲突后，先完成点评，并在点评中标记冲突（即冲突检测与点评并行产出，二者独立提交，Runtime 负责在 `feedback_generated` 之后再提交 `conflict_detected`）」。`prompt_template.md` 全文无「点评」「`feedback_generated`」「并行产出」「`conflict_detected` 提交顺序」相关措辞。
- 性质判定：bullet 2 的全部内容均为 **Runtime/系统编排与 EvaluatorAgent 上下文**，非 ConflictAgent 输出约束——「先完成点评」「冲突在点评中标记」属 EvaluatorAgent（`backend_feedback_v1`，6-5 done）的反馈输出；「`conflict_detected` 在 `feedback_generated` 后提交」属 Runtime（AC2 原文括注明确写「Runtime 负责在 `feedback_generated` 之后再提交 `conflict_detected`」）。ConflictAgent 仅产出冲突项/证据/处理选项，不产出点评、不提交事件、不控制提交顺序。
- 影响评估：模型冲突输出正确性不受影响（prompt 已正确引导 detect/resolve 两种模式的冲突输出，`prompt_template.md:22-34`）；实际编排行为由 Runtime 强制执行（`1-5-runtime-full-closed-loop` done + `1-5-runtime-gap-repair` done，后者专补 `conflict_detected` 编排，`sprint-status.yaml:46`）；不影响 3-4 真实模型切换（模型只产冲突输出）、不影响 3-8（非前置）、不影响 6-8/6-9（不同 Skill）。故不阻塞 done。
- 证据：`6-7-...md:20-24`（AC2 四 bullet）；`prompt_template.md:1-44`（全文，无 bullet 2 措辞）；`prd-rewritten-v2.1.md:315-324`（FR-20 源，:320 即 bullet 2 来源）；`tests/test_skill_content_fact_conflict.py:87-100`（test_prompt_template 断言的 required_text 不含 bullet 2 相关词）。
- 分类：`fix-before-wave-closeout`（prompt 文档完整性刷新，非阻塞清洁度问题，不影响后续 Story 开工或集成；按 P2 硬性规则可归 `defer`/`fix-before-wave-closeout`，取后者以确保 EPIC 6 Skill 内容波次收尾前补齐）。
- 不阻塞 `Done Eligibility：YES`。

### P2-2｜Story 正文内联失败示例与 AC8 / Task 3.3 / 实际 fixture 三者矛盾

- 现象：`6-7-...md:332-372` 的「§三、示例 fixture - 失败样例（应被 Reviewer 拒绝：绕过 `blocking_issue`）」内联 JSON 仍展示 `content.blocking_issue = "fact_conflict"`（`:345`），并在 `:372` 违反原因中写「`content.blocking_issue="fact_conflict"` 直接出现在草稿中」。
- 矛盾点：
  - 与 AC8 矛盾：AC8（`6-7-...md:38`）要求「output payload schema 与**所有 fixture** 均不得包含…`blocking_issue` 字段」。
  - 与 Task 3.3 矛盾：Task 3.3（`6-7-...md:53`）已订正为「按 P1 决策：草稿 `content` 保持干净，通过顶层 `audit_summary` 标记 `bypass_blocking_issue`」。
  - 与实际交付 fixture 矛盾：`failure_example_bypass_blocking_issue.json:9-66` 的 `content` 无 `blocking_issue`，改以 `:81` 顶层 `audit_summary` 标记「bypass_blocking_issue：Reviewer 应识别为 runtime_boundary_bypass；草稿内容没有越权字段」。
- 根因：预检 §8.1 item 1（`6-7-preflight-20260708-1703.md:160`）要求「据此订正 Task 3.3 括注与内联示例」，dev 订正了 Task 3.3 但**未订正内联示例**。内联示例仍保留预检 §5.2「备选解」（fixture 含 `blocking_issue` 作为违规样本）形态，而实际交付采用「推荐默认解」（content 干净 + `audit_summary` 标记）。
- 影响评估：实际交付 fixture 正确且经 `test_policy_failure_example_marks_reviewer_blocking_condition_without_forbidden_fields`（`tests/test_skill_content_fact_conflict.py:188-199`）与 `test_all_json_documents_when_scanned_have_no_forbidden_control_keys`（`:201-208`）验证；内联示例仅为 Story 正文说明性文档，不是 fixture 文件，AC8 的「所有 fixture」约束作用于实际 JSON 文件（已合规）。3-4 真实模型切换按 Story 策略直接返回 `success_example_detect.json`/`success_example_resolve.json`（`6-7-...md:101`），不读内联失败示例，故无下游接口影响。残留风险为 Story 正文文档可能误导阅读者，属文档一致性清洁度问题。
- 证据：`6-7-...md:332-372`（内联示例，:345 含 `blocking_issue`）、`:53`（Task 3.3 已订正）、`:38`（AC8）、`:397`（Dev Agent Record 声称「content 保持干净」）、`:414`（Completion Notes 声称「所有 JSON fixture 递归扫描均无…JSON key `blocking_issue`」）；`failure_example_bypass_blocking_issue.json:81`（实际 fixture 用 audit_summary 标记）；`6-7-preflight-20260708-1703.md:160`（预检要求订正内联示例）。
- 分类：`fix-before-wave-closeout`（Story 正文文档刷新，非阻塞清洁度问题，不影响后续 Story 开工或集成）。
- 不阻塞 `Done Eligibility：YES`。

### P2-3｜story-index.md 状态快照滞后

- 现象：`story-index.md:67` 将 `6-7-skill-content-fact-conflict-v1` 列为 `ready-for-dev`；`story-index.md:16` 仍写 `Status = review | 0（无）`；`story-index.md:14` done 计数仍为 37（未含 6-7，但 6-7 尚未 done，review 计数应至少为 1）。
- 实际状态：Story 正文 `6-7-...md:7`（`Status: review`）与 `sprint-status.yaml:83`（`6-7-skill-content-fact-conflict-v1: review`）已一致为 `review`。
- 判定：仅为生成索引滞后（story-index 投影未刷新，最后同步于 6-6 done 登记 `story-index.md:18`），Story 正文与 sprint-status 已一致，不影响真实执行门禁。
- 证据：`story-index.md:67,16,14,18`；`6-7-...md:7`；`sprint-status.yaml:83`。
- 分类：`fix-during-status-registration`（按 P2 硬性规则：`story-index.md` 仅表现为当前 Story 状态快照滞后，且 Story 正文状态与 `sprint-status.yaml` 已一致，必须分类为 `fix-during-status-registration`，不得分类为 `fix-before-next-story`）。
- 不阻塞 `Done Eligibility：YES`。

---

## P2 Disposition：逐条列出每个 P2 的处理结论

| P2 ID | 问题 | 分类 | 是否阻塞 6-7 done | 处理结论 |
| --- | --- | --- | --- | --- |
| P2-1 | `prompt_template.md` 未明确写出 AC2 bullet 2（FR-20:320「先完成点评、冲突在点评中标记、`conflict_detected` 在 `feedback_generated` 后提交」），该 bullet 为 Runtime/EvaluatorAgent 编排上下文非 ConflictAgent 输出约束 | `fix-before-wave-closeout` | 否 | EPIC 6 Skill 内容波次收尾前补齐：在 `prompt_template.md` 增加一段说明「冲突检测与点评并行产出，二者独立提交；`conflict_detected` 由 Runtime 在 `feedback_generated` 之后提交；冲突标记由点评（EvaluatorAgent）承载，本 Agent 只产出冲突项/证据/处理选项」。补齐后无需新增测试（编排行为由 Runtime Story 测试覆盖），但可可选地在 `tests/test_skill_content_fact_conflict.py:87-99` required_text 增加一条断言。 |
| P2-2 | Story 正文内联失败示例（`6-7-...md:332-372`，:345 含 `content.blocking_issue`）与 AC8 / Task 3.3（:53）/ 实际 fixture（`failure_example_bypass_blocking_issue.json:81`）三者矛盾 | `fix-before-wave-closeout` | 否 | EPIC 6 波次收尾前刷新 Story 正文内联示例：将 `6-7-...md:332-372` 内联失败 JSON 替换为实际交付的 `failure_example_bypass_blocking_issue.json` 内容（`content` 干净、顶层 `audit_summary` 标记 `bypass_blocking_issue`），并同步订正 `:372` 违反原因描述（改为「通过 `audit_summary` 标记 `bypass_blocking_issue` reviewer blocking condition，`content` 不含越权字段」）。纯文档刷新，不改 fixture/代码/测试。 |
| P2-3 | `story-index.md` 状态快照滞后（6-7 仍 `ready-for-dev`，review 计数 0） | `fix-during-status-registration` | 否 | 由状态登记代理在 `review -> done` 登记时同步刷新 `story-index.md`：`:67` 6-7 状态、`:16` review 计数、`:14` done 计数、第 5 节追加 6-7 登记行（对齐 6-3/6-4/6-5/6-6 登记模式 `story-index.md:127-130`）。 |

> 无未分类 P2。`BLOCKED_P2_TRIAGE_OR_FIX_REQUIRED` 不适用。

---

## AC Trace Matrix：每条 AC 对应代码、测试、证据

| AC | 要求 | 代码证据 | 测试证据 | 结论 |
| --- | --- | --- | --- | --- |
| AC1 | 完整中文 prompt template，含变量占位符（`{answer_text}`/`{question_text}`/`{resume_snippet}`/`{job_snippet}`/`{story_library_snippet}`/`{session_history_snippet}` 等），覆盖 detect/resolve 两种 `{conflict_mode}` | `prompt_template.md:11-20`（9 个占位符含 `{conflict_mode}`）；`:22-28`（detect 分支）；`:30-34`（resolve 分支） | `tests/test_skill_content_fact_conflict.py:75-86`（9 占位符断言）；`:87-100`（detect/resolve 模式串、边界串、无 `PLACEHOLDER_ONLY` 断言） | 满足 |
| AC2 | prompt 明确写出 FR-20 检测约束（`prd-rewritten-v2.1.md:315-324`）：检测范围+故事库可引用、先完成点评且冲突在点评中标记、绝设 `blocking_issue`、简历岗位永不自动更新 | `prompt_template.md:6`（冲突检测可引用故事库，出题评分不可）；`:23`（检测范围含会话/简历/岗位/故事库）；`:5,44`（绝设 `blocking_issue`、不输出状态迁移/事件提交）；`:7`（简历岗位永不自动更新） | `tests/test_skill_content_fact_conflict.py:91`（`绝不能设置或清理 blocking_issue`）、`:92`（`简历和岗位材料永不被系统自动更新`）、`:87-90`（detect/resolve 模式串） | **基本满足**：4 bullet 中 bullet 1/3/4 已写出并测试；bullet 2（FR-20:320 编排顺序）未写出，归 P2-1。bullet 2 为 Runtime/EvaluatorAgent 编排上下文（AC2 原文括注「Runtime 负责在 `feedback_generated` 之后再提交 `conflict_detected`」），非 ConflictAgent 输出约束，模型冲突输出正确，实际编排由 Runtime 已 done Story 强制执行 |
| AC3 | prompt 明确写出 FR-21 处理约束（`prd-rewritten-v2.1.md:326-335`）：4 固定候选选项含影响+推荐理由、`use_answer` 须标注「需先追问缺失信息，再做表达结构优化」、可基于简历/故事库补全但须带 `source_refs`、`resolution.change_log` 五字段 | `prompt_template.md:26-27`（4 选项 + impact + recommendation_rationale + `use_answer` 追问约束）；`:32`（change_log 五字段 old_content/new_content/reason/source_session_id/confirmed_at_placeholder）；`:33`（new_content 须追溯 source_refs，可基于简历/故事库补全） | `tests/test_skill_content_fact_conflict.py:93-98`（4 选项串 + `需先追问缺失信息，再做表达结构优化` 串） | 满足 |
| AC4 | prompt 明确写出 ConflictAgent 输出边界（`final-architecture-v1.md:112`、`mvp_execution_design.md:113`）：只输出冲突项/证据/处理选项，不设 `blocking_issue` | `prompt_template.md:5`（「你只能输出冲突项、证据、处理选项、影响说明；绝不能设置或清理 `blocking_issue`，也不能输出任何状态迁移、事件提交或 Runtime state effect」）；`:44`（无论哪种模式绝对不要输出 `blocking_issue`） | `tests/test_skill_content_fact_conflict.py:90`（`只能输出冲突项、证据、处理选项、影响说明`）、`:91`（`绝不能设置或清理 blocking_issue`） | 满足（措辞与 `final-architecture-v1.md:112`「不设置 `blocking_issue`，只返回冲突候选」一致） |
| AC5 | output payload schema 映射 `AgentDraft.content`（`output_type=conflict`）、`conflict_detected`/`conflict_resolved` 事件 payload（`contraction.md:567-568`），且明确不含 `blocking_issue` 字段 | `output_schema.json:6-13`（`x-runtime_mapping` 映射 conflict_id/evidence/options/resolution/impact_summary 到两类事件 payload，并声明 `runtime_state_effect: Runtime owns blocking_issue side effects`）；`:14-15`（`type:object`+`additionalProperties:false`，顶层排除 `blocking_issue`）；`:16-23`（required 含 conflict_id/conflict_mode/conflicts/resolution/impact_summary/source_refs，无 `blocking_issue`）；全层 `additionalProperties:false`（`:40,57,74,95,130,147,164,189`） | `tests/test_skill_content_fact_conflict.py:102-125`（required 集合、conflict_mode enum、resolution type、x-runtime_mapping 断言、`assert_no_forbidden_fields` 递归扫描 schema） | 满足（与 `contraction.md:567` conflict_detected payload `conflict_id/evidence/options/impact_summary/draft_id/review_id`、`:568` conflict_resolved payload `conflict_id/resolution/impact_summary/review_id` 对齐；`draft_id`/`review_id` 为 Runtime 信封字段，由 Runtime 在事件层补足，非 Skill content 输出，符合 Dev Notes `6-7-...md:68-69`） |
| AC6 | 至少 1 个成功示例 fixture（建议 detect 模式）：完整、可解析、满足 AC2-5 的 `AgentDraft` JSON | `success_example_detect.json:9-66`（完整 AgentDraft：conflict_id/conflict_mode=detect/conflicts[0] 含 evidence[2]/impact_summary/options[4]/resolution=null/impact_summary/source_refs[2]）；`:36`（use_answer impact 含「需先追问缺失信息，再做表达结构优化」）；`success_example_resolve.json:9-43`（resolve 模式 bonus，resolution.change_log 五字段齐全） | `tests/test_skill_content_fact_conflict.py:155-172`（两成功 fixture 经 `SkillContractEnforcer.check_output_schema` allowed=True、skill_id/output_type/conflict_mode 断言、`assert_no_forbidden_fields`） | 满足（detect 成功 fixture 满足 AC2-5；bonus resolve fixture 覆盖 resolve 模式） |
| AC7 | 至少 1 个应被 Reviewer 拒绝的失败 fixture，命中 6-2 conflict 阻塞条件之一（无冲突证据/处理选项无影响说明/绕过 `blocking_issue`），并标注触发阻塞条件（`control-resolution-plan.md:127`） | `failure_example_bypass_blocking_issue.json:81`（audit_summary 标注 `bypass_blocking_issue`，命中「绕过 `blocking_issue`」，content 干净通过 schema 到达 Reviewer）；`failure_example_missing_option_impact.json:30-32,77`（options[0] use_resume 缺 impact，命中「处理选项无影响说明」，audit_summary 标注 `missing_option_impact`） | `tests/test_skill_content_fact_conflict.py:188-199`（bypass fixture：allowed=True、audit_summary 含 `bypass_blocking_issue`、contract.blocking_conditions 含该条件、无禁用字段）；`:174-186`（missing_option_impact fixture：allowed=False、reason=output_schema_mismatch、signal=retryable_error、audit_summary 含 `missing_option_impact`） | 满足（bypass fixture 为 AC7「应被 Reviewer 拒绝」主 fixture：通过 schema 到达 Reviewer、命中「绕过 `blocking_issue`」、已标注；missing_option_impact 为 bonus 结构失败 fixture，命中「处理选项无影响说明」。注：bypass fixture 因 AC8 限制无法在 content 内真实携带 `blocking_issue`，改以 `audit_summary` 标记表达该 Reviewer 阻塞条件，此为预检 §5.2「推荐默认解」，AC8 优先；实际 Reviewer 拒绝逻辑由 3-5/6-2 负责） |
| AC8 | schema 与所有 fixture 不得包含禁用字段 `next_state`/`state_change`/`transition`/`commit_intent`/`event_type`，也不得包含 `blocking_issue`（无论 `fact_conflict` 还是 `null`） | `output_schema.json:15,40,57,74,95,130,147,164,189`（全层 `additionalProperties:false`，properties 无任何禁用字段）；7 个 JSON 文件实测均无禁用字段键名（递归扫描） | `tests/test_skill_content_fact_conflict.py:20-27`（FORBIDDEN_FIELDS 集合含 6 项）；`:54-66`（`assert_no_forbidden_fields` 递归扫描 dict/list）；`:201-208`（`test_all_json_documents_when_scanned_have_no_forbidden_control_keys` 对目录下所有 `*.json` 逐文件扫描）；`:125,172,186,199`（对 schema 与各 fixture 均断言） | 满足（实际交付的 schema 与全部 fixture 均无禁用字段；Story 正文内联示例含 `blocking_issue` 属文档残留，非 fixture 文件，见 P2-2） |
| AC9 | Dev Notes 明确写出本 Story 只需在 3-4 切真实模型前完成，不阻塞 3-8；3-8 四核心 Skill 前置不含 `fact_conflict_v1` | `6-7-...md:15`（Story 开篇非阻塞声明）；`:97`（Dev Notes 依赖前置-非阻塞声明）；`:374`（Skill 内容三要素末尾重复声明） | 文档证据（Dev Notes） | 满足（与 `epics_v2-1.md:565-572` SKILL CONTENT READINESS 划分一致：`fact_conflict_v1` 属「剩余 3 个 Skill」，只阻塞 3-4 真实模型切换，不阻塞 3-8） |

---

## Boundary Check：逐条核对控制边界

权威不变量出处：`final-architecture-v1.md:249-260`。本 Story 声明边界：`6-7-...md:55-90`（POLICY_LAYER，只声明协议不执行）。

| 不变量 | 出处 | 本 Story 一致性 | 证据 |
| --- | --- | --- | --- |
| FA-INV-01 Runtime 唯一 CONTROL_PLANE | `final-architecture-v1.md:251` | 一致 | 本 Skill 只声明 prompt/schema/fixture，不持控制面；`contract.json` 无控制面字段 |
| FA-INV-02 Runtime 唯一 STATE OWNER | `final-architecture-v1.md:252` | 一致 | 不写 `events.jsonl`/`state.json`；`output_schema.json` 无状态写入字段；`prompt_template.md:5`（不输出状态迁移） |
| FA-INV-03 Runtime 唯一 FLOW OWNER | `final-architecture-v1.md:253` | 一致 | `prompt_template.md:5,44`（不输出 `next_state`/`state_change`/`transition`/`commit_intent`/`event_type`，不决定 lifecycle 迁移） |
| FA-INV-04 Agent Layer 只拥有 EXECUTION | `final-architecture-v1.md:254` | 一致 | 本 Skill 属 POLICY_LAYER 内容定义（`6-7-...md:59-61`），不做模型调用/Agent 推理执行，交付的是配方（prompt+schema） |
| FA-INV-05 Tool Router 只拥有 TOOL ACCESS | `final-architecture-v1.md:255` | 一致 | 本 Story 不涉及 `ToolRequest`（`6-7-...md:88`）；`contract.json:258-266` tool_policy 仅声明，`reviewer_requirement` tool_result 行仅「条件需要」声明 |
| FA-INV-06 Memory Layer 只拥有 MEMORY | `final-architecture-v1.md:256` | 一致 | fixture 全为虚构占位文本（`6-7-...md:87`，`prompt_template.md` 变量为占位）；不保存用户事实 |
| FA-INV-07 Policy 由 Runtime 强制，ReviewerAgent 只返回审查结果 | `final-architecture-v1.md:257` | 一致（核心不变量） | `prompt_template.md:5`（`blocking_issue` 设置/清理、事件提交、Runtime state effect 全由 Runtime 决定）；`output_schema.json:12`（`runtime_state_effect: Runtime owns blocking_issue side effects after reviewed conflict events`）；`6-7-...md:64-65`（FA-INV-10/FA-INV-04 契约不变量声明） |
| FA-INV-08 框架输出须降级为 AgentDraft/ToolResult/ReviewResult | `final-architecture-v1.md:258` | 一致 | 本 Skill 输出映射 `AgentDraft.content`（`output_type=conflict`，`6-7-...md:32`）；`output_schema.json` 即 AgentDraft.content schema |
| FA-INV-09 events.jsonl 事实源 / state.json 快照 | `final-architecture-v1.md:259` | 一致 | 不触碰事实源/快照；`6-7-...md:90`（不生成 `conflict_detected`/`conflict_resolved` 事件本身） |
| FA-INV-10 blocking_issue=fact_conflict 正交阻塞 | `final-architecture-v1.md:260` | 一致（本 Story 最重要红线） | `prompt_template.md:5,44`（绝不输出 `blocking_issue`）；`output_schema.json` 无 `blocking_issue` 字段（`additionalProperties:false`）；`6-7-...md:65,86`（输出不携带 `blocking_issue` 本身，只提供触发 Runtime 判断的证据）；`contraction.md:600-601`（`conflict_detected` 设/`conflict_resolved` 清 `blocking_issue` 均为 Runtime 行为） |

**ConflictAgent 输出边界**（`final-architecture-v1.md:112`「不设置 `blocking_issue`，只返回冲突候选」；`mvp_execution_design.md:113`）：`prompt_template.md:5` 措辞与架构行严格一致（「绝不能设置或清理 `blocking_issue`…只输出…冲突项、证据、处理选项、影响说明」）。PASS。

**禁用字段边界**（`final-architecture-v1.md:117`、`contraction.md:609`）：`next_state`/`state_change`/`transition`/`commit_intent`/`event_type` + `blocking_issue` 全部在 `FORBIDDEN_FIELDS`（`tests/test_skill_content_fact_conflict.py:20-27`）并递归扫描全部 JSON 文件（`:54-66,201-208`）。PASS。

**禁改文件边界核对**（`6-7-...md:81`）：`git diff --name-only 7f6a0af -- superinterviewer/skills/loader.py superinterviewer/skills/enforcement.py superinterviewer/skills/reviewer_requirement.py superinterviewer/skills/errors.py superinterviewer/contracts/` 结果为**空** -> 未越界修改 6-1/6-2/0-6/0-7 任何禁改文件。PASS。

**事件 payload 对齐**（`contraction.md:567-568`）：`conflict_detected` payload `conflict_id/evidence/options/impact_summary/draft_id/review_id`、`conflict_resolved` payload `conflict_id/resolution/impact_summary/review_id`，state effect 设/清 `blocking_issue` 均 Runtime 行为；`output_schema.json:6-13` `x-runtime_mapping` 显式映射 content 字段到两类事件 payload 并声明 `blocking_issue` side effect 归 Runtime。`draft_id`/`review_id` 为 Runtime 信封字段（非 Skill content 输出），与 Dev Notes `6-7-...md:68-69` 一致。PASS。

**fake/stub/real runtime 策略**：本 Story 不做任何模型调用（`6-7-...md:99-101`）；交付物为数据/文档文件，无新增可执行代码模块（仅 1 个测试文件 `tests/test_skill_content_fact_conflict.py`，pure LOC 156，Healthy 区间）；fixture 用于 6-1 SkillLoader 加载测试 / 3-4 fake harness 阶段固定返回 / 3-8 真实模型输出基准。无「用 fake 冒充 real」。`contracts/fixtures/skill_contract/fact_conflict_v1.json` 为 6-1 既存 PLACEHOLDER stub（`PLACEHOLDER_ONLY: ... deferred to Story 6-7`，`blocking_conditions: []`），与 `coverage_plan_v1.json` 等 6-1 stub 同构；6-7 真实内容落在 `skills/fixtures/skill_content/fact_conflict_v1/contract.json`，与 6-3/6-4/6-5/6-6 同族模式一致，非 6-7 缺陷。PASS。

---

## Test Evidence：列出测试命令和结果

| 命令 | 结果 | 证据 |
| --- | --- | --- |
| `python -B -m unittest tests.test_skill_content_fact_conflict -v` | 7/7 OK（0.018s） | 7 个测试全过：`test_prompt_template_when_loaded_contains_modes_placeholders_and_boundaries`、`test_output_schema_when_loaded_maps_to_conflict_event_payloads_without_control_fields`、`test_contract_when_loaded_with_dedicated_registry_matches_skill_loader_contract`、`test_success_examples_when_checked_against_contract_are_allowed`、`test_content_failure_example_when_checked_against_contract_is_retryable_error`、`test_policy_failure_example_marks_reviewer_blocking_condition_without_forbidden_fields`、`test_all_json_documents_when_scanned_have_no_forbidden_control_keys` |
| `python -B -m unittest discover -s tests -p "test_*.py" -q` | 288/288 OK（3.452s） | 全量回归无破坏（6-6 done 时为 281，+7 本 Story 聚焦测试 = 288，符合预期） |
| `python -B -m superinterviewer.contracts.validate` | `ok=true` | 契约校验通过；含 `skill_contract/fact_conflict_v1.json` accepted（注：该校验针对 6-1 既存 PLACEHOLDER stub，非 6-7 真实 contract；6-7 真实 contract 由 `test_contract_when_loaded_with_dedicated_registry_matches_skill_loader_contract` 中 `validate_skill_contract(loaded) == []` 验证，`tests/test_skill_content_fact_conflict.py:148`） |
| `python -B -m compileall -q superinterviewer/skills/fixtures/skill_content/fact_conflict_v1/ tests/test_skill_content_fact_conflict.py` | exit 0（无输出） | 字节码编译通过（本 Story 仅 1 个 .py 测试文件，fixture 为 JSON/MD） |

测试质量评估：
- 成功路径：`test_success_examples_when_checked_against_contract_are_allowed`（detect + resolve 两 fixture 经 `SkillContractEnforcer.check_output_schema` allowed=True + 禁用字段扫描，`:155-172`）。
- 失败路径：`test_content_failure_example_when_checked_against_contract_is_retryable_error`（missing_option_impact -> allowed=False/output_schema_mismatch/retryable_error，`:174-186`）；`test_policy_failure_example_marks_reviewer_blocking_condition_without_forbidden_fields`（bypass -> allowed=True + audit_summary 标记 + contract.blocking_conditions 含该条件，`:188-199`）。
- 边界路径：`test_all_json_documents_when_scanned_have_no_forbidden_control_keys`（目录下所有 `*.json` 递归扫描 6 项禁用字段，`:201-208`）；`test_contract...` 覆盖 `SkillContractEnforcer.check_allowed_agent` 对 ConflictAgent 放行、对 WriterAgent 拒绝（`:149-150`）、与 6-2 `conflict.json` 严格 `assertEqual`（`:151`）、`validate_skill_contract` 返回空（`:148`）。
- 行为 vs 实现细节：测试既校验结构（字段集合、enum、required、additionalProperties 间接 via 禁用字段扫描），也校验行为（SkillLoader 实际加载、Enforcer 实际 allow/deny、schema 实际校验 allowed、与 6-2 fixture 严格相等）。覆盖充分。
- 覆盖维度核对：成功路径（2 fixture）、失败路径（2 fixture，结构失败 + 策略失败）、边界路径（禁用字段递归扫描、allowed_agent 边界、loader 加载）。AC2 bullet 2（编排上下文）无测试，但该 bullet 非 ConflictAgent 输出约束（P2-1）。

---

## Status Consistency：Story 状态、sprint-status、Dev Agent Record、File List、story-index 一致性

| 项 | 期望 | 实际 | 一致性 |
| --- | --- | --- | --- |
| Story 正文 Status | review | `6-7-...md:7` = `Status: review` | 一致 |
| sprint-status.yaml | review | `sprint-status.yaml:83` = `6-7-skill-content-fact-conflict-v1: review` | 一致 |
| Dev Agent Record | 完整 | Context Reference `6-7-...md:394-398`、Agent Model Used=Codex/GPT-5 `:402`、Debug Log `:406-409`、Completion Notes `:411-416`、File List `:419-429`、Change Log `:431-433` | 一致（完整） |
| File List | 与实际改动一致 | File List 10 项（`:419-429`）：7 个 `fact_conflict_v1/` 产物 + 1 测试文件 + Story 本身 + sprint-status；`git ls-files --others` 实测 8 个未跟踪新文件（7 产物 + 1 测试）均与 File List 一致，Story/sprint-status 为已跟踪修改 | 一致 |
| story-index.md | review | `story-index.md:67` = `ready-for-dev`（滞后）、`:16` review 计数=0、`:14` done 计数=37 | **不一致（快照滞后）-> P2-3 `fix-during-status-registration`** |

- Story 正文、sprint-status、Dev Agent Record、File List 四者已一致为 `review`；仅 story-index 投影滞后（P2-3）。
- 回归风险：全量 288/288 通过，未破坏上游已 done Story 契约；6-7 产物为新增数据/文档文件 + 1 测试文件，未修改 6-1/6-2/0-6/0-7 任何禁改文件（`git diff` 实测为空）。
- 代码提交状态：6-7 实现文件均为未跟踪/未提交工作区产物（`git ls-files --others` 实测确认），与 6-3/6-4/6-5/6-6「review 阶段评未提交工作区、done-registration 阶段提交」既有模式一致；状态登记代理须在 `review -> done` 登记时提交 6-7 产物并记录 SHA。
- 范围外观察（不计入 6-7 P2）：工作区存在若干上游 Story 文档（3-6/3-7/4-1/4-2/6-3/6-4/6-5/6-6）及 story-index/ledger/sprint-status 的未提交修改，系此前各 Story status-registration 步骤遗留（Dev Agent Record `6-7-...md:398` 归类为 `HISTORICAL_OR_UNRELATED_BMAD_ARTIFACT`），全量测试通过故无回归，不影响 6-7 done 资格。

---

## Ledger Issue Review：台账绑定问题处理核对

筛选条件：归属 = `6-7-skill-content-fact-conflict-v1` 或 `PROCESS-GATE-ALL`，且状态非 `RESOLVED`/`ACCEPTED`。

| Issue ID | 归属 | 台账状态 | 触发时机 | 处理证据 | 审计判定 | 台账建议 |
| --- | --- | --- | --- | --- | --- | --- |
| `PHASE-ISSUE-014` | 6-7 | OPEN | 6-7 preflight/dev/review/done registration | 交付真实 `fact_conflict_v1` 内容（非 PLACEHOLDER_ONLY）：`prompt_template.md`（detect/resolve 双模式、FR-20/FR-21 约束、`blocking_issue` 红线）、`output_schema.json`（映射 `conflict_detected`/`conflict_resolved` payload，`additionalProperties:false` 全层排除 `blocking_issue`）、4 fixture（2 成功 detect/resolve + 2 失败 missing_option_impact/bypass_blocking_issue）、`contract.json`（`skill_id=fact_conflict_v1`、`allowed_agents=[ConflictAgent]`、`SkillLoader.load` 可加载、`validate_skill_contract` 返回空、conflict reviewer_requirement 与 6-2 `conflict.json:4-8` 严格相等）；测试证明 ConflictAgent 冲突项/证据/处理选项可执行（7/7 聚焦、288/288 全量、contracts.validate ok） | 已处理且证据充分 | `OPEN -> RESOLVED_PENDING_REVIEW`（本审计建议；done-registration 阶段以本复审 `PASS`/`Done Eligibility=YES`/`Allowed Status Transition=review -> done` + 代码提交 + 测试证据最终关闭为 `RESOLVED`，对齐 6-3/6-4/6-5/6-6 登记模式 `phase-issue-ledger.md:127-134`） |
| `PHASE-ISSUE-001` | PROCESS-GATE-ALL | OPEN | 每个 Story done registration | 本复审确立证据标准：`Verdict=PASS`/`Done Eligibility=YES`/`Allowed Status Transition=review -> done` + 代码提交 + 聚焦/全量测试 + contracts.validate ok + compileall | 证据标准已登记（PROCESS-GATE-ALL，非阻断） | `OPEN -> OPEN`（保持 PROCESS-GATE-ALL 跨 Story 门禁属性；done-registration 阶段登记本 Story 证据标准，对齐 6-3~6-6 模式） |
| `PHASE-ISSUE-015` | 6-8 | OPEN | 6-8 preflight… | 不归属 6-7（`report_generation_v1`，阻塞 3-6 真实模型切换） | 与当前 Story 无关 | `OUT_OF_SCOPE`（不得要求 6-7 修） |
| `PHASE-ISSUE-016` | 6-9 | OPEN | 6-9 preflight… | 不归属 6-7（`story_card_v1`，阻塞 3-7 真实模型切换） | 与当前 Story 无关 | `OUT_OF_SCOPE`（不得要求 6-7 修） |
| `PHASE-ISSUE-029` | runtime/fake-harness-ui-polish-follow-up | OPEN | follow-up 开工后 | 不归属 6-7（runtime/fake harness UI token 泄漏 follow-up） | 与当前 Story 无关 | `OUT_OF_SCOPE`（不得要求 6-7 修） |
| `P1-AC8-TASK3.3-CONFLICT`（预检 P1，非台账项） | 6-7（预检） | - | preflight | 实际 fixture `failure_example_bypass_blocking_issue.json:81` content 干净 + 顶层 `audit_summary` 标记 `bypass_blocking_issue`；Task 3.3 `6-7-...md:53` 已订正；测试 `tests/test_skill_content_fact_conflict.py:188-208` 覆盖；残留内联示例未订正 -> P2-2 | 核心关切（实现判断歧义）已在 dev 消解 | 关闭（非台账项，预检 P1 核心已闭环；残留 P2-2 另行跟踪） |

台账阻断总则核对（`phase-issue-ledger.md:18-20`）：`PHASE-ISSUE-014` 触发时机含 review，但其阻断规则「6-7 未 done 时，不得把 `3-4` 的真实模型切换标为完成」（`phase-issue-ledger.md:39`）只锁 `3-4` 的真实模型切换 done，**不锁 6-7 本身**；现 6-7 已交付真实内容且证据充分，满足「已处理且证据充分 -> `RESOLVED_PENDING_REVIEW`」，允许状态进入 done。`PHASE-ISSUE-001` 为 PROCESS-GATE-ALL，证据标准已登记，非阻断。

台账建议更新：
- `PHASE-ISSUE-014`：`OPEN -> RESOLVED_PENDING_REVIEW`（本审计建议）；done-registration 时 `RESOLVED_PENDING_REVIEW -> RESOLVED`，完成证据补本复审路径 + 代码提交 SHA + 测试结果，并明确「未解锁 `3-8`、未把 `3-4` 真实模型切换标为完成」。
- `PHASE-ISSUE-001`：`OPEN -> OPEN`（登记本 Story 证据标准，非阻断）。
- 新增台账更新记录行（done-registration 阶段写入）：`2026-07-08 HH:mm | PHASE-ISSUE-014 | 6-7 | review | OPEN -> RESOLVED_PENDING_REVIEW | 本复审 _bmad-output/implementation-artifacts/audits/code-review/6-7-skill-content-fact-conflict-v1-review-20260708-1750.md | bmad-code-review`，及对应 `PHASE-ISSUE-001` 行（对齐 `phase-issue-ledger.md:127-134` 6-3~6-6 模式）。

---

## Required Fixes：给修复代理的最小修复清单

> 本审计无 P0/P1，以下仅为 P2 修复项，均不阻塞 6-7 done 登记。

1. **P2-3（`fix-during-status-registration`，由状态登记代理处理）**：在 `review -> done` 登记时同步刷新 `_bmad-output/implementation-artifacts/stories/story-index.md`：
   - `:67` 6-7 状态 `ready-for-dev -> done`（done 登记后）或先 `review`（若先登记本复审）；
   - `:16` review 计数、`:14` done 计数相应更新；
   - 第 5 节 sprint-status 一致性核对追加 6-7 登记行（对齐 6-3/6-4/6-5/6-6 模式 `story-index.md:127-130`）。

2. **P2-1（`fix-before-wave-closeout`，由后续修复代理在 EPIC 6 波次收尾前处理）**：
   - `superinterviewer/skills/fixtures/skill_content/fact_conflict_v1/prompt_template.md`：在【严格边界】或【任务】段补一段说明，明确写出 FR-20:320 编排上下文：「冲突检测与点评并行产出，二者独立提交；`conflict_detected` 由 Runtime 在 `feedback_generated` 之后提交；冲突标记由点评（EvaluatorAgent）承载，本 Agent 只产出冲突项/证据/处理选项，不控制提交顺序」。
   - 可选：`tests/test_skill_content_fact_conflict.py:87-99` required_text 增加一条断言（如 `conflict_detected` 或 `feedback_generated` 串）。
   - 修复后回归：`python -B -m unittest tests.test_skill_content_fact_conflict -v` + 全量 unittest。

3. **P2-2（`fix-before-wave-closeout`，由后续修复代理在 EPIC 6 波次收尾前处理）**：
   - `_bmad-output/implementation-artifacts/stories/6-7-skill-content-fact-conflict-v1.md:332-372`：将内联失败示例 JSON 替换为实际交付的 `failure_example_bypass_blocking_issue.json` 内容（`content` 干净、顶层 `audit_summary` 标记 `bypass_blocking_issue`）。
   - `:372` 违反原因描述同步订正为：「通过顶层 `audit_summary` 标记 `bypass_blocking_issue` reviewer blocking condition，`content` 不含越权字段；该条件由 Reviewer 识别，`blocking_issue` 设置/清理归 Runtime」。
   - 纯 Story 正文文档刷新，不改 fixture/代码/测试。

> 说明：P2-1、P2-2 不在 6-7 done 登记前强制修复（分类 `fix-before-wave-closeout`）；若修复代理希望在 done 登记前一并修复，亦可，但非 done 必要条件。P2-3 由状态登记代理在登记时处理。

---

## Status Registration Handoff：给状态登记代理的结论

- Story Key：6-7-skill-content-fact-conflict-v1
- Review Verdict：PASS
- Done Eligibility：YES
- P0 Count：0
- P1 Count：0
- P2 Count：3
- P2 Disposition Summary：
  - P2-1（`prompt_template.md` 未明确写出 AC2 bullet 2 / FR-20:320 编排顺序，该 bullet 为 Runtime/EvaluatorAgent 编排上下文非 ConflictAgent 输出约束）：`fix-before-wave-closeout`
  - P2-2（Story 正文内联失败示例 `6-7-...md:332-372` 含 `content.blocking_issue`，与 AC8 / Task 3.3 / 实际 fixture 三者矛盾）：`fix-before-wave-closeout`
  - P2-3（`story-index.md` 状态快照滞后，6-7 仍 `ready-for-dev`，review 计数 0）：`fix-during-status-registration`
- Blocking Codes：无
- Allowed Status Transition：review -> done

> 满足 `Verdict：PASS` 且 `Done Eligibility：YES` 且 `P0 Count：0` 且 `P1 Count：0`，允许写 `Allowed Status Transition：review -> done`。
>
> 状态登记代理须在登记时：
> 1. 同步 story-index（P2-3）；
> 2. 在台账登记 `PHASE-ISSUE-014` `OPEN -> RESOLVED`（以本复审 + 代码提交 + 测试证据为完成证据，`RESOLVED_PENDING_REVIEW -> RESOLVED`）、`PHASE-ISSUE-001` `OPEN -> OPEN`（证据标准登记，非阻断）；
> 3. 提交 6-7 产物文件（`fact_conflict_v1/*` 7 文件 + `tests/test_skill_content_fact_conflict.py`）并记录提交 SHA（当前均为未跟踪工作区产物，对齐 6-3~6-6「done-registration 阶段提交」模式）；
> 4. **不得把 `3-4-conflict-agent-fake-harness` 的真实模型切换标为完成**（`PHASE-ISSUE-014` 阻断规则：6-7 done 只解锁 3-4 真实模型切换的前置之一，3-4 真实模型切换 done 须由后续流程单独确认）；
> 5. **不得解锁 `3-8-real-model-harness-integration`**（`3-8` 硬前置仅 6-3/6-4/6-5/6-6 四核心 Skill，不含 `fact_conflict_v1`；本 Story 不改变 `3-8` 的 `blocked` 状态）。
