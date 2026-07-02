# Story 0-5: ToolRequest / ToolResult 结构定义

Status: ready-for-dev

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

- [ ] Task 1：抽取并冻结字段定义（AC #1-#3, #7）
  - [ ] 1.1 从 `mvp_execution_design.md` 2.5 节逐字段抽取 `ToolRequest`/`ToolResult` 字段表
  - [ ] 1.2 从 `contraction.md` 1.6 节交叉核对字段名、类型、枚举是否完全一致；如有出入以 `mvp_execution_design.md` 为权威
  - [ ] 1.3 从 `contraction.md` 3.1 节抽取 `ToolSpec` 字段表
- [ ] Task 2：编写 `contracts/tool.schema.json`（AC #1-#7）
  - [ ] 2.1 定义 `ToolRequest` 子 schema
  - [ ] 2.2 定义 `ToolResult` 子 schema，含禁止字段的显式声明（如用 `not: {required: [...]}` 或等价机制）
  - [ ] 2.3 引用（或临时内嵌，标注 TODO）`SourceRef`、`PrivacyClass` 定义
  - [ ] 2.4 定义 `ToolSpec` 子 schema
- [ ] Task 3：编写 fixtures（AC #8）
  - [ ] 3.1 编写成功 fixture：合法 `ToolRequest`、合法 `ToolResult`（`status=ok`）、合法 `ToolSpec`
  - [ ] 3.2 编写失败 fixture A/B/C
- [ ] Task 4：编写最小校验入口（AC #9）
  - [ ] 4.1 编写脚本，遍历 fixtures 目录，对每个文件执行 schema 校验
  - [ ] 4.2 断言成功 fixture 全部通过，失败 fixture 全部被拒绝
- [ ] Task 5：自检控制边界（AC #10）
  - [ ] 5.1 确认改动范围只在 `contracts/` 与其 fixtures 子目录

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

## Dev Agent Record（开发代理记录）

### Agent Model Used

待实现时填写

### Debug Log References

待实现时填写

### Completion Notes List

待实现时填写

### File List

待实现时填写
