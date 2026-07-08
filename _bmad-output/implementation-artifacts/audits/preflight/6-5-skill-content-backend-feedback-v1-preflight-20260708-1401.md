# Story 6-5 开工预检（Preflight）- backend_feedback_v1 Skill 内容定义

- 预检对象：`6-5-skill-content-backend-feedback-v1`
- 预检模式：单 Story 只读开工预检（除本报告外不修改任何文件）
- 预检时间：2026-07-08 14:01（Asia/Shanghai）
- 预检依据：用户硬性预检规则 + `bmad-check-implementation-readiness` skill 角色（Product Manager，需求可追溯性与计划缺口识别）
- 对照基线：`6-4-skill-content-question-generation-v1-preflight-20260708-0102.md`（同构 sibling Skill 内容预检，Verdict=CONDITIONAL_GO，已由 6-4 实现闭环 `8945a02` 验证其结论可执行）；`6-3-skill-content-coverage-plan-v1-preflight-20260707-2307.md`

## Verdict

**Verdict：CONDITIONAL_GO**

- Story：`6-5-skill-content-backend-feedback-v1`（非 `3-8`，3-8 专项四 Skill 硬确认规则不适用，见 §Preconditions Checked 末尾；但本 Story 自身是 `3-8` 四核心 Skill 硬前置之一）
- 预检结论：可进入 `bmad-dev-story`，但必须先把下列 P1 裁定项与 P2 执行计划项写入本 Story 执行计划；不得在未处理 P1 裁定项前直接进入实现。

## Blocking Items（按 P0/P1/P2 分级）

### P0（阻断开工）
- 无。

### P1（需在开工前/开工中澄清或显式编码，影响实现判断，但有权威 ground-truth 与 6-3/6-4 已落地先例可裁定，故不升级为 NO_GO）

- **P1-1（台账外·契约映射）output payload schema 字段与 `feedback_generated` 事件 payload 字段的映射须显式编码**
  - 现象：AC8（`6-5-skill-content-backend-feedback-v1.md:28-31`）要求 output schema 字段"能映射到"`feedback_generated` 事件 payload `feedback_id`、`answer_id`、`score`、`evidence`、`loss_points`、`next_actions`（`contraction.md:566`）。但 Story 给出的 schema（`6-5-skill-content-backend-feedback-v1.md:207-255`）与 prompt 输出格式（`:152-180`）使用 `overall_score`、`dimensions[]`、`reference_answer`、`source_refs`，与事件 payload 的 `score`/`evidence`/`loss_points`/`next_actions` 不是同名字段：`score`↔`overall_score`、`evidence`↔`dimensions[].rationale`+`source_refs`、`loss_points`↔`dimensions[].loss_points`、`next_actions` 不在 schema 内。
  - 与 6-4 P1-1 的差异：6-4 的命名分叉在 Story 内未裁定；**6-5 的 Story 已在 Dev Notes 显式裁定**（`6-5-skill-content-backend-feedback-v1.md:185`："`evidence`/`score` 由 `dimensions[]`/`overall_score` 映射，`next_actions` 由 Runtime 基于 `improvement` 生成，不在本 Skill 输出范围内强制展开为事件字段"），故无歧义、无需澄清，仅缺"显式编码进 Dev Notes"。
  - 影响：dev 若不在 `output_schema.json`/`contract.json` Dev Notes 显式声明 `content.overall_score -> feedback_generated.score`、`content.dimensions[].loss_points -> feedback_generated.loss_points`、`content.dimensions[].rationale+source_refs -> feedback_generated.evidence`、`feedback_generated.next_actions` 由 Runtime 从 `improvement` 派生的映射，后续 EPIC 1 提交管线（`StateCommitAdapter` 把 `AgentDraft.content`->`feedback_generated` payload）与 `3-8` 真实模型接入会出现 AC8"能映射到"判定缺口。
  - 不阻塞理由：ground-truth 已具（`6-5-skill-content-backend-feedback-v1.md:185` + `contraction.md:566`）；`AgentDraft.content` 是中间表示，提交层映射属 Runtime（1-4 `commit_domain_event`）职责，非 6-5 范围。
  - 必须动作：dev 在 Task 2 产出 `output_schema.json`/`contract.json` 时，显式编码上述 4 项 content->事件 payload 映射声明（建议在 `contract.json` 的 `output_schema` 或 Dev Notes 字段），确保 AC8"能映射到"可被 reviewer/3-8 无歧义验证。

- **P1-2（台账外·字段取值）`SkillContract.version` 取值与 6-1 `SkillLoader` 期望不一致**
  - 现象：Task 4（`6-5-skill-content-backend-feedback-v1.md:50`）描述"组装为完整 `SkillContract` 实例（`skill_id=backend_feedback_v1`, `version=v1`）"。但 6-1 `SkillLoader` 的 `expected_version` 为 `"skill_contract.v1"`，版本不符会抛 `SkillVersionMismatchError`（6-1 `loader.py` 期望值）。
  - 6-3 已落地先例（权威，本次独立核验）：`superinterviewer/skills/fixtures/skill_content/coverage_plan_v1/contract.json:3` 实取 `"version": "skill_contract.v1"`；`tests/test_skill_content_coverage_plan.py:99` 断言 `loaded["version"] == "skill_contract.v1"`。
  - 影响：dev 若按字面把 `version` 写成 `"v1"`，`contract.json` 将无法被 6-1 `SkillLoader.load()` 加载，直接违反 Task 4"确保能被 6-1 的 `SkillLoader` 正确加载和校验"。
  - 不阻塞理由：6-1 `SkillLoader` 与 6-3/6-4 已落地 `contract.json` 是权威 ground-truth，Task 4 成功标准（可加载）会强制 dev 发现正确取值。
  - 必须动作：dev 必须将 `SkillContract.version` 设为 `"skill_contract.v1"`（schema 版本），`"v1"` 仅作为 `skill_id` 后缀语义；不得混用。

- **P1-3（台账外·测试层级张力）失败 fixture 的 `feedback` 三条阻塞条件在 schema 层与 reviewer 层的强制层级未自洽**
  - 现象：AC10（`6-5-skill-content-backend-feedback-v1.md:33`）要求失败 fixture 命中 6-2 `feedback` 阻塞条件之一（无证据引用、岗位范围外评分、保存隐藏思维链，`control-resolution-plan.md:126`、`contraction.md:528`），并标注"Reviewer 应判定为 `blocking_error`（`policy_checks.source_refs_valid=false`、`policy_checks.no_hidden_chain_of_thought=false`）"（`6-5-skill-content-backend-feedback-v1.md:337`）。但：
    - "无证据引用"：Dev Notes 失败样例（`6-5-skill-content-backend-feedback-v1.md:326`）`source_refs` 为空数组 `[]`，而 6-5 schema（`:241-243`）规定 `source_refs: minItems:1`->该 fixture 会先在 6-1 `SkillContractEnforcer.check_output_schema` 层触发 `retryable_error`（`output_schema_mismatch`），而非抵达 Reviewer 层 `blocking_error`。
    - "岗位范围外评分"：Task 3.3（`6-5-skill-content-backend-feedback-v1.md:49`）要求"混入前端框架维度"，但 schema（`:221`）把 `dimensions[].name` 限定为 `{技术深度, 架构设计, 复杂问题解决, 工程化交付, 业务判断与影响力}` enum->"前端框架"维度名会先触发 schema enum 违反 -> `retryable_error`，非 `blocking_error`。
    - "保存隐藏思维链"：Dev Notes 失败样例含 `content.hidden_reasoning` 字段（`6-5-skill-content-backend-feedback-v1.md:327`）；schema 草案（`:207-255`）未设顶层/content `additionalProperties:false`->是否在 schema 层被拦取决于 dev 是否补 `additionalProperties:false`，与 Story 标注的 reviewer 层 `blocking_error` 路径不一致。
  - 影响：若 6-5 测试沿用 6-3 模式用 `check_output_schema` 校验这些 fixture，"无证据引用"（空 source_refs）与"岗位范围外评分"（越 enum）得到的是 schema 层 `retryable_error`，与 Story 标注的 reviewer 层 `blocking_error` 不一致；dev 须裁定每条红线由哪一层强制，并使 schema 枚举/约束、fixture、测试断言三者自洽。
  - 不阻塞理由：6-3 已有可复用先例（本次独立核验）--6-3 把 schema 层失败（`failure_example_missing_source_refs`）用 `check_output_schema` 测 `retryable_error`（`tests/test_skill_content_coverage_plan.py:118-130`），把 reviewer 语义层失败（`failure_example_out_of_domain`）用 `audit_summary` + `contract.blocking_conditions` 成员断言（`:132-139`），两层分开。6-5 可照此分轨。
  - 必须动作：dev 在 Task 3/4 裁定并落地--建议沿用 6-3 分轨：(a) schema 层靠 `source_refs minItems:1`、`dimensions[].name` enum 强制"无证据引用/岗位范围外评分"中可在结构层判定的子情形（`check_output_schema`->`retryable_error`）；(b) reviewer 语义层用 `contract.blocking_conditions`（编码 `no_evidence`/`out_of_scope_scoring`/`hidden_chain_of_thought` 等可机器判定标识）+ fixture `audit_summary` 标注对应阻塞条件（不依赖 `check_output_schema` 返回 `blocking_error`）；(c) 若确需 reviewer 层 `blocking_error` 可观察，则该 fixture 须 schema 合法（如 `source_refs` 非空但 `rationale` 语义上不引用回答、`dimensions[].name` 在 enum 内但评分维度语义越界）以抵达 reviewer。裁定结果写入 Dev Notes，并使失败 fixture 测试断言与 Story `:337` 标注自洽。

### P2（写入执行计划，不阻断开工）
- **P2-1（台账命中）`PHASE-ISSUE-012` 归属本 Story，状态 `OPEN`**
  - 证据：`phase-issue-ledger.md:37`（归属 `6-5-skill-content-backend-feedback-v1`；来源 `phase1-audit.md` §4 P2 #5/§6 建议 #5；触发时机含 `6-5` preflight/dev/review/done registration；阻断规则"`6-5` 未 done 时，`3-8-real-model-harness-integration` 继续保持 blocked"；状态 `OPEN`）。
  - 必须动作：本 Story 的交付物即为该 Issue 的关闭证据；done registration 阶段必须把 review/fixture/test/产品验收证据写回台账 `PHASE-ISSUE-012` 完成证据列，并把状态推进为 `RESOLVED`（镜像 6-3 关闭 `PHASE-ISSUE-010` `phase-issue-ledger.md:127-128`、6-4 关闭 `PHASE-ISSUE-011` `phase-issue-ledger.md:129-130`）。该 Issue 阻断规则只阻塞 `3-8` 解除与 `6-5` done，不阻塞 `6-5` 开工。

- **P2-2（台账外）`contract.json` 被 6-1 `SkillLoader` 发现的机制--直接复用 6-3 已落地先例**
  - 证据：6-3 把 `contract.json` 放在 `superinterviewer/skills/fixtures/skill_content/coverage_plan_v1/contract.json`（不在 `registry/`），测试用临时 `registry_dir` 拷贝后 `SkillLoader(registry_dir).load("coverage_plan_v1")`（`tests/test_skill_content_coverage_plan.py:88-103`，`:93` 拷贝、`:96` 加载、`:99` version 断言、`:102` `SKILL_CONTRACT_FIELDS` 断言、`:103` `validate_skill_contract==[]`）。
  - 必须动作：6-5 把 `contract.json` 放在 `superinterviewer/skills/fixtures/skill_content/backend_feedback_v1/contract.json`（`6-5-skill-content-backend-feedback-v1.md:75`），测试照 6-3 模式用临时 `registry_dir` 拷贝 + `SkillLoader(registry_dir).load("backend_feedback_v1")`，确保返回唯一契约（无 `SkillNotFoundError`/重复/版本不符）。不得改 6-1 `loader.py` 默认 `registry_dir`。

- **P2-3（台账外）`contract.json` 必须含 6-1 校验的全部 12 个 `SKILL_CONTRACT_FIELDS`**
  - 证据：6-1 `loader.py` 用 `SKILL_CONTRACT_FIELDS` 做缺字段校验；`contraction.md:487-500` 列出 12 字段（`skill_id`/`version`/`task_type`/`input_schema`/`output_schema`/`prompt_template`/`allowed_agents`/`tool_policy`/`privacy_policy`/`reviewer_requirement`/`source_ref_policy`/`blocking_conditions`）；6-3 `contract.json` 已落地完整 12 字段模板（`superinterviewer/skills/fixtures/skill_content/coverage_plan_v1/contract.json:1-3` 起），6-3 测试断言 `set(loaded) == SKILL_CONTRACT_FIELDS`（`tests/test_skill_content_coverage_plan.py:102`）与 `validate_skill_contract(loaded) == []`（`:103`）。
  - 必须动作：Task 4 的"完整 `SkillContract` 实例"必须含上述 12 字段（Story Task 4 `6-5-skill-content-backend-feedback-v1.md:50` 仅枚举 `skill_id`/`version`/`allowed_agents`，dev 须以 6-3 `contract.json` 为模板补齐其余字段）；`allowed_agents=["EvaluatorAgent"]`、`task_type="feedback"`、`output_schema.output_type="feedback"`、`output_schema.content_schema` 与本 Story `output_schema.json` 一致；通过 `validate_skill_contract` 与 `SkillContractEnforcer.check_output_schema` 双校验。

- **P2-4（台账外）`contract.json` 须显式编码 `feedback` 三条阻塞条件，与 6-2 对齐**
  - 证据：6-2 `feedback` 阻塞条件为"无证据引用、岗位范围外评分、保存隐藏思维链"（`contraction.md:528`、`control-resolution-plan.md:126`）；6-2 已落地 `reviewer_requirement.py` 与 `fixtures/reviewer_requirements/feedback.json`、`cases/feedback_block_no_evidence.json`（Glob 实测存在，`superinterviewer/skills/fixtures/reviewer_requirements/feedback.json`、`.../cases/feedback_block_no_evidence.json`）。
  - 必须动作：6-5 `contract.json` 的 `reviewer_requirement`（`feedback` 条目）与/或 `blocking_conditions` 须显式编码这三条阻塞条件（如 `no_evidence`/`out_of_scope_scoring`/`hidden_chain_of_thought` 等可机器判定标识），使失败 fixture 的 `audit_summary` 标注能与 `contract.blocking_conditions` 成员断言对应（参照 6-3 `failure_example_out_of_domain` 测法 `tests/test_skill_content_coverage_plan.py:132-139`）。与 P1-3 联动。

- **P2-5（台账外·AC 覆盖度/命名澄清）Task 3 要求 2 个失败 fixture，Dev Notes 示例为合并 fixture 且未覆盖第 3 条阻塞条件**
  - 现象：Task 3.2/3.3（`6-5-skill-content-backend-feedback-v1.md:48-49`）要求 `failure_example_no_evidence.json`（无证据引用）与 `failure_example_out_of_scope_scoring.json`（岗位范围外评分）两个独立 fixture；但 Dev Notes 示例（`:302-337`）给出的是单个合并 fixture（无证据引用 + 保存隐藏思维链），既不匹配 Task 3.2/3.3 任一文件名，也未单独覆盖"保存隐藏思维链"。三条 `feedback` 阻塞条件中，Task 3.2/3.3 仅覆盖 2 条（无证据引用、岗位范围外评分），"保存隐藏思维链"无独立 Task-3 fixture。
  - 不阻塞理由：AC10（`6-5-skill-content-backend-feedback-v1.md:33`）只要求"至少 1 个失败 fixture，触发阻塞条件之一"，Task 3 的 2 个已满足 AC 下限；6-2 `cases/feedback_block_no_evidence.json` 已覆盖"无证据引用"声明侧。
  - 必须动作（建议非强制）：(a) 按 Task 3.2/3.3 文件名落盘 2 个独立 fixture（不以 Dev Notes 合并示例为准）；(b) 为与 6-2 `feedback` 三条阻塞条件一一对应、提升 reviewer fixture 覆盖度，建议补第 3 个 `failure_example_hidden_chain_of_thought.json`（content 含 `hidden_reasoning` 或 audit_summary 标注 `hidden_chain_of_thought`）；若不补，须在 Dev Notes 说明"保存隐藏思维链"由 6-2 `cases` 声明侧覆盖、6-5 不重复，并确保合并示例不误导落盘文件名。

- **P2-6（台账外·控制边界标签 nuance）`POLICY_LAYER` 与 §3.6 `EXECUTION协议` 的措辞张力**
  - 现象：Story 与 `story-index.md:65` 把 6-5 控制边界标为 `POLICY_LAYER（内容定义）`；`final-architecture-v1.md:194` 把 `backend_feedback_v1` 归为"EXECUTION（执行）协议"。
  - 不阻塞理由：二者可调和--EPIC 6/Skill System 整体属 `POLICY_LAYER`（`final-architecture-v1.md:178`、`epics_v2-1.md:175`），§3.6 的"EXECUTION协议"指该 Skill 协议化的是一个执行类 Agent（EvaluatorAgent），而非控制边界冲突；与 FA-INV-01~10 不冲突（见 §控制边界核对）。
  - 必须动作：dev/reviewer 知悉该措辞差异即可，无需改架构文档；Story 的"只声明 prompt+schema、不执行/不写状态/不提交事件"边界与 FA-INV-07/08 一致。

- **P2-7（台账外·schema 精度建议）`overall_score`/`dimensions[].score` 的"一位小数"约束未在 schema 强制**
  - 现象：AC2（`6-5-skill-content-backend-feedback-v1.md:18`）要求"加权总分保留一位小数"；schema 草案（`6-5-skill-content-backend-feedback-v1.md:223,231`）只约束 `score`/`overall_score` 的 `minimum:1/maximum:5`，未用 `pattern`/`multipleOf` 强制一位小数。
  - 不阻塞理由：一位小数是模型输出措辞约束（prompt `:145` 已要求"保留一位小数"），schema 校验小数位为 best-effort；6-3/6-4 同样未在 schema 强制小数位。
  - 必须动作（建议非强制）：可在 `output_schema.json` 为 `overall_score` 加 `multipleOf:0.1` 或在 Dev Notes 说明"一位小数由 prompt 约束、schema 仅校验范围"；不强制。

## Preconditions Checked（前置 Story 状态与产物证据）

### 硬前置：`6-1-skill-loader-and-enforcement`（唯一硬依赖，`6-5-skill-content-backend-feedback-v1.md:89`、`story-index.md:65`）
- 状态：`done`
  - Story 正文：`6-1-skill-loader-and-enforcement.md:7`（`Status: done`）
  - sprint-status：`sprint-status.yaml:77`（`6-1-skill-loader-and-enforcement: done`）
  - story-index：`story-index.md:61`（`done`）
- Dev Agent Record：已填写（`6-1-skill-loader-and-enforcement.md:111-167`；Agent Model Used = GPT-5 Codex；Debug Log、Completion Notes、File List 齐全）。
- File List 与磁盘产物核对（Glob 实测一致）：
  - `superinterviewer/skills/errors.py` ✓
  - `superinterviewer/skills/loader.py` ✓（`SkillLoader.load` + 版本/缺字段校验）
  - `superinterviewer/skills/enforcement.py` ✓（`SkillContractEnforcer.check_output_schema`/`check_allowed_agent`）
  - `superinterviewer/skills/fixtures/registry/fixture_skill_v1.json` ✓（完整 `SkillContract` 12 字段模板）
  - `superinterviewer/skills/fixtures/skill_loader/{valid_contract,version_mismatch,missing_required_field,disallowed_agent,output_schema_mismatch}.json` ✓（5 类 fixture）
  - `tests/test_skill_loader.py` ✓
- 复审与完成登记证据（台账引用）：复审 `PASS`/`Done Eligibility=YES`/`Allowed Status Transition=review -> done`（`phase-issue-ledger.md:78`）；代码提交 `8af0e9c3d32e7119a4a943a6e087c33f3fc78e73`（`6-1-skill-loader-and-enforcement.md:109`）。
- 结论：**`BLOCKED_PREDECESSOR_STATUS` 不触发；`BLOCKED_PREDECESSOR_ARTIFACTS` 不触发。** 6-1 已 done 且产物齐备，6-5 的 `SkillLoader` 加载/`SkillContractEnforcer` 校验机制可用。

### 传递前置：`0-6-skill-contract-schema`（6-1 的硬前置，6-5 间接依赖其 `SkillContract` 结构）
- 状态：`done`（`sprint-status.yaml:35`、`story-index.md:37`）。
- 6-5 `contract.json` 须符合 0-6 `SkillContract` schema 与 `SKILL_CONTRACT_FIELDS`（`contraction.md:487-500`）；6-3 `contract.json` 已验证可通过 `validate_skill_contract`（`tests/test_skill_content_coverage_plan.py:103`），6-5 沿用同结构。

### 非前置但相关：`6-2-reviewer-requirement-fixtures`（6-5 失败 fixture 的阻塞条件语义来源；Story 标为"建议参考" `6-5-skill-content-backend-feedback-v1.md:90`，非硬依赖）
- 6-2 已 `done`（`sprint-status.yaml:78`、`story-index.md:62`）。
- 产物实测存在（Glob）：`superinterviewer/skills/reviewer_requirement.py`、`fixtures/reviewer_requirements/feedback.json`、`fixtures/reviewer_requirements/cases/feedback_block_no_evidence.json`。6-5 AC10 失败 fixture 须与 6-2 `feedback` 阻塞条件（`contraction.md:528`、`control-resolution-plan.md:126`：无证据引用、岗位范围外评分、保存隐藏思维链）对齐，见 P2-4/P1-3。

### 同构先例：`6-3-skill-content-coverage-plan-v1` 与 `6-4-skill-content-question-generation-v1`（非前置，但为 6-5 唯二已落地 Skill 内容模板）
- 6-3 状态：`done`（`sprint-status.yaml:79`、`story-index.md:63`；done registration `phase-issue-ledger.md:127-128`，复审 `Verdict: PASS`/`Done Eligibility: YES`/`review -> done`，提交 `f766a1e`）。
- 6-4 状态：`done`（`sprint-status.yaml:80`、`story-index.md:64`；done registration `phase-issue-ledger.md:129-130`，复审 `Verdict: PASS`/`Done Eligibility: YES`/`review -> done`，提交 `8945a02`）。
- 产物实测存在（Glob + Read）：6-3 `superinterviewer/skills/fixtures/skill_content/coverage_plan_v1/{prompt_template.md,output_schema.json,success_example.json,failure_example_missing_source_refs.json,failure_example_out_of_domain.json,contract.json}` 全部在位；6-4 `superinterviewer/skills/fixtures/skill_content/question_generation_v1/{prompt_template.md,output_schema.json,success_example_initial.json,success_example_follow_up.json,failure_example_story_library_reference.json,failure_example_no_coverage.json,contract.json}` 全部在位。
- 价值：6-3/6-4 已验证 6-5 需复用的全部机制--`version="skill_contract.v1"`（`coverage_plan_v1/contract.json:3`）、12 字段完整 `SkillContract`、临时 `registry_dir` 发现机制（`tests/test_skill_content_coverage_plan.py:88-103`）、success/failure fixture 测试分轨（`:105-139`）。6-5 直接以 6-3/6-4 为模板即可关闭 P1-2/P1-3/P2-2/P2-3/P2-4。
- 目标目录核对（Glob）：`superinterviewer/skills/fixtures/skill_content/backend_feedback_v1/` 目录**尚不存在**，符合 `ready-for-dev` 预期（无残留旧产物）。

### 3-8 专项四 Skill 硬确认规则：不适用
- 目标 Story 是 `6-5`，**非** `3-8-real-model-harness-integration`，故"必须额外确认 6-3/6-4/6-5/6-6 全部 done 且 `prompt_template.md`/`output_schema.json`/fixture/`contract.json` 实际存在"的规则不触发。
- 旁注（不构成 6-5 开工条件）：`3-8` 仍 `blocked`（`sprint-status.yaml:63`、`story-index.md:56`），因 6-5/6-6 未 done（6-3/6-4 已 done）；`PHASE-ISSUE-012`/`013`（`phase-issue-ledger.md:37-38`）均 `OPEN`。本 Story 完成仅满足 `3-8` 四前置之一（`backend_feedback_v1`，`epics_v2-1.md:569`）；**`3-8` 不得在本 Story 完成前开始真实模型接入工作**（`6-5-skill-content-backend-feedback-v1.md:93`）。

## 控制边界核对（vs `final-architecture-v1.md` FA-INV-01~10）

6-5 控制边界 = **POLICY_LAYER（内容定义）**，只声明 prompt template + output payload schema + fixture + `SkillContract` 实例，不执行模型调用、不写状态、不提交事件（`6-5-skill-content-backend-feedback-v1.md:55-57,78-86`）。逐项核对：

| 不变量 | 6-5 一致性 | 证据 |
| --- | --- | --- |
| FA-INV-01 Runtime 唯一 CONTROL_PLANE | 一致（6-5 不触控制面） | `final-architecture-v1.md:251`；6-5 不含控制面行为 |
| FA-INV-02 Runtime 唯一 STATE OWNER | 一致（6-5 不写 state，不刷新考点进展；FR-19 由 Runtime 基于事件下游处理） | `final-architecture-v1.md:252`；`6-5-skill-content-backend-feedback-v1.md:57,81` |
| FA-INV-03 Runtime 唯一 FLOW OWNER | 一致（prompt 明令禁止 next_state/状态迁移/事件提交） | `final-architecture-v1.md:253`；`6-5-skill-content-backend-feedback-v1.md:113-114` |
| FA-INV-04 Agent Layer 只 EXECUTION | 一致（6-5 是 Skill 内容，约束 EvaluatorAgent 只输出评分/点评/改进建议） | `final-architecture-v1.md:254`；`6-5-skill-content-backend-feedback-v1.md:61,63` |
| FA-INV-05 Tool Router 只 TOOL ACCESS | 一致（6-5 不涉及工具，不产生 ToolRequest） | `final-architecture-v1.md:255`；`6-5-skill-content-backend-feedback-v1.md:83` |
| FA-INV-06 Memory Layer 只 MEMORY | 一致（6-5 不触记忆，示例简历/回答片段为虚构占位） | `final-architecture-v1.md:256`；`6-5-skill-content-backend-feedback-v1.md:82` |
| FA-INV-07 Policy 由 Runtime 强制，ReviewerAgent 只返回结果 | 一致（6-5 只声明策略内容，`reviewer_requirement` 是声明，真正拒绝在 Runtime） | `final-architecture-v1.md:257`；`6-5-skill-content-backend-feedback-v1.md:55-57,62` |
| FA-INV-08 框架输出须先降级为 AgentDraft/ToolResult/ReviewResult | 一致（output_schema 映射 `AgentDraft.content`，`output_type=feedback`） | `final-architecture-v1.md:258`；`6-5-skill-content-backend-feedback-v1.md:185` |
| FA-INV-09 events.jsonl 为事实源 | 一致（6-5 不写事件，不生成 `feedback_generated`） | `final-architecture-v1.md:259`；`6-5-skill-content-backend-feedback-v1.md:85` |
| FA-INV-10 blocking_issue=fact_conflict 正交标记 | 一致（6-5 不触 blocking_issue，不设 fact_conflict 标记） | `final-architecture-v1.md:260`；`6-5-skill-content-backend-feedback-v1.md:85` |

结论：6-5 控制边界与 FA-INV-01~10 一致；`EvaluatorAgent` 输出边界"评分、证据化点评、改进建议"/"不保存点评，不更新考点状态"（`final-architecture-v1.md:111`、`mvp_execution_design.md:112`）与 Story AC7（`6-5-skill-content-backend-feedback-v1.md:27`）吻合；`AgentDraft` 禁用字段 `next_state`/`state_change`/`transition`/`commit_intent`/`event_type`（`contraction.md:128-136`、`mvp_execution_design.md:118`）与 AC11（`6-5-skill-content-backend-feedback-v1.md:34`）吻合（AC11 额外禁止 `coverage_status_update` 等考点状态字段，与 FA-INV-04/02 一致）；`skills/` 模块边界（`final-architecture-v1.md:49`）与 Story"可修改文件位置"（`6-5-skill-content-backend-feedback-v1.md:68-76`，明确不得改 6-1 的 `loader.py`/`enforcement.py`）吻合。唯一措辞张力见 P2-6，不构成不变量违反。

## Ledger Findings（台账命中与影响开工判定）

| Issue ID | 归属 | 状态 | 触发时机 | 阻断规则 | 对 6-5 开工影响 |
| --- | --- | --- | --- | --- | --- |
| `PHASE-ISSUE-012` | `6-5-skill-content-backend-feedback-v1` | `OPEN` | 6-5 preflight/dev/review/done registration | `6-5` 未 done 时 `3-8` 继续保持 blocked | **P2，不阻断开工**；交付物即关闭证据，done registration 写回台账 |
| `PHASE-ISSUE-001` | `PROCESS-GATE-ALL` | `OPEN` | 每个 Story 的 done registration | done-registration 须写明证据标准 | **不阻断 preflight/dev**（触发时机为 done registration）；6-5 done 时按复审 `PASS`/`Done Eligibility=YES`/`review -> done` 标准登记 |
| `PHASE-ISSUE-010`/`011` | `6-3`/`6-4` | `RESOLVED` | （6-3/6-4 已 done） | （已关闭） | **不归属 6-5，不影响**（sibling，已分别由 6-3/6-4 关闭，`phase-issue-ledger.md:127-130`） |
| `PHASE-ISSUE-013` | `6-6` | `OPEN` | 6-6 preflight~done | `6-6` 未 done 时 `3-8` 继续 blocked | **不归属 6-5，不影响 6-5 开工**（sibling Skill） |
| `PHASE-ISSUE-029` | `runtime/fake-harness-ui-polish-follow-up` | `OPEN` | follow-up preflight~review | 不回滚 7-1/7-2/7-3 done | **不归属 6-5，不影响 6-5 开工**（UI 文案 follow-up） |

台账命中规则应用：
- 无 P0 命中 -> 不触发 NO_GO(P0)。
- 当前 Story 台账命中仅 `PHASE-ISSUE-012`（P2，源自 `phase1-audit.md` §4 P2 #5/§6 建议 #5），其阻断规则明确只阻塞 `3-8`/`6-5 done`，不阻塞开工 -> 按规则为 CONDITIONAL_GO，写入执行计划（P2-1）。
- 无当前 Story 的台账 P1 命中；P1-1/P1-2/P1-3 为预检发现的 Story 内部问题（台账外），有权威 ground-truth（`contraction.md`、6-1 `loader.py`、6-3/6-4 已落地 `contract.json`/测试）可裁定，不升级 NO_GO。
- 无 ProductDecision 命中（`backend_feedback_v1` 评分维度/锚点/免责声明均为 PRD FR-16/17/18/NFR-3 既定约束，非待产品确认项；`prd-rewritten-v2.1.md:275-304,439-441` 已逐条核验）。

## In Scope Issues（本 Story 范围内、须在本 Story 处理）

1. P1-1 output payload schema -> `feedback_generated` 事件 payload 字段映射的显式编码（`6-5-skill-content-backend-feedback-v1.md:28-31,185,207-255` vs `contraction.md:566`）。
2. P1-2 `SkillContract.version` 取值须为 `"skill_contract.v1"`（`6-5-skill-content-backend-feedback-v1.md:50` vs 6-3 `contract.json:3`、`tests/test_skill_content_coverage_plan.py:99`）。
3. P1-3 失败 fixture 三条 `feedback` 阻塞条件的 schema 层（`retryable_error`）vs reviewer 层（`blocking_error`）强制层级裁定（`6-5-skill-content-backend-feedback-v1.md:33,221,241-243,326-337` vs `control-resolution-plan.md:126`、6-3 `tests/test_skill_content_coverage_plan.py:118-139`）。
4. P2-2 `contract.json` 发现机制--复用 6-3 临时 `registry_dir` 模式（`6-5-skill-content-backend-feedback-v1.md:75` vs `tests/test_skill_content_coverage_plan.py:88-103`）。
5. P2-3 `contract.json` 含全部 12 个 `SKILL_CONTRACT_FIELDS`（`6-5-skill-content-backend-feedback-v1.md:50` vs `contraction.md:487-500`、6-3 `contract.json`）。
6. P2-4 `contract.json` 显式编码 `feedback` 三条阻塞条件并与 6-2 对齐（`6-5-skill-content-backend-feedback-v1.md:33` vs `contraction.md:528`、`control-resolution-plan.md:126`）。
7. P2-5（建议/澄清）按 Task 3.2/3.3 文件名落盘 2 个独立失败 fixture；建议补"保存隐藏思维链"第 3 个 fixture 或在 Dev Notes 说明由 6-2 覆盖（`6-5-skill-content-backend-feedback-v1.md:48-49,302-337`）。
8. P2-6 控制边界标签 `POLICY_LAYER` ↔ `EXECUTION协议` 措辞张力（`story-index.md:65` vs `final-architecture-v1.md:194`），知悉即可。
9. P2-7（建议）`overall_score`/`dimensions[].score` 一位小数约束的 schema 强制或 Dev Notes 说明（`6-5-skill-content-backend-feedback-v1.md:18,145,223,231`）。
10. AC11 禁用字段守恒：output schema 与全部 fixture 不得含 `next_state`/`state_change`/`transition`/`commit_intent`/`event_type`，也不得含 `coverage_status_update` 等考点状态字段（`6-5-skill-content-backend-feedback-v1.md:34` vs `contraction.md:128-136`）。Dev Notes 示例 fixture 当前未含禁用字段（`6-5-skill-content-backend-feedback-v1.md:262-335`），dev 落盘时须保持并回归 `assert_no_forbidden_fields`（6-3 `tests/test_skill_content_coverage_plan.py:116,130,139`）。
11. prompt 措辞核对：Task 1 `prompt_template.md` 落盘前对照 `prd-rewritten-v2.1.md:275-286`（FR-16 评分维度/锚点/免责声明，`:284` 免责声明、`:285` 不得要求按职级锚点作答）、`:287-295`（FR-17 证据化点评，`:293` 关联回答原文）、`:296-304`（FR-18 改进方向/参考回答，`:304` 2 分钟口语化+30 秒压缩）、`:439-441`（NFR-3 禁止隐藏推理）逐条核对；对照 `mvp_execution_design.md:112`（EvaluatorAgent 禁止"岗位外评分、状态更新"）确保红线措辞一致。Dev Notes 内嵌 prompt 草案（`6-5-skill-content-backend-feedback-v1.md:109-181`）已覆盖上述约束，dev 落盘时须保持一致。

## Out of Scope Issues（不在本 Story 范围、不得由 6-5 处理）

1. `3-8-real-model-harness-integration` 的真实模型接入与四 Skill 前置汇总确认（属 `3-8` preflight；6-5 仅满足四前置之一，`3-8` 须待 6-5+6-6 均 done）。
2. `6-3`/`6-4`/`6-6`/`6-7`/`6-8`/`6-9` 各自 Skill 内容定义（sibling Story）。
3. `PHASE-ISSUE-029` runtime/fake harness UI token 文案（归属 follow-up，不回滚 7-x done）。
4. `SkillLoader`/`SkillContractEnforcer`/`errors.py` 实现修改（6-1 所有，`6-5-skill-content-backend-feedback-v1.md:76` 明令不得改 `loader.py`/`enforcement.py`）。
5. `feedback_generated` 事件提交、考点进展刷新（FR-19）、`answer_status` 更新、`lifecycle_state` 转移（属 Runtime/EPIC 1，`6-5-skill-content-backend-feedback-v1.md:57,81,85`；`mvp_execution_design.md:566-574`）。
6. `3-3-evaluator-agent-fake-harness` 真实模型切换时对齐本 Story schema（属 `3-8`/3-3 集成阶段，`6-5-skill-content-backend-feedback-v1.md:92,344`）。
7. `feedback_generated.next_actions` 的实际生成（由 Runtime 基于 `improvement` 派生，非本 Skill 输出，`6-5-skill-content-backend-feedback-v1.md:185`）。

## Required During Dev（写入本 Story 执行计划）

1. **契约映射编码**：Task 2 产出 `output_schema.json`/`contract.json` 时，显式编码 `content.overall_score -> feedback_generated.score`、`content.dimensions[].loss_points -> feedback_generated.loss_points`、`content.dimensions[].rationale+source_refs -> feedback_generated.evidence`、`feedback_generated.next_actions` 由 Runtime 从 `improvement` 派生的映射声明（ground-truth `6-5-skill-content-backend-feedback-v1.md:185` + `contraction.md:566`）；确保 `feedback_id`/`answer_id` 与事件 payload 同名。-> 关闭 P1-1。
2. **version 取值**：`contract.json` 的 `version` 字段设为 `"skill_contract.v1"`；`"v1"` 仅作 `skill_id` 后缀。-> 关闭 P1-2。
3. **红线层级裁定**：Task 3/4 裁定三条 `feedback` 阻塞条件强制层级--建议沿用 6-3 分轨：schema 层靠 `source_refs minItems:1`、`dimensions[].name` enum 强制结构可判定子情形（`check_output_schema`->`retryable_error`），reviewer 语义层用 `contract.blocking_conditions` + fixture `audit_summary` 标注阻塞条件（不依赖 `check_output_schema` 返回 `blocking_error`）；若需 reviewer 层 `blocking_error` 可观察，fixture 须 schema 合法以抵达 reviewer。裁定结果写入 Dev Notes，并使失败 fixture 测试断言与 Story `:337` 标注自洽。-> 关闭 P1-3、P2-4。
4. **注册发现机制**：Task 4 复用 6-3 模式--`contract.json` 置于 `skill_content/backend_feedback_v1/`，测试用临时 `registry_dir` 拷贝 + `SkillLoader(registry_dir).load("backend_feedback_v1")`，返回唯一契约。-> 关闭 P2-2。
5. **完整字段**：`contract.json` 含 12 个 `SKILL_CONTRACT_FIELDS`，以 6-3 `contract.json` 为模板；`allowed_agents=["EvaluatorAgent"]`、`task_type="feedback"`、`output_schema.output_type="feedback"`、`output_schema.content_schema` 与 `output_schema.json` 一致；通过 `validate_skill_contract(loaded)==[]` 与 `SkillContractEnforcer.check_output_schema` 双校验。-> 关闭 P2-3。
6. **阻塞条件编码**：`contract.json` 的 `reviewer_requirement`（`feedback` 条目）与/或 `blocking_conditions` 显式编码"无证据引用/岗位范围外评分/保存隐藏思维链"三条，与 6-2（`contraction.md:528`、`control-resolution-plan.md:126`）对齐；失败 fixture 的 `audit_summary` 标注对应阻塞条件，测试用 `blocking_conditions` 成员断言（参照 6-3 `tests/test_skill_content_coverage_plan.py:132-139`）。-> 关闭 P2-4。
7. **失败 fixture 落盘**：按 Task 3.2/3.3 文件名落盘 `failure_example_no_evidence.json`、`failure_example_out_of_scope_scoring.json` 两个独立 fixture（不以 Dev Notes 合并示例 `:302-337` 为准）；建议补 `failure_example_hidden_chain_of_thought.json` 或在 Dev Notes 说明"保存隐藏思维链"由 6-2 `cases` 覆盖。-> 关闭 P2-5。
8. **prompt 措辞核对**：Task 1 `prompt_template.md` 落盘前对照 `prd-rewritten-v2.1.md:275-304,439-441` 与 `mvp_execution_design.md:112` 逐条核对 FR-16/17/18/NFR-3/EvaluatorAgent 输出边界；保持与 Dev Notes 内嵌 prompt 草案（`6-5-skill-content-backend-feedback-v1.md:109-181`）一致。-> 关闭 In Scope #11。
9. **禁用字段守恒**：`output_schema.json` 与 success/failure fixture 落盘后，回归 `python -B -m superinterviewer.contracts.validate`、6-1 `SkillLoader`/`SkillContractEnforcer.check_output_schema` 对 success/failure fixture 校验（success 通过；failure 触发预期阻塞条件，不因禁用字段误判），并加 `assert_no_forbidden_fields` 覆盖；额外断言不含 `coverage_status_update` 等考点状态字段。-> 关闭 In Scope #10。
10. **台账写回**：done registration 阶段把复审 `PASS`/`Done Eligibility=YES`/`review -> done`、fixture/test 证据、代码提交写入 `PHASE-ISSUE-012` 完成证据列并推进 `RESOLVED`（镜像 6-3 关闭 `PHASE-ISSUE-010`、6-4 关闭 `PHASE-ISSUE-011`）；同时按 `PHASE-ISSUE-001`（PROCESS-GATE-ALL）写明证据标准。-> 关闭 P2-1。
11. **边界守住**：不得修改 `superinterviewer/skills/loader.py`/`enforcement.py`/`errors.py`（6-1 所有）、不得 import `storage/`/`tools/`/`runtime/` 实现模块；`resume_snippet`/`job_snippet`/`answer_text` 示例须为虚构占位文本（`6-5-skill-content-backend-feedback-v1.md:76,82`）。

## Files Read（实际读取文件）

1. `_bmad-output/implementation-artifacts/stories/6-5-skill-content-backend-feedback-v1.md`（目标 Story）
2. `_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md`（台账）
3. `_bmad-output/implementation-artifacts/stories/story-index.md`
4. `_bmad-output/implementation-artifacts/sprint-status.yaml`
5. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md`（`90-274`，含 §3.2 Agent Architecture、§3.6 Skill Placement、FA-INV-01~10）
6. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md`（`80-124`、`560-579`）
7. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md`（`120-179`、`475-584`）
8. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md`（`540-584`，SKILL CONTENT READINESS）
9. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md`（`277-291`，STORY GRANULARITY NOTE）
10. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_contract_binding.md`（Grep 核对：无 `backend_feedback`/`6-5`/`POLICY_LAYER`/`SkillLoader` 专属绑定，为通用契约投影映射，不增 6-5 专属约束）
11. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/control-resolution-plan.md`（`118-137`；非必读清单但 AC10/Dev Notes 直接引用，**本次已独立读取并核验 `:126`**）
12. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/prd-rewritten-v2.1.md`（`272-316`、`432-445`；非必读清单但 AC2/AC3/AC4/AC6 直接引用，**本次已独立读取并核验 FR-16 `:275-286`、FR-17 `:287-295`、FR-18 `:296-304`、NFR-2 `:435-437`、NFR-3 `:439-441`**）
13. `_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md`（前置 Story，核对 Dev Agent Record/File List）
14. `_bmad-output/implementation-artifacts/stories/6-2-reviewer-requirement-fixtures.md`（建议参考 Story，核对 feedback 阻塞条件 fixture）
15. `_bmad-output/implementation-artifacts/audits/preflight/6-4-skill-content-question-generation-v1-preflight-20260708-0102.md`（同构 sibling 预检，对照结论可执行性）
16. `superinterviewer/skills/fixtures/skill_content/coverage_plan_v1/contract.json`（6-3 已落地 `SkillContract` 模板，核对 `version`/12 字段/`allowed_agents`，`:1-20`）
17. `tests/test_skill_content_coverage_plan.py`（6-3 发现机制与 success/failure 测试分轨模式，`:85-143`）
18. Glob 核对：`superinterviewer/skills/**/*`（6-1/6-2/6-3/6-4 产物存在性 + 6-5 目标目录 `backend_feedback_v1/` 尚不存在，符合 ready-for-dev 预期）、`superinterviewer/skills/fixtures/skill_content/**/*`

> 与 6-4 预检一致：本次已独立读取 `control-resolution-plan.md`、`prd-rewritten-v2.1.md`、6-3 `contract.json`/测试并核验所引行号，无"参考未独立核验"残留。

## Evidence（证据汇总，file_path:line_number）

- 目标 Story 状态与边界：`6-5-skill-content-backend-feedback-v1.md:3`（ready-for-dev）、`:13-35`（AC1-12）、`:37-51`（Tasks）、`:50`（Task 4 `version=v1` 风险点）、`:55-57`（POLICY_LAYER）、`:61-66`（契约不变量 FA-INV-04/07 + EvaluatorAgent 输出边界）、`:68-76`（可修改文件 + 不得改 loader.py/enforcement.py）、`:78-86`（不得越过边界）、`:89-93`（依赖前置 + 被 3-3/3-8 依赖）、`:95-97`（fake/stub/real 策略）、`:109-181`（prompt template 草案）、`:185`（content->事件 payload 映射裁定，P1-1 ground-truth）、`:207-255`（output schema 草案，`:221` dimensions name enum、`:241-243` source_refs minItems:1）、`:262-335`（success/failure fixture 草案，`:326` 空 source_refs、`:327` hidden_reasoning）、`:337`（失败 fixture 标注 blocking_error，P1-3 风险点）、`:346-354`（References，均带行号）。
- 前置 6-1 状态与产物：`6-1-skill-loader-and-enforcement.md:7`（done）、`:109`（提交 `8af0e9c`）、`:111-167`（Dev Agent Record/File List）；`sprint-status.yaml:77`；`story-index.md:61`；`phase-issue-ledger.md:78`（复审 PASS/Done Eligibility=YES/review->done）。
- 6-1 磁盘产物（Glob 实测）：`superinterviewer/skills/loader.py`、`enforcement.py`、`errors.py`、`fixtures/registry/fixture_skill_v1.json`、`fixtures/skill_loader/{valid_contract,version_mismatch,missing_required_field,disallowed_agent,output_schema_mismatch}.json`、`tests/test_skill_loader.py`。
- 6-3 已落地先例（Glob + Read 实测）：`superinterviewer/skills/fixtures/skill_content/coverage_plan_v1/{prompt_template.md,output_schema.json,success_example.json,failure_example_missing_source_refs.json,failure_example_out_of_domain.json,contract.json}`；`contract.json:3`（`version="skill_contract.v1"`，P1-2 ground-truth）；`tests/test_skill_content_coverage_plan.py:88-103`（临时 `registry_dir` 发现机制 + `:99` version 断言 + `:102` `SKILL_CONTRACT_FIELDS` + `:103` `validate_skill_contract==[]`）、`:105-116`（success check_output_schema allowed + `assert_no_forbidden_fields`）、`:118-130`（schema 层 `retryable_error`）、`:132-139`（reviewer 层 `blocking_conditions` 成员断言，P1-3 分轨模板）。
- 6-4 已落地先例（Glob 实测）：`superinterviewer/skills/fixtures/skill_content/question_generation_v1/{prompt_template.md,output_schema.json,success_example_initial.json,success_example_follow_up.json,failure_example_story_library_reference.json,failure_example_no_coverage.json,contract.json}`；done registration `phase-issue-ledger.md:129-130`（提交 `8945a02`）。
- 6-2 产物（Glob 实测）：`superinterviewer/skills/reviewer_requirement.py`、`fixtures/reviewer_requirements/feedback.json`、`fixtures/reviewer_requirements/cases/feedback_block_no_evidence.json`。
- 契约不变量：`contraction.md:120-126`（AgentDraft 字段）、`:128-136`（AgentDraft 禁用字段 next_state/state_change/transition/commit_intent/event_type）、`:487-500`（SkillContract 12 字段）、`:519-521`（schema 缺字段/mismatch）、`:528`（`feedback` 阻塞条件：无证据引用/岗位范围外评分/保存隐藏思维链）、`:550`（source_ref policy，feedback 必须引用问题和回答）、`:566`（`feedback_generated` payload：feedback_id/answer_id/score/evidence/loss_points/next_actions/draft_id/review_id）。
- 架构与边界：`final-architecture-v1.md:49`（skills 边界）、`:111`（EvaluatorAgent 输出边界）、`:176-198`（§3.6 Skill Placement，`:194` backend_feedback_v1->EvaluatorAgent EXECUTION协议）、`:251-260`（FA-INV-01~10）；`mvp_execution_design.md:82-118`（Agent Interface，`:112` EvaluatorAgent 禁止"岗位外评分、状态更新"、`:118` AgentDraft 禁用字段）、`:566-574`（提交回答子流程，`:572` Runtime 提交 feedback_generated）；`epics_v2-1.md:546-576`（SKILL CONTENT READINESS，`:565` 切真实模型前须完成 4 Skill、`:569` backend_feedback_v1）；`execution_graph.md:279-291`（STORY GRANULARITY NOTE）。
- AC 直接引用文件（本次已独立核验）：`control-resolution-plan.md:121-131`（5.4 Reviewer Requirement 表）、`:126`（`feedback` 阻塞条件）；`prd-rewritten-v2.1.md:275-286`（FR-16，`:280` 五维权重、`:281` 1-5 分制/一位小数、`:282` 维度含分数/权重/理由/得分点/失分点/改进建议、`:283` 锚点、`:284` 免责声明、`:285` 不得要求按职级锚点作答）、`:287-295`（FR-17，`:292` 至少 1 好 1 改、`:293` 关联回答原文/说明缺失、`:294` 不得编造）、`:296-304`（FR-18，`:301` 与当前问题相关、`:302` 覆盖结构/内容/证据、`:303` 不伪装唯一标准答案、`:304` 2 分钟口语化+30 秒压缩）、`:435-437`（NFR-2 模型调用最小化）、`:439-441`（NFR-3 禁止保存隐藏推理）。
- 台账：`phase-issue-ledger.md:26`（PHASE-ISSUE-001 PROCESS-GATE-ALL）、`:35`（PHASE-ISSUE-010 归属 6-3 已 RESOLVED）、`:36`（PHASE-ISSUE-011 归属 6-4 已 RESOLVED）、`:37`（PHASE-ISSUE-012 归属 6-5 OPEN）、`:38`（PHASE-ISSUE-013 归属 6-6 OPEN）、`:54`（PHASE-ISSUE-029）、`:127-130`（6-3/6-4 done registration 关闭 PHASE-ISSUE-010/011）。
- 状态投影：`sprint-status.yaml:63`（3-8 blocked）、`:77`（6-1 done）、`:78`（6-2 done）、`:79`（6-3 done）、`:80`（6-4 done）、`:81`（6-5 ready-for-dev）；`story-index.md:56`（3-8 blocked）、`:61`（6-1 done）、`:65`（6-5 控制边界 POLICY_LAYER、依赖前置 6-1、硬阻塞 3-8）。

## Execution Advice（是否允许进入 bmad-dev-story）

- **允许进入 `bmad-dev-story`，但为 CONDITIONAL_GO**：须在 dev-story 执行计划中先行落实 §Required During Dev 第 1~7、9 条（关闭 P1-1、P1-2、P1-3、P2-2、P2-3、P2-4、P2-5 与禁用字段守恒），再开始落盘产出物；第 8、10、11 条随 dev/review/done 持续执行。
- 前置 6-1 已 done 且产物齐备，`SkillLoader`/`SkillContractEnforcer`/`SKILL_CONTRACT_FIELDS`/`validate_skill_contract` 机制可用；6-3/6-4 已落地同构 `contract.json`/测试作为可直接复用模板，无 `BLOCKED_PREDECESSOR_STATUS` / `BLOCKED_PREDECESSOR_ARTIFACTS`。
- 控制边界与 FA-INV-01~10 一致；无 P0；无当前 Story 台账 P1 命中；当前 Story 台账 P2（`PHASE-ISSUE-012`）阻断规则只阻塞 `3-8`/`6-5 done`，不阻塞开工。
- 禁止事项：本预检为只读审计，除本报告外未修改任何文件；dev 阶段不得改 6-1 的 `loader.py`/`enforcement.py`/`errors.py`，不得 import `storage/`/`tools/`/`runtime/` 实现，不得使用真实简历/岗位/回答数据，不得输出考点状态更新字段或 `feedback_generated` 事件本身。
- 因 Verdict 非 GO，**不得在未处理 P1-1/P1-2/P1-3 前直接推进实现**；三项裁定/编码完毕并在执行计划登记后，可进入 `bmad-dev-story`。
