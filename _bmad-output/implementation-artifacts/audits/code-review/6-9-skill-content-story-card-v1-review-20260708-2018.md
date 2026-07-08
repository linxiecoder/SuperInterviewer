# Story 6-9 代码审计（Code Review）

- 目标 Story：`6-9-skill-content-story-card-v1`
- 审计类型：单 Story 只读严格审计（除本报告外不修改任何文件）
- 审计时间：2026-07-08 20:18
- 审计基线 commit：`318f594`（`story(6-8-skill-content-report-generation-v1): implement reviewed changes`，6-8 done）
- 工作分支：`codex-1-5-real-eventstore-regression`
- Story 状态（正文）：`review`（`_bmad-output/implementation-artifacts/stories/6-9-skill-content-story-card-v1.md:7`）
- Sprint 状态：`review`（`_bmad-output/implementation-artifacts/sprint-status.yaml:85`）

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

- **P2-1（story-index.md 状态快照滞后）**：`story-index.md:69` 仍把 `6-9` 显示为 `ready-for-dev`、可立即执行列写"是（待 6-1 落地）"，且总览 `story-index.md:14-16` 声明 `Status = review | 0（无）`。Story 正文（`6-9-...:7`）与 `sprint-status.yaml:85` 均已为 `review`，二者一致，仅索引投影未同步。属典型索引滞后，与 6-7/6-8 复审 P2 同型。
- **P2-2（6-9 嵌套 schema 与 3-7 fake 扁平输出 / 6-2 reviewer case fixture 形态分歧）**：6-9 `output_schema.json` 采用嵌套结构（`candidate_id` + `story_card_draft{...}` / `merge_info{...}`，`superinterviewer/skills/fixtures/skill_content/story_card_v1/output_schema.json:45-189`），更贴合 `story_candidate_added`/`story_card_upserted` 事件契约（`contraction.md:572-573`）；而 3-7 fake harness 输出为扁平结构、6-2 reviewer requirement case fixture（`superinterviewer/skills/fixtures/reviewer_requirements/cases/story_card_pass.json:8-16`）亦为扁平占位形态。该分歧已由 preflight P2-2 与 Story Dev Notes（`6-9-...:327`）预判并明确"3-7 realignment 延后至集成"，6-9 范围内已按 AC5 正确实现嵌套 schema，未复制 3-7 扁平形态。残余对齐属 3-7 真实模型切换/集成任务，不在 6-9 可修改文件范围（`6-9-...:71-77` 未列 `agents/story_agent.py`）。
- **P2-3（6-9 实现文件尚未提交）**：`git status` 显示 `superinterviewer/skills/fixtures/skill_content/story_card_v1/`（整目录）与 `tests/test_skill_content_story_card.py` 为 untracked（`??`），Story 文件与 `sprint-status.yaml` 为 modified 未提交（`M`）。此为 review 阶段正常状态（6-7/6-8 亦为 review 后才提交"implement reviewed changes"），done-registration 阶段须提交并引用 commit SHA。
- **P2-4（schema 约束测试覆盖非穷尽，与 6-7/6-8 同型）**：测试直接断言 `unreviewed` 的 `enum:[true]`（`tests/test_skill_content_story_card.py:132-133`）并扫描禁用字段/`unreviewed=false`（`tests/test_skill_content_story_card.py:202-214`），但未直接断言 `minItems:2`、`additionalProperties:false` 的存在；`minItems:2` 由成功 fixture 的 `len(source_refs)>=2` 间接覆盖（`tests/test_skill_content_story_card.py:180`）。`additionalProperties:false` 为声明性约束，6-1 `SkillContractEnforcer._matches_schema` 为最小匹配器（`superinterviewer/skills/enforcement.py:66-91`，仅校验 type/required/properties/items，不校验 enum/minItems/additionalProperties/oneOf），故该约束由完整 JSON Schema 校验器或 ReviewerAgent 在集成期执行。此为 6-1 既有设计，6-9 未越权修改 `enforcement.py`，且与 6-7/6-8 通过复审的测试口径一致。

## P2 Disposition

| P2 | 分类 | 是否阻塞 6-9 done | 依据 |
| --- | --- | --- | --- |
| P2-1 story-index.md 快照滞后 | `fix-during-status-registration` | 否 | Story 正文（`review`）与 `sprint-status.yaml`（`review`）已一致，仅索引投影滞后；按 P2 硬性规则，story-index 滞后且正文与 sprint 一致时必须分类为 `fix-during-status-registration`，不得分类为 `fix-before-next-story` |
| P2-2 3-7 fake 扁平形态对齐 6-9 嵌套 schema | `fix-before-integration` | 否 | 影响 3-7 真实模型切换（真实 runtime/集成 Story），不影响 6-9 登记 done；由 `PHASE-ISSUE-016` 阻断规则在 3-7 真实模型切换 done 时把关（`phase-issue-ledger.md:41`）；6-9 范围内已正确实现嵌套 schema |
| P2-3 6-9 实现文件未提交 | `fix-during-status-registration` | 否 | review 阶段正常状态，done-registration 阶段提交并引用 SHA；文件已在磁盘存在、测试通过，满足 done 资格判定所需证据 |
| P2-4 schema 约束测试非穷尽 | `defer` | 否 | 非阻塞清洁度/测试覆盖观察，与 6-7/6-8 通过复审的既有口径一致；6-1 enforcer 为最小匹配器属既有设计，6-9 未越权修改 |

所有 P2 已登记、已分类，无未分类 P2。

---

## AC Trace Matrix

| AC | 代码证据 | 测试证据 | 结论 |
| --- | --- | --- | --- |
| AC1 完整中文 prompt template，含 4 个变量占位符，覆盖 new/merge 两种 `story_mode` | `prompt_template.md:27-38`（4 占位符 `{story_mode}`/`{answer_excerpt_pool}`/`{project_profile_context}`/`{existing_story_cards}`）；`prompt_template.md:40-47`（new 分支）；`prompt_template.md:49-55`（merge 分支）；`prompt_template.md:57-109`（两种模式输出格式示例） | `tests/test_skill_content_story_card.py:87-112`（断言 4 占位符、`story_mode = new`、`story_mode = merge`、非 `PLACEHOLDER_ONLY`） | 满足 |
| AC2 FR-27 待沉淀素材约束（>=3.5/5、项目相关、跨会话汇总、来源精确到会话+题号、冲突进 warnings 不自决） | `prompt_template.md:13-17`（"综合评分 >= 3.5/5"、"包含项目相关信息"、跨会话汇总、"来源必须精确到会话 ID 和题目编号"、冲突→warnings"事实冲突未处理"+"不得继续生成故事卡片正文"） | `tests/test_skill_content_story_card.py:102-110`（断言"综合评分 >= 3.5/5"、"来源必须精确到会话 ID 和题目编号"、"事实冲突未处理"、"不得继续生成故事卡片正文"） | 满足 |
| AC3 FR-28 生成合并约束（去重项目档案+主题=一张卡、unreviewed=true 红线、合并归档+change_log、主题重复不阻塞只入 warnings/change_log、事实冲突阻塞+warnings） | `prompt_template.md:19-25`（"项目档案 + 故事主题 = 一张主故事卡片"、"unreviewed=true"、merge_info+change_log、"主题重复风险不阻塞保存"、事实冲突→warnings） | `tests/test_skill_content_story_card.py:104-108`（断言"项目档案 + 故事主题 = 一张主故事卡片"、"unreviewed 必须始终为 true"）；`success_example_merge.json:14-29`（merge_info+change_log+warnings 主题重复风险） | 满足 |
| AC4 StoryAgent 输出边界（只输出未核对草稿/合并建议，不写可信视图，默认 unreviewed，绝不置 false，仅 `story_card_confirmed` 由用户确认进可信） | `prompt_template.md:6-11`（"不写可信故事视图，默认 unreviewed"、"unreviewed 必须始终为 true，绝不能自己标记为已核对、可信、confirmed 或 reviewed"、"不得输出状态迁移、事件提交"） | `tests/test_skill_content_story_card.py:105-108`（断言"故事卡片草稿、合并建议"、"不写可信故事视图，默认 unreviewed"、"unreviewed 必须始终为 true"） | 满足 |
| AC5 output payload schema 映射 `AgentDraft.content`（output_type=story_card）、`story_candidate_added`（candidate_id/source_session_id/question_id）、`story_card_upserted`（card_id/candidate_id/unreviewed=true）；`unreviewed` 类型/约束层强制 true；含 `merge_info` | `output_schema.json:6-14`（x-runtime_mapping 映射三事件字段）；`output_schema.json:17-24`（required 含 candidate_id/story_mode/source_session_id/question_id）；`output_schema.json:87-92`（story_card_draft.unreviewed `enum:[true]`）；`output_schema.json:182-187`（merge_info.unreviewed `enum:[true]`）；`output_schema.json:127-189`（merge_info+change_log） | `tests/test_skill_content_story_card.py:114-134`（断言 required 集合、5 条 x-runtime_mapping 映射、story_card_draft/merge_info 的 unreviewed `enum:[true]`、无禁用字段） | 满足 |
| AC6 ≥1 成功 fixture（建议 new），完整可解析，满足 AC2-5 | `success_example_new.json:1-73`（完整 AgentDraft，new 模式，unreviewed=true，source_refs 含 session+question+answer）；`success_example_merge.json:1-61`（merge 模式成功样例，超额覆盖） | `tests/test_skill_content_story_card.py:161-182`（两成功样例通过 `check_output_schema`、`output_type=story_card`、`len(source_refs)>=2`、`unreviewed` 恒真、无禁用字段） | 满足 |
| AC7 ≥1 失败 fixture 命中 6-2 story_card 阻塞条件之一，并标注触发条件 | `failure_example_unreviewed_missing.json:1-32`（story_card_draft 缺 `unreviewed`→命中"未标记 unreviewed"；`source_refs:[]`+缺 source_session_id/question_id→命中"无来源会话和题号"；`audit_summary:30` 标注两条触发条件） | `tests/test_skill_content_story_card.py:184-200`（断言 `result.allowed==False`、`reason==output_schema_mismatch`、`unreviewed` 缺失、`source_refs==[]`、audit_summary 含"未标记 `unreviewed`"与"无来源会话和题号"） | 满足 |
| AC8 schema 与所有 fixture 不含禁用字段（next_state/state_change/transition/commit_intent/event_type），不出现 `unreviewed=false` | `output_schema.json:16,47,78,129,147,201`（多层 `additionalProperties:false`）；`contract.json:283`（prompt_template 描述符）；全目录 JSON 无禁用字段键、无 `unreviewed=false` | `tests/test_skill_content_story_card.py:202-214`（扫描目录所有 JSON：无 `"unreviewed": false`/`"unreviewed":false` 文本、无禁用字段键）；`tests/test_skill_content_story_card.py:134,182,200`（各 fixture/schema 递归 `assert_no_forbidden_fields`，禁用集含 7 项） | 满足 |
| AC9 Dev Notes 明确写出非阻塞声明（只需在 3-7 真实模型切换前完成，不阻塞 3-8，3-8 四核心 Skill 前置不含 story_card_v1） | `6-9-skill-content-story-card-v1.md:326`（Dev Notes 内逐字声明）；`6-9-...:15`、`6-9-...:97`（Story/依赖前置节同义声明） | 文档证据（Dev Notes 章节存在性由 Story 文件本身证明） | 满足 |

> AC7 设计决策说明（非缺陷）：Story 正文 Dev Notes 示例（`6-9-...:290-324`）曾以 `"unreviewed": false` 演示失败样例，但实际落地 fixture（`failure_example_unreviewed_missing.json`）采用"缺失 `unreviewed` + 无来源会话和题号"路径，刻意避免任何 fixture 出现 `unreviewed=false` 以满足 AC8，并由 Dev Agent Record 显式记录该取舍（`6-9-...:374`）。该路径仍命中 6-2 阻塞条件"未标记 `unreviewed`"（与 `superinterviewer/skills/fixtures/reviewer_requirements/cases/story_card_block_missing_unreviewed_flag.json:4` 同口径，该 6-2 case 以 `review_status:"ready"` 表达"未标记 unreviewed"），属合理且更优的实现选择。

---

## Boundary Check（FA-INV-01 ~ FA-INV-10）

来源：`final-architecture-v1.md:251-260`。

| 不变量 | 一致性 | 证据 |
| --- | --- | --- |
| FA-INV-01 Runtime 唯一 CONTROL_PLANE | ✓ 未越界 | 6-9 为 POLICY_LAYER 内容定义，不主张控制面（`6-9-...:59-61`）；`contract.json:287-295` tool_policy 声明 `state_guard_required:true`，由 Runtime 强制 |
| FA-INV-02 Runtime 唯一 STATE OWNER | ✓ 未越界 | 6-9 不写状态、不置 `unreviewed=false`（`6-9-...:61,86`）；schema 用 `enum:[true]` 锁定 `unreviewed`（`output_schema.json:87-92,182-187`）；fixture 全部 `unreviewed=true`（`success_example_new.json:24`、`success_example_merge.json:25`） |
| FA-INV-03 Runtime 唯一 FLOW OWNER | ✓ 未越界 | 6-9 不决定流程、不判断会话是否 `completed`（`6-9-...:86`）；prompt 明确"会话 completed 校验属 Runtime StateGuard"（`6-9-...:71`） |
| FA-INV-04 Agent Layer 只拥有 EXECUTION | ✓ 未越界 | 6-9 为 POLICY_LAYER 内容定义，非 Agent 执行代码；Story 引用本条（`6-9-...:61`；`final-architecture-v1.md:254`）；不实现模型调用 |
| FA-INV-05 Tool Router 只拥有 TOOL ACCESS | ✓ 未越界 | 6-9 不执行工具、不涉及 `ToolRequest`（`6-9-...:86`）；`contract.json:287-295` 声明 `remote_mcp_enabled:false` |
| FA-INV-06 Memory Layer 只拥有 MEMORY | ✓ 未越界 | 6-9 不保存用户事实；fixture 中回答片段/项目档案均为虚构占位文本（`6-9-...:83`；`success_example_new.json:17-19`） |
| FA-INV-07 Policy 由 Runtime 强制执行，ReviewerAgent 只返回审查结果 | ✓ 未越界 | 6-9 只声明策略（prompt+schema），强制由 Runtime/ReviewerAgent 执行（`6-9-...:59-61`）；`contract.json:307-347` 声明 reviewer_requirement，不自行审查 |
| FA-INV-08 框架输出须降级为 AgentDraft/ToolResult/ReviewResult | ✓ 未越界 | schema 映射 `AgentDraft.content`（`output_type=story_card`）（`output_schema.json:5,30-31`；`6-9-...:27-30`；`final-architecture-v1.md:258`）；fixture 为完整 `AgentDraft`（`schema_version:"agent_draft.v1"`，`success_example_new.json:2`） |
| FA-INV-09 events.jsonl 事实源 | ✓ 未越界 | 6-9 不写事件、不生成 `story_candidate_added`/`story_card_upserted` 事件本身（`6-9-...:86`；`prompt_template.md:10`）；`output_schema.json:12-13` x-runtime_mapping 明确"Runtime owns story_card_upserted writes and user-confirmed trusted-story transitions" |
| FA-INV-10 fact_conflict 正交阻塞标记 | ✓ 未越界 | 6-9 仅在 `warnings` 标注"事实冲突未处理"，不设 `blocking_issue`、不自行决定冲突处理（`prompt_template.md:17,25,47,54`；`6-9-...:25,122,140,146`） |

**额外边界核对**：AC8 禁用字段（`next_state`/`state_change`/`transition`/`commit_intent`/`event_type`）与 `confirmed_by`/`confirmed_at`（仅属 `story_card_confirmed`，`contraction.md:574`）均未出现在任何 schema/fixture；`final-architecture-v1.md:117` AgentDraft 禁用字段规则与 6-9 一致。`mvp_execution_design.md:115`（StoryAgent 禁止"写可信故事视图"）与 6-9 prompt 边界一致。

**控制边界结论**：无 FA-INV-01~10 违反。

---

## Test Evidence

审计人本会话实测（非引用 Dev Agent Record 自报）：

| 命令 | 结果 | 证据 |
| --- | --- | --- |
| `python -B -m unittest tests.test_skill_content_story_card -v` | `Ran 6 tests ... OK`，exit 0 | 6 用例：`test_prompt_template_when_loaded_contains_modes_placeholders_and_boundaries`、`test_output_schema_when_loaded_maps_story_events_and_locks_unreviewed_true`、`test_contract_when_loaded_with_dedicated_registry_matches_skill_loader_contract`、`test_success_examples_when_checked_against_contract_are_allowed_and_unreviewed`、`test_failure_example_when_unreviewed_missing_is_rejected_and_marks_blockers`、`test_all_json_documents_when_scanned_have_no_forbidden_fields_or_unreviewed_false` |
| `python -B -m superinterviewer.contracts.validate` | `{"ok": true, ...}`，exit 0 | 顶层 `ok:true`，6-9 `contract.json` 通过 `validate_skill_contract`（`tests/test_skill_content_story_card.py:154` 断言 `validate_skill_contract(loaded)==[]`） |
| `python -B -m compileall -q superinterviewer tests/test_skill_content_story_card.py` | 通过，exit 0 | 无语法错误 |
| `python -B -m unittest discover -s tests -p "test_*.py"` | `Ran 301 tests ... OK`，exit 0 | 全量回归 301/301 通过，无上游 done Story 契约回归；本次未复现 Dev Agent Record 所述 CodeGraph lock 瞬时失败 |

**测试质量评估**：
- 成功路径：`success_example_new`/`success_example_merge` 通过 schema 校验（`tests/test_skill_content_story_card.py:161-182`）。
- 失败路径：`failure_example_unreviewed_missing` 被拒（`output_schema_mismatch`，`tests/test_skill_content_story_card.py:184-200`）。
- 边界路径：禁用字段递归扫描、`unreviewed=false` 文本扫描、`unreviewed` 恒真递归断言（`tests/test_skill_content_story_card.py:55-83,202-214`）。
- 行为而非实现细节：测试校验 schema 接受/拒绝行为、内容字段存在性、契约加载与 `allowed_agents` 强制，非纯内部断言。
- 已记录的非穷尽项见 P2-4（`minItems`/`additionalProperties` 未直接断言，与 6-7/6-8 同型，非阻塞）。

---

## Status Consistency

| 项 | 值 | 一致性 |
| --- | --- | --- |
| Story 正文 Status | `review`（`6-9-...:7`） | — |
| `sprint-status.yaml` | `6-9-skill-content-story-card-v1: review`（`sprint-status.yaml:85`）；`last_updated: "2026-07-08 19:42"`（`sprint-status.yaml:25`） | ✓ 与 Story 正文一致 |
| Dev Agent Record | 完整填写：Context Reference（`6-9-...:344-350`）、Agent Model Used（`6-9-...:352-354`）、Debug Log（`6-9-...:356-368`）、Completion Notes（`6-9-...:370-383`）、File List（`6-9-...:385-395`）、Change Log（`6-9-...:397-399`） | ✓ 完整 |
| File List vs 磁盘 | 9 项全部存在：`prompt_template.md`、`output_schema.json`、`success_example_new.json`、`success_example_merge.json`、`failure_example_unreviewed_missing.json`、`contract.json`、`tests/test_skill_content_story_card.py`、Story 文件、`sprint-status.yaml`（`6-9-...:387-395`；磁盘已逐一读取核实） | ✓ 一致 |
| `story-index.md` | `6-9` 显示 `ready-for-dev`（`story-index.md:69`），总览 `review=0`（`story-index.md:14-16`） | ✗ 快照滞后（P2-1，`fix-during-status-registration`） |
| 前置 Story 6-1 | `done`（`sprint-status.yaml:77`；`story-index.md:61`）；产物 `loader.py`/`enforcement.py`/`skill_contract_validate.py` 存在；接口匹配（`SkillLoader.load`/`SkillContractEnforcer.check_output_schema`/`check_allowed_agent`/`validate_skill_contract`/`SKILL_CONTRACT_FIELDS`） | ✓ 硬依赖满足 |
| 前置 Story 6-2 | `done`（`sprint-status.yaml:78`）；`story_card.json` 阻塞条件与 6-9 一致（`superinterviewer/skills/fixtures/reviewer_requirements/story_card.json:4-8` vs `contract.json:336-340`） | ✓ 口径一致 |
| 被依赖 3-7 | `done`（fake harness，`sprint-status.yaml:62`）；待 6-9 done 后切换真实模型（`PHASE-ISSUE-016` 阻断规则） | ✓ 关系正确，未越界声称 3-7 真实切换完成 |

**story-index 一致性判定**：`story-index.md` 仅表现为当前 Story 状态快照滞后（`ready-for-dev` vs 实际 `review`），Story 正文与 `sprint-status.yaml` 已一致为 `review`。按 P2 硬性规则，分类为 `fix-during-status-registration`，不影响真实执行门禁（权威状态源为 Story 正文 + `sprint-status.yaml`，索引仅投影，`story-index.md:18` 已声明"状态源以 Story 正文 + sprint-status.yaml 为准，本文件仅作投影索引"）。

**fake/stub/real runtime 策略核对**：6-9 本身不做任何模型调用（POLICY_LAYER，`6-9-...:99-101`）；fixture 用途为 (a) 6-1 SkillLoader 加载测试、(b) 3-7 fake harness 阶段固定输出；无 fake 冒充 real，无真实模型调用伪装。符合 Story 要求。

**回归风险核对**：6-9 仅新增 `skill_content/story_card_v1/` 下 6 个数据/文档文件 + 1 个测试文件，未修改 `loader.py`/`enforcement.py`/`skill_contract_validate.py` 或任何上游 done Story 代码（`6-9-...:77,81`）；全量 301/301 回归通过，无上游契约破坏。

---

## Ledger Issue Review

逐条筛选归属 `6-9` 或 `PROCESS-GATE-ALL` 的问题（`phase-issue-ledger.md:24-55`）。

### PHASE-ISSUE-016（归属 `6-9`，状态 `OPEN`）

- **来源证据**：`phase-issue-ledger.md:41`（"`story_card_v1` 内容仍为空白占位"，归属 `6-9`，触发时机 `6-9` preflight/dev/review/done registration，必须动作"补齐故事卡片 Skill 内容并证明支撑 StoryAgent 卡片草稿"，阻断规则"`6-9` 未 done 时不得把 `3-7` 的真实模型切换标为完成"，状态 `OPEN`，完成证据"待补"）。
- **Story 声称处理**：Dev Agent Record 建议 `PHASE-ISSUE-016 -> RESOLVED_PENDING_REVIEW`，证据为内容产物 + `tests/test_skill_content_story_card.py` + 聚焦/全量测试 + `contracts.validate ok=true`（`6-9-...:375`）。
- **审计证据核对（实测，非引用自报）**：
  - 内容三要素存在且完整：`prompt_template.md`（110 行，覆盖 new/merge、FR-27/FR-28、`unreviewed=true` 红线、事实冲突 warnings）、`output_schema.json`（250 行，映射三事件、`unreviewed enum:[true]`、`oneOf` 模式分支、多层 `additionalProperties:false`）、`success_example_new.json`/`success_example_merge.json`/`failure_example_unreviewed_missing.json`（成功 new+merge、失败命中 2 条阻塞条件）、`contract.json`（完整 `SkillContract`，`allowed_agents=[StoryAgent]`，`task_type=story_card`，含 `reviewer_requirement`/`source_ref_policy`/`blocking_conditions`）。
  - 测试证据：`tests/test_skill_content_story_card.py` 6/6 OK（实测）；全量 301/301 OK（实测）。
  - 契约校验：`python -B -m superinterviewer.contracts.validate` -> `ok:true`（实测）。
  - 阻塞条件口径一致：`contract.json:336-340` 与 `superinterviewer/skills/fixtures/reviewer_requirements/story_card.json:4-8`、`contraction.md:532`、`control-resolution-plan.md:130` 一致。
- **判定**：证据充分（代码 + 测试 + fixture + 契约校验 + 口径一致），Story 声称处理且有充分证据。建议状态 `RESOLVED_PENDING_REVIEW`（done-registration 阶段以复审 `PASS`/`Done Eligibility=YES`/`Allowed Status Transition=review -> done` + commit SHA 正式关闭为 `RESOLVED`）。
- **是否允许状态进入 done**：是。`PHASE-ISSUE-016` 的阻断规则只阻塞 `3-7` 真实模型切换的 done，不阻塞 `6-9` 自身 done；6-9 完成本身即其"必须动作"，证据充分。
- **台账建议更新**：在 `phase-issue-ledger.md` §4 追加一条记录：`2026-07-08 20:18 | PHASE-ISSUE-016 | 6-9-skill-content-story-card-v1 | code review | OPEN -> RESOLVED_PENDING_REVIEW`，证据为本审计报告 `Verdict:PASS`/`Done Eligibility:YES`/`Allowed Status Transition:review -> done` + 内容产物 + `tests/test_skill_content_story_card.py` 6/6 + 全量 301/301 + `contracts.validate ok=true`；正式 `RESOLVED` 待 done-registration 引用 commit SHA。

### PHASE-ISSUE-001（`PROCESS-GATE-ALL`，状态 `OPEN`）

- **来源证据**：`phase-issue-ledger.md:26`（跨 Story 证据标准门禁，每个 Story done registration 时检查；非阻断，保持 `OPEN`）。
- **本 Story 处理**：本审计报告即 6-9 的证据标准（复审 `PASS`/`Done Eligibility=YES`/`Allowed Status Transition=review -> done`）。review 阶段无需关闭。
- **判定**：非阻断，保持 `OPEN`。done-registration 阶段登记本复审为证据标准。
- **台账建议更新**：在 `phase-issue-ledger.md` §4 追加：`2026-07-08 20:18 | PHASE-ISSUE-001 | 6-9-skill-content-story-card-v1 | code review | OPEN -> OPEN`（PROCESS-GATE-ALL，证据标准已登记，非阻断），引用本复审报告。

### 其他台账问题

- `PHASE-ISSUE-029`（`runtime/fake-harness-ui-polish-follow-up`，`OPEN`）：与 6-9 无归属或技术交集（`phase-issue-ledger.md:54`），`OUT_OF_SCOPE`，不要求 6-9 修。
- `PHASE-ISSUE-002~015, 017~028`：均归属其他 Story 且状态 `RESOLVED`/`TRANSFERRED`（`phase-issue-ledger.md:27-53`），不归属 6-9，`OUT_OF_SCOPE`。

---

## Required Fixes

给修复代理的最小修复清单（本次审计 `Verdict:PASS`，以下为 done-registration 阶段须执行的收尾项，非实现缺陷修复）：

1. **（P2-1，`fix-during-status-registration`）** 同步 `story-index.md`：将 `6-9` 状态由 `ready-for-dev` 更新为 `done`（done-registration 后），总览计数同步（`review` 减 1、`done` 加 1），可立即执行列移除 6-9，并在 §5/§6 追加 6-9 `review -> done` 登记行（参照 6-7/6-8 先例，`story-index.md:131-132,144-145`）。
2. **（P2-3，`fix-during-status-registration`）** 提交 6-9 实现文件（`skill_content/story_card_v1/` 6 文件 + `tests/test_skill_content_story_card.py`）与 Story/sprint-status 编辑，commit message 沿用 `story(6-9-skill-content-story-card-v1): implement reviewed changes` 先例，并在 done-registration 报告引用 commit SHA。
3. **（P2-2，`fix-before-integration`）** 不在 6-9 范围内修复；登记到 3-7 真实模型切换/集成任务，确保 3-7 fake 扁平输出对齐 6-9 嵌套 schema（尤其 `unreviewed` 恒真、`candidate_id`/`card_id`/`source_session_id`/`question_id` 字段），由 `PHASE-ISSUE-016` 阻断规则在 3-7 真实模型切换 done 时把关。
4. **（P2-4，`defer`）** 可选：后续 Wave 收尾时在 `tests/test_skill_content_story_card.py` 补 `minItems`/`additionalProperties` 直接断言（与 6-7/6-8 一致性可一并处理）；非阻塞。

无 P0/P1 修复项。

---

## Status Registration Handoff

- **Story Key：6-9-skill-content-story-card-v1**
- **Review Verdict：PASS**
- **Done Eligibility：YES**
- **P0 Count：0**
- **P1 Count：0**
- **P2 Count：4**
- **P2 Disposition Summary**：
  - P2-1 story-index.md 快照滞后 -> `fix-during-status-registration`（不阻塞 done）
  - P2-2 3-7 fake 扁平形态对齐 6-9 嵌套 schema -> `fix-before-integration`（不阻塞 6-9 done，由 PHASE-ISSUE-016 在 3-7 真实模型切换把关）
  - P2-3 6-9 实现文件未提交 -> `fix-during-status-registration`（不阻塞 done）
  - P2-4 schema 约束测试非穷尽 -> `defer`（不阻塞 done）
- **Blocking Codes：无**
- **Allowed Status Transition：review -> done**

> 依据：`Verdict:PASS` 且 `Done Eligibility:YES` 且 `P0 Count:0` 且 `P1 Count:0`，所有 P2 已登记且分类（含两条 `fix-during-status-registration` 不阻塞 done、一条 `fix-before-integration` 不影响 6-9 done、一条 `defer`），测试证据完整（6/6 聚焦 + 301/301 全量 + `contracts.validate ok=true` + compileall 通过），控制边界 FA-INV-01~10 无违反，状态一致（Story 正文 / sprint-status / Dev Agent Record / File List 一致；story-index 滞后已分类为 `fix-during-status-registration`）。
>
> done-registration 阶段须：(a) 提交代码并引用 commit SHA；(b) 同步 `story-index.md`；(c) 在 `phase-issue-ledger.md` 将 `PHASE-ISSUE-016` 由 `RESOLVED_PENDING_REVIEW` 关闭为 `RESOLVED`、`PHASE-ISSUE-001` 登记证据标准保持 `OPEN`；(d) 不得推进或解锁 `3-8`，不得把 `3-7` 真实模型切换标为完成。

---

## Files Read（审计实际读取文件）

权威输入：
1. `_bmad-output/implementation-artifacts/stories/6-9-skill-content-story-card-v1.md`
2. `_bmad-output/implementation-artifacts/sprint-status.yaml`
3. `_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md`（含续页）
4. `_bmad-output/implementation-artifacts/stories/story-index.md`
5. `_bmad-output/implementation-artifacts/audits/preflight/6-9-skill-content-story-card-v1-preflight-20260708-1928.md`
6. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md`（§3.2 100-117、§5 240-260）

实现/测试产物（File List 全量）：
7. `superinterviewer/skills/fixtures/skill_content/story_card_v1/prompt_template.md`
8. `superinterviewer/skills/fixtures/skill_content/story_card_v1/output_schema.json`
9. `superinterviewer/skills/fixtures/skill_content/story_card_v1/success_example_new.json`
10. `superinterviewer/skills/fixtures/skill_content/story_card_v1/success_example_merge.json`
11. `superinterviewer/skills/fixtures/skill_content/story_card_v1/failure_example_unreviewed_missing.json`
12. `superinterviewer/skills/fixtures/skill_content/story_card_v1/contract.json`
13. `tests/test_skill_content_story_card.py`

前置接口与对照产物：
14. `superinterviewer/skills/loader.py`
15. `superinterviewer/skills/enforcement.py`
16. `superinterviewer/skills/fixtures/reviewer_requirements/story_card.json`
17. `superinterviewer/skills/fixtures/reviewer_requirements/cases/story_card_pass.json`
18. `superinterviewer/skills/fixtures/reviewer_requirements/cases/story_card_block_missing_unreviewed_flag.json`
19. `superinterviewer/skills/fixtures/skill_content/report_generation_v1/contract.json`（6-8 先例对照）

实测命令：
- `python -B -m unittest tests.test_skill_content_story_card -v` -> 6/6 OK
- `python -B -m superinterviewer.contracts.validate` -> `ok:true`
- `python -B -m compileall -q superinterviewer tests/test_skill_content_story_card.py` -> 通过
- `python -B -m unittest discover -s tests -p "test_*.py"` -> 301/301 OK
- `git status`/`git log`（确认 6-9 文件 untracked、基线 `318f594`、分支 `codex-1-5-real-eventstore-regression`）
