---
baseline_commit: ff2c55043a22ccad9d5dafa7212243cb8c28e65c
---

# Story 0-5: ToolRequest / ToolResult 结构定义

Status: done

## Story

作为 Contract Layer（契约层）的实现者，
我想为 `ToolRequest` 与 `ToolResult` 建立机器可校验的 schema（结构定义）与 fixtures（样例数据），
以便后续 Tool Router（工具路由）、ToolPolicyEngine（工具策略引擎）和 Runtime 在实现阶段只消费稳定契约，不需要重新定义字段、枚举或失败样例。

## Acceptance Criteria（验收标准）

1. 新增 `contracts/tool.schema.json`，覆盖 `ToolRequest` 与 `ToolResult` 两个结构定义，且必须包含以下 `ToolRequest` 字段（字段名、类型、约束与示例值均以 `mvp_execution_design.md` 第 345-367 行 JSON 示例为准）：
   `schema_version`（固定值 `tool_request.v1`）、`request_id`、`task_id`、`caller`、`tool_name`、`operation`、`scope.scope_type`、`scope.session_id`、`scope.resource_ids[]`、`privacy_class`、`arguments`、`source_refs_required`、`created_at`。
2. `ToolResult` 必须包含以下字段（同上来源第 369-384 行）：
   `schema_version`（固定值 `tool_result.v1`）、`result_id`、`request_id`、`tool_name`、`status`、`data`、`source_refs`、`warnings`、`error`、`privacy_summary`、`created_at`。
3. `ToolResult.status` 枚举必须严格限定为 `ok`、`denied`、`error` 三值（不得增删），来源：`mvp_execution_design.md` 第 389 行 与 `contraction.md` 第 197 行。
4. schema 必须显式声明 `ToolResult` 禁止包含 `event_type`、`state_change`、`DomainEvent` 三个字段（`mvp_execution_design.md` 第 390 行、`contraction.md` 第 205 行、`execution_graph.md` 第 155 行、第 479 行）；校验器在检测到这些字段时必须判定该 `ToolResult` 无效。
5. `ToolRequest.privacy_class` 与 `ToolResult` 内涉及隐私等级的字段必须引用 `PrivacyClass` 枚举 `public|private|sensitive`（`mvp_execution_design.md` 第 186 行），不得在本 schema 内重新定义该枚举，而是引用 0-1 Story 交付的 `PrivacyClass` 定义（若 0-1 尚未落地为可 `$ref` 的文件，先以 `mvp_execution_design.md` 第 172-189 行 Common Types 为权威内嵌，并在 Dev Notes 标记为"待 0-1 落地后改为引用"）。
6. `ToolResult.source_refs` 中每个元素必须符合 `SourceRef` 结构（`source_type`、`source_id`、`path`、`span.start`、`span.end`、`summary`，`source_type` 枚举见 `contraction.md` 第 24 行），同样复用 0-1 的 `SourceRef` 定义，不重新定义。
7. 新增 `contracts/tool_spec.schema.json`（或在 `contracts/tool.schema.json` 内附加 `ToolSpec` 子结构，两种组织方式均可，但必须在 Dev Notes 中说明选择理由），覆盖 `ToolSpec` 的全部字段：`tool_name`、`version`、`operations`、`input_schema`、`output_schema`、`allowed_callers`、`allowed_scopes`、`privacy_class`、`source_refs_required`、`is_remote`、`enabled`、`write_capability`（来源：`contraction.md` 第 428-445 行）。
8. 为 `ToolRequest`、`ToolResult`、`ToolSpec` 分别提供至少 1 个"成功 fixture"（合法样例，可直接通过校验）与至少 2 个"失败 fixture"（用于回归测试校验器能否正确拒绝）：
   - 失败样例 A：`ToolResult.status` 取值为非枚举值（如 `"success"`），校验必须拒绝。
   - 失败样例 B：`ToolResult` 中出现禁止字段 `event_type`，校验必须拒绝。
   - 失败样例 C（针对 `ToolRequest`）：`scope.scope_type` 缺失或为空字符串，校验必须拒绝（对应"最小权限"规则，`mvp_execution_design.md` 第 136 行、`contraction.md` 第 452 行）。
9. 提供一个最小校验入口（脚本或函数），可对上述 fixtures 逐一执行校验并输出通过/拒绝结果；不得引入项目当前未使用的新第三方依赖（除非 0-1 Story 已引入 `jsonschema` 之类的库，此时可复用）。
10. 本 Story 不得新增、修改任何涉及 `runtime/`、`tools/`（实现）、`storage/` 目录下的可执行逻辑；只允许新增/修改 `contracts/` 与其 fixtures 目录下的文件。

## Tasks / Subtasks

- [x] Task 1：抽取并冻结字段定义（AC #1-#3, #7）
  - [x] 1.1 从 `mvp_execution_design.md` 2.5 节逐字段抽取 `ToolRequest`/`ToolResult` 字段表
  - [x] 1.2 从 `contraction.md` 1.6 节交叉核对字段名、类型、枚举是否完全一致；如有出入以 `mvp_execution_design.md` 为权威
  - [x] 1.3 从 `contraction.md` 3.1 节抽取 `ToolSpec` 字段表
- [x] Task 2：编写 `contracts/tool.schema.json`（AC #1-#7）
  - [x] 2.1 定义 `ToolRequest` 子 schema
  - [x] 2.2 定义 `ToolResult` 子 schema，含禁止字段的显式声明（如用 `not: {required: [...]}` 或等价机制）
  - [x] 2.3 引用（或临时内嵌，标注 TODO）`SourceRef`、`PrivacyClass` 定义
  - [x] 2.4 定义 `ToolSpec` 子 schema
- [x] Task 3：编写 fixtures（AC #8）
  - [x] 3.1 编写成功 fixture：合法 `ToolRequest`、合法 `ToolResult`（`status=ok`）、合法 `ToolSpec`
  - [x] 3.2 编写失败 fixture A/B/C
- [x] Task 4：编写最小校验入口（AC #9）
  - [x] 4.1 编写脚本，遍历 fixtures 目录，对每个文件执行 schema 校验
  - [x] 4.2 断言成功 fixture 全部通过，失败 fixture 全部被拒绝
- [x] Task 5：自检控制边界（AC #10）
  - [x] 5.1 确认改动范围只在 `contracts/` 与其 fixtures 子目录

### Review Follow-ups (AI)

- [x] 2026-07-02 代码审计 P0/P1：审计报告确认 P0/P1 均为 0，`Required Fixes`（必修项）中阻塞性修复为“无”；无需修改实现代码。
- [x] 2026-07-02 P2 记录：`story-index.md` 状态快照陈旧，审计分类为 `fix-before-wave-closeout`；不属于本轮 P0/P1 修复范围。
- [x] 2026-07-02 P2 记录：后续 Story preflight（开工预检）提示应使用真实 `prds/prd-SuperInterviewer-2026-07-01/...` 规划路径；不属于本轮 P0/P1 修复范围。
- [x] 2026-07-03 P0/P1 复核：重新读取审计报告后确认 P0/P1 Required Fixes（必修项）仍为 0；无失败测试或实现修复需要新增，仅复跑现有 Story 验证与审计检查。

## Dev Notes（开发说明）

### 实现边界

- 控制边界：**CONTRACT_LAYER（契约层）**。本 Story 只声明 schema、枚举、边界规则和校验入口。
- 不拥有：STATE（状态）、FLOW（流程）、EXECUTION（执行）、TOOL ACCESS（工具访问）、MEMORY（记忆）。
- 本 Story 绝不实现真实的 Tool Router 执行逻辑、MCP 适配器逻辑或 allowlist 引擎；那些属于 EPIC 4（Tool & MCP Layer）。

### 契约不变量（必须遵守）

- FA-INV-05：Tool Router 只拥有 TOOL ACCESS（工具访问）——本 schema 定义的 `ToolResult` 绝不能携带足以让调用方绕过 Runtime 写状态的字段。
- FA-INV-08：任何框架输出必须先降级为 `AgentDraft`、`ToolResult` 或 `ReviewResult`，再经 Runtime 决策——`ToolResult` 是该降级链条的一环，因此其 schema 必须自证"不可直接提交事实"。
- CL-INV-01：Contract Layer 只声明 schema、枚举、边界规则和校验入口，不拥有 STATE/FLOW/EXECUTION/TOOL ACCESS/MEMORY（`contraction.md` 第 11 行）。
- CL-INV-06：Tool（工具）输出必须降级为 `ToolResult`；任一输出不得绕过 Runtime 影响 state（状态）（`contraction.md` 第 16 行）。

### 可修改/新增的文件位置

- `contracts/tool.schema.json`（新增，主 schema 文件，`ToolRequest` + `ToolResult`）
- `contracts/tool_spec.schema.json`（新增，或并入 `tool.schema.json`，需在实现时二选一并说明理由）
- `contracts/fixtures/tool_request/*.json`（新增，成功 + 失败样例）
- `contracts/fixtures/tool_result/*.json`（新增，成功 + 失败样例）
- `contracts/fixtures/tool_spec/*.json`（新增，成功 + 失败样例）
- 校验入口脚本建议位置：`contracts/validate.py`（若 0-1 Story 已建立统一校验入口，则复用并扩展，不重复建立）

### 不得越过的控制边界

- 不得创建或修改 `tools/`、`runtime/`、`storage/` 目录下的任何实现文件。
- 不得在本 Story 中实现 `ToolRouter.execute`、`ToolRouter.register`、`ToolRouter.list_allowed` 的真实逻辑（`mvp_execution_design.md` 第 124-129 行）——这些属于 EPIC 4。
- 不得定义或修改 allowlist/denylist 的运行时判定逻辑（`contraction.md` 第 470-480 行）——本 Story 只在 `ToolSpec.enabled`/`is_remote` 字段层面声明约束，不实现判定引擎。

### 依赖前置与类型复用说明

- 依赖 0-1（Common Types & Command Contracts）：`SourceRef`、`PrivacyClass` 字段定义必须直接复用 0-1 的产出，不重新定义。若开发本 Story 时 0-1 尚未合并，先按 `mvp_execution_design.md` 第 172-189 行内嵌定义，并在代码/schema 注释中标记 `# TODO: 0-1 合并后改为 $ref`。
- 本 Story 不依赖 0-6（SkillContract）、0-7（ReviewResult）、0-8（CliViewModel），彼此为同层并列关系，可并行开发。
- 下游消费方（不在本 Story 范围内实现，仅供理解上下文）：`ToolRouter`、`ToolPolicyEngine`、Runtime（`execution_graph.md` 第 18 行 L0.C4）。

### fake/stub/real runtime 策略

- 按 `execution_graph.md` 第 190 行 MOCK STRATEGY MAP，L0 Contract 层策略为「schema fixtures + validator stub」——本 Story 只需要产出 schema 与 fixtures，校验器可以是最小化的 stub（例如基于标准库或已引入的 `jsonschema` 的薄封装），不需要产出生产级校验框架。

### 测试方式

- 使用标准库或项目已引入的 `jsonschema`（如 0-1 已引入则复用，否则优先用标准库手写最小校验函数，不引入新依赖）。
- 测试内容：对每个 fixture 执行校验，成功样例必须通过，失败样例必须被拒绝并给出可读错误信息。
- 不需要覆盖真实网络调用、真实文件系统写入等集成测试；本 Story 是纯粹的结构校验测试。

### Project Structure Notes（项目结构说明）

- 遵循 `mvp_execution_design.md` 第 30-42 行给出的推荐模块结构，`contracts/` 目录承载本 Story 全部产出。
- `contracts/` 目录是全项目唯一允许定义共享 schema 的位置；不得在 `tools/`、`runtime/` 下散落重复定义（`mvp_execution_design.md` 第 42 行："所有层只能依赖契约，不得越层调用实现"）。
- 依赖方向必须遵循 `mvp_execution_design.md` 第 604-611 行声明的方向：`tools -> contracts`，反向禁止。

### References（来源引用）

- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#2.5 ToolRequest / ToolResult schema, 第345-393行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#2.1 Common Types, 第172-189行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#1.3 Tool Interface, 第120-140行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#3.3 Strict Ownership Rules, 第600-621行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md#5. 最终不变量 FA-INV-01~10, 第247-260行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#0. Contract Layer Invariants CL-INV-01~06, 第7-16行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#1.6 ToolRequest / ToolResult schema, 第169-205行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#3. TOOL CONTRACTS, 第426-480行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md#EPIC 0 Acceptance Criteria, 第288-296行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#L0 — Contract Bootstrap Layer, 第9-21行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#FORBIDDEN DEPENDENCIES, 第150-159行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#MOCK STRATEGY MAP, 第186-197行]

## Change Log

- 2026-07-02：实现 0-5 ToolRequest / ToolResult / ToolSpec schema、fixtures（样例数据）、标准库校验入口和 unittest 覆盖，并将 Story 状态推进到 `review`。
- 2026-07-02：处理 0-5 代码审计 follow-up（跟进项）：P0/P1 Required Fixes（必修项）为 0；仅记录 P2，未修改实现代码，新增 fixes（修复）报告。
- 2026-07-03：复核 0-5 代码审计 P0/P1 Required Fixes（必修项）为 0，复跑 Story 测试、回归测试与审计检查，并新增 fixes（修复）报告。
- 2026-07-03：完成 status-registration-only（仅状态登记）：复审报告 Verdict 为 PASS、Done Eligibility 为 YES，Story 与 sprint 状态由 `review` 登记为 `done`。

## Dev Agent Record（开发代理记录）

### Agent Model Used

GPT-5 Codex

### Debug Log References

- `python -B -m unittest tests.test_tool_contract`：红绿循环中逐任务执行，最终 7 个测试通过。
- `python -B -m unittest discover`：完整标准库测试发现路径执行，38 个测试通过。
- `python -B superinterviewer\contracts\validate.py`：真实校验入口执行，输出 `ok: true`，9 个 Tool fixture 均符合预期通过/拒绝结果。
- `Get-ChildItem -Path superinterviewer\contracts -Recurse -Filter *.json | ConvertFrom-Json`：全部 contract JSON schema / fixture 文件均可解析。
- `mcp__lsp.diagnostics`：`superinterviewer/contracts/validate.py` 与 `tests/test_tool_contract.py` 均无诊断。
- `rg -n "Any|type: ignore|pyright: ignore|except Exception|except BaseException|import asyncio|pandas|cast\(" superinterviewer/contracts/validate.py tests/test_tool_contract.py`：未发现显式 escape hatch。
- pure LOC 自检：`superinterviewer/contracts/validate.py` 为 227，`tests/test_tool_contract.py` 为 191，均低于 250 上限。
- `python -B -m unittest tests.test_tool_contract`：审计修复复跑，7 个测试通过。
- `python -B -m unittest discover`：审计修复复跑，38 个测试通过。
- `python -B superinterviewer\contracts\validate.py`：审计修复复跑，输出 `ok: true`，9 个 Tool fixture 均符合预期通过/拒绝结果。
- `Get-ChildItem -Path superinterviewer\contracts -Recurse -File -Filter *.json | ConvertFrom-Json`：审计修复复跑，全部 contract JSON schema / fixture 文件均可解析。
- `git status --short -- superinterviewer\runtime superinterviewer\tools superinterviewer\storage runtime tools storage`：无输出，未触碰禁止目录。
- `python -B -m unittest tests.test_tool_contract`：2026-07-03 复核，7 个测试通过。
- `python -B -m unittest discover`：2026-07-03 复核，38 个测试通过。
- `python -B superinterviewer\contracts\validate.py`：2026-07-03 复核，输出 `ok: true`，9 个 Tool fixture 均符合预期通过/拒绝结果。
- `Get-ChildItem -Path superinterviewer\contracts -Recurse -File -Filter *.json | ConvertFrom-Json`：2026-07-03 复核，全部 contract JSON schema / fixture 文件均可解析。
- `git status --short -- superinterviewer\runtime superinterviewer\tools superinterviewer\storage runtime tools storage`：2026-07-03 复核，无输出，未触碰禁止目录。
- `rg -n "Any|type: ignore|pyright: ignore|except Exception|except BaseException|import asyncio|pandas|cast\(" superinterviewer/contracts/validate.py tests/test_tool_contract.py`：2026-07-03 复核，无命中。

### Completion Notes List

- 已从 `mvp_execution_design.md` 2.5 与 `contraction.md` 1.6/3.1 抽取并冻结 `ToolRequest`、`ToolResult`、`ToolSpec` 字段、枚举和边界规则。
- 已新增 `tool.schema.json`，定义 `ToolRequest` 与 `ToolResult`，其中 `ToolResult.status` 严格限定为 `ok|denied|error`，并显式禁止 `event_type`、`state_change`、`DomainEvent`。
- 已新增独立 `tool_spec.schema.json`；选择独立文件是因为 `ToolSpec` 描述 ToolRouter 注册规格，而 `tool.schema.json` 只承载请求/结果交换载荷。
- 已通过 `$ref` 复用 0-1 的 `PrivacyClass` 与 `SourceRef`，未在本 Story 内重新定义通用枚举或来源引用结构。
- 已提供 `ToolRequest`、`ToolResult`、`ToolSpec` 的成功 fixture 和至少 2 个失败 fixture；失败路径覆盖 `status=success`、禁止 `event_type`、`scope.scope_type` 缺失/空值、缺失 `tool_name`、非法 `privacy_class`。
- 已新增标准库校验入口 `validate.py`，可遍历全部 Tool fixtures 并输出 accepted/rejected 报告；未新增第三方依赖。
- 控制边界自检通过：本次未新增或修改 `runtime/`、`tools/`（实现）、`storage/` 下的可执行逻辑，未实现 ToolRouter、ToolPolicyEngine、EventStore 或 Runtime 流程决策。
- 审计报告 `0-5-tool-request-result-schema-review-20260702-2323.md` 中 P0/P1 Required Fixes 为 0；本次未修改实现代码，仅记录 P2 与生成 fixes 报告。
- 2026-07-03 复核审计报告后，P0/P1 Required Fixes 仍为 0；本轮未修改实现代码或测试文件，仅复跑验证、记录 P2 仍为剩余非阻塞项，并生成新的 fixes 报告。
- 2026-07-03 状态登记：已读取最新 re-review 报告，P2 已登记并分类；不存在未分类、未登记或影响后续 Story 开工/集成的 P2，Story 与 `sprint-status.yaml` 已登记为 `done`。

### File List

- `_bmad-output/implementation-artifacts/stories/0-5-tool-request-result-schema.md`
- `_bmad-output/implementation-artifacts/sprint-status.yaml`
- `superinterviewer/contracts/tool.schema.json`
- `superinterviewer/contracts/tool_spec.schema.json`
- `superinterviewer/contracts/validate.py`
- `superinterviewer/contracts/fixtures/tool_request/valid.json`
- `superinterviewer/contracts/fixtures/tool_request/missing_scope_type.json`
- `superinterviewer/contracts/fixtures/tool_request/empty_scope_type.json`
- `superinterviewer/contracts/fixtures/tool_result/valid.json`
- `superinterviewer/contracts/fixtures/tool_result/invalid_status_success.json`
- `superinterviewer/contracts/fixtures/tool_result/forbidden_event_type.json`
- `superinterviewer/contracts/fixtures/tool_spec/valid.json`
- `superinterviewer/contracts/fixtures/tool_spec/missing_tool_name.json`
- `superinterviewer/contracts/fixtures/tool_spec/invalid_privacy_class.json`
- `tests/test_tool_contract.py`
- `_bmad-output/implementation-artifacts/audits/fixes/0-5-tool-request-result-schema-fix-20260702-2332.md`
- `_bmad-output/implementation-artifacts/audits/fixes/0-5-tool-request-result-schema-fix-20260703-0005.md`
