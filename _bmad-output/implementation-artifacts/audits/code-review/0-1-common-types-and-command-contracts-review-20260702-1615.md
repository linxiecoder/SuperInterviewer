# Story 0-1 Code Review（代码审计）

审计对象：`0-1-common-types-and-command-contracts`

审计时间：2026-07-02 16:15（Asia/Shanghai，北京时间）

审计模式：bmad-code-review（严格只读审计）。未修改实现文件、测试文件、Story 文件或 `sprint-status.yaml`。

说明：用户给定的 `D:\Code\SuperInterviewer_bmad-output\implementation-artifacts\...` 在当前环境不存在；实际可读 Story 与 Sprint 产物位于 `D:\Code\SuperInterviewer\_bmad-output\implementation-artifacts\...`。

## Verdict：PASS

无 P0 / P1。测试证据完整，允许 PASS（通过）。

存在 1 个 P2：`story-index.md` 的状态快照仍停留在 Story 生成阶段，未随 0-1 的开发状态更新；不阻塞本 Story done（完成），但应记录。

## P0：必须阻塞 done 的问题

无。

## P1：必须修复后才能 done 的问题

无。

## P2：可后续处理但需记录的问题

1. `story-index.md` 状态快照已陈旧。
   - 证据：`_bmad-output/implementation-artifacts/stories/story-index.md:28` 仍标记 `0-1-common-types-and-command-contracts` 为 `ready-for-dev`；`_bmad-output/implementation-artifacts/stories/story-index.md:114` 声称已与 `sprint-status.yaml` 一致。
   - 反证：当前 Story 文件为 `Status: review`，见 `_bmad-output/implementation-artifacts/stories/0-1-common-types-and-command-contracts.md:7`；当前 Sprint 状态为 `review`，见 `_bmad-output/implementation-artifacts/sprint-status.yaml:28`。
   - 分级理由：Story 文件、Dev Agent Record（开发代理记录）和 `sprint-status.yaml` 对本次 code review（代码审计）状态一致；`story-index.md` 是索引性参考产物，不在本 Story File List 的实现/测试文件中，因此不阻塞 done。

## AC Trace Matrix（验收标准追踪矩阵）

| AC | 结论 | 代码证据 | 测试证据 |
| --- | --- | --- | --- |
| AC1 SourceRef 字段级约束 | PASS | `superinterviewer/contracts/common_types.schema.json:31` 定义 `SourceRef`；必填字段见 `superinterviewer/contracts/common_types.schema.json:34`；`source_type` 九枚举见 `superinterviewer/contracts/common_types.schema.json:42` | `tests/test_contract_schemas.py:115` 加载 schema；字段断言见 `tests/test_contract_schemas.py:119`；枚举断言见 `tests/test_contract_schemas.py:129`；`span` 必填断言见 `tests/test_contract_schemas.py:143` |
| AC2 PrivacyClass 枚举约束 | PASS | `superinterviewer/contracts/common_types.schema.json:88` 定义 `PrivacyClass`；枚举值见 `superinterviewer/contracts/common_types.schema.json:90` | `tests/test_contract_schemas.py:144` 断言 `public/private/sensitive` |
| AC3 Confidence 枚举约束 | PASS | `superinterviewer/contracts/common_types.schema.json:96` 定义 `Confidence`；枚举值见 `superinterviewer/contracts/common_types.schema.json:98` | `tests/test_contract_schemas.py:148` 断言 `high/medium/low` |
| AC4 RawCommand 意图枚举覆盖 7 类命令 | PASS | `superinterviewer/contracts/command.schema.json:48` 定义 `intent`；7 个枚举值见 `superinterviewer/contracts/command.schema.json:50`；映射表见 `superinterviewer/contracts/command.schema.json:26` | `tests/test_contract_schemas.py:178` 断言 7 个 intent；成功 fixture 覆盖 7 类命令见 `superinterviewer/contracts/fixtures/raw_command_valid.json:3`、`superinterviewer/contracts/fixtures/raw_command_valid.json:12`、`superinterviewer/contracts/fixtures/raw_command_valid.json:19`、`superinterviewer/contracts/fixtures/raw_command_valid.json:23`、`superinterviewer/contracts/fixtures/raw_command_valid.json:27`、`superinterviewer/contracts/fixtures/raw_command_valid.json:31`、`superinterviewer/contracts/fixtures/raw_command_valid.json:38`；测试遍历见 `tests/test_contract_schemas.py:249` |
| AC5 RawCommand 只生成命令，不写事件 | PASS | `RawCommand` 顶层 `additionalProperties: false` 见 `superinterviewer/contracts/command.schema.json:36`；schema 顶层只允许 `raw_text/intent/payload`，见 `superinterviewer/contracts/command.schema.json:39`、`superinterviewer/contracts/command.schema.json:43` | 禁止字段断言见 `tests/test_contract_schemas.py:190`；`event_type` 失败 fixture 见 `superinterviewer/contracts/fixtures/raw_command_invalid.json:12`；拒绝逻辑见 `tests/test_contract_schemas.py:90`；失败测试见 `tests/test_contract_schemas.py:259` |
| AC6 SessionCommand 角色枚举覆盖 7 类命令 | PASS | `command_role` 枚举见 `superinterviewer/contracts/command.schema.json:90`；7 类映射见 `superinterviewer/contracts/command.schema.json:26`；`allOf` 映射约束起点见 `superinterviewer/contracts/command.schema.json:106` | 枚举断言见 `tests/test_contract_schemas.py:194`；映射表断言见 `tests/test_contract_schemas.py:210`；成功 fixture 覆盖 7 类角色见 `superinterviewer/contracts/fixtures/session_command_valid.json:3`、`superinterviewer/contracts/fixtures/session_command_valid.json:13`、`superinterviewer/contracts/fixtures/session_command_valid.json:21`、`superinterviewer/contracts/fixtures/session_command_valid.json:26`、`superinterviewer/contracts/fixtures/session_command_valid.json:31`、`superinterviewer/contracts/fixtures/session_command_valid.json:36`、`superinterviewer/contracts/fixtures/session_command_valid.json:44` |
| AC7 SessionCommand 不做最终流程决策 | PASS | `SessionCommand` 顶层 `additionalProperties: false` 见 `superinterviewer/contracts/command.schema.json:65`；schema 属性不包含 `state_decision/allowed/next_state/transition`，见 `superinterviewer/contracts/command.schema.json:73` | 禁止字段断言见 `tests/test_contract_schemas.py:206`；`next_state` 失败 fixture 见 `superinterviewer/contracts/fixtures/session_command_invalid.json:4`；拒绝逻辑见 `tests/test_contract_schemas.py:108`；失败测试见 `tests/test_contract_schemas.py:284` |
| AC8 失败 fixture：SourceRef | PASS | `common_types_invalid.json` 包含 `source_type=comment`，见 `superinterviewer/contracts/fixtures/common_types_invalid.json:4`；缺失 `summary` 案例见 `superinterviewer/contracts/fixtures/common_types_invalid.json:22` | 失败 fixture 遍历与错误断言见 `tests/test_contract_schemas.py:160` |
| AC9 失败 fixture：PrivacyClass / Confidence | PASS | `privacy_class=internal` 案例见 `superinterviewer/contracts/fixtures/common_types_invalid.json:39`；`confidence=very_high` 案例见 `superinterviewer/contracts/fixtures/common_types_invalid.json:57` | 失败 fixture 遍历与错误断言见 `tests/test_contract_schemas.py:160` |
| AC10 失败 fixture：RawCommand | PASS | `unknown_intent` 案例见 `superinterviewer/contracts/fixtures/raw_command_invalid.json:4`；`event_type` 案例见 `superinterviewer/contracts/fixtures/raw_command_invalid.json:12` | 失败 fixture 遍历与错误断言见 `tests/test_contract_schemas.py:259` |
| AC11 失败 fixture：SessionCommand | PASS | `next_state` 案例见 `superinterviewer/contracts/fixtures/session_command_invalid.json:4`；`menu` 映射到错误 role 案例见 `superinterviewer/contracts/fixtures/session_command_invalid.json:14` | 失败 fixture 遍历与错误断言见 `tests/test_contract_schemas.py:284` |
| AC12 成功 fixture 齐备 | PASS | Common types 成功 fixture 见 `superinterviewer/contracts/fixtures/common_types_valid.json:1`；RawCommand 成功 fixture 见 `superinterviewer/contracts/fixtures/raw_command_valid.json:1`；SessionCommand 成功 fixture 见 `superinterviewer/contracts/fixtures/session_command_valid.json:1` | Common types 成功测试见 `tests/test_contract_schemas.py:155`；RawCommand 成功测试见 `tests/test_contract_schemas.py:249`；SessionCommand 成功测试见 `tests/test_contract_schemas.py:271` |
| AC13 命名产出的可追溯声明 | PASS | Dev Notes 中命名可追溯声明见 `_bmad-output/implementation-artifacts/stories/0-1-common-types-and-command-contracts.md:65` | Story 文本断言见 `tests/test_contract_schemas.py:237`；关键短语断言见 `tests/test_contract_schemas.py:241` |

## 任务完整性核对

| Task / Subtask | 结论 | 证据 |
| --- | --- | --- |
| `common_types.schema.json` | PASS | Story 勾选见 `_bmad-output/implementation-artifacts/stories/0-1-common-types-and-command-contracts.md:33`；文件存在并定义三类契约，见 `superinterviewer/contracts/common_types.schema.json:30` |
| `command.schema.json` | PASS | Story 勾选见 `_bmad-output/implementation-artifacts/stories/0-1-common-types-and-command-contracts.md:34`；文件存在并定义 RawCommand / SessionCommand，见 `superinterviewer/contracts/command.schema.json:35` |
| common types fixtures（样例数据） | PASS | Story 勾选见 `_bmad-output/implementation-artifacts/stories/0-1-common-types-and-command-contracts.md:35`；成功 fixture 见 `superinterviewer/contracts/fixtures/common_types_valid.json:1`；失败 fixture 见 `superinterviewer/contracts/fixtures/common_types_invalid.json:1` |
| raw command fixtures | PASS | Story 勾选见 `_bmad-output/implementation-artifacts/stories/0-1-common-types-and-command-contracts.md:36`；成功 fixture 见 `superinterviewer/contracts/fixtures/raw_command_valid.json:1`；失败 fixture 见 `superinterviewer/contracts/fixtures/raw_command_invalid.json:1` |
| session command fixtures | PASS | Story 勾选见 `_bmad-output/implementation-artifacts/stories/0-1-common-types-and-command-contracts.md:37`；成功 fixture 见 `superinterviewer/contracts/fixtures/session_command_valid.json:1`；失败 fixture 见 `superinterviewer/contracts/fixtures/session_command_invalid.json:1` |
| 最小 schema validator stub（校验器桩）入口说明 | PASS | Story 勾选见 `_bmad-output/implementation-artifacts/stories/0-1-common-types-and-command-contracts.md:38`；schema stub 说明见 `superinterviewer/contracts/common_types.schema.json:5` 与 `superinterviewer/contracts/command.schema.json:5`；测试见 `tests/test_contract_schemas.py:224` |
| Dev Notes 命名可追溯声明 | PASS | Story 勾选见 `_bmad-output/implementation-artifacts/stories/0-1-common-types-and-command-contracts.md:39`；声明正文见 `_bmad-output/implementation-artifacts/stories/0-1-common-types-and-command-contracts.md:65` |

## 前置依赖核对

PASS。Story 明确本组 L0 Contract Bootstrap（契约引导层）无前置依赖，见 `_bmad-output/implementation-artifacts/stories/0-1-common-types-and-command-contracts.md:96`；execution graph（执行图）也将 L0 契约列为无前置，见 `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md:130`。

## Boundary Check（控制边界核对）

| 边界 | 结论 | 证据 |
| --- | --- | --- |
| FA-INV-01 Runtime 是唯一 CONTROL_PLANE（控制面） | PASS | 架构不变量见 `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:251`；本实现只写 `superinterviewer/contracts/` schema 和 fixture，File List 见 `_bmad-output/implementation-artifacts/stories/0-1-common-types-and-command-contracts.md:198` |
| FA-INV-02 Runtime 是唯一 STATE OWNER（状态所有者） | PASS | 架构不变量见 `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:252`；RawCommand 禁止状态写入字段测试见 `tests/test_contract_schemas.py:190` |
| FA-INV-03 Runtime 是唯一 FLOW OWNER（流程所有者） | PASS | 架构不变量见 `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:253`；SessionCommand 禁止流程字段测试见 `tests/test_contract_schemas.py:206` |
| FA-INV-04 Agent Layer 只拥有 EXECUTION（执行） | PASS | 架构不变量见 `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:254`；本 Story 禁止实现 Agent 内容生成，见 `_bmad-output/implementation-artifacts/stories/0-1-common-types-and-command-contracts.md:89`；无 `agents/` 文件改动，File List 见 `_bmad-output/implementation-artifacts/stories/0-1-common-types-and-command-contracts.md:194` |
| FA-INV-05 Tool Router 只拥有 TOOL ACCESS（工具访问） | PASS | 架构不变量见 `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:255`；本 Story 禁止实现 Tool 执行，见 `_bmad-output/implementation-artifacts/stories/0-1-common-types-and-command-contracts.md:90` |
| FA-INV-06 Memory Layer 只拥有 MEMORY（记忆） | PASS | 架构不变量见 `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:256`；本 Story 禁止 Memory 持久化，见 `_bmad-output/implementation-artifacts/stories/0-1-common-types-and-command-contracts.md:91` |
| FA-INV-07 Policy（策略）由 Runtime 强制执行 | PASS | 架构不变量见 `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:257`；本实现只声明 contract validation scope（契约校验范围），见 `superinterviewer/contracts/command.schema.json:10` |
| FA-INV-08 框架输出先降级再经 Runtime 决策 | PASS | 架构不变量见 `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:258`；本 Story 只提供 `SourceRef` 等基础依赖，Dev Notes 边界见 `_bmad-output/implementation-artifacts/stories/0-1-common-types-and-command-contracts.md:57` |
| FA-INV-09 `events.jsonl` 是事实源，`state.json` 是可重建快照 | PASS | 架构不变量见 `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:259`；本 Story 禁止 Memory 持久化与事件/状态读写，见 `_bmad-output/implementation-artifacts/stories/0-1-common-types-and-command-contracts.md:91` |
| FA-INV-10 `blocking_issue=fact_conflict` 不是第四种生命周期状态 | PASS | 架构不变量见 `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:260`；本 Story 不定义 lifecycle state（生命周期状态）或 blocking issue（阻塞问题），File List 仅限契约与测试，见 `_bmad-output/implementation-artifacts/stories/0-1-common-types-and-command-contracts.md:194` |

## fake / stub / real runtime 策略核对

PASS。

- fake（假实现）：成功/失败 fixtures 已提供，符合 Story 策略，见 `_bmad-output/implementation-artifacts/stories/0-1-common-types-and-command-contracts.md:107`，实际文件见 `superinterviewer/contracts/fixtures/common_types_valid.json:1`、`superinterviewer/contracts/fixtures/common_types_invalid.json:1`、`superinterviewer/contracts/fixtures/raw_command_valid.json:1`、`superinterviewer/contracts/fixtures/raw_command_invalid.json:1`、`superinterviewer/contracts/fixtures/session_command_valid.json:1`、`superinterviewer/contracts/fixtures/session_command_invalid.json:1`。
- stub（桩实现）：schema 中提供 validator stub 入口说明，见 `superinterviewer/contracts/common_types.schema.json:5` 与 `superinterviewer/contracts/command.schema.json:5`；Story 允许标准库手写校验函数，见 `_bmad-output/implementation-artifacts/stories/0-1-common-types-and-command-contracts.md:114`。
- real runtime（真实运行时）：本 Story 明确不需要，见 `_bmad-output/implementation-artifacts/stories/0-1-common-types-and-command-contracts.md:109`；实现未出现 runtime / storage / cli / agents 目录改动，File List 见 `_bmad-output/implementation-artifacts/stories/0-1-common-types-and-command-contracts.md:194`。

## 测试质量核对

PASS。

- 成功路径：common types、RawCommand、SessionCommand 成功 fixtures 都被测试驱动，见 `tests/test_contract_schemas.py:155`、`tests/test_contract_schemas.py:249`、`tests/test_contract_schemas.py:271`。
- 失败路径：非法枚举、缺失字段、禁止字段、映射不一致均有失败 fixture 和断言，见 `tests/test_contract_schemas.py:160`、`tests/test_contract_schemas.py:259`、`tests/test_contract_schemas.py:284`。
- 边界路径：RawCommand 禁止事件/状态写入字段，见 `tests/test_contract_schemas.py:190`；SessionCommand 禁止流程决策字段，见 `tests/test_contract_schemas.py:206`。
- 依赖策略：未新增第三方依赖，`requirements.txt:1` 仍只有 `openai-agents>=0.17.7`；测试使用 Python 标准库 `unittest`，见 `tests/test_contract_schemas.py:4`。

## 回归风险核对

PASS。

- 上游前置：本 Story 无前置依赖，见 `_bmad-output/implementation-artifacts/stories/0-1-common-types-and-command-contracts.md:98`。
- 下游契约：`0-2`、`0-3`、`0-4` 复用本 Story 的 `SourceRef`、`PrivacyClass`、`Confidence`，见 `_bmad-output/implementation-artifacts/stories/0-1-common-types-and-command-contracts.md:102`；实现把这些定义集中在 `common_types.schema.json`，见 `superinterviewer/contracts/common_types.schema.json:30`。
- 控制边界：execution graph（执行图）要求所有执行依赖 `contraction.md`，不得绕过 Contract Layer（契约层）新增字段，见 `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md:175`；本实现没有新增 Runtime / Agent / Tool / Memory 行为。

## 状态一致性核对

| 项 | 结论 | 证据 |
| --- | --- | --- |
| Story 文件状态 | PASS | `_bmad-output/implementation-artifacts/stories/0-1-common-types-and-command-contracts.md:7` 为 `review` |
| Dev Agent Record（开发代理记录） | PASS | Change Log 说明推进到 `review`，见 `_bmad-output/implementation-artifacts/stories/0-1-common-types-and-command-contracts.md:170`；测试记录见 `_bmad-output/implementation-artifacts/stories/0-1-common-types-and-command-contracts.md:180` |
| File List（文件清单） | PASS | 实现与测试文件列在 `_bmad-output/implementation-artifacts/stories/0-1-common-types-and-command-contracts.md:194` |
| sprint-status.yaml | PASS | `_bmad-output/implementation-artifacts/sprint-status.yaml:28` 为 `review` |
| story-index.md | P2 | `_bmad-output/implementation-artifacts/stories/story-index.md:28` 仍为 `ready-for-dev`；`_bmad-output/implementation-artifacts/stories/story-index.md:114` 的一致性声明已过期 |

## Test Evidence（测试证据）

1. `python -B -m unittest discover`
   - 结果：PASS。输出为 `Ran 10 tests in 0.004s`，`OK`。
   - 覆盖入口：`tests/test_contract_schemas.py:114`、`tests/test_contract_schemas.py:154`、`tests/test_contract_schemas.py:171`、`tests/test_contract_schemas.py:224`、`tests/test_contract_schemas.py:237`、`tests/test_contract_schemas.py:248`、`tests/test_contract_schemas.py:270`。

2. `Get-ChildItem -Recurse -File superinterviewer\contracts -Filter *.json | ConvertFrom-Json`
   - 结果：PASS。8 个 JSON schema / fixture 文件均可解析。
   - 文件证据：`superinterviewer/contracts/common_types.schema.json:1`、`superinterviewer/contracts/command.schema.json:1`、`superinterviewer/contracts/fixtures/common_types_valid.json:1`、`superinterviewer/contracts/fixtures/common_types_invalid.json:1`、`superinterviewer/contracts/fixtures/raw_command_valid.json:1`、`superinterviewer/contracts/fixtures/raw_command_invalid.json:1`、`superinterviewer/contracts/fixtures/session_command_valid.json:1`、`superinterviewer/contracts/fixtures/session_command_invalid.json:1`。

3. `rg -n "event_type|state_change|lifecycle_state|state_decision|allowed|next_state|transition|DomainEvent|events\.jsonl|state\.json|Runtime|Tool|Agent|Memory" superinterviewer tests`
   - 结果：PASS。命中仅出现在 schema 边界说明、测试拒绝清单、invalid fixtures（失败样例）和断言中。
   - 合法命中证据：`superinterviewer/contracts/command.schema.json:10`、`superinterviewer/contracts/common_types.schema.json:10`、`tests/test_contract_schemas.py:40`、`tests/test_contract_schemas.py:50`、`superinterviewer/contracts/fixtures/raw_command_invalid.json:12`、`superinterviewer/contracts/fixtures/session_command_invalid.json:4`。

## Required Fixes（最小修复清单）

阻塞性修复：无。

后续记录项：

1. 在独立 docs/status 同步任务中更新 `story-index.md` 对 `0-1-common-types-and-command-contracts` 的状态，或明确该文件是生成时快照而非开发后状态源。
   - 证据：`_bmad-output/implementation-artifacts/stories/story-index.md:28` 与 `_bmad-output/implementation-artifacts/sprint-status.yaml:28` 不一致。
