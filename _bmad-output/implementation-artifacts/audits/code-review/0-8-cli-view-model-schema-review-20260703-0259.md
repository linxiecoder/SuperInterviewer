# Story 0-8 CliViewModel 结构定义代码审计报告

审计时间：2026-07-03 02:59（Asia/Shanghai）

审计对象：`0-8-cli-view-model-schema`

审计模式：`bmad-code-review` 严格只读审计。除本报告外，未修改 Story、`sprint-status.yaml`、`story-index.md`、实现文件或测试文件。

## Verdict：CHANGES_REQUESTED

发现 0 个 P0、2 个 P1、1 个 P2。按硬性判定规则，有任何 P1 时不得给出 `PASS`，本次结论为 `CHANGES_REQUESTED`。

## Done Eligibility：NO

当前不具备登记 `done` 资格。两个 P1 均会让无效 `CliViewModel` 通过最小校验入口，违反 Story Acceptance Criteria（验收标准）和前置契约复用要求。

## Done Blockers：P1_SOURCE_REF_VALIDATOR_INCOMPLETE, P1_NEXT_ACTIONS_ENUM_TOO_BROAD

- `P1_SOURCE_REF_VALIDATOR_INCOMPLETE`
- `P1_NEXT_ACTIONS_ENUM_TOO_BROAD`

## P0：必须阻塞 done 的问题

无。

## P1：必须修复后才能 done 的问题

1. `P1_SOURCE_REF_VALIDATOR_INCOMPLETE`：`validate_cli_view_model()` 未校验 `SourceRef` 结构，只校验 `source_refs` 是 list。
   - 影响 AC：AC #14、AC #20、前置 0-1 接口匹配。
   - Story 要求 `source_refs` 为 `list[SourceRef]` 并复用 0-1：`_bmad-output/implementation-artifacts/stories/0-8-cli-view-model-schema.md:34`。
   - 0-1 的 `SourceRef` 要求 `source_type/source_id/path/span/summary` 等字段：`superinterviewer/contracts/common_types.schema.json:31`、`superinterviewer/contracts/common_types.schema.json:34`、`superinterviewer/contracts/common_types.schema.json:42`、`superinterviewer/contracts/common_types.schema.json:56`、`superinterviewer/contracts/common_types.schema.json:64`、`superinterviewer/contracts/common_types.schema.json:82`。
   - 当前 schema 只在 JSON Schema（结构定义）层声明 `$ref`：`superinterviewer/contracts/cli_view_model.schema.json:128`、`superinterviewer/contracts/cli_view_model.schema.json:131`、`superinterviewer/contracts/cli_view_model.schema.json:242`、`superinterviewer/contracts/cli_view_model.schema.json:245`、`superinterviewer/contracts/cli_view_model.schema.json:275`、`superinterviewer/contracts/cli_view_model.schema.json:278`。
   - 当前 Python validator（校验器）只检查 `source_refs` 是否为 list：`superinterviewer/contracts/cli_view_model_validate.py:120`、`superinterviewer/contracts/cli_view_model_validate.py:121`、`superinterviewer/contracts/cli_view_model_validate.py:122`、`superinterviewer/contracts/cli_view_model_validate.py:123`。
   - 入口测试只断言 `$ref` 字符串，未覆盖畸形 `SourceRef` 失败样例：`tests/test_cli_view_model_contract.py:118`、`tests/test_cli_view_model_contract.py:128`、`tests/test_cli_view_model_contract.py:139`、`tests/test_cli_view_model_contract.py:198`、`tests/test_cli_view_model_contract.py:202`、`tests/test_cli_view_model_contract.py:209`。
   - 本次只读探针确认 `source_refs=[{"source_type":"resume"}]` 会返回 `[]`，即被当成合法；对应缺口位置为 `superinterviewer/contracts/cli_view_model_validate.py:120`。

2. `P1_NEXT_ACTIONS_ENUM_TOO_BROAD`：`next_actions[].action` 允许全部 13 个 `allowed_actions`，未限制为 FR-9 的四类下一步动作。
   - 影响 AC：AC #10、AC #20。
   - Story AC #10 明确 `next_actions` 来源 FR-9 四类动作候选：`_bmad-output/implementation-artifacts/stories/0-8-cli-view-model-schema.md:30`。
   - PRD FR-9 明确四类动作是选择考点继续模拟、结束、继续追问、重复回答：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/prd-rewritten-v2.1.md:203`、`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/prd-rewritten-v2.1.md:205`。
   - 权威执行设计同样说 `next_actions[]` 来自 FR-9 四类动作候选：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md:527`。
   - 当前 schema 的 `NextAction.action` 复用 13 个动作全集，包含 `generate_report`、`deposit_story`、`view_report` 等非 FR-9 下一步动作：`superinterviewer/contracts/cli_view_model.schema.json:350`、`superinterviewer/contracts/cli_view_model.schema.json:364`。
   - 当前 validator 对 `next_actions` 也复用 `ALLOWED_ACTIONS` 13 值全集：`superinterviewer/contracts/cli_view_model_validate.py:15`、`superinterviewer/contracts/cli_view_model_validate.py:220`、`superinterviewer/contracts/cli_view_model_validate.py:232`、`superinterviewer/contracts/cli_view_model_validate.py:233`。
   - 当前测试只验证 `allowed_actions` 13 值全集，未验证 `next_actions` 的 FR-9 四值边界：`tests/test_cli_view_model_contract.py:37`、`tests/test_cli_view_model_contract.py:141`、`tests/test_cli_view_model_contract.py:152`、`tests/test_cli_view_model_contract.py:211`、`tests/test_cli_view_model_contract.py:227`、`tests/test_cli_view_model_contract.py:232`。
   - 本次只读探针确认 `next_actions=[{"action":"generate_report","reason":"probe"}]` 会返回 `[]`，即被当成合法；对应缺口位置为 `superinterviewer/contracts/cli_view_model_validate.py:232`。

## P2：可后续处理但需记录的问题

1. `P2_STORY_INDEX_E00_STATUS_DRIFT`：`story-index.md` 的 E-00 状态快照滞后，不只是当前 0-8 行滞后。
   - 当前 Story 正文为 `review`：`_bmad-output/implementation-artifacts/stories/0-8-cli-view-model-schema.md:7`。
   - `sprint-status.yaml` 中 0-8 也为 `review`：`_bmad-output/implementation-artifacts/sprint-status.yaml:35`。
   - `story-index.md` 中 0-8 仍为 `ready-for-dev`：`_bmad-output/implementation-artifacts/stories/story-index.md:36`。
   - 同一索引还把 0-1、0-3 标为 `ready-for-dev`：`_bmad-output/implementation-artifacts/stories/story-index.md:29`、`_bmad-output/implementation-artifacts/stories/story-index.md:31`。
   - 但 `sprint-status.yaml` 中 0-1、0-3、0-7 均为 `done`：`_bmad-output/implementation-artifacts/sprint-status.yaml:28`、`_bmad-output/implementation-artifacts/sprint-status.yaml:30`、`_bmad-output/implementation-artifacts/sprint-status.yaml:34`。

## P2 Disposition：逐条列出每个 P2 的处理结论

| P2 | Disposition | 处理结论 |
| --- | --- | --- |
| `P2_STORY_INDEX_E00_STATUS_DRIFT` | `fix-before-next-story` | 当前 P1 已阻塞 `done`，无法进入本轮 status registration（状态登记）。且该索引漂移覆盖 0-1、0-3、0-8 等 E-00 状态，可能误导下一 Story preflight（开工预检）；修复应在下一 Story 开工前完成，或在后续复审 PASS 后的状态登记中一次性刷新 E-00 索引并回读校验。 |

## AC Trace Matrix：每条 AC 对应代码、测试、证据

| AC | 结论 | 代码 / 文档证据 | 测试 / 校验证据 |
| --- | --- | --- | --- |
| AC #1 `schema_version` 固定 | PASS | `superinterviewer/contracts/cli_view_model.schema.json:43`；`superinterviewer/contracts/cli_view_model_validate.py:259` | `tests/test_cli_view_model_contract.py:109`、`tests/test_cli_view_model_contract.py:110` |
| AC #2 `session_id` string/null | PASS | `superinterviewer/contracts/cli_view_model.schema.json:46`；`superinterviewer/contracts/cli_view_model_validate.py:267` | `tests/test_cli_view_model_contract.py:101`、`tests/test_cli_view_model_contract.py:109` |
| AC #3 `lifecycle_state` enum/null | PASS | `superinterviewer/contracts/cli_view_model.schema.json:52`；`superinterviewer/contracts/cli_view_model_validate.py:30`、`superinterviewer/contracts/cli_view_model_validate.py:261` | `tests/test_cli_view_model_contract.py:111`、`tests/test_cli_view_model_contract.py:113`、`tests/test_cli_view_model_contract.py:193` |
| AC #4 `blocking_issue` null/fact_conflict | PASS | `superinterviewer/contracts/cli_view_model.schema.json:65`；`superinterviewer/contracts/cli_view_model_validate.py:31`、`superinterviewer/contracts/cli_view_model_validate.py:263` | `tests/test_cli_view_model_contract.py:115`、`tests/test_cli_view_model_contract.py:167`、`tests/test_cli_view_model_contract.py:228` |
| AC #5 `state_decision` 三态 | PASS | `superinterviewer/contracts/cli_view_model.schema.json:72`；`superinterviewer/contracts/cli_view_model_validate.py:32`、`superinterviewer/contracts/cli_view_model_validate.py:265` | `tests/test_cli_view_model_contract.py:116` |
| AC #6 `allowed_actions` 对象结构 | PASS | `superinterviewer/contracts/cli_view_model.schema.json:80`、`superinterviewer/contracts/cli_view_model.schema.json:171`、`superinterviewer/contracts/cli_view_model.schema.json:174`；`superinterviewer/contracts/cli_view_model_validate.py:126`、`superinterviewer/contracts/cli_view_model_validate.py:137` | `tests/test_cli_view_model_contract.py:141`、`tests/test_cli_view_model_contract.py:151` |
| AC #7 `current_question` 六字段 | PASS | `superinterviewer/contracts/cli_view_model.schema.json:86`、`superinterviewer/contracts/cli_view_model.schema.json:210`、`superinterviewer/contracts/cli_view_model.schema.json:213`；`superinterviewer/contracts/cli_view_model_validate.py:148`、`superinterviewer/contracts/cli_view_model_validate.py:154` | `tests/test_cli_view_model_contract.py:118`、`tests/test_cli_view_model_contract.py:131`、`tests/test_cli_view_model_contract.py:133` |
| AC #8 `feedback_summary` 结构 | PASS | `superinterviewer/contracts/cli_view_model.schema.json:96`、`superinterviewer/contracts/cli_view_model.schema.json:250`、`superinterviewer/contracts/cli_view_model.schema.json:253`；`superinterviewer/contracts/cli_view_model_validate.py:200`、`superinterviewer/contracts/cli_view_model_validate.py:206` | `tests/test_cli_view_model_contract.py:118`、`tests/test_cli_view_model_contract.py:135` |
| AC #9 `feedback_summary.score.training_disclaimer` | PASS | `superinterviewer/contracts/cli_view_model.schema.json:283`、`superinterviewer/contracts/cli_view_model.schema.json:286`、`superinterviewer/contracts/cli_view_model.schema.json:301`；`superinterviewer/contracts/cli_view_model_validate.py:179`、`superinterviewer/contracts/cli_view_model_validate.py:183`、`superinterviewer/contracts/cli_view_model_validate.py:195` | `tests/test_cli_view_model_contract.py:136`、`tests/test_cli_view_model_contract.py:137`、`tests/test_cli_view_model_contract.py:194`、`tests/test_cli_view_model_contract.py:232` |
| AC #10 `next_actions` 来自 FR-9 四类候选 | FAIL | Story 与权威来源要求四类候选：`_bmad-output/implementation-artifacts/stories/0-8-cli-view-model-schema.md:30`、`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/prd-rewritten-v2.1.md:203`、`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/prd-rewritten-v2.1.md:205`、`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md:527`；实现却复用 13 值全集：`superinterviewer/contracts/cli_view_model.schema.json:350`、`superinterviewer/contracts/cli_view_model_validate.py:232` | 缺少拒绝 `generate_report` 等非 FR-9 `next_actions` 的测试；现有入口只覆盖固定 fixtures：`tests/test_cli_view_model_contract.py:211`、`tests/test_cli_view_model_contract.py:227`、`tests/test_cli_view_model_contract.py:232` |
| AC #11 `report_path` string/null | PASS | `superinterviewer/contracts/cli_view_model.schema.json:112`；`superinterviewer/contracts/cli_view_model_validate.py:267` | `tests/test_cli_view_model_contract.py:101`、`tests/test_cli_view_model_contract.py:109` |
| AC #12 `story_deposit_summary` 三字段 | PASS | `superinterviewer/contracts/cli_view_model.schema.json:118`、`superinterviewer/contracts/cli_view_model.schema.json:388`、`superinterviewer/contracts/cli_view_model.schema.json:391`；`superinterviewer/contracts/cli_view_model_validate.py:238`、`superinterviewer/contracts/cli_view_model_validate.py:242` | `tests/test_cli_view_model_contract.py:118`、`tests/test_cli_view_model_contract.py:138`、`tests/test_cli_view_model_contract.py:166`、`tests/test_cli_view_model_contract.py:177` |
| AC #13 `message` string/null 且无隐藏思维链 | PASS | `superinterviewer/contracts/cli_view_model.schema.json:121`；`superinterviewer/contracts/cli_view_model_validate.py:33`、`superinterviewer/contracts/cli_view_model_validate.py:77`、`superinterviewer/contracts/cli_view_model_validate.py:267` | `tests/test_cli_view_model_contract.py:154`、`tests/test_cli_view_model_contract.py:155`、`tests/test_cli_view_model_contract.py:192` |
| AC #14 `source_refs` list[SourceRef] | FAIL | schema `$ref` 正确：`superinterviewer/contracts/cli_view_model.schema.json:128`、`superinterviewer/contracts/cli_view_model.schema.json:131`；0-1 SourceRef 定义存在：`superinterviewer/contracts/common_types.schema.json:31`、`superinterviewer/contracts/common_types.schema.json:34`；但 validator 只检查 list：`superinterviewer/contracts/cli_view_model_validate.py:120`、`superinterviewer/contracts/cli_view_model_validate.py:123` | 测试只断言 `$ref`，没有畸形 `SourceRef` 失败路径：`tests/test_cli_view_model_contract.py:139`、`tests/test_cli_view_model_contract.py:198`、`tests/test_cli_view_model_contract.py:209` |
| AC #15 `privacy_summary` string | PASS | `superinterviewer/contracts/cli_view_model.schema.json:134`；`superinterviewer/contracts/cli_view_model_validate.py:270`、`superinterviewer/contracts/cli_view_model_validate.py:271` | `tests/test_cli_view_model_contract.py:101`、`tests/test_cli_view_model_contract.py:109` |
| AC #16 `allowed_actions[].action` 13 值全集 | PASS | Story 13 值全集：`_bmad-output/implementation-artifacts/stories/0-8-cli-view-model-schema.md:39`；schema 枚举：`superinterviewer/contracts/cli_view_model.schema.json:183`；validator 枚举：`superinterviewer/contracts/cli_view_model_validate.py:15` | `tests/test_cli_view_model_contract.py:37`、`tests/test_cli_view_model_contract.py:141`、`tests/test_cli_view_model_contract.py:152`、`tests/test_cli_view_model_contract.py:191` |
| AC #17 `allowed_actions` 状态感知说明 | PASS | `superinterviewer/contracts/cli_view_model.schema.json:6`；Story 明确不实现 StateGuard：`_bmad-output/implementation-artifacts/stories/0-8-cli-view-model-schema.md:56`、`_bmad-output/implementation-artifacts/stories/0-8-cli-view-model-schema.md:179` | `tests/test_cli_view_model_contract.py:153`、`tests/test_cli_view_model_contract.py:167`、`tests/test_cli_view_model_contract.py:178`、`tests/test_cli_view_model_contract.py:179` |
| AC #18 禁止字段全集 | PASS | schema 声明 7 项禁止内容：`superinterviewer/contracts/cli_view_model.schema.json:8`、`superinterviewer/contracts/cli_view_model.schema.json:9`、`superinterviewer/contracts/cli_view_model.schema.json:10`、`superinterviewer/contracts/cli_view_model.schema.json:11`、`superinterviewer/contracts/cli_view_model.schema.json:12`；validator 递归拒绝结构化字段：`superinterviewer/contracts/cli_view_model_validate.py:33`、`superinterviewer/contracts/cli_view_model_validate.py:77`、`superinterviewer/contracts/cli_view_model_validate.py:83` | `tests/test_cli_view_model_contract.py:154`、`tests/test_cli_view_model_contract.py:155`、`tests/test_cli_view_model_contract.py:192`；本次嵌套禁止字段探针命中 `current_question.event_type is not allowed` 与 `feedback_summary.hidden_chain_of_thought is not allowed` |
| AC #19 成功/失败 fixtures | PASS | File List：`_bmad-output/implementation-artifacts/stories/0-8-cli-view-model-schema.md:265`、`_bmad-output/implementation-artifacts/stories/0-8-cli-view-model-schema.md:270`；fixture 目录实际包含 2 成功、4 失败 | `tests/test_cli_view_model_contract.py:161`、`tests/test_cli_view_model_contract.py:174`、`tests/test_cli_view_model_contract.py:182`、`tests/test_cli_view_model_contract.py:190`、`tests/test_cli_view_model_contract.py:227`、`tests/test_cli_view_model_contract.py:232` |
| AC #20 最小校验入口 | FAIL | `validate.py` 已注册 `cli_view_model`：`superinterviewer/contracts/validate.py:15`、`superinterviewer/contracts/validate.py:59`、`superinterviewer/contracts/validate.py:100`、`superinterviewer/contracts/validate.py:105`、`superinterviewer/contracts/validate.py:143`；但入口依赖的 validator 未覆盖 AC #10、AC #14：`superinterviewer/contracts/cli_view_model_validate.py:120`、`superinterviewer/contracts/cli_view_model_validate.py:232` | 固定 fixtures 通过不代表边界完整；本次两个负向探针均返回 `[]`，对应 `superinterviewer/contracts/cli_view_model_validate.py:120` 与 `superinterviewer/contracts/cli_view_model_validate.py:232` |
| AC #21 不改 CLI/runtime 可执行逻辑 | PASS | Story 限制：`_bmad-output/implementation-artifacts/stories/0-8-cli-view-model-schema.md:79`、`_bmad-output/implementation-artifacts/stories/0-8-cli-view-model-schema.md:173`、`_bmad-output/implementation-artifacts/stories/0-8-cli-view-model-schema.md:179`；File List 仅为 contracts/fixtures/tests：`_bmad-output/implementation-artifacts/stories/0-8-cli-view-model-schema.md:262`、`_bmad-output/implementation-artifacts/stories/0-8-cli-view-model-schema.md:271` | `git status --short` 显示 0-8 新增/修改集中在 contracts、fixtures、tests 与 Story/status；无 `cli/`、`runtime/` 产物 |

## Boundary Check：逐条核对控制边界

| 边界 | 结论 | 证据 |
| --- | --- | --- |
| FA-INV-01 Runtime 是唯一 CONTROL_PLANE（控制面） | PASS | 架构不变量：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:251`；本 Story 控制边界为 CONTRACT_LAYER：`_bmad-output/implementation-artifacts/stories/0-8-cli-view-model-schema.md:108` |
| FA-INV-02 Runtime 是唯一 STATE OWNER（状态所有者） | PASS | `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:252`；本实现只声明 schema 与 validator：`_bmad-output/implementation-artifacts/stories/0-8-cli-view-model-schema.md:108` |
| FA-INV-03 Runtime 是唯一 FLOW OWNER（流程所有者） | PASS | `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:253`；schema 说明 `allowed_actions` 只表达 StateGuard 过滤后的子集，不实现过滤：`superinterviewer/contracts/cli_view_model.schema.json:6` |
| FA-INV-04 Agent Layer 只拥有 EXECUTION（执行） | PASS | `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:254`；File List 无 `agents/`：`_bmad-output/implementation-artifacts/stories/0-8-cli-view-model-schema.md:258` |
| FA-INV-05 Tool Router 只拥有 TOOL ACCESS（工具访问） | PASS | `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:255`；File List 无 `tools/`：`_bmad-output/implementation-artifacts/stories/0-8-cli-view-model-schema.md:258` |
| FA-INV-06 Memory Layer 只拥有 MEMORY（记忆） | PASS | `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:256`；File List 无 `storage/` 或 `context/`：`_bmad-output/implementation-artifacts/stories/0-8-cli-view-model-schema.md:258` |
| FA-INV-07 Policy 由 Runtime 强制执行 | PASS | `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:257`；本 Story 只声明契约，不实现 Runtime policy：`_bmad-output/implementation-artifacts/stories/0-8-cli-view-model-schema.md:108` |
| FA-INV-08 框架输出先降级再经 Runtime 决策 | PASS | `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:258`；本 Story 引用 ReviewResult 语义但不直接携带 `decision`：`_bmad-output/implementation-artifacts/stories/0-8-cli-view-model-schema.md:185` |
| FA-INV-09 `events.jsonl` 是事实源，`state.json` 是可重建快照 | PASS | `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:259`；本 Story 禁止实现 EventStore / Runtime：`_bmad-output/implementation-artifacts/stories/0-8-cli-view-model-schema.md:173` |
| FA-INV-10 `blocking_issue=fact_conflict` 不是第四种生命周期状态 | PASS | `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:260`；schema 声明 `blocking_issue` 为正交阻塞标记：`superinterviewer/contracts/cli_view_model.schema.json:65`、`superinterviewer/contracts/cli_view_model.schema.json:70` |

## Test Evidence：列出测试命令和结果

| 命令 / 检查 | 结果 |
| --- | --- |
| `python -B -m unittest tests.test_cli_view_model_contract` | PASS；7 tests OK。覆盖入口：`tests/test_cli_view_model_contract.py:100`、`tests/test_cli_view_model_contract.py:160`、`tests/test_cli_view_model_contract.py:197` |
| `python -B superinterviewer\contracts\validate.py` | PASS；输出 `ok: true`，0-8 的 2 个成功 fixture accepted、4 个失败 fixture rejected。入口证据：`superinterviewer/contracts/validate.py:100`、`superinterviewer/contracts/validate.py:105`、`superinterviewer/contracts/validate.py:182` |
| `python -B -m unittest tests.test_tool_contract tests.test_skill_contract_validation tests.test_review_result_contract tests.test_cli_view_model_contract` | PASS；23 tests OK。回归入口证据：`tests/test_cli_view_model_contract.py:211` |
| `python -B -m unittest discover` | PASS；59 tests OK。 |
| `python -B -m json.tool superinterviewer\contracts\cli_view_model.schema.json` | PASS；schema 可解析。文件证据：`superinterviewer/contracts/cli_view_model.schema.json:1` |
| `python -B -m compileall superinterviewer tests -q` | PASS；退出码 0。 |
| `git diff --check` | PASS；退出码 0；仅输出既有 LF/CRLF 工作树提示，涉及 `_bmad-output/implementation-artifacts/sprint-status.yaml` 与多个 Story 文件。 |
| LSP diagnostics on `superinterviewer/contracts/cli_view_model_validate.py` | PASS；No diagnostics found。文件证据：`superinterviewer/contracts/cli_view_model_validate.py:1` |
| LSP diagnostics on `tests/test_cli_view_model_contract.py` | PASS；No diagnostics found。文件证据：`tests/test_cli_view_model_contract.py:1` |
| LSP diagnostics on `superinterviewer/contracts/validate.py` | PASS；No diagnostics found。文件证据：`superinterviewer/contracts/validate.py:1` |
| 负向探针：畸形 `SourceRef` | FAIL as expected for audit；当前 validator 返回 `[]`，证明 P1 成立。缺口证据：`superinterviewer/contracts/cli_view_model_validate.py:120`、`tests/test_cli_view_model_contract.py:139` |
| 负向探针：`next_actions.action=generate_report` | FAIL as expected for audit；当前 validator 返回 `[]`，证明 P1 成立。缺口证据：`superinterviewer/contracts/cli_view_model_validate.py:232`、`superinterviewer/contracts/cli_view_model.schema.json:364` |

## Status Consistency：Story 状态、sprint-status、Dev Agent Record、File List、story-index 一致性

| 项 | 结论 | 证据 |
| --- | --- | --- |
| Story 状态 | PASS | `_bmad-output/implementation-artifacts/stories/0-8-cli-view-model-schema.md:7` 为 `review` |
| sprint-status 状态 | PASS | `_bmad-output/implementation-artifacts/sprint-status.yaml:35` 为 `review` |
| Dev Agent Record | PASS | Debug Log References 存在：`_bmad-output/implementation-artifacts/stories/0-8-cli-view-model-schema.md:230`；Completion Notes 存在：`_bmad-output/implementation-artifacts/stories/0-8-cli-view-model-schema.md:246` |
| File List | PASS | File List 覆盖 Story、sprint-status、schema、validator、fixtures、测试：`_bmad-output/implementation-artifacts/stories/0-8-cli-view-model-schema.md:258`、`_bmad-output/implementation-artifacts/stories/0-8-cli-view-model-schema.md:262`、`_bmad-output/implementation-artifacts/stories/0-8-cli-view-model-schema.md:271` |
| 前置 0-1 | PASS | Story 为 `done`：`_bmad-output/implementation-artifacts/stories/0-1-common-types-and-command-contracts.md:7`；sprint 为 `done`：`_bmad-output/implementation-artifacts/sprint-status.yaml:28`；done registration 为 `DONE_REGISTERED`：`_bmad-output/implementation-artifacts/audits/status/0-1-common-types-and-command-contracts-done-registration-20260702-1652.md:5`、`_bmad-output/implementation-artifacts/audits/status/0-1-common-types-and-command-contracts-done-registration-20260702-1652.md:15` |
| 前置 0-3 | PASS | Story 为 `done`：`_bmad-output/implementation-artifacts/stories/0-3-session-state-schema.md:7`；sprint 为 `done`：`_bmad-output/implementation-artifacts/sprint-status.yaml:30`；done registration 为 `DONE_REGISTERED`：`_bmad-output/implementation-artifacts/audits/status/0-3-session-state-schema-done-registration-20260702-2038.md:7`、`_bmad-output/implementation-artifacts/audits/status/0-3-session-state-schema-done-registration-20260702-2038.md:20` |
| 前置 0-7 | PASS | Story 为 `done`：`_bmad-output/implementation-artifacts/stories/0-7-review-result-schema.md:7`；sprint 为 `done`：`_bmad-output/implementation-artifacts/sprint-status.yaml:34`；复审 PASS：`_bmad-output/implementation-artifacts/audits/code-review/0-7-review-result-schema-re-review-20260703-0219.md:3`、`_bmad-output/implementation-artifacts/audits/code-review/0-7-review-result-schema-re-review-20260703-0219.md:7`；done registration 为 `DONE_REGISTERED`：`_bmad-output/implementation-artifacts/audits/status/0-7-review-result-schema-done-registration-20260703-0225.md:3`、`_bmad-output/implementation-artifacts/audits/status/0-7-review-result-schema-done-registration-20260703-0225.md:12` |
| story-index | P2 | `story-index.md` 中 0-8 仍为 `ready-for-dev`：`_bmad-output/implementation-artifacts/stories/story-index.md:36`；0-1、0-3 也仍为 `ready-for-dev`：`_bmad-output/implementation-artifacts/stories/story-index.md:29`、`_bmad-output/implementation-artifacts/stories/story-index.md:31` |

## Required Fixes：给修复代理的最小修复清单

1. 修复 `SourceRef` 校验复用。
   - 在 `superinterviewer/contracts/cli_view_model_validate.py` 中实现或复用 0-1 的 `SourceRef` 字段校验，至少覆盖 `source_type/source_id/path/span.start/span.end/summary` 和 `source_type` 九值枚举。
   - 校验范围必须覆盖顶层 `source_refs`、`current_question.source_refs`、`feedback_summary.source_refs`。
   - 添加失败 fixture，例如 `invalid_source_ref_missing_summary.json` 或等价样例，并在 `superinterviewer/contracts/validate.py` 中登记 expected rejected。
   - 添加单测，确保畸形 `SourceRef` 不能再返回 `[]`。

2. 修复 `next_actions` 的 FR-9 四值边界。
   - 在 schema 与 validator 中为 `next_actions[].action` 单独定义 FR-9 集合：`follow_up`、`repeat_answer`、`select_coverage`、`end_session`。
   - 不要复用 `allowed_actions` 的 13 值全集；`allowed_actions` 是状态感知菜单动作全集，`next_actions` 是 FR-9 点评后的下一步动作候选。
   - 添加失败 fixture，例如 `invalid_next_action_generate_report.json`，并在入口和单测中断言 rejected。

3. 复跑目标与回归验证。
   - `python -B -m unittest tests.test_cli_view_model_contract`
   - `python -B superinterviewer\contracts\validate.py`
   - `python -B -m unittest tests.test_tool_contract tests.test_skill_contract_validation tests.test_review_result_contract tests.test_cli_view_model_contract`
   - `python -B -m unittest discover`
   - `python -B -m compileall superinterviewer tests -q`
   - `git diff --check`

4. 处理 P2。
   - 当前 P1 修复并复审 PASS 前，不执行 done registration。
   - 在下一 Story 开工前，或后续 0-8 状态登记阶段，刷新 `story-index.md` 的 E-00 状态快照，并回读确认 0-1、0-3、0-7、0-8 与 `sprint-status.yaml` 一致。

## Status Registration Handoff：给状态登记代理的结论

- Story Key：0-8-cli-view-model-schema
- Review Verdict：CHANGES_REQUESTED
- Done Eligibility：NO
- P0 Count：0
- P1 Count：2
- P2 Count：1
- P2 Disposition Summary：
  - `P2_STORY_INDEX_E00_STATUS_DRIFT`：`fix-before-next-story`
- Blocking Codes：P1_SOURCE_REF_VALIDATOR_INCOMPLETE, P1_NEXT_ACTIONS_ENUM_TOO_BROAD
- Allowed Status Transition：none
