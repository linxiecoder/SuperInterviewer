---
baseline_commit: NO_VCS
---

# Story 0-2: DomainEvent 结构定义与事件枚举

Status: done

## Story

作为 SuperInterviewer 的**契约层（Contract Layer）维护者**，
我想要落地 `DomainEvent`（领域事件）的完整 schema（结构定义）、16 个允许事件类型（`event_type`）枚举，以及每种事件所需的 payload（载荷）字段约束的最小 fixture（样例数据），
以便 Event Sourcing System（事件溯源系统，EPIC 2）、Runtime Core Loop（运行时核心闭环，EPIC 1）和 Memory & Context System（记忆与上下文系统，EPIC 5）都能在事件契约稳定的前提下各自独立开发，且 `events.jsonl` 能被明确规定为唯一会话事实源。

## Acceptance Criteria（验收标准）

1. **字段完整性**：`DomainEvent` 必须包含以下字段：`schema_version`、`event_id`、`event_type`、`aggregate_type`、`aggregate_id`、`session_id`、`sequence`、`causation_id`、`correlation_id`、`occurred_at`、`actor.type`、`actor.id`、`payload`、`source_refs`、`privacy_class`、`audit_summary`。[Source: mvp_execution_design.md#2.2 DomainEvent schema, 191-227行][Source: contraction.md#1.2 DomainEvent schema, 28-50行]
2. **schema_version 固定值**：`schema_version` 必须固定为字符串 `"domain_event.v1"`。[Source: mvp_execution_design.md#2.2 DomainEvent schema, 196行][Source: contraction.md#1.2 DomainEvent schema, 34行]
3. **event_id 唯一性约束**：`event_id` 必须全局唯一，不复用；schema 校验层面至少检查格式非空且字符串类型，唯一性检查留给 EventStore（Story 2-1）在追加时强制。[Source: mvp_execution_design.md#2.2 DomainEvent schema, 218-225行 必需约束表][Source: contraction.md#1.2 DomainEvent schema, 35行]
4. **sequence 单调递增约束**：`sequence` 必须是整数，且在 schema 文档中明确声明"单会话内严格递增"这一契约规则（该递增性的强制执行属于 EventStore 职责，本 Story 只声明规则本身）。[Source: mvp_execution_design.md#2.2 DomainEvent schema, 223行][Source: contraction.md#1.2 DomainEvent schema, 40行]
5. **event_type 枚举覆盖 16 个值**：`event_type` 只能取以下 16 个值之一：`resume_registered`、`job_registered`、`session_created`、`coverage_plan_generated`、`question_created`、`answer_submitted`、`feedback_generated`、`conflict_detected`、`conflict_resolved`、`next_actions_generated`、`session_ended`、`report_generated`、`story_candidate_added`、`story_card_upserted`、`story_card_confirmed`、`runtime_error_recorded`。逐行核对 `mvp_execution_design.md` 第 231-247 行代码块与 `contraction.md` 第 55-70 行表格，两处一致，共 16 个值。schema 中必须逐一列出这 16 个值，不得多也不得少。[Source: mvp_execution_design.md#2.2 DomainEvent schema, 229-248行][Source: contraction.md#1.2 DomainEvent schema 允许事件枚举表, 51-70行]
6. **actor.type 枚举约束**：`actor.type` 只能取 `user`、`runtime`、`agent`、`tool` 四个值之一。[Source: mvp_execution_design.md#2.2 DomainEvent schema, 207-210行][Source: contraction.md#1.2 DomainEvent schema, 44行]
7. **payload 必须匹配 event_type 专属结构**：schema 文档必须为 EVENT CONTRACT MATRIX（事件契约矩阵）中列出的每个 `event_type` 声明其 payload 必需字段列表（例如 `answer_submitted` 需要 `answer_id`、`question_id`、`answer_text`；`report_generated` 需要 `report_id`、`path`、`draft_id`、`review_id`、`sample_limitations`）。[Source: contraction.md#5. EVENT CONTRACT MATRIX, 556-575行]
8. **source_refs 引用规则**：schema 文档必须声明——除 `resume_registered`、`job_registered` 等原始输入事件外，其余由 Agent 生成内容触发的事件（如 `question_created`、`feedback_generated`、`conflict_detected`、`report_generated`、`story_candidate_added`、`story_card_upserted`）必须提供非空 `source_refs`（引用 `SourceRef`，复用 Story 0-1 的定义，本 Story **不重新定义** `SourceRef`）。[Source: mvp_execution_design.md#2.2 DomainEvent schema, 226行][Source: contraction.md#4.5 source_ref policy, 544-554行]
9. **audit_summary 不含隐藏思维链**：schema 文档必须声明 `audit_summary` 可保存可读摘要，但不得包含 hidden chain-of-thought（隐藏思维链）。[Source: mvp_execution_design.md#2.2 DomainEvent schema, 227行][Source: contraction.md#1.2 DomainEvent schema, 49行]
10. **失败 fixture — sequence 不连续**：提供一个失败样例：同一会话内两条事件的 `sequence` 分别为 `1` 和 `3`（跳过 2），必须被校验判定为不合法（不连续）。
11. **失败 fixture — event_type 非枚举值**：提供一个失败样例：`event_type` 取值为 `"question_deleted"`（不在 16 个允许值中），必须被校验判定为不合法。
12. **失败 fixture — payload 缺字段**：提供一个失败样例：`event_type="answer_submitted"` 但 `payload` 缺少 `answer_text` 字段，必须被校验判定为不合法。
13. **失败 fixture — 缺少必需顶层字段**：提供一个失败样例：完全缺失 `session_id` 字段，必须被校验判定为不合法。
14. **成功 fixture 齐备**：至少提供 2 个成功 fixture，分别覆盖 (a) 无需 `source_refs` 的原始输入事件（如 `resume_registered`）；(b) 需要 `source_refs` 的 Agent 生成事件（如 `question_created` 或 `feedback_generated`）。
15. **不得重新定义 SourceRef/PrivacyClass**：本 Story 的 schema 文档中，`source_refs` 字段类型和 `privacy_class` 字段类型必须显式引用（reference）Story 0-1 产出的 `contracts/common_types.schema.json` 中的 `SourceRef` 和 `PrivacyClass` 定义，不得在 `contracts/events.schema.json` 内重复声明这两个类型的字段结构或枚举值。

## Tasks / Subtasks（任务/子任务）

- [x] 设计并撰写 `contracts/events.schema.json`：定义 `DomainEvent` 顶层字段结构（对应 AC1-AC4、AC6、AC9）
- [x] 在 `contracts/events.schema.json` 中声明 `event_type` 16 个枚举值（对应 AC5）
- [x] 为 EVENT CONTRACT MATRIX 中每个 `event_type` 编写 payload 专属字段清单（可作为 schema 内嵌 `oneOf`/`allOf` 声明，或独立映射表文档）（对应 AC7）
- [x] 声明 `source_refs` 引用规则与 `audit_summary` 隐私规则（对应 AC8、AC9）
- [x] 显式引用 Story 0-1 的 `SourceRef`/`PrivacyClass` 定义，不重复声明（对应 AC15）
- [x] 撰写 `contracts/fixtures/domain_event_valid.json`（至少 2 条，对应 AC14）
- [x] 撰写 `contracts/fixtures/domain_event_invalid.json`（至少 4 条，覆盖 AC10-AC13）
- [x] 撰写最小 schema validator 说明（标准库实现，覆盖枚举校验、payload 字段校验、sequence 连续性规则声明）

### Review Follow-ups（审计跟进）

- [x] [AI-Review][P1] 修复 `runtime_error_recorded` 的 `source_refs` 策略：不再强制非空，改为推荐提供命令或任务来源；补充空 `source_refs` 的通过 fixture，并同步测试断言。

## Dev Notes（开发说明）

### 实现边界

本 Story 属于 **CONTRACT_LAYER（契约层）** 控制域，对应 EPIC 0 Contract Bootstrap。

- 本 Story **只声明** `DomainEvent` 的 schema、事件枚举和 payload 结构规则。
- 本 Story **不拥有** STATE（状态）、FLOW（流程）、EXECUTION（执行）、TOOL ACCESS（工具访问）或 MEMORY（记忆）。
- 特别注意：`sequence` 严格递增、`event_id` 全局唯一、`events.jsonl` 只追加不覆盖，这些是**运行时强制规则**，本 Story 只在 schema 文档中**声明**这些规则，不实现真正的追加/校验逻辑——那是 EPIC 2（Story 2-1 EventStore append）的职责。[Source: contraction.md#0. Contract Layer Invariants, 7-16行 CL-INV-01]

### 契约不变量

- **FA-INV-09**：`events.jsonl` 是事实源，`state.json` 是可重建快照——本 Story 定义的 `DomainEvent` 正是 `events.jsonl` 的唯一写入单元。
- **FA-INV-10**：`blocking_issue=fact_conflict` 是正交阻塞标记，不是第四种生命周期状态——本 Story 的 `conflict_detected`/`conflict_resolved` payload 设计必须与此保持一致，不得暗示存在第四个 `lifecycle_state` 值。
[Source: final-architecture-v1.md#5. 最终不变量, 247-260行]

- **CL-INV-04**：`events.jsonl` 是唯一会话事实源；`state.json` 是可重建快照。
- **CL-INV-05**：`blocking_issue=fact_conflict` 是正交阻塞标记，不是第四种 lifecycle state。
- **CL-INV-06**：Agent 输出必须降级为 `AgentDraft` 或 `ReviewResult`——`DomainEvent` 是 Runtime 提交的最终产物，不是 Agent 的直接输出。
[Source: contraction.md#0. Contract Layer Invariants, 7-16行]

### 可修改/新增的文件位置

- `superinterviewer/contracts/events.schema.json`（新增）
- `superinterviewer/contracts/fixtures/domain_event_valid.json`（新增）
- `superinterviewer/contracts/fixtures/domain_event_invalid.json`（新增）

不得修改 `common_types.schema.json`（Story 0-1 拥有）或 `state.schema.json`（Story 0-3 拥有）或 `agent_draft.schema.json`（Story 0-4 拥有）。

### 不得越过的控制边界

本 Story **绝不能**：

- 实现真正的事件追加/持久化逻辑（写 `events.jsonl` 文件）——EPIC 2 职责。
- 实现从事件重放重建 `state.json` 的逻辑——EPIC 2 职责。
- 实现 Runtime 的 `commit_domain_event` 提交编排——EPIC 1 职责。
- 生成任何 Agent 内容或 Tool 执行结果。

[Source: epics_v2-1.md#EPIC 0 CONTRACT BOOTSTRAP, 273-305行 Scope.out][Source: execution_graph.md#L0 — Contract Bootstrap Layer, 9-21行 L0.C1]

### 依赖前置

- 本 Story 复用 Story 0-1 定义的 `SourceRef` 与 `PrivacyClass`，**不得重新定义**。若 Story 0-1 尚未完成，本 Story 的开发代理应先阅读 Story 0-1 文件中给出的字段名和枚举 token 作为权威定义；两者可并行开发，但集成校验（例如通过引用路径 `$ref` 指向 `common_types.schema.json`）应在两者字段名确定后进行。
- 本 Story 不复用 Story 0-3（SessionState）或 Story 0-4（AgentDraft）的任何定义，也不被它们依赖于本 Story 完成——三者互相独立，可完全并行。
- 本组 4 个 Story（0-1、0-2、0-3、0-4）均属于 L0 Contract Bootstrap，**无前置依赖**。[Source: execution_graph.md#L0 — Contract Bootstrap Layer, 9-21行]

### fake/stub/real runtime 策略

- **fake（假实现）**：提供最小成功 fixture（AC14）与失败 fixture（AC10-AC13）。
- **stub（桩实现）**：提供 schema validator stub，供 EPIC 2（EventStore）、EPIC 1（Runtime）、EPIC 5（Memory）在其真实实现完成前，先用本 Story 的校验函数对齐字段语义。
- **real runtime（真实运行时）**：**不需要**。本 Story 不涉及任何真实文件写入或事件重放。
[Source: epics_v2-1.md#CONTRACT PROJECTION LAYER EPIC 0, 362-384行 Mock Strategy][Source: execution_graph.md#MOCK STRATEGY MAP, 190行]

### 测试方式

- 不得新增 `requirements.txt` 之外的第三方依赖（当前只有 `openai-agents>=0.17.7`）。若需要结构校验，使用 Python 标准库手写校验函数：
  - 顶层字段存在性检查。
  - `event_type` 枚举检查（16 个允许值）。
  - `actor.type` 枚举检查（4 个允许值）。
  - `payload` 按 `event_type` 分派到对应的必需字段清单校验（可用字典映射 `event_type -> required_payload_fields` 实现，避免复杂 schema 库）。
  - `sequence` 类型检查为整数；序列连续性检查可作为独立函数（输入一组事件列表，检查 `sequence` 是否从某个起点严格递增 1），用于验证失败 fixture AC10。
- 每个失败 fixture 必须能定位到具体违规原因（枚举越界 / 缺字段 / 序列不连续），便于后续 EventStore 实现复用同一套校验逻辑思路。

## Project Structure Notes（项目结构说明）

```text
superinterviewer/
  contracts/
    common_types.schema.json      <- Story 0-1 拥有，本 Story 只引用
    command.schema.json           <- Story 0-1 拥有
    events.schema.json            <- 本 Story 产出
    fixtures/
      domain_event_valid.json     <- 本 Story 产出
      domain_event_invalid.json   <- 本 Story 产出
```

[Source: mvp_execution_design.md#0. 编码入口结论, 15-42行]

### References（来源引用）

- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md#5. 最终不变量, 247-260行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#2.2 DomainEvent schema, 191-248行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#3.3 Strict Ownership Rules, 600-621行（测试门禁：DomainEvent 追加后可重建同一 state.json）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#0. Contract Layer Invariants, 7-16行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#1.2 DomainEvent schema, 28-70行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#4.5 source_ref policy, 544-554行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#5. EVENT CONTRACT MATRIX, 556-575行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md#EPIC 0 CONTRACT BOOTSTRAP, 273-305行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md#CONTRACT PROJECTION LAYER EPIC 0, 362-384行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#L0 — Contract Bootstrap Layer, 9-21行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#MOCK STRATEGY MAP, 186-196行]

说明：参考质量基准文件 `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/stories/E-01/E-01_story.md` 在当前工作区中不存在，故本 Story 未能对照该文件校验格式，改为严格遵循任务指令中给出的章节结构模板。

## Change Log

- 2026-07-02：实现 0-2 DomainEvent schema、成功/失败 fixtures（样例数据）和标准库 unittest（单元测试）契约校验，并将 Story 状态推进到 `review`。
- 2026-07-02：修复 code review P1，`runtime_error_recorded` 从强制 `source_refs` 调整为 recommended（推荐）策略，Story 保持 `review` 等待复审。
- 2026-07-02：状态登记：复审报告 Verdict 为 `PASS`、Done Eligibility 为 `YES`，将 Story 状态登记为 `done`。

## Dev Agent Record（开发代理记录）

### Agent Model Used

GPT-5 Codex

### Debug Log References

- 预检报告 `_bmad-output/implementation-artifacts/audits/preflight/0-2-domain-event-schema-preflight-20260702-1726.md` Verdict 为 `GO`。
- 再次核对 0-1 Story 状态为 `done`、sprint 状态为 `done`，且 8 个 0-1 schema / fixture 产物均存在。
- `python -m unittest tests.test_domain_event_contract`：红阶段因 0-2 三个目标产物缺失失败；实现后 4 个测试通过。
- `python -B -m unittest discover`：完整标准库 unittest 发现路径执行，14 个测试通过。
- `python -m json.tool superinterviewer\contracts\events.schema.json | Out-Null`：新增 schema 可解析。
- `python -m json.tool superinterviewer\contracts\fixtures\domain_event_valid.json | Out-Null`：成功 fixture 可解析。
- `python -m json.tool superinterviewer\contracts\fixtures\domain_event_invalid.json | Out-Null`：失败 fixture 可解析。
- `python -m py_compile tests\test_domain_event_contract.py`：新增测试文件可编译。
- LSP diagnostics on `tests/test_domain_event_contract.py`：No diagnostics found。
- `rg -n "Any|type: ignore|pyright: ignore|except Exception|except BaseException|import asyncio|pandas|cast\(" tests\test_domain_event_contract.py`：无命中。
- Review fix 红阶段：先更新 `tests/test_domain_event_contract.py`，`python -B -m unittest tests.test_domain_event_contract` 失败于 `x-source-refs-policy`，证明当前 schema 仍错误强制 `runtime_error_recorded`。
- Review fix 绿阶段：修复 `superinterviewer/contracts/events.schema.json` 并补充 `domain_event_valid.json` 中 `runtime_error_recorded` 空 `source_refs` 成功样例后，`python -B -m unittest tests.test_domain_event_contract`：4 个测试通过。
- Review fix 回归：`python -B -m unittest discover`：14 个测试通过。
- Review fix JSON 检查：`python -m json.tool` 分别验证 `events.schema.json`、`domain_event_valid.json`、`domain_event_invalid.json` 均可解析。
- Review fix Python 检查：`python -m py_compile tests\test_domain_event_contract.py` 通过；LSP diagnostics on `tests/test_domain_event_contract.py`：No diagnostics found。
- Review fix 禁用模式检查：大小写敏感检查 `Any|type: ignore|pyright: ignore|except Exception|except BaseException|import asyncio|pandas|cast\(` 无命中；边界检查仅命中测试读取 fixture 的 `Path` / `open`。

### Completion Notes List

- 已落地 `DomainEvent` schema（结构定义），覆盖 `schema_version` 固定值、顶层必需字段、`event_id` 非空字符串、`sequence` 整数与单会话严格递增声明、`actor.type` 四值枚举、`audit_summary` 禁止 hidden chain-of-thought（隐藏思维链）。
- 已逐一声明 16 个允许 `event_type`，并以 `x-payload-required-fields` 固化 EVENT CONTRACT MATRIX（事件契约矩阵）中每个事件的 payload 必需字段。
- 已通过 `$ref` 引用 `common_types.schema.json#/$defs/SourceRef` 与 `common_types.schema.json#/$defs/PrivacyClass`，未在 `events.schema.json` 内重复定义两者。
- 已声明 `source_refs` 策略：`resume_registered` / `job_registered` 可为空；`runtime_error_recorded` 推荐提供命令或任务来源但不强制非空；其余已列入 `required_non_empty_for` 的事件要求非空来源引用。
- 已修复审计 P1：`runtime_error_recorded` 不再被错误纳入强制非空 `source_refs` 策略，并通过 valid fixture 覆盖空 `source_refs` 的通过路径，同时保留 payload 必需字段校验。
- 已提供 3 条成功 fixture，覆盖原始输入事件、需要 `source_refs` 的生成类事件，以及 `runtime_error_recorded` 可空 `source_refs` 事件。
- 已提供 5 条失败 fixture，覆盖 sequence 不连续、非法 `event_type`、`answer_submitted` payload 缺字段、缺少 `session_id`，以及生成内容缺少 `source_refs` 的边界路径。
- 校验逻辑只存在于对应测试文件中作为标准库 contract check（契约检查）；未实现 EventStore 追加、Runtime 流程、Agent 输出、Tool 执行或 Memory 读动作。
- 状态登记已完成：依据复审报告 `PASS` / `YES` 结论，Story 与 sprint-status 均由 `review` 推进为 `done`。

### File List

- `_bmad-output/implementation-artifacts/stories/0-2-domain-event-schema.md`
- `_bmad-output/implementation-artifacts/sprint-status.yaml`
- `superinterviewer/contracts/events.schema.json`
- `superinterviewer/contracts/fixtures/domain_event_valid.json`
- `superinterviewer/contracts/fixtures/domain_event_invalid.json`
- `tests/test_domain_event_contract.py`
- `_bmad-output/implementation-artifacts/audits/fixes/0-2-domain-event-schema-fix-20260702-1808.md`
