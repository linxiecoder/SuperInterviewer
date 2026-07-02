# Story 0-2 DomainEvent 结构定义与事件枚举 Code Review（代码审计）

生成时间：2026-07-02 17:52（Asia/Shanghai）

审计对象：`_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md`

## Verdict

CHANGES_REQUESTED

原因：发现 1 个 P1 契约偏离。当前实现与测试总体覆盖较完整，但 `runtime_error_recorded` 的 `source_refs` 策略比权威事件矩阵更严格，会把“尽量包含命令或任务来源”的运行时错误事件错误提升为强制非空来源引用。

## P0：必须阻塞 done 的问题

无。

## P1：必须修复后才能 done 的问题

### P1-1 `runtime_error_recorded` 被错误纳入强制非空 `source_refs` 策略

权威事件矩阵对 `runtime_error_recorded` 的来源引用要求是“尽量包含命令或任务来源”，不是“必须非空”。证据：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md:575`。

Story AC8 的强制非空要求限定为 Agent generated content（智能体生成内容）触发的事件，举例为 `question_created`、`feedback_generated`、`conflict_detected`、`report_generated`、`story_candidate_added`、`story_card_upserted`。证据：`_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:24`。

当前实现把 `runtime_error_recorded` 放入 `required_non_empty_for`，证据：`superinterviewer/contracts/events.schema.json:20`、`superinterviewer/contracts/events.schema.json:34`。测试也把除 `resume_registered` / `job_registered` 外的全部事件固化为必须非空来源引用，证据：`tests/test_domain_event_contract.py:48`、`tests/test_domain_event_contract.py:49`、`tests/test_domain_event_contract.py:215`、`tests/test_domain_event_contract.py:217`。

影响：后续 EventStore（事件存储）或 Runtime（运行时）复用此校验策略时，可能拒绝没有明确命令/任务来源但仍需要审计落盘的 `runtime_error_recorded` 事件，破坏事件契约矩阵。

## P2：可后续处理但需记录的问题

### P2-1 `story-index.md` 状态索引已经漂移

当前 Story 文件为 `Status: review`，证据：`_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:7`；`sprint-status.yaml` 也记录 `0-2-domain-event-schema: review`，证据：`_bmad-output/implementation-artifacts/sprint-status.yaml:29`。

但 `story-index.md` 仍声明 37 个 Story 为 `ready-for-dev`，并声称 sprint-status 与索引一致，证据：`_bmad-output/implementation-artifacts/stories/story-index.md:13`、`_bmad-output/implementation-artifacts/stories/story-index.md:16`；其中 0-1 和 0-2 仍显示 `ready-for-dev`，证据：`_bmad-output/implementation-artifacts/stories/story-index.md:28`、`_bmad-output/implementation-artifacts/stories/story-index.md:29`。这与 0-1 Story 已 `done`、0-2 Story 已 `review` 不一致，证据：`_bmad-output/implementation-artifacts/stories/0-1-common-types-and-command-contracts.md:7`、`_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:7`、`_bmad-output/implementation-artifacts/sprint-status.yaml:28`、`_bmad-output/implementation-artifacts/sprint-status.yaml:29`。

该问题不直接破坏本 Story 实现，但会误导后续 Story routing（故事路由）和状态审计。

### P2-2 AC3 的负向测试证据不足

`event_id` 的非空字符串约束已在 schema 中实现，证据：`superinterviewer/contracts/events.schema.json:159`、`superinterviewer/contracts/events.schema.json:162`；测试辅助校验函数也有非空字符串分支，证据：`tests/test_domain_event_contract.py:118`、`tests/test_domain_event_contract.py:122`。

但失败 fixture 未覆盖空字符串或非字符串 `event_id`，现有失败样例只覆盖 sequence gap、非法 event_type、answer payload 缺字段、缺 session_id 和 generated content 缺 source_refs，证据：`superinterviewer/contracts/fixtures/domain_event_invalid.json:4`、`superinterviewer/contracts/fixtures/domain_event_invalid.json:58`、`superinterviewer/contracts/fixtures/domain_event_invalid.json:86`、`superinterviewer/contracts/fixtures/domain_event_invalid.json:126`、`superinterviewer/contracts/fixtures/domain_event_invalid.json:155`。建议补一个最小负向样例，避免该校验分支后续被误删。

## AC Trace Matrix

| AC | 结论 | 代码证据 | 测试证据 |
| --- | --- | --- | --- |
| AC1 字段完整性 | PASS | `superinterviewer/contracts/events.schema.json:138`、`superinterviewer/contracts/events.schema.json:154`、`superinterviewer/contracts/events.schema.json:212`、`superinterviewer/contracts/events.schema.json:233` | `tests/test_domain_event_contract.py:184`、`tests/test_domain_event_contract.py:199` |
| AC2 `schema_version` 固定值 | PASS | `superinterviewer/contracts/events.schema.json:156`、`superinterviewer/contracts/events.schema.json:158` | `tests/test_domain_event_contract.py:190` |
| AC3 `event_id` 唯一性边界与非空格式 | PARTIAL（P2） | `superinterviewer/contracts/events.schema.json:159`、`superinterviewer/contracts/events.schema.json:162`；唯一性明确留给 EventStore 的 Story 规则见 `_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:19` | 正向路径通过 fixture 间接覆盖；缺少空/非字符串 `event_id` 负向 fixture，见 P2-2 |
| AC4 `sequence` 整数与单会话严格递增声明 | PASS | `superinterviewer/contracts/events.schema.json:12`、`superinterviewer/contracts/events.schema.json:196`、`superinterviewer/contracts/events.schema.json:199` | `superinterviewer/contracts/fixtures/domain_event_invalid.json:4`、`superinterviewer/contracts/fixtures/domain_event_invalid.json:38`、`tests/test_domain_event_contract.py:162`、`tests/test_domain_event_contract.py:180`、`tests/test_domain_event_contract.py:253` |
| AC5 16 个 `event_type` | PASS | `superinterviewer/contracts/events.schema.json:163`、`superinterviewer/contracts/events.schema.json:182` | `tests/test_domain_event_contract.py:22`、`tests/test_domain_event_contract.py:28`、`tests/test_domain_event_contract.py:210`、`tests/test_domain_event_contract.py:214` |
| AC6 `actor.type` 四值枚举 | PASS | `superinterviewer/contracts/events.schema.json:220`、`superinterviewer/contracts/events.schema.json:227` | `tests/test_domain_event_contract.py:29`、`tests/test_domain_event_contract.py:195`、`tests/test_domain_event_contract.py:200` |
| AC7 payload 专属结构声明 | PASS | `superinterviewer/contracts/events.schema.json:37`、`superinterviewer/contracts/events.schema.json:135` | `tests/test_domain_event_contract.py:30`、`tests/test_domain_event_contract.py:47`、`tests/test_domain_event_contract.py:214` |
| AC8 `source_refs` 引用规则 | CHANGES_REQUESTED（P1） | `$ref` 正确：`superinterviewer/contracts/events.schema.json:238`、`superinterviewer/contracts/events.schema.json:242`；策略偏离：`superinterviewer/contracts/events.schema.json:20`、`superinterviewer/contracts/events.schema.json:34` | `tests/test_domain_event_contract.py:134`、`tests/test_domain_event_contract.py:137`、`tests/test_domain_event_contract.py:215`、`tests/test_domain_event_contract.py:217` |
| AC9 `audit_summary` 不含隐藏思维链 | PASS | `superinterviewer/contracts/events.schema.json:14`、`superinterviewer/contracts/events.schema.json:247`、`superinterviewer/contracts/events.schema.json:250` | `tests/test_domain_event_contract.py:219`、`tests/test_domain_event_contract.py:220` |
| AC10 失败 fixture：sequence 不连续 | PASS | `superinterviewer/contracts/fixtures/domain_event_invalid.json:4`、`superinterviewer/contracts/fixtures/domain_event_invalid.json:38` | `tests/test_domain_event_contract.py:162`、`tests/test_domain_event_contract.py:180`、`tests/test_domain_event_contract.py:253`、`tests/test_domain_event_contract.py:258` |
| AC11 失败 fixture：非法 `event_type` | PASS | `superinterviewer/contracts/fixtures/domain_event_invalid.json:58`、`superinterviewer/contracts/fixtures/domain_event_invalid.json:64` | `tests/test_domain_event_contract.py:124`、`tests/test_domain_event_contract.py:139`、`tests/test_domain_event_contract.py:253`、`tests/test_domain_event_contract.py:258` |
| AC12 失败 fixture：payload 缺字段 | PASS | `superinterviewer/contracts/fixtures/domain_event_invalid.json:86`、`superinterviewer/contracts/fixtures/domain_event_invalid.json:104`、`superinterviewer/contracts/fixtures/domain_event_invalid.json:107` | `tests/test_domain_event_contract.py:126`、`tests/test_domain_event_contract.py:133`、`tests/test_domain_event_contract.py:253`、`tests/test_domain_event_contract.py:258` |
| AC13 失败 fixture：缺少顶层字段 | PASS | `superinterviewer/contracts/fixtures/domain_event_invalid.json:126`、`superinterviewer/contracts/fixtures/domain_event_invalid.json:135` | `tests/test_domain_event_contract.py:110`、`tests/test_domain_event_contract.py:113`、`tests/test_domain_event_contract.py:253`、`tests/test_domain_event_contract.py:258` |
| AC14 成功 fixture 齐备 | PASS | 原始输入事件：`superinterviewer/contracts/fixtures/domain_event_valid.json:3`、`superinterviewer/contracts/fixtures/domain_event_valid.json:23`；生成类事件：`superinterviewer/contracts/fixtures/domain_event_valid.json:27`、`superinterviewer/contracts/fixtures/domain_event_valid.json:50` | `tests/test_domain_event_contract.py:223`、`tests/test_domain_event_contract.py:234` |
| AC15 不重新定义 `SourceRef` / `PrivacyClass` | PASS | `superinterviewer/contracts/events.schema.json:238`、`superinterviewer/contracts/events.schema.json:245`；权威定义在 `superinterviewer/contracts/common_types.schema.json:31`、`superinterviewer/contracts/common_types.schema.json:95` | `tests/test_domain_event_contract.py:191`、`tests/test_domain_event_contract.py:205` |

## Boundary Check

| 控制边界 | Verdict | 证据 |
| --- | --- | --- |
| FA-INV-01 Runtime 是唯一 CONTROL_PLANE（控制面） | PASS | 架构约束：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:251`；本 Story 仅声明 schema：`_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:50` |
| FA-INV-02 Runtime 是唯一 STATE OWNER（状态所有者） | PASS | 架构约束：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:252`；实现未写 state，scope boundary 见 `superinterviewer/contracts/events.schema.json:10` |
| FA-INV-03 Runtime 是唯一 FLOW OWNER（流程所有者） | PASS | 架构约束：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:253`；Story 明确不拥有 FLOW：`_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:51` |
| FA-INV-04 Agent Layer 只拥有 EXECUTION（执行） | PASS | 架构约束：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:254`；本 Story File List 未包含 `agents/` 文件：`_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:171`、`_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:178` |
| FA-INV-05 Tool Router 只拥有 TOOL ACCESS（工具访问） | PASS | 架构约束：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:255`；实现声明不执行 Tool：`superinterviewer/contracts/events.schema.json:10` |
| FA-INV-06 Memory Layer 只拥有 MEMORY（记忆） | PASS | 架构约束：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:256`；实现声明不执行 Memory read action：`superinterviewer/contracts/events.schema.json:10` |
| FA-INV-07 Policy 由 Runtime 强制执行，ReviewerAgent 只返回审查结果 | PASS | 架构约束：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:257`；本 Story 不实现 Reviewer 提交路径：`_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:77`、`_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:80` |
| FA-INV-08 框架输出必须降级后再经 Runtime 决策 | PASS | 架构约束：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:258`；本 Story 只定义 Runtime 提交后的 `DomainEvent` 契约，不接入框架输出：`_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:62` |
| FA-INV-09 `events.jsonl` 是事实源，`state.json` 是可重建快照 | PASS | 架构约束：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:259`；Story 将 `DomainEvent` 定义为写入单元：`_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:56` |
| FA-INV-10 `blocking_issue=fact_conflict` 不是第四种状态 | PASS | 架构约束：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:260`；实现只给 `conflict_detected` / `conflict_resolved` 定义 payload 字段，没有新增生命周期状态：`superinterviewer/contracts/events.schema.json:82`、`superinterviewer/contracts/events.schema.json:95` |

## 前置依赖核对

0-1 Story 文件状态为 `done`，证据：`_bmad-output/implementation-artifacts/stories/0-1-common-types-and-command-contracts.md:7`。`sprint-status.yaml` 同样标记 0-1 为 `done`，证据：`_bmad-output/implementation-artifacts/sprint-status.yaml:28`。

0-2 复用的 `SourceRef` / `PrivacyClass` 权威定义存在于 `common_types.schema.json`，证据：`superinterviewer/contracts/common_types.schema.json:31`、`superinterviewer/contracts/common_types.schema.json:95`。0-2 的 `$ref` 指向该文件，没有内联重复定义，证据：`superinterviewer/contracts/events.schema.json:238`、`superinterviewer/contracts/events.schema.json:245`、`tests/test_domain_event_contract.py:202`、`tests/test_domain_event_contract.py:205`。

## fake / stub / real runtime 策略核对

fake（假实现）：已提供成功 fixture 与失败 fixture，证据：`superinterviewer/contracts/fixtures/domain_event_valid.json:2`、`superinterviewer/contracts/fixtures/domain_event_invalid.json:2`。

stub（桩实现）：schema 中声明 validator stub（校验器桩）边界，测试文件中提供标准库校验函数用于契约对齐，证据：`superinterviewer/contracts/events.schema.json:5`、`superinterviewer/contracts/events.schema.json:10`、`tests/test_domain_event_contract.py:102`、`tests/test_domain_event_contract.py:180`。

real runtime（真实运行时）：本 Story 明确不需要真实 Runtime，也未实现追加/重放/Agent/Tool/Memory 行为，证据：`_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:92`、`_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:95`、`superinterviewer/contracts/events.schema.json:10`。

## Test Evidence

| 命令 | 结果 |
| --- | --- |
| `python -B -m unittest tests.test_domain_event_contract` | PASS：Ran 4 tests，OK |
| `python -B -m unittest discover` | PASS：Ran 14 tests，OK |
| `python -m json.tool superinterviewer/contracts/events.schema.json` | PASS：exit 0，可解析 |
| `python -m json.tool superinterviewer/contracts/fixtures/domain_event_valid.json` | PASS：exit 0，可解析 |
| `python -m json.tool superinterviewer/contracts/fixtures/domain_event_invalid.json` | PASS：exit 0，可解析 |
| `python -m py_compile tests/test_domain_event_contract.py` | PASS：exit 0 |
| `rg -n "Any\|type: ignore\|pyright: ignore\|except Exception\|except BaseException\|import asyncio\|pandas\|cast\(" tests/test_domain_event_contract.py` | PASS：无命中，`rg` exit 1 表示没有匹配 |
| `rg -n "append_event\|events\.jsonl\|state\.json\|commit_domain_event\|AgentHarness\|ToolRouter\|MemoryReadAdapter\|open\(\|write_text\|Path\(" tests/test_domain_event_contract.py superinterviewer/contracts/events.schema.json` | PASS：仅命中测试读取 fixture 的 `Path` / `open`，未命中事件追加、状态写入、Runtime、Agent、Tool 或 Memory 实现 |

## Required Fixes

1. 修复 `superinterviewer/contracts/events.schema.json` 的 `x-source-refs-policy`：不要把 `runtime_error_recorded` 放在强制非空 `required_non_empty_for` 中。可新增 `recommended_for` 或等价说明，保留“尽量包含命令或任务来源”的语义。
2. 同步更新 `tests/test_domain_event_contract.py`：不要用“除 resume/job 外全部强制”生成 `SOURCE_REFS_REQUIRED_EVENTS`；显式列出必须非空事件，或从 schema policy 中拆分 required / recommended。
3. 增加一个 `runtime_error_recorded` 无 `source_refs` 或空 `source_refs` 的通过用例，确保它不会被误判为非法；同时保留 payload 必需字段校验。
4. 重新运行 `python -B -m unittest tests.test_domain_event_contract` 与 `python -B -m unittest discover`。

## 状态一致性

Story 文件与 sprint-status 对 0-2 当前状态一致，均为 `review`。证据：`_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:7`、`_bmad-output/implementation-artifacts/sprint-status.yaml:29`。

Dev Agent Record（开发代理记录）声明已将 Story 推进到 `review`，并列出测试与 File List。证据：`_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:140`、`_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:150`、`_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md:178`。

但 `story-index.md` 已漂移，详见 P2-1。
