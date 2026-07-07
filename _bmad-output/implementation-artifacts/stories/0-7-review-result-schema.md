---
baseline_commit: ff2c55043a22ccad9d5dafa7212243cb8c28e65c
---

# Story 0-7: ReviewResult 结构定义与三态决策

Status: done

## Story

作为 Contract Layer（契约层）的实现者，
我想为 `ReviewResult` 建立机器可校验的 schema（结构定义），并明确定义 `accepted`/`retryable_error`/`blocking_error` 三态决策枚举及其对应的 Runtime 行为约定，
以便 ReviewerAgent（审查智能体）、Runtime 的提交路径和后续所有 Agent Story 都能依赖同一份稳定的审查结果契约，不需要重新定义决策语义。

## Acceptance Criteria（验收标准）

1. 新增 `contracts/review_result.schema.json`，覆盖以下字段（字段名、类型、示例值以 `mvp_execution_design.md` 第 394-419 行 JSON 示例为唯一权威，`contraction.md` 第 140-159 行字段表用于交叉核对）：
   `schema_version`（固定值 `review_result.v1`）、`review_id`、`draft_id`、`task_id`、`session_id`、`reviewer_agent_id`、`decision`、`issues`、`required_changes`、`policy_checks`、`accepted_draft_hash`、`audit_summary`、`created_at`。
2. `decision` 字段必须是严格三态枚举，只能取值 `accepted`、`retryable_error`、`blocking_error`，不得增删（来源：`mvp_execution_design.md` 第 421-427 行、`contraction.md` 第 148 行、第 163-167 行）。schema 必须在校验层面拒绝任何第四个取值（如 `"rejected"`、`"pending"` 等）。
3. `policy_checks` 必须是一个对象，且必须逐一声明以下 6 个布尔子字段（不得缺项，也不得新增未定义子字段）：`schema_valid`、`source_refs_valid`、`privacy_valid`、`state_valid`、`domain_scope_valid`、`no_hidden_chain_of_thought`（来源：`mvp_execution_design.md` 第 407-414 行、`contraction.md` 第 151-156 行）。
4. `accepted_draft_hash` 字段类型必须为 `string or null`：当 `decision != accepted` 时该字段允许为 `null`；当 `decision == accepted` 时，schema 应声明该字段不得为 `null`（体现"accepted 必须绑定被接受草稿的摘要哈希"这一契约意图）。
5. `audit_summary` 字段必须存在且为字符串，schema 注释或描述中必须写明"不得包含隐藏思维链"这一契约约束（来源：`mvp_execution_design.md` 第 416 行、`contraction.md` 第 158 行），供后续 ReviewerAgent 实现时对照。
6. 必须在 Dev Notes 或 schema 描述中明确记录三态决策对应的 Runtime 行为语义（不要求本 Story 实现该行为，只要求 schema 层面有清晰的文档化描述，供 Runtime Story 消费）：
   - `accepted` → Runtime 二次 StateGuard（状态守卫）通过后生成并提交 `DomainEvent`。
   - `retryable_error` → Runtime 最多触发 1 次有限重试，不写事件。
   - `blocking_error` → Runtime 返回阻塞原因，不写事件。
   （来源：`mvp_execution_design.md` 第 423-427 行，与 `contraction.md` 第 161-167 行完全一致，无冲突。）
7. `session_id`、`task_id`、`draft_id` 等字段的类型定义不得重新发明新的 ID 格式规则；若 0-1 Story 已定义相关 ID 格式约束，直接复用引用，不重复定义。
8. 为 `ReviewResult` 提供至少 1 个"成功 fixture"（`decision=accepted`，`policy_checks` 全部为 `true`，`accepted_draft_hash` 非空）与至少 3 个"失败 fixture"：
   - 失败样例 A：`decision` 取值为枚举外的值（如 `"rejected"`），校验必须拒绝。
   - 失败样例 B：`policy_checks` 缺少 `no_hidden_chain_of_thought` 子字段，校验必须拒绝。
   - 失败样例 C：`decision=accepted` 但 `accepted_draft_hash=null`，校验必须拒绝（体现 AC #4 的约束）。
   - 建议额外提供 `decision=retryable_error` 与 `decision=blocking_error` 的合法样例，用于覆盖三态全部路径（非强制失败样例，但强烈建议纳入以提升后续测试覆盖）。
9. 提供最小校验入口，能对上述 fixtures 逐一执行校验并输出通过/拒绝结果，复用 0-5 Story（如已完成）建立的校验脚本模式，不重复建立新的校验框架。
10. 本 Story 不得新增、修改任何涉及 `runtime/`、`agents/`（实现）目录下的可执行逻辑；只允许新增/修改 `contracts/` 与其 fixtures 目录下的文件。ReviewerAgent 的真实审查逻辑属于 EPIC 3（Agent Execution Layer），不在本 Story 范围内。

## Tasks / Subtasks

- [x] Task 1：抽取并冻结字段定义（AC #1-#5）
  - [x] 1.1 从 `mvp_execution_design.md` 2.6 节抽取完整字段清单与 JSON 示例
  - [x] 1.2 与 `contraction.md` 1.5 节字段表交叉核对，确认无遗漏字段
  - [x] 1.3 明确 `decision` 三态枚举与 `policy_checks` 六项子字段的强制性（不可缺项）
- [x] Task 2：编写 `contracts/review_result.schema.json`（AC #1-#4, #7）
  - [x] 2.1 定义主结构与必填字段
  - [x] 2.2 定义 `decision` 枚举约束
  - [x] 2.3 定义 `policy_checks` 子结构，六项子字段均为必填布尔
  - [x] 2.4 定义 `accepted_draft_hash` 的条件约束（`decision=accepted` 时不可为 null）
- [x] Task 3：文档化三态决策的 Runtime 行为语义（AC #6）
  - [x] 3.1 在 schema 描述字段或独立注释文件中写明三态各自对应的 Runtime 行为
- [x] Task 4：编写 fixtures（AC #8）
  - [x] 4.1 编写成功 fixture（`accepted`）
  - [x] 4.2 编写失败 fixture A/B/C
  - [x] 4.3 （建议）补充 `retryable_error`、`blocking_error` 合法样例
- [x] Task 5：编写/复用最小校验入口（AC #9）
  - [x] 5.1 若 0-5 已建立校验脚本，扩展其覆盖 `review_result.schema.json`
  - [x] 5.2 若 0-5 尚未完成，独立编写最小校验函数，后续可合并
- [x] Task 6：自检控制边界（AC #10）
  - [x] 6.1 确认改动范围只在 `contracts/` 与其 fixtures 子目录

### Review Follow-ups (AI)

- [x] [AI-Review][P1-1] 修复 `review_result.schema.json` 根对象包装层问题，使 schema 直接校验权威裸 `ReviewResult` 对象。
- [x] [AI-Review][P1-2] 修复 `validate_review_result()` 顶层未知字段放行问题，拒绝 `event_type`、`state_change`、`next_state`、`transition`、`commit_intent` 等额外字段。
- [x] [AI-Review][P2-1] `story-index.md` 状态快照滞后已在 2026-07-03 02:25 状态登记中同步为 `done`。

## Dev Notes（开发说明）

### 实现边界

- 控制边界：**CONTRACT_LAYER（契约层）**。本 Story 只声明 schema、枚举、决策语义文档和校验入口。
- 不拥有：STATE（状态）、FLOW（流程）、EXECUTION（执行）、TOOL ACCESS（工具访问）、MEMORY（记忆）。
- `ReviewResult.accepted` 只是提交前置条件，Runtime 仍必须二次 StateGuard 后才能提交（`execution_graph.md` 第 159 行 "Reviewer cannot commit"）——本 Story 不实现该提交逻辑，只在契约层面为这一约束留出清晰接口（`decision` 字段 + 文档化行为语义）。

### 契约不变量（必须遵守）

- FA-INV-07：Policy（策略）由 Runtime 强制执行，ReviewerAgent 只返回审查结果——`ReviewResult` schema 本身不得包含任何"提交""执行"类字段。
- FA-INV-08：任何框架输出必须先降级为 `AgentDraft`、`ToolResult` 或 `ReviewResult`，再经 Runtime 决策——`ReviewResult` 是该降级链条的终点之一。
- FA-INV-10：`blocking_issue=fact_conflict` 是正交阻塞标记，不是第四种生命周期状态——注意 `ReviewResult.decision=blocking_error` 是审查层面的阻塞，与 `SessionState.blocking_issue=fact_conflict`（会话层面的阻塞标记）是两个不同维度的概念，不要在实现中混淆或合并。
- CL-INV-01：Contract Layer 只声明 schema、枚举、边界规则和校验入口。
- CL-INV-06：Agent 输出必须降级为 `AgentDraft` 或 `ReviewResult`；任一输出不得绕过 Runtime 影响 state（状态）。

### 可修改/新增的文件位置

- `contracts/review_result.schema.json`（新增）
- `contracts/fixtures/review_result/*.json`（新增，成功 + 失败 + 三态样例）
- 校验入口：复用 0-5 建立的 `contracts/validate.py`（若存在），否则新增同名文件后续合并。

### 不得越过的控制边界

- 不得实现 `ReviewerHarness.review(...)` 的真实审查逻辑（`mvp_execution_design.md` 第 90-91 行）——这属于 EPIC 3 的 `3-5-reviewer-agent-fake-harness` 及后续真实模型接入 Story（3-8）。
- 不得实现 Runtime 侧对 `ReviewResult.decision` 的分支处理逻辑（如"收到 accepted 后如何调用 commit_domain_event"）——这属于 EPIC 1（Runtime Core Loop）。
- 本 Story 只交付"契约"，不交付"消费契约的行为代码"。

### 依赖前置与类型复用说明

- 依赖 0-1（Common Types & Command Contracts）：`session_id`、`task_id` 等 ID 字段格式约束应直接复用 0-1 的定义，不重新发明。
- 与 0-6（SkillContract）关系：0-6 的 `reviewer_requirement` 字段会引用本 Story 定义的 `decision` 枚举语义，但本 Story 不依赖 0-6，二者可并行开发；若并行开发，0-6 的 Dev 在引用 `decision` 枚举时应直接读取本 Story 产出的 `contracts/review_result.schema.json`，不重新定义。
- 与 0-5（ToolRequest/ToolResult）为同层并列关系，无依赖顺序要求。
- 下游消费方（不在本 Story 范围内实现）：ReviewerAgent（EPIC 3）、Runtime commit_domain_event 路径（EPIC 1）。

### fake/stub/real runtime 策略

- 按 `execution_graph.md` 第 190 行 MOCK STRATEGY MAP，L0 Contract 层策略为「schema fixtures + validator stub」。本 Story 只需产出 schema 与 fixtures，不需要实现真实的审查决策逻辑。

### 测试方式

- 使用标准库或项目已引入的 `jsonschema`（若 0-1/0-5 已引入则复用，不引入新依赖）。
- 测试内容：对每个 fixture 执行校验，重点验证 `decision` 枚举边界与 `policy_checks` 六项子字段的完整性校验，以及 AC #4 描述的条件约束（`accepted` 时 `accepted_draft_hash` 不可为 null）。

### Project Structure Notes（项目结构说明）

- 遵循 `mvp_execution_design.md` 第 30-42 行推荐模块结构，产出统一放在 `contracts/` 目录。
- 依赖方向遵循 `agents -> contracts`（`mvp_execution_design.md` 第 609 行），反向禁止；`ReviewResult` schema 属于 `contracts/`，`agents/` 只能引用不能修改。

### References（来源引用）

- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#2.6 ReviewResult schema, 第394-419行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#2.6 decision枚举与Runtime行为表, 第421-427行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#1.2 Agent Interface（ReviewerHarness定义）, 第82-118行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md#5. 最终不变量 FA-INV-01~10, 第247-260行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#0. Contract Layer Invariants CL-INV-01~06, 第7-16行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#1.5 ReviewResult schema, 第138-167行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md#EPIC 0 Acceptance Criteria, 第288-296行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#FORBIDDEN DEPENDENCIES（Reviewer cannot commit）, 第150-159行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#MOCK STRATEGY MAP, 第186-197行]

## Change Log

- 2026-07-03 01:53：实现 0-7 ReviewResult schema、三态 fixtures、失败 fixtures、标准库校验入口覆盖和 unittest 测试；拆分既有 Tool 校验逻辑以保持 `validate.py` 低于 250 pure LOC，并将 Story 状态推进到 `review`。
- 2026-07-03 02:10：按 0-7 代码审计报告修复 P1-1/P1-2；P2-1 仅记录，未在本轮 P0/P1 修复范围内处理。
- 2026-07-03 02:25：状态登记执行 `review -> done`；同步修复 P2-1 的 `story-index.md` 状态快照滞后，并生成 done registration（完成登记）报告。

## Dev Agent Record（开发代理记录）

### Agent Model Used

GPT-5 Codex

### Debug Log References

- 预检报告 `_bmad-output/implementation-artifacts/audits/preflight/0-7-review-result-schema-preflight-20260703-0136.md` Verdict 为 `GO`。
- 再次核对 0-1 为硬前置且已 `done`，核心产物 `superinterviewer/contracts/common_types.schema.json`、`superinterviewer/contracts/command.schema.json`、`superinterviewer/contracts/validate.py` 与 `tests/test_contract_schemas.py` 均存在；0-5/0-6 相邻可复用产物也为 `done`。
- `python -B -m unittest tests.test_review_result_contract`：红阶段先因 `review_result.schema.json` 缺失失败；实现 schema 后字段/语义测试通过。
- `python -B -m unittest tests.test_review_result_contract`：红阶段先因 `fixtures/review_result` 缺失失败；实现 fixtures 后 5 个测试通过。
- `python -B -m unittest tests.test_review_result_contract`：红阶段先因 `validate.py` 未输出 `review_result/*` 结果失败；注册校验入口后 6 个测试通过。
- `python -B -m unittest tests.test_tool_contract tests.test_review_result_contract tests.test_skill_contract_validation`：14 个测试通过，覆盖入口拆分后的 Tool / Skill / ReviewResult 回归。
- `python -B -m unittest discover`：完整标准库 unittest 发现路径执行，50 个测试通过。
- `python -B superinterviewer\contracts\validate.py`：真实校验入口输出 `ok: true`，ReviewResult 3 个成功 fixture 均 accepted，3 个失败 fixture 均 rejected。
- `Get-ChildItem -Path superinterviewer\contracts -Recurse -File -Filter *.json | ConvertFrom-Json`：全部 contract JSON schema / fixture 文件均可解析。
- LSP diagnostics（语言服务器诊断）on `superinterviewer/contracts/validate.py`、`superinterviewer/contracts/tool_validate.py`、`superinterviewer/contracts/review_result_validate.py`、`tests/test_review_result_contract.py`：No diagnostics found。
- `rg -n "Any|type: ignore|pyright: ignore|except Exception|except BaseException|import asyncio|pandas|cast\(" ...`：无命中。
- pure LOC 自检：`superinterviewer/contracts/validate.py` 为 139，`superinterviewer/contracts/tool_validate.py` 为 149，`superinterviewer/contracts/review_result_validate.py` 为 87，`tests/test_review_result_contract.py` 为 170，均低于 250 上限。
- 控制边界自检：`git status --short -- superinterviewer\runtime superinterviewer\agents superinterviewer\tools superinterviewer\storage superinterviewer\skills runtime agents tools storage skills` 无输出；仓库根目录 `contracts/` 不存在。
- `git diff --check`：通过；仅输出既有 LF/CRLF 工作树提示。
- 审计报告 `_bmad-output/implementation-artifacts/audits/code-review/0-7-review-result-schema-review-20260703-0203.md` Verdict 为 `CHANGES_REQUESTED`，P0 为空，P1 为 `P1_REVIEW_RESULT_SCHEMA_ROOT_MISMATCH` 与 `P1_REVIEW_RESULT_VALIDATOR_ALLOWS_EXTRA_FIELDS`。
- `python -B -m unittest tests.test_review_result_contract`：红阶段新增 P1-1/P1-2 回归后失败 6 项，失败原因分别为根对象仍要求 `review_result` 包装层、`validate_review_result()` 未拒绝顶层额外字段。
- `python -B -m unittest tests.test_review_result_contract`：修复后 8 个测试通过。
- `python -B -m unittest tests.test_tool_contract tests.test_review_result_contract tests.test_skill_contract_validation`：16 个测试通过。
- `python -B -m unittest discover`：52 个测试通过。
- `python -B superinterviewer\contracts\validate.py`：真实校验入口输出 `ok: true`，ReviewResult 3 个成功 fixture accepted，3 个失败 fixture rejected。
- `python -B -m compileall superinterviewer tests -q`：通过，退出码 0。
- `git diff --check`：通过，退出码 0；仅输出既有 LF/CRLF 工作树提示。
- 审计探针 `jsonschema.Draft202012Validator(schema).validate(accepted_fixture)`：通过，裸 `accepted.json` 可直接按根 schema 校验。
- 审计探针 `validate_review_result()` 注入 `event_type`、`state_change`、`next_state`、`transition`、`commit_intent`：通过，均返回 `"{field} is not allowed"`。
- LSP diagnostics（语言服务器诊断）on `superinterviewer/contracts/review_result_validate.py`、`tests/test_review_result_contract.py`：No diagnostics found。
- pure LOC 自检：`superinterviewer/contracts/review_result_validate.py` 为 89，`tests/test_review_result_contract.py` 为 182，均低于 250 上限。

### Completion Notes List

- 已从 `mvp_execution_design.md` 2.6 与 `contraction.md` 1.5 抽取并冻结 `ReviewResult` 字段、`decision` 三态枚举、`policy_checks` 六项布尔子字段与 `audit_summary` 隐藏思维链约束。
- 已新增 `review_result.schema.json`，字段全量必填，`decision` 严格限定为 `accepted|retryable_error|blocking_error`，`policy_checks` 禁止缺项和额外字段，`decision=accepted` 时 `accepted_draft_hash` 必须为非空字符串。
- 已在 schema 的 `x-runtime-behavior` 中文档化三态 Runtime 行为：`accepted` 需 Runtime 二次 StateGuard 后提交 DomainEvent；`retryable_error` 最多 1 次有限重试且不写事件；`blocking_error` 返回阻塞原因且不写事件。
- 已提供 ReviewResult 成功 fixture、三态合法 fixture 覆盖，以及非法 decision、缺少 `no_hidden_chain_of_thought`、accepted 但 hash 为 null 三类失败 fixture。
- 已新增 `review_result_validate.py` 并扩展 `validate.py` 入口覆盖 ReviewResult fixtures；未新增第三方依赖。
- 已将既有 Tool 校验逻辑拆到 `tool_validate.py`，保持入口行为不变，同时解决 `validate.py` 超过 250 pure LOC 的代码质量硬门禁。
- 控制边界自检通过：未实现 ReviewerAgent、Runtime 分支处理、事件写入、状态写入、Tool 执行或 Memory 读写；未新建仓库根目录 `contracts/`。
- 已修复 P1-1：`review_result.schema.json` 根对象现在直接声明裸 `ReviewResult` 字段、必填项、三态枚举、accepted hash 条件与 `ReviewPolicyChecks` 引用，不再要求外包 `review_result` 字段。
- 已修复 P1-2：`validate_review_result()` 现在拒绝所有顶层额外字段，覆盖 `event_type`、`state_change`、`next_state`、`transition`、`commit_intent` 等 Runtime/状态提交意图字段。
- 已记录 P2-1：`story-index.md` 状态快照滞后，按审计结论留待 P1 复审 PASS 后的状态登记阶段处理，本轮不主动扩大范围。
- 状态登记已完成：复审 Verdict 为 `PASS`、Done Eligibility 为 `YES`，本 Story 已登记为 `done`；P2-1 已在状态登记范围内通过同步 `story-index.md` 当前 Story 状态修复。

### File List

- `_bmad-output/implementation-artifacts/stories/0-7-review-result-schema.md`
- `_bmad-output/implementation-artifacts/sprint-status.yaml`
- `superinterviewer/contracts/review_result.schema.json`
- `superinterviewer/contracts/review_result_validate.py`
- `superinterviewer/contracts/tool_validate.py`
- `superinterviewer/contracts/validate.py`
- `superinterviewer/contracts/fixtures/review_result/accepted.json`
- `superinterviewer/contracts/fixtures/review_result/retryable_error.json`
- `superinterviewer/contracts/fixtures/review_result/blocking_error.json`
- `superinterviewer/contracts/fixtures/review_result/invalid_decision_rejected.json`
- `superinterviewer/contracts/fixtures/review_result/missing_policy_no_hidden_chain_of_thought.json`
- `superinterviewer/contracts/fixtures/review_result/accepted_null_hash.json`
- `tests/test_review_result_contract.py`
- `_bmad-output/implementation-artifacts/audits/fixes/0-7-review-result-schema-fix-20260703-0210.md`
