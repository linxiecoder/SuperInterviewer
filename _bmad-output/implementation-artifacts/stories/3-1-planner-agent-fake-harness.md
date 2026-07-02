# Story 3-1: PlannerAgent fake harness（考点覆盖计划草稿，无模型密钥时返回固定结构）

Status: ready-for-dev

## Story

作为 Agent Execution Layer（智能体执行层，EPIC 3）的开发者，
我想要实现 `PlannerAgent` 的 fake harness（假执行壳）——即 `AgentHarness.run(task, context, skill)` 在无模型密钥（或强制 fake 模式）时，基于传入的 `AgentTask` 和 `ContextPack` 返回一个结构合法、字段齐备的 `AgentDraft`（`output_type=coverage_plan`），
以便 Runtime（EPIC 1）、RuntimeValidationGate（Story 1-3）和后续 EventStore 提交路径（EPIC 2）可以在不接入真实模型的前提下，先跑通"创建会话 -> 生成初始考点分布 -> Reviewer 审查 -> 提交 `coverage_plan_generated` 事件"的完整闭环，验证 Agent 输出边界（只返回 `coverage_plan`，不写状态、不决定流程）。

本 Story **不实现**真实模型调用，也**不依赖**任何 Skill 内容定义 Story（6-3 `coverage_plan_v1` 的 prompt template）。fake harness 只需返回固定/半固定结构的 `AgentDraft`，字段值来自对 `ContextPack` 的浅层读取（如回填 `session_id`、`task_id`）加上硬编码的考点列表骨架，不涉及任何自然语言生成推理。

## Acceptance Criteria（验收标准）

1. **接口签名**：实现 `PlannerAgentFakeHarness`（或等价命名的类/函数），符合 `AgentHarness.run(task: AgentTask, context: ContextPack, skill: SkillContract) -> AgentDraft` 签名（`mvp_execution_design.md` 第 87-88 行）。
2. **output_type 固定为 coverage_plan**：返回的 `AgentDraft.output_type` 必须固定为 `"coverage_plan"`，`agent_id` 必须固定为 `"PlannerAgent"`。
3. **至少 3 个后端/服务端工程考点**：`content.coverage` 数组长度 >= 3（对齐 FR-4 验收标准："每个会话至少包含 3 个后端/服务端工程考点"，`prd-rewritten-v2.1.md` 第 148-156 行）；每条考点包含 `coverage_id`、`name`、`weight`、`rationale`、`initial_status`、`source_refs`。
4. **考点语境固定为后端/服务端工程**：fake harness 硬编码返回的考点名称必须全部落在后端/服务端软件工程语境内（例如"分布式系统设计""数据库与存储""并发与性能"），不得出现前端/产品/销售等无关考点（呼应 FR-4 验收标准"考点不得脱离后端/服务端软件工程岗位语境"）。
5. **回填动态字段**：`draft_id`、`task_id`、`session_id`、`skill_id`、`created_at` 必须从传入的 `task`（`AgentTask`）和调用时刻动态生成/回填，不得是硬编码的固定字符串（`task_id`/`session_id` 必须与传入 `task.task_id`/`task.session_id` 一致）。
6. **source_refs 非空**：`AgentDraft.source_refs`（顶层）与每条 `content.coverage[].source_refs` 都必须非空，且其 `source_id` 引用 `ContextPack` 中实际存在的简历/岗位片段 ID（若 `ContextPack` 提供了片段 ID，fake harness 必须引用它；若未提供，使用占位 ID 并在 `warnings` 中注明"ContextPack 未提供片段 ID，使用占位引用"）。
7. **confidence 与 audit_summary**：`AgentDraft.confidence` 必须是 Story 0-1 定义的 `Confidence` 枚举值之一（`high`/`medium`/`low`，fake harness 场景下建议固定为 `"medium"` 并在 `audit_summary` 中说明"此为 fake harness 固定输出，未调用真实模型"）；`audit_summary` 不得包含隐藏思维链。
8. **禁止字段检查**：返回的 `AgentDraft` 顶层与 `content` 内部递归扫描，均不得出现 `next_state`、`state_change`、`transition`、`commit_intent`、`event_type`（`contraction.md` 第 128-136 行）。
9. **不决定流程**：`PlannerAgentFakeHarness` 的返回值中不得包含任何"下一步动作"字段（`next_state`/流程跳转），只允许在 `content` 中给出"推荐理由"（`rationale`），呼应 `PlannerAgent` 输出边界（`mvp_execution_design.md` 第 110 行："只给建议，不决定 flow"）。
10. **无 storage/tools/runtime import**：`superinterviewer/agents/` 下本 Story 新增的代码不得 `import` `superinterviewer/storage/`、`superinterviewer/tools/`、`superinterviewer/runtime/` 的实现模块（`epics_v2-1.md` 第 91 行验收标准；`execution_graph.md` 第 154 行 FORBIDDEN DEPENDENCIES）。
11. **SkillContract 绑定占位**：`skill: SkillContract` 参数在 fake harness 阶段只用于回填 `skill_id`，不要求真实解析 `prompt_template`（因为本 Story 不依赖 6-3 的 Skill 内容），但必须接受该参数并从中读取 `skill_id` 字段（保证接口签名与后续真实模型接入阶段兼容）。
12. **单元测试覆盖**：至少覆盖 AC 2-10 的断言，使用固定 fixture `AgentTask` + fake `ContextPack` 驱动。

## Tasks / Subtasks（任务/子任务）

- [ ] Task 1：定义/复用 `AgentHarness` 抽象接口（AC 1）
  - [ ] 1.1 若 EPIC 3 尚无共享的 `AgentHarness` 抽象基类，在 `superinterviewer/agents/harness.py` 中定义最小接口（`run(task, context, skill) -> AgentDraft`），供 3-1~3-4 复用
  - [ ] 1.2 确认接口签名与 `mvp_execution_design.md` 第 87-88 行一致
- [ ] Task 2：实现 `PlannerAgentFakeHarness`（AC 2-9, 11）
  - [ ] 2.1 新建 `superinterviewer/agents/planner_agent.py`
  - [ ] 2.2 实现固定考点骨架生成函数：硬编码 4-6 个后端/服务端工程考点名称候选池（如"分布式系统设计""数据库与存储""并发与性能""系统架构与技术选型""故障排查与稳定性"），从中选取 >= 3 条组装 `content.coverage`
  - [ ] 2.3 从 `context: ContextPack` 中读取简历/岗位片段 ID（若字段存在），回填 `source_refs`；若不存在则使用占位 ID 并追加 `warnings`
  - [ ] 2.4 从 `task: AgentTask` 回填 `task_id`、`session_id`；生成新的 `draft_id`（如 `uuid4` 或确定性字符串拼接）；`created_at` 使用调用时刻 ISO 8601 时间戳
  - [ ] 2.5 组装完整 `AgentDraft` 字典/数据类实例并返回
- [ ] Task 3：实现禁止字段防御性扫描（AC 8）
  - [ ] 3.1 复用或新增递归键扫描工具函数（可与 5-2 Story 中同类工具函数保持一致模式，但不得 import 5-2 的 `context/` 模块——各自独立实现或抽到 `contracts/` 共享工具）
  - [ ] 3.2 在返回前对结果做一次自检扫描，若命中禁用字段则视为实现缺陷（生产代码不应出现，测试断言即可）
- [ ] Task 4：静态 import 检查（AC 10）
  - [ ] 4.1 人工审查或用简单 AST 扫描确认 `planner_agent.py`、`harness.py` 未 import `storage/`、`tools/`、`runtime/`
- [ ] Task 5：编写单元测试（AC 12）
  - [ ] 5.1 构造 fixture `AgentTask`（`agent_id="PlannerAgent"`, `output_type="coverage_plan"`）
  - [ ] 5.2 构造 fake `ContextPack`（含/不含简历岗位片段 ID 两种场景）
  - [ ] 5.3 断言返回 `AgentDraft` 的字段齐备性、考点数量 >= 3、考点语境合法性（用简单关键词黑名单/白名单粗略校验，不追求语义完备）、禁用字段缺失、`task_id`/`session_id` 回填正确性

## Dev Notes（开发说明）

### 实现边界（Control Boundary: EXECUTION）

- 本 Story 属于 **EPIC 3 Agent Execution Layer**，Control Boundary 固定为 **EXECUTION（执行）**。`PlannerAgentFakeHarness` 只返回 `AgentDraft`，不写 `events.jsonl`/`state.json`、不决定 `lifecycle_state` 迁移、不调用任何 `ToolRequest`/`ToolRouter`。
- `PlannerAgent` 允许输出：考点分布、下一步动作候选、推荐理由；禁止输出：`next_state`、流程跳转、事件提交（`mvp_execution_design.md` 第 110 行 Agent 输出边界表）。
- 本 Story 只搭建 **fake harness 骨架**：无模型密钥（或测试环境强制 fake 模式）时的固定/半固定返回值路径。真实模型调用（`agents/harness.py` 包装 OpenAI Agents SDK）属于 `3-8-real-model-harness-integration`，不在本 Story 范围。

### 契约不变量（必须遵守）

- **FA-INV-04**（`final-architecture-v1.md` 第 254 行）：Agent Layer 只拥有 EXECUTION（执行）——`PlannerAgentFakeHarness` 不得越权写状态或决定流程。
- **FA-INV-08**（`final-architecture-v1.md` 第 258 行）：任何框架输出必须先降级为 `AgentDraft`、`ToolResult` 或 `ReviewResult`，再经 Runtime 决策——`PlannerAgentFakeHarness.run()` 的返回值正是这一降级产物，Runtime（Story 1-3 `RuntimeValidationGate`）后续会对其做 schema 校验，本 Story 不实现该校验逻辑本身。
- `AgentDraft` 禁止字段清单（`contraction.md` 第 128-136 行）：`next_state`、`state_change`、`transition`、`commit_intent`、`event_type`——一旦出现，Runtime 行为是直接判定 `blocking_error`，不写事件；本 Story 的实现必须从源头保证绝不产出这些字段。

### 可修改/新增文件位置

- `superinterviewer/agents/harness.py`（新增或复用）——`AgentHarness` 抽象接口定义（若 3-2/3-3/3-4 已先落地，直接复用，不重复定义）。
- `superinterviewer/agents/planner_agent.py`（新增）——`PlannerAgentFakeHarness` 实现。
- `superinterviewer/agents/fake_provider.py`（新增，可选）——若多个 Agent 的 fake harness 需要共享"无模型密钥判定逻辑"，可抽到此处（例如 `is_fake_mode() -> bool` 判断环境变量或配置是否存在模型密钥）；本 Story 若先落地，应设计为可被 3-2/3-3/3-4 复用的最小公共函数。
- 不得新增或修改 `superinterviewer/storage/`、`superinterviewer/tools/`、`superinterviewer/runtime/` 下的实现文件。
- 依赖 `superinterviewer/contracts/`（`AgentTask`、`AgentDraft`、`ContextPack`、`SkillContract` 类型定义，由 EPIC 0/EPIC 5/EPIC 6 各自 Story 产出）——本 Story 只 import 类型定义，不 import 其实现模块。

### 不得越过的控制边界

- **不得** `import` `superinterviewer/storage/`、`superinterviewer/tools/`、`superinterviewer/runtime/` 的任何实现模块（`execution_graph.md` 第 154 行："Agent cannot depend on Runtime implementation"；`agents/` 只能依赖 `contracts/`、`skills/` 契约和执行壳接口）。
- **不得**实现 `RuntimeValidationGate` 对禁用字段的真正拒绝分支逻辑（那是 Story 1-3 职责）。
- **不得**实现 `ReviewerAgent` 的审查逻辑（那是 Story 3-5 职责）。
- **不得**依赖 6-3（`coverage_plan_v1` Skill 内容定义）的 prompt template——本 Story 的固定考点骨架是独立硬编码的，与 6-3 定义的真实 prompt 无关；仅在 `skill.skill_id` 字段层面做接口兼容。

### 依赖前置

- 硬依赖：`5-2-context-pack-builder`（提供 `ContextPack` 结构与 `task_type="question"` 等场景下的最小上下文——本 Story 消费 `task_type` 对应 `coverage_plan` 场景的 `ContextPack`，若 5-2 未覆盖该 task_type，需先确认或补充）。
- 硬依赖：`6-1-skill-loader-and-enforcement`（提供 `SkillContract` 框架结构，本 Story 只需要 `SkillContract.skill_id` 字段可读，不需要真实 Skill 内容）。
- 软依赖（接口对齐但非阻塞）：`0-4-agent-draft-schema`（`AgentDraft` 字段定义）、`0-1-common-types-and-command-contracts`（`Confidence`、`SourceRef`）——若尚未落地为可导入模块，Dev Agent 应以对应 Story 文件中给出的字段名为权威版本手写等价的本地数据类，待上游 Story 落地后再切换为正式 import。
- **不依赖**：`6-3-skill-content-coverage-plan-v1`（真实 Skill 内容）——该依赖只在切换为真实模型调用时才需要（见下方"与 3-8 的关系"）。
- 本 Story 与 `3-2`、`3-3`、`3-4` 同属 P4 Agent variants 并行簇（`execution_graph.md` 第 224 行），可在同一 fake harness 与 SkillContract 框架下并行实现，互不阻塞。

### fake/stub/real runtime 策略（本 Story 的核心设计点）

- **本 Story 只做 fake provider**，不接入真实 OpenAI Agents SDK。`PlannerAgentFakeHarness.run()` 是一个纯函数：给定 `task` + `context` + `skill`，返回确定或半确定的 `AgentDraft`，不发起任何网络请求。
- **硬编码返回值字段**（不随输入变化）：
  - `agent_id = "PlannerAgent"`
  - `output_type = "coverage_plan"`
  - `schema_version = "agent_draft.v1"`
  - `content.coverage[].initial_status = "not_started"`
  - 考点名称候选池（固定字符串列表，如"分布式系统设计""数据库与存储""并发与性能""系统架构与技术选型""故障排查与稳定性"）——从候选池中选取，不由模型生成。
  - `confidence = "medium"`（固定，因为 fake harness 场景下置信度本身就是占位值）
- **从 ContextPack 读取的动态值**：
  - `content.coverage[].source_refs[].source_id`：若 `context` 中携带简历/岗位片段 ID，回填真实 ID；否则使用占位 ID（如 `"resume_snippet_placeholder"`）并在 `warnings` 中声明。
  - `content.coverage[].rationale`：可以是半固定模板字符串（如 `f"该考点覆盖岗位/简历中的相关技术信号（fake harness 占位理由）"`），不要求真实语义推理。
- **从 AgentTask 回填的字段**：`task_id`、`session_id`（必须与传入值完全一致，不可篡改）。
- **调用时动态生成的字段**：`draft_id`（每次调用生成新值）、`created_at`（调用时刻时间戳）。
- 测试中使用**固定 fixture `AgentTask`**（手写字典/数据类，不需要真实 Runtime 生成）与**固定/fake `ContextPack`**（可直接手写，不需要真实调用 `ContextPackBuilder`，但建议至少有一组测试复用 5-2 的真实 `ContextPackBuilder.build()` 输出以验证端到端兼容性）。

### 与 3-8-real-model-harness-integration 的关系（重要边界说明）

- 本 Story 完成的 `PlannerAgentFakeHarness` 是"无模型密钥时的默认路径"。当项目切换为真实模型调用时，`3-8-real-model-harness-integration` 会新增一个真实 harness 实现（如 `PlannerAgentRealHarness`，包装 OpenAI Agents SDK），那时才需要依赖 `6-3-skill-content-coverage-plan-v1` 提供的真实 `prompt_template` 和 `output_schema`。
- **本 Story 不依赖、也不应该依赖 6-3**；6-3 是否已完成不影响本 Story 的开发和验收。
- Dev Agent 在实现时应确保 fake harness 与真实 harness 共享同一个 `AgentHarness` 接口签名，以便 `3-8` 阶段可以做到"运行时按是否存在模型密钥切换实现"而不改动调用方代码。

### 测试方式

- 使用标准库 `unittest`。
- 关键测试断言：
  1. 调用 `PlannerAgentFakeHarness().run(task, context, skill)`，断言返回的 `AgentDraft.output_type == "coverage_plan"`，`agent_id == "PlannerAgent"`。
  2. 断言 `content.coverage` 长度 >= 3，每条包含 `coverage_id`/`name`/`weight`/`rationale`/`initial_status`/`source_refs` 六个字段。
  3. 断言每条考点 `name` 落在预设的后端/服务端工程关键词白名单内（简单字符串包含检查即可，不追求语义完备性）。
  4. 断言顶层 `source_refs` 与每条 `content.coverage[].source_refs` 均非空。
  5. 断言 `confidence` 属于 `{"high", "medium", "low"}`。
  6. 断言返回结果递归扫描后不包含 `next_state`/`state_change`/`transition`/`commit_intent`/`event_type` 任一键名。
  7. 断言 `task_id`/`session_id` 与传入 `task` 一致；`draft_id` 非空且两次不同调用生成不同值；`created_at` 为合法 ISO 8601 字符串。
  8. 断言 `ContextPack` 未提供片段 ID 时，`warnings` 列表非空并包含明确提示文本。
- **禁止引入新依赖**：使用标准库 `uuid`、`datetime`、`unittest`。不引入 `pydantic`、不发起任何网络请求。

### Project Structure Notes（项目结构说明）

```text
superinterviewer/
  agents/
    harness.py           <- AgentHarness 抽象接口（本 Story 或先落地的 3-2/3-3/3-4 提供，可共享）
    fake_provider.py      <- 可选：fake 模式判定公共工具
    planner_agent.py       <- 本 Story 产出：PlannerAgentFakeHarness
  contracts/
    agent_draft.schema.json   <- 0-4 拥有，本 Story 引用其字段定义
  context/
    context_pack_builder.py   <- 5-2 拥有，本 Story 只消费其产出的 ContextPack 类型
  skills/
    loader.py                 <- 6-1 拥有，本 Story 只消费 SkillContract.skill_id
```

依赖方向遵循 `agents -> contracts`（`mvp_execution_design.md` 第 609 行），不得反向。

### References（来源引用）

- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md#3.2 Agent Architecture, 101-117行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md#5. 最终不变量, 251-258行 FA-INV-04、FA-INV-08]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#1.2 Agent Interface, 82-118行（AgentHarness.run 签名、AgentTask 字段表、Agent 输出边界表、禁用字段清单）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#4.1 OpenAI Agents SDK 使用位置, 645-661行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#1.4 AgentDraft schema, 110-136行（禁用字段表 128-136行）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#2.2 AgentTask definition, 355-365行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md#EPIC 3 Agent Execution Layer, 72-100行（Acceptance Criteria 86-91行）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#L4 Agent Execution Layer 节点表, 54-66行 L4.A1]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#FORBIDDEN DEPENDENCIES, 150-159行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#MOCK STRATEGY MAP, 194行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#Parallel Execution Clusters / Parallel Candidates, 217-224行 P4]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/prd-rewritten-v2.1.md#FR-4 生成初始考点分布, 148-156行]
- [Source: _bmad-output/implementation-artifacts/stories/6-3-skill-content-coverage-plan-v1.md（与 3-8 关系的权威依据，本 Story 不依赖其内容，仅供后续对齐参考）]

## Dev Agent Record（开发代理记录）

### Agent Model Used

待实现时填写

### Debug Log References

待实现时填写

### Completion Notes List

待实现时填写

### File List

待实现时填写
