# Story 6-4 Code Review（严格审计报告）

- 目标 Story：`6-4-skill-content-question-generation-v1`（question_generation_v1 Skill 内容定义：中文 prompt template + output payload schema + 成功/失败示例 fixture + 完整 `SkillContract` 实例）
- 审计类型：单 Story code-review（只读审计，除本报告外不修改任何文件）
- 审计时间：2026-07-08 01:53（Asia/Shanghai，+08:00）
- 审计基线分支：`codex-1-5-real-eventstore-regression`
- 审计基线 commit：`f766a1e`（= Story `baseline_commit` `f766a1eb84bf5d16d12f42d073dde965d316faf3`，= 前置 6-3 done 提交，= 当前 HEAD）
- 审计 Agent Model：Claude Code（bmad-code-review workflow）

---

## Verdict：PASS

## Done Eligibility：YES

## Done Blockers：无

---

## P0：必须阻塞 done 的问题

无。

## P1：必须修复后才能 done 的问题

无。

## P2：可后续处理但需记录的问题

| P2 ID | 问题 | 证据 |
| --- | --- | --- |
| P2-1 | Story 正文 Dev Notes「Skill 内容三要素」段（`6-4-skill-content-question-generation-v1.md:104-340`）与实际交付物不一致：(a) 正文 schema 字段表（`:176-183`）与 JSON Schema 块（`:187-211`，`required` `:190` 仅 `question_id/coverage_id/question_text/rationale/source_refs`）均**缺 `coverage_name`**，而实际交付物按 AC4 / `contraction.md:319`（`current_question` 含 `coverage_name`）正确补齐了 `coverage_name`（`output_schema.json:12,26-29`、`contract.json:46,60-63`、两个成功 fixture `:12`、两个失败 fixture `:12`）；正文 prompt 输出格式示例（`:154-170`）亦缺 `coverage_name`。(b) 正文失败样例 1（`:280-305`，`warnings:[]` `:302`、无 `audit_summary`）与失败样例 2（`:311-336`，`warnings:["未关联到具体考点"]` `:333`、无 `audit_summary`）与实际交付物不一致——实际交付物按 P1-3 裁定补齐了 `blocking_condition:*` 警告与 `audit_summary`（`failure_example_story_library_reference.json:31-34`、`failure_example_no_coverage.json:31-34`）。Dev Agent Record「Implementation Plan/Completion Notes」（`:364-366,384-385`）已记录这些裁定，但未回写正文 prose。 | stale prose `6-4-skill-content-question-generation-v1.md:154-170,176-211,220-340`；实际交付 `output_schema.json:12,26-29`、`contract.json:46,60-63`、`success_example_initial.json:12`、`success_example_follow_up.json:12`、`failure_example_story_library_reference.json:12,31-34`、`failure_example_no_coverage.json:12,31-34`；裁定记录 `6-4-skill-content-question-generation-v1.md:364-366,384-385`；权威字段 `contraction.md:319` |
| P2-2 | `story-index.md` 状态快照滞后：6-4 仍显示 `ready-for-dev`（`story-index.md:64`），总览显示 `Status = review \| 0`（`story-index.md:16`），与 Story 正文（`review`，`6-4-skill-content-question-generation-v1.md:7`）和 `sprint-status.yaml`（`review`，`sprint-status.yaml:80`）不一致。 | `story-index.md:16,64`；Story 正文 `6-4-skill-content-question-generation-v1.md:7`；`sprint-status.yaml:80` |
| P2-3 | 仓库内存在两份不一致的 `question_generation_v1` SkillContract 定义：(a) 已提交的 0-6 占位 fixture `contracts/fixtures/skill_contract/question_generation_v1.json`（`prompt_template:"PLACEHOLDER_ONLY: question_generation_v1 prompt content deferred to Story 6-4"`、`content_schema` 仅 `x-placeholder`、`blocking_conditions:[]`）；(b) 6-4 未提交的真实交付 `skills/fixtures/skill_content/question_generation_v1/contract.json`（真实 prompt + 完整 content_schema + 6 条 blocking_conditions）。0-6 占位现已陈旧（仍声明「deferred to Story 6-4」），且 6-4 contract 未注册进默认 runtime registry（`SkillLoader.load("question_generation_v1")` 默认 `SkillNotFoundError`；6-4 测试用临时 registry 规避，系 preflight P2-2 已批准的决策）。3-8 真实模型接入须明确以 6-4 交付物为权威，并解决注册/发现机制。 | 0-6 占位 `superinterviewer/contracts/fixtures/skill_contract/question_generation_v1.json:2-18`；6-4 交付 `superinterviewer/skills/fixtures/skill_content/question_generation_v1/contract.json:1-200`；loader 默认 registry `superinterviewer/skills/loader.py:16,29-43`；测试临时 registry `tests/test_skill_content_question_generation.py:100-116` |
| P2-4 | AC7 禁用字段守恒的测试覆盖非穷尽：`assert_no_forbidden_fields` 已对 `output_schema.json`（`tests/test_skill_content_question_generation.py:98`）与 4 个 fixture（`:131,145,159` + success 子测试）调用，但未对 `contract.json` 显式断言无禁用字段。AC7（`6-4-skill-content-question-generation-v1.md:33`）要求「output payload schema 与所有 fixture 均不得包含禁用字段」；contract.json 实测无禁用字段键（`additionalProperties:false` content_schema + 12 字段均非禁用字段，`contract.json:1-200`），且 `validate_skill_contract(loaded)==[]`（`tests/test_skill_content_question_generation.py:116`）间接保证，但缺直接断言。 | 测试 `tests/test_skill_content_question_generation.py:38-50,98,131,145,159`；contract `contract.json:1-200`；validator `skill_contract_validate.py:124-143` |
| P2-5 | prompt 双表示与 3-8 渲染源澄清：`contract.json` 的 `prompt_template` 字段（`contract.json:110`）为渲染安全字符串（仅含 6 个 `{var}` 占位符、无字面花括号，可直接 `str.format`），满足 AC1「可直接被 AgentHarness.run 在渲染变量后发给模型使用」；但独立 `prompt_template.md`（AC1.1 落地文件）含 ```json 代码围栏与字面 `{`/`}`（`prompt_template.md:40-56`），若 3-8 误用 `.md` 文本做 `str.format` 会抛 `KeyError`/解析错误。3-8 真实模型接入须以 `contract.json` 的 `prompt_template` 字段为渲染源（或对 `.md` 转义花括号）。本项不构成 6-4 缺陷（权威 prompt 已渲染安全，AC1 满足），仅作 3-8 集成前置提示。 | 渲染安全字段 `contract.json:110`；含字面花括号的 `.md` `prompt_template.md:40-56`；3-2 fake harness 不渲染 prompt（`superinterviewer/agents/writer_agent.py:57-87` 固定输出）；3-8 尚未实现（`sprint-status.yaml:63` blocked） |

## P2 Disposition

| P2 ID | 分类 | 结论 |
| --- | --- | --- |
| P2-1 | `fix-before-wave-closeout` | 属 Story 正文文档刷新/内部一致性问题：实际交付物正确且为下游权威消费对象，不影响任何下游 Story 开工预检（6-5~6-9 前置为 6-1，非 6-4 prose）、前置产物路径、接口契约（实际文件即契约）或测试证据（测试用实际文件）。按 P2 硬性规则，此类文档刷新/非阻塞清洁度问题归 `defer` 或 `fix-before-wave-closeout`。考虑到 prose 展示的失败样例**缺失 `audit_summary`/`blocking_condition` 警告且缺 `coverage_name`**，可能误导 EPIC 6 同波 Skill（6-5~6-9，均 `ready-for-dev`）作者照抄，故归 `fix-before-wave-closeout`：在 EPIC 6 Skill 内容波收尾前刷新「三要素」段，使其与实际交付物 + Dev Agent Record 裁定（`:364-366,384-385`）+ `contraction.md:319` 一致。不阻塞 6-4 done。 |
| P2-2 | `fix-during-status-registration` | `story-index.md` 仅表现为当前 Story 状态快照滞后；Story 正文状态（`review`）与 `sprint-status.yaml`（`review`）已一致。按 P2 硬性规则，此类必须分类为 `fix-during-status-registration`，不得分类为 `fix-before-next-story`。由状态登记代理在 `review -> done` 登记时同步推进 6-4 索引状态并刷新总览计数。 |
| P2-3 | `fix-before-integration` | 影响 `3-8-real-model-harness-integration`（集成/真实 runtime Story）：3-8 须以 6-4 交付物为权威并解决 contract 注册/发现机制（更新 0-6 占位或将 6-4 contract 纳入可加载 registry）。不影响当前 6-4 登记 done（6-4 已在自身范围内交付真实内容并经测试证明可被 `SkillLoader` 加载）；修复属 0-6/3-8 范畴，不在 6-4 `可修改文件位置`（`6-4-skill-content-question-generation-v1.md:71-77`）内。按规则「影响 3-8 或任何集成/真实 runtime Story，但不影响当前 Story 登记 done」→ `fix-before-integration`。 |
| P2-4 | `defer` | contract.json 无禁用字段由 12 字段 `SKILL_CONTRACT_FIELDS` 构造保证（`skill_contract_validate.py:21-23`，禁用字段不在其中），且 `validate_skill_contract(loaded)==[]`（测试 `:116`）间接验证。属非阻塞测试补强/清洁度问题，不影响后续 Story 开工或集成。 |
| P2-5 | `fix-before-integration` | 影响 `3-8-real-model-harness-integration`（真实模型 prompt 渲染）：3-8 须以 `contract.json` 的 `prompt_template` 字段（渲染安全）为渲染源，避免对含字面花括号的 `prompt_template.md` 直接 `str.format`。不影响当前 6-4 登记 done（AC1 已由渲染安全的 `contract.json` 字段满足，3-2 fake harness 不渲染 prompt）。属 3-8 实现范畴。 |

无未分类 P2。无 `BLOCKED_P2_TRIAGE_OR_FIX_REQUIRED`。

---

## AC Trace Matrix

| AC | 代码证据 | 测试证据 | 结论 |
| --- | --- | --- | --- |
| AC 1（完整可用中文 prompt template，含 `{resume_snippet}`/`{job_snippet}`/`{coverage_context}`/`{question_mode}`/`{current_question}`/`{current_answer}` 占位符，非伪代码/占位；覆盖 initial/follow_up 两模式且输出结构一致） | `prompt_template.md:7-12`（6 占位符清单）、`:25,31`（initial/follow_up 两分支）、`:37-56`（统一单一 JSON 输出格式，两模式复用）、`:1-59`（完整可用文本，非 PLACEHOLDER_ONLY）；`contract.json:110`（SkillContract `prompt_template` 字段为非空真实摘要且渲染安全，仅含 6 个 `{var}` 占位符，`skill_contract_validate.py:133` `require_non_empty_string` 校验） | `tests/test_skill_content_question_generation.py:63-81`（断言 6 占位符存在、`"initial"`、`"follow_up"`、`"禁止输出：故事库主动引用"`、`"每次只能输出一个问题或一个追问"`、不含 `"PLACEHOLDER_ONLY"`） | 覆盖 ✅ |
| AC 2（prompt 写出业务约束：单题输出 FR-6；每题关联 ≥1 `coverage_id` FR-5；保存 `rationale` FR-5/FR-10；禁止主动引用故事库 FR-5/`mvp_execution_design.md:111`；追问引用当前回答具体内容/缺口且不重置考点进展 FR-10） | `prompt_template.md:15`（单题输出，对齐 FR-6 `prd-rewritten-v2.1.md:175`）、`:16`（每题关联 `coverage_id`+`coverage_name`，对齐 FR-5 `:163`/FR-6 `:176`）、`:17`（保存 `rationale`，对齐 FR-5 `:164`）、`:18`（禁止输出：故事库主动引用，措辞与 `mvp_execution_design.md:111` 一致，对齐 FR-5 `:166`）、`:34-35`（追问引用 `current_answer` 具体内容/缺口且不重置考点进展，对齐 FR-10 `:220,222`）；`contract.json:110` prompt 摘要同述 | `tests/test_skill_content_question_generation.py:79-80`（断言 `"禁止输出：故事库主动引用"`、`"每次只能输出一个问题或一个追问"`） | 覆盖 ✅ |
| AC 3（prompt 写出来源引用约束：可引用简历/岗位片段，追问可引用当前回答片段，不得引用故事库，对应 `contraction.md:549`） | `prompt_template.md:19`（`source_refs[].source_type` 只能 `resume`/`job`/`answer`，不得引用故事库/故事卡片）；`contract.json:175-191`（`source_ref_policy.agent_generated_content_requires_source_refs=true`、`requirements_by_output_type.question="可引用简历/岗位片段；追问可额外引用当前回答片段；不得引用故事库或故事卡片。"`） | `tests/test_skill_content_question_generation.py:96-97`（断言 `source_type` enum=`["resume","job","answer"]`、不含 `"story_card"`） | 覆盖 ✅ |
| AC 4（output payload schema 映射 `AgentDraft.content`(question)/`question_created` payload(`question_id`/`coverage_id`/`question`/`rationale`)/`CliViewModel.current_question`(`question_id`/`question_text`/`coverage_id`/`coverage_name`/`rationale`/`source_refs`)） | `output_schema.json:9-16`（`required`=`question_id`/`coverage_id`/`coverage_name`/`question_text`/`rationale`/`source_refs`，对齐 `contraction.md:319` `current_question` 六字段）；`output_schema.json:6` 与 `contract.json:40`（`x-runtime_mapping="content.question_text -> question_created.payload.question"`，桥接 Skill `question_text` 与事件 payload `question`（`contraction.md:564`），P1-1 裁定 `6-4-...md:364`）；`contract.json:33-108`（`output_schema.output_type="question"`、`content_schema` 与 `output_schema.json` 一致，测试 `:114` 断言相等）；`output_schema.json` 映射 `AgentDraft.content`（`output_type=question`，`contraction.md:519`） | `tests/test_skill_content_question_generation.py:83-98`（断言 `required` 集合=`{question_id,coverage_id,coverage_name,question_text,rationale,source_refs}`、含 `question_text` 不含 `question`、`x-runtime_mapping` 值、`source_type` enum、`assert_no_forbidden_fields(schema)`） | 覆盖 ✅（`question_text`↔`question` 命名分叉由 P1-1 裁定 + `x-runtime_mapping` 消解，权威 ground-truth `contraction.md:319`(:564) 已独立核验） |
| AC 5（≥1 成功 fixture：完整、可解析、满足 AC2-4 的 AgentDraft JSON） | `success_example_initial.json:1-34`（initial 模式，`coverage_id="cov_001"`/`coverage_name="缓存一致性"`/`question_text`/`rationale`/`reference_answer_draft`/`source_refs=[resume]`、无禁用字段、可解析 JSON）；`success_example_follow_up.json:1-34`（follow_up 模式，`source_refs=[answer]`、沿用 `coverage_id`/`coverage_name`） | `tests/test_skill_content_question_generation.py:118-131`（两成功 fixture 经 `SkillContractEnforcer.check_output_schema` → `allowed=True`、`skill_id="question_generation_v1"`、`output_type="question"`、`assert_no_forbidden_fields`） | 覆盖 ✅（两模式各一，超 AC「至少 1 个」） |
| AC 6（≥1 失败 fixture，触发 6-2 `question` 阻塞条件之一（无考点归属/无出题理由/主动引用故事库），并在 fixture 旁标注具体阻塞条件） | `failure_example_story_library_reference.json:15-21`（`source_type="story_card"`）、`:31-34`（`warnings=["blocking_condition:story_library_reference"]`、`audit_summary="story_library_reference: 主动引用故事库作为出题依据，Reviewer 应判定为 blocking_error。"`）→ 触发「主动引用故事库」；`failure_example_no_coverage.json:11`（`coverage_id=""`）、`:31-34`（`warnings=["blocking_condition:missing_coverage"]`、`audit_summary="missing_coverage: ..."`）→ 触发「无考点归属」；`contract.json:138-142`（`reviewer_requirement[question].blocking_conditions=[missing_coverage,missing_rationale,story_library_reference]`，对齐 6-2 `reviewer_requirements/question.json` 的「无考点归属/无出题理由/主动引用故事库」与 `contraction.md:527`/`control-resolution-plan.md:125`） | `tests/test_skill_content_question_generation.py:133-145`（story_library_reference：`source_type=="story_card"`、不在 enum、`audit_summary` 含 `story_library_reference`、`contract.blocking_conditions` 含该项、无禁用字段）；`:147-159`（no_coverage：`coverage_id.minLength==1`、sample `coverage_id==""`、`audit_summary` 含 `missing_coverage`、`contract.blocking_conditions` 含该项） | 覆盖 ✅（2 fixture 覆盖 3 条阻塞条件中的 2 条，超 AC「至少 1 个」；第 3 条「无出题理由」由 6-2 `cases` 覆盖，6-4 不重复，preflight P2-5 已批准） |
| AC 7（schema 与所有 fixture 不得含 `next_state`/`state_change`/`transition`/`commit_intent`/`event_type`） | `output_schema.json`（无禁用字段，`additionalProperties:false` `:8,47`）；4 个 fixture 均无禁用字段（`success_example_initial.json`/`success_example_follow_up.json`/`failure_example_story_library_reference.json`/`failure_example_no_coverage.json` 实测）；`contract.json` 无禁用字段键（12 `SKILL_CONTRACT_FIELDS` 均非禁用字段） | `tests/test_skill_content_question_generation.py:38-50`（`assert_no_forbidden_fields` 递归扫描 `FORBIDDEN_FIELDS`）、`:98`（schema）、`:131,145,159`（4 fixture）；contract.json 未显式断言 → P2-4 | 覆盖 ✅（schema+fixture 由测试断言；contract 由构造+`validate_skill_contract` 保证，测试断言缺 → P2-4） |
| AC 8（Dev Notes 明确写出 3-2/3-8 前置关系） | `6-4-skill-content-question-generation-v1.md:340`（「本 Story 完成后，`3-2-writer-agent-fake-harness` 在切换为真实模型调用时必须使用本 Story 定义的 prompt template 和 output payload schema；`3-8-real-model-harness-integration` 的四个核心 Skill 前置条件之一由本 Story 满足。」）、`:90-92`（依赖前置段同述） | 文档型 AC，由阅读 Story 正文核验 | 覆盖 ✅ |

---

## Boundary Check（控制边界 FA-INV-01 ~ FA-INV-10）

6-4 Control Boundary = **POLICY_LAYER（内容定义）**（`6-4-skill-content-question-generation-v1.md:55-57,71-78`；`story-index.md:64`；`final-architecture-v1.md:37,49`）。本 Story 只声明 prompt template + output payload schema + fixture + `SkillContract` 实例，不执行模型调用、不写状态、不提交事件。逐项核对：

| 不变量 | 架构来源 | 6-4 一致性 | 证据 |
| --- | --- | --- | --- |
| FA-INV-01 Runtime 唯一 CONTROL_PLANE | `final-architecture-v1.md:251` | ✅ 6-4 不触控制面（仅数据/文档产物） | `6-4-skill-content-question-generation-v1.md:57,80`；无控制面代码 |
| FA-INV-02 Runtime 唯一 STATE OWNER | `final-architecture-v1.md:252` | ✅ 6-4 不写 state，不决定 `current_question_id` | `6-4-skill-content-question-generation-v1.md:81`；无 state 写入 |
| FA-INV-03 Runtime 唯一 FLOW OWNER | `final-architecture-v1.md:253` | ✅ prompt 明令禁止 `next_state`/流程跳转/事件提交 | `prompt_template.md:20`；`6-4-skill-content-question-generation-v1.md:62` |
| FA-INV-04 Agent 只拥有 EXECUTION | `final-architecture-v1.md:254` | ✅ 6-4 约束 WriterAgent 只输出问题/追问/参考回答草稿/出题理由 | `prompt_template.md:14-21`；`mvp_execution_design.md:111` |
| FA-INV-05 Tool Router 只拥有 TOOL ACCESS | `final-architecture-v1.md:255` | ✅ 6-4 不涉及工具 | `6-4-skill-content-question-generation-v1.md:79`；无 ToolRequest |
| FA-INV-06 Memory 只拥有 MEMORY | `final-architecture-v1.md:256` | ✅ 6-4 不触记忆 | 无 memory import/写入 |
| FA-INV-07 Policy 由 Runtime 强制，ReviewerAgent 只返回结果 | `final-architecture-v1.md:257` | ✅ 6-4 只声明策略（prompt+schema+blocking_conditions），不强制 | `6-4-skill-content-question-generation-v1.md:57,80`；`contract.json:134-199`（声明非执行） |
| FA-INV-08 框架输出须先降级为 AgentDraft/ToolResult/ReviewResult | `final-architecture-v1.md:258` | ✅ output_schema 映射 `AgentDraft.content`（`output_type=question`） | `output_schema.json:4-5`；`contract.json:33-34`；`contraction.md:519` |
| FA-INV-09 events.jsonl 唯一事实源 | `final-architecture-v1.md:259` | ✅ 6-4 不写事件，不生成 `question_created` | `6-4-skill-content-question-generation-v1.md:81`；无 append_event |
| FA-INV-10 fact_conflict 正交阻塞标记 | `final-architecture-v1.md:260` | ✅ 6-4 不触 blocking_issue | 无 blocking_issue 字段 |

**控制边界执行核验**：
- 6-1 文件未触碰：`superinterviewer/skills/loader.py`/`enforcement.py`/`errors.py` 与 `superinterviewer/contracts/skill_contract_validate.py` 均未出现在 `git status` modified 列表（`git status --short` 实测仅 Story 文件 ` M` + 6-4 新增目录/测试 `??`），符合 `6-4-skill-content-question-generation-v1.md:78`「不得修改 loader.py、enforcement.py」。
- 无越权 import：`tests/test_skill_content_question_generation.py:10-13` 仅 import `contracts.skill_contract_validate`/`skills.enforcement`/`skills.loader`/`tests.test_skill_contract`，无 `storage`/`tools`/`runtime` 实现 import。
- 不保存用户事实：fixtures 中 `resume_snippet`/`job_snippet`/`current_answer` 均为虚构占位文本（`success_example_initial.json:13,20`、`success_example_follow_up.json:13,20` 等），无真实简历/岗位/回答数据。
- 禁用字段守恒：`FORBIDDEN_FIELDS={next_state,state_change,transition,commit_intent,event_type}`（`tests/test_skill_content_question_generation.py:18`，对齐 `contraction.md:128-136`/`mvp_execution_design.md:118`），schema + 4 fixture 经 `assert_no_forbidden_fields` 递归扫描无命中。

**fake/stub/real runtime 策略核对**：6-4 属 POLICY_LAYER 内容定义，不做任何模型调用（`6-4-skill-content-question-generation-v1.md:57,94-96`）；fixtures 为数据文件，用于 (a) 6-1 `SkillLoader` 加载测试、(b) 3-2 fake harness 固定输出驱动（3-2 `WriterAgentFakeHarness.run` 当前为固定输出，不渲染 prompt，`superinterviewer/agents/writer_agent.py:57-87`）。未以 fake 冒充 real，未引入真实模型/网络依赖。✅

**contraction.md 契约逐项核对**（本次独立核验所引行号）：
- `CliViewModel.current_question` 字段（`contraction.md:319`：`question_id`/`question_text`/`coverage_id`/`coverage_name`/`rationale`/`source_refs`）→ `output_schema.json:9-16` 完全对齐（含 `coverage_name`）✅。
- `question_created` 事件 payload（`contraction.md:564`：`question_id`/`coverage_id`/`question`/`rationale`/`draft_id`/`review_id`）→ Skill 输出用 `question_text`，由 `x-runtime_mapping` 桥接为 payload `question`（`output_schema.json:6`、`contract.json:40`），P1-1 裁定 `6-4-...md:364` ✅。
- `AgentDraft` 禁用字段（`contraction.md:128-136`）→ schema/fixture 均无（AC 7）✅。
- `AgentDraft.content` 须匹配 Skill output schema（`contraction.md:519`）；mismatch → `retryable_error`（`contraction.md:521`）→ `enforcement.py:33` `check_output_schema` 返回 `retryable_error` ✅。
- `question` 阻塞条件（`contraction.md:527`：无考点归属/无出题理由/主动引用故事库；`control-resolution-plan.md:125` 同）→ `contract.json:138-142` `reviewer_requirement[question].blocking_conditions=[missing_coverage,missing_rationale,story_library_reference]` 1:1 映射，与 6-2 `reviewer_requirements/question.json` 对齐 ✅。
- source_ref policy（`contraction.md:548-549`：Agent 生成内容必须提供 `source_refs`；question 可引用简历/岗位片段）→ `contract.json:175-191` `source_ref_policy` + fixtures 顶层与 content `source_refs` ✅。
- `SkillContract` 12 字段（`contraction.md:487-500`；`skill_contract_validate.py:21-23` `SKILL_CONTRACT_FIELDS`）→ `contract.json` 含全部 12 字段，`tests/test_skill_content_question_generation.py:115` 断言 `set(loaded)==SKILL_CONTRACT_FIELDS` 且 `:116` `validate_skill_contract(loaded)==[]` ✅。
- `mvp_execution_design.md:111` WriterAgent 输出边界（允许问题/追问/参考回答草稿/出题理由；禁止会话写入/故事库主动引用）→ `prompt_template.md:18,20` 措辞一致 ✅。
- SKILL CONTENT READINESS（`epics_v2-1.md:565-568`：切真实模型前须完成 4 Skill，`question_generation_v1` 为其一）→ 6-4 交付 `question_generation_v1` 真实内容，满足四前置之一 ✅（`3-8` 仍 blocked，因 6-5/6-6 亦未 done）。

---

## Test Evidence

| 命令 | 结果 | 来源 |
| --- | --- | --- |
| `python -B -m unittest tests.test_skill_content_question_generation -q` | 6/6 OK（`Ran 6 tests in 0.007s ... OK`） | 本次审计实测（2026-07-08 01:53） |
| `python -B -m unittest tests.test_skill_content_question_generation tests.test_skill_content_coverage_plan tests.test_skill_loader -q` | 21/21 OK（`Ran 21 tests in 0.027s ... OK`） | 本次审计实测 |
| `python -B -m superinterviewer.contracts.validate` | `{"ok": true, ...}`，exit 0 | 本次审计实测（`ok=True` 已解析确认） |
| `python -B -m unittest discover -s tests -p "test_*.py" -q` | 269/269 OK（`Ran 269 tests in 3.876s ... OK`） | 本次审计实测（较 6-3 的 263 新增 6 测试 = 269，无回归） |

注：`contracts.validate` 输出中出现的 `"summary must be a non-empty string"` 属于 `cli_view_model/invalid_source_ref_missing_summary.json` negative-test fixture 的「预期拒绝」证据（6-3 review 同判），非失败；顶层 `ok=true`、exit 0。

覆盖场景（`tests/test_skill_content_question_generation.py`）：
- 成功路径：两 success fixture 经 `SkillContractEnforcer.check_output_schema` → `allowed=True`，且无禁用字段（`test_success_examples_when_checked_against_contract_are_allowed`，`:118-131`）。
- 失败/拒绝路径：story_library_reference fixture 标注 `story_library_reference` 阻塞条件、`source_type=story_card` 不在 enum、`contract.blocking_conditions` 含该项（`:133-145`）；no_coverage fixture `coverage_id=""` 违反 `minLength:1`、标注 `missing_coverage`、`contract.blocking_conditions` 含该项（`:147-159`）。按 P1-3 裁定，失败 fixture 的拒绝由 Reviewer 语义层（`blocking_conditions`+`audit_summary`）标注，不依赖 6-1 结构化 enforcer 的 `check_output_schema` 返回 `blocking_error`（enforcer 仅做 type/required/properties 结构校验，不校验 enum/minLength，`enforcement.py:66-91`）。
- 边界路径：contract 经临时 dedicated registry 被 `SkillLoader.load("question_generation_v1")` 加载，`version="skill_contract.v1"`/`allowed_agents=["WriterAgent"]`/`task_type="question"`/`content_schema` 与 `output_schema.json` 一致/`set(loaded)==SKILL_CONTRACT_FIELDS`/`validate_skill_contract==[]`（`:100-116`）；prompt 占位符/双模式/红线/非 PLACEHOLDER_ONLY（`:63-81`）；schema 字段对齐 `current_question` + `x-runtime_mapping` + enum 排除 `story_card`（`:83-98`）。

测试质量评估：覆盖成功/失败/边界三类路径，以行为断言为主（`allowed`/`required` 字段集合/`enum`/`x-runtime_mapping`/`SkillLoader` 加载结果/`validate_skill_contract` 结果/`audit_summary`/`blocking_conditions` 成员），未仅测实现细节。`assert_no_forbidden_fields` 递归扫描覆盖 schema + 4 fixture。缺测项见 P2-4（contract.json 未显式断言无禁用字段，非核心行为缺失）。

---

## Status Consistency

| 项 | 值 | 一致性 |
| --- | --- | --- |
| Story 正文状态 | `Status: review`（`6-4-skill-content-question-generation-v1.md:7`） | 基准 |
| `sprint-status.yaml` | `6-4-skill-content-question-generation-v1: review`（`sprint-status.yaml:80`） | ✅ 与 Story 正文一致 |
| Dev Agent Record | 完整：Context Reference（`6-4-skill-content-question-generation-v1.md:358-360`）、Implementation Plan（`:362-367`，含 P1-1/P1-2/P1-3 裁定）、Agent Model Used=GPT-5 Codex（`:369-371`）、Debug Log（`:373-379`）、Completion Notes（`:381-386`）、File List（`:388-399`）、Change Log（`:401-404`） | ✅ 完整 |
| File List | 10 项全部存在：Story 文件、`sprint-status.yaml`、`contract.json`、`failure_example_no_coverage.json`、`failure_example_story_library_reference.json`、`output_schema.json`、`prompt_template.md`、`success_example_follow_up.json`、`success_example_initial.json`、`tests/test_skill_content_question_generation.py` | ✅ 全部存在（实测 Read + Glob + `ls`） |
| `story-index.md` | 6-4 仍为 `ready-for-dev`（`story-index.md:64`），总览 `Status = review \| 0`（`story-index.md:16`） | ❌ 快照滞后 → P2-2（`fix-during-status-registration`） |
| baseline_commit | `f766a1eb84bf5d16d12f42d073dde965d316faf3`（`6-4-skill-content-question-generation-v1.md:2`）= 当前 HEAD `f766a1e` = 前置 6-3 done 提交 | ✅ 一致 |
| 实现文件 git 状态 | `superinterviewer/skills/fixtures/skill_content/question_generation_v1/`、`tests/test_skill_content_question_generation.py` 均为 untracked（`??`）；`git ls-files` 对 6-4 实现文件返回空 | ✅ 符合 `review` 阶段惯例（`review -> done` 登记时随「implement reviewed changes」提交，参照 6-3/4-2/4-1/3-6/3-7 模式；6-3 review `:130` 同判） |
| Story 文件 git 状态 | `_bmad-output/implementation-artifacts/stories/6-4-skill-content-question-generation-v1.md` 为 ` M`（modified，未暂存） | ✅ 符合 `review` 阶段惯例（dev 填写 Dev Agent Record + 推进 Status） |
| 前置 6-1 实现文件 git 状态 | `loader.py`/`enforcement.py`/`errors.py`/`skill_contract_validate.py` 均未出现在 modified 列表（clean） | ✅ 6-4 未触碰 6-1/0-6 实现文件，无回归 |
| 裁定一致性 | Dev Agent Record「Implementation Plan」（`:364-366`）与 Completion Notes（`:384-386`）声明 `question_text`+`coverage_name`+`x-runtime_mapping`/`version=skill_contract.v1`/`story_card` 枚举排除+`audit_summary`+`blocking_conditions`，与实际交付物一致；但 Story 正文「三要素」段（`:104-340`）仍缺 `coverage_name`、失败 fixture 缺 `audit_summary` | ❌ Story 正文内部不一致 → P2-1（`fix-before-wave-closeout`） |

**Story Index 一致性判定**：`story-index.md` 滞后仅为生成索引快照滞后（其 `§0` 总览与各 Story 行由 `bmad-create-story` 批量生成投影，状态源以 Story 正文 + `sprint-status.yaml` 为准，`story-index.md:18` 自述），Story 正文与 `sprint-status.yaml` 已一致为 `review`。该滞后不影响真实执行门禁（6-4 的执行门禁由 Story 正文 + sprint-status + 本 review 决定，不由 index 决定）。按 P2 硬性规则分类为 `fix-during-status-registration`，不阻塞 done。

---

## Ledger Issue Review

筛选规则：`归属 Story = 6-4-skill-content-question-generation-v1` 或 `PROCESS-GATE-ALL`，并核对触发时机是否覆盖 6-4 review。

| Issue ID | 归属 | 状态 | 触发时机 | 命中 6-4 | 处理结论 | 证据 |
| --- | --- | --- | --- | --- | --- | --- |
| `PHASE-ISSUE-011` | `6-4-skill-content-question-generation-v1` | `OPEN` | 6-4 preflight/dev/review/done registration | 命中（本 Story 台账） | **已处理且证据充分 → 建议 `RESOLVED_PENDING_REVIEW`**。台账问题为「`question_generation_v1` 内容仍为空白占位」。6-4 交付真实内容（非 PLACEHOLDER_ONLY）：`prompt_template.md:1-59`（完整中文 prompt，含 FR-5/6/10 约束 + 来源引用 + 故事库红线）、`output_schema.json`（完整 content_schema，对齐 `contraction.md:319` `current_question` 六字段 + `x-runtime_mapping` 桥接 `question_created.payload.question`）、2 成功 + 2 失败 fixture、`contract.json`（完整 SkillContract 12 字段，`reviewer_requirement[question].blocking_conditions` 1:1 对齐 6-2 三条阻塞条件）；测试 6/6 + 全量 269/269 + `contracts.validate` ok=true。阻断规则「`6-4` 未 done 时 `3-8` 继续保持 blocked」在 6-4 done registration 完成前仍生效（`3-8` 仍 blocked，因 6-5/6-6 亦未 done）。注：0-6 占位 fixture 仍为 PLACEHOLDER_ONLY（见 P2-3），但 6-4 交付物为权威内容，台账问题已由交付物关闭。 | 台账 `phase-issue-ledger.md:36`；交付物 `prompt_template.md:1-59`、`output_schema.json`、`contract.json:1-200`、4 fixture；测试 `tests/test_skill_content_question_generation.py`（6/6）；本报告 `Test Evidence` |
| `PHASE-ISSUE-001` | `PROCESS-GATE-ALL` | `OPEN` | 每个 Story 的 `done registration` | 命中（流程门禁） | review 阶段非阻断；阻断规则只约束 `done registration` 证据标准。本次 review 已产出 `Verdict: PASS` / `Done Eligibility: YES` / `Allowed Status Transition: review -> done` 证据标准，供后续 done-registration 引用。 | 台账 `phase-issue-ledger.md:26`；本报告 `Status Registration Handoff` |
| `PHASE-ISSUE-010` | `6-3` | `RESOLVED` | （6-3 已 done） | 不命中 6-4（sibling 已关闭） | `OUT_OF_SCOPE`。6-3 已由自身交付物关闭（`phase-issue-ledger.md:35,127-128`）。 | `phase-issue-ledger.md:35` |
| `PHASE-ISSUE-012`/`013` | `6-5`/`6-6` | `OPEN` | 各 Skill Story preflight~done | 不命中 6-4（sibling Skill） | `OUT_OF_SCOPE`。仅阻塞 `3-8`；6-4 完成仅满足四前置之一，不关闭 012/013。 | `phase-issue-ledger.md:37-38` |
| `PHASE-ISSUE-014`/`015`/`016` | `6-7`/`6-8`/`6-9` | `OPEN` | 各 Skill Story preflight~done | 不命中 6-4 | `OUT_OF_SCOPE`。剩余 3 个 Skill，不阻塞 `3-8`。 | `phase-issue-ledger.md:39-41` |
| `PHASE-ISSUE-029` | `runtime/fake-harness-ui-polish-follow-up` | `OPEN` | follow-up 开工后 preflight~review | 不命中 6-4 | `OUT_OF_SCOPE`。CLI token 渲染问题，与 6-4 POLICY_LAYER 无关。 | `phase-issue-ledger.md:54` |
| `PHASE-ISSUE-002`~`009`/`017`/`018`/`019`/`020`~`028` | 各归属 Story | `RESOLVED`/`TRANSFERRED` | 各自 Story | 不命中 6-4 | `OUT_OF_SCOPE`。均已关闭或转入他 Story，与 6-4 无关。 | `phase-issue-ledger.md:27-53` |

**台账命中结论**：
- 命中 P0：无。
- 命中当前 Story（6-4）的 P1：无。
- 命中当前 Story 的台账 Issue：`PHASE-ISSUE-011`（本 Story 归属），已用充分证据处理 → 建议 `RESOLVED_PENDING_REVIEW`（待 done registration 落 `RESOLVED`）。
- `PHASE-ISSUE-001`（PROCESS-GATE-ALL）：review 阶段非阻断，已产出证据标准。
- 无 `IN_SCOPE_FOR_DEV` 台账 Issue 未处理；6-4 未声称处理任何他 Story 台账问题。

**是否允许状态进入 done**：允许。无 P0/P1；`PHASE-ISSUE-011` 已用充分证据处理（建议 `RESOLVED_PENDING_REVIEW`，待 done registration 引用本 review + 代码提交后落 `RESOLVED`）；`PHASE-ISSUE-001` 证据标准已由本 review 产出。

### 台账建议更新

- `PHASE-ISSUE-011`：建议 `OPEN -> RESOLVED_PENDING_REVIEW`（done registration 阶段落 `RESOLVED`）。在 `§4. 更新模板` 新增一条 6-4 review 记录：
  > `2026-07-08 01:53 | PHASE-ISSUE-011 | 6-4-skill-content-question-generation-v1 | review | OPEN -> RESOLVED_PENDING_REVIEW | 6-4 交付真实 question_generation_v1 内容（prompt_template.md/output_schema.json/2 成功+2 失败 fixture/contract.json），非 PLACEHOLDER_ONLY；question 三条阻塞条件 1:1 对齐 6-2；测试 6/6 + 全量 269/269 + contracts.validate ok=true；复审 _bmad-output/implementation-artifacts/audits/code-review/6-4-skill-content-question-generation-v1-review-20260708-0153.md Verdict: PASS / Done Eligibility: YES / Allowed Status Transition: review -> done；待 done registration 引用并落 RESOLVED | bmad-code-review`
- `PHASE-ISSUE-001`：建议保持 `OPEN`（PROCESS-GATE-ALL 跨 Story 门禁属性不变）。在 `§4. 更新模板` 新增一条 6-4 review 记录：
  > `2026-07-08 01:53 | PHASE-ISSUE-001 | 6-4-skill-content-question-generation-v1 | review | OPEN -> OPEN（PROCESS-GATE-ALL，当前 Story 证据标准已登记，非阻断） | 采用复审报告 _bmad-output/implementation-artifacts/audits/code-review/6-4-skill-content-question-generation-v1-review-20260708-0153.md 的 Verdict: PASS / Done Eligibility: YES / Allowed Status Transition: review -> done 作为本次完成证据标准；待 done registration 引用 | bmad-code-review`
- 其余 Issue：无需本次 review 修改（`010`/`012`~`016`/`029` 等与 6-4 无关）。
- 本次 review 未直接修改台账（只读审计）；上表为建议，由后续 done-registration 阶段落笔。

---

## Required Fixes（给修复代理的最小修复清单）

> 仅 P2，均不阻塞 done。P2-1 建议 EPIC 6 波收尾前修；P2-2 由状态登记代理处理；P2-3/P2-5 归 3-8/集成前；P2-4 可 defer。

1. **[P2-1, fix-before-wave-closeout]** 刷新 Story 正文「Skill 内容三要素」段（`6-4-skill-content-question-generation-v1.md:104-340`）：(a) 将 schema 字段表（`:176-183`）与 JSON Schema 块（`:187-211`，`required` `:190`）补 `coverage_name`（required + property `minLength:2`），与实际交付 `output_schema.json:12,26-29`/`contract.json:46,60-63` + `contraction.md:319` 一致；(b) 将正文 prompt 输出格式示例（`:154-170`）与 4 个 prose fixture（`:220-340`）补 `coverage_name`；(c) 将正文失败样例 1/2（`:280-336`）的 `warnings` 改为 `["blocking_condition:story_library_reference"]`/`["blocking_condition:missing_coverage"]` 并补 `audit_summary` 字段，与实际交付 `failure_example_story_library_reference.json:31-34`/`failure_example_no_coverage.json:31-34` + P1-3 裁定（`:366`）一致。仅文档刷新，不改交付物文件。
2. **[P2-2, fix-during-status-registration]** `story-index.md`：将 `6-4-skill-content-question-generation-v1` 状态由 `ready-for-dev` 推进为 `done`（随 `review -> done` 登记），并刷新总览 `Status = review`/`Status = done` 计数与 `§5` 一致性核对段。由状态登记代理在登记时完成，不需修复代理单独处理。
3. **[P2-3, fix-before-integration]** 3-8 真实模型接入前：明确 6-4 交付物 `skills/fixtures/skill_content/question_generation_v1/contract.json` 为 `question_generation_v1` 权威契约；更新 0-6 占位 fixture `contracts/fixtures/skill_contract/question_generation_v1.json`（移除「deferred to Story 6-4」/PLACEHOLDER_ONLY，或显式标注其为 schema-test stub 非权威内容）；并将 6-4 contract 纳入可加载 registry 或在 3-8 显式 `registry_dir` 指向，使 `SkillLoader.load("question_generation_v1")` 在真实 runtime 可解析。属 0-6/3-8 范畴，不在 6-4 `可修改文件位置` 内。
4. **[P2-4, defer]** 可选：在 `tests/test_skill_content_question_generation.py` 对 `contract.json` 补 `assert_no_forbidden_fields` 断言（覆盖 AC7 contract 侧）。
5. **[P2-5, fix-before-integration]** 3-8 真实模型接入前：以 `contract.json` 的 `prompt_template` 字段（渲染安全，`contract.json:110`）为 prompt 渲染源；若需使用 `prompt_template.md` 全文，须转义其 ```json 围栏内的字面 `{`/`}`（`prompt_template.md:40-56`），避免 `str.format` 抛错。属 3-8 实现范畴。

---

## Status Registration Handoff

- **Story Key：6-4-skill-content-question-generation-v1**
- **Review Verdict：PASS**
- **Done Eligibility：YES**
- **P0 Count：0**
- **P1 Count：0**
- **P2 Count：5**
- **P2 Disposition Summary**：
  - P2-1（Story 正文「三要素」段 stale：缺 `coverage_name`；失败 fixture prose 缺 `audit_summary`/`blocking_condition` 警告，与实际交付 + P1-3 裁定不一致）→ `fix-before-wave-closeout`
  - P2-2（`story-index.md` 状态快照滞后：6-4 仍 `ready-for-dev`，总览 `review | 0`）→ `fix-during-status-registration`
  - P2-3（0-6 占位 fixture 仍 PLACEHOLDER_ONLY + 6-4 contract 未注册进默认 runtime registry，权威定义待 3-8 明确）→ `fix-before-integration`
  - P2-4（AC7 contract.json 未显式断言无禁用字段，由构造 + `validate_skill_contract` 保证）→ `defer`
  - P2-5（prompt 双表示：`contract.json` 字段渲染安全满足 AC1，`prompt_template.md` 含字面花括号不宜 `str.format`，3-8 须以 contract 字段为渲染源）→ `fix-before-integration`
- **Blocking Codes：无**
- **Allowed Status Transition：review -> done**

判定依据：`Verdict: PASS` 且 `Done Eligibility: YES` 且 `P0 Count: 0` 且 `P1 Count: 0`，且全部 P2 已登记已分类（无未分类 P2，无 `BLOCKED_P2_TRIAGE_OR_FIX_REQUIRED`），AC 1-8 均有代码 + 测试证据，测试实测通过（6/6 + 21/21 + `contracts.validate` ok=true + 全量 269/269），控制边界 FA-INV-01~10 全部一致，前置 6-1 done 且产物齐备、接口匹配（`SKILL_CONTRACT_FIELDS` 12 字段 / `validate_skill_contract` / `SkillLoader` / `SkillContractEnforcer`），无回归（全量 269/269，6-1 实现文件 clean）。`fix-during-status-registration` 的 P2-2 不阻塞 done（Story 正文 + sprint-status + File List + Dev Agent Record + 测试证据 + P0/P1 均满足）。

**状态登记代理执行要点**：
1. 提交 6-4 实现文件（`superinterviewer/skills/fixtures/skill_content/question_generation_v1/`、`tests/test_skill_content_question_generation.py`，当前 untracked）+ Story 文件 modified 为「implement reviewed changes」提交，并按 `PHASE-ISSUE-001` 证据标准在台账登记该提交 hash（参照 6-3/4-2/3-6/3-7 模式）。
2. 在台账将 `PHASE-ISSUE-011` 由 `OPEN` 推进为 `RESOLVED`，完成证据引用本 review + 代码提交。
3. 同步 `story-index.md`（P2-2）：6-4 `review -> done`，刷新总览计数。
4. 登记 P2-1（`fix-before-wave-closeout`）、P2-3（`fix-before-integration`）、P2-4（`defer`）、P2-5（`fix-before-integration`）为后续跟踪项，不阻塞本次登记。
5. `3-8-real-model-harness-integration` 保持 `blocked`：6-4 done 仅满足四核心 Skill 前置之一，`6-5`/`6-6`（`PHASE-ISSUE-012`/`013`）仍 `OPEN`，`3-8` 阻塞不解除。
