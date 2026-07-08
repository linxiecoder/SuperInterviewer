---
baseline_commit: 94d6e38bf77018deb7433985250f86fdae528d5a
---

# Story 4-1: ToolRouter + ToolPolicyEngine（allowlist/scope/privacy/source_refs 校验，本地可信工具注册，远程默认禁用）

Status: done

## Story

作为 Tool & MCP Layer（工具与 MCP 层，EPIC 4）的开发者，
我想要实现 `ToolRouter` 和 `ToolPolicyEngine`，接收 Runtime 已生成的 `ToolRequest`，先由 `ToolPolicyEngine` 执行 allowlist（允许列表）、scope（范围）、privacy（隐私）、source_refs（来源引用）和读写权限检查，通过后再由 `ToolRouter` 路由到已注册的本地可信工具（`NativeToolAdapter`），并把结果归一化为 `ToolResult`，
以便 Runtime 在 `StateGuard` 判定允许之后，能安全地发起工具访问请求，而不必自己实现权限校验逻辑；同时确保任何未在 allowlist 中的工具请求、任何越权 scope 的请求、任何远程（MCP）工具请求（默认禁用）都会在到达真正的工具执行逻辑之前被拒绝，绝不泄漏到底层工具或返回可提交事实的结果。

本 Story 只交付**本地可信工具**的注册、路由和策略校验闭环；远程 MCP 的具体适配器实现属于 `4-2-mcp-adapter-stub`，本 Story 只需确保"远程默认禁用"这条策略规则在 `ToolPolicyEngine` 层面就能生效（即使 `4-2` 尚未交付，`ToolPolicyEngine` 也必须能对声明为 `is_remote=true` 的 `ToolSpec` 返回 `denied`）。

## Acceptance Criteria（验收标准）

1. **接口签名**：实现 `ToolRouter.execute(request: ToolRequest) -> ToolResult`、`ToolRouter.register(spec: ToolSpec) -> None`、`ToolRouter.list_allowed(caller: str, scope: str) -> list[ToolSpec]`，签名与 `mvp_execution_design.md` 第 125-129 行一致。[Source: mvp_execution_design.md#1.3 Tool Interface, 120-140行]
2. **allowlist 未命中返回 denied**：未在 allowlist 中注册的 `tool_name` 发起的 `ToolRequest`，`ToolRouter.execute` 必须返回 `ToolResult.status="denied"`，且不得执行任何底层工具逻辑（不得产生真实文件读写、真实网络调用等副作用）。[Source: epics_v2-1.md#EPIC 4 Acceptance Criteria, 117行][Source: contraction.md#3.4 allowlist/denylist rules, 470-480行 "allowlist miss" 行]
3. **scope 缺失或越界返回 denied**：`ToolRequest.scope.scope_type` 为空、缺失，或 `scope.resource_ids[]` 指向的资源超出该工具/调用方允许的范围时，必须返回 `denied`。[Source: epics_v2-1.md#EPIC 4 Acceptance Criteria, 118行][Source: contraction.md#3.4 allowlist/denylist rules, 475行 "scope invalid" 行][Source: contraction.md#3.2 ToolPolicy rules, 452行 "最小权限"]
4. **ToolResult 永不包含状态/事件字段**：`ToolRouter.execute` 返回的 `ToolResult` 无论 `status` 为 `ok`/`denied`/`error`，都绝不能包含 `event_type`、`state_change`、`DomainEvent` 三个字段（复用 0-5 已定义的 schema 约束，本 Story 在运行期实现该约束的强制执行，而非仅停留在 schema 声明层面）。[Source: epics_v2-1.md#EPIC 4 Acceptance Criteria, 119行][Source: contraction.md#3.4 allowlist/denylist rules, 479行 "deny event payload"]
5. **写入型工具只能经 Runtime 审查后的 store operation 路径调用**：`ToolRouter`/`ToolPolicyEngine` 自身绝不提交任何事实（不写 `events.jsonl`、不刷新 `state.json`）；`ToolSpec.write_capability` 声明为写入型的工具，`ToolRouter.execute` 只负责路由和策略校验，真正的持久化提交仍必须在 Runtime 审查通过后走单独的 store operation 路径（不在本 Story 范围内实现该 store operation 本身）。[Source: epics_v2-1.md#EPIC 4 Acceptance Criteria, 120行][Source: mvp_execution_design.md#1.3 Tool Interface, 137行 "读写分离"][Source: contraction.md#3.1 ToolSpec schema, 445行 write_capability 行]
6. **远程 MCP 工具默认拒绝**：任何 `ToolSpec.is_remote=true` 且 `enabled=false`（或未显式加入 allowlist）的工具，其对应 `ToolRequest` 必须被 `ToolPolicyEngine` 判定为 `denied`；只有显式将该工具加入 allowlist 并设置 `enabled=true` 后才可能通过校验（远程工具的真正发现/执行适配器属于 4-2，本 Story 只需保证策略层面默认拒绝）。[Source: epics_v2-1.md#EPIC 4 Acceptance Criteria, 121行][Source: contraction.md#3.4 allowlist/denylist rules, 476-477行 "remote default deny" / "explicit enable"][Source: final-architecture-v1.md#3.5 MCP Integration Strategy, 170行]
7. **状态先行（StateGuard 通过后才可发起工具请求）**：本 Story 不实现 `StateGuard` 本身（那是 Story 1-1 职责），但 `ToolRouter` 的调用契约必须假设 `ToolRequest.caller` 只能由 Runtime 在 `StateGuard` 判定 `Allowed` 之后生成；`ToolRouter` 层面应对 `caller` 字段做基本合法性校验（非空且等于已知的 Runtime 调用方标识），拒绝来源不明的请求。[Source: mvp_execution_design.md#1.3 Tool Interface, 135行 "状态先行"][Source: execution_graph.md#Node-Level Dependency, 112行 "L1.R1 StateGuard -> L5.T1 ToolRouter"]
8. **来源绑定**：任何 `status="ok"` 的 `ToolResult`，`source_refs` 必须非空；`source_refs_required=true` 的请求若无法产出有效 `source_refs`，必须降级为 `denied` 或 `error`，不得返回空 `source_refs` 的 `ok` 结果。[Source: mvp_execution_design.md#1.3 Tool Interface, 138行 "来源绑定"][Source: contraction.md#3.2 ToolPolicy rules, 454行]
9. **脱敏日志**：工具执行失败时，`ToolResult.error` 与任何日志输出都不得包含完整简历、完整回答或完整故事卡片正文；只允许脱敏摘要、错误码、ID 和 `source_refs`。[Source: mvp_execution_design.md#1.3 Tool Interface, 139行 "脱敏日志"][Source: contraction.md#3.2 ToolPolicy rules, 455行][Source: final-architecture-v1.md#3.3 Tool Architecture, 138行]
10. **不可信上下文**：`ToolResult.data` 默认视为 untrusted context（不可信上下文）；`ToolRouter`/`ToolPolicyEngine` 不得因为工具返回内容而改变自身的策略判定逻辑（即工具输出不得覆盖系统策略）。[Source: mvp_execution_design.md#3.3 工具边界, 138行][Source: contraction.md#3.2 ToolPolicy rules, 457行 "不可信上下文"]
11. **本地可信工具注册**：`ToolRouter.register(spec: ToolSpec)` 能正确注册至少 1-2 个本地可信工具（`NativeToolAdapter` 包装的读工具，例如"读取简历片段""读取岗位片段"），并且 `list_allowed(caller, scope)` 能正确返回该调用方在给定范围下被允许使用的工具列表（不包含未注册或范围外的工具）。[Source: mvp_execution_design.md#3.3 Tool Architecture, 129行 NativeToolAdapter][Source: mvp_execution_design.md#1.3 Tool Interface, 128行 list_allowed 签名]
12. **不生成 DomainEvent、不写 events.jsonl/state.json**：本 Story 全部代码路径（`ToolRouter`、`ToolPolicyEngine`、`NativeToolAdapter`）绝不调用任何事件提交接口，绝不直接或间接写入 `events.jsonl`/`state.json`；这是 TOOL_LAYER 控制边界的核心约束。[Source: epics_v2-1.md#EPIC 4 Control Boundary, 115行][Source: execution_graph.md#FORBIDDEN DEPENDENCIES, 155行 "Tool cannot write state directly"]
13. **无 storage(实现)/runtime(实现) import**：`superinterviewer/tools/` 下新增代码不得 `import` `superinterviewer/runtime/` 的实现模块，也不得 `import superinterviewer/storage/session_store.py` 或调用其提交事件的方法（`mvp_execution_design.md` 第 617 行明确禁止）；可以 import 契约类型定义。[Source: mvp_execution_design.md#3.3 Strict Ownership Rules, 617行][Source: execution_graph.md#FORBIDDEN DEPENDENCIES, 154行]
14. **单元测试覆盖**：至少覆盖 AC 2-13 的断言，使用固定 fixture `ToolRequest`/`ToolSpec` 驱动（成功路径 + allowlist miss + scope invalid + remote deny + 缺 source_refs 四类失败路径）。

## Tasks / Subtasks（任务/子任务）

- [x] Task 1：定义 `ToolRouter`/`ToolPolicyEngine`/`NativeToolAdapter` 类骨架（AC 1）
  - [x] 1.1 新建 `superinterviewer/tools/router.py`（`ToolRouter`）
  - [x] 1.2 新建 `superinterviewer/tools/policy_engine.py`（`ToolPolicyEngine`）
  - [x] 1.3 新建 `superinterviewer/tools/native_adapter.py`（`NativeToolAdapter`，包装 1-2 个本地读工具）
- [x] Task 2：实现 `ToolPolicyEngine` 校验链（AC 2, 3, 6, 7, 8, 10）
  - [x] 2.1 allowlist 校验：`tool_name` 未注册 -> `denied`
  - [x] 2.2 scope 校验：`scope.scope_type` 缺失/越界 -> `denied`
  - [x] 2.3 远程默认拒绝：`is_remote=true` 且未显式 `enabled=true` -> `denied`
  - [x] 2.4 `caller` 合法性校验
  - [x] 2.5 `source_refs_required` 校验：无法产出有效 `source_refs` 时不得返回 `ok`
  - [x] 2.6 确保任何校验分支都不读取或依赖 `ToolResult.data` 的具体内容来改变判定
- [x] Task 3：实现 `ToolRouter.execute`/`register`/`list_allowed`（AC 1, 4, 5, 9, 11）
  - [x] 3.1 `register`：写入内存态 `ToolSpec` 注册表（本 Story 不要求持久化到磁盘，内存注册表即可，若需要持久化需在 Dev Notes 说明选型但不得落到 `storage/`）
  - [x] 3.2 `list_allowed`：按 `caller`+`scope` 过滤注册表
  - [x] 3.3 `execute`：先过 `ToolPolicyEngine`，通过后调用 `NativeToolAdapter`，归一化为 `ToolResult`；`denied` 分支直接短路，不调用 adapter
  - [x] 3.4 错误处理：adapter 抛出异常时归一化为 `status="error"`，`error` 字段只含脱敏摘要
- [x] Task 4：禁止字段与写入副作用防御性扫描（AC 4, 12）
  - [x] 4.1 递归键扫描确认 `ToolResult` 不含 `event_type`/`state_change`/`DomainEvent`
  - [x] 4.2 静态检查确认代码路径无任何事件提交/文件写入调用
- [x] Task 5：静态 import 检查（AC 13）
- [x] Task 6：编写单元测试（AC 14）
  - [x] 6.1 成功路径：合法工具、合法 scope、本地可信、非远程 -> `ok` 且 `source_refs` 非空
  - [x] 6.2 allowlist miss -> `denied`
  - [x] 6.3 scope invalid -> `denied`
  - [x] 6.4 remote 未启用 -> `denied`
  - [x] 6.5 `source_refs_required=true` 但无法产出 -> 不返回 `ok`
  - [x] 6.6 `register`/`list_allowed` 行为正确性
- [x] Review Follow-ups（审计修复）
  - [x] P1-1：`ToolRouter.execute` 合成的 `denied`/`error` `ToolResult.error` 从字符串错误码改为 schema 合规 object，并补充 denied/error 回归断言。

## Dev Notes（开发说明）

### 实现边界（Control Boundary: TOOL_LAYER）

- 本 Story 属于 **EPIC 4 Tool & MCP Layer**，Control Boundary 固定为 **TOOL_LAYER（工具层）**。`ToolRouter` 只拥有 TOOL ACCESS（工具访问），**不得生成 `DomainEvent`、不得写 `events.jsonl`、不得刷新 `state.json`**（`epics_v2-1.md` 第 115 行 Control Boundary 原文）。这是本 Story 最核心、绝不能违反的边界。
- Tool Router Layer 的系统模块归属为 `runtime + external system`（`final-architecture-v1.md` 第 35 行），意味着 Tool Router 本身不是纯外部系统，也接受 Runtime 的策略约束，但绝不等同于 Runtime——它不拥有状态写入权，也不拥有流程决策权。
- 本 Story **不实现**任何 Runtime 状态提交逻辑、不实现 `commit_domain_event`、不实现 Agent 直接工具调用路径（Agent 不直接调用工具，只有 Runtime 生成 `ToolRequest` 后才能触达 `ToolRouter`）。

### 契约不变量（必须遵守）

- **FA-INV-05**（`final-architecture-v1.md` 第 255 行）：Tool Router 只拥有 TOOL ACCESS（工具访问）——本 Story 的全部实现都必须服务于这一条不变量。
- **FA-INV-08**（`final-architecture-v1.md` 第 258 行）：任何框架输出必须先降级为 `AgentDraft`、`ToolResult` 或 `ReviewResult`，再经 Runtime 决策——`ToolResult` 是这条降级链的一环，`ToolRouter.execute` 的返回值必须严格符合 0-5 定义的 `ToolResult` schema。
- `contraction.md` 第 3.2 节 ToolPolicy rules（447-457 行）：状态先行、最小权限、读写分离、来源绑定、脱敏日志、外部禁用、不可信上下文——七条规则本 Story 全部必须落地为可执行的运行期校验逻辑，不能只停留在文档声明层面。
- `contraction.md` 第 3.4 节 allowlist/denylist rules（470-480 行）：allowlist miss、scope invalid、remote default deny、explicit enable、deny state write、deny event payload——六条规则同样必须全部落地。
- `execution_graph.md` FORBIDDEN DEPENDENCIES（第 154-155 行）："Agent cannot depend on Runtime implementation" 与 "Tool cannot write state directly"——本 Story 的 `tools/` 代码既不能被 `agents/` 依赖成为绕过 `ContextPackBuilder` 的工具直连入口，也不能自己写状态。

### 可修改/新增的文件位置

- `superinterviewer/tools/router.py`（新增）——`ToolRouter` 实现。
- `superinterviewer/tools/policy_engine.py`（新增）——`ToolPolicyEngine` 实现。
- `superinterviewer/tools/native_adapter.py`（新增）——`NativeToolAdapter`，包装 1-2 个本地只读工具（例如读取简历/岗位片段的最小实现，仅用于驱动集成测试，不追求真实生产级检索能力）。
- `superinterviewer/tools/errors.py`（新增，可选）——工具层专属异常类型（如需要）。
- `superinterviewer/tools/fixtures/*.json`（新增）——测试用 `ToolRequest`/`ToolSpec` fixture。
- 不得新增或修改 `superinterviewer/storage/`、`superinterviewer/runtime/`、`superinterviewer/agents/` 下的实现文件。

### 不得越过的控制边界

- **不得**生成 `DomainEvent`、写 `events.jsonl` 或刷新 `state.json`（`epics_v2-1.md` 第 115 行）——这是 TOOL_LAYER 与 CONTROL_PLANE/MEMORY_LAYER 之间最硬的一条边界，任何"看起来方便"的旁路写入都不允许。
- **不得**实现 Agent 直接调用工具的路径——Agent 不直接调用工具，只有 Runtime 生成的 `ToolRequest` 才能进入 `ToolRouter`（`mvp_execution_design.md` 第 122 行）。
- **不得**实现写入型工具的真正持久化提交逻辑——写入型能力只能在 Runtime 审查通过后经由单独的 store operation 路径调用（本 Story 只需保证 `ToolRouter` 自身不越权提交，不需要实现那条 store operation 路径本身）。
- **不得** `import` `superinterviewer/runtime/` 的实现模块，也不得 `import superinterviewer/storage/session_store.py` 或调用其提交事件的方法。
- **不得**实现 `MCPAdapter`/`MCPRegistry` 的真正发现与执行逻辑——那是 `4-2-mcp-adapter-stub` 职责；本 Story 只需保证 `ToolPolicyEngine` 对声明为 `is_remote=true` 的工具默认拒绝这一策略层面的约束。

### 依赖前置

- 硬依赖：`0-5-tool-request-result-schema`（提供 `ToolRequest`/`ToolResult`/`ToolSpec` 的结构定义与基础 fixture；本 Story 直接复用这些类型，不重新定义字段）。
- 硬依赖：`1-1-state-guard`（Runtime 状态守卫通过后才可生成 `ToolRequest`；本 Story 的 `caller` 合法性校验假设这一前置流程已存在，但不实现 `StateGuard` 本身）。
- 硬依赖：`6-1-skill-loader-and-enforcement`（`ToolPolicy` 约束来自 `SkillContract.tool_policy`；本 Story 的 `ToolPolicyEngine` 在校验 `ToolRequest` 时，若上游已经把 `SkillContract.tool_policy` 传入，应尊重该约束范围，但本 Story 本身不负责加载 `SkillContract`——那是调用方 Runtime 的职责，本 Story 只需保证 `ToolPolicyEngine` 的接口能接受这类策略约束作为输入参数）。
- 本 Story 完成后被依赖：`4-2-mcp-adapter-stub`（MCP 适配器需要复用本 Story 的 `ToolPolicyEngine` 校验链和 `ToolRouter` 路由骨架）。

### fake/stub/real runtime 策略

- 按 `execution_graph.md` MOCK STRATEGY MAP（第 195 行），L5 Tool 层策略为「stub/allowlist（桩/允许列表）：工具默认 deny（拒绝），只允许显式 allowlist；MCP 默认禁用」——本 Story 的 `NativeToolAdapter` 可以是最小化的真实实现（真实读取本地测试 fixture 文件），不需要是完全的 mock，但重点是 allowlist/scope/privacy 校验逻辑必须是真实、可靠的。
- 测试中使用固定 fixture `ToolRequest`/`ToolSpec`（手写字典/数据类），不需要真实 Runtime 生成的 `ToolRequest`。

### 测试方式

- 使用标准库 `unittest`。
- 关键测试断言（详见 Tasks Task 6）：allowlist miss、scope invalid、remote default deny、source_refs 缺失、成功路径、`list_allowed` 过滤正确性。
- 禁止字段递归扫描：断言 `ToolResult` 不含 `event_type`/`state_change`/`DomainEvent`。
- 静态检查：确认 `tools/` 目录代码无任何事件提交、状态写入或跨层越权 import。
- **禁止引入新依赖**：使用标准库 `uuid`、`datetime`、`unittest`。

### Project Structure Notes（项目结构说明）

```text
superinterviewer/
  tools/
    router.py           <- 本 Story 产出：ToolRouter
    policy_engine.py      <- 本 Story 产出：ToolPolicyEngine
    native_adapter.py      <- 本 Story 产出：NativeToolAdapter（本地可信工具包装）
    errors.py              <- 可选：工具层专属异常
    fixtures/                <- 测试用 ToolRequest/ToolSpec fixture
  contracts/
    tool.schema.json         <- 0-5 拥有，本 Story 引用其字段定义
```

依赖方向遵循 `tools -> contracts`（`mvp_execution_design.md` 第 610 行），不得反向；`tools/` 不得 import `storage/session_store.py` 或提交事件（第 617 行）。

### References（来源引用）

- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md#3.3 Tool Architecture, 119-138行（完整模块表：ToolRouter/ToolPolicyEngine/NativeToolAdapter/MCPAdapter/ToolResultAdapter；工具边界四条规则 133-138行）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md#1. Control→Architecture Mapping, 35行 TOOL_LAYER 行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md#5. 最终不变量, 255行 FA-INV-05、258行 FA-INV-08]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#1.3 Tool Interface, 120-140行（ToolRouter 接口签名 125-129行、工具规则表 131-140行）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#3.3 Strict Ownership Rules, 600-621行（依赖方向 604-611行、tools/ 禁止 import 617行）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#3. TOOL CONTRACTS, 426-480行（ToolSpec schema 428-445行、ToolPolicy rules 447-457行、MCPAdapter contract 459-468行、allowlist/denylist rules 470-480行）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md#EPIC 4 完整定义, 102-131行（Control Boundary 115行、Acceptance Criteria 116-122行）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#L5 Tool/MCP Layer 节点表, 68-76行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#MOCK STRATEGY MAP, 195行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#Blocked Nodes, 226-235行（"L5 real tool execution 需要 Runtime 生成 ToolRequest 和 ToolPolicy allowlist"）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#FORBIDDEN DEPENDENCIES, 150-159行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/control-resolution-plan.md#5.4 Reviewer Requirement 表, 121-131行（tool_result 行 131 行）]
- [Source: _bmad-output/implementation-artifacts/stories/0-5-tool-request-result-schema.md（ToolRequest/ToolResult/ToolSpec 结构定义权威来源）]

## Change Log

- 2026-07-07 22:41：依据复审 `PASS` / `Done Eligibility=YES` / `Allowed Status Transition=review -> done` 与代码提交 `711ce52692800736b42a343ba546f9ad50600ff9`，完成 `review -> done` 状态登记；同步 Story、`sprint-status.yaml`、`story-index.md`、台账与 done-registration 报告。
- 2026-07-07 22:03：修复审计 P1-1，将合成 `ToolResult.error` 改为 `{"code": ...}`，补充 allowlist miss 与 adapter error 路径断言，生成 fix report，Story 保持 `review`。
- 2026-07-07 21:15：实现 `ToolRouter`、`ToolPolicyEngine`、`NativeToolAdapter`、工具层结构化错误与单元测试覆盖；`PHASE-ISSUE-009` 的 caller 边界、敏感工具 default-deny + 显式 allowlist、不扩展 `allowed_callers` 理由已在实现和测试中闭合；Story 与 `sprint-status.yaml` 推进到 `review`。

## Dev Agent Record（开发代理记录）

### Agent Model Used

GPT-5 Codex

### Conditional Preflight Triage

- Preflight Verdict：`CONDITIONAL_GO`。
- P0：无。
- P1：无。
- P2：`PHASE-ISSUE-009`。
- Story Issue IDs：`PHASE-ISSUE-009`。
- `PHASE-ISSUE-001`：`PROCESS-GATE-ALL`，只约束后续 done registration 证据标准；本次 dev/review 分类为 `DEFERRED_NON_BLOCKING`。
- `PHASE-ISSUE-022`：已 `RESOLVED`，本次遵循其结论：`source_refs_required` 由 `ToolRequest` / `ToolSpec` 输入决定，不从 `ToolResult` 读取。
- `PHASE-ISSUE-009` 分类：`IN_SCOPE_FOR_DEV`。caller 边界、`privacy_class=sensitive` default-deny + 显式 allowlist、远程默认拒绝与不扩展 `allowed_callers` 的理由均落在本 Story 允许的 `superinterviewer/tools/` 与对应测试范围内；无新增依赖、无 Runtime/Storage/Agent 越权修改。
- 阻塞类分类：`BLOCKED_PRODUCT_DECISION_REQUIRED` 无；`BLOCKED_SCOPE_EXPANSION_REQUIRED` 无；`BLOCKED_DEPENDENCY_APPROVAL_REQUIRED` 无。

### Issue Handling Summary

- `PHASE-ISSUE-009`：已处理为建议 `RESOLVED_PENDING_REVIEW`。实现证据：`ToolPolicyEngine` 只允许已注册、`enabled=true`、caller 属于 `allowed_callers` 且 scope/resource_ids 合法的请求；`ToolRouter` 对 allowlist miss 先短路，不调用 adapter；远程 `is_remote=true` 且 `enabled=false` 返回 `denied`；`NativeToolAdapter` 默认仅包装本地可信读工具；测试覆盖 caller 越权、scope 越界、resource_ids 越界、remote disabled、allowlist miss、source_refs 缺失、递归禁止字段与脱敏错误。
- `PHASE-ISSUE-022`：保持 `RESOLVED`，本 Story 未重新打开。实现中 `source_refs_required` 只来自 `ToolRequest`/`ToolSpec`，未从 `ToolResult` 读取该字段。
- `PHASE-ISSUE-001`：保持 `OPEN`，分类为 `DEFERRED_NON_BLOCKING`；后续 done registration 仍需引用最新 review/re-review 的 `PASS` / `Done Eligibility=YES` / `Allowed Status Transition=review -> done` 证据标准。
- 未处理其他 Story 的台账问题，未直接修改 `phase-issue-ledger.md`。

### Preflight Closure Task

- 已将 `PHASE-ISSUE-009` 的绑定约束并入 Task 2 / Task 3 / Task 4 / Task 5：`caller=runtime` 运行期校验、敏感工具 default-deny + 显式 allowlist、远程默认拒绝、`ToolResult` 禁止字段递归扫描、无 Runtime/Storage import 与无状态写入调用。
- 不扩展 `allowed_callers` 的理由：MVP 范围内只有 Runtime 生成 `ToolRequest`，0-5 `ToolSpec.allowed_callers` 契约已限定为 `runtime`，Skill 不执行工具，本 Story 只做工具访问与策略校验，不新增 Skill 内部工具调用入口。
- 产品场景层面的 sensitive 工具白名单覆盖范围仍建议在 review 前由产品确认；当前实现采用 default-deny + 显式注册策略，不把未确认场景放行。

### Review Follow-ups

- P1-1：已修复。`superinterviewer/tools/router.py` 的 `_base_result` 现在返回 `error: {"code": <error_code>}`，使合成 `denied`/`error` `ToolResult` 符合 0-5 schema 的 `object|null` 约束；`tests/test_tool_router_and_policy_engine.py` 新增 `error_code` 断言并覆盖 allowlist miss 与 adapter error 路径。
- P0：无。
- P2：本次仅登记和分类，不主动修复。P2-1 归 `fix-during-status-registration`；P2-2 至 P2-7 保持审计报告分类 `defer`。

### Debug Log References

- `python -B -m unittest tests.test_tool_router_and_policy_engine -q`：红灯，2 个失败均为预期原因：旧实现返回字符串 `error`，不符合对象形态。
- `python -B -m unittest tests.test_tool_router_and_policy_engine -q`：修复后 11/11 通过。
- `python -B -m unittest tests.test_tool_router_and_policy_engine tests.test_tool_contract -q`：18/18 通过。
- `python -B -m superinterviewer.contracts.validate`：`ok: true`。
- `python -B -m compileall superinterviewer tests -q`：通过。
- `python -B -m unittest discover -s tests -p "test_*.py" -q`：247/247 通过。
- 静态边界扫描：`superinterviewer/tools/*.py` 无 Runtime/Storage import、事件提交、`events.jsonl` 或 `state.json` 命中。
- `python -B -m unittest tests.test_tool_router_and_policy_engine -q`：红灯，失败原因为 `ModuleNotFoundError: No module named 'superinterviewer.tools'`。
- `python -B -m unittest tests.test_tool_router_and_policy_engine -q`：红灯后修正测试 helper 空 `source_refs` 回退问题；最终 11/11 通过。
- `python -B -m unittest tests.test_tool_router_and_policy_engine tests.test_tool_contract -q`：18/18 通过。
- `python -B -m superinterviewer.contracts.validate`：`ok: true`，全部契约 fixture 符合预期 accepted/rejected。
- `python -B -m compileall superinterviewer tests -q`：通过。
- `python -B -m unittest discover -s tests -p "test_*.py" -q`：247/247 通过。
- LSP diagnostics：`superinterviewer/tools/errors.py`、`native_adapter.py`、`policy_engine.py`、`router.py`、`tests/test_tool_router_and_policy_engine.py` 均为 `No diagnostics found`。
- `Select-String -Path superinterviewer\tools\*.py,tests\test_tool_router_and_policy_engine.py -Pattern "\bAny\b|type: ignore|pyright: ignore|except Exception|except BaseException|import asyncio|pandas|cast\(" -CaseSensitive`：无命中。
- `Select-String -Path superinterviewer\tools\*.py -Pattern "superinterviewer\.runtime|superinterviewer\.storage|append_event|rebuild_state|events\.jsonl|state\.json" -CaseSensitive`：无命中。
- pure LOC：`errors.py` 13、`native_adapter.py` 53、`policy_engine.py` 82、`router.py` 79、`tests/test_tool_router_and_policy_engine.py` 130，均低于 250 上限。
- `git diff --check`：退出 0；仅提示既有 `_bmad-output` 文件 LF/CRLF 工作树警告。

### Completion Notes List

- 已新增 `ToolRouter.register` / `execute` / `list_allowed`，使用内存态 `ToolSpec` 注册表，不持久化到磁盘。
- 已新增 `ToolPolicyEngine`，复用 0-5 `tool_validate` 契约函数，校验 allowlist、caller、scope/resource_ids、operation、privacy、remote/enabled 与 `source_refs_required` 输入语义。
- 已新增 `NativeToolAdapter`，默认包装 `read_resume_fragment` 与 `read_job_fragment` 两个本地可信读工具；测试中也可注入窄 handler 驱动失败路径。
- `ToolRouter.execute` 在 allowlist miss / policy denied 时短路，不调用底层 adapter；adapter 异常归一化为 `status="error"` 且 `error={"code": "native_tool_error"}`，不泄漏异常原文。
- `ToolResult` 返回前执行递归禁止字段扫描；发现 `event_type` / `state_change` / `DomainEvent` 时返回安全 `error` 结果。
- `status="ok"` 且要求 `source_refs` 的结果必须带非空 `source_refs`；否则降级为 `denied`。
- 本 Story 未新增依赖，未修改 `runtime/`、`storage/`、`agents/` 实现文件，未写 `events.jsonl` / `state.json`，未直接修改台账。
- Story 状态已推进到 `review`；`sprint-status.yaml` 中 `4-1-tool-router-and-policy-engine` 同步推进到 `review`。
- 本次审计修复只处理 P1-1；P2 均按审计报告分类保留为后续 `status-registration-only` 或后续阶段事项。
- 2026-07-07 22:41 状态登记：代码提交 `711ce52692800736b42a343ba546f9ad50600ff9` 后，依据复审 PASS 完成 `review -> done`；P2-1 已在 `story-index.md` 同步修复，P2-2 至 P2-7 保持 `defer`；`PHASE-ISSUE-009` 按台账枚举登记为 `RESOLVED`，`PHASE-ISSUE-001` 保持 `OPEN`。

### File List

- `_bmad-output/implementation-artifacts/stories/4-1-tool-router-and-policy-engine.md`
- `_bmad-output/implementation-artifacts/sprint-status.yaml`
- `superinterviewer/tools/errors.py`
- `superinterviewer/tools/native_adapter.py`
- `superinterviewer/tools/policy_engine.py`
- `superinterviewer/tools/router.py`
- `tests/test_tool_router_and_policy_engine.py`
- `_bmad-output/implementation-artifacts/audits/fixes/4-1-tool-router-and-policy-engine-fix-20260707-2203.md`

### Suggested Ledger Status Changes

- `PHASE-ISSUE-009`：建议 `OPEN -> RESOLVED_PENDING_REVIEW`。证据为本 Story 实现、`tests/test_tool_router_and_policy_engine.py`、聚焦/相邻/全量测试与静态边界扫描。review 阶段仍需确认产品是否接受当前 sensitive 工具白名单的 default-deny + 显式注册策略覆盖第一版场景。
- `PHASE-ISSUE-001`：建议保持 `OPEN`，作为 `PROCESS-GATE-ALL` 留给后续 done registration 逐次引用。
- `PHASE-ISSUE-022`：建议保持 `RESOLVED`，本 Story 已遵循其输入边界结论。
