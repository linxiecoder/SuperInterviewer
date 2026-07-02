---
baseline_commit: NO_VCS
---

# Story 0-1: 通用类型与命令契约（SourceRef / PrivacyClass / Confidence / RawCommand / SessionCommand）

Status: done

## Story

作为 SuperInterviewer 的**契约层（Contract Layer）维护者**，
我想要落地 `SourceRef`、`PrivacyClass`、`Confidence` 三个通用类型（Common Types）以及 `RawCommand`（原始命令）、`SessionCommand`（会话命令）两个命令契约的 schema（结构定义）与最小 fixture（样例数据），
以便后续所有 EPIC（史诗）——Runtime（运行时）、Event Sourcing（事件溯源）、Agent Execution（智能体执行）、Tool & MCP（工具与模型上下文协议）、Memory & Context（记忆与上下文）、Skill System（技能系统）、CLI Interface（命令行界面层）——都能只依赖这份稳定契约，不必等待任何跨域实现细节，也不会在各自 EPIC 文本中重新定义这些类型。

## Acceptance Criteria（验收标准）

1. **SourceRef 字段级约束**：`SourceRef` 必须包含 `source_type`、`source_id`、`path`、`span.start`、`span.end`、`summary` 六个字段；`source_type` 只能取 `resume`、`job`、`session`、`question`、`answer`、`feedback`、`report`、`story_card`、`tool_result` 九个枚举值之一。[Source: contraction.md#1.1 Common Types, 20-26行][Source: mvp_execution_design.md#2.1 Common Types, 172-189行]
2. **PrivacyClass 枚举约束**：`PrivacyClass` 只能取 `public`、`private`、`sensitive` 三个值之一，不得出现第四个值。[Source: contraction.md#1.1 Common Types, 20-26行][Source: mvp_execution_design.md#2.1 Common Types, 172-189行]
3. **Confidence 枚举约束**：`Confidence` 只能取 `high`、`medium`、`low` 三个值之一，不得出现第四个值。[Source: contraction.md#1.1 Common Types, 20-26行][Source: mvp_execution_design.md#2.1 Common Types, 172-189行]
4. **RawCommand 意图枚举覆盖 7 类命令**：`RawCommand` 的 `intent` 字段必须能表达以下 7 类原始命令意图，且与来源契约中文语义逐一对应：创建会话选择简历/岗位/persona、多行回答提交、`/menu`、`/done`、`/exit`、冲突处理选择、报告生成请求。[Source: contraction.md#2.1 RawCommand->SessionCommand mapping, 335-353行]
5. **RawCommand 只生成命令，不写事件**：`RawCommand` 的 schema 中不得出现任何状态写入字段（例如 `event_type`、`state_change`、`lifecycle_state` 写入意图），因为 CLI Shell（命令行外壳）只生成命令，不写事件。[Source: contraction.md#2.1 RawCommand->SessionCommand mapping, 335-353行 第339行约束][Source: final-architecture-v1.md#5. 最终不变量, 247-260行 FA-INV-01/FA-INV-02]
6. **SessionCommand 角色枚举覆盖 7 类命令**：`SessionCommand` 的 `command_role` 字段必须能表达与 `RawCommand.intent` 一一对应的 7 类标准化命令角色：创建会话候选命令、回答提交候选命令、只读菜单命令、结束意图命令、退出/恢复展示命令、冲突处理候选命令、报告请求候选命令。[Source: contraction.md#2.1 RawCommand->SessionCommand mapping, 343-353行 最低映射规则表]
7. **SessionCommand 不做最终流程决策**：`SessionCommand` 的 schema 中禁止出现 `state_decision`、`allowed`、`next_state`、`transition` 等流程决策字段，因为 `route_command` 只做命令标准化，不做最终 flow decision（流程决策），该决策只能由 `StateGuard`（状态守卫）做出。[Source: mvp_execution_design.md#1.1 Runtime API, 46-80行 第67行 route_command 规则][Source: contraction.md#2.1 RawCommand->SessionCommand mapping, 335-353行 第340行约束]
8. **失败 fixture — SourceRef**：提供至少 2 个失败样例：(a) `source_type` 取值为 `"comment"`（不在允许枚举中）；(b) 缺失 `summary` 字段。两者都必须被判定为 schema 校验失败。
9. **失败 fixture — PrivacyClass / Confidence**：提供至少 2 个失败样例：(a) `PrivacyClass` 取值为 `"internal"`（不在枚举中）；(b) `Confidence` 取值为 `"very_high"`（不在枚举中）。两者都必须被判定为 schema 校验失败。
10. **失败 fixture — RawCommand**：提供至少 2 个失败样例：(a) `intent` 取值不在 7 类枚举中（例如 `"unknown_intent"`）；(b) `RawCommand` 携带了禁止字段 `event_type`。两者都必须被判定为 schema 校验失败。
11. **失败 fixture — SessionCommand**：提供至少 2 个失败样例：(a) `SessionCommand` 携带了禁止字段 `next_state`；(b) `command_role` 与来源 `RawCommand.intent` 不在合法映射表内（例如 `intent="menu"` 却映射到 `command_role="create_session_candidate"`）。两者都必须被判定为 schema 校验失败。
12. **成功 fixture 齐备**：每个契约（`SourceRef`、`PrivacyClass`、`Confidence`、`RawCommand`、`SessionCommand`）至少提供 1 个最小成功 fixture，字段齐全且值落在允许枚举内。
13. **命名产出的可追溯声明**：由于源文档（`mvp_execution_design.md`、`contraction.md`）未给出 `RawCommand` / `SessionCommand` 的逐字段 JSON 示例（不同于 `DomainEvent`/`SessionState`/`AgentDraft` 已有完整 JSON 示例），本 Story 产出的具体字段名和枚举 token（英文标识符）是基于契约层中文语义表（第 4 条、第 6 条引用的映射表）的首次工程化命名。Story 文件必须在 Dev Notes 中明确标注这一点，防止后续 Story 误认为这些字段名是源文档直接给出的既定契约。

## Tasks / Subtasks（任务/子任务）

- [x] 设计并撰写 `contracts/common_types.schema.json`（或等价文档化 schema）：定义 `SourceRef`、`PrivacyClass`、`Confidence` 三个类型（对应 AC1、AC2、AC3）
- [x] 设计并撰写 `contracts/command.schema.json`（或等价文档化 schema）：定义 `RawCommand`、`SessionCommand` 两个类型及其枚举（对应 AC4、AC5、AC6、AC7）
- [x] 撰写 `contracts/fixtures/common_types_valid.json` 与 `contracts/fixtures/common_types_invalid.json`（对应 AC8、AC9、AC12）
- [x] 撰写 `contracts/fixtures/raw_command_valid.json` 与 `contracts/fixtures/raw_command_invalid.json`（对应 AC10、AC12）
- [x] 撰写 `contracts/fixtures/session_command_valid.json` 与 `contracts/fixtures/session_command_invalid.json`（对应 AC11、AC12）
- [x] 撰写最小 schema validator 入口说明（校验函数签名与预期行为，不实现完整 Runtime），标注使用标准库或 `jsonschema`（如可用）（对应 AC8-AC12 的可执行校验）
- [x] 在 Dev Notes 中写入命名可追溯声明（对应 AC13）

## Dev Notes（开发说明）

### 实现边界

本 Story 属于 **CONTRACT_LAYER（契约层）** 控制域，对应 EPIC 0 Contract Bootstrap（契约引导层）。

- 本 Story **只声明 schema、枚举、边界规则和校验入口**。
- 本 Story **不拥有** STATE（状态）、FLOW（流程）、EXECUTION（执行）、TOOL ACCESS（工具访问）或 MEMORY（记忆）。[Source: contraction.md#0. Contract Layer Invariants, 7-16行 CL-INV-01]

### 契约不变量

必须遵守并在实现中体现以下不变量：

- **FA-INV-01**：Runtime 是唯一 CONTROL_PLANE（控制面）——本 Story 产出的 `RawCommand`/`SessionCommand` schema 不得暗含任何流程决策能力。
- **FA-INV-02**：Runtime 是唯一 STATE OWNER（状态所有者）——`RawCommand`/`SessionCommand` 不得携带状态写入字段。
- **FA-INV-03**：Runtime 是唯一 FLOW OWNER（流程所有者）——`SessionCommand` 不得携带 `next_state`/`transition` 等流程字段。
- **FA-INV-08**：任何框架输出必须先降级为 `AgentDraft`、`ToolResult` 或 `ReviewResult`，再经 Runtime 决策——与本 Story 无直接实现关系，但 `SourceRef` 是这些降级产物的共同依赖字段，必须保持稳定。
[Source: final-architecture-v1.md#5. 最终不变量, 247-260行]

- **CL-INV-01**：Contract Layer 只声明 schema、枚举、边界规则和校验入口。
- **CL-INV-03**：EPIC 只能消费或实现 contract，不能把 contract 定义埋回 EPIC 文本——因此本 Story 是唯一权威定义 `SourceRef`/`PrivacyClass`/`Confidence`/`RawCommand`/`SessionCommand` 的地方。
- **CL-INV-06**：Agent 输出必须降级为 `AgentDraft` 或 `ReviewResult`；Tool 输出必须降级为 `ToolResult`；任一输出不得绕过 Runtime 影响 state。
[Source: contraction.md#0. Contract Layer Invariants, 7-16行]

### 命名可追溯声明

`RawCommand` / `SessionCommand` 的字段名和枚举 token 是基于 `contraction.md` 与 `mvp_execution_design.md` 中的中文语义映射表做出的首次工程化命名。它们用于本 Story 的 contract（契约）产出和后续 Story 对齐，不应被解读为源文档直接给出的既定契约；这不是源文档直接给出的既定契约。后续若需要调整命名，必须通过契约变更显式更新本 Story 产物，而不能在 Runtime、CLI 或 Agent 层暗自重定义。

### 可修改/新增的文件位置

对齐 `mvp_execution_design.md` 推荐目录结构 `superinterviewer/contracts/`：[Source: mvp_execution_design.md#0. 编码入口结论, 15-42行]

- `superinterviewer/contracts/common_types.schema.json`（新增）
- `superinterviewer/contracts/command.schema.json`（新增）
- `superinterviewer/contracts/fixtures/common_types_valid.json`（新增）
- `superinterviewer/contracts/fixtures/common_types_invalid.json`（新增）
- `superinterviewer/contracts/fixtures/raw_command_valid.json`（新增）
- `superinterviewer/contracts/fixtures/raw_command_invalid.json`（新增）
- `superinterviewer/contracts/fixtures/session_command_valid.json`（新增）
- `superinterviewer/contracts/fixtures/session_command_invalid.json`（新增）

不得修改本 Story 范围之外的目录（`cli/`、`runtime/`、`agents/`、`context/`、`storage/`、`skills/`、`tools/` 均不属于本 Story）。

### 不得越过的控制边界

本 Story **绝不能**：

- 实现 Runtime 流程决策（例如真正的 `route_command`、`StateGuard` 逻辑实现）——这是 EPIC 1 / Story 1-2 `CommandRouter` 的职责。
- 实现 Agent 内容生成——这是 EPIC 3 的职责。
- 实现 Tool 执行——这是 EPIC 4 的职责。
- 实现 Memory 持久化（`events.jsonl`、`state.json` 的读写）——这是 EPIC 2 / EPIC 5 的职责。
- 实现 CLI 交互（真正采集用户输入）——这是 EPIC 7 的职责。

[Source: epics_v2-1.md#EPIC 0 CONTRACT BOOTSTRAP, 273-305行 Scope.out][Source: execution_graph.md#FORBIDDEN DEPENDENCIES, 150-159行]

### 依赖前置

本组 4 个 Story（0-1、0-2、0-3、0-4）均属于 L0 Contract Bootstrap，**无前置依赖**，可立即并行开始。[Source: execution_graph.md#L0 — Contract Bootstrap Layer, 9-21行][Source: execution_graph.md#STORY EXECUTION ORDER, Story 1 行 206]

复用关系：

- 0-2（DomainEvent）、0-3（SessionState）、0-4（AgentDraft）都复用本 Story 定义的 `SourceRef`、`PrivacyClass`、`Confidence`，**不得重新定义**这三个类型。
- 本 Story 不反向依赖 0-2/0-3/0-4，因此本 Story 可以先完成，也可以与其余 3 个 Story 完全并行开发；若并行开发，各 Story 的开发代理必须以本文件中定义的 `SourceRef`/`PrivacyClass`/`Confidence` 字段名和枚举值为唯一权威版本，出现冲突以本 Story 文件为准（因为它是 EPIC 0 中最基础的通用类型 Story）。

### fake/stub/real runtime 策略

- **fake（假实现）**：为 `SourceRef`、`PrivacyClass`、`Confidence`、`RawCommand`、`SessionCommand` 各提供最小成功 fixture（见 AC12）。
- **stub（桩实现）**：提供 schema validator stub——一个可独立调用的最小校验函数（或函数集合），用于后续 EPIC（尤其 EPIC 1 CommandRouter、EPIC 7 CLI）在其自身实现完成前，先对齐字段与枚举语义。
- **real runtime（真实运行时）**：**不需要**。本 Story 不需要接入任何真实 Runtime、真实 Agent 或真实存储。
[Source: epics_v2-1.md#CONTRACT PROJECTION LAYER EPIC 0, 362-384行 Mock Strategy][Source: execution_graph.md#MOCK STRATEGY MAP, L0 Contract 行 190]

### 测试方式

- 不引入新的第三方依赖：当前 `requirements.txt` 只有 `openai-agents>=0.17.7`，本 Story **不得**新增 `jsonschema` 或其他第三方校验库依赖。若需要结构校验，应使用 Python 标准库（例如手写字段存在性检查 + 枚举值检查函数，或使用 `dataclasses` + 手写 `validate()` 函数）实现最小校验器。
- 校验方式：对每个 schema 编写一个最小校验函数（输入字典，输出校验通过/失败 + 失败原因），分别用成功 fixture 和失败 fixture 驱动断言：
  - 成功 fixture 必须通过校验。
  - 每个失败 fixture 必须被拒绝，且拒绝原因可对应到具体字段或枚举违规（例如"`source_type` 不在允许枚举中"、"`SessionCommand` 包含禁止字段 `next_state`"）。
- 测试产物建议放在 `superinterviewer/contracts/` 同级或后续测试目录中，具体测试框架选择留给实现阶段决定，但不得引入 `requirements.txt` 之外的新依赖。

## Project Structure Notes（项目结构说明）

对齐 `mvp_execution_design.md` 第 0 节推荐目录结构：

```text
superinterviewer/
  cli/
  runtime/
  agents/
  context/
  storage/
  skills/
  tools/
  contracts/        <- 本 Story 的产出落在这里
    common_types.schema.json
    command.schema.json
    fixtures/
      common_types_valid.json
      common_types_invalid.json
      raw_command_valid.json
      raw_command_invalid.json
      session_command_valid.json
      session_command_invalid.json
```

`contracts/` 保存共享数据类型；所有其他层只能依赖 `contracts/`，不得越层调用实现。[Source: mvp_execution_design.md#0. 编码入口结论, 15-42行]

### References（来源引用）

- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md#5. 最终不变量, 247-260行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#0. 编码入口结论, 15-42行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#1.1 Runtime API, 46-80行（第66-67行 route_command 规则）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#2.1 Common Types, 172-189行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#3.3 Strict Ownership Rules, 600-621行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#0. Contract Layer Invariants, 7-16行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#1.1 Common Types, 20-26行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#2.1 RawCommand->SessionCommand mapping, 335-353行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md#EPIC 0 CONTRACT BOOTSTRAP, 273-305行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md#CONTRACT PROJECTION LAYER EPIC 0, 362-384行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#L0 — Contract Bootstrap Layer, 9-21行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#FORBIDDEN DEPENDENCIES, 150-159行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#MOCK STRATEGY MAP, 186-196行（L0 Contract 行 190）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#STORY GRANULARITY NOTE, 279-291行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/prd-rewritten-v2.1.md#FR-8 状态感知菜单, 191-201行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/prd-rewritten-v2.1.md#FR-9 四类下一步动作, 203-213行]

说明：参考质量基准文件 `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/stories/E-01/E-01_story.md` 在当前工作区中不存在，故本 Story 未能对照该文件校验格式，改为严格遵循任务指令中给出的章节结构模板。

## Change Log

- 2026-07-02：实现 0-1 通用类型与命令契约 schema、fixtures（样例数据）和标准库 unittest（单元测试）校验，并将 Story 状态推进到 `review`。
- 2026-07-02：状态登记：复审报告 Verdict 为 `PASS`、无 P0/P1 未关闭、阻塞性修复为无，将 Story 状态从 `review` 登记为 `done`。

## Dev Agent Record（开发代理记录）

### Agent Model Used

GPT-5 Codex

### Debug Log References

- `python -m unittest tests.test_contract_schemas`：红绿循环中逐任务执行，最终 10 个测试通过。
- `python -B -m unittest discover`：完整标准库测试发现路径执行，10 个测试通过。
- `python -m json.tool <contract-json> NUL`：8 个 schema / fixture JSON 文件均可解析。
- `rg -n "Any|type: ignore|pyright: ignore|except Exception|except BaseException|import asyncio|pandas|cast\\(" tests\\test_contract_schemas.py`：未发现显式 escape hatch。
- `codegraph.cmd explore ...`：当前 `.codegraph/` 目录未提供可用索引，按工具提示回退到普通文件读取与测试验证。

### Completion Notes List

- 已落地 `SourceRef`、`PrivacyClass`、`Confidence` schema（结构定义），并覆盖必填字段与枚举约束。
- 已落地 `RawCommand` 与 `SessionCommand` schema，包含 7 类 intent / command_role 映射，并禁止事件写入、状态写入与流程决策字段。
- 已提供 common types、RawCommand、SessionCommand 的成功 / 失败 fixtures，失败路径覆盖非法枚举、缺失字段、禁止字段和映射不一致。
- 已在 schema 中记录最小 validator stub（校验器桩）入口说明，明确标准库优先、不接入 Runtime（运行时）。
- 已在 Dev Notes 中加入命名可追溯声明，明确 RawCommand / SessionCommand 字段名和枚举 token 属于首次工程化命名。
- 状态登记：基于复审报告 `_bmad-output/implementation-artifacts/audits/code-review/0-1-common-types-and-command-contracts-review-20260702-1615.md` 的 `PASS` 结论与无阻塞性修复记录，已登记为 `done`。

### File List

- `_bmad-output/implementation-artifacts/stories/0-1-common-types-and-command-contracts.md`
- `_bmad-output/implementation-artifacts/sprint-status.yaml`
- `superinterviewer/contracts/common_types.schema.json`
- `superinterviewer/contracts/command.schema.json`
- `superinterviewer/contracts/fixtures/common_types_valid.json`
- `superinterviewer/contracts/fixtures/common_types_invalid.json`
- `superinterviewer/contracts/fixtures/raw_command_valid.json`
- `superinterviewer/contracts/fixtures/raw_command_invalid.json`
- `superinterviewer/contracts/fixtures/session_command_valid.json`
- `superinterviewer/contracts/fixtures/session_command_invalid.json`
- `tests/__init__.py`
- `tests/test_contract_schemas.py`
