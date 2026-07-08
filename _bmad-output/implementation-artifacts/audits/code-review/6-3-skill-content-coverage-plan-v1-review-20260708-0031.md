# Story 6-3 Code Review（严格审计报告）

- 目标 Story：`6-3-skill-content-coverage-plan-v1`（coverage_plan_v1 Skill 内容定义：prompt template + output payload schema + 示例 fixture + SkillContract 实例）
- 审计类型：单 Story code-review（只读审计，除本报告外不修改任何文件）
- 审计时间：2026-07-08 00:31（Asia/Shanghai）
- 审计基线分支：`codex-1-5-real-eventstore-regression`
- 审计基线 commit：`01582f7`（= Story `baseline_commit` `01582f7b2998e22f7839bf38e5d7ea8f5f1f0841`，= 前置 4-2 done 提交，= 当前 HEAD）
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
| P2-1 | Story 正文 Dev Notes「Skill 内容三要素」整段（`6-3-skill-content-coverage-plan-v1.md:99-389`）仍使用 `initial_status`（固定 `not_started`）与 `source_refs`（coverage[] 内）字段命名，与实际交付物（`status:"new"` / `evidence_refs`）及 Dev Agent Record「字段裁定」（`6-3-skill-content-coverage-plan-v1.md:424,439`）不一致。 prose 中的 `initial_status:"not_started"` 不在 `SessionState.coverage[].status` 枚举 `new\|in_progress\|covered\|weak` 内（`mvp_execution_design.md:269`），即 prose 示例 schema 本身就是无效的；实际交付物已正确对齐 `contraction.md:86`。 | stale prose `6-3-skill-content-coverage-plan-v1.md:169,187,193,218-278,281-329,335-385`；实际交付 `output_schema.json:18-25,40-45,50`、`prompt_template.md:36-37,48,50`、`success_example.json:15,17`；裁定记录 `6-3-skill-content-coverage-plan-v1.md:424,439`；权威枚举 `mvp_execution_design.md:269`、`contraction.md:86` |
| P2-2 | `story-index.md` 状态快照滞后：6-3 仍显示 `ready-for-dev`（`story-index.md:63`），总览显示 `Status = review \| 0`（`story-index.md:16`），与 Story 正文（`review`，`6-3-skill-content-coverage-plan-v1.md:7`）和 `sprint-status.yaml`（`review`，`sprint-status.yaml:79`）不一致。 | `story-index.md:16,63`；Story 正文 `6-3-skill-content-coverage-plan-v1.md:7`；`sprint-status.yaml:79` |
| P2-3 | AC7 禁用字段守恒的测试覆盖非穷尽：`assert_no_forbidden_fields` 仅对 3 个 AgentDraft fixture 调用（`tests/test_skill_content_coverage_plan.py:116,130,139`），未对 `output_schema.json` 与 `contract.json` 显式断言无禁用字段。AC7（`6-3-skill-content-coverage-plan-v1.md:33`）要求「output payload schema 与两个 fixture 均不得包含禁用字段」；schema/contract 实测无禁用字段（`additionalProperties:false` + 显式 properties，`output_schema.json:6,17`；`contract.json` 无 `next_state`/`state_change`/`transition`/`commit_intent`/`event_type` 键），但缺测试断言。 | 测试 `tests/test_skill_content_coverage_plan.py:38-50,116,130,139`；schema `output_schema.json:6,17,26-80`；contract `contract.json:1-196` |
| P2-4 | 仓库内存在两份不一致的 `coverage_plan_v1` SkillContract 定义：(a) 已提交的 0-6 占位 fixture `contracts/fixtures/skill_contract/coverage_plan_v1.json`（`prompt_template:"PLACEHOLDER_ONLY: ... deferred to Story 6-3"`、`content_schema` 仅 `x-placeholder`、`blocking_conditions:[]`）；(b) 6-3 未提交的真实交付 `skills/fixtures/skill_content/coverage_plan_v1/contract.json`（真实 prompt + 完整 content_schema + 4 条 blocking_conditions）。0-6 占位现已陈旧（仍声明「deferred to Story 6-3」），且 6-3 contract 未注册进默认 runtime registry（`SkillLoader.load("coverage_plan_v1")` 默认 `SkillNotFoundError`；6-3 测试用临时 registry 规避，系 preflight P2-2 已批准的决策）。3-8 真实模型接入须明确以 6-3 交付物为权威，并解决注册/发现机制。 | 0-6 占位 `superinterviewer/contracts/fixtures/skill_contract/coverage_plan_v1.json:15,18,67`（commit `d6d3b4c`）；6-3 交付 `superinterviewer/skills/fixtures/skill_content/coverage_plan_v1/contract.json:26-112,190-195`；loader 默认 registry `superinterviewer/skills/loader.py:16,29-43`；测试临时 registry `tests/test_skill_content_coverage_plan.py:88-103` |

## P2 Disposition

| P2 ID | 分类 | 结论 |
| --- | --- | --- |
| P2-1 | `fix-before-wave-closeout` | 属 Story 正文文档刷新/内部一致性问题：实际交付物正确且为下游权威消费对象，不影响任何下游 Story 开工预检（6-4~6-9 前置为 6-1，非 6-3 prose）、前置产物路径、接口契约（实际文件即契约）或测试证据（测试用实际文件）。按 P2 硬性规则，此类文档刷新/非阻塞清洁度问题归 `defer` 或 `fix-before-wave-closeout`。考虑到 prose 展示的是**无效**字段名（`initial_status:"not_started"` 不在枚举内），可能误导 EPIC 6 同波 Skill（6-4~6-9，均 `ready-for-dev`）作者照抄，故归 `fix-before-wave-closeout`：在 EPIC 6 Skill 内容波收尾前刷新「三要素」段，使其与实际交付物 + Dev Agent Record 裁定 + `contraction.md:86`/`mvp_execution_design.md:269` 一致。不阻塞 6-3 done。 |
| P2-2 | `fix-during-status-registration` | `story-index.md` 仅表现为当前 Story 状态快照滞后；Story 正文状态（`review`）与 `sprint-status.yaml`（`review`）已一致。按 P2 硬性规则，此类必须分类为 `fix-during-status-registration`，不得分类为 `fix-before-next-story`。由状态登记代理在 `review -> done` 登记时同步推进 6-3 索引状态并刷新总览计数。 |
| P2-3 | `defer` | schema/contract 无禁用字段由 `additionalProperties:false` + 显式 properties 列表构造保证（`output_schema.json:6,17`），且 success fixture 经 `check_output_schema` 间接验证 schema 不允许禁用字段。属非阻塞测试补强/清洁度问题，不影响后续 Story 开工或集成。 |
| P2-4 | `fix-before-integration` | 影响 `3-8-real-model-harness-integration`（集成/真实 runtime Story）：3-8 须以 6-3 交付物为权威并解决 contract 注册/发现机制（更新 0-6 占位或将 6-3 contract 纳入可加载 registry）。不影响当前 6-3 登记 done（6-3 已在自身范围内交付真实内容并经测试证明可被 `SkillLoader` 加载）；修复属 0-6/3-8 范畴，不在 6-3 `可修改文件位置`（`6-3-skill-content-coverage-plan-v1.md:67-73`）内。按规则「影响 3-8 或任何集成/真实 runtime Story，但不影响当前 Story 登记 done」→ `fix-before-integration`。 |

无未分类 P2。无 `BLOCKED_P2_TRIAGE_OR_FIX_REQUIRED`。

---

## AC Trace Matrix

| AC | 代码证据 | 测试证据 | 结论 |
| --- | --- | --- | --- |
| AC 1（完整可用中文 prompt template，含 `{resume_snippet}`/`{job_snippet}`/`{persona_id}` 占位符，非伪代码/占位） | `prompt_template.md:5-7`（占位符清单及取值来源）、`:19-26`（输入区嵌入占位符）、`:1-59`（完整可用文本，非 PLACEHOLDER_ONLY）；`contract.json:113`（SkillContract `prompt_template` 字段为非空真实摘要，`skill_contract_validate.py:133` `require_non_empty_string` 校验） | `tests/test_skill_content_coverage_plan.py:54-64`（断言三占位符存在、`"至少 3 个后端/服务端工程考点"`、`"不得脱离后端/服务端软件工程岗位语境"`、`"Runtime"`、不含 `"PLACEHOLDER_ONLY"`） | 覆盖 ✅ |
| AC 2（prompt 写出 FR-4 约束：≥3 后端/服务端考点；每考点含名称/权重/出题依据/初始状态；不脱离后端语境；权重可解释） | `prompt_template.md:32`（≥3、最多 6）、`:33`（每考点含名称/权重/出题依据/初始状态/证据引用）、`:12`（不得脱离后端/服务端语境，禁前端/产品/销售/市场/行政/泛团队管理）、`:35`（权重 0-1、不强制总和 1、`rationale` 须说明相对依据）、`:36`（初始状态固定 `status:"new"`，对应 `SessionState.coverage[]`） | `tests/test_skill_content_coverage_plan.py:61-63`（断言 `"至少 3 个后端/服务端工程考点"`、`"不得脱离后端/服务端软件工程岗位语境"`） | 覆盖 ✅ |
| AC 3（prompt 写出来源引用约束：考点必须引用 `{resume_snippet}`/`{job_snippet}` 片段，对应 `contraction.md:548-549`） | `prompt_template.md:13`（每个考点必须能引用简历/岗位片段）、`:37`（来源引用使用 `evidence_refs`，每条含 `source_type`/`source_id`/`summary`）；`contract.json:174-189`（`source_ref_policy.agent_generated_content_requires_source_refs=true`） | `tests/test_skill_content_coverage_plan.py:59`（占位符存在）+ schema `evidence_refs.minItems:1`（`output_schema.json:52`） | 覆盖 ✅ |
| AC 4（output payload schema 映射 `AgentDraft.content`/`coverage_plan_generated` payload/`SessionState.coverage[]`；含 `rationale` 与 source_refs） | `output_schema.json:10-83`（content schema）；字段 `coverage_id/name/weight/status/rationale/evidence_refs`（`:18-25`）对齐 `contraction.md:86`（`SessionState.coverage[]`）与 `contraction.md:563`（`coverage_plan_generated` payload `coverage[]`）；含 `rationale`（`:46`）与 SourceRef 列表 `evidence_refs`（`:50-79`，对齐 `SessionState.coverage[].evidence_refs`）。字段裁定（`status`/`evidence_refs` 而非 `initial_status`/`source_refs`）由 preflight P1-1 批准（`6-3-...-preflight-20260707-2307.md:21-25,142`），权威 ground-truth 为 `contraction.md:86` 与 `mvp_execution_design.md:269`（`status` 枚举 `new\|in_progress\|covered\|weak`）；AgentDraft 顶层 `source_refs` 见 `contraction.md:122`，fixtures 顶层 `source_refs` 见 `success_example.json:69-80` | `tests/test_skill_content_coverage_plan.py:66-87`（断言 required=`["coverage"]`、`minItems=3`、`maxItems=6`、coverage 项 required 集合=`{coverage_id,name,weight,status,rationale,evidence_refs}`、`status.enum=["new"]`、`source_type` 含 `resume`） | 覆盖 ✅（字段裁定经 preflight 批准；AC4(c) 强制 `evidence_refs` 与 AC4(d) `source_refs` 的内部张力由裁定消解，SourceRef 列表以 `evidence_refs` 落地于 content、以 `source_refs` 落地于 AgentDraft 顶层） |
| AC 5（≥1 成功 fixture：完整、可解析、满足 AC2-4 的 AgentDraft JSON） | `success_example.json:1-85`（4 个后端/服务端考点、各含 `coverage_id/name/weight/status:"new"/rationale/evidence_refs`、权重 0.35/0.3/0.2/0.15 可解释、无禁用字段、可解析 JSON） | `tests/test_skill_content_coverage_plan.py:105-116`（`SkillContractEnforcer.check_output_schema` → `allowed=True`、`skill_id="coverage_plan_v1"`、`output_type="coverage_plan"`、`assert_no_forbidden_fields`） | 覆盖 ✅ |
| AC 6（≥1 失败 fixture，标注具体触发阻塞条件，复用 6-2 阻塞条件模式且与 `contraction.md` §4.5 一致） | `failure_example_missing_source_refs.json:40-45`（`cov_003` 缺 `evidence_refs`）、`:57-59`（`warnings:["blocking_condition:missing_source_refs"]`、`audit_summary` 标注 `missing_source_refs`）；`failure_example_out_of_domain.json:13,27,41`（团队沟通/市场推广/前端交互三个非后端考点）、`:63-66`（`warnings:["blocking_condition:domain_scope_invalid"]`、`audit_summary` 标注 `domain_scope_invalid`）；`contract.json:190-195`（`blocking_conditions` 含 `missing_source_refs`/`domain_scope_invalid`/`forbidden_control_field_present`/`hidden_chain_of_thought_present`） | `tests/test_skill_content_coverage_plan.py:118-130`（missing_source_refs → `allowed=False`/`reason="output_schema_mismatch"`/`signal="retryable_error"`/`audit_summary` 含 `missing_source_refs`）；`:132-139`（out_of_domain `audit_summary` 含 `domain_scope_invalid`、`contract.blocking_conditions` 含 `domain_scope_invalid`） | 覆盖 ✅ |
| AC 7（schema 与两个 fixture 不得含 `next_state`/`state_change`/`transition`/`commit_intent`/`event_type`） | `output_schema.json`（无禁用字段，`additionalProperties:false` `:6,17`）；`contract.json`（无禁用字段键）；3 个 fixture 均无禁用字段（`success_example.json`/`failure_example_missing_source_refs.json`/`failure_example_out_of_domain.json` 实测） | `tests/test_skill_content_coverage_plan.py:38-50`（`assert_no_forbidden_fields` 递归扫描 `FORBIDDEN_FIELDS`）、`:116,130,139`（对 3 fixture 调用）；schema/contract 未显式断言 → P2-3 | 覆盖（fixture）；schema/contract 由构造保证，测试断言缺 → P2-3 |
| AC 8（Dev Notes 明确写出 3-1/3-8 前置关系） | `6-3-skill-content-coverage-plan-v1.md:389`（「本 Story 完成后，`3-1-planner-agent-fake-harness` 在切换为真实模型调用时必须使用本 Story 定义的 prompt template 和 output payload schema；`3-8-real-model-harness-integration` 的四个核心 Skill 前置条件之一由本 Story 满足。」）、`:86-87`（依赖前置段同述） | 文档型 AC，由阅读 Story 正文核验 | 覆盖 ✅ |

---

## Boundary Check（控制边界 FA-INV-01 ~ FA-INV-10）

6-3 Control Boundary = **POLICY_LAYER（内容定义）**（`6-3-skill-content-coverage-plan-v1.md:49-51,71-76`；`story-index.md:63`；`final-architecture-v1.md:37,49`）。本 Story 只声明 prompt template + output payload schema + fixture + `SkillContract` 实例，不执行模型调用、不写状态、不提交事件。逐项核对：

| 不变量 | 架构来源 | 6-3 一致性 | 证据 |
| --- | --- | --- | --- |
| FA-INV-01 Runtime 唯一 CONTROL_PLANE | `final-architecture-v1.md:251` | ✅ 6-3 不触控制面（仅数据/文档产物） | `6-3-skill-content-coverage-plan-v1.md:51,76`；无控制面代码 |
| FA-INV-02 Runtime 唯一 STATE OWNER | `final-architecture-v1.md:252` | ✅ 6-3 不写 state | `6-3-skill-content-coverage-plan-v1.md:76`；无 state 写入 |
| FA-INV-03 Runtime 唯一 FLOW OWNER | `final-architecture-v1.md:253` | ✅ prompt 明令禁止 `next_state`/流程跳转/事件提交 | `prompt_template.md:11`；`6-3-skill-content-coverage-plan-v1.md:62` |
| FA-INV-04 Agent 只拥有 EXECUTION | `final-architecture-v1.md:254` | ✅ 6-3 约束 PlannerAgent 只输出考点分布/理由 | `prompt_template.md:11`；`mvp_execution_design.md:110` |
| FA-INV-05 Tool Router 只拥有 TOOL ACCESS | `final-architecture-v1.md:255` | ✅ 6-3 不涉及工具 | `6-3-skill-content-coverage-plan-v1.md:74`；无 ToolRequest |
| FA-INV-06 Memory 只拥有 MEMORY | `final-architecture-v1.md:256` | ✅ 6-3 不触记忆 | 无 memory import/写入 |
| FA-INV-07 Policy 由 Runtime 强制，ReviewerAgent 只返回结果 | `final-architecture-v1.md:257` | ✅ 6-3 只声明策略（prompt+schema+blocking_conditions），不强制 | `6-3-skill-content-coverage-plan-v1.md:51,76`；`contract.json:190-195`（声明非执行） |
| FA-INV-08 框架输出须先降级为 AgentDraft/ToolResult/ReviewResult | `final-architecture-v1.md:258` | ✅ output_schema 映射 `AgentDraft.content`（`output_type=coverage_plan`） | `output_schema.json:4`；`contract.json:26-28`；`contraction.md:121` |
| FA-INV-09 events.jsonl 唯一事实源 | `final-architecture-v1.md:259` | ✅ 6-3 不写事件 | `6-3-skill-content-coverage-plan-v1.md:76`；无 append_event |
| FA-INV-10 fact_conflict 正交阻塞标记 | `final-architecture-v1.md:260` | ✅ 6-3 不触 blocking_issue | 无 blocking_issue 字段 |

**控制边界执行核验**：
- 6-1 文件未触碰：`superinterviewer/skills/loader.py`/`enforcement.py`/`errors.py` 与 `superinterviewer/contracts/skill_contract_validate.py` 均未出现在 `git status` modified 列表（`git status --short` 实测为空），符合 `6-3-skill-content-coverage-plan-v1.md:73`「不得修改 loader.py、enforcement.py」。
- 无越权 import：`tests/test_skill_content_coverage_plan.py:10-13` 仅 import `contracts.skill_contract_validate`/`skills.enforcement`/`skills.loader`/`tests.test_skill_contract`，无 `storage`/`tools`/`runtime` 实现 import。
- 不保存用户事实：fixtures 中 `resume_snippet`/`job_snippet` 均为虚构占位文本（`success_example.json:21,35` 等），无真实简历/岗位数据。

**fake/stub/real runtime 策略核对**：6-3 属 POLICY_LAYER 内容定义，不做任何模型调用（`6-3-skill-content-coverage-plan-v1.md:55,89-91`）；fixtures 为数据文件，用于 (a) 6-1 `SkillLoader` 加载测试、(b) 3-1 fake harness 固定输出。未以 fake 冒充 real，未引入真实模型/网络依赖。✅

**contraction.md 契约逐项核对**：
- `SessionState.coverage[]` 字段（`contraction.md:86`：`coverage_id`/`name`/`weight`/`status`/`evidence_refs`）→ `output_schema.json:18-25` 完全对齐 ✅。
- `AgentDraft` 禁用字段（`contraction.md:128-136`）→ schema/fixture 均无（AC 7）✅。
- `AgentDraft.content` 须匹配 Skill output schema（`contraction.md:121`）；mismatch → `retryable_error`（`contraction.md:521`）→ `enforcement.py:33` `check_output_schema` 返回 `retryable_error`，missing_source_refs fixture 触发该路径 ✅。
- source_ref policy（`contraction.md:548-549`：Agent 生成内容必须提供 `source_refs`）→ `contract.json:174-189` `source_ref_policy` + fixtures 顶层 `source_refs`/coverage `evidence_refs` ✅。
- `coverage_plan_generated` payload `coverage[]`（`contraction.md:563`）→ `output_schema.json` coverage[] 结构对齐 ✅。
- `SkillContract` 12 字段（`contraction.md:487-500`）→ `contract.json` 含全部 12 字段（`SKILL_CONTRACT_FIELDS`，`skill_contract_validate.py:21-23`），`tests/test_skill_content_coverage_plan.py:102-103` 断言 `set(loaded)==SKILL_CONTRACT_FIELDS` 且 `validate_skill_contract(loaded)==[]` ✅。
- `mvp_execution_design.md:110` PlannerAgent 输出边界（允许考点分布/下一步动作候选/推荐理由；禁止 `next_state`/流程跳转/事件提交）→ `prompt_template.md:11` 措辞一致 ✅。

---

## Test Evidence

| 命令 | 结果 | 来源 |
| --- | --- | --- |
| `python -B -m unittest tests.test_skill_content_coverage_plan -v` | 6/6 OK（`Ran 6 tests in 0.006s ... OK`） | 本次审计实测（2026-07-08 00:31） |
| `python -B -m unittest tests.test_skill_loader tests.test_skill_content_coverage_plan -q` | 15/15 OK（`Ran 15 tests in 0.029s ... OK`） | 本次审计实测 |
| `python -B -m superinterviewer.contracts.validate` | `{"ok": true, ...}`，exit 0，0 未匹配结果 | 本次审计实测 |
| `python -B -m unittest discover -s tests -p "test_*.py" -q` | 263/263 OK（`Ran 263 tests in 3.726s ... OK`） | 本次审计实测 |

注：`contracts.validate` 输出中出现的 `"summary must be a non-empty string"` 属于 `cli_view_model/invalid_source_ref_missing_summary.json` negative-test fixture 的「预期拒绝」证据（`expected: rejected / actual: rejected / matched: true`），非失败；顶层 `ok=true`、exit 0。

覆盖场景（`tests/test_skill_content_coverage_plan.py`）：
- 成功路径：success fixture 经 `SkillContractEnforcer.check_output_schema` → `allowed=True`，且无禁用字段（`test_success_example_when_checked_against_contract_is_allowed`，`:105-116`）。
- 失败/拒绝路径：missing_source_refs fixture → `output_schema_mismatch`/`retryable_error`，`audit_summary` 标注 `missing_source_refs`（`test_missing_source_refs_example_when_checked_against_contract_is_retryable_error`，`:118-130`）。
- 边界路径：contract 经临时 dedicated registry 被 `SkillLoader.load("coverage_plan_v1")` 加载，版本/字段完整性/`allowed_agents`/`content_schema` 一致、`validate_skill_contract==[]`（`test_contract_when_loaded_with_dedicated_registry_matches_skill_loader_contract`，`:88-103`）；out_of_domain fixture 标注 `domain_scope_invalid` 且 `contract.blocking_conditions` 含该项（`:132-139`）；prompt 占位符/边界/非 PLACEHOLDER_ONLY（`:54-64`）；schema 字段对齐 SessionState（`:66-87`）。

测试质量评估：覆盖成功/失败/边界三类路径，以行为断言为主（`allowed`/`reason`/`signal`/`audit_summary`/`required` 字段集合/`enum`/`SkillLoader` 加载结果/`validate_skill_contract` 结果），未仅测实现细节。`assert_no_forbidden_fields` 递归扫描覆盖 3 个 fixture。缺测项见 P2-3（schema/contract 未显式断言无禁用字段，非核心行为缺失）。

---

## Status Consistency

| 项 | 值 | 一致性 |
| --- | --- | --- |
| Story 正文状态 | `Status: review`（`6-3-skill-content-coverage-plan-v1.md:7`） | 基准 |
| `sprint-status.yaml` | `6-3-skill-content-coverage-plan-v1: review`（`sprint-status.yaml:79`） | ✅ 与 Story 正文一致 |
| Dev Agent Record | 完整：Context Reference（`6-3-skill-content-coverage-plan-v1.md:406-412`）、Agent Model Used=GPT-5 Codex（`:416`）、Debug Log（`:418-434`）、Completion Notes（`:436-444`）、File List（`:446-456`）、Change Log（`:458-460`） | ✅ 完整 |
| File List | 9 项全部存在：Story 文件、`sprint-status.yaml`、`prompt_template.md`、`output_schema.json`、`success_example.json`、`failure_example_missing_source_refs.json`、`failure_example_out_of_domain.json`、`contract.json`、`tests/test_skill_content_coverage_plan.py` | ✅ 全部存在（实测 Read + Glob） |
| `story-index.md` | 6-3 仍为 `ready-for-dev`（`story-index.md:63`），总览 `Status = review \| 0`（`story-index.md:16`） | ❌ 快照滞后 → P2-2（`fix-during-status-registration`） |
| baseline_commit | `01582f7b2998e22f7839bf38e5d7ea8f5f1f0841`（`6-3-skill-content-coverage-plan-v1.md:2`）= 当前 HEAD `01582f7` = 前置 4-2 done 提交 | ✅ 一致 |
| 实现文件 git 状态 | `superinterviewer/skills/fixtures/skill_content/`、`tests/test_skill_content_coverage_plan.py` 均为 untracked（`??`）；`git ls-files` 对 6-3 实现文件返回空 | ✅ 符合 `review` 阶段惯例（`review -> done` 登记时随「implement reviewed changes」提交，参照 4-2/4-1/3-6/3-7 模式；4-2 review `:141` 同判） |
| 前置 6-1 实现文件 git 状态 | `loader.py`/`enforcement.py`/`errors.py`/`skill_contract_validate.py` 均未出现在 modified 列表（clean） | ✅ 6-3 未触碰 6-1/0-6 实现文件，无回归 |
| 字段裁定一致性 | Dev Agent Record「字段裁定」（`:424`）与 Completion Notes（`:439`）声明 `status`/`evidence_refs`，与实际交付物一致；但 Story 正文「三要素」段（`:99-389`）仍为 `initial_status`/`source_refs` | ❌ Story 正文内部不一致 → P2-1（`fix-before-wave-closeout`） |

**Story Index 一致性判定**：`story-index.md` 滞后仅为生成索引快照滞后（其 `§0` 总览与各 Story 行由 `bmad-create-story` 批量生成投影，状态源以 Story 正文 + `sprint-status.yaml` 为准），Story 正文与 `sprint-status.yaml` 已一致为 `review`。该滞后不影响真实执行门禁（6-3 的执行门禁由 Story 正文 + sprint-status + 本 review 决定，不由 index 决定）。按 P2 硬性规则分类为 `fix-during-status-registration`，不阻塞 done。

---

## Ledger Issue Review

筛选规则：`归属 Story = 6-3-skill-content-coverage-plan-v1` 或 `PROCESS-GATE-ALL`，并核对触发时机是否覆盖 6-3 review。

| Issue ID | 归属 | 状态 | 触发时机 | 命中 6-3 | 处理结论 | 证据 |
| --- | --- | --- | --- | --- | --- | --- |
| `PHASE-ISSUE-010` | `6-3-skill-content-coverage-plan-v1` | `OPEN` | 6-3 preflight/dev/review/done registration | 命中（本 Story 台账） | **已处理且证据充分 → 建议 `RESOLVED_PENDING_REVIEW`**。台账问题为「`coverage_plan_v1` 等 Skill 目前 `prompt_template` 为 `PLACEHOLDER_ONLY`，内容质量未验收」。6-3 交付真实内容（非 PLACEHOLDER_ONLY）：`prompt_template.md:1-59`（完整中文 prompt，含 FR-4 约束与来源引用）、`output_schema.json`（完整 content_schema，对齐 `contraction.md:86`）、1 成功 + 2 失败 fixture、`contract.json`（完整 SkillContract，含真实 `blocking_conditions`）；测试 6/6 + 全量 263/263 + `contracts.validate` ok=true。阻断规则「`6-3` 未 done 时 `3-8` 继续保持 blocked」在 6-3 done registration 完成前仍生效（`3-8` 仍 blocked，因 6-4/6-5/6-6 亦未 done）。注：0-6 占位 fixture 仍为 PLACEHOLDER_ONLY（见 P2-4），但 6-3 交付物为权威内容，台账问题已由交付物关闭。 | 台账 `phase-issue-ledger.md:35`；交付物 `prompt_template.md:1-59`、`output_schema.json`、`contract.json:1-196`；测试 `tests/test_skill_content_coverage_plan.py`（6/6）；本报告 `Test Evidence` |
| `PHASE-ISSUE-001` | `PROCESS-GATE-ALL` | `OPEN` | 每个 Story 的 `done registration` | 命中（流程门禁） | review 阶段非阻断；阻断规则只约束 `done registration` 证据标准。本次 review 已产出 `Verdict: PASS` / `Done Eligibility: YES` / `Allowed Status Transition: review -> done` 证据标准，供后续 done-registration 引用。Story Dev Agent Record 已分类（`6-3-skill-content-coverage-plan-v1.md:443`）。 | 台账 `phase-issue-ledger.md:26`；本报告 `Status Registration Handoff` |
| `PHASE-ISSUE-011`/`012`/`013` | `6-4`/`6-5`/`6-6` | `OPEN` | 各 Skill Story preflight~done | 不命中 6-3（sibling Skill） | `OUT_OF_SCOPE`。仅阻塞 `3-8`；6-3 完成仅满足四前置之一，不关闭 011/012/013。 | `phase-issue-ledger.md:36-38` |
| `PHASE-ISSUE-014`/`015`/`016` | `6-7`/`6-8`/`6-9` | `OPEN` | 各 Skill Story preflight~done | 不命中 6-3 | `OUT_OF_SCOPE`。剩余 3 个 Skill，不阻塞 `3-8`。 | `phase-issue-ledger.md:39-41` |
| `PHASE-ISSUE-029` | `runtime/fake-harness-ui-polish-follow-up` | `OPEN` | follow-up 开工后 preflight~review | 不命中 6-3 | `OUT_OF_SCOPE`。CLI token 渲染问题，与 6-3 POLICY_LAYER 无关。 | `phase-issue-ledger.md:54` |

**台账命中结论**：
- 命中 P0：无。
- 命中当前 Story（6-3）的 P1：无。
- 命中当前 Story 的台账 Issue：`PHASE-ISSUE-010`（本 Story 归属），已用充分证据处理 → 建议 `RESOLVED_PENDING_REVIEW`（待 done registration 落 `RESOLVED`）。
- `PHASE-ISSUE-001`（PROCESS-GATE-ALL）：review 阶段非阻断，已产出证据标准。
- 无 `IN_SCOPE_FOR_DEV` 台账 Issue 未处理；6-3 未声称处理任何他 Story 台账问题。

**是否允许状态进入 done**：允许。无 P0/P1；`PHASE-ISSUE-010` 已用充分证据处理（建议 `RESOLVED_PENDING_REVIEW`，待 done registration 引用本 review + 代码提交后落 `RESOLVED`）；`PHASE-ISSUE-001` 证据标准已由本 review 产出。

### 台账建议更新

- `PHASE-ISSUE-010`：建议 `OPEN -> RESOLVED_PENDING_REVIEW`（done registration 阶段落 `RESOLVED`）。在 `§4. 更新模板` 新增一条 6-3 review 记录：
  > `2026-07-08 00:31 | PHASE-ISSUE-010 | 6-3-skill-content-coverage-plan-v1 | review | OPEN -> RESOLVED_PENDING_REVIEW | 6-3 交付真实 coverage_plan_v1 内容（prompt_template.md/output_schema.json/1 成功+2 失败 fixture/contract.json），非 PLACEHOLDER_ONLY；测试 6/6 + 全量 263/263 + contracts.validate ok=true；复审 _bmad-output/implementation-artifacts/audits/code-review/6-3-skill-content-coverage-plan-v1-review-20260708-0031.md Verdict: PASS / Done Eligibility: YES / Allowed Status Transition: review -> done；待 done registration 引用并落 RESOLVED | bmad-code-review`
- `PHASE-ISSUE-001`：建议保持 `OPEN`（PROCESS-GATE-ALL 跨 Story 门禁属性不变）。在 `§4. 更新模板` 新增一条 6-3 review 记录：
  > `2026-07-08 00:31 | PHASE-ISSUE-001 | 6-3-skill-content-coverage-plan-v1 | review | OPEN -> OPEN（PROCESS-GATE-ALL，当前 Story 证据标准已登记，非阻断） | 采用复审报告 _bmad-output/implementation-artifacts/audits/code-review/6-3-skill-content-coverage-plan-v1-review-20260708-0031.md 的 Verdict: PASS / Done Eligibility: YES / Allowed Status Transition: review -> done 作为本次完成证据标准；待 done registration 引用 | bmad-code-review`
- 其余 Issue：无需本次 review 修改（`011`~`016`/`029` 与 6-3 无关）。
- 本次 review 未直接修改台账（只读审计）；上表为建议，由后续 done-registration 阶段落笔。

---

## Required Fixes（给修复代理的最小修复清单）

> 仅 P2，均不阻塞 done。P2-1 建议 EPIC 6 波收尾前修；P2-2 由状态登记代理处理；P2-3 可 defer；P2-4 归 3-8/集成前。

1. **[P2-1, fix-before-wave-closeout]** 刷新 Story 正文「Skill 内容三要素」段（`6-3-skill-content-coverage-plan-v1.md:99-389`）：将示例 prompt/schema/fixture 中的 `initial_status`→`status`、`not_started`→`new`、coverage[] 内 `source_refs`→`evidence_refs`，使其与实际交付物（`output_schema.json`/`prompt_template.md`/fixtures）、Dev Agent Record「字段裁定」（`:424,439`）、`contraction.md:86`、`mvp_execution_design.md:269` 一致。仅文档刷新，不改交付物文件。
2. **[P2-2, fix-during-status-registration]** `story-index.md`：将 `6-3-skill-content-coverage-plan-v1` 状态由 `ready-for-dev` 推进为 `done`（随 `review -> done` 登记），并刷新总览 `Status = review`/`Status = done` 计数与 `§5` 一致性核对段。由状态登记代理在登记时完成，不需修复代理单独处理。
3. **[P2-3, defer]** 可选：在 `tests/test_skill_content_coverage_plan.py` 对 `output_schema.json` 与 `contract.json` 补 `assert_no_forbidden_fields` 断言（覆盖 AC7 schema/contract 侧）。
4. **[P2-4, fix-before-integration]** 3-8 真实模型接入前：明确 6-3 交付物 `skills/fixtures/skill_content/coverage_plan_v1/contract.json` 为 `coverage_plan_v1` 权威契约；更新 0-6 占位 fixture `contracts/fixtures/skill_contract/coverage_plan_v1.json`（移除「deferred to Story 6-3」/PLACEHOLDER_ONLY，或显式标注其为 schema-test stub 非权威内容）；并将 6-3 contract 纳入可加载 registry 或在 3-8 显式 `registry_dir` 指向，使 `SkillLoader.load("coverage_plan_v1")` 在真实 runtime 可解析。属 0-6/3-8 范畴，不在 6-3 `可修改文件位置` 内。

---

## Status Registration Handoff

- **Story Key：6-3-skill-content-coverage-plan-v1**
- **Review Verdict：PASS**
- **Done Eligibility：YES**
- **P0 Count：0**
- **P1 Count：0**
- **P2 Count：4**
- **P2 Disposition Summary**：
  - P2-1（Story 正文「三要素」段字段命名 stale，`initial_status`/`source_refs` 与实际交付 `status`/`evidence_refs` 不一致，且 `not_started` 不在枚举内）→ `fix-before-wave-closeout`
  - P2-2（`story-index.md` 状态快照滞后：6-3 仍 `ready-for-dev`，总览 `review | 0`）→ `fix-during-status-registration`
  - P2-3（AC7 schema/contract 未显式断言无禁用字段，由构造保证）→ `defer`
  - P2-4（0-6 占位 fixture 仍 PLACEHOLDER_ONLY + 6-3 contract 未注册进默认 runtime registry，权威定义待 3-8 明确）→ `fix-before-integration`
- **Blocking Codes：无**
- **Allowed Status Transition：review -> done**

判定依据：`Verdict: PASS` 且 `Done Eligibility: YES` 且 `P0 Count: 0` 且 `P1 Count: 0`，且全部 P2 已登记已分类（无未分类 P2，无 `BLOCKED_P2_TRIAGE_OR_FIX_REQUIRED`），AC 1-8 均有代码 + 测试证据，测试实测通过（6/6 + 15/15 + `contracts.validate` ok=true + 全量 263/263），控制边界 FA-INV-01~10 全部一致，前置 6-1 done 且产物齐备、接口匹配，无回归。`fix-during-status-registration` 的 P2-2 不阻塞 done（Story 正文 + sprint-status + File List + Dev Agent Record + 测试证据 + P0/P1 均满足）。

**状态登记代理执行要点**：
1. 提交 6-3 实现文件（`superinterviewer/skills/fixtures/skill_content/`、`tests/test_skill_content_coverage_plan.py`，当前 untracked）为「implement reviewed changes」提交，并按 `PHASE-ISSUE-001` 证据标准在台账登记该提交 hash（参照 4-2/3-6/3-7 模式）。
2. 在台账将 `PHASE-ISSUE-010` 由 `OPEN` 推进为 `RESOLVED`，完成证据引用本 review + 代码提交。
3. 同步 `story-index.md`（P2-2）：6-3 `review -> done`，刷新总览计数。
4. 登记 P2-1（`fix-before-wave-closeout`）、P2-3（`defer`）、P2-4（`fix-before-integration`）为后续跟踪项，不阻塞本次登记。
5. `3-8-real-model-harness-integration` 保持 `blocked`：6-3 done 仅满足四核心 Skill 前置之一，`6-4`/`6-5`/`6-6`（`PHASE-ISSUE-011`/`012`/`013`）仍 `OPEN`，`3-8` 阻塞不解除。
