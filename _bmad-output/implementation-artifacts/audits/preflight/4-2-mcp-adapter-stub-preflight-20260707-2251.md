# Story 4-2 开工预检报告（Implementation Readiness Preflight）

- 目标 Story：`4-2-mcp-adapter-stub`（MCPAdapter stub 与远程 MCP 默认禁用校验）
- 预检类型：单 Story 开工预检（只读审计，除本报告外不修改任何文件）
- 预检时间：2026-07-07 22:51（Asia/Shanghai）
- 预检基线分支：`codex-1-5-real-eventstore-regression`

---

## Verdict：GO

Story：`4-2-mcp-adapter-stub`

Blocking Items：无

| 级别 | 命中项 | 是否阻断开工 | 说明 |
| --- | --- | --- | --- |
| P0 | 无 | — | 台账无 P0 命中当前 Story |
| P1 | 无 | 否 | 无 Issue 归属 `4-2`；`PHASE-ISSUE-001` 为 PROCESS-GATE-ALL 流程门禁（非 P1 实现缺陷） |
| P2 | `PHASE-ISSUE-001`（PROCESS-GATE-ALL，OPEN） | 否 | 阻断规则明确只约束 `done registration` 证据标准，不阻塞 preflight/dev（属"除非阻断规则明确只阻塞 done"例外） |

Execution Advice：**允许进入 `bmad-dev-story` 实现 `4-2-mcp-adapter-stub`。** 前置 `4-1` 已 done 且产物齐备（含可复用的 `ToolPolicyEngine` 接口），前置 `0-5` 已 done 且契约文件齐备，控制边界与 `FA-INV-01~10` 一致，引用行号全部准确且足以支撑实现。

---

## Preconditions Checked（前置 Story 状态与产物证据）

### 1. `4-1-tool-router-and-policy-engine`（硬依赖）— ✅ DONE，产物齐备

- **状态证据**：
  - `sprint-status.yaml:67` → `4-1-tool-router-and-policy-engine: done`
  - `story-index.md:58` → 状态 `done`，阻塞原因 `—`
  - `4-1-tool-router-and-policy-engine.md:7` → `Status: done`
- **Dev Agent Record 完整性**：
  - Agent Model：`4-1-tool-router-and-policy-engine.md:161`（GPT-5 Codex）
  - File List：`4-1-tool-router-and-policy-engine.md:228-237`（含 `router.py`/`policy_engine.py`/`native_adapter.py`/`errors.py`/测试/fix 报告）
  - Completion Notes：`4-1-tool-router-and-policy-engine.md:215-226`
  - 代码提交：`711ce52692800736b42a343ba546f9ad50600ff9`（`4-1-tool-router-and-policy-engine.md:153`）
- **复审/done-registration 证据**：
  - 台账 `phase-issue-ledger.md:124-125` → `PHASE-ISSUE-001`（PROCESS-GATE-ALL，OPEN 非阻断）与 `PHASE-ISSUE-009`（`OPEN -> RESOLVED`）登记
  - 复审报告 `_bmad-output/implementation-artifacts/audits/code-review/4-1-tool-router-and-policy-engine-re-review-20260707-2230.md`：`Verdict: PASS` / `Done Eligibility: YES` / `Allowed Status Transition: review -> done`（台账 `phase-issue-ledger.md:124` 引用）
  - done-registration 报告 `_bmad-output/implementation-artifacts/audits/status/4-1-tool-router-and-policy-engine-done-registration-20260707-2241.md`
- **实际产物存在性（Glob 实测）**：
  - `superinterviewer/tools/router.py` ✅（`ToolRouter`）
  - `superinterviewer/tools/policy_engine.py` ✅（`ToolPolicyEngine` 类，`policy_engine.py:31`）
  - `superinterviewer/tools/native_adapter.py` ✅（`NativeToolAdapter`）
  - `superinterviewer/tools/errors.py` ✅
- **可复用性确认（4-2 硬性要求"复用而非重写"）**：
  - `policy_engine.py:32` → `ToolPolicyEngine.evaluate(request, spec) -> PolicyDecision`，已覆盖 allowlist/caller/scope/privacy/remote-enabled/operation 校验
  - `policy_engine.py:57` → `allows_listing(spec, caller, scope) -> bool`
  - `policy_engine.py:66` → `requires_source_refs(request, spec) -> bool`
  - 结论：4-2 的 `MCPAdapter.execute_via_mcp` 可直接调用上述接口，无需重写校验逻辑（满足 `4-2-mcp-adapter-stub.md:37` Task 2.3 与 AC 3/AC 10）

### 2. `0-5-tool-request-result-schema`（间接依赖，经 4-1 复用）— ✅ DONE，产物齐备

- **状态证据**：
  - `sprint-status.yaml:34` → `0-5-tool-request-result-schema: done`
  - `story-index.md:36` → 状态 `done`
- **实际产物存在性（Glob 实测）**：
  - `superinterviewer/contracts/tool.schema.json` ✅
  - `superinterviewer/contracts/tool_spec.schema.json` ✅
- **契约约束**：`contraction.md:205` → "`ToolResult` 禁止包含 `event_type`、`state_change` 或 `DomainEvent`"（4-2 AC 8 来源）

### 3. `3-8-real-model-harness-integration` 特殊规则 — N/A

- 4-2 ≠ 3-8，6-3/6-4/6-5/6-6 全部 done 检查 **不适用**。
- 4-2 不在 3-8 阻塞链上（`story-index.md:108`：`4-1`/`4-2` 不在关键路径，可与 1-3/1-4/1-5 并行；`story-index.md:118` 阻塞条件汇总仅 `3-8` 受 6-3~6-6 约束）。

### 4. 4-2 自身产出物（应尚未存在，确认未被提前落地）— ✅ 干净

- `superinterviewer/tools/mcp_registry.py` — 不存在（正确，4-2 未开工）
- `superinterviewer/tools/mcp_adapter.py` — 不存在（正确）
- `superinterviewer/tools/fixtures/mcp/` — 不存在（正确）
- Glob `superinterviewer/tools/**` 仅返回 4-1 产出（`errors.py`/`native_adapter.py`/`policy_engine.py`/`router.py`）。

---

## Ledger Findings（台账命中分析）

筛选规则：`归属 Story = 4-2` 或 `PROCESS-GATE-ALL`，并核对触发时机是否覆盖 4-2。

| Issue ID | 归属 Story | 状态 | 触发时机 | 是否命中 4-2 | 阻断规则 | 对 4-2 开工影响 |
| --- | --- | --- | --- | --- | --- | --- |
| `PHASE-ISSUE-001` | PROCESS-GATE-ALL | OPEN | 每个 Story 的 `done registration` | 命中（流程门禁） | "若当前 Story 的 done-registration 没有写明证据标准，本次登记必须阻断为 `BLOCKED_LEDGER_OPEN`" | **不阻断开工**；阻断规则明确只约束 `done registration`，属"除非阻断规则明确只阻塞 done"例外 |
| `PHASE-ISSUE-009` | `4-1-tool-router-and-policy-engine` | RESOLVED | `4-1` preflight/dev/review | 不命中 4-2（归属 4-1，已关闭） | `4-1` preflight 未确认工具/隐私边界不得进入 dev | 已由 4-1 done-registration 关闭（`phase-issue-ledger.md:125`）；4-2 复用 4-1 `ToolPolicyEngine`，无需重新决策 |
| `PHASE-ISSUE-022` | `1-3-runtime-validation-gate` | RESOLVED | `1-5`/`4-1` preflight/dev | 不命中 4-2（已关闭） | 不阻塞 Phase 2 入口 | 结论：`source_refs_required` 由 `ToolRequest`/`ToolSpec` 输入决定，不从 `ToolResult` 读取；4-1 已遵循，4-2 复用时继承 |
| `PHASE-ISSUE-024`/`025` | `1-4`/`2-1` | RESOLVED | EPIC 3/1-5/2-1/2-2 集成时序 | 不命中 4-2 | 不阻塞 Phase 2 入口 | commit/storage 集成相关，与 4-2 TOOL_LAYER 边界无关 |
| `PHASE-ISSUE-010~016` | `6-3`~`6-9` Skill 内容 | OPEN | 各 Skill Story preflight/dev/review/done | 不命中 4-2 | 仅阻塞 `3-8`（及对应 Agent 真实模型切换） | 4-2 不依赖 Skill 内容，不在 3-8 阻塞链上 |

**台账命中结论**：
- 命中 P0：无 → 不触发 NO_GO。
- 命中当前 Story（4-2）的 P1：无。
- 命中当前 Story 的 P2：`PHASE-ISSUE-001`（PROCESS-GATE-ALL），但其阻断规则明确只阻塞 `done registration`，不阻塞开工。
- 命中 ProductDecision：无未决项（"远程 MCP 默认禁用"已是产品锁定决策，见下文控制边界核对）。

---

## In Scope Issues（归属 4-2 或 PROCESS-GATE-ALL）

| Issue ID | 级别 | 状态 | 处理结论 |
| --- | --- | --- | --- |
| `PHASE-ISSUE-001` | P2（流程门禁） | OPEN | 非阻断开工；dev/review 阶段分类 `DEFERRED_NON_BLOCKING`（参考 `4-1-tool-router-and-policy-engine.md:170` 同样分类）；`done registration` 时必须引用复审 `PASS` / `Done Eligibility=YES` / `Allowed Status Transition=review -> done` 证据标准 |

无 P0、无 P1、无 ProductDecision 归属 `4-2`。

---

## Out of Scope Issues（前置/他 Story，已关闭或不影响 4-2）

| Issue ID | 归属 | 状态 | 不影响 4-2 的依据 |
| --- | --- | --- | --- |
| `PHASE-ISSUE-009` | `4-1` | RESOLVED | `phase-issue-ledger.md:125` 已由 4-1 done-registration 关闭；4-2 复用 4-1 `ToolPolicyEngine` 即可 |
| `PHASE-ISSUE-022` | `1-3` | RESOLVED | `phase-issue-ledger.md:47` 已关闭；4-1 已遵循其 `source_refs_required` 输入边界结论，4-2 复用时自动继承 |
| `PHASE-ISSUE-024`/`025` | `1-4`/`2-1` | RESOLVED | commit/storage 集成相关，4-2 为 TOOL_LAYER，不触碰事件提交/状态重建 |
| `PHASE-ISSUE-010~016` | `6-3`~`6-9` | OPEN | 仅阻塞 `3-8` 及对应 Agent 真实模型切换；4-2 不依赖 Skill 内容 |

---

## Control Boundary 核对（与 `FA-INV-01~10` 一致性）

4-2 Control Boundary = **TOOL_LAYER**（`4-2-mcp-adapter-stub.md:53,58`；`story-index.md:58`）。

| 不变量 | 位置 | 4-2 一致性 |
| --- | --- | --- |
| FA-INV-01 Runtime 唯一 CONTROL_PLANE | `final-architecture-v1.md:251` | ✅ MCPAdapter 非 Runtime，不声称控制面 |
| FA-INV-02 Runtime 唯一 STATE OWNER | `final-architecture-v1.md:252` | ✅ MCPAdapter 不写状态 |
| FA-INV-03 Runtime 唯一 FLOW OWNER | `final-architecture-v1.md:253` | ✅ MCPAdapter 不决定流程 |
| FA-INV-04 Agent 只拥有 EXECUTION | `final-architecture-v1.md:254` | N/A（4-2 属 TOOL_LAYER） |
| **FA-INV-05 Tool Router 只拥有 TOOL ACCESS** | `final-architecture-v1.md:255` | ✅ MCPAdapter 作为 ToolRouter 下适配器，只工具访问（`4-2-mcp-adapter-stub.md:61`） |
| FA-INV-06 Memory 只拥有 MEMORY | `final-architecture-v1.md:256` | N/A |
| FA-INV-07 Policy 由 Runtime 强制 | `final-architecture-v1.md:257` | ✅ MCP 工具策略复用 `ToolPolicyEngine`，不自行强制 |
| **FA-INV-08 框架输出降级为 AgentDraft/ToolResult/ReviewResult** | `final-architecture-v1.md:258` | ✅ MCP 结果归一化为 `ToolResult`（`4-2-mcp-adapter-stub.md:19,62`；AC 5/AC 8） |
| FA-INV-09 events.jsonl 唯一事实源 | `final-architecture-v1.md:259` | ✅ AC 9 禁止写 `events.jsonl`/`state.json`（`4-2-mcp-adapter-stub.md:23`） |
| FA-INV-10 fact_conflict 正交阻塞 | `final-architecture-v1.md:260` | N/A |

**MCP Integration Strategy 六项决策表核对**（`final-architecture-v1.md:167-174`）：

| 决策项 | 架构行 | 4-2 AC 对应 |
| --- | --- | --- |
| MCP Host 受控 host/client | `final-architecture-v1.md:169` | AC 6（`4-2-mcp-adapter-stub.md:20`） |
| MCP Server 远程默认禁用 | `final-architecture-v1.md:170` | AC 2（`4-2-mcp-adapter-stub.md:16`） |
| Capability discovery 固化 name/schema/version | `final-architecture-v1.md:171` | AC 1（`4-2-mcp-adapter-stub.md:15`） |
| Tool execution 经 ToolPolicyEngine | `final-architecture-v1.md:172` | AC 3/AC 10（`4-2-mcp-adapter-stub.md:17,24`） |
| Data boundary 远程默认禁止+显式确认 | `final-architecture-v1.md:173` | AC 4（`4-2-mcp-adapter-stub.md:18`） |
| State boundary 只形成 ToolResult | `final-architecture-v1.md:174` | AC 5/AC 8（`4-2-mcp-adapter-stub.md:19,22`） |

**契约表逐字段核对**：
- `contraction.md:459-468`（§3.3 MCPAdapter contract）六项与 4-2 AC 1-6 一一对应 ✅
- `contraction.md:470-480`（§3.4 allowlist/denylist rules）：`remote default deny`（`contraction.md:476`）、`explicit enable`（`contraction.md:477`）、`deny event payload`（`contraction.md:479`）均被 4-2 AC 2/AC 4/AC 8 落地 ✅

**产品决策核对**："远程 MCP 默认禁用"已产品锁定：
- `mvp_execution_design.md:755`（§5.3 Explicitly Out of Scope）→ "远程 MCP 默认接入 | 隐私和外发风险高，默认禁用"
- `final-architecture-v1.md:170` → "远程 server 默认禁用"
- 结论：无未决 ProductDecision 阻塞 4-2。

---

## 引用行号核对（是否足以支撑执行）

逐项核对 4-2 Story 全部 `[Source: ... 行]` 引用与实际文件行号一致：

| Story 引用 | 实际位置 | 核对 |
| --- | --- | --- |
| `final-architecture-v1.md#3.5, 161-174行` | `final-architecture-v1.md:161-174`（§3.5 标题 161，决策表 167-174） | ✅ |
| `final-architecture-v1.md, 255行 FA-INV-05、258行 FA-INV-08` | `final-architecture-v1.md:255,258` | ✅ |
| `contraction.md#3.3, 459-468行` | `contraction.md:459-468` | ✅ |
| `contraction.md#3.4, 470-480行（476/477）` | `contraction.md:470-480`（476 remote default deny、477 explicit enable） | ✅ |
| `contraction.md#1.6, 205行` | `contraction.md:205`（ToolResult 禁止字段） | ✅ |
| `epics_v2-1.md#EPIC 4, 114行（fake MCP server）` | `epics_v2-1.md:114` | ✅ |
| `epics_v2-1.md, 115行（Control Boundary）` | `epics_v2-1.md:115` | ✅ |
| `epics_v2-1.md, 121行（远程默认不可用）` | `epics_v2-1.md:121` | ✅ |
| `execution_graph.md, 68-76行（L5 节点表）` | `execution_graph.md:68-76` | ✅ |
| `execution_graph.md, 113行（L5.T2->L5.T3）` | `execution_graph.md:113` | ✅ |
| `execution_graph.md, 150-159行（FORBIDDEN）` | `execution_graph.md:150-159` | ✅ |
| `execution_graph.md, 195行（MOCK STRATEGY）` | `execution_graph.md:195` | ✅ |
| `mvp_execution_design.md#3.3, 608行（runtime->tools）` | `mvp_execution_design.md:608` | ✅ |
| `mvp_execution_design.md#3.3, 617行（tools 不得 import storage）` | `mvp_execution_design.md:617` | ✅ |

**结论**：无缺行号或模糊引用影响实现判断。所有引用足以支撑执行。

---

## fake/stub/real runtime 策略核对

- `4-2-mcp-adapter-stub.md:88-99`：全程使用 stub/fake MCP server，不连接真实远程服务。
- `execution_graph.md:195`：L5 Tool 层策略 "stub/allowlist；MCP 默认禁用"。
- `epics_v2-1.md:114`："独立测试时可用 fake native tool 和 fake MCP server"。
- `4-2-mcp-adapter-stub.md:99`：禁止引入新依赖，标准库 `uuid`/`datetime`/`unittest`；不引入真实 MCP SDK 或网络库。
- 结论：策略明确，与执行图一致。

---

## Required During Dev（须写入 4-2 执行计划）

1. **复用 4-1 `ToolPolicyEngine`**（`policy_engine.py:31`）的 `evaluate`/`allows_listing`/`requires_source_refs`，不得重写 allowlist/scope/privacy/source_refs 校验逻辑（4-2 AC 3/AC 10；`4-2-mcp-adapter-stub.md:37,71,77`）。
2. **遵循 `PHASE-ISSUE-022`（RESOLVED）结论**：`source_refs_required` 来自 `ToolRequest`/`ToolSpec` 输入，不从 `ToolResult` 读取（4-1 已遵循，4-2 不得回退）。
3. **AC 1 Dev Agent 决策**：重复登记同名同版本能力时"幂等" or "显式拒绝"，须在 Dev Notes 选择并说明（`4-2-mcp-adapter-stub.md:15,33`）。
4. **AC 2 Dev Agent 决策**：远程未启用时"不进入注册表" or "注册但标记不可发现"，二选一并说明（`4-2-mcp-adapter-stub.md:33`）。
5. **`PHASE-ISSUE-001`（PROCESS-GATE-ALL）**：`done registration` 时必须引用复审 `PASS` / `Done Eligibility=YES` / `Allowed Status Transition=review -> done` 证据标准。
6. **禁止引入新依赖**：标准库 `uuid`/`datetime`/`unittest`；不引入真实 MCP SDK 或网络库（`4-2-mcp-adapter-stub.md:99`）。
7. **静态边界**：`tools/` 新增代码不得 `import` `storage/`、`runtime/` 实现模块；不得写 `events.jsonl`/`state.json`；不得生成 `DomainEvent`（`4-2-mcp-adapter-stub.md:23,25,72,76,80`；`mvp_execution_design.md:617`；`execution_graph.md:155`）。
8. **递归禁止字段扫描**：`MCPAdapter` 产出的 `ToolResult` 不得含 `event_type`/`state_change`/`DomainEvent`（4-2 AC 8；`contraction.md:205`）。

---

## Files Read（实际读取文件）

1. `_bmad-output/implementation-artifacts/stories/4-2-mcp-adapter-stub.md`
2. `_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md`
3. `_bmad-output/implementation-artifacts/stories/story-index.md`
4. `_bmad-output/implementation-artifacts/sprint-status.yaml`
5. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md`
6. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md`
7. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md`
8. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_v2-1.md`
9. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md`
10. `_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/epics_contract_binding.md`
11. `_bmad-output/implementation-artifacts/stories/4-1-tool-router-and-policy-engine.md`（前置 Dev Agent Record/File List 核对）
12. `superinterviewer/tools/policy_engine.py`（前置产物可复用性核对）
13. Glob `superinterviewer/tools/**`（前置产物存在性核对）
14. Glob `superinterviewer/contracts/*.json`（间接前置 0-5 产物存在性核对）

---

## Evidence 汇总（file_path:line_number）

- 目标 Story 状态：`_bmad-output/implementation-artifacts/stories/4-2-mcp-adapter-stub.md:3`（`Status: ready-for-dev`）
- 前置 4-1 状态：`_bmad-output/implementation-artifacts/sprint-status.yaml:67`、`_bmad-output/implementation-artifacts/stories/4-1-tool-router-and-policy-engine.md:7`
- 前置 4-1 产物：`superinterviewer/tools/router.py`、`superinterviewer/tools/policy_engine.py:31`（`ToolPolicyEngine`）、`superinterviewer/tools/native_adapter.py`、`superinterviewer/tools/errors.py`
- 前置 4-1 可复用接口：`superinterviewer/tools/policy_engine.py:32,57,66`
- 前置 4-1 File List：`_bmad-output/implementation-artifacts/stories/4-1-tool-router-and-policy-engine.md:228-237`
- 前置 4-1 done-registration：`_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:124-125`
- 前置 0-5 状态：`_bmad-output/implementation-artifacts/sprint-status.yaml:34`
- 前置 0-5 产物：`superinterviewer/contracts/tool.schema.json`、`superinterviewer/contracts/tool_spec.schema.json`
- 台账 PROCESS-GATE-ALL：`_bmad-output/implementation-artifacts/audits/phase/phase-issue-ledger.md:26`
- FA-INV-05/08：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:255,258`
- MCP Integration Strategy 决策表：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/final-architecture-v1.md:167-174`
- MCPAdapter contract：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md:459-468`
- allowlist/denylist rules：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md:470-480`
- ToolResult 禁止字段：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/contraction.md:205`
- 远程 MCP 默认禁用产品锁定：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md:755`
- MOCK STRATEGY（L5 stub/allowlist）：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md:195`
- FORBIDDEN（Tool 不能写状态）：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/epics_and_stories/execution_graph.md:155`
- Strict Ownership（tools 不得 import storage）：`_bmad-output/planning-artifacts/prds/prd-SuperInterviewer-2026-07-01/architecture/mvp_execution_design.md:617`

---

## 最终结论

- **Verdict：GO**
- **Blocking Items：无**
- **Execution Advice：允许进入 `bmad-dev-story` 实现 `4-2-mcp-adapter-stub`。**
  - 硬依赖 `4-1` done 且产物齐备（含可复用 `ToolPolicyEngine` 接口）；
  - 间接依赖 `0-5` done 且契约文件齐备；
  - 无 P0、无 P1 命中当前 Story；
  - `PHASE-ISSUE-001`（PROCESS-GATE-ALL）命中但阻断规则明确只约束 `done registration`，不阻塞开工；
  - 无未决 ProductDecision；
  - 控制边界与 `FA-INV-01~10` 一致（尤其 FA-INV-05/08/09），引用行号全部准确且足以支撑实现。
- **本预检为只读审计，除本报告外未修改任何代码、schema、fixture、Story 正文、`sprint-status.yaml`、`story-index.md` 或台账。**
