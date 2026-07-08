---
baseline_commit: 711ce52692800736b42a343ba546f9ad50600ff9
---

# Story 4-2: MCPAdapter stub 与远程 MCP 默认禁用校验

Status: done

## Story

作为 Tool & MCP Layer（工具与 MCP 层，EPIC 4）的开发者，
我想要实现一个 `MCPAdapter` stub（桩实现）和 `MCPRegistry`，让 SuperInterviewer Runtime 能通过 `ToolRouter` 充当受控的 MCP host/client（宿主/客户端），登记 MCP server（MCP 服务端）暴露的 tools/resources/prompts（工具/资源/提示模板）并固化其名称、schema 和版本，
以便系统在**远程 MCP server 默认禁用**的前提下，先用本地可信 MCP server（或纯 stub/fake MCP server）跑通"发现能力 -> 经 `ToolPolicyEngine` 校验 -> 执行 -> 归一化为 `ToolResult`"的完整链路，验证 MCP 集成策略的数据边界和状态边界，而不需要真正连接任何远程网络服务或暴露隐私风险。

本 Story 复用 `4-1-tool-router-and-policy-engine` 已经交付的 `ToolRouter`/`ToolPolicyEngine` 校验链，不重新实现 allowlist/scope/privacy 校验逻辑；本 Story 只新增 MCP 特有的能力发现（discovery）、MCP 结果归一化，以及"远程 MCP 默认禁用"这条策略在 MCP 场景下的具体落地验证。

## Acceptance Criteria（验收标准）

1. **MCPRegistry 登记能力**：实现 `MCPRegistry`，能登记一个（stub/fake）MCP server 暴露的 tools/resources/prompts 列表，并固化每项能力的 `name`、`schema`（输入/输出结构）、`version`；重复登记同名同版本能力时行为确定（幂等或显式拒绝，Dev Agent 需在 Dev Notes 中选择并说明）。[Source: final-architecture-v1.md#3.5 MCP Integration Strategy, 171行 "Capability discovery"][Source: contraction.md#3.3 MCPAdapter contract, 465行 "Discovery"]
2. **本地可信 MCP server 默认允许，远程默认禁用**：`MCPRegistry`/`MCPAdapter` 对声明为本地（`is_remote=false`）的 MCP server 允许正常登记和发现；对声明为远程（`is_remote=true`）的 MCP server，若未显式加入 allowlist 且 `enabled=true`，其能力发现（discovery）本身就必须被拒绝——即"不可发现"，而不只是"发现后执行时才拒绝"。[Source: final-architecture-v1.md#3.5 MCP Integration Strategy, 170行 "MCP Server：默认只允许本地可信 server；远程 server 默认禁用"][Source: contraction.md#3.4 allowlist/denylist rules, 476行 "remote default deny：远程 MCP server 默认不可发现、不可执行"]
3. **MCP tool call 必须经 ToolPolicyEngine**：所有通过 `MCPAdapter` 发起的 MCP tool call（工具调用）都必须先经过 `4-1` 交付的 `ToolPolicyEngine` 校验链（allowlist/scope/privacy/source_refs），不得为 MCP 场景开辟独立的、绕过 `ToolPolicyEngine` 的执行路径。[Source: final-architecture-v1.md#3.5 MCP Integration Strategy, 172行 "Tool execution：所有 MCP tool call 都必须经 ToolPolicyEngine"][Source: contraction.md#3.3 MCPAdapter contract, 466行 "Execution"]
4. **数据边界默认禁止**：任何形式的远程 MCP 调用、外部分享、远程仓库写入，默认必须被拒绝；启用这类能力必须要求显式确认标记（例如 `ToolSpec.enabled=true` 且调用方在请求中携带明确的启用意图字段），本 Story 的测试必须验证"未显式确认"场景下这些操作全部被拒绝。[Source: final-architecture-v1.md#3.5 MCP Integration Strategy, 173行 "Data boundary：远程 MCP、外部分享、远程仓库写入默认禁止；启用必须显式确认"][Source: contraction.md#3.3 MCPAdapter contract, 467行]
5. **状态边界：MCP 结果只形成 ToolResult**：`MCPAdapter` 的任何返回结果都必须归一化为符合 0-5 定义的 `ToolResult` 结构，绝不能直接生成 `DomainEvent`、绝不能包含 `event_type`/`state_change` 字段。[Source: final-architecture-v1.md#3.5 MCP Integration Strategy, 174行 "State boundary：MCP 结果只形成 ToolResult，不得直接生成 DomainEvent"][Source: contraction.md#3.3 MCPAdapter contract, 468行]
6. **MCP Host/Client 角色限定**：`MCPAdapter` 只能作为 SuperInterviewer Runtime 通过 `ToolRouter` 充当的**受控** host/client，不得让 MCP 层反向获得控制 Runtime 流程或状态的能力；`MCPAdapter` 不得暴露任何可以让外部 MCP server 主动推送"下一步动作"或"状态变更"的接口。[Source: final-architecture-v1.md#3.5 MCP Integration Strategy, 169行 "MCP Host：SuperInterviewer Runtime 通过 Tool Router 充当受控 host/client"]
7. **本 Story 只交付 stub/fake MCP server**：本 Story 不要求连接任何真实的远程或第三方 MCP server；测试和验收全部基于本地 stub/fake MCP server（进程内模拟实现，或读取本地 fixture 模拟能力发现响应），不引入真实网络依赖。[Source: execution_graph.md#MOCK STRATEGY MAP, 195行 "L5 Tool：stub/allowlist；MCP 默认禁用"][Source: epics_v2-1.md#EPIC 4 Dependencies, 114行 "独立测试时可用 fake native tool 和 fake MCP server"]
8. **禁止字段检查**：`MCPAdapter` 产出的 `ToolResult` 递归扫描不得出现 `event_type`、`state_change`、`DomainEvent`。[Source: contraction.md#1.6 ToolRequest/ToolResult schema, 205行]
9. **不生成 DomainEvent、不写 events.jsonl/state.json**：本 Story 全部代码路径绝不调用任何事件提交接口，绝不直接或间接写入 `events.jsonl`/`state.json`（与 4-1 同一 TOOL_LAYER 边界约束）。[Source: epics_v2-1.md#EPIC 4 Control Boundary, 115行][Source: execution_graph.md#FORBIDDEN DEPENDENCIES, 155行]
10. **复用而非重复实现校验逻辑**：`MCPAdapter` 不得重新实现 allowlist/scope/privacy/source_refs 校验逻辑的副本；必须直接调用/复用 `4-1` 交付的 `ToolPolicyEngine` 实例或等价接口，避免出现两套不一致的策略判定代码。[Source: mvp_execution_design.md#3.3 Strict Ownership Rules, 608行 "runtime -> tools" 依赖方向；contraction.md#3.3 MCPAdapter contract 全篇均建立在 ToolPolicyEngine 已存在的假设上]
11. **无 storage(实现)/runtime(实现) import**：`superinterviewer/tools/` 下本 Story 新增代码不得 `import` `superinterviewer/storage/`、`superinterviewer/runtime/` 的实现模块。[Source: mvp_execution_design.md#3.3 Strict Ownership Rules, 617行]
12. **单元测试覆盖**：至少覆盖 AC 1-11 的断言，使用 stub/fake MCP server fixture 驱动（本地可信允许场景 + 远程未启用拒绝发现场景 + 远程已显式启用允许场景 + MCP 结果归一化为合法 `ToolResult` 场景）。

## Tasks / Subtasks（任务/子任务）

- [x] Task 1：实现 `MCPRegistry`（AC 1, 2）
  - [x] 1.1 新建 `superinterviewer/tools/mcp_registry.py`
  - [x] 1.2 实现能力登记：`register_capability(server_spec, capability)`，固化 `name`/`schema`/`version`
  - [x] 1.3 实现发现前置校验：`is_remote=true` 且未 `enabled=true` -> 登记/发现请求本身被拒绝（不进入注册表，或注册但标记为不可发现，Dev Agent 二选一并说明）
- [x] Task 2：实现 `MCPAdapter` stub（AC 3, 5, 6, 7, 10）
  - [x] 2.1 新建 `superinterviewer/tools/mcp_adapter.py`
  - [x] 2.2 实现 `discover(server_id) -> list[ToolSpec]`（从 `MCPRegistry` 读取已登记且可发现的能力，转换为 `ToolSpec` 列表供 `ToolRouter.list_allowed` 消费）
  - [x] 2.3 实现 `execute_via_mcp(request: ToolRequest) -> ToolResult`：先调用 4-1 的 `ToolPolicyEngine` 校验（复用，不重写），通过后调用 stub/fake MCP server 模拟执行，再归一化为 `ToolResult`
  - [x] 2.4 构造 1-2 个 stub/fake MCP server（进程内模拟，或本地 fixture 驱动），一个标记 `is_remote=false`（本地可信），一个标记 `is_remote=true`（默认禁用，用于测试拒绝路径与显式启用路径）
- [x] Task 3：数据边界与显式确认校验（AC 4）
  - [x] 3.1 实现"启用意图"字段的显式确认校验（未携带明确启用标记时拒绝远程/外部分享/远程仓库写入类操作）
- [x] Task 4：禁止字段与写入副作用防御性扫描（AC 8, 9）
  - [x] 4.1 递归键扫描确认 `ToolResult` 不含 `event_type`/`state_change`/`DomainEvent`
  - [x] 4.2 静态检查确认代码路径无任何事件提交/文件写入调用
- [x] Task 5：静态 import 检查（AC 11）
- [x] Task 6：编写单元测试（AC 12）
  - [x] 6.1 本地可信 MCP server：登记 -> 发现 -> 执行 -> 归一化为合法 `ToolResult`（`ok`）
  - [x] 6.2 远程 MCP server 未显式启用：发现请求被拒绝（不出现在 `discover()` 结果中，或标记为不可用）
  - [x] 6.3 远程 MCP server 显式加入 allowlist 且 `enabled=true`：发现和执行均可通过（走与本地相同的 `ToolPolicyEngine` 校验链）
  - [x] 6.4 `execute_via_mcp` 复用 `ToolPolicyEngine`：断言未重复实现校验逻辑（可通过代码结构审查或 mock 断言调用了共享的策略引擎实例）

## Dev Notes（开发说明）

### 实现边界（Control Boundary: TOOL_LAYER）

- 本 Story 与 `4-1` 同属 **EPIC 4 Tool & MCP Layer**，Control Boundary 同样固定为 **TOOL_LAYER（工具层）**。`MCPAdapter` 只是 `ToolRouter` 之下的一个特殊适配器，**不是 Runtime、不是 EventStore、不是 Memory owner**（`execution_graph.md` 第 70 行原文："MCP 只作为工具和上下文源适配协议，不是 Runtime，不是 EventStore，也不是 Memory owner"）。
- `MCPAdapter` **绝不得生成 `DomainEvent`、写 `events.jsonl` 或刷新 `state.json`**——与 4-1 完全相同的边界约束，MCP 只是工具访问的一种协议形态，不改变 TOOL_LAYER 的根本控制边界。
- 本 Story的核心设计原则：MCP 是"工具和上下文源适配协议"，不是独立的第二套控制系统；因此本 Story 必须最大化复用 4-1 已经建立的策略校验基础设施，而不是为 MCP 单独发明一套平行的权限体系。

### 契约不变量（必须遵守）

- **FA-INV-05**（`final-architecture-v1.md` 第 255 行）：Tool Router 只拥有 TOOL ACCESS（工具访问）——`MCPAdapter` 作为 Tool Router 下的适配器，同样只拥有工具访问权，不拥有状态或流程权。
- **FA-INV-08**（`final-architecture-v1.md` 第 258 行）：任何框架输出必须先降级为 `AgentDraft`、`ToolResult` 或 `ReviewResult`，再经 Runtime 决策——MCP 结果同样必须先降级为 `ToolResult`。
- MCP Integration Strategy 六项决策表（`final-architecture-v1.md` 第 161-174 行）：Host/Server/Capability discovery/Tool execution/Data boundary/State boundary——本 Story 的验收标准逐一对应这六项决策，必须全部落地为可执行的运行期校验或结构实现，不能只停留在文档层面。
- `contraction.md` 第 3.3 节 MCPAdapter contract（459-468 行）：与上述六项决策表内容一致，本 Story 的实现必须与该契约表逐字段核对。

### 可修改/新增的文件位置

- `superinterviewer/tools/mcp_registry.py`（新增）——`MCPRegistry` 实现。
- `superinterviewer/tools/mcp_adapter.py`（新增）——`MCPAdapter` stub 实现。
- `superinterviewer/tools/fixtures/mcp/*.json`（新增）——stub/fake MCP server 能力发现响应 fixture。
- 复用 `superinterviewer/tools/policy_engine.py`（4-1 已交付的 `ToolPolicyEngine`），不复制或重写其校验逻辑。
- 不得新增或修改 `superinterviewer/storage/`、`superinterviewer/runtime/`、`superinterviewer/agents/` 下的实现文件。

### 不得越过的控制边界

- **不得**生成 `DomainEvent`、写 `events.jsonl` 或刷新 `state.json`（与 4-1 相同边界）。
- **不得**为 MCP 场景重新实现一套独立于 `ToolPolicyEngine` 的策略校验逻辑——所有 MCP tool call 必须经过同一个 `ToolPolicyEngine`。
- **不得**默认允许任何远程 MCP server 被发现或执行——远程默认禁用是本 Story 的核心验收点，任何"为了方便测试"而临时放宽默认拒绝行为的实现都是缺陷。
- **不得**连接任何真实的第三方/远程 MCP 服务；本 Story 全部基于本地 stub/fake 实现。
- **不得** `import` `superinterviewer/storage/`、`superinterviewer/runtime/` 的实现模块。

### 依赖前置

- 硬依赖：`4-1-tool-router-and-policy-engine`（必须先完成，提供 `ToolRouter`、`ToolPolicyEngine`、`ToolSpec` 注册机制；本 Story 的 `MCPAdapter` 直接复用其校验链，不重新实现）。
- 间接依赖：`0-5-tool-request-result-schema`（`ToolRequest`/`ToolResult`/`ToolSpec` 结构定义，通过 4-1 间接复用）。
- 本 Story 完成后：`4-1` + `4-2` 共同构成 EPIC 4 的完整交付；EPIC 4 完成后 Runtime（EPIC 1）才能在需要工具访问时安全地生成 `ToolRequest`（虽然本 Story 本身不实现 Runtime 侧逻辑）。

### fake/stub/real runtime 策略

- 按 `execution_graph.md` MOCK STRATEGY MAP（第 195 行）与 `epics_v2-1.md` 第 114 行（"独立测试时可用 fake native tool 和 fake MCP server"），本 Story **全程使用 stub/fake MCP server**，不连接任何真实远程服务。
- stub MCP server 可以是纯 Python 内存态对象（预置好的能力列表 + 预置好的执行响应），不需要真实实现 MCP 协议的网络层。
- 测试重点是策略校验逻辑（远程默认禁用、显式启用后允许、结果归一化），不是 MCP 协议本身的正确性。

### 测试方式

- 使用标准库 `unittest`。
- 关键测试断言（详见 Tasks Task 6）：本地可信允许、远程默认禁止发现、远程显式启用后允许、`ToolPolicyEngine` 复用验证。
- 禁止字段递归扫描：断言 `MCPAdapter` 产出的 `ToolResult` 不含 `event_type`/`state_change`/`DomainEvent`。
- **禁止引入新依赖**：使用标准库 `uuid`、`datetime`、`unittest`；不引入真实 MCP SDK 或网络库（若项目后续需要真实 MCP 协议实现，属于超出本 Story 范围的未来工作）。

### Project Structure Notes（项目结构说明）

```text
superinterviewer/
  tools/
    router.py            <- 4-1 产出，本 Story 复用
    policy_engine.py       <- 4-1 产出，本 Story 复用（不重写）
    native_adapter.py       <- 4-1 产出
    mcp_registry.py           <- 本 Story 产出：MCPRegistry
    mcp_adapter.py              <- 本 Story 产出：MCPAdapter stub
    fixtures/
      mcp/                        <- 本 Story 产出：stub/fake MCP server fixture
```

依赖方向遵循 `tools -> contracts`，不得反向；本 Story 内部依赖方向为 `mcp_adapter.py -> policy_engine.py`（复用），不得反向或平行重复实现。

### References（来源引用）

- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md#3.5 MCP Integration Strategy, 161-174行（Host/Server/Capability discovery/Tool execution/Data boundary/State boundary 决策表）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md#5. 最终不变量, 255行 FA-INV-05、258行 FA-INV-08]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#3.3 MCPAdapter contract, 459-468行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md#3.4 allowlist/denylist rules, 470-480行（remote default deny 476行、explicit enable 477行）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md#EPIC 4 完整定义, 102-131行（Dependencies 114行 "可用 fake MCP server"；Control Boundary 115行；Acceptance Criteria 121行 "远程 MCP server 默认不可用"）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#L5 Tool/MCP Layer 节点表, 68-76行（L5.T3 MCPAdapter："将 MCP 调用结果归一化为 ToolResult"）]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#MOCK STRATEGY MAP, 195行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#Node-Level Dependency, 113行 "L5.T2 ToolPolicyEngine -> L5.T3 MCPAdapter：MCP 调用必须先通过工具策略"]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md#FORBIDDEN DEPENDENCIES, 150-159行]
- [Source: _bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md#3.3 Strict Ownership Rules, 617行]
- [Source: _bmad-output/implementation-artifacts/stories/4-1-tool-router-and-policy-engine.md（ToolPolicyEngine/ToolRouter 权威实现来源，本 Story 复用而非重写）]

## Dev Agent Record（开发代理记录）

### Agent Model Used

GPT-5 Codex

### Conditional Preflight Triage

- Preflight Verdict：`GO`。
- P0：无。
- P1：无。
- P2：`PHASE-ISSUE-001`（PROCESS-GATE-ALL，OPEN）。
- Story Issue IDs：`PHASE-ISSUE-001`。
- `PHASE-ISSUE-001` 分类：`DEFERRED_NON_BLOCKING`。该 Issue 只约束后续 `done registration` 的证据标准，不阻塞当前 dev/review；目标阶段为本 Story 后续 `done registration`。
- 阻塞类分类：`BLOCKED_PRODUCT_DECISION_REQUIRED` 无；`BLOCKED_SCOPE_EXPANSION_REQUIRED` 无；`BLOCKED_DEPENDENCY_APPROVAL_REQUIRED` 无。

### Issue Handling Summary

- `PHASE-ISSUE-001`：本次开发阶段不直接修改台账；建议保持 `OPEN`，开发处理状态记为 `DEFERRED`，后续 `done registration` 必须引用最新 review/re-review 的 `PASS` / `Done Eligibility=YES` / `Allowed Status Transition=review -> done` 证据标准。
- 本 Story 无 `IN_SCOPE_FOR_DEV` 台账 Issue；未处理其他 Story 的台账问题。

### Implementation Decisions

- `MCPRegistry` 对同一 `server_id + name + version` 的完全相同能力采用幂等登记；若同键内容不同或同名 tool 被其他 server/version 抢占，则显式拒绝为 `MCPCapabilityConflict`。
- 远程 MCP server 若 `is_remote=true` 且 `enabled=false`，登记阶段直接拒绝为 `MCPDiscoveryDenied`，不进入注册表，因此不可发现。
- `MCPAdapter.execute_via_mcp` 先调用共享 `ToolPolicyEngine.evaluate(request, spec)`，通过后才检查 MCP 显式启用意图并调用 stub server；未复制 allowlist/scope/privacy/source_refs 校验逻辑。
- 显式启用意图字段为 `request.arguments.explicit_mcp_enable == true`；远程 MCP、`external_share`、`remote_repository_write` 均未携带该字段时返回 `denied`。

### Debug Log References

- `python -B -m unittest tests.test_mcp_adapter_stub -q`：红灯，预期失败为 `ModuleNotFoundError: No module named 'superinterviewer.tools.mcp_adapter'`。
- `python -B -m unittest tests.test_mcp_adapter_stub -q`：10/10 通过。
- `python -B -m unittest tests.test_mcp_adapter_stub tests.test_tool_router_and_policy_engine tests.test_tool_contract -q`：28/28 通过。
- `python -B -m superinterviewer.contracts.validate`：`ok: true`。
- `python -B -m compileall superinterviewer tests -q`：通过。
- `Select-String -Path superinterviewer\tools\mcp_registry.py,superinterviewer\tools\mcp_adapter.py,tests\test_mcp_adapter_stub.py -Pattern "\bAny\b|type: ignore|pyright: ignore|except Exception|except BaseException|import asyncio|pandas|cast\(" -CaseSensitive`：无命中。
- `Select-String -Path superinterviewer\tools\mcp_registry.py,superinterviewer\tools\mcp_adapter.py -Pattern "superinterviewer\.runtime|superinterviewer\.storage|append_event|rebuild_state|events\.jsonl|state\.json" -CaseSensitive`：无命中。
- pure LOC：`mcp_registry.py` 64、`mcp_adapter.py` 129、`tests/test_mcp_adapter_stub.py` 220；测试文件处于 200-250 warning band，未超过 250 上限，下一次继续增长前建议拆分测试 helper。
- LSP diagnostics：`mcp_registry.py`、`mcp_adapter.py`、`tests/test_mcp_adapter_stub.py` 均为 `No diagnostics found`。
- `python -B -m unittest discover -s tests -p "test_*.py" -q`：257/257 通过。

### Completion Notes List

- 已新增 `MCPRegistry` / `MCPServerSpec` / `MCPCapability`，支持 tool/resource/prompt 能力登记并固化 `name`、`input_schema`/`output_schema`、`version`。
- 已实现远程 server 默认不可发现：`is_remote=true` 且 `enabled=false` 在登记阶段直接拒绝，不进入注册表。
- 已新增 `MCPAdapter` 与 `StubMCPServer`，`discover(server_id)` 将已登记 tool 能力转换为 0-5 `ToolSpec`，`execute_via_mcp` 复用 4-1 `ToolPolicyEngine` 后再执行 stub handler。
- 已实现远程 MCP、外部分享、远程仓库写入的显式启用意图校验；未携带 `explicit_mcp_enable=true` 时返回 `ToolResult.status="denied"`。
- 已对 MCP 结果执行递归禁止字段扫描与 0-5 `ToolResult` 校验；发现 `event_type` / `state_change` / `DomainEvent` 时返回安全 `error`，不泄漏禁止字段。
- 已新增本地 fixture `superinterviewer/tools/fixtures/mcp/local_capabilities.json`，覆盖 tool/resource/prompt 能力发现输入。
- 未新增依赖，未修改 `runtime/`、`storage/`、`agents/` 实现文件，未写 `events.jsonl` / `state.json`，未直接修改台账。
- Story 状态已推进到 `review`；`sprint-status.yaml` 中 `4-2-mcp-adapter-stub` 同步推进到 `review`。
- 2026-07-07 23:36 状态登记：采用复审报告 `4-2-mcp-adapter-stub-review-20260707-2327.md` 的 `Verdict: PASS` / `Done Eligibility: YES` / `Allowed Status Transition: review -> done`，代码提交 `01582f7`，Story 与 sprint 状态登记为 `done`。

### File List

- `_bmad-output/implementation-artifacts/stories/4-2-mcp-adapter-stub.md`
- `_bmad-output/implementation-artifacts/sprint-status.yaml`
- `superinterviewer/tools/mcp_registry.py`
- `superinterviewer/tools/mcp_adapter.py`
- `superinterviewer/tools/fixtures/mcp/local_capabilities.json`
- `tests/test_mcp_adapter_stub.py`

### Suggested Ledger Status Changes

- `PHASE-ISSUE-001`：建议保持 `OPEN`；本次 dev/review 处理状态为 `DEFERRED`，目标阶段为后续 `done registration`，届时必须引用最新 review/re-review 的 `PASS` / `Done Eligibility=YES` / `Allowed Status Transition=review -> done` 证据标准。
