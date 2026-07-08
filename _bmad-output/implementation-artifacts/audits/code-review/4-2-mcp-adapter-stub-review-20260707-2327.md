# Story 4-2 Code Review（严格审计报告）

- 目标 Story：`4-2-mcp-adapter-stub`（MCPAdapter stub 与远程 MCP 默认禁用校验）
- 审计类型：单 Story code-review（只读审计，除本报告外不修改任何文件）
- 审计时间：2026-07-07 23:27（Asia/Shanghai）
- 审计基线分支：`codex-1-5-real-eventstore-regression`
- 审计基线 commit：`711ce52`（= Story `baseline_commit` `711ce52692800736b42a343ba546f9ad50600ff9`，= 前置 4-1 done 提交，= 当前 HEAD）
- 审计 Agent Model：Claude Code（bmad-code-review workflow）

---

## Verdict：PASS

## Done Eligibility：YES

## Done Blockers：无

---

## P0：必须阻塞 done 的问题

无。

## P1：必须修复后才能 done 的问题

无。

## P2：可后续处理但需记录的问题

| P2 ID | 问题 | 证据 |
| --- | --- | --- |
| P2-1 | `MCPCapabilityConflict`（显式拒绝）分支已实现但无测试。AC 1 要求"重复登记同名同版本能力时行为确定（幂等或显式拒绝）"，Dev Agent 在 Implementation Decisions 选择"幂等 + 冲突显式拒绝"双策略，幂等路径有测试，冲突路径（同键不同内容、同名 tool 跨 server/version 抢占）无任何测试断言。 | 实现 `superinterviewer/tools/mcp_registry.py:68,70-72`；幂等测试 `tests/test_mcp_adapter_stub.py:176-182`；冲突路径无对应测试 |
| P2-2 | 远程已启用 server 的"发现（discovery）"未显式断言。Task 6.3 要求"远程 MCP server 显式加入 allowlist 且 `enabled=true`：发现和执行均可通过"，现有测试只断言执行（拒绝/放行），未调用 `adapter.discover("remote-enabled")` 断言远程已启用能力可被发现。 | 测试 `tests/test_mcp_adapter_stub.py:214-243`（仅 `execute_via_mcp`，无 `discover`）；发现逻辑 `superinterviewer/tools/mcp_adapter.py:66-67` |
| P2-3 | denied/error 路径产出的 `ToolResult` 未显式断言结构合法。AC 5 要求"任何返回结果都必须归一化为符合 0-5 定义的 `ToolResult`"，本地成功路径有 `validate_tool_result` 断言，denied/error 路径仅断言 `status`/`error.code`，未断言整体结构合法。 | `_base_result` 构造 `superinterviewer/tools/mcp_adapter.py:137-150`；denied 测试 `tests/test_mcp_adapter_stub.py:226-227,257-258,272-273`（无 `validate_tool_result` 断言） |
| P2-4 | `discover()` 的 resource/prompt 排除（`kind=="tool"` 过滤）未在混合注册表下测试。注册测试注册了 tool/resource/prompt 三类但未调用 `discover`；执行测试只注册单个 tool 后调用 `discover`。 | 过滤逻辑 `superinterviewer/tools/mcp_adapter.py:67`；注册测试 `tests/test_mcp_adapter_stub.py:166-182`（无 `discover`）；发现测试 `tests/test_mcp_adapter_stub.py:203`（仅单 tool） |
| P2-5 | `story-index.md` 状态快照滞后：4-2 仍显示 `ready-for-dev`，总览显示 `Status = review | 0`，与 Story 正文（`review`）和 `sprint-status.yaml`（`review`）不一致。 | `_bmad-output/implementation-artifacts/stories/story-index.md:14,58`；Story 正文 `_bmad-output/implementation-artifacts/stories/4-2-mcp-adapter-stub.md:7`；`sprint-status.yaml:68` |

## P2 Disposition

| P2 ID | 分类 | 结论 |
| --- | --- | --- |
| P2-1 | `fix-before-wave-closeout` | 冲突路径是 Dev Agent 显式记录的设计决策且已实现，仅缺测试；属证据非穷尽（与 `PHASE-ISSUE-021` 同类先例：实现正确、证据不全 → Wave 收尾前补测试）。4-2 是 EPIC 4 末位 Story，无下游 Story 依赖 `MCPCapabilityConflict` 行为，不影响下一个 Story 开工预检/接口契约，故不升 `fix-before-next-story`。 |
| P2-2 | `fix-before-wave-closeout` | Task 6.3"发现"半句未断言；发现代码路径与本地共享（`discover` 按 `kind=="tool"` 过滤已注册能力），本地测试已覆盖同路径，远程已启用发现是同一代码路径的延伸。属证据非穷尽，Wave 收尾前补一句 `discover` 断言即可。不影响下游 Story。 |
| P2-3 | `defer` | denied/error 结果由 `_base_result` 按全部 `TOOL_RESULT_FIELDS` 构造（`mcp_adapter.py:137-150`），结构合法由构造保证；属非阻塞清洁度/鲁棒性补强，不影响后续 Story 开工或集成。 |
| P2-4 | `defer` | `discover` 的 `kind=="tool"` 过滤逻辑明确（`mcp_adapter.py:67`），属非阻塞清洁度补强，不影响后续 Story 开工或集成。 |
| P2-5 | `fix-during-status-registration` | `story-index.md` 仅表现为当前 Story 状态快照滞后；Story 正文状态（`review`）与 `sprint-status.yaml`（`review`）已一致。按 P2 硬性规则，此类必须分类为 `fix-during-status-registration`，不得分类为 `fix-before-next-story`。由状态登记代理在 `review -> done` 登记时同步推进 4-2 索引状态并刷新总览计数。 |

无未分类 P2。无 `BLOCKED_P2_TRIAGE_OR_FIX_REQUIRED`。

---

## AC Trace Matrix

| AC | 代码证据 | 测试证据 | 结论 |
| --- | --- | --- | --- |
| AC 1（MCPRegistry 登记 tools/resources/prompts，固化 name/schema/version，重复登记行为确定） | `superinterviewer/tools/mcp_registry.py:15-27`（`MCPCapability` 固化 `name`/`input_schema`/`output_schema`/`version`）；`mcp_registry.py:53-77`（`register_capability` 幂等 + 冲突拒绝）；`mcp_registry.py:79-86`（`list_capabilities`/`get_tool`） | `tests/test_mcp_adapter_stub.py:166-182`（注册 tool/resource/prompt + 幂等）；fixture `superinterviewer/tools/fixtures/mcp/local_capabilities.json:7-65` | 覆盖（幂等路径）；冲突路径缺测试 → P2-1 |
| AC 2（本地允许登记/发现；远程未显式启用则发现本身被拒绝） | `mcp_registry.py:59-60`（`is_remote=true` 且 `enabled=false` → 抛 `MCPDiscoveryDenied`，不进入注册表 → 不可发现） | `tests/test_mcp_adapter_stub.py:184-191`（远程禁用 → `MCPDiscoveryDenied` + `list_capabilities==[]`） | 覆盖 ✅ |
| AC 3（所有 MCP tool call 必须经 ToolPolicyEngine） | `superinterviewer/tools/mcp_adapter.py:79`（`execute_via_mcp` 在 `server.execute` 之前调用 `policy_engine.evaluate`）；未执行前 denied 分支不调用底层工具 | `tests/test_mcp_adapter_stub.py:199-212`（`RecordingPolicyEngine.calls==1`，断言复用而非旁路） | 覆盖 ✅ |
| AC 4（远程 MCP/外部分享/远程仓库写入默认禁止，启用需显式确认） | `mcp_adapter.py:20`（`EXPLICIT_ENABLE_BOUNDARIES`）；`mcp_adapter.py:82-83`（未携带 `explicit_mcp_enable` → denied）；`mcp_adapter.py:120-126`（`_requires_explicit_enable` + `_has_explicit_enable`） | `tests/test_mcp_adapter_stub.py:214-227`（远程已启用未携带意图 → denied）；`245-258`（external_share → denied）；`260-273`（remote_repository_write → denied）；`229-243`（携带 `explicit_mcp_enable=true` → ok） | 覆盖 ✅ |
| AC 5（结果只归一化为 ToolResult，不生成 DomainEvent/event_type/state_change） | `mcp_adapter.py:99`（返回 `result` 或 `_base_result` 构造的 ToolResult）；`mcp_adapter.py:137-150`（`_base_result` 含全部 `TOOL_RESULT_FIELDS`，无禁止字段） | `tests/test_mcp_adapter_stub.py:208-211`（成功结果 `validate_tool_result` falsy + `has_forbidden_key` falsy） | 覆盖（成功路径）；denied/error 路径缺显式结构断言 → P2-3 |
| AC 6（MCPAdapter 只作受控 host/client，不暴露 push/状态变更接口） | `mcp_adapter.py:55-67`（公共方法仅 `discover`/`execute_via_mcp`）；`StubMCPServer.execute` 由 adapter 拉起调用，无主动推送接口 | `tests/test_mcp_adapter_stub.py:291-296`（公共方法集合 == `{"discover","execute_via_mcp"}`） | 覆盖 ✅ |
| AC 7（只交付 stub/fake MCP server，无真实网络依赖） | `mcp_adapter.py:35-52`（`StubMCPServer` 进程内模拟）；无网络/MCP SDK import | 全部测试使用 `StubMCPServer` + 本地 fixture，无真实网络 | 覆盖 ✅ |
| AC 8（ToolResult 递归扫描不得出现 event_type/state_change/DomainEvent） | `mcp_adapter.py:93-94`（命中 → 安全 error）；`mcp_adapter.py:158-165`（`_has_forbidden_key` 递归 dict/list）；`TOOL_RESULT_FORBIDDEN_FIELDS` 源 `superinterviewer/contracts/tool_validate.py:16` | `tests/test_mcp_adapter_stub.py:275-289`（handler 返回含 `event_type` 的 data → adapter 返回 `forbidden_mcp_tool_result_field` error 且结果无禁止字段）；独立扫描器 `tests/test_mcp_adapter_stub.py:138-145` | 覆盖 ✅ |
| AC 9（不生成 DomainEvent、不写 events.jsonl/state.json） | `mcp_adapter.py`/`mcp_registry.py` 无 `append_event`/`rebuild_state`/文件写入；无 runtime/storage import | `tests/test_mcp_adapter_stub.py:298-307`（源码不含 `superinterviewer.runtime`/`superinterviewer.storage`/`append_event`/`rebuild_state`/`events.jsonl`/`state.json`） | 覆盖 ✅ |
| AC 10（复用而非重写 ToolPolicyEngine，不出现两套策略判定） | `mcp_adapter.py:17`（import `ToolPolicyEngine`）；`mcp_adapter.py:64`（注入或默认实例化 4-1 `ToolPolicyEngine`）；`mcp_adapter.py:79,97`（调用 `evaluate`/`requires_source_refs`，未复制 allowlist/scope/privacy/source_refs 逻辑） | `tests/test_mcp_adapter_stub.py:156-162,212`（`RecordingPolicyEngine` 断言 `evaluate` 被调用 1 次，证明走共享引擎） | 覆盖 ✅ |
| AC 11（tools 新增代码不得 import storage/runtime 实现模块） | `mcp_registry.py:5`（仅 import `contracts.tool_validate`）；`mcp_adapter.py:7-17`（仅 import `contracts.tool_validate`/`tools.mcp_registry`/`tools.policy_engine`） | `tests/test_mcp_adapter_stub.py:298-307`（静态扫描断言无 `superinterviewer.runtime`/`superinterviewer.storage`） | 覆盖 ✅ |
| AC 12（单元测试覆盖 AC 1-11，stub/fake 驱动四类场景） | — | 10 个测试覆盖本地可信允许、远程未启用拒绝发现、远程显式启用允许、结果归一化（`tests/test_mcp_adapter_stub.py:165-307`） | 覆盖（核心行为）；次要分支缺测试 → P2-1/P2-2/P2-3/P2-4 |

---

## Boundary Check（控制边界 FA-INV-01 ~ FA-INV-10）

4-2 Control Boundary = **TOOL_LAYER**（`4-2-mcp-adapter-stub.md:57,65`；`story-index.md:58`；`epics_v2-1.md:115`）。

| 不变量 | 架构来源 | 4-2 一致性 | 证据 |
| --- | --- | --- | --- |
| FA-INV-01 Runtime 唯一 CONTROL_PLANE | `final-architecture-v1.md:251` | ✅ MCPAdapter 非 Runtime，不声称控制面 | `mcp_adapter.py:55-67`（无控制面方法） |
| FA-INV-02 Runtime 唯一 STATE OWNER | `final-architecture-v1.md:252` | ✅ MCPAdapter 不写状态 | `mcp_adapter.py`/`mcp_registry.py` 无状态写入；`tests/test_mcp_adapter_stub.py:298-307` |
| FA-INV-03 Runtime 唯一 FLOW OWNER | `final-architecture-v1.md:253` | ✅ MCPAdapter 不决定流程 | `mcp_adapter.py:55-67`（仅 discover/execute，无 flow/next_action 接口） |
| FA-INV-04 Agent 只拥有 EXECUTION | `final-architecture-v1.md:254` | N/A（4-2 属 TOOL_LAYER） | — |
| **FA-INV-05 Tool Router 只拥有 TOOL ACCESS** | `final-architecture-v1.md:255` | ✅ MCPAdapter 作为 ToolRouter 下适配器，只工具访问 | `mcp_adapter.py:55-67`；`4-2-mcp-adapter-stub.md:65` |
| FA-INV-06 Memory 只拥有 MEMORY | `final-architecture-v1.md:256` | N/A | — |
| FA-INV-07 Policy 由 Runtime 强制 | `final-architecture-v1.md:257` | ✅ MCP 工具策略复用 `ToolPolicyEngine`，不自建平行权限体系 | `mcp_adapter.py:64,79,97` |
| **FA-INV-08 框架输出降级为 ToolResult** | `final-architecture-v1.md:258` | ✅ MCP 结果归一化为 `ToolResult` | `mcp_adapter.py:99,137-150`；AC 5/AC 8 |
| **FA-INV-09 events.jsonl 唯一事实源** | `final-architecture-v1.md:259` | ✅ 禁止写 `events.jsonl`/`state.json` | `tests/test_mcp_adapter_stub.py:298-307`；AC 9 |
| FA-INV-10 fact_conflict 正交阻塞 | `final-architecture-v1.md:260` | N/A | — |

**MCP Integration Strategy 六项决策表核对**（`final-architecture-v1.md:167-174`）：

| 决策项 | 架构行 | 4-2 落地证据 |
| --- | --- | --- |
| MCP Host 受控 host/client | `final-architecture-v1.md:169` | `mcp_adapter.py:55-67`（受控拉起，无 push 接口）；AC 6 |
| MCP Server 远程默认禁用 | `final-architecture-v1.md:170` | `mcp_registry.py:59-60`（远程未启用登记即拒）；AC 2 |
| Capability discovery 固化 name/schema/version | `final-architecture-v1.md:171` | `mcp_registry.py:15-27,58-77`；AC 1 |
| Tool execution 经 ToolPolicyEngine | `final-architecture-v1.md:172` | `mcp_adapter.py:79`；AC 3/AC 10 |
| Data boundary 远程默认禁止 + 显式确认 | `final-architecture-v1.md:173` | `mcp_adapter.py:82-83,120-126`；AC 4 |
| State boundary 只形成 ToolResult | `final-architecture-v1.md:174` | `mcp_adapter.py:93-99,137-150`；AC 5/AC 8 |

**contraction.md 契约逐字段核对**：
- §3.3 MCPAdapter contract（`contraction.md:459-468`）六项（Host/Server/Discovery/Execution/Data boundary/State boundary）与 4-2 AC 1-6 一一对应 ✅。
- §3.4 allowlist/denylist（`contraction.md:470-480`）：`remote default deny`（476）、`explicit enable`（477）、`deny event payload`（479）均被 AC 2/AC 4/AC 8 落地 ✅。
- §1.6 ToolResult 禁止字段（`contraction.md:205`）= AC 8 ✅。
- §3.2 外部禁用（`contraction.md:456`："远程 MCP 默认禁用，启用必须显式确认"）= AC 4 ✅。

**epics_contract_binding.md 核对**：E-04 输入 `MCPRegistry`/`ToolSpec`/`ToolPolicy`/allowlist/scope/privacy/source_refs，输出 `ToolResult` + 脱敏错误摘要 + source_refs，不得输出 `DomainEvent`/`event_type`/`state_change`（`epics_contract_binding.md:13`）——4-2 实现逐项匹配 ✅。

**fake/stub/real runtime 策略核对**：全程 `StubMCPServer` 进程内模拟 + 本地 fixture（`mcp_adapter.py:35-52`；`fixtures/mcp/local_capabilities.json`），无真实 MCP SDK/网络库 import，符合 `execution_graph.md:195`（L5 stub/allowlist；MCP 默认禁用）与 `epics_v2-1.md:114`（fake MCP server）✅。未以 fake 冒充 real。

---

## Test Evidence

| 命令 | 结果 | 来源 |
| --- | --- | --- |
| `python -B -m unittest tests.test_mcp_adapter_stub -v` | 10/10 OK（`Ran 10 tests ... OK`） | 本次审计实测（2026-07-07 23:27） |
| `python -B -m unittest tests.test_mcp_adapter_stub tests.test_tool_router_and_policy_engine tests.test_tool_contract -q` | 28/28 OK（`Ran 28 tests ... OK`） | 本次审计实测 |
| `python -B -m superinterviewer.contracts.validate` | `{"ok": true, ...}`，0 未匹配结果 | 本次审计实测（`ok=True`） |
| `python -B -m compileall superinterviewer/tools/mcp_registry.py superinterviewer/tools/mcp_adapter.py tests/test_mcp_adapter_stub.py -q` | 通过（无输出） | 本次审计实测 |

注：`contracts.validate` 输出中出现的 `"summary must be a non-empty string"` 属于某个 negative-test fixture 的"预期拒绝"证据（`expected: rejected / actual: rejected / matched: true`），非失败；顶层 `ok=true`。

覆盖场景（`tests/test_mcp_adapter_stub.py`）：
- 成功路径：本地可信 server 登记 → 发现 → 经 `ToolPolicyEngine` 执行 → 归一化为合法 `ToolResult`（`test_local_server_discovers_and_executes_through_policy_engine`）。
- 失败/拒绝路径：远程未启用拒绝发现（`test_remote_server_disabled_is_not_discoverable`）；远程已启用未携带显式意图拒绝（`test_remote_enabled_server_requires_explicit_mcp_enable_intent`）；external_share 拒绝；remote_repository_write 拒绝。
- 边界路径：远程已启用 + 携带 `explicit_mcp_enable=true` 放行（`test_remote_enabled_server_executes_when_request_has_explicit_intent`）；递归禁止字段命中 → 安全 error（`test_adapter_rejects_forbidden_recursive_tool_result_fields`）；公共控制面无 push 方法（`test_adapter_control_surface_has_no_runtime_flow_push_method`）；静态 import/写入边界扫描（`test_mcp_files_do_not_import_runtime_or_storage_and_do_not_write_state`）。

测试质量评估：覆盖成功/失败/边界三类路径，且以行为断言为主（status、error.code、policy 调用次数、公共方法集合、源码静态扫描），未仅测实现细节。缺测项见 P2-1/P2-2/P2-3/P2-4（均为次要分支/补强，非核心行为缺失）。

---

## Status Consistency

| 项 | 值 | 一致性 |
| --- | --- | --- |
| Story 正文状态 | `Status: review`（`4-2-mcp-adapter-stub.md:7`） | 基准 |
| `sprint-status.yaml` | `4-2-mcp-adapter-stub: review`（`sprint-status.yaml:68`） | ✅ 与 Story 正文一致 |
| Dev Agent Record | 完整：Agent Model（`4-2-mcp-adapter-stub.md:139`）、Conditional Preflight Triage（141-149）、Issue Handling Summary（151-154）、Implementation Decisions（156-161）、Debug Log References（163-174）、Completion Notes（176-185）、File List（187-194）、Suggested Ledger Status Changes（196-198） | ✅ 完整 |
| File List | 6 项全部存在：Story 文件、`sprint-status.yaml`、`mcp_registry.py`、`mcp_adapter.py`、`fixtures/mcp/local_capabilities.json`、`tests/test_mcp_adapter_stub.py` | ✅ 全部存在（实测 Glob + Read） |
| `story-index.md` | 4-2 仍为 `ready-for-dev`（`story-index.md:58`），总览 `Status = review | 0`（`story-index.md:14`） | ❌ 快照滞后 → P2-5（`fix-during-status-registration`） |
| baseline_commit | `711ce52692800736b42a343ba546f9ad50600ff9`（`4-2-mcp-adapter-stub.md:2`）= 当前 HEAD `711ce52` = 前置 4-1 done 提交 | ✅ 一致 |
| 实现文件 git 状态 | `mcp_registry.py`/`mcp_adapter.py`/`fixtures/`/`tests/test_mcp_adapter_stub.py` 均为 untracked（`??`） | ✅ 符合 `review` 阶段惯例（`review -> done` 登记时随"implement reviewed changes"提交，参照 4-1/3-6/3-7 模式） |
| 前置 4-1 实现文件 git 状态 | `policy_engine.py`/`router.py`/`native_adapter.py` 均未出现在 modified 列表（clean，已随 `711ce52` 提交） | ✅ 4-2 未触碰 4-1 实现文件，无回归 |

**Story Index 一致性判定**：`story-index.md` 滞后仅为生成索引快照滞后（其 `§5` 明确"状态源以 Story 正文 + sprint-status.yaml 为准，本文件仅作投影索引"，`story-index.md:18`），Story 正文与 `sprint-status.yaml` 已一致为 `review`。该滞后不影响真实执行门禁（4-2 的执行门禁由 Story 正文 + sprint-status + 本 review 决定，不由 index 决定）。按 P2 硬性规则分类为 `fix-during-status-registration`，不阻塞 done。

---

## Ledger Issue Review

筛选规则：`归属 Story = 4-2` 或 `PROCESS-GATE-ALL`，并核对触发时机是否覆盖 4-2 review。

| Issue ID | 归属 | 状态 | 触发时机 | 命中 4-2 | 处理结论 | 证据 |
| --- | --- | --- | --- | --- | --- | --- |
| `PHASE-ISSUE-001` | PROCESS-GATE-ALL | OPEN | 每个 Story 的 `done registration` | 命中（流程门禁） | review 阶段非阻断；阻断规则只约束 `done registration` 证据标准。本次 review 已产出 `Verdict: PASS` / `Done Eligibility: YES` / `Allowed Status Transition: review -> done` 证据标准，供后续 done-registration 引用。Story Dev Agent Record 已分类 `DEFERRED_NON_BLOCKING`（`4-2-mcp-adapter-stub.md:146-148`）。 | 台账 `phase-issue-ledger.md:26`；本报告 `Status Registration Handoff` |
| `PHASE-ISSUE-009` | 4-1 | RESOLVED | 4-1 preflight/dev/review | 不命中 4-2（前置已关闭） | `OUT_OF_SCOPE`。4-1 已 done（`sprint-status.yaml:67`），4-2 复用其 `ToolPolicyEngine`（`mcp_adapter.py:17,64,79,97`），无需重新决策。 | `phase-issue-ledger.md:124-125` |
| `PHASE-ISSUE-022` | 1-3 | RESOLVED | 1-5/4-1 preflight/dev | 不命中 4-2（已关闭），但 4-2 须遵循其结论 | `OUT_OF_SCOPE`（归属），但验证 4-2 遵循结论：`source_refs_required` 由 `ToolRequest`/`ToolSpec` 输入决定，不从 `ToolResult` 读取。4-2 经 `ToolPolicyEngine.requires_source_refs(request, spec)`（`mcp_adapter.py:97`；`policy_engine.py:66-67`）读取 request/spec，未从 result 读取 → 无回退。 | `phase-issue-ledger.md:47`；`mcp_adapter.py:97` |
| `PHASE-ISSUE-024`/`025` | 1-4/2-1 | RESOLVED | EPIC 3/1-5/2-1/2-2 集成时序 | 不命中 4-2 | `OUT_OF_SCOPE`。commit/storage 集成相关，4-2 为 TOOL_LAYER，不触碰事件提交/状态重建。 | `phase-issue-ledger.md:49-50` |
| `PHASE-ISSUE-010~016` | 6-3~6-9 | OPEN | 各 Skill Story preflight/dev/review/done | 不命中 4-2 | `OUT_OF_SCOPE`。仅阻塞 `3-8` 及对应 Agent 真实模型切换；4-2 不依赖 Skill 内容，不在 3-8 阻塞链（`story-index.md:108,118`）。 | `phase-issue-ledger.md:35-41` |
| `PHASE-ISSUE-029` | runtime/fake-harness-ui-polish-follow-up | OPEN | follow-up 开工后 preflight/dev/review | 不命中 4-2 | `OUT_OF_SCOPE`。CLI token 渲染问题，与 4-2 TOOL_LAYER 无关。 | `phase-issue-ledger.md:54` |

**台账命中结论**：
- 命中 P0：无。
- 命中当前 Story（4-2）的 P1：无。
- 命中当前 Story 的 P2/流程门禁：仅 `PHASE-ISSUE-001`（PROCESS-GATE-ALL），review 阶段非阻断，已产出证据标准。
- 无 `IN_SCOPE_FOR_DEV` 台账 Issue 未处理；4-2 未声称处理任何他 Story 台账问题。
- `PHASE-ISSUE-022`（RESOLVED）结论经实测验证 4-2 遵循，无回退。

**是否允许状态进入 done**：允许。无 P0/P1，`PHASE-ISSUE-001` 的 done-registration 证据标准已由本 review 产出，待 done-registration 引用即可。

### 台账建议更新

- `PHASE-ISSUE-001`：建议保持 `OPEN`（PROCESS-GATE-ALL 跨 Story 门禁属性不变）。在 `§4. 更新模板` 新增一条 4-2 review 记录：
  > `2026-07-07 23:27 | PHASE-ISSUE-001 | 4-2-mcp-adapter-stub | review | OPEN -> OPEN（PROCESS-GATE-ALL，当前 Story 证据标准已登记，非阻断） | 采用复审报告 _bmad-output/implementation-artifacts/audits/code-review/4-2-mcp-adapter-stub-review-20260707-2327.md 的 Verdict: PASS / Done Eligibility: YES / Allowed Status Transition: review -> done 作为本次完成证据标准；待 done registration 引用 | bmad-code-review`
- 其余 Issue：无需本次 review 修改（`PHASE-ISSUE-009`/`022`/`024`/`025` 已 RESOLVED；`010~016`/`029` 与 4-2 无关）。
- 本次 review 未直接修改台账（只读审计）；上表为建议，由后续 done-registration 阶段落笔。

---

## Required Fixes（给修复代理的最小修复清单）

> 仅 P2，均不阻塞 done。P2-1/P2-2 建议 Wave 收尾前补；P2-3/P2-4 可 defer；P2-5 由状态登记代理处理。

1. **[P2-1, fix-before-wave-closeout]** 在 `tests/test_mcp_adapter_stub.py` 补 `MCPCapabilityConflict` 测试：
   - 同 `(server_id, name, version)` 但内容不同（如 `input_schema` 不同）→ 断言 `assertRaises(MCPCapabilityConflict)`（覆盖 `mcp_registry.py:68`）。
   - 同名 tool 被其他 server/version 抢占 → 断言 `assertRaises(MCPCapabilityConflict)`（覆盖 `mcp_registry.py:70-72`）。
2. **[P2-2, fix-before-wave-closeout]** 在 `test_remote_enabled_server_executes_when_request_has_explicit_intent` 或新增测试中补 `adapter.discover("remote-enabled")` 断言返回 `[cap.name]`，覆盖 Task 6.3"发现"半句。
3. **[P2-3, defer]** 可选：在 denied/error 路径测试中补 `self.assertFalse(validate_tool_result(result))` 断言（成功路径已有，`tests/test_mcp_adapter_stub.py:210`）。
4. **[P2-4, defer]** 可选：注册含 tool+resource+prompt 的混合 server，断言 `adapter.discover(server_id)` 仅返回 tool（覆盖 `mcp_adapter.py:67` 的 `kind=="tool"` 过滤）。
5. **[P2-5, fix-during-status-registration]** `story-index.md`：将 `4-2-mcp-adapter-stub` 状态由 `ready-for-dev` 推进为 `done`（随 `review -> done` 登记），并刷新总览 `Status = review` / `Status = done` 计数与 `§5` 一致性核对段。由状态登记代理在登记时完成，不需修复代理单独处理。

---

## Status Registration Handoff

- **Story Key：4-2-mcp-adapter-stub**
- **Review Verdict：PASS**
- **Done Eligibility：YES**
- **P0 Count：0**
- **P1 Count：0**
- **P2 Count：5**
- **P2 Disposition Summary**：
  - P2-1（`MCPCapabilityConflict` 冲突路径缺测试）→ `fix-before-wave-closeout`
  - P2-2（远程已启用 `discover()` 未显式断言）→ `fix-before-wave-closeout`
  - P2-3（denied/error 结果未显式断言结构合法）→ `defer`
  - P2-4（`discover()` resource/prompt 排除未在混合注册表下测试）→ `defer`
  - P2-5（`story-index.md` 状态快照滞后）→ `fix-during-status-registration`
- **Blocking Codes：无**
- **Allowed Status Transition：review -> done**

判定依据：`Verdict: PASS` 且 `Done Eligibility: YES` 且 `P0 Count: 0` 且 `P1 Count: 0`，且全部 P2 已登记已分类（无未分类 P2，无 `BLOCKED_P2_TRIAGE_OR_FIX_REQUIRED`），核心 AC 1-12 均有代码 + 测试证据，测试实测通过（10/10 + 28/28 + `contracts.validate` ok=true + compileall 通过），控制边界 FA-INV-01~10 全部一致，前置 4-1 done 且接口匹配，无回归。`fix-during-status-registration` 的 P2-5 不阻塞 done（Story 正文 + sprint-status + File List + Dev Agent Record + 测试证据 + P0/P1 均满足）。

状态登记代理可据此执行 `4-2-mcp-adapter-stub` 的 `review -> done` 登记，并在台账登记 `PHASE-ISSUE-001` 本次证据标准、同步 `story-index.md`（P2-5）。P2-1/P2-2 登记为 `fix-before-wave-closeout` 后续跟踪项，不阻塞本次登记。
