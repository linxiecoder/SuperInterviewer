# Story 6-8 Code Review（report_generation_v1 Skill 内容定义）

- 目标 Story：`6-8-skill-content-report-generation-v1`
- 审计类型：单 Story 严格只读审计（不修改任何文件，仅产出本报告）
- 审计时间：2026-07-08 18:46
- 工作区：`D:\Code\SuperInterviewer`
- 基线分支：`codex-1-5-real-eventstore-regression`
- Story baseline_commit：`a7caccc5b69e5fe4338af9a630982a62ffc88a78`（`6-8-skill-content-report-generation-v1.md:2`；= HEAD，6-7 之后未提交本 Story 改动）
- 审计代理：bmad-code-review（只读）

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

- **P2-1**：`story-index.md` 状态快照滞后——`story-index.md:68` 仍把 `6-8-skill-content-report-generation-v1` 标为 `ready-for-dev`，而 Story 正文（`6-8-skill-content-report-generation-v1.md:7`）与 `sprint-status.yaml:84` 均已为 `review`。该文件头部声明"状态源以 Story 正文 + sprint-status.yaml 为准，本文件仅作投影索引"（`story-index.md:18`），故仅为投影滞后，不影响真实执行门禁。与 6-3~6-7 复审中同类 P2（均在 status-registration 阶段关闭索引滞后）口径一致。
- **P2-2**：3-6 `ReportAgentFakeHarness` 输出结构与本 Story canonical `output_schema.json` 不一致，需在 3-6 真实模型切换前对齐。证据：`superinterviewer/agents/report_agent.py:44-56` 产出的 `content` 使用 `question_details`/`improvement_directions`/`sample_size_marked`/`sample_limitations.is_limited` 等字段（`report_agent.py:48,51,54,135`），而 6-8 `output_schema.json:15-25,106-308` 要求 `per_question_details`/`recommended_practice_directions`/`sample_limitations.insufficient` 等字段；二者字段名与 `sample_limitations` 形状均不同。该不一致在基线 `a7caccc` 已存在（非本 Story 引入），且 6-8 Dev Notes 已显式声明对齐归属"集成阶段"（`6-8-skill-content-report-generation-v1.md:417`、Remaining Risks `:463`）。但 Dev Notes `:97` 称"3-6 阶段直接返回 success_example.json 作为固定输出"与 3-6 实际实现不符（3-6 实际按 ContextPack 合成结构，并不返回 `success_example.json`），属叙述性失真，会掩盖该集成风险。
- **P2-3**：失败 fixture 覆盖 6-2 `report` 三条阻塞条件中的 2 条（"存在未解决事实冲突"、"样本不足未标记"），未提供专门命中"无来源追溯"的失败 fixture。AC 8 仅要求"至少 1 个...命中...阻塞条件之一"（`6-8-skill-content-report-generation-v1.md:33`），故 2/3 已满足 AC；预检 IS-4 亦将补第 3 条标为"可视情补...非阻塞"（`6-8-...-preflight-20260708-1810.md:126`）。属非穷尽但合规的测试覆盖。

## P2 Disposition

- **P2-1** → `fix-during-status-registration`。理由：`story-index.md` 仅表现为当前 Story 状态快照滞后，且 Story 正文与 `sprint-status.yaml` 已一致为 `review`；按硬性规则必须分类为 `fix-during-status-registration`，不得分类为 `fix-before-next-story`。不阻塞 `Done Eligibility：YES`。
- **P2-2** → `fix-before-integration`。理由：影响 `3-6-report-agent-fake-harness` 真实模型切换（6-8 解锁的下游）与 EPIC 3 集成，但不影响当前 6-8 登记 done，也无法在 status-registration-only 范围内修复（需改 3-6 输出结构或显式映射）。6-8 Dev Notes `:97` 叙述失真可在该集成对齐时一并修正。
- **P2-3** → `defer`。理由：AC 合规、非阻塞清洁度/覆盖度问题，不影响下一个 Story 开工预检、前置产物路径、接口契约或集成；可后续视情补"无来源追溯"失败 fixture。

所有 P2 均已登记并分类，无未分类 P2。

---

## AC Trace Matrix

| AC | 代码证据 | 测试证据 | 结论 |
| --- | --- | --- | --- |
| AC1 完整中文 prompt template + 6 个变量占位符，可被 `AgentHarness.run` 渲染 | `prompt_template.md:18-34`（`{session_summary}`/`{coverage_context}`/`{feedback_records}`/`{conflict_records}`/`{sample_sufficiency_flags}`/`{story_candidate_pool}`）；`:52-66` 输出格式 | `tests/test_skill_content_report_generation.py:112-146` 断言 6 个占位符全部存在 | 满足 |
| AC2 FR-25 报告结构（九项必含 + 样本不足判定标准） | `prompt_template.md:36-50`（九项 `:40-48`；判定标准 `:50`："完成点评的题目少于 3 道，或考点覆盖少于 2 个"） | `tests/test_skill_content_report_generation.py:126-145` 断言"总体评分/考点覆盖/薄弱项/推荐复练方向/下一次模拟建议/可沉淀故事候选/每题详细记录/冲突记录/样本不足标记"+"完成点评的题目少于 3 道"+"考点覆盖少于 2 个" | 满足 |
| AC3 生成报告前置条件（`pending_report`+`blocking_issue=null` 由 Runtime 校验；未解决冲突须 warning） | `prompt_template.md:10`（Runtime 保证 `pending_report` 且 `blocking_issue=null`）；`:12`（发现未解决冲突须 warnings 写明，不得静默忽略） | `tests/test_skill_content_report_generation.py:136-137`（`pending_report`、`blocking_issue=null`）；`:143`（`warnings`） | 满足 |
| AC4 ReportAgent 输出边界（只输出 report.md 草稿；不得把会话转 completed） | `prompt_template.md:9`（"只能输出 report.md 草稿...不能把会话转为 completed"）；`:66` 禁止字段清单 | `tests/test_skill_content_report_generation.py:140-141`（"只能输出 `report.md` 草稿"、"不能把会话转为 `completed`"） | 满足 |
| AC5 报告只生成一次语义（模型不判断首次；幂等由 Runtime 基于 `generated_event_id`） | `prompt_template.md:11`（"唯一报告草稿；模型不判断是否第一次生成，幂等校验由 Runtime 基于 `report.generated_event_id` 负责"） | `tests/test_skill_content_report_generation.py:142`（"唯一报告草稿"） | 满足 |
| AC6 output payload schema 映射 `AgentDraft.content`(output_type=report) + `report_generated` payload(`report_id`/`path`/`sample_limitations`)；含必填字段；不含 lifecycle/completed | `output_schema.json:6-12`（`x-runtime_mapping` 映射 `report_id`/`path`/`sample_limitations`）；`:13-25`（`additionalProperties:false`+required）；全文件无 `lifecycle_state`/`completed` | `tests/test_skill_content_report_generation.py:148-180` 断言 required 集合、`{"lifecycle_state","completed"} & properties` 为空、三条映射串、`assert_no_forbidden_fields` | 满足 |
| AC7 ≥1 成功 fixture（样本充足场景） | `success_example.json:27-32`（`insufficient=false`，4 题 3 考点）；`:33-134`（4 条 `per_question_details`） | `tests/test_skill_content_report_generation.py:214-235` 断言 `allowed=True`、`len(details)>=3`、`len(coverage_ids)>=2`、`insufficient is False`、每条 `source_refs>=1` | 满足 |
| AC8 ≥1 失败 fixture 命中 6-2 report 阻塞条件之一并标注 | `failure_example_unresolved_conflict.json:92`（`resolution_status=unresolved`）、`:104-106`（warnings）、`:126`（audit_summary 标注"存在未解决事实冲突"）；`failure_example_sample_insufficient_unmarked.json:26`（`insufficient=false`）、`:31-50`（1 题 1 考点）、`:71`（audit_summary 标注"样本不足未标记"） | `tests/test_skill_content_report_generation.py:237-278` 两个失败用例断言阻塞条件、`audit_summary`、`resolution_status`、样本计数 | 满足；阻塞条件与 `report.json:4-8`、`contraction.md:531`、`control-resolution-plan.md:129` 逐字一致 |
| AC9 schema 与全部 fixture 不得含禁用字段 `next_state`/`state_change`/`transition`/`commit_intent`/`event_type`，也不得含 completed 标记字段 | `output_schema.json` 及 4 份 fixture JSON 均无禁用字段；`prompt_template.md:66` 显式禁止清单（含 `lifecycle_state`/`completed`/`blocking_issue`/`generated_event_id`/`report.status`） | `tests/test_skill_content_report_generation.py:23-45`（`FORBIDDEN_FIELDS`+`FORBIDDEN_JSON_TEXT`）、`:83-100`（`assert_no_forbidden_fields` 递归）、`:280-292`（`test_all_json_documents_when_scanned_have_no_forbidden_control_keys` 扫全部 JSON 文本与键） | 满足 |
| AC10 Dev Notes 写明与 3-6/3-8 的非阻塞关系 | `6-8-skill-content-report-generation-v1.md:93`（非阻塞声明）；`:412`（重申）；`:15`（Story 引言） | 文档型 AC，按文核对；与 `epics_v2-1.md:565-572` 一致 | 满足 |

> 注：`output_schema.json` 含字段 `completed_feedback_count`（`:96`）与 `covered_knowledge_points_count`（`:100`），其中 `completed_feedback_count` 仅作为样本计数量词，非生命周期 `completed` 字段；测试 `FORBIDDEN_JSON_TEXT` 以带引号子串 `"completed"` 扫描（`tests/test_skill_content_report_generation.py:41`），与 `"completed_feedback_count"` 不匹配（`completed` 后跟 `_` 而非 `"`），且 `assert_no_forbidden_fields` 按精确键名比对（`:86`），故不构成 AC9 违规。语义上为"已完成点评数"指标，合理。

---

## Boundary Check（逐条核对控制边界）

权威不变量：`final-architecture-v1.md:251-260`（FA-INV-01~10）。

| 不变量 / 边界 | 要求 | 6-8 落地证据 | 一致性 |
| --- | --- | --- | --- |
| FA-INV-01 Runtime 唯一 CONTROL_PLANE | `final-architecture-v1.md:251` | 6-8 为 POLICY_LAYER 内容定义，不实现控制面（`6-8-...md:55`） | 一致 |
| FA-INV-02 Runtime 唯一 STATE OWNER | `:252` | 不写 state；`output_schema.json:11` `runtime_state_effect` 声明 Runtime 拥有最终状态副作用 | 一致 |
| FA-INV-03 Runtime 唯一 FLOW OWNER | `:253` | 不声明流程迁移；`prompt_template.md:9` 不输出状态迁移/事件提交 | 一致 |
| FA-INV-04 Agent Layer 只拥有 EXECUTION | `:254` | 6-8 只定义 Skill 内容，不执行 Agent 推理；ReportAgent 执行属 3-6（`6-8-...md:57`） | 一致 |
| FA-INV-05 Tool Router 只拥有 TOOL ACCESS | `:255` | 6-8 不涉及 ToolRequest（`6-8-...md:84`） | 一致 |
| FA-INV-06 Memory Layer 只拥有 MEMORY | `:256` | 6-8 不读写 Memory | 一致 |
| FA-INV-07 Policy 由 Runtime 强制，ReviewerAgent 只返回结果 | `:257` | 6-8 为策略声明层，不执行策略、不产 ReviewResult | 一致 |
| FA-INV-08 框架输出须先降级为 AgentDraft/ToolResult/ReviewResult | `:258` | schema 映射 `AgentDraft.content`（`output_type=report`），`output_schema.json:10`；fixture 均为 `schema_version=agent_draft.v1`（`success_example.json:2`） | 一致 |
| FA-INV-09 events.jsonl 事实源，state.json 可重建 | `:259` | 6-8 不写事件/状态；`report_generated` 由 Runtime 提交（`6-8-...md:60,82`） | 一致 |
| FA-INV-10 blocking_issue=fact_conflict 正交阻塞 | `:260` | 失败 fixture 覆盖未解决冲突场景（`failure_example_unresolved_conflict.json:92`） | 一致 |
| ReportAgent 输出边界 | `final-architecture-v1.md:113`；`mvp_execution_design.md:114` | AC4 落地（`prompt_template.md:9`）；测试断言（`tests/test_skill_content_report_generation.py:140-141`） | 一致 |
| 禁用字段 `next_state`/`state_change`/`transition`/`commit_intent`/`event_type` | `final-architecture-v1.md:117`；`mvp_execution_design.md:118` | AC9 落地（`prompt_template.md:66`）；测试全量扫描（`tests/test_skill_content_report_generation.py:280-292`） | 一致 |
| `report_generated` 只允许一次（幂等由 Runtime 基于 `generated_event_id`） | `contraction.md:571` | AC5 落地（`prompt_template.md:11`） | 一致 |
| 生成报告前置 `pending_report`+`blocking_issue=null` | `mvp_execution_design.md:586` | AC3 落地（`prompt_template.md:10`） | 一致 |
| source_ref policy（report 必须有来源追溯和样本不足标记） | `contraction.md:552` | schema 顶层 `source_refs` minItems=1（`output_schema.json:316-317`）；`sample_limitations` 必填（`:82-87`）；contract `source_ref_policy.requirements_by_output_type.report`（`contract.json:459`） | 一致 |
| fake/stub/real 策略（不得用 fake 冒充 real） | Story Dev Notes `:95-97` | 6-8 纯内容定义，不做任何模型调用；fixture 仅用于 6-1 SkillLoader 加载测试与未来 3-6 真实模型切换；未冒充 real | 一致 |
| 不保存用户事实 | `6-8-...md:83` | fixture 均为虚构占位文本（`q_report_001`/`sess_report_0001` 等） | 一致 |
| 不替代 Runtime（不判首次/不判前置） | `6-8-...md:86` | `prompt_template.md:10-11` 显式声明由 Runtime 负责 | 一致 |
| 不修改 6-1/0-6 文件 | `6-8-...md:77`、preflight IS-5 | git status 确认未改 `loader.py`/`enforcement.py`/`contracts/fixtures/skill_contract/report_generation_v1.json`；仅新增 `skill_content/report_generation_v1/` 与测试 | 一致 |

**结论**：6-8 控制边界与 FA-INV-01~10 完全一致，无越界。

---

## Test Evidence

测试命令与结果（本机实测，2026-07-08 18:4x）：

| 命令 | 结果 |
| --- | --- |
| `python -B -m unittest tests.test_skill_content_report_generation -v` | Ran 7 tests — OK（7/7） |
| `python -B -m superinterviewer.contracts.validate` | `ok=True`（`results` 内的 errors 均来自 `contracts/fixtures/` 负向测试 fixture 的预期报错，如 `"event_type is forbidden"`/`"lifecycle_state is not allowed"`；该模块不扫描 `skills/fixtures/skill_content/`，与 6-8 无关） |
| `python -B -m unittest tests.test_skill_content_coverage_plan tests.test_skill_content_question_generation tests.test_skill_content_backend_feedback tests.test_skill_content_review_contract tests.test_skill_content_fact_conflict tests.test_skill_content_report_generation tests.test_skill_loader tests.test_skill_contract tests.test_report_agent_fake_harness -q` | Ran 53 tests — OK（53/53） |
| `python -B -m unittest discover -s tests -p "test_*.py" -q` | Ran 295 tests — OK（295/295，与 Dev Agent Record `6-8-...md:452` 一致） |

专项测试覆盖维度：
- 成功路径：`test_success_example_when_checked_against_contract_is_allowed_and_sample_sufficient`（`tests/test_skill_content_report_generation.py:214-235`）
- 失败路径：`test_unresolved_conflict_failure_example_marks_reviewer_blocking_condition`（`:237-256`）、`test_sample_insufficient_failure_example_marks_reviewer_blocking_condition`（`:258-278`）
- 边界路径：`test_all_json_documents_when_scanned_have_no_forbidden_control_keys`（`:280-292`，禁用字段/状态快照全量扫描）、`test_output_schema_when_loaded_maps_report_payload_without_control_fields`（`:148-180`）
- 加载/契约路径：`test_contract_when_loaded_with_dedicated_registry_matches_skill_loader_contract`（`:182-212`，验证 6-1 `SkillLoader.load` 可加载、`version=skill_contract.v1`、`allowed_agents=[ReportAgent]`、`task_type=report`、`validate_skill_contract=[]`、Enforcer 允许 ReportAgent 拒绝 WriterAgent、`reviewer_requirement[4]==report.json`）

> 测试行为而非实现细节：加载测试通过真实 `SkillLoader(registry_dir).load("report_generation_v1")`（沿用 6-7 模式 `tests/test_skill_content_fact_conflict.py:131-135`），Enforcer 测试通过 `check_allowed_agent`/`check_output_schema` 验证 agent 边界与 schema 匹配，均为行为级断言。
>
> 已知限制（非 6-8 缺陷，继承自 6-1）：`SkillContractEnforcer._matches_schema`（`enforcement.py:66-91`）为子集匹配器，只校验 `type`/`required`/嵌套 `properties`/`array` items，不校验 `additionalProperties`/`enum`/`minLength`/`minItems`/`min`/`max`。故 `check_output_schema` 的 `allowed=True` 仅证明必填字段存在与类型粗匹配；fixture 对完整 schema 的合规性由人工核对（success_example 各枚举/minItems 均满足）与 `validate_skill_contract` 顶层校验补强，不构成 6-8 阻塞。

---

## Status Consistency

| 维度 | 状态 | 证据 | 一致性 |
| --- | --- | --- | --- |
| Story 正文 Status | `review` | `6-8-skill-content-report-generation-v1.md:7` | ✓ |
| `sprint-status.yaml` | `review` | `sprint-status.yaml:84` | ✓（与正文一致） |
| Dev Agent Record | `review`（未更新为 done） | `6-8-...md:461`"Story 状态已更新为 review...未更新为 done" | ✓ |
| File List | 9 项全部存在 | `6-8-...md:465-476`；git status 确认 `sprint-status.yaml`(M)、`6-8-...md`(M)、`report_generation_v1/`(??)、`test_skill_content_report_generation.py`(??) | ✓ |
| `story-index.md` | `ready-for-dev`（滞后） | `story-index.md:68` | ✗ 投影滞后（P2-1，`fix-during-status-registration`） |
| baseline_commit | `a7caccc` = HEAD | `6-8-...md:2`；`git log` 末次提交 `a7caccc story(6-7-...)` | ✓（6-8 改动为工作区未提交，符合 review 阶段） |

**结论**：Story 正文、`sprint-status.yaml`、Dev Agent Record、File List 四者一致为 `review`；`story-index.md` 仅为投影滞后（P2-1），不影响真实执行门禁。改动未提交符合 `review` 阶段预期（参考 6-3~6-7 均在 done-registration 阶段提交代码）。

---

## Ledger Issue Review

台账来源：`_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md`。

| Issue ID | 归属 | 台账状态 | 触发时机 | 处理判定 | 证据 |
| --- | --- | --- | --- | --- | --- |
| `PHASE-ISSUE-015` | `6-8-skill-content-report-generation-v1` | `OPEN`（`phase-issue-ledger.md:40`） | 6-8 preflight、dev、review、done registration | **建议 `RESOLVED_PENDING_REVIEW`**（已处理且证据充分） | 必须动作"补齐报告生成 Skill 内容并证明支撑 ReportAgent 报告草稿"已由 6-8 内容文件 + 专项测试 7/7 OK + 全量 295/295 OK + `contracts.validate ok=True` 满足：`prompt_template.md`（AC1-5）、`output_schema.json`（AC6/9）、`success_example.json`（AC7）、两份 failure fixture（AC8）、`contract.json`（Task 4 完整 SkillContract，`validate_skill_contract=[]`）、`tests/test_skill_content_report_generation.py:111-292`。阻断规则"6-8 未 done 时不得把 3-6 真实模型切换标完成"——本审计给出 `Done Eligibility：YES`，3-6 真实模型切换属后续独立工作，本 Story 未声称其完成。 |
| `PHASE-ISSUE-001` | `PROCESS-GATE-ALL` | `OPEN`（`phase-issue-ledger.md:26`） | 每个 Story 的 done registration | **保持 `OPEN`**（非阻断，延后到 done-registration） | 仅要求 done-registration 写明证据标准（复审 `PASS`/`Done Eligibility=YES`/`Allowed Status Transition=review -> done`）。本报告 `Status Registration Handoff` 已给出该标准。6-1~6-7 均按此登记，非本 Story 阻塞项。 |
| `PHASE-ISSUE-016` | `6-9-skill-content-story-card-v1` | `OPEN`（`phase-issue-ledger.md:41`） | 6-9 各阶段 | **`OUT_OF_SCOPE`** | 归属 6-9，与 6-8 无依赖。不得要求 6-8 修。 |
| `PHASE-ISSUE-029` | `runtime/fake-harness-ui-polish-follow-up` | `OPEN`（`phase-issue-ledger.md:54`） | follow-up 各阶段 | **`OUT_OF_SCOPE`** | 台账明确"不阻塞 `3-6-report-agent-fake-harness`"，与 6-8 无依赖。不得要求 6-8 修。 |

**是否允许状态进入 done**：允许。无 P0/P1；`PHASE-ISSUE-015` 证据充分，建议 `RESOLVED_PENDING_REVIEW`；`PHASE-ISSUE-001` 为 PROCESS-GATE-ALL 非阻断；`PHASE-ISSUE-016`/`029` 不属本 Story。

**台账建议更新**（由状态登记代理在 done-registration 阶段写回）：
- `PHASE-ISSUE-015`：`OPEN` → `RESOLVED_PENDING_REVIEW`，证据指向本复审报告 + `tests/test_skill_content_report_generation.py` 7/7 OK + 全量 295/295 OK + `contracts.validate ok=true` + 代码提交（done-registration 阶段产生）。
- `PHASE-ISSUE-001`：`OPEN` → `OPEN`（PROCESS-GATE-ALL，本次 done-registration 写明采用本复审 `PASS`/`Done Eligibility=YES`/`Allowed Status Transition=review -> done` 证据标准）。

---

## Required Fixes（给修复代理的最小修复清单）

无 P0/P1 必须修复项。以下为 P2 处置建议（均不阻塞 done）：

1. **P2-1（`fix-during-status-registration`，状态登记代理执行）**：在 done-registration 阶段把 `story-index.md:68` 的 `6-8-skill-content-report-generation-v1` 状态由 `ready-for-dev` 同步为 `done`（经本复审 `review -> done` 后），并同步 `story-index.md` 总览计数与 §5 一致性核对段（参考 6-3~6-7 索引同步惯例）。
2. **P2-2（`fix-before-integration`，3-6 真实模型切换/集成阶段执行，非本 Story 范围）**：在 3-6 切换真实模型前，把 `superinterviewer/agents/report_agent.py:44-56` 输出结构对齐到 6-8 `output_schema.json`（字段名 `per_question_details`/`recommended_practice_directions`、`sample_limitations` 形状 `insufficient`/`reason`/`completed_feedback_count`/`covered_knowledge_points_count`、补 `report_id`/`path`/`warnings`/`resolution_status` 等），或在该集成点显式映射；同时修正 6-8 Dev Notes `:97` 关于"3-6 直接返回 success_example.json"的叙述失真。
3. **P2-3（`defer`，可后续处理）**：可视情补第 3 份失败 fixture 命中"无来源追溯"阻塞条件，以穷尽 `contraction.md:531` 三条 report 阻塞条件；非阻塞。

---

## Status Registration Handoff

- **Story Key：6-8-skill-content-report-generation-v1**
- **Review Verdict：PASS**
- **Done Eligibility：YES**
- **P0 Count：0**
- **P1 Count：0**
- **P2 Count：3**
- **P2 Disposition Summary**：
  - P2-1（`story-index.md` 状态投影滞后 `ready-for-dev` vs `review`）→ `fix-during-status-registration`
  - P2-2（3-6 `report_agent.py:44-56` 输出结构与 6-8 `output_schema.json` 不一致；Dev Notes `:97` 叙述失真）→ `fix-before-integration`
  - P2-3（失败 fixture 覆盖 2/3 阻塞条件，未含"无来源追溯"；AC8 合规非穷尽）→ `defer`
- **Blocking Codes：无**
- **Allowed Status Transition：review -> done**

> 判定依据：`Verdict：PASS` 且 `Done Eligibility：YES` 且 `P0 Count：0` 且 `P1 Count：0`，且全部 P2 已登记并分类（无未分类 P2），测试证据完整（专项 7/7、全量 295/295、`contracts.validate ok=True`），故允许 `review -> done`。`P2-1` 为 `fix-during-status-registration` 不阻塞 done；`P2-2`/`P2-3` 不影响当前 Story 登记 done。done-registration 阶段须写回 `PHASE-ISSUE-015`（→ `RESOLVED_PENDING_REVIEW`）与 `PHASE-ISSUE-001`（保持 `OPEN`，登记证据标准），并同步 `story-index.md`、提交代码、生成 done-registration 报告。本登记不推进或解锁 `3-8`，也不把 `3-6` 真实模型切换标为完成（属后续集成，见 P2-2）。
