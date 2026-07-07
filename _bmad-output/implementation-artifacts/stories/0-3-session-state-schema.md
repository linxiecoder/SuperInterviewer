---
baseline_commit: NO_VCS
---

# Story 0-3: SessionState / state.json 结构定义

Status: done

## Story

作为 SuperInterviewer 的**契约层（Contract Layer）维护者**，
我想要落地 `SessionState`（会话状态，对应 `state.json` 文件）的完整 schema（结构定义）、三态生命周期枚举、正交阻塞标记规则，以及状态一致性约束的最小 fixture（样例数据），
以便 Runtime Core Loop（运行时核心闭环，EPIC 1）、Event Sourcing System（事件溯源系统，EPIC 2）、Memory & Context System（记忆与上下文系统，EPIC 5）和 CLI Interface Layer（命令行界面层，EPIC 7）都能基于同一份稳定的可重建快照契约独立开发，且明确 `state.json` 只是快照、不是事实源。

## Acceptance Criteria（验收标准）

1. **字段完整性**：`SessionState` 必须包含以下字段：`schema_version`、`session_id`、`lifecycle_state`、`blocking_issue`、`resume_id`、`job_id`、`persona_id`、`current_question_id`、`coverage[]`（每项含 `coverage_id`、`name`、`weight`、`status`、`evidence_refs`）、`question_order[]`、`answer_status.last_answer_id`、`answer_status.pending_feedback_answer_id`、`next_actions[]`、`report.status`、`report.path`、`report.generated_event_id`、`story_deposit.candidate_count`、`story_deposit.unreviewed_card_count`、`last_event_id`、`last_sequence`、`updated_at`。[Source: mvp_execution_design.md#2.3 state.json schema, 250-302行][Source: contraction.md#1.3 SessionState schema, 72-98行]
2. **schema_version 固定值**：`schema_version` 必须固定为字符串 `"session_state.v1"`。[Source: mvp_execution_design.md#2.3 state.json schema, 256行][Source: contraction.md#1.3 SessionState schema, 78行]
3. **lifecycle_state 三态枚举**：`lifecycle_state` 只能取 `in_progress`、`pending_report`、`completed` 三个值之一，禁止新增第四种会话状态。[Source: mvp_execution_design.md#2.3 state.json schema, 296行][Source: contraction.md#1.3 SessionState schema, 80行][Source: contraction.md#6.1 lifecycle_state rules, 579-587行][Source: prd-rewritten-v2.1.md#State Model, 51-59行]
4. **blocking_issue 正交阻塞枚举**：`blocking_issue` 只能取 `null` 或 `fact_conflict` 两个值之一；schema 文档必须声明它是正交阻塞标记，不是第四种生命周期状态。[Source: mvp_execution_design.md#2.3 state.json schema, 297行][Source: contraction.md#1.3 SessionState schema, 81行][Source: contraction.md#6.2 blocking_issue rules, 589-602行][Source: final-architecture-v1.md#5. 最终不变量, FA-INV-10]
5. **coverage[].status 枚举**：`coverage[].status` 只能取 `new`、`in_progress`、`covered`、`weak` 之一（对应 `mvp_execution_design.md` JSON 示例中的枚举 token；业务语义上对应 PRD FR-14 的"未开始、进行中、需加强、基本达标"四态）。schema 文档必须在字段说明中同时给出英文 token 和中文业务含义，避免后续 EPIC 各自发明不同 token。[Source: mvp_execution_design.md#2.3 state.json schema, 269行 status 字段][Source: prd-rewritten-v2.1.md#FR-14 展示每个考点进展, 255-262行]
6. **完成态一致性约束**：`lifecycle_state=completed` 时，`blocking_issue` 必须为 `null`。[Source: mvp_execution_design.md#2.3 state.json schema, 298行][Source: contraction.md#1.3 SessionState schema 状态约束表, 100-108行][Source: contraction.md#6.2 blocking_issue rules, 601-602行]
7. **报告状态一致性约束**：`report.status=generated` 时，`lifecycle_state` 必须为 `completed`。[Source: mvp_execution_design.md#2.3 state.json schema, 299行][Source: contraction.md#1.3 SessionState schema 状态约束表, 100-108行]
8. **报告幂等约束**：`report.generated_event_id` 一旦非空，不允许对应会话再次出现 `report_generated` 事件（即 schema 层面必须声明该字段作为幂等标记的用途）。[Source: mvp_execution_design.md#2.3 state.json schema, 300行][Source: contraction.md#1.3 SessionState schema 状态约束表, 108行]
9. **序号一致性约束**：`last_sequence` 必须等于对应 `events.jsonl` 最后一条事件的 `sequence`（schema 层面声明该约束，真正的一致性校验由 EventStore 在重建时执行）。[Source: mvp_execution_design.md#2.3 state.json schema, 301行]
10. **状态迁移约束声明**：schema 文档必须声明 `in_progress -> pending_report -> completed` 的单向迁移方向，以及 `blocking_issue=fact_conflict` 存在时优先阻塞继续模拟、报告生成和受影响故事卡片保存这一规则（本 Story 只声明规则，不实现迁移执行逻辑，那是 EPIC 1 StateGuard 职责）。[Source: contraction.md#6.1 lifecycle_state rules, 579-587行][Source: contraction.md#6.3 transition constraints, 604-615行]
11. **失败 fixture — lifecycle_state 非枚举值**：提供一个失败样例：`lifecycle_state` 取值为 `"cancelled"`（不在三态枚举中），必须被判定为不合法。
12. **失败 fixture — completed 与 blocking_issue 冲突**：提供一个失败样例：`lifecycle_state="completed"` 但 `blocking_issue="fact_conflict"`，必须被判定为违反完成态一致性约束（对应 AC6）。
13. **失败 fixture — report 状态与生命周期不一致**：提供一个失败样例：`report.status="generated"` 但 `lifecycle_state="in_progress"`，必须被判定为违反报告状态一致性约束（对应 AC7）。
14. **失败 fixture — blocking_issue 非法值**：提供一个失败样例：`blocking_issue="pending_review"`（不在 `null`/`fact_conflict` 两值中），必须被判定为不合法。
15. **成功 fixture 齐备**：至少提供 2 个成功 fixture，分别覆盖 (a) `in_progress` 且 `blocking_issue=null` 的正常进行中状态；(b) `completed` 且 `report.status=generated` 的已完成状态。
16. **不得重新定义枚举**：本 Story 复用 Story 0-1 的通用类型（若 `evidence_refs` 引用 `SourceRef` 结构）时，必须显式引用 `common_types.schema.json`，不得重复声明 `SourceRef` 字段结构。

## Tasks / Subtasks（任务/子任务）

- [x] 设计并撰写 `contracts/state.schema.json`：定义 `SessionState` 顶层字段结构（对应 AC1、AC2）
- [x] 声明 `lifecycle_state` 三态枚举与 `blocking_issue` 正交枚举（对应 AC3、AC4）
- [x] 声明 `coverage[].status` 四态枚举并附中文业务含义映射说明（对应 AC5）
- [x] 声明完成态一致性、报告状态一致性、报告幂等、序号一致性四条跨字段约束（对应 AC6-AC9）
- [x] 在 schema 文档中声明状态迁移方向与阻塞优先规则（对应 AC10）
- [x] 撰写 `contracts/fixtures/session_state_valid.json`（至少 2 条，对应 AC15）
- [x] 撰写 `contracts/fixtures/session_state_invalid.json`（至少 4 条，覆盖 AC11-AC14）
- [x] 撰写最小 schema validator 说明，覆盖枚举校验与四条跨字段一致性校验

## Dev Notes（开发说明）

### 实现边界

本 Story 属于 **CONTRACT_LAYER（契约层）** 控制域，对应 EPIC 0 Contract Bootstrap。

- 本 Story **只声明** `SessionState` 的 schema、枚举和跨字段一致性规则。
- 本 Story **不拥有** STATE（状态）、FLOW（流程）、EXECUTION（执行）、TOOL ACCESS（工具访问）或 MEMORY（记忆）。
- 特别注意：`state.json` 是**可重建快照，不是事实源**；本 Story 不实现"从 `events.jsonl` 重放生成 `state.json`"的真正逻辑，只声明重建后的快照必须满足哪些结构和一致性约束——重建执行属于 EPIC 2（Story 2-2 EventStore replay/rebuild）职责。[Source: contraction.md#0. Contract Layer Invariants, 7-16行 CL-INV-01][Source: contraction.md#1.3 SessionState schema, 72-74行]

### 契约不变量

- **FA-INV-02**：Runtime 是唯一 STATE OWNER——本 Story 定义的 `SessionState` 字段结构只能由 Runtime 写入（通过重建），CLI/Agent/Tool/Memory 均无写入权。
- **FA-INV-09**：`events.jsonl` 是事实源，`state.json` 是可重建快照——本 Story 的核心声明对象正是这份快照契约。
- **FA-INV-10**：`blocking_issue=fact_conflict` 是正交阻塞标记，不是第四种生命周期状态——AC3、AC4、AC10 直接体现这一不变量。
[Source: final-architecture-v1.md#5. 最终不变量, 247-260行]

- **CL-INV-04**：`events.jsonl` 是唯一会话事实源；`state.json` 是可重建快照。
- **CL-INV-05**：`blocking_issue=fact_conflict` 是正交阻塞标记，不是第四种 lifecycle state。
[Source: contraction.md#0. Contract Layer Invariants, 7-16行]

### 可修改/新增的文件位置

- `superinterviewer/contracts/state.schema.json`（新增）
- `superinterviewer/contracts/fixtures/session_state_valid.json`（新增）
- `superinterviewer/contracts/fixtures/session_state_invalid.json`（新增）

不得修改 `common_types.schema.json`（Story 0-1）、`events.schema.json`（Story 0-2）、`agent_draft.schema.json`（Story 0-4）。

### 不得越过的控制边界

本 Story **绝不能**：

- 实现从 `events.jsonl` 重放重建 `state.json` 的真正逻辑——EPIC 2 职责。
- 实现 `StateGuard` 的三态判定与阻塞判定的真正决策逻辑——EPIC 1（Story 1-1 StateGuard）职责。
- 实现 CLI 对 `state.json` 的只读展示——EPIC 7 职责。
- 生成任何 Agent 内容或 Tool 执行结果。

[Source: epics_v2-1.md#EPIC 0 CONTRACT BOOTSTRAP, 273-305行 Scope.out][Source: execution_graph.md#L0 — Contract Bootstrap Layer, 9-21行 L0.C2]

### 依赖前置

- 本 Story 复用 Story 0-1 定义的枚举风格约定（`PrivacyClass`/`Confidence` 本身不直接出现在 `SessionState` 顶层，但 `evidence_refs` 若引用来源片段，应复用 `SourceRef` 结构，不重新定义）。
- 本 Story 不依赖 Story 0-2（DomainEvent）或 Story 0-4（AgentDraft）的完成，三者可完全并行开发。
- 本组 4 个 Story（0-1、0-2、0-3、0-4）均属于 L0 Contract Bootstrap，**无前置依赖**。[Source: execution_graph.md#L0 — Contract Bootstrap Layer, 9-21行][Source: execution_graph.md#STORY GRANULARITY NOTE, 279-291行]
- 下游明确消费方：`StateGuard`（Story 1-1）、`MemoryReadAdapter`（Story 5-1）、CLI（EPIC 7）。[Source: execution_graph.md#L0 — Contract Bootstrap Layer, 16行]

### fake/stub/real runtime 策略

- **fake（假实现）**：提供最小成功 fixture（AC15）与失败 fixture（AC11-AC14）。
- **stub（桩实现）**：提供 schema validator stub，供 EPIC 1 StateGuard、EPIC 2 EventStore、EPIC 5 MemoryReadAdapter 在各自真实实现完成前先对齐字段与一致性规则。
- **real runtime（真实运行时）**：**不需要**。
[Source: epics_v2-1.md#CONTRACT PROJECTION LAYER EPIC 0, 362-384行 Mock Strategy][Source: execution_graph.md#MOCK STRATEGY MAP, 190行]

### 测试方式

- 不得新增 `requirements.txt` 之外的第三方依赖（当前只有 `openai-agents>=0.17.7`）。使用 Python 标准库手写校验函数：
  - 顶层字段存在性检查。
  - `lifecycle_state` 三态枚举检查、`blocking_issue` 二值枚举检查、`coverage[].status` 四态枚举检查。
  - 跨字段一致性检查函数：`completed` ⇒ `blocking_issue is None`；`report.status=="generated"` ⇒ `lifecycle_state=="completed"`。
  - 每个失败 fixture 应能定位到具体违规规则（枚举越界 / 完成态冲突 / 报告状态不一致）。

## Project Structure Notes（项目结构说明）

```text
superinterviewer/
  contracts/
    common_types.schema.json   <- Story 0-1 拥有，本 Story 按需引用
    events.schema.json         <- Story 0-2 拥有
    state.schema.json          <- 本 Story 产出
    agent_draft.schema.json    <- Story 0-4 拥有
    fixtures/
      session_state_valid.json    <- 本 Story 产出
      session_state_invalid.json  <- 本 Story 产出
```

[Source: mvp_execution_design.md#0. 编码入口结论, 15-42行]

### References（来源引用）

- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md#5. 最终不变量, 247-260行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#2.3 state.json schema, 250-302行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#3.3 Strict Ownership Rules, 632-641行（测试门禁：completed 会话不能重新生成报告）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#0. Contract Layer Invariants, 7-16行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#1.3 SessionState schema, 72-108行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#6.1 lifecycle_state rules, 579-587行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#6.2 blocking_issue rules, 589-602行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#6.3 transition constraints, 604-615行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md#EPIC 0 CONTRACT BOOTSTRAP, 273-305行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#L0 — Contract Bootstrap Layer, 9-21行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/prd-rewritten-v2.1.md#State Model, 51-59行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/prd-rewritten-v2.1.md#FR-14 展示每个考点进展, 255-262行]

说明：参考质量基准文件 `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/stories/E-01/E-01_story.md` 在当前工作区中不存在，故本 Story 未能对照该文件校验格式，改为严格遵循任务指令中给出的章节结构模板。

## Change Log

- 2026-07-02：实现 0-3 SessionState / state.json schema、成功/失败 fixtures（样例数据）和标准库 unittest（单元测试）契约校验，并将 Story 状态推进到 `review`。
- 2026-07-02：状态登记：基于复审 PASS、无 P0/P1 与 P2 非阻塞分类，将 Story 状态登记为 `done`。

## Dev Agent Record（开发代理记录）

### Agent Model Used

GPT-5 Codex

### Debug Log References

- 预检报告 `_bmad-output/implementation-artifacts/audits/preflight/0-3-session-state-schema-preflight-20260702-1904.md` Verdict 为 `GO`。
- 再次核对 0-1 与 0-2 Story 状态为 `done`，且 0-1 / 0-2 声明产物均在文件系统中存在；目标 Story 正文声明 0-2 / 0-4 不作为阻塞前置。
- `git rev-parse HEAD`：当前工作区无有效 HEAD，按 BMAD 规则记录 `baseline_commit: NO_VCS`。
- `python -B -m unittest tests.test_session_state_contract`：红绿循环中逐任务执行，最终 6 个 schema / 文档测试通过。
- `python -B -m unittest tests.test_session_state_contract tests.test_session_state_fixtures`：0-3 目标测试 8 个通过。
- `python -B -m unittest discover`：完整标准库 unittest（单元测试）发现路径执行，22 个测试通过。
- `python -m json.tool superinterviewer\contracts\state.schema.json`：新增 schema 可解析。
- `python -m json.tool superinterviewer\contracts\fixtures\session_state_valid.json`：成功 fixture 可解析。
- `python -m json.tool superinterviewer\contracts\fixtures\session_state_invalid.json`：失败 fixture 可解析。
- `python -m py_compile tests\test_session_state_contract.py tests\test_session_state_fixtures.py`：新增测试文件可编译。
- LSP diagnostics（语言服务器诊断）on `tests/test_session_state_contract.py` / `tests/test_session_state_fixtures.py`：No diagnostics found。
- `rg -n "Any|type: ignore|pyright: ignore|except Exception|except BaseException|import asyncio|pandas|cast\(" tests\test_session_state_contract.py tests\test_session_state_fixtures.py`：无命中。
- LOC（有效代码行）检查：`tests/test_session_state_contract.py` 为 220 行，`tests/test_session_state_fixtures.py` 为 55 行，均低于 250 行上限。
- JSON LSP（Biome）未安装；未新增依赖，已用 `json.tool` 完成 JSON 可解析性验证。

### Completion Notes List

- 已落地 `SessionState` schema（结构定义），覆盖顶层字段、嵌套字段、`schema_version="session_state.v1"` 固定值、`report.status` 三值枚举，以及 `coverage[].evidence_refs` 对 Story 0-1 `SourceRef` 的 `$ref` 引用，未重新定义 `SourceRef`。
- 已声明 `lifecycle_state` 三态枚举、`blocking_issue` 正交阻塞标记二值约束，以及 `coverage[].status` 四态 token 与中文业务含义映射。
- 已声明完成态一致性、报告状态一致性、报告幂等标记、`last_sequence` 与 `events.jsonl` 尾事件序号一致性四条跨字段约束。
- 已声明 `in_progress -> pending_report -> completed` 单向迁移方向，以及 `blocking_issue=fact_conflict` 优先阻塞继续模拟、报告生成和受影响故事卡片保存。
- 已提供 2 条成功 fixture，覆盖进行中状态与已完成并生成报告状态。
- 已提供 4 条失败 fixture，覆盖非法生命周期、完成态阻塞冲突、报告状态与生命周期不一致、非法阻塞标记。
- 已提供最小 validator stub（校验器桩）说明，并用标准库测试函数覆盖字段、枚举和跨字段一致性校验；未实现 EventStore replay（事件重放）、StateGuard（状态守卫）、CLI 展示、Agent 输出或 Tool 执行。
- 状态登记已完成：复审报告 `_bmad-output/implementation-artifacts/audits/code-review/0-3-session-state-schema-review-20260702-2003.md` Verdict 为 `PASS`，未发现 P0/P1；唯一 P2 为 `story-index.md` 状态索引漂移，已分类为不阻塞 done registration（完成登记）。

### File List

- `_bmad-output/implementation-artifacts/stories/0-3-session-state-schema.md`
- `_bmad-output/implementation-artifacts/sprint-status.yaml`
- `superinterviewer/contracts/state.schema.json`
- `superinterviewer/contracts/fixtures/session_state_valid.json`
- `superinterviewer/contracts/fixtures/session_state_invalid.json`
- `tests/test_session_state_contract.py`
- `tests/test_session_state_fixtures.py`
