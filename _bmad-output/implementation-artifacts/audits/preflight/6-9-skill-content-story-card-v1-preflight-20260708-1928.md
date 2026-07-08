# Story 6-9 开工预检（Preflight）

- 目标 Story：`6-9-skill-content-story-card-v1`
- 预检类型：单 Story 只读开工预检（除本报告外不修改任何文件）
- 预检时间：2026-07-08 19:28
- 预检基线 commit：`318f594`（`story(6-8-skill-content-report-generation-v1): implement reviewed changes`，6-8 done）
- 源码工作树：`superinterviewer/` 干净（session 起始 git 改动全部位于 `_bmad-output/` 文档/状态文件，与 6-9 开工无关）

---

## Verdict：CONDITIONAL_GO

---

## Story：6-9-skill-content-story-card-v1

- Status：`ready-for-dev`（`_bmad-output/implementation-artifacts/stories/6-9-skill-content-story-card-v1.md:3`；`sprint-status.yaml:85`；`story-index.md:69`）
- 所属 EPIC：E-06 Skill System
- 控制边界：**POLICY_LAYER（策略层）**，只声明 prompt template + output payload schema，不执行模型调用、不写状态、不提交事件、不把卡片标记为已核对（`6-9-skill-content-story-card-v1.md:55-57`）
- 硬依赖前置：`6-1-skill-loader-and-enforcement`（`6-9-skill-content-story-card-v1.md:90`）
- 非阻塞声明：本 Story 不是 `3-8-real-model-harness-integration` 的硬性前置；只需在 `3-7` 从 fake harness 切换为真实模型调用之前完成（`6-9-skill-content-story-card-v1.md:11,93`；`epics_v2-1.md:572`）
- fake/stub/real 策略：本 Story 不做任何模型调用；fixture 用于 (a) 6-1 SkillLoader 加载测试、(b) `3-7` fake harness 阶段直接返回固定输出（`6-9-skill-content-story-card-v1.md:96-97`）
- 可修改/新增文件：仅 `superinterviewer/skills/fixtures/skill_content/story_card_v1/` 下 7 个文件（`6-9-skill-content-story-card-v1.md:71-76`）；不得修改 `loader.py`、`enforcement.py`（6-1 所有）（`6-9-skill-content-story-card-v1.md:77`）

---

## Blocking Items（按 P0/P1/P2 分级）

### P0
- 无。

### P1
- 无当前 Story 的开工阻断 P1。
- 台账 `PHASE-ISSUE-016`（归属 `6-9`，状态 `OPEN`）虽为 P1 级问题，但其阻断规则为"`6-9` 未 done 时，不得把 `3-7` 的真实模型切换标为完成"（`phase-issue-ledger.md:41`）--该规则**明确只阻塞 `3-7` 真实模型切换的 done 登记**，不阻塞 `6-9` 自身开工。按预检规则"命中当前 Story 的 P1：通常 NO_GO，除非阻断规则明确只阻塞 done"，本项目不构成开工阻断。`PHASE-ISSUE-016` 的"必须动作"是"补齐故事卡片 Skill 内容"（`phase-issue-ledger.md:41`），即 6-9 开发工作本身，将在 6-9 review/done 阶段关闭。

### P2（写入本 Story 执行计划，见 Required During Dev）
- **P2-1（Task 4 措辞与实际加载机制不符）**：6-9 Task 4 要求"确保能被 6-1 的 SkillLoader 正确加载和校验"（`6-9-skill-content-story-card-v1.md:50`），但 6-1 `SkillLoader` 仅扫描 `superinterviewer/skills/fixtures/registry/*.json`（`superinterviewer/skills/loader.py:16,45-51`），而 6 个已完成 Skill 的 `contract.json` 均位于 `fixtures/skill_content/<skill>/contract.json`（磁盘 Glob 已确认），**不在 registry**。已完成同类 Skill（6-3~6-8）实际通过 `python -B -m superinterviewer.contracts.validate`（扫描 `skill_content/`）校验，而非 `SkillLoader.load`。6-9 不得修改 `loader.py`（`6-9-skill-content-story-card-v1.md:77`），故"被 SkillLoader 加载"按字面不可实现；可实现的真实意图是"contract.json 结构完整、通过 `contracts.validate` 且 `ok=true`"。dev 须按 6-7/6-8 先例交付，不得尝试向 `registry/` 注册。
- **P2-2（schema 与已交付 3-7 fake 输出 / 6-2 reviewer fixture 形态分歧，需开发期自觉）**：6-9 AC5 提议的 `content` schema 为嵌套结构（`candidate_id` + `story_card_draft{card_id,theme,...,unreviewed,source_refs}` / `merge_info{target_card_id,change_log,unreviewed}` / `warnings`，`6-9-skill-content-story-card-v1.md:152-185,219-243`），映射到 `story_candidate_added`/`story_card_upserted` 事件 payload（`contraction.md:572-573`）。但已 done 的 `3-7` fake harness 输出为扁平结构（`unreviewed`/`review_status`/`source_session_id`/`source_question_id`/`theme`/`project_context`/`source_refs`，`superinterviewer/agents/story_agent.py:39-52`），且 6-2 已固化的 `story_card` reviewer requirement fixture `content` 亦为扁平结构（`review_status`/`session_id`/`question_id`/`source_refs`，`superinterviewer/skills/fixtures/reviewer_requirements/cases/story_card_pass.json:8-16`）。6-9 的嵌套 schema 实际**更贴合事件契约**（含 `candidate_id`/`card_id`），3-7 fake 扁平形态是 fake 阶段简化。6-9 Dev Notes 已预判并明确"3-7 已先行开发并使用不同固定输出结构时，需在集成阶段对齐到本 Story 的 output payload schema"（`6-9-skill-content-story-card-v1.md:327`）。dev 须按 AC5 目标实现 6-9 自有嵌套 schema，**不得复制 3-7 扁平形态**；3-7 realignment 属后续集成任务，不在 6-9 可修改文件范围（`6-9-skill-content-story-card-v1.md:71-77` 未列 `agents/story_agent.py`）。
- **P2-3（merge 模式成功 fixture 无具体样例）**：AC6 要求 ≥1 个成功 fixture（建议 new 模式，`6-9-skill-content-story-card-v1.md:32`）；Task 3.2 将 `success_example_merge.json` 列为"建议补充"（`6-9-skill-content-story-card-v1.md:48`）。Story 仅给出 new 模式成功样例与 failure 样例的完整 JSON（`6-9-skill-content-story-card-v1.md:249-318`），merge 模式仅有 prompt 内的输出结构模板（`6-9-skill-content-story-card-v1.md:170-185`），无具体 merge fixture JSON。dev 须依该模板构造 `success_example_merge.json`。结构已明确，不阻塞。

---

## Preconditions Checked（前置 Story 状态与产物证据）

### 硬依赖：`6-1-skill-loader-and-enforcement`
- **状态**：`done`（`6-1-skill-loader-and-enforcement.md:7`；`sprint-status.yaml:77`；`story-index.md:61`）
- **Dev Agent Record**：已填写完整（`6-1-skill-loader-and-enforcement.md:111-151`），含 Context Reference、Agent Model Used（GPT-5 Codex）、Debug Log、Completion Notes、Status Registration。
- **File List**：已填写（`6-1-skill-loader-and-enforcement.md:153-167`），声明 11 个产物文件。
- **实际产物存在性（磁盘核对）**：
  - `superinterviewer/skills/loader.py` ✓
  - `superinterviewer/skills/enforcement.py` ✓
  - `superinterviewer/skills/errors.py` ✓
  - `superinterviewer/skills/reviewer_requirement.py` ✓（6-2 产物，6-1 File List 之外但同目录已落地）
  - `superinterviewer/skills/fixtures/registry/fixture_skill_v1.json` ✓
  - `superinterviewer/skills/fixtures/skill_loader/{valid_contract,version_mismatch,missing_required_field,disallowed_agent,output_schema_mismatch}.json` ✓（5/5）
  - `tests/test_skill_loader.py` ✓（未直接读取但 6-1 Debug Log 记录 8/8 通过，`6-1-skill-loader-and-enforcement.md:131`）
- **台账证据**：`PHASE-ISSUE-001` 6-1 done-registration，复审 `_bmad-output/implementation-artifacts/audits/code-review/6-1-skill-loader-and-enforcement-re-review-20260704-1953.md` `PASS`/`Done Eligibility=YES`/`Allowed Status Transition=review -> done`，代码提交 `8af0e9c3d32e7119a4a943a6e087c33f3fc78e73`（`phase-issue-ledger.md:78`）。
- **结论**：**无 BLOCKED_PREDECESSOR_STATUS，无 BLOCKED_PREDECESSOR_ARTIFACTS**。6-1 done 且产物齐全，硬依赖满足。

### 建议参考：`6-2-reviewer-requirement-fixtures`（已固化 story_card 阻塞条件）
- **状态**：`done`（`sprint-status.yaml:78`；`story-index.md:62`）
- **产物**：`superinterviewer/skills/fixtures/reviewer_requirements/story_card.json` ✓，阻塞条件为"未标记 `unreviewed`、无来源会话和题号、事实冲突未处理"（`superinterviewer/skills/fixtures/reviewer_requirements/story_card.json:4-8`，与 `contraction.md:532`、`control-resolution-plan.md:130` 一致）；cases `story_card_pass.json` / `story_card_block_missing_unreviewed_flag.json` ✓。6-9 失败 fixture 须命中同一阻塞条件口径。

### 被依赖方：`3-7-story-agent-fake-harness`（6-9 完成后被依赖）
- **状态**：`done`（`3-7-story-agent-fake-harness.md:7`；`sprint-status.yaml:62`；`story-index.md:55`）
- **台账证据**：`PHASE-ISSUE-001` 3-7 done-registration，复审 `3-7-story-agent-fake-harness-review-20260707-2021.md` `PASS`，代码提交 `94d6e38bf77018deb7433985250f86fdae528d5a`（`phase-issue-ledger.md:121`；commit 实测存在）。
- **产物**：`superinterviewer/agents/story_agent.py` ✓（已读取，见 P2-2 证据）。3-7 当前为 fake harness，待 6-9 done 后才切换真实模型（`PHASE-ISSUE-016` 阻断规则，`phase-issue-ledger.md:41`）。

### 特殊规则核对（目标是否为 3-8）
- 目标 Story 为 `6-9`，**不是** `3-8-real-model-harness-integration`，故"必须额外确认 6-3/6-4/6-5/6-6 全部 done 且 prompt_template.md/output_schema.json/fixture/contract.json 实际存在"的特殊规则**不适用**。
- 附注（非 6-9 阻断项）：6-3/6-4/6-5/6-6 均已 done（`sprint-status.yaml:79-82`；`phase-issue-ledger.md:127-134`），其 `skill_content/*/` 产物（prompt_template.md、output_schema.json、contract.json、success/failure fixture）磁盘均已存在（Glob 已确认），3-8 四核心 Skill 前置本身可满足--此为 3-8 轨道事项，与 6-9 开工无关。

---

## Ledger Findings（台账命中问题是否影响开工）

逐条筛选归属 `6-9` 或 `PROCESS-GATE-ALL` 的问题：

| Issue ID | 归属 | 状态 | 对 6-9 开工影响 | 依据 |
| --- | --- | --- | --- | --- |
| `PHASE-ISSUE-016` | `6-9` | `OPEN` | **不阻断开工**。必须动作"补齐 story_card Skill 内容"即 6-9 工作本身；阻断规则"6-9 未 done 时不得把 3-7 真实模型切换标为完成"明确只阻塞 3-7 的 done，不阻塞 6-9 启动 | `phase-issue-ledger.md:41` |
| `PHASE-ISSUE-001` | `PROCESS-GATE-ALL` | `OPEN` | **不阻断**。跨 Story 证据标准门禁，每个 Story done-registration 时检查；6-9 preflight 阶段无需关闭 | `phase-issue-ledger.md:26` |
| `PHASE-ISSUE-029` | `runtime/fake-harness-ui-polish-follow-up` | `OPEN` | **不阻断且无关**。runtime/fake harness 机器 token 泄漏到 UI 的体验修复，明确"不阻塞 3-6"，与 6-9 无归属或技术交集 | `phase-issue-ledger.md:54` |

- 其余 `PHASE-ISSUE-002~015, 017, 018~028` 均归属其他 Story 且状态 `RESOLVED`（`phase-issue-ledger.md:27-53`），不归属 6-9，不影响开工。
- **无 P0 命中**。**无当前 Story 的开工阻断 P1**（`PHASE-ISSUE-016` 的阻断规则明确只阻塞 done）。

---

## In Scope Issues（当前 Story 范围内）

1. **P2-1 Task 4 "SkillLoader 加载"措辞与实际机制不符** -- 见 Blocking Items P2-1。dev 须按 6-7/6-8 先例以 `contracts.validate ok=true` 为校验口径，不向 `registry/` 注册。
2. **P2-2 schema 与 3-7 fake / 6-2 reviewer fixture 形态分歧** -- 见 Blocking Items P2-2。dev 按 AC5 实现 6-9 自有嵌套 schema，3-7 realignment 延后至集成。
3. **P2-3 merge 模式成功 fixture 需依模板构造** -- 见 Blocking Items P2-3。

---

## Out of Scope Issues（不在当前 Story 范围）

1. **3-7 fake harness 输出向 6-9 真实 schema 对齐**：属后续集成/3-7 真实模型切换任务，6-9 可修改文件不含 `agents/story_agent.py`（`6-9-skill-content-story-card-v1.md:71-77`）。由 `PHASE-ISSUE-016` 在 3-7 真实模型切换 done 时把关。
2. **6-2 story_card reviewer requirement fixture 的扁平 `content` 形态是否需对齐 6-9 嵌套 schema**：属 6-2/集成范畴。6-9 失败 fixture 只需触发相同阻塞条件（`contraction.md:532`、`control-resolution-plan.md:130`），无需改 6-2 fixture。
3. **`PHASE-ISSUE-029` runtime/fake-harness UI token 文案打磨**：归属 follow-up Story，与 6-9 无技术交集。
4. **3-8 解锁**：6-9 不阻塞 3-8（`epics_v2-1.md:572`）；3-8 仍 `blocked`（`sprint-status.yaml:63`），其解锁条件由 3-8 自身门禁管理。

---

## Required During Dev（必须写入本 Story 执行计划）

1. **schema 目标**：按 AC5 实现 6-9 自有嵌套 schema（`candidate_id` + `story_card_draft` / `merge_info` + `warnings`），映射 `story_candidate_added`（`candidate_id`、`source_session_id`、`question_id`，`contraction.md:572`）与 `story_card_upserted`（`card_id`、`candidate_id`、`unreviewed=true`，`contraction.md:573`）。**不得复制 3-7 扁平形态**；在 Dev Notes 记录"3-7 realignment 延后至集成"。
2. **红线约束**：`output_schema.json` 用 `enum:[true]`/const 把 `unreviewed` 锁定为 `true`；禁止 `confirmed_by`/`confirmed_at`（仅属 `story_card_confirmed`，`contraction.md:574`）；禁止 `next_state`/`state_change`/`transition`/`commit_intent`/`event_type`（AC8，`6-9-skill-content-story-card-v1.md:34`；对应 FA-INV-08，`final-architecture-v1.md:258`）。
3. **失败 fixture 口径**：命中 6-2 `story_card` 阻塞条件之一（未标记 `unreviewed`、无来源会话和题号、事实冲突未处理），与 `contraction.md:532`、`control-resolution-plan.md:130` 一致；标注具体触发条件。
4. **Task 4 校验口径**：按 6-7/6-8 先例组装 `contract.json`（`skill_id=story_card_v1`、`version=skill_contract.v1`、`allowed_agents=[StoryAgent]`、`task_type` 绑定 `story_card`、含 `reviewer_requirement`/`source_ref_policy`/`blocking_conditions`，字段集见 `contraction.md:487-500`）；以 `python -B -m superinterviewer.contracts.validate` 输出 `ok=true` 为通过标志（当前基线实测 `ok=true`、exit 0）；新增 `tests/test_skill_content_story_card.py` 覆盖 schema 校验、`unreviewed` 恒真、禁用字段缺失、成功/失败 fixture。**不修改 `loader.py`/`enforcement.py`，不向 `registry/` 注册**。
5. **merge fixture**：依 prompt 模板 merge 输出结构（`6-9-skill-content-story-card-v1.md:170-185`）构造 `success_example_merge.json`，含 `merge_info.target_card_id`/`change_log`/`unreviewed=true`。
6. **台账闭环**：6-9 review/done 阶段以复审 `PASS`/`Done Eligibility=YES`/`Allowed Status Transition=review -> done` + fixture/test 证据 + `contracts.validate ok=true` 关闭 `PHASE-ISSUE-016`（`phase-issue-ledger.md:41`），并将 `PHASE-ISSUE-001` 证据标准登记为非阻断 `OPEN`。
7. **边界遵守**：全程 POLICY_LAYER 只声明；不调用模型、不写 `events.jsonl`/`state.json`、不生成 `story_candidate_added`/`story_card_upserted` 事件、不判断会话是否 `completed`（属 Runtime `StateGuard`）、不把 `unreviewed` 置 false（仅 `story_card_confirmed` 由用户确认触发，`contraction.md:574`、`mvp_execution_design.md:597-598`）。

---

## 控制边界核对（vs FA-INV-01~10）

6-9 控制边界 POLICY_LAYER（只声明 prompt + schema，`6-9-skill-content-story-card-v1.md:55-57`）与 `final-architecture-v1.md:251-260` 十项不变量逐项一致，无越界：

| 不变量 | 一致性 | 证据 |
| --- | --- | --- |
| FA-INV-01 Runtime 唯一 CONTROL_PLANE | ✓ 6-9 不主张控制面 | `6-9-...:55-57,86` |
| FA-INV-02 Runtime 唯一 STATE OWNER | ✓ 6-9 不写状态、不置 `unreviewed=false` | `6-9-...:57,82` |
| FA-INV-03 Runtime 唯一 FLOW OWNER | ✓ 6-9 不决定流程、不判断 `completed` | `6-9-...:86` |
| FA-INV-04 Agent Layer 只拥有 EXECUTION | ✓ 6-9 为 POLICY_LAYER 内容定义，非 Agent 执行；Story 引用本条 | `6-9-...:61`；`final-architecture-v1.md:254` |
| FA-INV-05 Tool Router 只拥有 TOOL ACCESS | ✓ 6-9 不执行工具 | `6-9-...:84` |
| FA-INV-06 Memory Layer 只拥有 MEMORY | ✓ 6-9 不保存用户事实 | `6-9-...:83` |
| FA-INV-07 Policy 由 Runtime 强制执行 | ✓ 6-9 只声明策略，Runtime 强制 | `6-9-...:55-57` |
| FA-INV-08 框架输出须降级为 AgentDraft 等 | ✓ schema 映射 `AgentDraft.content`（`output_type=story_card`） | `6-9-...:27-30`；`final-architecture-v1.md:258` |
| FA-INV-09 events.jsonl 事实源 | ✓ 6-9 不写事件；`story_card_upserted`/`confirmed` 由 Runtime 提交 | `6-9-...:86`；`contraction.md:573-574` |
| FA-INV-10 fact_conflict 正交阻塞 | ✓ 6-9 仅在 `warnings` 标注"事实冲突未处理"，不设 `blocking_issue` | `6-9-...:25,118,140,146` |

Story "不得越过的控制边界"（`6-9-...:81-86`）与上述不变量及 `mvp_execution_design.md:115`（StoryAgent 禁止"写可信故事视图"）、`mvp_execution_design.md:592-598`（沉淀故事卡片子流程，6-9 只负责第 2 步 StoryAgent 草稿）完全吻合。

---

## Story 引用充分性核对

6-9 Story 全部外部引用均带精确行号，已逐项实测核对，无缺行号或模糊引用：

| 引用 | 核对结果 |
| --- | --- |
| `prd-rewritten-v2.1.md` 第 396-404 行（FR-27） | ✓ `prd-rewritten-v2.1.md:396-404` = FR-27，与 AC2 一一对应 |
| `prd-rewritten-v2.1.md` 第 406-416 行（FR-28） | ✓ `prd-rewritten-v2.1.md:406-416` = FR-28，与 AC3 一一对应 |
| `final-architecture-v1.md` 第 114 行（StoryAgent 输出边界） | ✓ `final-architecture-v1.md:114` = "故事卡片草稿、合并建议 \| 不写可信故事视图，默认 unreviewed" |
| `final-architecture-v1.md` 第 254 行（FA-INV-04） | ✓ `final-architecture-v1.md:254` = FA-INV-04 |
| `mvp_execution_design.md` 第 115 行（StoryAgent 输出边界） | ✓ `mvp_execution_design.md:115` = StoryAgent 允许"未核对故事卡片草稿、合并建议"，禁止"写可信故事视图" |
| `mvp_execution_design.md` 第 592-597 行（沉淀故事卡片子流程） | ✓ `mvp_execution_design.md:592-598` = 沉淀故事卡片子流程 |
| `contraction.md` 第 553 行（story_card source_ref policy） | ✓ `contraction.md:553` = "story_card 必须引用来源会话和题号" |
| `contraction.md` 第 572 行（story_candidate_added payload） | ✓ `contraction.md:572` = `candidate_id`、`source_session_id`、`question_id`、`draft_id` |
| `contraction.md` 第 573 行（story_card_upserted payload） | ✓ `contraction.md:573` = `card_id`、`candidate_id`、`unreviewed=true`、`draft_id`、`review_id` |
| `contraction.md` 第 574 行（story_card_confirmed payload） | ✓ `contraction.md:574` = `card_id`、`confirmed_by`、`confirmed_at` |
| `contraction.md` 第 532 行（story_card 阻塞条件） | ✓ `contraction.md:532` = "未标记 unreviewed、无来源会话和题号、事实冲突未处理" |
| `control-resolution-plan.md` 第 130 行（story_card 阻塞条件） | ✓ `control-resolution-plan.md:130` = story_card 阻塞条件，与 AC7 一致 |
| `epics_v2-1.md` 第 572 行（剩余 3 个 Skill 非阻塞 3-8） | ✓ `epics_v2-1.md:572` = "剩余 3 个 Skill（fact_conflict_v1、report_generation_v1、story_card_v1）可在对应 Agent Story 之前补齐" |

无 P1 级引用失真。

---

## Files Read（实际读取文件）

权威输入：
1. `_bmad-output/implementation-artifacts/stories/6-9-skill-content-story-card-v1.md`
2. `_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md`（全文，含第 122-149 行续页）
3. `_bmad-output/implementation-artifacts/stories/story-index.md`
4. `_bmad-output/implementation-artifacts/sprint-status.yaml`
5. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md`
6. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md`
7. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md`
8. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md`
9. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md`（第 480-579 行）
10. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_contract_binding.md`

前置/产物核实：
11. `_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md`
12. `_bmad-output/implementation-artifacts/stories/3-7-story-agent-fake-harness.md`（首部，确认 Status: done）
13. `superinterviewer/skills/loader.py`
14. `superinterviewer/agents/story_agent.py`
15. `superinterviewer/skills/fixtures/reviewer_requirements/story_card.json`
16. `superinterviewer/skills/fixtures/reviewer_requirements/cases/story_card_pass.json`
17. `superinterviewer/skills/fixtures/reviewer_requirements/cases/story_card_block_missing_unreviewed_flag.json`
18. `superinterviewer/skills/fixtures/skill_content/review_contract_v1/contract.json`
19. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/prd-rewritten-v2.1.md`（第 393-422 行）
20. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/control-resolution-plan.md`（第 118-137 行）

磁盘/Git 核实：
- `Glob superinterviewer/skills/**/*`（确认 6-1 产物、6 个已完成 Skill 的 skill_content 产物、story_card_v1 目录尚不存在）
- `Glob superinterviewer/skills/fixtures/skill_content/**/*`
- `python -B -m superinterviewer.contracts.validate` → `ok=true`，exit 0
- `git log`/`git status`（确认基线 commit `318f594`、3-7 commit `94d6e38` 存在、`superinterviewer/` 工作树干净）

---

## Execution Advice（是否允许进入 bmad-dev-story）

**Verdict 为 CONDITIONAL_GO（非 GO）**：允许进入 `bmad-dev-story`，但**必须先将本报告 "Required During Dev" 第 1~5 条（P2-1/P2-2/P2-3 对应项）写入 6-9 Story 执行计划并在开发中逐项落实**；未写入执行计划前，不建议直接开工实现。

- 开工前置已全部满足：硬依赖 6-1 `done` 且产物齐全（无 BLOCKED_PREDECESSOR_*）；目标非 3-8，特殊规则不适用；控制边界与 FA-INV-01~10 一致；引用全部精确可核；台账无 P0、无开工阻断 P1。
- CONDITIONAL_GO 的条件均为"开发期自觉项"（schema 目标、Task 4 校验口径、merge fixture 构造），不构成开工硬门槛，但须显式载入执行计划以避免 dev 误复制 3-7 扁平形态或误向 `registry/` 注册。
- `PHASE-ISSUE-016` 将在 6-9 review/done 阶段以复审 PASS + fixture/test + `contracts.validate ok=true` 关闭；本次预检不推进该 Issue 状态。
