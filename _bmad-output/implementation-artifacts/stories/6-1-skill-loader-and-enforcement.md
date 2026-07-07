---
baseline_commit: 9f5dbd233e2acc513192c572756bb30d13955333
---

# Story 6-1: SkillLoader 加载与 SkillContract 版本/输入输出 schema/allowed_agents 强制校验

Status: done

## Story

作为 Runtime（运行时）的开发者，
我希望有一个 `SkillLoader` 能按 `skill_id` 解析出唯一的 `SkillContract`（技能契约），并提供一组结构框架级的强制校验能力（版本一致性、必填字段完整性、`allowed_agents` 授权、`AgentDraft.content` 与 `output_schema` 的匹配性），
以便 Runtime 在把 `AgentTask` 交给 Agent 执行之前，以及在 Agent 返回 `AgentDraft` 之后，能拿到明确的、可编程判断的校验结果，而不必自己解析 Skill 契约细节或信任 Agent 自我声明的合规性。

本 Story 只搭建 SkillLoader 与 SkillContract enforcement（技能契约强制校验）的**结构框架机制**，不定义任何具体内置 Skill（如 `coverage_plan_v1`、`question_generation_v1`）的真实 prompt template 或 output payload 内容——具体 Skill 内容由 6-3、6-4、6-5、6-6、6-7、6-8、6-9 分别独立定义。本 Story 使用通用/占位性质的 fixture `SkillContract` 来驱动测试。

## Acceptance Criteria

1. `SkillLoader.load(skill_id: str) -> SkillContract` 能基于 0-6-skill-contract-schema 定义的 `SkillContract` 结构，从本地技能注册表（fixture/配置）解析出与 `skill_id` 唯一对应的契约对象。
2. 当请求的 `skill_id` 对应契约的 `version` 与调用方期望版本不一致时，`SkillLoader` 必须抛出明确的配置错误（例如 `SkillVersionMismatchError`），Runtime 不得据此进入 Agent 执行流程。
3. 当契约缺少 `contraction.md` §4.1 列出的任一必需字段（`skill_id`、`version`、`task_type`、`input_schema`、`output_schema`、`prompt_template`、`allowed_agents`、`tool_policy`、`privacy_policy`、`reviewer_requirement`、`source_ref_policy`、`blocking_conditions`）时，同样抛出明确配置错误，不进入 Agent 执行。
4. 提供 `SkillContractEnforcer.check_allowed_agent(task: AgentTask, contract: SkillContract) -> EnforcementResult`：当 `AgentTask.agent_id` 不在该 Skill 的 `allowed_agents` 列表中时，返回拒绝结果（不得调用 Agent），且不得静默放行。
5. 提供 `SkillContractEnforcer.check_output_schema(draft: AgentDraft, contract: SkillContract) -> EnforcementResult`：当 `AgentDraft.content` 不匹配 `SkillContract.output_schema` 时，返回 `retryable_error` 信号（供 Runtime 决定是否触发有限重试），不得自行提交事件或篡改草稿。
6. 上述所有校验函数均为**纯校验/纯声明**函数：不调用 Agent、不调用 Tool、不写 `events.jsonl`、不写 `state.json`、不保存任何用户事实（简历、回答、故事正文等）到磁盘或日志。
7. 提供至少 4 类失败 fixture（版本不匹配、缺字段、`allowed_agents` 越权、`output_schema` 不匹配）与至少 1 类成功 fixture，均为结构占位内容，不涉及任何真实内置 Skill 的业务 prompt。
8. 单元测试覆盖上述全部 8 条场景，全部通过；`superinterviewer/skills/` 目录下的代码不得 `import` `storage/`、`tools/`、`runtime/` 的实现模块（可以 import 它们暴露的类型定义/契约类型）。
9. fake 场景下（无任何真实模型调用），`SkillLoader` + `SkillContractEnforcer` 组合可独立驱动 EPIC 3 的 fake harness 单测，无需等待 6-3~6-9 的具体 Skill 内容 Story 完成。

## Tasks / Subtasks

- [x] Task 1：实现 `SkillLoader`（对应 AC 1-3）
  - [x] 1.1 定义本地技能注册表加载方式（读取 `superinterviewer/skills/fixtures/registry/*.json` 或等价结构），复用 0-6-skill-contract-schema 提供的 `SkillContract` 数据类/JSON Schema，不重新定义字段。
  - [x] 1.2 实现 `load(skill_id)`：查不到时抛出 `SkillNotFoundError`；查到但 `version` 与调用方期望不符时抛出 `SkillVersionMismatchError`；必需字段缺失时抛出 `SkillContractIncompleteError`。
  - [x] 1.3 为以上三类错误编写对应 fixture（`fixtures/skill_loader/version_mismatch.json`、`missing_required_field.json`、`skill_not_found` 场景无需 fixture 文件，直接测试未注册 ID）。
- [x] Task 2：实现 `SkillContractEnforcer.check_allowed_agent`（对应 AC 4）
  - [x] 2.1 输入 `AgentTask.agent_id` 与 `SkillContract.allowed_agents`，返回结构化 `EnforcementResult`（`allowed: bool`、`reason: str | None`）。
  - [x] 2.2 fixture：`fixtures/skill_loader/disallowed_agent.json`（`agent_id` 不在 `allowed_agents` 中）与一个合法通过场景。
- [x] Task 3：实现 `SkillContractEnforcer.check_output_schema`（对应 AC 5）
  - [x] 3.1 使用 0-6 提供的 JSON Schema 校验库（如 `jsonschema`）对 `AgentDraft.content` 做结构校验。
  - [x] 3.2 校验失败时返回 `EnforcementResult(allowed=False, reason="output_schema_mismatch")`，不抛异常中断进程（因为这是 `retryable_error`，由 Runtime 决定重试，不是配置错误）。
  - [x] 3.3 fixture：`fixtures/skill_loader/output_schema_mismatch.json`（`AgentDraft.content` 缺少必需字段或类型错误）。
- [x] Task 4：编写单元测试覆盖 AC 1-9，确认无越权 import（可用静态检查或 code review 方式）。
- [x] Task 5：在 Dev Notes 中明确记录本 Story 与 6-2、6-3~6-9 的边界，避免后续 Story 误以为 6-1 已经定义了具体 Skill 内容。

## Dev Notes

### 实现边界（POLICY_LAYER）

- 本 Story 属于 EPIC 6 Skill System，Control Boundary 固定为 **POLICY_LAYER（策略层）**：只声明和校验协议，不执行 Agent、不调用 Tool、不提交 `DomainEvent`、不写 `state.json`、不保存用户事实。参见 `epics_v2-1.md` 第 175 行："Skill System 是任务协议和策略声明层；Runtime 才拥有策略强制执行权"，以及 FA-INV-07（`final-architecture-v1.md` 第 257 行）："Policy 由 Runtime 强制执行，ReviewerAgent 只返回审查结果"。
- `SkillLoader`/`SkillContractEnforcer` 产出的是**信号**（异常或 `EnforcementResult`），真正决定是否放行、是否重试、是否提交事件的仍是 Runtime（`RuntimeValidationGate` / `StateGuard`，属于 EPIC 1，不在本 Story 范围内实现）。

### 契约不变量（必须遵守）

- FA-INV-08（`final-architecture-v1.md` 第 258 行）：任何框架输出必须先降级为 `AgentDraft`、`ToolResult` 或 `ReviewResult`，再经 Runtime 决策；本 Story 的 enforcement 函数只产出中间校验信号，不产出 `DomainEvent`。
- `contraction.md` 第 490 行：`version` 必须匹配；版本不匹配时 Runtime 得到明确配置错误，不进入 Agent 执行。
- `contraction.md` 第 520 行：schema 缺字段时 Runtime 得到明确配置错误，不进入 Agent 执行。
- `contraction.md` 第 521 行：`AgentDraft` 不匹配 Skill output schema 时返回 `retryable_error`（不是 `blocking_error`，不是直接丢弃）。
- `execution_graph.md` 第 51 行（L3.S2）：SkillContract enforcement 职责明确限定为"版本、输入 schema、输出 schema、`allowed_agents` 和 `source_ref_policy` 校验"；依赖 L3.S1（`SkillLoader`）+ L1.R3（`RuntimeValidationGate`）——即本模块的校验结果是提供给 Runtime 校验链使用的构件，而不是独立决策者。
- `execution_graph.md` 第 252 行（Bottleneck Nodes 表）：L3.S2 是瓶颈节点，"Agent 与 Tool 都受它约束"；缓解策略是"用 fixture 覆盖版本不匹配、缺字段和 output schema mismatch"——本 Story 的 AC 7 直接对应此缓解策略。

### 可修改/新增文件位置

- `superinterviewer/skills/loader.py` —— `SkillLoader` 实现。
- `superinterviewer/skills/enforcement.py` —— `SkillContractEnforcer`（`check_allowed_agent`、`check_output_schema`）实现。
- `superinterviewer/skills/errors.py` —— `SkillNotFoundError`、`SkillVersionMismatchError`、`SkillContractIncompleteError` 等异常类型。
- `superinterviewer/skills/fixtures/registry/*.json` —— 本地技能注册表 fixture（占位性质，非真实内置 Skill 内容）。
- `superinterviewer/skills/fixtures/skill_loader/version_mismatch.json`、`missing_required_field.json`、`disallowed_agent.json`、`output_schema_mismatch.json`、`valid_contract.json` —— 5 类测试 fixture。
- 不得新增或修改 `superinterviewer/storage/`、`superinterviewer/tools/`、`superinterviewer/runtime/` 下的实现文件。

### 不得越过的控制边界

- 不保存用户事实：任何 fixture 和测试数据中不得出现真实简历、真实岗位描述或真实回答正文；使用占位文本。
- 不执行工具：不得引入任何 `ToolRequest`/`ToolRouter` 调用。
- 不替代 Agent：不得在本模块内实现任何"生成问题/生成点评"之类的推理逻辑；本模块只做结构校验。
- 不替代 Reviewer：`check_output_schema` 返回的是结构匹配结果，不是 `ReviewResult`（`ReviewResult` 由 EPIC 3 的 `ReviewerAgent` 产出，字段定义见 0-7-review-result-schema）。

### 依赖前置

- 硬依赖：`0-6-skill-contract-schema` 必须先完成，提供 `SkillContract`、`SkillInputSchema`、`SkillOutputSchema`、`ReviewerRequirement`、`ToolPolicy`、`PrivacyPolicy`、`SourceRefPolicy` 的结构定义与基础 fixture；本 Story 直接复用这些类型，不重新定义。
- 本 Story 完成后被依赖：`6-3`、`6-4`、`6-5`、`6-6`、`6-7`、`6-8`、`6-9`（各 Skill 内容 Story）需要用本 Story 提供的 `SkillLoader`/`SkillContractEnforcer` 机制去加载和校验它们各自定义的契约内容；EPIC 3 的 fake harness Story（`3-1` ~ `3-7`）依赖本 Story 提供的 fake `SkillLoader` 驱动测试。

### fake/stub 策略

- 本 Story 全程使用**本地技能 fixture**（JSON 文件），不依赖任何真实模型调用、真实文件系统之外的服务、或 6-3~6-9 定义的真实内置 Skill 内容。
- fixture 中的 `skill_id` 应使用与真实内置 Skill 不同的占位命名（例如 `fixture_skill_v1`），避免后续 Story 误将测试 fixture 当作正式契约使用。

### 测试方式

- Python 单元测试（pytest），逐条覆盖 AC 1-9。
- 静态 import 检查（可用简单的 AST 扫描或人工 code review）确认 `superinterviewer/skills/` 下代码未 import `storage/`、`tools/`、`runtime/` 实现模块。
- 不需要集成测试或真实模型调用；本 Story 不涉及网络请求。

### Project Structure Notes

- 本 Story 只新增 `superinterviewer/skills/` 目录下的加载与校验逻辑及其 fixture，不改动 `contracts/skill_contract.schema.json`（该 schema 由 0-6 定义并拥有）。
- 若发现 0-6 提供的 `SkillContract` 结构与本 Story 校验逻辑存在字段不一致，应视为 0-6 的缺陷并反馈修正，而不是在 6-1 内自行扩展 schema 字段。

### References

- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md` 第 176-198 行（3.6 Skill System Placement）、第 255-260 行（FA-INV-05 ~ FA-INV-10，尤其 FA-INV-07、FA-INV-08）。
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md` 第 82-118 行（1.2 Agent Interface，`AgentTask` 字段表与 Agent 输出边界表）、第 545-554 行（3.1 Runtime Commit Pipeline，Step 5-7）。
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md` 第 481-501 行（4.1 SkillContract schema 字段表）、第 514-521 行（4.2 input/output schema 契约规则）。
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md` 第 162-191 行（EPIC 6 完整定义，尤其第 175 行 Control Boundary 与第 176-181 行 Acceptance Criteria）。
- `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md` 第 44-52 行（L3 节点表，L3.S1/L3.S2）、第 245-254 行（Bottleneck Nodes 表，L3.S2 行）。

## Change Log

- 2026-07-04 18:54：实现 `SkillLoader`、`SkillContractEnforcer`、结构化错误、5 类 fixture 与 unittest 覆盖；Story 与 sprint-status 推进到 `review`。
- 2026-07-04 20:08：基于复审 `PASS` / `Done Eligibility=YES` / `Allowed Status Transition=review -> done` 完成状态登记；代码提交 `8af0e9c3d32e7119a4a943a6e087c33f3fc78e73`。

## Dev Agent Record

### Context Reference

- Story：`_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md`
- Sprint：`_bmad-output/implementation-artifacts/sprint-status.yaml`
- Preflight：`_bmad-output/implementation-artifacts/audits/preflight/6-1-skill-loader-and-enforcement-preflight-20260704-1840.md`
- Ledger：`_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md`
- 前置核对：`0-6-skill-contract-schema` 在 Story / sprint / story-index 中均为 `done`，声明产物 `skill_contract.schema.json`、`skill_contract_validate.py`、7 个成功 fixture、2 个失败 fixture 和 3 个测试文件均存在。

### Agent Model Used

GPT-5 Codex

### Debug Log

- 已读取 Story、`sprint-status.yaml`、preflight、phase issue ledger 全文，并再次核对前置 `0-6-skill-contract-schema` 状态与产物。
- Conditional Preflight Triage：Verdict=`GO`；P0=`无`；P1=`无`；P2=`P2-1 fixture skill_id 命名与 0-6 schema enum 张力`；Story Issue IDs=`无`；P2-1 分类为 `IN_SCOPE_FOR_DEV`；阻塞类分类为空。
- 红阶段：`python -B -m unittest tests.test_skill_loader -q` 先因 `ModuleNotFoundError: No module named 'superinterviewer.skills.enforcement'` 失败，确认测试指向缺失实现。
- 绿阶段：新增 `superinterviewer/skills/errors.py`、`loader.py`、`enforcement.py`，并补齐 `superinterviewer/skills/fixtures/registry/` 与 `fixtures/skill_loader/` 占位 fixture。
- `python -B -m unittest tests.test_skill_loader -q`：8/8 通过。
- `python -B -m unittest tests.test_skill_loader tests.test_skill_contract tests.test_skill_contract_fixtures tests.test_skill_contract_validation -q`：14/14 通过。
- `python -B -m superinterviewer.contracts.validate`：`ok: true`。
- `python -B -m compileall superinterviewer tests -q`：通过。
- `python -B -m unittest discover -s tests -p "test_*.py" -q`：141/141 通过。
- LSP diagnostics：`superinterviewer/skills/errors.py`、`loader.py`、`enforcement.py`、`tests/test_skill_loader.py` 均为 No diagnostics found。
- `git diff --check`：通过；仅有既有 LF/CRLF 工作树提示。
- 禁用逃逸模式扫描：`Any`、`type: ignore`、`pyright: ignore`、`except Exception`、`except BaseException`、`import asyncio`、`pandas`、`cast(` 无命中。
- pure LOC：`errors.py` 20、`loader.py` 56、`enforcement.py` 100、`tests/test_skill_loader.py` 124，均低于 250 上限。

### Completion Notes

- `SkillLoader` 默认读取 `superinterviewer/skills/fixtures/registry/*.json`，按 `skill_id` 返回唯一匹配的占位 `SkillContract` 字典；未注册时抛 `SkillNotFoundError`，版本不匹配时抛 `SkillVersionMismatchError`，缺少 0-6 定义的顶层必需字段时抛 `SkillContractIncompleteError`。
- `SkillContractEnforcer.check_allowed_agent` 是纯校验函数，只读取 `AgentTask.agent_id` 和 `contract.allowed_agents`，越权时返回 `EnforcementResult(allowed=False, reason="agent_not_allowed")`，不调用 Agent、不写事件、不写状态。
- `SkillContractEnforcer.check_output_schema` 是纯校验函数，只校验 `AgentDraft.content` 与 `contract.output_schema.content_schema` 的结构匹配；不匹配时返回 `EnforcementResult(allowed=False, reason="output_schema_mismatch", signal="retryable_error")`，由 Runtime 后续决定是否重试。
- P2-1 处理决策：6-1 的测试 fixture 使用 `fixture_skill_v1`，放在 `superinterviewer/skills/fixtures/` 自有目录，并显式 `PLACEHOLDER_ONLY`；该 fixture 不冒充 0-6 的 7 个真实内置 Skill 内容。实现复用 0-6 `SKILL_CONTRACT_FIELDS` 作为顶层必需字段来源，不在 6-1 扩展 0-6 enum。
- 本 Story 未新增依赖，未触碰 `superinterviewer/storage/`、`superinterviewer/tools/`、`superinterviewer/runtime/` 或 `superinterviewer/agents/` 实现文件。
- Story Issue IDs：无。`PHASE-ISSUE-001` 属于 `PROCESS-GATE-ALL`，仅在后续 done-registration 阶段触发；本次不直接修改台账。
- Issue Handling Summary：P2-1 已通过 fixture 命名决策、占位内容边界和测试证据处理为 `RESOLVED_PENDING_REVIEW`；无当前 Story 台账 Issue 需要关闭。
- Suggested Ledger Status Changes：无直接台账写入建议；`PHASE-ISSUE-001` 保持 `OPEN`，待 6-1 后续 done-registration 按复审 PASS / Done Eligibility=YES / Allowed Status Transition=review -> done 证据标准逐次登记。
- Status Registration：2026-07-04 20:08 已采用复审报告 `_bmad-output/implementation-artifacts/audits/code-review/6-1-skill-loader-and-enforcement-re-review-20260704-1953.md` 的 `PASS` / `Done Eligibility=YES` / `Allowed Status Transition=review -> done` 作为完成证据标准；`PHASE-ISSUE-001` 保持 `OPEN` 作为跨 Story 门禁，当前 Story 证据标准已登记，非阻断。

### File List

- `_bmad-output/implementation-artifacts/stories/6-1-skill-loader-and-enforcement.md`
- `_bmad-output/implementation-artifacts/sprint-status.yaml`
- `superinterviewer/skills/errors.py`
- `superinterviewer/skills/loader.py`
- `superinterviewer/skills/enforcement.py`
- `superinterviewer/skills/fixtures/registry/fixture_skill_v1.json`
- `superinterviewer/skills/fixtures/skill_loader/valid_contract.json`
- `superinterviewer/skills/fixtures/skill_loader/version_mismatch.json`
- `superinterviewer/skills/fixtures/skill_loader/missing_required_field.json`
- `superinterviewer/skills/fixtures/skill_loader/disallowed_agent.json`
- `superinterviewer/skills/fixtures/skill_loader/output_schema_mismatch.json`
- `tests/test_skill_loader.py`
