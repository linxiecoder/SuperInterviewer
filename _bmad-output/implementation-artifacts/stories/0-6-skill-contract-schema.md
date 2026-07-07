---
baseline_commit: ff2c55043a22ccad9d5dafa7212243cb8c28e65c
---

# Story 0-6: SkillContract 结构定义

Status: done

## Story

作为 Contract Layer（契约层）的实现者，
我想为 `SkillContract` 及其内部子结构（`SkillInputSchema`、`SkillOutputSchema`、`ReviewerRequirement`、`ToolPolicy`、`PrivacyPolicy`、`SourceRefPolicy`）建立机器可校验的结构框架，
以便 SkillLoader（技能加载器）、Agent、ToolPolicyEngine 在后续实现阶段都能依赖同一份稳定的技能契约结构，而不需要重新定义或各自发明字段。

**范围警示（必读）**：本 Story 只交付 **结构框架**，绝不交付 7 个内置 Skill（`coverage_plan_v1` 等）的具体 prompt template 文本或 output payload 内容。详见下方 Dev Notes「SkillContract 内容边界」一节。

## Acceptance Criteria（验收标准）

1. 新增 `contracts/skill_contract.schema.json`，覆盖 `SkillContract` 顶层字段（字段名与约束以 `contraction.md` 第 487-501 行字段表为权威，`mvp_execution_design.md` 未提供 SkillContract 的完整 JSON 示例，故本 schema 以 `contraction.md` 为主要来源）：
   `skill_id`、`version`、`task_type`、`input_schema`、`output_schema`、`prompt_template`、`allowed_agents`、`tool_policy`、`privacy_policy`、`reviewer_requirement`、`source_ref_policy`、`blocking_conditions`。
2. schema 必须声明：`skill_id` 每类 Agent task 必须解析到唯一 `SkillContract`；`version` 不匹配时视为配置错误（Runtime 得到明确配置错误，不进入 Agent 执行）——本 AC 只要求 schema 层面对 `skill_id`/`version` 做类型与非空约束，不要求实现"解析"或"版本匹配判定"的运行时逻辑（那属于 EPIC 6 SkillLoader）。
3. `SkillInputSchema` 子结构必须能够约束 `AgentTask`、`ContextPack`、必要 `source_refs` 与隐私范围（来源：`contraction.md` 第 518 行）；`SkillOutputSchema` 子结构必须能约束 `AgentDraft.content` 并声明 `output_type`（来源：`contraction.md` 第 519 行）。两者可用 JSON Schema 的 `$ref`/占位子 schema 表达"结构存在且可扩展"，不需要为每个内置 Skill 填充具体字段内容（内容定义不在本 Story 范围，见下方边界说明）。
4. `ReviewerRequirement` 子结构必须能表达 `contraction.md` 第 525-533 行 "reviewer requirement 表"的语义骨架：对每个 `output_type`（`question`、`feedback`、`conflict`、`next_actions`、`report`、`story_card`、`tool_result`）都能声明 `requires_reviewer`（布尔或 `是`/`条件需要`）与 `blocking_conditions`（字符串列表）。schema 不需要预填 7 行具体阻塞条件文案（那是内容，非结构），但结构必须能承载这些内容。
5. `ToolPolicy` 子结构必须能表达 `contraction.md` 第 447-457 行 "ToolPolicy rules" 的语义骨架：状态先行、最小权限、读写分离、来源绑定、脱敏日志、外部禁用、不可信上下文这 7 项规则，至少需要有字段能够开关/声明这些策略维度（例如 `allow_write_operations: boolean`、`remote_mcp_enabled: boolean` 等），具体字段设计由开发者决定，只要求语义覆盖完整。
6. `PrivacyPolicy` 子结构必须覆盖 `contraction.md` 第 535-542 行 4 项规则的语义骨架：不保存隐藏思维链、敏感正文脱敏、`audit_summary` 允许保存内容边界、远程 MCP 默认禁用。
7. `SourceRefPolicy` 子结构必须覆盖 `contraction.md` 第 544-554 行 6 项规则的语义骨架：Agent 生成内容默认必须提供 `source_refs`（除注册简历/岗位等原始输入事件外）、`question`/`feedback`/`conflict`/`report`/`story_card`/`ToolResult` 各自的来源引用要求。
8. schema 必须能够表达并校验 7 个内置 `SkillContract` 的"存在性清单"（即校验器可以确认 `coverage_plan_v1`、`question_generation_v1`、`backend_feedback_v1`、`fact_conflict_v1`、`report_generation_v1`、`story_card_v1`、`review_contract_v1` 这 7 个 `skill_id` 各自对应一个符合结构的 fixture 文件），来源：`contraction.md` 第 502-512 行内置 SkillContract 列表。**但每个 fixture 内部的 `prompt_template` 与 `output_schema` 内容可以是占位符/最小骨架，不要求可直接用于真实模型调用**。
9. 提供至少 1 个"结构完整的成功 fixture"（覆盖全部 7 个内置 Skill，每个都是最小骨架但字段齐全）与至少 2 个"失败 fixture"：
   - 失败样例 A：某 `SkillContract` 缺少 `reviewer_requirement` 字段，校验必须拒绝（对应"schema missing 时 Runtime 得到明确配置错误"的契约意图，`contraction.md` 第 520 行）。
   - 失败样例 B：某 `SkillContract` 的 `skill_id` 不在 7 个内置枚举范围内且未声明为自定义扩展，校验应能识别并给出明确提示（具体拒绝/警告策略由开发者设计，但必须有可观察的失败信号）。
10. 提供最小校验入口，能对 fixtures 逐一执行校验并输出通过/拒绝结果，复用 0-5/0-7 已建立的校验脚本模式（若已存在），不重复建立。
11. 本 Story 不得新增、修改任何涉及 `skills/`（实现）、`agents/`（实现）目录下的可执行逻辑；只允许新增/修改 `contracts/` 与其 fixtures 目录下的文件。SkillLoader 的加载/校验能力属于 EPIC 6（Skill System）的 `6-1-skill-loader-and-enforcement`，不在本 Story 范围内。

## Tasks / Subtasks

- [x] Task 1：抽取并冻结结构框架定义（AC #1-#7）
  - [x] 1.1 从 `contraction.md` 4.1 节抽取 `SkillContract` 顶层字段表
  - [x] 1.2 从 `contraction.md` 4.2 节抽取 `SkillInputSchema`/`SkillOutputSchema` 语义骨架要求
  - [x] 1.3 从 `contraction.md` 4.3 节抽取 `ReviewerRequirement` 语义骨架（7 类 output_type 的 reviewer 要求表）
  - [x] 1.4 从 `mvp_execution_design.md` 1.3 节 + `contraction.md` 3.2 节抽取 `ToolPolicy` 语义骨架
  - [x] 1.5 从 `contraction.md` 4.4 节抽取 `PrivacyPolicy` 语义骨架
  - [x] 1.6 从 `contraction.md` 4.5 节抽取 `SourceRefPolicy` 语义骨架
- [x] Task 2：编写 `contracts/skill_contract.schema.json`（AC #1-#7）
  - [x] 2.1 定义顶层 `SkillContract` 结构
  - [x] 2.2 定义 `SkillInputSchema`/`SkillOutputSchema` 占位子结构（可扩展，非内容填充）
  - [x] 2.3 定义 `ReviewerRequirement` 子结构
  - [x] 2.4 定义 `ToolPolicy` 子结构
  - [x] 2.5 定义 `PrivacyPolicy` 子结构
  - [x] 2.6 定义 `SourceRefPolicy` 子结构
- [x] Task 3：编写 7 个内置 Skill 的结构骨架 fixture（AC #8-#9）
  - [x] 3.1 `coverage_plan_v1`（PlannerAgent）骨架
  - [x] 3.2 `question_generation_v1`（WriterAgent）骨架
  - [x] 3.3 `backend_feedback_v1`（EvaluatorAgent）骨架
  - [x] 3.4 `fact_conflict_v1`（ConflictAgent）骨架
  - [x] 3.5 `report_generation_v1`（ReportAgent）骨架
  - [x] 3.6 `story_card_v1`（StoryAgent）骨架
  - [x] 3.7 `review_contract_v1`（ReviewerAgent / POLICY_LAYER）骨架
  - [x] 3.8 失败 fixture A/B
- [x] Task 4：编写/复用最小校验入口（AC #10）
- [x] Task 5：自检控制边界（AC #11）

## Dev Notes（开发说明）

### SkillContract 内容边界（必读，避免误实现）

**本 Story 只交付 SkillContract 结构框架，7 个内置 Skill 的 prompt template 和 output payload 内容不在本 Story 范围内，将由后续 Story（6-3 至 6-9）补齐；本 Story 不阻塞，但真实模型接入 Story（3-8）会被那些后续 Story 阻塞。**

具体依据（来源：`epics_v2-1.md` "SKILL CONTENT READINESS" 一节，第 546-576 行）：

| Story 范围 | 是否被阻塞 | 原因 |
|---|---|---|
| E-00 Contract Bootstrap（本 Story 所属） | 否 | 只需 SkillContract 结构框架，不需具体 Skill 内容 |
| E-01 Runtime Core Loop | 否 | 使用 fake Agent harness |
| E-02 Event Sourcing | 否 | 不涉及 Skill 内容 |
| E-06 Skill System 框架 | 否 | 只需 SkillLoader 和 SkillContract 加载/校验能力 |
| E-03 Agent Execution（fake/stub） | 否 | fake harness 返回固定结构 |
| E-03 Agent Execution（real model，即 Story 3-8） | **是** | 真实模型调用需要 prompt template 和 output payload schema |

在真实模型接入（Story 3-8）之前，必须先完成以下 4 个 Skill 的内容定义（对应后续独立 Story）：`coverage_plan_v1`、`question_generation_v1`、`backend_feedback_v1`、`review_contract_v1`。剩余 3 个（`fact_conflict_v1`、`report_generation_v1`、`story_card_v1`）可在对应 Agent Story 之前补齐。

因此：**如果在实现本 Story 时产生"要不要顺手把 prompt 写好"的念头，答案是不要**——那是范围外工作，属于 6-3~6-9 独立 Story，本 Story 的验收标准（AC #8）明确允许 `prompt_template`/`output_schema` 内容是占位符/最小骨架。

### 实现边界

- 控制边界：**CONTRACT_LAYER（契约层）**。本 Story 只声明 schema、枚举、边界规则骨架和校验入口。
- 不拥有：STATE（状态）、FLOW（流程）、EXECUTION（执行）、TOOL ACCESS（工具访问）、MEMORY（记忆）。
- `SkillContract` 本身"是 Runtime 与 Agent Execution Layer 之间的任务协议层，不执行、不存储、不控制流程"（`contraction.md` 第 485 行）——这句话既是产品语义，也是本 Story 的实现边界红线。

### 契约不变量（必须遵守）

- FA-INV-07：Policy（策略）由 Runtime 强制执行，ReviewerAgent 只返回审查结果——`SkillContract.reviewer_requirement` 只是声明性策略数据，不是可执行的策略引擎。
- FA-INV-04：Agent Layer 只拥有 EXECUTION（执行）——`SkillContract` 约束 Agent 的输入输出边界，但不代替 Agent 执行。
- CL-INV-01：Contract Layer 只声明 schema、枚举、边界规则和校验入口，不拥有 STATE/FLOW/EXECUTION/TOOL ACCESS/MEMORY。
- CL-INV-03：EPIC 只能消费或实现 contract，不能把 contract 定义埋回 EPIC 文本——本 Story 产出的 `contracts/skill_contract.schema.json` 是 EPIC 6（Skill System）唯一可依赖的结构来源。

### 可修改/新增的文件位置

- `contracts/skill_contract.schema.json`（新增）
- `contracts/fixtures/skill_contract/coverage_plan_v1.json`（新增，骨架）
- `contracts/fixtures/skill_contract/question_generation_v1.json`（新增，骨架）
- `contracts/fixtures/skill_contract/backend_feedback_v1.json`（新增，骨架）
- `contracts/fixtures/skill_contract/fact_conflict_v1.json`（新增，骨架）
- `contracts/fixtures/skill_contract/report_generation_v1.json`（新增，骨架）
- `contracts/fixtures/skill_contract/story_card_v1.json`（新增，骨架）
- `contracts/fixtures/skill_contract/review_contract_v1.json`（新增，骨架）
- `contracts/fixtures/skill_contract/_invalid_*.json`（新增，失败样例）
- 校验入口：复用 0-5/0-7 建立的 `contracts/validate.py`（若存在）。

### 不得越过的控制边界

- 不得实现 `SkillLoader` 的加载、解析、版本匹配判定逻辑（属于 EPIC 6 的 `6-1-skill-loader-and-enforcement`）。
- 不得填充任何一个内置 Skill 的真实 `prompt_template` 文本或可直接驱动模型输出的 `output_schema` 内容细节（属于 6-3~6-9）。
- 不得实现 `ToolPolicyEngine`（EPIC 4）或 Reviewer 的真实审查逻辑（EPIC 3）。

### 依赖前置与类型复用说明

- 依赖 0-1（Common Types & Command Contracts）：`SourceRef`、`PrivacyClass` 定义直接复用，不重新定义。
- 依赖引用 0-7（ReviewResult）：`ReviewerRequirement.blocking_conditions` 与 0-7 定义的 `decision` 三态决策枚举语义相关，但本 Story **只引用**其决策枚举（`accepted`/`retryable_error`/`blocking_error`），**不重新定义**该枚举。若开发本 Story 时 0-7 尚未完成，可先按 `mvp_execution_design.md` 第 421-427 行内嵌引用值，并标注 `# TODO: 0-7 合并后改为 $ref`。
- 与 0-5（ToolRequest/ToolResult）关系：`ToolPolicy` 子结构在语义上与 0-5 的 `ToolSpec`/`ToolPolicy rules` 相关，但字段定义各自独立（0-5 定义 Tool 侧的 `ToolSpec`，本 Story 定义 Skill 侧对 Tool 使用的策略声明），不重复不冲突。
- 下游消费方（不在本 Story 范围内实现）：SkillLoader（EPIC 6）、Agent（EPIC 3）、ToolPolicyEngine（EPIC 4）（`execution_graph.md` 第 19 行 L0.C5）。

### fake/stub/real runtime 策略

- 按 `execution_graph.md` 第 190 行 MOCK STRATEGY MAP，L0 Contract 层策略为「schema fixtures + validator stub」；按第 193 行 L3 Skill/Policy 层策略为「fixture + stub，用本地 SkillContract fixture 验证缺字段、版本不匹配、ReviewerRequirement」——本 Story 产出的骨架 fixtures 正是为 L3 阶段的这类验证提前准备原料。

### 测试方式

- 使用标准库或项目已引入的 `jsonschema`，复用 0-5/0-7 的校验模式，不引入新依赖。
- 测试重点：7 个内置 Skill 骨架 fixture 是否都能通过结构校验；缺字段/非法 `skill_id` 的失败样例是否被正确拒绝。

### Project Structure Notes（项目结构说明）

- 遵循 `mvp_execution_design.md` 第 30-42 行推荐模块结构；`contracts/` 承载本 Story 全部结构产出，`skills/` 目录（EPIC 6）只能依赖不能修改本 Story 的产出。
- 依赖方向：`skills/` 不得保存用户事实或执行工具（`mvp_execution_design.md` 第 620 行），这条约束应在本 Story 的 schema 描述中作为注释体现，提醒后续实现者。

### References（来源引用）

- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#4.1 SkillContract schema, 第483-512行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#4.2 input/output schema, 第514-521行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#4.3 reviewer requirement, 第523-533行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#4.4 privacy policy, 第535-542行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#4.5 source_ref policy, 第544-554行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#3.2 ToolPolicy rules, 第447-457行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#1.2 Agent Interface, 第82-118行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#2.6 ReviewResult decision枚举, 第421-427行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md#5. 最终不变量 FA-INV-01~10, 第247-260行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#0. Contract Layer Invariants CL-INV-01~06, 第7-16行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md#EPIC 0 Acceptance Criteria, 第288-296行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md#SKILL CONTENT READINESS, 第546-576行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#L0 — Contract Bootstrap Layer, 第9-21行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#MOCK STRATEGY MAP, 第186-197行]

## Change Log

- 2026-07-03 00:58：实现 0-6 SkillContract schema、7 个内置 SkillContract 骨架 fixture、2 个失败 fixture、最小标准库校验入口和 unittest 覆盖，并将 Story 状态推进到 `review`。
- 2026-07-03 01:29：状态登记：复审 PASS、Done Eligibility YES，Story / sprint-status / story-index 同步登记为 `done`；未修改产品代码或测试。

## Dev Agent Record（开发代理记录）

### Agent Model Used

GPT-5 Codex

### Debug Log References

- 预检报告 `_bmad-output/implementation-artifacts/audits/preflight/0-6-skill-contract-schema-preflight-20260703-0039.md` Verdict 为 `GO`。
- 再次核对 0-1 到 0-5 Story 状态均为 `done`，且其 File List 中声明的 schema、fixture 与测试产物均存在；0-7 为目标 Story 明确声明的非阻塞引用。
- `python -B -m unittest tests.test_skill_contract`：红阶段先因 `skill_contract.schema.json` 缺失失败；实现后 3 个测试通过。
- `python -B -m unittest tests.test_skill_contract_fixtures`：红阶段先因 `fixtures/skill_contract` 缺失失败；实现后 2 个测试通过。
- `python -B -m unittest tests.test_skill_contract_validation`：红阶段先因 `validate.py` 未输出 `skill_contract/*` 结果失败；实现后 1 个测试通过。
- `python -B -m unittest tests.test_skill_contract tests.test_skill_contract_fixtures tests.test_skill_contract_validation tests.test_tool_contract`：13 个测试通过。
- `python -B -m unittest discover`：完整标准库 unittest 发现路径执行，44 个测试通过。
- `python -B superinterviewer\contracts\validate.py`：真实校验入口输出 `ok: true`，7 个 SkillContract 成功 fixture 均 accepted，2 个失败 fixture 均 rejected。
- `python -B -c "import json, pathlib; ..."`：`skill_contract.schema.json` 与 `fixtures/skill_contract/*.json` 均可解析。
- `python -B -m compileall superinterviewer tests -q`：Python 编译通过。
- LSP diagnostics（语言服务器诊断）on `superinterviewer/contracts/validate.py`、`superinterviewer/contracts/skill_contract_validate.py`、`tests/test_skill_contract.py`、`tests/test_skill_contract_fixtures.py`、`tests/test_skill_contract_validation.py`：No diagnostics found。
- `rg -n "Any|type: ignore|pyright: ignore|except Exception|except BaseException|import asyncio|pandas|cast\(" ...`：无命中。
- pure LOC 自检：`superinterviewer/contracts/validate.py` 为 246，`superinterviewer/contracts/skill_contract_validate.py` 为 119，3 个新增测试文件分别为 146 / 65 / 32；均未超过 250 行上限，`validate.py` 处于 warning band。
- `git diff --check`：通过；仅输出既有 LF/CRLF 工作树提示。
- 控制边界自检：`git status --short -- superinterviewer\runtime superinterviewer\tools superinterviewer\storage superinterviewer\skills superinterviewer\agents runtime tools storage skills agents` 无输出；仓库根目录 `contracts/` 不存在。

### Completion Notes List

- 已新增 `SkillContract` schema（结构定义），覆盖顶层字段、`skill_id` 内置枚举、`version="skill_contract.v1"`、`SkillInputSchema`、`SkillOutputSchema`、`ReviewerRequirement`、`ToolPolicy`、`PrivacyPolicy` 与 `SourceRefPolicy` 骨架。
- 已用占位骨架声明 `prompt_template` 与 `output_schema.content_schema`，未填充任何真实 Skill prompt template（提示模板）或 output payload（输出载荷）内容。
- 已新增 7 个内置 SkillContract fixture，覆盖 `coverage_plan_v1`、`question_generation_v1`、`backend_feedback_v1`、`fact_conflict_v1`、`report_generation_v1`、`story_card_v1`、`review_contract_v1`。
- 已新增 2 个失败 fixture，覆盖缺少 `reviewer_requirement` 与未知 `skill_id` 两条失败路径。
- 已复用并扩展 `superinterviewer/contracts/validate.py` 入口；新增 `skill_contract_validate.py` 承载 SkillContract 专用校验，避免继续扩大已有入口文件。
- 已确认本 Story 未实现 SkillLoader、ToolPolicyEngine、ReviewerAgent、Runtime 流程决策、事件写入、状态写入或 Memory 读动作。
- 0-7 尚未完成，因此 `review_contract_v1` 的 `review_result` 仍保持占位骨架；未重新定义第四态或真实 ReviewResult payload。
- `validate.py` 当前为 246 pure LOC，处于 warning band；后续若继续增加契约类型，应先拆分 Tool 校验逻辑。
- 状态登记已完成：复审 PASS 且 Done Eligibility YES；唯一 P2（`story-index.md` 状态快照滞后）已在本次登记中同步当前 Story 状态为 `done`。

### File List

- `_bmad-output/implementation-artifacts/stories/0-6-skill-contract-schema.md`
- `_bmad-output/implementation-artifacts/sprint-status.yaml`
- `superinterviewer/contracts/skill_contract.schema.json`
- `superinterviewer/contracts/skill_contract_validate.py`
- `superinterviewer/contracts/validate.py`
- `superinterviewer/contracts/fixtures/skill_contract/coverage_plan_v1.json`
- `superinterviewer/contracts/fixtures/skill_contract/question_generation_v1.json`
- `superinterviewer/contracts/fixtures/skill_contract/backend_feedback_v1.json`
- `superinterviewer/contracts/fixtures/skill_contract/fact_conflict_v1.json`
- `superinterviewer/contracts/fixtures/skill_contract/report_generation_v1.json`
- `superinterviewer/contracts/fixtures/skill_contract/story_card_v1.json`
- `superinterviewer/contracts/fixtures/skill_contract/review_contract_v1.json`
- `superinterviewer/contracts/fixtures/skill_contract/_invalid_missing_reviewer_requirement.json`
- `superinterviewer/contracts/fixtures/skill_contract/_invalid_unknown_skill_id.json`
- `tests/test_skill_contract.py`
- `tests/test_skill_contract_fixtures.py`
- `tests/test_skill_contract_validation.py`
