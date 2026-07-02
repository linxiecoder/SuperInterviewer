# Story 0-8: CliViewModel 结构定义

Status: ready-for-dev

## Story

作为 Contract Layer（契约层）的实现者，
我想为 `CliViewModel` 建立机器可校验的 schema（结构定义），包含状态感知的 `allowed_actions` 枚举全集与明确的禁止字段声明，
以便 CLI（命令行界面）与 Runtime 之间只通过这一份唯一、稳定的用户可见输出模型通信，且该模型在结构上就无法泄露事件提交意图、流程控制意图或未脱敏的隐私正文。

**本 Story 是 EPIC 0 契约系列中最关键的一个**：`CliViewModel` schema 是 P1/P2 遗留问题（CLI 展示逻辑与 Runtime 内部状态耦合、隐私泄露风险）的权威解决点。本 Story 必须以 `mvp_execution_design.md` 第 2.7 节（第 429-536 行）为唯一权威来源；`contraction.md` 第 1.7 节（第 207-331 行）仅用于交叉核对，若有细节差异，以 `mvp_execution_design.md` 为准。经核对，两份文档在字段、枚举、JSON 示例、禁止字段声明上完全一致，无冲突需要裁决。

## Acceptance Criteria（验收标准）

### 顶层字段（逐字段核对，来源：`mvp_execution_design.md` 第 433-536 行）

1. 新增 `contracts/cli_view_model.schema.json`，`schema_version` 字段固定为 `cli_view_model.v1`。
2. `session_id`：类型 `string or null`；无活跃会话时为 `null`。
3. `lifecycle_state`：类型 `enum or null`；只能是 `in_progress`、`pending_report`、`completed` 或 `null`（无会话时）。此枚举投影自 0-3（SessionState schema）的 `lifecycle_state` 字段，本 Story 只引用不重新定义其业务含义，但需要在本 schema 中显式声明该枚举值集合（因为 `CliViewModel` 是独立的输出契约，不能要求消费者反向依赖 `SessionState` 的完整 schema）。
4. `blocking_issue`：类型 `enum or null`；只能是 `null` 或 `fact_conflict`。
5. `state_decision`：类型 `enum`；只能是 `Allowed`、`Blocked`、`ReadOnly`。
6. `allowed_actions`：类型 `list`；每项是一个对象，必须包含 `action`（枚举）、`label`（展示文案，字符串）、`reason`（推荐理由字符串或 `null`）三个字段。
7. `current_question`：类型 `object or null`；非空时必须包含 `question_id`、`question_text`、`coverage_id`、`coverage_name`、`rationale`、`source_refs` 六个字段。
8. `feedback_summary`：类型 `object or null`；非空时必须包含 `has_feedback`（布尔）、`score`（可选对象）、`reference_answer_available`（布尔）、`source_refs`（列表）。
9. `feedback_summary.score`（当存在时）：必须包含 `weighted_total`、`dimensions`（列表，每项含 `name`、`weight`、`score`、`rationale`、`gains`、`losses`、`improvements`）、`training_disclaimer`（字符串，且必须包含训练用途边界声明，对应 FR-16，来源：`mvp_execution_design.md` 第 526 行）。
10. `next_actions`：类型 `list`；每项至少包含 `action`、`reason`。来源 FR-9 的四类动作候选（`mvp_execution_design.md` 第 527 行）。
11. `report_path`：类型 `string or null`；报告生成后才有值。
12. `story_deposit_summary`：类型 `object`；必须包含 `candidate_count`（整数）、`unreviewed_card_count`（整数）、`card_paths`（字符串列表）。
13. `message`：类型 `string or null`；用于错误、阻塞或只读提示；不得包含隐藏思维链。
14. `source_refs`：类型 `list[SourceRef]`；复用 0-1 的 `SourceRef` 定义，不重新定义。
15. `privacy_summary`：类型 `string`；脱敏摘要，例如"未返回完整简历或完整回答正文"。

### allowed_actions 枚举全集（AC，必须逐一列出，不得遗漏或新增）

16. `allowed_actions[].action` 枚举必须严格等于以下 13 个值，顺序不作为约束但集合必须完全一致（来源：`mvp_execution_design.md` 第 523 行，与 `contraction.md` 第 318 行完全一致）：
    - `answer`（回答当前问题）
    - `follow_up`（继续追问）
    - `repeat_answer`（重复回答）
    - `select_coverage`（选择考点继续模拟）
    - `end_session`（结束模拟）
    - `generate_report`（生成报告）
    - `deposit_story`（沉淀故事卡片）
    - `handle_conflict`（处理冲突）
    - `view_evidence`（查看证据）
    - `view_report`（查看报告）
    - `view_story_library`（查看故事库）
    - `view_history`（查看历史）
    - `exit`（退出）

    schema 必须在校验层面拒绝任何第 14 个未列出的枚举值。

17. schema 或其配套文档必须说明：`allowed_actions` 是"状态感知"的——即该字段的取值集合必须由 Runtime StateGuard 根据当前 `lifecycle_state`、`blocking_issue`、`state_decision` 动态过滤后生成（例如 `blocking_issue=fact_conflict` 存在时不得展示 `answer`/`generate_report`/`select_coverage` 等继续模拟或报告生成类动作，来源：`mvp_execution_design.md` 第 68 行、第 574 行）。本 Story 只要求 schema 层面允许表达"当前允许的动作子集"，不实现 StateGuard 的过滤判定逻辑（那属于 EPIC 1 的 `1-1-state-guard`）。

### 禁止字段全集（AC，必须逐一列出，不得遗漏或新增）

18. schema 必须显式声明 `CliViewModel`（含其所有嵌套子结构）不得包含以下字段/内容，且校验器检测到任一项时必须判定该 `CliViewModel` 实例无效（来源：`mvp_execution_design.md` 第 536 行、`contraction.md` 第 331 行，两处完全一致）：
    - `event_type`
    - `state_change`
    - `DomainEvent`（作为完整对象或字段名出现）
    - `hidden_chain_of_thought`
    - 完整简历正文（即不得原样嵌入注册简历的完整文本，只能通过 `source_refs` 引用）
    - 完整回答正文（即不得原样嵌入用户回答的完整文本，只能通过 `source_refs` 引用或摘要）
    - 完整故事卡片正文（即不得原样嵌入故事卡片的完整文本，只能通过 `source_refs` 引用或路径）

    对于"完整简历正文/完整回答正文/完整故事卡片正文"三项，由于其是内容语义约束而非字段名约束，schema 层面的可执行校验建议采用以下任一策略并在 Dev Notes 中说明选择：(a) 仅在 schema 描述/注释中留下强制性文档声明，实际内容审查交由 ReviewResult 的 `privacy_valid` 校验项负责（推荐，因为 CliViewModel schema 是结构校验，不适合做正文语义扫描）；(b) 在 fixture 测试中构造"内嵌大段原文"的失败样例，用长度阈值等启发式规则做校验层面的best-effort 拦截（可选增强，非强制）。

19. 提供至少 1 个"结构完整的成功 fixture"（覆盖顶层字段、`allowed_actions` 状态子集、`current_question`、`feedback_summary` 含 `score`、`story_deposit_summary` 等全部分支）与至少 4 个"失败 fixture"：
    - 失败样例 A：`allowed_actions[].action` 出现枚举外的值（如 `"delete_session"`），校验必须拒绝。
    - 失败样例 B：顶层出现禁止字段 `event_type` 或 `state_change`，校验必须拒绝。
    - 失败样例 C：`lifecycle_state` 取值为枚举外的值（如 `"archived"`），校验必须拒绝。
    - 失败样例 D：`feedback_summary.score` 存在但缺少 `training_disclaimer` 字段，校验必须拒绝（对应 FR-16 强制声明）。
    - 建议额外提供一个 `blocking_issue=fact_conflict` 场景下 `allowed_actions` 被正确收窄（只含 `view_evidence`、`handle_conflict`、`end_session` 等，不含 `answer`/`generate_report`）的成功 fixture，用于说明"状态感知"语义（非强制失败样例，但强烈建议纳入以支撑后续 StateGuard 集成测试）。

20. 提供最小校验入口，能对上述 fixtures 逐一执行校验并输出通过/拒绝结果，复用 0-5/0-6/0-7 已建立的校验脚本模式，不重复建立。

21. 本 Story 不得新增、修改任何涉及 `cli/`、`runtime/`（实现）目录下的可执行逻辑；只允许新增/修改 `contracts/` 与其 fixtures 目录下的文件。真正根据 `SessionState` 计算出 `CliViewModel` 实例的渲染逻辑属于 EPIC 7（CLI Interface Layer）与 EPIC 1（Runtime Core Loop），不在本 Story 范围内。

## Tasks / Subtasks

- [ ] Task 1：逐字段核对权威来源（AC #1-#15）
  - [ ] 1.1 逐字段对照 `mvp_execution_design.md` 第 429-536 行 JSON 示例与字段约束表
  - [ ] 1.2 与 `contraction.md` 第 207-331 行交叉核对，确认无字段级差异
  - [ ] 1.3 明确投影关系：`lifecycle_state` 投影自 0-3（SessionState），`allowed_actions`/`state_decision` 投影自 0-3 + StateGuard 决策枚举，`next_actions`/审查相关字段投影自 0-7（ReviewResult 决策枚举语义，仅引用不重定义）
- [ ] Task 2：编写 `contracts/cli_view_model.schema.json` 顶层结构（AC #1-#15）
  - [ ] 2.1 定义顶层字段与类型
  - [ ] 2.2 定义 `current_question`、`feedback_summary`（含 `score.dimensions`）、`story_deposit_summary` 子结构
- [ ] Task 3：定义 `allowed_actions` 枚举全集（AC #16-#17）
  - [ ] 3.1 精确列出 13 个 action 枚举值，逐一核对无遗漏无新增
  - [ ] 3.2 在 schema 描述中写明"状态感知"语义及其与 StateGuard 的关系（不实现判定逻辑）
- [ ] Task 4：声明禁止字段全集（AC #18）
  - [ ] 4.1 对可结构化校验的字段（`event_type`、`state_change`、`DomainEvent`、`hidden_chain_of_thought`）实现 `not` 约束
  - [ ] 4.2 对内容语义类禁止项（完整简历/回答/故事卡片正文）选择策略 (a) 或 (b) 并在 Dev Notes 记录选择理由
- [ ] Task 5：编写 fixtures（AC #19）
  - [ ] 5.1 编写结构完整成功 fixture
  - [ ] 5.2 编写失败 fixture A/B/C/D
  - [ ] 5.3 （建议）编写 `fact_conflict` 状态收窄场景成功 fixture
- [ ] Task 6：编写/复用最小校验入口（AC #20）
- [ ] Task 7：自检控制边界（AC #21）

## Dev Notes（开发说明）

### 实现边界

- 控制边界：**CONTRACT_LAYER（契约层）**。本 Story 只声明 schema、枚举全集、禁止字段全集与校验入口。
- 不拥有：STATE（状态）、FLOW（流程）、EXECUTION（执行）、TOOL ACCESS（工具访问）、MEMORY（记忆）。
- `CliViewModel` 是"Runtime 返回给 CLI 的唯一用户可见输出模型，只表达可渲染状态，不携带事件提交或流程控制意图"（`mvp_execution_design.md` 第 431 行）——这句话是本 Story 的最高优先级实现约束，任何字段设计如果模糊到"可能被误用于携带流程意图"，都应该被拒绝或重新设计。

### 契约不变量（必须遵守）

- FA-INV-01/02/03：Runtime 是唯一 CONTROL_PLANE / STATE OWNER / FLOW OWNER——`CliViewModel` 是 Runtime 单向输出给 CLI 的只读视图，绝不能反向携带可被 CLI 用来绕过 Runtime 的控制信息。
- FA-INV-08：任何框架输出必须先降级为 `AgentDraft`、`ToolResult` 或 `ReviewResult`，再经 Runtime 决策——`CliViewModel` 是这条降级链条最终呈现给用户的出口，它本身不参与决策，只呈现决策结果。
- CL-INV-01：Contract Layer 只声明 schema、枚举、边界规则和校验入口。
- 来源于 `execution_graph.md` 第 157 行 FORBIDDEN DEPENDENCIES："CLI cannot access EventStore directly（CLI 不能直接访问 EventStore）"——CLI 只调用 `SuperInterviewerRuntime.handle_raw_command` 并渲染 `CliViewModel`。这意味着 `CliViewModel` 必须是自包含的、足以驱动全部 CLI 渲染逻辑的唯一数据源，不能设计成"部分字段需要 CLI 另外查询别的接口才能补全"。

### 字段约束表完整核对结果（AC 覆盖表，用于自检）

下表逐项对照 `mvp_execution_design.md` 第 515-533 行字段约束表，确认本 Story AC 已完整覆盖：

| 字段 | 覆盖 AC | 备注 |
|---|---|---|
| `schema_version` | AC #1 | 固定值 |
| `session_id` | AC #2 | string or null |
| `lifecycle_state` | AC #3 | enum or null，投影自 0-3 |
| `blocking_issue` | AC #4 | enum or null |
| `state_decision` | AC #5 | enum |
| `allowed_actions[]` | AC #6, #16, #17 | 含状态感知语义 |
| `allowed_actions[].action` | AC #16 | 13 个枚举值全集 |
| `current_question` | AC #7 | object or null |
| `feedback_summary` | AC #8, #9 | object or null，含 score |
| `feedback_summary.score.training_disclaimer` | AC #9 | FR-16 强制声明 |
| `next_actions[]` | AC #10 | FR-9 四类动作候选 |
| `report_path` | AC #11 | string or null |
| `story_deposit_summary` | AC #12 | object，三个必填子字段 |
| `message` | AC #13 | string or null |
| `source_refs` | AC #14 | list[SourceRef]，复用 0-1 |
| `privacy_summary` | AC #15 | string |
| 禁止字段声明 | AC #18 | 7 项禁止内容全集 |

若实现过程中发现本表与 schema 实现有任一行未覆盖，视为验收未通过。

### allowed_actions 枚举全集（复述，供实现时直接复制核对，不得遗漏或新增）

```text
answer, follow_up, repeat_answer, select_coverage, end_session,
generate_report, deposit_story, handle_conflict,
view_evidence, view_report, view_story_library, view_history, exit
```

共 13 个值。

### 禁止字段全集（复述，供实现时直接复制核对，不得遗漏或新增）

```text
event_type, state_change, DomainEvent, hidden_chain_of_thought,
完整简历正文, 完整回答正文, 完整故事卡片正文
```

共 7 项（4 个结构化字段名 + 3 项内容语义约束）。

### 可修改/新增的文件位置

- `contracts/cli_view_model.schema.json`（新增）
- `contracts/fixtures/cli_view_model/success_full.json`（新增，结构完整成功样例）
- `contracts/fixtures/cli_view_model/success_fact_conflict_narrowed.json`（建议新增，状态收窄场景）
- `contracts/fixtures/cli_view_model/invalid_action_enum.json`（新增，失败样例 A）
- `contracts/fixtures/cli_view_model/invalid_forbidden_field.json`（新增，失败样例 B）
- `contracts/fixtures/cli_view_model/invalid_lifecycle_state.json`（新增，失败样例 C）
- `contracts/fixtures/cli_view_model/invalid_missing_training_disclaimer.json`（新增，失败样例 D）
- 校验入口：复用 0-5/0-6/0-7 建立的 `contracts/validate.py`（若存在）。

### 不得越过的控制边界

- 不得实现 `SuperInterviewerRuntime.handle_raw_command` 的真实渲染逻辑（`mvp_execution_design.md` 第 52 行、第 66 行）——这属于 EPIC 1（Runtime Core Loop）与 EPIC 7（CLI Interface Layer）。
- 不得实现 CLI 侧的 parser（解析器）/renderer（渲染器）——按 `execution_graph.md` 第 196 行 L6 CLI 层策略为「full fake，用 fake Runtime 返回固定 CliViewModel，先验证 parser 和 renderer」，这是 `7-1-cli-shell-fake-runtime` 的范围，本 Story 只需保证 fixtures 中的固定 `CliViewModel` 样例结构合法即可被那个 Story 直接消费。
- 不得实现 StateGuard 对 `allowed_actions` 的动态过滤判定逻辑（`1-1-state-guard`）。

### 依赖前置与类型复用说明

- 依赖 0-1（Common Types & Command Contracts）：`source_refs` 字段类型必须直接复用 0-1 的 `SourceRef` 定义，不重新定义。
- 依赖引用 0-3（SessionState schema）：`lifecycle_state` 枚举值集合（`in_progress`/`pending_report`/`completed`）是从 `SessionState.lifecycle_state` 投影而来（`mvp_execution_design.md` 第 296 行、第 519 行两处定义一致）。本 Story **只引用**该枚举集合用于 `CliViewModel` 的独立声明，**不重新定义**其业务语义，也不建立对 0-3 完整 schema 文件的运行时依赖（`CliViewModel` 是独立可渲染的输出契约，CLI 不应该需要读取 `SessionState` 的完整内部结构）。若 0-3 尚未完成，先按 `mvp_execution_design.md` 第 296 行内嵌该枚举值，并标注 `# TODO: 0-3 合并后核对枚举一致性`。
- 依赖引用 0-7（ReviewResult 决策枚举投影）：`CliViewModel` 本身不直接携带 `ReviewResult.decision` 字段（`decision` 是内部审查结果，不是用户可见字段），但 `message`/`next_actions` 等字段在 Runtime 层面的生成逻辑会受 `ReviewResult` 决策影响。本 Story 只需确保 `CliViewModel` 的字段设计不与 0-7 的三态决策语义冲突，不需要在 schema 中显式引用 `decision` 枚举。
- 与 0-5（ToolRequest/ToolResult）、0-6（SkillContract）为同层并列关系，无直接依赖。
- 下游消费方（不在本 Story 范围内实现）：CLI Shell（EPIC 7）、Runtime `handle_raw_command`（EPIC 1）。

### fake/stub/real runtime 策略

- 按 `execution_graph.md` 第 190 行 MOCK STRATEGY MAP，L0 Contract 层策略为「schema fixtures + validator stub」。
- 按第 196 行 L6 CLI 层策略为「full fake，用 fake Runtime 返回固定 CliViewModel，先验证 parser 和 renderer」——本 Story 产出的 fixtures（尤其是"结构完整成功 fixture"）应设计得足够丰富，能直接被 `7-1-cli-shell-fake-runtime` Story 拿来当作 fake Runtime 的固定返回值使用，减少后续 Story 重新构造测试数据的成本。

### 测试方式

- 使用标准库或项目已引入的 `jsonschema`，复用 0-5/0-6/0-7 的校验模式，不引入新依赖。
- 测试重点：13 个 `allowed_actions` 枚举值的完整性与边界拒绝；7 项禁止字段的检测；`feedback_summary.score.training_disclaimer` 的强制性；`lifecycle_state`/`blocking_issue`/`state_decision` 三个枚举字段的边界拒绝。

### Project Structure Notes（项目结构说明）

- 遵循 `mvp_execution_design.md` 第 30-42 行推荐模块结构；`contracts/` 承载本 Story 全部结构产出。
- 依赖方向：`cli/` 只能依赖 `contracts/`（通过 Runtime 返回值）与 Runtime 的公开接口，不得直接访问 `storage/`（`execution_graph.md` 第 157 行）。

### References（来源引用）

- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#2.7 CliViewModel schema（权威来源，含完整JSON示例）, 第429-536行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#2.7 字段约束表, 第515-533行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#2.7 禁止字段声明, 第534-536行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#2.3 state.json schema（lifecycle_state枚举来源）, 第250-301行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#1.1 Runtime API（handle_raw_command定义）, 第46-80行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#3.2 关键流程状态规则（fact_conflict收窄next_actions场景）, 第566-574行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md#5. 最终不变量 FA-INV-01~10, 第247-260行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#1.7 CliViewModel schema（交叉核对来源）, 第207-331行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#0. Contract Layer Invariants CL-INV-01~06, 第7-16行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md#EPIC 0 Acceptance Criteria（cli_view_model.schema.json验收要求）, 第295行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#L0 — Contract Bootstrap Layer, 第9-21行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#FORBIDDEN DEPENDENCIES（CLI cannot access EventStore directly）, 第150-159行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#MOCK STRATEGY MAP（L6 CLI full fake）, 第186-197行]

## Dev Agent Record（开发代理记录）

### Agent Model Used

待实现时填写

### Debug Log References

待实现时填写

### Completion Notes List

待实现时填写

### File List

待实现时填写
