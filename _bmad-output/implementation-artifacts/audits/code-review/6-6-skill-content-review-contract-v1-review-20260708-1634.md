# Code Review（代码审计）- 6-6-skill-content-review-contract-v1

> 本文件为单 Story 实现的严格只读审计。除本报告外未修改任何文件（未改 Story、台账、sprint-status、story-index、代码、schema、fixture）。
> 审计时间：2026-07-08 16:34（local，Asia/Shanghai）。
> 目标 Story：`_bmad-output/implementation-artifacts/stories/6-6-skill-content-review-contract-v1.md`。
> 工作区：`D:\Code\SuperInterviewer`，当前分支 `codex-1-5-real-eventstore-regression`，Story frontmatter `baseline_commit: 7b6932d`（即 6-5 done 提交）。
> 审计基线：6-6 实现文件均为未跟踪/未提交工作区产物（`review_contract_v1/` 目录 + `tests/test_skill_content_review_contract.py`），与 6-3/6-4/6-5 "review 阶段评未提交工作区、done-registration 阶段提交" 的既有模式一致。

---

## Verdict：PASS

理由：无 P0、无 P1。11 条 AC 全部有代码 + 测试证据（`file_path:line_number`）；六类阻塞条件与 `control-resolution-plan.md:125-130`、`contraction.md:527-532` 逐字段一致；output schema 与 `contraction.md:142-159` 逐字段一致；与 6-2 阻塞条件声明逐字段对齐（测试断言严格相等）；FA-INV-01~10 全部一致，未越界修改 6-1/6-2/0-6/0-7 任何禁改文件；聚焦测试 6/6、全量 281/281、`contracts.validate ok=true`、`compileall` 通过。仅 2 条 P2，均已登记并分类，均不阻塞 done。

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

> 预检 P1 `PF-6-6-P1-1`（`mvp_execution_design.md` "Runtime Commit Pipeline Step 6-7" 引用归属错误，非台账项）已在 dev 阶段修正：Story 正文 `6-6-skill-content-review-contract-v1.md:63` 现引用 `control-resolution-plan.md` 第 133-146 行（Step 7 二次 StateGuard）并保留 `mvp_execution_design.md:551` 作为辅助出处；References `6-6-skill-content-review-contract-v1.md:312` 现引用 `mvp_execution_design.md` §3.1 第 540-554 行（第 551 行二次 StateGuard）。原 `141-146`/`135-146` 误引已消除。该预检 P1 关闭，不计入本审计 P1。

---

## P2：可后续处理但需记录的问题

### P2-1｜story-index.md 状态快照滞后

- 现象：`story-index.md:66` 将 `6-6-skill-content-review-contract-v1` 列为 `ready-for-dev`；`story-index.md:16` 仍写 `Status = review | 0（无）`、`story-index.md:14` done 计数仍为 36（未含 6-6）。
- 实际状态：Story 正文 `6-6-skill-content-review-contract-v1.md:7`（`Status: review`）与 `sprint-status.yaml:82`（`6-6-skill-content-review-contract-v1: review`）已一致为 `review`。
- 判定：仅为生成索引滞后（story-index 投影未刷新），Story 正文与 sprint-status 已一致，不影响真实执行门禁。
- 分类：`fix-during-status-registration`（按 P2 硬性规则：story-index 仅表现为当前 Story 状态快照滞后，且 Story 正文与 sprint-status 已一致，必须分类为 `fix-during-status-registration`，不得分类为 `fix-before-next-story`）。
- 不阻塞 `Done Eligibility：YES`。

### P2-2｜report 失败 fixture 的 `state_valid` 语义标注与 prompt template 自身定义不一致

- 现象：`failure_example_report_unresolved_conflict.json:19` 设 `policy_checks.state_valid=false`，并在 `:24` audit_summary 标注 "对应 policy_checks.state_valid=false，因为草稿与 current_blocking_issue=fact_conflict 的会话状态不匹配"。
- 冲突点：本 Story 交付的 `prompt_template.md:24` 将 `state_valid` 定义为"草稿是否没有携带 `next_state`、`state_change`、`transition`、`commit_intent`、`event_type` 等 Runtime 专属控制字段"（即仅"禁用控制字段"判定）。而 report 失败 fixture 把 `state_valid=false` 归因于"草稿与 fact_conflict 会话状态不匹配"（属"状态影响"判定，而非"禁用控制字段"判定）。两者语义不一致。
- 设计依据核对：`contraction.md:154` 定义 `state_valid` 为"状态字段/状态影响校验结果"（含"状态影响"），故该 fixture 与 `contraction.md` 宽义解读一致，但与本 Story 自己的 `prompt_template.md:24` 窄义定义矛盾。按 prompt 的判定规则（`prompt_template.md:39`），report 专属阻塞条件"存在未解决事实冲突"（`control-resolution-plan.md:129`、`contraction.md:531`）命中即应直接 `blocking_error`，无需也不应额外把 `state_valid` 置为 `false`。
- 影响评估：`decision=blocking_error` 本身正确；AC8 由 `failure_example_story_card_unreviewed_missing.json` 满足（该 fixture 将"未标记 unreviewed"映射到 `schema_valid=false`，与 prompt 的 `schema_valid` 定义自洽，无此问题）；report fixture 为 Task 3.3"建议补充"项，非 AC 强制；未违反 AC9（fixture 未包含任何禁用字段，`assert_no_forbidden_fields` 通过）；未违反任何控制边界。故不阻塞 done。
- 残留风险：该 fixture 是 `3-8-real-model-harness-integration` 真实模型渲染 prompt 后的输出结构基准之一（`6-6-skill-content-review-contract-v1.md:96`）；`state_valid` 语义标注与 prompt 自身定义不一致，可能误导真实模型对 `state_valid` 的判定口径。
- 分类：`fix-before-integration`（影响 `3-8` 真实 runtime/集成 Story 基准，但不影响当前 Story 登记 done）。
- 不阻塞 `Done Eligibility：YES`。

---

## P2 Disposition：逐条列出每个 P2 的处理结论

| P2 ID | 问题 | 分类 | 是否阻塞 6-6 done | 处理结论 |
| --- | --- | --- | --- | --- |
| P2-1 | story-index.md 状态快照滞后（6-6 仍为 ready-for-dev，review 计数 0） | `fix-during-status-registration` | 否 | 由状态登记代理在 `review -> done` 登记时同步刷新 story-index（6-6 状态、review 计数、done 计数），对齐 6-3/6-4/6-5 登记模式 |
| P2-2 | report 失败 fixture `state_valid=false` 语义标注与 `prompt_template.md:24` 自身定义不一致 | `fix-before-integration` | 否 | 在 `3-8` 真实模型接入前修复：将 `failure_example_report_unresolved_conflict.json` 的 `state_valid` 改为 `true`（report 草稿未携带禁用控制字段），audit_summary 改为仅归因于 report 专属阻塞条件"存在未解决事实冲突"（该条件本身即触发 `blocking_error`）；同步调整 `tests/test_skill_content_review_contract.py:219` 对应断言 |

> 无未分类 P2。`BLOCKED_P2_TRIAGE_OR_FIX_REQUIRED` 不适用。

---

## AC Trace Matrix：每条 AC 对应代码、测试、证据

| AC | 要求 | 代码证据 | 测试证据 | 结论 |
| --- | --- | --- | --- | --- |
| AC1 | 中文 prompt template，含 6 个变量占位符，覆盖六类 output_type，tool_result 留 Dev Notes | `prompt_template.md:5-10`（6 占位符）、`:17`（tool_result 条件需要声明）、`:29-34`（六类 output_type） | `tests/test_skill_content_review_contract.py:94-102`（6 占位符断言）、`:116`（无 PLACEHOLDER_ONLY） | 满足 |
| AC2 | 六类阻塞条件与 `control-resolution-plan.md:121-131`、`contraction.md:524-533` 逐字段一致，不得意译/合并 | `prompt_template.md:29-34`；`contract.json:184-231`（reviewer_requirement） | `tests/test_skill_content_review_contract.py:108-113`（逐条字符串断言）；`tests/test_skill_content_review_contract.py:171-174`（与 6-2 fixture 严格相等） | 满足（与 `control-resolution-plan.md:125-130`、`contraction.md:527-532` 逐字段核对一致，含 `与当前 lifecycle_state 不匹配`） |
| AC3 | 输出边界：只输出 ReviewResult，不提交事件/写状态/调用写工具 | `prompt_template.md:13-14`（"只能输出 ReviewResult""不能提交事件""不能写状态""不能调用任何写工具"） | `tests/test_skill_content_review_contract.py:104-106`（边界字符串断言） | 满足 |
| AC4 | 禁用输入：不接收 hidden chain-of-thought | `prompt_template.md:15`（"你不接收 hidden chain-of-thought..."） | `tests/test_skill_content_review_contract.py:107`（断言） | 满足 |
| AC5 | 六项 policy_checks 逐一布尔判定 + 综合 decision | `prompt_template.md:19-26`（六项定义）、`:36-41`（decision 规则，含专属阻塞条件优先） | `tests/test_skill_content_review_contract.py:145`（policy_checks.required 六项）、`:144`（decision 三态 enum） | 满足 |
| AC6 | output payload schema 字段完整对应 ReviewResult（`contraction.md:138-159`） | `output_schema.json:8-22`（13 必需字段）、`:52-59`（decision enum）、`:74-104`（policy_checks 六项）、`:106-119`（hash/summary/created_at） | `tests/test_skill_content_review_contract.py:126-146`（required 集合、decision enum、policy_checks 集合、禁用字段扫描） | 满足（与 `contraction.md:142-159` 逐字段一致） |
| AC7 | 成功 fixture：六项 policy_checks 全 true，decision=accepted | `success_example_feedback_accepted.json:8`（accepted）、`:11-18`（六项 true）、`:19`（hash 非 null） | `tests/test_skill_content_review_contract.py:176-190`（accepted、全 true、hash 非空、schema 校验 allowed、禁用字段扫描） | 满足 |
| AC8 | blocking_error 失败 fixture（建议 story_card 未标记 unreviewed），标注触发阻塞条件与对应 policy_checks 字段 | `failure_example_story_card_unreviewed_missing.json:8`（blocking_error）、`:10`（issues 标注"未标记 unreviewed"）、`:16`（schema_valid=false）、`:24`（audit_summary 标注对应 policy_checks.schema_valid） | `tests/test_skill_content_review_contract.py:192-206`（blocking_error、schema_valid=false、audit_summary 含"未标记 unreviewed"、hash null、schema allowed） | 满足 |
| AC9 | schema 与所有 fixture 不得包含禁用字段 next_state/state_change/transition/commit_intent/event_type | `output_schema.json:7,40,76`（additionalProperties:false，顶层+policy_checks）；三 fixture 均无禁用字段 | `tests/test_skill_content_review_contract.py:35-41`（FORBIDDEN_FIELDS 集合）、`:69-81`（递归扫描）、`:146/:190/:206/:222`（对 schema 与三 fixture 均断言） | 满足 |
| AC10 | Dev Notes 写明与 3-5/3-8 关系（3-5 真实模型切换用本 Skill；3-8 四核心前置之一） | `6-6-skill-content-review-contract-v1.md:91-92`（依赖前置）、`:302`（Skill 内容三要素末尾声明） | 文档证据（Dev Notes） | 满足 |
| AC11 | Dev Notes 写明与 6-2 关系（6-2 结构层 vs 本 Story 内容层，逐字段对齐，不得第二套表述） | `6-6-skill-content-review-contract-v1.md:89`（强关联依赖）、`:307`（Project Structure Notes）；`contract.json:180-238`（reviewer_requirement 与 6-2 对齐） | `tests/test_skill_content_review_contract.py:171-174`（contract.reviewer_requirement 与 6-2 fixture 严格 `assertEqual`） | 满足（question/next_actions/report/story_card fixture 逐字段核对一致） |

---

## Boundary Check：逐条核对控制边界

权威不变量出处：`final-architecture-v1.md:249-260`。本 Story 声明边界：`6-6-skill-content-review-contract-v1.md:57-84`。

| 不变量 | 出处 | 本 Story 一致性 | 证据 |
| --- | --- | --- | --- |
| FA-INV-01 Runtime 唯一 CONTROL_PLANE | `final-architecture-v1.md:251` | 一致 | 本 Skill 只声明 prompt/schema/fixture，不持控制面；`contract.json` 无控制面字段 |
| FA-INV-02 Runtime 唯一 STATE OWNER | `final-architecture-v1.md:252` | 一致 | 不写 events.jsonl/state.json；output_schema 无状态写入字段；`output_schema.json:106-110` accepted_draft_hash 仅为审查侧摘要 |
| FA-INV-03 Runtime 唯一 FLOW OWNER | `final-architecture-v1.md:253` | 一致 | `prompt_template.md:14`（不决定 lifecycle_state 迁移、不设置/清理 blocking_issue） |
| FA-INV-04 Agent Layer 只拥有 EXECUTION | `final-architecture-v1.md:254` | 一致 | 本 Skill 属 POLICY_LAYER 校验协议（`final-architecture-v1.md:198`），不做审查推理执行 |
| FA-INV-05 Tool Router 只拥有 TOOL ACCESS | `final-architecture-v1.md:255` | 一致 | 本 Story 不涉及 ToolRequest；`contract.json:233-237` tool_result 仅"条件需要"声明 |
| FA-INV-06 Memory Layer 只拥有 MEMORY | `final-architecture-v1.md:256` | 一致 | fixture 全为虚构占位文本（`6-6:82`）；不保存用户事实 |
| FA-INV-07 Policy 由 Runtime 强制，ReviewerAgent 只返回审查结果 | `final-architecture-v1.md:257` | 一致（核心不变量） | `prompt_template.md:13-14`；ReviewResult 是信号不是动作；accepted 后仍需 Runtime 二次 StateGuard（`6-6:63` 引 `control-resolution-plan.md:133-146` Step 7） |
| FA-INV-08 框架输出须降级为 AgentDraft/ToolResult/ReviewResult | `final-architecture-v1.md:258` | 一致 | 本 Skill 输出仅 ReviewResult；`output_schema.json` 即 ReviewResult payload |
| FA-INV-09 events.jsonl 事实源 / state.json 快照 | `final-architecture-v1.md:259` | 一致 | 不触碰事实源/快照 |
| FA-INV-10 blocking_issue=fact_conflict 正交阻塞 | `final-architecture-v1.md:260` | 一致 | ReviewResult 不得自带 blocking_issue 设置；`prompt_template.md:14`（不设置/清理 blocking_issue）；conflict 阻塞条件"绕过 blocking_issue"仅为审查判定（`prompt_template.md:31`） |

**禁改文件边界核对**（`6-6-skill-content-review-contract-v1.md:76`）：`git diff --name-only 7b6932d -- superinterviewer/skills/loader.py superinterviewer/skills/enforcement.py superinterviewer/skills/reviewer_requirement.py superinterviewer/skills/errors.py superinterviewer/skills/fixtures/reviewer_requirements/* superinterviewer/contracts/*` 结果为空 -> 未越界修改 6-1/6-2/0-6/0-7 任何禁改文件。PASS。

**fake/stub/real runtime 策略**：本 Story 不做任何模型调用（`6-6:94-96`）；交付物为数据/文档文件，无新增可执行代码模块；fixture 用于 6-1 加载测试 / 3-5 fake harness 固定返回 / 3-8 真实模型输出基准。无"用 fake 冒充 real"。PASS。

---

## Test Evidence：列出测试命令和结果

| 命令 | 结果 | 证据 |
| --- | --- | --- |
| `python -B -m unittest tests.test_skill_content_review_contract -v` | 6/6 OK | 6 个测试全过：prompt template 边界+阻塞条件、output schema 映射、contract 与 SkillLoader/6-2 对齐、success accepted、story_card blocking_error、report blocking_error |
| `python -B -m superinterviewer.contracts.validate` | `ok=True` | 契约校验通过（含 review_contract_v1 新增 schema/fixture） |
| `python -B -m unittest discover -s tests -p "test_*.py" -q` | 281/281 OK | 全量回归无破坏（6-5 done 时为 275，+6 本 Story 聚焦测试 = 281，符合预期） |
| `python -B -m compileall -q superinterviewer tests` | exit 0 | 字节码编译通过 |

测试质量评估：
- 成功路径：`test_success_example_when_checked_against_contract_is_accepted`（accepted + 六项 true + schema 校验 allowed）。
- 失败路径：`test_story_card_failure_example_marks_blocking_error_and_schema_policy_failure`、`test_report_failure_example_marks_unresolved_conflict_blocking_error`（两条 blocking_error，含 hash 为 null、专属阻塞条件 audit_summary 标注）。
- 边界路径：`test_contract_when_loaded_aligns_with_skill_loader_and_reviewer_requirements` 覆盖 `SkillContractEnforcer.check_allowed_agent` 对 ReviewerAgent 放行、对 WriterAgent 拒绝（`tests/test_skill_content_review_contract.py:169-170`）；`assert_no_forbidden_fields` 递归扫描 schema 与三 fixture。
- 行为 vs 实现细节：测试既校验结构（字段集合、enum、required），也校验行为（SkillLoader 实际加载、Enforcer 实际 allow/deny、schema 实际校验 allowed）。覆盖充分。

---

## Status Consistency：Story 状态、sprint-status、Dev Agent Record、File List、story-index 一致性

| 项 | 期望 | 实际 | 一致性 |
| --- | --- | --- | --- |
| Story 正文 Status | review | `6-6-skill-content-review-contract-v1.md:7` = `review` | 一致 |
| sprint-status.yaml | review | `sprint-status.yaml:82` = `6-6-skill-content-review-contract-v1: review` | 一致 |
| Dev Agent Record | 完整 | Context Reference `6-6:320-324`、Agent Model Used=GPT-5 Codex `6-6:328`、Debug Log `6-6:330-336`、Completion Notes `6-6:338-343`、File List `6-6:345-355`、Change Log `6-6:357-359` | 一致（完整） |
| File List | 与实际改动一致 | 6-6 正文/ sprint-status / 5 个 review_contract_v1 产物 / 1 个测试文件，均与 `git status` 实测一致（产物为未跟踪新文件，符合 review 阶段未提交模式） | 一致 |
| story-index.md | review | `story-index.md:66` = `ready-for-dev`（滞后）、`:16` review 计数=0、`:14` done 计数=36 | **不一致（快照滞后）-> P2-1 `fix-during-status-registration`** |

- Story 正文、sprint-status、Dev Agent Record、File List 四者已一致为 `review`；仅 story-index 投影滞后（P2-1）。
- 回归风险：全量 281/281 通过，未破坏上游已 done Story 契约；6-6 产物为新增数据/文档文件，未修改 6-1/6-2/0-6/0-7 任何禁改文件。
- 范围外观察（不计入 6-6 P2）：工作区存在若干上游 Story 文档（3-6/3-7/4-1/4-2/6-3/6-4/6-5）及 story-index/ledger 的未提交修改，系此前各 Story status-registration 步骤遗留，非 6-6 产生，全量测试通过故无回归，不影响 6-6 done 资格。

---

## Ledger Issue Review：台账绑定问题处理核对

筛选条件：归属 = `6-6-skill-content-review-contract-v1` 或 `PROCESS-GATE-ALL`，且状态非 `RESOLVED`/`ACCEPTED`。

| Issue ID | 归属 | 台账状态 | 触发时机 | 处理证据 | 审计判定 | 台账建议 |
| --- | --- | --- | --- | --- | --- | --- |
| `PHASE-ISSUE-013` | 6-6 | OPEN | 6-6 preflight/dev/review/done | 交付真实 `review_contract_v1` 内容（非 PLACEHOLDER_ONLY）：`prompt_template.md`（六类阻塞条件逐字段对齐 `control-resolution-plan.md:125-130`/`contraction.md:527-532`）、`output_schema.json`（对齐 `contraction.md:142-159`）、3 个 fixture、`contract.json`（`allowed_agents=[ReviewerAgent]`，`SkillLoader.load` 可加载，`validate_skill_contract` 返回空）；测试证明 ReviewerAgent 阻塞条件可执行（6/6 聚焦、281/281 全量、contracts.validate ok） | 已处理且证据充分 | `OPEN -> RESOLVED_PENDING_REVIEW`（本审计建议；done-registration 阶段以本复审 `PASS`/`Done Eligibility=YES`/`Allowed Status Transition=review -> done` + 代码提交 + 测试证据最终关闭为 `RESOLVED`，对齐 6-3/6-4/6-5 登记模式 `phase-issue-ledger.md:128-132`） |
| `PHASE-ISSUE-001` | PROCESS-GATE-ALL | OPEN | 每个 Story done registration | 本复审确立证据标准：`Verdict=PASS`/`Done Eligibility=YES`/`Allowed Status Transition=review -> done` + 代码提交 + 聚焦/全量测试 + contracts.validate ok + compileall | 证据标准已登记（PROCESS-GATE-ALL，非阻断） | `OPEN -> OPEN`（保持 PROCESS-GATE-ALL 跨 Story 门禁属性；done-registration 阶段登记本 Story 证据标准，对齐 6-3/6-4/6-5 模式） |
| `PHASE-ISSUE-029` | runtime/fake-harness-ui-polish-follow-up | OPEN | follow-up 开工后 | 不归属 6-6 | 与当前 Story 无关 | `OUT_OF_SCOPE`（不得要求 6-6 修） |
| `PF-6-6-P1-1`（预检 P1，非台账） | 6-6（预检） | - | preflight | Story 正文 `6-6:63`、`6-6:312` 已修正 `mvp_execution_design.md` "Runtime Commit Pipeline Step 6-7" 误引为 `control-resolution-plan.md:133-146` + `mvp_execution_design.md:551` | 已在 dev 修正 | 关闭（非台账项，预检 P1 已闭环） |

台账阻断总则核对（`phase-issue-ledger.md:18-20`）：`PHASE-ISSUE-013` 触发时机含 review，但其阻断规则"6-6 未 done 时 3-8 保持 blocked"只锁 `3-8` 的 done，不锁 6-6 本身；现 6-6 已交付真实内容且证据充分，满足"已处理且证据充分 -> RESOLVED_PENDING_REVIEW"，允许状态进入 done。`PHASE-ISSUE-001` 为 PROCESS-GATE-ALL，证据标准已登记，非阻断。

台账建议更新：
- `PHASE-ISSUE-013`：`OPEN -> RESOLVED_PENDING_REVIEW`（本审计建议）；done-registration 时 `RESOLVED_PENDING_REVIEW -> RESOLVED`，完成证据补本复审路径 + 代码提交 SHA + 测试结果，并明确"未解锁 3-8"。
- `PHASE-ISSUE-001`：`OPEN -> OPEN`（登记本 Story 证据标准，非阻断）。
- 新增台账更新记录行（done-registration 阶段写入）：`2026-07-08 HH:mm | PHASE-ISSUE-013 | 6-6 | review | OPEN -> RESOLVED_PENDING_REVIEW | 本复审 _bmad-output/implementation-artifacts/audits/code-review/6-6-skill-content-review-contract-v1-review-20260708-1634.md | bmad-code-review`，及对应 `PHASE-ISSUE-001` 行。

---

## Required Fixes：给修复代理的最小修复清单

> 本审计无 P0/P1，以下仅为 P2 修复项，均不阻塞 6-6 done 登记。

1. **P2-1（`fix-during-status-registration`，由状态登记代理处理）**：在 `review -> done` 登记时同步刷新 `_bmad-output/implementation-artifacts/stories/story-index.md`：
   - `:66` 6-6 状态 `ready-for-dev -> done`（done 登记后）或先 `review`（若先登记本复审）；
   - `:16` review 计数、`:14` done 计数相应更新；
   - 第 5 节 sprint-status 一致性核对追加 6-6 登记行（对齐 6-3/6-4/6-5 模式 `story-index.md:127-129`）。

2. **P2-2（`fix-before-integration`，由后续修复代理在 3-8 接入前处理）**：
   - `superinterviewer/skills/fixtures/skill_content/review_contract_v1/failure_example_report_unresolved_conflict.json:19`：`state_valid` 由 `false` 改为 `true`（report 草稿未携带禁用控制字段）。
   - `:24` audit_summary 改为仅归因于 report 专属阻塞条件"存在未解决事实冲突"（该条件本身即触发 `blocking_error`，见 `prompt_template.md:39`），不再标注"对应 policy_checks.state_valid=false"。
   - `tests/test_skill_content_review_contract.py:219`：将 `self.assertIs(policy_checks["state_valid"], False)` 调整为对应新语义的断言（如 `self.assertIs(policy_checks["state_valid"], True)`，并保留 `decision=blocking_error` 与 audit_summary 含"存在未解决事实冲突"断言）。
   - 修复后回归：`python -B -m unittest tests.test_skill_content_review_contract -v` + `python -B -m superinterviewer.contracts.validate` + 全量 unittest。

> 说明：P2-2 不在 6-6 done 登记前强制修复（分类 `fix-before-integration`）；若修复代理希望在 done 登记前一并修复，亦可，但非 done 必要条件。

---

## Status Registration Handoff：给状态登记代理的结论

- Story Key：6-6-skill-content-review-contract-v1
- Review Verdict：PASS
- Done Eligibility：YES
- P0 Count：0
- P1 Count：0
- P2 Count：2
- P2 Disposition Summary：
  - P2-1（story-index.md 状态快照滞后）：`fix-during-status-registration`
  - P2-2（report 失败 fixture `state_valid` 语义标注与 prompt template 自身定义不一致）：`fix-before-integration`
- Blocking Codes：无
- Allowed Status Transition：review -> done

> 满足 `Verdict：PASS` 且 `Done Eligibility：YES` 且 `P0 Count：0` 且 `P1 Count：0`，允许写 `Allowed Status Transition：review -> done`。
>
> 状态登记代理须在登记时：(1) 同步 story-index（P2-1）；(2) 在台账登记 `PHASE-ISSUE-013` `OPEN -> RESOLVED`（以本复审 + 代码提交 + 测试证据为完成证据）、`PHASE-ISSUE-001` `OPEN -> OPEN`（证据标准登记，非阻断）；(3) 提交 6-6 产物文件（`review_contract_v1/*` + `tests/test_skill_content_review_contract.py`）并记录提交 SHA；(4) **不得解锁 `3-8-real-model-harness-integration`**（3-8 解除阻塞须由后续 Sprint Planning 重新确认；本 Story 仅满足四核心 Skill 前置之一）。
