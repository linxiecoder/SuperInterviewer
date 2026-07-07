# Story 0-7 ReviewResult 结构定义与三态决策代码审计报告

## Verdict：CHANGES_REQUESTED

存在 2 个 P1，必须修复并复审后才能登记 `done`。常规测试通过，但额外审计探针证明当前 schema（结构定义）和 validator stub（校验器桩）未能稳定校验权威裸 `ReviewResult` 契约对象。

## Done Eligibility：NO

原因：P1 Count 为 2，且阻塞码不为空。根据硬性判定规则，有任何 P1 时不得输出 `Done Eligibility：YES`。

## Done Blockers：P1_REVIEW_RESULT_SCHEMA_ROOT_MISMATCH, P1_REVIEW_RESULT_VALIDATOR_ALLOWS_EXTRA_FIELDS

## P0：必须阻塞 done 的问题

无。

## P1：必须修复后才能 done 的问题

| ID | 问题 | 证据 | 影响 |
| --- | --- | --- | --- |
| P1-1 | `review_result.schema.json` 的根对象不是权威裸 `ReviewResult`，而是要求外包一层 `review_result`。 | Story 要求为 `ReviewResult` 建立机器可校验 schema：`_bmad-output/implementation-artifacts/stories/0-7-review-result-schema.md:11`、`_bmad-output/implementation-artifacts/stories/0-7-review-result-schema.md:17`；权威示例是裸对象：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md:397`；当前 schema 顶层要求 `review_result`：`superinterviewer/contracts/review_result.schema.json:18`、`superinterviewer/contracts/review_result.schema.json:20`、`superinterviewer/contracts/review_result.schema.json:24`；成功 fixture 是裸对象：`superinterviewer/contracts/fixtures/review_result/accepted.json:2`。审计探针 `jsonschema.Draft202012Validator(schema).validate(accepted_fixture)` 失败，错误为缺少 `review_result` 且裸字段被判定为额外属性。 | 下游 `RuntimeValidationGate`、ReviewerAgent 或 Skill 若直接消费 `contracts/review_result.schema.json` 校验权威示例形状，会拒绝合法 `ReviewResult`；这破坏 E-00 共享契约的可用性。 |
| P1-2 | 自定义 `validate_review_result()` 不拒绝顶层额外字段，带 `event_type` 或 `state_change` 的 `ReviewResult` 仍被接受。 | schema 明确 `ReviewResult` 禁止额外字段：`superinterviewer/contracts/review_result.schema.json:62`、`superinterviewer/contracts/review_result.schema.json:63`；validator 只检查缺失字段、枚举、字符串/list/policy/hash，不检查 unknown fields：`superinterviewer/contracts/review_result_validate.py:94`、`superinterviewer/contracts/review_result_validate.py:98`、`superinterviewer/contracts/review_result_validate.py:109`；架构要求 Reviewer 不能提交：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md:159`；FA-INV-08 要求输出先降级为 `ReviewResult` 再经 Runtime 决策：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:258`。审计探针给 `accepted.json` 注入 `event_type` 或 `state_change` 后，`validate_review_result()` 返回 `[]`。 | 若 Runtime 后续复用该入口，带状态/事件意图的 payload 可能通过 contract validation（契约校验），削弱 `Reviewer cannot commit` 与 Runtime-only 决策边界。 |

## P2：可后续处理但需记录的问题

| ID | 问题 | 证据 | 影响 |
| --- | --- | --- | --- |
| P2-1 | `story-index.md` 仍显示 0-7 为 `ready-for-dev`，而 Story 正文与 `sprint-status.yaml` 均为 `review`。 | 索引自述只是索引和状态展示：`_bmad-output/implementation-artifacts/stories/story-index.md:3`、`_bmad-output/implementation-artifacts/stories/story-index.md:4`；索引中 0-7 为 `ready-for-dev`：`_bmad-output/implementation-artifacts/stories/story-index.md:35`；Story 正文为 `review`：`_bmad-output/implementation-artifacts/stories/0-7-review-result-schema.md:7`；sprint 状态为 `review`：`_bmad-output/implementation-artifacts/sprint-status.yaml:34`。 | 状态展示快照滞后；当前已有 P1 阻塞 done，因此本 P2 不改变结论。修复 P1 并复审 PASS 后，状态登记阶段可同步修复。 |

## P2 Disposition：逐条列出每个 P2 的处理结论

| ID | 分类 | 处理结论 |
| --- | --- | --- |
| P2-1 | fix-during-status-registration | 如果 P1 修复并复审 PASS，状态登记代理在执行 `review -> done` 时同步刷新 `story-index.md`；当前 P1 未清零前不允许状态流转。 |

## AC Trace Matrix：每条 AC 对应代码、测试、证据

| AC | 结论 | 代码证据 | 测试/审计证据 |
| --- | --- | --- | --- |
| AC #1 ReviewResult 字段 schema | FAIL | 字段在 `$defs.ReviewResult` 中存在：`superinterviewer/contracts/review_result.schema.json:61`、`superinterviewer/contracts/review_result.schema.json:64`；但 schema 根对象要求包装字段：`superinterviewer/contracts/review_result.schema.json:20`、`superinterviewer/contracts/review_result.schema.json:24`，与权威裸对象示例不一致：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md:397`。 | `tests/test_review_result_contract.py:96`、`tests/test_review_result_contract.py:99` 只检查 `$defs`；审计探针直接用 schema 校验 `accepted.json` 失败。 |
| AC #2 decision 三态枚举 | PARTIAL | schema 枚举为三态：`superinterviewer/contracts/review_result.schema.json:106`、`superinterviewer/contracts/review_result.schema.json:108`；validator 拒绝枚举外值：`superinterviewer/contracts/review_result_validate.py:101`、`superinterviewer/contracts/review_result_validate.py:102`。 | 失败 fixture 覆盖 `"rejected"`：`superinterviewer/contracts/fixtures/review_result/invalid_decision_rejected.json:10`；测试断言拒绝：`tests/test_review_result_contract.py:185`。但 schema 根形状导致裸 fixture 不是按 `decision` 原因被拒绝，见 P1-1。 |
| AC #3 policy_checks 六项布尔且无额外字段 | PASS | schema 六项必填：`superinterviewer/contracts/review_result.schema.json:32`、`superinterviewer/contracts/review_result.schema.json:38`；禁止额外字段：`superinterviewer/contracts/review_result.schema.json:31`；validator 对 policy unknown fields 报错：`superinterviewer/contracts/review_result_validate.py:72`、`superinterviewer/contracts/review_result_validate.py:75`。 | 缺少 `no_hidden_chain_of_thought` fixture：`superinterviewer/contracts/fixtures/review_result/missing_policy_no_hidden_chain_of_thought.json:13`、`superinterviewer/contracts/fixtures/review_result/missing_policy_no_hidden_chain_of_thought.json:24`；测试断言：`tests/test_review_result_contract.py:186`。 |
| AC #4 accepted_draft_hash 条件约束 | PASS | schema `string/null`：`superinterviewer/contracts/review_result.schema.json:129`、`superinterviewer/contracts/review_result.schema.json:133`；accepted 时非空字符串：`superinterviewer/contracts/review_result.schema.json:145`、`superinterviewer/contracts/review_result.schema.json:160`；validator 对 accepted null 报错：`superinterviewer/contracts/review_result_validate.py:82`、`superinterviewer/contracts/review_result_validate.py:87`。 | 失败 fixture：`superinterviewer/contracts/fixtures/review_result/accepted_null_hash.json:10`、`superinterviewer/contracts/fixtures/review_result/accepted_null_hash.json:21`；测试断言：`tests/test_review_result_contract.py:187`。 |
| AC #5 audit_summary 隐藏思维链约束 | PASS | schema 描述写明不得包含隐藏思维链：`superinterviewer/contracts/review_result.schema.json:135`、`superinterviewer/contracts/review_result.schema.json:138`。 | 测试断言描述包含该约束：`tests/test_review_result_contract.py:146`。 |
| AC #6 三态 Runtime 行为语义文档化 | PASS | schema `x-runtime-behavior` 覆盖三态：`superinterviewer/contracts/review_result.schema.json:6`、`superinterviewer/contracts/review_result.schema.json:9`；Story 要求对应三态行为：`_bmad-output/implementation-artifacts/stories/0-7-review-result-schema.md:23`、`_bmad-output/implementation-artifacts/stories/0-7-review-result-schema.md:26`。 | 测试断言三态行为文本：`tests/test_review_result_contract.py:143`、`tests/test_review_result_contract.py:145`。 |
| AC #7 不重新发明 ID 格式 | PASS | ID 字段只声明字符串和非空，无 pattern：`superinterviewer/contracts/review_result.schema.json:83`、`superinterviewer/contracts/review_result.schema.json:97`；Story 要求复用 0-1，不重新定义：`_bmad-output/implementation-artifacts/stories/0-7-review-result-schema.md:28`。 | 测试断言 ID 字段不含 pattern：`tests/test_review_result_contract.py:110`、`tests/test_review_result_contract.py:111`。 |
| AC #8 成功与失败 fixtures | PASS | 6 个 ReviewResult fixture 均存在：`_bmad-output/implementation-artifacts/stories/0-7-review-result-schema.md:166`、`_bmad-output/implementation-artifacts/stories/0-7-review-result-schema.md:171`；成功 fixture 为 accepted 且 hash 非空：`superinterviewer/contracts/fixtures/review_result/accepted.json:8`、`superinterviewer/contracts/fixtures/review_result/accepted.json:19`；三态合法 fixture 存在：`superinterviewer/contracts/fixtures/review_result/retryable_error.json:8`、`superinterviewer/contracts/fixtures/review_result/blocking_error.json:8`。 | 测试覆盖三态成功与三类失败：`tests/test_review_result_contract.py:150`、`tests/test_review_result_contract.py:187`。 |
| AC #9 最小校验入口 | PARTIAL | 总入口注册 ReviewResult fixtures：`superinterviewer/contracts/validate.py:89`、`superinterviewer/contracts/validate.py:94`；分发到 `validate_review_result`：`superinterviewer/contracts/validate.py:129`、`superinterviewer/contracts/validate.py:130`。 | 指定 fixture 路径全部通过：`tests/test_review_result_contract.py:217`、`tests/test_review_result_contract.py:222`；但 validator 允许顶层额外字段：`superinterviewer/contracts/review_result_validate.py:94`、`superinterviewer/contracts/review_result_validate.py:109`，见 P1-2。 |
| AC #10 不修改 runtime/agents 可执行逻辑 | PASS | Story 限定范围：`_bmad-output/implementation-artifacts/stories/0-7-review-result-schema.md:35`；File List 只列 Story、sprint、contracts、fixtures、tests：`_bmad-output/implementation-artifacts/stories/0-7-review-result-schema.md:160`、`_bmad-output/implementation-artifacts/stories/0-7-review-result-schema.md:172`。 | `git status --short -- superinterviewer\runtime superinterviewer\agents superinterviewer\tools superinterviewer\storage superinterviewer\skills runtime agents tools storage skills` 无输出；`git diff --name-only ... -- runtime/agents/tools/storage/skills` 无输出。 |

## Boundary Check：逐条核对控制边界

| 边界 | 结论 | 证据 |
| --- | --- | --- |
| FA-INV-01 Runtime 是唯一 CONTROL_PLANE | PASS | `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:251`；本 Story 只声明契约：`_bmad-output/implementation-artifacts/stories/0-7-review-result-schema.md:64`。 |
| FA-INV-02 Runtime 是唯一 STATE OWNER | PASS | `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:252`；未修改 state/runtime 目录，见 AC #10 证据。 |
| FA-INV-03 Runtime 是唯一 FLOW OWNER | PASS | `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:253`；Story 明确不拥有 FLOW：`_bmad-output/implementation-artifacts/stories/0-7-review-result-schema.md:65`。 |
| FA-INV-04 Agent Layer 只拥有 EXECUTION | PASS | `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:254`；未实现 ReviewerHarness：`_bmad-output/implementation-artifacts/stories/0-7-review-result-schema.md:84`。 |
| FA-INV-05 Tool Router 只拥有 TOOL ACCESS | PASS | `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:255`；未修改工具执行目录，见 AC #10 证据。 |
| FA-INV-06 Memory Layer 只拥有 MEMORY | PASS | `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:256`；Story 明确不拥有 MEMORY：`_bmad-output/implementation-artifacts/stories/0-7-review-result-schema.md:65`。 |
| FA-INV-07 Policy 由 Runtime 强制执行，ReviewerAgent 只返回审查结果 | FAIL | `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:257`；validator 允许带 `event_type` / `state_change` 的 ReviewResult 通过，见 P1-2。 |
| FA-INV-08 框架输出先降级为 AgentDraft/ToolResult/ReviewResult 再经 Runtime 决策 | FAIL | `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:258`；schema 根对象不能验证权威裸 ReviewResult，见 P1-1。 |
| FA-INV-09 events.jsonl 是事实源，state.json 是可重建快照 | PASS | `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:259`；本 Story 未写事件/状态目录，见 AC #10 证据。 |
| FA-INV-10 fact_conflict 是正交阻塞标记，不是第四种生命周期状态 | PASS | `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:260`；`decision` 只保留三态：`superinterviewer/contracts/review_result.schema.json:108`、`superinterviewer/contracts/review_result.schema.json:112`。 |

## Test Evidence：列出测试命令和结果

| 命令 | 结果 |
| --- | --- |
| `python -B -m unittest tests.test_tool_contract tests.test_review_result_contract tests.test_skill_contract_validation` | PASS，14 tests OK。 |
| `python -B -m unittest discover` | PASS，50 tests OK。 |
| `python -B superinterviewer\contracts\validate.py` | PASS，输出 `ok: true`；ReviewResult 3 个成功 fixture accepted，3 个失败 fixture rejected。 |
| `python -B -m compileall superinterviewer tests -q` | PASS，退出码 0，无输出。 |
| `git diff --check` | PASS，退出码 0；仅输出既有 LF/CRLF 工作树提示。 |
| `rg -n "Any|type: ignore|pyright: ignore|except Exception|except BaseException|import asyncio|pandas|cast\(" superinterviewer/contracts/validate.py superinterviewer/contracts/tool_validate.py superinterviewer/contracts/review_result_validate.py tests/test_review_result_contract.py` | PASS，无命中。 |
| `python -B -c "... jsonschema.Draft202012Validator(schema).validate(accepted_fixture) ..."` | FAIL（审计探针预期应 PASS），暴露 P1-1；文件证据见 `superinterviewer/contracts/review_result.schema.json:20` 与 `superinterviewer/contracts/fixtures/review_result/accepted.json:2`。 |
| `python -B -c "... accepted_fixture['event_type']='review_accepted'; print(validate_review_result(...))"` | FAIL（审计探针预期应返回错误），实际返回 `[]`，暴露 P1-2；文件证据见 `superinterviewer/contracts/review_result_validate.py:94` 与 `superinterviewer/contracts/review_result_validate.py:109`。 |

## Status Consistency：Story 状态、sprint-status、Dev Agent Record、File List、story-index 一致性

| 项 | 结论 | 证据 |
| --- | --- | --- |
| Story 状态 | `review` | `_bmad-output/implementation-artifacts/stories/0-7-review-result-schema.md:7` |
| sprint-status 状态 | `review` | `_bmad-output/implementation-artifacts/sprint-status.yaml:34` |
| Dev Agent Record | 已填写 | `_bmad-output/implementation-artifacts/stories/0-7-review-result-schema.md:132`、`_bmad-output/implementation-artifacts/stories/0-7-review-result-schema.md:146` |
| Completion Notes | 已填写 | `_bmad-output/implementation-artifacts/stories/0-7-review-result-schema.md:148`、`_bmad-output/implementation-artifacts/stories/0-7-review-result-schema.md:156` |
| File List | 已填写且目标文件存在 | `_bmad-output/implementation-artifacts/stories/0-7-review-result-schema.md:158`、`_bmad-output/implementation-artifacts/stories/0-7-review-result-schema.md:172`；本次 `Test-Path` 对 13 个 File List 路径均返回 True。 |
| story-index | 不一致，P2 | `_bmad-output/implementation-artifacts/stories/story-index.md:35`；Story/sprint 反证见 `_bmad-output/implementation-artifacts/stories/0-7-review-result-schema.md:7`、`_bmad-output/implementation-artifacts/sprint-status.yaml:34`。 |
| 前置 0-1 | 已 done | `_bmad-output/implementation-artifacts/stories/0-1-common-types-and-command-contracts.md:7`；登记报告 `DONE_REGISTERED`：`_bmad-output/implementation-artifacts/audits/status/0-1-common-types-and-command-contracts-done-registration-20260702-1652.md:5`。 |
| 相邻复用 0-5 | 已 done | `_bmad-output/implementation-artifacts/stories/0-5-tool-request-result-schema.md:7`；登记报告 `DONE_REGISTERED`：`_bmad-output/implementation-artifacts/audits/status/0-5-tool-request-result-schema-done-registration-20260703-0032.md:9`。 |
| 相邻复用 0-6 | 已 done | `_bmad-output/implementation-artifacts/stories/0-6-skill-contract-schema.md:7`；登记报告 `DONE_REGISTERED`：`_bmad-output/implementation-artifacts/audits/status/0-6-skill-contract-schema-done-registration-20260703-0129.md:7`。 |

## Required Fixes：给修复代理的最小修复清单

1. 修复 `superinterviewer/contracts/review_result.schema.json` 根对象，使它直接校验权威裸 `ReviewResult` 对象；不要再要求外包 `review_result` 字段。保留 `x-runtime-behavior` 与 `ReviewPolicyChecks` 定义即可。
2. 在 `superinterviewer/contracts/review_result_validate.py` 的 `validate_review_result()` 中增加顶层 unknown fields 拒绝逻辑，错误格式可沿用 `"{field} is not allowed"`；至少要拒绝 `event_type`、`state_change`、`next_state`、`transition`、`commit_intent` 等额外字段。
3. 在 `tests/test_review_result_contract.py` 增加两类行为测试：schema 根形状应直接匹配 `ReviewResult` 字段；`validate_review_result()` 对合法 fixture 注入额外字段后必须 rejected。优先使用标准库结构断言，避免新增依赖。
4. 修复后复跑：`python -B -m unittest tests.test_tool_contract tests.test_review_result_contract tests.test_skill_contract_validation`、`python -B -m unittest discover`、`python -B superinterviewer\contracts\validate.py`、`python -B -m compileall superinterviewer tests -q`、`git diff --check`。

## Status Registration Handoff：给状态登记代理的结论

- Story Key：0-7-review-result-schema
- Review Verdict：CHANGES_REQUESTED
- Done Eligibility：NO
- P0 Count：0
- P1 Count：2
- P2 Count：1
- P2 Disposition Summary：
  - P2-1：fix-during-status-registration；`story-index.md` 快照滞后，只有在 P1 修复并复审 PASS 后，状态登记阶段才可同步刷新。
- Blocking Codes：P1_REVIEW_RESULT_SCHEMA_ROOT_MISMATCH, P1_REVIEW_RESULT_VALIDATOR_ALLOWS_EXTRA_FIELDS
- Allowed Status Transition：none
