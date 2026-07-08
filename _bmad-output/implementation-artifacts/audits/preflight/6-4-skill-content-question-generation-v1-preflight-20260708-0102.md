# Story 6-4 开工预检（Preflight）— question_generation_v1 Skill 内容定义

- 预检对象：`6-4-skill-content-question-generation-v1`
- 预检模式：单 Story 只读开工预检（除本报告外不修改任何文件）
- 预检时间：2026-07-08 01:02（Asia/Shanghai）
- 预检依据：用户硬性预检规则 + `bmad-check-implementation-readiness` skill 角色（Product Manager，需求可追溯性与计划缺口识别）
- 对照基线：`6-3-skill-content-coverage-plan-v1-preflight-20260707-2307.md`（同构 sibling Skill 预检，已由 6-3 实现闭环验证其结论可执行）

## Verdict

**Verdict：CONDITIONAL_GO**

- Story：`6-4-skill-content-question-generation-v1`（非 `3-8`，3-8 专项四 Skill 硬确认规则不适用，见 §Preconditions Checked 末尾）
- 预检结论：可进入 `bmad-dev-story`，但必须先把下列 P1 裁定项与 P2 执行计划项写入本 Story 执行计划；不得在未处理 P1 裁定项前直接进入实现。

## Blocking Items（按 P0/P1/P2 分级）

### P0（阻断开工）
- 无。

### P1（需在开工前/开工中澄清，影响实现判断，但有权威 ground-truth 与 6-3 已落地先例可裁定，故不升级为 NO_GO）

- **P1-1（台账外·Story 内部不一致）output payload schema 字段名 `question_text` 与 `question_created` 事件 payload 字段 `question` 不一致**
  - 现象：AC4（`6-4-skill-content-question-generation-v1.md:23-26`）要求 output schema 字段"能映射到"`question_created` 事件 payload `question_id`、`coverage_id`、`question`、`rationale`（`contraction.md:564`）与 `CliViewModel.current_question` 结构 `question_id`、`question_text`、`coverage_id`、`coverage_name`、`rationale`、`source_refs`（`contraction.md:319`）。但 Story 给出的示例 schema（`6-4-skill-content-question-generation-v1.md:152-165,176`）使用 `question_text`，而 `question_created` payload 用 `question`（`contraction.md:564`）——两者命名不同。
  - 与 6-3 的差异：6-3 的 `coverage_plan_generated` payload（`contraction.md:563`）与 `SessionState.coverage[]`（`contraction.md:86`）字段名一致，故 6-3 可一次性对齐；6-4 的事件 payload（`question`）与 CLI（`question_text`）命名分叉，单字段名无法同时匹配两份契约，必有一处为 Runtime 映射。
  - 影响：dev 若不显式裁定，后续 EPIC 1 提交管线（`StateCommitAdapter` 把 `AgentDraft.content`→`question_created` payload）与 EPIC 7 CLI 渲染（`current_question`）会出现 `question_text↔question` 字段映射缺口。
  - 不阻塞理由：`AgentDraft.content` 是中间表示，提交层映射属 Runtime（1-4 `commit_domain_event`/`StateCommitAdapter`）职责，非 6-4 范围；权威 ground-truth 为 `contraction.md:319`（CLI `question_text`）与 `:564`（事件 `question`）。Story 示例已隐式选 `question_text`（与 CLI 一致）。
  - 必须动作：dev 在 Task 2 阶段显式裁定 `content` 字段命名（建议沿用示例 `question_text`，与 `CliViewModel.current_question` 直接对齐），并在 `output_schema.json`/`contract.json` Dev Notes 显式声明 `content.question_text → question_created.question` 的 Runtime 提交层映射，确保 `3-8` 真实模型接入与提交管线无歧义。

- **P1-2（台账外·字段取值）`SkillContract.version` 取值与 6-1 `SkillLoader` 期望不一致**
  - 现象：Task 4（`6-4-skill-content-question-generation-v1.md:46`）描述"组装为完整 `SkillContract` 实例（`skill_id=question_generation_v1`, `version=v1`）"。但 6-1 `SkillLoader` 的 `expected_version` 为 `"skill_contract.v1"`，版本不符会抛 `SkillVersionMismatchError`（6-1 `loader.py` 期望值，见 6-3 先例 `6-3-skill-content-coverage-plan-v1-preflight-20260707-2307.md` P1-2）。
  - 6-3 已落地先例（权威）：`superinterviewer/skills/fixtures/skill_content/coverage_plan_v1/contract.json:3` 实取 `"version": "skill_contract.v1"`；`tests/test_skill_content_coverage_plan.py:99` 断言 `loaded["version"] == "skill_contract.v1"`。
  - 影响：dev 若按字面把 `version` 写成 `"v1"`，`contract.json` 将无法被 6-1 `SkillLoader.load()` 加载，直接违反 Task 4"确保能被 6-1 的 `SkillLoader` 正确加载和校验"。
  - 不阻塞理由：6-1 `SkillLoader` 与 6-3 已落地 `contract.json` 是权威 ground-truth，Task 4 成功标准（可加载）会强制 dev 发现正确取值。
  - 必须动作：dev 必须将 `SkillContract.version` 设为 `"skill_contract.v1"`（schema 版本），`"v1"` 仅作为 `skill_id` 后缀语义；不得混用。

- **P1-3（台账外·测试层级张力）失败样例 `failure_example_story_library_reference.json` 的"主动引用故事库"红线在 schema 层与 reviewer 层的强制层级未自洽**
  - 现象：AC6（`6-4-skill-content-question-generation-v1.md:28`）与失败样例 1（`6-4-skill-content-question-generation-v1.md:274-303`）要求该 fixture 触发 6-2 `question` 阻塞条件"主动引用故事库"（`control-resolution-plan.md:125`），并标注"Reviewer 应判定为 `blocking_error`"（`6-4-skill-content-question-generation-v1.md:303`）。但 6-4 的 output schema 把 `source_type` 枚举限定为 `["resume","job","answer"]`（`6-4-skill-content-question-generation-v1.md:200,210`），刻意排除 `story_card`；该 fixture 的 `content.source_refs[].source_type="story_card"`（`6-4-skill-content-question-generation-v1.md:290-292`）会先在 6-1 `SkillContractEnforcer.check_output_schema` 层触发 enum 违反 → `retryable_error`（`output_schema_mismatch`），而非到达 6-2 Reviewer 层的 `blocking_error`。
  - 影响：若 6-4 测试沿用 6-3 模式用 `check_output_schema` 校验该 fixture，得到的是 `retryable_error`（schema 层），与 Story 标注的 `blocking_error`（reviewer 层）不一致；dev 须裁定"主动引用故事库"红线由哪一层强制，并使 schema 枚举、fixture、测试断言三者自洽。
  - 不阻塞理由：6-3 已有可复用先例——6-3 把 schema 层失败（`failure_example_missing_source_refs`）用 `check_output_schema` 测 `retryable_error`（`tests/test_skill_content_coverage_plan.py:118-130`），把 reviewer 语义层失败（`failure_example_out_of_domain`）用 `audit_summary` + `contract.blocking_conditions` 成员断言（`tests/test_skill_content_coverage_plan.py:132-138`），两层分开。6-4 可照此分轨。
  - 必须动作：dev 在 Task 3/4 裁定并落地——建议沿用 6-3 分轨：schema 层靠枚举排除 `story_card` 强制红线（`check_output_schema` → `retryable_error`），reviewer 语义层靠 `contract.blocking_conditions` + fixture `audit_summary` 标注"主动引用故事库"阻塞条件（不依赖 `check_output_schema` 返回 `blocking_error`）；若确需 reviewer 层 `blocking_error` 可观察，则该 fixture 须 schema 合法（如改用合法 `source_type` 但 `rationale`/`question_text` 语义上引用故事库）以抵达 reviewer。裁定结果写入 Dev Notes。

### P2（写入执行计划，不阻断开工）
- **P2-1（台账命中）`PHASE-ISSUE-011` 归属本 Story，状态 `OPEN`**
  - 证据：`phase-issue-ledger.md:36`（归属 `6-4-skill-content-question-generation-v1`；触发时机含 `6-4` preflight/dev/review/done registration；阻断规则"`6-4` 未 done 时，`3-8-real-model-harness-integration` 继续保持 blocked"）。
  - 必须动作：本 Story 的交付物即为该 Issue 的关闭证据；done registration 阶段必须把 review/fixture/test/产品验收证据写回台账 `PHASE-ISSUE-011` 完成证据列，并把状态推进为 `RESOLVED`（镜像 6-3 关闭 `PHASE-ISSUE-010`，`phase-issue-ledger.md:127-128`）。该 Issue 阻断规则只阻塞 `3-8` 解除与 `6-4` done，不阻塞 `6-4` 开工。

- **P2-2（台账外）`contract.json` 被 6-1 `SkillLoader` 发现的机制——直接复用 6-3 已落地先例**
  - 证据：6-3 把 `contract.json` 放在 `superinterviewer/skills/fixtures/skill_content/coverage_plan_v1/contract.json`（不在 `registry/`），测试用临时 `registry_dir` 拷贝后 `SkillLoader(registry_dir).load("coverage_plan_v1")`（`tests/test_skill_content_coverage_plan.py:88-103`，`:93` 拷贝、`:96` 加载）。
  - 必须动作：6-4 把 `contract.json` 放在 `superinterviewer/skills/fixtures/skill_content/question_generation_v1/contract.json`（`6-4-skill-content-question-generation-v1.md:73`），测试照 6-3 模式用临时 `registry_dir` 拷贝 + `SkillLoader(registry_dir).load("question_generation_v1")`，确保返回唯一契约（无 `SkillNotFoundError`/重复/版本不符）。不得改 6-1 `loader.py` 默认 `registry_dir`。

- **P2-3（台账外）`contract.json` 必须含 6-1 校验的全部 12 个 `SKILL_CONTRACT_FIELDS`**
  - 证据：6-1 `loader.py` 用 `SKILL_CONTRACT_FIELDS` 做缺字段校验；`contraction.md:487-500` 列出 12 字段；6-3 `contract.json` 已落地完整 12 字段模板（`superinterviewer/skills/fixtures/skill_content/coverage_plan_v1/contract.json:1-196`），6-3 测试断言 `set(loaded) == SKILL_CONTRACT_FIELDS`（`tests/test_skill_content_coverage_plan.py:102`）与 `validate_skill_contract(loaded) == []`（`:103`）。
  - 必须动作：Task 4 的"完整 `SkillContract` 实例"必须含 `skill_id`、`version`、`task_type`、`input_schema`、`output_schema`、`prompt_template`、`allowed_agents`、`tool_policy`、`privacy_policy`、`reviewer_requirement`、`source_ref_policy`、`blocking_conditions` 全部字段（Story Task 4 仅枚举 `skill_id`/`version`/`allowed_agents`，dev 须以 6-3 `contract.json` 为模板补齐其余字段）；`allowed_agents=["WriterAgent"]`、`task_type="question"`、`output_schema.output_type="question"`、`output_schema.content_schema` 与本 Story `output_schema.json` 一致；通过 `validate_skill_contract` 与 `SkillContractEnforcer.check_output_schema` 双校验。

- **P2-4（台账外）`contract.json` 须显式编码 `question` 三条阻塞条件，与 6-2 对齐**
  - 证据：6-2 `question` 阻塞条件为"无考点归属、无出题理由、主动引用故事库"（`contraction.md:527`、`control-resolution-plan.md:125`）；6-2 已落地 `reviewer_requirement.py` 与 `fixtures/reviewer_requirements/question.json`、`cases/question_block_no_coverage.json`（Glob 实测存在）。
  - 必须动作：6-4 `contract.json` 的 `reviewer_requirement`（`question` 条目）与/或 `blocking_conditions` 须显式编码这三条阻塞条件（如 `missing_coverage`/`missing_rationale`/`story_library_reference` 等可机器判定标识），使两个失败 fixture 的 `audit_summary` 标注能与 `contract.blocking_conditions` 成员断言对应（参照 6-3 `failure_example_out_of_domain` 测法 `tests/test_skill_content_coverage_plan.py:132-138`）。

- **P2-5（台账外·AC 覆盖度建议）AC6 仅提供 2 个失败 fixture，覆盖 3 条阻塞条件中的 2 条**
  - 现象：Task 3（`6-4-skill-content-question-generation-v1.md:41-45`）提供 `failure_example_story_library_reference.json`（主动引用故事库）与 `failure_example_no_coverage.json`（无考点归属），未提供"无出题理由"（缺 `rationale`）的失败 fixture。
  - 不阻塞理由：AC6（`6-4-skill-content-question-generation-v1.md:28`）要求"至少 1 个失败 fixture，触发阻塞条件之一"，2 个已满足。
  - 必须动作（建议非强制）：为与 6-2 `question` 三条阻塞条件一一对应、提升 reviewer fixture 覆盖度，建议补第 3 个 `failure_example_no_rationale.json`（`rationale` 为空/缺失）；若不补，须在 Dev Notes 说明"无出题理由"由 6-2 `cases` 覆盖、6-4 不重复。

- **P2-6（台账外·控制边界标签 nuance）`POLICY_LAYER` 与 §3.6 `EXECUTION协议` 的措辞张力**
  - 现象：Story 与 `story-index.md:64` 把 6-4 控制边界标为 `POLICY_LAYER（内容定义）`；`final-architecture-v1.md:193` 把 `question_generation_v1` 归为"EXECUTION（执行）协议"。
  - 不阻塞理由：二者可调和——EPIC 6/Skill System 整体属 `POLICY_LAYER`（`final-architecture-v1.md:37,49`、`epics_v2-1.md:175`），§3.6 的"EXECUTION协议"指该 Skill 协议化的是一个执行类 Agent（WriterAgent），而非控制边界冲突；与 FA-INV-01~10 不冲突（见 §控制边界核对）。
  - 必须动作：dev/reviewer 知悉该措辞差异即可，无需改架构文档；Story 的"只声明 prompt+schema、不执行/不写状态/不提交事件"边界与 FA-INV-07/08 一致。

## Preconditions Checked（前置 Story 状态与产物证据）

### 硬前置：`6-1-skill-loader-and-enforcement`（唯一硬依赖，`6-4-skill-content-question-generation-v1.md:85`、`story-index.md:64`）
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
- 结论：**`BLOCKED_PREDECESSOR_STATUS` 不触发；`BLOCKED_PREDECESSOR_ARTIFACTS` 不触发。** 6-1 已 done 且产物齐备，6-4 的 `SkillLoader` 加载/`SkillContractEnforcer` 校验机制可用。

### 传递前置：`0-6-skill-contract-schema`（6-1 的硬前置，6-4 间接依赖其 `SkillContract` 结构）
- 状态：`done`（`sprint-status.yaml:35`、`story-index.md:37`）。
- 6-4 `contract.json` 须符合 0-6 `SkillContract` schema 与 `SKILL_CONTRACT_FIELDS`（`contraction.md:487-500`）；6-3 `contract.json` 已验证可通过 `validate_skill_contract`（`tests/test_skill_content_coverage_plan.py:103`），6-4 沿用同结构。

### 非前置但相关：`6-2-reviewer-requirement-fixtures`（6-4 失败 fixture 的阻塞条件语义来源）
- 6-4 不硬依赖 6-2（`story-index.md:64` 仅列 6-1 为前置）；6-2 已 `done`（`sprint-status.yaml:78`）。
- 产物实测存在（Glob）：`superinterviewer/skills/reviewer_requirement.py`、`fixtures/reviewer_requirements/question.json`、`fixtures/reviewer_requirements/cases/question_block_no_coverage.json`。6-4 AC6 失败 fixture 须与 6-2 `question` 阻塞条件（`contraction.md:527`、`control-resolution-plan.md:125`）对齐，见 P2-4。

### 同构先例：`6-3-skill-content-coverage-plan-v1`（非前置，但为 6-4 唯一已落地 Skill 内容模板）
- 状态：`done`（`sprint-status.yaml:79`、`story-index.md:63`；done registration `phase-issue-ledger.md:127-128`，复审 `Verdict: PASS`/`Done Eligibility: YES`/`review -> done`，提交 `f766a1e`）。
- 产物实测存在（Glob + Read）：`superinterviewer/skills/fixtures/skill_content/coverage_plan_v1/{prompt_template.md,output_schema.json,success_example.json,failure_example_missing_source_refs.json,failure_example_out_of_domain.json,contract.json}` 全部在位。
- 价值：6-3 已验证 6-4 需复用的全部机制——`version="skill_contract.v1"`（`contract.json:3`）、12 字段完整 `SkillContract`（`contract.json:1-196`）、临时 `registry_dir` 发现机制（`tests/test_skill_content_coverage_plan.py:88-103`）、success/failure fixture 测试分轨（`:105-138`）。6-4 直接以 6-3 为模板即可关闭 P1-2/P2-2/P2-3。

### 3-8 专项四 Skill 硬确认规则：不适用
- 目标 Story 是 `6-4`，**非** `3-8-real-model-harness-integration`，故"必须额外确认 6-3/6-4/6-5/6-6 全部 done 且 `prompt_template.md`/`output_schema.json`/fixture/`contract.json` 实际存在"的规则不触发。
- 旁注（不构成 6-4 开工条件）：`3-8` 仍 `blocked`（`sprint-status.yaml:63`、`story-index.md:56`），因 6-4/6-5/6-6 均未 done；`PHASE-ISSUE-011`/`012`/`013`（`phase-issue-ledger.md:36-38`）均 `OPEN`。本 Story 完成仅满足四前置之一（`question_generation_v1`，`epics_v2-1.md:568`）。

## 控制边界核对（vs `final-architecture-v1.md` FA-INV-01~10）

6-4 控制边界 = **POLICY_LAYER（内容定义）**，只声明 prompt template + output payload schema + fixture + `SkillContract` 实例，不执行模型调用、不写状态、不提交事件（`6-4-skill-content-question-generation-v1.md:51-53,76-81`）。逐项核对：

| 不变量 | 6-4 一致性 | 证据 |
| --- | --- | --- |
| FA-INV-01 Runtime 唯一 CONTROL_PLANE | 一致（6-4 不触控制面） | `final-architecture-v1.md:251`；6-4 不含控制面行为 |
| FA-INV-02 Runtime 唯一 STATE OWNER | 一致（6-4 不写 state，不决定 `current_question_id`） | `final-architecture-v1.md:252`；`6-4-skill-content-question-generation-v1.md:81` |
| FA-INV-03 Runtime 唯一 FLOW OWNER | 一致（prompt 明令禁止 next_state/流程跳转/事件提交） | `final-architecture-v1.md:253`；`6-4-skill-content-question-generation-v1.md:109-114` |
| FA-INV-04 Agent Layer 只 EXECUTION | 一致（6-4 是 Skill 内容，约束 WriterAgent 只输出问题/追问/参考回答草稿） | `final-architecture-v1.md:254`；`6-4-skill-content-question-generation-v1.md:53,80` |
| FA-INV-05 Tool Router 只 TOOL ACCESS | 一致（6-4 不涉及工具） | `final-architecture-v1.md:255`；`6-4-skill-content-question-generation-v1.md:79` |
| FA-INV-06 Memory Layer 只 MEMORY | 一致（6-4 不触记忆） | `final-architecture-v1.md:256` |
| FA-INV-07 Policy 由 Runtime 强制，ReviewerAgent 只返回结果 | 一致（6-4 只声明策略内容，不强制） | `final-architecture-v1.md:257`；`6-4-skill-content-question-generation-v1.md:51-53` |
| FA-INV-08 框架输出须先降级为 AgentDraft/ToolResult/ReviewResult | 一致（output_schema 映射 `AgentDraft.content`，`output_type=question`） | `final-architecture-v1.md:258`；`6-4-skill-content-question-generation-v1.md:170` |
| FA-INV-09 events.jsonl 为事实源 | 一致（6-4 不写事件，不生成 `question_created`） | `final-architecture-v1.md:259`；`6-4-skill-content-question-generation-v1.md:81` |
| FA-INV-10 blocking_issue=fact_conflict 正交标记 | 一致（6-4 不触 blocking_issue） | `final-architecture-v1.md:260` |

结论：6-4 控制边界与 FA-INV-01~10 一致；`skills/` 模块边界（`final-architecture-v1.md:49`：提供 task IO schema/prompt/权限/验收规则，不保存用户事实、不替代 Agent/Tool）与 Story"可修改文件位置"（`6-4-skill-content-question-generation-v1.md:65-74`，明确不得改 6-1 的 `loader.py`/`enforcement.py`）吻合；`execution_graph.md:158`"Skill 不能执行或保存用户事实"与 Story 边界一致。唯一措辞张力见 P2-6，不构成不变量违反。

## Ledger Findings（台账命中与影响开工判定）

| Issue ID | 归属 | 状态 | 触发时机 | 阻断规则 | 对 6-4 开工影响 |
| --- | --- | --- | --- | --- | --- |
| `PHASE-ISSUE-011` | `6-4-skill-content-question-generation-v1` | `OPEN` | 6-4 preflight/dev/review/done registration | `6-4` 未 done 时 `3-8` 继续保持 blocked | **P2，不阻断开工**；交付物即关闭证据，done registration 写回台账 |
| `PHASE-ISSUE-001` | `PROCESS-GATE-ALL` | `OPEN` | 每个 Story 的 done registration | done-registration 须写明证据标准 | **不阻断 preflight/dev**（触发时机为 done registration）；6-4 done 时按复审 `PASS`/`Done Eligibility=YES`/`review -> done` 标准登记 |
| `PHASE-ISSUE-010` | `6-3` | `RESOLVED` | （6-3 已 done） | （已关闭） | **不归属 6-4，不影响**（sibling，已由 6-3 关闭，`phase-issue-ledger.md:127-128`） |
| `PHASE-ISSUE-012`/`013` | `6-5`/`6-6` | `OPEN` | 各自 preflight~done | 各未 done 时 `3-8` 继续 blocked | **不归属 6-4，不影响 6-4 开工**（sibling Skill） |
| `PHASE-ISSUE-029` | `runtime/fake-harness-ui-polish-follow-up` | `OPEN` | follow-up preflight~review | 不回滚 7-1/7-2/7-3 done | **不归属 6-4，不影响 6-4 开工**（UI 文案 follow-up） |

台账命中规则应用：
- 无 P0 命中 → 不触发 NO_GO(P0)。
- 当前 Story 台账命中仅 `PHASE-ISSUE-011`（P2，源自 `phase1-audit.md` §4 P2 #5），其阻断规则明确只阻塞 `3-8`/`6-4 done`，不阻塞开工 → 按规则为 CONDITIONAL_GO，写入执行计划（P2-1）。
- 无当前 Story 的台账 P1 命中；P1-1/P1-2/P1-3 为预检发现的 Story 内部问题（台账外），有权威 ground-truth（`contraction.md`、6-1 `loader.py`、6-3 已落地 `contract.json`/测试）可裁定，不升级 NO_GO。
- 无 ProductDecision 命中。

## In Scope Issues（本 Story 范围内、须在本 Story 处理）

1. P1-1 output payload schema 字段名 `question_text` 与 `question_created` payload `question` 的命名/映射裁定（`6-4-skill-content-question-generation-v1.md:23-26,152-165,176` vs `contraction.md:319,564`）。
2. P1-2 `SkillContract.version` 取值须为 `"skill_contract.v1"`（`6-4-skill-content-question-generation-v1.md:46` vs 6-3 `contract.json:3`、`tests/test_skill_content_coverage_plan.py:99`）。
3. P1-3 失败 fixture `failure_example_story_library_reference.json` 的"主动引用故事库"红线 schema 层（`retryable_error`）vs reviewer 层（`blocking_error`）强制层级裁定（`6-4-skill-content-question-generation-v1.md:200,210,274-303` vs `control-resolution-plan.md:125`、6-3 `tests/test_skill_content_coverage_plan.py:118-138`）。
4. P2-2 `contract.json` 发现机制——复用 6-3 临时 `registry_dir` 模式（`6-4-skill-content-question-generation-v1.md:73` vs `tests/test_skill_content_coverage_plan.py:88-103`）。
5. P2-3 `contract.json` 含全部 12 个 `SKILL_CONTRACT_FIELDS`（`6-4-skill-content-question-generation-v1.md:46` vs `contraction.md:487-500`、6-3 `contract.json:1-196`）。
6. P2-4 `contract.json` 显式编码 `question` 三条阻塞条件并与 6-2 对齐（`6-4-skill-content-question-generation-v1.md:28` vs `contraction.md:527`、`control-resolution-plan.md:125`）。
7. P2-5（建议）补"无出题理由"失败 fixture 或在 Dev Notes 说明由 6-2 覆盖（`6-4-skill-content-question-generation-v1.md:41-45,28`）。
8. P2-6 控制边界标签 `POLICY_LAYER` ↔ `EXECUTION协议` 措辞张力（`story-index.md:64` vs `final-architecture-v1.md:193`），知悉即可。
9. AC7 禁用字段守恒：output schema 与全部 fixture 不得含 `next_state`/`state_change`/`transition`/`commit_intent`/`event_type`（`6-4-skill-content-question-generation-v1.md:29` vs `contraction.md:128-136`）。示例 fixture 当前未含禁用字段，dev 落盘时须保持并回归 `assert_no_forbidden_fields`（6-3 `tests/test_skill_content_coverage_plan.py:38-50,116,130,139`）。

## Out of Scope Issues（不在本 Story 范围、不得由 6-4 处理）

1. `3-8-real-model-harness-integration` 的真实模型接入与四 Skill 前置汇总确认（属 `3-8` preflight；6-4 仅满足四前置之一）。
2. `6-3`/`6-5`/`6-6`/`6-7`/`6-8`/`6-9` 各自 Skill 内容定义（sibling Story）。
3. `PHASE-ISSUE-029` runtime/fake harness UI token 文案（归属 follow-up，不回滚 7-x done）。
4. `SkillLoader`/`SkillContractEnforcer`/`errors.py` 实现修改（6-1 所有，`6-4-skill-content-question-generation-v1.md:74` 明令不得改 `loader.py`/`enforcement.py`）。
5. `question_created` 事件提交、`current_question_id` 更新、`question_order` 追加、`lifecycle_state` 转移（属 Runtime/EPIC 1，`6-4-skill-content-question-generation-v1.md:81`）。
6. `3-2-writer-agent-fake-harness` 真实模型切换时对齐本 Story schema（属 `3-8`/3-2 集成阶段，`6-4-skill-content-question-generation-v1.md:87,341`）。

## Required During Dev（写入本 Story 执行计划）

1. **字段命名/映射裁定**：Task 2 产出 `output_schema.json` 时，显式裁定 `content` 字段命名（建议沿用示例 `question_text`，与 `CliViewModel.current_question` `contraction.md:319` 直接对齐），并在 `output_schema.json`/`contract.json` Dev Notes 显式声明 `content.question_text → question_created.question`（`contraction.md:564`）的 Runtime 提交层映射；确保 `coverage_id`/`rationale` 与事件 payload、CLI 字段名一致。→ 关闭 P1-1。
2. **version 取值**：`contract.json` 的 `version` 字段设为 `"skill_contract.v1"`；`"v1"` 仅作 `skill_id` 后缀。→ 关闭 P1-2。
3. **红线层级裁定**：Task 3/4 裁定"主动引用故事库"红线强制层级——建议沿用 6-3 分轨：schema 层枚举排除 `story_card`（`check_output_schema`→`retryable_error`），reviewer 语义层用 `contract.blocking_conditions` + fixture `audit_summary` 标注阻塞条件（不依赖 `check_output_schema` 返回 `blocking_error`）；裁定结果写入 Dev Notes，并使 `failure_example_story_library_reference.json` 测试断言与 Story `:303` 标注自洽。→ 关闭 P1-3、P2-4。
4. **注册发现机制**：Task 4 复用 6-3 模式——`contract.json` 置于 `skill_content/question_generation_v1/`，测试用临时 `registry_dir` 拷贝 + `SkillLoader(registry_dir).load("question_generation_v1")`，返回唯一契约。→ 关闭 P2-2。
5. **完整字段**：`contract.json` 含 12 个 `SKILL_CONTRACT_FIELDS`，以 6-3 `contract.json` 为模板；`allowed_agents=["WriterAgent"]`、`task_type="question"`、`output_schema.output_type="question"`、`output_schema.content_schema` 与 `output_schema.json` 一致；通过 `validate_skill_contract(loaded)==[]` 与 `SkillContractEnforcer.check_output_schema` 双校验。→ 关闭 P2-3。
6. **阻塞条件编码**：`contract.json` 的 `reviewer_requirement`（`question` 条目）与/或 `blocking_conditions` 显式编码"无考点归属/无出题理由/主动引用故事库"三条，与 6-2（`contraction.md:527`、`control-resolution-plan.md:125`）对齐；两个失败 fixture 的 `audit_summary` 标注对应阻塞条件，测试用 `blocking_conditions` 成员断言（参照 6-3 `tests/test_skill_content_coverage_plan.py:132-138`）。→ 关闭 P2-4。
7. **prompt 措辞核对**：Task 1 `prompt_template.md` 落盘前对照 `prd-rewritten-v2.1.md:158-166`（FR-5，`:166` 不得主动引用故事库）、`:170-177`（FR-6，单题输出）、`:215-222`（FR-10，`:220` 追问引用当前回答）逐条核对；对照 `mvp_execution_design.md:111`（WriterAgent 禁止"故事库主动引用"）确保红线措辞一致；对照 `control-resolution-plan.md:125` 确保三条阻塞条件在 prompt 中可被模型遵守。
8. **禁用字段守恒**：`output_schema.json` 与 success/failure fixture 落盘后，回归 `python -B -m superinterviewer.contracts.validate`、6-1 `SkillLoader`/`SkillContractEnforcer.check_output_schema` 对 success/failure fixture 校验（success 通过；failure 触发预期阻塞条件，不因禁用字段误判），并加 `assert_no_forbidden_fields` 覆盖。→ 关闭 In Scope #9。
9. **台账写回**：done registration 阶段把复审 `PASS`/`Done Eligibility=YES`/`review -> done`、fixture/test 证据、代码提交写入 `PHASE-ISSUE-011` 完成证据列并推进 `RESOLVED`（镜像 6-3 关闭 `PHASE-ISSUE-010`）；同时按 `PHASE-ISSUE-001`（PROCESS-GATE-ALL）写明证据标准。→ 关闭 P2-1。
10. **边界守住**：不得修改 `superinterviewer/skills/loader.py`/`enforcement.py`/`errors.py`（6-1 所有）、不得 import `storage/`/`tools/`/`runtime/` 实现模块；`resume_snippet`/`job_snippet`/`current_answer` 示例须为虚构占位文本（`6-4-skill-content-question-generation-v1.md:74,78`）。

## Files Read（实际读取文件）

1. `_bmad-output/implementation-artifacts/stories/6-4-skill-content-question-generation-v1.md`（目标 Story）
2. `_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md`（台账）
3. `_bmad-output/implementation-artifacts/stories/story-index.md`
4. `_bmad-output/implementation-artifacts/sprint-status.yaml`
5. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md`
6. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md`（`80-124`、`553-572`）
7. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md`
8. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md`（`540-584`）
9. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md`
10. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_contract_binding.md`
11. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/control-resolution-plan.md`（`115-139`；非必读清单但 AC6/Dev Notes 直接引用，**本次已独立读取并核验 `:125`**）
12. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/prd-rewritten-v2.1.md`（`155-229`；非必读清单但 AC2/AC3 直接引用，**本次已独立读取并核验 FR-5 `:158-166`、FR-6 `:170-177`、FR-10 `:215-222`**）
13. `_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md`（前置 Story，核对 Dev Agent Record/File List）
14. `_bmad-output/implementation-artifacts/audits/preflight/6-3-skill-content-coverage-plan-v1-preflight-20260707-2307.md`（同构 sibling 预检，对照结论可执行性）
15. `superinterviewer/skills/fixtures/skill_content/coverage_plan_v1/contract.json`（6-3 已落地 `SkillContract` 模板，核对 `version`/12 字段/`allowed_agents`）
16. `superinterviewer/skills/fixtures/skill_content/coverage_plan_v1/output_schema.json`（6-3 output_schema 模板）
17. `tests/test_skill_content_coverage_plan.py`（6-3 发现机制与 success/failure 测试分轨模式）
18. Glob 核对：`superinterviewer/skills/**/*`（6-1/6-2/6-3 产物存在性 + 6-4 目标目录 `question_generation_v1/` 尚不存在，符合 ready-for-dev 预期）、`tests/test_skill_content*.py`

> 与 6-3 预检不同：本次已独立读取 `control-resolution-plan.md` 与 `prd-rewritten-v2.1.md` 并核验所引行号，故无"参考未独立核验"的 P2 残留。

## Evidence（证据汇总，file_path:line_number）

- 目标 Story 状态与边界：`6-4-skill-content-question-generation-v1.md:3`（ready-for-dev）、`:15-30`（AC1-8）、`:34-47`（Tasks）、`:46`（Task 4 `version=v1` 风险点）、`:51-53`（POLICY_LAYER）、`:60`（WriterAgent 输出边界 + 故事库阻塞条件引用）、`:65-74`（可修改文件 + 不得改 loader.py/enforcement.py）、`:76-81`（不得越过边界）、`:85`（硬依赖 6-1）、`:87-88`（被 3-2/3-8 依赖）、`:90-92`（fake/stub 策略）、`:111`（prompt 禁止故事库，与 `mvp_execution_design.md:111` 一致）、`:152-165`（示例 output JSON，`question_text` 字段）、`:172-179`（output payload schema 表）、`:200,210`（`source_type` 枚举排除 `story_card`）、`:274-303`（失败样例 1，`:303` 标注 `blocking_error`）、`:305-334`（失败样例 2，`:318` `coverage_id=""`）、`:343-350`（References，均带行号）。
- 前置 6-1 状态与产物：`6-1-skill-loader-and-enforcement.md:7`（done）、`:109`（提交 `8af0e9c`）、`:111-167`（Dev Agent Record/File List）；`sprint-status.yaml:77`；`story-index.md:61`；`phase-issue-ledger.md:78`（复审 PASS/Done Eligibility=YES/review->done）。
- 6-1 磁盘产物（Glob 实测）：`superinterviewer/skills/loader.py`、`enforcement.py`、`errors.py`、`fixtures/registry/fixture_skill_v1.json`、`fixtures/skill_loader/{valid_contract,version_mismatch,missing_required_field,disallowed_agent,output_schema_mismatch}.json`、`tests/test_skill_loader.py`。
- 6-3 已落地先例（Glob + Read 实测）：`superinterviewer/skills/fixtures/skill_content/coverage_plan_v1/{prompt_template.md,output_schema.json,success_example.json,failure_example_missing_source_refs.json,failure_example_out_of_domain.json,contract.json}`；`contract.json:3`（`version="skill_contract.v1"`）、`:114-116`（`allowed_agents=["PlannerAgent"]`）、`:190-195`（`blocking_conditions`）、`:1-196`（12 字段完整模板）；`tests/test_skill_content_coverage_plan.py:88-103`（临时 `registry_dir` 发现机制 + `:99` version 断言 + `:102` SKILL_CONTRACT_FIELDS + `:103` validate_skill_contract==[]）、`:118-130`（schema 层 retryable_error）、`:132-138`（reviewer 层 blocking_conditions 成员断言）。
- 6-2 产物（Glob 实测）：`superinterviewer/skills/reviewer_requirement.py`、`fixtures/reviewer_requirements/question.json`、`fixtures/reviewer_requirements/cases/question_block_no_coverage.json`。
- 契约不变量：`contraction.md:86`（SessionState.coverage[]）、`:128-136`（AgentDraft 禁用字段）、`:319`（CliViewModel.current_question `question_text`）、`:487-500`（SkillContract 12 字段）、`:519-521`（schema 缺字段/mismatch）、`:527`（`question` 阻塞条件：无考点归属/无出题理由/主动引用故事库）、`:548-549`（source_ref policy，question 可引用简历/岗位片段）、`:563`（coverage_plan_generated payload）、`:564`（question_created payload `question`）。
- 架构与边界：`final-architecture-v1.md:37,49`（POLICY_LAYER/skills 边界）、`:176-198`（§3.6 Skill Placement，`:193` question_generation_v1→WriterAgent EXECUTION协议）、`:251-260`（FA-INV-01~10）；`mvp_execution_design.md:82-118`（Agent Interface，`:111` WriterAgent 输出边界禁止"故事库主动引用"、`:118` AgentDraft 禁用字段）、`:558-564`（创建会话子流程，`:563` WriterAgent 返回第一题→`question_created`）；`epics_v2-1.md:546-576`（SKILL CONTENT READINESS，`:565` 切真实模型前须完成 4 Skill、`:568` question_generation_v1）；`execution_graph.md:50-51`（L3.S1/S2）、`:158`（Skill 不能执行或保存用户事实）；`epics_contract_binding.md:15`（E-06 OUTPUT 契约）、`:24`（AgentDraft 绑定 EPIC）、`:39`（No control leakage）。
- AC 直接引用文件（本次已独立核验）：`control-resolution-plan.md:121-131`（5.4 Reviewer Requirement 表）、`:125`（`question` 阻塞条件）；`prd-rewritten-v2.1.md:158-166`（FR-5，`:166` 不得主动引用故事库）、`:170-177`（FR-6，`:175` 单轮单题、`:176` 考点归属）、`:215-222`（FR-10，`:220` 追问引用当前回答、`:222` 不重置考点进展）。
- 台账：`phase-issue-ledger.md:26`（PHASE-ISSUE-001 PROCESS-GATE-ALL）、`:35`（PHASE-ISSUE-010 归属 6-3 已 RESOLVED）、`:36`（PHASE-ISSUE-011 归属 6-4 OPEN）、`:37-38`（PHASE-ISSUE-012/013 归属 6-5/6-6）、`:54`（PHASE-ISSUE-029）、`:127-128`（6-3 done registration 关闭 PHASE-ISSUE-010）。
- 状态投影：`sprint-status.yaml:63`（3-8 blocked）、`:77`（6-1 done）、`:79`（6-3 done）、`:80`（6-4 ready-for-dev）；`story-index.md:56`（3-8 blocked）、`:61`（6-1 done）、`:64`（6-4 控制边界 POLICY_LAYER、依赖前置 6-1、硬阻塞 3-8）。

## Execution Advice（是否允许进入 bmad-dev-story）

- **允许进入 `bmad-dev-story`，但为 CONDITIONAL_GO**：须在 dev-story 执行计划中先行落实 §Required During Dev 第 1~6、8 条（关闭 P1-1、P1-2、P1-3、P2-2、P2-3、P2-4 与禁用字段守恒），再开始落盘产出物；第 7、9、10 条随 dev/review/done 持续执行。
- 前置 6-1 已 done 且产物齐备，`SkillLoader`/`SkillContractEnforcer`/`SKILL_CONTRACT_FIELDS`/`validate_skill_contract` 机制可用；6-3 已落地同构 `contract.json`/测试作为可直接复用模板，无 `BLOCKED_PREDECESSOR_STATUS` / `BLOCKED_PREDECESSOR_ARTIFACTS`。
- 控制边界与 FA-INV-01~10 一致；无 P0；无当前 Story 台账 P1 命中；当前 Story 台账 P2（`PHASE-ISSUE-011`）阻断规则只阻塞 `3-8`/`6-4 done`，不阻塞开工。
- 禁止事项：本预检为只读审计，除本报告外未修改任何文件；dev 阶段不得改 6-1 的 `loader.py`/`enforcement.py`/`errors.py`，不得 import `storage/`/`tools/`/`runtime/` 实现，不得使用真实简历/岗位/回答数据。
- 因 Verdict 非 GO，**不得在未处理 P1-1/P1-2/P1-3 前直接推进实现**；三项裁定完毕并在执行计划登记后，可进入 `bmad-dev-story`。
